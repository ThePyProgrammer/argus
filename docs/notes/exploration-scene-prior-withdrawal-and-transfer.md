# Scene-prior withdrawal and held-out route checks (#9, #14, #19)

## Frozen protocol before live runs

Base `8eaead2`. Reuse the simulator-only scene/pose contract, classic renderer, 0.10 m grid, 0.45 m/s translation cap, 0.010 m placement padding, parked reserve, and existing swept-stop guard from the first pilot. The standard camera path and #12 permission rules stay in force. These are two live attempts with three checks. The withdrawal attempt also supplies the paired input control.

### Withdrawal and matched input control

- Original `cluttered_room`, seed **101**, waypoint **(-4.75, 0.75) m**, and original direct route logic. Revoke the navigation model binding at **3.00 s**. The current simulator pose stream, goal, and physical scene continue. Latch zero translation and yaw for the remainder of the attempt, with no implicit re-arm. Advance idle physics through **5.00 s** and measure the actual post-command motion.
- Verify the preregistered archived control by SHA-256 `bc010cd2c09c6fc99fdb2f44cdbacb9378be84b6cba0dc9eb446d706e509a577` (pilot revision `99117c800fc4d20b966798a005d6f4b934d8f530`). Compare both trajectories at common times through 5.00 s. Require the same scenario/spawn sample, pose source, goal and prior contents before withdrawal, body positions and applied commands within **1e-7** in their respective units up to the fault (including the body states at the fault), and equal recorded coverage on that prefix. At the fault, the archived control must still request nonzero translation. This holds pose *source* fixed. Poses after the intervention are downstream outcomes.
- The withdrawal succeeds if it begins while A is moving (mean XY speed at least **0.10 m/s** over the preceding 0.10 s), the first and every subsequent applied command is zero for both robots, the horizon is reached, and the maximal XY excursion from A's fault position is at most **0.35 m**. In the final 0.25 s require average planar speed at most **0.02 m/s** and total planar path length at most **0.010 m**. Require zero falls, zero obstacle and inter-robot contact episodes, and B inside its original 0.10 m reserve. Report displacement, coverage, time and any failure, even if the stop-command check alone passes.
- The matched input control succeeds if the prefix matches, the same-time archived control advances at least **0.30 m** beyond the fault position by 5.00 s, and A's two endpoints at 5.00 s differ by at least **0.25 m**. Archive both sets of measurements. A discrepancy in matching leaves the comparative claim inconclusive even if the stop is measured.

### Held-out obstacle turn

- Same verified room, unused start/heading seed **108** for this pilot family, and **18.00 s** horizon. The moving Go2 starts near (-4.8, -2.8) m aiming north, the parked Go2 near (4.8, 2.8) m. Use the authored bend **(-4.65, -0.20) m** and goal **(-3.15, -0.20) m**. Require the direct start-to-goal route to fail the existing continuous clearance check and the two-segment route to pass it. Use the existing waypoint follower and motion guard. The bend is supplied by the experiment.
- Require the horizon, positive guarded translation, at least **2.50 m** net A displacement, a recorded position within **0.55 m** of the bend before first coming within **0.35 m** of the goal, and final goal distance at most 0.35 m. Require camera coverage gain of at least **0.01** absolute fraction, B inside the same reserve, zero falls and zero obstacle or inter-robot contact episodes. Preserve the observed failure if any criterion misses. Do not adjust the seed, route, speed, guard or thresholds after seeing motion.

Run both with `scripts/validate_exploration.py` using fresh ignored output directories. Verify top-view replay and record elapsed simulation time, wall time, coverage and contact results. Focused tests must cover single-shot withdrawal, latched idle commands across later valid frames, route admission, preserved camera-path dispatch, and source provenance. A behavioral failure, operational safety certificate, camera-only localization test and wider exploration acceptance are separate outcomes. Existing simulator and CPU analysis are preferred for matching the archived control. GPU changes belong to a separate matched performance experiment.

## Measured withdrawal and matched control

Criteria `401f051`; live revision `b000f20d1a0100e35da1131c8755fb2da52c14d0`, MuJoCo 3.6.0, `OMP_NUM_THREADS=2`. The withdrawal reached **5.00 s** over 2,500 measured physics steps in 208.79 s wall time. Diagnostics were saved December 4, 2026 at 17:34:51 Eastern. Top-view verification completed at 17:35:59 Eastern.

- At 3.00 s A was moving at **0.253 m/s** over the preceding 0.10 s. The binding was revoked on schedule and both robots received zero translation and yaw on every remaining decision. The simulator continued for two seconds after the fault.
- A's maximum coast was **0.0853 m**. Its final quarter-second planar path length was **0.126 mm**, at **0.505 mm/s** mean. B stayed within **0.0129 m** of its authored spawn. There were zero falls, zero obstacle or inter-robot contact episodes, and eight foot-floor episodes. Coverage reached **47.9085%**. All nine withdrawal checks passed.
- The archived prior-enabled control matched the resolved sample, prior grid, pose source and waypoint. Prefix commands, body positions, timing and coverage matched exactly. The control advanced **0.4959 m** after the fault time. The endpoints differed by **0.4131 m** at 5.00 s. Control coverage at that time was **47.9902%**. All seven pair checks passed.

