"""lm13_run.py - LM13-P2 launcher: four stronger baselines (FedProx, FedAdam, MIFA, trimmed mean) on GPT-2 small, D7 of the workstream-B
report (prereg code/results/lm/prereg_lm13_p2.md). Edits NO frozen file: it imports the frozen LM10 modules (fedlora, dc_arms, fedlora_dc)
and patches module globals in memory inside apply_patch() (the way lm12_run.py patches WAIT-E).  Rows are fedlora_dc.run_ref rows
(plain + "+PP2"), so analyze_lm10 / analyze_lm11 helpers read them.

  python code/lm/lm13_run.py selftest                          CPU-only, small (cached gpt2 weights; ~11 min, 1.9 GB peak; LM13_SKIP_MODEL=1 skips the model-level half, 3 s)
  python code/lm/lm13_run.py grid                              the tuning grid and the run counts
  python code/lm/lm13_run.py tune   --tag lm13p2t --node t [--workers N --worker i]      seeds 236 237, world X, every config
  python code/lm/lm13_run.py select --tag lm13p2t --out code/results/lm/lm13p2_selection.json
  python code/lm/lm13_run.py final  --tag lm13p2f --sel code/results/lm/lm13p2_selection.json --worlds X --seeds 238..257 --node f
  python code/lm/lm13_run.py run    --tag T --worlds X --arms A.. --seeds S.. --hps e,b [--lr0 x] [--node n]    one config (any arm name)

Arm names (all parse through dc_arms.Arm as the "FedAvg-n" twin, then name / kind are restored; every other name parses as before,
proved by `selftest`):  FedProx-mu<mu>   FedAdam-tau<tau>   MIFA   TrimMean.
Common to all four: FedAvg-n local training and reporting (alloc "FedAvg-n": client k runs its tier's tau_k steps on layers >= LOWEST[k],
weak clients keep their top-only short budgets; a mid-round crash DISCARDS the client, as FedAvg-n; raw delta d_k = theta_k_local - theta_global),
local lr lr_t = lr0 / (1 + t / decay) (lr0 is a CLI argument, prereg value 0.02 = the LM12-A FedAvg-n pick), w_k = N_FRAC_k / sum_{j in R_l} N_FRAC_j
(n-weights among the reporters R_l of layer l), per-layer ("block") aggregation like the frozen server_round, a layer with no reporter is not updated.
Formulas (theta = LoRA B blocks, layer l, d_k = raw delta of client k, R_l = reporters of layer l, round t):
  FedProx   local step  w <- w - lr (g + mu (w - theta_global)), g = minibatch gradient (loss scale divided out), simultaneous update
            (the prox term uses the pre-step w); server = frozen FedAvg-n step, theta += sum_k w_k d_k  (hp (1.0, 0.0)).  mu = 0 -> FedAvg-n bitwise.
  FedAdam   Delta = sum_{k in R_l} w_k d_k (the FedAvg-n aggregate = -pseudo-gradient);  m <- b1 m + (1-b1) Delta;  v <- b2 v + (1-b2) Delta^2;
            theta += eta m / (sqrt(v) + tau).  Reddi et al. Alg. 2 (no bias correction), m_{-1} = 0, v_{-1} = tau^2 (>= tau^2 as the paper requires),
            b2 = ADAM["beta2"] = 0.99 fixed, hp = (eta, b1) with b1 = 0.9; m, v of a layer move only in rounds in which the layer has a reporter.
  MIFA      the server stores the latest raw delta of every client and layer it has ever reported (zero before its first report);
            every round (also with no reporter) theta += sum_{k in E_l} p_k s_k,l, E_l = clients that can train layer l (LOWEST[k] <= l),
            p_k = N_FRAC_k / sum_{j in E_l} N_FRAC_j (n-weights, not Gu et al.'s uniform 1/N: the repo's FedAvg-n convention; with every
            eligible client reporting it equals FedAvg-n bitwise), s_k,l = stored delta (stale for a non-reporter).  Then the same server step
            options (hp = (eta_s, beta), heavy ball as the frozen code), no staleness cap, no step normalisation.
  TrimMean  per layer and coordinate over the R_l reporters: sort the |R_l| values, drop the smallest and the largest, UNWEIGHTED mean of the
            rest, when |R_l| >= 3 (3 reporters = coordinate-wise median); when |R_l| <= 2 the plain unweighted coordinate-wise mean (1 reporter:
            its delta).  Local training and reporting as FedAvg-n; server step (eta_s, 0) as FedAvg-n.
"""
import hashlib
import json
import os
import sys
import time

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import numpy as np                      # noqa: E402
import torch                            # noqa: E402
import fedlora as FL                    # noqa: E402
import dc_arms as DC                    # noqa: E402
import fedlora_dc as FD                 # noqa: E402

L, K = FL.L, FL.K
_ORIG_INIT = DC.Arm.__init__
_ORIG_SR = DC.server_round
_ORIG_LOCAL = FL.Fed.local

