"""Re-read code/results/lm/separability.jsonl (read-only) and test the 'sibling lookup' null:
if the ridge predictor only finds the 3 same-domain sibling shards, within-err ~ (4/3)*noise_share
and err_sig ~ (1/3)*share/(1-share)."""
import json, numpy as np, sys
rows = [json.loads(l) for l in open(r"D:/iitb/code/results/lm/separability.jsonl")]
print(f"{len(rows)} rows")
print("world seed at                         | within err  4/3*share | err_sig  null_sig | new err  new_sig")
W, P, S, PS, NEW = [], [], [], [], []
for r in rows:
    w = r["within"]; n = r["new"]
    sh = w["noise_share"]; e = w["cv"]["err"]; es = w["cv"]["err_sig"]
    pred = 4/3*sh; ps = (1/3)*sh/(1-sh)
    W.append(e); P.append(pred); S.append(es); PS.append(ps); NEW.append(n["cv"]["err"])
    print(f"{r['world']:3s} {r['seed']:4d} {r['at'][:28]:28s} | {e:6.3f} {pred:6.3f}     | {es:7.3f} {ps:6.3f}  | {n['cv']['err']:6.3f} {n['cv']['err_sig']:7.3f}")
W, P, S, PS, NEW = map(np.array, (W, P, S, PS, NEW))
print("corr(within err, 4/3*share) = %.3f ; mean ratio err/(4/3 share) = %.3f (median %.3f)" % (np.corrcoef(W, P)[0,1], np.mean(W/P), np.median(W/P)))
A = np.vstack([P, np.ones_like(P)]).T
coef, *_ = np.linalg.lstsq(A, W, rcond=None)
print("OLS within_err = %.3f * (4/3 share) + %.3f" % tuple(coef))
print("new err: mean %.3f, median %.3f, min %.3f, max %.3f; rows with new err<0.8: %d/%d" % (NEW.mean(), np.median(NEW), NEW.min(), NEW.max(), (NEW<0.8).sum(), len(NEW)))
for r in rows:
    if r["within"]["cv"]["err_sig"] < -1: print("err_sig blow-up:", r["world"], r["seed"], r["at"], r["within"]["cv"]["err_sig"], "noise share", r["within"]["noise_share"])
