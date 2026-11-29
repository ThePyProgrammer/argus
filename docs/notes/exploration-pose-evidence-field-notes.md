# Issue #12 partial field notes

November 28, 2026. **Issue #12 remains open.** This investigation explains why
the current depth-only inputs cannot support the required absolute accuracy
contract. It implements typed evidence availability and reproducible
counterexamples, not an operational provider of certified accuracy bounds.
#9's integration gate and #13's dependency on #12 remain unresolved.

Published with user approval. Independent-evidence follow-up [#14](https://github.com/ThePyProgrammer/argus/issues/14)
is a native child of #12 and blocks #12. Existing #12-to-#13 and #9 parent
relationships remain intact. Local validation artifacts below have no invented
public URLs. Implementation commits remain local, unpushed.

## Explain it to me like I'm 10: before and after

A camera can keep measuring with the same wrong ruler, or confuse two rooms
that look alike. Comparing more of its own pictures does not always reveal the
mistake. We now show concrete examples and record exactly which evidence is
missing. The robot still refuses to walk because that evidence is absent.

Here a *reference* is the last picture accepted for comparison; *rank* counts
directions supported by the local matching equations. Neither is an accuracy
guarantee. The table describes actual code/tests, not predicted useful motion.

| Ordered event | Before (`ea5b70e`) | After (runtime `d093c7a`, validated `68605d3`) |
| --- | --- | --- |
| 1. Start localization | Simulator-assisted seed, no accuracy certificate | Same seed; **typed provenance explicitly says no error certificate** |
| 2. Accept/reject relative ICP | Accepted transforms chain; rejected frames retain reference | Same estimator; **record accepted-reference time and increment count** |
| 3. Accepted rank loss | Permanently stop navigation and insertion | Same permanent stop; **availability record also preserves history loss** |
| 4. Ask for metric accuracy | Flat unavailable dictionary | **Separate immutable pose/sensor record, lifecycle ID, missing assumptions and invalid-time latch** |
| 5. Ask about old map errors | No justified map bound | Same refusal; **adapter leaves map history null and states ledger ownership** |
| 6. Decide movement/insertion | Missing evidence stops both | Same stop, confirmed at 0.00 s in every fresh attempt |

## Code changes (TL;DR)

Local commits, not public GitHub commit links:

- `492c29a`: frozen operating domain, assumptions, ownership and quantitative
  investigation criteria, before new validation outcomes.
- `d093c7a`: `src/slam/uncertainty.py::DepthOnlyEvidenceProvider.observe()` and
  immutable `PoseSensorEvidence`; `SLAMPipeline._update_pose_support()` publishes
  the separate record and unavailable map adapter. No truth, fitness, residual,
  poses or maps enter the provider. Reset identity changes, rejections retain
  reference time, malformed times latch invalid and rank history stays lost.
- `d093c7a`: `scripts/pose_evidence_counterexamples.py` and
  `tests/slam/test_uncertainty.py`: thirteen deterministic mechanisms, actual ICP
  for full-rank/planar measured inputs and clearly labelled transform/linear
  algebra for correlated drift and coherent bias.
- `68605d3`: `scripts/audit_pose_uncertainty.py::audit_evidence_availability()`
  and regressions for unavailable evidence and empty all-stop archives. Existing
  empirical measurements are unchanged. Output files refuse overwrite.

Representative actual added lines from `_update_pose_support()`; abridged diff,
unchanged context omitted:

```diff
+        evidence = self.evidence_provider.observe(frame.sim_time,
+            accepted=self.tracking_ok, seeded=not self._slam_poses and self.tracking_ok,
+            support_state=self.pose_support.state)
+        self.registration_metrics['pose_sensor_uncertainty'] = evidence.snapshot()
+        self.registration_metrics['pose_map_uncertainty'] = evidence.unavailable_map_contract()
```

The derivation in `docs/notes/exploration-pose-evidence-validation.md` distinguishes
conditional local linear bounds, globally ambiguous correspondences, absolute
chain composition, sensor/intrinsic/mount errors and dependence. Empirical
measurements, probabilistic claims and certified enclosures are distinct.
Only unavailable/invalid accuracy evidence is produced. A probability model or
a positive certificate is not implemented or inferred from residuals.

## Validation and completion evidence

Validated runtime revision: **`68605d3`**. Later edits concern documentation
only. Full results, reproduction commands and local artifact paths are in
`docs/notes/exploration-pose-evidence-validation.md`.

Regression result: **787 passed in 390.81 s** across `tests/slam`,
`tests/exploration` and `tests/control`, excluding
`tests/slam/test_subprocess_bridge.py` (unsupported Windows IPC). This includes
the provider/consumer, unchanged rank-loss latch, reference/lifecycle,
counterexample, map-history and actual-episode recording-neutrality tests.
The first broad invocation was interrupted after filesystem setup errors and
accidentally including that IPC module; its log is preserved. The correctly
selected rerun has no failures or skips. An earlier focused selection passed
100 tests in 29.14 s. These are unit-test invocations, not live validation
attempts requiring separate videos.

Original #12 checklist, in its original order (checked items have only
the evidence supported by this investigation and follow-up publication):

