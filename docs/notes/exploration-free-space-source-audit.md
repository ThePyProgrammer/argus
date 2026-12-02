# Existing-camera free-space audit (E33 / #14, #19, #13)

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

## Results

Pending implementation/evaluation. The equality cases above are frozen hypotheses, not claimed successful outcomes.
