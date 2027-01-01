# MuJoCo Warp benchmark field notes

[Issue #22](https://github.com/ThePyProgrammer/argus/issues/22) compares offline simulation and rendering workloads. The [frozen protocol](mujoco-warp-benchmark-protocol.md) defines the timing and headroom thresholds. Every timed case below uses separate processes, with 20 warm-up and 100 timed iterations per complete process. The work uses classic MuJoCo 3.6.0 and the opt-in MuJoCo Warp 3.6.0 / Warp 1.12.0 path. All runs were offline.

## Stationary camera compatibility

The original E33 model and its four fixture variants were rendered with camera A. The table uses the verified classic integrated adapter as the reference. Counts cover the full 1920 × 1440 frame. Depth error is measured where both engines returned valid depth.

| E33 case | Classic changed depth pixels from its baseline | Warp changed depth pixels from its baseline | Valid-mask disagreements | Shared-valid depth error p95 / max (m) | RGB pixel disagreements |
| --- | ---: | ---: | ---: | ---: | ---: |
| Baseline | 0 | 0 | 3 | 0.000093 / 1.77649 | 2,646,046 |
| Near clip | 0 | 470,596 | 66,808 | 2.83769 / 9.63200 | 2,695,776 |
| Small feature | 0 | 0 | 3 | 0.000093 / 1.77649 | 2,646,046 |
| Excluded geometry | 0 | 0 | 3 | 0.000093 / 1.77649 | 2,646,046 |
| Visible control | 1,024 | 1,024 | 3 | 0.000093 / 1.77649 | 2,646,046 |

For the visible control, the off-centre pixel at (+11, +11) read 0.24899954 m in classic and 0.24900016 m in Warp. Its authored axial depth is 0.24900000 m and its ray range is 0.24903114 m. The observed values match axial depth for this pixel. The near-clip probe was invisible to the classic camera and returned approximately 0.003 m at the centre in Warp. The configured classic near plane was 8 mm. Classic encoded no return near the far plane and Warp wrote zero. Cleaning yielded 416,425 classic and 416,426 Warp invalid baseline pixels. Against the discrete classic adapter, the baseline and visible-control shared-valid p95 difference was 0.00490 m. The near-clip case still had 66,808 validity disagreements. The current empirical consumer explicitly refused free-space requests for all five raw camera cases on both renderers.

The original owned-capture test produced all five artifacts in the benchmark environment. Its two baseline support checks refused the OpenCV 4.13 environment as unqualified, as the existing exact-version guard requires. The test teardown also reported a missing runtime package in that initial environment. The qualified OpenCV 5.0 environment passed the original fixture at `d80f382226ecec80119e18b01aa291ffba2100a7`. Its five unchanged free-sensing and free-collision preflights all refused. The fixture wrote its final artifact at 3:49:11 p.m. ET on December 4, 2026, after 20.02 seconds. The enclosing pytest run reported 21.80 seconds. Both attempts are preserved.

## First campaign timing results

Every entry below summarizes three fresh processes with 20 warm-up iterations and 100 timed iterations each. Latency is the median of the three run medians and the median of the three run p95s. Throughput is the median of the three run rates. The raw reports retain individual results and device identifiers.

| Dashboard case, two 320 × 240 cameras | Capture (ms), median / p95 | ICP/SLAM (ms), median / p95 | Capture through SLAM (ms), median / p95 | Startup to first frame (s) |
| --- | ---: | ---: | ---: | ---: |
| Classic bridge, integrated | 473.51 / 543.64 | 198.42 / 448.81 | 691.45 / 932.82 | 3.76 |
| Classic bridge, discrete | 14.56 / 20.55 | 221.62 / 432.19 | 235.50 / 444.57 | 4.11 |
| Frozen classic, integrated | 458.64 / 521.93 | 199.32 / 447.48 | 659.13 / 928.72 | 3.15 |
| Frozen classic, discrete | 12.54 / 19.00 | 219.84 / 446.83 | 236.26 / 458.98 | 2.23 |
| Frozen Warp, discrete | 35.61 / 42.22 | 170.28 / 221.60 | 205.98 / 262.00 | 4.29 |

The original frozen-render runs above were collected at different times. The interleaved trial uses the same executable and frozen inputs for each pair and is scored separately. The classic bridge's capture interval includes the two `_capture_frame` calls, and bridge step-to-consumer was 693.78 / 935.04 ms integrated and 237.30 / 447.82 ms discrete. CPU physics alone within those steps was 1.24 / 1.89 ms and 1.18 / 2.94 ms respectively.

| Dashboard worlds | Classic steps/s, one CPU worker | Warp steps/s | Classic step interval (ms), median / p95 | Warp step interval (ms), median / p95 | Warp physics peak / lowest free (MiB) | Warp RGB-D frames/s |
| ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| 1 | 6,881 | 66 | 0.72 / 1.16 | 75.81 / 90.37 | 134 / 7,777 | 55.2 |
| 8 | 7,218 | 571 | 5.24 / 8.49 | 70.22 / 82.27 | 134 / 7,777 | 267.8 |
| 32 | 6,334 | 2,292 | 22.41 / 52.31 | 67.26 / 94.75 | 134 / 7,777 | 403.9 |
| 64 | 4,405 | 4,037 | 73.32 / 105.53 | 77.53 / 96.07 | 134 / 7,777 | 424.3 |

Each replay interval spans five physics substeps and includes applying the recorded controls. The synchronized host-driven Warp path showed zero contact, broadphase and constraint capacity exceedances in the twelve timed stepping processes. The classic single-world replay ended at 1.600000 s and the float32 Warp clock ended at 1.599986 s. Across the three 600-step pairs, maximum differences in root position were 3.40 µm for robot A and 4.61 µm for robot B. In every pair, the original legacy host contact diagnostic reported geometry-pair differences on 475 of 600 substeps, first at substep 126. See the later contact-field correction below. The maximum is an observed trajectory difference for this short replay.

| E33 workload, two 1920 × 1440 cameras | Capture (ms), median / p95 | RGB-D frames/s | Discrete peak / lowest free (MiB) | Three-run wall time (s) |
| --- | ---: | ---: | ---: | ---: |
| Classic integrated, 1 world | 424.25 / 488.91 | 4.94 | see WDDM supplement | 332.1 |
| Classic discrete, 1 world | 231.11 / 244.63 | 8.69 | 439 / 7,472 | 226.3 |
| Warp, 1 world | 121.56 / 216.83 | 13.35 | 312 / 7,599 | 90.6 |
| Warp, 8 worlds | 950.61 / 1,110.46 | 16.48 | 606 / 7,305 | 387.5 |
| Warp, 32 worlds | 3,643.44 / 4,230.14 | 17.15 | 1,624 / 6,287 | 1,337.4 |
| Warp, 64 worlds | 7,450.02 / 8,480.46 | 17.04 | 2,968 / 4,943 | 2,707.7 |

The original owned classic acquisition, including capture binding, took 518.85 / 666.66 ms per camera pair integrated and 342.31 / 368.08 ms discrete. E33 timing is stationary acquisition at simulation time 0 s. The independent E33 fixture exercises the owned consumer, and Warp has no paired qualified capture-to-consumer measurement. The render-only case completed the planned full-resolution 64-world maximum with more than 1 GiB of sampled device headroom. Sizes above 64 were outside this matrix. The bottleneck widened on the host at 64 worlds. Its stage medians were 1,670.55 ms for Warp rendering, 795.99 ms for readback, 2,302.44 ms for unpack and 2,460.91 ms for depth cleaning. The rendering benchmark does not include batched SLAM.

Dashboard batches finished at 2:27:24 p.m. ET. The full-resolution Warp render and readback campaign finished at 3:48:46 p.m. ET. The distinct discrete classic timing campaign ended at 3:56:30 p.m. ET. These runs were on December 4, 2026. Process startup, exact UTC end times and active-duration details are in the reports.

## Interleaved single-world decision

Both backends ran from the same disposable Python executable on the same frozen CPU-generated states. The order was classic then Warp, Warp then classic, and classic then Warp. `campaign-03` contains the command and reports.

| Pair | Discrete classic capture through SLAM (ms), median / p95 | Warp capture through SLAM (ms), median / p95 | Warp median change |
| ---: | ---: | ---: | ---: |
| 1 | 135.40 / 259.68 | 128.05 / 166.80 | 5.4% lower |
| 2 | 125.68 / 247.54 | 135.24 / 193.86 | 7.6% higher |
| 3 | 231.13 / 487.05 | 200.33 / 265.50 | 13.3% lower |
| Median across runs | 135.40 / 259.68 | 135.24 / 193.86 | 0.1% lower |

Keep classic for single-world dashboard use. The paired medians missed the predeclared 10% improvement threshold. Warp lowered p95 in all three pairs. Median capture alone was 11.20 ms for classic and 25.11 ms for Warp. The total interval also includes the consumer's processing of each renderer's own pixels. The first frozen pair had equal clean validity masks for both cameras at simulation time 0.41 s. Camera behaviour and SLAM workload can differ across the replay.

Keep classic for the synchronized, host-driven physics replay. Warp trailed the serial reference at all four measured world counts. At 64 worlds it was 8.3% slower on completed steps per second, and the original legacy contact diagnostic reported differences even when both root trajectories stayed close. The later contact-field correction explains this observation. This evidence covers host control upload and synchronization. GPU-resident stepping and CUDA graphs were outside the recorded timing case.

Keep the classic path for owned E33 camera evidence. Warp's single-world acquisition was faster in the measured E33 cases, and the near plane, RGB, and a small number of baseline depth-validity decisions changed. The E33 owned policy applies to its qualified fixture and version domain. For E33 batch acquisition with full host readback, increasing from eight to 64 worlds raised the tested capacity and memory use while observed throughput stayed near 17 frames/s. The E33 matrix includes a one-world classic timing reference. Comparative E33 batch acceleration remains inconclusive.

## Interleaved dashboard batch decision

Each batch pair renders two cameras per world and returns both images to the host. The classic reference renders each world serially with one worker. Both paths render copies of an identical CPU-generated state. The interval includes capture and depth cleaning. The batch comparison excludes SLAM and physics, which were timed separately.

| Worlds | Classic / Warp RGB-D frames/s | Classic capture (ms), median / p95 | Warp capture (ms), median / p95 | Warp peak / lowest free (MiB) | Individual paired throughput gains |
| ---: | ---: | ---: | ---: | ---: | --- |
| 1 | 168.8 / 72.7 | 11.20 / 18.23 | 25.11 / 35.91 | 182 / 7,729 | −51.7%, −59.5%, −66.7% |
| 8 | 183.5 / 245.0 | 85.11 / 103.48 | 64.81 / 74.49 | 182 / 7,729 | +39.3%, +30.6%, +22.5% |
| 32 | 205.5 / 470.5 | 289.15 / 382.99 | 124.91 / 177.62 | 208 / 7,703 | +127.3%, +129.0%, +104.2% |
| 64 | 205.3 / 600.0 | 621.68 / 703.81 | 215.06 / 235.86 | 246 / 7,665 | +196.4%, +150.9%, +194.1% |

Warp meets the throughput and sampled headroom criteria for opt-in offline dashboard rendering at the measured batch sizes of 8, 32 and 64. At 64 worlds it delivered 2.92 times the median classic frame rate. The render test reused classic-generated transforms. The separate Warp physics replay produced lower measured throughput on the host-driven path; the original contact discrepancy was subsequently traced to legacy-field readback (see correction below). This distinction limits the positive result to the measured render-and-readback workload with its different camera semantics. The last paired run ended at 5:29:27 p.m. ET on December 4, 2026. The 64-world paired set took 320.14 seconds across six processes.

## Integrated-adapter memory supplement

The integrated adapter reported zero dedicated memory in the supplemental runs. To observe its actual use, the probe matched the verified renderer's DXGI adapter LUID to the device-wide WDDM counters and sampled typeperf every second. These runs repeated the same workloads after the timing matrix. The counters include other activity on the adapter and can miss short spikes. Shared usage and total committed memory describe different measures. [DXGI adapter identifier](https://learn.microsoft.com/en-us/windows/win32/api/dxgi/ns-dxgi-dxgi_adapter_desc1) · [Windows GPU memory segments](https://learn.microsoft.com/en-us/windows-hardware/drivers/display/gpu-segments) · [typeperf sampler](https://learn.microsoft.com/en-us/windows-server/administration/windows-commands/typeperf)

| Workload | Before shared (MiB) | Peak dedicated / shared (MiB) | Peak committed (MiB) | Samples | Wall time (s) | End time ET |
| --- | ---: | ---: | ---: | ---: | ---: | --- |
| Dashboard classic bridge | 1,468.20 | 0.00 / 3,178.65 | 6,522.12 | 82 | 82.33 | 17:31:43 |
| Dashboard classic frozen render | 2,397.47 | 0.00 / 3,014.38 | 6,375.61 | 69 | 69.34 | 17:32:55 |
| Stationary classic E33 including owned acquisition | 2,474.22 | 0.00 / 3,083.68 | 6,517.98 | 170 | 176.65 | 17:35:54 |

The first sampler invocation failed during process creation. The corrected run and failed log are preserved separately.

## Validation artifacts
The worktree holds 90 complete timed process reports across the original three campaigns. The raw JSON reports, RGB-D arrays, GPU logs, failure logs, SHA-256 input manifests and replay inputs are local under `outputs/exploration-planning/mujoco-warp-benchmark/`. The first Warp stepping attempt failed with an overlong generated Windows cache path. The retry with a short cache path completed, with a 189.07-second first five-step interval and 193.21-second process duration and no observed capacity exceedance in its two intervals. A separate default discrete OpenGL probe refused the integrated renderer. A benchmark-specific Windows preference subsequently selected the requested discrete adapter in a fresh classic context. The E33 compatibility-profile audit refused that context. The harness verified its GL strings independently for timing and retained the audit reason.

The provenance inventory check, all 16 provenance unit tests, all four benchmark contract tests and the qualified E33 fixture passed. The reports identify each measured revision. The paired comparison and the integrated memory supplement recorded `d80f382226ecec80119e18b01aa291ffba2100a7`. The authorship rewrite gives that same file snapshot the commit `6ef62aa629628d87b18fb8475880cdcd17ed0271` in this branch. The original E33 variants and initial smoke attempts identify their own earlier revisions.

## Reproduce the cases

Use Python 3.12 and an isolated uv environment with the following direct dependencies. Each report records all installed distributions. The first cold Warp physics run compiled CUDA kernels on demand. A short cache path avoids Windows path-length failures in generated file names.

```powershell
uv venv --python 3.12 .venv
uv pip install --python .venv/Scripts/python.exe mujoco==3.6.0 mujoco-warp==3.6.0 warp-lang==1.12.0 numpy==2.4.3 scipy==1.17.1 open3d==0.19.0 opencv-python-headless==4.13.0.92 PyOpenGL==3.1.10 glfw==2.10.0 trimesh==4.11.5 pytest==8.4.2 pytest-timeout==2.4.0
$env:WARP_CACHE_PATH = Join-Path ([IO.Path]::GetTempPath()) 'argus22-warp-cache'
$env:OMP_NUM_THREADS = '4'
$env:OPENBLAS_NUM_THREADS = '1'
$python = './.venv/Scripts/python.exe'
$root = 'outputs/exploration-planning/mujoco-warp-benchmark/reproduction-01'
& $python scripts/benchmark_mujoco_warp.py freeze "$root/frozen"
& $python scripts/benchmark_mujoco_warp.py bridge "$root/bridge-classic-1" --expect-gl Intel
& $python scripts/benchmark_mujoco_warp.py render "$root/render-classic-1" --inputs "$root/frozen" --expect-gl Intel
& $python scripts/benchmark_mujoco_warp.py render "$root/render-warp-1" --inputs "$root/frozen" --backend warp
& $python scripts/benchmark_mujoco_warp.py step "$root/step-classic-1" --inputs "$root/frozen"
& $python scripts/benchmark_mujoco_warp.py step "$root/step-warp-1" --inputs "$root/frozen" --backend warp
& $python scripts/benchmark_mujoco_warp.py e33 "$root/e33-classic" --expect-gl Intel
& $python scripts/benchmark_mujoco_warp.py e33 "$root/e33-warp" --backend warp --reference "$root/e33-classic"
& $python scripts/benchmark_mujoco_warp.py e33-timed "$root/e33-timed-classic-1" --expect-gl Intel
& $python scripts/benchmark_mujoco_warp.py e33-timed "$root/e33-timed-warp-1" --backend warp
```

Run each timed case three times in a new process and directory. Pass `--worlds 8`, `32`, or `64` for the batch cases. Record each completed run's sampled memory headroom before increasing the E33 batch size. Match the in-process GL vendor to the intended classic adapter. On Windows, the per-app graphics preference applies to the actual Python image, which can differ from the venv launcher. The discrete measurement used a disposable clone of the same interpreter with a temporary preference scoped to that executable. The harness retained both the observed adapter and the independent compatibility-audit refusal.

The dashboard freeze writes the exact XML, assets, compiled MJB, integration-state vectors and applied controls. Each render process recomputes camera, geom and light transforms with classic `mj_forward` on those vectors. Multiple worlds render identical copies of the same input. Batch physics applies the same recorded actuator stream to each independently stepped world. Classic batch stepping uses one serial worker. Batch render timing includes GPU upload and readback, RGB unpack and host depth cleaning. It excludes ICP. The single-world frozen render includes two SLAM consumers, each with the same explicit nominal identity seed and model camera mount on both backends. The bridge case runs the production bridge and uses its normal SLAM input. Raw row intervals exclude diagnostic validation and telemetry reads. Classic's public renderer combines drawing, readback and metric-depth conversion.

The discrete memory numbers are device-wide samples from `nvidia-smi` at 100 ms intervals. They include any other activity on that device, and short spikes can fall between samples. On Windows the reported `used` and `free` do not sum to the nominal total because the driver reports separately reserved memory. The integrated adapter's allocation is outside the discrete-device samples. Report the observed free minimum and peak used separately. The E33 missing-depth cleaning retains ordinary classic handling. It does not retrofit classic near-plane visibility into Warp, which would require finding the next visible surface after a rejected near hit.

## Later contact-field correction (#27)

The original benchmark helper inspected MuJoCo 3.6's deprecated `geom1` and `geom2` contact fields. The pinned MuJoCo Warp 3.6.0 `get_data_into` implementation populates the current `contact.geom` array, leaving the deprecated fields stale for that reused host data. A subsequent independent 600-substep replay of the same compiled scene and recorded controls during [#27](https://github.com/ThePyProgrammer/argus/issues/27) compared direct device geometry, canonical host readback and the legacy fields. The legacy output reproduced all original archived rows and disagreed with direct device geometry on exactly 475/600 substeps (first at 126). Direct device geometry, canonical host readback and classic CPU contact pairs agreed at all 600 substeps. The helper now reads canonical `contact.geom`. See [the #27 results](warp-graph-rollout-results.md) for the measured revision and additional contact checks. The old reports remain preserved as measured legacy-field output; their purported geometry disagreement was a diagnostic defect. The historical synchronized stepping throughput and camera-evidence limits are unaffected. No general contact or renderer equivalence claim follows from the corrected single-world replay.
