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

## Standing-keyframe result and longer walking freeze

At `103329f6da8a592ba418dcdba49d154c56b735b1`, the second campaign
finished 2026-12-31 18:48:57 UTC in 31.47 s (pytest 33.57 s). Both
roots settled at z=0.266273 m. All 16 RGB pose candidates, all eight
same-epoch pair accuracy checks, all 576 landmark-depth comparisons and
all six refusal controls passed. The largest camera translation error
was 0.186925 mm; the largest camera/body attitude error was 0.060911
mrad, largest body translation error 0.191149 mm, largest peer-distance
error 0.093838 mm, and largest landmark axial-depth disagreement
0.145715 mm. A and B displaced 0.166425 m and 0.135005 m respectively
at the 1.20 s commanded walking endpoint, so the overall frozen motion
criterion **failed for B**. After the idle tail they had moved 0.238682 m
and 0.202176 m; these later samples do not replace the required walking
endpoint. All 41 artifacts are retained in local `dual-walking-pose-02/`.

Freeze a separate longer walking case before running it. Retain the
standing keyframe, exact source/camera/landmark geometry, gait commands,
all limits and all refusal controls. Continue the same forward/arc
commands through 1.60 s (capture additionally at 1.40 and 1.60 s), then
idle through 1.90 s. Require both body displacements >=0.15 m at 1.60 s,
all 20 camera candidates and ten same-epoch pair criteria, and 720
interior landmark-depth samples. Require exact replay agreement with the
second experiment's archived diagnostic body/camera states and RGB-D
pixel digests for the common capture times through 1.20 s, including
the common writer transcript. Record all subsequent loss of visibility,
if any. The earlier motion failure remains part of the evidence.

## Extended walking result and redundant-landmark freeze

The longer four-landmark attempt at
`799ff5846a9834c4224aafffaa953a08a46c4a4b` finished 2026-12-31
18:51:38 UTC in 36.82 s (pytest 39.02 s). Both bodies reached the
walking-end screen: A 0.264544 m and B 0.216893 m at 1.60 s, with B
rotating 0.211839 rad relative to its settled baseline. The 14 common
camera records reproduced the second attempt's writer prefix, pixel
digests, root/camera transforms and state arrays exactly. Nine of ten
paired poses passed; at 1.90 s, B detected IDs 24, 26 and 27 and
returned `required_landmarks_missing`, with no body candidate. All 19
available camera/body checks and 684 landmark-depth samples passed
the original limits; all six refusal controls passed. Maximum observed
camera/body errors remain 0.186925/0.191149 mm and 0.060911 mrad;
maximum depth disagreement remains 0.145715 mm. The overall complete
pair criterion failed. The local `dual-walking-pose-03/` archive has
49 hashed artifacts. An independent read checked all 131 artifact
hashes across the three attempts, every scheduled RGB/depth digest,
all retained pose/error/depth computations and the exact common prefix.

Freeze one separate robustness experiment. Preserve the standing
initialization, 1.60 s walking and 0.30 s idle protocol, camera recipe,
original four fixed landmarks per robot, and all pose/motion/metric
limits. Add one independently surveyed noncontact landmark per group,
at `(0,.20,-2.20)` m in the same authored initial camera frame, using
the identical marker/panel texture and dimensions (A ID28, B ID29).
Do not move existing panels. Admit exactly the complete five-marker
set or one of its five explicitly declared four-marker subsets. The
existing PnP estimator must fit **every observed marker**, retain the
existing shape, positive-depth, noncoplanarity and reprojection checks,
and refuse unknown/duplicate/unpermitted sets. No three-marker fit,
fallback after solver rejection, or threshold relaxation is authorized.
Default `OwnedRGBReference` retains its exact authored set semantics.
Bind the opt-in allowed sets into the immutable reference context,
including their exact sorted IDs. The new survey/source configuration
is a new measurement domain and cannot inherit older policy admission.

Require every one of the 20 camera candidates and all ten synchronized
pairs to pass the unchanged pose/body/separation/motion screens. Probe
nine interior pixels per **actually observed** allowed landmark (36 or
45 per camera), requiring every sample to pass the original 10 mm depth
screen. Preserve the exact decoded ID set and per-frame sample count.
Apply the same replay, stale, superseded, wrong-camera and receipt
invalidation controls. In separate static controls, remove only B ID25
and require the complete remaining four and a candidate; remove B IDs
25 and 27 and require B unavailable with no body candidate while A is
available. Never include omitted IDs in depth scoring; reject unpermitted
sets before body candidate publication. Report any visibility or accuracy
failure with no subsequent marker repositioning in this experiment.

## Redundant landmark outcome

The fourth campaign at `e722a25af361d07a1edf65a378cb0588cc6950d1`
finished 2027-01-01 03:54:16 UTC in 37.08 s (pytest 39.80 s).
The actual camera estimator used RGB, fixed authored survey coordinates
and nominal intrinsics only. Diagnostic poses were read in an isolated
replay after all camera outputs were recorded. The source and exact
reference-set context identify the nominal simulator setup.

