#!/usr/bin/env python3
"""Stage driver for the finals demo: one command, five Flower containers, a live kill and rejoin of one client.

    py code\\fl\\docker\\demo_driver.py --seed 416                      # the stage run (victim client 2)
    py code\\fl\\docker\\demo_driver.py --seed 416 --no-kill            # warm-up run, no cues
    py code\\fl\\docker\\demo_driver.py --attach                        # after a driver crash: tail and cue only
    py code\\fl\\docker\\demo_driver.py --slot-start 14:05 --S 95       # print when to start for a 14:05 slot

What it does (plan 5.3, OP3). Standard library only; it never builds the image and never calls `down` at the end.
  1. Preflight: Docker answers, image cover-fl:cpu exists, C: has >= 2 GB free, the stage override exists, the
     victim trains in rounds 3-5 of this world and seed (hard-coded schedule table). Exit 3 if any check fails.
  2. Copies old archives out of the events volume, `down -v`, `up -d` with every COMPOSE_*/COVER_FL_* variable set
     here (shell values left over from other runs are ignored) and the stage override.
  3. Follows the events. After round 2: KILL NOW, press k. At the victim's first failed round: RESTART NOW, press r.
     The round after the restart fails at once (the roster is refreshed before the new node is up); the next one
     is the rejoin.
  4. Watchdog before run_end: DEAD (exit 2) if there is no run_start within 1.5 x S, no new event for
     2 x timeout + 60 s, a Traceback in the server log, run_end with ok=false, or the server exits first.
     Any other client that exits is reported as UNPLANNED EXIT with its OOMKilled flag.
  5. DONE (exit 0): summary, archives and the raw events copied to code/fl/docker/out/<time>/. Ctrl+C: exit 130,
     the stack stays up; resume with --attach.
"""
import argparse
import datetime as dt
import json
import os
import shutil
import subprocess
import sys
import time

import arm_hp

HERE = os.path.dirname(os.path.abspath(__file__))
FILES = [os.path.join(HERE, "docker-compose.yml"), os.path.join(HERE, "docker-compose.stage.yml")]
PROJECT = "coverdemo"
IMAGE = "cover-fl:cpu"
KILL_AFTER = 2                         # stage rule: kill after round 2, restart at the first failed round
MIN_FREE_GB = 2.0
TELEMETRY = os.path.join(HERE, "telemetry.py")         # host-side sampler for the dashboard's live hardware view
TELEMETRY_OUT = os.path.join(os.path.dirname(HERE), "dashboard", "live", "telemetry.json")

# Planned work per client and round (demo profile, T=12, COVER arms; COVER-clip and COVER-rtr2-r0-clip plan alike).
# o trains, p crashes after partial work, x crashes, - zero steps, . absent. Computed offline from core.ServerLogic's
# draws (plan OP9); Q and QX equal X; in L client 4 departs from round 5.
_X = {100: ["oooooooooooo", "ooo..ooooooo", "o.oooooox.oo", "x.-.--.x.ooo", ".-.-.-oo...-"],
      416: ["oooooooooooo", "oooooooooooo", "oooooooopooo", "-oxo-o.oo.oo", "o--.ooo-...o"]}
SCHEDULE = {("X", s): v for s, v in _X.items()}
SCHEDULE.update({("QX", s): v for s, v in _X.items()})
SCHEDULE.update({("L", 100): _X[100][:4] + [".-.-........"], ("L", 416): _X[416][:4] + ["o--........."]})
# T=40 (stage, 16 Dec): computed the same way from core.ServerLogic (present/drop/frac/U drawn with shape (40, 5), so
# these are NOT the 12-round rows extended). Glyphs as above; x also covers a crash that does no work.
_X40 = {416: ["oooooooooooooooooooooooooooooooooooooooo", "oooooooooooo.ooooooo.oooooooooooo.ooooo.",
              "oooooooxopoooo.oo.pooo.oo.ooooox...oo..o", "-oox-o.oo.xxxxx.oo....o..oo.xx-xox.o.-xo",
              "xx-.xoxx...oo.oxx..x-.....o-.x...o.o.o--"],
        100: ["oooooooooooooooooooooooooooooooooooooooo", "ooo..ooxoooooooxooooooooooo.oooooo...ooo",
              "o.ooooooo.opoooooo.oooo.ooo.ooo.p.oo.ooo", "o.-.--.x.xxo-..-...o-....x-oooo.o--ox.xx",
              ".x.x.xoo...-o.o.....-...xx.-o.......-..."]}
