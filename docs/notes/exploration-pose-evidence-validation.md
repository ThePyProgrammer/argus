# Absolute pose/sensor evidence investigation — Issue #12

November 28, 2026. Starting revision `ea5b70e` (the successor to `a842242`
changes issue-resolution documentation only). No tracked or visible untracked
changes before editing; Git warns about inaccessible ignored pytest directories.
Read current GitHub #9/#12/#13 bodies, comments and native relationships:
#12 blocks #13; both are open children of #9. No comments existed at inspection.

## Frozen investigation criteria

Committed before new analytical, replay, regression, or live outcomes. These
criteria scope this investigation; they do not replace #12's operational
completion checklist or #9's useful-motion integration gate.

1. Preserve deterministic paired-input fixtures for initial translation and
   attitude ambiguity, unknown depth scale and offset, intrinsic and mounting
   errors, repeated-geometry correspondence ambiguity, frozen observations,
   weak geometry, accumulated drift, and correlated observations. Exact
   ambiguities must agree to at most `1e-6 m` in generated depth (or `1e-12`
   for double-precision algebra), while hypotheses for pose/point placement
   differ by at least `0.01 m` or `0.01 rad`. State each fixture's assumptions.
   For real full-rank frozen/repeated/scale registrations require rank 6,
   fitness > 0.99 and residual < `1e-6 m`; a plane must remain rank deficient.
   These are counterexamples, not estimates of failure prevalence.
2. Derive what depth ICP can establish under bounded sensor error, a justified
   starting reference, correct association, and bounded nonlinear remainder.
   Identify which assumptions current inputs cannot check. Do not claim a
   confidence level without a calibrated joint distribution or a certificate
   from fitness, rank, residuals, or observed maxima. Use worst-case addition
   for dependent bounded increments; explicitly exhibit common bias that
   does not decrease with repeated samples.
3. Implement a typed production evidence interface for pose and sensor evidence
   with units, observation/reference timestamps, seed provenance, reset identity,
   explicit unavailable/invalid states and missing assumptions. Keep ownership
   of historical map allowances in #13; publish no invented zero map history.
   With present inputs, all metric bounds remain unavailable, even at seed.
   Rejections retain the accepted reference; a good later match cannot repair
   rank loss or missing absolute evidence. Malformed/backward times must not
   produce valid evidence or non-JSON numbers. Never pass simulator truth into
   the provider. Existing simulator-assisted seed behavior is unchanged.
4. Test pipeline/provider/consumer behavior and existing permanent rank-loss,
   reference retention, per-robot independence and observer neutrality. No
   margin, geometry, floor/obstacle, controller or registration-threshold changes.
   The adapter to the existing map consumer stays unavailable; compatible
   *certified* provider-to-ledger integration remains a #12/#13 deliverable.
5. Offline, compare the preserved connected-101, clutter-101 and clutter-102
   rank-only and all-stop baselines. Hash archives; report evidence availability,
   missing-input limitations, runtime and empirical translation/attitude/range
   diagnostics. Reserve connected-102 and clutter-103 archives if available,
   before reading their diagnostic results. Do not fit a bound or count dependent
   scans as independent calibration trials. If unavailable, report missing
   reserved evidence. An unavailable provider has no bound to test for
   exceedances: report `not applicable`, never zero exceedances or calibration.
6. No live run is required to establish these ambiguities. If production output
   changes, run the unchanged-parameter connected_rooms/101/5 s,
   cluttered_room/101/16 s, cluttered_room/102/16 s matrix through
   `scripts/validate_exploration.py`, each in a new directory with scan recording.
   Expected outcome: missing evidence, 0.00 s, no admitted navigation map and no
   useful progress. Verify every coverage video and compare actual durations,
   coverage costs, contacts/falls and initial states to preserved baselines.
   All-stop outcomes cannot complete #12 or demonstrate moving-robot safety.
7. Record a concrete independent-evidence follow-up, checking existing issues
   first. Update #12 with partial field notes, checklist evidence and remaining
   blockers; keep #12/#9 open. Do not select or install a new sensor/backend in
   this investigation.

## Evidence ownership and operating domain

The present backend consumes sequential metric-looking axial depth images,
nominal pinhole intrinsics and optional fixed body/camera mounting. Its initial
pose is simulator assisted, without an error certificate. It has no trusted
live pose, certified noise/bias envelope, observation freshness attestation,
association uniqueness proof, or initial-reference uncertainty certificate.
The investigated model assumes rigid static surfaces and synchronized frames;
the current interface does not establish those assumptions either.

