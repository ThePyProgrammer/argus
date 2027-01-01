# Proposed local navigation and global mapping contract

## Decision under issue #9

Argus should explore unfamiliar environments with onboard sensing, without
requiring a surveyed marker layout or an authored obstacle map. The existing
absolute pose/map upper-bound policy remains the reference implementation and
its existing issue criteria remain open. This document proposes a separately
versioned local-relative evidence contract and an independent global mapping
contract. It does not activate movement authority or assume that the new
contract is achievable with the current sensors.

The [previous live simulator experiment](../notes/exploration-cooperative-body-reservations.md)
established useful two-robot movement and response to information withdrawal,
but both body positions and the obstacle region came from the simulator. The
[camera redundancy experiment](../notes/exploration-dual-camera-walking-pose.md)
obtained both poses from actual RGB images, with 20/20 candidates and ten
matched pairs, but required fixed surveyed markers in the room. Neither
experiment verifies a general marker-free clearance source. Three earlier
absolute-policy exploration runs ended at zero measured physics steps because
the required certificate was unavailable. These results justify evaluating a
different evidence scope without discarding the earlier counterexamples.

## Why a local frame is useful

When a robot walks past a table it needs to know the table's position relative
to its body, including enough room to finish stopping. Coordinates in an
external surveyed map are useful for long-term goals, map sharing and revisits.
A global position or heading error does not necessarily change the relative
position of a robot and a surface observed together.

If `G` is any common proper rigid change of world frame, `T_WB` is the
world-from-body pose and `T_WC` the world-from-camera pose at the same exposure,
the nominal local observation satisfies

```text
(G T_WB)^(-1) (G T_WC) p_C = T_WB^(-1) T_WC p_C
```

This is a conditional coordinate identity. It cancels only a common change of
frame and assumes those transforms refer to the same physical body and
exposure. It does not cancel depth, camera mounting, relative motion, history,
latency, terrain, collision geometry or peer-placement errors. It is not a
proof that a depth pixel establishes a free swept volume. A previously placed
obstacle whose error differs from the current body's error still needs its
own placement allowance. With unaided natural features and inertial sensing,
global origin and heading can be unobservable even when local relative
estimation works.

Research context for the proposed design, not evidence of an Argus
implementation or certificate:

