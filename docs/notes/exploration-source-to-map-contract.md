# Source-to-map evidence handoff (E23 / #14, #12, #13, #19, #21)

November 30, 2026. Start `9110ed9a841e85e2011570cf06aa2c2244491f90`, clean working tree apart from inaccessible ignored caches. Read AGENTS.md, the independent-evidence plan, pose-evidence validation, current #9/#12/#13/#14 and #19/#21 records. The user prioritised an implementable mapping contract over another isolated numerical refinement. The previously proposed actual-camera transfer campaign remains necessary but is not run or claimed here. No new sensor is required by this decision.

## Decision and claim separation

Current downstream contribution: [E32 retained surface grid](exploration-surface-evidence-grid.md)
consumes the later E29/E30 actual empirical history in a verified bounded cover
with original support/stamps and a constrained offline frontier/planner adapter.
It preserves the claim distinctions below: no supported free cell, physical
collision occupancy or operational route follows from a surface sample.

[E33 actual-camera free-space audit](exploration-free-space-source-audit.md)
now supplies fixed near-clip/small-feature/excluded-collision counterexamples and
a visible control for the existing Go2 camera path. Changed configurations refuse
through E29. Whole-region visibility and sensing-to-collision coverage remain
missing actual-source premises; no positive free witness is manufactured.

[E34 nominal collision/visual correspondence](exploration-collision-visual-correspondence.md)
adds complete same-rigid-body candidate accounting and concrete separating
points for the qualified Go2 model geometry. Association/protrusion diagnostics
do not certify visual-solid containment, pixel visibility or collision-free volume.

[E35 complete nominal collision-volume cover](exploration-collision-volume-cover.md)
now provides an independently checked complete upper component from nominal
collision volumes to their full same-body mesh surfaces, including interiors.
It is not proximity to observed points. It supplies neither a source-level
representation bound nor first visibility, empty-space or collision permission.
No current source-to-map field gains operational validity from this component alone.

Later contribution: [E27 experimental provider and consumer](exploration-empirical-provider-policy.md)
adds an explicitly empirical sensing-surface sample packet for the four exact
unstepped E26 configurations. It preserves the v1 interface below and still
provides no first-visible, empty-space, collision or production-map permission.

This contribution defines and implements a **source-side preflight contract**, not #19's complete map representation, an inverse sensor model, a new navigation policy or a completed #12 provider. Current production admission and the approved empirical direction remain unchanged. The new API is initially unregistered; current source records explicitly refuse all operational updates. Synthetic positive cases exercise interface conformance only.

| Claim | Meaning | Evidence actually available | Permitted consequence |
| --- | --- | --- | --- |
| Sensing-surface proximity | A returned point is close to at least one sensing surface | E22 finite fixture surface consistency; dense candidate passed its reserved fixtures | Diagnostic sample/support only, within those fixtures; no production error bound |
| First-visible surface | The return corresponds to the nearest relevant surface for the admitted ray/sample footprint, allowing all occlusion/resolve alternatives | Conditional visibility mathematics exists; actual source relationship and complete nearer cover remain unestablished | Unavailable for actual-source mapping |
| Observed empty volume | A specified **3D region** contains no relevant sensing geometry under the declared evidence basis and uncertainty | Not established for actual source; E22 proximity is insufficient | No ray clearing, no free voxel/column from proximity or missing returns |
| Physical collision clearance | Relevant physical collision volumes, robot body, history and future swept motion remain separated | Sensing/collision transfer and complete #13 composition unavailable | No movement permission; #13 retains ownership |

These are different claims, not successively stronger names for the same measured distance. A first return on one ideal line says nothing about the rest of a finite voxel. An empty sensing region need not be empty of collision geometry. An existential nearby surface can be behind an unseen occluder. A floor sample and a past body centre do not establish an empty body-height column or future stopping corridor.

## Actual sensor-to-decision path and admitted domain