ADAM = dict(beta2=0.99)                 # FedAdam second-moment decay (the selftest sets 1.0 for its identity limit)
PROX = dict(on=False, mu=0.0)           # set by run_one() for FedProx runs, read by the patched Fed.local
BASE_LR0 = 0.02                         # prereg: the LM12-A FedAvg-n pick (X and QX); a CLI argument
TUNE_SEEDS = (236, 237)
FINAL_SEEDS = tuple(range(238, 258))
QX_SEEDS = tuple(range(238, 243))
FAIL = 10.0


# ---------------------------------------------------------------- grid
def _g(x):
    return f"{x:g}"


FAMILIES = ("FedProx", "FedAdam", "MIFA", "TrimMean")
GRID = ([("FedProx", f"FedProx-mu{_g(mu)}", (1.0, 0.0)) for mu in (0.01, 0.1)]
        + [("FedAdam", f"FedAdam-tau{_g(tau)}", (eta, 0.9)) for tau in (0.001, 0.01) for eta in (0.01, 0.03, 0.1)]
        + [("MIFA", "MIFA", (es, 0.0)) for es in (0.3, 1.0)]
        + [("TrimMean", "TrimMean", (es, 0.0)) for es in (1.0, 3.1623)])


def order_key(fam, arm, hp):
    """tie-break order of the selection rule: smaller mu, smaller eta (then smaller tau), smaller eta_s."""
    if fam == "FedProx":
        return (parse_name(arm)[1]["mu"],)
    if fam == "FedAdam":
        return (hp[0], parse_name(arm)[1]["tau"])
    return (hp[0],)


def cfg_id(arm, hp):
    return f"{arm}|{hp[0]:g}|{hp[1]:g}"


def count_runs():
    n_cfg = len(GRID)
    return dict(configs=n_cfg, tune=n_cfg * len(TUNE_SEEDS), final_X=len(FAMILIES) * len(FINAL_SEEDS),
                final_QX=len(FAMILIES) * len(QX_SEEDS))


# ---------------------------------------------------------------- arm names
def parse_name(name):
    """(kind, params) of a LM13 arm name, or (None, {}) for every other name."""
    if name.startswith("FedProx-mu"):
        mu = float(name[len("FedProx-mu"):])
        assert mu >= 0.0, name
        return "fedprox", dict(mu=mu)
    if name.startswith("FedAdam-tau"):
        tau = float(name[len("FedAdam-tau"):])
        assert tau > 0.0, name
        return "fedadam", dict(tau=tau)
    if name == "MIFA":
        return "mifa", {}
    if name == "TrimMean":
        return "trimmean", {}
    return None, {}


def _patched_init(self, name):
    kind, par = parse_name(name)
    if kind is None:
        _ORIG_INIT(self, name)
        return
    _ORIG_INIT(self, "FedAvg-n")                      # FedAvg-n twin: alloc_arm "FedAvg-n", naive (crashed clients dropped), no z, no clip
    assert self.naive and not self.needs_z and not self.sg and not self.clip
    self.name = name
    self.kind = kind
    self.__dict__.update(par)
    self.state = {}                                   # per-run server state (one Arm per run): Adam m/v, MIFA memory


# ---------------------------------------------------------------- FedProx local solver
def _local_prox(self, theta, data, steps, lowest, lr, rng, ckpt=False):
    """fedlora.Fed.local with the proximal term (same RNG draws, same op order; the prox op is skipped when mu == 0, so mu = 0 is bitwise
    fedlora.Fed.local): w <- w - lr/LS g, then w <- w - lr mu (w_before - theta_global) (simultaneous update)."""
    if not PROX["on"]:
        return _ORIG_LOCAL(self, theta, data, steps, lowest, lr, rng, ckpt=ckpt)
    mu = PROX["mu"]
    self.set(theta)
    tr = [b for l in range(lowest, L) for b in self.B[l]]
    ref = [theta[l][j] for l in range(lowest, L) for j in range(len(self.B[l]))]
    for b in tr:
        b.requires_grad_(True)
    FL.set_checkpointing(self, ckpt)
    for _ in range(steps):
        idx = rng.integers(0, len(data), FL.BATCH)
        gs = torch.autograd.grad(self.loss(self.ids(data[idx])), tr)
        with torch.no_grad():
            for b, g, r0 in zip(tr, gs, ref):
                pr = (b - r0) if mu != 0.0 else None
                b.sub_(g, alpha=lr / FL.LOSS_SCALE)
                if pr is not None:
                    b.sub_(pr, alpha=lr * mu)
    FL.set_checkpointing(self, False)
    for b in tr:
        b.requires_grad_(False)
    raw = {l: [b.detach() - v for b, v in zip(self.B[l], theta[l])] for l in range(lowest, L)}
    rep = {l: [-d / (lr * steps) for d in raw[l]] for l in raw}
    return rep, raw


# ---------------------------------------------------------------- server rules
def _w(ks):
    return FL.N_FRAC[ks] / FL.N_FRAC[ks].sum()


def _nmean(raws, ks, l):
    """FedAvg-n aggregate of layer l over reporters ks (frozen expression)."""
    w = _w(ks)
    return [sum(float(wi) * raws[k][l][j] for wi, k in zip(w, ks)) for j in range(3)]


