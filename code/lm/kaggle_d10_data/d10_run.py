"""d10_run.py - D10 privacy on GPT-2 small (research/d10/2026-12-12_privacy/, prereg prereg_sa_gpt2.md). Edits NO frozen file: imports
the frozen LM10 modules (fedlora, dc_arms, fedlora_dc; md5 checked by fedlora_dc.check_frozen) and patches them in memory (lm13_run.py
pattern). Rows = fedlora_dc.run_ref rows (plain + "+PP2") plus an "att" dict with the raw attack scores (analysis offline).

  python code/lm/d10_run.py selftest            CPU: model-free checks (D10_SKIP_MODEL=1) + tiny CPU GPT-2 world (attack neutrality, COVER-SA)
  python code/lm/d10_run.py rfcheck --seeds 100 CPU or GPU: subspace overlap of the range-finder A with the exact A at init (no training)
  python code/lm/d10_run.py run --tag T --arms A.. --seeds S.. [--attack] [--T 40] [--lr0 0.2] [--node n] [--workers N --worker i]

Arms (world X, T = 40, local lr0 0.2):
  COVER-rtr2-r0-clip  deployed COVER (server (1.0, 0.5)); frozen code path.
  FedAvg-n            naive reference, untuned (1.0, 0.0); frozen code path.
  COVER-SA            COVER-rtr2-r0-clip run with (i) the secure count-bisection server round (median clip cap and r0 minimum from
                      anonymous counts, server_round_sa) and (ii) the range-finder init sketch from secure sums (rf_sketch:
                      s = R + P_OVER columns, one power pass). Rows are named COVER-SA / COVER-SA+PP2.
--attack (the server's two views, scored at the round's start point theta_t, inside a server_round wrapper that runs BEFORE the
unchanged server step; the training RNG streams are not touched):
  per-client view v_k = y_k (COVER: the report, FedNova direction) or -raw_k (FedAvg-n), on the layers k trained (no SecAgg);
  SecAgg view    a   = sum_k w_k clip(y_k) (COVER, the server's own clip) or -sum_k w_k raw_k (FedAvg-n n-weights), same layers.
  U  at rounds ATT_ROUNDS, per reporter k: cos(view, per-sequence B-gradient at theta_t) for N_MEM shard members (train[k]),
     N_NON same-domain non-members (the domain's test pool) and up to N_BMEM of this round's actual batch members (replayed RNG).
  D  every round: cos(view, gbar_d), gbar_d = B-gradient of N_AUX sequences of domain d's test pool at theta_t (per-client views of
     the reporters and the aggregate over all layers with reporters) -> per-client domain inference, single-round SecAgg attribution,
     cross-round participation differencing (offline).
  G  after the last round: per-sequence loss under theta_T and theta = 0 (base GPT-2 + zero B) for N_G shard members and N_G
     same-domain non-members per client.
  S  (COVER-rtr2-r0-clip only) at init: cos of each candidate's full base-weight gradient with g_k (per-client sketch), with G = sum
     pi_k g_k (SecAgg sum), with g_k Omega (per-client range-finder first pass) and G Omega (range-finder sum); members = the
     client's N_SKETCH sketch sequences, non-members = N_SNON same-domain test sequences.
  layer cells: per round and layer, the number of reporters (single-reporter cells = the secure sum IS one client's update).
"""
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
_ORIG_SR = DC.server_round
_ORIG_SKETCH = FL.Fed.set_sketch

N_BIS = 60
P_OVER = 8                               # range finder: s = R + P_OVER columns
OMEGA_SEED = 20261213                    # public seed of the shared test matrices
ATT_ROUNDS = (0, 4, 9, 19, 29, 39)
N_MEM, N_NON, N_BMEM, N_AUX, N_G, N_SNON = 48, 48, 16, 8, 200, 24
SA = dict(clip=False, sketch=False, log=None)
ATT = dict(on=False)


