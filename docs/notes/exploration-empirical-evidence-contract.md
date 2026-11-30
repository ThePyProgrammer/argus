# Empirical simulator evidence contract (E22 / #9 / #14)

## Decision and scope

November 30, 2026. The user approved pursuing the empirical simulator-only option after the existing-renderer review. Retain MuJoCo depth. The evidence basis is **performance measured against declared independent reference computations in frozen cases**, with explicit limitations, rather than a claimed deterministic all-domain certificate. This decision does not assert that the old guarantee is impossible or require a replacement sensor.

Start `80b3dfe`, working tree verified clean. This record makes the approved direction concrete. It freezes the first source-evaluation campaign and the path to later operational acceptance. It does not turn an untested empirical number into motion permission. The existing certified-only consumer remains unchanged until source, independent pose, mounting, capture and #13 map/motion evidence satisfy an explicitly implemented empirical policy. No new risk probability, navigation confidence percentage or guaranteed future coverage is asserted.

## Explain it to me like I'm 10

We will check the existing camera against shapes whose geometry we know separately, keep some cases aside until the settings are chosen, and report every failure. Passing those checks means it worked in those cases. It does not mean every future point must be that accurate. Lots of pixels from one picture are not lots of independent experiments.

Parent #9 owns the evidence/risk basis. #14 owns independent source/reference evidence, #12 the actual provider/policy integration, and #13 historical maps, physical floor/coverage/body/stopping/future motion. **How this helps the parent issue (like I'm 10):** it supplies a testable route for the error ruler without pretending test results are guaranteed limits. None of the parent issues is closed by choosing that route.

## Current and proposed flow

Current production: nominal depth/calibration -> cloud -> relative ICP plus uncertified seed -> existing evidence/rank gates -> unavailable -> stop. The historical deterministic evidence contract remains documented; this empirical direction is an explicit change of intended evidence basis, not retrospective success under that contract.

Proposed staged flow, **symbolic pseudocode; not implemented navigation behavior**:

```text
frozen domain + reference oracle + development cases -> choose frozen candidate
chosen candidate + untouched reserved cases + fault checks -> empirical report
complete source/pose/mount/capture/map evidence + explicit empirical admission policy
    -> experimental navigation evaluation through the required video workflow
```

The first implementation is an offline source scorer and unit-render campaign. Its records are labelled empirical and rejected by the existing navigation consumer. Reported validation limits are fixed criteria, not certified bounds or maxima fitted after looking at reserved cases. Any future empirical provider needs a distinct type/policy, configuration/domain binding, expiry/unavailable handling and measurable operational criteria; it must not use `certified_upper_bound` or weaken permanent rank-loss protection.

## Frozen phase-one numerical and protocol criteria

