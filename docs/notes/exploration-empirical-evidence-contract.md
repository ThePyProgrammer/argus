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

1. Use the existing MuJoCo3.6 classic renderer and `depth_to_pointcloud(..., cloud_config_key='1')` at320x240,70-degree FOV, extent8, znear.001/zfar10 (approximately.008/80 m clips). Camera is fixed at the origin. Render only inside unit-test invocations; no physics stepping or live exploration. Reference geometry is independently evaluated from authored plane/box/sphere/triangle equations; no rendered-depth fit, ICP pose, camera-state reading or extracted model pose enters the reconstruction/oracle. Authoring and scoring share declared fixture geometry; this is not physical metrology or immunity to common model/calibration errors.
2. Score every admitted point against the union of the declared reference surfaces. Call the metric **surface consistency distance**. It is not proof of the actual selected object/face, unique correspondence, nominal-ray first visibility or empty foreground. Record ambiguous-nearest possibilities separately where relevant. Existing visual/collision geometry/coverage obligations remain, including the actual robot meshes. These fixtures are not blanket validation of all production meshes or scenes.
3. Fixed surface-distance limit: **0.0021002 m**, the earlier restricted proposal's point allowance, now explicitly a phase-one empirical validation criterion even for this full-image campaign. For frontal plane-only cases also retain **0.001 m axial error**. No threshold widening, clipping of error tails, pixel masks removing boundaries, or dropping failed cases. All normal fixtures must yield all320*240 admitted points; foreground fixtures additionally need at least64 points nearer to the foreground reference than the background. These checks validate participation/completeness of these constructed fixtures, not general obstacle-detection completeness. Retain counts, maxima, descriptive95th/99th percentiles and all failed/invalid outcomes.
4. Freeze two existing-renderer quality profiles, with all other inputs identical: `default` uses slices28/stacks16/quads4/samples4; `dense` uses slices112/stacks64/quads4/samples4. Evaluate both on all development cases. Choose default if every development case passes; otherwise choose dense only if every development case passes; otherwise no candidate. This is a predeclared development-only selection rule, not automatic production adoption. Evaluate reserved cases only once for that selected profile. Reserved failure blocks the candidate; no fallback/profile retuning using reserved outcomes. A revised candidate requires a new version and new reserved cases.
5. Sphere/box/triangle fixtures include a background plane at8 m; plane-only fixtures do not, so it cannot hide a farther target. All reference rays are intended to have a valid in-range surface. Sizes are halfsizes/radii in metres, rotations are xyz rotation vectors in radians, positions use MuJoCo camera axes looking along negative Z. Mesh fixture is a convex tetrahedron with local vertices `(-.3,-.25,-.2),(.3,-.25,-.2),(0,.3,-.2),(0,0,.4)` and faces `(0,2,1),(0,1,3),(1,2,3),(2,0,3)`. Score its original authored triangles, not a fit to readback or compiler output.

### Development cases (fixed before outcomes)

| ID | Geometry / position / rotation |
| --- | --- |
| d-plane-near | Frontal plane at.05 m |
| d-plane-low | Frontal plane at.2 m |
| d-plane-mid | Frontal plane at3.5 m |
| d-plane-far | Frontal plane at9.75 m |
| d-plane-oblique-a | Plane origin(0,0,-1.5), rot(.10,-.12,.05) |
| d-plane-oblique-b | Plane origin(0,0,-5.5), rot(-.08,.10,-.03) |
| d-box | Box center(.10,-.05,-2), halfsize(.30,.18,.12), rot(.15,-.20,.08) |
| d-sphere-small | Sphere center(0,0,-1), radius.04 |
| d-sphere-large | Sphere center(.15,-.10,-3.2), radius.8 |
| d-tetra | Tetrahedron center(-.20,.05,-2.4), rot(.08,-.10,.03) |

### Reserved cases (not used to select the profile)

| ID | Geometry / position / rotation |
| --- | --- |
| h-plane-near | Frontal plane at.075 m |
| h-plane-mid | Frontal plane at2.25 m |
| h-plane-far | Frontal plane at9.6 m |
| h-plane-oblique-a | Plane origin(0,0,-3), rot(.09,.12,-.03) |
| h-plane-oblique-b | Plane origin(0,0,-6), rot(-.06,.08,.04) |
| h-sphere-small | Sphere center(.15,.05,-1.2), radius.075 |
| h-sphere-mid | Sphere center(-.20,.12,-2.7), radius.30 |
| h-sphere-large | Sphere center(.30,-.15,-4.5), radius.60 |
| h-box-a | Box center(-.15,.08,-2.8), halfsize(.22,.35,.12), rot(-.12,.18,.06) |
| h-box-b | Box center(.12,-.10,-1.7), halfsize(.18,.15,.42), rot(.18,-.08,-.05) |
| h-tetra-a | Tetrahedron center(.18,.10,-3), rot(-.12,.18,.04) |
| h-tetra-b | Tetrahedron center(-.12,-.10,-1.5), rot(.20,-.10,.15) |

These are reserved-for-this-change deterministic fixtures, not globally unseen data or independent physical trials. All share renderer, driver, oracle conventions and nominal calibration. Do not turn32 campaign case/profile results or millions of pixels into a population confidence interval. Future probabilistic claims require a declared sampling population, independent trial unit, joint fault/dependence model and separately frozen confidence/risk budget.

## Meaningful regression and fault criteria

- Check analytic oracle distances independently at known on/off-surface points, inside/outside box points, sphere directions and triangle interiors/edges/vertices, including rotated/translated references. Document double-precision reference limitations.
- Missing/nonfinite/malformed points, empty/missing references, partial images and insufficient foreground participation fail explicitly; an empty observation cannot report zero error success.
- A good background surface match does not certify foreground visibility or association. Frozen/wrong-room/common-mode ambiguities remain; the scorer must not invent detection of them from distance alone. Capture binding and uniquely referenced pose remain separate inputs.
- Verify empirical records cannot be promoted to certified metrics or pass the existing consumer, including an empirical case with zero measured error. Run relevant source/provider/rank/consumer regressions plus required provenance checks; preserve failures/artifacts in fresh output directories.
- Preserve source/version/quality/intrinsics/clip/case/reference digests, every rendered depth array, development/profile decision, all reserved outcomes, extraction/scoring wall costs and actual finish timestamp. No source latency confidence or navigation clearance is inferred from these timings.

## Later acceptance gates and remaining work

Phase one passes only if a profile passes all development cases and then all12 reserved cases under the frozen criteria. A pass means source fixture validation only. It does not deliver independent absolute pose, mount calibration, GPU freshness, physical map/coverage or future-motion evidence. A failure remains a failure even though the project adopted an empirical basis. Preserve original1 mm/.0002 ray and2 mm/.5 mrad pose targets as separate historical/proposed roles; do not claim a distance-to-any-surface metric validates every role.

Before empirical navigation integration, #12/#14 must provide separately versioned source and independent-reference/pose evidence, with actual configuration/domain/age/association validity and explicit empirical status. #13 must compose physical floor/map/history/body/stopping/future motion with those empirical allowances. #9 must define the measurable experimental navigation acceptance and report failures, scope, residual risk and exclusions; it must not present finite empirical performance as a safety guarantee. The approved simulation-age<=10 ms clock policy and separate wall-cost reporting remain. All live exploration must use `validate_exploration.py` with fresh artifacts and verified top-view coverage video.

The old deterministic requirement is retained as historical scope, with this approved empirical direction explicitly recorded under #9/#14. No original issue is marked resolved merely by choosing a different evidence basis, and no operational checkbox is silently narrowed to justify closure.