def _heavy_ball(theta, buf, l, delta, hp):
    eta_s, beta = hp
    plain = eta_s == 1.0 and beta == 0.0
    for j in range(3):
        if plain:
            theta[l][j] += delta[j]
        else:
            buf[l][j].copy_(beta * buf[l][j] + delta[j])
            theta[l][j] += eta_s * buf[l][j]


def _adam_layer(arm, theta, l, delta, hp):
    eta, b1 = hp
    b2, tau = ADAM["beta2"], arm.tau
    m = arm.state.setdefault("m", {}).get(l)
    if m is None:
        m = arm.state["m"][l] = [torch.zeros_like(d) for d in delta]
        arm.state.setdefault("v", {})[l] = [torch.full_like(d, tau * tau) for d in delta]
    v = arm.state["v"][l]
    for j in range(3):
        m[j].mul_(b1).add_(delta[j], alpha=1 - b1)
        v[j].mul_(b2).addcmul_(delta[j], delta[j], value=1 - b2)
        theta[l][j] += eta * m[j] / (v[j].sqrt() + tau)


def trim_mean_layer(raws, ks, l):
    """coordinate-wise trimmed mean (trim 1 per side when >= 3 reporters, else plain mean), unweighted."""
    out = []
    for j in range(3):
        st = torch.stack([raws[k][l][j] for k in ks])
        if len(ks) >= 3:
            st = st.sort(0).values[1:-1]
        out.append(st.mean(0))
    return out


def server_round_ext(arm, st, theta, buf, reps, zs, s2s, lr, t, hp, tau_eff, raws=None):
    """dc_arms.server_round for every arm without a LM13 kind (delegated unchanged) and for FedProx (= the frozen FedAvg-n step)."""
    kind = getattr(arm, "kind", None)
    if kind is None or kind == "fedprox":
        return _ORIG_SR(arm, st, theta, buf, reps, zs, s2s, lr, t, hp, tau_eff, raws=raws)
    assert st is None, "LM13 arms have no DC/DQ state"
    if kind == "mifa":
        mem = arm.state.setdefault("mem", {})                          # {k: {l: [3 tensors]}}
        for k in raws:
            for l in raws[k]:
                mem.setdefault(k, {})[l] = [v.detach().clone() for v in raws[k][l]]
        for l in range(L):
            elig = [k for k in range(K) if FL.LOWEST[k] <= l]
            if not any(l in mem.get(k, {}) for k in elig):
                continue
            w = _w(elig)
            ref = next(mem[k][l] for k in elig if l in mem.get(k, {}))
            zero = [torch.zeros_like(v) for v in ref]
            delta = [sum(float(wi) * (mem[k][l] if l in mem.get(k, {}) else zero)[j] for wi, k in zip(w, elig)) for j in range(3)]
            _heavy_ball(theta, buf, l, delta, hp)
        return
    for l in range(L):
        ks = [k for k in reps if l in reps[k]]
        if not ks:
            continue
        if kind == "fedadam":
            _adam_layer(arm, theta, l, _nmean(raws, ks, l), hp)
        elif kind == "trimmean":
            _heavy_ball(theta, buf, l, trim_mean_layer(raws, ks, l), hp)
        else:
            raise AssertionError(kind)


def apply_patch():
    DC.Arm.__init__ = _patched_init
    DC.server_round = server_round_ext
    FL.Fed.local = _local_prox


def remove_patch():
    DC.Arm.__init__ = _ORIG_INIT
    DC.server_round = _ORIG_SR
    FL.Fed.local = _ORIG_LOCAL
    PROX.update(on=False, mu=0.0)


def run_one(fed, pools, world, arm, seed, hp, T, lr0, decay):
    kind, par = parse_name(arm)
    PROX.update(on=kind == "fedprox", mu=par.get("mu", 0.0))
    try:
        return FD.run_ref(fed, pools, world, arm, seed, hp, T, lr0, decay)
    finally:
        PROX.update(on=False, mu=0.0)


# ---------------------------------------------------------------- selftest
class Rng:
    def __init__(self, s):
        self.g = torch.Generator().manual_seed(s)

    def t(self, *shape):
        return torch.randn(*shape, generator=self.g)


def synth_round(rg, parts, shape=(5, 3)):
    """parts: {k: [layers]}; returns reps (unused by LM13 rules), raws {k: {l: [3 tensors]}}"""
    raws = {k: {l: [rg.t(*shape) * 0.01 for _ in range(3)] for l in ls} for k, ls in parts.items()}
    return raws, {k: {l: [-v for v in raws[k][l]] for l in raws[k]} for k in raws}


def parts_full(ks=range(K)):
    return {k: list(range(FL.LOWEST[k], L)) for k in ks}


def new_state(shape=(5, 3)):
    return [[torch.zeros(*shape) for _ in range(3)] for _ in range(L)], [[torch.zeros(*shape) for _ in range(3)] for _ in range(L)]