`MultiRobotBridge._capture_frame()` renders RGB/depth, calls `clean_metric_depth()`, attaches nominal mounting, simulator camera truth and a relative simulation timestamp. It exposes mutable model/data and has no owned-session receipt. `SLAMPipeline.process_frame()` uses `depth_to_pointcloud(..., max_depth=10.0)`, prepares a cloud, runs relative ICP and seeds once from explicitly uncertified simulator truth. `DepthOnlyEvidenceProvider` returns unavailable. `ExplorationLoop._update_slam()` checks rank/absolute evidence before floor classification and navigation insertion. `OctoMapBuilder.insert_scan()` accumulates surface samples; `sensor_origin` is unused. `project_voxels_to_2d()` gives occupied columns precedence over floor/trajectory support and leaves the rest unknown. These are current operations, not a probabilistic OctoMap inverse sensor model.

Actual configured benchmark domain: 320x240, nominal vertical FOV 70 degrees, `fx=fy=height/(2*tan(35 degrees))`, `cx=159.5`, `cy=119.5`, cloud configuration `1` (camera X right, Y up, negative Z forward). Depth is **axial metres**, not Euclidean range. Bridge validity is finite `z>0`, `z<0.99*far_clip`, `z<=20`; cloud admission further requires `z<=10`. Zero means invalid/missing, never measured empty. Near clipping is about .008 m and far clipping about 80 m for extent 8; no implemented .2 m lower admission exists. Nominal ray norms reach about 1.533754; the old restricted `<=1.4`, .2--3.5 m derivation does not cover this viewport/range. Actual reference/empirical support must bind this full domain or reject unsupported samples explicitly; this contract adds no silent masking or threshold change.

The current benchmark draws robot visual meshes and environment boxes. Render group inclusion, per-pixel visibility and physical collision activation are distinct. The prior static review found 66 included meshes/11 boxes, 46 nonzero-contact-mask shapes excluded from drawing, and no explicit contact pairs. That is not a measured visual/collision offset or a proof of active collision behaviour. Preserve these shapes and obstacles; configuration hashes alone cannot establish their relationship.

## Implementable v1 interface and trust boundary

`src/slam/source_map_contract.py` will define immutable, JSON-safe records and `assess_map_request()`. It accepts no simulator truth, estimated pose or map writer. This version has only two origins: `actual_source_unavailable` and `synthetic_premises`. No string/boolean can select an established positive actual-source origin. A future positive provider needs a separate reviewed verifier/admission policy and version; serialised metadata is never an acquisition capability.

| Field/group | Units / meaning | Validity / refusal |
| --- | --- | --- |
| `ObservationIdentity` | Source, acquisition lifecycle, localisation lifecycle, capture ID/sequence/epoch, robot, camera, configuration SHA256, RGB/depth digests, clock ID, camera frame ID, target map frame ID; exposure time in simulation seconds | All must match the expected observation, including time/sequence. Different frame/lifecycle/capture/configuration/clock/bytes is refused, never silently transformed/relabelled. IDs/digests describe identity, not accuracy or freshness proof. |
| `AdmittedDomain` | Width/height pixels; `pixel=(column,row)`; intrinsics digest; configuration digest; cloud convention; near/far clips and inclusive maximum axial depth in metres | Require valid pixel indices, finite positive axial depth, depth below the sanitiser far threshold, at/below bridge/cloud maxima and at/above near clip. A domain record is a declared applicability check, not a certified renderer calibration. |
| Claim levels | Separate `capture_binding`, `absolute_pose`, `surface_proximity`, `first_visible_surface`, `empty_sensing_volume`, `collision_representation`; level `unavailable`, `empirical_fixture` or `synthetic_assumption`, with evidence artifact/reference ID | No implicit promotion across claims/classes. Current actual-source record has all roles unavailable. An owned-session binding alone supplies no metric/ray/geometry role. E22 empirical fixture metadata is not bound to actual production capture. |
| `surface_support_radius_m` | Nonnegative local-camera 3D support radius, including admitted point/intrinsic error | Synthetic value only in v1. Not an occupied-cell certainty, pose bound or `point_measurement_bound_m`. Actual metric fields remain null. |
| `empty_sensing_volumes`, `empty_collision_volumes` | Explicit closed, positive-volume axis-aligned boxes in this capture's camera frame, metres; source has already accounted for its uncertainty and boundary exclusions | A request must be wholly contained in one supplied region; no bounding-box union that fills gaps. A line/open ray prefix cannot certify a finite cell. Endpoint/occluded/behind-surface cells outside the volume are refused. |
| Geometry IDs | Versioned sensing/collision representation identities, plus explicit collision-transfer claim | Equal-looking names are not evidence of containment. Sensing-free region alone refuses collision-free requests. A collision-free region is still not body/motion clearance. |
| Decision time, uncertainty, max age | Simulation seconds, same clock; default maximum age .010 s | Require `0 <= now-exposure`, and age plus declared clock uncertainty <= limit. Backwards/nonfinite/wrong-clock/stale cases refuse. Wall cost reported separately, never used to disguise age. |
| Result | `refused` or `conditional_only`; explicit refusal reasons, source support kind | `operational_updates_allowed=false`, all accuracy bounds null. `conditional_only` means synthetic premises meet preflight, not a map update or navigation capability. |

