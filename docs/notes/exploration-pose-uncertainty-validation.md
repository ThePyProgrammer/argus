# Pose/map uncertainty consumer — Issue #9 follow-up

November 28, 2026. Starting revision: `2e7e498`; working tree clean before
editing (Git reported two inaccessible ignored output/cache directories).

## Frozen acceptance criteria (before fresh live testing)

The numerical rank-loss protection remains unchanged. This follow-up closes
the consumer's permission gap when full-rank registration lacks metric evidence;
it does not claim to produce a calibrated ICP error model or complete Issue #9.

1. Require explicit absolute 3D camera translation and attitude upper bounds,
   including initial-frame and accumulated pose-chain error. Evidence must name
   its frame/lifecycle, cover the current observation, and distinguish certified
   upper bounds from empirical estimates. Missing, stale, malformed, empirical,
   or incremental-only evidence must stop navigation and withhold occupancy and
   floor insertion. ICP currently has no such certificate, including at seed.
2. Use the rigid-placement inequality `translation + 2*range*sin(attitude/2)`.
   Measure range from the estimated camera origin over every supplied point,
   including floor points. Keep the worst admitted placement allowance for the
   accumulated map; lower later error, dropped points, a new waypoint, or a
   backend reset must not erase history. Include camera-to-body offset and the
   projected stopping path when budgeting current navigation error.
3. Current navigation uncertainty plus historical/prospective map uncertainty
   must fit within the existing 0.05 m planning margin. Never reduce geometry,
   obstacle contents, raster allowances, drift reserve, or other margins. This
   is conditional on the evidence provider's certificate and the existing motion
   model; it does not certify sensor completeness, floor labels, or actuation.
4. Regression tests must demonstrate full-rank/good-fitness wrong alignment,
   translation and attitude separately, range amplification, retained history,
   malformed evidence, frame changes, per-robot independence, execution previews,
   stopping-path budgeting, and unchanged permanent rank-loss behavior. Preserve
   observer neutrality using actual simulator episodes in unit tests.
5. Audit preserved `pose-support` connected-101, clutter-101, and clutter-102
   observations offline. Report translation, attitude, range, actual point error,
   and historical maximum separately. Diagnostic truth may measure error only;
   no live consumer may read it. Observed extrema are empirical, not certified
   bounds, and the development seeds are not held-out calibration.
6. With unchanged parameters run fresh `validate_exploration.py` attempts:
   connected_rooms/101/5 s, cluttered_room/101/16 s, cluttered_room/102/16 s,
   each recording scans into a new directory. ICP's absent certificate is
   expected to cause an early explicit failure with zero motion and no consumer
   map insertion. Report actual end times, recorded coverage, contacts, falls,
   and costs against the corresponding preserved `pose-support/*-live-01`
   baselines. An early stop is a permission-gate pass and a mobility failure,
   never a successful exploration or horizon comparison.
7. Preserve every attempt and verify its top-view video, including failures.
   Record test failures and limitations without retuning after live results.

## Investigation

`surface_odometry.py` truncates singular directions at a relative numerical
threshold and uses nearest-neighbor point-to-plane least squares. Neither rank
nor nearest-neighbor fitness bounds correspondence bias, depth/calibration bias,
initial reference error, or accumulated rigid-transform error. Its RMSE is a
nearest-neighbor residual, not absolute 3D pose error. It has no calibrated noise
or bias model from which to certify an absolute bound. Treating a Hessian inverse
or a residual as a certified covariance would require additional assumptions.

The preserved pose-support report already measures clutter-101 A's 3.266 mm
planar error, 5.415 mm vertical error, 0.25040 degree attitude error, and
39.575 mm inserted-point error. Connected-101 A has only 3.154 mm planar
error but 26.033 mm retained-point placement error. A planar-only pose gate
misses height, attitude, and observation range. Independently adding each
historical maximum is conservative; cancellation and correlation cannot be
assumed. A low current residual cannot relocate an older accumulated obstacle.

## Implemented consumer

Runtime `4949248` preserves `icp_observability_chain_v1` and adds an independent
`absolute_pose_map_upper_bound_v1` consumer check. Bounds must explicitly declare
`certified_upper_bound`, complete absolute camera-chain/map scope, the current
observation timestamp, and a stable frame/lifecycle identifier. The translation
and attitude bounds include seed/calibration/chain error; a separate mandatory
`point_measurement_bound_m` covers measured-point error. A provider must justify
these bounds and their assumptions externally: validating the declaration does
not prove the certificate. No current backend supplies one. ICP explicitly
reports unavailable bounds, including at its simulator-assisted initial seed.

Insertion adds measurement error to the rigid-placement inequality. The consumer
keeps the maximum of the previous allowance, provider history allowance, current
point-placement allowance, and body-origin allowance for trajectory free space.
It commits this history only after admission, including frames with only
trajectory evidence. A new frame identifier permanently invalidates that map
lifecycle. The execution guard also budgets camera offset and maximum projected
path distance, keeping the real observation anchor in hypothetical forecasts.
Nothing converts fitness, rank, or observed development extrema into a bound.

