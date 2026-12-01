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

- [x] Implement restricted scene/survey/camera validation and same-transaction RGB/full-depth candidate output.
- [x] Pass meaningful recipe/transaction/invalid-data/E25 compatibility regressions and required provenance checks.
- [x] Evaluate all four newly frozen shared-domain cases; retain every failed/unavailable outcome and independently verify complete archives.
- [x] Publish verified partial evidence on #14/#12/#19/#21 with #13 ownership. Keep original issue checklists/states open until full acceptance is supported.
- [ ] Implement complete operational empirical provider/map/motion integration; this scoped source work cannot complete that deliverable.

## Post-acquisition metadata correction

The frozen campaign completes at implementation `7e68a59`. Final review finds that the snapshot's `same_owned_capture_for_pose_and_points` field described an invariant unconditionally, even on a refused request with no outputs. Restrict that field to successful candidates with genuine binding and nonempty points; strengthen the negative tests. Keep the original report and replay-control snapshot unchanged, explicitly noting this metadata correction. No acquisition, scene, estimator, point extraction, cases or numerical criteria change; successful-case snapshots retain the same value. Targeted negative-boundary tests verify the correction, without rerendering the four cases or counting new reserved evidence. All original refused outputs already had invalid status, no candidate/points and false operational permission.

## E26 results: one measured source domain, checked nominal survey

Criteria `a28bdcc`, implementation `7e68a59`, refusal-metadata correction `41ab3cc`, all local/unpushed. All four newly reserved cases satisfy the predeclared joint empirical criteria. This closes the specific E25 loose-survey/dual-domain prototype gaps within the supported recipe; it is not operational #14/#12 completion or general accuracy certification.

### Explain it to me like I'm 10: before and after

We check how the source scene actually defines its marker panels instead of accepting any coordinate list. The source can now reject a supplied map shifted6 m from those panels. It also uses one picture-and-depth capture for both calculations, so we measure its pose and surface dots in the same configuration. These checks still do not prove that every future picture is accurate or that a space is empty.

| Ordered event | Before E26 | After, actual implementation/evaluation |
| --- | --- | --- |
| 1. Interpret survey | E25 nominal caller coordinates;6 m bias can pass PnP | **Inspect static XML geometry, canonical texture pixels/IDs and camera recipe; derive nominal corners; reject mismatched proposals** |
| 2. Compose resolutions | E24 depth320x240 and E25 reference1920x1440, different scenes/state | **Both pose and full cloud measured from one1920x1440 owned RGB-D exposure** |
| 3. Bind computations | E25 locks marker estimation | **Same lock/decision spans pose and cloud extraction**, one genuine consumed token |
| 4. Test accuracy | Separate finite evidence | **Four newly frozen joint cases all pass**, every admitted point scored |
| 5. Publish permission | Existing provider/gates unavailable | Unchanged; **empirical joint candidate and checked nominal recipe only** |

### Code changes (TL;DR)

`src/slam/scene_rgbd_reference.py::audit_scene_recipe()` checks source XML/assets/registry/viewport against the owned configuration, explicitly checks static reference geom structure, fixed layout/unit quaternions, canonical mesh vertices/UV/faces, actual PNG marker code/layout, material transforms/defaults, camera mount/FOV/projection, quality and .008/80 m clips. It derives the encoded corners from the checked authored transforms without `mjModel`, `mjData`, camera truth or current pose input. `SceneSurveyAudit.validate_proposed_survey()` rejects the demonstrated6 m discrepancy, missing/nonfinite inputs and coordinate differences beyond1e-12 m. That small tolerance is an authoring arithmetic consistency check, not an accuracy allowance.

`SceneRGBDReference.evaluate()` executes existing RGB estimation and existing `depth_to_pointcloud()` within one unchanged `OwnedCaptureSession.decide()` callback. It keeps every finite-positive axial<=10 m sample, verifies count/coordinates and returns immutable local-camera points, empirical pose and genuine receipt. Invalid/missing data has no cached pose/cloud or fabricated zero bound. `SceneRGBDResult` makes first-visible/empty/collision and operational claims false. Its successful source-domain identity is not itself an empirical provider or metrology certificate.

`OwnedRGBReference`'s pure capture computation is factored into `_estimate_capture()` for reuse. AST comparison confirms the prior computation body is unchanged apart from method argument/docstring placement; existing nominal interface and E25 bias counterexample remain. The E26 refusal metadata flag is corrected after evaluation, with negative tests; AST comparison separately confirms acquisition/audit/extraction computations are unchanged from7e68a59. No numerical rerender is required for that reporting-only fix.

### Frozen numerical outcomes

| Case | Translation (mm) | Attitude (mrad) | Maximum surface witness (mm) | Admitted points |
| --- | --- | --- | --- | --- |
| s-a | .102850 | .046633 | .691549 | 2,342,961 |
| s-b | .113012 | .059309 | .686257 | 2,370,587 |
| s-c | .166370 | .072731 | .693067 | 2,336,246 |
| s-d | .017893 | .022043 | .681650 | 2,368,543 |

All four meet2 mm/.5 mrad pose criteria and2.1002 mm surface-witness criterion with zero point-distance exceedances. **9,418,337 points** are scored with no resize/downsample/tail or case exclusions. They are correlated samples from four deterministic simulator cases, not independent trials or a population confidence claim. The separately checked zero-tolerance Trimesh oracle agrees on every corresponding-triangle query within **7.089e-17 m**. Twenty fixed/deduplicated exact rational probes agree within7.329e-17 m for witnesses and3.449e-17 m for the independent oracle. Exactness refers to supplied floating coordinates, not camera/model/driver truth.