Every positive synthetic role must retain its artifact ID. Actual-source builder consumes the existing typed unavailable `PoseSensorEvidence` and publishes its seed/rank/lifecycle reason, provider status and declared observation/accepted-reference times along with missing capture/domain/geometry roles. Declared provider timestamps are not capture attestation. It must not accept E22, a conditional visibility record or an arbitrary dictionary as an actual verified source. No fabricated capture identity or zero historical bound is supplied.

A future positive #12 payload must additionally publish the independently justified estimated/reference camera transform and its direction (`map_from_camera`), translation allowance in metres and SO(3) attitude allowance in radians, point/intrinsic allowance in local 3D metres, camera-to-body mount transform/error and rigidity domain, per-role evidence class/status and artifact digests, permitted association alternatives, geometry/configuration manifests, expiry and fault exclusions. Empirical allowances must retain their frozen evaluation/domain reference and remain distinct from certified bounds. Configuration applicability must cover actual intrinsics, quality, clipping, pixel/axis conventions, software/driver and geometry/assets, not merely an XML filename. #13 combines these with retained history; v1 returns null operational bounds rather than fabricating those positive fields. Adding a future verifier is an explicit remaining deliverable, not something strings or digests here implement.

## What #12 publishes; what #19/#13 consume

Proposed source-side operation semantics, **pseudocode, not production mapping**:

```text
missing/invalid/stale/mismatched source -> no update; new space stays unknown
point + surface + pose + capture applicability -> occupied surface SUPPORT only
first-visible relationship + explicit empty 3D sensing region -> sensing-free SUPPORT
that support + collision transfer + explicit collision-empty region -> collision-free SUPPORT
#13 placement/history + #19 selected update model -> eventual map evidence
#13 body/mount/stopping/future-motion + existing guards -> eventual motion decision
```

For occupied evidence, #19 must identify occupied **sample support/candidate cells**, accounting for measurement and placement error, rather than claim every point of a voxel is physically occupied. An existential surface witness does not establish unique object identity or a complete obstacle cover. This contribution does not select #19's full categorical/probabilistic update model. Conservative support obstacles must not delete existing obstacles or erase contradictory returns.

For free evidence, absent samples, invalid/no-return pixels, a good ICP fit, floor labels, trajectory stamps and E22 proximity alone are insufficient. Selected ray mapping would need an actual first-return/ray-footprint relationship and uncertainty-aware volume evidence; nominal pixel-centre rays cannot be assumed. Provider-local boxes are already conservative claimed empty regions, not boxes enclosing possible occupied surfaces. #19 must map them into entire target cells/columns with #13 placement uncertainty; intersection of a cell with an empty region is insufficient. Preserve occupied precedence and retain conflict history; refusal does not erase earlier occupied support or relabel a persistent map without #13's expiry policy.

