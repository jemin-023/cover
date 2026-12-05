"""D6: wall-clock model of one round under four straggler policies, using the harness budgets and the measured T4 fp16 step times.
MODEL (an accounting identity, not a theorem; inputs are assumptions stated here):
  * Device k's compute speed is implied by its budget: in one deadline D it can run TAU_k top-only steps
    (k = 3, 4) or TAU_k full-depth steps (k = 0, 1, 2). Speed in full-depth steps per D: b_k = TAU_k * c_k,
    c_k = 1 for k <= 2 and c_k = 0.7035 (top/full FLOP ratio, fedlora.C_RATIO_MACS) for k >= 3.
  * D is calibrated so that client 0 (40 full steps) runs at T4 fp16 speed: D = 40 * 89.8 ms = 3.59 s (bench_cost.jsonl).
  * Upload time = bytes / bandwidth; full-depth report 1.475 MB, top-only 0.246 MB (research/d4/cost_model.out).
    Download and server time are ignored (the same for every policy).
Policies (E = local full-depth steps a client must finish):
  WAIT-E  : every present client runs E full-depth steps; the round ends when the slowest finishes.
  DROP-E  : deadline D; clients that cannot finish E full-depth steps by D are dropped (deployed FedAvg practice).
  TOP     : variable work at D; weak clients train the top 2 layers (FedNova-clip / FedAvg-n in this repo).
  COVER   : variable work at D; weak clients run floor(c_k*TAU_k + u) full-depth steps.
Run: py -3 -I b3_wallclock.py"""
import numpy as np
TAU = np.array([40, 20, 10, 4, 2]); C = np.array([1, 1, 1, 0.7035, 0.7035])
DOM = ["news", "wiki", "dialog", "legal", "code"]
b = TAU * C                                   # full-depth steps per deadline
MS_FULL = 89.8e-3; D = 40 * MS_FULL
UP_FULL, UP_TOP = 1.475, 0.246                # MB
print("implied speed (full-depth steps per D):", np.round(b, 2), " fastest/slowest = %.1fx" % (b[0] / b[-1]), " D = %.2f s" % D)
def row(name, t_round, who, steps, depth_full, up_mb, bw):
    up = max(up_mb[k] / bw for k in who) if who else 0
    tot = t_round + up
    cov = [DOM[k] for k in who if depth_full[k]]
    top = [DOM[k] for k in who if not depth_full[k]]
    print(f"  {name:10s} round {tot:7.2f} s ({tot / (D + UP_FULL / bw):5.2f}x COVER)  reporters {len(who)}  "
          f"full-depth domains {cov}  top-only domains {top}  steps {np.round(steps, 2)}")
for bw in (100.0, 10.0, 1.0):                 # MB/s ~ 800, 80, 8 Mbit/s
    print(f"\nuplink {bw:g} MB/s (= {8 * bw:g} Mbit/s)")
    allk = list(range(5))
    for E in (40, 10, 2, 1):
        t = E / b.min() * D
        row(f"WAIT-{E}", t, allk, np.full(5, E), [True] * 5, [UP_FULL] * 5, bw)
    for E in (40, 10, 2, 1):
        who = [k for k in allk if b[k] >= E]
        row(f"DROP-{E}", D, who, np.where(b >= E, E, 0), [True] * 5, [UP_FULL] * 5, bw)
    row("TOP", D, allk, TAU, [True] * 3 + [False] * 2, [UP_FULL] * 3 + [UP_TOP] * 2, bw)
    row("COVER", D, allk, b, [True] * 5, [UP_FULL] * 5, bw)
print("\nNotes: DROP-E with E > 1.41 loses the code domain at full depth; with E > 2.81 it also loses legal. WAIT-E pays"
      "\n  E / 1.41 deadlines per round. COVER's extra cost vs TOP is the weak uplink: (1.475 - 0.246) MB per weak report.")

# ---- Part 2: per-client uplinks drawn from the literature range (d5_d6_cost_wallclock.md: LogUniform[1, 100] Mbit/s,
# independent of compute; FedScale/MobiPerf range). Variable-work policies fill the deadline D with compute, so a client's
# round time is D + upload_k / bw_k; the round ends at the slowest client. Two deadlines: D = 3.59 s (strong client = T4)
# and D = 60 s (phone-class rounds; Gboard rounds take minutes). 100k draws, seed 0.
rng = np.random.default_rng(0)
N = 100_000
bw = 10 ** rng.uniform(0, 2, size=(N, 5)) / 8          # MB/s
upTOP = np.array([UP_FULL] * 3 + [UP_TOP] * 2); upCOV = np.full(5, UP_FULL)
print("\nPart 2: uplinks LogUniform[1,100] Mbit/s per client; ratio of round time COVER / TOP (variable work at deadline D)")
for Dd in (D, 60.0):
    tT = (Dd + upTOP / bw).max(1); tC = (Dd + upCOV / bw).max(1)
    r = tC / tT
    print(f"  D = {Dd:5.2f} s: median ratio {np.median(r):.3f}, 90th pct {np.percentile(r, 90):.3f}, max {r.max():.3f};"
          f" P(ratio > 1.10) = {(r > 1.10).mean():.3f}; mean upload share of COVER round {np.mean(1 - Dd / tC):.3f}")
# worst case: weak devices also have the slowest links (weak = 1 Mbit/s, strong = 100 Mbit/s)
bwc = np.array([100, 100, 100, 1, 1]) / 8
for Dd in (D, 60.0):
    tT = (Dd + upTOP / bwc).max(); tC = (Dd + upCOV / bwc).max()
    print(f"  correlated worst case (weak on 1 Mbit/s), D = {Dd:5.2f} s: TOP {tT:.2f} s, COVER {tC:.2f} s, ratio {tC / tT:.2f}")