All **20 camera candidates, ten synchronized pair checks and seven
refusal controls passed**. At the 1.90 s final capture, A detected all
five of its markers and B detected 24, 26, 27 and 29. B's original ID25
was again absent from the decoded set. This time the additional ID29
completed an authorized four-marker set; B's camera translation error
was 0.080078 mm and body translation error was 0.094963 mm. When the
separate B control omitted only ID25, both references remained
available; with IDs25 and 27 omitted, B returned unavailable without a
pose while A remained available.

| Frozen measured criterion | Worst or endpoint value | Limit |
| --- | ---: | ---: |
| Camera translation error | 0.147297 mm | 2.0 mm |
| Camera attitude error | 0.064396 mrad | 0.5 mrad |
| Body translation error | 0.172083 mm | 2.25 mm |
| Body attitude error | 0.064396 mrad | 0.5 mrad |
| Absolute peer-centre distance error | 0.100156 mm | 4.5 mm |
| Landmark axial depth disagreement | 0.135362 mm | 10 mm |
| A body displacement at 1.60 s | 0.264544 m | At least 0.15 m |
| B body displacement at 1.60 s | 0.216893 m | At least 0.15 m |

The 19 five-marker candidates and one four-marker candidate yielded
891 interior-depth checks, all within the fixed limit. Both body
displacement and rotation through the longer walk were the same as
the four-marker extended attempt when rounded to the reported precision.
The derived body candidates use the nominal body-camera mount; no
measured physical mount error or live motion permission is inferred.

The source performed 250 settle and 950 subsequent physics steps,
2.40 s total. It was paused for every image acquisition/decision;
per-camera acquisition took 0.231–1.942 wall seconds (including lazy
renderer initialization), pose processing 19.676–39.690 wall ms.
These timings do not establish a real-time paired camera source or
inter-capture tracking. The campaign uses classic MuJoCo 3.6.0,
OpenCV 4.13.0 and NumPy 2.4.3 with the existing CPU pose solver. A new
GPU dependency or backend would add a distinct evidence domain to a
small marker-fit workload whose measured cost is below acquisition.

The 53 hashed files are local under
`outputs/exploration-planning/independent-evidence-14/dual-walking-pose-04/`.
The report SHA-256 is
`47faec48c3bc5155bd87fe2c4ee08f42f5b7863954e261e4e5be92d2f5cdb062`.
`robot-b-landmark-comparison.png` shows the actual final B camera images
from attempts 03 and 04. These four attempts are fixed-actuator unit
render/physics fixtures, without an exploration policy or scored room
coverage; no live exploration video is required. The previous live
cooperative videos remain separate simulator-pose evidence.

### Regression compatibility and independent verification

The first expanded regression selection under the active environment
had 375 passes and 47 failures in 120.53 s. The older E27/E29 empirical
policies explicitly require OpenCV 5.0.0; the installed OpenCV 4.13.0
correctly yielded `unqualified_software_versions`. The qualification
check predates this change and was preserved. An isolated copy of the
previously archived OpenCV 5.0.0 installation reproduced the required
MuJoCo 3.6.0 / NumPy 2.4.3 environment, without changing the active
project environment. The repeated, expanded selection including the
existing empirical handoffs, source/pose/camera/gait and navigation
regressions passed **425 tests in 147.73 s**. The new explicit
marker-set and fixture selection also passed 36 tests in the active
OpenCV 4.13.0 environment. This is separate from the camera campaign's
actual 4.13.0 measurements; no old empirical version gate was widened.

Independent verification checked all **184 archived hashes** across
the four attempts, all scheduled RGB/depth digests and same-epoch
binding metadata, the common prefix, body mount conversions, pose and
peer-distance errors, the 2,151 actually retained landmark depth
samples, and the fourth experiment's allowed-set membership and
refusal controls. The local fourth `independent-verification.json`
records each attempt and the recomputed measurements. All 16
provenance unit tests and the catalogue check (89 components, 612
files, 64 primary sources) passed.

The next composition target is an owned, current paired-body candidate
interface for the navigation consumer, with coherent epoch checks and
an absorbing refusal when either source is unavailable. It still needs
separately justified source applicability, mount/pose error evidence,
latency/age and body/peer geometry support before operational motion
authority. The local depth checks only concern the landmarks; #19
retains unknown in occluded or unsupported environment space.

### Verified issue handoff

Field notes were saved and read back on
[#14](https://github.com/ThePyProgrammer/argus/issues/14#issuecomment-8272589650),
[#12](https://github.com/ThePyProgrammer/argus/issues/12#issuecomment-8272590624),
[#13](https://github.com/ThePyProgrammer/argus/issues/13#issuecomment-8272591384),
[#19](https://github.com/ThePyProgrammer/argus/issues/19#issuecomment-8272592707)
and [#9](https://github.com/ThePyProgrammer/argus/issues/9#issuecomment-8272593734).
All five original issue bodies/checklists and open states were verified
unchanged. Local `github-field-notes-verification.json` records the
readback links. The scoped redundancy experiment is complete; the
operational parent and child deliverables remain open.