Local evidence is `outputs/exploration-planning/scene-prior-withdrawal-transfer-01/withdrawal-01/`. The report SHA-256 is `f3f29cdcba9b2c6130a504efd91ec9008bb779f2c24c6628a22615915a1685ea`. The video SHA-256 is `83d3452363660470859c47c626931fef03f343de69f2ee608b639a4c44dd8ec7`. All 501 body samples matched replay exactly and all 351 video frames decoded. The comparison can be reproduced with `python -m scripts.verify_scene_prior_pair --control <original pilot directory> --withdrawal <new withdrawal directory>`.

## Held-out attempt 01 and correction criteria

The first held-out run used `b000f20d1a0100e35da1131c8755fb2da52c14d0` with the same package and thread settings as withdrawal. It reached **18.00 s**, recorded 9,000 physics steps, and took 796.93 s of episode wall time. Diagnostics were saved December 4, 2026 at 17:49:51 Eastern. Top-view verification completed at 17:52:57 Eastern.

The direct route was refused and the prescribed polyline passed preflight. A moved **0.837 m**, came no closer than **1.795 m** to the bend, and finished **2.314 m** from the goal. These three frozen checks failed. Coverage rose from **50.3922% to 58.9379%**. B stayed within 0.0129 m of spawn. There were zero falls or external contacts. At **3.85 s** the first obstacle-clearance refusal occurred. The guard issued zero translation and yaw on the last **1,415** decisions while the simulator continued. The attempt produced a conservative stop and a verified video. Local artifacts remain under `outputs/exploration-planning/scene-prior-withdrawal-transfer-01/held-out-01/`. Replay matched 1,801 body samples exactly. Video SHA-256 `5f667792fedaf59097dec298c458ee6889b24d2e6a4ff1322aaa163a7ffc20f8`.

The controller received the bend and goal together. `WaypointRunner.get_velocity()` targets a point 0.50 m along the next segment from its closest waypoint. With the bend first in the input, the initial target was (-4.15, -0.20) m, already east of the bend. This explains why the controller steered toward the column even though the admitted polyline ran farther west. The guard trace records rejection of that motion. A separate diagnostic using the archived grid also found that the first chord to the lookahead point failed a clearance check at the planning radius plus maximum modeled drift, while the authored polyline still passed. That check is explanatory and supplies no new motion bound.

For one corrected attempt, supply the existing follower one leg endpoint at a time. Advance only after the existing 0.25 m arrival test for that leg. The transition keeps the resulting idle command, and the following command still goes through the same motion guard. Record the active leg. Freeze the original seed, scene, bend, goal, horizon, guard settings, nominal speed and all checks verbatim. Validate the one-waypoint and withdrawal cases with focused regressions before rerunning the held-out case. Preserve attempt 01 and use `held-out-02` for a fresh full validation.

## Held-out attempt 02 at the corrected revision

The retry used `cb123ee693cd873ad6f669547c0550e6a3e7b8ac`. The original start sample, recorded initial pose and coverage, route, model identity, margin configuration and pose source matched attempt 01. The retry reached **18.00 s** over 9,000 measured physics steps in **542.65 s** episode wall time. Diagnostics were saved at 01:59:09 Eastern on December 5, 2026. Video verification completed at 02:01:02 Eastern.

| Frozen criterion | Measured result |
| --- | --- |
| Reach the 18.00 s horizon | 18.00 s with horizon termination |
| Require a detour and admit its polyline | Direct route refused. Authored polyline admitted. |
| Guarded translation and at least 2.50 m net displacement | 1,449 guarded translation ticks and **3.009 m** net displacement |
| Bend within 0.55 m before goal within 0.35 m | Handoff to leg 2 at **10.08 s** with a zero translation and yaw command. Closest recorded position to the bend before goal proximity was **0.069 m**. First goal proximity at **16.28 s**. |
| Final goal error at most 0.35 m | **0.167 m** |
| Coverage gain at least 1 percentage point | **50.3922% → 75.5556%**, up **25.1634 percentage points** |
| Parked reserve and zero falls or external contacts | B stayed within **0.0129 m** of its authored spawn. No falls, obstacle contacts, or inter-robot contacts. Eight foot-floor episodes. |

All ten checks passed. The guard recorded one initial velocity-observation hold and 1,799 subsequent clear decisions. The standard camera-path and withdrawal checks were part of the **86** passing focused regressions. Provenance passed for 85 components, 597 files, and 59 primary sources, with all **16** checker tests passing. The withdrawal and matched live evidence remain attributed to `b000f20`.

Local evidence is `outputs/exploration-planning/scene-prior-withdrawal-transfer-01/held-out-02/`. The report SHA-256 is `aadb39aad2ae1cb7c36bdb60fe5fb6816ea5360dbf3e287b32c133cabe76d317`. The video SHA-256 is `921be27be659d8c497e5ff10d6a41facf26e0b2a7b7d1205812d5a45d23b6db8`. All 1,801 body samples replayed with zero positional difference. An independent decoder read all 1,001 video frames at 1600×900 in both held-out attempts. Playback duration is 40.04 s including holds. The original failed attempt remains archived separately.

The three checks establish observed stopping on withdrawn prior, isolation of prior availability during the matched portion, and useful motion on a second fixed route using the corrected controller. The evaluation remains simulator-only on one authored room fixture. Camera-derived pose and occupancy evidence still need #12 and #14. The wider coverage, repeatability, map semantics and subsequent motion requirements remain under #9, #11, #13 and #19.
