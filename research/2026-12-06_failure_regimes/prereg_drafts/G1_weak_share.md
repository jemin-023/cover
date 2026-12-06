# G1 draft: where does the X win end? (weak-only share sweep)

- **Question.** Does SAFE2 still beat FedNova-clip when a fraction f of the legal and code training blocks is held by
  the strong clients (0–2) instead of the weak devices?
- **World "Xf".** X, except that a fraction f of client 3's legal blocks and client 4's code blocks is moved to clients
  0–2, in proportion to their size. The weak devices keep their remaining data, which is pure.
  - Strong clients' sizes grow by the moved blocks; total data is unchanged.
  - **Test sets exactly as X** (client k = domain k). This avoids the H/Q test dilution.
  - Weak-only share = 1 − f.
- **Arms:** SAFE2 (`COVER-rtr2-r0-clip`, hp (1.0, 0.5)) and FedNova-clip (LM9 hp).
- **Design (changed 2026-12-06, before launch):** f ∈ {0.25, 0.5}, i.e. weak-only share 0.75 and 0.5. Dev seeds
  X 170–172. 2 × 2 × 3 = 12 runs.
  - The first draft had f ∈ {0.5, 0.75} (share 0.5 and 0.25). Share 0.25 lies below H (0.38) and Q (0.47), where COVER
    already loses, so it could not inform the open interval 0.47–1.0.
  - Server steps pinned to X's picks (SAFE2 (1.0, 0.5), FedNova-clip (0.3, 0.5)), not retuned. FedNova-clip's H pick
    is (1.0, 0.5); its X spread over steps is 0.008 nats (lm2t), small next to 0.16 but not next to d ≈ 0.
- **Reading (dev, descriptive).** Per-seed paired d = F(SAFE2) − F(FedNova-clip), F = F_pi (mean test CE).
  - Share 0.75: the prediction "win at share ≥ ~0.75" holds if d < −0.05 on 3/3 seeds, and fails if d ≥ 0 on 3/3.
  - Share 0.5: "win only at ≥ 0.75" fails if d < −0.05 on 3/3; "COVER needs a nearly weak-only domain" is supported
    if d ≥ 0 on 3/3 at share 0.5.
  - Anything else is mixed and is reported as such.
- **Confirmatory follow-up, if decisive:** fresh seeds 500–509, the same two arms, the f where the dev sign flipped.
  Primary rule: d < 0 by the exact sign test (Holm across f values).