def srv(arm, theta, buf, raws, reps, hp, t=0):
    return DC.server_round(arm, None, theta, buf, reps, {}, {}, 0.1, t, hp, 15.2, raws=raws)


def same(a, b):
    return all(torch.equal(x, y) for la, lb in zip(a, b) for x, y in zip(la, lb))


def maxdiff(a, b):
    return max(float((x - y).abs().max()) for la, lb in zip(a, b) for x, y in zip(la, lb))


def check_patch():
    """every non-LM13 name parses identically with and without the patch; LM13 names parse to the FedAvg-n twin plus kind/params."""
    names = ["FedNova", "FedNova-clip", "COVER", "COVER-clip", "FedAvg-n", "top-same", "NoWeak", "NoWeak-clip", "COVER-rtr2-r0-clip",
             "FedNova-rtr2-r0-clip", "NoWeak-rtr2-r0-clip", "COVER-tr2-clip", "COVER-tr2-wu5-clip", "COVER-ckpt", "EBDFC-k0.4-clip",
             "EBDFC-k0.4-s0.5-clip", "EBDFC-k0.4-dq-tz-clip", "COVER-dq-tz-clip", "COVER-dq-tz-cap2-shat-clip", "full-same", "MIFAx", "TrimMeanx"]
    n_ok = 0
    for n in names:
        res = []
        for patched in (False, True):
            remove_patch()
            if patched:
                apply_patch()
            try:
                res.append(repr(DC.Arm(n).__dict__.copy()))
            except AssertionError:
                res.append("assert")
            except Exception as e:
                res.append(repr(("exc", type(e).__name__)))
        assert res[0] == res[1], f"patch changes the parse of {n}"
        n_ok += 1
    apply_patch()
    twin = DC.Arm("FedAvg-n").__dict__.copy()
    for n, kind in [("FedProx-mu0", "fedprox"), ("FedProx-mu0.1", "fedprox"), ("FedAdam-tau0.001", "fedadam"), ("MIFA", "mifa"), ("TrimMean", "trimmean")]:
        d = DC.Arm(n).__dict__.copy()
        assert d.pop("kind") == kind and d.pop("name") == n and d.pop("state") == {}
        d.pop("mu", None), d.pop("tau", None)
        twin2 = {k: v for k, v in twin.items() if k != "name"}
        d.pop("name", None)
        assert repr(d) == repr(twin2), f"{n} differs from the FedAvg-n twin beyond name/kind/params"
        assert FL.alloc(DC.Arm(n).alloc_arm, 3, 1, np.zeros((3, K))) == FL.alloc("FedAvg-n", 3, 1, np.zeros((3, K)))
    remove_patch()
    print(f"selftest ok [patch]: {n_ok} other arm names parse identically with and without the patch; 5 LM13 names = FedAvg-n twin + kind/params")


def check_dispatch():
    """for non-LM13 arms the patched server_round is the frozen one, bitwise (synthetic reports, partial participation)."""
    rg = Rng(0)
    for name in ("FedAvg-n", "COVER-clip", "FedNova-clip", "NoWeak-rtr2-r0-clip", "COVER-rtr2-r0-clip"):
        for hp in ((1.0, 0.0), (0.3, 0.5)):
            res = []
            for patched in (False, True):
                remove_patch()
                if patched:
                    apply_patch()
                arm = DC.Arm(name)
                th, bf = new_state()
                g = Rng(5)
                for t in range(4):
                    raws, reps = synth_round(g, parts_full([0, 2, 3] if t % 2 else [0, 1, 2, 3, 4]))
                    srv(arm, th, bf, raws, reps, hp, t)
                res.append(th)
            assert same(res[0], res[1]), (name, hp)
    remove_patch()
    print("selftest ok [dispatch]: COVER-clip / FedNova-clip / NoWeak / COVER-rtr2-r0-clip / FedAvg-n server steps bitwise identical with and without the patch")