1. Use the existing MuJoCo 3.6 classic renderer and `depth_to_pointcloud(..., cloud_config_key='1')` at 320x240, 70-degree FOV, extent 8, znear .001/zfar 10 (approximately .008/80 m clips). Camera is fixed at the origin. Render only inside unit-test invocations; no physics stepping or live exploration. Reference geometry is independently evaluated from authored plane/box/sphere/triangle equations; no rendered-depth fit, ICP pose, camera-state reading or extracted model pose enters the reconstruction/oracle. Authoring and scoring share declared fixture geometry; this is not physical metrology or immunity to common model/calibration errors.
2. Score every admitted point against the union of the declared reference surfaces. Call the metric **surface consistency distance**. It is not proof of the actual selected object/face, unique correspondence, nominal-ray first visibility or empty foreground. Record ambiguous-nearest possibilities separately where relevant. Existing visual/collision geometry/coverage obligations remain, including the actual robot meshes. These fixtures are not blanket validation of all production meshes or scenes.
3. Fixed surface-distance limit: **0.0021002 m**, the earlier restricted proposal's point allowance, now explicitly a phase-one empirical validation criterion even for this full-image campaign. For frontal plane-only cases also retain **0.001 m axial error**. No threshold widening, clipping of error tails, pixel masks removing boundaries, or dropping failed cases. All normal fixtures must yield all 320*240 admitted points; foreground fixtures additionally need at least 64 points nearer to the foreground reference than the background. These checks validate participation/completeness of these constructed fixtures, not general obstacle-detection completeness. Retain counts, maxima, descriptive 95th/99th percentiles and all failed/invalid outcomes.
4. Freeze two existing-renderer quality profiles, with all other inputs identical: `default` uses slices 28/stacks 16/quads 4/samples 4; `dense` uses slices 112/stacks 64/quads 4/samples 4. Evaluate both on all development cases. Choose default if every development case passes; otherwise choose dense only if every development case passes; otherwise no candidate. This is a predeclared development-only selection rule, not automatic production adoption. Evaluate reserved cases only once for that selected profile. Reserved failure blocks the candidate; no fallback/profile retuning using reserved outcomes. A revised candidate requires a new version and new reserved cases.
5. Sphere/box/triangle fixtures include a background plane at 8 m; plane-only fixtures do not, so it cannot hide a farther target. All reference rays are intended to have a valid in-range surface. Sizes are halfsizes/radii in metres, rotations are xyz rotation vectors in radians, positions use MuJoCo camera axes looking along negative Z. Mesh fixture is a convex tetrahedron with local vertices `(-.3,-.25,-.2),(.3,-.25,-.2),(0,.3,-.2),(0,0,.4)` and faces `(0,2,1),(0,1,3),(1,2,3),(2,0,3)`. Score its original authored triangles, not a fit to readback or compiler output.

### Development cases (fixed before outcomes)

| ID | Geometry / position / rotation |
| --- | --- |
| d-plane-near | Frontal plane at .05 m |
| d-plane-low | Frontal plane at .2 m |
| d-plane-mid | Frontal plane at 3.5 m |
| d-plane-far | Frontal plane at 9.75 m |
| d-plane-oblique-a | Plane origin (0,0,-1.5), rot (.10,-.12,.05) |
| d-plane-oblique-b | Plane origin (0,0,-5.5), rot (-.08,.10,-.03) |
| d-box | Box center (.10,-.05,-2), halfsize (.30,.18,.12), rot (.15,-.20,.08) |
| d-sphere-small | Sphere center (0,0,-1), radius .04 |
| d-sphere-large | Sphere center (.15,-.10,-3.2), radius .8 |
| d-tetra | Tetrahedron center (-.20,.05,-2.4), rot (.08,-.10,.03) |

### Reserved cases (not used to select the profile)

| ID | Geometry / position / rotation |
| --- | --- |
| h-plane-near | Frontal plane at .075 m |
| h-plane-mid | Frontal plane at 2.25 m |
| h-plane-far | Frontal plane at 9.6 m |
| h-plane-oblique-a | Plane origin (0,0,-3), rot (.09,.12,-.03) |
| h-plane-oblique-b | Plane origin (0,0,-6), rot (-.06,.08,.04) |
| h-sphere-small | Sphere center (.15,.05,-1.2), radius .075 |
| h-sphere-mid | Sphere center (-.20,.12,-2.7), radius .30 |
| h-sphere-large | Sphere center (.30,-.15,-4.5), radius .60 |
| h-box-a | Box center (-.15,.08,-2.8), halfsize (.22,.35,.12), rot (-.12,.18,.06) |
| h-box-b | Box center (.12,-.10,-1.7), halfsize (.18,.15,.42), rot (.18,-.08,-.05) |
| h-tetra-a | Tetrahedron center (.18,.10,-3), rot (-.12,.18,.04) |
| h-tetra-b | Tetrahedron center (-.12,-.10,-1.5), rot (.20,-.10,.15) |