#12 owns independent absolute pose (metres/radians), seed/reference/association/domain applicability, capture binding and pose/point evidence publication. The v1 handoff deliberately **cannot** publish a positive actual source. #13 owns uncertain camera-to-map placement, retained observation allowances/correlations, mount-to-body conversion, old/imported map identity, reset/reintegration, dynamics/expiry and future body/stopping motion. #19 owns selected map semantics, full-cell coverage, occupied/free conflicts and unknown handling. #10 owns floor/low-feature ambiguity. #21 owns accurate public names/capabilities and aliases; this is a contribution, not all seven method migrations.

On a refused observation, do not add new occupied/free operational evidence, infer free from absence, clear obstacles, reset the rank-loss latch or assume an empty old map. `unknown` describes the unsupported new query/update; it is not an instruction to overwrite the existing map.

## Frozen conformance criteria before implementation outcomes

1. Current actual unavailable provider (seed, missing depth, rank loss, reset) produces no operational updates and preserves null accuracy fields, no invented capture/configuration, and the original provider reason. Empirical/conditional diagnostics cannot be supplied as typed actual-source evidence or promoted to a certificate.
2. Synthetic positive conformance cases have explicit per-role assumptions/artifact IDs, identity/domain and finite region/radius data. They may return `conditional_only`, always `operational_updates_allowed=false`; actual and synthetic outputs remain machine-distinguishable.
3. Occluded foreground/back wall fixture: exact point-on-back-wall proximity must not clear any region before the wall without first-visible AND explicit empty-volume evidence. A first-hit assertion alone, missing return, zero/negative/nonfinite depth, empty/zero-volume support, or a cell intersecting but not contained in support cannot grant free support. Behind-surface and endpoint-crossing boxes refuse. Never drop nearer occlusion alternatives based on a good surface fit.
4. Match every identity field independently; refuse mismatches, stale age, backward time and malformed values. Test exactly .010 s inclusive and just beyond, with clock uncertainty included. Test viewport/range boundaries (0/319 columns, 0/239 rows, 10 m inclusive, above 10 m refused; no false .2 m minimum). Test sanitiser far-boundary exclusion separately.
5. Sensing-free synthetic support without collision transfer refuses physical-free support; differing visual/collision extents produce a concrete gap even for exact sensing geometry. Even synthetic collision-free support cannot authorise `motion_clearance`. Floor/trajectory-only evidence cannot supply an empty sensing volume.
6. Validate actual compiled benchmark camera/intrinsics/clips/groups without new render outcomes or stepping. Record exactly what that static check establishes. Run source/map/consumer/rank/floor/frontier regressions and required provenance checks; no redundant live all-stop attempt.

No finite case count becomes a calibrated probability or certificate. No thresholds, obstacles, clearance margins, permanent rank-loss, seed provenance or clock policy change. If later production behaviour changes, freeze its criteria and follow the required live video workflow.

## Completion and follow-on work

- [x] Implement and validate this source-side schema/preflight and current unavailable adapter.
- [x] Publish verified partial contribution on #14/#19/#21 and coordinate #12/#13.
- [ ] Validate the dense candidate on actual cameras/meshes with newly frozen reserved transfer cases; bind source configuration and capture lifecycle. This E23 contract does not claim that campaign ran.
- [ ] Deliver actual independent pose/mount/association/source evidence and explicit empirical admission under #12/#14.
- [ ] Select/integrate #19's full update model and #13 history/body/future-motion composition; validate useful behaviour under #9.

Only the first two items are the contribution of this change. #14/#19/#21 and parent issues remain open while their full checklists lack evidence.

## Implemented contribution and measured validation

Criteria committed before outcomes at `a3b0cc3`; source/tests/capabilities/provenance implemented at `7c17236`. Commits remain local/unpushed. This is an actual source-side interface contribution, not a completed source-to-map integration. The constructor has no positive actual-source origin and the current adapter preserves provider reason/status/timestamps, uncertified seed and permanent rank-history loss without fabricating capture identity.

