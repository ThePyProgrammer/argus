# Existing-renderer feasibility review (#14)

## Frozen review criteria

November 30, 2026. Start `1a326d0`, working tree verified clean apart from the existing Git access warnings for ignored caches. Read root instructions, the independent-evidence plan/design/pose-validation notes and current #9/#12/#13/#14 records. This review answers whether the existing MuJoCo 3.6 classic renderer has enough available evidence for the original deterministic point-error contract. It does not implement or select another sensor, change risk policy or broaden/relax admission.

1. Define the target point as an actual point on the selected sensing geometry at capture, expressed in the actual camera optical frame. It need not be the first surface on the nominal center ray. A source result about visible geometry alone is not collision clearance: identify separately any required relationship to the collision geometry and coverage used by #13/#9. Do not equate contact-filter bits with a complete physical-surface definition or ignore explicit contact pairs. Treat an unprovided visual/collision correspondence envelope as missing evidence, not zero error.
2. Trace the existing sensor-to-map consumer and build one end-to-end table. For each term, record units, original target/allocation, supporting source, justified/conditional/missing status, checkable domain and evidence needed to close it. Separate source geometry, scene/frame conversion, GPU matrix/projection, clipping/raster/sample selection, resolve/readback, host inverse depth and unprojection; retain pose/mount/freshness/map composition separately. A sum with any unsupported term is unavailable. Existing CPU/frustum/ideal-box subcomponents are conditional, not a complete sensor certificate.
3. Use existing pinned MuJoCo/OpenGL/Open3D sources and actual producer paths first. Inspect more specific normative numeric clauses before concluding that general GL language is insufficient; document the absence of an available implementation envelope without claiming none could exist. Float32 storage, state queries, empirical passes and ideal-operation assumptions cannot establish correctly rounded GPU arithmetic or selected-surface correspondence by themselves.
4. Freeze one diagnostic static configuration inventory: compile connected_rooms/seed101 through `_benchmark_model`, first camera, 320x240, default `mjvOption`; perform only `mj_forward`/`mjv_updateScene`, no physics step, GL render or exploration episode. Record geom groups/types/identities, mask-eligible contact geometry, explicit pairs and scene inclusion. This is evidence about configured representations, not visibility of a given pixel, contact activation or source truth available to navigation. Preserve model/source fingerprints and report unsupported premises.
5. Before new numerical outcomes, freeze a necessary budget comparison using the existing `depth_conversion_budget()` at actual archived near/far, axial intervals[.2,3.5] and[.2,10] m. Evaluate raw-error hypotheses0 and2^-24 without calling them available. Find adjacent nonnegative binary64 delta endpoints where this PARTICULAR sufficient CPU conversion bound crosses the original 1 mm screen: exact bit-order bisection between0 and the initial ideal denominator lower limit, retaining the result fractions and neighboring endpoint checks. If delta0 already fails, report it; if no crossing is found, report that rather than inventing a threshold. This is a sufficient analytical premise threshold, not a necessary hardware-accuracy limit or actual raw-error estimate.
6. Recompute the nominal full-viewport ray norm with exact rational K corners and an outward norm. Compare the original restricted Q<=1.4 /depth<=3.5 m proposal with the actual full-image10 m path. Retain original 1 mm axial /0.0002 ray targets and original point allowance2.1002 mm. Compute the full-domain conditional point allowance `ez*Q+(zmax+ez)*eq` with exact rational addition/products and outward conversion; label a larger allowance as failure of that sufficient budget allocation, not proof the actual renderer is inaccurate or cannot meet a different justified allocation. No runtime filters/limits change.
7. Run new numerical work only for those two decision-relevant questions; use independently reconstructed exact conversion fractions/corner expressions and archive/source hash checks. Do not rerun old render campaigns or tune errors to empirical maxima. Existing passing401 tests remain historical evidence, not a result of this review. Run the required provenance check/unit suite; no new implementation tests are required for a documentation/source review. There are no live exploration attempts or required videos.
8. Finish with a bounded decision: supported from existing guarantees, not established because specifically named terms are missing, or ruled out under an explicitly stated set of premises. Separate those conclusions. State exactly what would change the decision. Keep a replacement sensor as a separately justified option, not an automatic task or prerequisite. Update provenance/notes and verified #14/#12/#9 evidence, preserving original issue checklists/open states and all source/pose/seed/rank/obstacle/margin/clock behavior.

## Decision

**The existing renderer's useful deterministic point-error bound is not established by the available evidence. Its feasibility is not disproved. A replacement sensor is not required by this review.** Retain MuJoCo depth generation and unavailable operational metric evidence. No producer, filter, obstacle, margin, seed, rank gate, clock policy or risk contract changes.

