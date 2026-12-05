# MuJoCo Warp offline benchmark protocol

This protocol freezes the inputs and decision rules for [#22](https://github.com/ThePyProgrammer/argus/issues/22). The reference is classic MuJoCo 3.6.0. The candidate is MuJoCo Warp 3.6.0 with Warp 1.12.0, explicitly on CUDA. This experiment covers latency, throughput, and compatibility. Camera qualification, production migration and live exploration are outside its scope.

## Inputs

- Dashboard uses the flat Go2 scene, two robots with the dashboard spawn helper, 320 × 240, five physics substeps per frame and the default 200-step settle. With the viewer and perception disabled, replay a fixed stand and low-speed alternating-turn command schedule. Save the exact XML/assets, compiled model, post-settle integration state, actuator inputs per substep, and CPU-forwarded transforms per frame. Render comparisons use those CPU-forwarded transforms. A separate stepping comparison starts at the saved integration state and applies the same actuator inputs.
- E33 uses the original stationary recipe and four fixed variants from `tests/slam/test_free_space_camera_campaign.py` at 1920 × 1440. Run the original classic owned-capture and refusal checks. Compare both outputs for camera A on all five variants, and use both cameras for timing the full-resolution baseline. Use the calibrated off-axis pixel geometry and known probe depths to distinguish axial depth and ray range. Record raw and cleaned depth, invalid-mask differences, clipping and group behavior, visible-control response and current free-space refusal. Renderer outputs here are offline observations with no source qualification.
- Save each run in a fresh directory below `outputs/exploration-planning/mujoco-warp-benchmark/`. Save package versions, revision, platform, power mode, observed OpenGL vendor/renderer or explicit Warp CUDA device, IDs, dimensions, timestamps, clipping settings and raw timing rows. Keep exact host hardware and driver details with local diagnostics.

## Cases and scoring

| Case | Work | Comparison |
| --- | --- | --- |
| Dashboard bridge | Classic bridge step, both cameras and both ICP/SLAM consumers | Default classic adapter, then the requested discrete adapter if verified |
| Dashboard frozen render | CPU-forwarded transforms, two RGB-D readbacks and depth cleaning, one world | Same input and two consumers on classic and Warp |
| Dashboard replay | Five physics steps per iteration on recorded controls | Classic CPU and Warp CUDA, compare trajectory and contact geometry pairs separately |
| Dashboard batch | One, 8, 32, and 64 worlds, two cameras per world | Report physics and render throughput separately. Identify the classic worker count and stage comparability |
| Stationary E33 | Owned classic capture, Warp ray-cast comparison on the same states, render batch starting at one world | Only try larger batches when their minimum output allocation fits with at least 1 GiB device headroom. Stop on allocation failure or inadequate measured headroom |

Start each timed run in a separate process. Report process/workload startup separately, then discard 20 warm-up iterations and collect at least 100 timed iterations in each of three runs per runnable case. Report median and p95 in milliseconds and for batch cases completed world-steps/s and camera frames/s. Capture-to-consumer spans the arrival of the frozen state at the capture harness through the second consumer. Log classic render, readback, and metric-depth conversion as one combined measurement where the public renderer combines them. Synchronize Warp work around timed boundaries and measure transfer, unpacking and depth cleaning separately where supported. Record contact/constraint capacity exceedances and device-wide VRAM before startup and sampled during each run, with measurement limits. Preserve the first omitted or failed batch and its reason.

Require at least 10% lower median capture-to-consumer latency and no p95 regression against the fastest verified classic adapter in paired single-world runs, or at least 10% higher batch throughput against a comparable classic case. A positive feasibility recommendation additionally requires at least 1 GiB measured device headroom and no unresolved overflows. Missing device verification, memory, comparators, or sufficient repetitions leave the corresponding recommendation inconclusive. Camera differences must be reported even when timing passes.
