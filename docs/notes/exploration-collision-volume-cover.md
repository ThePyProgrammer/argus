# Joint-independent nominal collision-volume cover (E35 / #14, #13, #19)

## Frozen contract before new bounds or evaluation

December 2, 2026. Start `fe33e99e3aeeb8a657995aab984d49e2a26d622e`; clean tree verified. Read AGENTS.md, E34/E33/source-to-map notes, current source/frame/control producers and current #9/#12/#13/#14/#19/#21. E34 found concrete protrusions but supplied no complete upper component. This work closes that named **nominal geometric coverage** premise rather than refining sampled separation values. It does not solve image/region visibility or grant motion.

### Actual joint-state inputs and decision

`OwnedCapture` exposes immutable RGB/depth and acquisition/writer identity, not joint angles. `OwnedSLAMReference` builds `SensorFrame` with no diagnostic world pose; that frame has no joint-measurement field. `set_controls` writes motor targets into `mjData.ctrl`, and writer hashes record those commands, not measured joint positions. `Go2Platform.extract_state` reads `qpos` for controller/runtime state, outside this capture-bound evidence path and without an independent error/identity contract. Do not treat targets, qpos0, soft joint limits, or diagnostic forward states as measurements. No new encoder channel or live simulator truth is introduced here.

Choose **same-body coverage valid for every proper common rigid transform**, which needs no joint estimate. Borrowing another articulated body's visuals remains unsupported. Nominal model geometry is an input calibration/reference component; no authoritative world occupancy enters runtime mapping.

### Complete conditional geometric component

1. Reuse E34's source-digest-bound same-body associations and preserve unavailable behavior for missing/unsupported counterparts. Use only **triangle-referenced mesh vertices** as surface witnesses; unused asset vertices cannot justify surface distance. Record raw compiled coordinates, referenced indices and exact represented geom affine coefficients so witnesses can be independently reconstructed.
2. Enclose each collision primitive's **entire volume** in its local closed box: sphere `[r,r,r]`, box halfsizes, cylinder `[r,r,h]`, capsule `[r,r,h+r]`. Partition the complete box into regular closed cells with per-axis length <=**.010 m**. Freeze **250000 cells per primitive** as a hard work limit. Refuse oversize/nonfinite/unsupported geometry; do not silently coarsen, omit cells, replace volume by boundary samples, or tune this resolution after outcomes. A box outer cover may be conservative; no assumption that all box corners lie in a curved primitive is needed.
3. For each cell, choose one actual referenced visual vertex with a CPU KD-tree. The tree is an acceleration-only choice: verify the returned index and recompute the distance independently. A wrong nearest choice can loosen the bound but cannot invalidate it if the selected vertex is an actual surface vertex. An unavailable/invalid candidate refuses. No returned floating KD distance is trusted as a bound.
4. Treat supplied binary floats as exact rational coefficients. Reconstruct the collision cell centre and selected visual vertex by exact affine operations. Bound the transformed cell radius by the largest exact corner norm (convex norm on a box); all regular cells share this radius. Use the existing exact-comparison outward norm/sum helpers to publish `U=max_cells(distance_upper(centre,vertex)+cell_radius_upper)`. This covers every point of the enclosing box and thus every point of the primitive, **including its interior**. Archive every cell/witness/index and verify complete index coverage. A finite maximum over boundary samples or26 directions cannot substitute for this proof.
5. Publish a distinctly named `conditional_nominal_volume_surface_upper_m`, plus separately labelled `U+own_declared_margin` for that one-geom expansion. Keep source-level `representation_error_upper_m=None` and all first-visible/free/collision/current-world/body/future-motion/operational claims unavailable. The component is conditional on the supplied ideal affine/primitive/mesh definitions and proper common body motion, not a calibrated renderer/collision engine/metrology bound, pair-contact envelope, observed mesh coverage or permission to use an existing scalar allowance differently. Do not call the computed value a new accepted clearance budget.

Proof obligation: every `x` in a covered collision cell is at most `rho` from its centre `c`; a verified nominal surface vertex `v` gives `dist(x,visual_surface) <= ||x-v|| <= rho+||c-v|| <= U`. Common proper rigid motion preserves the inequality for every joint configuration. Source/world uncertainty and whether any such surface is observed remain independent premises.