### Explain it to me like I'm 10: before and after

A dot on a wall does not tell us whether something is hidden in front of it. We now have separate fields and checks for a surface dot, an empty region and collision geometry, so a future map implementation can ask for the evidence it actually needs. Current camera evidence still cannot answer those operational questions. Hypothetical test answers are clearly labelled.

| Ordered event | Before | After, actual code unless stated synthetic |
| --- | --- | --- |
| 1. Describe source claims | Source/conditional/empirical records exist separately | **One source-side contract separates four different geometric claims and their missing roles** |
| 2. Identify/apply a capture | No mapping-specific preflight schema | **Source/acquisition/localisation/capture/bytes/configuration/clock/frame/domain checks**, synthetic conformance only |
| 3. Interpret surface proximity | No explicit source-to-map consequence in one API | **Surface support cannot imply empty volume; actual source refuses all updates** |
| 4. Request free/collision support | Future #19 update design open | **Whole-region and explicit representation-premise checks**, never motion permission |
| 5. Describe existing voxel store | Historical OctoMapBuilder API/docstring | **Accurate surface-voxel documentation and fresh read-only capability metadata**; legacy identifiers retained |
| 6. Navigate/update maps | Existing unavailable/rank gates | Same gates; **new preflight is unregistered and grants no operational updates** |

### Code changes (TL;DR)

`source_map_contract.py::{ObservationIdentity,AdmittedDomain,Claim,EmptyVolume,SourceMapHandoff}` define immutable typed local-source records. `current_source_map_handoff()` accepts the existing unavailable `PoseSensorEvidence`, not truth, E22/visibility diagnostics or arbitrary dictionaries. `assess_map_request()` returns ordered refusal reasons or explicitly synthetic `conditional_only` support. Every snapshot denies operational updates and has null accuracy bounds; no historical map zero is invented. The 10 ms age ceiling cannot be enlarged through a request parameter, and the admitted domain cannot expand the actual 10 m cloud limit.

`OctoMapBuilder.capabilities` describes actual surface accumulation, denying probabilistic occupancy, ray clearing, origin use, collision clearance and pose-error propagation. Its prior methods are AST-identical excluding docstrings. All nine protected pipeline/bridge/rank/mapping/guard source inputs compare unchanged against `9110ed9`. This covers code identity, not a new motion success result.

`tests/slam/test_source_map_contract.py` contains 59 final cases: actual-provider availability/seed/rank/reset, empirical/conditional promotion refusal, analytic near-panel/back-wall ambiguity, full-region/gap/endpoint/behind-surface checks, sensing/collision protrusion, every identity field, age/range/pixel/clock boundaries, malformed inputs, floor/trajectory-only refusal, actual voxel origin-independence/empty-insertion behaviour and two static benchmark configurations. Synthetic role assertions remain assumptions. Positive `conditional_only` cases are not acquired-source measurements or tests of map update integration.

The two static inspections compile/forward connected_rooms and cluttered_room with two real Go2 models. They check 70-degree cameras, 320x240 nominal K, actual .008/80 m clips, far-ray norm >1.53, .05 m and 10 m domain applicability, nonorigin camera positions, 66 included visual meshes and 46 excluded nonzero-contact-mask geoms with zero explicit pairs. They do not render, step physics, test pixel visibility/contact activation, calibrate meshes or execute the proposed actual-camera transfer campaign.

### Validation and completion evidence

Final **258 tests pass, one E22 campaign deselected, in 40.77 s**. The selection covers source/preflight/empirical/visibility, actual unavailable provider, pipeline and rank, voxel accumulation, historical-map and metric consumers, floor filter/tracker/diagnosis, frontier/navigation, planner and costmap. The unchanged already-completed E22 reserved campaign is not repeated or counted as new evidence. The initial 257-case regression before final boundary additions passes in 41.30 s; final 59-case conformance passes separately in 5.40 s and is included in the 258-case result. Earlier 53/64-case development runs are retained, not counted as additional independent trials.

