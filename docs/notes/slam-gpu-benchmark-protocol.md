# RGB-D SLAM GPU comparison protocol

[Issue #23](https://github.com/ThePyProgrammer/argus/issues/23) measures whether an opt-in accelerator can return the same supported poses sooner. The production bridge, SLAM backend selection and evidence contract are outside this experiment.

## Frozen inputs

Use the 120 consecutive post-settle integration states in the #22 flat two-Go2 dashboard replay. Verify the saved input, compiled model and integration-state hashes before rendering. Capture both cameras at 320 × 240 and camera A at 640 × 480 for the denser workload. Use classic MuJoCo 3.6.0, verify the actual GL adapter, and archive raw RGB, cleaned axial depth, timestamps in seconds, the intrinsics and fixed mounts, offline reference poses, and per-capture latency. The second resolution uses the same model and motion with a denser sampling lattice. Preserve the source identity and output digests. All tests are offline.

Replay exactly the archived bytes with cloud configuration 1, 0.03 m voxel size and a common explicit identity seed. Reference poses are expressed relative to the first camera exposure for offline error scoring. They are excluded from the SLAM input. Exercise separate rejection cases for missing and cleaned-invalid depth, low overlap and insufficient spatial support. Keep the observed first failure and score both branches.

## Timing and decision

Profile the CPU path first with the existing Open3D legacy point cloud, SciPy tree and conditioned point-to-plane solve. Timer windows include projection, cloud preparation, alignment and map maintenance. Choose one measured stage for the first candidate. Compare three separate CPU and GPU processes per workload with the same native thread settings, 20 warm-up frames and 100 timed frames. Alternate run order. Include transfers and synchronization in candidate processing times. Report startup and sample device-wide memory at 100 ms. Capture-to-pose uses the archived classic capture time and actual consumer time for each frame. Report replay-only timing separately.

Recommend the opt-in experiment only for a workload with at least 10% lower capture-to-pose p95, equivalent frozen tracking, reason and pose-support decisions, and at most 0.01 m and 0.5° paired accepted-pose difference per frame. Report reference error, counts, ranks, cutoff behavior and all score failures independently. Preserve CPU refusals, compare CPU repeatability and record any changed geometric or numeric assumption. A CPU recommendation or inconclusive result can complete the experiment.