### Frozen meaningful checks and actual-model evaluation

- Independent exact small fixtures reconstruct all rational cells/corners/affine centres/witness distances and check completeness/outward rounding. Cover box/sphere/cylinder/capsule boundaries and **interior**, rotated/translated geometry, nonzero margins, unreferenced off-surface vertices, missing/invalid tree indices and deliberately non-nearest valid choices, work-limit/nonfinite/unsupported inputs and unavailable data. Include an interior point far from a surrounding mesh shell to prevent a boundary-only shortcut. Synthetic geometry is not actual-source calibration.
- Recheck the actual dataflow claim that motor targets are not joint readings; retain static model inputs and existing all-rotation body envelopes. No new runtime state or sensing assumption, no seed certification, no rank/history reset, no obstacle deletion or margin change.
- Evaluate both already-qualified model recipes with the frozen resolution/work limit. Require explicit results for all **46 primitives per recipe** and preserve a complete cell/witness artifact for each supported result; any missing/work-limited component leaves the aggregate unavailable. Record numerical values without a required size target or fitting a new allowed error budget. These geometries repeat/shared across robots; they are not independent calibration trials.
- Independently reconstruct every nominal cover and the original E34 separating points from archived model/local-mesh data. Verify each selected vertex belongs to a referenced triangle, all cell indices exactly partition the declared box, every outward distance/radius/sum and aggregate maximum. Exercise proper rigid transforms and whole-volume corner/interior probes independently; require no probe outside its component allowance. Record costs, counts, exact input hashes and actual finish times. No rendering, physics step, new sensor qualification or live exploration trial is required.
- Review new provenance ownership/primary source use and run affected geometry/source/provider/history/grid/consumer tests plus required provenance checks. Small commits and verified scoped #14/#13/#19/#12/#21/#9 updates; original criteria/open states preserved. No issue closes because a nominal geometry component becomes finite.

