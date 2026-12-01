# Scene-consistent shared RGB-D reference (E26 / #14 -> #12)

December1,2026. Start `6d89efe3a8aeace841a71508d9e145627db29734`, verified clean except ignored-cache access warnings. Read AGENTS.md and E23--E25 plus current #9/#12/#13/#14/#19/#21. Continue the approved simulator-only empirical direction.

## Missing premises addressed and concrete decision

E25 allows a nominal caller survey shifted6 m to produce a plausible wrong pose. Its1920x1440 reference observations cannot simply inherit E24's320x240 point measurements. Close these two **configuration/composition** gaps: derive the nominal survey from inspected static scene geometry/texture conventions and measure both pose and point consistency on **one owned1920x1440 RGB-D capture**. This is a declared unified prototype configuration; the320x240 production bridge is not changed or relabelled validated. No depth image resizing, averaging or nominal low-pixel ray equivalence is assumed. Record the larger cloud's actual costs.

The new source path must numerically inspect the actual source recipe, not merely compare metadata hashes. It has no live simulator state or camera-pose input. Validate that the supplied XML/assets/camera registry/viewport are the same immutable inputs that built the owned source; derive world corners from supported **direct-world, static** reference geoms' authored positions/quaternions, front-face geometry and encoded texture layout. Check any proposed survey against those derived corners (<=1e-12 m per coordinate, a double-precision consistency tolerance, not metrology or a runtime error bound). Reject the demonstrated6 m mismatch before image decoding. The old E25 nominal interface/counterexample remain intact.

This establishes **authored scene/survey/camera/configuration consistency in an explicitly restricted recipe**. It does not establish honest external world registration, physical survey accuracy, compiler/GPU fidelity, globally exhaustive image association, first-return visibility, empty space or collision clearance. Coherently changing the entire authorised scene/frame remains a different configuration, not a detectable physical-world error. All metric bounds and operational permission remain unavailable until a reviewed empirical #12 policy/provider and remaining roles are implemented.

## Supported recipe and refusal boundary, frozen before outcomes

- Source: existing cooperative `OwnedCaptureSession`, same camera registry and1920x1440 viewport; same source-owned exposure for RGB pose and full local cloud. Keep source implementation unchanged. Refactor only the E25 pure capture estimator into an internal reusable method so the new adapter can run estimator **and cloud extraction inside one `decide()` callback**. Existing public E25 behaviour remains. No nested transaction or separately consumed image pair.
- Camera A: explicit Go2 root-mounted camera `robot_a_cam`, robot `robot_a`, nominal FOV70, mount pos(0.4,0,.05), axes `0 -1 0 0 0 1`; reject additional/unsupported projection parameters, aliases or dimensions. Use cloud configuration1 and axial max10 m. Keep represented simulation epoch fixed through both computations; report wall costs separately. Existing private/native/plugin/malicious-renderer/GPU fault exclusions remain.
- Reference IDs20--23: exactly one `reference<ID>` geom each, direct child of `worldbody`, mesh `reference_panel`, material/texture `reference<ID>`, group2, no automatic contact masks, opaque white RGBA, explicit finite position and unit quaternion. Reject duplicates/nesting/alternative representations/material transforms. Require the canonical E25 closed-panel vertices/UVs/faces and canonical512px DICT_4X4_50 image plus128px white border, checked from actual decoded asset pixels. All references must share the supported static nominal world context. This restricted validator need not accept arbitrary MJCF.
- Inspect referenced asset/material/geom definitions and actual camera attributes, not names alone; reject changed marker code/ID, mesh, texture mapping, absent/duplicate/dynamic panels, projection/mount/configuration mismatch and malformed values. Derive the marker's encoded TL/TR/BR/BL corners from the checked .6 m panel/.4 m black-square recipe. No caller or compiled simulator camera pose enters the derived survey.
- Preserve all existing environment obstacles, camera/robot assets, rank-loss and margins. Marker panels remain noncontact fixture additions; this does not justify using sensing geometry as collision geometry. Actual source configuration identity pins full XML/assets, registry, viewport and current source versions; a digest alone is never treated as an accuracy certificate.
- No candidate: do not return cached pose/points or invent zero measurement error. Validate finite full cloud and exact admitted pixel/count correspondence; empty/nonfinite observations are unavailable/invalid. Return immutable local-camera points plus empirical pose candidate and genuine decision receipt, scene-consistency report and profile identity. No map writes or seed correction.

## Frozen evaluation and numerical criteria

