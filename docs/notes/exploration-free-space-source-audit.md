# Existing-camera free-space audit (E33 / #14, #19, #13)

Follow-up: [E34 rigid-part collision/visual correspondence](exploration-collision-visual-correspondence.md)
now maps the 46 excluded Go2 candidates to their same-body rendered meshes and
records nominal protrusion witnesses and joint-state limitations. It does not
replace the missing whole-region/collision-visibility or future-motion contract.

## Frozen scope and criteria before new outcomes

December 2, 2026. Start `d1f3dc8c86cc9c2f12d3ed04798091e0902734d8`; clean tree verified. Read AGENTS.md, current #9/#12/#13/#14/#19/#21, source-to-map/pose-evidence/E32 notes, the earlier renderer feasibility/visibility work, actual capture/cleaning/unprojection/policy code and installed MuJoCo 3.6.0 renderer. The user authorized checking whether the existing Go2 depth captures can justify an entire free region, including occlusion, collision representation and pose uncertainty. Keep the existing sensor and empirical risk contract; do not silently grant new evidence.

### Source questions and implementation contribution

1. Trace `OwnedCaptureSession.capture` -> default Renderer scene options -> RGB/depth raster -> resolve/readback -> metric conversion -> `clean_metric_depth` -> configuration-1 Open3D cloud -> E29 pose/surface packet -> E32 unknown-only consumer. Record near/far, viewport, default geometry groups, contact-mask/explicit-pair candidates, omitted collision candidates, host cutoffs and source/version/input digests for the actual owned recipe. Group counts are structural evidence, not proof of per-pixel visibility or a complete physical occupancy cover.
2. Add a reusable **offline static free-space source audit**, bound to exact supplied XML/assets/camera registry/viewport/software digest and expected configuration. It may describe actual configured facts and missing premises, never publish positive first-visible/empty/collision/motion evidence. Reject malformed/unbound/external-input configurations. Do not feed model state, diagnostic ray hits or authored occupancy into the runtime mapper/provider. Existing source, seed, source filters, obstacles, clearance margins, rank protection, E29 admission and E32 unknown semantics remain unchanged.
3. Specify the minimum claim bundle: source-bound first-return/ray/numeric/clip semantics; coverage of every point in a requested region rather than sampled rays alone; sensing-to-collision containment/coverage including excluded geometry/contact envelopes; joint pose/frame/capture uncertainty and conservative whole-region inclusion; current-world persistence/body/future-motion composition owned by #13. Absence of one premise leaves the corresponding free claim unavailable. Neither empirical point proximity nor a sufficiently distant return proves this bundle.

### Fixed actual-camera diagnostic cases

Use the already-qualified development recipe from `tests/slam/test_stepped_owned_slam_campaign.py::CASES[0]`, original 1920x1440/default quality/Go2 models/panels and **zero physics steps**. Derive the camera transform once in a separate compiled-model diagnostic harness; use it only to author probe locations and score known geometry. Acquire every case through unchanged `OwnedCaptureSession.capture('A')`. No truth reaches tracking, source admission or map decisions.

Freeze five cases now, with no search over sizes/positions after outcomes:

| Case | Authored probe in the actual camera frame | Question / fixed outcome criterion |
| --- | --- | --- |
| Baseline | Original qualified XML, no new geom | Original configuration and positive bootstrap empirical packet; centre depth >1 m; free requests still refuse |
| Near clip | Opaque contact-enabled box centred at axial .004 m; halfsizes (.001,.001,.001) m, group2 | Does an object wholly before the .008 m near plane leave depth bit-identical to baseline? Require exact depth equality; record RGB differences independently |
| Small feature | Opaque contact-enabled box on optical axis at .25 m; XY halfsizes `.05*.25/fx` m, axial halfsize .001 m, group2 | Can finite raster sampling miss a positive-volume region between nominal pixel centres? Require exact depth equality; preserve failure if it changes any sample; record RGB separately |
| Excluded geometry | Opaque contact-enabled box at axial .25 m, halfsizes (.05,.05,.001) m, group3 | Can collision-candidate geometry excluded by default render groups leave both RGB and depth bit-identical? Require exact equality and actual excluded-candidate inventory |
| Visible positive control | Opaque contact-enabled box at axial .25 m; XY halfsizes `16*.25/fx` m, axial halfsize .001 m, group2 | Verify the camera responds: >=64 changed depth pixels and centre depth within1 mm of the authored .249 m front face |

