# Stepped owned Go2 capture and actual SLAM qualification (E28 / #12 / #14)

Follow-up: [E29 stepped empirical publication](exploration-stepped-empirical-policy.md)
consumes these actual tracked/reference observations under an explicitly selected
closed policy. E28 default intake and the historical qualification results below
remain unchanged; no general moving-world or motion permission is inferred.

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

Implemented and evaluated at local, unpushed `b37db2cb4c02f3c03579e6d60e763c3bc450a604`, after frozen criteria `ed31b8760bed39e4463564311e51a71ffaf01c81`. Both newly specified sequences pass all frozen source/reference and motion-exercised criteria. These results close the synthetic-caller-pose and unidentified-writer-history gaps for the scoped intake. They do not extend E27's static admission policy or complete #12/#14 operational acceptance.

### Explain it to me like I'm 10: before and after

Previously the positive handoff was tested with a pose supplied by the test author, and the source recorded when a picture was taken without identifying the exact commands before it. Now the real tracker computes the pose from the same camera data, and the source also records the command history. The tracker kept its starting mistake even while reporting good tracking; the separate marker reference exposed that disagreement. Good tracking and knowing the right place remain different claims.

| Order | Before E28 | After E28 |
| --- | --- | --- |
| 1. Bind source | Capture/lifecycle/epoch/time/pixel identities | Same checks plus **source-owned writer hash chain checked at redemption** |
| 2. Start tracker | Production default reads simulator pose at bootstrap; E27 handoff test supplies a caller pose | Default preserved; owned path **uses a copied, explicitly uncertified nominal seed and supplies no simulator pose** |
| 3. Process | No actual ICP result in the E27 positive handoff test | **Actual ICP and independent RGB-D candidate run inside one owned decision** |
| 4. Evaluate stepping | E26/E27 source qualification is unstepped | **Two frozen four-frame sequences exercise source physics and current moving geometry** |
| 5. Admit map/motion | Static empirical policy and certified-only production gate | Same policies; stepped intake is a candidate, with no new map/history/free-space permission |

### Code changes (TL;DR)

- `src/bridge/capture_session.py`: root `writer_trace_sha256` in the exact source configuration, append canonical command events and bind the current digest into each immutable capture. Redemption checks it with the existing identity/epoch/time checks. Invalid controls/reentry do not append; a failed mutator leaves the source faulted and cannot mint a completed usable capture. Reset retains protocol ancestry and changes the acquisition lifecycle.
- `src/slam/slam_pipeline.py`: optional validated/copied nominal `initial_pose` with explicit `initial_pose_provenance`; default behavior preserved. `src/slam/uncertainty.py` records the actual known uncertified seed source rather than mislabelling an authored seed simulator-assisted. `SensorFrame.ground_truth_pose` may be absent only where the explicitly seeded path supports it. The numerical observation/alignment/filter/acceptance/accumulation body and support-update wiring are AST-equivalent beyond bootstrap selection.
- `src/slam/owned_slam_reference.py::OwnedSLAMReference.process_capture`: one owned source decision runs actual SLAMPipeline and the existing independent RGB-D computation. It owns one acquisition/localization relationship, rejects duplicate or incompatible input before tracker mutation, and latches a partial-processing exception or lifecycle change. No simulator model/data handle or scoring pose is supplied. Diagnostic internal ICP clouds do not constitute independently admitted map history.
- `ObservationIdentity` and E27's identity helper retain the optional writer digest. Legacy/synthetic None remains no attestation. The E27 policy, existing map consumer semantics, obstacles, clearance margins, permanent rank-loss protection and default exploration registration are preserved.

### Source-to-map fields and validity