The source/estimator/profile is fixed from E25, no development selection or tuning. E25 results remain historical, not newly held out. Freeze four new Go2 base states, with B fixed at(-4,2,.3)/yawpi, unchanged connected-room environment/default joints and the same fixed authored panel positions as E25:

| Reserved ID | A base XYZ metres | A yaw radians |
| --- | --- | --- |
| s-a | (-4.018,-1.988,.312) | .017 |
| s-b | (-3.976,-2.026,.287) | -.019 |
| s-c | (-4.032,-2.006,.318) | .026 |
| s-d | (-3.948,-1.983,.296) | -.014 |

Each new static unit capture must yield all four markers and a genuine common capture/epoch receipt. Require <=.002 m translation error and <=.0005 rad SO(3) attitude error, as before. The **same capture's complete valid depth cloud** (finite positive axial<=10 m, >=400000 points) must have maximum sensing-surface witness distance<=.0021002 m. No point/case/tail exclusions, resize/downsample or source/candidate/threshold changes after observation. Report missing/invalid pixels as missing, never free space. Software/report completion is distinct from empirical acceptance.

Offline reference: independently compiled visual box/mesh union and scoring camera transform only after estimation; no new truth enters a provider/estimator/map/control path. Use the existing CPU Float32 candidate index with original-double triangle witness distances, in fixed65536-point memory batches. Independent Trimesh corresponding-triangle check uses zero dimensionful tolerance as diagnosed in E24; freeze this corrected check **before these new observations**, require <=1e-9 m disagreement on every admitted point. Exact rational probes on first/middle/last/worst-witness/worst-agreement indices must also agree within1e-9 m. This checks supplied-coordinate arithmetic, not a renderer certificate, nearest/selected face, empty prefix or physical metrology. Original E24 failures stay preserved.

Tests before acquisition must cover all recipe/refusal boundaries, the6 m survey mismatch, caller context mutation, wrong source/capture/epoch, bad/empty depth and estimator failure without cached outputs. Test static corner transforms against separately authored geometry, and verify proposed survey tolerance at/over boundary. Validate cloud extraction occurs inside the same owned decision (supported writer reentry forbidden and later token replay refused). Existing E25 nominal interface tests remain passing.

Use fresh output directories and partial reports. Save **every** capture/control image/metadata, source XML/asset identities, derived survey/audit, immutable point cloud and scoring-only reference/camera geometry, candidate triangle IDs and per-point witness/oracle distances. Include every failure, actual finish time and source/render/extract/score/archive wall costs; do not hide prior unexplained wall delays or claim real-time guarantees. Unit campaign timeout600 s is a tooling setting, not an acquisition deadline. All new renders are unit invocations, zero physics/live exploration; any later live attempt still requires the prescribed video workflow.

## Handoff and completion criteria

#14 supplies measured joint source-domain evidence and a checked authored reference construction to #12. #12 still owns explicit empirical provider admission, estimate/reference discrepancy, validity/fault contract and production writer integration. #13 retains historical-map/body/mount/future-motion composition, #19 map occupied/free/unknown semantics; no new source result supplies free-space or collision clearance. #21 must describe the new capability as restricted recipe consistency plus empirical joint candidates, not world truth/safety certification.

- [ ] Implement restricted scene/survey/camera validation and same-transaction RGB/full-depth candidate output.
- [ ] Pass meaningful recipe/transaction/invalid-data/E25 compatibility regressions and required provenance checks.
- [ ] Evaluate all four newly frozen shared-domain cases; retain every failed/unavailable outcome and independently verify complete archives.
- [ ] Publish verified partial evidence on #14/#12/#19/#21 with #13 ownership. Keep original issue checklists/states open until full acceptance is supported.
- [ ] Implement complete operational empirical provider/map/motion integration; this scoped source work cannot complete that deliverable.

## Post-acquisition metadata correction

The frozen campaign completes at implementation `7e68a59`. Final review finds that the snapshot's `same_owned_capture_for_pose_and_points` field described an invariant unconditionally, even on a refused request with no outputs. Restrict that field to successful candidates with genuine binding and nonempty points; strengthen the negative tests. Keep the original report and replay-control snapshot unchanged, explicitly noting this metadata correction. No acquisition, scene, estimator, point extraction, cases or numerical criteria change; successful-case snapshots retain the same value. Targeted negative-boundary tests verify the correction, without rerendering the four cases or counting new reserved evidence. All original refused outputs already had invalid status, no candidate/points and false operational permission.