Use contact masks1/1, red emission material with zero reflectance/specular/shininess, existing shadowsize0; do not modify camera/quality/clip/filter settings. The optical-axis location is fixed at the viewport centre boundary; nominal `fx=fy=1440/(2*tan(35 degrees))`. A separate exact/analytic box-ray/positive-volume check establishes probe occupancy at its centre ray and within a nonzero query box, not robot contact activation. Preserve full RGB/depth/point/XML/model/camera/probe/GL-state diagnostics and outcomes in a fresh directory, including unsuccessful cases. Finite renders answer these fixed mechanisms only, not all-domain source error guarantees.

**Configuration qualification distinction:** every probe changes XML/configuration bytes. Require the actual E29 adapter to refuse all four altered configurations, with no support/numeric points retained; baseline alone may publish its existing experimental support. Changed configurations are not indistinguishable full input bundles or counterexamples to the closed E29 allowlist. They test the camera's general information limitations and the prerequisites for any proposed expanded free-space policy. Do not quietly extend the allowlist to admit probes.

### Frozen completion checks and decision

- Static/unit fixtures verify digest binding, default groups versus contact eligibility/explicit pairs, valid clips/viewport, missing-versus-free distinction, immutable/copy-safe reports, refusal of external/malformed inputs and no possible positive free-space output. Compare actual source configuration identity; do not equate metadata integrity with geometric evidence.
- Run all five actual unit-render cases once under frozen sizes/poses. Archive outcome before assertions; retain failure if any hypothesized equality/positive control/policy refusal misses its criterion. No retuning using observed pixels. Check the unchanged production free-space consumer refuses every acquired/diagnostic/synthetic promotion, with baseline surface insertion and E32 no-free/no-route handoff where supported.
- Freeze and document a concrete decision under #14/#19/#9: which first-return/volume/collision/pose/temporal premises are established, conditional or missing; whether any positive physical or sensing-free region is justified now; the smallest additional evidence/design decision needed. Unsupported claims stay unavailable. Do not claim deterministic impossibility of the existing renderer from finite failures or propose a replacement sensor automatically.
- Review provenance ownership/actual primary sources and affected source/provider/history/grid/visibility/consumer regressions; required provenance checks; small commits; publish/read back scoped contributions on all six issues with original bodies/checklists/open states preserved. No whole issue closes from this audit. Unit invocations require no exploration video; any later live attempt must use the required validation/video workflow.