Missing or invalid metric evidence produces explicit failed navigation; scans,
floor filtering, and trajectory free-space insertion are withheld. The raw ICP
global cloud remains a diagnostic map subject to the unchanged rank-loss gate;
it does not populate the exploration consumer map. This implementation does not
certify arbitrary-drift safety, sensor completeness, floor labels, or actuation.
An evidence-producing backend and its calibration remain open work. Other
backends retain their previous behavior and are outside this ICP-specific scope.

## Preserved-baseline empirical audit

`scripts/audit_pose_uncertainty.py` checked all **6,944 archived scans** and
**92,503,497 points**, verifying archive hashes. It computes 3D camera translation,
geodesic attitude, maximum camera-relative observation range, actual paired
placement error, and a running maximum of the diagnostic pose-induced envelope.
The following are separate observed maxima; they need not occur on one frame.
The final column is the maximum of current camera translation plus the running
historical envelope. It excludes additional mount/stopping-path and measurement
allowances, so it is only a partial diagnostic budget. All figures use truth
offline and are **empirical measurements, not certified live bounds**.

| Case / robot | Camera translation mm | Attitude degrees | Range m | Attitude/range term mm | Actual point error mm | Camera + history mm |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| Connected 101 A | 5.295 | 0.16930 | 10.443 | 30.589 | 26.033 | 41.169 |
| Connected 101 B | 2.486 | 0.08668 | 8.487 | 11.483 | 10.197 | 16.456 |
| Clutter 101 A | 4.062 | 0.25040 | 10.606 | 44.706 | 39.575 | 52.536 |
| Clutter 101 B | 0.060 | 0.00163 | 5.783 | 0.164 | 0.142 | 0.271 |
| Clutter 102 A | 7.674 | 0.20211 | 10.606 | 36.922 | 14.115 | 50.501 |
| Clutter 102 B | 5.523 | 0.15267 | 8.894 | 18.289 | 11.175 | 29.248 |

Clutter-101 A exceeds 50 mm on this partial diagnostic sum for 11 scans,
starting at 15.89 s; clutter-102 A exceeds it on 23 supported scans, starting
at 10.95 s, before rank loss at 11.44 s. This does not mean actual clearance
was breached or that those times could be detected from live ICP metrics.
Clutter-101 and connected-101 retain full rank throughout their admitted scans.
Observation range can exceed the 10 m axial depth limit because it is a 3D norm.
No criterion or clearance parameter was selected from these observed outcomes.

The full per-frame report is
`outputs/exploration-planning/pose-uncertainty/preserved-empirical-audit-final.json`.
Reproduce with the three preserved `pose-support/*-live-01` directories and a
new `--output` path. This audit scores all inserted samples at insertion;
the previous note's retained-map replay remains the distinct retained-map
measurement. The conservative history maximum deliberately does not assume
removed old points can lower uncertainty.

## Regression evidence

The first focused selection passed 102 tests (129.17 s). Its earlier prototype
run had 77 passes and one fixture failure: a hypothetical 1 m pose jump hit the
existing velocity guard before reaching the intended uncertainty assertion.
Correcting the fixture retained that guard. The final focused selection passes
**73 tests in 3.38 s**, including the real full-rank solver accepting a frozen
biased depth observation with fitness above 0.99, residual below 1 micrometre,
and over 0.19 m absolute pose error. Numerical support remains observable while
metric evidence is explicitly unavailable.

Tests also cover 3D translation, attitude/range amplification, sensor allowance,
history across new goals, frame changes, malformed/empirical/stale bounds,
per-robot independence, stopping-path extent, forecast isolation, withheld
trajectory insertion, and the original persistent rank-loss tests. Real episode
tests preserve exact command/body equality both for the production-default
early stop and for motion conditional on clearly labeled synthetic certificates.
Synthetic certificates are test inputs, never calibration or a production mode.

The zero-duration video regression passes **21 tests in 2.60 s**. Before fresh
live testing, video validation was extended to accept a single measured state
with a terminal stop record, replay that state, and render its recorded coverage
without dividing the coverage chart by zero or inventing elapsed time.

`video-regression-01/02.log` preserve sandbox temporary-directory errors
(14 passes / 7 setup errors each); `video-regression-03.log` is the passing run
with usable filesystem access. The first broad run was interrupted after the
same inaccessible pytest-directory issue; `regression-01.log` is preserved.
The broad rerun reports **1,299 passed, 7 skipped, 1 failed in 358.90 s**
(`regression-02.log`). The sole failure was the former CLI integration expectation
that uncertified ICP observations must grow the consumer map. It now checks
that the diagnostic global cloud exists while occupancy, floor, and trajectory
maps remain empty. Review also found that the standalone `run()` postponed
explicit failures until the 50-frame frontier warmup and could report
`max_steps`. Commit `fdd58b6` makes explicit failed navigation terminate before
another physics step; the warmup still applies to ordinary frontier exhaustion.

The corrected CLI tests plus exploration-loop, bounded-recovery, pose-support,
and metric-uncertainty tests pass **95 tests in 13.84 s**
(`loop-followup-01.log`). All 1,300 non-skipped cases in the broad selection have
passing evidence across the broad/follow-up invocations; this is not a claim
that the original broad invocation was green or rerun in full after the
standalone-loop correction. Windows ZeroMQ subprocess tests are excluded, as
in the preceding validation. All logs are in the `pose-uncertainty` output root.

