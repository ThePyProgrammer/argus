# Cooperative body reservations for the simulator prior (#13, #14, #9)

## Frozen protocol

The camera-matched collision cover showed that the two initial Go2
cameras cannot directly observe the robot-body visual proxies. The
existing opt-in scene-prior pilot reserves a fixed region for a parked
peer. Extend that experimental contract to two moving Go2 robots using
independent synchronized simulator body state and the existing audited
all-joint collision envelopes. Production camera-derived free-space
and absolute pose evidence have their original requirements under
#12/#14. This experiment is explicitly simulator-assisted.

### Evidence and reservation contract

- Use the existing exact authored `cluttered_room` fixture, seed **108**.
  Both robots run through the existing coordinator and swept-stop motion
  guard. Keep the current articulated radius audit, placement padding,
  planning resolution, nominal speed and all clearance settings.
- Freeze disjoint world XY work areas. Robot A has
  `[-6,-.25] × [-4,4]` m and robot B has
  `[.25,6] × [-4,4]` m. A robot's planning grid treats all known scene
  cells outside its entire work area as virtual occupied blockers.
  Its guard checks the planned path and modeled stopping tail against
  those blockers and the original obstacles. Exterior unknown cells
  stay unknown. The peer reservation persists regardless of camera
  visibility or its precise position inside its own area.
- Bind the two body poses to the same fresh simulator frame time, model
  identity and static geometry. Audit each model's full all-joint
  envelope and fixed camera mount at admission; fingerprint the compiled
  body/joint/geom/camera inputs to detect later changes. Require the
  exact calibrated radius and mount of each active frame, a finite
  proper pose and agreement with the root-position readback. Require
  both bodies to remain inside their own work areas, inset by their
  collision radius plus the existing 10 mm placement padding. Disabled,
  missing, stale, invalid, model-changed or escaped peer state revokes
  the shared binding. Both command paths stop and any later observation
  cannot automatically restore the binding in that episode.
- These are controlled model and placement premises for the opt-in path.
  There is no positive camera-only free-space or metric uncertainty
  certificate. The all-joint model supplies geometry separately from
  camera observations. The motion guard's stopping model and observed
  reserve adherence are empirical for the declared fixture.

### Frozen live acceptance

Run `scripts/validate_exploration.py --scene-prior --scene-prior-case cooperative
--scenario cluttered_room --seed 108 --horizon 10` using a fresh output
directory. Robot A's fixed goal is **(-4.8,-.8)** m and robot B's is
**(4.8,.8)** m. The seed places A at (-4.8,-2.8) heading north and B
at (4.8,2.8) heading south. Both routes must pass the existing direct
clearance check before useful translation commands.

1. Run through the full **10.00 s** horizon. Both robots must move
   at least **1.50 m** net, finish within **0.35 m** of their goals and
   have positive guarded translation, including a tick in which both
   simultaneously have nonzero translation commands.
2. At every recorded body sample, both inflated collision envelopes must
   remain within their respective areas. Require zero falls, zero
   obstacle contacts and zero inter-robot contact episodes. Coverage
   must increase by at least **1 percentage point** using the fixed
   evaluator reference.
3. Exercise the virtual grid boundary using the real planner and motion
   guard; a proposed route across the reservation boundary refuses.
   Unit cases must verify that missing or replayed peer frames, a stale
   clock, changed radius/mount, changed model geometry, disabled peers
   and peer escape latch a refusal for both robot roles. Preserve the
   previously validated scene-prior cases and camera-path dispatch.
4. Archive diagnostic grids, commands, trajectories and coverage, verify
   the top-view video for every live attempt, and record actual duration,
   coverage, failures and timing. No backend or GPU change is needed for
   comparing this existing simulator and guard path.

## Measured cooperative run

Frozen criteria `693b31ccc5e4618afef535a2693b032ffd22e35b`, implementation
`86eb9ce9fc9e7d3e0bc9b68c02f9492abe77a901`. The live run used merged
revision `8c3eb8c9dff1ea22f155961c6391c090ffdb5925` with classic MuJoCo
3.6.0 and two OpenMP threads. It reached **10.00 s** and 5,000 measured
physics steps, in 409.53 s episode wall time (406.59 s measurement time).
Diagnostics were saved 2026-12-31 at 06:51:57 UTC. Video verification
finished at 06:53:20 UTC.