def check_adam():
    """(b) identity limit: beta1 = 0, beta2 = 1, tau = 0.5, eta = 1 gives m = Delta, v = tau^2, step = Delta / (tau + tau) = Delta = FedAvg-n,
    bitwise, over 5 rounds with partial participation; general formula vs an independent numpy reference."""
    apply_patch()
    keep = ADAM["beta2"]
    try:
        ADAM["beta2"] = 1.0
        th_a, bf_a = new_state()
        th_n, bf_n = new_state()
        aa, an = DC.Arm("FedAdam-tau0.5"), DC.Arm("FedAvg-n")
        for t in range(5):
            raws, reps = synth_round(Rng(10 + t), parts_full([0, 1, 2, 3, 4] if t % 2 == 0 else [0, 2, 4]))
            srv(aa, th_a, bf_a, raws, reps, (1.0, 0.0), t)
            srv(an, th_n, bf_n, raws, reps, (1.0, 0.0), t)
        assert same(th_a, th_n), "FedAdam identity limit differs from FedAvg-n"
        # general formula
        ADAM["beta2"] = b2 = 0.9
        eta, b1, tau = 0.07, 0.8, 0.02
        arm = DC.Arm(f"FedAdam-tau{tau}")
        th, bf = new_state()
        ref = {l: [np.zeros((5, 3), np.float64) for _ in range(3)] for l in range(L)}
        m = {l: [np.zeros((5, 3)) for _ in range(3)] for l in range(L)}
        v = {l: [np.full((5, 3), tau * tau) for _ in range(3)] for l in range(L)}
        for t in range(6):
            ks_all = [0, 1, 2, 3, 4] if t % 3 == 0 else ([1, 3] if t % 3 == 1 else [0, 4])
            raws, reps = synth_round(Rng(30 + t), parts_full(ks_all))
            srv(arm, th, bf, raws, reps, (eta, b1), t)
            for l in range(L):
                ks = [k for k in ks_all if l in raws[k]]
                if not ks:
                    continue
                w = FL.N_FRAC[ks] / FL.N_FRAC[ks].sum()
                for j in range(3):
                    d = sum(float(wi) * raws[k][l][j].double().numpy() for wi, k in zip(w, ks))
                    m[l][j] = b1 * m[l][j] + (1 - b1) * d
                    v[l][j] = b2 * v[l][j] + (1 - b2) * d * d
                    ref[l][j] = ref[l][j] + eta * m[l][j] / (np.sqrt(v[l][j]) + tau)
        err = max(float(np.abs(th[l][j].double().numpy() - ref[l][j]).max()) for l in range(L) for j in range(3))
        scale = max(float(np.abs(ref[l][j]).max()) for l in range(L) for j in range(3))
        assert err <= 1e-5 * max(scale, 1e-12) + 1e-9, (err, scale)
    finally:
        ADAM["beta2"] = keep
        remove_patch()
    print(f"selftest ok [FedAdam]: identity limit (b1 0, b2 1, tau 0.5, eta 1) == FedAvg-n BITWISE over 5 rounds; general formula vs numpy "
          f"reference max err {err:.2e} (scale {scale:.2e})")


def check_mifa():
    """(c) all eligible clients report every round -> MIFA == FedAvg-n bitwise; with absences: stale memory, zero before first report,
    weights renormalised over the clients that can train the layer; vs an independent numpy reference."""
    apply_patch()
    try:
        for hp in ((1.0, 0.0), (0.3, 0.5)):
            th_m, bf_m = new_state()
            th_n, bf_n = new_state()
            am, an = DC.Arm("MIFA"), DC.Arm("FedAvg-n")
            for t in range(4):
                raws, reps = synth_round(Rng(50 + t), parts_full())
                srv(am, th_m, bf_m, raws, reps, hp, t)
                srv(an, th_n, bf_n, raws, reps, hp, t)
            assert same(th_m, th_n), f"MIFA with full participation differs from FedAvg-n (hp {hp})"
        arm = DC.Arm("MIFA")
        th, bf = new_state()
        mem = {}
        ref = {l: [np.zeros((5, 3)) for _ in range(3)] for l in range(L)}
        script = [[0, 1], [2], [], [0, 3, 4], [1]]
        for t, ks_all in enumerate(script):
            raws, reps = synth_round(Rng(70 + t), parts_full(ks_all))
            srv(arm, th, bf, raws, reps, (1.0, 0.0), t)
            for k in ks_all:
                for l in raws[k]:
                    mem[(k, l)] = [x.double().numpy() for x in raws[k][l]]
            for l in range(L):
                elig = [k for k in range(K) if FL.LOWEST[k] <= l]
                w = FL.N_FRAC[elig] / FL.N_FRAC[elig].sum()
                for j in range(3):
                    ref[l][j] = ref[l][j] + sum(float(wi) * mem.get((k, l), [np.zeros((5, 3))] * 3)[j] for wi, k in zip(w, elig))
        err = max(float(np.abs(th[l][j].double().numpy() - ref[l][j]).max()) for l in range(L) for j in range(3))
        scale = max(float(np.abs(ref[l][j]).max()) for l in range(L) for j in range(3))
        assert err <= 1e-5 * scale + 1e-9, (err, scale)
        # round with no reporter at all still moves theta (stale memory), as MIFA defines
        th0 = [[x.clone() for x in l_] for l_ in th]
        srv(arm, th, bf, {}, {}, (1.0, 0.0), 9)
        assert not same(th, th0), "MIFA made no step in a round without reporters"
    finally:
        remove_patch()
    print(f"selftest ok [MIFA]: full participation == FedAvg-n BITWISE (plain and heavy-ball); stale/zero-init/eligible-layer rules vs numpy "
          f"reference max err {err:.2e}; a round without reporters still steps")