## Frozen live matrix

All three attempts use committed runtime **`fdd58b6`**, `OMP_NUM_THREADS=1`,
scan recording, and unchanged exploration/clearance parameters. Each wrapper
reports `complete`; there are no missing attempts or videos. Each robot fails
with `pose_uncertainty_unavailable` on the initial seed decision, before a
physics interval. This is the frozen permission-gate outcome and a complete
failure to perform additional exploration, not a successful horizon run.

| Attempt / verified video | Actual / requested time | Initial = final coverage | Prior rank-only endpoint | Foregone coverage pp |
| --- | --- | ---: | ---: | ---: |
| [Connected 101](../../outputs/exploration-planning/pose-uncertainty/connected-s101-live-01/top-view.mp4) | 0.00 / 5.00 s | 58.2179% | 71.5081% at 5.00 s | 13.2902 |
| [Clutter 101](../../outputs/exploration-planning/pose-uncertainty/clutter-s101-live-01/top-view.mp4) | 0.00 / 16.00 s | 14.6569% | 23.6438% at 16.00 s | 8.9869 |
| [Clutter 102](../../outputs/exploration-planning/pose-uncertainty/clutter-s102-live-01/top-view.mp4) | 0.00 / 16.00 s | 37.7288% | 78.7418% at 16.00 s | 41.0131 |

The endpoint costs compare unequal actual durations and show the exploration
foregone by refusing unbounded motion. They do not estimate a same-duration
tracking improvement. Initial measured coverage and body states exactly match
the corresponding preserved `pose-support/*-live-01` baselines. There is no
positive-length command/body trace to compare after the initial decision.
Coverage comes from the independent depth/reference evaluator; no navigation
map insertion is needed to measure the initial field of view.

All commands are terminal stops; both consumer maps have zero occupied points,
zero observed floor samples, and zero trajectory-derived free cells. All three
scan archives are complete and empty, with no floor-filter calls. The raw seed
remains numerically supported, demonstrating that the new metric requirement is
independent of the original rank gate. The already supplied initial pose is not
relabelled as a complete metric certificate for depth, mounting, and the map.

There are zero recorded contact episodes and zero falls, with **zero measured
physics steps**. The bridge's existing 0.4 s startup settling precedes the
episode time origin. These outcomes supply no moving/stopping/long-horizon
safety or accuracy evidence. The historical rank-only runs and analytical
regressions remain the separate evidence for permanent rank-loss behavior.

Each video verifies its one recorded body state with zero replay error, then
holds the initial/final view for readability: 101 frames / 4.04 s of encoded
video represent **0.00 s of simulation**, not invented motion. The completion
audit decodes all 303 video frames, checks resolution, diagnosis hashes,
duration, coverage, complete empty archives, unchanged runtime source hashes,
and exact initial-state/configuration equality with the preserved baselines.
It records MP4 SHA-256 values in
`outputs/exploration-planning/pose-uncertainty/completion-audit.json`.

Reproduce only into new directories:

```powershell
$env:OMP_NUM_THREADS = '1'
.venv/Scripts/python.exe -u scripts/validate_exploration.py --scenario connected_rooms --seed 101 --horizon 5 --record-scans --output NEW_CONNECTED_DIRECTORY
.venv/Scripts/python.exe -u scripts/validate_exploration.py --scenario cluttered_room --seed 101 --horizon 16 --record-scans --output NEW_CLUTTER101_DIRECTORY
.venv/Scripts/python.exe -u scripts/validate_exploration.py --scenario cluttered_room --seed 102 --horizon 16 --record-scans --output NEW_CLUTTER102_DIRECTORY
```

The frozen criteria for this consumer permission check are met. **Issue #9
remains open:** ICP still cannot produce justified absolute translation,
attitude, sensor, or accumulated-map bounds. This change stops on that missing
evidence; it does not restore useful autonomous mobility. A calibrated or
certified evidence source and broader held-out/long-horizon evaluation remain
necessary. Geometric blockage, floor-label limitations, unseen obstacles,
actuator uncertainty, and other backends' undeclared contracts are unresolved.

The remaining implementation is tracked in two linked subissues of #9:
[#12: justified absolute pose and sensor uncertainty evidence](https://github.com/ThePyProgrammer/argus/issues/12)
and [#13: map-history and motion-check propagation](https://github.com/ThePyProgrammer/argus/issues/13).
Production integration in #13 depends on #12. Issue #9 retains the combined
focused acceptance gate and remains open; #11 retains the broader evaluation
campaign. Creating this breakdown does not change the measured results above.

The [Issue #12 evidence investigation](exploration-pose-evidence-validation.md)
adds typed evidence availability, paired-world counterexamples and an explicit
independent-evidence plan. It preserves this consumer and the rank-loss latch;
metric bounds remain unavailable. Its fresh matrix again stops at 0.00 s.
That investigation is partial progress, not operational completion of #12/#9.