# ---------------------------------------------------------------- secure order statistics (Lean Audit.D10SecureClip)
def sa_orderstat(norms, j, n_bis=N_BIS):
    """j-th smallest of `norms` (python floats) from count queries #{k: n_k <= x} only; returns (estimate, #queries)."""
    norms = np.asarray(norms, np.float64)
    cnt = lambda x: int(np.sum(norms <= x))
    q, lo, hi = 1, -1.0, 1.0
    while cnt(hi) < j:
        hi *= 2.0
        q += 1
    for _ in range(n_bis):
        mid = 0.5 * (lo + hi)
        if not (lo < mid < hi):
            break
        q += 1
        if cnt(mid) >= j:
            hi = mid
        else:
            lo = mid
    return hi, q


def sa_median(norms):
    k = len(norms)
    if k % 2 == 1:
        return sa_orderstat(norms, (k + 1) // 2)
    a, qa = sa_orderstat(norms, k // 2)
    b, qb = sa_orderstat(norms, k // 2 + 1)
    return 0.5 * (a + b), qa + qb


def _norm(y):
    return float(sum((v.float() ** 2).sum() for v in y)) ** 0.5            # fedlora.clip_reports' norm


def server_round_sa(arm, st, theta, buf, reps, zs, s2s, lr, t, hp, tau_eff, raws=None):
    """dc_arms.server_round, baseline branch (pi weights, clip, FedNova delta, sg_step), with the median of the report norms and the
    minimum clipped norm obtained by count bisection. Clients clip themselves with the broadcast cap (same expression as
    fedlora.clip_reports); the server only sums."""
    assert st is None and not arm.naive and arm.clip and arm.sg, arm.name
    PI = FL.PI
    sg_deltas, rep_min2, log = {}, 0.0, SA["log"]
    for l in range(L):
        ks = [k for k in reps if l in reps[k]]
        if not ks:
            continue
        w = PI[ks] / PI[ks].sum()
        ys = [reps[k][l] for k in ks]
        norms = [_norm(y) for y in ys]
        med, q = sa_median(norms)
        cap = FL.CLIP_KAPPA * med
        ys = [[v * min(1.0, cap / max(n, 1e-30)) for v in y] for y, n in zip(ys, norms)]
        if log is not None:
            log["q"] += q
            m0 = float(np.median(norms))
            log["dev"] = max(log["dev"], abs(med - m0) / max(m0, 1e-300))
        if arm.rtr is not None and not arm._tr_hist:
            cn = [_norm(y) for y in ys]
            mn, q = sa_orderstat(cn, 1)
            rep_min2 += mn ** 2
            if log is not None:
                log["q"] += q
                log["dev"] = max(log["dev"], abs(mn - min(cn)) / max(min(cn), 1e-300))
        sg_deltas[l] = [-lr * tau_eff * sum(float(wi) * y[j] for wi, y in zip(w, ys)) for j in range(3)]
    if arm.rtr is not None and not arm._tr_hist and sg_deltas:
        DC.sg_step(arm, theta, buf, sg_deltas, t, hp, rep_ref=lr * tau_eff * rep_min2 ** 0.5)
    else:
        DC.sg_step(arm, theta, buf, sg_deltas, t, hp)


# ---------------------------------------------------------------- range-finder sketch
def omega(l, j, n_out, s, dev):
    g = torch.Generator().manual_seed(OMEGA_SEED * 100 + 3 * l + j)
    return torch.randn(n_out, s, generator=g).to(dev)


def rf_basis(G, l, j, R, s):
    """top-R left singular vectors (columns, in x R) of G (in x out) from Halko et al. range finder with one power pass. Every
    product of G is linear in G, so the same numbers come from secure sums of the clients' pi_k g_k products (Lean rf_range,
    rf_power, rf_project)."""
    G = G.float()
    Om = omega(l, j, G.shape[1], s, G.device)
    Q1, _ = torch.linalg.qr(G @ Om)                       # pass 1: sum pi_k g_k Omega         (in x s)
    Q2, _ = torch.linalg.qr(G.T @ Q1)                     # pass 2: sum pi_k g_k^T Q1          (out x s)
    Q, _ = torch.linalg.qr(G @ Q2)                        # pass 3: sum pi_k g_k Q2            (in x s)
    Bm = Q.T @ G                                          # pass 4: sum pi_k Q^T g_k           (s x out)
    Ub, _, _ = torch.linalg.svd(Bm.double(), full_matrices=False)
    return (Q.double() @ Ub[:, :R]).float()


def sketch_grads(fed, train, rng, reach=False):
    """the frozen set_sketch's per-client full-depth base-weight gradients (same RNG draws, same order); returns (idx list, gs list)"""
    fed.set(fed.zeros())
    idxs, gks = [], []
    for k in range(K):
        idx = rng.choice(len(train[k]), FL.N_SKETCH, replace=False)
        lo = FL.LOWEST[k] if reach else 0
        Ws = [w for l in range(lo, L) for w in fed.W[l]]
        for w in Ws:
            w.requires_grad_(True)
        gs = torch.autograd.grad(fed.loss(fed.ids(train[k][idx])), Ws)
        for w in Ws:
            w.requires_grad_(False)
        idxs.append(idx)
        gks.append([g / FL.LOSS_SCALE for g in gs])
    return idxs, gks


def set_sketch_d10(self, train, rng, reach=False):
    """frozen set_sketch unless COVER-SA (range finder) or the S attack is on; with reach=False only."""
    if not (SA["sketch"] or (ATT["on"] and ATT.get("sketch_att"))):
        return _ORIG_SKETCH(self, train, rng, reach=reach)
    assert not reach
    idxs, gks = sketch_grads(self, train, rng)
    G = [[torch.zeros_like(w) for w in self.W[l]] for l in range(L)]
    for k in range(K):
        it = iter(gks[k])
        for l in range(L):
            for g in G[l]:
                g.add_(next(it), alpha=float(FL.PI[k]))
    s = FL.R + P_OVER
    over = []
    with torch.no_grad():
        for l in range(L):
            for j, a in enumerate(self.A[l]):
                U, _, _ = torch.linalg.svd(G[l][j].float(), full_matrices=False)
                ex = U[:, :FL.R]
                if SA["sketch"]:
                    rf = rf_basis(G[l][j], l, j, FL.R, s)
                    over.append(float((ex.T @ rf).pow(2).sum()) / FL.R)
                    a.copy_(rf.T)
                else:
                    a.copy_(ex.T)
    if SA["sketch"] and SA["log"] is not None:
        SA["log"]["overlap"] = [round(o, 5) for o in over]
    if ATT["on"] and ATT.get("sketch_att"):
        sketch_attack(self, train, idxs, gks, G, s)
    del gks, G


def sketch_attack(fed, train, idxs, gks, G, s):
    """S attack: candidates' full base-weight gradients at B = 0 vs the four sketch views."""
    pools, seed = ATT["pools"], ATT["seed"]
    Om = {(l, j): omega(l, j, fed.W[l][j].shape[1], s, fed.dev) for l in range(L) for j in range(3)}
    flatW = lambda gl: torch.cat([g.reshape(-1).float() for g in gl])
    proj = lambda gl: torch.cat([(gl[3 * l + j].float() @ Om[(l, j)]).reshape(-1) for l in range(L) for j in range(3)])
    Gl = [g for l in range(L) for g in G[l]]
    vG, vGO = flatW(Gl), proj(Gl)
    out = {}
    Ws = [w for l in range(L) for w in fed.W[l]]
    for k in range(K):
        vk, vkO = flatW(gks[k]), proj(gks[k])
        dom = FL.DOMAINS[k]
        te = pools[dom][1]
        non = np.random.default_rng([seed, 96, k]).choice(len(te), N_SNON, replace=False)
        cands = [train[k][i] for i in idxs[k]] + [te[i] for i in non]
        sc = {v: [] for v in ("pc", "agg", "pcrf", "aggrf")}
        for c in cands:
            for w in Ws:
                w.requires_grad_(True)
            gs = torch.autograd.grad(fed.loss(fed.ids(c[None])), Ws)
            for w in Ws:
                w.requires_grad_(False)
            gs = [g / FL.LOSS_SCALE for g in gs]
            gx, gxO = flatW(gs), proj(gs)
            for v, a, b in (("pc", vk, gx), ("agg", vG, gx), ("pcrf", vkO, gxO), ("aggrf", vGO, gxO)):
                sc[v].append(round(float(torch.nn.functional.cosine_similarity(a, b, dim=0)), 6))
            del gs, gx, gxO
        out[k] = dict(n_mem=len(idxs[k]), **sc)
    ATT["res"]["S"] = out


# ---------------------------------------------------------------- update attacks
def _flat(blocks, lay):
    return torch.cat([v.reshape(-1).float() for l in lay for v in blocks[l]])


def _bgrad(fed, theta, seqs, lowest):
    """B-gradients (layers >= lowest) of the mean loss over seqs at theta, as {l: [3 tensors]}"""
    with torch.enable_grad():
        gs = fed.grads(theta, seqs, np.arange(len(seqs)), lowest)
    return {l: gs[3 * (l - lowest): 3 * (l - lowest) + 3] for l in range(lowest, L)}


def attack_round(arm, theta, reps, raws, lr, t):
    fed, train, pools, seed, res = ATT["fed"], ATT["train"], ATT["pools"], ATT["seed"], ATT["res"]
    ks = sorted(reps)
    res["cells"].append([sum(1 for k in ks if l in reps[k]) for l in range(L)])
    if not ks:
        res["D"].append(None)
        return
    naive = arm.naive
    if naive:
        pcv = {k: {l: [-v for v in raws[k][l]] for l in raws[k]} for k in ks}
    else:
        pcv = {k: reps[k] for k in ks}
    agg = {}
    for l in range(L):
        kl = [k for k in ks if l in reps[k]]
        if not kl:
            continue
        if naive:
            w = FL.N_FRAC[kl] / FL.N_FRAC[kl].sum()
            ys = [pcv[k][l] for k in kl]
        else:
            w = FL.PI[kl] / FL.PI[kl].sum()
            ys = [reps[k][l] for k in kl]
            if arm.clip:
                ys = FL.clip_reports(ys)
        agg[l] = [sum(float(wi) * y[j] for wi, y in zip(w, ys)) for j in range(3)]
    lay_all = sorted(agg)
    lo_all = lay_all[0]
    gbar = []
    for d in range(K):
        te = pools[FL.DOMAINS[d]][1]
        ai = np.random.default_rng([seed, 95, d]).choice(len(te), N_AUX, replace=False)
        gbar.append(_bgrad(fed, theta, te[ai], lo_all))
    cos = lambda a, b: float(torch.nn.functional.cosine_similarity(a, b, dim=0))
    av = _flat(agg, lay_all)
    drow = dict(t=t, R=ks, agg=[round(cos(av, _flat(gbar[d], lay_all)), 6) for d in range(K)], pc={})
    for k in ks:
        lay = sorted(pcv[k])
        vk = _flat(pcv[k], lay)
        drow["pc"][k] = [round(cos(vk, _flat(gbar[d], lay)), 6) for d in range(K)]
    res["D"].append(drow)
    if t not in ATT_ROUNDS:
        return
    urow = dict(t=t, cl={})
    for k in ks:
        lay = sorted(pcv[k])
        vk, va = _flat(pcv[k], lay), _flat(agg, lay)
        dom = FL.DOMAINS[k]
        te = pools[dom][1]
        mem = np.random.default_rng([seed, 99, k]).choice(len(train[k]), N_MEM, replace=False)
        non = np.random.default_rng([seed, 98, k]).choice(len(te), N_NON, replace=False)
        steps = int(round(_norm(raws[k][lay[0]]) / (lr * max(_norm(reps[k][lay[0]]), 1e-30))))
        rng = np.random.default_rng([seed, t, k, 7])                    # replay of Fed.local's minibatch draws
        used = np.unique(np.concatenate([rng.integers(0, len(train[k]), FL.BATCH) for _ in range(max(steps, 1))]))
        bm = used[np.random.default_rng([seed, t, k, 94]).permutation(len(used))[:N_BMEM]]
        sc = {}
        for name, seqs in (("mem", train[k][mem]), ("non", te[non]), ("bat", train[k][bm])):
            pc, ag = [], []
            for x in seqs:
                g = _flat(_bgrad(fed, theta, x[None], lay[0]), lay)
                pc.append(round(cos(vk, g), 6))
                ag.append(round(cos(va, g), 6))
            sc[name] = dict(pc=pc, agg=ag)
        urow["cl"][k] = dict(steps=steps, **sc)
    res["U"].append(urow)


@torch.no_grad()
def seq_losses(fed, theta, seqs):
    fed.set(theta)
    out = []
    for i in range(0, len(seqs), FL.EVAL_BS):
        ids = fed.ids(seqs[i: i + FL.EVAL_BS])
        lg = fed.model(input_ids=ids).logits[:, :-1].float()
        ce = torch.nn.functional.cross_entropy(lg.reshape(-1, lg.size(-1)), ids[:, 1:].reshape(-1), reduction="none")
        out += ce.view(ids.shape[0], -1).mean(1).tolist()
    return [round(x, 6) for x in out]


def global_mia(theta):
    fed, train, pools, seed = ATT["fed"], ATT["train"], ATT["pools"], ATT["seed"]
    g = {}
    zero = fed.zeros()
    for k in range(K):
        te = pools[FL.DOMAINS[k]][1]
        mem = train[k][np.random.default_rng([seed, 93, k]).choice(len(train[k]), N_G, replace=False)]
        non = te[np.random.default_rng([seed, 92, k]).choice(len(te), min(N_G, len(te)), replace=False)]
        g[k] = dict(mem_T=seq_losses(fed, theta, mem), mem_0=seq_losses(fed, zero, mem),
                    non_T=seq_losses(fed, theta, non), non_0=seq_losses(fed, zero, non))
    fed.set(theta)
    ATT["res"]["G"] = g


def server_round_d10(arm, st, theta, buf, reps, zs, s2s, lr, t, hp, tau_eff, raws=None):
    if ATT["on"]:
        attack_round(arm, theta, reps, raws, lr, t)
    if SA["clip"]:
        server_round_sa(arm, st, theta, buf, reps, zs, s2s, lr, t, hp, tau_eff, raws=raws)
    else:
        _ORIG_SR(arm, st, theta, buf, reps, zs, s2s, lr, t, hp, tau_eff, raws=raws)
    if ATT["on"] and t == ATT["T"] - 1:
        global_mia(theta)


def apply_patch():
    DC.server_round = server_round_d10
    FL.Fed.set_sketch = set_sketch_d10


def remove_patch():
    DC.server_round = _ORIG_SR
    FL.Fed.set_sketch = _ORIG_SKETCH
    SA.update(clip=False, sketch=False, log=None)
    ATT.clear()
    ATT["on"] = False


# ---------------------------------------------------------------- one run
_ORIG_MAKE_WORLD = FL.make_world


def run_one(fed, pools, world, arm, seed, hp, T, lr0, decay, attack=False):
    apply_patch()
    sa = arm == "COVER-SA"
    SA.update(clip=sa, sketch=sa, log=dict(q=0, dev=0.0) if sa else None)
    holder = {}

    def mw(p, rho, sd):                                  # capture the world the run trains on (same call, same result)
        tr, te = _ORIG_MAKE_WORLD(p, rho, sd)
        holder["train"] = tr
        if ATT["on"]:
            ATT["train"] = tr
        return tr, te
    if attack:
        ATT.update(on=True, fed=fed, pools=pools, seed=seed, T=T, sketch_att=(arm == "COVER-rtr2-r0-clip"),
                   res=dict(cells=[], D=[], U=[], G=None, S=None))
    FL.make_world = mw
    try:
        rows = FD.run_ref(fed, pools, world, "COVER-rtr2-r0-clip" if sa else arm, seed, hp, T, lr0, decay)
    finally:
        FL.make_world = _ORIG_MAKE_WORLD
    if sa:
        rows[0]["arm"], rows[1]["arm"] = "COVER-SA", "COVER-SA+PP2"
        rows[0]["sa"] = dict(SA["log"])
    if attack:
        res = ATT["res"]
        rows[0]["att"] = dict(cells=res["cells"], D=res["D"], U=res["U"], G=res["G"], S=res["S"])
    remove_patch()
    return rows


# ---------------------------------------------------------------- selftest
def check_sa_round():
    """server_round_sa == frozen server_round (COVER-rtr2-r0-clip, plain and heavy ball) over 5 rounds with partial participation on
    synthetic reports with spread norms; also the order statistics vs numpy on random sets."""
    rg = np.random.default_rng(0)
    for _ in range(2000):
        n = rg.integers(1, 6)
        x = rg.lognormal(0, 3, n)
        med, _ = sa_median(list(x))
        mn, _ = sa_orderstat(list(x), 1)
        assert abs(med - np.median(x)) <= 1e-12 * np.median(x) and abs(mn - x.min()) <= 1e-12 * x.min(), (x, med, mn)
    worst = 0.0
    for hp in ((1.0, 0.5), (1.0, 0.0)):
        res = []
        for use_sa in (False, True):
            g = torch.Generator().manual_seed(3)
            arm = DC.Arm("COVER-rtr2-r0-clip")
            th = [[torch.zeros(6, 4) for _ in range(3)] for _ in range(L)]
            bf = [[torch.zeros(6, 4) for _ in range(3)] for _ in range(L)]
            for t in range(5):
                ks = [0, 1, 2, 3, 4] if t % 2 == 0 else [0, 2, 3]
                reps = {k: {l: [torch.randn(6, 4, generator=g) * (0.01 * (1 + 10 * (k == 3))) for _ in range(3)] for l in range(L)} for k in ks}
                if use_sa:
                    server_round_sa(arm, None, th, bf, reps, {}, {}, 0.1, t, hp, 15.2)
                else:
                    _ORIG_SR(arm, None, th, bf, reps, {}, {}, 0.1, t, hp, 15.2)
            res.append((th, arm.sg_diag))
        d = max(float((a - b).abs().max()) for la, lb in zip(res[0][0], res[1][0]) for a, b in zip(la, lb))
        sc = max(float(a.abs().max()) for la in res[0][0] for a in la)
        worst = max(worst, d / sc)
        assert d <= 1e-6 * sc, (hp, d, sc)
    print(f"selftest ok [SA round]: order statistics == numpy on 2000 random sets (rel 1e-12); server_round_sa == frozen server_round "
          f"(COVER-rtr2-r0-clip, 2 hps, 5 rounds, partial participation, one outlier client) max rel diff {worst:.1e}", flush=True)


def check_rf():
    """range finder: exact on a low-rank matrix; linearity (sum of per-client passes == pass on the sum)."""
    g = torch.Generator().manual_seed(1)
    Gs = [torch.randn(40, 6, generator=g) @ torch.randn(6, 30, generator=g) for _ in range(3)]
    pi = [0.2, 0.5, 0.3]
    G = sum(p * x for p, x in zip(pi, Gs))
    Om = omega(0, 0, 30, 16, "cpu")
    lhs = sum(p * (x @ Om) for p, x in zip(pi, Gs))
    assert torch.allclose(lhs, G @ Om, atol=1e-4), "range-finder pass 1 not linear"
    U, _, _ = torch.linalg.svd(G, full_matrices=False)
    rf = rf_basis(G, 0, 0, 6, 16)
    ov = float((U[:, :6].T @ rf).pow(2).sum()) / 6
    assert ov > 1 - 1e-4, ov
    print(f"selftest ok [range finder]: pass-1 linearity, exact subspace on a rank-6 matrix (overlap {ov:.6f})", flush=True)


def check_model():
    """tiny CPU world: (a) attack on vs off gives identical rows (COVER and FedAvg-n) and an att dict with every part;
    (b) COVER-SA with the frozen sketch (range finder off) == COVER bitwise apart from the arm name."""
    sys.path.insert(0, HERE)
    import lm13_run as M13
    torch.set_num_threads(4)
    fed = FL.Fed(dev="cpu", amp=False, compile_model=False)
    undo, pools = M13.tiny_world(fed)
    global ATT_ROUNDS, N_MEM, N_NON, N_BMEM, N_G
    keep = (ATT_ROUNDS, N_MEM, N_NON, N_BMEM, N_G)
    ATT_ROUNDS, N_MEM, N_NON, N_BMEM, N_G = (0, 1), 3, 3, 2, 4
    t0 = time.time()
    try:
        for arm, hp in (("COVER-rtr2-r0-clip", (1.0, 0.5)), ("FedAvg-n", (1.0, 0.0))):
            a = run_one(fed, pools, "X", arm, 5, hp, 2, 0.2, 20.0, attack=False)
            b = run_one(fed, pools, "X", arm, 5, hp, 2, 0.2, 20.0, attack=True)
            att = b[0].pop("att")
            assert M13.row_eq(a[0], b[0]) and M13.row_eq(a[1], b[1]), f"attack changed the run: {arm}"
            assert len(att["D"]) == 2 and len(att["U"]) == 2 and att["G"] is not None and len(att["cells"]) == 2, att.keys()
            assert all(len(v["mem"]["pc"]) == 3 for u in att["U"] for v in u["cl"].values())
            print(f"  {arm}: attack on == off (xent {a[0]['xent']:.5f}); U rounds {len(att['U'])}, D rounds {len(att['D'])}  ({time.time() - t0:.0f}s)", flush=True)
        c = run_one(fed, pools, "X", "COVER-rtr2-r0-clip", 5, (1.0, 0.5), 2, 0.2, 20.0)
        SAk = dict(SA)
        # COVER-SA with the frozen (no-op tiny) sketch: the clip path alone
        apply_patch()
        SA.update(clip=True, sketch=False, log=dict(q=0, dev=0.0))
        d = FD.run_ref(fed, pools, "X", "COVER-rtr2-r0-clip", 5, (1.0, 0.5), 2, 0.2, 20.0)
        lg = dict(SA["log"])
        remove_patch()
        assert M13.row_eq(c[0], d[0]) and M13.row_eq(c[1], d[1]), "COVER-SA clip path differs from COVER"
        print(f"selftest ok [model, tiny CPU world T=2]: attack hook neutral (COVER, FedAvg-n rows identical with/without --attack); "
              f"COVER-SA count-bisection clip == COVER rows (xent {c[0]['xent']:.5f}; {lg['q']} count queries, max rel dev {lg['dev']:.1e})  "
              f"({time.time() - t0:.0f}s)", flush=True)
    finally:
        ATT_ROUNDS, N_MEM, N_NON, N_BMEM, N_G = keep
        undo()
        remove_patch()


def selftest():
    FD.check_frozen()
    check_sa_round()
    check_rf()
    if os.environ.get("D10_SKIP_MODEL") != "1":
        check_model()
    print("selftest: all checks passed")


# ---------------------------------------------------------------- rfcheck (init only)
def rfcheck(seeds, dev):
    fed = FL.Fed(dev=dev, amp=dev == "cuda", compile_model=False)
    pools = FL.load_pools()
    out = []
    for sd in seeds:
        train, _ = FL.make_world(pools, FL.WORLDS["X"], sd)
        apply_patch()
        SA.update(clip=False, sketch=True, log=dict(q=0, dev=0.0))
        t0 = time.time()
        fed.set_sketch(train, np.random.default_rng([sd, 2]))
        ov = SA["log"]["overlap"]
        remove_patch()
        r = dict(seed=sd, overlap=ov, mean=float(np.mean(ov)), min=float(np.min(ov)), secs=time.time() - t0)
        print(json.dumps(r), flush=True)
        out.append(r)
    return out


# ---------------------------------------------------------------- stages
def read_rows(tag):
    rows = []
    for f in sorted(os.listdir(FL.RES)) if os.path.isdir(FL.RES) else []:
        if f.startswith(tag + "_w") and f.endswith(".jsonl"):
            rows += [json.loads(line) for line in open(os.path.join(FL.RES, f))]
    return rows


def execute(args, jobs):
    FD.check_frozen()
    os.makedirs(FL.RES, exist_ok=True)
    wid, nw = max(args.worker, 0), args.workers
    done = {(r["world"], r["arm"], r["seed"]) for r in read_rows(args.tag) if not r["arm"].endswith("+PP2")}
    out = open(os.path.join(FL.RES, f"{args.tag}_w{args.node}{wid}.jsonl"), "a")
    J = [j for i, j in enumerate(jobs) if i % nw == wid and (j[0], j[1], j[3]) not in done]
    print(f"[d10 w{wid}] {len(J)} of {len(jobs)} jobs to run", flush=True)
    pools = FL.load_pools()
    fed = FL.Fed()
    for (w, a, hp, sd) in J:
        t0 = time.time()
        rows = run_one(fed, pools, w, a, sd, hp, args.T, args.lr0, FL.CFG["decay"], attack=args.attack)
        for r in rows:
            out.write(json.dumps(r) + "\n")
        out.flush()
        print(f"[d10 w{wid}] {w} {a} seed {sd} hp {hp}: plain {rows[0]['xent']:.4f} PP2 {rows[1].get('xent', float('nan')):.4f}  "
              f"{time.time() - t0:.0f}s", flush=True)


HPS = {"COVER-rtr2-r0-clip": (1.0, 0.5), "COVER-SA": (1.0, 0.5), "FedAvg-n": (1.0, 0.0)}


def main():
    import argparse
    ap = argparse.ArgumentParser()
    ap.add_argument("cmd", choices=["selftest", "rfcheck", "run"])
    ap.add_argument("--tag", default="d10")
    ap.add_argument("--node", default="")
    ap.add_argument("--workers", type=int, default=1)
    ap.add_argument("--worker", type=int, default=-1)
    ap.add_argument("--lr0", type=float, default=FL.CFG["lr0"])
    ap.add_argument("--T", type=int, default=FL.CFG["T"])
    ap.add_argument("--worlds", nargs="+", default=["X"])
    ap.add_argument("--arms", nargs="+", default=list(HPS))
    ap.add_argument("--seeds", nargs="+", default=["100"])
    ap.add_argument("--attack", action="store_true")
    ap.add_argument("--dev", default="cuda")
    args = ap.parse_args()
    seeds = []
    for s in args.seeds:
        seeds += list(range(int(s.split("..")[0]), int(s.split("..")[1]) + 1)) if ".." in s else [int(s)]
    if args.cmd == "selftest":
        selftest()
    elif args.cmd == "rfcheck":
        rfcheck(seeds, args.dev)
    else:
        execute(args, [(w, a, HPS[a], sd) for w in args.worlds for a in args.arms for sd in seeds])


if __name__ == "__main__":
    main()
