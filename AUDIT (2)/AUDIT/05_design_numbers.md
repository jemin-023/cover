# Design and overhead audit

| Quantity | Repository | Independent reconstruction | Verdict |
|---|---|---|---|
| Small-net FFA payload | 64→1,088 | 8*8 top;8*(64+64+8)=1,088 full | CORRECT |
| GPT-2 B payload | 49k→295k | 61,440→368,640 floats;1,474,560 fp32 bytes full | WRONG for implemented modules |
| Body-only transformer ratio | .58 | (1+2/12)/2=.583333 | CORRECT as simplified model |
| LM analytic ratio | .704 | 180,512,256/256,574,976=0.703545836 | CORRECT arithmetic; approximate cost model |
| LM timing ratio | .751 | 43.6/58.1=.750430 from rounded recorded timings | CORRECT-BUT-IMPRECISE; raw timer run not repeated |
| Activation memory | 1.4 GB/.23 GB | 1.396703232/.232783872 decimalGB from the supplied heuristic | CORRECT-BUT-IMPRECISE |
| Ideal3-layer step MACs | 12.5k/6.2k/18.1k | 12,480/6,208/18,112 | CORRECT arithmetic for efficient FFA proxy |
| Ideal6-layer step MACs | 24k/12k | 24,000/11,968; ratio2.00535 | CORRECT arithmetic for same proxy |
| C3 allocator | .343 | 6.2/18.1=.342541436; two-step zero allocation probability .314917127 | CORRECT arithmetic; checkpoint execution UNSUPPORTED |
| C3 memory parity | unchanged | No peak memory record and no checkpointing implementation in C3 | UNSUPPORTED |
| Server memory | bufferD; memory-boundKD | Basic COVER/checkpointing need bufferD; KD offsets belong only to optional memory/borrowing | WRONG categorization |
| Server computation | linear or guard ridge solves | Linear received-block aggregation for COVER; ridge guard only optional borrowing | WRONG categorization |
| Extra gradients | 0 | SVD sketch startup and implemented split/secant diagnostics must be counted | WRONG end-to-end |

GPT-2 has c_attn768→2304, attention c_proj768→768, and MLP c_proj3072→768. With A fixed, B has rank times output dimension, so8*(2304+768+768)=30,720 trainable scalars/layer. The shorter c_proj target suffix matches both projection modules. The attention-only payload would be8*(2304+768)*12=294,912, which explains the stale number.

The activation heuristic per layer is s*b*h*(34+5*a*s/h), using s512,b4,h768,a12. Multiplication by 12 or2 gives the table; it is not a measured total VRAM figure. Checkpointing includes boundaries and implementation-specific buffers, so “unchanged” memory is not established.

The ideal3-layer efficient-FFA full step has forward5,632 + input backprop4,608 + projected inputs1,152 + B gradients1,088 =12,480 MAC/sample; top-only 5,632+512+64=6,208. Adding a full forward gives 18,112. For the 6-layer 16→48→48→48→48→48→8 net, forward10,368 + input-back9,600 + projected inputs2,048 + B gradients1,984=24,000; top-two10,368+384+768+448=11,968. These reproduce the design approximations.

Actual smallnet code forms dense weight gradients before projecting them. Its base full dense forward/backward work is 15,872 MAC/sample versus 6,144 top-only, before adapter reconstruction and projection. It also splits local training into two half-batch trajectories and evaluates a full-batch secant after local work. Independent matrix-multiply accounting for the core adapter and batch32 gives 2,063,872 MAC for a2-step full round versus 1,540,608 for a4-step top round (ratio1.340), and 1,339,904 for 1-step full versus 899,584 for 2-step top (ratio1.489). These counts exclude elementwise, optimizer and Python costs, but already refute equality of implemented matrix multiplication work.

Rounding E floor(cs+U)=cs is exact for U uniform on[0,1). With crash probability d and uniform truncation, E completed|allocated s=(1-d/2)s-d/2 for s>=1. For random allocation S, E completed=(1-d/2)E S-(d/2)P(S>0). Thus equal nominal expected steps times an ideal cost does not imply equal delivered work. Device availability, zero allocation and surviving partial work need separate accounting.

The reported LM analytic .704 allocates about 93.75% of the time budget predicted by the rounded .7504 timing ratio. This is conservative in that timing model; it still is not a measurement of equal total compute. Server tuning and SVD startup are not included in the per-round proxy.

Official API verification and its version limitation are in 06_literature_claims.md. Numeric block IDs are valid MetricRecord lists; string block names require ConfigRecord. A hard device crash cannot be assumed to return partial work merely because a simulation returns an update. No actual Flower network execution was validated.

Reproduction: scripts/math_and_design_checks.py → math_design_output.json. Source review: code/smallnet.py, code/deepnet.py, code/lm/fedlora.py, code/kill/confirm_c3_ckpt.py.
