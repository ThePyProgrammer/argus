# Collision-to-rendered-part correspondence (E34 / #14, #19, #13)

Follow-up: [E35 complete nominal collision-volume cover](exploration-collision-volume-cover.md)
supplies the previously missing complete upper geometry component for both exact
recipes, including interiors. The E34 separation witnesses below remain lower
diagnostics; E35 does not turn them into source visibility or free-space evidence.

## Frozen contract before new geometric outcomes

December 2, 2026. Start `9bbe9fcc9cad47e3824ab1b1f275f0653c699509`; clean tree verified. Read AGENTS.md, E33/E32/source-to-map notes, current #9/#12/#13/#14/#19/#21, actual Go2 XML/scene construction/mesh extraction/envelope code and primary MuJoCo mesh/geom/contact documentation. The user authorized matching the qualified model's 46 excluded collision candidates to rendered counterparts and checking protrusion across robot states, without inventing visibility/coverage assumptions or weakening motion criteria.

Structural inventory only, before this freeze: both Go2 robots have 23 excluded collision primitives each, on 26 articulated bodies total. Every such body has one or more rendered mesh geoms. Mesh IDs/assets are shared across robots, while geom/body IDs are distinct. Use a **same-rigid-body candidate association**, never a nearest mesh from another moving body at one pose. A candidate association is not a selected surface, guaranteed pixel visibility or proof of solid containment.

### What this contribution will establish

1. Implement a reusable offline, input-digest-bound correspondence audit reusing E33's closed-input/configuration checks. Record every excluded contact-mask/explicit-pair candidate, body/root ancestry, supported primitive/pose/size, own contact margin/gap/priority, same-body enabled rendered meshes, asset/compiled-vertex identities and local geometry. No `mjData`, actual pose, rendering, physics step or runtime map write enters this static audit.
2. Compute nominal body-frame support-point witnesses in the **26 fixed nonzero directions from `{-1,0,1}^3`**. Supported collision primitives: sphere, box, cylinder and capsule; unsupported shapes/candidate associations explicitly unavailable. Use compiled mesh vertices transformed once by compiled geom pose into the same body frame; do not reapply compiler mesh recenter/rotation/scale. The mesh vertex support is the support of its convex hull, an **outer set** of mesh triangles/any enclosed solid, not proof of occupied volume.
3. For each tested direction, compare a collision support point with the maximum visual-vertex support. A positive projected gap diagnoses a point outside the same-body visual convex hull, under ordinary nominal float64 geometry. Record the point, plane, involved geom IDs and gap. Classify a nominal protrusion only if gap >**1e-6 m** (fixed numerical reporting threshold); smaller gaps are unresolved, not certified zero. The maximum over 26 directions is a finite directional witness, **not** a complete distance maximum, containment proof, upper representation-error bound or calibrated allowance. Do not tune directions/threshold using outcomes.
4. Separately report the same points offset by that geom's nonnegative declared margin in the tested normal direction. Label this **own-margin expansion diagnostic**, not a complete mixed-pair contact envelope or actual contact-force prediction. Keep pair/priority/gap/solver, world dynamics and body/motion ownership explicit under #13. Never silently add or subtract a millimetre from clearance budgets.
5. Common-body rigidity makes these relative comparisons invariant under all proper rigid body poses and joint configurations: apply the same `R,t` to the visual set and collision point and rotate its normal. This is a conditional frame argument, not stability/reachability or soft-limit enforcement. Do not use visual parts from another articulated body to claim a uniform correspondence.

### Frozen validation and actual-model protocol

- Independent primitive fixtures check support points against enumerated box corners, sphere/capsule/cylinder geometry and independent directional oracles; exact represented-input rational dot products verify reported separating planes. Include rotations, translations, zero direction, nonfinite/unsupported inputs, hidden/absent/sibling-body meshes and contact-margin versus raw geometry. A convex-hull/no-direction separation result must never certify visual-solid containment, visibility or a free region; include a disconnected/hollow visual counterexample.
- Compile both existing E29 qualified recipes. Require complete accounting of **46 excluded candidates /26 body-local mesh sets** per recipe (or explicitly report any changed count/unavailable case as failure of that applicability claim). Preserve source XML/assets/models, compiled local meshes, all witness/association data, actual configuration/audit digests and costs. Report whatever protrusions occur; no required protrusion count or fitted padding value is predeclared.
- Crosscheck body-local extraction against the existing independently exercised `compiled_sensing_reference` world extraction. Use four **diagnostic**, unstepped configurations: original qpos0; home joints `(0,.9,-1.8)` repeated for both robots; all model hinge lower endpoints; all upper endpoints. These are not new E29-admitted exposures or dynamically stable/reachable poses. For every recorded directional witness, verify transformed point/plane/support gaps within **1e-10 m** under the common body transform.
- At each diagnostic configuration, check raw protrusion witnesses against **all individual rendered robot-mesh world AABBs**. A point outside every such outer box is a sufficient nominal witness outside all robot visual meshes at that pose. A point inside any box is unresolved, not inside a solid. This is distinct from same-body separation; no claimed all-world first-visible failure follows. Archive all results, including unavailable/failed controls; no camera acquisition, simulation step, live attempt or new video is required.
- Run affected correspondence/source/provider/history/grid/consumer and required provenance tests. Keep all first-visible/free/collision/motion fields unavailable, nominal seed uncertified, truth diagnostic-only, obstacles/margins/rank/source admission unchanged. Commit small changes and publish/read back partial #14/#19/#13/#12/#21/#9 contributions with original criteria/open states preserved. Full issue completion is not implied by matching meshes or finding nominal protrusions.