| Criterion | Evidence and status |
| --- | --- |
| 1. Freeze domain/assumptions/units/initial reference and quantitative criteria | Complete for investigation: `492c29a`, before new outcomes |
| 2. Reproducible failure-mechanism fixtures | Complete: 13 deterministic fixtures; real rank-six solver has fitness 1 / residual 0 despite scale/reference/association ambiguity; planar cases rank 3. Algebra cases explicitly separated from solver execution |
| 3. Operational production provider with appropriate error derivation | **Partial**: typed unavailable/invalid provider, provenance and lifecycle tests; no positive justified bounds or operational error propagation |
| 4. Registration quality/repetitions/later matches cannot manufacture evidence or repair rank history | Complete regression evidence; existing insertion latch and consumer checks retained |
| 5. Distinguish evidence classes; no truth/labels in live provider | Complete for current unavailable-only schema and consumer rejection tests; no probabilistic/calibrated estimator claimed |
| 6. Frozen and reserved-case calibration/exceedance report | **Partial**: availability and empirical diagnostic report; no calibration or accuracy bounds to score. Exceedances are not applicable, not zero |
| 7. Certified provider-to-map interface with #13 | **Incomplete**: unavailable-only adapter; map history stays null; certified ledger integration awaits real evidence |
| 8. Blocking evidence and concrete follow-up if infeasible | Complete investigation/follow-up record: [#14](https://github.com/ThePyProgrammer/argus/issues/14) is a native child and blocker of #12; operational evidence is still missing |

Offline replay verifies all **6,944 preserved scans / 92,503,497 points** and
exactly reproduces every previous empirical per-frame value. It accounts for
7,400 recorded rank-only decisions, six all-stop seed decisions and 2,000
reserved-for-this-change connected-102 decisions, all unavailable. Reserved
connected-102 contains 2,000 scans / 26,510,511 points and predates the numerical
support contract, which is labelled missing. Clutter-103 is unavailable.
Connected-102 is previously published development data, not globally unseen
calibration. Overlapping scans/shared calibration are dependent observations.
Archive replay is not a raw-depth estimator rerun. Audit wall cost is 27.806 s;
provider replay costs 0.0174 s total. No fitted accuracy model is claimed.

Local artifacts: `outputs/exploration-planning/pose-evidence/` contains
`counterexamples-02.json`, `preserved-audit-02.json`, regression logs and
`completion-audit.json`. Prior prototypes/failures remain preserved.

| Verified video (local-only path below that root) | Actual/requested s | Initial/final coverage | Gain pp | Foregone pp vs moving rank-only endpoint |
| --- | --- | --- | ---: | ---: |
| `connected-s101-live-01/top-view.mp4` | 0.00/5.00 | 58.2179%/58.2179% | 0 | 13.2902 |
| `clutter-s101-live-01/top-view.mp4` | 0.00/16.00 | 14.6569%/14.6569% | 0 | 8.9869 |
| `clutter-s102-live-01/top-view.mp4` | 0.00/16.00 | 37.7288%/37.7288% | 0 | 41.0131 |

Every attempt uses `validate_exploration.py`, a new output directory and scan
recording. All three complete with verified videos, unchanged sources, exact
initial/configuration equality to moving baselines and exact commands/body/
coverage equality to all-stop baselines. Each encoded video holds one verified
state for 101 frames / 4.04 s; the simulation ends at 0.00 s. All 303 frames
decode. No video/export is missing. Coverage AUC uses the evaluator's
zero-duration initial-coverage convention; it is not a positive-duration
integral. The endpoint cost uses unequal actual durations.

Both robots stop with `pose_uncertainty_unavailable`. Useful travel, measured
physics steps, contacts, falls, admitted floor/obstacle/trajectory samples and
archived scans are zero. Startup settling precedes the episode time origin.
No positive-motion safety, stopping, long-horizon or useful-exploration claim
is supported. Missing accuracy bounds have no meaningful exceedance count.

## Follow-ups and remaining limits

- [#12](https://github.com/ThePyProgrammer/argus/issues/12) stays open for the
  operational provider and real uncertainty evidence. [#14](https://github.com/ThePyProgrammer/argus/issues/14) scopes
  calibration/reference/freshness/association evidence before any new sensor or
  backend selection. It is a native child of #12 and a blocking dependency.
  Its publication documents missing inputs; it does not complete #12.
- [#13](https://github.com/ThePyProgrammer/argus/issues/13) still depends on #12
  for real evidence and owns map history, mounting/body conversion and complete
  motion/stopping propagation. No zero historical allowance was fabricated.
- [#9](https://github.com/ThePyProgrammer/argus/issues/9) remains the parent
  integration gate, including useful nonzero navigation when justified.
  [#11](https://github.com/ThePyProgrammer/argus/issues/11) retains the broader
  evaluation campaign and [#10](https://github.com/ThePyProgrammer/argus/issues/10)
  retains floor/low-feature ambiguity. No duplicate evaluation issue is proposed.

Required independent evidence includes bounded metric depth/intrinsic/mount
calibration and faults, an independently justified initial position/attitude,
trusted capture/scene conditions, and association or a motion domain excluding
look-alike branches. A local Jacobian/Hessian, more correlated observations or
an all-stop policy cannot supply that evidence. No operational criteria have
been narrowed and no issue has been closed.