def check_trim():
    """(d) <= 2 reporters: plain unweighted mean (1 reporter: its delta); >= 3: sort-trim reference; 3 reporters = coordinate-wise median."""
    apply_patch()
    try:
        arm = DC.Arm("TrimMean")
        out = {}
        for ks_all in ([0], [0, 1], [1, 4], [0, 1, 2], [0, 1, 2, 3], [0, 1, 2, 3, 4]):
            th, bf = new_state()
            raws, reps = synth_round(Rng(90 + len(ks_all) + sum(ks_all)), {k: [11] for k in ks_all}, shape=(6, 4))
            th, bf = new_state((6, 4))
            srv(arm, th, bf, raws, reps, (1.0, 0.0))
            st = np.stack([np.stack([raws[k][11][j].numpy() for k in ks_all]) for j in range(3)])          # (3, n, 6, 4)
            for j in range(3):
                x = np.sort(st[j], axis=0)
                refv = x[1:-1].mean(0) if len(ks_all) >= 3 else st[j].mean(0)
                got = th[11][j].numpy()
                if len(ks_all) <= 2:
                    pm = raws[ks_all[0]][11][j] if len(ks_all) == 1 else (raws[ks_all[0]][11][j] + raws[ks_all[1]][11][j]) / 2
                    assert torch.equal(th[11][j], pm), f"{ks_all}: not the plain mean"
                assert np.allclose(got, refv, rtol=1e-6, atol=1e-9), (ks_all, np.abs(got - refv).max())
                if len(ks_all) == 3:
                    assert np.array_equal(got, np.median(st[j], axis=0).astype(np.float32)), "3 reporters != median"
            out[len(ks_all)] = True
            assert all(float(th[l][j].abs().sum()) == 0 for l in range(L) if l != 11 for j in range(3)), "layers without reporters moved"
    finally:
        remove_patch()
    print("selftest ok [TrimMean]: 1 and 2 reporters == plain mean (1: its delta, 2: (a+b)/2 bitwise); 3, 4, 5 reporters == numpy sort-trim "
          "reference (3 == median bitwise); layers without reporters untouched")


def tiny_world(fed):
    """CPU-sized world for the model-level checks: tiny step budgets, every client present, no crashes, 4 test blocks, a no-op sketch (A keeps its
    seeded PEFT init). Returns (undo, pools)."""
    sv = dict(TAU=FL.TAU, AVAIL=FL.AVAIL, MIDDROP=FL.MIDDROP, N_TEST=FL.N_TEST, eval_marks=FD.eval_marks)
    FL.TAU, FL.AVAIL, FL.MIDDROP, FL.N_TEST = np.array([2, 2, 1, 1, 1]), np.ones(K), np.zeros(K), 4
    FD.eval_marks = lambda T, eval_every=5: (set(range(1, T + 1)), set(range(1, T + 1)))
    fed.set_sketch = lambda *a, **kw: fed.set(fed.zeros())

    def undo():
        FL.TAU, FL.AVAIL, FL.MIDDROP, FL.N_TEST = sv["TAU"], sv["AVAIL"], sv["MIDDROP"], sv["N_TEST"]
        FD.eval_marks = sv["eval_marks"]
        fed.__dict__.pop("set_sketch", None)
    return undo, FL.load_pools()


def row_eq(a, b, strict=True):
    return a["xent"] == b["xent"] and a["pc"] == b["pc"] and a["hist"] == b["hist"] and a["steps"] == b["steps"]