SCHEDULES = {12: SCHEDULE, 40: {**{("X", s): v for s, v in _X40.items()}, **{("QX", s): v for s, v in _X40.items()}}}


def say(*a):
    print(*a, flush=True)


def banner(text):
    line = "=" * max(40, len(text) + 8)
    say(f"\n{line}\n    {text}\n{line}\n")


# ------------------------------------------------------------------ keys (non-blocking, so the watchdog keeps running)
class Keys:
    """Cue keys. From the terminal by default; with lines=True from stdin, one key per line (the desktop
    console writes "k" or "r" when its button is pressed)."""
    def __init__(self, lines=False):
        self.win = os.name == "nt"
        self._old = None
        self._q = None
        if lines:
            import queue
            import threading
            self.ok, self._q = sys.stdin is not None, queue.Queue()

            def pump():
                for line in sys.stdin:
                    if line.strip():
                        self._q.put(line.strip()[0].lower())
            threading.Thread(target=pump, daemon=True).start()
            return
        self.ok = sys.stdin is not None and sys.stdin.isatty()
        if self.ok and not self.win:
            import termios
            import tty
            self._old = termios.tcgetattr(sys.stdin)
            tty.setcbreak(sys.stdin.fileno())

    def drain(self):
        while self.get() is not None:
            pass

    def get(self):
        if not self.ok:
            return None
        if self._q is not None:
            try:
                return self._q.get_nowait()
            except Exception:
                return None
        if self.win:
            import msvcrt
            return msvcrt.getwch().lower() if msvcrt.kbhit() else None
        import select
        r, _, _ = select.select([sys.stdin], [], [], 0)
        return sys.stdin.read(1).lower() if r else None

    def close(self):
        if self._old is not None:
            import termios
            termios.tcsetattr(sys.stdin, termios.TCSADRAIN, self._old)


# ------------------------------------------------------------------ the Docker stack
def run(cmd, **kw):
    return subprocess.run(cmd, capture_output=True, text=True, **kw)