| Field / output | Units and meaning | Validity / refusal |
| --- | --- | --- |
| Capture `writer_trace_sha256` | Unitless64-hex SHA-256; root schema `owned_writer_trace_v1`; events domain-separated as `owned_writer_event_v1` | Source-minted; exact digest checked under source lock. Hash identifies cooperative command bytes, not actual pose or GPU freshness |
| Writer events | `step.count` positive integer; `set_controls.values` full numeric actuator vector (radians for this Go2 position-target protocol; general units belong to declared model); `reset` explicit event | Different controls or step grouping cannot silently alias the qualified transcript; failed writers yield no usable new capture |
| `TrackedCameraPose` | Immutable world-from-camera rotation (unitless) and translation(m), uncertified seed source, complete source/capture/clock/acquisition/localization/camera/map/pixel/writer identity | Actual current tracking attempt; consult `accepted`, rank and retained reference. A held estimate after rejection is not certified at the new capture time |
| Actual registration/provider diagnostics | Pose support state/rank, current simulation time(s), accepted-reference time(s), accepted increments, seed provenance and persistent history-loss state | Rejection retains old reference; rank loss persists; backend/source lifecycle change cannot silently reset it |
| `SceneRGBDResult` | Independent candidate world-from-camera pose and complete camera-frame points(m), same owned capture binding and checked nominal audit | Reference dropout retains no old candidate/cloud; no operational metric bound is inferred |
| `owned_slam_rgbd_observation_v1` | Kind `capture_bound_tracked_rgbd_candidate`, immutable snapshots and wall elapsed(s) | `processed` means the attempt completed, not accepted tracking or certified accuracy. Invalid/partial failure exposes no stale/partial result; post-tracking fault latches |
| Existing map/clearance evidence | All certified translation/attitude/point/history fields remain null | E27 empirical preflight and current certified-only gate reject this candidate type; #13 owns history/body/future motion, #19 actual occupied/free/unknown updates |

### Frozen campaign measurements

All8 independent-reference and full-source-cloud observations pass. The two bootstrap frames have seed rank0; all **six stepped ICP alignments are accepted with rank6**. The two sequences each execute12 physics steps / .024 s; this is24 physics steps total across two separate sources. Actual camera displacement reaches **21.4271 mm** in development and **22.2183 mm** in reserved, satisfying the predeclared1 mm motion screen. Final rotation from bootstrap is.53794/.49513 mrad. These are short standing-actuator transients, not walking or navigation progress.

| Sequence / cumulative steps | RGB position error(mm) | RGB attitude error(mrad) | Maximum sensing-surface witness(mm) | Tracked position error(mm) |
| --- | ---: | ---: | ---: | ---: |
| Development /0 | .073790 | .026210 | .690614 | 25.000000 |
| Development /1 | .076794 | .029328 | .691597 | 24.999647 |
| Development /4 | .068769 | .039907 | .689340 | 24.998737 |
| Development /12 | .095435 | .040005 | .688678 | 24.999815 |
| Reserved /0 | .085718 | .043608 | .685703 | 25.000000 |
| Reserved /1 | .077649 | .036224 | .685920 | 25.000442 |
| Reserved /4 | .048199 | .022505 | .687906 | 25.001436 |
| Reserved /12 | .090265 | .027784 | .686205 | 25.000265 |

Across **18,844,142** admitted points, no surface-distance criterion exceedance occurs; every point matches the unchanged full depth mask. Worst independent pose error is **.0954352 mm / .0436083 mrad**, below unchanged2 mm/.5 mrad targets. Worst sensing-surface witness is **.691597 mm**, below unchanged2.1002 mm. Actual axial samples span **.483954519--9.634996414 m**; every frame also fits E27's old axial span, but the new source configuration/writer history still does not fit E27's static policy. No points were removed or thresholds widened to force eligibility. Maximum independent-oracle disagreement is1.98327e-16 m;40 exact rational probes verify selected closed-triangle witness computations. Proximity remains existential sensing-surface consistency, not a unique correspondence, first-visible return, empty ray or collision representation.

Accepted stepped fits have fitness.999094--1.0 and Euclidean correspondence RMSE4.307--7.291 mm, yet retain **24.9987--25.0014 mm** translation and **1.9968--2.0002 mrad** attitude error from the deliberately biased seed. This is an actual-camera demonstration that accepted full-rank relative tracking does not establish absolute accuracy or erase common seed error. The RGB reference is independent of that seed/ICP input, but shares nominal source/calibration/world assumptions; these cases do not establish physical/global metrology or exclude common coherent frame/driver faults.

Independent candidate unavailable frequency is **0/8**; numerical support is present8/8 (including two initial seeded states). The existing production depth-only provider remains metric-unavailable **8/8**, and all new observations deny operational updates. Good independent candidate availability does not repair an arbitrary lost rank chain or supply map history. The boundary tests separately exercise permanent rank loss, later good relative fit, rejection retention, stale/missing and reset inputs.

### Verification, cost and provenance

