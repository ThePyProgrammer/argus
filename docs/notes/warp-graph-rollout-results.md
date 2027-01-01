# GPU-resident Warp graph rollout results

[Issue #27](https://github.com/ThePyProgrammer/argus/issues/27) · [Frozen protocol](warp-graph-rollout-protocol.md)

## Decision

For the tested offline 1.2-second flat-ground, two-Go2 open-loop control sweep, recommend the resident single-substep CUDA graph at **32 and 64 worlds**. The 32-world result is particularly consistent, with 2.44× the median complete-rollout throughput of the faster classic reference. At 64 worlds the aggregate gain is 1.40×, with substantial observed run-to-run variability and one paired comparison slower than classic. The displacement and contact-sensitive gates passed at all sizes, while the performance gate kept classic at one and eight worlds. Keep the serial/parallel classic reference and use this candidate only within the tested offline scope. These are short fixed-control rollout observations, not a claim about policy training, safety, contact certification or live exploration.

A separate follow-up audit identified the source of #22's reported contact differences. The original benchmark inspected deprecated `geom1`/`geom2` fields after MuJoCo Warp updated canonical `contact.geom`. The deprecated output exactly reproduced the archived discrepancies, while direct device contact pairs and canonical host readback agreed with classic at every one of the 600 replay substeps. The #22 diagnostic helper is corrected and its original raw results remain available with an explicit correction note.

## Actual implementation and run record

Protocol and candidate commit `9dde187cfab4115aa5f7458c80fc31cb66411f03`; all 48 measured processes used reviewed revision `26fa2eb6acfaf0a60846911cce619a90637b4a7f`. Used Python 3.12.16, MuJoCo and MuJoCo Warp 3.6.0, Warp 1.12.0 and NumPy 2.4.3 in the optional native environment. OpenMP/MKL/OpenBLAS were each requested at one thread, with one or up to eight explicit classic workers. The outer graph encloses a single substep and its device-resident control index, raw contact and sampled state scoring, and increments the index. The same individual operations execute on resident eager Warp. Both GPU arms upload the full control sweep once, reset the complete preallocated Data-array snapshot before each timed rollout and read all requested results only after the full 600-step batch. The CPU serial and per-world-worker methods compute the same scorer and outputs.

The four ten-step one-world smoke processes ran 2027-01-01 04:04:08–04:05:57 UTC and passed control, reset, and capacity checks. The first native eager warm-step/JIT cost was about 100.53 s; the subsequent graph warm-step used the cache (0.69 s, graph capture 109.5 ms). Initialization and compilation are measured separately. The full matrix included one, eight, 32 and 64 worlds, each with three independent fresh processes for each of the four explicit modes. Every process completed two independently reset timed batches of 600 substeps, for **96 completed batches, 2,520 completed independent two-robot world rollouts and 1,512,000 world-steps**. All 48 timed process reports and 96 timed NPZ arrays were retained; eight additional NPZ arrays describe the short smoke replays. There were no failed/omitted planned sizes, capacity saturations, invalid contact IDs, CCD overflow/iteration warnings or CPU warning events. A launcher-only PowerShell formatting error prevented the summary line from printing and gave its wrapper a nonzero status. All 48 individual processes completed and their reports, logs, full input hashes and binary outputs were verified independently afterward. No simulation or computation failure was recorded.

| Worlds | Actual first start–last end (UTC, 2027-01-01) | Matrix window |
| ---: | --- | ---: |
| 1 | 04:06:47–04:08:28 | 1m41s |
| 8 | 04:08:32–04:09:52 | 1m20s |
| 32 | 04:09:54–04:11:26 | 1m32s |
| 64 | 04:11:29–04:14:41 | 3m12s |

The complete timing campaign ran 04:06:47–04:14:41 UTC (7m54s elapsed). These windows include process startup, both timed batches, file retention and gaps between cases. The per-process `wall_ms` includes reset, timed stepping and telemetry, transfer (GPU) and score completion; compressed NPZ persistence is outside timed windows. A world rollout comprises the two Go2 robots for the entire 1.2 s simulated horizon. No live exploration or new acceptance video was run.

## Complete rollout throughput

Medians of the three independent process medians (two complete reset/replay batches per process). One-world parallel configuration has one actual worker. For other sizes it has eight workers. The decision compares against the faster measured classic path at each size.

| Worlds | Classic serial rollouts/s | Classic parallel rollouts/s | Resident eager Warp rollouts/s | CUDA graph rollouts/s | Graph vs faster classic | Graph decision |
| ---: | ---: | ---: | ---: | ---: | ---: | --- |
| 1 | 5.49 | 5.88 | 0.12 | 3.42 | 41.9% lower | Classic |
| 8 | 11.42 | 28.00 | 1.67 | 23.40 | 16.4% lower | Classic |
| 32 | 12.57 | 27.39 | 5.98 | 66.76 | 143.7% higher | Graph |
| 64 | 11.33 | 18.46 | 6.58 | 25.91 | 40.4% higher | Graph, variable |

| Worlds | Classic serial world-steps/s | Classic parallel world-steps/s | Eager Warp world-steps/s | Graph world-steps/s |
| ---: | ---: | ---: | ---: | ---: |
| 1 | 3,292 | 3,529 | 75 | 2,050 |
| 8 | 6,849 | 16,800 | 1,001 | 14,039 |
| 32 | 7,542 | 16,437 | 3,586 | 40,058 |
| 64 | 6,801 | 11,073 | 3,950 | 15,548 |

The resident graph eliminates repeated Python kernel dispatch compared with resident eager Warp. The GPU-only ratio at 32 worlds is approximately 11.17×. Its 32-world throughput also exceeded the best classic reference in all three paired processes. At 64 worlds, throughput did not scale monotonically and the individual graph rates varied from 25.86 to 98.37 rollouts/s. First paired graph throughput at 64 was 5.65% lower than its corresponding 27.41 rollouts/s parallel classic; the other two pairs improved. The frozen aggregate gate passes, but the 32-world batch is a more stable observed choice. Variability also affected the classic CPU and eager GPU processes. Cause was not isolated, so these measurements provide no deterministic latency bound or hardware-independent batch optimum.

### Individual process medians (rollouts/s)

| Worlds | Classic serial, 1 / 2 / 3 | Classic parallel, 1 / 2 / 3 | Eager Warp, 1 / 2 / 3 | Graph, 1 / 2 / 3 |
| ---: | --- | --- | --- | --- |
| 1 | 5.17 / 9.25 / 5.49 | 5.88 / 10.11 / 5.73 | 0.19 / 0.12 / 0.12 | 3.44 / 3.42 / 3.42 |
| 8 | 9.15 / 12.30 / 11.42 | 9.70 / 28.08 / 28.00 | 1.21 / 1.67 / 1.73 | 23.38 / 23.40 / 23.40 |
| 32 | 12.57 / 12.69 / 12.49 | 28.71 / 27.21 / 27.39 | 5.98 / 5.28 / 6.34 | 66.76 / 66.84 / 66.75 |
| 64 | 12.17 / 5.83 / 11.33 | 27.41 / 12.76 / 18.46 | 6.58 / 5.11 / 10.92 | 25.86 / 25.91 / 98.37 |

### Timing stages

Medians of process medians, milliseconds. Wall time and throughput are aggregated independently across measured batches and therefore need not be exact reciprocals. GPU transfer is the one final requested result copy, and scorer includes host scoring after transfer; `physics/collection` includes all step-level contact and state telemetry. CPU work includes equivalent collection without a separate device transfer.

| Worlds | Mode | Startup | Warm step/JIT | Graph capture | Reset | Physics/collection | Transfer | Score | Total wall |
| ---: | --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| 1 | Classic serial | 2945.1 | 0.4 | — | 0.39 | 182.19 | — | 0.53 | 183.29 |
| | Classic parallel | 2778.2 | 0.4 | — | 0.20 | 169.37 | — | 0.55 | 170.23 |
| | Eager | 5433.1 | 1297.5 | — | 1.25 | 8128.77 | 1.66 | 0.60 | 8132.89 |
| | Graph | 5019.8 | 1296.9 | 53.4 | 1.38 | 288.31 | 1.78 | 0.70 | 292.68 |
| 8 | Classic serial | 1648.1 | 1.2 | — | 0.68 | 699.44 | — | 0.77 | 700.90 |
| | Classic parallel | 1510.1 | 1.5 | — | 0.67 | 284.77 | — | 0.55 | 285.95 |
| | Eager | 2756.9 | 810.0 | — | 1.08 | 4797.29 | 1.50 | 0.79 | 4800.77 |
| | Graph | 2661.9 | 681.2 | 30.4 | 0.84 | 338.93 | 1.33 | 0.69 | 341.90 |
| 32 | Classic serial | 1575.0 | 6.5 | — | 2.92 | 2542.55 | — | 1.66 | 2546.99 |
| | Classic parallel | 1544.7 | 6.8 | — | 3.47 | 1164.17 | — | 1.51 | 1168.36 |
| | Eager | 2644.7 | 695.3 | — | 1.38 | 5364.27 | 1.79 | 1.81 | 5369.89 |
| | Graph | 2727.1 | 636.7 | 32.3 | 1.14 | 474.22 | 1.74 | 1.93 | 479.31 |
| 64 | Classic serial | 1700.4 | 13.2 | — | 6.69 | 5637.51 | — | 3.78 | 5647.30 |
| | Classic parallel | 3352.6 | 21.5 | — | 9.55 | 3826.19 | — | 3.01 | 3838.76 |
| | Eager | 3642.8 | 1391.4 | — | 2.80 | 10032.49 | 4.22 | 6.17 | 10047.35 |
| | Graph | 5676.6 | 1394.1 | 50.6 | 1.39 | 2457.01 | 4.03 | 6.64 | 2469.80 |

Startup through warm-step/capture is separate from the two measured batches. The warm-step value combines runtime/JIT loading and one instrumented physics step; the first smoke includes cold native compilation, whereas the timed processes use the cache. The resident arrays and snapshot remain allocated across subsequent batches.

| Worlds | Resident control upload bytes (once) | Reset snapshot bytes | Final device→host bytes per batch | Eager / graph peak device use (MiB) | Headroom |
| ---: | ---: | ---: | ---: | ---: | --- |
| 1 | 57,600 | 84,120 | 1,017,220 | 141 / 173 | Pass ≥1 GiB |
| 8 | 460,800 | 672,904 | 1,350,532 | 141 / 173 | Pass ≥1 GiB |
| 32 | 1,843,200 | 2,691,592 | 2,493,316 | 173 / 173 | Pass ≥1 GiB |
| 64 | 3,686,400 | 5,383,176 | 4,017,028 | 173 / 205 | Pass ≥1 GiB |

The one-time median eager/graph control and contact-table upload times were 0.228/0.250 ms (one world), 0.505/0.386 ms (eight), 1.582/1.540 ms (32), and 4.965/3.399 ms (64). Final array payload includes all sampled qpos/qvel, clocks, control echoes, per-world contact/fall masks, global counters and the continuity world's exact-pair bitset. The 100 ms memory samples are device-wide and empirical. Every GPU run had at least the required free headroom, with more than 7 GiB observed throughout; exact headroom samples and per-run peaks are retained locally. Capacity used the frozen 96 contacts/CCD entries and 192 constraints per world; maximum global detected contacts were 8/64/256/512 at sizes 1/8/32/64, maximum global broadphase candidates 10/80/320/640, with 72 maximum constraints in any world. The pinned CCD interface has no directly exposed count; the conservative broadphase bound and native warning-log checks both passed. No tested size was omitted.

## Trajectory, control, reset and contact gates

All 96 timed batch results reached their expected relative 1.2 s horizon. CPU time samples matched exactly, maximum absolute GPU time error 1.3924e-5 s passed the 5e-5 s gate. Every first/last actuator echo matched the frozen per-world steps and final GPU controls and indices were exactly correct. Both classic paths produced exactly identical arrays across all six complete batches per size and across the serial/parallel comparison. GPU repeated resets and independent eager/graph comparisons passed the frozen tolerances. Across all 2,520 rollouts neither detected gross hazard-category nor base-height fall flags were set. The following are maximum differences across the six graph-versus-faster-classic batch comparisons per size.

| Worlds | Root position error (m) | Root attitude error (degrees) | Final position error (m) | Max foot-duty difference (pp) | Max foot transition difference | Max mismatched world-steps (one batch) | All motion/contact gates |
| ---: | ---: | ---: | ---: | ---: | ---: | ---: | --- |
| 1 | 4.17e-6 | 0.000552 | 2.65e-6 | 0 | 0 | 0 | Pass |
| 8 | 9.14e-6 | 0.000722 | 8.96e-6 | 0 | 0 | 0 | Pass |
| 32 | 1.284e-5 | 0.001100 | 1.205e-5 | 0.167 | 0 | 1 | Pass |
| 64 | 1.337e-5 | 0.001139 | 1.301e-5 | 0.167 | 0 | 1 | Pass |

The differing flag in some 32- and 64-world batches was the `robot_b_RL` floor-contact presence at world 12, substep 250 (CPU mask 157, graph 221). Three of six comparisons at each of those sizes had this single mismatched world-step; no transition count changed and the maximum one-foot duty difference was 1/600 or 0.167 percentage points. Both motion (1 cm / 1° plus hazard and fall) and contact-sensitive (5 pp / 4 transitions) gates pass; the observation does not support bitwise physics identity. Across all GPU eager-versus-graph paired comparisons, worst sampled root difference was 5.36e-6 m, attitude 0.00113°, qpos component difference 2.15e-5 and qvel component difference 0.00989 in their respective units. Across graph resets and independent processes the worst sampled root difference was 5.06e-6 m, attitude 0.00110°, qpos 2.13e-5 and qvel 0.00989. Both were inside the frozen 1 mm / 0.1° / 0.005 / 0.05 gates and ≤2 pp / two transition difference. Continuity world-zero exact geometry-pair bitsets matched across all classic-to-graph and eager-to-graph comparisons for every tested size. The supporting-contact comparisons are restricted to this model, controls and horizon.

## Correction of the previous host diagnostic

The original #22 `contact_pairs` helper read each contact's deprecated `geom1` and `geom2`. MuJoCo 3.6's [official contact type definition](https://mujoco.readthedocs.io/en/3.6.0/APIreference/APItypes.html#mjcontact) declares those as distinct deprecated fields and `geom[2]` as the current identifiers. The installed MuJoCo Warp 3.6.0 `get_data_into` filters `contact.worldid` and copies current `contact.geom` into the host representation; it does not assign the deprecated fields. This allowed stale values to appear after the host `MjData` was reused. The updated helper reads `data.contact.geom` for the active contacts. A new unit test exercises a real MuJoCo contact with deliberately stale legacy fields. The new `scripts/audit_warp_contact_fields.py` runs the exact #22 stream and default capacities, scores direct device arrays, canonical host readback and old legacy views, and reproduces the saved historical rows.

An initial independent diagnostic ran the 600-step continuity replay in 14.42 s. The tracked audit at reviewed correction revision `b02813f03cdc2eac6d8737329d2ede3d575a7d6f` (`bee04bfe4d00d04203b7b27d5659e97299b4a2b4` implementation) ran 2027-01-01 04:18:02–04:18:16 UTC, 13.50 s. Both diagnostics reported identical mismatch counts.

| Comparison over 600 substeps | Mismatched unordered geometry-pair sets |
| --- | ---: |
| Classic CPU vs direct Warp device | 0 |
| Direct device vs canonical host readback | 0 |
| Direct device vs deprecated host fields | 475 |
| CPU canonical vs CPU deprecated fields | 0 |
| Deprecated Warp host vs original #22 archived output | 0 |
| Classic CPU vs deprecated Warp host | 475 |

At first divergence (substep 126), CPU, native device and current host readback all contained `(0,20), (0,32), (0,44), (0,76), (0,88), (0,100)`. Deprecated host fields incorrectly substituted `(0,56)` for `(0,100)`. Subsequent stale fields also produced the apparent inter-robot pair in the old report. The reproduced archived mismatch was a host diagnostic error, not a measured physics pair discrepancy for this continuity replay. The corrected audit's maximum root error was 4.114e-6 m. #22's original timing and separate camera clipping findings remain valid, while its contact interpretation is corrected. This audit does not change the physics solver or the #27 measured kernel.

## Verification and retained artifacts

- `python -m pytest -q --timeout=180 tests/test_warp_graph_rollout.py tests/test_mujoco_warp_benchmark.py` — 9 passed with native optional Warp runtime, including an actual CUDA control order/reset test and canonical current-contact regression. `python scripts/check_provenance.py --check` — 91 components, 616 files, 69 primary sources. `python -m unittest tests.test_provenance -v` — 16 passed. Both the experiment component and corrected #22 diagnostic were reviewed at their actual commits.
- Local evidence under `outputs/exploration-planning/warp-graph-rollout/`: all 48 measured fresh-process `report.json`, every `rollout-1.npz` / `rollout-2.npz`, native logs and GPU `vram.csv`, four smoke reports, `aggregate.json`, `scorer-audit.json`, both `contact-field-audit-*` reports including raw per-step comparisons, and final regression logs. Exact input digests, per-process control hashes, headroom, individual outputs, and all scorer differences are preserved. These large artifacts remain local.
- The 32/64 world recommendation is for the defined short actuator-sensitivity screen and its specified supporting-contact diagnostic. No external-obstacle impact, longer rollout, trained-policy semantics, production simulation migration, renderer qualification or combined use with perception was measured. Original host-driven Warp physics remained slower in #22; graph residency is the distinct tested scheduling path.
