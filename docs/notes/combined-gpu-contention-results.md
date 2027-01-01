# Combined GPU contention results (#35)

[Issue #35](https://github.com/ThePyProgrammer/argus/issues/35) completed the fixed offline [protocol](combined-gpu-contention-protocol.md). The measured benchmark revision was `e435072bf75e5780a29045f0f974c77b38fda25e`, including the protocol frozen at `6e430d568a08450a3cce47c62998e0da67b3a5b6`. All 24 dashboard runs and three isolated companion runs completed. Each dashboard run contained 20 warm-up and 100 timed two-camera pairs. The companion preflight was a separate, untimed attempt.

## Recommendation

- With the dashboard alone, opt-in CUDA SLAM plus CUDA YOLO qualifies. Complete-pair p95 fell 29.4% (236.4 to 166.8 ms), capture-to-pose p95 fell 29.4%, and frame-to-detection p95 fell 51.6%. Median run throughput rose from 5.66 to 9.76 pairs/s.
- With the specified independent companion job active, CPU/CPU is the fastest complete-pair configuration. All three CUDA alternatives fail the frozen latency gate. Loaded CPU/CPU p95 is 293.2 ms, 24.0% slower than idle CPU/CPU. Loaded dual-CUDA p95 is 486.7 ms, 191.7% slower than its idle counterpart.
- The companion concurrency gate (no more than 5% pair-p95 regression for the selected dashboard configuration) fails. Schedule this batch work separately from latency-sensitive dashboard operation. There is no production backend or scheduler change in this exploration.

## Dashboard timings

Values are medians of three independent run medians/p95s in ms. Every stage is measured with the existing offline pair barrier. The changes compare the p95 of each configuration to CPU/CPU under the same load.

| Load | SLAM | YOLO | Pair median/p95 | Capture-to-pose median/p95 | Frame-to-detection median/p95 | Pair p95 change | Pose p95 change | Detection p95 change | Pairs/s |
| --- | --- | --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| Idle | CPU | CPU | 169.5 / 236.4 | 117.6 / 236.4 | 126.7 / 176.7 | reference | reference | reference | 5.66 |
| Idle | CUDA | CPU | 168.4 / 372.9 | 85.8 / 188.5 | 139.5 / 310.6 | +57.7% | −20.3% | +75.8% | 5.36 |
| Idle | CPU | CUDA | 129.0 / 264.1 | 129.0 / 264.1 | 37.2 / 50.5 | +11.7% | +11.7% | −71.4% | 6.85 |
| Idle | CUDA | CUDA | 93.1 / 166.8 | 93.1 / 166.8 | 57.6 / 85.5 | **−29.4%** | **−29.4%** | **−51.6%** | 9.76 |
| Loaded | CPU | CPU | 198.0 / 293.2 | 132.0 / 282.4 | 158.4 / 227.2 | reference | reference | reference | 4.87 |
| Loaded | CUDA | CPU | 191.3 / 511.2 | 175.9 / 490.6 | 132.4 / 190.9 | +74.4% | +73.7% | −16.0% | 4.38 |
| Loaded | CPU | CUDA | 263.8 / 583.2 | 263.8 / 583.1 | 99.9 / 202.4 | +98.9% | +106.5% | −10.9% | 3.15 |
| Loaded | CUDA | CUDA | 289.9 / 486.7 | 272.5 / 486.7 | 146.9 / 390.8 | +66.0% | +72.4% | +72.0% | 3.53 |

Individual complete-pair p95s, other stage medians/p95s (ms) and sampled global memory (MiB) are below. Memory includes the active desktop and any concurrent process and is not an allocator-only measurement.

| Load | SLAM/YOLO | Pair p95 runs 1/2/3 | Capture | SLAM | Queue | Inference | Min free | Max used |
| --- | --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| Idle | CPU/CPU | 236.4 / 609.0 / 234.4 | 7.2 / 14.3 | 107.5 / 228.8 | 34.7 / 111.6 | 77.9 / 116.6 | 6149 | 1762 |
| Idle | CUDA/CPU | 372.9 / 197.8 / 423.3 | 5.9 / 10.5 | 80.2 / 178.6 | 41.9 / 124.8 | 88.9 / 176.6 | 6040 | 1871 |
| Idle | CPU/CUDA | 273.4 / 264.1 / 254.9 | 8.3 / 15.8 | 117.9 / 254.5 | 8.7 / 32.1 | 25.8 / 37.0 | 5830 | 2081 |
| Idle | CUDA/CUDA | 136.1 / 264.4 / 166.8 | 7.2 / 9.8 | 85.6 / 158.7 | 11.3 / 41.5 | 36.7 / 51.4 | 5924 | 1987 |
| Loaded | CPU/CPU | 293.2 / 262.6 / 503.9 | 9.8 / 12.4 | 121.9 / 276.3 | 39.8 / 142.6 | 93.2 / 147.2 | 5836 | 2075 |
| Loaded | CUDA/CPU | 435.9 / 537.5 / 511.2 | 9.7 / 11.4 | 166.3 / 477.2 | 34.5 / 115.4 | 82.3 / 119.6 | 4937 | 2974 |
| Loaded | CPU/CUDA | 239.4 / 594.4 / 583.2 | 11.7 / 29.0 | 250.2 / 572.5 | 9.4 / 99.6 | 79.1 / 122.0 | 4853 | 3058 |
| Loaded | CUDA/CUDA | 496.8 / 481.4 / 486.7 | 10.7 / 15.5 | 260.4 / 476.8 | 0.5 / 173.8 | 111.5 / 248.3 | 6465 | 1446 |

Same-configuration loaded-vs-idle complete-pair p95 changes were +24.0%, +37.1%, +120.8% and +191.7%, respectively in the order above. Run-level results vary substantially, including idle CPU/CPU from 234.4 to 609.0 ms. This single-host experiment does not isolate GPU scheduling from CPU contention, system state, power/thermal effects or other variance. The frozen recommendation is based on the median-of-three protocol. It is a candidate for further representative integration testing.

## Output and companion evidence

All 24 dashboard cases passed the frozen output gates, including their CPU repeat checks.

- All 240 SLAM camera decisions per run were accepted (including the initial seed), with zero acceptance, rejection, rank or support differences and scored accepted-pose differences of 0 m / 0° against each matched CPU reference. All five refusal fixtures held the prior pose and matched the CPU decision contract. This is numerical equivalence on the fixed replay.
- All 200 timed detector frame identities per run matched, with 145 of 145 one-to-one same-class boxes at IoU ≥0.95. The 37 diagnostic images gave 51 of 51 matched boxes; the near-threshold scan gave 7 of 7 matches. Maximum matched confidence difference across runs was 2.742e-6 (2.235e-6 near threshold). The small external label check gave 8 TP, 3 FP and 3 FN (precision and recall both 0.727). Equivalence and accuracy are separate properties.
- Actual classic GL capture used the same verified discrete renderer. Returned depth matched the archive for all 240 frames per run. Returned RGB matched exactly for 203–213 of 240 frames per run. Both SLAM consumers and the detector's archived camera 0 used the identical archived inputs; the detector's camera 1 used the fixed diagnostic mix. The re-render differences were recorded but did not feed the comparison.
- All device and sampled headroom gates passed; the overall minimum sampled dashboard free memory was 4853 MiB, above 1024 MiB. The isolated companion had 7594 MiB minimum free and 317 MiB peak used. Temporary per-executable graphics selection was restored after the campaign.

All 516 measured companion cycles passed, including 18 isolated and 498 loaded, with 385 complete cycles entirely within dashboard timed windows. Every loaded window contained 21–43 complete cycles and 98.39–99.45% validated temporal overlap. The three fixed render output digests matched the #25 reference at each cycle. Relative to the prior #27 CPU reference, largest root translation/rotation differences were 1.381e-5 m and 0.001240°. Relative to the graph reference, the largest were 4.881e-6 m and 0.001173°. All contact, capacity, clock, control and repeat gates passed.

| Companion environment | Median elapsed cycles/s | Complete in each dashboard timed window | Total cycles |
| --- | ---: | ---: | ---: |
| Isolated | 1.699 | — | 18 |
| Loaded CPU/CPU | 1.175 | 23–39 | 117 |
| Loaded CUDA/CPU | 1.175 | 26–43 | 121 |
| Loaded CPU/CUDA | 1.208 | 21–41 | 129 |
| Loaded CUDA/CUDA | 1.166 | 32–37 | 131 |

Elapsed rates include gaps between completed cycles; individual active-cycle rates and complete cycles per timed dashboard second are separately retained in the comparison JSON. Median loaded companion elapsed rate was 29–31% below the isolated rate.

## Reproduction and limitations

The measured processes ran from 2027-01-01 10:46:21 UTC to 11:08:01 UTC (21 min 40 s wall). Sum of dashboard timed windows was 536.9 s; individual windows were 9.3–39.6 s. Dashboard startup-to-first-pair ranged from 6.3 to 98.4 s, excluded from step timing. Versions match the frozen protocol. The experiment uses one host and fixed images, controls and three repetitions. The results do not validate live exploration or transfer between renderer domains.

Raw local-only evidence lives under `outputs/exploration-planning/combined-gpu-contention/` in the experiment worktree. It includes separate preflight, 24 dashboard, 15 companion report directories with raw stage/decision/box/cycle rows, partials, logs, and sampled device-wide memory. The loaded companion shares its dashboard's memory samples. Run `python scripts/compare_combined_gpu_campaign.py OUTPUT_DIRECTORY` in the dashboard experiment environment to derive a fresh `comparison.json` (the command refuses to overwrite an existing comparison). The CPU reference and all original artifacts remain available locally. No live exploration was attempted.


The focused contract suite (combined contention, classic/Warp benchmark, readback, graph rollout, SLAM and YOLO) passed 21 tests and five subtests in the native optional environment. An earlier sandbox run failed four CUDA kernel cache rename operations; a native retry using a long workspace cache path failed one CUDA output-file open. The final native retry used a shorter workspace-local Warp cache and passed, with no source changes between retries. The native test logs are retained locally alongside the benchmark.
