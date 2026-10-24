"""WP2 analysis, as pre-registered in WORKLOG (2026-10-24). `python kill/analyze_wp2.py guard|table`."""
import os
import sys
import numpy as np
sys.path.insert(0, os.path.dirname(__file__))
from analyze import load, paired, wins, line

RES = os.path.join(os.path.dirname(__file__), "..", "results")
S10 = range(10)
KEYS = ("xent", "worst", "mixt", "mean", "jitter", "c4", "c4x", "odrop")


def guard():
    R, best = load(os.path.join(RES, "wp2_guard.json"))
    print("tuned:", {k: v for k, v in best.items()})
    arms = ("OFS+CK a.2", "OFS+CKg a.2", "OFS a.2 prec", "NovaCK", "NovaCKg")
    for a in arms:
        print(f"\n== {a} - FedNova")
        for w in ("S2", "REV", "O", "L"):
            print(f"  {w:4s} " + "  ".join(f"{k} {line(paired(R, w, a, 'FedNova', k, S10), k)}" for k in KEYS[:5]))
    print("\n== H5 (OFS+CKg) and H6 (NovaCKg)")
    for a, tag in (("OFS+CKg a.2", "H5"), ("NovaCKg", "H6")):
        gain = all(paired(R, w, a, "FedNova", "worst", S10).mean() >= 0.01 and
                   wins(paired(R, w, a, "FedNova", "worst", S10), "worst") >= 8 for w in ("S2", "O", "L"))
        rev = paired(R, "REV", a, "FedNova", "worst", S10).mean() >= -0.005
        fpi = all(paired(R, w, a, "FedNova", "xent", S10).mean() <= 0.01 for w in ("S2", "O", "L"))
        lab = ("WIN" if gain and rev and (tag == "H5" or fpi) else "TRADE-OFF" if gain else "NO BENEFIT")
        print(f"  {tag} {a}: keeps worst-client gain in S2/O/L: {gain}; REV harm removed: {rev}"
              + (f"; F_pi guardrail: {fpi}" if tag == "H6" else "") + f" -> {lab}")
    d = paired(R, "REV", "OFS a.2 prec", "FedNova", "worst", S10)
    print(f"  attribution: OFS alone in REV worst {line(d, 'worst')} -> "
          f"{'REV harm comes from the OFS participation correction' if d.mean() <= -0.01 else 'OFS alone does not explain the REV harm'}")


def table():
    R, best = load(os.path.join(RES, "wp2_table.json"))
    hasM = os.path.exists(os.path.join(RES, "wp2_table_M.json"))
    RM, bestM = load(os.path.join(RES, "wp2_table_M.json")) if hasM else ({}, {})
    print("tuned:", {k: v for k, v in {**best, **bestM}.items()})
    arms = ("FINAL", "FedNova", "FINAL-cap", "A5", "MIFA", "CHORUS", "FedAdam", "FedAvg-unif naive", "FedAvg-n naive",
            "NoWeak")
    for w in ("S2", "REV", "S1", "O", "L"):
        print(f"\n== {w}: means over 10 seeds (seeds 40-49)")
        print(f"  {'arm':18s} " + " ".join(f"{k:>7s}" for k in KEYS) + "  per-client acc")
        for a in arms:
            rs = [R[(w, a, s)] for s in S10 if R.get((w, a, s))]
            if not rs:
                print(f"  {a:18s} all diverged")
                continue
            print(f"  {a:18s} " + " ".join(f"{np.nanmean([r[k] for r in rs]):7.4f}" for k in KEYS) + "  [" +
                  " ".join(f"{x:.3f}" for x in np.mean([r['pc'] for r in rs], 0)) + "]" +
                  (f" ({10 - len(rs)} diverged)" if len(rs) < 10 else ""))
        print(f"  FINAL paired vs each arm (FINAL - arm; wins = FINAL better):")
        for a in arms[1:]:
            print(f"    {a:18s} " + "  ".join(f"{k} {line(paired(R, w, 'FINAL', a, k, S10), k)}"
                                             for k in ("xent", "worst", "mixt", "jitter")))
    print("\n== H7: FINAL - FedNova")
    ok = True
    for w in ("S2", "REV", "O", "L"):
        x, m = paired(R, w, "FINAL", "FedNova", "xent", S10), paired(R, w, "FINAL", "FedNova", "mixt", S10)
        c = x.mean() < 0 and wins(x, "xent") >= 8 and m.mean() >= -0.005
        ok &= c
        print(f"  {w:4s} F_pi {line(x, 'xent')} mixt {line(m, 'mixt')} -> {'met' if c else 'NOT met'}")
    for k in ("worst", "mean"):
        x = paired(R, "S1", "FINAL", "FedNova", k, S10)
        ok &= abs(x.mean()) <= 0.01
        print(f"  S1 {k} {line(x, k)}")
    print(f"  H7: {'MET' if ok else 'NOT MET'}")
    if hasM:
        world_m(RM)
    r2r3r4(R)


