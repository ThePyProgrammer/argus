# Warp readback and cleanup benchmark results

[Issue #25](https://github.com/ThePyProgrammer/argus/issues/25) · [Frozen protocol](warp-readback-protocol.md)

**Recommendation:** use the CUDA preparation option for the tested offline Warp RGB-D record workloads. All eight size/output combinations passed the frozen 10% median wall-time, exact artifact equality and 1 GiB sampled-headroom requirements. Keep the host implementation available for reference. The central-tile mode is appropriate when an offline consumer genuinely needs only that tile. It provides no evidence for the remainder of the view.

## Actual validation record

Implementation and protocol revision `b51b4d19d20dda9cd32866676d12ba577380cd48`; all successful smoke and timing processes ran at reviewed revision `4542ded7a864d7a8e1524fe04835925430e0e0c0`. Used MuJoCo and MuJoCo Warp 3.6.0, Warp 1.12.0 and NumPy 2.4.3 in the existing pinned optional environment. No live exploration was run.

The input manifests were checked on each process. The six one-world smoke processes ran 2026-12-31 06:49:09–06:49:54 UTC. Twelve completed fresh-process timing pairs each used 20 warm-up and 100 timed render iterations. The paired host and GPU options consumed the same render in each iteration and alternated order. Both full and tile records were produced. There were 2,400 timed artifact pairs, 2,880 including warm-up, plus 12 one-world smoke artifact pairs. Including 100 timed states at each size in three processes, the timing represents 64,800 camera views per output mode. Every pair had byte-identical encoded records. All 72 retained first NPZ artifacts were independently rehashed and their host record dtype, shape, camera/world order, crop and timestamp verified. The raw reports preserve each exact per-iteration record hash.

| Workload | Actual first start–last end (UTC) | Elapsed window |
| --- | --- | ---: |
| Dashboard, 8 worlds | 06:50:15–06:51:22 | 1m 07s |
| Dashboard, 32 worlds | 06:51:24–06:53:55 | 2m 31s |
| Dashboard, 64 worlds | 06:53:57–06:58:48 | 4m 51s |
| E33 native resolution, 8 worlds | 06:58:53–07:27:42 | 28m 49s |

The full timing campaign completed 2026-12-31 07:27:42 UTC, 37m 27s after its first process started. These wall windows include setup, two output modes, both arms, verification and warm-up. Each timed artifact wall value includes the shared transform upload and synchronized render plus its own output preparation, transfer and in-memory NPZ encoding. File-system writing and correctness comparison/hash work are excluded from the per-artifact timers. The campaign did not independently record the comparison/hash duration. No throughput claim includes storage, compression or an existing live consumer.

## Latency and throughput

Medians of the three independent run medians and p95s, measured in milliseconds. Camera frames/s refers to the requested full image or tile record, according to its row.

| Source / worlds | Output | Host median | GPU median | Median reduction | Host p95 | GPU p95 | Host → GPU camera frames/s |
| --- | --- | ---: | ---: | ---: | ---: | ---: | ---: |
| Dashboard / 8 | Full | 63.39 | 55.15 | 13.0% | 105.02 | 85.07 | 231.63 → 269.50 |
| Dashboard / 8 | Tile | 40.43 | 33.16 | 18.0% | 62.30 | 54.27 | 372.19 → 435.34 |
| Dashboard / 32 | Full | 192.91 | 162.30 | 15.9% | 222.92 | 176.77 | 326.75 → 394.32 |
| Dashboard / 32 | Tile | 100.33 | 78.34 | 21.9% | 110.53 | 85.21 | 639.50 → 827.70 |
| Dashboard / 64 | Full | 416.72 | 324.89 | 22.0% | 472.72 | 357.44 | 316.61 → 398.34 |
| Dashboard / 64 | Tile | 191.17 | 147.70 | 22.7% | 211.50 | 164.95 | 689.95 → 908.09 |
| E33 / 8 | Full | 925.35 | 620.88 | 32.9% | 1256.35 | 867.76 | 8.03 → 12.20 |
| E33 / 8 | Tile | 184.14 | 88.71 | 51.8% | 286.64 | 153.47 | 40.36 → 79.26 |

Each independent pair also measured improved median time. Rendering cost is common to both arms, so these are paired estimates of each standalone output path under the specified replay harness. The render-only plus upload median values were 30.21 + 0.78 ms, 74.38 + 1.30 ms, 141.99 + 1.74 ms and 85.19 + 1.07 ms respectively.

| Source / worlds | Output | Host/GPU readback (ms) | Host CPU cleanup (ms) | GPU cleanup (ms) | Host/GPU NPZ encoding (ms) |
| --- | --- | ---: | ---: | ---: | ---: |
| Dashboard / 8 | Full | 8.22 / 7.23 | 7.40 | 0.75 | 17.30 / 16.38 |
| | Tile | 8.37 / 0.47 | 0.43 | 0.66 | 0.31 / 0.33 |
| Dashboard / 32 | Full | 22.68 / 19.73 | 30.69 | 4.01 | 64.69 / 63.38 |
| | Tile | 22.56 / 0.59 | 1.41 | 0.75 | 0.52 / 0.54 |
| Dashboard / 64 | Full | 39.00 / 37.15 | 101.36 | 7.89 | 136.17 / 137.76 |
| | Tile | 41.97 / 0.92 | 5.24 | 0.92 | 1.42 / 1.36 |
| E33 / 8 | Full | 91.52 / 80.07 | 310.40 | 16.81 | 421.67 / 426.53 |
| | Tile | 91.55 / 0.60 | 0.53 | 0.84 | 0.56 / 0.56 |

For full output, the main host cost removed is RGB unpack and depth cleanup. RGB now transfers three bytes instead of the four-byte packed value; depth remains four bytes. NPZ encoding still limits downstream throughput, particularly at native E33 resolution. The tile's host reference already selects its desired pixels before CPU cleanup but must first read both complete packed buffers. The device kernel selects the corresponding pixel indices directly; it still performs the same full render and transfers only the desired pixels. Stage medians do not sum exactly to the median of the per-iteration totals.

| Source / worlds | Full host bytes → GPU bytes | Tile host bytes → GPU bytes | Sampled peak shared device memory (MiB) | Sampled headroom gate |
| --- | ---: | ---: | ---: | --- |
| Dashboard / 8 | 9,830,400 → 8,601,600 | 9,830,400 → 114,688 | 171 | Pass |
| Dashboard / 32 | 39,321,600 → 34,406,400 | 39,321,600 → 458,752 | 243 | Pass |
| Dashboard / 64 | 78,643,200 → 68,812,800 | 78,643,200 → 917,504 | 299 | Pass |
| E33 / 8 | 176,947,200 → 154,828,800 | 176,947,200 → 57,344 | 627 | Pass |

Full output reduces device-to-host payload by 12.5%; the dashboard tile reduces it by 98.83%, the native E33 tile by 99.968%. Bytes are the requested array payload and exclude driver overhead and the small fixed transform upload. Device-wide memory was sampled at 100 ms, with preallocation checks and at least 1 GiB observed free for every timed process. Peak device memory includes the shared renderer and both preallocated candidate output modes; individual arm allocations are not isolated. Exact headroom traces are retained in local diagnostics. E33 32/64 were excluded before timing based on the prior full-resolution preparation cost and large artifact size. Dashboard reached its planned 64-world maximum. There were no failed or omitted sizes within the frozen timing campaign.

### Individual paired median observations

| Source / worlds | Full host → GPU (ms), pairs 1 / 2 / 3 | Tile host → GPU (ms), pairs 1 / 2 / 3 |
| --- | --- | --- |
| Dashboard / 8 | 62.02→53.91 / 98.86→81.71 / 63.39→55.15 | 40.02→33.16 / 59.00→50.25 / 40.43→32.68 |
| Dashboard / 32 | 192.91→162.30 / 248.96→196.40 / 188.04→159.52 | 100.33→78.34 / 109.60→85.37 / 100.13→77.59 |
| Dashboard / 64 | 361.35→311.81 / 487.18→359.61 / 416.72→324.89 | 177.27→133.75 / 201.10→151.05 / 191.17→147.70 |
| E33 / 8 | 1092.09→774.49 / 925.35→620.88 / 895.71→599.75 | 252.00→155.24 / 184.14→88.71 / 179.20→87.45 |

## Output contract and free-space refusal

All output comparisons were exact, including RGB channel bytes, cleaned depth values and validity mask, serialized metadata and NPZ bytes. The synthetic paired GPU tests exercise two worlds, two cameras with different RGB/depth offsets, known packed words, axis order, crop, nonfinite/zero/negative depths, positive near hits, the strict far cutoff and the inclusive 20 m maximum with adjacent float32 values. The actual E33 near-clip case retained the existing Warp hit below the classic configured 8 mm near plane, with 470,596 positive pixels below that threshold and a center reading of 0.00300005 m. This is an observed unqualified Warp sample and continues to be refused as raw free-sensing-volume evidence. The visible control center read 0.24900016 m. The following counts and first full NPZ digests were verified independently after capture.

| Smoke scene | Valid pixels | Center depth (m) | Full NPZ first-record SHA-256 |
| --- | ---: | ---: | --- |
| Dashboard (both cameras) | 74,956 | 4.290427 | `ef49aa8412914b5328bb1a7303cf1eea05b0b3feb2561205f57ed7f3bd01ecc6` |
| E33 baseline | 2,348,374 | 9.612786 | `232e6a8effeb38ab5749e342381328c8dea78d39dd72ce870a68482753f8ebd2` |
| E33 near-clip | 2,415,181 | 0.003000 | `e284f8b80f3699bccd3281578f2bb2087ac27ebe44c886415773dfff275da8ed` |
| E33 small-feature | 2,348,374 | 9.612786 | `232e6a8effeb38ab5749e342381328c8dea78d39dd72ce870a68482753f8ebd2` |
| E33 excluded-geometry | 2,348,374 | 9.612786 | `232e6a8effeb38ab5749e342381328c8dea78d39dd72ce870a68482753f8ebd2` |
| E33 visible-control | 2,348,374 | 0.249000 | `ddda4954dcfbc360b0eb5e7035f714f80bc5367d8a9a733d78ea5a80e3fecca6` |

For every smoke scene and each timed process first full output, the existing consumer refused the raw data for free-sensing-volume evidence. The same Warp clipping behavior is preserved. No new source contract, camera admission, classic equivalence, real-time guarantee or exploration success is established.

## Verification and artifacts

- `python -m pytest -q --timeout=180 tests/test_mujoco_warp_benchmark.py tests/test_warp_readback_benchmark.py tests/bridge/test_metric_depth.py` — 13 passed using the same native Warp runtime/cache as the benchmark. A sandboxed repeat had two cache-directory rename permission errors during native kernel compilation; the native retry passed. No timed case failed.
- `python scripts/check_provenance.py --check` — 89 components, 610 files, 65 primary sources. `python -m unittest tests.test_provenance -v` — 16 passed. The extracted shared renderer function and new offline processing component were reviewed at the implementation commit.
- Local-only evidence under `outputs/exploration-planning/warp-readback-benchmark/`. Each directory has `full-host.npz`, `full-device.npz`, `tile-host.npz`, `tile-device.npz`, `report.json` and `vram.csv`. `aggregate.json` holds all paired summaries and raw per-run summary values; `artifact-verification.json` records the independent on-disk verification. The full source manifests and the E33 fixture files remain in #22's original local archive. The smoke hashes above identify the reference outputs without publishing their large binary records.
- All measured cases pass the frozen gate. Retain host cleanup for CPU comparison and unsupported inputs. This experiment deliberately leaves E33 32/64, camera source qualification (#14), simultaneous use with the other CUDA candidates, disk writing, compression, tracking and live exploration performance outside the evidenced domain.