These are reserved-for-this-change deterministic fixtures, not globally unseen data or independent physical trials. All share renderer, driver, oracle conventions and nominal calibration. Do not turn 32 campaign case/profile results or millions of pixels into a population confidence interval. Future probabilistic claims require a declared sampling population, independent trial unit, joint fault/dependence model and separately frozen confidence/risk budget.

## Meaningful regression and fault criteria

- Check analytic oracle distances independently at known on/off-surface points, inside/outside box points, sphere directions and triangle interiors/edges/vertices, including rotated/translated references. Document double-precision reference limitations.
- Missing/nonfinite/malformed points, empty/missing references, partial images and insufficient foreground participation fail explicitly; an empty observation cannot report zero error success.
- A good background surface match does not certify foreground visibility or association. Frozen/wrong-room/common-mode ambiguities remain; the scorer must not invent detection of them from distance alone. Capture binding and uniquely referenced pose remain separate inputs.
- Verify empirical records cannot be promoted to certified metrics or pass the existing consumer, including an empirical case with zero measured error. Run relevant source/provider/rank/consumer regressions plus required provenance checks; preserve failures/artifacts in fresh output directories.
- Preserve source/version/quality/intrinsics/clip/case/reference digests, every rendered depth array, development/profile decision, all reserved outcomes, extraction/scoring wall costs and actual finish timestamp. No source latency confidence or navigation clearance is inferred from these timings.

## Later acceptance gates and remaining work

Phase one passes only if a profile passes all development cases and then all 12 reserved cases under the frozen criteria. A pass means source fixture validation only. It does not deliver independent absolute pose, mount calibration, GPU freshness, physical map/coverage or future-motion evidence. A failure remains a failure even though the project adopted an empirical basis. Preserve original 1 mm/.0002 ray and 2 mm/.5 mrad pose targets as separate historical/proposed roles; do not claim a distance-to-any-surface metric validates every role.

Before empirical navigation integration, #12/#14 must provide separately versioned source and independent-reference/pose evidence, with actual configuration/domain/age/association validity and explicit empirical status. #13 must compose physical floor/map/history/body/stopping/future motion with those empirical allowances. #9 must define the measurable experimental navigation acceptance and report failures, scope, residual risk and exclusions; it must not present finite empirical performance as a safety guarantee. The approved simulation-age <=10 ms clock policy and separate wall-cost reporting remain. All live exploration must use `validate_exploration.py` with fresh artifacts and verified top-view coverage video.

The old deterministic requirement is retained as historical scope, with this approved empirical direction explicitly recorded under #9/#14. No original issue is marked resolved merely by choosing a different evidence basis, and no operational checkbox is silently narrowed to justify closure.

## Phase-one results and concrete decision

Criteria were committed at `bcd6616` before any new render outcome. Source/scorer/tests/provenance implementation is `6201942` (local/unpushed). All fixture and profile values match that freeze. The approved empirical direction is now backed by a complete first source campaign; mathematical proof of the entire GPU pipeline is not imposed as a prerequisite of this empirical path. Surface consistency remains a limited measured quantity, with the independently referenced pose, capture and map obligations below still open.

### Explain it to me like I'm 10: before and after

The renderer approximates a curved sphere using flat faces. Under the default settings, points on our large sphere were too far from the reference sphere for the frozen test. The predeclared denser setting used smaller faces and passed that case. We selected settings using the development cases, then checked twelve reserved cases. This is a setting change within the existing renderer, not a new camera or depth backend.

| Ordered event | Before / default fixture configuration | After / empirically selected candidate |
| --- | --- | --- |
| 1. Set evidence basis | Prior work sought deterministic source certificates | **User approved pursuing empirical simulator evidence with explicit limits** |
| 2. Represent curved geometry | slices 28/stacks 16 in the tested default profile | **Predeclared slices 112/stacks 64 candidate**, other XML inputs unchanged |
| 3. Score development | **9/10 pass; large sphere fails at 8.431858 mm** | **10/10 pass**, same sphere 0.528832 mm; no threshold changes |
| 4. Assess reserved cases | Not used to select settings | **12/12 pass for the development-selected dense profile** |
| 5. Apply to production | Existing source/provider/gates | Existing source/provider/gates; **dense candidate is not adopted into production** |