Primary inputs: repository Go2 XML/assets, compiled-mesh semantics in [MuJoCo3.6.0](https://mujoco.readthedocs.io/en/3.6.0/XMLreference.html), existing exact rational norm helpers, and [SciPy KD-tree query](https://docs.scipy.org/doc/scipy/reference/generated/scipy.spatial.cKDTree.query.html). The cover/transfer derivation is project-authored; nearest-neighbour accuracy, finite samples, paper citations or source identities do not certify the missing sensor/world premises.

## Results

### Explain it to me like I'm 10: before and after

The collision model is the shape the simulator uses when objects touch. The visual model is the shape the camera can render. They differ. E34 found particular collision points outside their own part's visual shape, but those examples did not tell us how large the difference could be everywhere. E35 covers every point inside each nominal collision shape with small boxes and checks a real visual-surface vertex for every box. This supplies a complete **conditional nominal geometry component**, including the interior, rather than another sampled maximum.

It still does not say that the camera saw those vertices. A hidden surface can be close to an obstacle, and an unobserved obstacle can lie before a returned point. The camera-to-observed-region and physical-clearance requirements remain unavailable. The computed component is not a newly accepted error budget.

| Ordered event | Before E35 | After E35 (actual offline execution) |
| --- | --- | --- |
| 1. Identify corresponding parts | E34 same-body associations and finite protrusion witnesses | Associations and input identities retained |
| 2. Cover a collision shape | No complete upper component | **Complete enclosing-box partition, including interior; every cell accounted for** |
| 3. Relate a cell to a visual surface | Finite directional lower/separation witnesses | **Triangle-referenced vertex, exact represented affine distance and outward cell-radius sum** |
| 4. Handle joint motion | Borrowing another body's surface is pose dependent | **Same-body relation holds under every common proper rigid transform; no joint measurement assumed** |
| 5. Publish source/map permission | Visibility, free space, collision clearance and motion unavailable | Same refusals; **conditional component kept separate from source/world bounds** |

### Code changes (TL;DR)

Criteria commit `703806d0aff8c1273874f3f1cb824dc13cf29287`; implementation/validated revision `1e6dfdecd02dba96b6cc18db0f80be91c30d7806`. Both are local commits, not pushed; no public implementation URL is claimed.

- `src/slam/collision_volume_cover.py::build_nominal_volume_cover()` constructs immutable complete cell/witness proofs. Only triangle-referenced mesh vertices qualify. `audit_model_volume_covers()` binds the aggregate to the E34 association and exact source configuration; one missing or work-limited part makes the aggregate unavailable.
- `tests/slam/test_collision_volume_cover.py` independently checks exact small geometry, interior coverage, unused vertices, a deliberately non-nearest valid choice, invalid indices, bogus KD distances, hard limits and consumer refusal. These are synthetic premises, not actual-source qualification.
- `tests/slam/test_collision_volume_model_audit.py` checks both existing model recipes, archives full proofs and independently reconstructs every cell, selected vertex, radius and sum. Command-versus-readback diagnostics demonstrate that motor targets are not measured joint angles; those diagnostics do not enter the component producer.
- Provenance assigns the new files to `collision-volume-cover`, records the project-authored derivation and documents SciPy's index-selection role. Existing source/provider, world-map, rank, motion, model and margin files are unchanged.

The proof bounds distance from the **whole nominal collision volume to its full same-body nominal mesh surfaces**. Each referenced vertex belongs to a declared triangle; no solid-interior assumption is used. A cell's corner-radius bound and triangle inequality cover all its points. The enclosing box can be conservative for curved primitives. Taking the maximum over all parts yields a nominal robot-union relation under independently varying proper body transforms. Neither measured joint angles nor nearest-vertex correctness is needed. The declared nominal affine/primitive/triangle definitions are premises; renderer and collision-engine rounding or real-world agreement are not certified here.

### Validation and completion evidence

All 46/46 excluded primitives in **each** recipe have complete covers at the frozen 10 mm maximum local cell side. There are 21,778 cells per recipe, **43,556 cells total**. The recipes repeat robot geometry and share assets; they are not independent calibration trials.

| Part (both robots, per recipe) | Primitives | Cells | Component range (m) |
| --- | ---: | ---: | ---: |
| Base | 6 | 13,298 | 0.04390127423607714 to 0.09207098779734307 |
| Hip | 8 | 4,000 | 0.07970653424496124 to 0.07970999606530021 |
| Thigh | 8 | 2,112 | 0.029367524133098247 to 0.029367524170770373 |
| Calf, including feet | 24 | 2,368 | 0.0184523008892048 to 0.0218191380697521 |

The aggregate conditional nominal volume-to-surface upper component is **0.09207098779734307 m** in each recipe. The separately labelled own-declared-margin expansion is **0.09307098779734307 m**; it is not a mixed-pair contact envelope. Neither value replaces `representation_error_upper_m`, which remains `None`. Comparing this value with an old planning margin grants no permission and establishes no operational feasibility.

Independent verification reconstructed all 43,556 rational cells and distances, every selected vertex's referenced-surface membership, all radius/sum inequalities and aggregate maxima. It also checked **7,452** rigid-transform corner/interior probes and **2,392** original E34 support points. The exact cell proof establishes complete coverage; finite probes are regression checks. All **120 archived input/proof artifacts** passed hash and on-disk reconstruction checks. Thirty-seven protected source/model/consumer files match the starting revision. Each no-step command diagnostic left joint readback unchanged while targets differed by up to 1.8 rad; no encoder evidence was inferred.

| Executed check | Result | Duration |
| --- | --- | ---: |
| New geometry plus E34 focused tests | 44 passed | 11.14 s |
| Existing exact norm/budget tests | 43 passed | 2.45 s |
| Actual two-recipe offline model audit | 1 passed | 23.72 s |
| Evidence/source/history/grid/consumer regressions | 900 passed, 1 long Go2 campaign deselected | 111.14 s |
| Mapping/floor/frontier/planner regressions | 75 passed | 10.48 s |
| Provenance inventory | 83 components, 592 files, 58 primary sources | Inventory, not behavioral evidence |
| Required provenance unit tests | 16 passed | 0.229 s |

The actual-model evaluation loop took 20.285804099868983 s, ending **December 3, 2026, 23:57:37 Eastern** (`2026-12-04T04:57:37.363884+00:00`). Model-cover construction took 3.7080/3.8317 s and independent certificate checks 3.4805/3.6626 s for the two recipes. These are offline measured costs, not runtime source latency bounds.

Local-only artifacts: `outputs/exploration-planning/independent-evidence-14/collision-volume-cover-01/`, including `actual-model-covers-01/report.json`, XML/MJB sources, shared assets, raw surfaces, all per-primitive NPZ proofs, command/readback diagnostics, test logs and `verification-01.json`. No public artifact URLs are claimed. No rendering, physics step or live exploration attempt was performed, so no new coverage/video result is claimed or missing.

| Frozen scoped criterion | Evidence / status |
| --- | --- |
| Complete nominal upper component, including interior | Complete for all 46 parts in each exact recipe; exact cell reconstruction and archived witnesses |
| No assumed joint feedback or borrowed articulated-body surface | Producer inventory, command/readback control and same-body rigid argument |
| Meaningful boundary/refusal tests | Interior shell, unused vertex, invalid/non-nearest selector, bogus KD distance, unsupported/work-limited model and consumer rejection |
| Source identity, immutable proof and independent archive verification | 120-file verification, all cell/vertex/radius/sum checks and unchanged protected files |
| Actual-source observed-region/free/collision evidence | **Not supplied**; source representation bound stays null and operational permissions stay false |
| Useful nonzero exploration / full issue completion | **Not supplied**; no live attempt or issue closure |

### Follow-ups and remaining limits

This closes E34's missing **complete nominal upper geometry component**, not #14's complete independent evidence bundle. The next source-level question is whether admitted actual Go2 camera data can establish observation of a complete region with the required occlusion, near-clip, finite-sampling and representation exclusions. E33's blind-region counterexamples still apply; a nearby full-mesh vertex need not appear in the image. Any future transfer must combine a justified observed-region relation with this separately typed nominal component and other errors under an explicit contract, rather than insert 92.1 mm into an existing provider.

- #14 still blocks #12: source calibration/reference/domain and deterministic-versus-empirical evidence requirements remain. The seed stays explicitly uncertified and simulator truth stays diagnostic-only.
- #19 receives a complete nominal collision-to-full-surface contribution, **not** a free-space producer. E32 surface/unknown semantics and default mapping behavior remain unchanged; occluded and unobserved space cannot be cleared.
- #12 owns future operational publication and refusal/identity semantics. #13 retains historical-map uncertainty, current-world persistence, body/contact envelopes, stopping and future motion. Improving a current geometric component cannot repair history or bound future movement.
- #21 receives accurate conditional capability/provenance descriptions. Its seven-method naming/compatibility checklist is not completed by this contribution.
- #9 retains the risk contract, margins, rank-loss protection and useful-motion gate. All six issues remain open; original criteria are preserved.

### Saved GitHub handoff

[14 field note](https://github.com/ThePyProgrammer/argus/issues/14#issuecomment-7402054565), [12 field note](https://github.com/ThePyProgrammer/argus/issues/12#issuecomment-7402055055), [13 field note](https://github.com/ThePyProgrammer/argus/issues/13#issuecomment-7402055545), [19 field note](https://github.com/ThePyProgrammer/argus/issues/19#issuecomment-7402055943), [21 field note](https://github.com/ThePyProgrammer/argus/issues/21#issuecomment-7402056372), [9 field note](https://github.com/ThePyProgrammer/argus/issues/9#issuecomment-7402056825).

All six field notes were read back byte-for-byte. All six issues remain open; original bodies/checklists are unchanged. Native parent links remain #14 -> #12 and #19/#21 -> #15; #14 still blocks #12 and #12 still blocks #13. `publication-prepared.json`, `publication-result.json` and `publication-verification.json` retain the submitted text, exact saved links and state/dependency verification in the local artifact directory. No issue completion is claimed.

Final documentation-stage checks also passed: provenance inventory unchanged at 83 components /592 files /58 primary sources, 16 required provenance tests in 0.189 s, and `git diff --check`.