class Stack:
    def __init__(self, env):
        self.env = {**os.environ, **env}
        self.base = ["docker", "compose", "-p", PROJECT] + [x for f in FILES for x in ("-f", f)]

    def name(self, svc):
        return f"{PROJECT}-{svc}-1"

    def preflight(self):
        """[(check, ok, detail)]"""
        out = []
        r = run(["docker", "info", "--format", "{{.ServerVersion}}"])
        out.append(("Docker answers", r.returncode == 0, r.stdout.strip() or r.stderr.strip()[:120]))
        r = run(["docker", "image", "inspect", IMAGE, "--format", "{{.Created}}"])
        out.append((f"image {IMAGE} present (never built on stage)", r.returncode == 0, r.stdout.strip() or "missing"))
        out.append(("stage override present", os.path.exists(FILES[1]), FILES[1]))
        if os.name == "nt":
            free = shutil.disk_usage("C:\\").free / 1e9
            out.append((f"C: free >= {MIN_FREE_GB:.0f} GB", free >= MIN_FREE_GB, f"{free:.1f} GB"))
        return out

    def archive_out(self, dst):
        """Copy whatever the events volume holds (earlier archives) before `down -v` deletes it."""
        os.makedirs(dst, exist_ok=True)
        run(["docker", "run", "--rm", "-v", f"{PROJECT}_events:/events:ro", "-v", f"{os.path.abspath(dst)}:/out",
             "--entrypoint", "sh", IMAGE, "-c", "cp /events/*.jsonl /out/ 2>/dev/null; true"])

    def down(self):
        return run(self.base + ["down", "-v", "--remove-orphans"], env=self.env).returncode == 0

    def up(self):
        r = run(self.base + ["up", "-d"], env=self.env)
        return r.returncode == 0, (r.stdout + r.stderr)[-1500:]

    def read_events(self):
        r = run(["docker", "exec", self.name("server"), "cat", "/events/events.jsonl"])
        if r.returncode == 0:
            return r.stdout
        r = run(["docker", "run", "--rm", "-v", f"{PROJECT}_events:/events:ro", IMAGE, "cat", "/events/events.jsonl"])
        return r.stdout if r.returncode == 0 else ""

    def state(self, svc):
        """(running, oom_killed, exit_code) or None if the container does not exist."""
        r = run(["docker", "inspect", "-f", "{{.State.Running}} {{.State.OOMKilled}} {{.State.ExitCode}}", self.name(svc)])
        if r.returncode != 0:
            return None
        a, b, c = r.stdout.split()
        return a == "true", b == "true", int(c)

    def log_tail(self):
        r = run(["docker", "logs", "--tail", "300", self.name("server")])
        return r.stdout + r.stderr

    def kill(self, k):
        return run(["docker", "kill", self.name(f"client{k}")]).returncode == 0

    def start(self, k):
        return run(["docker", "start", self.name(f"client{k}")]).returncode == 0

    def copy_archives(self, dst):
        os.makedirs(dst, exist_ok=True)
        # the server validates and archives the run a moment after run_end: wait up to 30 s for that file
        for _ in range(60):
            r = run(["docker", "exec", self.name("server"), "sh", "-c", "ls /events/*.jsonl"])
            if r.returncode != 0 or any(not p.endswith("/events.jsonl") for p in r.stdout.split()):
                break
            time.sleep(0.5)
        r = run(["docker", "exec", self.name("server"), "sh", "-c", "ls /events/*.jsonl"])
        for p in r.stdout.split():
            run(["docker", "cp", f"{self.name('server')}:{p}", dst])
        if not r.stdout.strip():                # the server has exited: read the volume
            self.archive_out(dst)


class SimStack(Stack):
    """Offline rehearsal of the driver logic: plays an events file, fakes the containers (--simulate FILE)."""

    def __init__(self, env, path, step_s):
        super().__init__(env)
        self.evs = [line for line in open(path, encoding="utf-8").read().splitlines() if line.strip()]
        self.step_s, self.t0, self.down_k = step_s, None, set()

    def preflight(self):
        return [("simulation", True, "no Docker calls")]

    def archive_out(self, dst):
        pass

    def down(self):
        return True

    def up(self):
        self.t0 = time.time()
        return True, "simulated"

    def _n(self):
        return min(len(self.evs), int((time.time() - self.t0) / self.step_s)) if self.t0 else len(self.evs)

    def read_events(self):
        return "\n".join(self.evs[: self._n()]) + "\n"

    def state(self, svc):
        if svc == "server":
            return True, False, 0
        return (int(svc[-1]) not in self.down_k), False, 137 if int(svc[-1]) in self.down_k else 0

    def log_tail(self):
        return ""

    def kill(self, k):
        self.down_k.add(k)
        return True

    def start(self, k):
        self.down_k.discard(k)
        return True

    def copy_archives(self, dst):
        os.makedirs(dst, exist_ok=True)


# ------------------------------------------------------------------ helpers
def parse(text):
    out = []
    for line in text.splitlines():
        try:
            out.append(json.loads(line))
        except json.JSONDecodeError:
            pass                                        # a half-written last line
    return out


GLYPH = {"ok": "o", "crashed": "p", "absent": ".", "skipped": "-", "failed": "X"}


def good_kills(world, seed, victim, T):
    """Rounds n after which a kill shows the whole story: the victim trains in round n+1 (so it fails) and in n+3
    (kill rN, fail rN+1, restart, rN+2 fails at once, rejoin rN+3). None if there is no schedule table."""
    row = SCHEDULES.get(T, {}).get((world, seed))
    if row is None:
        return None
    tr = {t + 1 for t, c in enumerate(row[victim]) if c in "op"}
    return [n for n in range(1, T - 2) if n + 1 in tr and n + 3 in tr]