Pose/sensor evidence owns absolute camera translation (3D Euclidean metres),
attitude (SO(3) geodesic radians), and measured-point error (3D metres in camera
coordinates, including intrinsics). Body mounting uncertainty is a separate
missing assumption; a camera-pose bound cannot silently certify body pose.
All accepted increments and the starting reference must be covered. A reset
creates a new localization lifecycle, not permission to reuse an old map.
#13 owns prior/imported maps, admitted floor/obstacle/trajectory history, and
body/motion propagation. #9 owns the risk policy and combined integration;
#11 owns broader calibration/evaluation. The existing flat map certificate
cannot be populated from current depth-only evidence.

Evidence classes are distinct: empirical measurements describe recorded cases;
probabilistic statements need a declared joint model, confidence and operating
domain; certified upper bounds need a derivation and checked assumptions.
Unavailable/invalid evidence belongs to none of these accuracy classes.

## Feasibility and conditional derivation

Depth-only ICP can estimate a relative rigid transform and report the numerical
support of its local equations. This implementation minimizes point-to-plane
residuals after nearest-neighbor matching. Its reported RMSE is final
nearest-neighbor Euclidean distance, which is also not absolute accuracy.
The following derivations are conditional mathematics, **not implemented
certificates**. Current inputs cannot establish their premises.

For fixed correct correspondences, known normals, and a bounded neighborhood,
write the local linearized model as `b = A x_true + e`, where
`x = [L * rotation_vector_rad, translation_m]` and `L` is an explicit positive
length scale in metres. Scale the rotational columns of the actual Jacobian
`[cross(p-origin,n), n]` by `1/L`. If `A` has full column rank and the **total**
error, including sensor/calibration error, normal error and nonlinear remainder,
satisfies `||e||_2 <= E`, then the least-squares solution obeys
`||x_hat-x_true||_2 <= E / sigma_min(A)`. With per-row error `eta_i`, one may
use `E = sqrt(sum(eta_i^2))` without assuming independence. This is a norm
inequality, not statistical square-root averaging. Residual size cannot supply
the missing `eta_i`: a systematic error can lie in the columns of `A` and
produce a wrong solution with zero residual. Numerical rank uses mixed-unit
columns today; its threshold is not a metric bound either.

A local inverse does not exclude another association basin. One defensible
route would bound the **entire** set of nonlinear transforms consistent with
all independently bounded observations and a justified prior domain. Only if
that feasible set is globally enclosed could a relative translation/attitude
envelope be issued. Correct correspondences, scene rigidity, a bounded
remainder and an independent domain/unique-association argument are absent.
Our repeated-room example shows why a full-rank local solution is insufficient.
Changing the solver or adding a Hessian inverse does not supply those premises.

For already justified absolute bounds `(t,a)` and relative bounds `(d,b)`,
compose `T_new = T_old * Delta`. Let `u_hat` be the estimated relative
translation expressed in the previous camera frame. Triangle inequality gives:

```text
t_new <= t + d + 2*||u_hat||*sin(a/2)
a_new <= min(pi, a+b)
```

This includes the starting reference and does not assume independent
increments. Per-step uncertainty includes both current and reference sensor
errors and calibration bias; reusing a reference does not make them independent.
With missing seed or increment bounds, composition remains unavailable, not
zero. Upon rejected registration, the reference timestamp is retained; the
current physical pose additionally needs a displacement/attitude bound since
that reference. Holding an estimate is not evidence of physical immobility.
Accepted rank loss remains permanently disabling even if later matches are
full rank. Current provider counts accepted increments but performs no numerical
error propagation because there are no justified operands.

For axial depth `z` and calibrated ray `q`, a camera point is `p=z*q`. Given
independently established `|z-z_hat|<=eps_z` and `||q-q_hat||<=eps_q`,

```text
||p-p_hat|| <= eps_z*||q_hat|| + (abs(z_hat)+eps_z)*eps_q
```

Depth scale/offset/noise, intrinsics, quantization and preprocessing semantics
must establish these envelopes over the actual range, pixels and operating
conditions. A depth value labelled metres is not calibration evidence. The
scaled-room and biased-wall fixtures preserve depth inputs while moving the
physical points; the focal/principal-point fixtures preserve a uniform wall's
axial depth while changing lateral point placement. They demonstrate possible
ambiguities, not measured defects in MuJoCo's nominal calibration.