The campaign's reporting test passes in **193.77 s**, and its measured acquisition/processing/scoring/archive loop costs **187.967333 s**, finishing `2026-12-02T04:47:11.415331+00:00` (**December1,2026,11:47:11 Eastern**). Per-frame capture costs.274--1.977 s (including lazy renderer setup), actual tracking/reference/full-cloud processing1.256--1.518 s, and offline all-point scoring7.958--8.376 s. Archive/setup/hash costs are included separately in the report/total. Simulation remains paused while processing each capture; its represented age is0. No hard wall deadline, controlled throughput claim or latency confidence follows.

**211 initial boundary/regression checks pass in58.59 s. The final broader selection passes603 tests in122.62 s**, with one completed long Go2 transfer campaign deliberately deselected. It includes explicit-seed/no-truth, real ICP motion/default-pipeline/surface preparation, writer/capture concurrency/refusal, actual owned adapter, E27 empirical handoff, E23 occlusion/empty-volume/representation, camera calibration/mount and historical-map/navigation consumer cases. Software fixtures with patched images/reference/alignments are explicitly labelled synthetic; only the separate unpatched campaign establishes these finite actual-source measurements. No test or campaign-criterion failures occur in this E28 stage, and no older failed artifact is rewritten.

All **44** campaign archive hashes verify. Every capture RGB/depth digest, full point digest/count, manual nominal-K unprojection, source writer chain and shared capture/localization identity verifies. Diagnostic MJB/qpos/qvel camera and full sensing-mesh roundtrips reproduce every saved reference exactly, and archived reference/tracker errors and distance-array maxima recompute. Fourteen protected registration/rank/reference/depth/map/guard/bridge source files remain unchanged from3348db1, and the core pipeline numerical body/support wiring AST is unchanged. These are reproducibility checks, not independent physical truth.

Provenance passes **78 components/568 files/55 primary sources**; all **16 checker tests pass in.245 s**. Seven changed/new components are explicitly reviewed and new files owned. Catalogue/capability descriptions distinguish actual component reuse from a default exploration backend and a new empirical admission policy. No new dependency or peer-reviewed/certified claim is introduced.

Local-only evidence is `outputs/exploration-planning/independent-evidence-14/stepped-owned-slam-01/`: original eight-frame JSON report,44 XML/MJB/RGB/depth/points/state/mesh/score archives, boundary/campaign/regression/provenance logs, `verification-01.json` and issue publication/readback records. The campaign is a unit-test physics/render fixture, not live exploration; no video is required or missing.

### Completion and concrete next handoff

The frozen actual-tracker/writer-history intake and stepped qualification deliverables are supported. The next #12 policy decision should consume these **actual** tracked/reference observations inside the existing source decision, bind an explicitly versioned empirical allowance policy to source configuration, inspected reference/software identity and checked writer protocol, and preserve refusal outside the qualified scope. The E27 discrepancy composition is already specified; do not replace it with confidence from fitness or a fitted maximum. Extending admission beyond this short protocol needs separately frozen source/motion applicability evidence, not dropping the epoch check or assuming any command at the same time is equivalent.

#13 must retain genuine accumulated-map and imported/floor/trajectory history, body/mount/collision/stopping/future-motion ownership. #19 still needs real occupied/free/unknown update/conflict rules and cannot clear unseen space from these surface witnesses. #21's broader seven-method naming/alias checklist and #9's useful-motion/live comparisons remain open. This contribution supplies no first-visible/empty-volume/collision evidence, no map-history zero, no new runtime motion permission and no completed default production integration. Original issue bodies/checklists remain intact; all six issues stay open.

### Verified GitHub handoff

Exact saved field notes read back on [#14](https://github.com/ThePyProgrammer/argus/issues/14#issuecomment-7335412497), [#12](https://github.com/ThePyProgrammer/argus/issues/12#issuecomment-7335412912), [#13](https://github.com/ThePyProgrammer/argus/issues/13#issuecomment-7335413318), [#19](https://github.com/ThePyProgrammer/argus/issues/19#issuecomment-7335413683), [#21](https://github.com/ThePyProgrammer/argus/issues/21#issuecomment-7335414106), [#9](https://github.com/ThePyProgrammer/argus/issues/9#issuecomment-7335414509). Original #9/#12/#13/#14/#19/#21 bodies/checklists and open states are verified unchanged. Native #14 blocking #12, #12 blocking #13 and #14/#19/#21 parent relationships are preserved. Local `publication-result.json` retains the saved bodies/readbacks. No issue closed, original criterion narrowed or commit pushed.
