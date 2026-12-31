# Dual camera walking pose validation (#14 / #12 / #13)

## Frozen experiment

The [cooperative simulator trial](exploration-cooperative-body-reservations.md)
obtained both current body poses from the simulator. The [E25](exploration-owned-rgb-reference.md)
and [E28](exploration-stepped-owned-slam.md) RGB methods already estimate a
camera pose without ICP, simulator transforms or an initial pose input. E28
exercised only 24 ms of standing-control motion per sequence and one camera
per fixture. Test whether two independent-of-tracker RGB references can
produce concurrent body pose candidates during useful locomotion. This is a
simulator experiment with authored landmark coordinates and nominal camera
calibration; the landmarks are additional noncontact test instrumentation.

- Use the unmodified cluttered-room floor, boundaries and columns, seed 108
  nominal starts, two actual Go2s, fixed root cameras and the existing
  `OwnedCaptureSession` and `OwnedRGBReference` APIs. Require the original
  environment geom attributes and all contact participants to be preserved.
  Leave default exploration, SLAM, motion gates and previous qualified
  policies unchanged.
- Use E25's existing optical recipe, including 1920×1440, 70° vertical FOV,
  DICT_4X4_50, `edge_lines_half_tls`, noncoplanar four-marker survey, the same
  0.4 m marker / 0.6 m panel sizes and raster settings. Freeze panel centres
  in each **authored initial camera frame**, using E25's offsets
  `(-.65,.65,-1.6),(.65,.65,-2.0),(-.65,.10,-2.4),(.65,.10,-2.8)` metres.
  IDs 20–23 belong to A and 24–27 to B. Transform authored corner coordinates
  once into the common room frame; never move or recenter landmarks during
  walking. The exact required ID sets must be used; no subset or fallback.
- From model-default joints, set both standing actuators for 250 steps
  (0.50 s), then use the existing deterministic trot controller at 0.01 s
  command cadence (five 0.002 s physics steps), with A `(0.45,0,0)` and B
  `(0.35,0,0.12)` in m/s, m/s, rad/s. Walk for 1.20 s, then command idle
  for 0.30 s. Take paired exposures at settled baseline and after 0.20,
  0.40, 0.60, 0.80, 1.00, 1.20 and 1.50 s of this sequence. The same
  simulation epoch/time must bind both camera decisions, with no writer
  between their exposures. No navigation, SLAM or obstacle decisions run
  in this unit-render fixture; command sequence is predetermined.
- Compute world-from-body only from each RGB camera candidate and the
  nominal rigid root-camera mount. Preserve each unavailable result with
  no body pose. After all estimator outputs and pixels are archived, replay
  the complete fixed actuator transcript in a separate compiled model for
  diagnostic-only camera/body pose and motion scoring.
- Freeze the E25 limits for all 16 camera candidates, 2 mm translation and
  0.5 mrad attitude. Require body translation <=2.25 mm and body attitude
  <=0.5 mrad (the camera translation plus rotation of the 0.4032 m nominal
  mount offset warrants this body comparison). Require absolute error in
  peer-centre separation <=4.5 mm at each complete pair. Each body must move
  >=0.15 m net between the settled baseline and the end of walking; also
  report B's heading change and individual camera/body pose errors.
- Check available RGB-D consistency at **nine fixed interior pixel
  samples per marker**. Bilinearly interpolate the detected corners at
  fractions 0.25, 0.5, 0.75 and round to the nearest pixel. From the candidate
  pose and nominal pinhole ray, intersect with the authored marker plane
  and compare against the recorded metric axial depth. All 36 samples per
  available camera must be finite, positive, and differ by <=0.010 m.
  This diagnostic uses the already-estimated RGB pose and the same sensor
  cameras; it does not establish first returns, general ray calibration or
  continuous free space. Archive actual and predicted sample depths.
- Controls: test reused and superseded/writer-stale capabilities and wrong
  camera association; use an otherwise identical second fixture lacking
  one B marker, where A may still yield a candidate but B must refuse and
  there is no paired body pose. Record all failure/unavailability counts.
  Keep the original survey in the missing-marker control. No post-outcome
  thresholds, marker relocation, resolution transfer or motion acceptance.
- Record per-capture acquisition/pose/depth-probe costs and overall wall
  time, commands, source/capture IDs and hashes, raw RGB/depth, all
  estimator outputs, and diagnostic state. Use a fresh local archive.
  Run focused ownership, marker, pose, sensor and gait tests, and the
  provenance checks. The existing CPU/OpenGL rendering path is the
  reference; no GPU algorithm or dependency substitution for this finite
  pose test.

The experiment retains the distinction between a paired empirical pose
candidate and motion-grade evidence. Even a full pass establishes neither
physical landmark metrology, known camera-mount error, continuous validity
between captures, independently verified GPU freshness nor the ability to
see peer collision geometry or clear the surrounding region. #14/#12 still
own operational sources, #13 the body/peer and history/stop composition,
and #19 camera-derived free-space evidence. No navigation permission is
issued by this fixture.

## First measured attempt and follow-up freeze

The first campaign at `a5899e2ab269488a7e0575757094f398a3d3ae44`
finished 2026-12-31 18:44:52 UTC. The measured acquisition/processing
campaign completed in 34.16 s (pytest 37.37 s). All 16 camera decisions
were unavailable with `required_landmarks_missing`: A detected IDs
21–23 and B detected 25–27 on every scheduled pair. The raw images show
that the nearest upper marker is clipped by the top of each viewport.
All eight pairs retain synchronized binding but no body candidates or
landmark depth measurements; none passes the pose criteria. Five of six
refusal controls passed; the missing-B-marker control also refused A,
so it failed its required positive A observation. The test output was
two passed and one failed. All 41 hashed artifacts are retained in
`outputs/exploration-planning/independent-evidence-14/dual-walking-pose-01/`.

The diagnostic replay exposes a setup problem separate from estimation.
After the 0.50 s model-default joint settle, A's root was at z=0.121658 m
and remained near the ground. At 1.20 s, A and B had moved only 0.0112 m
and 0.0111 m from that settled state, below 0.15 m. The normal exploration
bridge explicitly initializes the standing joint pose before settling;
setting actuator targets alone from model-default joints did not produce
that state. No pose algorithm parameters or criteria were changed.

Freeze a second attempt with the same scene, landmarks, command cadence,
capture times, all camera/body/depth criteria and control expectations.
The sole setup change is that both robots start from a named authored
keyframe with the normal bridge's `STANDING_QPOS` and the same authored
root positions/headings, zero velocities, time zero and standing actuator
targets. Compile a static XML model to assign the explicitly authored
joint coordinates by names; do not inspect a live source. The existing
owned session gains an optional named initial keyframe, binds its name
into the source configuration digest and restores it on reset. The
default path retains its prior configuration digest and behavior. The
diagnostic replay explicitly starts from the identical keyframe. This is
an independently declared new setup with the original acceptance criteria,
not a rescoring or marker relocation. Preserve both attempts. Record
actual settled height and measured travel in the follow-up.