def check_model():
    """CPU GPT-2 (cached weights), tiny world.  (a) FedProx local solver: mu = 0 through the re-implemented loop == frozen Fed.local bitwise;
    mu > 0 follows the analytic two-step identity; run_ref(FedProx-mu0) == run_ref(FedAvg-n) bitwise (control: FedAvg-n twice).
    Integrated (b),(c): FedAdam identity limit and MIFA with all clients reporting == FedAvg-n bitwise through run_ref."""
    torch.set_num_threads(2)
    torch.manual_seed(0)
    fed = FL.Fed(dev="cpu", amp=False, compile_model=False)
    undo, pools = tiny_world(fed)
    t0 = time.time()
    try:
        train, _ = FL.make_world(pools, 1.0, 5)
        theta = fed.zeros()
        rg = np.random.default_rng(1)
        with torch.no_grad():                                              # a non-trivial global point so the prox reference matters
            for l in range(L):
                for v in theta[l]:
                    v.copy_(torch.randn(v.shape, generator=torch.Generator().manual_seed(l)) * 0.01)
        lr = 0.2
        apply_patch()
        PROX.update(on=False, mu=0.0)
        r0, w0 = fed.local(theta, train[0], 2, 0, lr, np.random.default_rng([1, 2]))                 # frozen path (prox off)
        PROX.update(on=True, mu=0.0)
        r1, w1 = fed.local(theta, train[0], 2, 0, lr, np.random.default_rng([1, 2]))                 # re-implemented loop, mu = 0
        assert all(torch.equal(a, b) for l in w0 for a, b in zip(w0[l], w1[l])), "FedProx local at mu = 0 differs from Fed.local"
        assert all(torch.equal(a, b) for l in r0 for a, b in zip(r0[l], r1[l]))
        mu = 3.0
        PROX.update(on=True, mu=mu)
        _, wp = fed.local(theta, train[0], 2, 0, lr, np.random.default_rng([1, 2]))
        PROX.update(on=False, mu=0.0)
        _, w_1 = fed.local(theta, train[0], 1, 0, lr, np.random.default_rng([1, 2]))                 # step 1 only: same first draw
        dev = max(float((wp[l][j] - (w0[l][j] - lr * mu * w_1[l][j])).abs().max()) for l in w0 for j in range(3))
        sc = max(float(w0[l][j].abs().max()) for l in w0 for j in range(3))
        assert dev <= 1e-5 * sc + 5e-8, (dev, sc)
        d_eff = max(float((wp[l][j] - w0[l][j]).abs().max()) for l in w0 for j in range(3))
        assert d_eff > 1e-3 * lr * mu * max(float(w_1[l][j].abs().max()) for l in w_1 for j in range(3)), "prox term had no effect"
        print(f"selftest ok [FedProx local]: mu 0 re-implemented loop == frozen Fed.local BITWISE (raw deltas and reports); mu {mu}: "
              f"raw_prox - raw_0 == -lr*mu*raw_1step within {dev:.1e} (scale {sc:.1e})", flush=True)
        rows = {}
        for name, hp in [("FedAvg-n", (1.0, 0.0)), ("FedAvg-n", (1.0, 0.0)), ("FedProx-mu0", (1.0, 0.0)), ("MIFA", (1.0, 0.0)), ("FedAdam-tau0.5", (1.0, 0.0))]:
            kind = parse_name(name)[0]
            keep = ADAM["beta2"]
            if kind == "fedadam":
                ADAM["beta2"] = 1.0                                        # identity limit needs b1 = 0 as well: hp = (1, 0)
            try:
                rows.setdefault(name, []).append(run_one(fed, pools, "X", name, 5, hp, 2, 0.2, 20.0))
            finally:
                ADAM["beta2"] = keep
            print(f"  {name} {hp}: plain {rows[name][-1][0]['xent']:.5f}  ({time.time() - t0:.0f}s)", flush=True)
        ref = rows["FedAvg-n"][0][0]
        assert row_eq(ref, rows["FedAvg-n"][1][0]), "control: FedAvg-n is not reproducible on this CPU"
        for name in ("FedProx-mu0", "MIFA", "FedAdam-tau0.5"):
            assert row_eq(ref, rows[name][0][0]), f"{name} != FedAvg-n through run_ref"
            assert row_eq(rows["FedAvg-n"][0][1], rows[name][0][1]), f"{name} PP2 row != FedAvg-n"
        assert np.isfinite(ref["xent"]) and ref["T"] == 2 and len(ref["hist"]) == 2
        print(f"selftest ok [run_ref, tiny CPU world T=2]: FedProx mu 0, MIFA (all report) and FedAdam identity limit rows == FedAvg-n rows BITWISE "
              f"(xent, per-client CE, history, steps, PP2 row); control FedAvg-n twice identical; F {ref['xent']:.5f}")
        for name, hp in [("FedProx-mu0.1", (1.0, 0.0)), ("FedAdam-tau0.01", (0.03, 0.9)), ("TrimMean", (1.0, 0.0))]:
            r = run_one(fed, pools, "X", name, 5, hp, 2, 0.2, 20.0)
            assert np.isfinite(r[0]["xent"]) and r[0]["arm"] == name and r[1]["arm"] == name + "+PP2"
        print(f"selftest ok [smoke]: FedProx-mu0.1, FedAdam-tau0.01 (0.03, 0.9), TrimMean run, finite, rows named as the arm (+PP2)  ({time.time() - t0:.0f}s)")
    finally:
        undo()
        remove_patch()


def selftest():
    check_patch()
    check_dispatch()
    check_adam()
    check_mifa()
    check_trim()
    cnt = count_runs()
    assert cnt == dict(configs=12, tune=24, final_X=80, final_QX=20), cnt
    print(f"selftest ok [grid]: {cnt}; total runs {cnt['tune'] + cnt['final_X'] + cnt['final_QX']}")
    if os.environ.get("LM13_SKIP_MODEL") != "1":
        check_model()
    print("selftest: all checks passed")


# ---------------------------------------------------------------- stages
def read_rows(tag):
    rows = []
    for f in sorted(os.listdir(FL.RES)) if os.path.isdir(FL.RES) else []:
        if f.startswith(tag + "_w") and f.endswith(".jsonl"):
            rows += [json.loads(line) for line in open(os.path.join(FL.RES, f))]
    return rows


def done_set(tag, lr0):
    """(world, arm, seed, hp, lr0) of every finished run; a failed (non-finite) run has no lr0 field and counts as done at this lr0."""
    return {(r["world"], r["arm"], r["seed"], tuple(r["hp"]), round(r.get("lr0", lr0), 6)) for r in read_rows(tag)
            if not r["arm"].endswith("+PP2")}


