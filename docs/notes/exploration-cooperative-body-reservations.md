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