| Measured quantity | Robot A | Robot B |
| --- | ---: | ---: |
| Net displacement | 1.848 m | 1.848 m |
| Final goal error | 0.164 m | 0.164 m |
| Minimum inflated-reserve slack | 0.511 m | 0.511 m |
| Guarded translation ticks | 762 | 762 |
| Direct route admitted | Yes | Yes |

Both robots translated concurrently at 762 decision ticks. Minimum
recorded inter-robot centre separation was 9.773 m. The two 4,008-cell
free masks had zero common free cells. There were no falls, obstacle
contacts, inter-robot contacts, body-floor contacts or leg-floor
contacts. There were eight foot-floor contact episodes.

Measured camera coverage grew from **50.3922% to 51.4052%**, a gain of
1.0131 percentage points. Normalized coverage AUC was 0.51263, with
zero overlap. This fixed route trial did not reach the general 90%
coverage target. All **15 frozen scoped checks passed**. Peak process
RSS was 1,310,040,064 bytes over the process lifetime.

The initial unit selection confirmed boundary refusal but expected the
wrong exact reason. The corrected regression checks
`stopping_obstacle_clearance`. The preserved log records the original
assertion failure. The final selection passed **149 tests** in
118.12 s, and all **16** provenance checker tests passed. The merged
catalogue verified 88 components, 611 files and 64 primary sources.

The successful live archive is local under
`outputs/exploration-planning/cooperative-body-reservations-01/attempt-01/`.
The independent read recomputed both net displacements, goal errors,
reserve slack, concurrent commands, coverage and contact checks from
the recorded trajectory. The standard video replay reproduced all
1,001 body states exactly. An independent decoder read all 601 frames
at 1600×900 and 25 fps. Playback duration is 24.04 s including holds.
Report SHA-256 `90aa7de6d0777c76977172e9a24d3add653bf2380108fd197591143a74d8e87b`;
video SHA-256 `609fe5e8d9d6cbd7d4dbff4e7ebd23910f44a434c5f09ff6ad9eec9d76396bdf`.

This scope validates concurrent model-assisted navigation for two
disjoint work areas in the authored fixture. Camera-only pose and
environment-free-space evidence remain under #12/#14/#19, and the
general history and motion composition requirement under #13.

## Frozen cooperative withdrawal follow-up

Use the successful cooperative attempt above as the matched control,
with diagnosis SHA-256
`90aa7de6d0777c76977172e9a24d3add653bf2380108fd197591143a74d8e87b`.
Repeat the same scene, seed, goals, reservation areas, radii, guard,
speed and fixture. In the new opt-in `cooperative-withdrawal` case,
deliberately withdraw the shared body-state binding at **3.00 s**
after reading valid synchronized state. Both robot command roles must
latch idle and expose unavailable reservation grids. Keep simulating
through **5.00 s** so actual coasting and settling can be measured.
The peer remains in the simulation with its original dynamics. The
fault withdraws the information binding, rather than changing the
model geometry or root state.

- Require the control and withdrawal to match the exact grid inputs,
  model/source identity, command modes, command values, body positions,
  coverage and timing through the common pre-fault prefix, and the
  measured body state at 3.00 s. Both control robots must be moving
  at the fault time.
- Require both robots to have moved at least 0.10 m/s over the
  preceding 0.10 s, and zero translation and yaw on every decision
  from the fault onward. Require each robot's maximum measured coast
  to be at most 0.35 m, with final quarter-second path at most 0.010 m
  and mean speed at most 0.02 m/s.
- Require both bodies to retain nonnegative inflated reserve slack,
  zero falls and zero external contact episodes through 5.00 s.
  At the common endpoint, the control must have advanced at least
  0.30 m per robot from the fault position, and each endpoint must
  differ by at least 0.25 m between control and withdrawal.