def execute(args, jobs):
    """jobs: [(world, arm, hp, seed)], resumable (key includes lr0), rows to <tag>_w<node><wid>.jsonl"""
    FD.check_frozen()
    apply_patch()
    os.makedirs(FL.RES, exist_ok=True)
    wid, nw = max(args.worker, 0), args.workers
    done = done_set(args.tag, args.lr0)
    out = open(os.path.join(FL.RES, f"{args.tag}_w{args.node}{wid}.jsonl"), "a")
    J = [j for i, j in enumerate(jobs) if i % nw == wid and (j[0], j[1], j[3], tuple(j[2]), round(args.lr0, 6)) not in done]
    print(f"[lm13 w{wid}] {len(J)} of {len(jobs)} jobs to run (lr0 {args.lr0})", flush=True)
    pools = FL.load_pools()
    fed = FL.Fed()
    for (w, a, hp, sd) in J:
        rows = run_one(fed, pools, w, a, sd, hp, args.T, args.lr0, FL.CFG["decay"])
        for r in rows:
            out.write(json.dumps(r) + "\n")
        out.flush()
        print(f"[lm13 w{wid}] {w} {a} seed {sd} hp {hp}: plain {rows[0]['xent']:.4f} PP2 {rows[1]['xent']:.4f}  {rows[0].get('secs', 0):.0f}s", flush=True)


def select_configs(rows, lr0=None):
    """prereg selection rule: per family, the config with the lowest mean plain F over seeds 236-237 in world X (non-finite = 10; a config
    with fewer than 2 rows scores 99); ties -> smaller mu / eta / eta_s (order_key)."""
    sel, table = {}, {}
    for fam, arm, hp in GRID:
        v = [r["xent"] if np.isfinite(r["xent"]) else FAIL for r in rows
             if r["world"] == "X" and r["arm"] == arm and tuple(r["hp"]) == tuple(hp) and r["seed"] in TUNE_SEEDS
             and not r["arm"].endswith("+PP2") and (lr0 is None or abs(r["lr0"] - lr0) < 1e-9)]
        m = float(np.mean(v)) if len(v) == len(TUNE_SEEDS) else 99.0
        table[cfg_id(arm, hp)] = [m, len(v)]
        key = (m,) + order_key(fam, arm, hp)
        if fam not in sel or key < sel[fam][0]:
            sel[fam] = (key, dict(arm=arm, hp=list(hp), F=m))
    return {f: s[1] for f, s in sel.items()}, table


def main():
    import argparse
    ap = argparse.ArgumentParser()
    ap.add_argument("cmd", choices=["selftest", "grid", "tune", "select", "final", "run"])
    ap.add_argument("--tag", default="lm13p2")
    ap.add_argument("--node", default="")
    ap.add_argument("--workers", type=int, default=1)
    ap.add_argument("--worker", type=int, default=-1)
    ap.add_argument("--lr0", type=float, default=BASE_LR0)
    ap.add_argument("--T", type=int, default=FL.CFG["T"])
    ap.add_argument("--worlds", nargs="+", default=["X"])
    ap.add_argument("--arms", nargs="+", default=None)
    ap.add_argument("--seeds", nargs="+", default=None, help="ints or a range a..b (inclusive)")
    ap.add_argument("--hps", default=None, help="run: eta_s,beta")
    ap.add_argument("--sel", default=None)
    ap.add_argument("--out", default=None)
    args = ap.parse_args()

    def seeds(default):
        if args.seeds is None:
            return list(default)
        out = []
        for s in args.seeds:
            out += list(range(int(s.split("..")[0]), int(s.split("..")[1]) + 1)) if ".." in s else [int(s)]
        return out

    if args.cmd == "selftest":
        selftest()
    elif args.cmd == "grid":
        print(f"{len(GRID)} configs (local lr0 {BASE_LR0} for all):")
        for fam, arm, hp in GRID:
            print(f"  {fam:9s} {arm:18s} hp {hp}")
        c = count_runs()
        print(c, "total", c["tune"] + c["final_X"] + c["final_QX"])
    elif args.cmd == "tune":
        arms = set(args.arms) if args.arms else None
        execute(args, [(w, a, hp, sd) for w in ["X"] for fam, a, hp in GRID if arms is None or a in arms or fam in arms
                       for sd in seeds(TUNE_SEEDS)])
    elif args.cmd == "select":
        sel, table = select_configs(read_rows(args.tag), args.lr0)
        print("GRID", json.dumps(table))
        print("SELECTION", json.dumps(sel))
        assert set(sel) == set(FAMILIES) and all(s["F"] < 99.0 for s in sel.values()), "incomplete tuning rows: no selection written"
        json.dump(dict(selection=sel, grid=table, lr0=args.lr0, tune_tag=args.tag), open(args.out or os.path.join(FL.RES, "lm13p2_selection.json"), "w"))
    elif args.cmd == "final":
        s = json.load(open(args.sel))
        assert abs(s["lr0"] - args.lr0) < 1e-9, "selection was made at another lr0"
        fams = args.arms or list(FAMILIES)
        execute(args, [(w, s["selection"][f]["arm"], tuple(s["selection"][f]["hp"]), sd) for w in args.worlds for f in fams
                       for sd in seeds(QX_SEEDS if w == "QX" else FINAL_SEEDS)])
    elif args.cmd == "run":
        hp = tuple(float(x) for x in args.hps.split(","))
        execute(args, [(w, a, hp, sd) for w in args.worlds for a in args.arms for sd in seeds(FINAL_SEEDS)])


if __name__ == "__main__":
    main()