This closes the bounded feasibility review, not #14. The missing deliverable is a source-bound selected-surface/numerical envelope with an explicit full operating domain. More ideal box fits or another successful smooth-plane render would not provide it. A replacement would be a separate design decision supported by its own evidence; the earlier recommendation to build one was premature.

## Explain it to me like I'm 10: before and after

The camera draws visible shapes, while the simulator can use other shapes for collisions. We need to know both how far a measured point can move during drawing and which surface it describes. Counting bits in the stored depth number does not answer those questions. Some calculation steps have useful rules; the complete ruler is still missing.

| Ordered event | Before this review | After this review |
| --- | --- | --- |
| 1. Name the surface | Selected-surface target broadly described | **Distinguish sensing geometry from nominal-ray first visibility and collision geometry** |
| 2. Inventory representations | General geometry gap | **Static configured scene: 11 boxes/66 meshes included; 46 contact-mask-enabled shapes excluded** |
| 3. Compose error terms | Partial conditional budgets | **One end-to-end ledger with explicit missing terms and original allocations** |
| 4. Interpret depth raster mode | Disabled multisampling observed | **That flag alone does not guarantee identical per-sample depths or zero resolve error** |
| 5. Choose a next action | New sensor recommended too early | **Retain existing source; require the precise missing evidence before any positive provider** |

