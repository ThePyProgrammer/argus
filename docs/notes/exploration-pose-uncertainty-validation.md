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

## Results

Pending implementation, offline audit, regression checks, and frozen live matrix.
