# RGB-D SLAM GPU comparison protocol

[Issue #23](https://github.com/ThePyProgrammer/argus/issues/23) measures whether an opt-in accelerator can return the same supported poses sooner. The production bridge, SLAM backend selection and evidence contract are outside this experiment.

## Frozen inputs

Use the 120 consecutive post-settle integration states in the #22 flat two-Go2 dashboard replay. Verify the saved input, compiled model and integration-state hashes before rendering. Capture both cameras at 320 × 240 and camera A at 640 × 480 for the denser workload. Use classic MuJoCo 3.6.0, verify the actual GL adapter, and archive raw RGB, cleaned axial depth, timestamps in seconds, the intrinsics and fixed mounts, offline reference poses, and per-capture latency. The second resolution uses the same model and motion with a denser sampling lattice. Preserve the source identity and output digests. All tests are offline.

Replay exactly the archived bytes with cloud configuration 1, 0.03 m voxel size and a common explicit identity seed. Reference poses are expressed relative to the first camera exposure for offline error scoring. They are excluded from the SLAM input. Exercise separate rejection cases for missing and cleaned-invalid depth, low overlap and insufficient spatial support. Keep the observed first failure and score both branches.

## Timing and decision

Profile the CPU path first with the existing Open3D legacy point cloud, SciPy tree and conditioned point-to-plane solve. Timer windows include projection, cloud preparation, alignment and map maintenance. Choose one measured stage for the first candidate. Compare three separate CPU and GPU processes per workload with the same native thread settings, 20 warm-up frames and 100 timed frames. Alternate run order. Include transfers and synchronization in candidate processing times. Report startup and sample device-wide memory at 100 ms. Capture-to-pose uses the archived classic capture time and actual consumer time for each frame. Report replay-only timing separately.

Recommend the opt-in experiment only for a workload with at least 10% lower capture-to-pose p95, equivalent frozen tracking, reason and pose-support decisions, and at most 0.01 m and 0.5° paired accepted-pose difference per frame. Report reference error, counts, ranks, cutoff behavior and all score failures independently. Preserve CPU refusals, compare CPU repeatability and record any changed geometric or numeric assumption. A CPU recommendation or inconclusive result can complete the experiment.
## Selected correspondence experiment

On the initial classic archive, the Python profiler recorded 6.47 s in alignment out of an 8.44 s profiled dashboard window. Profiling is used to select the stage. Fresh-process A/B timings exclude the profiler. Freeze a fresh verified discrete classic archive for both comparison branches. The initial integrated archive and profiler output remain available.

Compare the existing unbounded SciPy nearest query, a SciPy query with its caller's 0.09 m bound, and a Warp 1.12.0 CUDA hash grid using float64 points. In the existing alignment the strict distance mask discards all points outside the bound. Retain the CPU solver, float64 residuals, acceptance gates and all other SLAM code. The GPU only selects a nearest candidate inside the correspondence radius. Re-evaluate selected distances on the host and resolve ties or near-cutoff ambiguity using the original CPU tree. Count those lookups and include all copies and synchronization in the timing. The benchmark swaps the index constructor within its offline process.

The low-overlap and invalid-input replays use ordinary preparation. A separate explicitly prepared rank-one line exercises the rank refusal directly. Include a CPU repeat comparison to check decision and pose repeatability. Report per-case medians of the three run medians and p95 values and preserve each individual pair. Use the bounded CPU result as an additional opt-in comparator when it passes the same correctness checks. The nominated deployment decision also requires at least 1 GiB sampled device headroom.