Provenance passes **73 components/550 files/54 primary sources**; all **16 checker tests pass in 0.374 s**. Only reviewed `source-map-contract` and `voxels` content receipts were recorded against Git-resolved `a3b0cc3400cc689da596c0aa284d1b0eb2f102cc`. An initial recorder command used a mistyped full revision and was rejected before writing; the corrected command succeeded. PowerShell displayed passing unittest stderr as NativeCommandError formatting; actual process exit is zero and all checker cases report OK. No software test failure occurred.

Primary-source contrast rechecked: [OctoMap's official description](https://octomap.github.io/) explicitly describes probabilistic occupied/free/unknown octree mapping. Argus's capability statement claims none of those missing stages. No dependency install, upstream replacement or numerical mapping/control change occurs.

Local-only artifacts: `outputs/exploration-planning/independent-evidence-14/source-map-contract-01/` contains conformance/regression/provenance logs and `verification.json` with protected source hashes and the voxel AST comparison. These new conformance/static checks use zero render acquisitions/physics steps/live exploration attempts; existing selected floor tests retain their unit-render fixtures. No new live/video result is required or missing. Wall test durations above are local software costs, not source-age certification.

| Issue acceptance area | Contribution here | Still needed |
| --- | --- | --- |
| #14 actual independent source / delivery | Versioned refusal schema, actual unavailable adapter, clear geometry/domain roles and boundary tests | Actual validated source/pose/mount/association/capture evidence and delivery to #12; original checklist not cleared |
| #12 provider publication | Concrete typed handoff and positive-payload requirements, with current unavailable provenance | Reviewed positive verifier/policy and production publication; v1 is opt-in only |
| #13 history/body/future motion | Explicit ownership and capture/frame/lifecycle refusal boundaries | Transform/uncertainty ledger, map reset/reintegration/dynamics and complete body/stopping/future motion |
| #19 map information/update model | Implemented source-side prerequisites and conformance fixtures; no proximity-to-free promotion | Select full categorical/probabilistic update model, integrate it, test occupied precedence/conflicts/history/revisits/trajectory/floor and consumers |
| #21 method fidelity | Accurate voxel docstrings and machine-readable capability property, unchanged legacy identifiers | All seven method decisions, canonical labels/aliases, frontend/API/presets and saved-run migration/conformance |

No original issue checkbox is silently narrowed or marked complete. Actual-camera transfer is still the next source-evaluation gap; its new reserved cases must be frozen before outcomes. #19 need not wait to implement its selected restricted map contract and refusal behaviour, but operational integration still depends on #12/#14 and #13.

Subsequent [E24 simulated-Go2 transfer](exploration-go2-camera-transfer.md) supplies finite static normal-bridge results and a separately labelled checker reanalysis. It does not attest the capture lifecycle or provide positive actual-source publication, first visibility, empty sensing volume or collision clearance. The combined source/capture integration checkbox above therefore remains incomplete.

### Verified GitHub handoff

Published and read back exact saved field notes on [#19 mapping contract](https://github.com/ThePyProgrammer/argus/issues/19#issuecomment-7293904941), [#14 source deliverables](https://github.com/ThePyProgrammer/argus/issues/14#issuecomment-7293905435), [#21 voxel capabilities](https://github.com/ThePyProgrammer/argus/issues/21#issuecomment-7293905911), [#12 provider handoff](https://github.com/ThePyProgrammer/argus/issues/12#issuecomment-7293906346) and [#13 retained ownership](https://github.com/ThePyProgrammer/argus/issues/13#issuecomment-7293906865). Original bodies/checklists and open states of #9/#12/#13/#14/#19/#21 are unchanged. Native relationships verified: #14 child of/blocking #12, #12 blocking #13, #19/#21 children of #15. No issue closed or dependency silently cleared. Local `publication-result.json` retains exact saved notes and verification. Implementation/notes commits remain local/unpushed.
