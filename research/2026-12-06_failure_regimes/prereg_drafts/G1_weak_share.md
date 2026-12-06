# G1 draft: where does the X win end? (weak-only share sweep)

- **Question.** Does SAFE2 still beat FedNova-clip when a fraction f of the legal and code training blocks is held by
  the strong clients (0–2) instead of the weak devices?
- **World "Xf".** X, except that a fraction f of client 3's legal blocks and client 4's code blocks is moved to clients
  0–2, in proportion to their size. The weak devices keep their remaining data, which is pure.
  - Strong clients' sizes grow by the moved blocks; total data is unchanged.
  - **Test sets exactly as X** (client k = domain k). This avoids the H/Q test dilution.
  - Weak-only share = 1 − f.
- **Arms:** SAFE2 (`COVER-rtr2-r0-clip`, hp (1.0, 0.5)) and FedNova-clip (LM9 hp).
- **Design:** f ∈ {0.5, 0.75}, i.e. share 0.5 and 0.25; dev seeds X 170–172. 2 × 2 × 3 = 12 runs = 1.2 T4-h.
  Optional f = 0.25: +6 runs.
- **Reading (dev, descriptive).** A per-seed paired d = F(SAFE2) − F(FedNova-clip).
  - The prediction "win only at share ≥ 0.75" fails if d < −0.05 on 3/3 seeds at f = 0.5.
  - "COVER needs a nearly weak-only domain" is supported if d ≥ 0 on 3/3 seeds at f = 0.5.
- **Confirmatory follow-up, if decisive:** fresh seeds 500–509, the same two arms, the f where the dev sign flipped.
  Primary rule: d < 0 by the exact sign test (Holm across f values).