### Code changes (TL;DR)

`src/slam/empirical_sensor_validation.py` implements reference distances for planes, spheres, oriented boxes and authored triangles, and `assess_surface_case()` applies the fixed fixture criteria to every admitted point. References are declared inputs evaluated separately from the renderer; they are not independent physical metrology. The implementation uses double precision, with oracle accuracy checked at known analytic points and against separate algorithms. It does not infer calibrated intrinsics, absolute pose, actual selected-face identity, foreground completeness or capture freshness.

`EmpiricalCaseAssessment` returns `kind='empirical_validation'`, descriptive case metrics and null/unavailable operational metric fields. Successful fixture evaluation cannot be converted into `certified_upper_bound`; the current consumer rejects it even with zero measured error. Future empirical admission must be a distinct explicitly implemented policy using complete evidence, not a renamed certificate.

`tests/slam/test_empirical_sensor_validation.py` implements the frozen models, two-profile development comparison and single reserved campaign, plus independent oracle/protocol/invalid-data/consumer tests. Analytic distances are checked for translated/rotated surfaces, triangle interiors/edges/vertices and box interior/exterior points. Empty/partial images, invalid inputs and unused foreground fail explicitly. A known tangential/common-reference-bias example still scores a good wall match; this limitation is preserved rather than claimed detected.

The new component/source and test ownership are explicit in the provenance catalogue. References distinguish the existing MuJoCo geometry/pinhole path from the separately used Trimesh verification oracle; none is claimed to certify this campaign or its composition.

### Measured outcomes

| Partition/profile | Passing fixture cases | Maximum surface consistency distance |
| --- | --- | --- |
| Development/default | 9/10 | 8.431858216 mm (large sphere; **fails 2.1002 mm**) |
| Development/dense | 10/10 | 0.708580017 mm (far plane) |
| Reserved/dense | 12/12 | 0.686264038 mm (far plane) |
| Large sphere/default -> dense | Fail -> pass | 8.431858216 -> 0.528831841 mm |

Every normal case returned all 76,800 points; every foreground fixture exercised at least 64 foreground-nearer points. Frontal plane axial checks also pass 1 mm, including the 9.75 m development and 9.6 m reserved planes. All failures and error tails are retained. The default profile was not run on reserved cases; there was no profile fallback after examining reserved outcomes.

Across 32 case/profile observations there are 2,457,600 scored pixels, not that many independent trials. Only 22 unique authored fixtures exist, with common renderer/driver/nominal calibration and shared authoring conventions. Twelve reserved cases are reserved-for-this-change, not globally unseen or independent physical data. No population confidence interval, future worst-case bound or navigation failure probability follows. Future unchanged replays are regressions, not new held-out trials; a tuned candidate needs a new version and newly reserved cases.

The large-sphere observation includes the distance between rendered tessellation and the analytic primitive reference; it must not be labelled pure floating-point noise. The actual configured benchmark scene reviewed previously contained meshes/boxes, not this complete calibration family. This does not establish that the large sphere caused earlier exploration stops or that all production meshes are validated. Camera origin/orientation are fixed here; world-coordinate translation/cancellation, real robot mounts, varied camera poses, dynamic occluders/materials and full sensing/collision representation/coverage remain outside these results.

### Independent verification and software checks

All 64 XML/depth archive digests verify. XML comparisons confirm that default/dense development cases differ only in the frozen slices/stacks; the eight non-spherical depth arrays are bit-identical. Independent manual nominal-K reconstruction exactly matches the existing Open3D point coordinates on these arrays. A separate closest-point construction, with Trimesh 5.2.0 `closest_point_naive` for triangles, checks all archived pixels: maximum disagreement between reported and independently recomputed case maxima is 2.934e-16 m. This is implementation crosschecking under common reference assumptions, not independent scientific review or a source guarantee.