Observed admitted axial range is **.481617540--9.677408218 m**. Configured clipping is .008/80 m and admission finite-positive axial<=10 m; these are not the same as empirical range coverage. The earlier320x240 .05/.15 m cases do not automatically validate near returns in this1920x1440 configuration. The1,640,863 invalid/zero pixels across these images remain missing, never empty-space evidence. Source point metric remains existential sensing-surface witness distance, not the selected rendered face, first visible surface or complete obstacle coverage.

The actual proposed6 m survey is refused before decoding; replay of the already consumed capture is refused. Unit tests additionally cover changed/nested/duplicated references, code/image/UV/material/camera/default/clip/quality changes, wrong configuration, tolerance boundaries, caller mutation, empty/nonfinite/partial clouds, missing pose, wrong-camera/step/reset invalidation and writer reentry. Recipe inspection does not prove an honest external world frame or globally exclude all other marker-like image patterns. Driver/cached-pixel, compiler/model/metrology and production integration exclusions remain explicit.

### Validation, complete archives and cost

**449 regressions pass in38.79 s**, three completed long campaigns deselected. Selection includes new scene/transaction boundary checks, legacy owned-reference and landmark extraction, mesh/oracle checks, capture/reference/freshness, rank/provider/map refusal, camera calibration/mount and historical-map consumers. Initial67 scene/legacy checks pass in16.53 s; final targeted67 pass in8.41 s after the refusal-metadata correction. These repeats are not additional scientific cases. No software or campaign research-criterion failures occur in E26; historical E24 checker failures and E25 archive/timing limitations remain preserved in their notes.

The campaign reporting test passes in81.73 s; acquisition/evaluation/scoring/archive loop costs **74.419499 s**, finishes `2026-12-01T15:32:13.528176+00:00` (December1,10:32:13 Eastern). Per-case capture costs .487--2.301 s; joint reference/cloud evaluation .505--.573 s; offline scoring7.950--8.847 s; scoring archive write3.414--3.649 s. Capture includes lazy renderer setup. These are measured local wall costs, not hard deadlines or a controlled throughput guarantee; the earlier unexplained E25 wall delay is not erased. Every computation is in represented same simulation epoch/age0, with no physics/settling/live exploration. Unit renders need no exploration video; none is missing.

All **24** archive digests and each actual source configuration/pixel/point digest verify. Independent nominal-K reconstruction agrees within1e-12 m with every saved point; counts exactly match the unchanged validity masks. Separate MJB/qpos/qvel camera roundtrips and archived error recomputation verify scoring records. Fourteen protected acquisition/landmark/point/pose/rank/map/guard/model files remain unchanged from6d89efe. The old nominal estimator body is AST-equivalent; only its internal factoring changes. All joint records remain refused by E23/current metric consumers as positive operational evidence.

Provenance passes **76 components/559 files/55 primary sources**; all **16 checker tests pass in.319 s** after final source changes. Existing owned-reference and new scene-RGBD component contents are explicitly reviewed/recorded. No dependency installation, production resolution/default change, risk/clock contract change, seed certification, obstacle removal, margin reduction or rank reset occurs.

Local-only `outputs/exploration-planning/independent-evidence-14/scene-rgbd-reference-01/` contains the original four-case JSON report, all XML/MJB/RGB/depth/full-point/scoring-reference/triangle-score archives, `verification-01.json` with pixel/configuration/point hashes and AST comparisons, boundary/regression/provenance logs. The original replay-control snapshot's design flag remains as recorded; final API correctly reports no shared-capture success on invalid/no-output records. The original report hash is retained, and successful numerical results are unchanged.

## Concrete handoff and operational blocker

#12 now receives an implementable **scene-consistent, same-capture empirical RGB-D candidate** with measured pose and sensing-surface performance in a single declared prototype domain. The proposed-survey mismatch is detected and the old320/1920 composition assumption is avoided by direct1920-domain evaluation. This validator is not a complete empirical calibration applicability/authority policy: it checks its restricted nominal recipe and source identity, not every permitted future scene/state/association or physical/global reference claim.

The next implementation belongs to #12's distinct empirical provider/policy: consume current genuine records, retain profile/source/reference/evaluation identity and fault/domain limits, combine the existing estimate with independent-reference discrepancy under an explicitly empirical allowance contract, and refuse unsupported cases. Do not rename surface-witness performance as selected-return error, certify the seed, invent history0 or quietly grant the current certified-only map gate. Positive consumer integration still needs compatible #13 placement/history/body/future-motion and #19 occupied/free/unknown semantics. #19 cannot infer an empty ray/volume from this surface/pose evidence. #21 broader names/aliases remain open; no original issue completion criterion is silently narrowed.

### Verified GitHub handoff

Published/read back exact saved notes on [#14 source contribution](https://github.com/ThePyProgrammer/argus/issues/14#issuecomment-7316534534), [#12 provider handoff](https://github.com/ThePyProgrammer/argus/issues/12#issuecomment-7316535351), [#19 map semantics](https://github.com/ThePyProgrammer/argus/issues/19#issuecomment-7316536111), [#21 capability limits](https://github.com/ThePyProgrammer/argus/issues/21#issuecomment-7316536877), [#13 history/motion ownership](https://github.com/ThePyProgrammer/argus/issues/13#issuecomment-7316537521). Original #9/#12/#13/#14/#19/#21 bodies/checklists and open states remain unchanged. Native #14 blocking #12, #12 blocking #13 and #19/#21 parent#15 are verified. Local `publication-result.json` preserves exact saved notes/readback. No issue closed, operational criterion narrowed or commit pushed.