Mounting also needs a bound for body navigation: if the inverse mount's nominal
translation is `c_hat` with error `eps_c`, the body-origin allowance is at most
`t + 2*||c_hat||*sin(a/2) + eps_c`; body attitude adds the inverse mount's angular
error, capped at pi. A pose-only camera certificate cannot certify this term.
#13 must account for it, map history and future physical motion separately.

The current rigid point-placement inequality remains valid conditional on its
inputs: `t + 2*r*sin(a/2) + measurement_error`. Adding map and current-pose
allowances is conservative even when their errors are correlated; subtracting
them would need joint relative-error evidence. A world gauge alone can cancel
in same-frame relative geometry, so the gauge examples do **not** prove unsafe
relative clearance. Scale, association and calibration ambiguities remain;
the currently required contract is explicitly absolute. Any change of that
contract belongs to #9, not a relabelled certificate here.

With a calibrated joint distribution one could instead describe a probability
of coverage conditional on a declared domain and confidence. Finite observed
maxima or many overlapping pixels/scans are not such a distribution. Covariance
is not a deterministic enclosure. No probabilistic or empirical uncertainty
estimate is produced in this implementation. For context, the primary research
[Brossard et al.](https://arxiv.org/html/1909.05722v1) explicitly treats prior
initialization uncertainty, wrong convergence and sensor bias in ICP covariance;
this supports investigating those assumptions, not certifying this backend.

## Reproducible ambiguity fixtures

Run without a simulator, into a new output file:

```powershell
$env:OMP_NUM_THREADS = '1'
.venv/Scripts/python.exe scripts/pose_evidence_counterexamples.py --output NEW_REPORT.json
```

`scripts/pose_evidence_counterexamples.py` contains deterministic box ray
intersection, paired-world algebra and actual production ICP invocations.
The small fixture parameters are code, not random samples. The nominal seed
and calibration delivered to the backend agree between each paired world;
alternative physical values are offline labels only. Identical measured input
has identical solver output. For frozen packets, physical motion is concealed
by the explicitly allowed sensor fault; for repeated rooms, the ambiguity is
at discrete capture times without an independent displacement prior. The
6 m example does not establish a feasible 0.1 s robot maneuver.

The correlated-chain example composes prescribed biased rigid increments; it
does not assert that the actual solver emits them. It exhibits linear drift
from common bias, separately from the empirical archived drift. The repeated
measurements example averages 100 identical biased samples: the bias persists.
No test here estimates how often any counterexample occurs in deployment.

`counterexamples-02.json` records 13 fixtures. Paired box depths agree within
`8.9e-16 m` (the exact measured maximum is in the JSON); full-rank stationary
registration has fitness 1 and RMSE 0. The full-rank coherent linear-bias
example has condition number 2.618 and residual `5.6e-17`, yet a 0.1 m wrong
translation. One hundred prescribed 1 mm / 1 mrad common-bias increments
compose to 0.1 m / 0.1 rad error, not a square-root reduction. The planar cases
remain rank three. No new runtime cause is inferred from these constructions.

For any two hypotheses producing the same available inputs with true
translations separated by `D`, one estimate must be wrong by at least `D/2`
in one hypothesis (triangle inequality). Unbounded reference/scale or room
ambiguity defeats any finite universally justified translation envelope from
those inputs alone. Rotation always has the trivial SO(3) bound pi; it does
not supply the missing translation/measurement evidence or a useful clearance
budget. This is an impossibility result for the declared input assumptions,
not a claim that calibrated depth with a justified prior can never localize.

## Production interface and limits

`src/slam/uncertainty.py` adds immutable `PoseSensorEvidence` and
`DepthOnlyEvidenceProvider`. The provider accepts only observation time,
acceptance/seed flags and numerical-support state; it cannot read truth, poses,
map contents, fitness, residuals or calibration labels. It records a stable
localization lifecycle ID, accepted reference time, accepted increment count,
simulator-assisted seed provenance, missing assumptions and permanent history
loss. Invalid/non-increasing times latch an invalid lifecycle; serialized
timestamps are finite or null. Reset creates a distinct identity. These IDs
identify localization lifecycles, not external certified coordinate frames.

`SLAMPipeline._update_pose_support()` publishes `pose_sensor_uncertainty`
separately from numerical support and the existing `pose_map_uncertainty`.
The latter is an **unavailable-only compatibility adapter**, retaining null
map history. It is not a completed certified provider-to-ledger integration.
Consumer refusal and the original rank-loss insertion latch remain intact.
The legacy consumer returns `pose_uncertainty_unavailable` for this adapter,
even when provider diagnostics explain an invalid lifecycle more specifically.
Neither this provider nor an investigation report completes the operational
deliverable in #12. #13 still needs justified real evidence and map ownership.

## Frozen archive replay results

`outputs/exploration-planning/pose-evidence/preserved-audit-02.json` hashes
diagnoses/manifests and verifies each scan chunk through `read_scans()`.
All **6,944 scans / 92,503,497 points** from the three preserved rank-only
attempts reproduce the previous audit's every per-frame value and maxima
exactly. There are **7,400 recorded robot decisions**, including A's diagnostics
after insertion stops, all with unavailable provider evidence. The three
all-stop baselines contain six observed seed decisions and zero archived scans;
all six also report unavailable. The audit explicitly includes observed robots
when no scan was admitted; its first prototype omitted those empty archives,
which a regression now covers. `preserved-audit-01.json` is retained.

The predeclared reserved archive connected-102 exists at
`pose-map-diagnosis/scans-connected-s102-h10-01`: **2,000 scans / 26,510,511
points**, 2,000 unavailable decisions. It predates the rank-support contract;
the audit labels that missing field rather than reconstructing a recorded
latch. No clutter-103 archive is available. Connected-102 was previously
published development data and is reserved only for this change's evaluation,
**not globally unseen held-out calibration**. Nothing was fitted on either set.

| Diagnostic case | A translation max (mm) | A attitude max (rad) | A placement max (mm) | A camera + history max (mm) |
| --- | ---: | ---: | ---: | ---: |
| Connected 101 | 5.295 | 0.002955 | 26.033 | 41.169 |
| Clutter 101 | 4.062 | 0.004370 | 39.575 | 52.536 |
| Clutter 102, admitted scans only | 7.674 | 0.003527 | 14.115 | 50.501 |
| Reserved-for-this-change connected 102 | 9.581 | 0.006041 | 50.269 | 74.164 |

These are empirical truth-based measurements, not accuracy predictions or
certified bounds. The historical column omits additional mount/motion/sensor
terms as in the original audit. All observations share calibration, reference
and overlapping geometry; scan/point counts are not independent trials.
Raw depth, independent capture attestation and calibration envelopes are not
in the archive. This replays evidence **availability from recorded decisions**,
not a new raw-depth estimator run. No bound exists to evaluate exceedances or
calibrate confidence: both are not applicable, never zero exceedances.

The final seven-attempt audit takes 27.806 s wall time on this machine;
the constant-state provider replay takes 0.0174 s total. These development
measurements exclude live solver/renderer cost and do not establish a runtime
limit. The provider retains only scalar lifecycle state; the offline report
retains per-frame diagnostics, as before. Logs and JSON are local ignored
artifacts under `outputs/exploration-planning/pose-evidence/`.

## Fresh live permission regression

All three attempts use committed revision **`68605d3`**, `OMP_NUM_THREADS=1`,
unchanged runtime sources through video verification, scan recording and the
frozen horizons. `completion-audit.json` verifies source/diagnosis hashes,
decodes every video frame, checks recorded coverage, and compares the preserved
baselines. No simulation or video export failed and no video is missing.

| Attempt / verified top view | Actual / requested s | Initial = final coverage | Gain pp | Foregone pp vs rank-only endpoint |
| --- | --- | ---: | ---: | ---: |
| [Connected 101](../../outputs/exploration-planning/pose-evidence/connected-s101-live-01/top-view.mp4) | 0.00 / 5.00 | 58.2179% | 0 | 13.2902 |
| [Clutter 101](../../outputs/exploration-planning/pose-evidence/clutter-s101-live-01/top-view.mp4) | 0.00 / 16.00 | 14.6569% | 0 | 8.9869 |
| [Clutter 102](../../outputs/exploration-planning/pose-evidence/clutter-s102-live-01/top-view.mp4) | 0.00 / 16.00 | 37.7288% | 0 | 41.0131 |

Both robots fail with `pose_uncertainty_unavailable` at the seed decision.
Numerical seed support remains available, pose/sensor and map metric evidence
remain unavailable. Occupied points, observed floor, trajectory free cells and
scan archives remain empty. There are no floor-filter calls. The initial body
states, all command/body records and full measured coverage records **exactly
match the all-stop baselines**; initial states/configurations also match the
moving rank-only baselines. There is no positive-length trajectory to compare.

Useful translation, contacts, falls and measured physics steps are all zero.
The existing 0.4 s startup settling is before episode time zero. Episode wall
costs are about 2.6–3.3 s; peak process RSS is about 1.15 GB (process lifetime,
not the provider's incremental memory). Rendering/export is additional wall
cost. Final report `normalized_auc` values are 0.5821794, 0.1465686 and
0.3772883: the evaluator's zero-duration convention reproduces the initial
coverage, not a positive-duration exploration integral. Endpoints compared
against the moving runs have unequal actual durations; coverage foregone is
a mobility cost, not a measured tracking improvement.

Each video decodes as 101 frames at 1600×900, with 4.04 s encoded duration,
one verified body sample and zero replay error. The held image shows recorded
initial coverage at **0.00 s of simulation**. All 303 decoded frames and video
SHA-256 values are recorded in the local completion audit. These artifacts
verify conservative containment only. They do not establish moving/stopping
safety, successful exploration, an absolute error model, or completion of #12/#9.

Reproduce into unused directories only:

```powershell
$env:OMP_NUM_THREADS = '1'
.venv/Scripts/python.exe -u scripts/validate_exploration.py --scenario connected_rooms --seed 101 --horizon 5 --record-scans --output NEW_CONNECTED
.venv/Scripts/python.exe -u scripts/validate_exploration.py --scenario cluttered_room --seed 101 --horizon 16 --record-scans --output NEW_CLUTTER_101
.venv/Scripts/python.exe -u scripts/validate_exploration.py --scenario cluttered_room --seed 102 --horizon 16 --record-scans --output NEW_CLUTTER_102
```

## Remaining operational blocker and proposed follow-up

The correctly selected broad regression passes **787 tests in 390.81 s**:
SLAM, exploration and control, excluding `tests/slam/test_subprocess_bridge.py`
for the known unsupported Windows IPC transport. It includes the new evidence
and audit tests, original rank-loss behavior, consumer/map-history checks and
real-episode recording neutrality. No failures or skips occur in this run.
`regression-02.log` preserves the result. An earlier focused run passes 100
tests in 29.14 s (`focused-02.log`). The initial 58-test run passes in 5.24 s
with a cache-directory access warning. The first broad invocation encountered
filesystem setup errors and mistakenly included the IPC module; it was
interrupted, not green. `regression-01.log` is retained. The corrected rerun
used usable temporary-directory access and the exact excluded module. Unit
test simulator invocations are not additional live attempts under AGENTS.md.

Finite useful absolute pose/sensor envelopes cannot be justified from the
current inputs under the demonstrated ambiguities. At minimum the required
bundle must establish metric depth/intrinsic/mount calibration and bias/fault
envelopes, independently bounded initial position/attitude, trustworthy capture
time/scene assumptions, and a globally justified association or motion domain
excluding look-alike places. Bounded relative errors must then be composed
through the full chain including shared bias. No single new sensor is asserted
to supply all of this. Alternative relative/joint-clearance policies require
an explicit #9 contract decision; they are not implemented here.

All existing issues were checked: #9/#12/#13 cover integration/provider/history,
#10 classification, #11 evaluation; none separately owns acquiring the missing
independent evidence. A concrete child of #12 is documented in
[the independent-evidence plan](exploration-independent-evidence-plan.md).
It scopes evidence acquisition/validation before choosing hardware or a backend.
Publication was initially rejected by automatic approval review; the user then
explicitly approved the prepared public text and relationship changes.
Published and verified [#14](https://github.com/ThePyProgrammer/argus/issues/14)
as a native child and blocker of #12. The
[#12 partial field-note/checklist update](https://github.com/ThePyProgrammer/argus/issues/12)
is saved and verified: five of eight original criteria are checked, including
the blocking-evidence/follow-up record. Operational bounds, calibration and
certified provider-to-map integration remain incomplete. The original problem,
plan and all criterion wording are preserved. #9/#12/#13/#14 remain open;
existing #9 parent links and #12-to-#13 dependency were verified intact.
Publication snapshots and `publication-result.json` are local artifacts under
`outputs/exploration-planning/pose-evidence/`. Implementation commits remain
local, unpushed. This documentation-only publication reruns no live validation.

No parent acceptance criteria are narrowed. The operational provider,
certificate-to-ledger handoff, positive-motion case and justified accuracy
calibration remain incomplete. #13 still depends on #12; #9 retains its useful
nonzero-navigation integration gate and #11 retains wider evaluation.
