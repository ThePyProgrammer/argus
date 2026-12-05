# Restricted Go2 depth-screen experiment (#14)

## Frozen protocol

Start `87154cb` with the existing E36/E37 camera, renderer and fixed camera-A
pose. The test asks whether a depth-only screen separates a small, declared
fixture population. An independently established scene class would be a
prerequisite for interpreting a long return as clear. This experiment uses
authored case labels for scoring and supplies no such runtime evidence.

### Domain and data flow

- Reuse the stationary E36 `CASES[0]` Go2 scene, 1920×1440 classic MuJoCo 3.6.0,
  perspective camera A at its initial pose, and zero simulated capture age.
  Use E36 camera-local coordinates `(x, y, z)` with positive axial depth.
  The closed query is `Q = [-.030,.030]² × [.240,.260]` m. Witness centres
  lie in `B = [-.035,.035]² × [.235,.265]` m. Use the same 308×308 nominal
  pixel footprint for B (inclusive columns 806–1113, rows 566–873).
- The restricted occupied class is an added opaque rendered group-2 sphere,
  radius 2–4 mm, intersecting Q, with centre in B and an unobstructed entry
  from the existing near clip. No camera pose variation is included. Opaque
  screens, smaller features and render-excluded geometry are controls outside
  that class. As in E36, the nominal nearest-centre ray displacement at B's far
  face is about 0.1823 mm. The geometric margin motivates the fixture sizes.
  It supplies neither a renderer error allowance nor a visibility guarantee.
- Compute the numerical screen using depth pixels alone. Every footprint
  sample must be finite, positive and strictly greater than **0.267 m** to
  produce `long_returns`. Any invalid sample yields `invalid_returns`; other
  positive samples at or below the cutoff yield `short_returns`. The extra
  2 mm beyond B is a preregistered diagnostic margin, without calibrated or
  certified meaning. An absent or inconclusive premise leaves the region
  unknown. A short return may be in front of Q and does not locate an obstacle
  inside it. All runtime free/collision requests must continue to refuse.
- Author and score geometry offline. Keep case labels, XML and simulator
  poses out of the depth screen. Save each RGB/depth capture, input XML and
  assets, capture identity, timings and checks in a fresh ignored directory.
  Preserve unsuccessful outcomes. Use CPU NumPy for screening and analytic
  checks and the same renderer for capture. The workload is one small fixed
  ROI per capture. A new renderer would change the source under evaluation.
  These are stationary unit-test captures with zero physics or exploration
  steps.

### Fixed cases and acceptance

| Case | Authored change from baseline, in metres | Expected empirical result |
| --- | --- | --- |
| Clear baseline | None | Long returns |
| Clear with farther return | Group-2 sphere centre `(0, 0, .300)`, radius `.004` | Long returns, centre depth differs from baseline |
| Occupied centre | Group-2 sphere `(0, 0, .240)`, radius `.002` | Short returns |
| Occupied lower corner | Group-2 sphere `(.029, -.029, .259)`, radius `.002` | Short returns |
| Occupied lateral edge | Group-2 sphere `(-.031, 0, .255)`, radius `.002` | Short returns |
| Occupied far face | Group-2 sphere `(0, 0, .262)`, radius `.004` | Short returns |
| Occupied upper corner | Group-2 sphere `(.029, .029, .240)`, radius `.004` | Short returns |
| Occluded empty query | Group-2 box centre `(0, 0, .200)`, half sizes `(.030, .030, .005)` | Short returns, query unknown |
| Occluded occupied query | Same box plus group-2 sphere `(0, 0, .240)`, radius `.002` | Same footprint depth as occluded empty, query unknown |
| Out-of-domain small feature | Group-2 sphere `(0, 0, .252)`, radius `.000075` | Long returns may occur, query unknown |
| Out-of-domain excluded geometry | Render-excluded group-3 sphere `(0, 0, .252)`, radius `.004` | Long returns may occur, query unknown |

1. Require both clear examples to pass the numerical screen and all five
   in-class occupied examples to fail it with short returns. Verify the box
   is disjoint from Q and each occupied sphere intersects it analytically.
   For each visible sphere, use the nearest centre pixel and a separate
   nominal analytic ray/sphere intersection. Require a finite measured depth
   within 2 mm of the predicted front hit and a reduction of at least 1 cm
   relative to the baseline at that pixel. Report errors as observations.
2. Require both occluded scenes to have byte-equal footprint depths and
   short returns. Separately report how the two out-of-domain scenes screen,
   whether their depths match baseline and how a blind numeric rule would
   have interpreted them. Each still lacks a valid runtime free claim. Run
   unit controls for NaN, infinity, nonpositive, and exactly-at-cutoff returns.
