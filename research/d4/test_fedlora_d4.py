"""CPU checks of fedlora_d4 (no GPT-2): a mock Fed with the real Fed.local code path.
(1) local_masked(rw=R) == Fed.local exactly; (2) masked columns never move; (3) per-column aggregation with full
columns == fedlora.run's block aggregation; (4) masked columns are averaged over full reporters only;
(5) fedlora_d4.run(COVER-clip-r8) == fedlora.run(COVER-clip) on the mock (schedule, drops, clip, heavy ball)."""
import types, numpy as np, torch
import fedlora_d4 as D
FL = D.FL
K, L, R = FL.K, FL.L, FL.R
OUT = (6, 3, 3)
torch.manual_seed(0)
TARGET = [[torch.randn(o, R, dtype=torch.float64) for o in OUT] for _ in range(L)]

class Mock:
    def __init__(self):
        self.B = [[torch.zeros(o, R, dtype=torch.float64) for o in OUT] for _ in range(L)]
        self.model = types.SimpleNamespace(base_model=types.SimpleNamespace(model=types.SimpleNamespace(
            transformer=types.SimpleNamespace(h=[]))))
        self.dev = "cpu"
    def ids(self, a): return torch.as_tensor(np.asarray(a, dtype=np.float64))
    def loss(self, x):
        s = x.float().mean().double() * 1e-3            # data-dependent shift
        return sum(((b - (t + s * (l + 1))) ** 2).sum() for l in range(L) for b, t in zip(self.B[l], TARGET[l]))
    def set(self, theta):
        with torch.no_grad():
            for l in range(L):
                for b, v in zip(self.B[l], theta[l]): b.copy_(v)
    def zeros(self): return [[torch.zeros_like(b) for b in self.B[l]] for l in range(L)]
    def set_sketch(self, *a, **k): pass
    def evaluate(self, theta, test):
        ce = [float(sum((v ** 2).sum() for v in theta[l]) * (k + 1) * 1e-3 + 1.0) for l in [L - 1] for k in range(K)]
        return ce, ce
    local = FL.Fed.local

ok = True
m = Mock(); data = np.random.default_rng(1).random((50, 4))
th = [[torch.randn_like(b) * 0.1 for b in m.B[l]] for l in range(L)]
r1, w1 = m.local(th, data, 3, 0, 0.05, np.random.default_rng(5))
r2, w2 = D.local_masked(m, th, data, 3, 0, 0.05, np.random.default_rng(5), R)
c1 = all(torch.equal(a, b) for l in r1 for a, b in zip(r1[l], r2[l])); ok &= c1
print("(1) local_masked(rw=R) == Fed.local bit-exact:", c1)
r3, _ = D.local_masked(m, th, data, 3, 0, 0.05, np.random.default_rng(5), 3)
c2 = all(float(v[:, 3:].abs().max()) == 0.0 and float(v[:, :3].abs().max()) > 0 for l in r3 for v in r3[l]); ok &= c2
print("(2) masked columns zero in the report, leading columns move:", c2)
ys = [[torch.randn(o, R, dtype=torch.float64) for o in OUT] for _ in range(4)]
ks = [0, 1, 3, 4]
ref_w = FL.PI[ks] / FL.PI[ks].sum(); yc = FL.clip_reports(ys)
ref = [-0.1 * 15.2 * sum(float(wi) * y[j] for wi, y in zip(ref_w, yc)) for j in range(3)]
got = D.aggregate_block(ys, ks, [R] * 4, 15.2, 0.1, True)
c3 = max(float((a - b).abs().max()) for a, b in zip(ref, got)) < 1e-12; ok &= c3
print("(3) full-column aggregation == fedlora block aggregation (<1e-12):", c3)
ysm = [[y.clone() for y in ys[i]] for i in range(4)]
for i in (2, 3):
    for y in ysm[i]: y[:, 2:] = 0
got = D.aggregate_block(ysm, ks, [R, R, 2, 2], 15.2, 0.1, False)
lead = [-0.1 * 15.2 * sum(0.25 * ysm[i][j][:, :2] for i in range(4)) for j in range(3)]
tail = [-0.1 * 15.2 * sum(0.5 * ysm[i][j][:, 2:] for i in range(2)) for j in range(3)]
c4 = all(torch.allclose(got[j][:, :2], lead[j]) and torch.allclose(got[j][:, 2:], tail[j]) for j in range(3)); ok &= c4
print("(4) masked columns averaged over full reporters only, leading over all:", c4)
pools = FL.load_pools()
for world in ("X", "S1"):
    a = FL.run(Mock(), pools, world, "COVER-clip", 401, (1.0, 0.5), 12, 0.2, 20.0, eval_every=2)
    b = D.run(Mock(), pools, world, "COVER-clip-r8", 401, (1.0, 0.5), 12, 0.2, 20.0, eval_every=2)
    c5 = np.allclose(a["pc"], b["pc"], rtol=0, atol=1e-12) and a["steps"] == b["steps"]; ok &= c5
    cr = D.run(Mock(), pools, world, "COVER-clip-r2", 401, (1.0, 0.5), 12, 0.2, 20.0, eval_every=2)
    print(f"(5) {world}: run(COVER-clip-r8) == fedlora.run(COVER-clip): {c5}; steps {a['steps']} vs {b['steps']}; "
          f"r2 differs (mechanism on): {not np.allclose(a['pc'], cr['pc'])}")
print("ALL PASS" if ok else "FAIL")