def victim_check(world, seed, victim, T, kill_after):
    """None if some good kill round >= kill_after exists in the schedule table, else the reason."""
    g = good_kills(world, seed, victim, T)
    if g is None:
        return f"no schedule table for {world}/s{seed} at T={T} (tables: T=12 X/QX/L x 100/416, T=40 X/QX x 100/416)"
    if not [n for n in g if n >= kill_after]:
        return f"client {victim} has no good kill round after round {kill_after} at {world}/s{seed}, T={T}"
    return None


def last_kill_round(world, seed, victim, T=12):
    """Last round after which a kill still shows a rejoin (see good_kills)."""
    g = good_kills(world, seed, victim, T)
    return max(g) if g else None


def mmss(s):
    s = max(0, int(round(s)))
    return f"{s // 60}:{s % 60:02d}"


def slot_plan(a):
    """Start time for the stage run, anchored on the rejoin (plan 5.3): kill at max(0:50, 2:30 - K) into the slot."""
    h, m = (int(x) for x in a.slot_start.split(":"))
    slot = dt.datetime.combine(dt.date.today(), dt.time(h, m))
    kill_at = max(50.0, 150.0 - a.K)
    start = slot + dt.timedelta(seconds=kill_at - (a.S + a.kill_after * a.round_s))
    say(f"slot {a.slot_start}; S={a.S:.0f} s launch->run_start, round {a.round_s:.0f} s, K={a.K:.0f} s kill->rejoin")
    say(f"kill at {mmss(kill_at)} into the slot, rejoin ~{mmss(kill_at + a.K)}")
    say(f"START THE DRIVER AT {start:%H:%M:%S}")