3. Require unique capture configuration IDs, the nominal E36 intrinsics and
   pose for every fixture, and capture time 0 s. Check both sensing-free and
   collision-free requests through the existing map preflight. The baseline
   may supply its existing empirical surface support. Require every changed
   configuration to remain unqualified for empirical publication. Keep the
   capture inputs, all raw pixels, source-bound dispositions and scores even
   when a check fails. Independently read the saved arrays and verify the
   count of short returns, the pair equality, and artifact hashes.
4. Report the count of erroneous long returns in class and the count of
   useful long returns for the two clear trials. This finite fixture panel
   can establish feasibility for these inputs only. #14 still needs a
   source-backed empty-segment and scene applicability argument. #12 retains
   camera pose, mount and acquisition validity. #19 retains map updates and
   unknown semantics. No collision, world-frame free-space or motion claim
   follows from this experiment.

References: [E36 sampling premise](exploration-free-region-feasibility.md),
[E37 source audit](exploration-admitted-region-source-audit.md),
[MuJoCo 3.6.0 classic renderer](https://github.com/google-deepmind/mujoco/blob/3.6.0/python/mujoco/rendering/classic/renderer.py),
[OpenGL compatibility specification](https://registry.khronos.org/OpenGL/specs/gl/glspec46.compatibility.pdf).

## Measured results

Criteria revision `9557516636a66985c67a1f77b5f54838339b1bc4`. The full panel
ran at `4726618a7b63022cd8b1e17606bbcf4a135577cb` and finished December 5,
2026 at 10:35:47 Eastern. Its wall time was **24.13 s** including archive
writes, on MuJoCo 3.6.0, OpenCV 5.0.0 and NumPy 2.4.3. All 11 captures were
at simulation time 0 s. The run used the existing classic renderer and CPU
analysis. An isolated `uv` target with `opencv-python-headless==5.0.0.93`
matched E36's policy version without changing project dependencies.

| Case group | Observed screen | Runtime result |
| --- | --- | --- |
| Clear baseline and farther return | 2/2 long, with minimum depths 2.378037 m and 0.296006 m respectively | Both free requests refused |
| Five in-class occupied placements | 0/5 long. Short-return counts in protocol order were 232, 201, 208, 772 and 937 | Both free requests refused |
| Occluded pair | Footprint depth matched byte for byte. All 94,864 samples in each view were short | Both free requests refused |
| Small-feature and render-excluded controls | Both whole depth images matched the clear baseline byte for byte. Both screened long despite intersecting Q | Both free requests refused |

All six nominated visible-sphere rays were within **1.62 µm** of their
nominal analytic front hits in these captures. This maximum describes the
selected sample rays. All eleven configuration digests differed. The baseline
retained empirical surface support and all ten modified configurations were
refused by that policy. Six cutoff/invalid-depth unit cases passed. The full
targeted regression suite passed **135 tests** in **63.03 s**. Provenance
checked 85 components, 598 files and 59 primary sources, with **16** passing
checker tests.

The first run, at `d8de950b9fec9b7e9058f30a025f9433456ad943`, captured the
baseline and stopped while serializing a NumPy boolean. Its partial capture
and failure log remain under `restricted-depth-screen-01`. The correction
converted the check values to Python booleans via ordinary scalar comparisons.
The retry retained the original camera, authored cases and decision thresholds.

The archive and its independent verification are local under
`outputs/exploration-planning/independent-evidence-14/`. The independent read
verified all 42 artifact hashes and 22 capture pixel digests, recomputed
1,043,504 footprint classifications, and checked both image-equality
findings. `restricted-depth-screen-02/report.json` has SHA-256
`c6c1f40c8e9fb86b1122706c0e4fefd2727f292656e8fbc9edebb154bbfce59d`.
To reproduce, use `python -m pytest -q tests/slam/test_restricted_depth_screen.py`
with `ARGUS_RESTRICTED_DEPTH_ARTIFACTS` pointing to a new directory and the
historical OpenCV package on `PYTHONPATH`.

## Handoff

The screen distinguishes the preregistered visible spheres from the two
clear examples. The full-frame equality controls show why #19 must keep a
long-return footprint unknown when the obstacle class and first-return
relationship are unverified. The next positive evidence needs to establish
how the actual source restricts or independently detects those excluded
geometries, and what conservative ray and first-return allowance the source
supports in that restricted domain. #12 still needs a valid pose and mount
binding before a camera-local inference could be placed in the map. The
experiment supplies no new production permissions and took no exploration
steps.
