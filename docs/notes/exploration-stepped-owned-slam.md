# Stepped owned Go2 capture and actual SLAM qualification (E28 / #12 / #14)

## Frozen decision before evaluation

December 1, 2026. Start `3348db12daf2f3d1da80dc5241f7db3d91b4fb84`, clean working tree verified. Read AGENTS.md and the current #9/#12/#13/#14/#19/#21 criteria. E27 supplies an explicit static empirical policy, but its positive handoff uses a caller-supplied test pose and cannot admit stepped captures. The next demonstrated gaps are **actual tracker wiring** and **source-owned identification of the intervening writers**. Address these before extending the empirical admission domain. No new mathematical error refinement or sensor is proposed.

Implement a source-owned hash chain of successful admitted writer commands (step count, full control vector, reset), rooted in the exact source configuration. Captures carry the immutable chain digest, and redemption checks it under the existing lock. A timestamp/epoch alone cannot distinguish equal-time histories with different controls or step grouping. This binds the cooperative command transcript, not actual GPU pixels, physical motion accuracy or a hostile process. Failed mutation attempts leave the source faulted; no new usable capture can claim successful completion of a failed command.

Add an explicit uncertified initial-pose option to the existing SLAMPipeline. Its default simulator-assisted seed behavior remains. The opt-in owned path supplies a nominal authored seed and no simulator truth, including at bootstrap; seed provenance must describe that actual source. Keep the current ICP/filter/acceptance/rank/reference-retention algorithms and thresholds. A rejected frame retains its accepted reference; rank loss remains permanent. A reset creates a new localization identity and cannot silently retain a map or clear the evidence relationship.

An opt-in owned-SLAM/reference adapter processes the genuine RGB-D pixels with **the real SLAMPipeline** and the existing independent RGB reference/full-cloud computation inside one owned decision. Return a capture-scoped typed observation with tracker result, actual tracking/rank/provider diagnostics, independent candidate and writer transcript identity. Snapshot and wrong/old capture cannot advance the tracker. An exception after tracking may have changed state: latch an adapter fault rather than pretend rollback. Acquisition/localization lifecycle changes require a fresh coordinated adapter; no reset erases rank/map history. This is integration of actual production algorithm components into the owned path, not registration as the default live exploration backend or a completed production provider.

E27's static policy and existing certified-only navigation gate remain unchanged. Stepped candidates, unqualified initial configurations, and the existing depth-only evidence must remain unavailable for operational bounds. A finite stepped experiment can supply a separately reviewable qualification artifact; it cannot silently promote a new empirical policy, authenticate a global frame, establish empty space/collision geometry or complete #13 history/motion handling.

## Frozen stepped campaign

Use two newly specified connected-room/Go2 configurations with the existing E25/E26 static marker/texture/camera recipe, 1920x1440, 70-degree FOV, dense112/64 renderer, configuration1 full depth, source positive finite axial depth<=10 m. Preserve all benchmark obstacles, root camera mounting and unchanged point validity. Do not resize, remove boundary/error-tail points or fit a pose from scoring truth.

| Role / ID | Initial robot A base position (m) | Yaw (rad) |
| --- | --- | --- |
| Development `step-d` | (-4.012,-1.996,.305) | .013 |
| Reserved `step-h` | (-3.984,-2.019,.308) | -.018 |

Robot B remains at(-4,2,.3), yaw pi. Independent markers stay at the existing fixed world locations, not attached to the robot. No reference solver, camera, renderer or allowance tuning uses these outcomes. Run both roles under identical frozen code; reserved failure blocks qualification rather than prompting fallback or a threshold increase. These are two dependent deterministic sequences, not eight independent trials or an all-moving-world guarantee.

For each fresh source, capture bootstrap at time0. Then set both robots' existing position-actuator controls to STANDING_QPOS (24 values), step1, capture; step3 more, capture; step8 more, capture. Four observations at cumulative0/1/4/12 steps, expected simulation times0/.002/.008/.024 s for the unchanged model timestep. Do not set qpos/qvel or teleport the owned source. Replay the same recorded commands in a separately compiled diagnostic scoring model only after estimation; record actual timestep, camera state, qpos/qvel and sensing geometry for each frame. Owned handles and scoring state never enter tracking/reference/provider code. Unit-test physics/render fixtures are not live exploration attempts; no navigation command or exploration decision loop is executed.

Initialize the actual tracker from the nominal authored base transform times the fixed nominal camera mount. Deliberately add +.025 m world X and +.002 rad world-Z camera rotation to that seed, with provenance `authored_nominal_initial_pose_without_error_certificate`. Do not correct it using either scoring truth or the independent reference. This exposes common seed bias and tests actual accepted/rejected reference handling. Track with the existing .03 m voxel setting and numerical thresholds. Initial frame has no measured absolute guarantee merely because the nominal seed is known to the fixture author.

Retain unchanged numerical qualification screens: independent RGB reference translation<=.002 m, attitude<=.0005 rad; every admitted reconstructed point has a sensing-surface witness distance<=.0021002 m; at least400000 points and exact unchanged-mask participation; independent triangle-distance disagreement<=1e-9 m with exact rational first/middle/last/worst probes. Use compiled sensing meshes/boxes at the diagnostic current state, never collision-only geometry or selected-face/first-hit claims. Full-cloud scoring uses fixed65536-point batches and the already corrected zero-tolerance independent checker. Record all unavailable/reference/tracking/rank/error outcomes and descriptive extrema, never average away shared seed bias.

Record the old E27 axial-domain eligibility separately, without expanding it or truncating clouds to fit it. A new observed axial span is measured evidence for this sequence only. To claim the experiment actually exercised camera motion, require at least one non-bootstrap frame per sequence with>=.001 m camera translation or>=.0005 rad camera rotation from bootstrap; retain actual motions even if this screen fails. Pipeline tracking acceptance/rank distribution and drift are measured, not forced acceptance. Any unavailable/rank-lost frame stays unavailable regardless of good independent reference measurements. No useful-motion, safety, real-time deadline or navigation confidence claim follows from the short standing-control transients.

## Software boundary and completion checks

- Verify exact writer chain against an independently computed canonical hash; equal-time different-control/step-group histories differ; refused reentry/invalid controls do not mint a new usable transcript. Step/reset/fault/callback/replay/wrong-camera behavior remains conservative. Preserve all prior capture tests.
- Verify explicit seed copying/validation/provenance/reset, no simulator truth read at bootstrap or later, actual pipeline invocation inside the source lock, full RGB/depth/capture identity and old map consumers' refusal. Default pipeline/provider behavior stays compatible.
- Test missing depth/reference, wrong/superseded/replayed capture, duplicate/backward time, acquisition reset, backend-only reset, retained rejection reference, permanent rank loss, post-tracking exception latching and no stale candidate output. Clearly label synthetic software-test premises.
- Archive source XML, capture RGB/depth, tracker/reference snapshots, full points, scoring meshes/state/distances, command transcripts, config/pixel/file digests, actual wall/finish times and every failed/invalid observation in a new output directory. Source/render/export failure is not a successful qualification result.
- Review changed provenance components and explicit ownership; run appropriate regressions and required provenance checks. Commit small changes and publish/read back partial #12/#14/#19/#21 contributions with #9/#13 operational ownership intact. Do not close any issue without its complete original checklist.

## Results

Pending implementation and evaluation. The frozen plan claims no new successful behavior.