Parent [#12](https://github.com/ThePyProgrammer/argus/issues/12), follow-up [#14](https://github.com/ThePyProgrammer/argus/issues/14), physical map/motion work [#13](https://github.com/ThePyProgrammer/argus/issues/13), combined contract [#9](https://github.com/ThePyProgrammer/argus/issues/9). **How this helps the parent issue (like I'm 10):** it tells #12 exactly which parts of the error ruler are present and which cannot yet be used. It neither delivers the ruler nor permits motion.

## Surface definition and current consumers

For this source review, a target `p_s` is an actual point on the selected **sensing geometry** at capture, represented in the actual camera optical frame. A reconstructed point is `p_hat=z_hat*q_hat`, with the configured Y/Z sign convention accounted for. A point-error claim needs an enclosure for `||p_hat-p_s||` tied to this capture/source/frame and a justified association to the selected geometry. It need not equal the nominal pixel-center ray's first surface. The earlier 2/4 m edge alternatives do not by themselves refute proximity to some selected surface point.

Rendering geometry is not automatically the geometry used for contact calculations. The separate collision-use obligation is a justified relationship to the relevant simulated collision geometry and adequate map/observation coverage. A candidate point close to an appearance surface does not establish either obligation. If transferring the bound needs a representation allowance `e_repr`, that allowance must be supplied or remain unavailable. This review does not relabel visual-only evidence as physical clearance, impose a complete independent map on all point bounds, or narrow the original physical navigation claim.

Actual source-to-consumer flow, **abridged symbolic pseudocode**:

```text
model/data -> mjvScene + camera -> GL raster/resolve -> raw depth
raw depth -> Python inverse projection -> metric float32 depth
depth + nominal K -> Open3D points -> relative ICP + uncertified seed
pose/sensor/history gate -> floor labels + occupied voxels -> motion gate
```

Relevant existing code:

- `src/bridge/multi_bridge.py::_capture_frame()` updates/renders the scene with the default renderer option, then cleans metric depth; the frame's simulator pose is not an independent bound.
- `src/slam/depth_to_cloud.py::depth_to_pointcloud()` admits positive depth through 10 m, uses nominal K and configured axis flips. `SLAMPipeline.process_frame()` places accepted points using its estimated pose.
- `src/exploration/pose_uncertainty.py::PoseMapUncertainty.check()` adds measurement and pose placement allowances and preserves historical uncertainty. A changed surface definition cannot silently bypass that composition.
- `src/exploration/exploration_loop.py::_update_slam()` gates insertion, classifies observed floor and stores occupied points. `occupancy_grid.project_voxels_to_2d()` uses observed floor/trajectory free space, not a new ray-prefix policy. #13 retains floor/map/body/stopping/future-motion validity.

## End-to-end error ledger

"Conditional" means a derivation or API rule under stated premises; it does not attest those premises. "Missing" means no usable envelope was established in this review, not that the error is mathematically infinite. No empirical maximum fills a missing entry.

| Term | Units / original allocation | Available evidence and status | What is needed to compose it |
| --- | --- | --- | --- |
| Selected sensing surface / primitive or mesh representation, `e_geom` | m; part of the same point allowance, no extra budget invented | **Missing globally.** Pinned primitive/mesh construction known; ideal boxes do not enclose all emitted or physical surfaces | Supported shape/mesh/primitive correspondence, approximation and domain argument for actual captures |
| Reference-to-float32 scene affine discrepancy | m; subcomponent of `e_geom` | **Conditional analytical.** D14-20 bounds supplied ideal corresponding box points; archived instances about 0.073 micrometres | Independently valid references, source/configuration binding and actual fragment correspondence; no uniform all-object bound supplied |
| Camera basis/modelview and object GL transformation, `e_frame` | m / ray-vector contribution | **Missing.** Pinned `mjr_lookAt()` constructs a float CPU basis and translations, then GL applies matrices | Numeric and conditioning envelopes for camera-basis construction, world-coordinate range, matrix operations and common frame |
| Intrinsics/projection/ray relationship, `e_q` | dimensionless; proposed total <=0.0002 | **Conditional ideal frustum only; actual source envelope missing** | Full admitted pixel/range/configuration coverage plus actual source sample/frame/numeric correspondence |
| Clipping/raster/interpolation/selection | raw normalized depth and/or m/ray contribution | **Missing usable combined envelope.** Specific ideal raster rules are known; general floating arithmetic is not a complete error derivation | Supported primitive and clip/conditioning domain, bounded actual interpolation/sample selection and surface association |
| Multisample depth resolve, `delta_resolve` | normalized raw depth; included in total upstream delta | **Conditional sample-range constraint**, not zero error to an ideal surface | Source sample envelopes and resolve-to-target relationship; disabled raster multisampling alone is insufficient |
| Readback/representation/transfer, `delta_read` | normalized raw depth; included in total upstream delta | **Conditional pass-through for identity transfer and matching float representations** | Actual transfer/configuration/integrity/freshness premises; this does not validate the value already stored |
| Host inverse-depth / final float32 conversion, `e_z` | m; proposed TOTAL axial<=1 mm | **Conditional analytical.** D14-16 enclosures under total upstream delta and declared IEEE host operations | Justified upstream delta relative to the defined ideal fragment/depth mapping, clips/domain and actual source coefficients |
| Open3D inverse projection / configured axis changes | m; counted in final point allowance | Mathematical mapping/source order known; complete implementation/source ray/error composition **not delivered** | Nominal K validity and checked host-operation/identity-extrinsic assumptions; axis sign flips do not certify K |
| Sensing-to-collision representation, `e_repr` if needed | m; no assumed zero or added free allowance | **Missing.** Configured visual/contact representations differ | Association/containment/displacement/coverage argument relevant to physical map use; #13/#9 own composition |
| Absolute pose, mount, capture/clock and historical map | m/rad/s; original D14/#12/#13 requirements retained | **Unavailable operationally.** Owned capture path is opt-in; actual-input attitude screens still miss 0.5 mrad | Genuine complete evidence/validity and production adoption; a depth-only success would not finish these obligations |

For a justified selected-fragment geometry displacement `eg`, axial fragment error `ez`, nominal ray norm `Q` and ray error `eq`, the earlier conditional point formula remains `eg + ez*Q + (abs(z_hat)+ez)*eq`, with any additional independently required representation/frame/host allowances composed once. The 1 mm axial and 0.0002 ray targets are totals for their roles, not per-stage allowances. A missing term leaves the total unavailable.

## Operation-specific source findings

Reviewed the pinned [MuJoCo classic source](https://github.com/google-deepmind/mujoco/tree/3cada28be775682d226d5cfcb5a12e0def56e6a5/src/render/classic), including newly archived `render_util.c::mjr_lookAt()`, plus the full unmodified [OpenGL 4.6 compatibility specification](https://registry.khronos.org/OpenGL/specs/gl/glspec46.compatibility.pdf). The latter has 1,027 PDF pages; page references below use printed specification pages.

| Specific GL provision | Consequence for this review |
| --- | --- |
| 2.3.4.1, p22 | General arithmetic requirements alone do not supply a correctly rounded pipeline proof |
| 14.3.1, p553 | Disabling multisampling fixes coverage behavior, but permits per-sample depth/data; identical depths are not forced |
| 14.6.1, pp570-571 | Ideal polygon interpolation relations do not fill the missing finite-error/source correspondence argument |
| 18.3.1, p662 | Resolve stays within the sample-depth range; a useful target error still needs sample bounds |
| 18.2.5-18.2.9, pp654-656 | Matching float readback has identity representation paths, conditional on transfer state; input accuracy remains separate |

In particular, there is no valid deduction `MULTISAMPLE=False -> every depth sample identical -> zero resolve error`. This refines the interpretation of D14-18's observed flag without changing its actual passing strip, geometry pair or archived data. State queries identify a path; they do not establish its complete error model. This review assumes ordinary documented conformance when using API rules; it does not demand that software prove immunity to arbitrary hardware faults.

A bounded manufacturer search inspected the [driver 8991 release page](https://www.intel.com/content/www/us/en/download/785597/927121/intel-arc-iris-xe-graphics-windows.html) and all six pages of its [official release notes](https://downloadmirror.intel.com/927121/ReleaseNotes_101.8991_WHQL.pdf). Those inspected materials do not supply the needed selected-surface/numerical envelope. This is not an exhaustive claim about every Intel document or an assertion that the installed driver violates conformance. No driver installation/update was performed.

That version comes from the archived D14-18 active-context profile. This review does not issue fresh driver/configuration attestation.

## Static configuration inventory

The frozen connected_rooms/seed101 model inspection used the benchmark constructor, default visibility groups [1,1,1,0,0,0] and camera 0. It performed only `mj_forward` and scene construction at simulation time 0; no settling, physics step, GL render or exploration episode.

| Configured observation | Count / value |
| --- | --- |
| Model geoms | 123 |
| Model geoms included in the scene | 77: 11 boxes and 66 meshes |
| Scene-included geoms with both contact masks zero | 66 |
| Scene-excluded geoms with nonzero contact masks | 46 |
| Explicit contact pairs | 0 |
| Render quality | slices 28, stacks 16, quads 4, requested samples 4 |

These are scene-inclusion/mask facts, not per-pixel visibility, contact activation, certified separation or a bound on surface mismatch. In general explicit pairs can override automatic mask selection. The [MuJoCo 3.6 geom documentation](https://mujoco.readthedocs.io/en/3.6.0/XMLreference.html#body-geom) describes those distinct controls. The inventory demonstrates why equality of the two representations cannot be assumed from rendering alone; it does not measure a visual/collision distance or prove it exceeds any margin. No inventory/model truth is supplied to navigation.

## Frozen numerical feasibility checks

Use archived near/far `0.00800000037997961 /80 m`, the same existing CPU conversion model and original 1 mm axial screen. Every supplied raw delta below is hypothetical; no actual GPU delta was acquired.

| Uniform axial domain | Conditional bound with delta=0 | Conditional bound with delta=2^-24 | Largest passing binary64 delta for THIS sufficient 1 mm CPU-bound formula |
| --- | --- | --- | --- |
| .2..3.5 m | 0.1019342382 mm | 0.1932023997 mm | 5.863660913680146e-7 |
| .2..10 m | 0.8290637510 mm | 1.5742261961 mm | 1.3673769347025153e-8 |

The endpoint search uses the formula's monotonicity on its positive-denominator domain and exact binary64 bit ordering. The next representable delta fails the exact rational 1/1000 m inequality in each case; both adjacent records/fractions are preserved. Endpoint values that print as the same rounded bound must not be substituted for those exact comparisons. Independently reconstructed fractions match the existing function. These thresholds are **sufficient-premise thresholds for this particular conservative CPU model**, not necessary hardware-accuracy limits, observed error bounds or an impossibility theorem for other justified models/allocations. D14-18's observed projection C discrepancy is not an available total delta.

Production's positive-depth filter also has no 0.2 m lower-admission gate. The analyzed [.2,10] interval therefore does not constitute complete coverage of every admitted near reading. This lower-domain obligation remains explicit; no lower cutoff is introduced by the review.

For actual nominal 320x240 K, the outward full-viewport ray-norm maximum is **1.5337541913573078**, above the restricted proposal's 1.4. Exact corner arithmetic gives:

- Restricted proposal: `ez=.001 m`, `Q=1.4`, `zmax=3.5 m`, `eq=.0002` -> **2.1002 mm** conditional point allowance.
- Full current input path using those same component allowances: `Q<=1.5337541913573078`, `zmax=10 m` -> **3.533954191357308 mm**.

The restricted tuple does not carry over unchanged to the full admitted domain. This is a failure of that sufficient budget allocation/composition, not proof actual point errors exceed either number, a new hard 2.1002 mm operational criterion, or permission to cut pixels/range/obstacles. The original proposal's 25 mm necessary combined screen and 50 mm comparison budget remain as documented; #13 still must establish their full composition. No domain filter or threshold changes.

## What would change the decision

The exact missing deliverable is a **reviewable error/correspondence bundle for the existing renderer**, bound to supported geometry, camera/frame, source/version/driver/configuration and capture domain. It must cover actual selected points, transforms/projection/clipping/interpolation, source samples/resolve and transfer state, and supply numerical envelopes that compose over the full admitted domain. An inspected implementation with verified arithmetic/error behavior, a stronger applicable implementation contract or an equivalent independently justified source argument could supply parts of it. Availability of such an artifact was not established here.

For physical clearance, include the needed sensing/collision representation/coverage relationship instead of declaring it exact. Retain distinct pose/mount/freshness/history requirements. If actual justified envelopes permit a different allocation within the original operational criteria, analyze it explicitly before evaluation; do not fit one to observed errors. If these inputs remain absent, the operational result remains unavailable. Another sensor or changed risk contract is only a separate, justified design option, not a conclusion of this review.

## Code changes, validation and completion evidence

No runtime algorithm is changed. The concrete changes are this bounded decision/error ledger, plan/design pointers and provenance clarification/evidence links. The original point/ray/age targets, seed provenance, rank-loss latch, obstacles and margins remain intact. No extra runtime component could close the unavailable source terms merely from the reviewed metadata.

New work is the two predeclared numerical questions, exact fraction/adjacent-endpoint verification, static configuration inventory and primary-source review. Existing 401 algorithm tests at `788f149` remain historical, not rerun results for this documentation review. No new render/physics/live/physical trial, coverage claim or required/missing video. The PDF extraction artifacts were written successfully before a Windows console encoding error interrupted display; ASCII-safe inspection completed afterward without altering source data or analytical outcomes. The pinned PDF was read using a hash-checked pure-Python reader wheel from the ignored artifact directory, with no project/environment dependency changes.

Local-only artifacts are under `outputs/exploration-planning/independent-evidence-14/renderer-feasibility-01/`: `numerical-feasibility.json`, `configured-surface-inventory.json`, specific GL section extracts and unmodified source/specification references, driver release notes/digests, PDF-reader provenance, original issue snapshots and verification/publication records. Do not interpret saved tool metadata or a content hash as source accuracy or independent mathematical review.

Original #14 checklist remains 2 checked/4 unchecked, with #9/#12/#13/#14 open. Inventory/criteria refinement is complete; actual calibration/reference/source validity and usable provider delivery are not. Fault/paired-world/reserved-source checks remain partial. #14 still blocks #12; #12 still blocks #13. The bounded renderer feasibility review is complete, with verification, provenance checks and issue publication/readback recorded below.

### Local verification and provenance results

Independent checks reproduce the exact adjacent-delta pass/fail fractions, outward ray norm and point-budget arithmetic, configured model-array fingerprints, scene/mask counts and source/archive digests. Runtime/model/dependency code has no diff from the starting revision. Actual new numerical/static-inventory finish time is recorded as `2026-11-30T14:49:29.476785+00:00`; that timestamp is not an exploration end time or source latency measurement.

Reviewed the unchanged `sensor-budget` and `gl-audit` implementations against their refined assumptions; recorded receipts against the full frozen-criteria revision resolved by Git. Catalogue additions explicitly identify compatibility-profile and geometry semantics plus the inspected driver-release reference. The final provenance check covers 71 components/546 files/53 source records. All 16 checker unit tests pass in 0.245 s. These are traceability-tool checks, not new successful robotics trials. The initial receipt command rejected an incorrect commit identifier before writing; the correctly resolved revision was then recorded, with both logs retained. No failed source experiment or fitted threshold is hidden by this correction.

- [x] Define source and collision-use surfaces without changing production semantics.
- [x] Complete the single end-to-end error ledger and operation-specific primary-source review.
- [x] Preserve and independently verify the two frozen numerical questions and static configuration inventory.
- [x] State the precise feasibility classification, missing evidence, and conditions that could change it.
- [x] Keep runtime/domain/risk/seed/rank/obstacle/margin/clock behavior unchanged; run required provenance checks.
- [x] Publish/read back the review under existing issues and preserve their original checklists/open states. This is a review-publication checkbox, not an operational #14 completion criterion.

### Verified GitHub publication

Published and read back exact [#14 feasibility decision](https://github.com/ThePyProgrammer/argus/issues/14#issuecomment-7289285999), [#12 dependency update](https://github.com/ThePyProgrammer/argus/issues/12#issuecomment-7289286703) and [#9 source decision](https://github.com/ThePyProgrammer/argus/issues/9#issuecomment-7289287328). Saved original bodies/checklists/open states for #9/#12/#13/#14 remain unchanged by this publication. Verified native relationships: #14 child of and blocking #12, #12 blocking #13, #12/#13 children of #9. #14 retains 2 checked/4 unchecked criteria; no issue created/closed or original criterion narrowed. Local-only `publication-result.json` retains exact saved notes and checks. No implementation commits or local artifacts were pushed/uploaded.