Primary source review: MuJoCo 3.6.0 [renderer](https://github.com/google-deepmind/mujoco/blob/3.6.0/python/mujoco/rendering/classic/renderer.py), [classic rendering implementation](https://github.com/google-deepmind/mujoco/blob/3.6.0/src/render/classic/render_gl3.c), [visualization](https://mujoco.readthedocs.io/en/3.6.0/programming/visualization.html) and [geom/group/contact attributes](https://mujoco.readthedocs.io/en/3.6.0/XMLreference.html). More specific existing OpenGL review remains applicable: disabled multisampling does not prove identical sample depths or zero resolve error. State queries and float storage do not certify a complete sensor contract.

## Implemented contribution and measured results

Criteria `7bbdc52170519f2caeb36cd2765c7979685505fd`; implementation/actual validation `9e1a3f639c00069bd6d082f784530acef2a23e4c`, local/unpushed. All five frozen cases complete and pass without size/position/threshold tuning. No positive free-space evidence is produced.

### Explain it to me like I'm 10: before and after

We put known little boxes in front of the same simulated Go2 camera. A box before its near clipping plane, a very small box between raster samples, and a collision shape excluded from drawing all left the picture and depth numbers exactly unchanged. A larger visible box changed the expected pixels. This shows why a distant surface point cannot, by itself, tell a map that a whole region before it is empty.

These are deliberately altered scenes. Their configuration identities differ, and the current E29 policy correctly rejects them. They are not hidden changes inside an accepted configuration or failures of the qualified point-support policy. The original scene still supplies its existing experimental surface evidence; it still supplies no free-space evidence.

| Ordered event | Before E33 | After E33 |
| --- | --- | --- |
| 1. Identify configured source | Capture/policy identities and earlier generic geometry review | **Bound static clip/group/contact-candidate inventory for the actual owned 1920x1440 recipe** |
| 2. Test absence of foreground | Source-to-map synthetic counterexamples and unavailable roles | **Three frozen actual-camera blind-region cases with exact unchanged RGB/depth** |
| 3. Check camera responsiveness | Earlier point-consistency results | **A fixed visible control changes 1024 pixels and returns the expected front depth** |
| 4. Admit source variants | Closed E29 allowlist | Same policy; **all four changed configurations demonstrably refused** |
| 5. Choose map claims | No justified whole-region free source | **Name the distinguishing clip/coverage/collision/pose/temporal premises; all free claims remain unavailable** |
| 6. Navigate | E32 surface/unknown-only offline handoff | Same surface support, unknown cells and no route; no production changes |

### Actual producer chain and configured facts

`OwnedCaptureSession.capture` creates the normal MuJoCo `Renderer`, calls `update_scene` with its default scene option, captures RGB and metric float32 axial depth, then runs `clean_metric_depth`. The cleaner turns nonfinite/nonpositive/too-far values into zero, excludes `depth >= .99*far`, and has a 20 m cleaning ceiling. `depth_to_pointcloud(..., cloud_config_key='1')` applies the 10 m cloud ceiling, nominal intrinsics and axis signs. Zero is missing data, never empty space. `OwnedSLAMReference` runs actual tracking/reference in the owned decision; E29 publishes only its exact qualified source/protocol observations. E30/E32 retain past-observation support and leave free/collision/current-world claims unavailable.

The actual baseline has 127 geoms, default enabled groups `[1,1,1,0,0,0]`, 57 contact-mask/explicit-pair candidates, and 46 such candidates excluded by render group. It has 0 explicit pairs and no source plugins; candidate eligibility is not actual active contact, a complete occupancy cover or evidence that an excluded shape causes a particular pixel error. The current camera has `.008/80` m near/far clips, 1920x1440 output and 4 configured offscreen samples. These observations are scoped to supplied configuration bytes, not independent metrology or all possible camera domains.

The installed Python renderer matches the official MuJoCo 3.6.0 tagged source after newline normalization: SHA-256 `c2b792bec4e0072cced1f402fdda10f46f49a4c0dbf524f0f162ca47692321bc`. Tagged classic `render_gl3.c` SHA-256 is `e033d9019947320c4b5b4053b5fa3ec31757d76290f99487aaf28a4bce5ea7be`. Both complete sources/manifests are archived. This does not establish binary/GPU equivalence or complete numeric/first-hit guarantees.

Each actual GL audit observes 4 source samples and disabled multisample rasterization after depth rendering; bindings/context restore. This is diagnostic state. The earlier specific OpenGL review still applies: disabled multisampling alone does not prove identical per-sample depth, zero resolve error or continuous-volume coverage. We do not use that flag as the proof of any equality; the complete archived pixel arrays supply the finite equality results.

### Code changes (TL;DR) and interface

`src/slam/free_space_source_audit.py::audit_free_space_source` compiles closed supplied XML/assets offline, validates the camera registry and viewport, reconstructs the exact owned configuration digest and checks the expected identity. It inventories camera mount/FOV and clip settings, default groups, geom/body/type/contact-mask/explicit-pair/margin/gap facts, exclusions and reviewed host depth semantics. External files/includes/plugins and malformed/mismatched inputs refuse. It creates no Renderer or `mjData`, reads no current camera pose, steps no physics and writes no map.

`FreeSpaceSourceAudit` holds immutable JSON bytes and returns copy-safe snapshots. Fields include configuration/input/audit/installed-renderer digests, metre clip/mount/margin values, integer viewport/groups/IDs/masks and explicitly unavailable first-visible, region-coverage, sensing/collision and motion roles. `empty_sensing_volumes` and `empty_collision_volumes` are always empty. No caller-supplied booleans or synthetic/diagnostic objects can promote the report through the existing typed consumer. It is an offline prerequisite inventory, not a capture capability or a new provider verifier.

`tests/slam/test_free_space_source_audit.py` supplies 12 static identity/group/contact/explicit-pair/immutability/external-input/refusal tests. `tests/slam/test_free_space_camera_campaign.py` constructs the fixed five recipes, acquires through the unchanged source, runs the actual unchanged E29 adapter, preserves all outcomes before checking them and keeps model poses/rays strictly in a separate authoring/scoring harness. Refused empirical packets contain no numeric support or published cloud; the independent RGB-D candidate may still exist diagnostically and is archived separately. No changes to existing runtime modules are bundled with the audit.

### Five fixed actual-camera outcomes

| Case | Diagnostic continuous centre-ray first hit | Changed RGB pixels | Changed depth pixels | Observed centre depth | E29 empirical packet |
| --- | ---: | ---: | ---: | ---: | --- |
| Original baseline | No new probe | 0 | 0 |9.612096786499023 m | Existing experimental support |
| Near clip |.003000000000000067 m |0 |0 |9.612096786499023 m | Unavailable: changed source |
| Small feature |.24899999999999994 m |0 |0 |9.612096786499023 m | Unavailable: changed source |
| Excluded group3 collision candidate |.24899999999999994 m |0 |0 |9.612096786499023 m | Unavailable: changed source |
| Visible control |.24899999999999994 m |1024 |1024 |.24899953603744507 m | Unavailable: changed source |

The near-clip box occupies axial[.003,.005] m, wholly before the configured .008 m plane. The small box has XY halfsize `.00001215638087169635` m (about 24.31 micrometres full width), axial halfsize .001 m at .25 m. It is a concrete positive-volume unseen region, not a claim that ordinary large benchmark obstacles are typically missed. The excluded box has .05 m XY halfsize; the visible control has .003890041878942832 m XY halfsize. Its centre-depth discrepancy from the declared .249 m front is about .464 micrometres, below the unchanged 1 mm positive-control criterion. All known probe/query boxes have positive volume; independent box-ray slab calculations agree with diagnostic `mj_ray`. No actual robot-contact event is asserted.

All three blind cases have bit-identical complete RGB/depth and identical independent candidate clouds to baseline, not just one matching pixel. Their input/configuration digests differ, and all four variants return exactly `unqualified_source_audit_or_writer_stage`; none publishes positive allowances or points. The baseline retains 2,348,375 published points and reproduces its prior E32 sample/grid digests, with zero free/reachable/frontier cells and no route. All actual sensing-free/collision-free requests refuse. This is not a newly qualified domain, an alteration of the E29 report or a counterexample involving identical complete admitted inputs.

The actual test passes in **49.49 s**; measured authoring/acquisition/audit/tracking/archiving loop **42.550916 s**, finishing `2026-12-02T20:27:21.513163+00:00` (**December 2, 15:27:21 Eastern**). Individual cases 6.910--12.423 s; acquisition .460--.927 s. These are offline wall costs, not source-age guarantees or useful-motion performance. Zero physics steps/live exploration attempts; no exploration video is required or missing.

Independent verification checks all **45** XML/model/asset/capture/point/diagnostic archive hashes, all original pixel/configuration/audit digests, unchanged blind-case clouds, positive query volumes, compiled-model box-ray hits, exact variant refusal and baseline E32 handoff identity. **29 protected existing source/GL/reference/provider/rank/history/grid/legacy-map/floor/guard/frontier/planner/costmap files** remain unchanged from `d1f3dc8`. The first archive-verifier attempt compared Windows CRLF XML file bytes against the original LF source-string digest and stopped; a preserved annotation records correction to universal-newline reconstruction. Artifact-byte hashes remain separate and untouched. No test criterion or source outcome changed.

Final **813 affected static/GL/source/provider/history/grid/visibility/consumer checks pass in 210.25 s**, with one unchanged long Go2 calibration campaign deselected. **75 existing mapping/floor/frontier/planner/clearance checks pass in 16.52 s**. The five-case camera campaign runs separately as reported above. Provenance passes **81 components / 586 files / 57 primary sources** and all **16 checker tests in .341 s**. Three new files are explicitly owned/reviewed under `free-space-source-audit`. Source identity and traceability are not scientific certification. No software/camera hypothesis test failed; the independent verifier's corrected line-ending comparison is recorded separately.

## D33 decision: retain the camera; require an explicit free-region evidence bundle

**No positive sensing-free or physical collision-free region is justified by the currently published evidence. Keep the existing camera, point-support policy and unknown-space behaviour. Do not implement ray carving or insert free cells from these observations.** The source's usefulness is not ruled out; no replacement sensor is selected or required by this audit.

The examples refute an unrestricted implication from pixels/proximity to whole-region emptiness. They do not rule out a separately justified contract restricted to declared configurations, feature/visibility assumptions and uncertainty. Existing configuration binding already distinguishes these variants; another hash or nominal geometry fit would not supply the missing semantic premise.

Smallest additional bundle, with each input's distinguishing job:

| Required premise / input | Which demonstrated gap it resolves | Status now |
| --- | --- | --- |
| Versioned source/ray/first-return contract, including numeric error, clipping and actual raster/readback domain | Distinguishes a returned background depth from a first hit in a requested region; excludes the near-clipped blind interval with uncertainty | Clip/settings and finite responses known; complete first-return/ray/numeric envelope unavailable |
| Whole-region visibility/coverage argument, or an explicit justified feature/scene model supporting conservative region coverage | Excludes small positive-volume obstacles between sampled rays; a few first-hit rays cannot clear an entire cell or swept volume | No reviewed coverage or minimum-feature premise. Do not choose a new threshold from the 24 micrometre example |
| Complete sensing-to-collision coverage/containment with contact-envelope assumptions for admitted configurations | Excludes collision-candidate objects absent from the rendered geometry; group inclusion alone is insufficient | Candidate/group facts known; no usable complete collision-coverage relationship |
| Joint pose/mount/frame/capture uncertainty plus conservative **inner** empty-region inclusion | Keeps the entire queried world/body region within the observed empty set for every admitted pose; does not expand free space using an outer obstacle bound | E29 supplies scoped original point support, not this empty-region witness |
| Temporal persistence, current body, reaction/stopping/future-motion budget (#13) | Prevents old empty claims or moving objects from authorizing a later swept path | Unavailable; E30/E32 retain past observations only |

An implementable future free witness must name origin/evidence class and supporting profile/artifact, exact source/capture/acquisition/localization/frame/clock/configuration/pixel identity, exposure/decision validity, conservative positive-volume region in metres, first-return/coverage/representation premises and their uncertainty/domain. Sensing-empty and collision-empty roles must remain separate; missing/stale/unsupported witnesses must refuse. The existing E23 region/claim separation provides the conditional interface, but no actual-source positive witness is supplied here.

Any proposal to grant the mapper authoritative authored-world occupancy or live simulator collision queries would be a separate prior/experiment design decision under #19/#9; it cannot be smuggled in as camera evidence. Diagnostic truth stays outside runtime. Likewise an empirical feature/visibility prior or a new sensing method needs an explicit justified scope before admission, not an invented assumption to create a route.

The next useful deliverable is that declared whole-region visibility/collision contract for an intended admitted scene class. More scalar point-error refinements, extra repetitions of these five captures or denser sample storage would not resolve it. #14/#12 retain source/provider applicability; #19 owns map/free/conflict semantics, #13 historical/body/temporal/future-motion composition, #21 honest capabilities and #9 useful-motion acceptance. All six original issue scopes/checklists remain open and unchanged.

Local-only evidence: `outputs/exploration-planning/independent-evidence-14/free-space-source-audit-01/`, including `actual-campaign-01/report.json`, 45 full input/output archives, tagged-source bytes/manifests, unit/regression/provenance logs, original verifier annotation, corrected `verification-01.json` and GitHub publication/readbacks.

### Verified GitHub handoff

Exact saved partial audit/design notes read back on [#14](https://github.com/ThePyProgrammer/argus/issues/14#issuecomment-7358026064), [#19](https://github.com/ThePyProgrammer/argus/issues/19#issuecomment-7358026939), [#13](https://github.com/ThePyProgrammer/argus/issues/13#issuecomment-7358027838), [#12](https://github.com/ThePyProgrammer/argus/issues/12#issuecomment-7358028816), [#21](https://github.com/ThePyProgrammer/argus/issues/21#issuecomment-7358029697), [#9](https://github.com/ThePyProgrammer/argus/issues/9#issuecomment-7358030817). All six original bodies/checklists and open states are verified unchanged. Native #14 parent/blocking #12, #12 blocking #13 and #19/#21 parent #15 relationships are preserved. Local `publication-result.json` retains saved text/readbacks and native relationship checks. No issue closed, original criterion narrowed or commit pushed.