- Exercise the controlled withdrawal and latched idle tail in unit
  tests. Ordinary source violations continue to return an absorbing
  algorithm error. Use `scripts/validate_exploration.py --scene-prior
  --scene-prior-case cooperative-withdrawal --scenario cluttered_room
  --seed 108 --horizon 5` in a fresh output directory and verify its
  replay and recorded coverage video. Preserve the successful control
  and all outcomes at the original thresholds.

## Measured cooperative withdrawal

The matched withdrawal ran at revision
`5545a0fdf83868e2004ee686ccb621c02386c712` with the same classic MuJoCo
environment and two OpenMP threads. It reached the scheduled **5.00 s**
and 2,500 measured physics steps. Episode wall time was 217.28 s
(214.63 s measurement time); lifetime peak process RSS was 1,286,791,168
bytes. Diagnostics were saved at 2026-12-31 18:32:58 UTC and video
verification finished at 18:33:26 UTC.

The shared binding was deliberately revoked at exactly **3.00 s**.
Both robots received zero translation and yaw commands and reported
unavailable binding during all 200 remaining decision ticks per robot.
The controlled fault preserves the physical bodies and their dynamics.

| Measured quantity | Robot A | Robot B | Frozen criterion |
| --- | ---: | ---: | --- |
| Speed over preceding 0.10 s | 0.254192 m/s | 0.254192 m/s | At least 0.10 m/s |
| Maximum excursion after withdrawal | 0.088228 m | 0.088228 m | At most 0.35 m |
| Final 0.25 s path length | 0.000129 m | 0.000129 m | At most 0.010 m |
| Final 0.25 s mean path speed | 0.000516 m/s | 0.000516 m/s | At most 0.02 m/s |
| Minimum inflated-reserve slack | 0.511407 m | 0.511407 m | Nonnegative |
| Control advance over 3.00–5.00 s | 0.498506 m | 0.498506 m | At least 0.30 m |
| Common endpoint separation from control | 0.413035 m | 0.413035 m | At least 0.25 m |

Both robots displaced 0.6960 m net, and the withdrawal retained all
reserves. There were zero falls, robot-obstacle, robot-robot, leg-floor,
body-floor or robot-self contact episodes, with eight foot-floor episodes.
All **13 withdrawal checks and nine matched-control checks passed**.
The two archived grids, model/source identity fields, pre-fault commands,
coverage, times and positions matched through the common prefix; the
maximum recorded body sample difference through 3.00 s was 0 m. Both
control robots were translating at 3.00 s.

Coverage rose from 50.3922% to 51.2092% by withdrawal and stayed there
through 5.00 s, a gain of 0.8170 percentage points. At the common 5.00 s
endpoint the uninterrupted control had 51.3072% coverage. Withdrawal
normalized coverage AUC was 0.511534, with zero overlap. Neither trial
reached 90% coverage.

The 84 focused regression tests (including the bilateral timed-refusal
test) passed in 15.11 s; all 16 provenance unit tests passed. The
catalogue verified 88 components, 611 files and 64 primary sources at
the validated revision. The paired archive verifier and a separate
raw-trajectory calculation independently reproduced the stop, motion,
coverage and reserve metrics. Standard video replay reproduced 501 body
states exactly; independent decoding read all 351 frames at 1600×900
and 25 fps (14.04 s playback including holds).

The withdrawal archive is local under
`outputs/exploration-planning/cooperative-body-reservations-01/withdrawal-01/`.
It contains `diagnosis.json`, `scene-prior-result.json`, `top-view.mp4`,
`top-view.json`, `paired-verification.json`, and
`independent-verification.json`. Report SHA-256
`8ebd5fc8be47bd39fa055ff0f6ad8b3e5d132ef91cea1e84a1a0c05273453b26`;
video SHA-256
`6e76a77099bd38b3aab214b9568c005a1e6074d908965d8aa6852048014692ca`.

These observations support useful guarded translation and a timely
idle response to deliberate synchronous source withdrawal in this
fixture. They leave actual fault detection latency, interacting peer
motion, physical scene registration, calibrated camera-only pose/history
and sustained exploration under #9/#12/#13/#14/#19 open.