def world_m(RM):
    print("\n== world M (client 4 memory-bound): means")
    for a in ("FINAL", "FINAL-noCK", "NovaCKg", "FedNova", "A5", "MIFA", "CHORUS", "FedAvg-n naive"):
        rs = [RM[("M", a, s)] for s in S10 if RM.get(("M", a, s))]
        print(f"  {a:16s} " + " ".join(f"{k} {np.nanmean([r[k] for r in rs]):.4f}" for k in ("xent", "worst", "mixt", "c4")))
    x = paired(RM, "M", "FINAL", "FINAL-noCK", "worst", S10)
    f = paired(RM, "M", "FINAL", "FINAL-noCK", "xent", S10)
    g = paired(RM, "M", "FINAL", "FedNova", "xent", S10)
    h8 = x.mean() >= 0.01 and wins(x, "worst") >= 8 and f.mean() <= 0.01 and g.mean() < 0 and wins(g, "xent") >= 8
    print(f"  H8: FINAL - FINAL-noCK worst {line(x, 'worst')}, F_pi {line(f, 'xent')}, c4 "
          f"{line(paired(RM, 'M', 'FINAL', 'FINAL-noCK', 'c4', S10), 'c4')}; FINAL - FedNova F_pi {line(g, 'xent')} -> "
          f"{'MET' if h8 else 'NOT MET'}")


def r2r3r4(R):
    print("\n== R2 / R3 numbers")
    for w in ("S2", "REV", "O", "L"):
        nw = paired(R, w, "NoWeak", "FINAL", "xent", S10)
        weak = [3, 4] if w != "REV" else [0, 1]
        acc = lambda a: np.array([np.mean(np.array(R[(w, a, s)]["pc"])[weak]) for s in S10])
        print(f"  {w:4s} R2: F_pi(NoWeak) - F_pi(FINAL) {line(nw, 'xent')}; weak clients' acc FINAL {acc('FINAL').mean():.3f} "
              f"vs FedNova {acc('FedNova').mean():.3f} vs NoWeak {acc('NoWeak').mean():.3f}")
    for k in ("odrop",):
        print(f"  O   R3: outage drop FINAL - FedNova {line(paired(R, 'O', 'FINAL', 'FedNova', k, S10), k)}; "
              f"FINAL {np.mean([R[('O', 'FINAL', s)][k] for s in S10]):.4f}, FedNova "
              f"{np.mean([R[('O', 'FedNova', s)][k] for s in S10]):.4f}, MIFA {np.mean([R[('O', 'MIFA', s)][k] for s in S10]):.4f}, "
              f"FedAvg-n naive {np.mean([R[('O', 'FedAvg-n naive', s)][k] for s in S10]):.4f}")
    for k in ("c4", "c4x"):
        print(f"  L   R3: departed client {k} FINAL - FedNova {line(paired(R, 'L', 'FINAL', 'FedNova', k, S10), k)}; "
              f"FINAL - MIFA {line(paired(R, 'L', 'FINAL', 'MIFA', k, S10), k)}")
    for w in ("O", "L"):
        print(f"  {w}   R3: F_pi FINAL {w} - FINAL S2 (same seeds) {line(paired_cross(R, w, 'S2', 'FINAL'), 'xent')}; "
              f"FedNova {line(paired_cross(R, w, 'S2', 'FedNova'), 'xent')}")
    print("\n== R4: best-client minus worst-client accuracy gap, and data-rich client 0's accuracy")
    for w in ("S2", "REV"):
        for a in ("FINAL", "FedNova", "A5", "FedAvg-n naive", "FedAvg-unif naive"):
            pc = np.array([R[(w, a, s)]["pc"] for s in S10])
            print(f"  {w:4s} {a:18s} gap {np.mean(pc.max(1) - pc.min(1)):.3f}  client-0 acc {pc[:, 0].mean():.3f}  "
                  f"worst {pc.min(1).mean():.3f}")


def m2():
    R, best = load(os.path.join(RES, "wp2_table_M2.json"))
    print("tuned:", best)
    for a in ("FINAL-OFSg", "FINAL-noCK", "FedNova"):
        rs = [R[("M", a, s)] for s in S10 if R.get(("M", a, s))]
        print(f"  {a:12s} " + " ".join(f"{k} {np.nanmean([r[k] for r in rs]):.4f}" for k in ("xent", "worst", "mixt", "c4", "jitter")))
    x = paired(R, "M", "FINAL-OFSg", "FINAL-noCK", "worst", S10)
    ok = x.mean() >= 0.01 and wins(x, "worst") >= 8
    print("  H8': FINAL-OFSg - FINAL-noCK " + "  ".join(f"{k} {line(paired(R, 'M', 'FINAL-OFSg', 'FINAL-noCK', k, S10), k)}"
                                                    for k in ("worst", "c4", "xent", "mixt", "jitter"))
          + f" -> worst-client criterion {'MET' if ok else 'NOT MET'}")


def paired_cross(R, w1, w2, a):
    return np.array([R[(w1, a, s)]["xent"] - R[(w2, a, s)]["xent"] for s in S10 if R.get((w1, a, s)) and R.get((w2, a, s))])


if __name__ == "__main__":
    {"guard": guard, "table": table, "m2": m2}[sys.argv[1]]()