# ------------------------------------------------------------------ main loop
def start_telemetry():
    """telemetry.py (host sampler for the dashboard's hardware view) as a subprocess, if it exists. Never fatal."""
    if not os.path.exists(TELEMETRY):
        return None
    try:
        return subprocess.Popen([sys.executable, TELEMETRY, "--project", PROJECT, "--out", TELEMETRY_OUT],
                                stdin=subprocess.DEVNULL, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
    except OSError as e:
        say(f"telemetry not started: {e}")
        return None


def stop_telemetry(p):
    if p is None or p.poll() is not None:
        return
    p.terminate()
    try:
        p.wait(timeout=5)
    except subprocess.TimeoutExpired:
        p.kill()


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__.split("\n\n")[0])
    ap.add_argument("--seed", type=int, default=416)
    ap.add_argument("--world", default="X", choices=["X", "QX", "L"])
    ap.add_argument("--arms", default="COVER-clip", help="live arm (one; the baseline is a recording beside it)")
    ap.add_argument("--T", type=int, default=40, help="rounds (stage 16 Dec: 40; the old 12-round show: --T 12)")
    ap.add_argument("--eval-every", type=int, default=None, help="evaluation period (default 3 at T=12, else 1; the reference rule then evaluates even rounds + the last 4)")
    ap.add_argument("--kill-after", type=int, default=None,
                    help="the KILL cue opens after this round (default 2 at T=12, else 24)")
    ap.add_argument("--manual-cues", action="store_true", help="at T != 12: wait for k / r instead of the automatic kill")
    ap.add_argument("--timeout", type=float, default=40.0, help="COVER_FL_ROUND_TIMEOUT, from OP2")
    ap.add_argument("--victim", type=int, default=2, choices=range(5), metavar="K")
    ap.add_argument("--S", type=float, default=120.0, help="measured launch -> run_start time (s)")
    ap.add_argument("--K", type=float, default=100.0, help="measured kill -> first-ok time (s)")
    ap.add_argument("--round-s", type=float, default=25.0, help="measured time of a normal round (s)")
    ap.add_argument("--slot-start", metavar="HH:MM", help="print when to start the driver for this slot, then exit")
    ap.add_argument("--auto-cue", action="store_true", help="kill and restart without waiting for k / r")
    ap.add_argument("--cues-stdin", action="store_true", help="read the k / r cues as lines on stdin (the desktop console)")
    ap.add_argument("--no-kill", action="store_true", help="no cues (T-60 warm-up)")
    ap.add_argument("--attach", action="store_true", help="do not touch the stack; only follow it and give the cues")
    ap.add_argument("--replay", action="store_true", help="start only the dashboard (recordings, no training)")
    ap.add_argument("--simulate", metavar="EVENTS", help=argparse.SUPPRESS)
    ap.add_argument("--simulate-step", type=float, default=0.4, help=argparse.SUPPRESS)
    a = ap.parse_args(argv)
    if a.eval_every is None:
        a.eval_every = 3 if a.T == 12 else 1
    if a.kill_after is None:
        a.kill_after = KILL_AFTER if a.T == 12 else 24
    if a.T != 12 and not a.manual_cues:
        a.auto_cue = True                          # stage show (16 Dec): the driver kills and restarts client 2 itself
    if a.slot_start:
        slot_plan(a)
        return 0
    arms = [x for x in a.arms.split(",") if x]
    if len(arms) != 1:
        say("--arms takes the one live arm (plan D5: the baseline is a recording)")
        return 3
    arm = arms[0]
    env = {"COMPOSE_ARMS": arm, "COMPOSE_WORLD": a.world, "COMPOSE_SEED": str(a.seed), "COMPOSE_T": str(a.T),
           "COMPOSE_EVAL_EVERY": str(a.eval_every), "COMPOSE_PROFILE": "demo", "COVER_FL_ROUND_TIMEOUT": f"{a.timeout:g}",
           "DASHBOARD_PORT": "8501"}
    stack = SimStack(env, a.simulate, a.simulate_step) if a.simulate else Stack(env)
    stamp = dt.datetime.now().strftime("%Y%m%d-%H%M%S")
    out = os.path.join(HERE, "out", stamp)

    # ---- preflight (exit 3)
    problems = []
    for name, ok, detail in stack.preflight():
        say(f"  [{'ok' if ok else 'FAIL'}] {name}: {detail}")
        if not ok:
            problems.append(name)
    try:
        arm_hp.hp(a.world, arm)
    except KeyError as e:
        problems.append(str(e))
    if not a.no_kill and not a.replay:
        why = victim_check(a.world, a.seed, a.victim, a.T, a.kill_after)
        if why:
            problems.append(why)
        else:
            g = [n for n in good_kills(a.world, a.seed, a.victim, a.T) if n >= a.kill_after]
            say(f"  [ok] KILL cue opens after round {a.kill_after}; best moments to kill client {a.victim}: "
                f"right after round {', '.join(map(str, g))} (later still works, the rejoin just comes later)")
    if problems:
        say("PREFLIGHT FAILED: " + "; ".join(problems))
        return 3

    if a.replay:
        ok, msg = stack.up() if a.simulate else (run(stack.base + ["up", "-d", "dashboard"], env=stack.env).returncode == 0, "")
        say("dashboard up: open a fresh tab on http://127.0.0.1:8501 and press Ctrl+F5" if ok else f"FAILED: {msg}")
        return 0 if ok else 3

    t_launch = time.time()
    if not a.attach:
        say(f"saving old archives to {out}\\before")
        stack.archive_out(os.path.join(out, "before"))
        stack.down()
        ok, msg = stack.up()
        if not ok:
            say(msg)
            say("PREFLIGHT FAILED: docker compose up -d")
            return 3
        say("")
        say("stack up - open a fresh tab on http://127.0.0.1:8501 and press Ctrl+F5")
        say(f"arm {arm}, world {a.world}, seed {a.seed}, T {a.T}, eval every {a.eval_every}, timeout {a.timeout:g} s, victim client {a.victim}")

    tele = None if a.simulate else start_telemetry()
    if tele is not None:
        say(f"telemetry sampler started (pid {tele.pid}); it stops at DONE, DEAD or exit")
    keys = Keys(lines=a.cues_stdin)
    if not keys.ok and not (a.auto_cue or a.no_kill):
        say("no keyboard here (stdin is not a terminal): use --auto-cue, or kill/start the container by hand")
    killed_at = restarted_at = first_ok_at = None
    k_known = True                                 # False when --attach found the kill already done
    kill_round = restart_round = rejoin_round = None
    started_at, last_new, n_seen, printed = None, time.time(), 0, 0
    last_kill = last_kill_round(a.world, a.seed, a.victim, a.T)
    failed_rounds, cue, gone = [], None, set()
    last_log_check, evs = 0.0, []
    recovered = not a.attach                       # --attach: work out once what already happened to the victim

    def dead(reason):
        banner(f"DEAD: {reason}")
        say("say: \"we switch to the recorded run from this laptop\" -> rung 2 (tab on 127.0.0.1:8502)")
        say(f"the stack is left up; follow it again with: py code\\fl\\docker\\demo_driver.py --attach --seed {a.seed}")
        return 2

    try:
        while True:
            now = time.time()
            evs = parse(stack.read_events())
            if len(evs) > n_seen:
                n_seen, last_new = len(evs), now
            starts = [i for i, e in enumerate(evs) if e.get("type") == "run_start" and e["config"]["arm"] == arm]
            if starts and started_at is None:
                started_at = now
                if not a.attach:
                    say(f"run_start after {now - t_launch:.0f} s (S)  <- note this for --S")
            mine = evs[starts[-1]:] if starts else []
            rounds = [e for e in mine if e.get("type") == "round"]
            end = next((e for e in mine if e.get("type") == "run_end"), None)

            if not recovered and starts:
                # After a driver crash the victim may already be dead, restarted or back: never cue a second kill.
                # Times are unknown here, so K is not reported for this run.
                recovered = True
                vs = [e["clients"][a.victim]["status"] for e in rounds]
                st_v = stack.state(f"client{a.victim}")
                running = st_v is None or st_v[0]
                if "failed" in vs or not running:
                    killed_at, k_known = now, False
                    kill_round = vs.index("failed") if "failed" in vs else len(rounds)
                    if running:
                        restarted_at, restart_round = now, None
                    say(f"attach: client {a.victim} was already killed (after round {kill_round}); "
                        + ("it has been restarted" if running else "it is down: RESTART follows at its first failed round"))

            for e in rounds[printed:]:                     # one line per new round
                c = e["clients"][a.victim]["status"]
                line = " ".join(GLYPH.get(x["status"], "?") for x in e["clients"])
                xe = f"  xent {e['eval']['xent']:.3f}" if e.get("eval") else ""
                say(f"round {e['round']:2d}/{a.T}  [{line}]  client {a.victim}: {c}{xe}")
                if c == "failed" and killed_at:
                    failed_rounds.append(e["round"])
                if killed_at and restarted_at and failed_rounds and rejoin_round is None and c in ("ok", "crashed"):
                    rejoin_round, first_ok_at = e["round"], now
                    say(f"    client {a.victim} REJOINED in round {e['round']}"
                        + (f"  (K = {first_ok_at - killed_at:.0f} s kill->rejoin)" if k_known else ""))
                for k, x in enumerate(e["clients"]):          # unplanned exits of the other clients
                    if k == a.victim:
                        continue
                    s = stack.state(f"client{k}")
                    if s is not None and not s[0] and k not in gone:
                        gone.add(k)
                        banner(f"UNPLANNED EXIT: client {k} (OOMKilled={s[1]}, exit {s[2]})")
                        say(f"recover: docker start {stack.name(f'client{k}')}   say: \"a real dropout; it rejoins\"")
                printed += 1

            # ---- cues
            if not a.no_kill:
                if killed_at is None and len(rounds) >= a.kill_after and cue != "k":
                    cue = "k"
                    keys.drain()
                    banner("KILL NOW  - press k" if not a.auto_cue else "KILL NOW  (auto)")
                    if last_kill and len(rounds) > last_kill:
                        say(f"(late: after round {last_kill} the rejoin may not show before the run ends)")
                if cue == "k" and (a.auto_cue or keys.get() == "k"):
                    if stack.kill(a.victim):
                        killed_at, kill_round, cue = time.time(), len(rounds), None
                        say(f"killed client {a.victim} after round {kill_round}")
                    else:
                        say(f"docker kill failed: run it by hand: docker kill {stack.name(f'client{a.victim}')}")
                if killed_at and restarted_at is None and failed_rounds and cue != "r":
                    cue = "r"
                    keys.drain()
                    banner("RESTART NOW  - press r" if not a.auto_cue else "RESTART NOW  (auto)")
                if cue == "r" and (a.auto_cue or keys.get() == "r"):
                    if stack.start(a.victim):
                        restarted_at, restart_round, cue = time.time(), len(rounds), None
                        say(f"restarted client {a.victim} after round {restart_round}; next round fails at once, "
                            "the one after is the rejoin")
                    else:
                        say(f"docker start failed: run it by hand: docker start {stack.name(f'client{a.victim}')}")

            # ---- end and watchdog
            if end is not None:
                if not end.get("ok"):
                    return dead("run_end with ok=false")
                break
            if started_at is None and now - t_launch > 1.5 * a.S and not a.attach:
                return dead(f"no run_start within 1.5 x S = {1.5 * a.S:.0f} s")
            if started_at is not None and now - last_new > 2 * a.timeout + 60:
                return dead(f"no new event for {now - last_new:.0f} s (limit 2 x timeout + 60)")
            if now - last_log_check > 5:
                last_log_check = now
                if "Traceback" in stack.log_tail():
                    return dead("Traceback in the server log (docker logs coverdemo-server-1)")
                s = stack.state("server")
                if s is not None and not s[0]:
                    return dead(f"server container exited (code {s[2]}) before run_end")
            time.sleep(0.5)
    except KeyboardInterrupt:
        say("")
        say(f"stopped by Ctrl+C; the stack is left up. Follow it again: py code\\fl\\docker\\demo_driver.py --attach --seed {a.seed}")
        return 130
    finally:
        keys.close()
        stop_telemetry(tele)

    # ---- DONE
    # the last evaluation, as the dashboard compares it (run_end's summary averages the last 4 evaluations,
    # which with eval every 3 reaches back to round 3, just after the kill)
    ev = next((e for e in reversed(evs) if e.get("type") == "round" and e.get("eval")), {})
    s, nan = ev.get("eval", {}), float("nan")
    banner("DONE")
    say(f"{arm}, round {ev.get('round', '?')}: xent {s.get('xent', nan):.4f}, weak {s.get('weak', nan):.4f}, worst {s.get('worst', nan):.4f}")
    if not a.no_kill:
        say(f"client {a.victim}: killed after round {kill_round}, failed in rounds {failed_rounds}, rejoined in round {rejoin_round}"
            + (f", K = {first_ok_at - killed_at:.0f} s" if first_ok_at and k_known else ""))
    stack.copy_archives(out)
    with open(os.path.join(out, "events_raw.jsonl"), "w", encoding="utf-8") as f:
        f.writelines(json.dumps(e) + "\n" for e in evs)
    with open(os.path.join(out, "driver.json"), "w", encoding="utf-8") as f:
        json.dump(dict(arm=arm, world=a.world, seed=a.seed, T=a.T, timeout=a.timeout, victim=a.victim,
                       S=None if a.attach else started_at and round(started_at - t_launch, 1), kill_round=kill_round, failed_rounds=failed_rounds,
                       restart_round=restart_round, rejoin_round=rejoin_round,
                       K=first_ok_at and killed_at and k_known and round(first_ok_at - killed_at, 1) or None), f, indent=1)
    say(f"saved to {out}   (the stack stays up; the dashboard keeps showing the run)")
    return 0


if __name__ == "__main__":
    sys.exit(main())