- Fankhauser et al., *Robot-Centric Elevation Mapping with Uncertainty
  Estimates* (2014), uses local terrain measurements and relative pose
  uncertainty for legged robotics. An elevation surface alone does not prove
  full 3D collision or overhead free space. [Primary paper](https://infoscience.epfl.ch/bitstreams/dfde2c54-2ef1-4a68-a39d-14bca3a5152d/download)
- Fox, Burgard and Thrun, *The Dynamic Window Approach to Collision
  Avoidance* (1997), motivates command admissibility based on the ability
  to stop within known clearance. Its synchro-drive model is not a Go2
  gait/stopping bound. [Primary paper](https://publications.ri.cmu.edu/storage/publications/pub_files/pub1/fox_dieter_1997_1/fox_dieter_1997_1.pdf)
- Campos et al., *ORB-SLAM3* (2021), demonstrates natural-feature visual,
  visual-inertial and multi-map SLAM. It motivates candidate comparison,
  rather than selection of a mandatory backend. [Primary paper](https://arxiv.org/abs/2007.11898)
- Yang and Huang, *Observability Analysis of Aided INS with Heterogeneous
  Features of Points, Lines and Planes*, examines global translation and yaw
  observability when position/reference measurements are absent.
  [Primary paper](https://arxiv.org/abs/1805.05876)

## Proposed responsibilities and authority

| Layer | Owns | Required unavailable behavior |
| --- | --- | --- |
| Local perception | Current RGB-D, calibration, capture identity, support for obstacles, terrain and free/unknown volume | Invalid, stale, occluded, unsupported and unobserved volumes remain unknown; no assumed clearance |
| Local state and map | Current body-relative evidence, short-lived locally anchored history with bounded age and relative registration error; sensor/mount, floor, peer and body support | Loss/staleness invalidates affected local evidence; discard only within an explicit local lifecycle, never silently repair the global map |
| Local command guard | Candidate velocity/turn, complete swept body and stopping envelope, observed local evidence, bounded drift, sensing/compute/command age and peer motion | Fail closed for missing current support; allow slowdown or an observation-seeking maneuver only if its own complete stopping volume is supported |
| Global localization and per-robot map | Natural-feature and/or depth-based relative pose estimation, keyframes/submap history, loop closure and revisioned global pose candidates | Mark lost/unanchored/ambiguous status; retain historical geometry and uncertainty, preserve the existing rank-history latch and withhold invalid transforms |
| Team mapping and exploration guidance | Register independently framed robot submaps where overlap supports it; allocate goals using only valid map/frame relationships and send local goal hints | Keep disconnected maps separate; reject ambiguous/insufficient overlap; stale or unavailable global goals have no local movement authority |

The local motion consumer must never read MuJoCo world pose, simulator geom
lists, authored room obstacles, or evaluator coverage to authorize commands.
Reference/score data may exist in diagnostic records only. The global policy
may legitimately be marker-free with an arbitrary local map origin; uncertain
alignment or drift must be represented. Do not insert a simulator-truth world
seed for convenience. Actual physical calibration and suitable sensor evidence
are still needed for every claimed measurement domain.

An eventual global loss may withhold global map updates while a separately
qualified local permission remains current. A global reset must not clear an
existing rank-loss/history latch or make stale map data trustworthy. A local
epoch reset can retire its own observations only through a new evidence
lifecycle; it grants no authority by itself. Keep the absolute policy and
refusal behavior available as the established baseline.

## Where to begin in the existing code

1. **Freeze an experimental policy and decision scope under #9.** Define
   typed local evidence, frames, time/epoch, applicability, deterministic vs
   empirical vs probabilistic semantics, limits and refusal reasons. Decide
   which specific local free-space claims the current depth camera can
   support. Preserve the current clearance margin and audited body volume,
   and state the remaining evidence and risk policy explicitly. No runtime
   authority until the applicable local evidence contract is justified.
2. **Qualify marker-free local observations (#14/#19).** Inspect
   `src/bridge/multi_bridge.py::_capture_frame`, `src/bridge/sensor_types.py`,
   `src/bridge/depth.py`, the retained categorical evidence and E33–E37
   free-space counterexamples. A current valid depth sample is a surface
   measurement, not automatically a witness over a whole region. Derive or
   explicitly restrict the supported first-return/collision-detectability
   domain, including blind regions, occlusion, floor and skinny/hidden
   obstacles. Review the actual front-camera geometry and initial body/stop
   sweep before deciding if an extra view is necessary. Use no environmental
   markers in the local-navigation trials. Explore synchronized IMU/leg
   odometry for short-relative state if available: the multi-robot capture
   currently returns RGB-D and nominal mount but does not populate
   `imu_readings`, while the single-robot bridge has an IMU path. Any added
   source needs calibration, timestamp, slip/bias and failure tests.
3. **Compose local evidence and the existing motion guard (#13).** Inspect
   `src/exploration/pose_uncertainty.py::PoseMapUncertainty`,
   `src/exploration/exploration_loop.py::_update_slam`, `_guard_state`,
   `planning_grid`, `step_once`, and `src/control/motion_clearance.py::MotionClearanceGuard.filter`.
   Current `_update_slam` requires the absolute pose/history evidence before
   admitting points and the guard consumes that same permission. Add a
   separately selected local evidence entry point with an explicit local
   observation anchor, local history and complete projected stopping support.
   Keep local obstacle/free/unknown ownership in #19 and floor/low-feature
   ambiguity in #10. A peer is a dynamic obstacle: a body hidden from all
   views cannot be assumed absent. Require fresh directly detected peer
   geometry/relative placement or a justified communication-based reachable
   envelope before entering potentially shared space; stop where unsupported.
4. **Decouple global mapping (#12/#20).** Inspect
   `src/slam/slam_pipeline.py::process_frame` and `surface_odometry.py`:
   retain the existing ICP reference and rank guards, but explicitly initialize
   each experiment's map frame without a truth pose. Compare natural RGB
   feature/RGB-D tracking, relative depth ICP and calibrated inertial/kinematic
   fusion case by case. Retain capture identity and independent submap history.
   `src/coordination/merge_strategies/icp_union.py` currently deduplicates
   same-coordinate voxels and passes through poses. Under #20 verify frames,
   overlap and registration before joining robot maps; `#21` handles accurate
   capability names. Do not make the merged map a clearance oracle. Global
   loop corrections should change revisioned transforms with explicit observed
   evidence and preserve source history, not silently rewrite admitted local
   clearance.
5. **Use the observation/map timeline (#33)** to show actual RGB/depth,
   current local scan, local admitted evidence, raw/global accumulated surface,
   and team registration/merge. A map can have diagnostic surface points while
   its planning evidence is unavailable. This is especially useful for
   visualizing rank/visibility loss and differing local/global availability.

## Proposed first validation sequence

Freeze numeric acceptance and domain per stage before new outcomes. The
following is an ordered starting plan, with candidate acceptance screens rather
than newly adopted safety limits.

1. Offline/local model fixtures: test rigid common-frame-change invariance
   of local relative geometry and guard decisions, separately perturb relative
   motion, mount, depth, sensor time and historical positions, and verify that
   unsupported free volume or an occluded peer refuses motion. Preserve the
   existing global rank/history failure and check it cannot alter local map
   ownership. Use independent analytical geometry or raw observation oracles;
   truth is diagnostic only. Require exact same-frame command decision under
   common rigid frame changes within the frozen numerical tolerance, and no
   accepted command for any deliberately unsupported stop volume.
2. First live marker-free case: one active robot in the unchanged obstacle
   fixture, with any peer explicitly separated/observable under the declared
   contract. Compare the earlier all-stop absolute policy to the experimental
   local policy and the archived model-assisted control. Freeze a meaningful
   progress screen (candidate 1 m net over a 10 s episode where the start and
   route are feasible), actual complete stopping path/unknown support, zero
   falls and external contacts, actual coverage, error/exceedance and replay.
   If necessary surface/body evidence is absent at bootstrap, preserve the
   refusal and do not claim the progress criterion satisfied.
3. Marker-free fault comparison: hold local sensor evidence constant and
   selectively withdraw global localization/goal binding; check that valid
   local-only permitted actions can still progress under the frozen policy.
   Then withdraw the actual local evidence and verify zero command and
   measured conservative coast/settling within the predeclared envelope.
   Stale local data, blind reverse/turn, missing peer and conflicting map
   frames must remain conservative. Compare exact prefix commands and body
   states when the protocol admits matching controls.
4. Global map and two-robot experiment: qualify natural-feature/depth/IMU
   options against independent diagnostic relative and trajectory error
   measurements, local-map usefulness after global degradation, overlap
   registration, separation of disconnected maps, and shared-map correction
   without downgrading local evidence. Freeze actual targets and peer-motion
   fault cases separately. Report map completeness/representation, relative
   transform error, unavailable/false accept rates, travel, contacts, falls,
   stop reasons and timed coverage. #11 still owns extended/repeated/held-out
   exploration and any allocator readiness conclusion.

Use `scripts/validate_exploration.py` with a fresh directory for every live
exploration, preserve all attempts and export/verify the coverage top-view
video as well as the #33 observation timeline when available. No motion policy
is changed by this document. Profile before considering GPU acceleration and
retain CPU/reference execution and explicit backend/domain identity.

## Proposed issue ownership changes

| Existing issue | Revised focus and next deliverable |
| --- | --- |
| #9 | Parent design decision and integration: freeze local-relative versus global evidence/permission contracts, useful marker-free motion and global-loss/local-loss comparisons. |
| #12 | Marker-free relative odometry and global pose/map evidence, including frame and loop-closure validity; keep the existing absolute accuracy evidence as a separately scoped optional/reference contract. |
| #14 | Onboard measurement calibration, capture and relative-source validity, depth region and body/peer observability; surveyed markers are optional diagnostics, not a required exploration setup. Deliver the relevant source evidence to #12/#13/#19. |
| #13 | Local navigation execution authority and uncertainty composition through the stopping tail; separately retain global history and frame correction obligations. |
| #19 | Local occupied/free/unknown domain and temporal/conflict rules first, then persistent global representation. Preserve unknown for all unsupported regions. |
| #20 | Independent robot submaps, observed inter-robot registration/loop closures and a properly labeled common global map. |
| #10 / #11 / #21 | Retain their existing low-feature, sustained-validation and naming/capability ownership; validate the new local/global contract where relevant. |
| #33 | Passive live/replay inspection of source observations, local/global maps and merge events. |

These are the proposed workstream amendments to the existing issues. Preserve
the original checklists, reproducible evidence and dependencies until the
new risk and acceptance contract is explicitly reviewed under #9. Do not
retroactively declare the absolute-policy criteria complete or close any
parent on the strength of an experimental local success.
