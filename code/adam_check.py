"""E15: does the 'update = tau x gradient' reading survive a local Adam optimizer? (PROJECT_PLAN D6, 11.7)

Part 1 (diagnostic): from the round-0 point, each client runs tau local steps with SGD or Adam.
  Log ||dS||/tau and cos(dS, -full-batch gradient). SGD encodes the gradient's size in ||dS||; Adam
  normalises it away (sign-like steps), so a weak client's tiny gradient moves the model as far as a
  strong client's big one.
Part 2 (federated): local Adam (state reset each round) swapped into smallnet's e6b; FedAvg-n, FedNova
  (cap, unif) and CHORUS on the default world.
"""
import argparse
import numpy as np
import smallnet as sm
from plan_check import cap_weights

ADAM_LR = 0.01      # relative to nothing: Adam's step is ~lr per coordinate
B1, B2, EPS = 0.9, 0.999, 1e-8


def local_adam(core, S, k, steps, lr, train, rng, curv=False, **_):
    """Same report format as smallnet.local_core, but the local solver is Adam (fresh state).
    y = -dS/(lr*steps) keeps the server step lr*tau_eff*y consistent; sigma2 is measured on the
    *preconditioned* split-batch directions; q is the secant on minibatch 0 as before."""
    X, y = train[k]
    Sk = [s.copy() for s in S]
    m = [np.zeros_like(s) for s in S]
    v = [np.zeros_like(s) for s in S]
    var_acc = np.zeros(sm.L)
    g_start, b0 = {}, None
    alr = ADAM_LR * lr / 0.15                     # follow smallnet's lr decay
    for s in range(steps):
        idx = rng.integers(0, len(y), sm.BATCH)
        h = sm.BATCH // 2
        _, ga = sm.loss_grads(core.weights(Sk), X[idx[:h]], y[idx[:h]], sm.LOWEST[k])
        _, gb = sm.loss_grads(core.weights(Sk), X[idx[h:]], y[idx[h:]], sm.LOWEST[k])
        for l in range(sm.LOWEST[k], sm.L):
            da, db = core.grad(ga[l], l), core.grad(gb[l], l)
            g = 0.5 * (da + db)
            if s == 0:
                b0 = idx
                g_start[l] = g
            m[l] = B1 * m[l] + (1 - B1) * g
            v[l] = B2 * v[l] + (1 - B2) * g * g
            mh, vh = m[l] / (1 - B1 ** (s + 1)), v[l] / (1 - B2 ** (s + 1))
            pre = alr / (np.sqrt(vh) + EPS)
            var_acc[l] += np.sum((pre * (da - db)) ** 2) / (4 * da.size) / lr ** 2
            Sk[l] = Sk[l] - alr * mh / (np.sqrt(vh) + EPS)
    _, gend = sm.loss_grads(core.weights(Sk), X[b0], y[b0], sm.LOWEST[k])
    rep = {}
    for l in range(sm.LOWEST[k], sm.L):
        dS = (Sk[l] - S[l]).ravel()
        dg = (core.grad(gend[l], l) - g_start[l]).ravel()
        rep[l] = (-dS / (lr * steps), var_acc[l] / steps / steps, float(dg @ dg / max(dS @ dS, 1e-300)))
    return [Sk[l] - S[l] for l in range(sm.L)], rep


def diagnostic(seed=0):
    W0, train, test, _ = sm.make_world(seed)
    rng = np.random.default_rng(seed + 11)
    U, V = sm.core_bases(W0, train, rng)
    core = sm.Core(W0, U, V)
    S = [np.zeros((U[l].shape[1], V[l].shape[1])) for l in range(sm.L)]
    lr = 0.15
    print("client | full-grad norm (top block) | tau | SGD ||dS||/(lr tau)  cos | Adam ||dS||/(lr tau)  cos")
    for k in range(sm.K):
        X, y = train[k]
        _, gf = sm.loss_grads(core.weights(S), X, y, sm.LOWEST[k])
        gtop = core.grad(gf[sm.L - 1], sm.L - 1).ravel()
        for tau in (2, 10, 40):
            row = []
            for fn in (sm.local_core, local_adam):
                outs = [fn(core, S, k, tau, lr, train, np.random.default_rng(r))[0][sm.L - 1].ravel()
                        for r in range(5)]
                d = np.mean(outs, 0)
                nrm = np.mean([np.linalg.norm(o) for o in outs]) / (lr * tau)
                row.append((nrm, -d @ gtop / (np.linalg.norm(d) * np.linalg.norm(gtop) + 1e-300)))
            print(f"  {k}    | {np.linalg.norm(gtop):8.4f} | {tau:3d} | {row[0][0]:8.4f}  {row[0][1]:5.2f} | "
                  f"{row[1][0]:8.4f}  {row[1][1]:5.2f}")


def federated(seeds, T):
    sm.local_core = local_adam                    # e6b looks the solver up by module name
    arms = [("A1 FedAvg-n", "FedAvg-n", sm.N_FRAC), ("A2 equal", "FedAvg-unif", np.full(5, .2)),
            ("A5 cap+stepnorm", "FedNova-pi", cap_weights(sm.N_FRAC, 1.5)),
            ("FedNova-unif", "FedNova-pi", np.full(5, .2)), ("CHORUS pi=unif", "CHORUS", np.full(5, .2))]
    print(f"\n=== local Adam (lr {ADAM_LR}, state reset each round), default world, T={T}, seeds={seeds} ===")
    print(f"{'arm':18s} {'mean':>6s} {'worst':>6s} {'mixt':>6s} {'xent_u':>7s} {'jitter':>7s}   per-client acc")
    for label, method, pi in arms:
        sm.PI = pi
        R = []
        for sd in range(seeds):
            hist, _ = sm.e6b(method, sd, T, None)
            acc = np.array([h[1] for h in hist])[-4:]
            xs = np.array([h[2] for h in hist])[-4:]
            pc = acc.mean(0)
            R.append((pc.mean(), pc.min(), pc @ sm.N_FRAC, xs.mean(), xs.mean(1).std(), pc))
        mm = lambda i: np.mean([r[i] for r in R])
        print(f"{label:18s} {mm(0):6.3f} {mm(1):6.3f} {mm(2):6.3f} {mm(3):7.4f} {mm(4):7.4f}   ["
              + ", ".join(f"{a:.3f}" for a in np.mean([r[5] for r in R], 0)) + "]", flush=True)


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("--part", default="1")
    ap.add_argument("--seeds", type=int, default=3)
    ap.add_argument("--T", type=int, default=200)
    ap.add_argument("--adam_lr", type=float, default=ADAM_LR)
    a = ap.parse_args()
    ADAM_LR = a.adam_lr
    if "1" in a.part:
        diagnostic()
    if "2" in a.part:
        federated(a.seeds, a.T)