Primary sources: [MuJoCo 3.6.0 mesh/geom definitions](https://mujoco.readthedocs.io/en/3.6.0/XMLreference.html), [collision/contact semantics](https://mujoco.readthedocs.io/en/3.6.0/computation/index.html) and the actual versioned Go2 XML/assets in this repository. The support-point comparison and association policy are project-authored diagnostics. Mesh/compiler/float arithmetic and actual source correspondence are not recertified here; existing scientific/operational gaps remain.

## Implemented contribution and measured results

Criteria `9633e60596ace8a74f7bb84afd02c1071bcaa61b`; implementation/actual-model validation `084cdf2dc04d68ce25054e56e80ad8c339e14061`, local/unpushed. The frozen association/primitive/frame checks pass for both existing qualified model recipes. This is a nominal representation audit, not a source visibility or collision-clearance certificate.

### Explain it to me like I'm 10: before and after

The simulator uses simple shapes for robot collisions and detailed meshes for drawing. We now identify which drawings move with each collision shape and find concrete places where the simple shape sticks outside those drawings. Looking at another moving leg can hide that difference in one pose, so one convenient snapshot cannot prove the relationship holds when joints move.

| Ordered event | Before E34 | After E34 |
| --- | --- | --- |
| 1. Identify excluded geometry | E33 counted 46 excluded collision candidates | **Every candidate linked to its own rigid body's rendered mesh set**, with source/assets/local coordinates retained |
| 2. Compare representations | No quantified same-part comparison | **Fixed nominal support points/planes diagnose protrusion**, without assuming zero mismatch |
| 3. Treat no detected gap | No containment decision | **Inconclusive**, never visual-solid containment or pixel visibility |
| 4. Change joints | No association-specific invariance check | **Common-body rigid-frame argument plus independent four-configuration crosschecks** |
| 5. Borrow neighbouring visuals | Possible confusion from one pose | **Separate whole-robot outer-box diagnostics**, no uniform cross-body assumption |
| 6. Map/execute | No justified free/collision coverage | Same unavailable representation upper bound and no free/motion permission |

### Code changes (TL;DR) and meaning of the witnesses

`src/slam/collision_visual_correspondence.py::audit_collision_visual_correspondence` reuses E33's closed-input/configuration binding and compiles the exact nominal source model offline. It accounts for all excluded contact-mask/explicit-pair candidates, records body/root/geom IDs, primitive poses/sizes, margin/gap/priority, and same-body mesh candidates with asset names and compiled body-vertex hashes. Missing/sibling/unsupported rendered geometry refuses instead of silently dropping a possible counterpart. The audit reads no `mjData` or live camera truth, creates no Renderer, steps no physics and changes no map.

`body_mesh_vertices` applies compiled geom rotation/translation once to compiled mesh vertices. It does not reapply the compiler's recentering/principal-axis transforms. `primitive_support_point` handles nominal spheres, boxes, cylinders and capsules in 26 fixed nonzero integer directions. `CollisionVisualAudit` returns immutable copy-safe JSON snapshots with detailed rows; all coverage/solid/first-visible/free/collision/motion permissions remain false and `representation_error_upper_m` remains null.

For a tested normal `n`, nominal collision point `p`, and same-body visual vertices `V`, the signed diagnostic gap is:

```text
g = (dot(n,p) - max(dot(n,v) for v in V)) / norm(n)
```

If `g > 1e-6 m`, this nominal point is separated from the visual vertex convex hull in that direction, under the stated float geometry assumptions. Every visual triangle is contained in that hull. A nonpositive tested gap proves neither hull/solid containment nor visibility. The largest of 26 gaps is not a complete distance maximum or an upper allowance, so it cannot be used as clearance padding. Primitive/support-plane checks do not recertify source/raster/mesh metrology.

The separate own-margin point offsets `p` along the tested unit normal by the geom's declared nonnegative margin. This diagnoses that single-geom expansion only. Pair parameter mixing, explicit pairs, priorities, gaps, solver activation and complete physical contact envelopes remain separate. No clearance margin changes.

`tests/slam/test_collision_visual_correspondence.py` validates primitive support/membership independently, checks exact represented-input rational plane calculations, rotations/invalid inputs, explicit rejection of missing/sibling/nonmesh counterparts, no-gap versus hollow/disconnected-set semantics, immutability and consumer-promotion refusal. Initial 29 combined source/correspondence checks pass in 2.94 s; after adding an explicit unsupported-rendered-primitive omission control, final **30 pass in 2.85 s**, including 18 new correspondence cases. No failure or outcome-driven numerical tuning occurred.

### Complete actual-model association and protrusion results

Both original E29 configurations retain **46/46 candidates associated with 26 same-body sets and 66 rendered mesh geoms**. Each robot contributes 23 collision primitives and 33 meshes. These model recipes share geometry/assets; they are dependent checks, not independent calibration trials. No actual camera exposure or new source qualification is performed.

For **each** qualified model recipe, aggregated across the two robots:

| Body part | Candidates | Raw nominal protrusion witnesses | Own-margin expansion diagnostics | Largest tested raw signed gap | Largest tested own-margin gap |
| --- | ---: | ---: | ---: | ---: | ---: |
| Base |6 |6 |6 |60.101998 mm |61.101998 mm |
| Hips |8 |8 |8 |62.482998 mm |63.482998 mm |
| Thighs |8 |0 |8 |-.692818 mm |.307182 mm |
| Calves, including feet |24 |24 |24 |2.255405 mm |3.255405 mm |
| Total |46 |38 |46 |62.482998 mm |63.482998 mm |

The largest same-part raw witness belongs to geom25, `robot_a_FL_hip`, and matching mirrored/repeated parts. Its nominal separation from its **same-body candidate mesh hull** is .06248299822614341 m in a tested direction. This is not the distance to all robot visuals: neighbouring thigh meshes can cover some hip points in particular poses. The eight thighs without raw witnesses remain unresolved, not certified contained. The own-margin 46/46 result is not a claim that all 46 raw shapes protrude or that a pair contact envelope was proved.

### Joint-state scope and whole-robot distinction

If `p` and every candidate vertex move by the same proper rigid `R,t`, while `n` rotates by `R`, translation cancels in the signed support difference and Euclidean projection length is preserved. Their relative geometry therefore does not depend on upstream/free/joint/body poses. This explains the **same-body** association's all-configuration scope; it says nothing about dynamic stability, hard joint-limit enforcement, pixel visibility or a counterpart on another articulated body.

Both source models pass independent extraction and point/plane checks at qpos0, home `(0,.9,-1.8)` joints, and all hinge lower/upper endpoints. These are diagnostic forward configurations, not stepped trajectories, stability claims or expanded E29 admission. The maximum body-local-to-independent-world mesh extraction discrepancy is **8.882e-16 m**; maximum support-gap discrepancy is **1.950e-15 m**, within frozen 1e-10 m. All **9,568** directional point/plane comparisons across 8 model configurations verify.

Separate sufficient exterior checks compare raw protrusion points against every individual rendered **robot-mesh world AABB**. A point outside every such outer box is outside those nominal mesh surfaces/any enclosed solids at that pose. Being inside one box is unresolved. These checks do not establish an all-world collision/visibility result or the camera's observations at those points.

| Diagnostic state | Candidates with a raw point outside all robot-mesh AABBs, each model | Such directional points, development / reserved |
| --- | ---: | ---: |
| qpos0 |28 |52 /52 |
| Home |14 |38 /38 |
| Lower endpoints |14 |22 /23 |
| Upper endpoints |18 |28 /28 |

At home, the exterior candidates are six base and eight calf/foot candidates. At lower endpoints, they are six base and eight hips. This demonstrates why another body's visual covering in one pose cannot simply be borrowed as a uniform relationship. The 22/23 sufficient-point difference reflects world-axis AABB looseness under the two global poses; it is not a change in their identical body-local representation gaps. No full shape containment, absence of other environment geometry, active contact, actual camera miss or physical-free cell follows from these outer-box checks.

### Archive verification, costs and provenance

The actual-model test passes in **35.58 s**; full compile/audit/forward/extraction/check/archive loop **30.096266 s**, finishing `2026-12-02T21:14:19.987923+00:00` (**December 2, 16:14:19 Eastern**). Each static audit 1.011--1.097 s, diagnostic forward/extraction/check states .366--.515 s before state archiving. These are offline costs, not sensor latency or useful-motion performance. Render acquisitions, physics steps and live attempts are all zero; no video is required or missing.

Independent archive verification checks all **34** XML/model/asset/local-mesh/state/witness archive hashes, source configuration/body-vertex identities, primitive point membership, reconstructed separating planes, and world point/normal/mesh/AABB flags across all 8 configurations. Maximum nominal primitive membership discrepancy and independent plane discrepancy are each **1.388e-17 m**. **34 protected existing source/reference/provider/history/grid/legacy-map/floor/guard/envelope/scene-builder/Go2-model files** remain unchanged from `9bbe9fc`; existing robot asset bytes match the bound archive inputs. No model, obstacle, source filter, seed, rank, margin, clock or risk rule changes.

Final **831 affected correspondence/source/provider/history/grid/visibility/consumer tests pass in 146.32 s**, with one unchanged long Go2 calibration campaign deselected. **75 existing mapping/floor/frontier/planner/clearance tests pass in 11.27 s**. The two-model/eight-state geometry protocol runs separately as reported above. Provenance passes **82 components / 589 files / 57 primary sources**, all **16 checker tests in .338 s**. All three new source/test files are explicitly assigned/reviewed under `collision-visual-correspondence`. Primary sources describe model/mesh/contact semantics; the association and support-plane formulas are project-authored diagnostics, not a published method reproduction or independent scientific approval. No software validation failure occurred in this stage.

Local-only artifacts: `outputs/exploration-planning/independent-evidence-14/collision-visual-correspondence-01/`, with full `actual-model-audit-01/report.json`, 34 input/output archives, unit/regression/provenance logs, `verification-01.json` and GitHub publication/readbacks. No runtime truth feedback or fresh camera trial is introduced.

### Decision and operational limits

The actual qualified nominal model does **not** justify assuming zero sensing-to-collision mismatch from same-body association. There are concrete separating points, including points outside all robot visual outer boxes at diagnostic poses. Conversely, every nonseparated or box-overlapping case remains unresolved. Do not turn the 62.483 mm witness into a uniform padding value: it is a sampled directional separation from one candidate set, not an upper bound, and says nothing about whether those surfaces are observed.

Before any physical free claim, #19/#14 still need a whole-object sensing/collision coverage relationship for the actual admitted articulation/domain, including unknown or occluded parts and contact-envelope assumptions. Borrowing neighbouring articulated parts requires joint-domain/measurement and geometry evidence that remains valid over that domain. Whole-region pixel/feature/raster visibility is still a separate missing premise from E33. #13 retains current-body, historical-map/persistence, stopping/future-motion and complete motion ownership; no scalar zero or error cancellation is inferred.

#12 source/provider integration and #21's broader names/aliases/fidelity remain open, as does #9 useful-motion acceptance. Existing Go2 collision-envelope controls are untouched. Keep all six original issue criteria/open states; this contribution completes the bounded nominal correspondence investigation only, not any whole issue or operational free-space path.

### Verified GitHub handoff

Exact saved partial correspondence notes read back on [#14](https://github.com/ThePyProgrammer/argus/issues/14#issuecomment-7359231397), [#19](https://github.com/ThePyProgrammer/argus/issues/19#issuecomment-7359232178), [#13](https://github.com/ThePyProgrammer/argus/issues/13#issuecomment-7359232898), [#12](https://github.com/ThePyProgrammer/argus/issues/12#issuecomment-7359233579), [#21](https://github.com/ThePyProgrammer/argus/issues/21#issuecomment-7359234346), [#9](https://github.com/ThePyProgrammer/argus/issues/9#issuecomment-7359235144). All six original issue bodies/checklists and open states are verified unchanged. Native #14 parent/blocking #12, #12 blocking #13 and #19/#21 parent #15 relationships are preserved. Local `publication-result.json` retains saved text/readbacks. No issue closed, original criterion narrowed or commit pushed.

Final encoding review restored unchanged UTF-8 historical text in the evidence index and repaired apostrophes/range dashes that the Windows shell had replaced in 24 E31--E34 field notes. All 24 punctuation-only corrections were read back exactly; scientific measurements, criteria and original issue bodies/checklists/states are unchanged. Prior text/readbacks and the correction log are preserved under this stage, rather than rewriting scientific input/output archives.
