# The 15 hardest judge questions, with honest answers

Numbers trace to `PHASE1.md`, `regimes/`, `scripts/*.out`, LM9/LM10 analyses and the B report.

1. **"Your naive FedAvg baseline was never tuned. Isn't the 0.47-nat gap a strawman?"** Partly yes. About two thirds of
   the gap is closed by FedNova-style aggregation alone. Against tuned FedNova-clip the gain is −0.165, 20/20. Stopping
   FedAvg-n at its best stored mark still leaves −0.345, but that mark is the first one, so this is not a bound. A tuned
   FedAvg-n run is [planned / done: fill in].
2. **"When does COVER help, and when doesn't it?"** When some domain's data lives mostly on weak devices: X and QX,
   −0.16, 20/20. When strong devices also hold most of that data (H, Q) it costs about +0.01, and with IID data +0.016 to
   +0.028. We have not tested the cases in between.
3. **"Real deployments rarely have a domain only on weak phones. So is this useful?"** It is useful wherever the weak
   devices are where the unusual data is: field sensors, small branches, specialist users. It is not a general
   accelerator. When no such domain exists, COVER's cost is small, and PP2 deployment roughly halves it (post hoc).
4. **"Who loses under COVER?"** The strong news client, +0.020 vs FedNova-clip (1/20 wins). The data-rich client in QX
   gains almost nothing. The gain goes to the weak domains (legal −0.51, code −0.34).
5. **"Does a data-rich device dominate?"** Not under COVER: its pull is 0.29–0.35 of an equal share, against 2.9 under
   naive FedAvg (LM10, 20/20). Naive FedAvg leaves the weak domains worse than untrained; COVER does not.
6. **"Isn't equal voice exploitable?"** Yes [toy only]. A lying weak client gets ~9× the pull of the same attack under
   FedNova-clip. The clip catches pure scaling, not direction. COVER assumes honest-but-weak devices; it is not a
   Byzantine-robust method.
7. **"What happens if your strongest node dies mid-run?"** SAFE2's trust region holds: in the toy a 3-round loss of
   the three strong nodes explodes 1/100 runs, against 37/100 for FedNova-clip. A long stretch with only a weak device
   reporting still degrades it (+25 %).
8. **"Training was unstable earlier: 6/20 blow-ups."** That was COVER-clip. SAFE2 (robust trust region) had 0 blow-ups
   in 80 LM9 runs, a one-sided 95 % bound below 13.9 % per world. One degraded run (X 175) failed the strict stability
   rule; with PP2 deployment it disappears (post hoc).
9. **"Is the coverage floor proved?"** Not yet. It is derived by hand and checked numerically, and its algebraic core
   is queued for Lean (`lean_wishlist.md` L1). Only what `lean/STATUS.md` lists is called proved. The GPT-2 worlds follow its sign: no
   gain once strong devices hold most of a domain.
10. **"Isn't depth-restricted training of weak clients FedRA's idea?"** FedRA identifies the depth imbalance. Our
    contribution is the equal-FLOP reallocation to full depth, the block-level floor and preregistered GPT-2 evidence.
    We cite FedRA, HetLoRA and FedRolex.
11. **"Why is the weak device paying 6× upload?"** Full depth means every layer's LoRA-B is sent: 1.48 MB per report vs
    0.25 MB. The fix (D4, nested rank) halves it; it is untested on GPT-2.
12. **"Does it work with AdamW, as everyone uses?"** COVER is specified with local SGD. In a toy, local Adam shrinks the
    gain by about 30 %. GPT-2 with AdamW is untested.
13. **"Five clients is tiny. Does it scale?"** Not shown. N = 5 with near-full participation; TinyLlama has 2
    exploratory seeds plus a 6-seed preregistered run (SCALE2) still to read. A 20-client partial-participation run is
    planned after the finals.
14. **"Your PP2 claim in Q, −0.0098 on 10/10?"** It did not replicate on the next 10 seeds (+0.0073, 5/10). Pooled it is
    HL −0.006, 15/20, exploratory. We corrected it.
15. **"Does any raw data leave the device?"** Only LoRA-B tensors leave it. In the demo images every shard was baked into
    every container; [fixed with own-shard mounts / still to fix]. Leakage from LoRA-B has not been measured. The
    median clip needs per-client norms, which plain secure aggregation hides.
