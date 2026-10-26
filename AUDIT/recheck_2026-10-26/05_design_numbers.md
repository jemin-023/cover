# Design, compute, memory and implementation audit

| Item | Independent result | Scope |
| --- | --- | --- |
| B payload | 30,720 floats/layer;61,440 top2;368,640 all12 | r8, c_attn + attention c_proj + MLP c_proj;1,474,560 bytes full fp32 |
| T4 8×128 top/full | 366.266548224/523.301289984=.6999152405 | FLOP counter dominant operations; .703545836 allocation≈.52% high before crashes |
| T4 8×128 top/checkpoint | 366.266548224/703.589253120=.5205687077 | Allocator.521≈.083% high before crashes |
| T4 wall-clock | top/full.6535125;top/ckpt.4912708 | Hardware-dependent, not equality in time |
| Peak increment | 797.0288 /1518.1553 /741.8579 MiB | Top/full/checkpoint; temporary gradients/tensors included |
| Initial sketch | 638.510432256 GFLOP;1608.2178 MiB increment | One dense-gradient benchmark; whole sketch accumulation/SVD/communication not fully measured |
| Small-net ideal MACs | 12,480 full;6,208 top;18,112 checkpoint | Analytic FFA model, not executed NumPy count |
| Six-layer ideal MACs | 24,000 full;11,968 top | Approximation, not benchmark |
| C3 budget | 6208/18112=.3425414 | Two-step device has31.49% zero planned steps under rounding distribution |
| Core server | O(received parameters), O(total B) momentum | Optional memory/borrowing adds K×B state and solves; separate from checkpointing |
| API | PEFT suffix targets include both c_proj modules; Flower numeric MetricRecord now correct | No pinned installed Flower integration/equivalence test |

The supplied bench_cost.py measures repeated SGD steps with a CUDA allocator baseline and torch FlopCounterMode. The table is reproducible from stored JSON, not independently remeasured on hardware here. The counter need not count every elementwise/normalization/optimizer operation, and a one-step peak is not whole-run setup memory. Checkpointed memory superiority is shown on the stored configurations, not every device. Per-layer clipping is present in fedlora.py and the detailed spec, but absent from SUBMISSION’s main method diagram. The reach-sketch setup restricts weak gradient queries; its performance comparison succeeds, but setup still costs work and memory.

See new_results.json cost for all six benchmark records, math_design_output.json for operation derivations, and new_theory_output.json for crash accounting. The older erroneous49k/295k payload and .23GB memory estimate are now explicitly corrected.