**380 source/scorer/provider/rank/map-consumer regressions pass in 28.41 s**, with the already observed E22 campaign and the unchanged expensive RGB acquisition/proof campaign deselected. The E22 campaign's separate software/protocol test passes in 13.45 s; that passing test is distinct from the default profile's failed research criterion. The initial 19 oracle/protocol cases pass in 3.02 s and are included in the 380-case regression, not additional distinct cases. The earlier 18-case run before the final limitation test is also preserved. No software test failures occurred in this phase.

The provenance check passes 72 components/548 files/54 source records; all 16 checker tests pass in 0.258 s. These verify traceability tooling, not renderer performance. Source/test content receipts are recorded only for the newly reviewed component.

The campaign acquisition/scoring loop costs 8.811092 s and finishes at `2026-11-30T19:38:14.165723+00:00`; archive hashing/final report write follow. Independent archived-data crosschecks cost 45.228994 s. These are local costs, not runtime sensor deadlines or simulation-age attestation. All captures declare simulation time 0 and no capture binding is attested by this unit harness. The approved simulation-clock policy is unchanged.

Local-only artifacts under `outputs/exploration-planning/independent-evidence-14/`: `empirical-source-campaign-01/` contains `campaign-report.json`, all 32 depth NPZ/XML pairs, `case-results.csv` and `verification.json`; `empirical-oracles-01.log`, `empirical-oracles-02.log`, `empirical-source-campaign-01.log`, `empirical-regressions-01.log` and provenance logs preserve software results. No package/dependency installation occurred. These new fixtures perform zero physics steps, physical trials or live exploration attempts; unit renders require no exploration video. Surrounding regression tests keep their existing unit-render/short-episode fixtures under synthetic evidence.

### Completion status and next evidence

- [x] Record the approved empirical direction, explicit claim limits and staged consumer policy.
- [x] Freeze numerical criteria, development/reserved cases and profile-selection rule before outcomes.
- [x] Implement/scientifically label the scorer, preserve invalid/missing/failing cases and test strict-consumer refusal.
- [x] Evaluate both development profiles and the selected profile's reserved cases without threshold/profile retuning.
- [x] Independently crosscheck all archived data and run regression/provenance checks.
- [ ] Bind a validated empirical profile to actual source/capture/configuration and cover the intended runtime geometry/camera domain.
- [ ] Supply independently referenced empirical pose/mount/association evidence and #13 physical map/history/body/future-motion composition.
- [ ] Implement/version/test empirical admission and run useful-motion validation under frozen #9 criteria with required videos.

The dense profile is an empirical source-fixture candidate. It is not a production calibration artifact for every scene, a certificate, a completed independent-pose source or motion permission. The empirical pathway no longer waits for a complete deterministic GPU proof, but still needs evidence for the remaining declared roles and runtime validity. All historical deterministic failures/criteria remain preserved; original operational checkboxes are not cleared by these finite results.

### Verified E22 publication

Published and read back the [#9 empirical direction/contract](https://github.com/ThePyProgrammer/argus/issues/9#issuecomment-7290149455), [#14 source campaign results](https://github.com/ThePyProgrammer/argus/issues/14#issuecomment-7290150056) and [#12 integration dependency](https://github.com/ThePyProgrammer/argus/issues/12#issuecomment-7290150918). The user-approved change of intended evidence basis is explicit; no claim is made that the former guaranteed-bound requirements were satisfied. Original issue bodies/history/checklists and open states remain preserved, with #14's original 2 checked/4 unchecked criteria. Native dependencies are verified: #14 child of and blocking #12, #12 blocking #13, and #12/#13 children of #9. Local-only `publication-result.json` preserves exact saved notes/readback. No issue closed, no commits pushed and no production profile changed.
