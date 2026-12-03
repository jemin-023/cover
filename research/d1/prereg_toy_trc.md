# D1 toy confirmation (prereg, written 2026-12-04 before running seeds 1000-1999)
Code: research/d1/toy_trc.py + toy_pair.py exactly as on disk now (md5 below). Dev seeds 0-199 used to design TRC.
Hypothesis: in the toy, adding the temporal reference clip (TRC) to the server robust trust region (rtr) reduces
late-training oscillation and the upper tail of the final excess loss, without blow-ups.
Seeds 1000-1999 (n=1000), eta = 0.12 primary (0.08, 0.16 reported).
Pass (all, eta 0.12): (T1) median paired dOsc < 0 with wins >= 600/1000; (T2) q95 of final F lower for rtr+trc;
(T3) blow-ups rtr+trc = 0; (T4) median paired dF <= 0.
d2d7d30d5a2d116f16de705276053f6a  toy_trc.py
fc02d3f0c462bc06f7fa1e8d43bb5484  toy_pair.py
