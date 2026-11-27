Title: M6: influence ledger and per-client cost fields in the round events

Label: `flower`. Branch: `flower/m6-ledger`, from `main`. Owner: Surabhi. Read `code/fl/SPEC.md` section 6.1 first.

## Why

The problem statement asks that no client "quietly dominates" the shared model. The demo has to show, per round and per
client, how much each client actually moved the aggregate, and what it cost (bytes, seconds). Tarun draws an
"influence" panel from the event stream. Jemin has already added the optional fields to `events.py`, the spec
(section 6.1) and the tests (`tests/test_m6_audit.py`). You implement the numbers in `core.py`.
**The training and aggregation numbers must not change**: the M1 tests (bit-equality with the reference) must stay green.

## What to emit (all in the round event, see SPEC 6.1 for the exact rules)

Per entry of `round.clients`:

| key | reporting client (`ok`/`crashed`) | other clients |
|---|---|---|
| `influence` | `{"weight": w_k, "clip": c_k, "share": s_k}` | `null` |
| `up_bytes` | `4 * (number of LoRA-B elements in layers lowest..11)` (int) | `null` |
| `train_s` | wall seconds of `client_fit`, float | `null` |

Round level: `down_bytes` = `4 * (number of LoRA-B elements of all 12 layers)`, int.

Definitions (block l, `R_l` = reporters of block l, `B_k` = blocks client k reported):

- block weight `w_{k,l}` = the weight `server_round` uses: `pi_k / pi(R_l)` for FedNova-clip / COVER-clip,
  `n_k / n(R_l)` (`FL.N_FRAC`) for FedAvg-n. `weight` = mean over `B_k`.
- block clip factor `c_{k,l}` in (0, 1]: clipped norm / original norm of the report in block l (1.0 if not clipped; always
  1.0 for FedAvg-n). `clip` = min over `B_k`.
- contribution `C_k` = concatenation over `l in B_k` of `w_{k,l} * c_{k,l} * rep_{k,l}`. For FedAvg-n use the raw delta
  instead of `rep` (that is what the arm aggregates). The factor `-lr * tau_eff` can be dropped. This is before the
  momentum / trust region step. `Delta = sum_k C_k`.
- `share` `s_k = <C_k, Delta> / ||Delta||^2`. The shares of the reporters sum to 1. If `Delta = 0` (nobody reported) all
  shares are `null`. Shares can be negative.

## Where

- `ServerLogic.aggregate_round` in `core.py`: build the `influence` objects and the cost fields while building
  `clients_ev`. `influence` must be present on all 5 client entries of **every** round event (`null` for non-reporters), also
  in rounds without reporters.
- `client_fit`: add an optional key `"train_s"` (float, `time.time()` around `fed.local`) to the returned dict. Existing
  keys unchanged. `aggregate_round` reads `results[k].get("train_s")`; if it is missing (Flower engine, until
  `flower_apps.py` forwards it; that is Jemin's, not yours), omit the `train_s` key of that client.
- Do not copy the aggregation formulas. Do not re-run `server_round`. Get the per-block weights and clip factors without
  changing what `dc_arms.server_round` computes. Recompute them next to it from `reps`, `raws`, `FL.PI`, `FL.N_FRAC` and
  `FL.clip_reports` (clip factor = norm after / norm before). Because this is a new computation, not a copy of the
  aggregation, it is allowed, but it must agree with `server_round` (the tests check it).
- Use `torch.no_grad()`; compute the inner products in float64.

## Do not

- touch protected files (SPEC.md section 1.1; `events.py`, `tests/**`), change a test, or add dependencies;
- change any key of the existing events or any signature in `core.py`.

## Acceptance

1. `cd code/fl && python -m pytest tests/test_m6_audit.py -q`: all pass, **none skipped** (a skip means the fields
   are not emitted yet: "M6 not implemented"). The validator tests already pass; the behaviour tests recompute the ledger
   from the clients' reports (FedAvg-n and COVER-clip, world Q, tiny profile) and also check `up_bytes`, `down_bytes`, the
   data-rich client's weight (FedAvg-n about n_0/n(R) = 0.6 or more, COVER about uniform) and `clip < 1` for an oversized
   weak report.
2. `python -m pytest tests/test_m1_core.py -q` still green.
3. `validate_stream` passes on a stream from `simulate_inprocess` (the M1 event test already checks that).

When it is merged, Tarun can show the influence panel (per-client share, weight, clip, bytes, seconds per round).
