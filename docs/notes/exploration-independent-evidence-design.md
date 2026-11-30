# Independent evidence: provenance, design decision and frozen analysis (#14)

November 28, 2026. Starting HEAD verified as
`f37c4d76e7c6445be515b59c632433ea3f6b5137`. Git reported no changes,
with unreadable ignored `.pytest_cache/` and `outputs/pytest-ipc-issue7-01/`.
Read AGENTS.md, the independent-evidence plan, pose-evidence validation/field
notes, and current GitHub #9/#12/#13/#14 bodies and comments. All four are open;
comments were empty; #14 is the native child and blocking dependency of #12.
All 14 existing issues were checked; no duplicate sensing issue is needed.
Snapshots are local-only under `outputs/exploration-planning/independent-evidence-14/`.

## Explain it to me like I'm 10

The robot has a camera and a drawing of where that camera is attached. Those
are useful inputs, but neither tells us how wrong the measurements could be.
A second ruler must itself have a checked accuracy and must not copy the first
ruler's mistake. Another picture of an identical room cannot tell the rooms apart.

One possible solution is an independent system that identifies the camera's
location and tilt every time we use a picture. We can compare the robot's
estimate with that location, without changing its estimate. We also need to
check the camera's ruler, mounting and capture time separately. These inputs
do not exist here with justified error limits. This document proposes what to
obtain; it does not certify a sensor or make exploration operational.

Parent: [#12](https://github.com/ThePyProgrammer/argus/issues/12).
**How this helps the parent issue (like I'm 10):** this defines which independent
rulers #12 would need and tests the arithmetic they could support. #12 still
owns the production provider; #13 owns saved map errors and future motion;
#9 owns their combined useful-navigation demonstration. #14 remains blocking.

## How the current system works: producer inventory

Inspected repository producers, not only type declarations. Classes below mean:
**nominal/model** is a configured value; **empirical** is a measured finite-case
check; **conditional analytical** is mathematics with stated premises;
**unavailable** means no supporting independent enclosure. No current entry is
a certified runtime error bound. Statistical independence is not required for
worst-case addition; independence of provenance must exclude the demonstrated
shared-fault hypotheses.

| Quantity | Actual producer and consumer | Evidence class / checkable facts | Gap and ambiguity left |
| --- | --- | --- | --- |
| Translation | `sim_bridge.py::_capture_frame()` / `multi_bridge.py::_capture_frame()` read `data.cam_xpos`; `SLAMPipeline.process_frame()` copies `ground_truth_pose` only at the first frame, then chains ICP | Simulator truth; seed provenance explicitly uncertified in `DepthOnlyEvidenceProvider`; no independent absolute position input | No initial or later independently bounded camera position; translated-world and wrong-room alternatives remain |
| Attitude | Same producers read `cam_xmat`; ICP chains relative rotations | Simulator truth / nominal seed; numerical support is separate | No external heading/tilt envelope; rotated-world ambiguity; IMU alone leaves heading and bias assumptions |
| Depth scale/offset/noise | Both bridges call MuJoCo `Renderer.render()` in depth mode; `clean_metric_depth()` invalidates nonfinite, nonpositive, >=99% far-plane or >20 m samples; pipeline filters >10 m | Nominal axial metres, float32. Installed MuJoCo 3.6.0 `rendering/classic/renderer.py::render()` unprojects reversed OpenGL Z in float64 then casts float32; no second depth conversion in bridge | No independently measured scale/offset, quantization/raster/surface/fault enclosure. Units and finite filtering do not distinguish scaled-room/biased-wall hypotheses |
| Intrinsics / rays | `CameraIntrinsics.from_fov()` uses height / (2*tan(fovy/2)), square pixels and principal point `(size-1)/2`; `MultiRobotBridge.camera_intrinsics()` reads compiled `cam_fovy` | Nominal/model. `ExplorationEpisode.from_scenario()` actually constructs SLAM intrinsics with the default 70 degrees; platform `Go2Platform.camera_spec()` authors 70 degrees. Existing oblique-plane regression is empirical, not a global bound | No bounded focal/principal-point/distortion/ray calibration. Generic `src/main.py` call sites also use default FOV. Non-70/asymmetric cameras are not certified by the bridge helper |
| Mounting | `fixed_camera_mount()` reads compiled `cam_quat/cam_pos`; requires direct root-body attachment and fixed mode; frame carries `body_from_camera`; navigation inverts it | Nominal fixed transform; topology check rules out unsupported attachment types | No metrology/flex/thermal/installation envelope. Exact camera localization alone does not establish body pose |
| Freshness / synchronization | Both captures call `update_scene()`, RGB render, depth render without intervening physics step; timestamp is `step_count * dt`; `dt=timestep*sim_steps_per_frame`; settling precedes time zero | Synchronous program order / simulation clock. Provider checks finite strictly increasing observation times, not exposure provenance | No exposure counter, packet binding, independent capture-clock/receive time or clock-error bound. A relabelled frozen packet can have increasing timestamps |
| Correspondence / scene | `depth_to_pointcloud()` unprojects; cloud configuration 1 flips Y/Z; `surface_odometry.align_surfaces()` uses local nearest-neighbor ICP; `PoseChainSupport` latches accepted rank loss | Numerical rank/fitness/residual and fixed coordinate convention; no global association evidence. Other robots also exist in live multi-robot scenes | No unique surveyed landmark identity, global feasible-set enclosure or independently bounded motion/scene domain. Wrong-room, tangential wall motion and moving surfaces remain possible |
| Accumulated bias | Pipeline composes accepted relative transforms, retaining last accepted reference on rejection; provider counts increments, never supplies error magnitudes | Conditional rigid-transform mathematics in the previous validation note; common-bias fixtures show linear accumulation | No bounded seed/increments, joint bias/fault model or external re-anchor. Repetitions cannot remove shared bias; no historical-map certificate |
| Independent motion | Single-robot `MuJoCoBridge.step()` optionally reads named `accelerometer`/`gyro` from `sensordata` each physics substep; `MultiRobotBridge._capture_frame()` leaves `imu_readings=[]`; ICP ignores IMU. OpenVINS may forward IMU to its subprocess | Simulated sensor channel, no calibration/fault envelope. `Go2Platform.extract_state()` reads `qpos/qvel` for locomotion; these are truth, not independent localization evidence. Buffered velocity commands are requested motion | No bounded independent odometry, slip envelope, measured exposure-to-decision travel or angular travel. An IMU availability flag does not certify scale, position or correspondence |

The raw ICP cloud is diagnostic; navigation-map insertion and motion still
require the separate unavailable pose/map contract. No runtime truth is added
by this investigation; the historical simulator-assisted seed stays explicit.

## Design decision D14-1: proposed minimum bundle by function

**Decision for investigation, not an approved hardware choice:** retain #9's
absolute deterministic contract. Do not fit a covariance or finite maximum and
rename it certified. Prefer evaluating independent per-capture pose enclosures
before attempting global nonlinear ICP certification. There is no uniquely
minimal hardware set: a source may supply multiple functions, but none can be
silently omitted. No hardware purchase, installation or backend change occurs.

1. **Versioned metric camera calibration**, tied to camera serial, resolution,
   axis convention, preprocessing, implementation versions and operating domain.
   Bound axial scale, offset, noise, rasterization/quantization and outliers over
   every admitted pixel/range/material/environment. Two independently known,
   separated distances identify affine scale/offset only under an affine model;
   they do not establish nonlinear/noise bounds. Oblique surveyed targets at
   different pixels constrain rays; a frontal plane alone does not calibrate
   focal/principal-point error. Include calibrated reference uncertainty and
   conservative common bias, rather than averaging it away.
2. **Versioned mount metrology** bounding camera-to-body translation and rotation,
   including permitted flex and installation conditions. Bind to the robot and
   calibration revision. This distinguishes identical camera images/poses with
   different body mounting, which camera pose evidence cannot resolve.
3. **An independent pose enclosure at every admitted capture, including the
   first**, in an externally identified metric frame. A surveyed, uniquely
   identified landmark system or external tracker is a candidate, not a selected
   device. Its entire feasible pose set must be enclosed, including survey,
   extrinsics, occlusion, false identification and common bias. It must exclude
   wrong-room identities independently of ICP/depth scale. A second estimator
   using the same uncalibrated images is insufficient. This distinguishes global
   translation/attitude gauge, wrong-room motion, wall-tangential motion and
   accumulated drift. An initial anchor alone does not cover later increments.
4. **Capture/decision binding and domain evidence:** authenticated or otherwise
   justified image identity, exposure counter, camera/reference clock relation,
   capture/receive/decision times, calibration validity, and conservative travel
   envelopes across synchronization error and exposure-to-decision delay.
   The exposure identity must bind image bytes, not just a host timestamp.
   Reject duplicates/replayed exposures and independently unverified static-scene
   conditions; another moving robot cannot simply be called static. This
   distinguishes frozen packets and bounds delay error. Clock checks alone do
   not detect a frozen image producer falsely claiming a new exposure.

For co-temporal independent pose center `(p_ref,R_ref)` with genuine error
envelopes `(t_ref,a_ref)`, the *existing* estimate `(p_hat,R_hat)` satisfies:

```text
t_capture <= ||p_hat-p_ref|| + t_ref
a_capture <= min(pi, angle(R_ref.T R_hat) + a_ref)
t_decision <= t_capture + exposure_to_decision_translation_envelope
a_decision <= min(pi, a_capture + exposure_to_decision_rotation_envelope)
```

These are triangle inequalities, independent of ICP's correspondences and
entire accumulated drift. They bound the unchanged estimate, without correcting
it or replacing its backend. Large disagreement must reject, never snap pose.
Shared error between ICP and the independent source is safe only if that source's
enclosure already covers it. Surveying with the same biased depth camera fails
this premise. Losing a reference makes evidence unavailable immediately; no
dead reckoning through dropout without a separately justified increment bound.
Independent evidence does not clear the permanent accepted-rank-loss latch.

With `p=z*q`, axial error `ez`, nominal ray norm `Q`, and ray error `eq`:
`point_error <= ez*Q + (abs(z_hat)+ez)*eq`. Calibration must cover preprocessing
and actual admitted points. Mount inverse translation error `ec` and camera
attitude `a` add `2*||c_hat||*sin(a/2)+ec` to body-origin error; mount attitude
error also affects body heading and future paths. #13 still owns that propagation,
all old map content, floors/trajectory free space, stopping and future motion.
There is no fabricated zero historical allowance in this proposal.

Alternative sparse anchors require a globally bounded relative-motion feasible
set and bias accumulation between anchors; IMU/wheel/leg odometry without a slip,
bias and fault envelope does not suffice. A relative/joint-clearance or
probabilistic alternative requires a new explicit #9 risk decision with a joint
model/domain/confidence. No such policy is adopted here.

## Frozen quantitative analytical criteria (before new evaluation)

This section is committed before running new analytical fixtures/tests. These
are **synthetic feasibility targets**, not calibration results, live criteria or
an assertion any available device can meet them. No observed outcome may be
used to widen them. No fresh live evaluation is authorized by satisfying these.

1. Preserve all 13 existing paired-world mechanisms. For supplied synthetic
   independent measurements, disjoint closed error sets must reject the alternate
   hypothesis when separation is strictly greater than the sum of their radii.
   Equality must remain ambiguous. Test 3D translation, SO(3) attitude, scalar
   depth/rays/mounts and exposure identity. Require numerical enclosure error
   <= `1e-12 m/rad` on deterministic constructed cases, including angles near pi.
   These cases are mathematical fixtures, not independent physical trials.
2. For a proposed restricted feasibility domain use axial depth `0.2..3.5 m`,
   nominal ray norm <= `1.4`, Euclidean nominal point range <= `5 m`, camera/body
   offset <= `0.5 m`. Target total axial error <= `0.001 m` and ray-vector error
   <= `0.0002`. Scale/offset/noise contributions add worst case, with no square-root
   discount. A 3.5 m target and ray bound do not expand the actual production
   domain, which currently allows depth to 10 m.
3. Target external position/attitude envelopes <= `0.002 m / 0.0005 rad` and
   estimate-to-reference disagreement <= `0.002 m / 0.0005 rad`, giving capture
   error <= `0.004 m / 0.001 rad`. Target mount inverse-translation/rotation error
   <= `0.001 m / 0.0005 rad`. These must come from checked metrology, not nominal
   model constants. Mount rotation remains separately required by #13.
4. Target exposure-to-decision age <= `0.010 s` including clock uncertainty;
   separate independently justified travel envelopes <= `0.001 m / 0.0002 rad`
   over that interval. Thus decision pose targets are `0.005 m / 0.0012 rad`.
   This does not certify commanded speeds, braking, settling, future motion or
   source latency. Expiry, future/backward time, nonfinite values, missing
   initial reference, missing binding or any unchecked premise => unavailable.
5. In this restricted domain compute point, body and one-scan placement
   allowances using worst-case addition. Require body + one-scan allowance
   <= `0.025 m`, reserving at least half the existing `0.050 m` comparison
   budget for other contributions. Report the actual computed slack. This is
   only a necessary feasibility screen: #13 must prove the complete combined
   map/motion budget, including prior maps and mounting heading, before motion.
6. Verify with every existing ambiguity that production remains unavailable;
   synthetic distinguishing inputs never enter the live provider. Verify
   rejection of missing/invalid/stale/empirical records and persistent rank loss
   with existing focused SLAM/consumer regressions. Do not change runtime outputs,
   geometry, obstacles, margins, rank gates or controller thresholds.
7. Reserve analytical boundary cases before outcomes: closed intervals exactly
   touching; attitude centers spanning pi; domain axial limits 0.2 and 3.5 m;
   age exactly 10 ms and just over; nonfinite/negative/boolean error inputs;
   100 identical biased increments; repeated pose samples with shared bias.
   Report analytical exceedances and unavailable frequency separately. Real
   reserved sensor trials, empirical calibration exceedances, latency guarantees
   and useful-motion performance remain **not available**, not zero failures.

## Implementation plan and completion criteria

- [x] Commit this provenance inventory, bundle decision and numerical criteria
  before new evaluation; preserve the original #14 operational checklist.
- [x] Add an offline-only reproducible analytical report and meaningful tests
  for triangle enclosures, ambiguity separation, bias and restricted-domain
  budget. Label all positive inputs synthetic; never emit a live certificate.
- [x] Run focused existing provider/support/consumer regressions; report actual
  results, timing, failures and exclusions. No all-stop live rerun is needed.
- [x] Publish partial #14 evidence and D14-1 under #9, verify saved checklists
  and open states, retain #14 -> #12 blocker and all parent dependencies.
- [ ] Obtain genuine versioned independent calibration/reference/capture/domain
  artifacts, then implement runtime validity and usable provider delivery under
  #12/#14. **Unavailable and not completed by this analytical work.**

The operational blocker is concrete: no producer currently supplies the four
bundle functions with justified bounds. Next work must acquire those artifacts
and demonstrate their domain/fault checks, or explicitly decide a different
risk contract under #9. A design document or synthetic passing fixture cannot
complete #14/#12/#9. No simulator truth may be promoted into this bundle.

## Analytical results (after criteria commit `7e1fc4f`)

Implementation/test revision: `f9e107b`. The offline report
`outputs/exploration-planning/independent-evidence-14/analytical-01.json`
contains 13 conditional distinctions and 13/13 unavailable production records,
with all three metric bounds null. The provider calls use synthetic lifecycle
events, not a raw-sensor replay or a physical reference. Existing counterexample
generation invokes the real ICP solver on controlled depth arrays, without a
simulator. All positive independent inputs in the new report are hypothetical.

The restricted-domain screen computes **2.1002 mm** point error,
**13.10019964 mm** one-scan placement, **6.599999964 mm** body-origin error,
and **19.700199604 mm** combined, leaving **30.299800396 mm** of the unchanged
50 mm comparison budget. Body heading is separately **0.0017 rad**. This
screen excludes prior maps, future motion, stopping and scene-domain verification;
it is insufficient to authorize motion. None of these are measured capabilities.

The predeclared boundary cases pass: touching closed balls remain ambiguous;
SO(3) enclosures handle angles at/near pi and noncommuting rotations; depth limits
0.2/3.5 m enclose jointly perturbed rays/depth; clock error counts toward the
inclusive 10 ms age target; just-over-age is outside it; invalid assumed bounds
raise rather than produce numbers. A repeated shared 100 mm bias defeats a
claimed 2 mm source radius; retaining an honest 100 mm radius covers it without
averaging. This demonstrates a violated independence premise, not its automatic
detection in real hardware. Floating-point checks are not outward-rounded
certification of arbitrary inputs.

Focused command (unit tests, no live attempt):

```powershell
$env:OMP_NUM_THREADS = '1'
.venv/Scripts/python.exe -m pytest tests/slam/test_independent_evidence_analysis.py tests/slam/test_uncertainty.py tests/slam/test_pose_support.py tests/exploration/test_pose_uncertainty.py -q -p no:cacheprovider --basetemp outputs/exploration-planning/independent-evidence-14/pytest-focused-01
```

**76 passed in 15.37 s**, no failures/skips; log `focused-01.log` under the same
local-only artifact root. Selection includes provider lifecycle/rejections,
seed/reset identity, actual full-rank and planar ICP counterexamples, permanent
rank-loss insertion protection, consumer refusal of missing/invalid/stale/
empirical bounds, and historical-map retention. Windows IPC subprocess tests,
full exploration episodes and physical sensing are outside this selection.
No runtime source changed, so no expensive episode regression or new all-stop
matrix was run. Existing live results/videos are historical evidence only.

Reproduce the analytical report into a fresh filename:

```powershell
$env:OMP_NUM_THREADS = '1'
.venv/Scripts/python.exe scripts/independent_evidence_analysis.py --output NEW_REPORT.json
```

Observed report wall time: **0.2394727 s**, including controlled ICP fixture
generation, excluding interpreter startup. This is no sensor-latency guarantee.
There are **zero physical trials**; physical exceedances, real reserved sensing
results, calibration coverage, independent-source latency and operational
accuracy remain **not available**, rather than zero exceedances. The constructed
cases and their boundary variants share code/parameters; they are not independent
calibration trials and not globally unseen held-out sensor data.

Original #14 checklist: inventory and frozen proposal/targets are supported;
genuine artifacts/runtime validity, full acquired-input fault validation, real
reserved evaluation and usable delivery remain incomplete. Do not close #14.

## Verified GitHub publication

Saved the partial field notes and checked only the original first two criteria
on [#14](https://github.com/ThePyProgrammer/argus/issues/14); original problem,
reproduction, implementation plan and criterion wording are preserved. Published
[D14-1 on #9](https://github.com/ThePyProgrammer/argus/issues/9#issuecomment-7248901037).
Read both records back and verified exact saved text, 2 checked / 4 unchecked
original #14 criteria, open states for #9/#12/#13/#14, native #14 parent/blocker
links to #12, #12 blocking #13, and #9's existing children. No issue was closed.
`publication-result.json`, `issue-14-after.json` and
`issue-9-decision-after.json` preserve local verification snapshots.

`verification-01.json` records the validated full revision
`f9e107bb72338b31e08e3c4f3732a2e9ff810774`, source SHA-256 values, test result,
and unchanged runtime sources relative to `f37c4d7`. The first publication
invocation stopped at sandbox-denied credential lookup before any mutation;
the authorized elevated invocation completed and verified publication. No
credential was printed or saved. Commits remain local and unpushed.

## D14-2: frozen RGB landmark prototype criteria

Continuation from verified clean `71c315b`, after removing the user-requested
temporary `outputs/issue-formatting-12-14-01/` directory. That directory held
only formatting drafts/snapshots/script; no validation traces/videos were deleted.
The user authorized the previously proposed isolated calibration experiment.

Commit these criteria before rendering/evaluating new fixtures. Implement the
prototype as an offline script plus unit tests, using installed OpenCV ArUco
and MuJoCo, without new packages, image generation, hardware or changes to
exploration scenarios. No live robot exploration is involved; simulator rendering
occurs only inside unit-test invocations, so no exploration video is required.

1. Use four uniquely identified 4x4 ArUco markers (IDs 0..3) on independently
   authored surveyed panels at different depths. Frame is fixed by the surveyed
   coordinates, not a live camera/body state. Render 640x480 RGB with nominal
   70-degree FOV. Authored corner coordinates, image bytes and nominal intrinsics
   are the only inputs to pose estimation. No depth, ICP estimate, simulator
   `cam_xpos/cam_xmat`, initial pose guess or projection of true corners may
   enter that estimator. MuJoCo truth is offline scoring only.
2. Development camera translations (metres) are `(0,0,0)`, `(.10,0,0)`,
   `(0,.08,0)`, `(0,0,.10)` with respectively rotation vectors (radians)
   `(0,0,0)`, `(0,.03,0)`, `(.02,0,0)`, `(0,0,.02)`. Reserve camera poses
   `(-.07,.05,.04)/(.015,-.025,.01)` and
   `(.06,-.05,-.08)/(-.02,.015,-.015)` before any rendered outcome.
   These are six deterministic development/reserved-for-this-change cases,
   not independent physical calibration trials or globally unseen data.
3. Prototype smoke criterion: detect at least three distinct known markers,
   use noncoplanar surveyed corners, recover a cheirality-valid rigid pose,
   maximum corner reprojection error <= `2 px`, actual empirical translation
   error <= `0.025 m` and attitude error <= `0.020 rad` for all six poses.
   Separately score the existing useful-reference targets `0.002 m / 0.0005 rad`
   without widening them if they fail. Smoke success is not useful-bound success.
4. Require explicit unavailable results for absent/insufficient/duplicate/unknown
   IDs, nonfinite or malformed observations/calibration, nonpositive focal length,
   inconsistent image dimensions, degenerate surveyed geometry, failed PnP,
   behind-camera candidates and excess reprojection error. Nominal calibration
   and a PnP solution never become a certificate. Missing versioned calibration,
   capture attestation and survey error remain explicit missing evidence.
5. Score detected corners against independently projected authored corners only
   offline; report pixel maxima, pose errors, runtime and all failed cases.
   Use a separate deliberately biased FOV/principal-point check to expose shared
   intrinsic dependence rather than treating RGB pose as independent of camera
   calibration. Test wrong landmark-room coordinates and frozen RGB packets;
   a good fit alone must not be claimed to detect those faults.
6. Test the identifiability limit using exact analytic pixels (labelled synthetic,
   distinct from detected pixels): with a stated hypothetical `1 px` Euclidean
   observation-error radius, construct two valid camera hypotheses separated by
   more than `0.004 m` or `0.001 rad` whose projected pixels both lie within that
   radius of the same observations. Report such witnesses as disproof of a
   uniform `2 mm / 0.5 mrad` enclosure under those assumptions, not empirical
   frequency or a positive pixel-error certificate. Do not use a local Jacobian
   inverse, finite perturbation sweep or PnP covariance as a global enclosure.
7. Output only empirical candidate diagnostics and unavailable metric evidence.
   Production `DepthOnlyEvidenceProvider`, seed provenance, rank latch, maps,
   margins, obstacles and controller remain unchanged. Run meaningful prototype
   tests plus existing evidence/support/consumer regression tests. Publish partial
   evidence under #14/#9 with normal prose paragraphs; keep operational checkboxes
   open unless genuine evidence supports them. No additional formatting-only
   temporary files are needed.

## D14-2 results: rendered RGB reference prototype (November 29, 2026)

**Partial investigation; #14 still blocks #12.** Criteria were frozen at `4a13359c7fa3b509eef7adbb6f64eeeaa6b1da10` before rendering. Validated implementation: local commit `13b2730` (unpushed). The user-requested formatting directory `outputs/issue-formatting-12-14-01/` was deleted and its absence verified. Validation traces/images/logs were preserved separately. No additional formatting-only files were created.

### Explain it to me like I'm 10: before and after

The robot can now try locating a camera by reading numbered signs whose positions were written down beforehand. It uses the actual rendered color picture rather than the depth camera's matching result. In six controlled pictures it finds all four signs, but the estimated position and tilt miss our small error targets. Giving it the wrong room's sign positions, an old picture or slightly wrong camera settings can still produce a convincing match. These results explain why a convincing match cannot be called an accuracy guarantee.

**How this helps the parent issue (like I'm 10):** [#12](https://github.com/ThePyProgrammer/argus/issues/12) needs a trustworthy error ruler. This experiment supplies an actual alternate measurement path and identifies limits it must overcome. It supplies no operational ruler yet. #13 still owns old-map/body/future-motion propagation, and #9 still owns useful-motion integration and the risk contract.

| Ordered event | Before (`4a13359`) | After (`13b2730`, actual tested behavior) |
| --- | --- | --- |
| 1. Obtain reference observations | Proposed independent pose inputs only | **Decode real rendered RGB marker IDs/corners against authored surveyed coordinates** |
| 2. Estimate reference pose | No implemented reference experiment | **Compute nominal PnP candidate from RGB/survey/intrinsics only**, without depth, ICP, a true-pose guess or live camera state |
| 3. Evaluate useful error targets | Synthetic triangle/budget calculations | **All six rendered cases fail 2 mm / 0.5 mrad targets**, despite passing the looser prototype smoke criteria |
| 4. Check alternative explanations | Algebraic paired-world fixtures | **Wrong-room, frozen-image and biased-intrinsic controls retain good fits**; exact-pixel witnesses show small-bound ambiguity under a stated 1 px premise |
| 5. Supply navigation evidence | Unavailable; seed uncertified; rank loss permanent | Same production behavior; **experimental candidate schema also explicitly says unavailable with null metric bounds** |

### How the prototype works and code changes (TL;DR)

`src/slam/landmark_reference.py::estimate_rgb()` decodes `DICT_4X4_50` markers and refines detected corners. `estimate_observations()` matches each unique known ID to authored 3D corners, requires at least three noncoplanar markers, calls OpenCV's SQPnP candidate solver, checks finite/forward-facing candidates and all-corner maximum reprojection error, and converts OpenCV camera axes to MuJoCo camera axes. Multiple returned acceptable candidates are refused. A single returned solution is explicitly **not** asserted to exhaust the globally feasible pose set. The survey, intrinsics and zero-distortion assumption are nominal test inputs.

`LandmarkCandidate.snapshot()` separates a diagnostic pose from metric availability: `kind='empirical_candidate'`, `metric_status='unavailable'`, all three bounds null, and missing survey/calibration/capture/global-enclosure evidence listed. This module is not registered as a backend or imported by the production SLAM/evidence/navigation path. No existing production source, seed behavior, map, obstacle, clearance margin, rank gate or controller was changed.

`tests/slam/test_landmark_reference.py` authors four textured panels at distinct depths, renders the six predeclared camera poses in MuJoCo and passes only image bytes, nominal intrinsics and surveyed corners to the estimator. Actual camera state is read **after** estimation for offline scoring. The script also scores known planes, checks nominal mounting conversion, constructs exact-pixel ambiguity witnesses and exercises conservative input/solver rejection. Authored geometry is independent of ICP measurements, but shares the simulator/model and nominal camera calibration; it is not independent physical metrology or a new trusted runtime sensor.

Representative actual addition from the snapshot schema; abridged diff, other fields omitted:

```diff
+                    metric_status='unavailable', reason=self.reason,
+                    candidate_world_from_camera=None if self.pose is None else self.pose.tolist(),
+                    translation_bound_m=None, attitude_bound_rad=None,
+                    point_measurement_bound_m=None,
```

### Validation and completion evidence

**100 tests passed in 9.29 s**, no failures/skips. The focused selection includes the new prototype, previous independent-evidence analysis/provider/rank tests, exploration metric consumer, and existing camera calibration/mount tests. The final prototype suite contains 17 tests; the earlier pre-report-refactor suite passed 19 tests in 6.84 s. Full exploration/IPC transport, physical sensing, moving-robot behavior, long-horizon performance and certified-error calibration are excluded.

| Predeclared case | Translation error (mm) | Attitude error (mrad) | Detected-corner error max (px) | Reprojection max (px) | 2 mm / 0.5 mrad target |
| --- | ---: | ---: | ---: | ---: | --- |
| Development origin | 2.5212 | 0.8541 | 0.3033 | 0.2247 | Fail |
| Development X | 4.2543 | 1.1813 | 0.3188 | 0.3186 | Fail |
| Development Y | 3.6468 | 1.1244 | 0.2642 | 0.3179 | Fail |
| Development Z | 5.1185 | 1.1432 | 0.2943 | 0.3177 | Fail |
| Reserved-for-change A | 4.4754 | 1.0138 | 0.3101 | 0.3379 | Fail |
| Reserved-for-change B | 3.4755 | 0.8110 | 0.2930 | 0.3323 | Fail |

All six detect IDs 0..3 and pass the frozen 25 mm / 20 mrad / 2 px prototype smoke screen. Both the translation and attitude useful-reference thresholds are exceeded in **6/6 cases**. Those are target exceedances, not certified-bound exceedances: no certified bound exists. The reserved poses were predeclared but also encountered in the failed texture-orientation fixture and its correction; they are not globally unseen held-out evaluation and were not used to fit or relax any threshold.

The wrong-room control shifts the nominal survey by 6 m and yields **5.99969 m** actual translation error with **0.2247 px** reprojection error. Reusing the origin image at the moved camera yields **0.100342 m / 0.0302094 rad** actual error with the same good fit. A +2 px principal-point bias yields **3.1571 mm / 5.8774 mrad** error with **0.3180 px** fit; supplying 71-degree rather than 70-degree FOV yields **44.1794 mm / 1.9404 mrad** error with **0.5355 px** fit. These are deliberate faults, not claims about the frequency or cause of real calibration defects. All outputs remain metric-unavailable.

Under a **hypothetical** per-corner 1 px Euclidean error limit, two exact analytic camera hypotheses 6 mm apart both fit the same midpoint observations within **0.51414 px**. Another pair 2 mrad apart both fit within **0.39255 px**. By the triangle inequality, a uniform 2 mm translation or 0.5 mrad attitude enclosure cannot hold across both respective hypotheses. This is a conditional ambiguity result for this geometry/error model, even with exact intrinsics/survey; it is neither a measured 1 px certificate nor a proof about every possible landmark layout/error model. A smaller validated joint error set or stronger observations could change that result. Finite parameter sweeps and PnP fit/covariance supply no global certificate here.

Empirical axial-depth checks cover three separately authored frontal planes at **0.2, 1.0 and 3.5 m**, with 3,072 rendered pixels each. Maximum absolute errors are **1.49e-8, 0 and 0 m** in these simple scenes; injecting scale 1.1 and offset +0.01 m exposes errors **0.03, 0.11 and 0.36 m**. These dependent ideal-plane samples, existing oblique-plane tests and compiled-mount consistency checks do not establish a global noise/material/raster/distortion/flex/fault envelope or physical survey accuracy. No finite maximum becomes a certificate.

Preserved failures: `landmark-tests-01.log` records **16 passed / 3 setup errors in 12.56 s** from an invalid planar mesh hull. A thin closed backing preserves the surveyed front face and fixes compilation. `landmark-tests-02.log` records **17 passed / 2 failed in 11.33 s** because the fixture texture UV convention mirrored the signs; all six non-decoding images/report remain in `landmark-test-02/`. Correcting the texture V convention, without changing camera cases or acceptance targets, yields the passing `landmark-tests-03.log` run. The final expanded report/regression is `landmark-tests-04.log` and `landmark-test-04/rendered-report.json` with six PNGs, scene/texture/image hashes, negative controls, synthetic witnesses and depth measurements. Unit-test rendering involved no live robot exploration; no exploration video is required or missing.

Final artifact root is local-only: `outputs/exploration-planning/independent-evidence-14/`. The final report takes **1.51359 s** for rendering, estimation and plane checks, excluding interpreter startup. Measured candidate-estimator calls take **1.885–7.0375 ms**, excluding exposure/render/capture/transport; this does **not** establish the frozen 10 ms exposure-to-decision target or any latency bound. There are zero physical trials, no calibration confidence claim, and no independently attested capture-age measurement.

Reproduce into new artifact/temp names (PowerShell; unit tests only):

```powershell
$env:OMP_NUM_THREADS = '1'
$env:ARGUS_LANDMARK_ARTIFACTS = 'outputs/exploration-planning/independent-evidence-14/NEW_LANDMARK_ARTIFACTS'
.venv/Scripts/python.exe -m pytest tests/slam/test_landmark_reference.py tests/slam/test_independent_evidence_analysis.py tests/slam/test_uncertainty.py tests/slam/test_pose_support.py tests/exploration/test_pose_uncertainty.py tests/bridge/test_camera_calibration.py tests/bridge/test_camera_mount.py -q -p no:cacheprovider --basetemp outputs/exploration-planning/independent-evidence-14/NEW_PYTEST_TEMP
```

### Subtasks and completion criteria

- [x] Freeze D14-2 criteria before rendered outcomes; keep geometry, IDs, poses and thresholds fixed while correcting fixture defects.
- [x] Implement an actual RGB-only/survey reference candidate without depth, ICP, live truth or a true-pose guess as estimator inputs.
- [x] Evaluate all six predeclared poses, invalid/missing/degenerate inputs, failed/behind-camera/multiple PnP candidates, intrinsic bias, wrong-room survey and frozen RGB; preserve initial failures.
- [x] Check constructed pixel-error ambiguity and the known-depth/mount calibration path; distinguish empirical measurements, conditional mathematics and absent certificates.
- [x] Run focused evidence/support/consumer/calibration regressions and record exact results; keep production metric evidence unavailable and rank-loss protection intact.
- [ ] Meet the **unchanged useful-reference targets** with justified survey/calibration/corner/capture/domain evidence and a globally valid pose enclosure. **Not achieved.**
- [ ] Deliver usable independent evidence to #12/#13 and demonstrate useful motion under #9. **Not achieved.**

Original #14 acceptance/checklist scope is unchanged: first two criteria remain complete; genuine versioned artifacts/runtime validity, full acquired-source fault validation, real reserved evaluation and operational delivery remain incomplete. No new original #14 checkbox is justified by this prototype.

### Implementation plan, follow-ups and remaining limits

The next useful change under [#14](https://github.com/ThePyProgrammer/argus/issues/14) is to establish a justified joint corner/ray/survey error model and determine a landmark layout/resolution/domain that can support the unchanged target before collecting another reserved set. Treat the current failure as evidence; do not widen targets or substitute reprojection residual for error. Unique room/frame identity and trustworthy image/exposure binding need independent checks; the good-fit negative controls show why they cannot be inferred from PnP alone. Proposed source/domain improvements need a new frozen experiment before evaluation.

If the deterministic requirement cannot be supported, [#9](https://github.com/ThePyProgrammer/argus/issues/9) owns an explicit alternative joint/relative/probabilistic contract decision, including assumptions and risk; none is adopted here. [#12](https://github.com/ThePyProgrammer/argus/issues/12) still needs a genuine provider and [#13](https://github.com/ThePyProgrammer/argus/issues/13) owns full map/body/motion integration. Broader physical/repeatability/long-horizon evaluation remains #11. #9/#12/#13/#14 must remain open, with #14 blocking #12 and #12 blocking #13. No simulator truth, weakened rank protection, obstacle removal or reduced margin enables motion.

### Verified D14-2 publication

Published and read back the exact [#14 experiment field notes](https://github.com/ThePyProgrammer/argus/issues/14#issuecomment-7251930656) and [#9 outcome/next-dependency note](https://github.com/ThePyProgrammer/argus/issues/9#issuecomment-7251930902). Original issue bodies, formatting and all checklists are unchanged; #14 retains 2 checked / 4 unchecked original criteria. All four issues remain open. Native #14-to-#12 parent/blocker, #12-to-#13 blocker and #9 child relationships were verified intact. No duplicate issue was created.

`landmark-publication-result.json` retains the exact saved comments and verification results; `landmark-verification.json` records full validated revision `13b2730adffacdd694a0b34123049c6987e02dca`, source/report SHA-256 values, 100-test result, unchanged existing production sources and verified formatting-directory deletion. These files and render artifacts are local ignored validation evidence, not public URLs. No credential was printed or saved. Implementation commits remain local and unpushed.

## D14-3: frozen joint-error requirements and resolution experiment

November 29, 2026. Starting revision `ae15239b6cc73a310ea4d9dfa375f15b9c74e90e` verified; Git reports no changes and warns about the same two unreadable ignored directories. This continuation addresses D14-2's next dependency. Commit this section before evaluating new analytical/rendered cases. Keep the existing 2 mm / 0.5 mrad pose and 0.0002 ray-vector targets unchanged. No sensing evidence is acquired merely by declaring these assumptions.

### Conditional model and checkable premises

For a nominal pinhole coordinate `x=(u-cx)/fx`, suppose a separately justified detector has per-corner Euclidean pixel error <=`ep`, principal-point errors satisfy `|dcx|<=ecx`, `|dcy|<=ecy`, and shared focal errors satisfy `|dfx|<=efx`, `|dfy|<=efy` with both focal lower bounds strictly positive. Exact algebra gives `ex <= (ep+ecx)/(fx-efx) + |u-cx|*efx/(fx*(fx-efx))` and the analogous `ey`. Then `ray_error <= hypot(ex,ey) + distortion_ray_error + numeric_ray_error`. Using `ep` on both axes conservatively encloses the Euclidean pixel ball; do not describe it as statistical averaging. Distortion is expressed as error in normalized ray coordinates, not pixels. Numeric error is an additional required premise; a finite test of floating-point arithmetic does not prove it.

For a surveyed point `P` about declared survey origin `o`, bound local point error, common frame translation and common frame attitude separately: `survey_error(P) <= local_error + common_translation + 2*||P-o||*sin(common_attitude/2)`. A shared survey transform changes the estimated camera's world transform too; it cannot be removed by averaging markers. A common focal scale can trade against scene/camera scale. These premises need external calibration/metrology/domain records and identity/capture checks; none currently exists with certified limits. Per-corner marginal bounds do not establish a joint noise distribution.

The implementation will calculate **conditional diagnostic requirements only**, reject malformed/nonfinite/negative assumptions or nonpositive focal intervals, label provenance absent and retain unavailable pose bounds. It will not convert a ray bound into a global pose enclosure, connect to navigation or clear permanent rank loss.

### Frozen quantitative criteria and cases

1. Verify the ray inequality against directly perturbed pinhole projection at image corners/center and deterministic simultaneous pixel, focal and principal-point extremes, with numerical check tolerance `1e-12`. Verify survey bounds against actual common rigid transforms plus local errors, including repeated common bias. Reject booleans, nonfinite/negative bounds, attitude >pi, malformed points and focal errors >= nominal focal length. These are conditional algebra tests, not calibration trials or outward-rounded certification.
2. Use a **candidate acquisition requirement**, not an available certificate: detector corner error <=`0.10 px` Euclidean; principal-point errors <=`0.02 px` per axis; focal relative errors <=`1e-5` per axis; normalized distortion error <=`1e-5`; numeric ray error <=`1e-12`. Evaluate the resulting ray allowance at the four image corners and center at 640x480 and 1920x1440, both 70-degree FOV. Report whether the unchanged `0.0002` ray target is analytically compatible and which assumptions lack evidence. Never fit the 0.10 px requirement to observed new residuals.
3. Survey acquisition requirements are local point error <=`0.0001 m`, common translation <=`0.0005 m`, common attitude <=`0.0001 rad` about `(0,0,0)`. Report the conditional per-point allowance at all authored corners; do not claim the simulator's nominal coordinates establish these metrology limits. Add a deliberately shared `0.005 m` translation and `0.001 rad` rotation counterexample to show that more markers or pixels do not eliminate unbounded survey-frame bias.
4. Render the **same four-panel layout and six D14-2 poses at 1920x1440**, changing resolution only, plus two newly predeclared reserved-for-this-change poses: `(0.035,0.025,0.02)/(0.012,-0.018,0.022)` and `(-0.045,-0.035,-0.03)/(-0.017,0.021,-0.012)` (translation metres / rotation-vector radians). The reused six are development cases; only the two additional poses are reserved before new outcomes. Report all eight, including failures. They remain dependent simulator fixtures, not independent calibration trials or globally held-out physical data.
5. Score the unchanged candidate smoke conditions (>=3 distinct known markers, noncoplanar geometry, positive depth, <=2 px all-corner fit, <=25 mm /20 mrad actual pose error) and **separately** score actual pose errors against 2 mm /0.5 mrad, detected-corner errors against the candidate 0.10 px requirement, and actual ray errors against the computed conditional per-corner allowance. A pose-target pass cannot conceal a pixel/ray premise failure. Never call observed maxima certified upper bounds. Preserve nominal calibration and truth-only offline scoring.
6. At both resolutions, preserve exact-pixel midpoint ambiguity witnesses using camera pairs separated by `0.0042 m` in X and `0.0011 rad` about Y. Score whether each pair is consistent with hypothetical 1 px and 0.10 px per-corner balls. A witnessed pair refutes the corresponding small uniform pose bound under that premise; failure to find such a pair proves no enclosure. Do not claim a local conditioning number, one returned PnP solution or finitely sampled consistency as a global pose bound.
7. Record estimator wall time separately from rendering and end-to-end capture age. No 10 ms guarantee follows from those measurements. Run meaningful new model tests plus existing reference/evidence/support/consumer/calibration regressions. All renders occur in unit tests; no live robot exploration is called. Keep outcomes under new output names, preserve failures, publish verified partial evidence on #14/#9 without changing original checklists, and commit small changes. Existing seed, rank gate, obstacle contents, margins and runtime permission behavior stay intact.

### Implementation plan and completion criteria

- [x] Implement conditional per-ray and survey error requirements alongside the experimental RGB-reference diagnostics, with explicit missing provenance and unavailable pose bounds.
- [x] Verify coupled algebra/extreme/common-bias cases and malformed-input rejection before interpreting new rendered measurements.
- [x] Evaluate the predeclared 1920x1440 eight-case set and both-resolution ambiguity witnesses; report all pixel/ray/pose target failures and runtime exclusions.
- [x] Publish and read back partial results on #14/#9, preserving formatting, original checklists, open states and blocking dependencies.
- [ ] Obtain genuinely justified joint error/calibration/survey/capture evidence and a global pose enclosure. **Not supplied by this experiment.** #14 continues to block #12.

## D14-3 results: conditional requirements and resolution evaluation (November 29, 2026)

**Partial #14 investigation, not an operational reference certificate.** Criteria were committed as `6201e79` before new outcomes. Validated implementation/test revision is local `525d8200d7682f26300ef4891e006db6acb78228` (unpushed). The eight 1920x1440 cases all meet the unchanged empirical 2 mm /0.5 mrad pose targets, but the candidate 0.10 px acquisition requirement fails on 103/128 detected corners and its conditional ray allowance fails on 11/128 corners. Independent calibration/survey/capture provenance and a global pose enclosure are still absent. No original #14 criterion becomes newly complete.

### Explain it to me like I'm 10: before and after

Making the picture larger helped the robot read the signs more accurately. But knowing it was close in eight pictures is different from knowing how wrong it could be. We now write down separately how much error could come from reading a sign corner, the camera's settings and the sign-position survey. The proposed small corner-reading limit is already exceeded in these pictures. That prevents us from using those proposed limits as a trustworthy ruler, even though the estimated positions look better.

**How this helps the parent issue (like I'm 10):** [#12](https://github.com/ThePyProgrammer/argus/issues/12) needs justified error evidence. This work turns vague calibration needs into conditional per-corner requirements, and measures which requirements the prototype fails. #12 still lacks a usable provider; #13 still owns accumulated maps/body/future motion and #9 still owns the combined risk policy and useful-navigation gate.

| Ordered event | Before (`ae15239`) | After (`525d820`, actual tested behavior) |
| --- | --- | --- |
| 1. State camera error | Missing calibration/corner evidence listed broadly | **Separate detector, shared focal/principal, distortion and numeric assumptions with a derived ray inequality** |
| 2. State survey error | Nominal surveyed coordinates | **Separate local point and shared frame translation/rotation; repeated points do not reduce common bias** |
| 3. Assess resolution | 640x480 misses pose targets in 6/6 cases | **Predeclared 1920x1440 run meets empirical pose targets in 8/8 cases**, including two new reserved poses |
| 4. Check the proposed evidence premises | No explicit corner/ray acquisition requirement | **0.10 px corner requirement fails on 103/128 corners; conditional per-corner ray allowances fail on 11/128** |
| 5. Check model-wide ambiguity | Specific exact-pixel counterexamples | **Both-resolution witnesses retain attitude ambiguity under a hypothetical 1 px premise; 0.10 px excludes those particular pairs only** |
| 6. Authorize navigation | Missing evidence refuses navigation; seed uncertified and rank-loss permanent | Same production behavior; all new requirements remain conditional diagnostics with unavailable pose bounds |

### How the current prototype works and code changes (TL;DR)

`src/slam/landmark_reference.py` adds immutable `RayErrorAssumptions` / `SurveyErrorAssumptions` plus `ray_error_requirements()` / `survey_error_requirements()`. The first bounds normalized pinhole-ray perturbation using detector pixel error, shared focal/principal-point limits, distortion and numeric terms. The second uses rigid-transform displacement plus local point error around a declared survey origin. These are deterministic inequalities conditional on supplied premises; neither function attests to those premises or produces a global pose enclosure. Both return `kind='conditional_error_requirements'`, unavailable pose bounds and explicitly absent calibration/survey provenance. Invalid assumptions, nonpositive focal intervals and malformed/out-of-domain inputs are rejected.

`tests/slam/test_landmark_error_model.py` tests simultaneous shared calibration perturbations, Euclidean corner-error directions, shared survey transforms, repeated common bias and invalid inputs. It runs the frozen high-resolution renderer/estimator cases, saves every corner error/allowance and scores pose accuracy separately from premise validity. `tests/slam/test_landmark_reference.py::panel_model()` accepts image dimensions while preserving its 640x480 default output. All six baseline RGB SHA-256 values remain exactly equal to the prior D14-2 report. Existing estimator algorithm, camera layout, IDs, pose targets and runtime navigation sources are unchanged.

Representative actual addition from `ray_error_requirements()`; abridged diff, surrounding validation/schema omitted:

```diff
+        axes = ((assumptions.corner_error_px + principal_error) / lower
+                + (np.abs(pixels - [intrinsics.cx, intrinsics.cy]) / focal) * (focal_error / lower))
+        bounds = np.linalg.norm(axes, axis=1) + assumptions.distortion_ray_error + assumptions.numeric_ray_error
```

This arithmetic conservatively encloses a Euclidean pixel ball using its coordinate limits; it does not assume independent errors or a probability distribution. Floating-point tests are not outward-rounded arithmetic certification. The new model remains part of the unregistered experimental reference module; no new function is called by SLAM's live evidence/permission path.

### Validation and completion evidence

The algebra-only selection passes **8 tests, 1 deselected in 3.56 s**, before new rendered outcomes were interpreted. The final focused run passes **109 tests in 5.64 s**, with no failures or skips: new model/resolution tests plus the prior reference/evidence/support/consumer/camera calibration and mounting selection. Physical sensing, certified joint calibration, global feasible-set enclosure, IPC transport, complete moving-robot behavior and broad #11 evaluation remain excluded.

| 1920x1440 case | Translation error (mm) | Attitude error (mrad) | Empirical pose target | Corners >0.10 px /16 | Conditional ray allowance exceedances /16 |
| --- | ---: | ---: | --- | ---: | ---: |
| Reused development origin | 0.8058 | 0.1987 | Pass | 14 | 4 |
| Reused development X | 0.8917 | 0.2145 | Pass | 16 | 1 |
| Reused development Y | 0.5954 | 0.1349 | Pass | 14 | 1 |
| Reused development Z | 0.8668 | 0.2342 | Pass | 9 | 1 |
| Reused D14-2 reserved A (development here) | 0.9515 | 0.2127 | Pass | 12 | 1 |
| Reused D14-2 reserved B (development here) | 0.6325 | 0.1267 | Pass | 12 | 1 |
| New reserved A | 0.8215 | 0.2033 | Pass | 12 | 1 |
| New reserved B | 0.9778 | 0.2549 | Pass | 14 | 1 |

All eight detect four markers and pass the frozen smoke screen. Maximum all-corner reprojection error is **0.224203 px**. There are **0/8 empirical pose-target exceedances**, **103/128 corner-requirement exceedances** and **11/128 conditional ray-allowance exceedances**, with at least one premise failure in every case. These are dependent fixture observations, not certified-bound exceedances or independent calibration trials. The ray inequality is conditional on the pixel premise; observing its allowance exceeded when that premise fails does not refute the inequality. Actual simulator survey/intrinsics remain nominal/exact for this empirical comparison; no physical metrology is established. The two new reserved poses were predeclared and then repeated after correcting an extra test assertion; they are reserved-for-this-change, not globally unseen physical data.

Under the frozen hypothetical acquisition requirements (corner 0.10 px, principal point 0.02 px/axis, focal relative 1e-5, normalized distortion 1e-5 and numeric term 1e-12), the worst corner/center ray allowances are **0.0005166614591** at 640x480 and **0.0001865959370** at 1920x1440. Only the latter is compatible with the unchanged **0.0002** ray target. This calculation says what a calibrated source would need; the detector's observed 0.1833–0.2243 px per-image maxima already invalidate the proposed 0.10 px source limit. No value was fitted or widened after these outcomes.

| Assumption / acquisition requirement | Current independent evidence |
| --- | --- |
| Per-corner error <=0.10 px | **Refuted as an all-corner limit for this finite experiment**: 103 observed exceedances; no domain-wide envelope |
| Principal point <=0.02 px/axis and relative focal error <=1e-5 | Nominal authored camera settings only; no independent error certificate |
| Normalized distortion <=1e-5 | Zero-distortion pinhole assumption in the prototype; no independently checked operational distortion/fault domain |
| Numeric ray error <=1e-12 | Conditional algebra tested to numerical tolerance; no floating-point/renderer certification |
| Survey local <=0.1 mm, shared translation <=0.5 mm, shared attitude <=0.1 mrad | Nominal authored coordinates; independent metrology unavailable |
| Unique world/room identity, capture binding and exposure-to-decision travel | Still unavailable; prior wrong-room/frozen-image controls remain valid |

The survey formula yields conditional per-point limits **0.8040–0.9629 mm** over the authored corners under those hypothetical requirements. An exact-image control with a shared **5 mm /1 mrad** survey-frame bias returns the corresponding wrong camera pose with only **4.63595e-5 px** reprojection residual. More markers or pixels cannot identify that unbounded shared frame error. The biased survey violates the proposed common-error limits; this demonstrates the need to validate those limits rather than a way to detect every violation.

The exact-pixel camera-pair witnesses are:

| Resolution | Camera-pair separation | Per-corner midpoint radius needed (px) | Fits hypothetical 1 px? | Fits hypothetical 0.10 px? |
| --- | --- | ---: | --- | --- |
| 640x480 | 4.2 mm translation | 0.3598933 | Yes | No |
| 640x480 | 1.1 mrad attitude | 0.2159768 | Yes | No |
| 1920x1440 | 4.2 mm translation | 1.0796799 | No | No |
| 1920x1440 | 1.1 mrad attitude | 0.6479305 | Yes | No |

Thus this higher resolution excludes that particular translation witness under a 1 px premise, but not the attitude witness: two poses 1.1 mrad apart still defeat a uniform 0.5 mrad enclosure across both hypotheses. Excluding specific pairs under 0.10 px proves no global pose bound; the actual 0.10 px source premise also fails here. No Hessian/covariance, residual or finite sweep is promoted to a certificate.

The first expanded regression is retained as `joint-model-tests-01.log`: **108 passed /1 failed in 9.07 s**. Its additional, unfrozen 1e-6 px numerical-solver residual assertion was too strict for SQPnP's shared-bias control (observed 4.63595e-5 px). The correction applies the already frozen **2 px all-corner smoke screen**; no camera, layout, pose/pixel/ray target, acquisition requirement or measured outcome was changed. The final report repeats the same experimental outcomes and preserves both runs.

Local-only artifacts under `outputs/exploration-planning/independent-evidence-14/`: `joint-model-math-01.log`, `joint-model-tests-01.log`, `joint-model-tests-02.log`, `joint-model-test-01/` and `joint-model-test-02/` (each with eight PNGs and `joint-error-report.json`), baseline regressions `landmark-test-05/` and `landmark-test-06/`, and `joint-model-verification.json` with validated source/report hashes. The final report costs **1.07256 s** excluding interpreter startup; estimator-only calls take **8.0833–13.4929 ms**, excluding image capture/render/transport. A measured estimator call already exceeds the **10 ms exposure-to-decision target** on this machine, so that latency requirement is also not satisfied by this configuration. These measurements establish no upper latency bound. There are zero physical trials and zero live exploration attempts; all rendering was inside unit-test invocations, so no exploration video is required or missing.

Reproduce into fresh output names:

```powershell
$env:OMP_NUM_THREADS = '1'
$env:ARGUS_LANDMARK_MODEL_ARTIFACTS = 'outputs/exploration-planning/independent-evidence-14/NEW_JOINT_MODEL_ARTIFACTS'
$env:ARGUS_LANDMARK_ARTIFACTS = 'outputs/exploration-planning/independent-evidence-14/NEW_BASELINE_ARTIFACTS'
.venv/Scripts/python.exe -m pytest tests/slam/test_landmark_error_model.py tests/slam/test_landmark_reference.py tests/slam/test_independent_evidence_analysis.py tests/slam/test_uncertainty.py tests/slam/test_pose_support.py tests/exploration/test_pose_uncertainty.py tests/bridge/test_camera_calibration.py tests/bridge/test_camera_mount.py -q -p no:cacheprovider --basetemp outputs/exploration-planning/independent-evidence-14/NEW_JOINT_MODEL_PYTEST_TEMP
```

### Implementation plan, follow-ups and remaining limits

The next concrete acquisition/implementation task under [#14](https://github.com/ThePyProgrammer/argus/issues/14) is a corner measurement method with an independently justified image-formation/error domain, or a differently calibrated observation source, capable of the frozen pixel/ray limits. A different corner fitter or faster execution path should receive its own frozen evaluation, including finite-pixel support, systematic bias, calibration perturbations, timing and new reserved cases; do not declare 0.10 px from a finite maximum. The camera and survey requirements need separate calibration/metrology provenance; increasing resolution cannot repair common frame bias or capture identity. Neither better empirical pose accuracy nor a passing unit suite completes original #14 criteria 3–6.

[#12](https://github.com/ThePyProgrammer/argus/issues/12) still awaits genuine provider evidence; [#13](https://github.com/ThePyProgrammer/argus/issues/13) still owns historical maps and full body/motion propagation. [#9](https://github.com/ThePyProgrammer/argus/issues/9) retains the absolute deterministic contract; any relative/probabilistic alternative requires an explicit separate decision with its assumptions/risk. No such policy, relaxed margin, weakened rank gate, obstacle deletion or truth-based runtime correction is adopted. All four issues must remain open with their current dependencies. Broader evaluation remains #11.

### Verified D14-3 publication

Published and read back the exact [#14 conditional-model/resolution field notes](https://github.com/ThePyProgrammer/argus/issues/14#issuecomment-7252071840) and [#9 outcome/blocker note](https://github.com/ThePyProgrammer/argus/issues/9#issuecomment-7252072048). All original issue bodies, prose formatting and checklists are unchanged; #14 retains 2 checked /4 unchecked original criteria. Open states for #9/#12/#13/#14 and the native #14-to-#12 parent/blocker, #12-to-#13 blocker and #9 children were verified. No issue was created or closed. Local `joint-model-publication-result.json` retains exact saved comments and verification results. Implementation commits remain unpushed.

## D14-4: frozen geometric edge-corner experiment

November 29, 2026. Continue from verified clean `46ae4ea55a9e216510b34859167415101e6e9a4e`; the two ignored-directory Git access warnings persist. Commit these criteria before evaluating the new fitter. This experiment addresses the failed 0.10 px corner premise without changing the existing 0.10 px, 0.0002 ray, 2 mm /0.5 mrad pose or 10 ms timing targets. A successful empirical comparison would still not establish a domain-wide pixel certificate, calibration/survey/capture provenance or global pose enclosure.

### Proposed algorithm and scope

Keep the current ArUco subpixel detector as the explicit default/baseline. Add an opt-in edge-line refinement path to the unregistered diagnostic reference module. From its four observed seed corners, sample each edge's middle 60% (exclude 20% at each end), with approximately one profile per pixel and 16..192 profiles per edge. Profile grayscale intensity along the outward edge normal over `[-3.5,+3.5] px` at 0.25 px spacing using exact floating-point bilinear interpolation. Infer each edge crossing from the integral of its normalized black-to-white profile, fit a total-least-squares line to the resulting crossing points and intersect adjacent lines. Neither surveyed projection nor simulator camera state may enter refinement.

This method assumes straight outer borders, black interiors, white quiet zones, sufficient image support and suitable image formation. Require seed edge length >=20 px, no clipped profile, black endpoint <80 and white endpoint >175 (0..255 grayscale), contrast >=80, summed negative profile increments <=10% of contrast, >=80% valid profiles and >=12 supports per edge, fitted support residual <=0.35 px, adjacent line sine >=0.1 and refined corner movement <=1 px. Reject violations with explicit diagnostics and no silent fallback, skipped marker, synthesized corner or positive metric evidence. These are frozen prototype quality checks, not calibrated accuracy bounds.

### Frozen criteria, cases and exclusions

1. First check synthetic pixel-area rectangles: independently defined black-region boundaries, ideal unit-square pixel integration and uint8 rounding, with axes aligned and boundary phases `0,1/8,3/8,5/8,7/8 px`. Recover corners within 0.01 px using seeds offset by <=0.25 px. This tests the algorithm under a known image-formation model; it does not certify MuJoCo's texture filtering/MSAA, lighting, distortion or physical camera response. Test flat/low-contrast, clipped, malformed/degenerate and inconsistent profiles, and ensure failed opt-in refinement remains unavailable with no fallback.
2. Render the same four-panel 1920x1440/70-degree scene at the eight D14-3 poses (all reused development cases here), plus two newly reserved poses `(0.025,-0.015,0.035)/(0.009,-0.016,0.019)` and `(-0.055,0.045,-0.025)/(-0.013,0.024,-0.018)` (metres / rotation-vector radians). Render each image once and compare both methods on identical RGB bytes. No detector/refinement parameter may be fitted to a reserved outcome. Report rejection and every pixel/ray/pose failure separately for both methods.
3. Keep existing PnP and evidence behavior. Score >=3 distinct known noncoplanar markers, positive-depth candidates, <=2 px all-corner reprojection and <=25 mm /20 mrad smoke limits. Separately score 0.10 px corner error, D14-3 conditional ray allowances, and 2 mm /0.5 mrad empirical pose error. Passing fewer accepted corners/cases must not be called all-case success. Pixel/premise failures cannot be hidden by low pose error or fit. All metric bounds remain unavailable.
4. Report observed corner bias vectors and per-image maximum errors, not just averages or improvement percentages. Measure complete estimator wall time for each method (including decoding/refinement/PnP), plus total experiment cost, without claiming exposure-to-decision age or a latency bound. Count calls >10 ms. A faster observed call is not a timing certificate.
5. Add a diagnostic half-pixel/finite-sampling counterexample under an explicitly synthetic point-sampled raster model: two different subpixel edge positions can produce exactly the same integer-center samples and corner separation >0.20 px. Require exact image equality. This refutes a universal 0.10 px error claim under that raster model; do not assert it is MuJoCo's actual raster model. Document which extra image-formation assumptions the area-integral fitter requires.
6. Preserve negative controls: biased survey world identity, frozen RGB and biased nominal intrinsics cannot acquire a certificate from the opt-in fitter. Retain existing provider seed/rank/support/consumer regressions and default image/corner/pose behavior. No navigation integration, obstacle/margin/controller changes, new hardware or package installation. All rendering occurs inside unit tests; no live exploration/video attempt is made.
7. Save new reports and images under fresh output names, preserving failures. Publish and read back partial evidence under #14/#9 with normal prose paragraphs; original issue bodies/checklists/open states/dependencies remain unchanged. Commit small changes. Finite empirical maxima never become certified bounds, and no risk-policy change is adopted.

### Implementation plan and completion criteria

- [x] Implement the opt-in edge-integral/TLS intersection refinement with explicit quality rejections and unchanged default behavior.
- [x] Validate known-image-formation rectangle phases and the incompatible point-sampling counterexample; test malformed/unsupported inputs and no-fallback behavior.
- [x] Compare both methods on all ten frozen camera poses, preserving every unavailable case and corner/ray/pose/timing failure.
- [x] Run focused regressions, record code revision/artifacts and publish verified partial evidence while retaining #14's operational blocker.
- [ ] Supply an independently justified operational image/calibration/survey/capture model and globally bounded reference pose. **Not completed by a finite fitter comparison.**

## D14-4 results: geometric edge refinement comparison (November 29, 2026)

**Partial #14 investigation.** Criteria and algorithm/quality parameters were committed at `b93ee48` before new evaluation. Validated implementation/test revision is local `ab99f8d2d866f4559720e7eec9c5517303e21152` (unpushed). Comparing both methods on the same ten 1920x1440 images reduces empirical corner-requirement exceedances from **132/160 to 6/160** and conditional ray-allowance exceedances from **17/160 to 0/160**. All ten images are accepted by both methods; no case or corner was removed to obtain those counts. Both meet the empirical pose target in 10/10 cases. The edge method still fails the unchanged 0.10 px corner requirement in four cases and exceeds the 10 ms target in all ten estimator-only calls. No operational certificate or new original #14 checklist completion is justified.

### Explain it to me like I'm 10: before and after

Instead of guessing a corner from the nearby light and dark pattern, the new method follows each straight outer edge and finds where the edges meet. That helped on our pictures. But a few corners are still outside the requested error limit, the new method is slower, and we have not proved that real or simulated pictures always obey its assumptions. The method therefore remains an experiment, not permission for the robot to move.

**How this helps the parent issue (like I'm 10):** [#12](https://github.com/ThePyProgrammer/argus/issues/12) needs a trustworthy ruler for pose/sensor errors. This work reduces a demonstrated measurement error and identifies exactly which pixel, timing and image-model requirements remain unsupported. #12 still needs genuine calibrated evidence; #13 still owns maps/body/motion, and #9 owns the risk policy and useful-navigation gate.

| Ordered event | Before (`46ae4ea`) | After (`ab99f8d`, actual tested behavior) |
| --- | --- | --- |
| 1. Decode signs | ArUco IDs and default subpixel corners | Same explicit default; **opt-in edge method uses the same decoded seed observations** |
| 2. Refine corners | Local OpenCV subpixel estimates | **Integrate outward grayscale profiles, fit four TLS edge lines and intersect them** |
| 3. Handle unsupported edges | No edge-profile method | **Refuse clipped/weak/inconsistent/degenerate support without seed fallback or marker omission** |
| 4. Compare measurement accuracy | Baseline 132 pixel /17 conditional-ray failures on this ten-case set | **Edge method: 6 pixel /0 conditional-ray failures, all 160 corners scored** |
| 5. Compare timing | Baseline one of ten measured calls >10 ms | **All ten opt-in calls >10 ms**; no timing guarantee |
| 6. Authorize navigation | Missing evidence stops; seed uncertified and accepted rank loss permanent | Same production policy; diagnostic pose and refinement accuracy bounds remain unavailable |

### How it works and code changes (TL;DR)

`src/slam/landmark_edges.py::refine_marker_edges()` receives only a uint8 grayscale image and four observed seed corners. It samples each edge's central 60% along outward normals, estimates black-to-white crossing positions from profile integrals, fits total-least-squares lines and intersects adjacent lines. It checks the frozen contrast, support, consistency, clipping, geometry and movement limits and returns explicit failure diagnostics. Its area-integral identity requires suitable straight-edge image formation; passing the checks does not attest to that premise or to a pixel-error bound. It receives no survey, intrinsics, simulator state, depth or pose.

`src/slam/landmark_reference.py::estimate_rgb(..., corner_method='edge_lines')` opts into this method. The default `corner_method='subpix'` retains the previous detector and estimator. Every decoded marker must refine successfully; failure returns `edge_refinement_unavailable` with seed/edge diagnostics and no pose. Successfully refined corners go through the existing PnP candidate/quality checks. Both paths retain `metric_status='unavailable'`, null metric bounds and missing calibration/survey/capture/global-enclosure evidence. This unregistered experimental path does not change any production navigation, controller, obstacle, margin, seed or rank gate.

`tests/slam/test_landmark_edges.py` adds the independently defined area-raster rectangle phases, point-sampling ambiguity construction, unsupported/malformed/no-fallback cases, same-image method comparison, all per-corner bias vectors and calibration/frame/freshness negative controls. It reuses the authored panel scene and frozen poses. No packages, hardware or exploration scenarios changed.

Representative actual additions; abridged diff, surrounding normalization/validation omitted:

```diff
+            integral = .25 * ((normalized[:, :-1] + normalized[:, 1:]) * .5).sum(axis=1)
+            crossing_offsets = 3.5 - integral
+            crossings = seeds[valid] + crossing_offsets[:, None] * normal
```

### Validation and completion evidence

The known-image-model/refusal selection passes **8 tests, 1 deselected in 1.88 s**, before the new rendered comparison. Five predeclared ideal pixel-area rectangle phases satisfy the frozen 0.01 px unit-test error screen with seeds displaced by 0.25 px; these are synthetic known-image-formation cases, not a certificate for MuJoCo or physical cameras. Flat/low-contrast, clipped, malformed/nonconvex/degenerate and inconsistent edge inputs are refused, and an injected decoded marker with unsupported edge profiles cannot fall back to the seed corners.

Under a separately defined integer-center point-sampling raster, rectangle phases **0.1 and 0.8 px** generate **exactly identical uint8 images**, although their corresponding corners differ by `sqrt(0.7^2+0.7^2) = 0.98995 px`. Any estimator receiving the same image/metadata must produce the same output, so it cannot be within 0.10 px of both corner hypotheses. This is an image-formation ambiguity, not an assertion about MuJoCo's actual filtering/MSAA or a frequency estimate. It establishes why the area-response premise needs independent evidence rather than merely a good line fit.

Final focused regression: **118 tests passed in 6.46 s**, no failures/skips. Selection includes the new edge tests and all previously selected conditional-model/reference/evidence/support/consumer/camera-calibration/mount tests. An earlier full invocation passes **118 in 5.78 s**. After code review, an explicit out-of-image/huge-coordinate seed guard and regression input were added; the final invocation preserves exactly the same comparison image hashes and candidate poses. No experiment parameter or target was changed. Relative to D14-3, all eight reused image hashes and every default detected corner/candidate pose remain exactly equal. Only source docstrings changed after the final test run, before the validated commit.

| 1920x1440 case | Subpixel /edge max corner error (px) | Subpixel /edge corners >0.10 px | Subpixel /edge conditional-ray failures | Edge translation (mm) | Edge attitude (mrad) |
| --- | ---: | ---: | ---: | ---: | ---: |
| Development origin | 0.2243 /0.0705 | 14 /0 | 4 /0 | 0.1043 | 0.0157 |
| Development X | 0.1903 /0.1098 | 16 /2 | 1 /0 | 0.2620 | 0.0932 |
| Development Y | 0.2148 /0.1280 | 14 /1 | 1 /0 | 0.2980 | 0.1058 |
| Development Z | 0.1927 /0.0529 | 9 /0 | 1 /0 | 0.0392 | 0.0202 |
| Reused reserved A | 0.1833 /0.1136 | 12 /1 | 1 /0 | 0.1183 | 0.0666 |
| Reused reserved B | 0.1986 /0.1116 | 12 /2 | 1 /0 | 0.1040 | 0.0562 |
| Reused new-reserved A | 0.2011 /0.0467 | 12 /0 | 1 /0 | 0.0178 | 0.0041 |
| Reused new-reserved B | 0.1861 /0.0998 | 14 /0 | 1 /0 | 0.0875 | 0.0191 |
| Newly reserved edge A | 0.2031 /0.0561 | 14 /0 | 3 /0 | 0.0485 | 0.0281 |
| Newly reserved edge B | 0.2053 /0.0576 | 15 /0 | 3 /0 | 0.0298 | 0.0166 |

Six of ten cases satisfy the edge method's all-corner 0.10 px screen; failures occur in development X/Y and reused reserved A/B. Both newly reserved cases pass the finite pixel/ray/pose screens, but were repeated after the input-validation guard; they remain reserved-for-this-change simulator fixtures, not globally unseen physical trials. All ten cases pass the frozen smoke screen and unchanged 2 mm /0.5 mrad empirical pose targets with both methods. The opt-in maximum reprojection residual is **0.111121 px** versus **0.224203 px** for the default. No error sample is dropped.

Per-image mean corner bias vectors are retained alongside every individual error vector in `edge-comparison-report.json`; aggregates do not replace the six failures or the per-image maxima. The edge method's zero conditional-ray allowance exceedances do not validate the D14-3 pixel premise: that premise still fails in six observations. The conservative ray inequality has slack, and actual simulator intrinsics are nominal. Passing the output comparison does not establish the missing input assumption or an operational/global pose bound.

Negative controls remain failures of evidence, despite good candidates: a nominal survey shifted 6 m gives **5.99998 m** wrong translation; frozen origin RGB evaluated at the moved camera gives **0.100024 m /0.0300097 rad** error; a +2 px principal-point bias gives **0.3403 mm /1.8746 mrad** error. The edge method does not independently identify those faults, and all metric evidence stays unavailable. Extra corner accuracy cannot establish world identity, calibration bias or capture freshness.

Timing also remains a blocker. In the final run, the default complete-estimator calls cost **8.3541–11.7179 ms**, with **1/10** >10 ms; opt-in edge calls cost **12.3710–15.6683 ms**, with **10/10** >10 ms, including grayscale conversion, decoding, refinement and PnP. The comparison report costs **1.32985 s**, excluding interpreter startup. Methods run sequentially on identical images and timing is order/cache/machine dependent, not a calibrated benchmark or upper bound. Image capture/render/transport and exposure-to-decision travel are excluded, so no end-to-end freshness or timing guarantee follows.

Local-only artifacts under `outputs/exploration-planning/independent-evidence-14/`: `edge-unit-tests-01.log`, `edge-regression-tests-01.log`, `edge-regression-tests-02.log`, `edge-test-01/` and `edge-test-02/` (each with ten PNGs and `edge-comparison-report.json`), plus `edge-verification.json` recording source/report SHA-256 values, exact baseline equality and all acceptance/failure totals. Existing regression artifacts `joint-model-test-03/04` and `landmark-test-07/08` are preserved. No physical trial or live exploration attempt was run. All rendering is unit-test-only; no exploration video is required or missing.

Reproduce into fresh artifact names:

```powershell
$env:OMP_NUM_THREADS = '1'
$env:ARGUS_LANDMARK_EDGE_ARTIFACTS = 'outputs/exploration-planning/independent-evidence-14/NEW_EDGE_ARTIFACTS'
$env:ARGUS_LANDMARK_MODEL_ARTIFACTS = 'outputs/exploration-planning/independent-evidence-14/NEW_JOINT_ARTIFACTS'
$env:ARGUS_LANDMARK_ARTIFACTS = 'outputs/exploration-planning/independent-evidence-14/NEW_BASELINE_ARTIFACTS'
.venv/Scripts/python.exe -m pytest tests/slam/test_landmark_edges.py tests/slam/test_landmark_error_model.py tests/slam/test_landmark_reference.py tests/slam/test_independent_evidence_analysis.py tests/slam/test_uncertainty.py tests/slam/test_pose_support.py tests/exploration/test_pose_uncertainty.py tests/bridge/test_camera_calibration.py tests/bridge/test_camera_mount.py -q -p no:cacheprovider --basetemp outputs/exploration-planning/independent-evidence-14/NEW_EDGE_PYTEST_TEMP
```

### Implementation plan, follow-ups and remaining limits

The opt-in method is a useful empirical improvement, but the current acquisition requirement remains unmet. The next source-design work under [#14](https://github.com/ThePyProgrammer/argus/issues/14) must characterize the actual straight-edge/texture/filtering response and remaining phase/orientation bias against independent geometry before any bound is issued. A finite area-raster test or observed maximum cannot establish that response. Execution must also meet the unchanged timing contract; any reduced-resolution decoding/ROI/faster profile implementation needs separately frozen accuracy/latency evaluation and fresh reserved cases. No such optimization or detector-parameter tuning is included here.

Original #14 criteria remain two complete /four incomplete: genuine versioned independent calibration/survey/capture artifacts, full acquired-source fault validity, real reserved evaluation and usable evidence delivery are unresolved. [#12](https://github.com/ThePyProgrammer/argus/issues/12) still needs the operational provider, [#13](https://github.com/ThePyProgrammer/argus/issues/13) still owns old-map/body/future-motion propagation, and [#9](https://github.com/ThePyProgrammer/argus/issues/9) retains the current absolute deterministic risk contract and useful-motion integration gate. Broader evaluation remains #11. No probabilistic/relative policy, reduced margin, weakened rank gate, obstacle removal or truth-based runtime correction is adopted; all four issues and dependencies must remain open.

### Verified D14-4 publication

Published and read back the exact [#14 edge-refinement field notes](https://github.com/ThePyProgrammer/argus/issues/14#issuecomment-7252204218) and [#9 outcome/blocker note](https://github.com/ThePyProgrammer/argus/issues/9#issuecomment-7252204458). All original issue bodies, prose formatting and checklists remain unchanged; #14 still has 2 checked /4 unchecked original criteria. Open states for #9/#12/#13/#14, the #14-to-#12 native parent/blocker, #12-to-#13 blocker and #9 children were verified intact. `edge-publication-result.json` preserves exact saved comments and verification results. No issue was created or closed; implementation commits remain local and unpushed.

## D14-5: frozen fast-decoding and renderer-response experiment

November 29, 2026. Continue from verified clean `8e16f8f3bb0319a9d1a4840de90a6bd3028f2790`, with the same two unreadable ignored-directory warnings. Reviewing D14-4's six failures shows that low fitted-line residual does not identify a small corner error. The compiled fixture uses four offscreen samples and 192x192 textures. MuJoCo 3.6.0's [version-pinned renderer source](https://github.com/google-deepmind/mujoco/blob/3.6.0/src/render/classic/render_context.c#L1251) configures linear magnification, trilinear mipmap minification and generated mipmaps. These implementation facts motivate response tests; they establish no pixel-error certificate or cause for each observed failure.

Commit the following before any new evaluation. Keep all existing 0.10 px corner, 0.0002 ray, 2 mm /0.5 mrad pose and 10 ms timing targets; no threshold, geometric support check or risk contract is relaxed.

1. Add an explicit opt-in `edge_lines_half` method. Convert full RGB to grayscale, downsample by exactly two using 2x2 area averaging, decode/refine seeds at that reduced resolution, and map integer-center coordinates back with `p_full=2*(p_half+0.5)-0.5`. Apply the unchanged D14-4 edge-profile/TLS fitter on full-resolution grayscale and the unchanged PnP checks/intrinsics. Reject images whose dimensions are not divisible by two, or any unsupported refinement. No fallback to full decoding, old seeds, marker omission, truth/survey projection or previous-frame ROI is allowed. Default `subpix` and full-resolution `edge_lines` stay behaviorally unchanged.
2. Verify the half-resolution pixel-center mapping independently, malformed/odd-size refusal, no fallback and the same unknown/duplicate/missing-marker behavior. Retain known image-formation unit tests, provider/support/consumer regressions and baseline image/corner/pose equality. No production navigation/source interface or runtime permission behavior changes.
3. Compare full-edge and half-decoded/full-edge methods on the ten D14-4 poses (all development here), plus two newly reserved poses `(0.020,0.035,0.045)/(0.011,-0.019,0.014)` and `(-0.065,0.025,-0.015)/(-0.016,0.023,-0.020)` (translation metres /rotation-vector radians). Use the same four-panel 1920x1440/70-degree/default-texture/default-MSAA scene. Render each image once and score both methods against the same offline truth; retain all rejected cases and all 16 corners where available. Do not fit parameters to reserved outcomes.
4. Preserve the existing >=3 known noncoplanar-marker, positive-depth, <=2 px reprojection and <=25 mm /20 mrad smoke screen. Separately report per-corner vectors/maxima, 0.10 px and conditional ray failures, 2 mm /0.5 mrad pose outcomes and unavailable frequency. A method cannot win by rejecting hard cases; report accepted/scored denominators. Neither better timing nor lower reprojection permits certification.
5. Time three complete estimator invocations per method/image, without a separate warm-up; alternate which method runs first according to even/odd case index. Retain every call time, distinguish first call from repeats and count calls >10 ms. Require repeated outputs to be identical for a fixed image/method. Exposure/render/transport and future travel remain excluded; no finite timing maximum is an end-to-end guarantee.
6. Independently characterize the **unchanged full-edge fitter** across renderer settings before proposing any bias correction: marker texture code pixels `128` or `512` (quiet border one quarter of code size, preserving the same physical 0.4 m black-marker corners), offscreen samples `0` or `4`, camera Z-axis rotation `0`, `0.02` or `0.12 rad`, and sixteen diagonal image phases `k/16 px` for `k=0..15`. Implement phase via authored camera translation `(phase*2/fx, phase*2/fy,0)` at the fixed 1920x1440 intrinsics. This is a 4-setting by 48-frame, **192-render** development sweep. No phase is called an independent physical trial or reserved calibration case.
7. Keep all four physical panel geometries/survey coordinates, FOV, emission and detector/refiner parameters fixed while changing texture resolution/MSAA. Record requested/actual MSAA, texture dimensions/hashes, scene/image hashes, all rejected frames and measured corner/ray/pose errors. Compare grouped maxima/failures and full corner vectors; do not average away systematic phase/orientation effects or claim that one setting supplies a domain-wide bound. Save each frame/report under fresh output paths. This sweep is diagnostic and may refute a proposed universal limit, not establish one from finite success.
8. Unit-test rendering only; no fresh live exploration attempt. Preserve failures and existing videos. Publish/read back partial #14/#9 evidence with original issue bodies, formatting, checklists, open states and dependencies intact. Commit small logical changes. Missing independent camera/survey/capture provenance and global pose enclosure remain explicit; no new original operational criterion can be checked merely for empirical success.

### Implementation plan and completion criteria

- [x] Implement opt-in half-resolution decoding with correct coordinate mapping, unchanged full-resolution measurement, explicit refusal and no fallback.
- [x] Verify input/mapping/refusal behavior and compare both methods on all twelve frozen poses with all three timing samples.
- [x] Complete the fixed 192-frame renderer-response sweep and report every rejection, failure and setting's measured limits without selecting a certificate.
- [x] Run focused regressions, record exact source/artifact provenance and publish verified partial evidence while preserving operational blockers.
- [ ] Supply independently justified operational image/calibration/survey/capture evidence and a globally valid pose enclosure. **Not delivered by this finite comparison/sweep.**

## D14-5 results: half decoding and renderer-response characterization (November 29, 2026)

**Partial #14 investigation.** Criteria were committed at `275de81` before new evaluation. Validated code/test revision is local `f59ce2907b8d33988e5d1b5424d299d7e3e38974` (unpushed). The half-decoding path improves paired median estimator time but still exceeds the unchanged 10 ms target in all 36 calls, and adds one 0.10 px corner-limit failure. The independent response sweep finds no observed 0.10 px failures with larger textures across its 96 frames, but covers only a restricted phase/roll family and supplies no global error bound. Production evidence remains unavailable; original #14 criteria stay 2 complete /4 incomplete.

### Explain it to me like I'm 10: before and after

The robot can find the numbered signs in a smaller copy of a picture, then measure their edges in the original large picture. That saves some work, but not enough to meet the timing target here. We also changed how finely the signs were drawn while keeping their physical size fixed. The measured edge errors changed, showing why the picture-making process matters. Success in that small family of pictures does not prove that every camera view or real sign has the same small error.

**How this helps the parent issue (like I'm 10):** [#12](https://github.com/ThePyProgrammer/argus/issues/12) still needs a trustworthy error ruler. This work tests a specific speed improvement and separates texture/sampling effects from the fitter's geometry. It provides measurements and source requirements, not operational bounds. #13 still owns old-map/body/motion integration and #9 still owns useful-motion acceptance and risk policy.

| Ordered event | Before (`8e16f8f`) | After (`f59ce29`, actual tested behavior) |
| --- | --- | --- |
| 1. Decode marker seeds | Full-resolution grayscale detector | Same default/full-edge behavior; **new opt-in half-resolution decoding** |
| 2. Place decoded coordinates | Full-resolution seed coordinates | **Explicit pixel-center transform `2*(p+0.5)-0.5`**, then unchanged full-resolution edge measurement |
| 3. Handle unsupported inputs | Edge-profile refusal without fallback | Same refusal; **half path additionally rejects odd image dimensions** and retains missing/unknown/duplicate-ID checks |
| 4. Measure timing | Full-edge timing above 10 ms | **Paired median 30.85 ms full vs21.04 ms half**, both above target in 36/36 measured calls |
| 5. Characterize image formation | One texture/sampling setting | **Fixed 192-frame texture/MSAA/phase/roll sweep**, with all cases retained |
| 6. Authorize motion | Unavailable metric evidence, uncertified seed and permanent rank protection | Unchanged; no estimator, renderer setting or finite maximum is promoted to a certificate |

### How it works and code changes (TL;DR)

`src/slam/landmark_reference.py::estimate_rgb(..., corner_method='edge_lines_half')` area-averages each 2x2 grayscale block for marker decoding, maps refined detector seeds back to original pixel centers and applies the existing `refine_marker_edges()` on the full-resolution image. PnP uses the unchanged full-resolution intrinsics and survey. It refuses odd dimensions and unsupported markers without silently falling back, skipping a marker or using a prior pose. The default `subpix` and full-resolution `edge_lines` paths are unchanged. All snapshots retain unavailable metric bounds and missing calibration/survey/capture/global-enclosure evidence.

`tests/slam/test_landmark_image_response.py` independently verifies area averaging/pixel-center mapping, full-size measurement, odd-size/profile refusal and missing/unknown/duplicate IDs. It compares both methods on twelve fixed poses, alternates method order by case index and records three complete calls per method/image without a separate warm-up. Repeated candidate diagnostics must be exactly equal. It then runs the separately frozen 192-frame response sweep using the unchanged full-edge fitter. Truth enters only offline scoring, not either image estimator.

`tests/slam/test_landmark_reference.py::panel_model()` accepts texture-code resolution and requested offscreen samples for the isolated fixture. The default XML/assets/images remain identical. Larger texture code size changes the image representation while preserving the physical 0.4 m black-marker corners and all panel/survey geometry. Requested/renderer-context-reported sample counts, texture dimensions/hashes and scene/image hashes are retained. This is not a production exploration-scenario change, physical metrology or proof of the complete GPU image-formation response.

Representative actual coordinate-mapping addition; abridged diff, surrounding detection/validation omitted:

```diff
+            (int(identity), (2 * (np.asarray(points).reshape(4, 2) + .5) - .5)
+             if half_decode else np.asarray(points).reshape(4, 2))
```

### Validation and completion evidence

The mapping/refusal selection passes **5 tests, 2 deselected in 9.41 s**, before the new renderer evaluations. Full focused regression passes **125 tests in 24.53 s**, no failures/skips. This includes new image-response tests and all prior selected edge/reference/conditional-model/evidence/support/consumer/camera-calibration/mount regressions. No failed invocation occurred in this experiment. Physical sensing, independent joint-error calibration, global pose enclosure, complete moving-robot behavior, IPC transport and broad #11 evaluation remain excluded.

All twelve comparison images are accepted by both methods with all 192 corners scored. Both methods meet the unchanged empirical 2 mm /0.5 mrad pose target in **12/12 cases**, including the two newly reserved poses. Full-edge translation/attitude errors span **0.0178–0.2980 mm /0.0041–0.1058 mrad**; half-decoded errors span **0.0186–0.2977 mm /0.0044–0.1056 mrad**. Every reused full-edge image, candidate pose, corner observation and diagnostic record exactly matches D14-4; no baseline accuracy change was introduced.

| Comparison metric | Full decoding /full edge | Half decoding /full edge |
| --- | ---: | ---: |
| Accepted images /scored corners | 12/12; 192/192 | 12/12; 192/192 |
| Corner errors >0.10 px | 6/192 | 7/192 |
| Conditional ray-allowance failures | 0/192 | 0/192 |
| Maximum corner error | 0.128048 px | 0.127695 px |
| All-corner pixel screen passed | 8/12 cases | 7/12 cases |
| Complete-estimator calls measured | 36 | 36 |
| Calls >10 ms | 36/36 | 36/36 |
| Median estimator-only time | 30.8487 ms | 21.0438 ms |
| Observed estimator-only range | 23.8934–69.8953 ms | 16.6097–42.3973 ms |
| Median first-call time | 30.7602 ms | 20.6605 ms |

Half decoding adds one failure in the reused `reserved-new-b` image: its worst corner moves from **0.0998491 to 0.1001741 px**. The six other failing observations remain in development X/Y and reused reserved A/B. No threshold is widened to hide the additional failure. Both newly reserved fast poses satisfy the finite pixel/ray/pose screens, but are dependent simulator fixtures, not globally held-out physical calibration. Three repetitions of an image are timing/repeatability observations, not three independent trials.

The paired timing run is slower than earlier runs even for the unchanged full method. Machine/scheduling/cache conditions are not controlled enough to interpret cross-run times as algorithmic regression or guarantees. The within-run method order is alternated and every first/repeated time is retained. The half method is faster by these paired measurements, but still fails the unchanged deadline in every observed call, even before exposure/render/transport. The comparison report costs **4.36768 s**, excluding interpreter startup; it supplies no end-to-end timing/freshness bound.

The response sweep covers four settings times three rolls times sixteen diagonal reference phases: **192 renders /3,072 scored corners**, all accepted. Requested and renderer-context-reported offscreen sample counts match (0 or 4); texture dimensions are 192x192 for 128 code pixels and 768x768 for 512 code pixels. At a 2 m reference depth, the camera translation induces the declared diagonal phase increment; other panel depths have different projected increments. All four physical panels, FOV, survey, material and full-edge parameters are unchanged.

| Texture code pixels | Offscreen samples (requested/context) | Accepted frames /corners | Corner errors >0.10 px | Conditional ray failures | Observed max corner error |
| --- | ---: | ---: | ---: | ---: | ---: |
| 128 | 0/0 | 48/48; 768/768 | 3/768 | 0/768 | 0.112265 px |
| 128 | 4/4 | 48/48; 768/768 | 3/768 | 0/768 | 0.112265 px |
| 512 | 0/0 | 48/48; 768/768 | 0/768 | 0/768 | 0.0771344 px |
| 512 | 4/4 | 48/48; 768/768 | 0/768 | 0/768 | 0.0771344 px |

The per-roll maxima are **0.112265, 0.0820702, 0.0125837 px** for 128 code pixels and **0.0771344, 0.0155797, 0.0081851 px** for 512 code pixels at rolls 0, 0.02, 0.12 rad respectively. For each smaller-texture setting, roll 0 /phase 0.125 has two corner failures and roll 0 /phase 0.8125 has one. The larger textures remove those observed failures in this controlled sweep. Offscreen-sample changes produce different full-image hashes in all 48 paired frames at each texture size, but the fitted corner results are identical across 0/4 samples for these frames. This establishes neither sample-position equivalence nor which pixels/driver behavior explain the effect.

All 192 frames meet the empirical pose target, with grouped maximum translation/attitude errors <= **0.2448 mm /0.1210 mrad**. Those are empirical outcomes only. The sweep's camera changes are diagonal subpixel translations and rotation about the camera Z axis; it **does not evaluate the oblique yaw/pitch cases with larger textures**, nor arbitrary lighting, distortion, materials, noise, calibration or capture faults. Therefore its finite zero-exceedance result cannot resolve the operational pixel-error requirement or establish a global certificate. The known point-sampling ambiguity and missing independent provenance remain in force.

Local-only artifacts under `outputs/exploration-planning/independent-evidence-14/`: `image-unit-tests-01.log`, `image-regression-tests-01.log`, `image-test-01/fast-decoding/` (twelve PNGs and `fast-decoding-report.json`), `image-test-01/renderer-response/` (192 PNGs, setting reports and `renderer-response-report.json`), and `image-verification.json` with full validated revision, source/report SHA-256 values, exact old-baseline equality and acceptance/failure/timing counts. The response report costs **13.3577 s** including image generation, estimation, scoring and PNG saving, excluding interpreter startup. Existing `edge-test-03`, `joint-model-test-05` and `landmark-test-09` regressions are preserved. There are zero physical trials and zero fresh live exploration attempts; all rendering is unit-test-only, so no exploration video is required or missing.

Reproduce with fresh output names:

```powershell
$env:OMP_NUM_THREADS = '1'
$env:ARGUS_LANDMARK_IMAGE_ARTIFACTS = 'outputs/exploration-planning/independent-evidence-14/NEW_IMAGE_ARTIFACTS'
$env:ARGUS_LANDMARK_EDGE_ARTIFACTS = 'outputs/exploration-planning/independent-evidence-14/NEW_EDGE_ARTIFACTS'
$env:ARGUS_LANDMARK_MODEL_ARTIFACTS = 'outputs/exploration-planning/independent-evidence-14/NEW_JOINT_ARTIFACTS'
$env:ARGUS_LANDMARK_ARTIFACTS = 'outputs/exploration-planning/independent-evidence-14/NEW_BASELINE_ARTIFACTS'
.venv/Scripts/python.exe -m pytest tests/slam/test_landmark_image_response.py tests/slam/test_landmark_edges.py tests/slam/test_landmark_error_model.py tests/slam/test_landmark_reference.py tests/slam/test_independent_evidence_analysis.py tests/slam/test_uncertainty.py tests/slam/test_pose_support.py tests/exploration/test_pose_uncertainty.py tests/bridge/test_camera_calibration.py tests/bridge/test_camera_mount.py -q -p no:cacheprovider --basetemp outputs/exploration-planning/independent-evidence-14/NEW_IMAGE_PYTEST_TEMP
```

### Implementation plan, follow-ups and remaining limits

Under [#14](https://github.com/ThePyProgrammer/argus/issues/14), the larger-texture hypothesis needs a separately frozen oblique-view evaluation and independently justified image/calibration/survey/capture error domain. The small-texture phase failures and half-decoding threshold crossing must remain in the record; neither setting nor observed maximum is selected as a certificate. Further speed work needs component profiling on development data, separately frozen accuracy/timing checks and new reserved cases; faster paired timing alone is insufficient. No parameter was fitted to these reserved outcomes.

[#12](https://github.com/ThePyProgrammer/argus/issues/12) still lacks an operational provider, [#13](https://github.com/ThePyProgrammer/argus/issues/13) still owns historical-map/body/future-motion propagation, and [#9](https://github.com/ThePyProgrammer/argus/issues/9) retains its deterministic absolute contract and useful-motion gate. Broader evaluation remains #11. No new original #14 checkbox is justified: criteria 3–6 remain incomplete. All four issues/dependencies must stay open. No source is connected to navigation; seed provenance, permanent rank loss, maps, obstacles, margins and controller remain unchanged. No relative/probabilistic policy, empirical maximum renamed certified or truth-based runtime correction is adopted.

### Verified D14-5 publication

Published and read back the exact [#14 fast-decoding/response field notes](https://github.com/ThePyProgrammer/argus/issues/14#issuecomment-7252340131) and [#9 outcome/blocker note](https://github.com/ThePyProgrammer/argus/issues/9#issuecomment-7252340404). All original issue bodies, prose formatting and checklists remain unchanged; #14 retains 2 checked /4 unchecked original criteria. Open states for #9/#12/#13/#14 and native #14-to-#12 parent/blocker, #12-to-#13 blocker and #9 children were verified. `image-publication-result.json` preserves exact saved comments and verification results. No issue was created or closed; implementation commits remain local and unpushed.

## D14-6: frozen oblique-texture and worker-budget evaluation

November 29, 2026. Starting revision `3c5477b27067751cd332483d97dee55738760c14` verified clean, with the same two ignored-directory access warnings. Startup `cv2.getNumThreads()` reports16. This stage profiles component costs on a known development image, tests an explicit one-worker benchmark policy against16 workers, and evaluates the larger-texture hypothesis in oblique views. Commit these criteria before collecting new profile/render outcomes. No source algorithm, fitter support, pixel/ray/pose/deadline target, risk contract or production thread setting is changed.

1. Profile the known origin camera/128-code-texture development image only, rendered inside a unit test, using `cProfile` over20 `edge_lines_half` calls at requested OpenCV worker counts16 and1. Record actual worker counts, profiler cumulative/self times, top functions, candidate repeatability and instrumented total cost. Profiling is development diagnosis only, not a deadline measurement or reserved-case evaluation. Never read raw simulator pose in the estimator; use its RGB, nominal survey/intrinsics interface.
2. Select worker count1 as an explicit **benchmark-process policy candidate**, not a library-global runtime change. An exception-safe test context must restore the prior OpenCV worker count after each scope, including failures. Record requested/actual counts and startup/restored state. Do not mutate process-wide settings inside `estimate_rgb()` or modify application/controller configuration. If the profile does not support worker overhead as relevant, report that outcome without claiming an optimization.
3. Evaluate the same four-panel 1920x1440/70-degree scene with128 and512 code-pixel textures, fixed4 offscreen samples, both `edge_lines` and `edge_lines_half` methods, and16 versus1 OpenCV workers. Use the twelve D14-5 poses (all development here) plus two newly reserved oblique poses: `(0.045,0.020,0.025)/(0.028,-0.035,0.021)` and `(-0.040,-0.030,-0.050)/(-0.025,0.032,-0.017)` (translation metres /rotation-vector radians). Geometry, survey, materials and physical0.4 m marker corners remain unchanged. This yields28 rendered images /112 image-method-worker configurations; retain all rejected cases and denominators.
4. Measure three complete, unprofiled estimator calls per configuration, without a separate warm-up. Rotate the four configuration orders by image index; retain each order and every first/repeat timing. `setNumThreads()`/context creation is excluded from per-call timing and must be reported as a limitation. Record worker-policy effects separately from texture and seed-decoder effects; do not compare different images as if they were the same measurement. Require identical repeated candidate outputs for a fixed configuration, and compare across worker counts with numerical tolerances1e-9 px for corners,1e-10 m for translation and1e-10 rad for attitude. Any output mismatch remains a failure rather than permission to loosen accuracy targets.
5. Keep the unchanged >=3 known noncoplanar-marker /positive-depth /2 px reprojection /25 mm /20 mrad prototype smoke screen. Separately score0.10 px corner error, D14-3 per-corner ray allowances,2 mm /0.5 mrad empirical pose error and10 ms measured estimator calls. Report per-image vectors/maxima, every exceedance and unavailable output for all four configurations at both texture sizes. A zero finite exceedance count is not certification, a physical calibration trial or proof of a global pose enclosure.
6. Preserve baseline equality for the twelve old128-code images and full-edge/half-edge observations/poses. Test worker-context restoration on exceptions. Reuse existing mapping/refusal/image-model and evidence/support/consumer/calibration regressions; unsupported faults remain unavailable. Source calibration/survey/capture provenance, exposure-to-decision travel, physical sensing and global feasible-set enclosure are excluded and remain missing. No navigation integration or changes to seed, rank protection, obstacles, margins or control.
7. Save profiler files, complete JSON summaries and every new render under fresh artifact names; all rendering is unit-test-only, no live exploration attempt/video is made. Commit small logical changes and publish/read back partial #14/#9 evidence while preserving original issue bodies/formatting/checklists/open states/dependencies. No newly completed original operational criterion is inferred from this experiment.

### Implementation plan and completion criteria

- [x] Profile the development image and retain component/worker provenance without interpreting instrumented time as a deadline test.
- [x] Implement and test exception-safe, test-only worker-policy scopes with exact restoration and no production setting change.
- [x] Complete the fixed28-image oblique-texture comparison across both methods/worker counts, all three unprofiled timing samples and every accuracy requirement.
- [x] Run focused regressions, preserve baseline/worker-output equivalence, record validated revision and publish verified partial evidence.
- [ ] Deliver independently justified operational calibration/survey/capture/error evidence and a global pose enclosure. **Not supplied by this finite benchmark.**

## D14-7: frozen equivalent 2D TLS optimization

November 29, 2026. D14-6's development profile identifies repeated edge SVD work:20 half-decoded frames call SVD340 times; at16 OpenCV workers its profiled cumulative cost is0.06732 s. The one-worker hypothesis is rejected by the unprofiled oblique comparison (half-decoded medians around9.3–9.4 ms at1 worker versus8.5–8.6 ms at16, with deadline exceedances in both). Larger textures pass the finite oblique pixel/ray screens in all14 cases. These are development observations, not certificates. D14-6's profiles/reports remain preserved under `oblique-test-01/`; its isolated tests pass3 in9.67 s. Commit this section before any optimized-fitter evaluation.

1. Preserve the current SVD line fitter as the default. Add an opt-in analytic2D TLS line normal from the centered point scatter matrix: `xx=sum(x*x)`, `xy=sum(x*y)`, `yy=sum(y*y)`, principal direction angle `theta=0.5*atan2(2*xy,xx-yy)`, normal `(-sin(theta),cos(theta))`, and largest singular value `sqrt((xx+yy+hypot(xx-yy,2*xy))/2)`. Keep orientation alignment, all support/profile sampling, quality checks, corner intersection and PnP unchanged. No fewer supports, weaker residual threshold, biased correction or source-survey/truth input.
2. Expose the new path only as explicit `edge_lines_half_tls`, using the same half-size seed decoding and full-size measurements as D14-5. No fallback, library-global thread change, navigation integration or positive metric evidence. Reject an invalid line-fit mode. Maintain default/SVD image, observed corner and candidate-pose equivalence.
3. Before new renders, test analytic/SVD line normals (up to sign), spread and residuals on exact/noisy deterministic horizontal, vertical and rotated supports, including large image-coordinate offsets. Require line/corner agreement <=1e-8 px and existing known pixel-area phase error <=0.01 px; preserve unsupported-input refusal. This is numerical equivalence under tested cases, not an image-formation or floating-point certificate.
4. Compare SVD and analytic half-decoded paths on the same512-code-texture,1920x1440/70-degree/4-sample scene at the fourteen D14-6 poses (all development here), plus two newly reserved poses `(0.055,-0.025,0.030)/(0.031,-0.027,0.017)` and `(-0.035,0.040,-0.045)/(-0.029,0.030,-0.022)` (metres /rotation-vector radians). Use an explicit test-only16-worker scope with guaranteed restoration, retaining the policy rejected/selected evidence. No production worker setting changes.
5. Render each image once. Alternate method order by case index, record three complete unprofiled calls per method/image without separate warm-up, and retain first/repeated times plus setup exclusions. Require repeated outputs to be identical and analytic/SVD corners within1e-8 px, translation within1e-10 m and attitude within1e-10 rad. Record a mismatch/failure rather than loosen the tolerance. Do not interpret finite timing maxima as end-to-end guarantees.
6. Keep and separately score all existing smoke,0.10 px corner,0.0002 ray,2 mm /0.5 mrad pose and10 ms targets for both paths, including every rejection and all scored denominators. All16 images must remain in the report. The new reserved cases are reserved-for-this-change only, not independent physical calibration. A passing pixel/timing comparison still does not establish missing independent calibration/survey/capture provenance or a global pose enclosure.
7. Run the meaningful optimized-fitter tests plus focused prior evidence/support/consumer/calibration regressions. Record profiler versus unprofiled results separately, preserve failures and artifacts, commit small changes and publish verified combined D14-6/D14-7 field notes under #14/#9 without changing original issue bodies, checklists or blockers. All rendering is unit-test-only; no fresh live attempt/video is made.

### Implementation plan and completion criteria

- [x] Implement an explicit analytic TLS option with the default SVD path and every quality check unchanged.
- [x] Verify line/corner equivalence, known-image-model phases, malformed/refusal behavior and no positive metric output before new render interpretation.
- [x] Complete the fixed16-case same-image comparison, three-call timing records and all unchanged accuracy/deadline checks.
- [x] Run focused regressions, record exact validated revisions and publish/read back combined partial evidence with original blockers intact.
- [ ] Obtain genuinely independent calibration/survey/capture evidence and a globally enclosed operational reference. **Not supplied by numerical equivalence or finite speed/accuracy success.**

## D14-6 and D14-7 results: oblique response, rejected worker policy and equivalent TLS (November 29, 2026)

**Partial #14 investigation.** D14-6 criteria were committed as `eff86c0`, with development/oblique tests committed as `079a7a7`; the profile then motivated D14-7, whose criteria were committed as `2a52bbe` before optimized outcomes. Validated final code/test revision is local `d0f70539678aeea822ab6ec8bcfa8089f3b0529e` (unpushed). The larger textures meet all finite pixel/ray/pose screens across the sixteen final poses, including oblique views and new reserved cases. The analytic TLS option matches SVD numerically and has a small measured timing gain. It still misses the 10 ms estimator-only target in **19/48 calls**. Independent image/calibration/survey/capture provenance and global pose enclosure remain missing. No new original #14 criterion is complete.

### Explain it to me like I'm 10: before and after

The more finely drawn signs also worked better when the camera was tilted. We checked whether using fewer OpenCV workers would save time; it did not, so we kept that idea out of the application. The profile showed repeated work fitting tiny two-dimensional lines. We added a shorter formula for the same lines and checked that it gives the same corners and camera pose. It saves a little time, but still sometimes misses the deadline. These pictures remain a test of how well the method worked, not proof of how wrong every future picture could be.

**How this helps the parent issue (like I'm 10):** [#12](https://github.com/ThePyProgrammer/argus/issues/12) needs a trustworthy ruler for pose/sensor error. This supplies oblique-view measurements, a rejected configuration hypothesis and an equivalent faster computation. It does not supply the missing calibration/capture guarantees. #13 still owns historical maps/body/future motion; #9 retains the risk contract and combined useful-navigation gate.

| Ordered event | Before (`3c5477b`) | After (`d0f7053`, actual tested behavior) |
| --- | --- | --- |
| 1. Test larger textures | Restricted phase/roll sweep only | **Fixed oblique-view comparison: all fourteen poses accepted and larger-texture pixel/ray/pose screens pass** |
| 2. Investigate timing | Paired timings without component profile | **Development cProfile plus controlled 16/1-worker scopes; one-worker policy rejected as slower** |
| 3. Fit edge lines | SVD for every edge | Default SVD unchanged; **opt-in analytic 2D TLS formula for the same normal/spread** |
| 4. Check optimization correctness | No analytic option | **Known-image/model tests and sixteen rendered cases meet frozen equivalence tolerances** |
| 5. Check speed | Reference SVD half-decoded median 9.9620 ms in the final paired run | **Analytic median 9.8378 ms**, but 19/48 calls >10 ms and observed maximum is worse |
| 6. Authorize navigation | Unavailable evidence, uncertified seed and permanent rank protection | Unchanged; no production worker policy or navigation integration |

### How it works and code changes (TL;DR)

`tests/slam/test_landmark_oblique_performance.py` provides exception-safe, **test-only** OpenCV worker scopes, a twenty-call development profile at each worker count, and the frozen 28-image texture/oblique comparison. Worker state restores after normal and exceptional exits. No global worker setter was added to production code or to `estimate_rgb()`. The isolated D14-6 tests pass **3 in 9.67 s** before the optimization.

The original development profile on the known 128-code origin image records **20 calls /0.25660 s instrumented wall time** with 16 workers versus **0.29139 s** with one. With 16 workers, profiled estimator cumulative time is 0.25265 s; edge refinement accounts for 0.18807 s, including 340 SVD calls with 0.06732 s cumulative time. Detector calls total 0.03989 s. These nested cumulative costs must not be added as independent percentages, and instrumentation is not a deadline benchmark. The unprofiled comparison below also rejects the one-worker hypothesis. No application worker setting changed.

`src/slam/landmark_edges.py::_normal_and_spread()` keeps SVD as default and offers a closed-form TLS normal from the centered 2x2 scatter matrix. `refine_marker_edges(..., line_fit='analytic')` uses that computation while preserving every profile, sample count, normalization, quality check, normal orientation, intersection and rejection. `src/slam/landmark_reference.py::estimate_rgb(..., corner_method='edge_lines_half_tls')` explicitly selects the analytic path with unchanged half-decoding/full-resolution edge/PnP behavior. All other methods retain their existing SVD path and numerical outputs. The experimental module remains unregistered; all metric bounds and accuracy/provenance claims remain unavailable.

Representative actual analytic addition; abridged diff, mode dispatch and validation omitted:

```diff
+    xx, xy, yy = float(x @ x), float(x @ y), float(y @ y)
+    direction = .5 * math.atan2(2 * xy, xx - yy)
+    normal = np.array([-math.sin(direction), math.cos(direction)])
+    spread = math.sqrt(max(0., .5 * (xx + yy + math.hypot(xx - yy, 2 * xy))))
```

`tests/slam/test_landmark_tls.py` checks analytic/SVD normals, spread and residuals on exact/noisy rotated supports and large coordinate offsets; validates the five known pixel-area phases; retains invalid-mode, malformed/support and no-fallback refusal; and compares sixteen images, three repeated calls per method. Every case and its equivalence result is saved before the final acceptance assertion, preserving a complete report if a mismatch occurs. The pre-render equivalence selection passes **17 tests, 1 deselected in 2.01 s**.

### Validation and completion evidence

Final focused regression: **146 tests passed in 30.54 s**, no failures/skips. It includes the new profiling/worker/oblique/TLS tests and all previously selected image-response, edge, conditional-model, evidence/provider/support/consumer, camera calibration and mount tests. All worker scopes restore the startup count of 16, including an intentional exception test. No failed invocation occurred in these two experiments. Physical sensing, independent joint calibration, global pose enclosure, IPC transport, complete moving-robot behavior and broader #11 evaluation remain excluded.

D14-6 evaluates two texture sizes, fourteen poses (two newly reserved), two seed methods and two worker counts: **28 images /112 configurations /336 unprofiled estimator calls**. All images/configurations are accepted; every configuration scores all 224 corners at its texture/method/worker setting. Worker-count output equivalence passes the frozen numerical checks. The original, pre-optimization D14-6 results are:

| Code-texture pixels | Method | CV workers | Pixel failures /224 | Ray failures /224 | Empirical pose passes | Median estimator (ms) | >10 ms calls /42 |
| --- | --- | ---: | ---: | ---: | ---: | ---: | ---: |
| 128 | Full decode /edge | 16 | 8 | 0 | 14/14 | 13.1188 | 42 |
| 128 | Full decode /edge | 1 | 8 | 0 | 14/14 | 20.9985 | 42 |
| 128 | Half decode /edge | 16 | 9 | 0 | 14/14 | 8.5910 | 6 |
| 128 | Half decode /edge | 1 | 9 | 0 | 14/14 | 9.4448 | 15 |
| 512 | Full decode /edge | 16 | 0 | 0 | 14/14 | 13.2299 | 42 |
| 512 | Full decode /edge | 1 | 0 | 0 | 14/14 | 20.6727 | 42 |
| 512 | Half decode /edge | 16 | 0 | 0 | 14/14 | 8.5181 | 3 |
| 512 | Half decode /edge | 1 | 0 | 0 | 14/14 | 9.3408 | 13 |

Thus the larger-texture hypothesis extends to this finite oblique set: maximum corner error is **0.081981 px** for full decoding and **0.081717 px** for half decoding, below the unchanged 0.10 px target. Smaller textures still fail (worst 0.134791 /0.135361 px). No smaller-texture case is removed from the evidence. Choosing one worker does not improve this run: it is slower and has more deadline misses for the half-decoded method. All settings are test-process scopes; the production application remains untouched. The comparison costs **6.33267 s**, including rendering/scoring/artifact saving and excluding interpreter startup. Timing setup/restoration is outside each estimator call.

D14-7 keeps 512-code textures and 16 test workers and adds two newly reserved poses to the fourteen reused development cases. Both SVD and analytic paths accept **16/16 images**, score **256/256 corners**, and meet every finite pixel, conditional ray and empirical pose screen. All sixteen cases meet frozen analytic/SVD equivalence: corners within 1e-8 px, translation within 1e-10 m, attitude within 1e-10 rad, with exactly repeatable outputs for a fixed image/method. Every reused SVD image/candidate exactly matches the pre-optimization D14-6 record.

| Final same-image metric | SVD half decoding | Analytic TLS half decoding |
| --- | ---: | ---: |
| Accepted images /scored corners | 16/16; 256/256 | 16/16; 256/256 |
| Corner errors >0.10 px | 0/256 | 0/256 |
| Conditional ray-allowance failures | 0/256 | 0/256 |
| Empirical 2 mm /0.5 mrad pose passes | 16/16 | 16/16 |
| Maximum corner error | 0.0817173 px | 0.0817173 px |
| Complete unprofiled calls | 48 | 48 |
| Median estimator time | 9.9620 ms | 9.8378 ms |
| Observed range | 7.2344–11.5999 ms | 6.7267–14.0850 ms |
| >10 ms calls | 24/48 | 19/48 |

The analytic method's observed translation/attitude errors span **0.0158–0.3297 mm /0.0029–0.1218 mrad**. Both newly reserved TLS cases meet the pixel/ray/pose screen; one of six optimized calls for those two images misses 10 ms. All sixteen cases remain in the report, with every corner vector and timing retained. The analytic median improves only slightly and its observed worst call is **slower** than the SVD worst call; this is not a consistent or bounded latency guarantee. Exposure, rendering, transport, worker-scope setup and future travel are excluded. The final comparison report costs **2.55305 s**, excluding interpreter startup.

These are dependent simulator fixtures and repeated calls, not independent physical calibration trials or a calibrated joint distribution. Zero finite pixel/ray exceedances do not establish the source's error envelope. In particular, nominal camera/survey values are still unbounded by independent metrology, image/capture identity is not attested, dynamic/fault domains are not certified, and a globally feasible pose set is not enclosed. Larger textures and equivalent line arithmetic cannot supply those missing facts. The absolute deterministic contract therefore still requires unavailable evidence and refusal; useful navigation has not been demonstrated.

Local-only artifacts under `outputs/exploration-planning/independent-evidence-14/`: `oblique-tests-01.log`, `oblique-test-01/development-profile/` (known input image, two `.prof` files and profile JSON), `oblique-test-01/oblique-comparison/` (28 PNGs and complete setting/report JSON), `tls-unit-tests-01.log`, `tls-regression-tests-01.log`, `tls-test-01/` (16 PNGs and complete TLS comparison JSON), and `oblique-tls-verification.json` with validated revision/source/report hashes and exact SVD-baseline equality. The final regression additionally preserves `oblique-test-02`, `image-test-02`, `edge-test-04`, `joint-model-test-06` and `landmark-test-10` records. The decision profile and D14-6 timing table above use the original pre-optimization `oblique-test-01`, not the later rerun. No physical trial or live exploration attempt was run; all rendering is unit-test-only, so no exploration video is required or missing.

Reproduce with fresh paths (unit tests only):

```powershell
$env:OMP_NUM_THREADS = '1'
$env:ARGUS_LANDMARK_TLS_ARTIFACTS = 'outputs/exploration-planning/independent-evidence-14/NEW_TLS_ARTIFACTS'
$env:ARGUS_LANDMARK_OBLIQUE_ARTIFACTS = 'outputs/exploration-planning/independent-evidence-14/NEW_OBLIQUE_ARTIFACTS'
$env:ARGUS_LANDMARK_IMAGE_ARTIFACTS = 'outputs/exploration-planning/independent-evidence-14/NEW_IMAGE_ARTIFACTS'
$env:ARGUS_LANDMARK_EDGE_ARTIFACTS = 'outputs/exploration-planning/independent-evidence-14/NEW_EDGE_ARTIFACTS'
$env:ARGUS_LANDMARK_MODEL_ARTIFACTS = 'outputs/exploration-planning/independent-evidence-14/NEW_JOINT_ARTIFACTS'
$env:ARGUS_LANDMARK_ARTIFACTS = 'outputs/exploration-planning/independent-evidence-14/NEW_BASELINE_ARTIFACTS'
.venv/Scripts/python.exe -m pytest tests/slam/test_landmark_tls.py tests/slam/test_landmark_oblique_performance.py tests/slam/test_landmark_image_response.py tests/slam/test_landmark_edges.py tests/slam/test_landmark_error_model.py tests/slam/test_uncertainty.py tests/slam/test_pose_support.py tests/slam/test_independent_evidence_analysis.py tests/slam/test_landmark_reference.py tests/exploration/test_pose_uncertainty.py tests/bridge/test_camera_calibration.py tests/bridge/test_camera_mount.py -q -p no:cacheprovider --basetemp outputs/exploration-planning/independent-evidence-14/NEW_TLS_PYTEST_TEMP
```

### Implementation plan, follow-ups and remaining limits

[#14](https://github.com/ThePyProgrammer/argus/issues/14) now has a finite nominal configuration that meets its proposed acquisition accuracy screens in these views, with an opt-in equivalent arithmetic optimization. The next prerequisite is **independently justified calibration/survey/capture and image-error evidence plus a global pose enclosure**, not another inference from low residual or observed maxima. Timing must either be bounded end-to-end under its declared domain or explicitly rejected when stale; this benchmark does not provide the age/capture attestation or a deadline guarantee. The rejected one-worker hypothesis must not be applied globally as an optimization.

[#12](https://github.com/ThePyProgrammer/argus/issues/12) still owns operational provider delivery, [#13](https://github.com/ThePyProgrammer/argus/issues/13) owns historical maps/body/future-motion propagation and [#9](https://github.com/ThePyProgrammer/argus/issues/9) retains the current absolute deterministic risk contract and useful-motion integration gate. Broader evaluation remains #11. Original #14 criteria remain 2 checked /4 unchecked; no source is connected to navigation, and no seed certification, rank weakening, obstacle deletion, reduced margin, probabilistic/relative policy or truth-based runtime correction is adopted. All four issues/dependencies must remain open.

### Verified D14-6 and D14-7 publication

Published and read back the exact [#14 combined oblique/TLS field notes](https://github.com/ThePyProgrammer/argus/issues/14#issuecomment-7252492873) and [#9 outcome/blocker note](https://github.com/ThePyProgrammer/argus/issues/9#issuecomment-7252493082). All original issue bodies, prose formatting and checklists remain unchanged; #14 retains 2 checked /4 unchecked original criteria. Open states for #9/#12/#13/#14, native #14-to-#12 parent/blocker, #12-to-#13 blocker and #9 children were verified. `oblique-tls-publication-result.json` preserves exact saved comments and verification results. No issue was created or closed; implementation commits remain local and unpushed.

## D14-8: frozen reference-input provenance and capture audit

November 29, 2026. Starting `27711843e39d455d8da61f30cd48783e1e191bdf` verified clean, with the same two ignored-directory warnings. Shift from fitter tuning to the missing input-evidence contract. Commit these criteria before new audit/test outcomes. This work implements a checkable **consistency audit**, not a trusted certificate authority, exposure attestation or operational pose provider. No labels, hashes, empirical maxima or complete checklist may enable motion.

1. Introduce a versioned reference-input bundle with six artifact roles: camera calibration (including depth/rays), mounting calibration, surveyed world/reference, image-error/domain evidence, capture/time evidence and global pose-enclosure evidence. Artifacts are explicit JSON byte payloads addressed by SHA-256. Their metadata must identify role, source/revision, camera, world frame, localization lifecycle, operating domain, clock, effective-configuration digest, units and finite validity interval. Record claimed evidence classes separately (nominal, empirical, conditional analytical, probabilistic or claimed upper bound); a declared class is unverified, never trusted merely because a payload says so.
2. Bind the bundle to the actual supplied uint8 RGB bytes, dimensions, dtype/channel convention and a caller-declared effective-configuration digest. Configuration identity includes the caller's acquisition/calibration/pipeline settings; verifying that those declared settings describe hardware is an explicit remaining trust boundary. Canonical image hashing includes shape/type/convention, not bytes alone. The audit takes no pose, residual, fitness, simulator state, motion command or map input and performs no network/file/key lookup.
3. Require explicit camera/frame/lifecycle/domain/clock/configuration identity agreement across capture, bundle, artifacts and audit context. Missing bundle/artifact/data => unavailable/incomplete. Malformed JSON (including duplicate keys/nonfinite numbers), wrong digest/role/schema/units/dimensions, cross-camera/frame/domain/lifecycle/clock/configuration mismatch, or a validity interval not covering the full capture uncertainty interval through decision time => invalid. Schema/version/binding faults latch this audit lifecycle invalid; later good-looking packets cannot erase the fault. A new audit instance does not reset SLAM's rank latch or any map ledger.
4. Capture records declare source, unique capture ID, strictly increasing integer sequence, exposure time, receive time, nonnegative clock-error radius, image digest and the same identities. Check finite timestamps, no possible future exposure (`capture+clock_error <= receive <= decision`), nonnegative exposure interval and conservative upper age `decision-capture+clock_error <=0.010 s`. Preserve exact inclusive 10 ms boundary and reject just-over, future/backward/nonfinite time, duplicate IDs and non-increasing counters. Track capture IDs within the audit instance; report the associated memory/lifecycle limitation. Never reject identical image bytes alone: a stationary camera can produce identical images on different genuine exposures.
5. Always output null translation/attitude/measurement bounds and metric unavailable/invalid status. A structurally consistent bundle must still list unreviewed independent provenance, unverified exposure attestation, unestablished calibrated domain/error envelopes and missing independently verified global pose enclosure. Correct hashes prove content integrity, not independence or truth; fresh IDs/hashes and source claims can be forged by the same faulty producer. Test those counterexamples explicitly, including a self-labelled upper-bound bundle, shared source bias and relabelled frozen RGB.
6. Test a deterministic synthetic bundle (never production evidence), withholding each role, missing bytes, corruption, malformed fields and cross-bindings, nominal/empirical/analytical/probabilistic/claimed-upper-bound classes, stale/expired/future/backward/replayed captures, reset identity and unchanged provider/consumer/rank behavior. Reject booleans as numbers/counters, nonfinite values and duplicate JSON keys. Serialize all audit snapshots with `allow_nan=False`. Any complete structural audit remains rejected by the existing navigation consumer.
7. Preserve default estimator/runtime behavior. Keep the new audit module unregistered and disconnected from navigation while genuine artifacts/trust/enclosure are absent. No changes to margins, obstacle contents, seed provenance, rank gates, controller or map history. Run meaningful new audit tests plus selected existing provider/support/consumer/reference/model regressions. No fresh rendering or live exploration is necessary to answer this input-contract question; do not rerun expensive image matrices or all-stop live attempts.
8. Preserve local diagnostics, commit small changes and publish/read back partial #14/#12/#9 evidence as appropriate. Keep original issue wording/checklists/open states/native dependencies intact; a schema and synthetic validity checks do not complete original #14 criteria 3–6 or deliver independent operational evidence. No risk-policy change is adopted.

### Implementation plan and completion criteria

- [x] Implement immutable audit context/results, content/identity/validity checks and a stateful capture/replay lifecycle without emitting a positive certificate.
- [x] Verify every missing role, corrupt/malformed/mismatched record, conservative time/expiry boundary, replay/reset behavior and false trust/false freshness counterexample.
- [x] Verify JSON-safe unavailable results and unchanged provider/rank/consumer rejection; run focused regressions without unnecessary rendering/live attempts.
- [x] Record exact source/artifact provenance and publish/read back partial field notes with all operational blockers intact.
- [ ] Acquire independently reviewed calibration/survey/capture/domain artifacts and a verified global pose enclosure, then integrate usable evidence under #12/#13. **Not delivered by an input-consistency audit.**

## D14-8 results: reference-input consistency and capture lifecycle audit (November 29, 2026)

**Partial #14/#12 evidence-contract work.** Criteria were committed at `b968c32` before new tests. Validated implementation/test revision is local `a5fcc0443a8d5cc5c8967c4fa57fb1824d378905` (unpushed). The audit now checks content, identities, validity and declared capture chronology while explicitly refusing to turn those checks into a certificate. Complete synthetic metadata/supporting documents remain **unavailable**, missing inputs remain **unavailable/incomplete**, and malformed/mismatched/expired/stale/replayed inputs latch **invalid**. Genuine independent calibration/survey/capture evidence and global pose enclosure are still absent. Original #14 criteria remain 2 complete /4 incomplete.

### Explain it to me like I'm 10: before and after

The robot now has a way to check that an evidence packet names the right camera and drawing, points to the exact documents it says it does, and belongs to the stated picture and time. A checksum is like a fingerprint for a file: it can reveal that the file changed, but it cannot prove the file's claims are true. Likewise, a new picture number cannot prove the camera took a new picture. Even a complete, tidy packet therefore does not let the robot move until its error limits and sources are independently justified.

**How this helps the parent issue (like I'm 10):** [#12](https://github.com/ThePyProgrammer/argus/issues/12) needs usable pose/sensor evidence. This child now supplies concrete input-consistency/lifecycle checks that a future provider could use, without treating them as the accuracy ruler itself. #12 still needs the trusted derivation/provider; #13 owns map history/body/future motion and #9 owns combined useful navigation and risk policy.

| Ordered event | Before (`2771184`) | After (`a5fcc04`, actual tested behavior) |
| --- | --- | --- |
| 1. Describe reference inputs | Missing provenance and timing assumptions listed in diagnostics | **Versioned six-role artifact metadata, supporting-document digests and explicit audit context** |
| 2. Bind contents | No common reference-input inspector | **Hash actual RGB plus shape/type/convention; check metadata and supporting bytes against content digests** |
| 3. Bind source context | Nominal camera/survey/configuration labels | **Check camera, world frame, lifecycle, domain, clock, effective-config identity and dimensions consistently across headers** |
| 4. Check freshness | Observation timestamps alone do not attest exposure | **Audit declared exposure/receive/decision times, clock-error interval, exact 10 ms boundary and replay counters/IDs**; physical exposure trust stays missing |
| 5. Handle bad input | Missing independent evidence stays unavailable | **Malformed/binding/time/replay faults permanently invalidate this audit instance; missing documents remain incomplete** |
| 6. Authorize map/motion | Unavailable evidence stops; seed uncertified and rank loss permanent | Unchanged; **even complete metadata and claimed bounds remain unavailable** |

### How the current system works and code changes (TL;DR)

Existing bridge depth/RGB plus nominal calibration still feed the current SLAM estimator and simulator-assisted uncertified seed. `DepthOnlyEvidenceProvider` continues to publish unavailable metric evidence; the navigation consumer and permanent rank-loss latch remain unchanged. The new module is not imported by that production path and has no pose, truth, residual, fitness, motion-command or map input.

`src/slam/reference_evidence.py` introduces frozen `ReferenceAuditContext` and `ReferenceInputAudit` records plus stateful `ReferenceEvidenceAuditor.inspect()`. The input is a raw JSON bundle, SHA-256-addressed metadata/supporting byte payloads, actual uint8 RGB and a declared decision timestamp. No network, file or key lookup occurs in the inspector. It is a receipt/metadata consistency audit, **not an artifact authority, scientific validator or capture-attestation verifier**.

The six roles are camera calibration (including depth/rays), mounting calibration, surveyed reference, image-error/domain evidence, capture/time evidence and global pose enclosure. Each metadata record identifies the source/revision, role, declared class, units, validity, camera/world/lifecycle/domain/clock/configuration and supporting-document digest. It validates that referenced bytes are present and unchanged; it does not establish the scientific content or independence of those documents. Nominal, empirical, conditional-analytical, probabilistic and claimed-upper-bound labels remain unreviewed claims. An unsupported `certified_upper_bound` artifact class is rejected, and no class can yield metric permission.

`rgb_sha256()` includes the logical RGB array's dimensions, uint8 type and RGB convention before its canonical C-order bytes. Equal logical arrays with different strides have the same digest; equal raw bytes with different shapes have different digests, and channel/pixel changes break the binding. `configuration_sha256()` identifies a caller-declared effective configuration, not verified hardware state. Consistent camera/frame/configuration labels may still be false; that unresolved trust boundary is deliberately retained.

Capture checks use exact rational arithmetic for declared JSON decimal seconds, with external float decision times interpreted through their shortest decimal representation. This avoids adding an arbitrary tolerance at 10 ms. It does **not** certify source-clock accuracy or bound computation/transport time. The checked interval is `exposure-clock_error >=0`, `exposure+clock_error <= receive <= decision`, and `decision-exposure+clock_error <=0.010 s`; every artifact validity interval must cover earliest possible exposure through decision. `declared_age_upper_s` is only a diagnostic of these declared values.

Schema/version, integrity, binding, chronology, expiry and replay faults latch invalid for the auditor instance; a later good-looking packet cannot clear that fault. IDs/counters/exposure times are remembered once the capture header passes, even if artifact data is later missing. Retrying an incomplete packet as a new capture therefore trips replay checks; missing evidence needs a new capture or explicit audit lifecycle handling. A new auditor does not reset SLAM support or map history. Capture IDs use O(number of captures) memory within an instance; this is not a bounded-memory production design.

Representative actual final return; abridged diff, validation and fault handling omitted:

```diff
+            return result('unavailable', 'incomplete' if issues else 'consistent',
+                          issues or ('input_integrity_is_not_independent_evidence',))
```

`tests/slam/test_reference_evidence.py` adds 117 deterministic synthetic tests, including supporting-document binding, all artifact roles/classes, every context identity, corruption, expiry, conservative age limits, replay/latching/reset, malformed/nonfinite/duplicate-key JSON, RGB identity, self-claimed bounds and indistinguishable frozen/stationary observations. Audit records cannot be constructed with positive metric bounds, an authorizing kind or nonfinite/out-of-range age diagnostics. Every inspected snapshot is serialized with `allow_nan=False`.

### Validation and completion evidence

Final focused run: **193 tests passed in 2.87 s**, no failures/skips: **117 new audit tests plus 76 existing analysis/provider/support/consumer regressions**. The earlier development runs pass 100 new tests in 2.03 s and an intermediate 181-test selection in 3.01 s; all logs/snapshots are preserved. Only `reference-audit-test-03` corresponds to the final supporting-document schema. Earlier prototype snapshots predate that completed input contract and must not be treated as final artifacts. No failing test invocation occurred in this stage.

| Frozen requirement | Supporting test evidence / remaining limit |
| --- | --- |
| Six roles, source/config identities, units and schema | Every missing role/payload/supporting document stays incomplete; wrong version/role/units/fields and all six cross-identities are invalid |
| Content integrity and RGB identity | Corrupt metadata/supporting bytes invalid; correct rehashed metadata with wrong camera/frame/etc remains invalid; dimensions/dtype/channel binding tested |
| Strict validity /10 ms age including clock error | Exact inclusive boundaries pass; just-over, future/receive-order, backward/nonfinite/bool times and validity that excludes earliest exposure/decision fail |
| Capture lifecycle | Non-increasing sequence/exposure, repeated IDs including nonadjacent reuse and latched recovery refusal tested; new context ID cannot reuse old bundle |
| Claimed evidence classes | All five declared classes remain metric-unavailable, including a complete claimed-upper-bound bundle with matching supporting bytes |
| False freshness /shared bias | Fresh labels on the same image and shared unreviewed source can remain structurally consistent; attestation/independence stay explicitly missing |
| Existing navigation protection | Complete audit snapshot is refused by the existing consumer; no navigation/map state is acquired, provider seed stays uncertified and accepted rank loss remains permanent |
| Actual independent evidence /operational provider | **Still absent**: metadata integrity, validity and completeness establish neither calibrated bounds nor global pose enclosure |

The saved synthetic report demonstrates four outcomes: complete claimed-bound metadata => **unavailable/consistent**; no bundle => **unavailable/incomplete**; corrupt camera-calibration payload => **invalid**; fresh-label identical RGB => **unavailable/consistent**. The last case can describe a genuinely stationary camera or a producer relabelling a frozen image. The audit cannot distinguish them from those inputs and does not claim that it can. Same source labels/digests also do not exclude shared calibration/survey bias. These tests demonstrate conservative refusal and limitations, not failure prevalence or calibrated safety bounds.

The current map consumer rejects even the complete audit snapshot with `pose_uncertainty_unavailable`; it retains no navigation or frame state. No historical-map allowance is manufactured. Existing SLAM/evidence/landmark/control/bridge sources are unchanged relative to `2771184`; only the new unregistered audit module and tests are added. Calibration/domain documents, capture identity, source-clock uncertainty, global enclosure and caller-declared configuration truth must still be independently established before #12 could integrate positive evidence.

Local-only artifacts under `outputs/exploration-planning/independent-evidence-14/`: `reference-audit-tests-01.log`, `reference-audit-regression-tests-01.log`, `reference-audit-regression-tests-02.log`, `reference-audit-test-01/02/03/` (synthetic input/snapshot reports) and `reference-audit-verification.json` with validated revision/source/report SHA-256 values, test counts and unchanged runtime-source verification. The reports contain explicitly synthetic metadata/support documents, not acquired calibration certificates. There are zero physical trials, new renders and fresh live exploration attempts. No expensive image matrix or all-stop live run was repeated; no exploration video is required or missing.

Reproduce into fresh output names (no renderer/live simulator):

```powershell
$env:OMP_NUM_THREADS = '1'
$env:ARGUS_REFERENCE_AUDIT_ARTIFACTS = 'outputs/exploration-planning/independent-evidence-14/NEW_REFERENCE_AUDIT_ARTIFACTS'
.venv/Scripts/python.exe -m pytest tests/slam/test_reference_evidence.py tests/slam/test_independent_evidence_analysis.py tests/slam/test_uncertainty.py tests/slam/test_pose_support.py tests/exploration/test_pose_uncertainty.py -q -p no:cacheprovider --basetemp outputs/exploration-planning/independent-evidence-14/NEW_REFERENCE_AUDIT_PYTEST_TEMP
```

### Implementation plan, follow-ups and remaining limits

[#14](https://github.com/ThePyProgrammer/argus/issues/14) now defines checkable packet/artifact prerequisites, but still needs independently reviewed, versioned calibration/survey/capture/domain evidence and a mathematically enclosed global reference pose. A real acquisition adapter must bind actual producer/exposure/configuration identities and a justified clock relation; a self-reported counter, hash or metadata class is insufficient. Scientific supporting documents need independent derivation/domain/fault review, and that review is not implemented by this audit. Positive evidence requires a separately defined trusted provider contract and #12 implementation; this unavailable-only audit must not be relabelled as that provider.

[#12](https://github.com/ThePyProgrammer/argus/issues/12) remains open for operational bounds and provider-to-map delivery; [#13](https://github.com/ThePyProgrammer/argus/issues/13) owns historical maps/body/future-motion checks, and [#9](https://github.com/ThePyProgrammer/argus/issues/9) retains the absolute deterministic contract and useful-motion gate. Broader evaluation remains #11. Original #14 criteria 3–6 remain incomplete; implementing schema/lifecycle checks alone does not satisfy genuine-artifact acquisition, acquired-source fault validation, real reserved calibration or operational delivery. All four issue states/dependencies must stay open. No risk-policy change, positive certificate, simulator-truth correction, rank weakening, obstacle deletion or reduced margin is adopted.

### Verified D14-8 publication

Published and read back the exact [#14 reference-input audit field notes](https://github.com/ThePyProgrammer/argus/issues/14#issuecomment-7259033500), [#12 provider-prerequisite handoff](https://github.com/ThePyProgrammer/argus/issues/12#issuecomment-7259033837) and [#9 outcome/blocker note](https://github.com/ThePyProgrammer/argus/issues/9#issuecomment-7259034140). All original issue bodies, prose formatting and checklists remain unchanged; #14 retains 2 checked /4 unchecked original criteria. Open states for #9/#12/#13/#14, native #14-to-#12 parent/blocker, #12-to-#13 blocker and #9 children were verified intact. `reference-audit-publication-result.json` preserves exact saved comments and verification results. No issue was created or closed; commits remain local and unpushed.

## D14-9: frozen conditional global pose-enclosure prototype

November 29, 2026. User explicitly authorized the global pose-bound solver prototype. Starting `1e5fbe7f7eb9f3969eb7366250b99ea7847c610c` verified clean except the same ignored-directory warnings. Commit this bounded-domain formulation and criteria before new solver outcomes. This is a conditional mathematical/numerical enclosure, never an operational certificate for unreviewed real data.

### Domain, coordinates and enclosure argument

Use world-from-MuJoCo-camera translation `t` (metres) and Gibbs rotation coordinates `g` (dimensionless), representing quaternion `(1,g)/sqrt(1+||g||^2)`. Rotation entries are rational: diagonal `1-2*(g_j^2+g_k^2)/(1+||g||^2)` and off-diagonal `2*(g_i*g_j +/- g_k)/(1+||g||^2)`. This avoids relying on unbounded libm trigonometric errors inside a pruning test. Four exact signed-diagonal base rotations (identity and half-turns around X/Y/Z) supply separate charts. A chart box is explicit; the search must cover the union of every supplied pose box and association hypothesis, not just the first PnP basin. Finite Gibbs coordinates in one chart omit its half-turn singularity. Four charts with `g in[-1,1]^3` cover all rotation quaternions by choosing a largest-magnitude component, but their translation domain still needs independent justification.

Represent each observed pixel, shared focal/principal calibration and surveyed point as a closed interval. Per-corner use of shared nuisance intervals deliberately relaxes their coupling and is conservative, not an independence assumption or square-root error reduction. Compute `camera_cv = diag(1,-1,-1) * R(g).T * (P-t)` with the chart base included, then pinhole projection, using outward-rounded elementary binary64 interval operations. A box is excluded only if any required point is entirely behind the camera or its whole projected interval is disjoint from a measured pixel interval. A depth interval crossing zero is not divided and cannot exclude that point's positive-depth subset. Keep interval endpoints touching; unsupported/nonfinite arithmetic must stop unavailable, not prune.

Split remaining boxes into two closed halves covering their parent. Terminate at declared parameter widths; retain every unexcluded leaf and every pending box if budget is exhausted. The coordinate hull of those boxes encloses every feasible pose **within all supplied domains/associations**, though retained boxes may also contain impossible poses. It is an outer set, not an existence proof. Empty completion means inconsistent inputs, not a zero error bound. A fixed numerical reference need not be the truth: use the outer-hull midpoint and bound translation by the maximum Euclidean parameter displacement. Within one chart, `angle(R(g),R(g0)) <=2*||g-g0||`: the normalized quaternion map has derivative norm <=1, so quaternion path length and the SO(3) metric triangle inequality give this upper bound. Multiple surviving charts may conservatively report attitude radius4 rad (>pi) and fail the useful screen; do not silently discard a chart.

`numpy.nextafter` supplies adjacent representable endpoints; multiplication/division/square and accumulation must be explicitly outward at each elementary operation. No BLAS dot-product, local Hessian/covariance, unchecked trig, nearest-neighbor branch selection or finite perturbation sample may justify exclusion. Numerical soundness is conditional on the implemented IEEE binary64/ufunc behavior and correct outward implementation; tests are not independent formal verification of the platform or code.

### Frozen criteria and fixtures

1. Add a standalone unregistered solver accepting only interval measurements/calibration/survey and a nonempty explicit pose/association-domain union. It must not read a simulator pose, depth, ICP estimate, residual, fitness, map or implicit certified seed. Return named conditional radii/center/outer-set diagnostics separately from null operational bounds, always metric-unavailable. Report missing independent domain/calibration/capture provenance. Reject malformed, boolean/nonfinite, reversed or missing bounds, duplicate hypothesis IDs, invalid focal intervals and invalid budgets. Never invent a default search domain from an estimator point.
2. Validate elementary interval operations against exact `Fraction` arithmetic, including negative products, zero crossings, positive/negative denominators, cancellation, subnormal/overflow handling and endpoint contact. Test rational rotation/projection enclosures against independently evaluated point transforms, with deterministic seed42 and64 feasible constructed cases containing simultaneous calibration/point/pose perturbations. These are numerical/property fixtures, not physical trials or a formal arithmetic proof.
3. Positive synthetic case: same sixteen authored four-panel black corners from the existing survey (negative Z), 1920x1440 nominal70-degree pinhole intrinsics; explicit measured coordinate intervals +/-0.005 px, focal intervals +/-0.0001 px, principal intervals +/-0.0001 px and per-coordinate surveyed-point intervals +/-1e-6 m. Use independently constructed exact rational pinhole observations at `t=(0,0,0),g=(0,0,0)`; truth is a fixture/scoring label only, not a solver input. Initial translation domain is +/-0.010 m and Gibbs domain +/-0.0025 in all axes, in all four charts. The starting domain is substantially wider than the 2 mm /0.5 mrad target. Require search completion, retained feasible fixture and conditional radius <=0.002 m /0.0005 rad; operational metric evidence must remain unavailable.
4. Reserve two further synthetic scoring poses before outcomes: `t=(0.0003,-0.0002,0.0001),g=(0.00003,-0.00002,0.00001)` and `t=(-0.0004,0.00015,-0.0001),g=(-0.00004,0.000025,-0.000015)`, with the same intervals and initial domains. No supplied scoring pose may center or shrink the search domain. Score completion, enclosure containment, quantitative radii, node/runtime cost and every failure without relaxing criteria or fitting input limits.
5. Fixed initial search controls: maximum200,000 evaluated boxes, batch size256, terminal per-axis widths <=0.000125 m for translation and <=0.000015625 for Gibbs coordinates. Split the largest width relative to its terminal width. Report exact evaluated/rejected/split/retained/frontier counts and remaining hypotheses/charts. If these settings do not meet the frozen positive/reserved criteria, preserve/report failure; any later refinement needs a separately recorded change rather than a silently widened error requirement.
6. Preserve multiple hypotheses and ambiguity: two room-association hypotheses offset6 m with corresponding translation-domain shifts must remain too wide (discrete reference ambiguity, not a feasible6 m/0.1 s maneuver). A weak one-point/repeated-point case with Z-translation +/-0.010 m and optical-axis Gibbs +/-0.0025 must remain too wide or budget-limited. Repetitions do not reduce systematic uncertainty. Score the nominal +/-0.10 px acquisition premise separately without asserting it must pass. An all-rotation four-chart `[-1,1]^3` case with a deliberately tiny budget must remain unavailable if not completed; no positive result may hide its frontier.
7. Test impossible/behind-camera observations, positive-depth intervals crossing zero, unknown association/domain coverage, missing calibration, budget exhaustion and closed-boundary witnesses. Empty, incomplete, unsupported-numeric and too-wide cases must not output zero metric errors or motion permission. Aggregate every remaining hypothesis, not a best-fit one. A conditional enclosure does not verify that the supplied domains exclude every other physical room/rotation or that any retained box is feasible.
8. Run meaningful new solver/arithmetic and existing audit/provider/support/consumer regressions; avoid rerendering image matrices and all-stop live runs because this is synthetic analytical work. Preserve reports under fresh output names, runtime and failures. Commit small changes and publish/read back partial #14/#12/#9 evidence, keeping all original checklists, formatting, open states and native dependencies intact. No margin, obstacle, seed, rank, controller, map-history or risk-policy change.

### Implementation plan and completion criteria

- [x] Implement reviewed outward elementary interval primitives and rational rotation/projection box tests without unsafe pruning operations. Independent implementation/platform verification remains missing.
- [x] Implement complete domain/association branch-and-bound with explicit frontier retention, conditional radii and conservative failure states.
- [x] Evaluate frozen positive/reserved/ambiguity/budget/invalid fixtures and independent arithmetic/feasible-witness tests; report all outcomes without fitted thresholds, including the initial two-room completion failure and labelled budget supplement.
- [x] Run focused regressions and publish verified partial evidence with exact revision/artifact provenance and unchanged runtime protection.
- [ ] Supply independently justified input-error/domain/capture evidence and operational provider/map integration. **Not supplied by a conditional synthetic enclosure.**

### Test-harness interruption before the first complete report

The first full D14-9 invocation reached the repository's default 30-second per-test timeout while the shared nine-case fixture was evaluating weak repeated points. It exited before the fixture's final report write; `enclosure-tests-01.log` preserves the stack and 21 preceding passing tests. No complete numerical report or positive-case acceptance is claimed from that invocation. Before rerunning, save each completed case incrementally, avoid copying all leaf boxes for a counter-only snapshot, and give this synthetic multi-search test module a 180-second test timeout. These are reporting/harness changes; all supplied domains, intervals, 200,000-box solver budgets, terminal widths, targets and reserved poses remain exactly as frozen. Reject wider-than-binary64 endpoint types instead of narrowing them without an enclosure.

### Recorded initial outcome and separately frozen budget extension

The complete initial report is `enclosure-test-02/pose-enclosure-report.json`; `enclosure-tests-02.log` records **23 passed, 1 failed in 52.09 s**. Origin and both reserved poses complete in 105,798 /100,950 /101,300 boxes and meet the unchanged quantitative targets. The original two-room test expected completed `too_wide` status, but its two associations exhaust 200,000 evaluated boxes with 10,000 frontier boxes, both room identities retained and a 3.000547 m conditional translation radius. This **fails that original completion expectation**; it is a conservative computational limit, not room disambiguation or an unsafe certificate. The +/-0.10 px and repeated-point cases also exhaust their original budgets; impossible/behind-camera cases are inconsistent.

Before any extended outcome, add one **separate** two-room diagnostic using maximum400,000 boxes, otherwise identical inputs, root domains, terminal widths, observations and targets. Require completion as `too_wide`, preserve both association identities and their known feasible scoring witnesses, and retain a conditional translation radius >=3 m. Keep the original 200,000-box result/case and assert its explicit incomplete frontier and both witnesses; do not relabel it a completed search or hide its failed initial expectation. Default solver controls and positive/reserved-case controls stay at200,000. No accuracy, physical premise or latency target is relaxed. This extra computation tests whether completion preserves reference ambiguity; it cannot make the prototype timely or operational.

## D14-9 results: conditional global pose enclosure (November 29, 2026)

**Partial #14/#12 analytical work; no operational certificate.** Criteria were committed at `c57edc2`, and the separately declared two-room budget extension at `2799a79`, before their respective outcomes. Validated implementation/test revision is local `11a2cd3450b1b90b5d9d236b4b8079f457578597` (unpushed). The three tight-input cases complete with conditional translation radii **0.642–0.686 mm** and attitude radii **0.232–0.244 mrad**, below the unchanged 2 mm /0.5 mrad screens. These are bounds around the returned outer-hull center under supplied mathematical premises, not certified errors of the existing ICP/PnP estimate. Input bounds, domain completeness, capture trust and implementation/platform soundness still require independent justification. Every result has null operational bounds and `metric_status='unavailable'`.

### Explain it to me like I'm 10: before and after

Instead of picking the location that fits a picture best, the new experiment starts with boxes covering all the locations we supplied. It splits each box and throws it away only when bounded arithmetic proves that it cannot explain the picture. It keeps every other box, including unfinished work. If two identical rooms both explain the picture, both stay possible. This helps check the mathematics, but it cannot prove that our camera ruler is accurate or that we remembered every possible room. Those facts must come from independent evidence.

**How this helps the parent issue (like I'm 10):** [#12](https://github.com/ThePyProgrammer/argus/issues/12) needs a justified ruler for position errors. This supplies a conditional way to calculate the ruler's size from bounded reference observations, rather than treating a good-looking fit as proof. #12 still needs genuine input evidence and an operational provider; #13 still owns old maps/body/future-motion propagation, and #9 still owns useful navigation under the unchanged risk contract.

| Ordered event | Before (`1e5fbe7`) | After (`11a2cd3`, actual synthetic execution) |
| --- | --- | --- |
| 1. Describe uncertainty inputs | Conditional budget derivations and provenance audit; no global pose solver | **Explicit pixel/intrinsic/survey intervals and a supplied union of pose/association domains** |
| 2. Search pose possibilities | RGB/PnP returns local candidates; audit cannot enclose all poses | **Four rational rotation charts and exhaustive box partition over every supplied hypothesis** |
| 3. Reject possibilities | No global interval exclusion | **Outward elementary interval projection; reject only proven inconsistency; retain endpoint contact and positive-depth subsets** |
| 4. Summarize uncertainty | No computed global outer set | **Retain leaves and unfinished frontier, return conditional hull/radii; empty completion means inconsistent, never zero error** |
| 5. Handle another matching room | Missing association/domain evidence remains a blocker | **Keep both 6 m-separated hypotheses; extended completed search remains too wide** |
| 6. Authorize navigation | Missing evidence stops; uncertified seed and permanent rank-loss latch | Unchanged; **even a completed tight conditional enclosure is rejected by the existing consumer** |

### How the current system works and code changes (TL;DR)

The existing depth/unprojection/ICP/uncertified-seed path and unavailable evidence provider are unchanged. The new modules are standalone and unregistered; no production source imports them. The prior reference-input audit still does not trust artifact labels or hashes. Four new files are committed at local `11a2cd3`; no public implementation URL is claimed while unpushed.

- `src/slam/enclosure_intervals.py`: closed finite binary64 intervals; explicitly outward addition, multiplication, reciprocal/division, square and norm accumulation. Unsupported arithmetic refuses; wider-than-binary64 endpoints are rejected instead of narrowed. Exact rational arithmetic tests cover products/division, cancellation, subnormals, overflow and boundary contact.
- `src/slam/pose_enclosure.py::possible_pose_boxes()`: rational quaternion rotation and pinhole projection over interval inputs. A behind-camera interval or strict projected separation can exclude a box; zero-crossing depth cannot exclude its positive subset. Shared calibration/survey nuisance intervals are conservatively relaxed per observation, with no independence or averaging claim.
- `solve_pose_enclosure()`: partitions every supplied chart/association domain, retains all leaves/frontier and computes conditional hull-center radii. Complete bounded, complete too-wide, budget/resolution exhausted, inconsistent, invalid and numerical-failure outcomes remain metric-unavailable. A retained box does not prove a feasible pose exists. A complete search covers the supplied domain union only.
- `tests/slam/test_enclosure_intervals.py` and `test_pose_enclosure.py`: **25 tests**, including 64 constructed feasible poses with simultaneous calibration/survey/pose perturbations, exact quaternion action at chart boundaries, all frozen and supplemental cases, both room witnesses, weak-case boundary witnesses, JSON-safe results, consumer rejection and permanent rank-loss behavior. Scoring poses never enter the solver; root domains are fixed independently of those poses.

Representative literal return from `possible_pose_boxes()`; abridged existing-code excerpt, construction of the interval projections and incompatibility mask omitted:

```python
return ~np.any((z.hi <= 0) | (positive & incompatible), axis=1)
```

The enclosure argument is conditional on correct elementary binary64 operations and outward rounding, without BLAS/trigonometric pruning. The angular bound uses the normalized-quaternion map's Lipschitz/path-length bound `angle <=2*||g-g0||` within one chart; multiple charts use 4 rad conservatively. Four `[-1,1]^3` charts cover rotations, but finite translation/association completeness still needs external justification. Tests and a self-review do not constitute independent formal verification of arithmetic/platform soundness. [NumPy's `nextafter` documentation](https://numpy.org/doc/stable/reference/generated/numpy.nextafter.html) describes the adjacent representable endpoint operation used here.

### Validation and completion evidence

Final focused regression: **218 tests passed in 37.69 s**, no failures/skips: 25 new tests plus the existing 193 audit/analysis/provider/support/consumer tests. Python3.12.16 /NumPy2.4.3 on the recorded Windows platform; exact versions/hashes are in `enclosure-verification.json`. All existing runtime sources, including bridge, estimator/provider, exploration consumer, controller, obstacles, margins and rank protection, are unchanged from `1e5fbe7`. There are **zero physical trials, new renders and live exploration attempts**. This is a synthetic mathematical unit-test experiment; no exploration video is required or missing.

Final `enclosure-test-03` outcomes below use the frozen 200,000-box maximum except the labelled 400,000-box supplement and 16-box all-rotation probe. Runtimes exclude interpreter startup and report writing; they are observations, not latency bounds. The original 30-second harness timeout and first complete invocation's **23 passes /1 failure in 52.09 s** remain preserved and explained above. The original two-room completion expectation failed at its budget; the supplement does not overwrite that result or silently change default controls.

| Case | Search status | Conditional translation radius (mm) | Conditional attitude radius (mrad) | Evaluated /frontier boxes | Time (s) |
| --- | --- | ---: | ---: | ---: | ---: |
| Tight-input origin | Complete bounded | 0.685544 | 0.238409 | 105,798 /0 | 4.166516 |
| Reserved A | Complete bounded | 0.666356 | 0.244141 | 100,950 /0 | 2.182901 |
| Reserved B | Complete bounded | 0.641862 | 0.232126 | 101,300 /0 | 2.294595 |
| +/-0.10 px premise | Budget exhausted | 4.739297 | 1.769492 | 200,000 /42,032 | 4.797547 |
| Two rooms, original budget | Budget exhausted | 3000.546937 | 0.279815 | 200,000 /10,000 | 4.715613 |
| Two rooms, supplemental 400k budget | Complete too wide | 3000.468792 | 0.238409 | 227,764 /0 | 6.128291 |
| Weak repeated points | Budget exhausted | 10.000000 | 5.000000 | 200,000 /62,143 | 7.155473 |
| Four-chart full rotations, 16-box probe | Budget exhausted | 17.320508 | 4000.000000 | 16 /20 | 0.008798 |
| Impossible image intervals | Complete inconsistent | Unavailable | Unavailable | 4 /0 | 0.004073 |
| Points behind camera | Complete inconsistent | Unavailable | Unavailable | 1 /0 | 0.004016 |

Every tight-input scoring pose is contained in the returned outer set; all other supplied charts are excluded in those cases. Both room hypotheses and their known feasible scoring poses survive at both budgets. The weak repeated-point case retains its Z-translation/optical-axis-rotation boundary witnesses. Counts obey parent/child coverage identities; closed children cover the parent and every unevaluated box is included in the reported frontier. Complete inconsistent cases have no conditional radius. Operational evidence availability is **0/10**, not a physical exceedance statistic; physical calibration/exceedances remain unavailable.

The tight +/-0.005 px image premise is **20 times narrower per coordinate** than the earlier +/-0.10 px acquisition comparison and is not established by the rendered or physical evidence. Per-coordinate pixel boxes are not silently equated with the earlier radial corner-error screen. Survey +/-1 micrometre and focal/principal +/-0.0001 px are also hypothetical premises, not independently acquired calibration. Successful synthetic bounds therefore do not establish that current images can supply useful bounds. The measured complete positive searches cost 2.18–4.17 s in the final run, far beyond the unchanged **10 ms capture-age target**, before image extraction/transport/provider work. No real-time feasibility or useful motion is demonstrated.

| Original #14 completion criterion | New evidence / remaining status |
| --- | --- |
| 1. Inventory independent inputs and ambiguity coverage | Prior inventory remains complete; the solver does not acquire an independent input |
| 2. Freeze bundle/domain/age/error/latency targets | Prior proposal complete; D14-9 and its labelled supplemental budget are committed before outcomes; original targets retained |
| 3. Supply genuine artifacts and runtime validity | **Incomplete**: audit and conditional solver exist, but independently justified calibration/survey/capture/fault-domain evidence is absent |
| 4. Distinguishing/invalid/common-bias/rank validation | **Partial**: interval/witness, repeated-room/weak geometry, invalid/budget and unchanged consumer/rank tests pass; physical provenance and complete physical association-domain coverage are not established |
| 5. Reserved outcomes/dependence/runtime | **Partial**: both predeclared synthetic reserved cases pass, all failed/budget cases and timings retained; no independent physical trials, established input envelopes or timely end-to-end source |
| 6. Deliver usable evidence to #12 | **Incomplete**: standalone conditional math cannot authorize a production pose/map certificate |

Local-only artifacts under `outputs/exploration-planning/independent-evidence-14/`: `enclosure-unit-tests-01.log`, `enclosure-tests-01.log` (timeout), `enclosure-tests-02.log` and `enclosure-test-02/pose-enclosure-report.json` (initial failure preserved), `enclosure-regression-tests-03.log`, `enclosure-test-03/pose-enclosure-report.json` (ten final cases, complete inputs/settings/counters/hulls), and `enclosure-verification.json` (validated revision, source/report/log SHA-256 values and unchanged-runtime check). Reports retain every supplied domain/association and summarized hull/counters; raw leaf/frontier boxes are available in the returned object but are not serialized in these summary artifacts. No public artifact URLs are invented.

### Implementation plan, follow-ups and remaining limits

1. Under [#14](https://github.com/ThePyProgrammer/argus/issues/14), obtain independently supported image/ray/depth/intrinsic, survey and mount envelopes, capture/exposure/clock attestation and a justified complete translation/association domain. Exact appearance still permits two rooms; unique independently grounded identity or a bounded external reference/domain must distinguish them. Smaller input boxes chosen for a synthetic demonstration cannot stand in for those measurements.
2. Evaluate a justified enclosure method/source that can meet the actual end-to-end age contract. This exhaustive prototype is seconds too slow, and the wider +/-0.10 px input does not complete or meet the screen at the tested budget. Any contractor/precomputed domain/alternative reference must preserve all feasible branches and receive separately frozen criteria. No sensing purchase or changed policy is selected here.
3. [#12](https://github.com/ThePyProgrammer/argus/issues/12) owns real provider delivery and transfer from a conditional reference-center bound to the actual estimator's error, including estimate/reference disagreement. [#13](https://github.com/ThePyProgrammer/argus/issues/13) owns historical map/body/future motion. The prototype supplies neither depth/mount calibration nor repaired maps.
4. [#9](https://github.com/ThePyProgrammer/argus/issues/9) retains the absolute deterministic contract and useful nonzero-navigation gate; [#11](https://github.com/ThePyProgrammer/argus/issues/11) retains broader evaluation. Simulator truth remains scoring-only, the seed remains explicitly uncertified, and obstacles/margins/rank gates are preserved. Keep #9/#12/#13/#14 open and all original checklists intact. No additional all-stop live attempt answers this mathematical question.

### Verified D14-9 publication

Published and read back the exact [#14 conditional-enclosure field notes](https://github.com/ThePyProgrammer/argus/issues/14#issuecomment-7259405000), [#12 provider handoff](https://github.com/ThePyProgrammer/argus/issues/12#issuecomment-7259405270) and [#9 contract/blocker note](https://github.com/ThePyProgrammer/argus/issues/9#issuecomment-7259405550). All four original issue bodies and their formatting/checklists remain unchanged; #14 retains 2 checked /4 unchecked original criteria. Open states for #9/#12/#13/#14, native #14-to-#12 parent/blocker, #12-to-#13 blocker and #9 children were verified intact. `enclosure-publication-result.json` preserves exact saved comments and verification results. No issue was created or closed, no formatting-only helper files were created, and implementation commits remain local and unpushed.

## D14-10: frozen original-input feasibility and interval contraction

November 29, 2026. Continue from clean `20fa7c9fd0aa016cb159f2dbd9a445c513b92941`, with the same ignored-directory warnings. User authorized original +/-0.10 px feasibility, faster enclosure and a concrete evidence/timing decision. Read current open #9/#12/#13/#14; preserve originals/dependencies. Freeze this stage before new numerical outcomes; no observed maximum becomes an input bound.

### Analytical formulation and implementation plan

Keep D14-9 input semantics, all four chart roots and explicit associations. For each camera coordinate use the quadratic quaternion numerator `A(g)=(1+g.g)*R(g)`. Let `(X,Y,Z)=diag(1,-1,-1)*A(g).T*B.T*(P-t)` with exact signed-diagonal base B. Every feasible positive-depth observation satisfies the polynomial equations `F_u=fx*X+(cx-u)*Z=0`, `F_v=fy*Y+(cy-v)*Z=0`; clearing the strictly positive quaternion denominator preserves these necessary equalities. Positive-depth checks still apply separately. These equations avoid the repeated division of the earlier projection enclosure.

Implement interval values and analytic derivatives with respect to the six pose parameters. At midpoint c, for any fixed admitted nuisance values (pixel, focal/principal and surveyed point), mean value gives `F(x)=F(c)+J*(x-c)` with each Jacobian row enclosed over the entire current box. A finite numerical preconditioner C may be chosen from a midpoint pseudoinverse, but it is used only as fixed binary64 coefficients. Explicit outward interval products/sums must enclose `C*F(c)` and `C*J`; no numerical inverse/Hessian is itself an error bound. For each equation of this preconditioned system, isolate an axis only if its diagonal interval excludes zero, intersect with the existing interval, and retain the original interval otherwise. Empty intersection or an equation interval excluding zero can exclude a box. A poor/rank-deficient preconditioner may reduce contraction but must not manufacture information. Preserve every supplied chart/association and every unprocessed branch.

Add this as an opt-in standalone prepass returning contracted root boxes plus the ordinary conditional result. Do not alter D14-9 default search controls or its established tests/counters. A finite number of contraction passes covers all feasible poses without proving existence or uniqueness; budget completion means all supplied domains were processed, not that retained points are feasible. Numerical failure stays unavailable with no affirmative enclosure. Test derivatives against independently written exact quaternion polynomials and known feasible poses, including chart boundaries, correlated nuisance perturbations, rank-deficient cases, zeros/contact and wrong-room alternatives. Physical completeness and independently reviewed arithmetic remain missing even if contraction succeeds.

Separately propose feasible witness poses using a nominal numerical Jacobian and linear programming in predeclared directions, then verify the **actual nonlinear rational projection** against all original intervals with exact `Fraction` arithmetic. Optimization proposes candidates only; failed feasibility checks cannot support an impossibility claim. A pair of exact feasible poses separated by >4 mm translation or >1 mrad attitude disproves any common 2 mm /0.5 mrad ball for those observations. For symmetric Gibbs +/-g, rotation separation is `4*atan(||g||)` while small enough to avoid wrapping; use exact/rational threshold inequalities or conservative numerical diagnostics and distinguish proof from diagnostics. Lack of a found witness is inconclusive.

### Frozen fixtures, controls and completion criteria

1. Use the same sixteen surveyed corners, 1920x1440 intrinsics, +/-0.0001 px focal/principal and +/-1e-6 m survey premises and fixed root translation +/-0.010 m /Gibbs +/-0.0025 in all four charts. Reuse D14-9 origin and reserved A/B, now with **+/-0.10 px per-coordinate** observations. Add new reserved C: `t=(0.0007,0.00025,-0.0003),g=(0.00006,-0.000035,0.000025)` and D: `t=(-0.0006,-0.00035,0.0002),g=(-0.00005,0.00004,-0.00003)` before evaluation. No truth-centered root or fitted interval shrinkage.
2. Fixed contraction maximum8 passes per supplied root, no branch splitting in this first contraction experiment. Stop early on exact interval stabilization. Report input/output boxes, exclusion/processing counts, pass counts, conditional hull radii and complete/inconsistent/too-wide/failure outcomes. A single contracted outer box may still overestimate the actual coupled feasible set; report that as inconclusive unless a verified witness establishes incompatibility. Preserve the original D14-9 exhaustive solver unchanged for comparison.
3. Require containment of every constructed feasible scoring pose and all known weak/room witnesses, never metric availability. Score the unchanged 2 mm /0.5 mrad screens for all five cases without promising success. Repeat same synthetic problem ten times after one warm call; include complete contraction/preconditioner/summary cost, exclude fixture construction and JSON writing, and report all ten timings, >10 ms calls and platform settings. No observed timing maximum is a deadline guarantee; image extraction/transport/capture trust remain excluded.
4. Cover original tight +/-0.005 px case, repeated rooms shifted6 m (both retained), repeated identical points (Z/optical-axis endpoints retained), full four-chart `[-1,1]^3` domains, impossible/behind-camera and malformed arithmetic/preconditioner. Full rotations may remain wide, never silently localized. Fixed seed42 for64 simultaneous pose/calibration/point-perturbation feasible-witness checks. No live exploration, rendering or video required for these mathematical tests.
5. For original origin +/-0.10 px observations, propose LP witnesses using six signed coordinate axes plus32 seed42 normal directions in each three-dimensional translation/attitude objective subspace (76 objectives total), nominal midpoint Jacobian and the unchanged root limits. Try fixed inward scale factors `(1., .99, .95, .9, .8, .5)` for each proposal and verify actual projections exactly. Record all proposed/accepted/rejected candidates, no claim of global optimization. Score feasible-pair separation against twice the targets; absence of a violating pair is not proof of feasibility of the requested ball.
6. Revisit the existing producer inventory for any genuine calibration/survey/capture artifact or independent source added since D14-1, tracing effective producers. Do not substitute nominal simulator truth, metadata consistency, optimizer convergence or rendered maxima. Record which evidence remains absent and whether precision, computation, source trust or domain completeness blocks the current proposal; preserve #14/#12/#13/#9 open.
7. Commit small changes; run meaningful new tests plus existing interval/enclosure/audit/provider/support/consumer regression, preserving failed reports. Publish/read back partial notes on #14/#12/#9 with unchanged original bodies/checklists/dependencies. No operational integration, seed certification, rank weakening, obstacle/margin or risk-policy change.

- [x] Implement and test conservative polynomial/interval contraction and exact feasible-witness verification.
- [x] Evaluate original-input and newly reserved cases with frozen screens and repeated timing; retain all failure/ambiguity outcomes.
- [x] Verify producer evidence gaps and publish a concrete feasibility decision and regression evidence.
- [ ] Acquire independently justified operational input/domain/capture evidence and timely provider/map integration. **Outside the conditional synthetic result.**

### First D14-10 run and boundary-test correction

`feasibility-tests-01.log` records **14 passed /1 failed in 35.59 s**; its full eleven-case report and456 witness-pair proposals are preserved in `feasibility-test-01/feasibility-report.json`. The failed assertion incorrectly treated binary64 `.002` as exactly the decimal2 mm boundary. It is slightly above that decimal, and the exact squared-distance checker correctly detects the strict excess. Correct the test to check both adjacent binary values around that decimal contract; do not change the checker or any acceptance threshold. All new origin/reserved +/-0.10 px outer boxes are too wide (about3.19 mm /1.165 mrad) and all50 measured calls exceed10 ms. Exact nonlinear projection accepts380/456 pair proposals;143 admitted per-coordinate-box pairs violate the common0.5 mrad attitude target. The largest observed feasible separation is1.178089 mrad. Of81 pairs also passing the stricter0.10 px radial screen, none violates the target in this finite proposal set. This rules out the tested coordinate-box model at the target, **not** the radial model; lack of a radial violating witness remains inconclusive. No fixture, input interval or control is revised after these outcomes.

The two-test correction selection records1 pass /1 failure in4.10 s: a newly added huge-point fixture remained numerically representable and was correctly excluded by the initial projection check, so it did not exercise arithmetic failure as intended. Replace that diagnostic fixture with overflowing Gibbs coordinates to test the unavailable numerical-failure path. This changes neither the solver nor the frozen feasibility cases; preserve `feasibility-correction-tests-01.log`.

## D14-10 results: original-input feasibility and a verified ambiguity (November 29, 2026)

**Partial #14/#12 work; a negative feasibility result for the tested per-coordinate input model.** Criteria were committed at `8e06ba8` before outcomes; validated implementation/test revision is local `dff284902a782ca5f6ac5587058dedd1a61e2a74` (unpushed). The new conditional contractor preserves all known feasible poses and substantially reduces computation relative to exhaustive subdivision, but every original-input case misses the 2 mm /0.5 mrad outer-radius screens and every timed call misses10 ms. More decisively, exact nonlinear witnesses show that the +/-0.10 px **per-coordinate boxes themselves admit attitude ambiguity larger than the target**. This is not a claim that the earlier0.10 px radial screen is impossible: its coupling is stricter, and no violating radial witness was found in this finite proposal set. Independent input/domain/capture evidence remains missing and all operational bounds remain null/unavailable.

### Explain it to me like I'm 10: before and after

The faster calculation tightens each box of possible camera locations without throwing away a location that could explain the picture. We also found two different camera tilts that both explain the same picture within the allowed horizontal and vertical pixel errors. Those tilts are too far apart for one0.5 mrad allowance to cover both. More computing cannot remove a possibility that the input rules allow. A circular pixel-error limit is stricter than allowing the full horizontal-and-vertical square; this result applies to the square, and we must keep that distinction.

**How this helps the parent issue (like I'm 10):** [#12](https://github.com/ThePyProgrammer/argus/issues/12) needs a justified ruler for pose errors. This identifies an input model that cannot supply the requested attitude ruler, even if its solver becomes fast. #14 still needs genuine independently bounded inputs and complete domain/capture evidence. #12 still owns an operational provider; #13 owns old maps/body/future motion; #9 owns the unchanged risk contract and useful-navigation gate.

| Ordered event | Before (`20fa7c9`) | After (`dff2849`, actual synthetic results) |
| --- | --- | --- |
| 1. Investigate original +/-0.10 px inputs | Exhaustive search exhausts200k boxes; overestimation and genuine ambiguity unresolved | **Polynomial interval contraction processes every supplied root without splitting and keeps all feasible witnesses** |
| 2. Test whether the target itself is possible | No verified nonlinear pair at these inputs | **143 exact feasible pair proposals violate a common0.5 mrad ball under coordinate boxes; maximum observed separation1.178089 mrad** |
| 3. Interpret earlier radial-error evidence | Coordinate boxes explicitly relax radial coupling | **81 checked pairs also pass the radial screen; none violates the target in this proposal set, leaving radial feasibility inconclusive** |
| 4. Measure computation | Completed tight-input exhaustive searches take seconds | **50 complete original-input contractor calls take179–454 ms; all still exceed10 ms** |
| 5. Identify independent sources | Nominal simulator/model inputs and missing calibration/attestation | **Producer re-audit confirms the same gaps and unchanged source paths; no independent bounded source is delivered** |
| 6. Admit navigation | Unavailable evidence stops; rank loss permanent; seed uncertified | Unchanged; **all eleven new diagnostic cases remain metric-unavailable** |

### How the current system works and code changes (TL;DR)

Existing RGB/depth capture, nominal camera/mount configuration, simulator-assisted seed, ICP, unavailable evidence provider and navigation consumer are unchanged. New modules are standalone and unregistered. Local `dff2849` adds three files; no public implementation URL is claimed while unpushed.

- `src/slam/pose_contraction.py::polynomial_observations()`: forms denominator-cleared quaternion/pinhole equations and analytic interval Jacobians for all six pose parameters. `outward_sum()` uses explicit pairwise outward addition, including odd tails. `contract_domain()` uses the mean-value equation and coordinate isolation, retaining axes when a diagonal interval contains zero. The preconditioner only selects fixed equation-combination coefficients; even an inaccurate/rank-deficient or arbitrary finite matrix cannot supply unsupported information. Its products/sums are enclosed separately with interval arithmetic.
- `solve_pose_contraction()`: visits every supplied chart/association root, rejects proven inconsistency, contracts up to the frozen eight passes and returns a conditional outer set via the existing summary machinery. No root is selected by best fit. Completion here means every original domain is covered by contraction/exclusion, **not** feasibility, uniqueness, optimal radii or exhaustive terminal-width subdivision. The original D14-9 solver/settings/tests remain unchanged.
- `scripts/pose_input_feasibility.py`:76 nominal LP objectives propose456 symmetric pose pairs at the frozen scale factors. Exact `Fraction` quaternion projection checks both poses, every pixel interval, positive depth and chosen nuisance witnesses. Exact squared translation distance and a rational angular lower bound test whether a common target ball is impossible. Optimizer convergence/numerical derivatives never supply a certificate; failed proposals are retained as rejected diagnostics. The script also scores the separate radial screen exactly.
- `tests/slam/test_pose_contraction.py`:16 new tests cover exact cubic-stencil derivative identities, sum/contact/zero-crossing/overflow handling,64 feasible poses with simultaneous common calibration/survey perturbations, uninformative/arbitrary/invalid preconditioners, all frozen and new reserved cases, weak/room/full-rotation witnesses and unchanged consumer refusal. A five-point stencil evaluated with exact rational arithmetic is an identity for these cubic equations; it is not a floating-difference error tolerance.

Representative actual intersection in `contract_domain()`; abridged existing-code excerpt, enclosing interval construction and unsupported-axis handling omitted:

```python
low = np.maximum(p.lo, np.where(usable, candidate.lo, p.lo))
high = np.minimum(p.hi, np.where(usable, candidate.hi, p.hi))
```

The derivation and numerical assumptions remain conditional and require independent implementation/platform review. [NumPy's pseudoinverse documentation](https://numpy.org/doc/stable/reference/generated/numpy.linalg.pinv.html) and [SciPy's LP documentation](https://docs.scipy.org/doc/scipy/reference/generated/scipy.optimize.linprog.html) describe the proposal/coefficient-selection APIs; neither API supplies the outward enclosure or exact feasibility proof.

### Verified counterexample and its scope

For the frozen origin observations, choose one camera pose below and its exact negation for the second pose. Both use the same admitted midpoint survey/intrinsic nuisance assignment, inside the supplied intervals, and the same identity-chart pose domain. Every actual rational projection coordinate of both poses lies in the supplied +/-0.10 px observation intervals. These are two hypotheses for one observation, not a claimed physical motion between poses.

| Coordinate | Pose A | Pose B |
| --- | ---: | ---: |
| Translation X (m) | 0.001369014284122849 | -0.001369014284122849 |
| Translation Y (m) | -0.0003436565267349692 | 0.0003436565267349692 |
| Translation Z (m) | 0.0004379846734035711 | -0.0004379846734035711 |
| Gibbs X | 0.00006760161702140975 | -0.00006760161702140975 |
| Gibbs Y | 0.0002524593157186448 | -0.0002524593157186448 |
| Gibbs Z | 0.0001357856293719552 | -0.0001357856293719552 |

For symmetric Gibbs coordinates, separation is `4*atan(||g||)` in this small-angle domain. With a rational `h<=||g||`, `4*(h-h^3/3)` is an exact rational lower bound. For this witness that bound is strictly greater than0.001 rad (diagnostic separation **1.1780894149 mrad**). By the angular triangle inequality, any center covering both needs radius at least about **0.589045 mrad**, above0.5 mrad. The report stores the exact lower-bound fraction and exact per-pose feasibility checks; the conclusion does not depend on rounded display values or optimizer accuracy. No translation impossibility is proved: maximum found translation separation is3.351622 mm, below twice the2 mm target, while the contractor's larger translation hull can still overestimate the feasible set.

The illustrated pair's maximum radial pixel errors are **0.138839 /0.138865 px**, so it fails the earlier0.10 px radial screen. Across all456 proposals,380 pairs pass coordinate boxes,143 violate the common attitude ball,81 also pass the radial screen, and **zero of those81** violate either common target ball. These dependent proposals reuse one fixture and are not independent trials. Zero found radial violations is **inconclusive**, not a proof that a sufficiently small common ball exists. Do not equate the box result with failure of the earlier radial model or turn a rendered maximum into a justified radial envelope.

### Validation and completion evidence

**234 focused tests passed in100.40 s**, no failures/skips:16 new tests and the218 prior interval/enclosure/audit/analysis/provider/support/consumer tests. The frozen exhaustive baseline is rerun unchanged and retains its prior statuses/counts. The initial14-pass/1-fail boundary assertion and subsequent1-pass/1-fail misconstructed overflow fixture are preserved above; the corrected two-test selection passes in4.64 s. No numerical solver/checker logic or acceptance target was changed to fix those test expectations.

The final eleven-case contraction report processes all supplied roots. Five original-input poses use +/-0.10 px coordinates and the unchanged +/-0.0001 px intrinsic /+/-1 micrometre survey premises and root domains; C/D were reserved before outcomes. These are hypothetical calibrated inputs, not acquired measurements. Outer radii are relative to the returned center, not certified errors of ICP/PnP.

| Case | Outer-set result | Conditional translation radius (mm) | Conditional attitude radius (mrad) | Roots processed /excluded | Passes |
| --- | --- | ---: | ---: | ---: | ---: |
| Origin, +/-0.10 px | Too wide | 3.190179 | 1.165364 | 4 /3 | 8 |
| Reserved A | Too wide | 3.191401 | 1.165570 | 4 /3 | 8 |
| Reserved B | Too wide | 3.190703 | 1.165294 | 4 /3 | 8 |
| Newly reserved C | Too wide | 3.191363 | 1.165388 | 4 /3 | 8 |
| Newly reserved D | Too wide | 3.191844 | 1.165550 | 4 /3 | 8 |
| Tight origin, +/-0.005 px | Bounded conditional | 0.172277 | 0.062776 | 4 /3 | 8 |
| Two rooms, +/-0.10 px | Too wide, both rooms kept | 3002.223915 | 1.165364 | 8 /6 | 16 |
| Repeated identical points | Too wide, endpoint witnesses kept | 10.000000 | 5.000000 | 1 /0 | 1 |
| Full four-chart rotations | Too wide; no chart silently selected | 17.320508 | 4000.000000 | 4 /0 | 4 |
| Impossible image intervals | Inconsistent, no conditional radius | Unavailable | Unavailable | 4 /4 | 0 |
| Points behind camera | Inconsistent, no conditional radius | Unavailable | Unavailable | 1 /1 | 0 |

All known feasible origin/reserved poses, both room poses and weak-case boundary witnesses are retained. A broad retained root is not a feasible-pose existence proof. Every snapshot serializes with `allow_nan=False`; metric availability is **0/11** diagnostic cases. No physical error exceedance/frequency is available, and none is reported as zero.

Each five-case timing benchmark performs one warm call followed by ten externally timed complete API calls, including the preconditioner, all roots/passes and returned summary; fixture generation and JSON writing are excluded. All ten outputs for a fixed problem match exactly. Timings are observations without a deadline guarantee; image extraction, exposure, transport and provider/map work are also excluded.

| Original-input case | Median complete call (ms) | Observed range (ms) | >10 ms calls |
| --- | ---: | ---: | ---: |
| Origin | 249.303 | 181.915–300.484 | 10/10 |
| Reserved A | 253.765 | 228.847–307.086 | 10/10 |
| Reserved B | 251.919 | 189.186–453.815 | 10/10 |
| Newly reserved C | 196.620 | 179.411–221.563 | 10/10 |
| Newly reserved D | 202.521 | 182.286–237.602 | 10/10 |

Runtime: Python3.12.16, NumPy2.4.3, SciPy1.17.1, Windows11; `OMP_NUM_THREADS=1`, inherited `OPENBLAS_NUM_THREADS=2`, `MKL_NUM_THREADS=2`, OpenCV workers16 unchanged. BLAS's actual worker count was not measured. This method is faster in these observations than the preserved seconds-long subdivision run, but the full original-input model has no successful accuracy case, and50/50 calls miss the10 ms target. Timing variation and excluded acquisition work prevent a latency guarantee.

Re-audited the actual producers: `sim_bridge.py` /`multi_bridge.py::_capture_frame()` still render RGB/depth and read camera simulator truth; time is still `step_count*dt`. `SensorFrame` still has nominal mount and optional simulated IMU fields, without bounded calibration or trusted exposure attestation. `evaluation/episode.py::from_scenario()` still passes default-FOV `CameraIntrinsics.from_fov()` to SLAM. `DepthOnlyEvidenceProvider` retains the same missing-evidence list and explicitly uncertified simulator-assisted seed. Existing camera-calibration validation documents finite rendered geometry tests and a principal-point correction, not independent depth/ray/mount/fault bounds. No new independently bounded source is connected. `feasibility-producer-audit.json` records ten unchanged producer/protection source hashes and the repository-search scope; it does not assert that no external artifact could exist.

All existing runtime sources are unchanged from `20fa7c9`; no new module is imported by production. There are zero physical trials, fresh renders or live exploration attempts, so no exploration video is required or missing. Rank-loss protection, obstacles, map history, clearance margins and the risk contract are preserved.

Local-only artifacts under `outputs/exploration-planning/independent-evidence-14/`: `feasibility-tests-01.log`, `feasibility-test-01/feasibility-report.json`, both `feasibility-correction-tests-01/02.log`, `feasibility-regression-tests-02.log`, `feasibility-test-02/feasibility-report.json`, `enclosure-test-04/pose-enclosure-report.json`, `feasibility-producer-audit.json` and `feasibility-verification.json`. The final report preserves every proposal/scale, accepted/rejected checks, exact lower fractions, original inputs, contracted roots and all50 timings. Verification records validated source/artifact SHA-256 values. No public code/artifact URL is invented for unpushed/local evidence.

### Design decision D14-10 and remaining implementation plan

**Retain #9's absolute deterministic contract and operational stop. Do not promote the current +/-0.10 px rectangular model to a0.5 mrad provider:** it admits a verified counterexample even with fixed nominal nuisance values. Optimizing that model cannot establish the missing bound. The tested contractor also misses timing by a large factor. This is a concrete rejection of this tested provider route, not a changed risk contract or a claim that all landmark/localization designs are impossible.

1. Under [#14](https://github.com/ThePyProgrammer/argus/issues/14), the next proposed model must preserve any **independently justified joint radial constraint** rather than discard it into coordinate boxes, or obtain an additional independently bounded attitude/reference input or a justified smaller acquisition envelope. The radial model remains unresolved; freeze its analytical criteria before further evaluation. No hardware or smaller envelope is selected or certified here.
2. Genuine depth/ray/intrinsic/mount/survey calibration, source fault/domain coverage, complete physical pose/association coverage and capture/exposure/clock trust remain prerequisites regardless of the mathematical model. Hashes, simulator truth, finite rendered maxima and repeated fitting cannot supply these. The audit/provider must retain unavailable behavior when any premise is missing.
3. [#12](https://github.com/ThePyProgrammer/argus/issues/12) still owns a timely real provider and actual-estimate/reference disagreement. [#13](https://github.com/ThePyProgrammer/argus/issues/13) still owns historical maps/body/future motion. [#9](https://github.com/ThePyProgrammer/argus/issues/9) still owns useful-navigation integration and any separately explicit risk-policy decision; [#11](https://github.com/ThePyProgrammer/argus/issues/11) retains broader evaluation. No issue is closed or criterion narrowed; original #14 checklist remains2 checked /4 unchecked.

| Original #14 criterion | Updated status |
| --- | --- |
| Inventory sources /freeze proposal | Prior two completed investigation items retained; producer gaps confirmed and new criteria frozen before outcomes |
| Supply versioned genuine evidence/runtime validity | **Incomplete**: no independent bounded source/artifacts acquired |
| Distinguish ambiguity /fault/rank cases | **Partial**: exact coordinate-box counterexample and conservative contractor tests pass; physical identity/domain/fault evidence absent |
| Reserved outcomes /runtime /dependencies | **Partial**: five frozen synthetic poses reported, all50 timing failures preserved, radial model inconclusive; no independent physical calibration/exceedance evidence |
| Deliver usable evidence to #12 | **Incomplete**: coordinate model fails attitude feasibility and tested implementation misses freshness; keep #14 blocking #12 |

### Verified D14-10 publication

Published and read back the exact [#14 feasibility/counterexample field notes](https://github.com/ThePyProgrammer/argus/issues/14#issuecomment-7260422934), [#12 provider-feasibility handoff](https://github.com/ThePyProgrammer/argus/issues/12#issuecomment-7260423236) and [#9 model decision/blocker note](https://github.com/ThePyProgrammer/argus/issues/9#issuecomment-7260423538). Original bodies, prose formatting and checklists remain unchanged; #14 retains2 checked /4 unchecked original criteria. Open states for #9/#12/#13/#14 and the native parent/blocker relationships were verified intact. `feasibility-publication-result.json` preserves exact saved comments and verification results. No issue was created/closed, no formatting-only helper files were created, and commits remain local/unpushed.

## D14-11: frozen joint radial-input feasibility

November29,2026. Continue from clean `9264406b753068beac914a75279c6b94eddacf9d` (same ignored-directory warnings); read AGENTS.md and current open #9/#12/#13/#14. User authorized continued work. Freeze the stricter joint model and evaluations before outcomes. D14-10's coordinate-box counterexample remains valid; this stage must not reinterpret it as a radial counterexample.

### Model and enclosure argument

Add an explicit standalone radial model with exact binary64 measured centers and finite nonnegative scalar radius r in pixels; reject missing/nonfinite/boolean/mismatched fields. The existing coordinate problem must cover the entire bounding rectangle of each disk, not silently intersect it with narrower boxes. Radius0.1 is a binary64 input upper radius; separately retain the exact decimal0.10 screen in witness scoring. Their sub-ulp difference must not decide an asserted counterexample. All survey/intrinsic/domain premises remain conditional.

Let H(x) be D14-10's denominator-cleared reprojection polynomial relative to the measured center, without pixel-error nuisance intervals. Every feasible point has `H_i(x)=Z_i(x)*e_i`, `||e_i||<=r`, with scaled quaternion-numerator depth Z. For a fixed row C, the joint error support is bounded by `r*sum_i(max_abs(Z_i)*norm(C_i))`, where each `C_i` has the two coefficients for that corner. Use explicitly outward norms/products/sums. This is worst-case addition across corners, not statistical independence. Combine with interval mean-value Jacobians to contract coordinates as before, preserving axes with diagonal intervals containing zero, all roots and all unknown branches. Full arithmetic or preconditioner failure remains unavailable. The old rectangular solver/defaults remain unchanged.

For a single surviving root, also bound translation/Gibbs displacement jointly using fixed integer direction rows W, arbitrary finite preconditioner rows C, and `W*(x-c)=-C*H(c)+C*Z*e-(C*J-W)*(x-c)`. Every term on the right is outward-enclosed. Use the386 distinct integer surface directions of the cube `[-4,4]^3` in each3D subspace. For every unit vector, rounding the other two coordinates on its largest-component cube face gives a grid direction with cosine >=`1-1/4^2=15/16`; therefore norm displacement <=maximum normalized directional support divided by15/16. Norm denominators must use outward lower bounds. Gibbs norm gives angular radius at most twice that norm; intersect with existing hull-radius bounds. This is an analytical finite cover, not a sampled maximum promoted to a bound. If several roots/charts survive, keep their full ordinary outer hull and explicitly skip the single-root directional refinement.

### Frozen implementation and evaluation criteria

1. Implement an unregistered radial model, mean-value contractor and directional outer-radius refinement. Maximum8 passes per supplied root, no root splitting; all supplied roots must be processed or fail unavailable. Fixed grid resolution4, no fitted directions or smaller error envelope. Keep metric unavailable and null operational bounds even when numerical screens pass. Document independent implementation/platform review as missing.
2. Reuse all five D14-10 origin/reserved A/B/C/D poses with the same fixed roots (all four charts, translation +/-0.010 m, Gibbs +/-0.0025), sixteen surveyed corners, 1920x1440 nominal70-degree intrinsics, +/-0.0001 px focal/principal, +/-1e-6 m survey and r0.10 px. Add reserved E: `t=(0.0002,0.0006,-0.00025),g=(-0.000025,0.000055,0.00004)` and F: `t=(-0.0008,0.0001,0.00035),g=(0.000045,-0.00005,-0.00002)`. Truth only generates/scores synthetic observations; never centers or shrinks domains. Score every case against unchanged2 mm /0.5 mrad, with no promised success.
3. Test exact disk support inequalities with Fraction arithmetic and constructed disk errors; grid-cover inequalities on boundary/axis and seed42 vector checks; known feasible containment with64 simultaneous common survey/calibration/pose perturbations and image errors strictly inside the disks. Include contact/zero radius, invalid/binding/numeric faults, uninformative/invalid preconditioners, repeated points, two rooms6 m apart, full four-chart rotations, impossible/behind-camera points and permanent metric/rank refusal. No averaging or map/risk changes.
4. For the origin only, propose nonlinear **radial** symmetric pose pairs with76 objectives (six signed coordinate axes plus32 seed42 normal directions in each translation/attitude subspace). Use SLSQP on scaled pose parameters `(0.001,0.001,0.001,0.00025,0.00025,0.00025)`, zero start, original root limits, constraints for both poses, max200 iterations, ftol1e-12, eps1e-8; record success/failure, do not trust its tolerances. Test fixed inward scales `(1., .9999, .999, .99, .95, .9, .8, .5)` and verify both actual rational projections, all inputs/depth/domain and squared radial errors with exact Fraction arithmetic. Exact angular/translation separation proof remains D14-10's method. Verify any claimed violation under both the binary64 radius and exact decimal0.10 screen. Lack of a violating witness is inconclusive unless an independent analytical outer enclosure meets the targets; no optimizer is a global proof.
5. Benchmark seven frozen original-input cases: one warm call and ten externally timed full calls, with all contraction/preconditioner/directional-summary work included. Preserve50 previous timing failures and record all70 new timings, >10 ms calls, settings, radii and every failed screen. Acquisition/transport/trusted capture and physical calibration are excluded; no deadline guarantee or real-world certificate from timings.
6. Preserve inputs/results/failures under fresh `radial-*` output names. Run new meaningful tests plus selected prior interval/contractor/audit/provider/support/consumer regressions, avoiding old rendered matrices and repeated live all-stop runs. Commit small changes and publish/read back partial #14/#12/#9 field notes with original text/checklists/states/dependencies intact. Keep #14 operationally blocking #12; no new live attempt or video is needed for synthetic mathematics.

- [x] Implement and test the radial support/contractor/directional enclosure without losing feasible poses.
- [x] Evaluate all frozen/reserved cases and nonlinear proposals; distinguish verified impossibility, conditional successful outer bounds and unresolved overestimation.
- [x] Report timing and independent-evidence limitations, commit and publish the verified design decision.
- [ ] Acquire genuine independent calibration/domain/capture evidence and deliver a timely operational provider/map path. **Not supplied by synthetic radial bounds.**

### Numerical review correction before radial outcomes

Review found that `lo/2+hi/2` for a fixed minimum positive subnormal interval returns0, outside that interval. A mean-value path requires its reference point inside the differentiated box. Add a clamped interval-midpoint primitive and use it in the previous rectangular contractor and the new radial method; test both subnormal signs, adjacent endpoints and extreme finite ranges with exact Fraction comparisons. The radial result explicitly uses that same center for both joint directional and coarse hull radii. This is a numerical-assumption repair, not a changed fixture, error/age target or search control. D14-9's exhaustive solver/default controls remain unchanged. Regress the prior contractor and preserve all existing feasibility/timing evidence.

### Preserved D14-11 initial outcome and frozen proof refinement

`radial-tests-01.log`: **9 passed in64.94 s**, no failures. All seven original-input cases process all roots and have conditional translation radius1.954 mm (passes2 mm) /attitude radius0.696 mrad (fails0.5 mrad); all70 measured calls miss10 ms. The exact radial search accepts537/608 proposed pairs; none violates either target, and69/76 optimizer calls report success. Largest verified angular separation is0.981199998 mrad, with both poses' radial errors below0.099990 px and passing exact decimal0.10. This establishes a lower limit around0.490600 mrad on any common radius, but no impossibility at0.5 mrad. The initial upper bound remains inconclusive. Preserve the complete13-case report, all timings, proposal rejections and old coordinate-box counterexample.

Before additional proof outcomes, freeze a **separate refinement**; original8-pass/m4 results and timings remain unchanged. Keep every input bound/domain and the2 mm /0.5 mrad target. Use an m6 cube-face cover (866 directions). A sharper analytical constant follows because normalization along a fixed largest-component face has derivative norm <=1/m: nearest-grid displacement <=sqrt(2)/2 gives unit-vector displacement <=sqrt(2)/(2m), hence cosine >=`1-1/(4*m^2)=143/144`. Use an outward lower representation, not a sampled coverage claim.

Prepare fixed angular equation coefficients once from the contracted origin's midpoint Jacobian, using433 canonical antipodal directions and sign-negated partners. Numerically minimize `sum_i(max_abs(Z_i)*norm(C_i))` subject to `C*J_mid=W` with SLSQP, analytic gradients/equality Jacobian, maximum200 iterations, ftol1e-12, coefficient smoothing1e-12, starting at the pseudoinverse coefficients. Any selected coefficient row remains merely a finite constant; use the best finite initial/candidate objective, preserve optimizer failures, and re-evaluate every actual mean-value remainder/nuisance/radial-support term with outward arithmetic. Numerical equality residuals must be enclosed in `C*J-W`, not assumed zero. No optimality or numerical inverse is a proof. Cached coefficients may be reused across cases only because each case recomputes the complete enclosing inequality; altered geometry cannot silently validate a cached bound.

Score the same seven poses plus newly reserved G: `t=(0.00045,-0.00055,-0.00015),g=(0.000035,0.00002,-0.000055)` and H: `t=(-0.00025,0.00045,0.0005),g=(-0.00006,-0.00003,0.000035)` before any coefficient outcomes. Report all refined radii and scoring containment, including failures; reused cases are development cases, G/H are reserved for this refinement only. Cache-preparation time is separate. Benchmark three externally timed complete baseline-plus-refinement calls per case (27 calls), including ordinary contraction and all fresh proof calculations; disclose cache preparation exclusion and all10 ms misses. Keep the base radial method untouched, operational bounds unavailable, source/capture/domain trust missing, and original issue criteria open. Independently review/test the new cover constant and cached-coefficient residual handling. A successful conditional proof would settle mathematical sufficiency for these supplied domains, not source calibration or real-time navigation.

### Preserved fixed-weight outcome and final frozen polynomial remainder

`radial-refinement-tests-01.log`: **4 passed in39.93 s**, no failures. Cache preparation takes18.830002 s;231/433 optimizer calls report success, but every selected finite row is rechecked by the interval proof regardless. All nine cases remain above the attitude target at0.50930–0.50964 mrad; none is relabelled successful. `radial-bound-decomposition.json` records a diagnostic decomposition of the worst origin direction `(2,6,3)`:0.494717 mrad joint pixel support,0.003707 mrad center calibration/survey term and0.010877 mrad interval mean-value residual. The displayed sum is diagnostic arithmetic, not an additional proof. All initial inputs, coefficients, outputs and timing failures remain preserved.

Freeze one final analytical refinement before its outcome: exploit the **exact cubic structure** instead of separately enclosing each derivative contribution. Expand the center-based polynomial H(c+delta) in six displacement variables; it has at most40 monomials (constant, six linear, six Gibbs-quadratic, nine Gibbs/translation mixed and18 cubic). Bound each coefficient over the original calibration/survey nuisance intervals. Combine each coefficient with the same already prepared866 fixed C rows using outward arithmetic **before** multiplying by its displacement monomial; subtract W from linear coefficients exactly through outward operations. Then `W*delta=-C*H(c)-sum_nonconstant((C*coefficient-W_linear)*monomial)+C*Z*e`. No remainder is omitted, no Hessian approximation or independence assumption is introduced, and coefficient/monomial dependencies are only relaxed outward. Use the same m6 analytical cover and all nine input cases/coefficient rows; no additional optimization, narrower input/domain or relaxed target. Add exact Fraction polynomial-evaluation tests and known feasible containment/consumer refusal checks. Record the original mean-value variant separately and benchmark three full polynomial-proof calls per case, including fresh contraction/coefficient enclosure/support work, excluding the disclosed one-time weight preparation. Report all27 timings and every failure. Existing source, capture, domain, arithmetic-review and10 ms operational blockers remain unchanged even if this mathematical bound passes.

`radial-polynomial-unit-tests-01.log` preserves an initial assertion failure: the test incorrectly required exactly40 monomials, while the frozen derivation says **at most40**; the actual projection has37 because three potential cubic cross terms are structurally absent. Change only that count assertion to the frozen upper limit and retain exact full-polynomial evaluation checks; no coefficient or numerical bound is changed. The first origin smoke returns a provisional0.498796 mrad conditional bound, saved in `radial-polynomial-smoke.json`; it is not accepted as validated evidence until the independent exact tests and full selected regression pass.

## D14-11 results: joint radial bounds meet conditional accuracy targets (November 29, 2026)

**Partial #14/#12 analytical progress; operational evidence remains unavailable.** At local implementation/test revision `4c6eba64096f2c5c072ce06a92ae44b82915d7a1` (unpushed), the complete-polynomial radial method encloses all feasible poses within the supplied input/domain model below **2 mm translation /0.5 mrad attitude** for all nine frozen cases, including the two newly reserved G/H. Bounds span **1.953674–1.954762 mm /0.498796–0.499121 mrad**. Source premises and domains were not narrowed and targets were not relaxed. Earlier too-wide bounds and the coordinate-box counterexample remain preserved. The positive result is conditional mathematics with explicit missing numerical review/source trust, not independent calibration or useful navigation.

### Explain it to me like I'm 10: before and after

Allowing a corner's horizontal and vertical errors independently makes a square. Keeping their combined error inside a circle gives more information. The new calculation uses that circle and keeps every term in the camera equations, so it can account for cancellations without throwing away possible camera locations. Under the supplied error limits and list of possible locations, the resulting region is small enough for the proposed accuracy target. We still need evidence that the actual camera, survey and timing obey those limits; the calculation takes far too long for the current freshness requirement.

**How this helps the parent issue (like I'm 10):** [#12](https://github.com/ThePyProgrammer/argus/issues/12) needs a justified ruler for pose errors. This supplies a conditional derivation at the original radial image-error target instead of requiring the much tighter +/-0.005 px demonstration. #14 still must justify the real input limits and complete location/identity domain. #12 still owns timely provider delivery and disagreement with the actual pose estimate; #13 owns old maps/body/future motion; #9 owns the useful-navigation gate and retained deterministic policy.

| Ordered event | Before (`9264406`) | After (`4c6eba6`, actual synthetic evaluation) |
| --- | --- | --- |
| 1. Represent corner error | Coordinate boxes admit a verified1.178089 mrad ambiguity | **Explicit radial disks retain horizontal/vertical coupling; the old box counterexample fails these disks** |
| 2. Enclose all supplied possibilities | Rectangular mean-value contractor yields too-wide original-input bounds | **Joint support over all corners, all supplied roots processed, wrong-room/weak/full-rotation alternatives preserved** |
| 3. Tighten the angular proof | No proof at the radial target | **Initial radial0.696 mrad and fixed-weight0.509 mrad failures retained; complete cubic coefficient enclosure reaches0.4988–0.4991 mrad** |
| 4. Test independence/accuracy claims | Input/source calibration absent | **Exact polynomial/nuisance checks and64 perturbed feasible poses pass, while every operational metric field remains null** |
| 5. Measure timing | Prior50 contractor calls miss10 ms | **All124 new timed calls also miss10 ms; successful polynomial calls cost466–644 ms, excluding one-time preparation** |
| 6. Admit motion/map | Unavailable evidence stops; seed uncertified; rank loss permanent | Unchanged; **the successful conditional result is explicitly rejected by the existing consumer** |

### How the current system works and code changes (TL;DR)

Production still follows rendered depth/nominal calibration -> local cloud -> ICP/uncertified simulator-assisted seed -> unavailable pose/sensor evidence -> separate navigation/map refusal. No new module is registered or imported by that path. All bridge, provider, seed/rank, exploration, map, controller, obstacle and margin sources remain unchanged from `9264406`. The only prior prototype correction clamps mean-value centers inside subnormal intervals; no operational policy changes.

Small local implementation commits, unpushed; no public implementation URLs are claimed:

- `e30c0d7`: `src/slam/enclosure_intervals.py::interval_midpoint()` clamps the finite half-sum into the interval, repairing the subnormal point-box edge case. `pose_contraction.py` uses it; exact subnormal/extreme tests pass. Old normal-case results are unchanged.
- `c788bd9`: `src/slam/radial_pose.py` binds explicit measured centers and a joint radius to a coordinate rectangle covering the whole disk. Polynomial mean-value contraction and an analytical cube-face cover provide outer bounds. Unknown/unprocessed/numeric cases cannot authorize; repeated rooms remain multiple hypotheses. `scripts/radial_pose_feasibility.py` checks nonlinear proposals with exact rational projection and radial distances. `test_radial_pose.py` tests disk support, cover, bindings, faults, ambiguity and64 simultaneous common calibration/survey/pose perturbations.
- `4c6eba6`: `src/slam/pose_polynomial.py` expands the complete denominator-cleared cubic at the returned center, with interval calibration/survey coefficients. `radial_pose_refinement.py` combines fixed rows before bounding the37 nonzero monomials, retains every term and uses a separately proved m6 cover. Coarse boxes are intersected with the resulting joint translation/attitude balls; the balls bound the feasible subset, not every impossible corner of those boxes. The original method remains callable and unchanged.
- `4c6eba6`: `scripts/prepare_radial_weights.py` prepares finite coefficient rows with numerical optimization, but every case recomputes all coefficient/equality/nonlinear/nuisance errors outward. `test_radial_pose_refinement.py` checks the exact cubic against independent Fraction quaternion equations in all charts, simultaneous common nuisance perturbations, zero/invalid weights, all nine cases, wrong rooms and rejection of the successful conditional output.

Representative actual complete-polynomial evaluation in `polynomial_angular_radius()`; abridged existing-code excerpt, construction of all coefficients/monomials and the analytical cover omitted:

```python
combined = outward_sum(weights.coefficients[:, :, None] * coefficients[None], axis=1)
# ... construct every monomial and subtract the target linear coefficients ...
residual = outward_sum((combined - linear) * monomials[None], axis=1)
supports = -residual + Interval(-noise, noise)
```

Here the two coefficients for each corner contribute `r*max_abs(Z)*norm(C_pair)` to joint error support, summed worst case over corners. Common bias is not averaged away. For every fixed finite row, exact equality is enclosed through `C*coefficient-W_linear`; numerical inverse/equality/optimizer accuracy is never assumed. Coefficient preparation reports231/433 successes;202 optimizer failures remain recorded and still yield only finite candidate constants. The independent inequality checks handle their actual residuals. [SciPy's SLSQP documentation](https://docs.scipy.org/doc/scipy/reference/optimize.minimize-slsqp.html) describes the optimizer; its stopping tolerance is not a bound. Arithmetic soundness remains conditional on the outward binary64 implementation/platform and independent review remains missing.

### Validation and completion evidence

Final selected regression: **246 passed,3 deselected in147.77 s**, no skips/failures. This includes15 new unique tests (14 radial/refinement and one midpoint regression) plus231 selected existing tests. The three unchanged expensive D14-9 exhaustive-search fixture tests were deliberately deselected; their preserved prior evidence remains and all other interval/enclosure/rectangular-contractor/audit/analysis/provider/support/consumer regressions run. The strengthened exact coefficient test additionally passes in4.15 s after adding simultaneous shared survey/intrinsic nuisance assignments; implementation code is unchanged by that extra test check. Initial runs pass14 midpoint tests in3.86 s,9 radial tests in64.94 s and4 fixed-weight tests in39.93 s. The count-assertion failure is preserved above; corrected exact polynomial checks pass in3.93 s. No frozen accuracy threshold, fixture, domain or input bound changed to fix it.

All nine polynomial cases retain the known feasible scoring pose and meet the unchanged two screens. Only G/H are newly reserved for the final coefficient/cover refinement; earlier cases are reused development fixtures. All use the same sixteen points,1920x1440 nominal70-degree intrinsics,0.10 px radial upper radius, +/-0.0001 px focal/principal envelopes, +/-1e-6 m surveyed coordinates and explicit translation +/-0.010 m /Gibbs +/-0.0025 root domains in all four charts. Scoring poses generate observations only; they never enter a solver or shrink/center its domains.

| Frozen pose | Translation radius (mm) | Initial radial attitude (mrad) | Fixed-row mean-value attitude (mrad) | Complete cubic attitude (mrad) |
| --- | ---: | ---: | ---: | ---: |
| Origin | 1.954349 | 0.696291 | 0.509301 | **0.498796** |
| A | 1.954683 | 0.696382 | 0.509428 | **0.498917** |
| B | 1.954057 | 0.696210 | 0.509406 | **0.498899** |
| C | 1.953927 | 0.696236 | 0.509463 | **0.498954** |
| D | 1.954762 | 0.696363 | 0.509556 | **0.499043** |
| E | 1.953674 | 0.696152 | 0.509452 | **0.498944** |
| F | 1.954654 | 0.696289 | 0.509634 | **0.499121** |
| Newly reserved G | 1.954585 | Not separately benchmarked | 0.509469 | **0.498957** |
| Newly reserved H | 1.954744 | Not separately benchmarked | 0.509534 | **0.499021** |

G/H still recompute the ordinary radial contraction as part of every complete refinement call; only its separate benchmark was excluded. Worst angular slack is about **0.000879 mrad (0.879 microradian)** below target: this does not support a wider error envelope, different camera/domain or rounding a failed bound down. The proofs apply to the supplied feasible set under all declared nuisance intervals; passing finite fixture tests is not itself a proof of platform arithmetic or source accuracy.

The exact radial search proposes608 pairs from76 objectives, accepts537 pairs and finds no violating pair.69/76 optimizations report success; every finite proposal, including failed optimizer outputs, undergoes the same exact checks. Largest verified separation is **0.981199998 mrad**, with both radial errors below0.099990 px and passing exact decimal0.10; it requires any common radius to be at least about0.490600 mrad but does not disprove0.5 mrad. Search non-discovery alone remains inconclusive; the separate analytical upper enclosure supplies the positive conditional result. No global optimum or independent trial count is claimed.

The radius is the supplied binary64 value0.1; witness tests also require any claimed violation to pass exact decimal0.10, so a sub-ulp radius difference cannot decide an impossibility claim. The old coordinate-square counterexample remains rejected by this disk model and remains a valid counterexample to the square model. Full rotation roots (`[-1,1]^3`) remain too wide; two rooms retain both associations with >3 m translation radius; repeated-point Z/optical-axis endpoints remain possible; impossible/behind-camera inputs return inconsistent without conditional radii. Missing/malformed/binding/arithmetic faults remain unavailable/invalid. All snapshots serialize finitely and preserve null operational bounds.

| Timed method | Full calls | Observed range (ms) | Median (ms) | >10 ms calls |
| --- | ---: | ---: | ---: | ---: |
| Initial joint radial | 70 | 291.060–471.148 | 330.821 | 70/70 |
| Fixed-row mean-value refinement | 27 | 350.891–514.735 | 372.084 | 27/27 |
| Successful complete-polynomial refinement | 27 | 465.601–643.684 | 497.396 | 27/27 |

One-time coefficient preparation takes **19.593756 s** in the final run, including preparation diagnostics; it is excluded from the27 per-call polynomial timings and reported separately. Each timed call includes fresh ordinary contraction, all roots, actual model coefficients/nuisance/depth support, directional proof and result construction. All repeated outputs match. Acquisition/exposure, transport, the audit/provider/map path and trusted clock binding remain excluded. These observations establish **124/124 deadline misses**, not a latency guarantee; old timing failures are preserved. Python3.12.16 /NumPy2.4.3 /SciPy1.17.1, Windows11, `OMP_NUM_THREADS=1`, inherited BLAS/MKL variables2 and OpenCV workers16; actual BLAS worker count unmeasured. No global thread-policy change is made.

The producer re-audit (`radial-producer-audit.json`) confirms unchanged rendered RGB/depth, nominal FOV/mount, simulator-assisted uncertified seed, simulation-clock capture labels and unavailable production evidence. No independent bounded source/artifact is delivered. There are **zero physical trials, new renders or live exploration attempts**; no exploration video is required or missing. Existing obstacle content, rank-loss protection, clearance margins, map history and all production paths are preserved.

Local-only artifacts under `outputs/exploration-planning/independent-evidence-14/`: `radial-midpoint-tests-01.log`, `radial-tests-01.log`, `radial-test-01/`, `radial-refinement-tests-01.log`, `radial-refinement-test-01/`, `radial-bound-decomposition.json`, both `radial-polynomial-unit-tests-01/02.log`, `radial-polynomial-smoke.json`, `radial-regression-tests-02.log`, `radial-test-02/`, `radial-refinement-test-02/`, `radial-polynomial-nuisance-tests-01.log`, `radial-producer-audit.json` and `radial-verification.json`. Reports retain exact proposals/rejections, inputs/domains, all coefficients and optimizer statuses,37-monomial proof metadata, coarse boxes/centers/radii and every124 timing sample. Verification records validated source/artifact hashes and unchanged production-source hashes. No public artifact/code URLs are invented for local/unpushed evidence.

### Design decision D14-11 and remaining implementation plan

**Joint radial evidence is mathematically sufficient for the proposed camera-pose screens in these supplied restricted domains, conditional on the stated bounds and arithmetic. Retain the operational stop.** This advances D14-10's unresolved radial question without overturning its coordinate-box impossibility result or changing #9's deterministic policy. A prototype alone cannot establish the input limits or a timely source.

1. [#14](https://github.com/ThePyProgrammer/argus/issues/14) still needs independently justified radial/image/ray/depth, intrinsic, mount and survey envelopes, their domain/fault exclusions and trusted capture/exposure/clock binding. The +/-0.0001 px and +/-1 micrometre premises remain hypothetical requirements, not metrology results or finite rendered maxima promoted to bounds.
2. The positive result covers only the supplied +/-1 cm translation regions and four small orientation charts, **not all physical locations/rotations or room identities**. An independent coarse prior/domain/association argument must justify excluding every other physical possibility at each capture. The existing seed cannot supply it. A broad all-rotation experiment remains too wide, and matching rooms remain ambiguous. Nine local poses do not validate useful travel, occlusion, dynamic objects or a broad acquisition domain.
3. Computation still costs hundreds of milliseconds under a10 ms freshness target, even with coefficient preparation cached. A future timely proof/source needs a separately frozen implementation and end-to-end evaluation; do not declare the current method real-time, reuse stale evidence, propagate through dropout without bounds or enable live trials merely because a mathematical screen passes.
4. [#12](https://github.com/ThePyProgrammer/argus/issues/12) owns actual provider delivery and estimate/reference disagreement; these bounds are around the returned reference center, not the existing ICP estimate. [#13](https://github.com/ThePyProgrammer/argus/issues/13) owns old maps/body/future-motion propagation. [#9](https://github.com/ThePyProgrammer/argus/issues/9) retains useful nonzero navigation and any explicit risk-policy decision; [#11](https://github.com/ThePyProgrammer/argus/issues/11) retains broader evaluation. No new sensor/hardware, backend, probability policy, seed certification, rank weakening, obstacle deletion or margin reduction is adopted.

| Original #14 criterion | Updated status |
| --- | --- |
| Inventory available inputs | Prior completed inventory retained; no independent source is newly acquired |
| Freeze bundle and quantitative criteria | Prior completed proposal retained; radial/refinement/poly criteria committed before their outcomes; targets unchanged |
| Supply genuine artifacts/runtime validity | **Incomplete**: conditional mathematics and consistency checks do not acquire or authenticate calibration/capture/domain evidence |
| Distinguish ambiguity/fault/common bias/rank | **Partial**: joint analytical bounds and exact/witness/fault/refusal tests pass; real source/domain/fault trust remains absent |
| Reserved outcomes/runtime/dependence | **Partial**: all nine frozen polynomial cases pass accuracy;124/124 timing failures and all prior failures retained; no independent physical calibration or timely end-to-end source |
| Deliver usable evidence to #12 | **Incomplete**: independent inputs/complete domain/capture trust, arithmetic review, timing and production/map integration remain blockers |

### Verified D14-11 publication

Published and read back the exact [#14 joint radial proof/results](https://github.com/ThePyProgrammer/argus/issues/14#issuecomment-7262023217), [#12 provider handoff](https://github.com/ThePyProgrammer/argus/issues/12#issuecomment-7262023522) and [#9 conditional-feasibility/operational-stop decision](https://github.com/ThePyProgrammer/argus/issues/9#issuecomment-7262023812). All four original issue bodies and their formatting/checklists remain unchanged; #14 retains2 checked /4 unchecked original criteria. Open states and native parent/blocker relationships were verified intact. `radial-publication-result.json` preserves exact saved comments and verification results. No issue is created/closed, no formatting-only helper files are created, and all implementation commits remain local/unpushed.

## D14-12: frozen proof-path performance investigation

November29,2026. Continue from clean `9fafcb165efb7f39bdc3b5f2bd8f33379012d355`, same ignored-directory warnings. Read AGENTS.md and current open #9/#12/#13/#14. User authorized continued work. The conditional joint accuracy proof now passes; computational freshness and independent source/domain/capture evidence remain missing. Freeze profiling before new timing outcomes, then freeze any selected optimization before evaluating it.

1. Profile only the existing frozen origin development fixture and already prepared finite weights from `radial-refinement-test-02`. One warm call, five unprofiled complete polynomial calls, then five cProfile calls; retain all outputs, timing samples, `.prof` and cumulative/self-time summaries under fresh `proof-performance-*` paths. Cached coefficient preparation and fixture construction are excluded and labelled; every contraction/root/interval/polynomial/support/result operation remains inside the call. No render/live exploration, source installation or production change for this diagnostic.
2. Select the actual measured bottlenecks, then record the proposed exact computation changes and numerical assumptions before new optimized outcomes. Do not reduce input/domain coverage,8 contraction passes,866 proof directions, all37 monomials, accuracy targets or the10 ms age screen. Independent error evidence still cannot be manufactured by speed.
3. Preserve the original Python implementation as the reviewable reference and keep any new acceleration opt-in/unregistered. Every input/root/association is processed or explicitly unavailable. If using different numerical kernels, justify their outward/error enclosure first; unchecked BLAS/fast math, optimistic operation timing or point-estimate acceptance is not an enclosure. Incomplete/nonfinite/bad-cache/numeric/unsupported behavior must retain refusal. Never certify a seed or alter rank, obstacles, maps, margins or policy.
4. Freeze paired runtime/accuracy equivalence, exact arithmetic/feasible-witness tests and reserved inputs before optimized evaluation. Preserve failures and compile/cache/setup costs separately. Report all end-to-end exclusions. A finite warm benchmark is not a hard deadline or source attestation.
5. Commit small changes; run meaningful focused regressions and publish/read back verified partial #14/#12/#9 evidence, keeping all original bodies/checklists/open states/dependencies. No live all-stop attempt is needed for this numerical performance question.

- [x] Profile the complete existing proof and identify measured costs.
- [x] Freeze and implement justified opt-in acceleration; verify enclosure and refusal behavior.
- [x] Report paired accuracy/runtime, all failures, independent-input blockers and verified publication.

### Measured profile and frozen optional compiled path

`proof-performance-profile-01/profile-report.json` preserves five warm unprofiled complete origin calls (249.440–621.159 ms) and five cProfile calls. Profiled cumulative time4.369 s: ordinary radial processing3.259 s, root contraction2.813 s, polynomial observations2.394 s, final polynomial angular proof1.108 s. There are54,980 computed-interval constructions,15,180 interval multiplications and18,235 slices across five calls. Validation, broadcasting and tiny array allocations dominate rather than a single large linear algebra operation. Timings are diagnostic, not an age guarantee. No runtime source changed during profiling.

Before accelerated outcomes, freeze an optional Numba0.68.1/llvmlite binary-wheel prototype, keeping installed NumPy2.4.3 unchanged. Numba is absent initially; add a separate optional proof dependency and install only that extra in the project environment. Ordinary application imports/defaults must not require it. The Python interval implementation remains the reference. Use nopython CPU kernels, `fastmath=False`, no parallel reductions and no unchecked BLAS for exclusions/radii. Approximate inverses may still select fixed coefficients because all resulting equation residuals are enclosed.

Trace a scalar interval arithmetic tape from the same complete cubic coefficient construction, then evaluate it in compiled loops with explicit outward elementary arithmetic. Use the complete37 monomials for polynomial values/Jacobians and centered proof,8 contraction passes, all roots and all866 angular directions plus the existing386 translation cover. No term/direction/association is dropped. Keep every final result metric-unavailable. Any implementation-order rounding differences must be bounded outward and independently checked, not assumed exact. If using bit-level adjacent-float operations, verify them against NumPy nextafter for signed zero, subnormals, normal/extreme finite values and random bit patterns; overflow/nonfinite results must fail unavailable. Compilation/unsupported/missing-dependency faults must never masquerade as inconsistency or success.

Freeze paired comparisons on the nine prior cases and newly reserved I: `t=(0.00055,0.00035,-0.00045),g=(-0.00004,0.000015,0.00006)` and J: `t=(-0.0007,-0.0002,0.00015),g=(0.000055,0.000035,-0.000045)`. Same original radius/calibration/survey/pose roots; scoring truth never enters a solver or narrows domains. Require known feasible containment, unchanged2 mm /0.5 mrad conditional screens and all operational nulls. Check primitive/polynomial/Jacobian enclosures against exact Fraction identities and previous independent-witness tests. Compare all root dispositions/hypotheses and hulls; record every numerical difference. Require corresponding hull endpoints within1e-9 m/Gibbs and radii within1e-9 m/rad, while independently checking containment; this tolerance is diagnostic equivalence, never a pruning allowance. A mismatch must fail and be preserved.

Cover two rooms, weak points, broad rotations, impossible/behind-camera and zero-radius/contact, calibration/radius/identity/shape errors, changed coefficients and overflow/nonfinite arithmetic. Keep permanent rank-loss and consumer refusal tests. Measure cold compilation/first call and cache/setup separately, then for each11-case input measure five complete Python reference calls and ten complete compiled calls after warming. Include model packing, all roots/contraction/coefficients/support/summary work inside each timed call; fixture creation and already disclosed coefficient preparation are outside. Report all55+110 timings,10 ms exceedances and speed ratios without a hard real-time claim. Retain failures even if the target is missed. Independent input/capture/domain proof, numerical review and acquisition/transport/provider/map costs remain excluded and operationally blocking. No live attempt is warranted by these synthetic optimizations.

The first native unit selection passes7 tests in130.75 s, including1024 random bit patterns/extremes for adjacent-float equivalence, exact Fraction primitives and all-chart coefficient/Jacobian comparison. This exposes a large compiler setup cost, not a warm proof duration. Before the first complete-call measurement, prevent forced inlining of tuple-level arithmetic helpers; scalar outward primitives remain strict, and no operation/rounding rule changes. Contraction uses the same complete analytic cubic Jacobian expression as the reference (not a truncated derivative); the final polynomial coefficients are traced from the shared reference expression. Record a fresh-cache first complete call and repeat numerical tests after this compiler-only change.

The fresh-cache first complete call (`proof-performance-cold-01.json`) costs76.748247 s and returns a bounded conditional result; its ten warm calls cost15.473–18.968 ms, all missing10 ms. Preserve this failed timing expectation. Native origin hull endpoints differ from the Python reference by <=8.674e-19 and radii by <=1.302e-18; independent fixture containment still must run for every reserved case. `proof-performance-native-stage-01.json` measures median coefficient trace0.0209 ms, large interval combination6.9123 ms, fixed support0.4400 ms and one-root contraction0.2889 ms.

Before another optimized outcome, freeze a finite-check hoist limited to fixed-coefficient dot products: validate every C/B endpoint and interval order once, keep identical sign-selected products/adjacent-float rounding and the identical pairwise addition tree, then validate each final dot interval. Products have finite inputs; overflow may introduce an infinite endpoint, and addition/negation/adjacent-float steps cannot turn that into a finite valid pair (NaN also propagates through this tree). There is no min/max reduction inside this dot that could discard an invalid value. Thus final finite/order checks preserve refusal while removing per-element exception branches; this argument does not authorize removing checks from general interval multiplication or other kernels. Compare directly to the reference interval dot on random signs, cancellation, subnormals, finite extremes, deliberate overflow and malformed inputs. Keep all existing domains/directions/passes/accuracy/equivalence/timing criteria and preserve both pre-hoist timing records.

The hoisted version passes8 selected numerical tests in21.02 s. Its fresh-cache first call costs71.350884 s; ten subsequent calls still cost12.566–16.734 ms and all miss10 ms (`proof-performance-cold-02.json`). Preserve this second timing failure. The optional dependency lock update adds only Numba0.68.1 and llvmlite0.50.0; no existing package upgrade is intended.

Freeze one further dot-only refinement before timing it: strict scalar binary64 endpoint products and sequential sums with a **derived rounding allowance**, no BLAS/fast math/reassociation. Let epsilon=2^-52 and eta=2^-1074. For any finite rounded operation, error <=epsilon*abs(computed_result)+eta. For rounded products p_i and rounded dot partial sums s_i, compute A_i=fl(A_(i-1)+abs(p_i)); monotonic nearest rounding implies abs(s_i)<=A_i<=A_n. Thus sum abs(p_i) <=(1+n*epsilon)*A_n+n*eta, and the exact dot's total product/sum error is <=(n+1+n*epsilon)*epsilon*A_n+(2*n+n*epsilon)*eta. Use the larger outward-computed allowance **(2*n+4)*epsilon*A_n+(4*n+4)*eta** for each endpoint dot (1<=n<=1,000,000). Nonfinite inputs/products/sums/absolute accumulators or allowance overflow return unavailable. This includes underflow, cancellation and signed endpoints; do not silently apply a relative-only gamma bound. Constants are exactly representable in this supported n range and final error arithmetic/endpoints are outward-rounded.

Keep the same paired11 cases, all coefficient/pose/domain/accuracy controls and equivalence tolerance. The previous pairwise-outward dot tests remain as reference comparisons; change only the new kernel expectation to contain exact Fraction dots with conservatively enclosing intervals, not bit equality. Add random-sign/cancellation/subnormal/extreme/overflow dot tests and preserve all prior timing/compile records. No successful warm timing is a hard deadline or independent sensor evidence.

The first guarded-dot test fails at compilation because Numba's inline pass does not support a starred tuple argument to the scalar add helper (`proof-performance-dot-tests-01.log`,4.49 s). Spell out the two scalar endpoints; this is a syntax/compiler compatibility fix with no arithmetic/criterion change. Add a per-call native arithmetic readiness check for both signs of nearest tie rounding and preservation of a subnormal input; unsupported mode returns unavailable. Test a37-term underflow case explicitly so a relative-only allowance could not pass by accidental cancellation. These checks enforce stated assumptions without changing the input error envelope.

The corrected exact-dot selection passes in6.34 s. Readiness also tests both signs of an odd-mantissa halfway addition (rounding to the second adjacent float), distinguishing nearest-even from round-toward-zero, in addition to the half-ulp and subnormal checks. A forced failed-readiness test must refuse. This strengthens assumption enforcement; no pose/error/timing threshold changes.

The first full paired native selection passes13 tests in152.29 s. Every11-case accuracy/containment/equivalence check passes;55 reference calls have median514.095 ms and110 compiled calls range4.801–11.822 ms, median8.64465 ms, with20/110 misses. Preserve `proof-performance-test-01/compiled-report.json` and its log; a median under10 ms is not completion of a deadline requirement.

Freeze a final dot representation change before new timings: enclose each input interval as midpoint m (clamped into the original interval) plus radius r>=max(m-lo,hi-m), computed outward. Compute strict scalar dots of `C*m` and nonnegative `abs(C)*r`, without sign-selection branches inside the reduction. Apply the same derived product/sum allowance to the center dot and radius dot separately, then outwardly return `center +/- (center_error+radius_upper)`. Precompute only exact coefficient absolute values within a call; no old pose bounds or stale input enclosure is cached. This may widen endpoints slightly but cannot narrow away any admissible value. Retain all frozen tests,11 inputs,37 monomials,8 passes,866/386 directions and the1e-9 equivalence/2 mm/0.5 mrad/10 ms screens; retain earlier failures and all setup costs. Unsupported overflow/nonfinite data, even during midpoint/radius conversion, must still refuse.

The center/radius implementation passes the259-test selected regression (3 unchanged exhaustive fixtures deselected) in227.80 s, including all13 native tests, but its110 native timings worsen to8.222–18.989 ms, median14.88455 ms,109/110 above10 ms. Preserve `proof-performance-test-02` and `proof-performance-regression-tests-02.log`; do not select the earlier faster median as the final result.

Before final layout outcomes, keep the same representation/allowance and process independent output columns in the inner loop, with each column's sum still in the identical input-index order. SIMD across different outputs is permitted; reassociating any reduction or enabling fast math is not. Give exact point intervals their mathematically exact zero radius instead of padding a known zero difference into an artificial subnormal; non-point intervals keep the same outward conversion. This avoids unnecessary work and may improve throughput, but must be measured. Repeat all13 native tests and the full paired11-case/55+110 timings on the final kernel; retain the259-test regression as evidence for unchanged surrounding code, not a new cold/deadline guarantee. No input/model/target/source-trust requirement changes.

## D14-12 results: optional compiled proof fits the measured warm budget (November 29, 2026)

**Partial #14/#12 computation work; operational evidence stays unavailable.** Final implementation is local `6e5edf35a31bebf06df211cfbaffcee896b6e5ee`; strengthened validation is local `26eaeda4e924e33b647f847f46e88d2fcc1434b0` (both unpushed). In the final paired run, all **110 timed compiled calls return verified successful conditional bounds in 3.724–6.618 ms**, median **3.873 ms**, with **0/110 above the unchanged 10 ms proof-call screen**. The same eleven inputs take **195.580–283.842 ms** through the Python reference, median **217.767 ms**: a **56.22x observed median ratio** in this run. All eleven cases still meet 2 mm /0.5 mrad under the unchanged hypothetical input/domain premises. This is neither independent calibration nor a hard or sensor-to-decision deadline guarantee.

### Explain it to me like I'm 10: before and after

The earlier calculation spent most of its time repeatedly creating tiny Python objects. The optional version runs the same full camera equations in compiled loops. It still leaves room for numerical rounding mistakes, keeps all supplied possible rooms and refuses unsupported arithmetic. We checked every timed answer, not only how quickly the function returned. This makes the calculation much faster, but it cannot prove that the real camera ruler, survey, picture time or list of possible locations is trustworthy.

**How this helps the parent issue (like I'm 10):** [#12](https://github.com/ThePyProgrammer/argus/issues/12) needs useful error evidence before navigation can use it. This removes much of the calculation cost for one conditional reference design. #14 still must justify the actual input bounds and complete pose/association domain; #12 still needs a timely complete source/provider and disagreement with the current estimate; #13 owns old maps/body/future motion and #9 owns useful-navigation integration.

| Ordered event | Before (`9fafcb1`) | After (`26eaeda`, actual synthetic validation) |
| --- | --- | --- |
| 1. Evaluate interval equations | Python object creation, broadcasting and validation dominate | **Strict optional nopython CPU loops evaluate the shared complete cubic arithmetic tape and full analytic Jacobian** |
| 2. Bound arithmetic error | Outward rounding on every elementary object operation | **Outward scalar primitives plus an explicitly derived roundoff/underflow allowance for fixed-coefficient dots; unsupported arithmetic refuses** |
| 3. Cover the supplied domain | All four supplied roots, eight contraction passes, 37 monomials and angular/translation covers | Same coverage and controls; **no hypotheses, directions or polynomial terms removed** |
| 4. Score warm proof cost | Hundreds of milliseconds per successful proof | **3.724–6.618 ms in all 110 final checked calls; each result matches the corresponding reference and accuracy targets** |
| 5. Initialize | Cached coefficient preparation already costs seconds | **Fully cold final compiler/proof call costs 49.897 s; preparation and warm-up are explicitly outside the warm benchmark** |
| 6. Authorize motion/maps | Metric unavailable, seed uncertified, permanent rank-loss protection | Unchanged; **even a fast successful conditional proof is rejected by the production consumer** |

### How the current system works and code changes (TL;DR)

The bridge, nominal FOV/mount configuration, simulator-assisted seed, depth ICP, unavailable provider, map/rank gate, exploration/controller and clearance margins are unchanged. The new solver is standalone, opt-in and unregistered. Ordinary application imports/defaults do not require the optional compiler. No truth, fitness, residual or existing map supplies a proof input.

Small local implementation commits, unpushed; no public implementation URLs are claimed:

- `66b4778`: `pose_polynomial.py::_projection_polynomials()` shares the reference expression with new `interval_tape.py`. The tape contains scalar inputs/constants, addition, exact negation and multiplication. It captures all 37 coefficients, checks all four charts against the reference and caches expression structure only, never prior pose bounds.
- `9a10df3`: optional `proof` extra in `pyproject.toml` and matching `uv.lock`. Only Numba 0.68.1 and llvmlite 0.50.0 are added; no existing lockfile version changes. Installed NumPy remains 2.4.3. `uv lock --check --offline` passes. The initial `uv` PATH lookup failed; the existing `C:/Users/pgupta453/.local/bin/uv.exe` completed the workspace-environment installation; no new standalone installer or system compiler was introduced.
- `6e5edf3`: `_compiled_interval_kernels.py` implements strict binary64 primitives, analytic polynomial/Jacobian/depth calculations, joint support, complete cubic coefficients and all root/cover calculations with `fastmath=False`. Approximate inverses select finite coefficients only; every equation residual is enclosed. No unchecked BLAS supplies a pruning or radius bound. Adjacent-float bit operations match NumPy on signed zero, subnormals, finite extremes, infinities and 1,024 random patterns.
- `6e5edf3`: `compiled_radial.py::solve_compiled_radial_pose()` validates typed input/weights, checks nearest-even/gradual-underflow readiness, processes every supplied root, computes the full proof and constructs explicitly conditional results. Missing compiler, unsupported layout, arithmetic/compilation failure or invalid readiness returns unavailable with no affirmative partial outer set. Fixed cover/tape structure may be cached; frame-dependent proof values are recomputed.
- `26eaeda`: `test_compiled_radial.py` verifies exact Fraction primitives/dots, shared coefficients and Jacobians, all eleven paired cases, 64 simultaneous common calibration/survey/pose/pixel perturbations, repeated rooms, full rotations, weak endpoints, zero-radius/contact/diagonal exclusion, overflow, changed/zero weights, missing compiler/readiness and successful-result consumer refusal. Every one of the final 55 reference and 110 native timed returns is checked outside its timing interval for matching successful status, hull and radii.

The reference Python solver remains available. The optional test module skips when its declared extra is absent; absence is not reported as a successful native test. [Numba's performance documentation](https://numba.readthedocs.io/en/stable/user/performance-tips.html) describes nopython and fast-math behavior. Independent compiler/kernel/platform review remains a missing premise; this work does not certify the compiler from tests.

### Numerical argument and preserved refusals

For finite binary64 nearest-even operations with gradual underflow, use epsilon = 2^-52 and eta = 2^-1074. A rounded operation's error is at most `epsilon*abs(computed)+eta`. For dot products, a rounded absolute-product accumulator A bounds each rounded partial sum by monotonicity. The documented larger allowance `(2*n+4)*epsilon*A + (4*n+4)*eta`, computed outward for 1 <= n <= 1,000,000, covers products, additions and underflow. Nonfinite inputs, accumulators or allowances refuse. This is an analytical arithmetic allowance, not a covariance, fitted maximum or probability statement.

The final dot uses an outward midpoint/radius enclosure of each interval. It applies the allowance separately to the center sum and nonnegative radius sum, then returns outward center +/- total radius/error. Exact point intervals have zero input radius. Independent output columns may use SIMD, but each reduction remains in input order; no fast math, parallel reduction or omitted term is introduced. Complete polynomial, calibration/survey and equation-coefficient residuals remain enclosed. Runtime readiness checks distinguish nearest-even from directed/toward-zero rounding and reject flushed subnormals.

Both room hypotheses survive, full-rotation domains remain too wide, weak Z/optical-axis endpoints are retained, and inconsistent image/behind-camera cases do not become zero error certificates. All numerical faults and missing optional code remain explicit unavailable behavior. Metric fields are null even for successful accuracy/timing records. The conservative outer-set proof still does not establish pose existence, physical domain completeness or input truth.

### Validation and completion evidence

The surrounding selected regression passes **259 tests, 3 unchanged expensive exhaustive fixtures deselected, in 227.80 s** before the final private-kernel layout change. All surrounding implementation remains unchanged afterward. The final native path is revalidated with **13 passing tests in 81.09 s**, then its strengthened every-timed-return validation passes **13 tests in 26.83 s**; these are rechecks of the same 13 unique tests, not 285 independent tests. Numerical dot changes were independently checked against Fraction arithmetic and the reference interval result, including cancellation, signed values, subnormals, a 37-term underflow example, malformed inputs and overflow.

The final paired inputs are the nine D14-11 development cases plus I/J reserved before native outcomes. All eleven scoring poses remain inside the native outer set and joint balls. Conditional bounds span **1.953632–1.954762 mm translation /0.498796–0.499121 mrad attitude**. Maximum native/reference differences are **5.482e-16 m** in translation radius, **1.715e-16 rad** in angular radius and **7.289e-16** across hull coordinates, within the frozen 1e-9 diagnostic equivalence screen. That tolerance is not used to prune or authorize anything. Every timed result in the final validation agrees exactly with its own untimed same-implementation result.

All inputs retain the original 0.10 px radial upper radius, +/-0.0001 px focal/principal envelopes, +/-1 micrometre survey and supplied +/-1 cm translation /Gibbs +/-0.0025 roots in all four charts. The eleven cases share one authored scene and preparation; they are not independent physical calibration trials. I/J are reserved for this software change only. Complete inputs, both implementations' snapshots and all final 165 timing values are recorded; scoring truth only constructs/checks fixture observations, never enters a solver or centers its domains.

| Final paired case | Native median (ms) | Native maximum (ms) | Native >10 ms |
| --- | ---: | ---: | ---: |
| Origin | 3.929 | 4.340 | 0/10 |
| A | 4.741 | 5.560 | 0/10 |
| B | 4.552 | 5.270 | 0/10 |
| C | 3.971 | 5.074 | 0/10 |
| D | 3.770 | 3.915 | 0/10 |
| E | 3.918 | 5.485 | 0/10 |
| F | 3.873 | 4.882 | 0/10 |
| G | 3.744 | 4.343 | 0/10 |
| H | 4.121 | 6.618 | 0/10 |
| Newly reserved I | 3.767 | 3.855 | 0/10 |
| Newly reserved J | 3.836 | 4.269 | 0/10 |
| All native calls | **3.873 overall median** | **6.618 overall maximum** | **0/110** |

The paired Python reference has median 217.767 ms (range 195.580–283.842 ms, 55 calls). All calls include argument/array packing, every root/pass, actual input coefficients, joint support, scalar error bounds and result construction. Fixture/model construction, coefficient preparation, compiler/cache setup and benchmark assertions/JSON writing are outside the measured interval. Assertions are performed afterward; a fast failure cannot count as a successful proof. The earlier layout run (`proof-performance-test-03`) records 3.703–8.387 ms with per-pose accuracy checks; the final `test-04` adds every-call verification and is the primary dataset.

Final fully fresh-cache/lazy-compiler-import call: **49.896705 s**, bounded conditional result. Its ten following diagnostic calls cost 3.764–4.608 ms. In the primary paired process, coefficient preparation costs **7.141215 s** and the first cache-loading complete call costs **88.120 ms**, after scalar unit signatures may already be populated. Neither startup path satisfies 10 ms. Future use must initialize before acquisition and still check actual capture-to-decision age. Warm call times are finite observations, not a hard deadline; acquisition/exposure, RGB extraction, transport, model/audit/provider creation and map/motion work remain excluded.

Runtime: Python 3.12.16, NumPy 2.4.3, Numba 0.68.1, llvmlite 0.50.0, Windows 11, `OMP_NUM_THREADS=1`, inherited BLAS/MKL settings 2. No global worker policy changes. No bound is claimed for other platforms, cold starts, adverse scheduling or a complete sensor-to-decision chain. The earlier RGB extractor already had deadline misses; these proof-only timings cannot resolve its acquisition cost.

### Failed development attempts remain evidence

| Preserved variant | Accuracy/numerical result | Timing/completion limitation |
| --- | --- | --- |
| First scalar native unit run | 7 passed | 130.75 s including compilation; tuple-helper inlining reduced afterward |
| First full native fresh cache | Conditional bounds pass | 76.748 s startup; all 10 warm calls 15.473–18.968 ms |
| Hoisted finite checks | 8 selected checks pass | 71.351 s startup; all 10 warm calls 12.566–16.734 ms |
| Guarded endpoint dots | 13 native tests pass | 20/110 misses; median 8.645 ms; cannot declare success from its median |
| Initial center/radius layout | Full 259-test regression passes | 109/110 misses; median 14.885 ms, worse than previous variant |
| Guarded-dot starred argument | Compilation failure retained | Numba unsupported-call syntax fixed without changing arithmetic; failing log retained |

Intermediate benchmark kernels were uncommitted development variants; their recorded algorithms, criteria, inputs, results and logs are preserved, but they are not presented as the final validated source revision. The final committed source and artifact hashes are in `proof-performance-verification-final.json`. No failed timing is removed or replaced by the best historical sample.

Local-only artifacts under `outputs/exploration-planning/independent-evidence-14/`: `proof-performance-profile-01/` (profile and JSON), both native unit logs, `proof-performance-cold-01/02.json` and logs, native-stage diagnostics, all three dot-test logs, `proof-performance-test-01/02/03/04/` reports and associated test/regression logs, `proof-performance-final-cold.json`/log, `proof-performance-inputs.json`, and both performance-verification JSONs. Final verification includes source/report hashes, every-timed-result checks, protected production-source hashes and a lockfile comparison showing only two added packages. No public artifact URLs are invented.

### Design decision D14-12 and remaining work

**Keep the compiled proof opt-in and retain the operational stop.** The finite warm proof-call screen is now supported for the tested model/cases. The whole source's trust and capture-to-decision deadline remain unestablished. There are zero physical trials, new renders and live exploration attempts; no exploration video is required or missing. Source/seed/rank/map/obstacle/margin behavior is unchanged.

1. [#14](https://github.com/ThePyProgrammer/argus/issues/14) still needs independently justified camera/depth/ray/intrinsic/mount/survey envelopes, complete physical pose/association domains and trusted capture/exposure/clock evidence. The tighter numerical proof does not supply these sources. Nominal model values, finite rendered maxima, hashes, metadata and an uncertified seed cannot certify them.
2. [#12](https://github.com/ThePyProgrammer/argus/issues/12) still owns real provider delivery, runtime validity and actual-estimate/reference disagreement. Freeze and evaluate the complete acquisition-to-decision path once genuine evidence exists; proof-only warm calls leave no justified allowance for omitted stages. Reject stale or unsupported evidence rather than reuse a previous bound.
3. [#13](https://github.com/ThePyProgrammer/argus/issues/13) retains historical maps/body/future motion; [#9](https://github.com/ThePyProgrammer/argus/issues/9) retains useful nonzero navigation under the unchanged deterministic policy; [#11](https://github.com/ThePyProgrammer/argus/issues/11) retains broader evaluation. No positive production certificate, sensor/backend selection, seed certification, rank weakening, obstacle deletion or margin reduction is adopted.

Original #14 criteria remain 2 checked /4 unchecked: inventory and proposal freeze remain complete; genuine artifacts, real fault/domain evidence, physical calibration/end-to-end timing and operational delivery remain incomplete or partial. Keep #9/#12/#13/#14 open and native dependencies unchanged.

### Verified D14-12 publication

Published and read back the exact [#14 compiled proof field notes](https://github.com/ThePyProgrammer/argus/issues/14#issuecomment-7266371077), [#12 timing/evidence handoff](https://github.com/ThePyProgrammer/argus/issues/12#issuecomment-7266371387) and [#9 optional-proof/operational-stop decision](https://github.com/ThePyProgrammer/argus/issues/9#issuecomment-7266371652). All four original issue bodies, formatting and checklists remain unchanged; #14 retains 2 checked /4 unchecked original criteria. Open states and native parent/blocker relationships were verified intact. `proof-performance-publication-result.json` preserves exact saved comments and verification results. No issue was created/closed, no formatting-only helper files were created, and all implementation commits remain local/unpushed.

## D14-13 frozen diagnostic RGB-to-proof integration criteria (November 29, 2026)

Starting revision `bc70baac6dbb780e984ff6c6cd42766e0a723478`, clean visible working tree, verified before editing. Read AGENTS.md, the evidence plan, pose-evidence validation notes and current open #9/#12/#13/#14. This stage connects existing components only through an unregistered diagnostic adapter. It cannot deliver independent evidence or authorize movement.

1. Accept a synchronous acquisition callback returning actual RGB plus raw audit bundle/payload bytes. Time acquisition, RGB snapshot, existing `edge_lines_half_tls` extraction/PnP, numerical input construction, compiled proof, metadata audit and final age/validity checks in one monotonic call. Preserve all observed durations and failures. Require the same declared clock identity as the audit context; source clock/exposure assertions remain untrusted. Replay timings must be labelled replay and cannot stand for acquisition. Startup/compiler and coefficient preparation are separately reported, never silently removed from a cold call.
2. Build pixels exclusively from the extractor's measured corner diagnostics, with deterministic numeric ID/corner order. Require the exact declared marker set for this fixed prototype; duplicate/unknown/missing markers, malformed input or extraction failure cannot be replaced by projected corners, PnP-centered roots or cached bounds. Every supplied association/domain branch is retained. Input K/survey/pixel envelopes and roots remain explicitly hypothetical and are **not** bound to metadata simply because its hashes match.
3. Retain the 0.10 px radial envelope, +/-0.0001 px intrinsic envelope, +/-1 micrometre survey envelope, all four original +/-1 cm /Gibbs +/-0.0025 roots, 2 mm/0.5 mrad conditional accuracy and **10 ms total age including clock error**. Evaluate declared age after proof/audit, including audit/check overhead, and check artifact validity through that decision. Missing, stale, replayed, mismatched or invalid evidence remains unavailable. Every adapter result has null operational metric bounds, including successful mathematical results and fully consistent synthetic metadata.
4. Unit regressions cover measured-corner/order transfer against a separately built model, no PnP/truth-derived roots, all supplied room branches, post-proof/post-audit expiry, 10 ms boundary, invalid/backward clocks, missing/expired/mismatched metadata and source/extractor/compiler failures. Use deterministic clocks for boundary/failure tests; no timing assertion depends on machine speed. Existing consumer and permanent rank-loss tests must still pass.
5. The isolated renderer integration uses the original authored 1920x1440, 512-code panel scene, 16 OpenCV workers restored afterward, and three scoring poses: origin and the already frozen D14-12 I/J. Before observing results, freeze **three timed synchronous simulated acquisitions per pose (nine total)** plus a separately reported startup call. Each call includes `update_scene`, render/readback/copy, declared metadata construction, extraction, model, proof and audit. Model/renderer construction and fixed coefficient preparation happen before acquisition and are reported separately. Keep per-stage samples and all output snapshots; check every timed return after its measured interval. Score actual corner errors offline against <=0.10 px and pose membership/accuracy only where premises hold. A numerical miss or >10 ms sample is a reported failure, never an excuse to change inputs, omit stages or claim useful exploration. These repeated simulated samples are dependent, not physical calibration trials or newly reserved poses.
6. This is a unit-test render experiment, not live exploration; no navigation episode or video is required. Production providers/backends, rank-loss protection, seed, maps, obstacles and margins remain unchanged. Publish verified partial evidence on #14/#12/#9 with original issue bodies/checklists and blockers preserved. If total timing fails, record a concrete source-latency decision and stop optimizing against synthetic timing until independently justified acquisition/error/domain evidence exists.

## D14-13 results: the complete simulated source misses age and attitude targets (November 29, 2026)

**Partial integration is implemented; the proposed RGB source still cannot deliver operational evidence.** Criteria were committed before evaluation at `ec710ec`; implementation and tests are local, unpushed `a66e69f2c1a8a9702211477d4ea77026f4ab686d`. The final nine measured calls take **47.413–54.682 ms**, median **52.747 ms** including caller input/context construction. All nine exceed the unchanged 10 ms target. Their exact-decimal declared exposure-to-decision ages are **46.642–53.848 ms**; every capture is rejected as stale. Conditional attitude enclosures also miss the original 0.5 mrad screen in all three poses, despite measured corner errors below the finite 0.10 px screen. No operational bound is produced.

### Explain it to me like I'm 10: before and after

Previously we timed the mathematical checking step using made-up corner measurements. That check was fast. We now connect it to pictures and include obtaining the picture, finding its marker corners and checking the supplied records. The whole process takes too long for the existing rule that the picture be at most one hundredth of a second old. Small changes in measured corners also make the mathematical tilt region slightly larger than the requested limit. The true test pose is still inside that region; this is a failed useful-size screen, not evidence that the interval calculation lost the pose or that every possible method must fail.

| Ordered event | Before (`bc70baa`) | After (`a66e69f`, actual execution) |
| --- | --- | --- |
| 1. Acquire an image | Separate RGB experiments; proof timings start after synthetic pixel construction | **One synchronous diagnostic call includes scene update, render/readback, RGB copy and synthetic metadata construction** |
| 2. Build numerical inputs | Analytically generated pixel centers | **Actual extractor corners transferred in numeric marker-ID and encoded-corner order**; PnP pose does not center domains |
| 3. Compute the outer set | Compiled proof over supplied hypothetical domains | **Same proof applied to measured corners**, preserving all four roots and every supplied association branch |
| 4. Check time and metadata | Standalone audit; proof-only timings exclude it | **Audit after proof, then exact declared-age and artifact-deadline checks through audit and snapshot construction** |
| 5. Assess useful bounds | Eleven ideal-pixel conditional cases fit 2 mm/0.5 mrad | **Three rendered-pixel cases retain the scoring poses but have 0.513–0.552 mrad conditional attitude radii**; all nine calls are stale |
| 6. Supply evidence to navigation | Unavailable; uncertified seed and permanent rank-loss latch | Same unavailable production provider; no backend registration, source trust, certified seed or motion admission |

### How the diagnostic path works and code changes (TL;DR)

`src/slam/rgb_proof_diagnostic.py` adds explicit `DiagnosticAssociation`, `DiagnosticPremises` and `DiagnosticCapture` types; `measured_model()` transfers the measured corners to `RadialPoseProblem`; `run_rgb_proof_diagnostic()` times acquisition through the result-snapshot/decision boundary. `RGBProofDiagnostic` fixes all operational metric fields to unavailable/null and labels numerical-input/artifact binding and exposure-clock trust false. The nominal survey midpoint is supplied only to the existing diagnostic PnP estimator. Its fitted pose never restricts the independently supplied roots or association union.

Abridged symbolic pseudocode, not a literal code diff:

```text
acquire RGB + raw declared capture/artifact bytes
snapshot -> existing edge_lines_half_tls extractor/PnP -> measured corners
measured corners + explicit hypothetical survey/K/radial/domain union -> compiled proof
audit actual RGB and raw metadata at current time
parse declared deadlines -> snapshot diagnostic results -> sample decision time
check exact age/validity through that boundary -> always unavailable operational bounds
```

The last timestamp includes audit hashing/parsing, deadline parsing and candidate/proof/audit snapshot construction. Comparing that timestamp with deadlines and constructing the final small dataclass occurs immediately afterward; the separate outer-call measurement includes those operations and caller premise/context construction. Both measurements are retained. Capture time assertions use the declared audit-context clock, not an authenticated physical clock. A replay is explicitly labelled replay and cannot establish acquisition latency or exposure identity. Synchronous simulation-render times are local wall-clock measurements, not robot/sensor deadlines.

`tests/slam/test_rgb_proof_diagnostic.py` adds 25 tests covering measured ordering and all supplied room branches, rejection of incomplete/unknown/aliased/malformed corners, PnP independence of roots, the exact 10 ms boundary, expiry during audit, artifact expiry before return, missing/expired/mismatched/replayed metadata, failed acquisition/extraction/compiler, invalid/backward clocks, replay labelling, mismatched numerical world identity, direct consumer refusal and the real isolated-render integration. The renderer test checks every timed return and compares each distinct measured-pixel problem against the original Python proof outside timing. Complete raw synthetic bundles/supporting bytes and all numerical premises are preserved in its final report; hashes remain integrity checks only.

Neither production nor interval-proof implementation changes in this stage. Source hashes and Git comparison against `bc70baa` verify unchanged provider, pipeline, ICP backend, permanent rank-loss support, exploration loop, clearance code and compiled proof/kernel. Existing obstacles, margins and the simulator-assisted **uncertified** seed remain intact.

### Frozen outcomes and validation evidence

The final regression is **205 passed in 14.61 s**: the 25 new diagnostic tests plus existing reference-audit, unavailable-provider, permanent-rank-loss and exploration consumer/integration checks. The first diagnostic development pass was 23 tests in 61.90 s; final tests add replay/context checks and more complete evidence recording. These are repeated software checks, not independent sensing trials, and their counts are not added together.

Final evaluation uses the original authored 1920x1440/512-code four-panel scene, 16 OpenCV workers, the same 0.10 px radial /+/-0.0001 px intrinsic /+/-1 micrometre survey premises, and the original +/-1 cm /Gibbs +/-0.0025 roots in all four charts. Truth sets the unit-test render pose and is read only by scoring afterward; it never enters the adapter, supplies projected corners or recenters domains. Three repetitions per pose are repeated deterministic images. I/J were already evaluated in D14-12 and are **not newly reserved or physically independent cases**.

| Final pose (3 repeated calls each) | Outer call range (ms) | Max measured corner error (px) | Conditional translation radius (mm) | Conditional attitude radius (mrad) | Accuracy /age screen |
| --- | ---: | ---: | ---: | ---: | --- |
| Origin | 52.895–54.682 | 0.055395 | 1.954423 | 0.512580 | Attitude fails; 3/3 stale |
| Prior I | 48.406–52.747 | 0.059442 | 1.953603 | 0.546337 | Attitude fails; 3/3 stale |
| Prior J | 47.413–53.287 | 0.058149 | 1.954672 | 0.552309 | Attitude fails; 3/3 stale |

All nine proofs completely process the four supplied roots. Every scoring pose lies in the returned coarse outer boxes and joint translation/attitude balls. The Python reference agrees on all three `too_wide` statuses; maximum hull difference is **5.287e-16**, below the existing 1e-9 diagnostic equivalence screen. That tolerance never prunes or authorizes anything. The observed 0.055–0.059 px maxima do not replace the original 0.10 px premise or certify the sensor. The larger enclosures do not prove impossibility under the radial contract: this implementation's sufficient bound misses the target on these measured images. Preparing different weights, reducing the pixel radius or narrowing domains after seeing these failures would be a new design/evaluation decision, not completion here.

| Final timed stage | Minimum (ms) | Median (ms) | Maximum (ms) |
| --- | ---: | ---: | ---: |
| Synchronous simulated acquisition + synthetic metadata | 25.728 | 27.535 | 29.110 |
| RGB snapshot | 1.339 | 1.984 | 2.847 |
| Existing corner extraction and diagnostic PnP | 7.089 | 8.566 | 10.647 |
| Numerical model construction | 0.161 | 0.171 | 0.307 |
| Complete compiled proof | 3.996 | 4.337 | 5.089 |
| Audit through stale-capture rejection | 6.216 | 7.827 | 8.847 |
| Final declared deadline parsing | 0.107 | 0.115 | 0.159 |
| Candidate/proof/audit result snapshots | 0.027 | 0.030 | 0.060 |

These per-stage ranges cannot be summed to invent a joint maximum. The audit actually rejects stale captures after image hashing/time checks, before a complete six-artifact integrity audit; final deadline parsing reads declared deadlines for diagnostics only. No failed audit becomes a claim of completed artifact verification or fresh evidence. A fresh successful full audit could cost more. All nine operational outputs are unavailable; physical bound exceedances remain **not available**, not zero.

Separate final-run setup: coefficient preparation **7.579857 s**, first proof/cache-loading call **303.741 ms**, scene construction **17.410 ms**, renderer construction **195.289 ms**, and first whole diagnostic path **254.616 ms**. The earlier run recorded a **49.563861 s** first proof call and **331.115 ms** first whole path; it was not run against a deliberately cleared cache, so no new fresh-cache claim is made. Setup never counts toward a successful 10 ms call. Runtime versions: Python 3.12.16, NumPy 2.4.3, OpenCV 5.0.0, MuJoCo 3.6.0, Numba 0.68.1, Windows 11; OMP workers 1, inherited BLAS/MKL workers 2, scoped/restored OpenCV workers 16. No global application worker policy changes.

Preserved initial `rgb-proof-test-01` development outcomes: 55.589–65.224 ms, 9/9 >10 ms, the same three attitude failures and enclosed scoring poses. The final `rgb-proof-test-02` adds raw capture/payload retention, explicit start/decision timestamps, post-audit age reporting even for already stale inputs, reference comparisons and stronger result-preservation checks. It is the validated dataset; earlier failures remain in place rather than being replaced by faster final times. There is no timing/accuracy tuning between these runs.

Local-only artifacts under `outputs/exploration-planning/independent-evidence-14/`: both `rgb-proof-test-01/02/` JSON reports and images, `rgb-proof-tests-01.log`, `rgb-proof-regressions-02.log`, `rgb-proof-issues-before.json` and `rgb-proof-verification.json` (source/protected-file/report/log/image hashes and all-return checks). All implementation commits remain local/unpushed. There are **zero physical trials and live exploration attempts**. Isolated unit renders follow the unit-test exemption; no exploration video is required or missing. No coverage or moving-robot safety claim is made.

### Design decision D14-13 and remaining operational work

**Keep the RGB adapter diagnostic-only and preserve the 10 ms/2 mm/0.5 mrad contract and operational stop. Do not continue tuning against these synthetic cases before independently justified acquisition/error/domain inputs exist.** D14-12 established a fast conditional numerical check, not a complete timely or useful evidence source. D14-13 demonstrates the missing integration limits; its failed screens must accompany any subsequent #12 handoff.

1. #14 needs a concrete independently supported source bundle: camera/depth/ray and distortion envelopes, surveyed metric coordinates and unique physical frame/marker identities, mounting metrology, complete physical pose/association domains, and exposure/clock/configuration attestation. The 0.10 px, 0.0001 px intrinsic and 1 micrometre survey premises remain hypothetical. A model-authored survey, metadata class or matching hash cannot supply these justifications. The existing uncertified seed cannot establish the local root union's physical completeness.
2. Any source proposed under the retained contract must establish **whole acquisition/exposure-to-decision age <=10 ms including clock uncertainty** and support useful conditional bounds on actual measured inputs, not just ideal projected centers. This simulated synchronous RGB design has not met either age or attitude screen. An acquisition architecture, independently bounded motion propagation for older observations, or changed risk/latency policy requires a separately supported #14/#9 design decision and frozen validation. No new sensor purchase, altered risk contract or unsupported propagation is adopted here.
3. #12 still owns genuine provider delivery, estimate/reference disagreement, lifecycle and failure behavior; #13 still owns historical maps/body/future-motion accounting. #9 retains useful nonzero navigation; #11 retains broader evaluation. No live all-stop matrix is useful for these unregistered changes. Keep #9/#12/#13/#14 open, native dependencies intact and #14's original 2 checked /4 unchecked criteria unchanged. Integration/tests are partial evidence for criteria 4/5; genuine source artifacts and operational delivery remain incomplete.

### Verified D14-13 publication

Published and read back the exact [#14 integrated-source field notes](https://github.com/ThePyProgrammer/argus/issues/14#issuecomment-7266657057), [#12 source-blocker handoff](https://github.com/ThePyProgrammer/argus/issues/12#issuecomment-7266657453) and [#9 retained-contract decision](https://github.com/ThePyProgrammer/argus/issues/9#issuecomment-7266657847). All original #9/#12/#13/#14 bodies/checklists and open states were verified unchanged; #14 retains its original 2 checked /4 unchecked criteria. Native #14-child-of/blocks-#12, #12-blocks-#13 and #9 parent relationships remain intact. `rgb-proof-publication-result.json` preserves the exact saved comments and verification results. No formatting helper files, new issues, closures or public artifact URLs were created; implementation commits remain local/unpushed.

## D14-14: simulator-only evidence acquisition specification (November 29, 2026)

Starting revision `1086c276ba8bc0043266b9dbcd868af5263ecfd1` verified clean before editing. The user confirms the README's simulation-only scope. The [source intake specification](exploration-independent-evidence-plan.md#d14-14-simulator-only-source-specification-and-intake-gate) now names concrete deliverables for every existing audit role: reviewed software/model sensor and mounting error derivations, landmark/frame identity and complete pose domains, bounded image formation/extractor behavior, and capture/epoch/byte binding. A second physical sensor or hardware purchase is not required by the project scope; independently reviewed coverage of the actual simulated measurement errors and ambiguities is still required. No justified bundle has been supplied or acquired.

Code reinspection establishes the synchronous sequence: `MultiRobotBridge.step()` advances physics then captures; `Coordinator.advance()` computes from stored frames and only afterward requests the next bridge step. Current frame times are simulation times. D14-13's diagnostic experiment instead measures host wall time. These are distinct claims. The specification prepares a #9 clock decision but **does not adopt a new interpretation**, relabel wall-clock failures, change the 10 ms contract or weaken the missing-source/domain/attitude gates. Equal simulation timestamps alone do not attest capture freshness or exclude another state writer. The existing seed remains uncertified and truth remains scoring-only.

The remaining implementation order is source/domain derivation -> reviewed capture invariant -> complete association/image-error proof -> typed supporting-payload/trust-to-model binding -> #12 provider/#13 map-motion integration. Existing opaque-payload audit code cannot complete any trust step by itself. Frozen role mapping, failure cases and completion criteria are in the plan; the scoped source hashes and candidate filenames are in local-only `source-intake-inventory.json`. Documentation-only validation checks the six roles against the actual schema, source links and unchanged production paths. No new tests, numerical/render/live trials, videos, certified bounds or operational successes are claimed; #14 still blocks #12 and all original parent/blocker criteria remain open.

### Verified D14-14 publication

Source specification committed as local, unpushed `56be524`. Published and read back the exact [#14 simulator-source specification](https://github.com/ThePyProgrammer/argus/issues/14#issuecomment-7266793965), [#12 simulation-source handoff](https://github.com/ThePyProgrammer/argus/issues/12#issuecomment-7266794253) and [#9 clock/domain proposal](https://github.com/ThePyProgrammer/argus/issues/9#issuecomment-7266794610). All original #9/#12/#13/#14 bodies/checklists, open states and native relationships remain unchanged; #14 retains 2 checked /4 unchecked original criteria. `source-intake-publication-result.json` preserves exact notes and verification. The user was asked to choose simulated-age versus combined simulated/wall-time requirements; no answer or policy change is inferred from simulation-only scope or elapsed time. No new issue or formatting helper files were created.

## D14-15 approved clock policy and frozen implementation criteria (November 29, 2026)

Starting revision `eca5590859c18c3d94879445b52648785a40a4e1` verified clean before editing. After the explicit recommendation **simulation age <=10 ms with wall-clock cost reported separately**, the user answered **sure**. This authorizes that clock-policy choice for the simulator-only project. It does not authorize a positive evidence source, simulation stepping changes, a hardware-real-time claim, widened accuracy limits or treating source metadata as independently verified.

1. Adopt `simulation_age_wall_cost_v1`: exposure, receipt, artifact validity and decision age are evaluated in one explicitly identified simulation clock, including its declared clock error, with the original inclusive 0.010 s maximum. Measure all acquisition/extraction/proof/audit/model/snapshot work in a separate monotonic wall clock. Wall durations above 10 ms are reported performance observations, not simulation-age violations. Preserve every historical D14-13 failure with its original clock interpretation; no past artifact is rewritten or retrospectively declared fresh.
2. Require an explicit simulation-clock reader whose identity matches the audit context. Never substitute wall time, `SensorFrame.sim_time`, a constant zero or a previous timestamp when this reader is absent, invalid, backward or mismatched. Sample before acquisition, at audit and after audit/snapshot work. Check post-audit simulation age and artifact expiry with the existing exact-decimal parser; reject stale or unsupported clock values. Separate simulation and wall timestamps/threshold diagnostics in a versioned v2 result. Missing/invalid wall clocks must also remain visible failures, not successful zero-cost results.
3. Limit this change to the unregistered RGB diagnostic adapter and its tests. A caller-provided clock is a **declaration**, not enforced capture-epoch/byte identity or exclusion of other writers. Keep `exposure_clock_trusted=False`, explicit unverified capture epoch, all operational bounds null and existing permanent rank loss/source/domain/accuracy gates. Physical/replayed acquisitions cannot qualify as a synchronous simulation source. No production bridge/coordinator/seed/controller/map/obstacle/margin/interval-proof changes.
4. Before observing new results, freeze deterministic regressions: >=50 ms wall work with zero simulated age is only declared-fresh/unavailable; <10 ms wall work with >10 ms simulated age expires; exactly 10 ms including clock error remains inside, next representable value above expires; audit work can advance simulation time past age/artifact expiry. Missing/mismatched/backward/nonfinite/boolean clocks, reset/replay, unsupported acquisition and source/extractor/compiler failures remain unavailable. Existing metadata/provider/rank-loss/map-consumer regressions must pass. Test machine-speed-independent clock behavior using injected readers.
5. Reuse the nine isolated-render calls (origin/prior I/prior J, three repetitions each), original inputs/roots/weights, full per-stage wall measurement and Python/native reference comparison solely to verify actual dual-clock plumbing. Capture/receipt time comes from unit-render `data.time`; decision time reads that same clock, with no physics step inside the synchronous diagnostic call. Labels remain declared/untrusted and captures remain synthetic. Record a fresh report directory, not modifications to D14-13 reports. These are reused, dependent cases, not newly reserved calibration trials. Do not tune accuracy or performance; retain expected measured-corner attitude-screen failures and null operational outputs.
6. Publish the approved policy, actual tests/results and remaining capture/source/attitude blockers under #9/#14/#12; verify saved notes, original bodies/checklists, open states and native relationships. No live exploration attempt is useful for this unregistered change; no exploration video is required/missing. After this clock implementation, reviewed source/domain derivations and enforced capture-epoch/byte binding remain prerequisites for a real #12 provider.

## D14-15 results: simulation age and wall cost are separate (November 29, 2026)

The user-approved `simulation_age_wall_cost_v1` is implemented in local unpushed `4330051` following the criteria commit `2f237de`. Simulation exposure/receipt/validity/decision times share an explicit reader matching the audit context; wall time measures all work separately. The v2 diagnostic requires that reader and never falls back to a wall clock or assumed timestamp. Exact-decimal <=10 ms checks include clock uncertainty and post-audit simulation advancement. All source trust, capture-epoch identity and operational metric bounds remain unavailable; this is implementation of clock semantics only.

### Explain it to me like I'm 10: before and after

The simulated world waits while this synchronous experiment computes. We now check how old the picture is in that world's clock and separately report how long the computer spent. The clock policy is explicitly approved for simulation. A caller can still misdescribe a picture or its source, so we keep those declarations untrusted and movement disabled until the source and its errors are justified.

| Ordered event | Before (`eca5590`) | After (`4330051`, actual execution) |
| --- | --- | --- |
| 1. Sample age clock | Diagnostic used wall time for both costs and age | **Explicit matching simulation-clock reader**, sampled before acquisition, at audit and after snapshots |
| 2. Measure computer cost | Wall start/finish and stage timers | **Same full wall accounting, separately named** with no wall deadline |
| 3. Apply 10 ms | Wall computation could expire the diagnostic picture | **Simulation age plus clock uncertainty**, including time advancement during audit |
| 4. Handle missing/wrong clock | No separate simulation reader | **Unavailable without fallback**; invalid/backward clocks and unsupported acquisitions remain failures |
| 5. Run measured RGB case | D14-13 wall-age failures and too-wide attitude regions | **Nine declared zero-simulation-age records**, wall costs reported, same too-wide attitude regions |
| 6. Authorize operational evidence | Null bounds, unverified source/seed/domain | Same null bounds and permanent rank-loss protection; **capture epoch explicitly unverified** |

### Code changes (TL;DR) and validation evidence

`src/slam/rgb_proof_diagnostic.py` adds `SimulationClock` and `simulation_clock=` input, separates simulation and wall sampling, and versions snapshots as `rgb_proof_diagnostic_v2`. It uses `simulation_started_at_s`, `simulation_decision_at_s`, `declared_simulation_age_upper_s` and `declared_simulation_freshness`, while retaining `elapsed_wall_s` and wall stage timers under explicit wall timestamp names. `wall_elapsed_over_10ms` is informational, `wall_deadline_s=None`; the old ambiguous `total_over_10ms` field is removed. The generic reference auditor/parser and interval code are unchanged.

`tests/slam/test_rgb_proof_diagnostic.py` supplies independent fake clocks and actual unit-render `data.time`, testing clock-domain identity, slow-wall/fresh-simulation and fast-wall/stale-simulation cases, exact boundaries with clock error, late simulation advancement/expiry, missing/invalid clocks, unsupported replay/physical sources and retained null-bound consumer refusal. The full selection passes **224 tests in 32.20 s**: 44 diagnostic plus 180 existing audit/provider/rank-loss/exploration-consumer tests. The earlier 43 deterministic checks in 3.63 s are a recheck subset, not additional independent tests.

| Reused pose (3 calls each) | New outer wall range (ms), informational | Declared simulation age (ms) | Conditional translation (mm) | Conditional attitude (mrad) |
| --- | ---: | ---: | ---: | ---: |
| Origin | 98.024–103.918 | 0 | 1.954423 | 0.512580 |
| Prior I | 90.477–97.531 | 0 | 1.953603 | 0.546337 |
| Prior J | 87.098–94.952 | 0 | 1.954672 | 0.552309 |

Every timed return is verified. All nine have zero declared simulation age and complete internally consistent six-role metadata audits, **not** positive source attestation. Each isolated unit call has a separate synthetic auditor; the shared zero tick is not treated as a persisted single-use capture identity. No physics advances inside the call. All scoring poses remain within the supplied outer boxes/joint balls. Python/native statuses agree on the three `too_wide` cases, maximum hull difference 5.287e-16 within the existing 1e-9 diagnostic tolerance. Attitude and translation bounds are exactly unchanged from the prior measured-pixel inputs. I/J and repetitions are development/reused dependent cases, not new reserved evidence.

Outer wall total is **87.098–103.918 ms**, median **96.378 ms**. Stage ranges: simulated acquisition/metadata **41.943–51.752 ms**, snapshot **3.165–5.881 ms**, extraction/PnP **15.688–21.764 ms**, model **0.362–0.950 ms**, proof **6.737–12.464 ms**, full metadata audit **11.708–18.623 ms**, deadline parsing **0.201–0.352 ms**, result snapshots **0.058–0.110 ms**. These are observed finite costs, not speed guarantees; the policy does not hide the slower wall results or tune them away. Unlike D14-13's stale-time early rejection, these audits inspect all six synthetic roles. A stage-range sum is not a measured joint maximum.

Separately reported setup: coefficient preparation **16.873277 s**, initial proof/cache load **739.718 ms**, scene construction **36.056 ms**, renderer construction **504.096 ms**, first complete path **652.846 ms**. No deliberately cleared-cache claim. Versions are Python 3.12.16, NumPy 2.4.3, OpenCV 5.0.0, MuJoCo 3.6.0, Numba 0.68.1, Windows 11; OMP workers 1, inherited BLAS/MKL workers 2, scoped/restored OpenCV workers 16. No worker-policy, optimizer, accuracy target, model or numerical proof change.

Local-only evidence: `outputs/exploration-planning/independent-evidence-14/simulation-clock-test-01/` (JSON plus nine images), `simulation-clock-regressions-01.log`, `simulation-clock-issues-before.json` and `simulation-clock-verification.json`. Full numerical inputs, synthetic bundles/supporting bytes, both-clock timestamps, stage/setup costs and reference comparisons are retained. Prior D14-13 reports are preserved with their original v1 interpretation; their failures are not retrospectively changed into passes. There are zero physical trials or live exploration attempts; the isolated unit-render exemption applies, so no exploration video is required/missing.

### Decision and remaining limits

The clock interpretation is now approved and implemented for the diagnostic path. **No positive evidence provider or operational freshness witness is delivered.** Reviewed camera/depth/ray/mount/image/source/domain derivations and enforced single-use capture/epoch/byte identity remain required. The measured 0.513–0.552 mrad attitude regions still miss 0.5 mrad; changing clocks does not resolve that proof/source-design limitation. Four small chart roots still lack independent complete-domain justification, and the simulator-assisted seed remains uncertified. No source-label/hash promotion, truth localization, obstacle removal, reduced margin or cleared rank-loss latch is adopted.

The [plan's current D14-15 contract](exploration-independent-evidence-plan.md#d14-15-approved-simulation-age-and-separate-wall-cost) supersedes the earlier pending clock proposal only. #14 still blocks #12; #12 provider delivery, #13 historical maps/body/future motion, #9 useful nonzero navigation and #11 wider evaluation remain open. Original #14 completion criteria stay 2 checked /4 unchecked; clock-policy/regression progress is partial evidence and does not complete the source bundle or parent acceptance criteria.

### Verified D14-15 publication

Published and read back the exact [#9 approved clock decision](https://github.com/ThePyProgrammer/argus/issues/9#issuecomment-7268269911), [#14 dual-clock implementation/results](https://github.com/ThePyProgrammer/argus/issues/14#issuecomment-7268270245) and [#12 approved-policy handoff](https://github.com/ThePyProgrammer/argus/issues/12#issuecomment-7268270555). The saved notes explicitly record user approval and distinguish the adopted simulation-age criterion from preserved historical wall failures. Original #9/#12/#13/#14 bodies/checklists, open states and native relationships remain unchanged; #14 retains 2 checked /4 unchecked original criteria. Local-only `simulation-clock-publication-result.json` preserves exact notes/readback verification. No issue was created/closed and no formatting helper files were created. All implementation commits remain local/unpushed.

## D14-16 frozen simulator sensor-source derivation criteria (November 29, 2026)

Starting `37d9bc407d26e3a3e73dc60375ec4b85a20bae46` verified before editing; required instructions, plan/validation notes and current open #9/#12/#13/#14 read. Installed MuJoCo 3.6.0 classic renderer Python bytes match the pinned upstream tag. Six upstream source blobs are independently checked against Git tree `3cada28be775682d226d5cfcb5a12e0def56e6a5`; renderer/DLL/binding hashes are retained in local `sensor-source-provenance-01/manifest.json`. Hash identity is not a binary/source equivalence proof. This freeze precedes new mathematical evaluation; source inspection itself supplies no sensor certificate.

1. Separate the ideal frustum, GPU/modelview/raster/depth-buffer/resolve/readback path, CPU inverse conversion and Open3D unprojection. The actual Python conversion is `float32(D / (float64(raw32)+C))`, with C/D formed by the source's ordered float32 arithmetic. C++ may use depth32F or depth24 depending on support; multisample resolve, camera/geometry float casts and driver projection errors must not be silently assigned zero. No new GPU/driver accuracy premise is certified here.
2. Implement a diagnostic-only analytical depth budget using exact rational arithmetic for the inspected coefficient bits and the real ideal reversed-Z mapping. With ideal axial z in [a,b], C0=n/(f-n), D0=fn/(f-n), raw r=D0/z-C0+e and an explicitly hypothetical absolute |e|<=delta, derive a uniform coefficient/raw error allowance plus conservative binary64-add/divide and binary32-output rounding allowances (including subnormals and overflow refusal). Missing delta => unavailable with no total numerical bound; a supplied delta remains a premise, never fitted to outcomes. Reject nonfinite/boolean/negative/malformed clips/domain/errors or a denominator envelope reaching zero. Operational metric fields remain null in every result.
3. Check rays against **actual supplied float32 frustum parameters**, not only the nominal FOV formula: reproduce the source's viewport halfwidth/left/right arithmetic, then bound the discrepancy of ideal axial rays from nominal K using exact rational expressions. A convex norm reaches its rectangular image-domain maximum at a corner; verify an outward scalar radius by exact squared comparison. Exclude orthographic/stereo/nonpositive/malformed inputs. This bounds ideal-frustum/K disagreement only, not GPU projection, sample locations, camera-frame/world quantization or extractor/corner error.
4. Freeze development numerical cases: near/far pairs (0.01,10), (0.1,20), (0.005,50) metres; axial domain [0.2,3.5] metres; explicit raw-error requirements delta=0, 2^-24, 2^-20. Keep the existing <=0.001 m axial necessary screen; report all passes/failures, not a sensor claim. For rays, use actual compiled frustums for 64x48, 65x49, 320x240 and 1920x1440 at 70 degrees; add a 63-degree camera interpreted with nominal 70 degrees, plus asymmetric/orthographic/stereo negatives. Keep <=0.0002 ray target. No parameters or domains are fitted or relaxed after evaluation.
5. Meaningful tests independently compare exact Fraction projections/ratios and observed source-equivalent conversions, retain jointly adverse coefficient/raw/rounding errors at domain limits and interior grid values, exercise singular/overflow/subnormal/invalid inputs, and show missing upstream evidence cannot issue a metric certificate. Check ray intervals against independently computed frustum rays and unchanged Open3D float-depth conventions. Pin the installed source/dependencies in reports; reject an unsupported installed source version as a provenance result rather than pretending it is the reviewed code.
6. Use only mathematical/unit tests and static model/scene camera construction; no new live exploration or expensive RGB campaign is required. Do not change sensor producers, calibration values, range filters, provider, seed, rank-loss, obstacles, margins, clock policy or interval pose solver. Publish verified partial derivation/evidence under #14/#12/#9, distinguishing positive subcomponent bounds from missing total GPU/sensor/domain/capture evidence. Keep all original operational checklists and blockers open.

### D14-16 actual-config supplement, frozen before its numerical evaluation

Static compilation of the existing three benchmark scenes at development seed 101 (no physics/renderer/episode) finds extent 8, near `0.00800000037997961 m`, far `80 m`, 70-degree cameras and 320x240 SLAM intrinsics. This is provenance, not a passing calibration trial. The original numerical grid above remains unchanged. Add **six separately labelled development calculations**, using these actual clips with the same delta={0,2^-24,2^-20} at [.2,3.5] and [.2,10] m, and independently check their exact interior/endpoint conversions before interpreting the new results. Retain <=1 mm as a necessary screen. The longer calculation describes the current 10 m upper cutoff only; it does not authorize expanding D14-1's restricted domain, change production filters, cover depths below .2 m, prove sample/ray-domain coverage or supply a GPU error premise. Record nominal viewport ray norms as configuration diagnostics rather than assuming the full viewport satisfies the original ray-norm<=1.4 restriction. No threshold is fitted to these inspected clips or earlier numerical outcomes.

## D14-16 results: conditional CPU depth and ideal frustum bounds (November 29, 2026)

**A checkable subcomponent derivation is implemented; total sensor evidence remains unavailable.** Frozen criteria are `2f5384b` and actual-config supplement `6cad4f1`; implementation/test revision is local, unpushed `440a3cc`. Exact rational arithmetic bounds coefficient mismatch, CPU inverse-depth arithmetic and final float32 rounding conditional on an explicit bound for the upstream normalized depth-buffer error. A separate calculation bounds nominal-K versus ideal-frustum rays. Missing upstream error evidence returns unavailable with no total numerical depth bound; no caller assumption becomes a certificate.

### Explain it to me like I'm 10: before and after

The simulated camera first draws a depth-buffer number, then converts it to metres. We have now bounded what that last conversion can do under a stated limit on the earlier number's error. We also checked the ideal camera rays against the configured focal length. We have not proved how accurate the graphics card's drawing is or which surface a pixel represents. A small conversion error cannot repair an incorrectly drawn or associated measurement.

| Ordered event | Before (`37d9bc4`) | After (`440a3cc`, actual execution) |
| --- | --- | --- |
| 1. Identify implementation | Nominal parameters and inspected Python conversion | **Installed Python source matches six Git-verified upstream source blobs; source/binary hashes pinned** |
| 2. Account for depth arithmetic | Finite rendered plane checks | **Uniform exact-rational conversion budget** with an explicit upstream-error premise and IEEE rounding allowances |
| 3. Interpret missing upstream bound | Missing sensor evidence | **Explicit unavailable/no numerical total** rather than an assumed zero raw error |
| 4. Account for rays | Nominal FOV formula | **Actual supplied float32 frustum fields**, viewport arithmetic and convex corner bound for ideal rays |
| 5. Check domain | Restricted analytical targets versus broad runtime filters | **Actual clips and range/ray-domain gaps recorded**, with failed screens retained |
| 6. Admit evidence | Unavailable; uncertified seed and permanent rank loss | Same null operational bounds, production behavior, obstacles, margins and clock policy |

### Source trace and scope

The installed MuJoCo 3.6.0 `rendering/classic/renderer.py` is byte-identical to the pinned source; its SHA256 is `c2b792bec4e0072cced1f402fdda10f46f49a4c0dbf524f0f162ca47692321bc`. Six source files were verified against Git tree `3cada28be775682d226d5cfcb5a12e0def56e6a5`. The local manifest also hashes `mujoco.dll` and `_render` binding; those hashes do not prove the binaries were built from these sources. Unsupported installed Python source/version fails the provenance test explicitly.

The Python renderer requests reversed-Z readback, computes C/D using ordered float32 expressions, converts raw32 to float64, evaluates `D/(raw64+C)` and casts back to float32. [Pinned Python renderer](https://github.com/google-deepmind/mujoco/blob/3.6.0/python/mujoco/rendering/classic/renderer.py).

The C++ path selects depth32F or depth24 depending on GL support and resolves multisampled depth before readback. Actual GPU matrix, interpolation, visibility/surface, sample position, resolve and driver errors are not bounded by merely observing a float32 output array. This report does not inspect a current GL capability/buffer-format snapshot or prove either active path's full error. [Framebuffer creation](https://github.com/google-deepmind/mujoco/blob/3.6.0/src/render/classic/render_context.c), [readback/resolve](https://github.com/google-deepmind/mujoco/blob/3.6.0/src/render/classic/render_gl2.c).

`mjv_cameraFrustum()`/`mjv_updateCamera()` construct float32 frustum/camera fields; camera position/direction and geometry conversions also require a world-magnitude/modelview error domain. The mono renderer averages camera fields and forms a float32 viewport halfwidth before `glFrustum()`. Our ray function uses supplied frustum bits only; it takes no world/camera pose and makes no GPU or intended-camera-frame guarantee. [Camera/frustum construction](https://github.com/google-deepmind/mujoco/blob/3.6.0/src/engine/engine_vis_visualize.c), [projection setup](https://github.com/google-deepmind/mujoco/blob/3.6.0/src/render/classic/render_gl3.c).

Argus `clean_metric_depth()` invalidates missing/far/out-of-range samples without a second inverse conversion. SLAM admits positive depth through 10 m; its float32 depth reaches Open3D's float-depth branch, where metres are preserved and integer pixel coordinates are unprojected. The active cloud convention then flips Y/Z. A regression independently checks these units and axes. [Open3D v0.19.0 implementation](https://github.com/isl-org/Open3D/blob/v0.19.0/cpp/open3d/geometry/PointCloudFactory.cpp). This unprojection consistency check is not a point/surface-association certificate.

### Code changes (TL;DR) and analytical argument

`src/slam/simulator_sensor_bounds.py` adds unregistered `depth_conversion_budget()`, `ideal_frustum_ray_budget()` and a typed `SensorSourceBudget`. All operational metric fields are fixed unavailable/null. The depth calculation uses exact `Fraction` arithmetic and upward conversion of final bounds; malformed/nonfinite/boolean inputs, unsupported coefficient arithmetic, a denominator reaching zero and potential output overflow fail unavailable/invalid. Subnormals are included under the stated nearest-rounding/gradual-underflow premise, not silently discarded.

Let n/f be the effective float32 clips, C0=n/(f-n), D0=fn/(f-n), and C/D the actual inspected float32 coefficient bits. For ideal depth z in [a,b], assume `raw32=D0/z-C0+e`, `|e|<=delta`. Delta must cover the **entire** upstream error, including correlations with the conversion coefficients; it is not inferred from the data type, finite maxima or independence assumptions. Define:

```text
s_min = D0/b - |C-C0| - delta > 0
E_model = (|D-D0| + b*(|C-C0| + delta)) / s_min
B = D/s_min
k = u64 + eta64/s_min < 1
E64 = B*(k + u64)/(1-k) + eta64
E32 = u32*(B + E64) + eta32
|reported_depth - z| <= E_model + E64 + E32
```

Here u64=2^-53, u32=2^-24, eta64=2^-1074 and eta32=2^-149; the full minimum subnormal allowance is conservative. The first inequality follows directly by subtracting `z` from `D/(raw32+C)`. The remaining terms cover the float64 denominator sum/division and float32 cast without overflow. Exact endpoint/Fraction tests verify jointly adverse errors; no observed maximum supplies this formula.

For rays, the ideal frustum gives affine axial rays at integer pixel centers after the image Y flip. Their difference from nominal-K rays is affine in pixel coordinates. The Euclidean norm is convex, so its maximum over the rectangular image domain is bounded by its four corners. Each squared discrepancy is exact rational; the returned float radius is checked against it by exact squared comparison. This is an **ideal mapping discrepancy only**, excluding GPU projection, actual subpixel samples, modelview/camera-frame errors, distortion, landmark decoding and extractor errors.

### Frozen numerical outcomes and domain gaps

All entries below are sufficient conditional budget results in millimetres; none is a measured/certified sensor error. Failure of a conservative budget screen does not prove that every method or coupled error model must fail.

| Near/far clips (m), z in [.2,3.5] m | delta=0 ideal premise | delta=2^-24 premise | delta=2^-20 premise |
| --- | ---: | ---: | ---: |
| .01 /10 | 0.000965 | 0.073910 | **1.168438, misses 1 mm** |
| .1 /20 | 0.002999 | 0.010264 | 0.119244 |
| .005 /50 | 0.016414 | 0.162439 | **2.354265, misses 1 mm** |

Static compilation of branching corridor, cluttered room and connected rooms at development seed 101 identifies the actual benchmark profile: extent 8, model-product near **0.00800000037997961 m**, far **80 m**, 70-degree cameras and 320x240 SLAM intrinsics. Its separately frozen calculations are:

| Actual clips, diagnostic axial domain | delta=0 ideal premise (mm) | delta=2^-24 premise (mm) | delta=2^-20 premise (mm) |
| --- | ---: | ---: | ---: |
| [.2,3.5] m | 0.101934 | 0.193202 | **1.562796, misses** |
| [.2,10] m | 0.829064 | **1.574226, misses** | **12.765003, misses** |

Thus the same hypothetical raw requirement that fits the restricted 3.5 m budget does **not** pass this sufficient 1 mm budget at the current 10 m upper cutoff. Delta=0 means a hypothetical ideal readback, not a claim that GPU error vanishes. The formula retains coefficient mismatch; it does not assume GPU/CPU errors cancel or average away. These are development calculations selected/frozen after static configuration inspection, not reserved trials or justification to reduce near/far/range values.

The intended 70-degree ideal-frustum ray discrepancies are **5.816516e-8, 5.916607e-8, 5.890414e-8 and 5.905809e-8** at 64x48, 65x49, 320x240 and 1920x1440. These fit the necessary 0.0002 ideal-ray screen, but exclude all upstream/frame/sample errors. A 63-degree frustum interpreted as 70 degrees yields **0.145168**, failing that screen; asymmetric input is retained as a discrepancy and unsupported orthographic/stereo domains are refused, not silently corrected.

The nominal full 320x240 viewport has maximum axial-ray norm **1.533754**, above D14-1's <=1.4 restricted-domain assumption. Runtime also admits depths below .2 m and through 10 m, whereas the original analytical domain was .2–3.5 m. No proof or filter currently binds runtime points to that smaller range/ray domain. Neither budget can become a whole-provider bound without covering or explicitly rejecting the remaining inputs. Production ranges/FOV/obstacles/margins are unchanged.

### Validation and remaining work

Final selection: **279 passed, 1 unchanged full RGB acquisition campaign deselected, in 5.57 s**. It includes 43 new source-budget tests plus existing dual-clock, metadata, provider, permanent-rank-loss, metric-depth, camera calibration/mount and navigation consumer tests. Independent tests exercise exact Fraction ideal ratios and adverse errors at 33 interior/endpoints, run the actual pinned Python conversion with only GPU/readback calls mocked, verify subnormal/singular/overflow/invalid refusal, check independent frustum-ray grids and refuse these subcomponent outputs at the navigation consumer. Source tests require no GPU rendering. The surrounding existing oblique-plane regression performs three isolated unit renders; no exploration episode is run and no video is required/missing.

Earlier logs remain: initial 36 tests pass in 2.41 s; a command mistakenly referenced nonexistent `test_depth.py` and ran zero tests, then was corrected to `test_metric_depth.py`; the first broader selection passed 273 tests in 5.02 s before the six actual-clip tests were added. Counts are repeated/development checks, not independent calibration trials; no failed numerical result or threshold was hidden.

Local-only artifacts under `outputs/exploration-planning/independent-evidence-14/`: `sensor-source-provenance-01/` (six Apache-licensed MuJoCo source snapshots, MIT Open3D reference and hash manifest), `sensor-source-test-01/03/04/` reports, all four test/collection logs, `sensor-source-runtime-inventory.json`, `sensor-source-issues-before.json` and `sensor-source-verification.json`. Final report records nine original plus six actual-clip development budgets and five ray cases, retaining all misses and unavailable fields. Source/protected-code/artifact hashes and version match are verified. No GPU capabilities, full raster/readback error, physical calibration trials or source-binary build equivalence are claimed.

**Decision:** retain these derivations as diagnostic subcomponents. Next #14 work must justify the raw buffer's total error and image/sample/modelview domain or construct a supported alternative source; runtime calibration/domain identity must bind the exact numerical premises. Enforced capture/epoch/byte binding remains separate and missing. The existing 0.513–0.552 mrad measured-pixel pose regions still miss 0.5 mrad; this sensor decomposition does not resolve that limit. #12 provider delivery and #13 historical map/body/future-motion requirements remain open. Truth stays scoring-only, the seed remains uncertified, and #14's original checklist stays 2 checked /4 unchecked. No issue is completed by these conditional subcomponent bounds.

### Verified D14-16 publication

Published and read back the exact [#14 sensor derivation field notes](https://github.com/ThePyProgrammer/argus/issues/14#issuecomment-7268551522), [#12 conditional-budget handoff](https://github.com/ThePyProgrammer/argus/issues/12#issuecomment-7268551842) and [#9 sensor-domain findings](https://github.com/ThePyProgrammer/argus/issues/9#issuecomment-7268552143). All original #9/#12/#13/#14 bodies/checklists, open states and native parent/blocking relationships remain unchanged; #14 retains 2 checked /4 unchecked original criteria. Exact notes/readback results are retained locally in `sensor-source-publication-result.json`. No issue was created/closed, no formatting helper files were created and no public artifact URLs are invented. All implementation commits remain local/unpushed.

## D14-17 frozen owned capture/decision binding criteria (November 29, 2026)

Starting `46a662a041ed2834ba41294351d7cd02e68442a9` verified clean before editing; AGENTS.md, plan/validation/design notes and current #9/#12/#13/#14 read. User explicitly requests capture-token/epoch binding. The production bridge exposes mutable `mj_data`, so a counter beside that bridge cannot enforce the whole writer invariant. Implement an **opt-in owned synchronous source** instead, without modifying the current production pipeline or claiming source calibration.

1. Create an owned session from immutable model XML/assets and a copied camera/robot registry, with private compiled model/data and lazy private renderers. No public model/data/renderer accessor or arbitrary mutation callback. Provide controlled physics-step, control-update, reset and close operations only. Pin declared XML/assets/viewport/camera/engine configuration identity. Model settings are source configuration, not certified metrology. Exclude hostile same-process introspection/monkeypatch/native/plugin writers; GPU/driver stale-readback faults remain unverified.
2. Source capture itself must call `update_scene()` and RGB/depth `render()` under the session lock, preserve existing `clean_metric_depth()` behavior, and freeze returned pixels on immutable byte backing. Mint a source-owned, nonserializable capability after both reads succeed, binding session, lifecycle, sequence, epoch, camera, robot, configuration, simulation time and canonical RGB/depth digests. Reject wrong/forged/relabelled exposure objects; exported JSON/hash fields are diagnostics and cannot redeem a capture. New attempts supersede pending captures for that camera, even if a render fails.
3. Every supported state writer invalidates pending captures and advances the epoch **before** touching simulation state; partial writer failure faults the session until a successful reset. Reset creates a new lifecycle so equal timestamps/counters cannot revive old tokens. `decide()` validates identity and epoch, consumes once before invoking the consumer and holds the same lock through callback/result construction. A callback failure still consumes the token. Physics on another thread waits until the decision ends; reentrant capture/write/reset/close during consumption is refused. No pose/truth input/output is added to the consumer.
4. Preserve all images/obstacles/margins/seed/rank/clock/calibration behavior in production. Source receipts may report binding verified **only within the owned-session writer domain**, with all operational error bounds null, no calibration/GPU correctness claim and no automatic map/motion admission. The existing RGB diagnostic remains explicitly untrusted when used alone; integration is a controlled callback receiving the owned immutable capture. Future production adoption needs actual ownership/writer integration and #12/#13 checks, not a boolean copied from a receipt.
5. Freeze deterministic tests before outcomes: legitimate equal stationary-image bytes with distinct captures; per-camera supersession; successful consume once and consume-on-callback-failure; old lifecycle/session/camera/robot/configuration/changed-byte/relabelled token rejection; physics/control update even if time is unchanged; failed/partial render and writer paths; reset/close; invalid arrays/configuration/step/control inputs; two-camera independence and all-camera writer invalidation. Test same-thread reentrancy and two-thread event ordering with <=5 s bounded waits, not timing-dependent speed assertions. A source that returns stale bytes under a real render call is **not** distinguishable by token hashes and must remain an explicit renderer-fault exclusion.
6. Unit integration constructs a tiny owned MuJoCo scene with two fixed cameras and a static plane, captures/consumes repeated images around controlled steps/resets, and records all receipts/hashes/results in a fresh output directory. No live navigation episode: this is a unit render, so no exploration video is required/missing. Use synthetic/mocked renderer/writer fault tests without promoting them into physical/source accuracy trials. Run relevant existing metadata, dual-clock, source-budget, rank-loss/provider/consumer/bridge regressions; preserve any failures. Publish verified partial results under #14/#12/#9 and keep original criteria/open dependencies intact. No certificate or issue completion follows from this binding subcomponent alone.

## D14-17 results: owned capture and single-use decision transactions (November 29, 2026)

**Capture/decision binding is implemented for an opt-in owned source, not the existing production bridge or a complete sensor certificate.** Criteria were committed at `19dff6e`; implementation/tests are local unpushed `d0fb239`. `OwnedCaptureSession` owns its compiled model, data and renderers, invokes actual RGB/depth acquisition, freezes bytes and mints a source-owned in-memory capability. Every supported state writer invalidates pending captures before mutation. `decide()` validates the exact source capability and epoch, consumes it once and holds the same lock through the consumer and receipt construction. All operational error bounds remain null.

### Explain it to me like I'm 10: before and after

Instead of trusting a timestamp attached to a picture, this experimental source takes the picture itself and keeps track of which simulation state produced it. A decision can use that picture once while the source prevents the simulation from stepping. A reset or later step makes the old picture unusable. Identical pictures can still be legitimate new observations of a stationary scene. This checks the program's handling of captures; it cannot prove that a faulty graphics driver returned the right pixels.

| Ordered event | Before (`46a662a`) | After (`d0fb239`, actual execution in the new owned source) |
| --- | --- | --- |
| 1. Own simulation writers | Production bridge exposes mutable model/data | **Separate opt-in source owns private model/data/renderers**; production bridge unchanged |
| 2. Acquire pixels | Caller supplies diagnostic image/time declarations | **Source calls update_scene and both RGB/depth renders under its lock**, then freezes byte-backed snapshots |
| 3. Identify capture | Metadata/counters can be relabelled | **Exact source-owned capability** binds session/lifecycle/epoch/sequence/camera/robot/configuration/time/digests; serialized copies cannot redeem it |
| 4. Change simulation | No enforced acquisition/decision writer domain | **Step/control/reset invalidate all pending captures before mutation**; failures fault the source |
| 5. Decide | Naked diagnostic clock is declared/untrusted | **Single-use validation and consumer under the same lock**, including consume-on-callback-failure and no reentrant writes |
| 6. Claim bounds | No certified source/pose/domain evidence | Same unavailable metric fields; **binding receipt is scoped to owned writer order**, with GPU freshness/calibration/production integration false |

### How the source works and code changes (TL;DR)

`src/bridge/capture_session.py` adds `OwnedCaptureSession`, immutable-byte-backed `OwnedCapture`, `CaptureDecisionBinding`, `BoundDecision` and `CaptureBindingError`. The constructor copies XML/assets/camera registry, rejects external includes/unbound host file lookup/plugins/camera aliases/unsupported attachment modes, and compiles its own model/data. Configuration hashes identify declared XML/asset bytes, viewport, camera registry and engine/NumPy versions; they do not certify model correctness or the entire GPU/platform configuration. Robot names are configured registry identities, not independently derived physical-world localization.

There is no public mutable model/data/renderer accessor, arbitrary writer callback or pose/truth field in a capture or consumer argument. Pixel properties create fresh array views over immutable byte backing: callers cannot change the bytes or mutate a shared array header. Captures expose canonical RGB/depth digests and metadata for review, but only the exact still-pending source-owned object can be consumed. Replacing fields, copying/serializing a capability, presenting another camera/robot/session or reusing a consumed capability fails. A new capture attempt supersedes the pending capture for that camera even if rendering fails; another camera's pending capture remains independent until a supported state writer invalidates all cameras.

Abridged symbolic algorithm, not a literal diff:

```text
capture under lock:
  supersede this camera's previous capability
  update_scene -> RGB render -> depth render -> sanitize metric depth
  freeze bytes; bind source/lifecycle/camera/configuration/epoch/time; store capability
writer under lock:
  invalidate pending capabilities and advance epoch BEFORE any state mutation
decision under same lock:
  validate exact pending capability, caller camera/robot and unchanged epoch/time
  consume once -> run consumer -> recheck state -> construct scoped binding receipt
```

The epoch counts supported writer operations, including control changes that do not advance time; it is not a physics-substep count. Reset changes lifecycle/clock identity, resets sequence, closes prior renderers and creates new simulator data, so equal timestamps/sequence numbers cannot revive old capabilities. Partial step/control/reset or capture failure cannot mint positive results; the session faults until reset. Close is terminal even after cleanup failure. A failed consumer still spends its token. Another thread's physics waits for the whole decision; same-thread nested decisions/captures/writes/reset/close are refused.

The final review also identifies global MuJoCo callback APIs as a mutable-data escape route. All eight known callback getters are checked at construction and source boundaries; active/missing callback APIs fault/refuse the owned source, and callback registration inside a consumer cannot mint a receipt. This does not prevent hostile concurrent callback replacement, native/driver faults, Python private-attribute introspection or monkeypatching. Those are explicit exclusions of this cooperative in-process ownership domain, not a security/authentication claim.

`tests/bridge/test_capture_session.py` adds 55 tests for immutable pixels/headers, real acquisition invocation, configuration-copy/hash binding, legitimate identical images, camera independence/supersession, controls and physics, old/wrong/forged capabilities, reset/close/partial failures, callback failure, reentrancy, event-ordered concurrent writers and global callbacks. Direct navigation-consumer checks reject every successful binding receipt as metric evidence. A deliberately cached-renderer test documents that real method invocations plus counters/hashes cannot detect a renderer returning old pixels; `gpu_pixel_freshness_verified` remains false.

### Validation and completion evidence

Final selection: **334 passed, one unchanged full RGB acquisition campaign deselected, in 7.06 s**. This includes all 55 new binding tests plus 279 existing source-budget/dual-clock/metadata/provider/permanent-rank-loss/consumer/metric-depth/camera-calibration/mount tests. The two-thread test uses explicit events and bounded <=5 s waits to establish ordering, not machine-speed assertions. Earlier development runs remain preserved: 48 mocked-source tests passed in 6.66 s; 331 tests passed in 12.47 s before global-callback checks; the same final 334 tests passed in 6.09 s before archived-pixel/direct-consumer verification was strengthened. These are repeated checks, not additional independent trials.

The actual unit integration owns a 32x24 scene with two fixed cameras and a static plane, performs four RGB/depth captures, one controlled 0.002 s physics step and a reset. It records three successful decisions plus two explicit old-epoch/lifecycle refusals. RGB/depth snapshots before and after the step are byte-identical, but capture identities/epochs are distinct; the reset returns to time zero with a new lifecycle/clock. The archived snapshots' canonical RGB and depth digests are independently recomputed from NPZ bytes.

| Recorded real decision | Epoch /sequence | Source simulation time (s) | Decision time (s) | Binding scope |
| --- | --- | ---: | ---: | --- |
| Initial A | 0 /1 | 0 | 0 | Verified within owned source only |
| A after controlled step | 1 /3 | 0.002 | 0.002 | Verified within owned source only; same stationary pixels |
| A after reset | 2 /1 | 0 | 0 | Verified in new lifecycle; old capability rejected |

The first actual capture takes **0.812807 s** wall time including lazy renderer/context creation and both reads; this is a finite startup observation, not throughput or a deadline guarantee. Simulation age is zero inside the held owned transaction, consistent with approved D14-15; wall cost is separate. No wall-time limit is introduced or optimized. Additional surrounding tests include the existing three isolated oblique-plane renders; all are unit-test invocations. There is **no live exploration/navigation episode**, physical trial, coverage/moving-robot safety result or required/missing exploration video.

The integration runs the existing RGB diagnostic as a consumer under the source lock using only immutable pixels, configuration/clock identity and the clock reader. The plain plane lacks landmark/reference evidence, so that diagnostic correctly returns `insufficient_distinct_landmarks` and `reference_bundle_missing`, metric status unavailable. Its standalone `capture_epoch_verified=False` is unchanged: the separate owner receipt supplies the scoped binding, and copying a boolean into metadata does not establish a genuine provider. No pose/truth oracle is passed to the consumer.

Local-only evidence under `outputs/exploration-planning/independent-evidence-14/`: `capture-binding-test-02/03/04/` (reports; final 04 also has `initial.npz`, `after-step.npz`, `after-reset.npz`), `capture-binding-unit-01.log`, all three full-regression logs, issue snapshot and `capture-binding-verification.json`. Verification hashes source/tests/artifacts/protected files and independently checks every archived digest and scoped receipt. Existing production bridge/frame/coordinator/pipeline/provider/seed/rank/clearance/clock/interval/source-budget code, model/data assets and dependencies are unchanged from `46a662a`.

### Follow-ups and remaining limits

This resolves a binding **subcomponent in the owned-session domain**. The current production bridge still exposes mutable simulator handles and is not migrated. Production #12 adoption must actually use an owned/enforced writer boundary, bind the real source/configuration/lifecycle to evidence and preserve all rank-loss/unavailable behavior; a serialized receipt or `verified` flag alone cannot authorize it. #13 still owns historical maps/body/future motion and any command execution after the receipt's decision boundary. The owned source itself applies no navigation decision or motion policy.

GPU stale readback and full camera/depth/image/modelview/domain evidence remain missing; the D14-16 10 m/ray-domain gaps and 0.513–0.552 mrad attitude-screen failures remain unresolved. Source geometry and calibration are not certified by owning the simulation. The seed remains explicitly uncertified and truth scoring-only. #14 still blocks #12; #9/#12/#13/#14 stay open with #14's original 2 checked /4 unchecked criteria. No original operational criterion is silently narrowed or cleared, and no margin/obstacle/rank/controller protection changes.

### Verified D14-17 publication

Published and read back the exact [#14 owned capture-binding field notes](https://github.com/ThePyProgrammer/argus/issues/14#issuecomment-7268876107), [#12 transaction handoff](https://github.com/ThePyProgrammer/argus/issues/12#issuecomment-7268876438) and [#9 owned-writer evidence](https://github.com/ThePyProgrammer/argus/issues/9#issuecomment-7268876781). All original #9/#12/#13/#14 bodies/checklists, open states and native parent/blocking relationships remain unchanged; #14 retains 2 checked /4 unchecked original criteria. Local-only `capture-binding-publication-result.json` preserves the exact saved notes/readback verification. No issue was created/closed, no formatting helper files were created, and all implementation commits remain local/unpushed.

## D14-18 frozen active GL/readback and visibility criteria (November 29, 2026)

Start `8ace9ab57e2ebf8b2c529ef0dcbf85ffc80885a0` verified clean before editing; required instructions/notes and current open #9/#12/#13/#14 read. Installed MuJoCo 3.6.0 provides PyOpenGL 3.1.10 transitively; no package installation needed. Source tracing confirms multisample depth resolve before readback. Primary OpenGL 4.6 compatibility spec section 18.3.1 states resolved depth lies within the sample-value range; sample-location queries do not by themselves guarantee one pattern for every pixel. No active hardware/precision/sampling outcome has been collected yet.

1. Add a diagnostic-only classic-GLFW inspection function for an existing renderer. Query driver/version/profile, relevant extensions and current clip/depth state; actual source/resolve FBO attachment identities, completeness, renderbuffer formats/depth bits/sample counts; sample positions and post-render projection matrix. Preserve read/draw framebuffer and renderbuffer bindings and restore the previously current GLFW context, including query failures. Reject missing/unsupported/current-window contexts or incomplete/contradictory data explicitly. Query-only facts cannot establish total GPU/raw/source accuracy; all metric fields remain unavailable and total raw-error bound null. No model/data/pose truth enters this audit.
2. Freeze one static actual-source configuration inspection: connected_rooms/seed101 compiled by the existing benchmark model helper, 320x240, no physics/settling/episode, first compiled camera. This inspects configured renderer behavior only, not a navigation/calibration trial. Record requested versus actual MSAA, depth storage, reversed-Z state, frustum and post-render projection; do not assume format from NumPy dtype or source capability branches. Treat post-render matrices/sample queries as observed state, not a complete computation/driver error proof.
3. Freeze an exact conditional sampling counterexample before outcomes: four synthetic sample positions (3/8,1/8),(7/8,3/8),(1/8,5/8),(5/8,7/8); ideal background depth4 m; foreground depth2 m in a vertical strip centered at x=1/2 with halfwidth1/32 pixel. Every sample misses the strip while the center intersects it. Thus all sample depths agree between two worlds although center-first-surface depth differs2 m. Report this as a mathematical aliasing witness under its explicit sample/geometry model, not a claim of all-driver behavior. Include a center-sample control to show the witness depends on sampling support. No finite observed maximum becomes a raw-buffer bound.
4. Freeze a real isolated render probe at 320x240,70-degree FOV, extent8 /znear .001 /zfar10 (benchmark-equivalent clips), requested MSAA4. Render background plane4 m, then the same plane plus a box strip at front depth2 m, halfwidth `(2/fx)/32` metres, centered on pixel (160,120)'s ray; box halfdepth .001 m and vertical halfheight .05 m. Preserve both depth images and actual target measurements/profile. The strip is a fixed unit fixture, not removal/change of production obstacles. Compare against authored center-intersection depths4/2 m with the unchanged1 mm screen. Report any failed probe/sample-pattern premise rather than retune geometry after outcomes; no physical/source certificate follows from agreement or mismatch.
5. Derive an exact ideal full-pixel footprint radius `sqrt((.5/fx)^2+(.5/fy)^2)` for the actual 320x240 nominal K, and a scoped queried-pattern radius. Report displacement allowances at3.5 and10 m and compare with the original0.0002 ray target; do not label these total renderer bounds. Unknown interpolation/modelview/world-coordinate/surface domains still require evidence. Distinguish failure of a sufficient budget, a mathematically constructed ambiguity, and an actually observed probe failure.
6. Unit tests cover query/binding/context restoration, unsupported/missing/malformed GL state, sample-range validity, no trust promotion, exact witness/control and source profile/readback inspection. Check inspection neutrality by exact before/after rendered-depth parity and independent read/draw/renderbuffer/current-context checks. Real probes are unit renders, not live exploration; no video required/missing. Keep every result in a fresh directory, all production sources/owned session/rank/seed/obstacles/margins/clock/solver unchanged. Publish a concrete #14/#9 design decision if an all-pixel center-depth contract needs independently justified support/domain evidence or an alternative source, and retain all operational blockers.

### D14-18 source-specific refinement frozen before evaluation

The original fixed strip probe passes the 1 mm screen on the observed Intel path; it is not retuned or discarded. Source review identifies `glDisable(GL_MULTISAMPLE)` in the depth renderer's segmentation/ID-color pass, even though its framebuffer has four-sample storage. Add explicit rasterization-enable-state observation and paired RGB/depth-mode metadata so storage positions cannot be mislabelled effective depth samples. The four-sample mathematical witness remains conditional and is not asserted to describe that disabled-MSAA depth path.

Before observing any geometry-pair outcome, freeze a distinct visibility-edge probe. Keep 320x240/70 degrees, benchmark-equivalent clips, the4 m background and foreground box front at2 m. Use half-size(.5,.05,.001) m; compute the center-pixel nominal binary64-K ray's exact x at the authored front depth, place the box's right edge there, and move its x center by **+/-2^-35 m** in two separate authored worlds. Keep all other XML/model/camera parameters identical. Verify each reference center-ray/box intersection using exact rational compiled double geometry; separately compare the actual float32 scene box position/size/matrix and both rendered depth images. Expected same draw geometry is a hypothesis until checked. Preserve all pair outputs and any unsupported premise; do not adapt displacement/geometry to observed results. This probes literal reported center-first-surface depth error under an explicit reference pinhole, not identical full model-configuration inputs or an impossibility theorem for every sensor/estimator. No production obstacle, margin, range or target changes.

## D14-18 results: active depth rasterization and a visibility-edge gap

Criteria were committed at `3ae164a`, with the source-specific refinement at `53dfcf8` before geometry-pair outcomes. Implementation is `2183cfe`; final metadata/test revision is `b1743733f5f2df3cafd6b57423d46f65806873d1`. The final report records its actual completion timestamp in `gl-source-verification.json`. This is partial source evidence, not issue completion or a new sensor contract.

### Explain it to me like I'm 10: before and after

A depth pixel is a number describing a surface seen by the camera. Near the edge of a box, a tiny change in where the camera looks can switch that surface from the box to the wall behind it. We checked how the actual renderer draws depth and constructed an edge example. Two slightly different box positions became the same rounded drawing data and produced the same depth image. Under the explicitly stated ideal center-ray reference, one should see the box and the other should see the wall. This prevents calling every depth number accurate to 1 mm relative to that reference over these scenes. It does not show a navigation collision or rule out every useful model of measurement error.

| Ordered event | Before `8ace9ab` | After `b174373` (actual execution unless labelled conditional) |
| --- | --- | --- |
| 1. Identify active storage | Pinned source has alternative storage branches | **Query actual Intel GL source/resolve depth attachments and state** |
| 2. Identify effective depth sampling | Storage sample count could be mistaken for sampling support | **Observe depth multisample rasterization disabled, RGB enabled** |
| 3. Evaluate the frozen strip | Four-sample mathematical aliasing hypothesis only | **Real depth strip passes both 1 mm screens; retain the negative result** |
| 4. Evaluate a source-specific visibility edge | No compiled-double/float32 draw pair | **Identical draw geometry/images, different exact reference first surfaces; one 1 mm screen fails** |
| 5. Admit sensor evidence | Operational bounds unavailable | Still unavailable; **metadata cannot grant metric permission** |

### Code changes (TL;DR)

All commits below are local/unpushed; no public implementation URLs are claimed.

- `src/bridge/gl_readback_audit.py::inspect_classic_gl()` (`2183cfe`) queries an existing classic GLFW renderer without model/data/pose access. It restores the previous current context and read/draw framebuffer/renderbuffer bindings on success and query failure. Missing/unsupported/malformed state fails closed. The snapshot reports diagnostic facts with null total-raw-error and point-measurement bounds; it is not production attestation or a registered provider.
- `src/slam/pixel_sampling_evidence.py::{pixel_footprint_budget,hidden_center_strip_witness}` (`2183cfe`) uses exact rational premises and outward norm bounds for conditional ideal support budgets and the frozen synthetic sample witness. Neither function establishes actual depth sampling support, visibility or GPU accuracy.
- `tests/bridge/test_gl_readback_audit.py` (`2183cfe`, metadata `b174373`) covers malformed state, binding/context restoration, unchanged rendered bytes, no trust promotion, exact support mathematics, the static configured benchmark camera, strip and geometry pair. Final metadata includes exact nominal K, dependency versions, the rational reference front depth and archive digests.

Representative actual added snapshot fields, abridged excerpt (validation/context omitted):

```python
metric_status: str = 'unavailable'
total_raw_error_upper: None = None
point_measurement_bound_m: None = None
```

The current production flow remains nominal calibration/depth -> cloud -> relative ICP -> uncertified seed/chain estimate -> permanent rank-loss gate -> missing metric evidence -> stop. The new audit is an unregistered diagnostic beside that flow. It does not supply an independent pose or repair missing evidence by reading simulator truth.

### Active producer facts and their evidence classes

Installed versions: MuJoCo 3.6.0, NumPy 2.4.3, GLFW 2.10.0, PyOpenGL 3.1.10. The actual driver reports Intel(R) Graphics, OpenGL `4.6.0 - Build 32.0.101.8991`, compatibility profile mask 2, subpixel bits 8. These are observed configuration facts, not precision guarantees.

All five static profiles have complete `GL_DEPTH32F_STENCIL8` source/resolve attachments, depth 32/stencil 8, source samples 4, resolve samples 0, storage 640x480 and viewport 320x240. Requested samples 4 do not establish effective multisample depth rasterization. The depth pass reports `GL_MULTISAMPLE=False`, while the RGB pass reports True. Pinned MuJoCo [render_gl3.c lines997-1004](https://github.com/google-deepmind/mujoco/blob/3cada28be775682d226d5cfcb5a12e0def56e6a5/src/render/classic/render_gl3.c#L997) disables multisampling in the segmentation/ID-color path used by Python depth rendering. This corrects the storage-pattern premise; the four-sample witness is not claimed for that depth pass.

The queried storage positions are `(3/8,1/8),(7/8,3/8),(1/8,5/8),(5/8,7/8)`. [Khronos glGetMultisample](https://registry.khronos.org/OpenGL-Refpages/gl4/html/glGetMultisample.xhtml) does not guarantee that a queried pattern applies everywhere when positions vary. [OpenGL 4.6 compatibility section 18.3.1](https://registry.khronos.org/OpenGL/specs/gl/glspec46.compatibility.pdf) limits resolved depth to the range of sample values; it does not certify equality to a nominal center-first-surface depth. Neither API fact supplies missing transformation/interpolation/visibility/driver/readback error bounds.

All profiles report reversed readDepthMap 1, clip-depth mode 37727 (`GL_ZERO_TO_ONE`) and depth range [0,1]. The observed post-render projection coefficient C is `0.00010001659393310547`, versus host inverse-conversion C `0.00010007619857788086`; the exact observed gap is `2^-24`. D agrees at `0.00800080131739378`. This post-render state discrepancy is not a total raw-buffer error bound and must not be substituted for the unknown delta in D14-16.

| Evidence role | Source / class now available | Checkable premise and remaining gap |
| --- | --- | --- |
| Translation / attitude | Existing RGB/interval diagnostics, conditional mathematics | No new pose evidence; actual-input attitude screens still 0.513-0.552 mrad, above 0.5 mrad |
| Depth scale/offset | Active GL attachments/state plus pinned CPU conversion, observed/conditional | Storage precision alone cannot bound geometry, raster, visibility or total raw error; scalar center-depth screen fails at an edge |
| Intrinsics / rays | Nominal binary64 K and observed float32 post-render projection | Need a justified joint projection/modelview/ray/domain argument; a state query is not an enclosure |
| Mounting | Existing nominal model/mount | No new mounting error evidence or certified camera-to-body envelope |
| Freshness | Prior owned-session receipt in its declared cooperative-writer domain | New audit restores GL state; it does not prove GPU pixels fresh or migrate the production writer boundary |
| Correspondence ambiguity | Source-specific edge pair; prior room/pose branch tests | Surface identity can change across tiny perturbations; nearest-neighbor fit or depth agreement does not distinguish it |
| Accumulated/shared bias | Prior independent-reference requirements | No new independent motion/absolute reference; source ownership/querying cannot eliminate common calibration bias |

### Frozen probes and quantitative outcomes

The original strip is retained unchanged: background 4 m, front 2 m, strip halfwidth 1/32 pixel (`0.00036469142615089045 m`), pixel (160,120), 320x240/70 degrees, clips approximately 0.008/80 m. Reported depths are `3.999880790710449 m` and `1.9999700784683228 m`, absolute reference errors 119.2093 and 29.9215 micrometres. **Both pass 1 mm** and the images differ. Thus the original four-sample aliasing prediction is not reproduced on this disabled-MSAA depth path; passing two values does not prove a uniform bound.

The source-specific pair uses a large foreground box, halfsize (.5,.05,.001) m, and x-center perturbations `+/-2^-35 m` (`2.9103830456733704e-11 m`) at its visibility edge. Exact reference means **nominal binary64 K and compiled-double box geometry treated as exact rational inputs**, not a claimed certified physical pinhole. The reference front depth is exactly `2305843009213693825/1152921504606846976 m` (rounds to 2 m). An independent exact rational ray/box slab calculation verifies the first-surface result, including side intersections.

| Pair member | Compiled-double box x center (m) | Nominal reference first depth (m) | Reported depth (m) | Absolute reference error (m) | 1 mm screen |
| --- | --- | --- | --- | --- | --- |
| geometry-minus | -0.4941649372106896 | 4 | 3.999880790710449 | 0.00011920928955078125 | Pass |
| geometry-plus | -0.49416493715248194 | approximately2 (exact fraction above) | 3.999880790710449 | 1.9998807907104492 | **Fail** |

Both actual float32 drawing positions are `[-0.49416494369506836,-0.005835062824189663,-2.000999927520752]`, halfsizes `[.5,.05000000074505806,.0010000000474974513]`, with identity draw matrix. The complete depth images are bit-identical. The authored XML/model configurations differ: this is **not** indistinguishability of all available configuration inputs and not an impossibility result for every estimator. A reviewed model-assisted method might distinguish/refuse them. The 4 m background is inside the actual 10 m depth path, outside D14-1's original restricted 3.5 m proposal; the test does not silently extend that proposal.

This refutes a uniform 1 mm scalar reported-depth error relative to the literal nominal-center first surface across these permitted scenes. It does **not** refute every joint ray/surface/visibility-set contract or a small 3D error relative to some physical surface point: a slightly perturbed ray can see a nearby wall point instead of the box. No collision or live navigation result was observed.

For nominal `fx=fy=171.37776080905377 px`, full-cell ideal radius is `0.0041260124875502025` (dimensionless axial-ray vector); its conditional displacement allowance is 14.4410 mm at 3.5 m and 41.2601 mm at 10 m. The scoped four-position radius is `0.0023065110995438144`, with 8.0728/23.0651 mm allowances. Both exceed the original 0.0002 ray budget **under those support models**. These are sufficient support budgets, not measured/necessary errors of the disabled-MSAA depth pass, a new source certificate or a reason to increase margins/targets silently.

### Validation and completion evidence

**352 tests passed, one unchanged costly RGB landmark campaign deselected, in 8.24 s** (`gl-source-regressions-04.log`): 18 new query/mathematics/render cases plus 334 surrounding source/provider/capture/rank/consumer checks. The same 18 probe tests were rechecked after metadata completion at `b174373`, **18 passed in 7.58 s** (`gl-source-tests-07.log`); these are not 18 additional distinct tests. There are no source changes after the broad regression.

Preserved development records include01 (7 failed/9 passed: missing fake enum plus real wrapper scalar-query mismatch),02 (16 passed 3.73 s),03 (16 passed 4.27 s),05 (18 passed 4.61 s), and06 (1 failed/17 passed 11.92 s: report metadata inserted in the wrong test). The metadata placement was corrected before07. No source accuracy threshold or probe geometry was retuned to those failures. Earlier incomplete artifacts remain intact.

The final five profiles verify exact depth parity before/after inspection, separate read/draw/renderbuffer binding equality, prior foreign-context restoration and injected query-failure restoration. `gl-source-verification.json` independently verifies all archived image/XML digests, bit-identical geometry-pair arrays, exact rational ray/box intersections, norm square/rounding inequalities, primary-source digests and protected-production hashes. All metric fields remain null/unavailable and the production consumer rejects the diagnostic snapshot.

| Original #14 criterion | D14-18 evidence / remaining status |
| --- | --- |
| 1. Inventory independent inputs | Existing completed inventory refined with active storage/rasterization facts; nominal/configuration facts remain distinct from certified inputs |
| 2. Freeze bundle/targets before evaluation | Existing criterion complete as proposal; new diagnostic/probe criteria frozen at 3ae164a/53dfcf8, original targets retained |
| 3. Genuine calibration/reference artifacts and validity | **Incomplete**: state observations/conditional source math are insufficient for full calibration/domain/freshness artifacts |
| 4. Paired-world/fault/rank validation | **Partial**: new edge distinction and no-promotion/consumer/rank regressions; no complete acquired-source fault envelope |
| 5. Reserved results/runtime/dependencies | **Partial**: frozen unit-render outcomes/exceedance and test costs preserved; no independent physical trials or useful live navigation |
| 6. Usable independent evidence delivered to #12 | **Incomplete**: no positive metric provider; #14 remains blocking |

Local-only artifacts are under `outputs/exploration-planning/independent-evidence-14/`: primary `gl-source-test-07/` report, five NPZ depth archives and four XML scenes; prior01-06 outputs/logs; `gl-source-verification.json`; and pinned `gl-source-provenance-01/` Khronos PDF/reference pages plus URL/digest manifest. Full source snapshots remain in `sensor-source-provenance-01/`. These artifacts/commits are not publicly uploaded. No physics steps, physical trials or live exploration attempts were run for these new unit-render fixtures; no exploration video is required/missing. The configured benchmark inspection is a static compiled camera, not a moving-robot validation.

### D14-18 design decision and concrete next dependency under #14/#9

Do **not** issue an all-pixel scalar center-first-surface certificate from storage precision, finite smooth-plane tests or a fitted raw delta. The demonstrated visibility edge must be handled in the source definition. Keep the source unavailable wherever that definition/justification is absent. This decision preserves the existing deterministic risk contract and changes no operating-domain admission rule.

The next candidate to review is an explicit **joint ray/geometry/surface visibility enclosure**, with unsupported or visibility-unstable pixels unavailable. Its supporting bundle must bind the actual renderer/version/configuration and source clock, enclose nominal-to-rendered projection/modelview and geometry transforms over a declared domain, cover raster/resolve/readback error, and bound or retain every possible visible surface across those uncertainties. A small intensity/depth residual or local continuity test alone cannot prove the absence of an unseen foreground surface. Runtime refusal needs a sound independent support/domain witness; simulator pose truth cannot serve as that witness. Authored geometry is diagnostic here and cannot be silently promoted to trusted runtime map metrology.

Before new implementation/evaluation, freeze that source's exact point/ray/surface semantics, quantitative premises and visibility-change counterexamples; use the current pair as a retained regression. If those inputs cannot be justified, a separately specified alternative simulated sensor or an explicitly proposed risk-contract change is needed under #14/#9. No such source/risk/domain change is adopted by these results. Do not launch another all-stop live matrix to answer this source-definition question.

The D14-16 full 10 m/ray-domain gaps, missing GPU freshness/production owned-boundary integration and D14-13 actual-input attitude failures remain. The seed is explicitly uncertified and truth scoring-only. #12 still needs a real provider; #13 still owns historical map/body/future-motion bounds; #9 still requires useful admitted motion. Original #14 checklist stays 2 checked/4 unchecked, with #9/#12/#13/#14 open. Protected production bridge/session/clock/provider/seed/rank/interval/obstacle/margin/model/dependency sources are unchanged from 8ace9ab.

### Verified D14-18 publication

Published and read back the exact [#14 source/visibility field notes](https://github.com/ThePyProgrammer/argus/issues/14#issuecomment-7269410194), [#12 dependency update](https://github.com/ThePyProgrammer/argus/issues/12#issuecomment-7269410515) and [#9 design evidence](https://github.com/ThePyProgrammer/argus/issues/9#issuecomment-7269410822). Original #9/#12/#13/#14 bodies/checklists and open states remain unchanged; #14 retains 2 checked/4 unchecked original criteria. Native child/blocking relationships are verified: #14 child of and blocking #12, #12 blocking #13, #12/#13 children of #9. Local-only `gl-source-publication-result.json` preserves exact saved comment bodies and verification. No issue was created/closed, no formatting helper files were created, and no commits were pushed.

## D14-19 frozen joint visibility criteria (November 30, 2026)

Start `b2c7999` verified clean; root instructions, independent-evidence plan, pose-evidence validation notes and current #9/#12/#13/#14 bodies/comments reviewed. All issues remain open. This continuation separates an error bound for a returned point from evidence about nearer occupied space. It will add a conditional mathematical subcomponent only; no renderer/model metadata or authored geometry is promoted to independent runtime evidence.

1. Define rays in a fixed optical frame as `(qx*z, qy*z, z)`, `z>0`, with exact rational interval slopes and finite axial limit. A supplied occupied-set envelope has a closed axis-aligned outer box containing every possible occupied point of that object, and optional inner box contained in that object's occupied set in every allowed world. Inner boxes must lie inside outer boxes; all boxes lie strictly ahead of the origin. This is an explicit restricted mathematical model, not a claim that actual camera/modelview/scene data have these enclosures. All possibly nearer occupied sets, including other robots and unseen foreground objects, must be covered to infer first-surface/free-space facts. A caller's complete-cover flag is a hypothetical premise, never attestation.
2. Implement exact rational linear feasibility for possible ray/outer-box intersections, retaining a union of possible first-depth intervals. Derive a sufficient common-depth inner-box intersection for all rays; it may cap the first-depth union but must not select an arbitrary nearest branch. If no guaranteed hit exists, retain a no-hit-not-excluded outcome. With missing complete cover, return unavailable with no finite first-depth/free-prefix claim. Validate finite nonboolean inputs, interval ordering, dimensions, inner containment and positive domain. All operational pose/measurement fields remain null/unavailable in every outcome.
3. Prove the outer-set rule analytically before evaluation: the true first point belongs to some outer box; a common-depth inner witness caps every first hit; all remaining outer-hit intervals up to that cap must be retained. Only the **open axial prefix below the minimum possible occupied depth** is conditionally clear for all rays. Use downward rounding for a reported clear-prefix length and outward rounding for candidate intervals, with exact rational outputs retained. Axial depth is not Euclidean travel distance, a whole motion volume or an old-map certificate. No-hit absence of an inner witness does not prove a miss actually exists.
4. Freeze regression cases: exact background plane at4 m; optional thin foreground at2 m (identical reported4 m wall point, different nearer occupancy); full foreground coverage at2 m; known foreground geometrically missed by every ray; uncertain depth envelopes with inner occupancy; overlapping coverage where individual inner witnesses are insufficient; no hit; crossing/negative/zero slopes; grazing closed boundaries and next-representable endpoint cases. All targets remain1 mm depth and0.0002 ray; visibility ambiguity must retain2/4 m branches rather than produce a tight scalar center-depth bound. Missing cover must erase every free-prefix/first-depth claim regardless of smooth images or flags elsewhere.
5. Reuse the archived D14-18 geometry-minus/plus authored boxes as an explicitly diagnostic two-world envelope, without new renders or altered geometry. Exact nominal K supplies the ray hypothesis; outer coordinatewise hull / inner coordinatewise intersection covers those two boxes only. The4 m background closes that restricted fixture. Retain both foreground/background branches; independently check both archived exact ray/box first hits are enclosed and every archive digest is unchanged. This is not a complete cover of any production scene or certification of camera/geometry premises.
6. Independently check the new calculation against exact per-world ray/box slab intersections across a predeclared small rational grid of slopes and box positions, including contacts; every actual first hit must be inside the outer union and no occupied hit may lie before the claimed free prefix. Check exact rational rounding inequalities and the unchanged production consumer's refusal. Run focused source/provider/rank/consumer regressions; keep failed logs/artifacts. No live exploration or physical sensing is needed to answer this mathematical question, so no new video is required/missing.
7. Document the smallest missing supporting bundle: a source-bound ray/frame/error enclosure, conservative occupied-set coverage of all potentially nearer surfaces, an actual source-return/first-hit relationship including raster/resolve/readback, and capture/configuration/domain binding. A returned-point witness alone is insufficient for unseen nearer occupancy. If actual independent coverage is unavailable, record that blocker under #14/#9 rather than substituting simulator truth, an existing uncertain map, smoothness or a fitted empirical bound. Preserve #12 provider, #13 map/motion ownership, seed/rank protections, clock policy, production sources, obstacles and margins. Publish verified partial results, keep all original issue criteria/open states intact and commit small changes.

Before evaluation, fix the exact oracle grid: each slope axis uses one of `[-1/2,1/2]`, `[0,1/2]`, `[-1/2,-1/4]`, `[0,0]`, `[1/4,1/2]`, sampled at distinct endpoints/midpoints; all25 domain pairs. Optional foreground centers x/y are each `{-1/2,0,1/2}`, halfwidth/height1/8 m, z slab[2,9/4] m; use all9 boxes plus an absent-foreground world, always with the fixed4 m background patch x/y[-4,4]. Exact slabs are an independent oracle for each world/ray, not a fitted model. The interval method retains correlations conservatively as a product of the slope rectangle with the depth union, not an exact joint feasible set or identities for merged surfaces.

### D14-19 scope check before additional archived-point scoring

Current `ExplorationLoop.planning_grid()` / `occupancy_grid.project_voxels_to_2d()` label planning free space from observed floor and estimated trajectories, not from this proposed axial-ray prefix. Complete nearer-occupancy cover is a premise of this **first-surface/free-prefix method**, not a newly imposed universal requirement for a returned-point error bound. #13 still owns the actual map/free-space semantics. A proof that a returned point is near some real surface may avoid determining the nominal center ray's first surface; it still needs a source-to-surface/ray/frame error argument. Do not force an independent complete-map oracle into #14 merely because this optional method uses one.

Before calculating the following reused-fixture result, freeze a limited contrast: retain the existing archived measured z, exact nominal q and authored4 m background; construct candidate wall point `4*q` and reconstructed point `z_hat*q` in each world. Independently check exact squared distance `(4-z_hat)^2 * (qx^2+qy^2+1)`, outward norm radius and the original1 mm screen. Both points lying on/near the authored background are a diagnostic existential surface witness only, even if that wall is hidden along the nominal center ray. This is not source attestation, a new reserved case, a claim of empty foreground, or proof of actual GPU sampling/geometry accuracy. No new parameter, target or geometry tuning follows from this additional scoring.

## D14-19 results: conditional visibility unions and the point/free-space distinction

November 30, 2026. Criteria `099f372` / exact grid `4a0581a`; additional reused-point scoring criteria `7067171`. Mathematical implementation `79fcf7a`, final test/metadata revision `737f9d27ae4961027ad3247c0093bb8e780c5d02`. All commits remain local/unpushed. This is a conditional subcomponent and a narrower source-design decision, not delivery of an operational evidence provider.

### Explain it to me like I'm 10: before and after

Two different questions need different evidence. "Is this measured point close to a real wall?" can be true even when "Is everything before that wall clear?" is false. A box might sit in front of the wall. The new calculation keeps all possible first surfaces instead of picking the wall just because the returned number is near 4 m. It also shows why demanding a complete independent map for every point-error proof would be unnecessarily strong.

| Ordered event | Before `b2c7999` | After `737f9d2` (actual analytical execution, conditional premises) |
| --- | --- | --- |
| 1. State visibility inputs | Source-edge ambiguity documented | **Exact ray rectangle and outer/inner occupancy enclosures with explicit complete-cover premise** |
| 2. Resolve edge alternatives | No joint outer-set calculation | **Retain foreground near 2 m and background 4 m as separate branches** |
| 3. Claim clear space | No proposed prefix proof | **Open prefix only below earliest possible occupancy; missing cover => no claim** |
| 4. Interpret large center-depth error | Already distinguished from every point-error model | **Exact reused-fixture contrast: about 0.119211 mm to a candidate wall point in both worlds** |
| 5. Apply to production | Bounds unavailable | Still unavailable; **no renderer/source/geometry premise is attested** |

### Code changes (TL;DR) and mathematical justification

`src/slam/visibility_enclosure.py` (`79fcf7a`) adds immutable rational `OccupancyEnvelope` and `VisibilityEnclosure` records plus `joint_visibility_enclosure()`. Rays are `(qx*z,qy*z,z)` in a fixed optical frame, with positive axial depth. Each hypothetical closed occupied set lies inside its outer box and contains its optional inner box. These are input assumptions, not learned/certified scene geometry. Coordinate intervals are exact rationals; malformed/nonboolean/invalid domains fail closed. Missing complete cover returns unavailable with no finite first-depth or clear-prefix result. Even explicit assumed cover keeps `complete_cover_verified=False`, metric status unavailable and pose/point bounds null.

For a possible x intersection at depth z, exact constraints are `qlo*z <= xmax` and `qhi*z >= xmin`. For all rays to lie in an inner x interval at a common depth, require `qlo*z >= xmin` and `qhi*z <= xmax`; use the analogous y constraints and intersect the z slab. Each is a linear inequality over z. Every actual first hit must belong to an outer box. A depth occupied inside an inner box for every ray caps every first hit. Therefore the union of all outer-hit depth intervals up to that cap encloses every first depth; retain every disjoint branch. The product of this union with the ray rectangle relaxes correlations safely; it is not the exact joint feasible set or a surface-identity solver.

Only the open axial prefix below the earliest possible occupied depth is conditionally clear across all rays. Report its length rounded down, depth interval endpoints outward, and preserve exact rational strings. No inner witness means a hit is not guaranteed by this sufficient method; it does not prove there exists a miss. Multiple inner boxes can collectively cover rays without an individually sufficient witness. The result is deliberately conservative and incomplete. Axial depth is not a body clearance, Euclidean path length, complete stopping volume or map-history certificate.

Representative actual added expression, abridged excerpt (validation/constraints omitted):

```python
intervals = _union((lo, min(hi, cap if cap is not None else limit))
                   for lo, hi in possible if cap is None or lo <= cap)
```

`tests/slam/test_visibility_enclosure.py` (`79fcf7a`, contrast `737f9d2`) covers optional hidden foreground, stable foreground, definite misses, uncertain depth/inner support, collective coverage, no hit, signed/zero slopes, grazing and adjacent binary64 endpoints, exact rounding, malformed input, consumer refusal and archived geometry. Tests use an independent per-world exact ray/box slab oracle. No simulator pose or model state enters the new calculation; archived authored geometry is scoring-only.

### Quantitative results and limits of each claim

In the optional-foreground fixture, the exact first-depth union is `{2 m,4 m}`, with a conditional open clear prefix below 2 m. A fixed foreground covering every ray reduces the union to `{2 m}`. Without assumed complete cover, every first-depth/free-prefix field is absent, regardless of which known objects were supplied. A smooth 4 m wall point alone does not exclude the 2 m branch.

For the unchanged D14-18 authored pair, the envelope's outward binary64 first-depth union is `[1.9999999999999998,2.000000009975492] m UNION {4 m}`. Exact independent first hits are `2305843009213693825/1152921504606846976 m` and 4 m; both remain enclosed. The reported conditional open prefix is below `1.9999999999999998 m`, with guaranteed hit by 4 m under the fixture premises. The hull/intersection encloses the two authored boxes only, not actual GPU draw/transform uncertainty or a production scene. All original archive digests/images are unchanged.

A single scalar depth radius spanning those two worlds in the common hypothetical envelope must be at least `2305843009213694079/2305843009213693952 m` (approximately 1 m), far above 1 mm. This is not an impossibility for an estimator allowed to distinguish their different full authored configurations.

The independently frozen contrast scores each archived reconstruction against the authored wall point `4*q`, not the nominal ray's first surface. Both exact squared-distance calculations yield outward radius **0.00011921030425468649 m (0.1192103 mm)**, below 1 mm, despite one approximately 2 m nominal center-first-depth discrepancy. This is a dependent reused fixture and an existential candidate surface witness only. It does not attest that a real GPU fragment is always near such a surface, that it is the first surface on the nominal ray, or that the foreground is empty. The calculation does not use the measured depth to prune first-surface alternatives; the source-return relationship is still missing.

The exact predeclared grid checks **1,690 world/ray pairs** across 25 slope-domain pairs and 10 foreground-present/absent worlds per sampled ray. All actual first hits are inside the outer union; none lies before the claimed open prefix, and every cap encloses the actual hit. All grid worlds have a covering background, so zero no-hit cases here is a fixture property, not a measured miss rate; dedicated empty/missed/collective-coverage tests handle no-hit behavior. These dependent rational cases check the implementation; the analytical argument supplies the conditional enclosure, not a finite empirical maximum.

### Validation and completion evidence

**361 selected tests passed, one unchanged costly RGB acquisition/proof campaign deselected, in 14.88 s** at `79fcf7a`: 33 new cases plus 328 source/reference/capture/provider/rank/map-consumer/replay checks. After adding the archived-point contrast, the same 33 new cases passed again in 1.95 s at `737f9d2`; no runtime source changed after the broad regression. The initial 33-case run passed in 2.57 s. Do not add these rechecks to the distinct test count.

Preserved environment failures:02 had 358 passed /3 pytest temporary-directory setup errors in 6.17 s;03 again hit fixture/cleanup directory permissions and has no reliable final summary. The04 run passed with a fresh verified workspace-local pytest temporary directory outside the restricted sandbox. No source/threshold change fixed those environment failures. No failed attempt directory/log was deleted.

Final new analytical fixtures perform no physics steps or render calls. Existing surrounding tests include their own isolated renderer and short episode fixtures under synthetic test evidence; these are unit invocations, not live exploration. There are zero new physical trials or live exploration attempts and no required/missing exploration video. Grid math/check time is 0.037459 s and final archive/point checks 0.004114 s as recorded in the final report (local costs, not source latency or a deadline guarantee). Exact actual finish timestamps are in the reports.

Local-only evidence: `outputs/exploration-planning/independent-evidence-14/visibility-test-05/{grid-validation.json,archive-validation.json}`, broad regression04 reports, earlier01-03 artifacts/logs, `visibility-unit-05.log`, `visibility-regressions-04.log` and `visibility-verification.json`. Verification independently rechecks archived digests, rational depth/point rounding, branch enclosure, source hashes and unchanged protected production/GL-audit sources. No uploaded artifact or implementation URL is invented.

| Original #14 completion criterion | D14-19 evidence / remaining status |
| --- | --- |
| 1. Inventory inputs | Existing completed inventory refined: observed points do not constitute complete nearer-occupancy cover |
| 2. Freeze bundle/targets | Existing completed proposal retained; current conditional semantics/grid/contrast frozen before outcomes |
| 3. Genuine artifacts/runtime validity | **Incomplete**: no independently verified source ray/geometry/return relationship or new calibration/reference artifact |
| 4. Paired-world/fault/rank checks | **Partial**: both archived branches retained, missing premises unavailable, consumer/rank regressions pass; full acquired-source faults unresolved |
| 5. Reserved outcomes/runtime/dependencies | **Partial**: all rational/archived results and costs preserved; no new independent calibration or useful motion |
| 6. Deliver usable evidence to #12 | **Incomplete**: conditional math only; no production evidence provider |

### D14-19 design decision: pursue the returned-point contract without a map oracle

The complete-cover bundle is sufficient for the optional first-depth/free-prefix calculation; it is **not** a universal minimum requirement for useful point-error evidence. Current `ExplorationLoop.planning_grid()` / `occupancy_grid.project_voxels_to_2d()` use observed floor and estimated trajectories, not this prefix. Keep that map/free-space contract under #13. Do not add this hypothetical complete-map requirement to #14's original criteria or silently adopt its domain/model.

For the existing point-placement contract, the next source derivation should target **a bounded relationship to some actual selected surface point**, allowing surface identity/nominal first-surface depth to change at occlusions. If a source can justify `||p_fragment-p_surface|| <= eg`, axial error `ez` relative to that fragment, and ray error `eq`, D14-1's point inequality extends to `point_error <= eg + ez*Q + (abs(z_hat)+ez)*eq`. This is a conditional triangle inequality; no values for these actual GPU/source premises are supplied by the new fixtures. Complete empty foreground is unnecessary for this point-only claim, but missing/false surface association or unbounded transforms cannot be ignored.

Concrete next work: trace selected geometry -> modelview/projection -> raster fragment -> resolve/readback -> host inverse depth; declare source/frame/range and numeric/fault premises, then determine whether each has an independently reviewable envelope. Post-render matrix observations, authored geometry, depth agreement and existing uncertain maps cannot substitute for that argument. Preserve all visibility alternatives when the claim actually requires first-hit/free-space information. Only if a reviewed source/error bundle supports the original budgets may #12 consume positive evidence; otherwise specify an alternative simulated sensor or explicit #9 risk decision separately. No source/risk/clock/domain change is adopted here.

The optional visibility subcomponent is implemented and tested; the operational blocker remains full source/pose/mount/capture/domain evidence, including actual-input attitude radii 0.513-0.552 mrad versus 0.5 mrad. The seed remains uncertified, truth scoring-only, production providers unavailable and accepted rank loss permanent. #14 continues to block #12; #13 depends on #12 and owns historical maps/body/future motion; #9 retains useful admitted-motion criteria. All four issues remain open, with #14's original 2 checked/4 unchecked criteria. No production bridge/session/provider/clock/model/dependency/GL-audit/interval/rank/obstacle/margin changes from `b2c7999`.

### Verified D14-19 publication

Published and read back exact [#14 joint-visibility field notes](https://github.com/ThePyProgrammer/argus/issues/14#issuecomment-7269654069), [#12 point-evidence dependency update](https://github.com/ThePyProgrammer/argus/issues/12#issuecomment-7269654500) and [#9 point/free-space design decision](https://github.com/ThePyProgrammer/argus/issues/9#issuecomment-7269654966). Original bodies/checklists and open states remain unchanged for #9/#12/#13/#14; #14 retains 2 checked/4 unchecked criteria. Native dependencies/parent relationships are unchanged and verified. Local-only `visibility-publication-result.json` preserves exact saved bodies/readback. No issue closed, no formatting helpers created and no commits pushed.

## D14-20 frozen selected-surface transform criteria (November 30, 2026)

Continue from `89bc109`. An unrelated untracked `scripts/check_provenance.py` appeared during concurrent workspace work and is left untouched. Source review uses the already pinned MuJoCo3.6 classic `engine_vis_visualize.c::mjv_initGeom()` float conversion, `render_gl3.c::renderGeom()` translation/matrix/scale calls and `render_context.c` primitive construction. Correct the D14-18 source hyperlink to include its actual `src/render/classic/` directory; this changes no evidence outcome. Current primary OpenGL4.6 compatibility section2.3.4.1 does not prescribe IEEE rounding for general computations; its coarse arithmetic accuracy language is not a formal binary32 unit-roundoff premise for the complete fixed-function pipeline. Never infer total GPU error from32F storage or the post-render projection query.

1. Implement an exact conditional ideal box-transform discrepancy in `src/slam/simulator_sensor_bounds.py`. For the SAME local unit-box point `v in [-1,1]^3`, compare `p=t+R*diag(s)*v` with `pd=td+Rd*diag(sd)*v`, treating supplied numbers as exact rational affine coefficients. Nominal inputs are mathematical reference data, not certified simulator pose. Drawn coefficients must be finite exactly represented float32 scene fields; both sizes strictly positive. These formulas exclude GL matrix arithmetic, clipping, raster interpolation/sample location, source camera-frame/modelview errors, and shape/mesh approximation.
2. The squared norm of this affine difference is convex on the cube. Its maximum occurs at a corner, so compute all8 exact rational squared discrepancies and outward-bound the largest norm. This uniformly bounds corresponding points over the whole ideal box, including its surface; no registration, nearest-neighbor choice or first-surface identity is needed. It does NOT establish that a hardware fragment is such a corresponding ideal point. Add only a distinctly named conditional subcomponent field to `SensorSourceBudget`; all operational fields stay null/unavailable. Missing/malformed/boolean/nonfinite/wrong-shape/non-float32 drawn data or overflow fails closed. Do not call it a total selected-surface budget or spend the same1 mm allowance twice.
3. Before observing results, freeze oracle inputs: exact identity/translation and dyadic nonidentity affine cases, both signed and adverse simultaneous scale/matrix/translation perturbations, a uniformly scaled nonorthogonal affine matrix as a clearly labelled mathematical case; independently enumerate all local coordinates in `{-1,-1/2,0,1/2,1}^3`. Check every exact discrepancy <= returned radius and compare exact maximum with an independent per-corner expression. Include malformed/scalar/bool/nonfinite/negative/zero/wider/nonrepresentable drawn input and no-certification/consumer checks. An affine bound remains valid without claiming its input matrix is a physical rotation.
4. Reuse unchanged D14-18 geometry-minus/plus compiled-double and actual float32 drawing position/size/matrix as diagnostic instance inputs only. Confirm matrix layouts, calculate separate ideal affine discrepancies, independently check exact vertex differences and retain all archive digests. This is dependent archived scoring, not a new reserved source calibration or runtime scene/model truth witness. Do not rerender or tune geometry/risk/targets.
5. Inventory the selected-surface chain in the result: primitive approximation/mesh representation -> compiled-double to float32 scene data -> GL modelview/projection and camera frame -> clipping/raster interpolation -> resolve/readback -> host inverse depth. Record which part this exact ideal calculation covers and which have no usable envelope. Flat-box ideal conversion does not certify spheres/capsules/meshes or correct numeric processing downstream. Keep the point/free-space distinction from D14-19 and all missing-source/pose/mount/freshness/domain behavior.
6. Run focused sensor-budget/provider/rank/consumer tests and new exact checks; retain failed logs in fresh directories. No new live exploration or physical/render trial is needed for this source/mathematics question. Publish verified partial #14/#12/#9 notes, correct the narrow broken historical source link without changing its original criteria/results, and keep issues open. No new source/risk/domain/clock/obstacle/margin/seed/rank policy is adopted. Keep unrelated workspace files untouched.

## D14-20 results: exact ideal box transforms and the remaining GPU contract

November 30, 2026. Criteria frozen at `be1da50`; implementation/tests validated at `788f1496430fd79707d02dda6977ad1d1d745e06`. Start `89bc109` verified; existing unrelated provenance-work files are left untouched. This adds an exact mathematical subcomponent to the diagnostic budget, not operational evidence. The new source does not read simulator/model/camera state.

### Explain it to me like I'm 10: before and after

Drawing a box involves several steps. First the renderer rounds its position, size and orientation into drawing data. Then the graphics driver turns that data into pixels. We can now bound how much corresponding points move between two supplied ideal box transforms. We still cannot say the actual graphics driver follows those ideal transforms within a justified total error. A tiny change in geometry can also switch which surface is first, so a tiny corresponding-point bound does not remove the earlier visibility ambiguity.

| Ordered event | Before `89bc109` | After `788f149` (actual conditional analytical execution) |
| --- | --- | --- |
| 1. Trace selected-surface inputs | General geometry/raster gap | **Pinned float scene-field conversion and ideal T/R/S order traced** |
| 2. Bound corresponding box points | No exact transform subcomponent | **Exact corner maximum bounds the whole ideal unit cube** |
| 3. Interpret archived edge | Two first-surface branches retained | **Ideal corresponding geometry differs by about 0.073 micrometres; both visibility branches still matter** |
| 4. Assume GPU rounding | No total GPU bound | **Explicitly reject inference from 32F storage to correctly rounded computation** |
| 5. Admit metric evidence | Unavailable | Still unavailable; no source/pose/calibration premise certified |

### Code changes (TL;DR)

Local/unpushed `788f149` changes `src/slam/simulator_sensor_bounds.py` and adds `tests/slam/test_box_scene_bounds.py`.

`ideal_box_transform_budget()` compares `p=t+R*diag(s)*v` and `pd=td+Rd*diag(sd)*v` for the same local `v in [-1,1]^3`. All supplied coefficients are treated as exact rational numbers in a common chosen affine frame. Drawn coefficients must be finite values exactly representable in float32; matrices are row-major 3x3 and both halfsizes strictly positive. Input references are hypotheses, not certified poses or geometry. General affine matrices are supported mathematically without asserting physical rotation validity.

The difference is affine in v and its squared norm is convex. Every cube point is a convex combination of its eight corners; therefore the maximum at the corners bounds every corresponding point, including all ideal box surfaces. Compute the eight discrepancies exactly and outward-bound the largest norm. This needs neither nearest-neighbor association nor nominal first-surface identity. It does not show that a hardware fragment is a corresponding point of that ideal cube.

`SensorSourceBudget` adds only `conditional_ideal_box_discrepancy_upper_m`, alongside existing conditional depth/frustum fields. Version/kind remain diagnostic; operational point/translation/attitude fields remain null/unavailable. Scope flags explicitly leave reference geometry, GPU affine operations and actual fragment correspondence unverified. Existing typed metric consumer refuses the record, including an ideal zero-discrepancy case.

Representative actual added expressions, abridged excerpt (input validation/loop context omitted):

```python
delta = [offset[i]+sum(linear[3*i+j]*v[j] for j in range(3)) for i in range(3)]
squared = sum(value*value for value in delta)
```

The 22 new tests independently evaluate two complete rational affine maps rather than expanding the implementation's difference formula, enumerate 125 local grid points per each of four cases, compare exact corner maxima, reject malformed/boolean/nonfinite/non-float32/overflowing data, score archived box fields and verify no certification/consumer admission. The four fixtures are exact identity, dyadic translation, simultaneous rotation/scale/translation perturbations and an explicitly nonphysical general affine example.

### Selected-surface producer chain and evidence classes

| Stage / pinned producer | What is established | Remaining gap |
| --- | --- | --- |
| Primitive/mesh construction, `render_context.c` | Source describes display-list box/plane, curved tessellation, mesh/height-field vertices | This calculation assumes ideal unit-box correspondence; primitive generation/approximation, mesh/physics-surface semantics and all other shapes are not bounded |
| `engine_vis_visualize.c::mjv_initGeom()` | Source converts size/position/matrix into float scene fields | New exact ideal affine discrepancy conditional on the supplied reference/scene coefficients; references/configuration are not attested |
| `render_gl3.c::renderGeom()` | Row-major scene matrix is packed for column-major GL storage, then translation/matrix/scale applied | GL matrix operations/modelview/camera-frame/rounding and actual fragment-to-ideal-point relationship unbounded |
| Projection/clipping/raster interpolation | D14-18 observes active projection/state and disabled depth multisampling | Queries/storage precision do not establish source ray location, perspective/interpolation or surface correspondence bounds |
| Resolve/readback | Pinned source/API semantics and format/state observations | Full numeric/source-freshness/error envelope absent |
| Host inverse-depth / nominal unprojection | D14-16 conditional rational arithmetic bounds retained | Requires a justified upstream raw/fragment/ray/frame domain; these new box bounds cannot supply it |

Pinned [scene conversion](https://github.com/google-deepmind/mujoco/blob/3cada28be775682d226d5cfcb5a12e0def56e6a5/src/engine/engine_vis_visualize.c#L306), [box transform calls](https://github.com/google-deepmind/mujoco/blob/3cada28be775682d226d5cfcb5a12e0def56e6a5/src/render/classic/render_gl3.c#L291) and [primitive construction](https://github.com/google-deepmind/mujoco/blob/3cada28be775682d226d5cfcb5a12e0def56e6a5/src/render/classic/render_context.c#L944) define this source trace. These links support producer behavior, not a scientific accuracy certificate.

[OpenGL 4.6 compatibility section 2.3.4.1](https://registry.khronos.org/OpenGL/specs/gl/glspec46.compatibility.pdf) does not prescribe a floating-point representation or correctly rounded IEEE operations for general computations. Its coarse relative-accuracy requirement cannot be silently replaced with a formal binary32 unit-roundoff model for the full fixed-function path. Storage 32F, float32 API arguments and a post-render query do not supply that missing implementation argument. A more specific reviewed driver/implementation contract might be stronger; none is available here. This does not prove the observed Intel driver is inaccurate or that every possible source/model fails the targets.

### Quantitative outcomes and validation

| Frozen analytical fixture | Uniform ideal corresponding-point radius (m) |
| --- | --- |
| Identity | 0 (ideal supplied transforms only) |
| Dyadic translation | 0.0000010925711858167269 |
| Simultaneous rotation/scale/translation perturbations | 0.000002925674414249692 |
| General affine example (not a physical rotation) | 0.000003068385263236231 |
| Archived geometry-minus | 0.0000000728199129039341 |
| Archived geometry-plus | 0.00000007282511918636374 |

The archived ideal discrepancies are about 0.072820/0.072825 micrometres; exact independent vertex calculations verify them. They coexist with D14-18's approximately 2 m nominal first-depth discrepancy and D14-19's approximately 0.119211 mm candidate wall-point error. These are distinct quantities; none replaces another. No threshold, geometry, pixel input or target was tuned. This is dependent archived geometry scoring, not independent calibration or a new reserved source trial. No certified 1 mm total depth or original point-placement budget is issued, and no component may spend the same full allowance twice.

**401 selected tests passed, one unchanged expensive RGB acquisition/proof campaign deselected, in 16.24 s.** Selection includes 22 new box cases, existing CPU/frustum/visibility/GL source audits, reference/capture/provider/rank/metric-consumer and map-replay checks. The initial focused sensor/visibility/box run passed 98 tests in 2.87 s. New exact grid checks cover 500 dependent rational local points; the corner convexity argument supplies the conditional uniform bound, not the finite sample count. No test failures in this continuation.

`box-transform-verification.json` independently recomputes exact maxima/archived vertices, checks outward radii, verifies all prior D14-18 image/XML/report digests, pins source/specification hashes and checks protected source identity. Only the conditional diagnostic budget source and its new tests change in code; production bridges/providers/session/seed/rank/clock/model/dependencies/obstacles/margins, prior GL audit and visibility sources remain unchanged.

Local-only artifacts under `outputs/exploration-planning/independent-evidence-14/`: `box-transform-test-02/` five reports with exact inputs/fractions, initial01 reports, `box-transform-unit-01.log`, `box-transform-regressions-02.log`, fresh surrounding GL/visibility regression outputs and `box-transform-verification.json`. Archived-box checks take 0.005604 s; actual finish timestamp is in the report. These local mathematical/check costs are not a source deadline. New analytical fixtures add no render/physics calls; surrounding tests retain existing unit-render/short-episode fixtures under synthetic test evidence. No physical trials or live exploration attempts; no exploration video required/missing.

### Completion evidence and concrete next source dependency

Original #14 criteria remain 2 checked/4 unchecked. Inventory/analytical criteria are refined, but genuine source/reference/calibration/pose/mount/capture/domain artifacts remain incomplete. Paired-world and fault/rank regressions are partial evidence, not delivery of a usable provider. #14 still blocks #12; #12 blocks #13; #9/#12/#13/#14 remain open. Actual-input attitude screens still miss 0.5 mrad, the seed remains uncertified and truth scoring-only.

The next missing evidence is an actual **selected-fragment correspondence and computation contract**, not another nominal box fit. It must connect the emitted primitive/mesh and frame to a real selected surface, bound modelview/projection/clipping/raster/resolve/readback error over the full declared domain, and bind the actual source/capture/configuration. This exact box subcomponent covers none of those remaining GPU operations by itself. It may be composed only after those envelopes exist; keep unsupported shapes/pixels/sources unavailable without silently narrowing production admission.

If the existing GL source lacks a reviewable numeric/correspondence envelope, the concrete alternative to specify under #14/#9 is an opt-in simulated sensor with inspectable arithmetic and an explicit supported-geometry/fault domain, returning sensor data rather than pose truth. That proposal still needs source/motion/capture/calibration evidence and cannot make the seed or absolute pose trusted. No new sensor, GPU assumption, operating-domain exclusion or risk contract is adopted in this continuation. #13 retains actual floor/free-space/map/body/future-motion obligations.

### Verified D14-20 publication

Published and read back exact [#14 ideal-box/source-contract field notes](https://github.com/ThePyProgrammer/argus/issues/14#issuecomment-7281590668), [#12 source-evidence dependency update](https://github.com/ThePyProgrammer/argus/issues/12#issuecomment-7281591327) and [#9 source design evidence](https://github.com/ThePyProgrammer/argus/issues/9#issuecomment-7281591977). Corrected only the source URL directory in the historical [D14-18 #14 comment](https://github.com/ThePyProgrammer/argus/issues/14#issuecomment-7269410194), preserving its criteria/results. Readback confirms original #9/#12/#13/#14 bodies/checklists/open states and native parent/blocking relationships unchanged; #14 retains 2 checked/4 unchecked criteria. Local-only `box-transform-publication-result.json` and `box-transform-historical-link-correction.json` retain exact saved notes/URL correction and verification. Initial credential-helper lookup timed out; the noninteractive retry succeeded. No issue closed, no formatting helpers created and no commits pushed. Concurrent provenance work remains untouched.

### Provenance workflow added during this continuation

The concurrent `AGENTS.md` update introduced catalogue/receipt checks before completion. Reviewed the existing explicit `sensor-budget` / `visibility-enclosure` entries, their assumptions/gaps, and explicit new-test ownership; recorded only those two reviewed source components against full revision `1f4dafa403dae96833b220d7619d563b44ef6c92` with the prescribed `--record-review ... --render` workflow. The new catalogue already includes the ideal-box and visibility algorithms and labels them conditional/offline, not independent research validation. The concurrent catalogue/tooling implementation remains separate uncommitted work.

The required `scripts/check_provenance.py --check` passes: 71 components, 546 files, 47 source records. The prescribed `python -m unittest tests.test_provenance -v` passes16 tests in0.273 s. These tool checks establish inventory/receipt consistency, not paper fidelity, source error bounds or successful exploration; they are separate from the401 algorithm regression cases. Local logs are `box-transform-provenance-review.log`, `box-transform-provenance-check.log` and `box-transform-provenance-tests.log` under the existing issue14 artifact root. Source and mathematical results remain unchanged.

## D14-21: existing-renderer feasibility decision

The [bounded review](exploration-renderer-feasibility.md) supersedes the premature recommendation to create another depth backend. At start `1a326d0`, criteria `91d44ef`, the existing renderer's useful deterministic point bound is **not established by the available source evidence, not proved impossible**. MuJoCo depth remains in place; no replacement sensor is required or selected. The review defines the selected sensing surface, separates collision-use obligations, inventories actual representations and records every error term/domain/premise. More-specific API rules do not permit inferring identical depth samples or zero resolve error merely from disabled multisampling. Numeric checks retain exact sufficient-budget thresholds and distinguish failure of an allocation from measured error or implementation impossibility. No runtime, target, admission, risk, rank, seed, obstacle, margin or clock changes. Original #14/#12/#13/#9 remain open; no original completion criterion is cleared by this review.

The completed review is published and read back in [#14](https://github.com/ThePyProgrammer/argus/issues/14#issuecomment-7289285999), [#12](https://github.com/ThePyProgrammer/argus/issues/12#issuecomment-7289286703) and [#9](https://github.com/ThePyProgrammer/argus/issues/9#issuecomment-7289287328). The source correspondence/numerical/representation/domain bundle remains the operational blocker. Provenance checks pass, including 16 checker tests; the existing 401-test algorithm result remains historical, with no new live/render/physics attempt. Local-only verification and saved publication records are under `renderer-feasibility-01/` in the existing issue14 artifact root. Original bodies/checklists/open states and native dependencies are preserved; no issue closed or commits pushed.

## D14-22 / E22: approved empirical simulator direction

The user approved pursuing the empirical option after D14-21. The [empirical contract](exploration-empirical-evidence-contract.md) explicitly changes the intended evidence basis: finite declared-case performance with honest limitations, not a claimed deterministic full-GPU certificate. This is not retrospective satisfaction of the former contract, a replacement depth backend or automatic motion permission. Frozen criteria `bcd6616`, implementation `6201942`.

The first campaign compares default 28/16 and predeclared dense 112/64 sphere tessellation with identical other XML inputs. Default passes 9/10 development cases but the large analytic sphere has 8.431858 mm surface-consistency error. Dense passes 10/10, with that sphere 0.528832 mm; the development-selected dense profile then passes all 12 reserved cases (worst 0.686264 mm) under the unchanged phase-one 2.1002 mm surface /1 mm frontal-axial limits. No boundary trimming, threshold widening or post-reserved profile selection occurred. All32 depth/XML pairs remain local with independent full-pixel verification; shared fixtures/pixels do not become independent trials or confidence claims.

The new empirical scorer is unregistered and the strict consumer refuses its results. New source fixtures have no physics/live attempt or required video; 380 surrounding tests and 16 provenance checker tests pass. The selected quality profile remains a unit-fixture candidate, with actual geometry/camera-domain coverage, source/capture binding, independently referenced pose/mount/association and #13 physical map/future-motion composition still required before an empirical provider or navigation. The seed stays uncertified and rank loss permanent. Original issue problems/checklists and known failures remain preserved; #14 still blocks #12.

The empirical direction and measured outcomes are published/read back under [#9](https://github.com/ThePyProgrammer/argus/issues/9#issuecomment-7290149455), [#14](https://github.com/ThePyProgrammer/argus/issues/14#issuecomment-7290150056) and [#12](https://github.com/ThePyProgrammer/argus/issues/12#issuecomment-7290150918). The change is explicit rather than a retroactive claim of deterministic success. Original bodies/checklists/open states and native dependencies are preserved, with no issue closed or production settings changed. Exact notes and all source artifacts remain in the local E22 campaign directory; implementation commits remain unpushed.
