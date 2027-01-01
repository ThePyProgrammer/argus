# How the methods fit together, and what remains unsupported

Argus has a coherent *architectural* decomposition: acquisition, pose estimation,
mapping, goals, route search, following, guarding and joint control have explicit
interfaces. Its *scientific* validity must be assessed at those interfaces as well
as inside each method. No single paper establishes correctness of the combined
stack, and this audit does not supply such a proof.

The relationships below describe inspected code and declared contracts, not an
observed new live run. Exact source content/revision is recorded in
[inventory.json](inventory.json).

## The intended exploration chain

```mermaid
flowchart TD
    SIM[MuJoCo physics and RGB/depth capture] --> GEO[Pinhole unprojection and local surface cloud]
    SEED[Simulator initial pose] --> ICP
    GEO --> ICP[Point-to-plane relative odometry]
    ICP --> EST[Estimated camera pose and accepted scan]
    EST --> DISPLAY[Diagnostic accumulated global cloud]
    ICP --> NUM[Numerical chain support]
    EST --> PERMIT[Navigation map admission]
    NUM --> PERMIT
    EVID[Absolute pose, sensor and historical map evidence] --> PERMIT
    PERMIT --> FLOOR[Floor extraction and occupied voxels]
    FLOOR --> GRID[Free / occupied / unknown XY planning grid]
    GRID --> FRONT[Frontiers and reachable candidate cells]
    TEAM[Two-robot region preference] --> FRONT
    GRID --> ASTAR[Inflation, A* and checked smoothing]
    FRONT --> ASTAR
    ASTAR --> FOLLOW[Lookahead proportional heading follower]
    FOLLOW --> GUARD[Motion and stopping-tail guard]
    GRID --> GUARD
    GUARD --> GAIT[Analytical joint-waveform trot]
    GAIT --> SIM
    FLOOR --> UNION[Team voxel union output]
    SIM --> SCORE[Passive truth-assisted coverage/contact evaluation]
```

The arrows into map admission are requirements, not evidence that the required
inputs exist. The optional pose/ray/visibility experiments do **not** currently
populate an operational certificate at that gate. Team union is an output
branch; it does not become the two robots' common planning map.

## The current operational break

The ICP backend advertises `icp_observability_chain_v1` support. In
`ExplorationLoop._update_slam`, this makes the numerical support check and the
absolute pose/map check relevant to navigation-map admission. The current
`DepthOnlyEvidenceProvider` produces `kind='unavailable'`, with null metric
bounds; it cannot produce `kind='certified_upper_bound'`. `PoseMapUncertainty.check`
therefore refuses permission even if relative registration was accepted and
full-rank. Map insertion and motion remain gated.

This is deliberate refusal to claim missing evidence. It is **not useful
exploration**, and it does not mean the pose estimator or its diagnostic cloud
has disappeared. Optional backends and teleoperation/random-control paths can
have different capability checks; this finding is about the inspected ICP
exploration wiring, not a certification of every runtime mode.

Historical movement/coverage videos and notes remain valuable records of their
own revisions. They cannot establish that a later, stricter branch both obeys
the gate and still achieves nonzero useful navigation. Existing documentation
that narrates the full loop must be read with this current gate in mind.

Code: [evidence provider](../../src/slam/uncertainty.py),
[consumer](../../src/exploration/pose_uncertainty.py),
[wiring](../../src/exploration/exploration_loop.py),
[capabilities](../../src/slam/backends/icp_backend.py).
Evidence: [pose-evidence investigation](../notes/exploration-pose-evidence-validation.md),
[independent-evidence field notes](../notes/exploration-independent-evidence-field-notes.md).
Those notes discuss existing issues #9, #12, #13 and #14; this audit does not
change their state or replace their acceptance criteria.

## Boundary-by-boundary assessment

| Boundary | What is consistent with established techniques | What does not follow automatically |
| --- | --- | --- |
| Image/depth to points | Pinhole projection and rigid frame transforms | Nominal intrinsics and depth sanitation do not establish sensor calibration error or center-ray surface association. |
| Points to motion | Point-to-plane least squares and weak-direction suppression | Full rank, overlap and tiny residual do not establish correct global correspondences, absolute accuracy or bounded chain drift. |
| Relative poses to map | Rigid composition and scan accumulation | Drift and common bias do not vanish with repeated samples; old scans are not automatically corrected. |
| Plane to free space | Orthogonal plane fitting | The height/support/history rules can mistake a low surface for floor; a fitted plane is not a traversability proof. |
| Voxels to planning grid | Height projection and categorical occupancy are understandable design choices | No probabilistic inverse sensor model, full free-ray evidence, dynamic clearing or uncertainty enclosure is supplied. |
| Grid to goals | The frontier definition is directly recognizable in Yamauchi's work | Distance/region preferences are not calibrated information gain, completeness or team-optimal assignment. |
| Grid to route | A* with octile heuristic on a defined weighted graph | Smoothed continuous route optimality, low-level tracking and legged dynamic executability are separate properties. |
| Route to following | Lookahead is an established idea | Proportional heading control is not the exact pure-pursuit curvature algorithm; neither supplies a validated tracking tube here. |
| Proposal to stopped motion | Checking a stopping tail resembles the admissibility motivation of DWA | Argus is not implementing DWA, verified MPC or reachability; empirical braking/drift parameters do not bound arbitrary errors. |
| Joint envelope to gait | Kinematic bounding volumes can enclose geometry | Collision containment does not prove balance, contact force limits, measured stopping distance or pose correctness. |
| Robot maps to team output | Union/deduplication is well-defined given a shared frame | A common initial seed does not prevent later map misalignment; union does not register or correct maps. |
| PGO solver to corrected map | Open3D/iSAM2 are established optimizers | A correct solver cannot turn spawn/identity fallback factors into measured loop closures or repair wrongly framed scan inputs. |
| Detections to objects | Unprojection, DBSCAN, PCA and assignment are established primitives | Largest-cluster and fixed-size-box heuristics do not establish full-object geometry; detection scores are not fused calibrated probabilities. |
| Fused boxes to semantic persistence | A TTL cache is understandable engineering | Fresh fusion IDs per call do not establish persistent physical-object identities; the claim graph is a separate prototype. |
| Evaluation to a result | A fixed denominator and passive observations avoid some circular scoring | Visibility tolerances, scene eligibility and contact policies remain project definitions; artifact completion is not behavior success. |

## What the enclosure experiments can establish

Under their declared mathematical inputs, the experiments can exclude impossible
parameter boxes, retain an outer set, contract necessary equations, bound joint
disk support and calculate restricted ideal ray/geometry discrepancies. The
latest ideal box-transform helper bounds corresponding ideal points by evaluating
cube corners; that is another subcomponent, not the full rendering chain.

The [existing-renderer feasibility review](../notes/exploration-renderer-feasibility.md)
records the exact missing source/correspondence terms and configured geometry/domain
gaps. The useful deterministic bound is not established, rather than disproved;
a replacement depth sensor is not required by that finding. The existing renderer
and unavailable operational evidence are retained.

The user subsequently approved pursuing [empirical simulator evidence](../notes/exploration-empirical-evidence-contract.md).
Its first source campaign measures finite-fixture surface consistency and preserves
a default-profile failure alongside a predeclared dense-profile reserved-case pass.
Those results are not a population confidence claim, selected-face proof or a
certificate. The current consumer rejects the new empirical record; complete
source/pose/mount/capture/map evidence and a distinct empirical admission policy
remain prerequisites of experimental motion. The prior deterministic scope and
failures stay visible rather than being declared satisfied under the new basis.

The [source-to-map handoff](../notes/exploration-source-to-map-contract.md) now
separates proximity to a sensing surface, first visibility, empty sensing volume
and collision-free support. Its unregistered v1 preflight accepts only unavailable
actual-source records or explicitly synthetic premises; every result denies
operational updates. A point near some surface does not authorise clearing its
prefix, and a line does not establish a free voxel. #19 still owns the selected
occupied/free/unknown update model; #13 retains placement/history/body/future
motion. The legacy voxel accumulator exposes truthful capabilities (surface
samples, without ray clearing, probabilities or clearance), contributing to #21
without completing its broader naming/compatibility work.

The [simulated-Go2 transfer](../notes/exploration-go2-camera-transfer.md) now
exercises normal bridge capture and unprojection in16 static camera views.
All source-distance/participation screens are met; the original default-Trimesh
agreement check fails14 views. A separately frozen post-hoc archive diagnosis
agrees using a corrected tolerance and exact rational probes. This preserves
the original protocol failures rather than claiming an untouched blind pass.
Compiled visual geometry and truth transforms are offline reference inputs,
sharing model/compiler assumptions. The archived applicability record grants
no runtime capture, independent pose, selected-face, empty-space, physical
collision or navigation authority; source-to-map/provider integration remains open.

The [owned RGB reference prototype](../notes/exploration-owned-rgb-reference.md)
joins genuine owned capture transactions with existing RGB landmark estimation.
Six fixed Go2-camera cases meet empirical pose screens, and camera/reset/replay/
dropout controls retain scoped refusals. This is independent of ICP seed inputs,
not independent physical metrology: a6 m common survey bias still gives a
plausible wrong candidate. Binding excludes malicious GPU/native/private writers
and does not attest a global world or small errors. The1920x1440 panel/owned-source
domain does not automatically inherit E24's320x240 depth evidence; positive
provider publication, production writer integration and #13/#19 composition remain open.

The [scene-consistent RGB-D prototype](../notes/exploration-scene-rgbd-contract.md)
checks static marker geometry, actual texture codes and camera configuration,
derives its nominal survey and computes pose/full cloud in one owned1920x1440
decision. This rejects the demonstrated proposed-survey shift and directly
measures both outputs in a shared domain: four frozen cases meet the empirical
screens. It does not authenticate an external world, prove globally exhaustive
association or inherit320x240 evidence. A distinct #12 empirical provider/policy
and #13/#19 physical map/motion semantics remain required; operational bounds
and first-visible/empty/collision claims stay unavailable.

The pose-box work belongs to the interval set-inversion family described by
[Jaulin and Walter](sources.md#sivia). The mean-value, polynomial, support-function
and direction-cover constructions combine standard mathematics with Argus-specific
derivations. A matching reviewed paper for their **complete combination and exact
implementation** was not identified. That is recorded as a review gap rather
than hidden behind a generic interval-analysis citation.

For a conditional result to become operational evidence, all relevant premises
must connect to the actual capture and use:

```mermaid
flowchart LR
    INPUT[Acquired image, depth and independently surveyed reference] --> ERR[Justified joint error and association model]
    ERR --> DOM[Complete pose/domain hypotheses]
    DOM --> MATH[Sound arithmetic and conditional solver]
    MATH --> ABS[Actual-source absolute pose/sensor evidence]
    ABS --> HISTORY[Historical map and body/mount/future-motion composition]
    HISTORY --> DECISION[Fresh bound for the actual navigation decision]
```

The solver cannot establish the upstream error model or completeness by itself.
A hash/receipt can check identity without proving truth. An owned capture
transaction can strengthen association within its declared writer domain without
bounding GPU error. A PnP optimum is an estimate for nominal inputs, not a true
pose enclosure. A retained outer set need not prove a feasible pose exists.

The visibility work adds another distinction: a reported point near **some**
surface, the **first surface** on a particular ray, and an **open free prefix**
are different contracts. An ideal sampling counterexample or nearest archived
surface probe must be interpreted against the contract it actually tests.
`joint_visibility_enclosure` assumes a complete cover of all potentially nearer
occupancy; detector boxes do not establish that cover. A declared positive-depth
prefix is axial optical-frame geometry, not robot-clearance permission.

## Prioritized evidence and provenance work

These are findings and suggested starting points, not new issues or frozen
replacement completion criteria. Existing issue/design notes own the operational
work. No behavior is changed merely to make this audit appear successful.

| Priority | Work | Evidence needed to improve the claim |
| --- | --- | --- |
| 1 | Establish actual-source pose/sensor/association evidence and finish historical-map/body/future-motion composition, or explicitly choose a different risk contract through the existing design process | Independent versioned error/domain/clock/association artifacts, checked failure handling, complete composition, and useful-motion validation under predeclared criteria. Existing #12/#13/#14 work is described in linked field notes. |
| 2 | Independently review novel conditional geometry/pose proofs and numerical implementation | Formula-level derivations, all-domain/association coverage, arithmetic premises, independent oracles/counterexamples, failure/budget behavior and reviewer attribution. Source papers alone are insufficient. |
| 3 | Align public algorithm names with actual fidelity | Explicit naming/compatibility decisions for OctoMap, ICP union, ByteTrack, pure pursuit, Raibert and SVO labels; truthful docs/UI without implying unavailable features. |
| 4 | Complete model/artifact identity | Expected weight/export digests, exact nested model/code/tokenizer versions, preprocessing/configuration and native-harness build/run records. `EXPECTED_SHA256` currently starts empty; YOLO uses a filename. |
| 5 | Check soft-cost and association heuristics against independent references | Exact-distance/Voronoi/tie/border fixtures; tracker pre/post-gating comparisons and identity tests; fusion order/identity churn and object-occlusion evaluation. These are potential weaknesses inferred from code, not newly measured failure prevalence. |
| 6 | Validate optional backend claims before comparisons | Real native ORB/OpenVINS/DSO/PGO runs, pose/scale/calibration conventions, disclosed truth assistance and declared fallback factors; mocked wrappers are insufficient. |
| 7 | Run the coordination comparison only after the operational stack supports it | Frozen scene/seed/denominator/horizon/input policies, baseline/independent/Voronoi/joint methods, failures included, uncertainty/statistical reporting and required videos. No speedup claim is established here. |

The [E27 experimental provider policy](../notes/exploration-empirical-provider-policy.md)
adds a distinct empirical pose/sensing-surface allowance packet and map preflight
for four exact unstepped E26 configurations. This is a prototype capability, not
certified bounds, selected-return/first-visible evidence, solid occupied volume,
empty space or collision clearance. The current production gate still refuses
it; moving-domain applicability, map history and useful motion remain open.

The [E28 stepped owned-SLAM intake](../notes/exploration-stepped-owned-slam.md)
binds observations to a source-owned writer transcript and runs actual ICP plus
the RGB-D reference in the same decision without a simulator-truth seed input.
Its frozen short physics sequences qualify only their measured source/reference
cases; E27 admission and production navigation stay unchanged. This is prototype
integration of existing numerical components, with explicit nominal seed and
partial-failure/lifecycle handling, not complete #12/#13 production acceptance.

The [E29 stepped empirical policy](../notes/exploration-stepped-empirical-policy.md)
now publishes positive current experimental allowances from that actual owned
tracker/reference path for the exact two source configurations and four ordered
writer stages each. The consumer carries the actual policy/report/stage identity.
E27 static/default behavior stays compatible. These are current sensing-surface
allowances, with all certified/history bounds null; historical-map, free/collision
space, body/future-motion and default exploration integration remain open.

The [E30 retained surface history](../notes/exploration-empirical-map-history.md)
owns original sample/support batches and commits their ledger only after actual
data retention and current-source postchecks. It preserves common bias without
averaging and latches unknown imports/partial writes/lineage loss. This is
capture-time observation support, with scene persistence/current occupancy and
all physical collision/body/future-motion bounds unavailable. The append-only
prototype's raw storage grows linearly; default map/floor/planner wiring and
support-preserving resampling remain unresolved.

The [E31 lossless storage contract](../notes/exploration-lossless-surface-storage.md)
adds an explicit optional byte-plane/zlib block encoding, with raw fallback,
bounded immutable reads and integrity checks before ledger commit. Exact original
sample bits, support radii and capture records remain the logical representation.
This reduces no geometric uncertainty and supplies no free/collision/current-world
claim. Both repeated qualified maps preserve all bits while reducing measured
sample payload by 46.9--47.1%; this is not a universal savings guarantee. Total history still
grows, full materialization remains possible, and geometric compaction, production
wiring and complete #13/#19 semantics remain open.

The [E32 retained surface grid](../notes/exploration-surface-evidence-grid.md)
connects verified original observations to an explicit surface-support/unknown
cover and constrained offline frontier/planner consumers. Per-capture masks and
ledger stamps survive revisits; closed boxes outer-cover sample neighbourhoods.
Compatibility occupied cells mean policy blockers only. There is no supported
free-cell producer; unknown traversal is disabled locally and outputs remain
unavailable without a route. This is a project-authored categorical prototype,
not persistent collision occupancy, inverse-sensor mapping or completed #19/#13
production integration. Source error bounds are unchanged.

The [E33 existing-camera free-space audit](../notes/exploration-free-space-source-audit.md)
separates configured render/contact facts from first-return, continuous-region,
collision-coverage and pose/temporal premises. Its static report is always
unavailable as free-space evidence; diagnostic model rays remain outside runtime
tracking/mapping. Fixed actual-camera probes test specific blind-region mechanisms
and unchanged rejection of altered, unqualified configurations. No sensor
replacement, expanded qualification, ray clearing or positive free-space source
is introduced. State/storage precision and finite point consistency do not fill
the missing region/collision contract.

The [E34 collision/visual correspondence audit](../notes/exploration-collision-visual-correspondence.md)
associates excluded Go2 collision candidates only with rendered meshes on the
same rigid body. Fixed nominal support-plane witnesses can expose protrusions;
absence of a witness does not establish solid containment. Common-body rigidity
is separate from visibility, dynamics and source calibration. Own-margin
expansion is diagnostic, not a complete contact envelope or clearance allowance.
No whole-region/free/collision or runtime representation bound is supplied.

The [E35 complete nominal collision-volume cover](../notes/exploration-collision-volume-cover.md)
adds a conditional upper geometric component for entire primitive volumes,
including interiors. Complete cells and triangle-referenced vertex witnesses
use exact rational affine distances and outward radii; KD distances are not
bound inputs. Common proper body motion avoids relying on unavailable joint
measurements or assuming motor targets were reached. This is a nominal model
component, not observed surface coverage, source calibration, contact-pair
activation or a free/motion permit; runtime representation/world bounds remain
unavailable and no operational error budget changes.

The [E36 Go2 region feasibility test](../notes/exploration-free-region-feasibility.md)
defines a camera-local box and a conditional detection-witness premise for a
bounded scene class. All baseline depths in its nominal projected footprint
passed the numeric screen. The fixed small sphere was invisible and the larger
sphere changed the four predicted pixels. Neither altered input was admitted.
The current source lacks a justified whole-region detection premise and a
source-bound empty-segment contract. All free-space and motion claims remain
unavailable.

The [E37 admitted-region archive audit](../notes/exploration-admitted-region-source-audit.md)
compares a fixed Go2 depth footprint with nominal CPU first hits and complete
nominal geom screening at the archived initial state. Both paths put the
observed surface beyond the candidate region, and the nominal model screening
separates every geom from it. This offline geometry result cannot supply a
source-bound ray-prefix or scene-class premise. The runtime region stays unknown.

The [restricted depth-screen panel](../notes/exploration-restricted-depth-screen.md)
separates the two clear cases from five visible spheres using the same fixed
depth footprint. An occluded empty/occupied pair has identical footprint
depths, and the two out-of-class occupied controls have the same full depth
images as the clear baseline. The threshold is a diagnostic statistic for
this finite panel. Free-space use still needs source and scene applicability
evidence, and each runtime free request remains refused.

The [second depth-view experiment](../notes/exploration-second-depth-view.md)
adds an offline fixed view to the same query. It distinguishes the original
single-occluder pair, while the two-view occlusion and render-excluded
controls remain ambiguous. The new registry is unqualified and every
free-space request remains refused. A positive multi-view claim still
requires view placement, first-return and detectable-witness coverage over
the declared scene domain.

The [classic depth geometry participation audit](../notes/exploration-depth-geometry-participation.md)
checks submitted geom IDs and separate object-ID readback. It distinguishes
group and alpha omission before submission from submitted geometry without
reported pixels in a view. The measured offscreen sample allocation is
distinct from multisample rasterization in the segmentation draw branch.
Neither diagnostic supplies a ray-prefix witness or proxy-coverage claim.

The [camera-matched collision cover audit](../notes/exploration-camera-matched-collision-cover.md)
reuses E35's same-body triangle-referenced witnesses and the actual
configured A/B camera acquisitions. All 46 candidate primitives per
recipe have no matched vertex in the tested initial poses because every
associated mesh vertex lies behind the views. The full nominal cover is
separate from this source-level observation; the restricted aggregate
remains unavailable.

The [retained categorical map contract](../notes/exploration-categorical-map-contract.md)
gives callers versioned per-cell support and unknown queries. The offline preview
checks each submitted mask against the owner before using it as a planning
blocker. All eleven camera reacquisitions preserved the source admission and
produced zero free cells. The selected model supplies no current solid
occupancy, negative update, free-space or production motion evidence.

The [opt-in simulator scene-prior pilot](../notes/exploration-simulator-scene-prior-pilot.md)
uses authored static boxes and synchronized simulator body state as declared
navigation inputs for one frozen waypoint run. The motion guard remained active
and RGB-D coverage was measured separately. This result characterizes that
simulator-only contract. Camera-derived free space and the standard exploration
gate retain their original requirements.

The [prior withdrawal and held-out route checks](../notes/exploration-scene-prior-withdrawal-and-transfer.md)
test latched idle and measured coasting when the map binding is withdrawn. They
compare with a matched archived control, then exercise an authored obstacle turn
from a second start. A failed first attempt exposed a lookahead shortcut. The
corrected evaluation follows ordered leg endpoints with the same motion guard.
The results depend on simulator pose and static geometry in the declared room.

The [cooperative body reservation trial](../notes/exploration-cooperative-body-reservations.md)
extends the opt-in prior to two active robots, with disjoint work-area
grids and a shared synchronized simulator body binding. Both robots
reached their fixed goals while remaining in their reservations and
recording zero external contact episodes. The camera-based source
requirements for production motion remain separate. The paired deliberate
shared-binding withdrawal reproduced the common prefix exactly, latched
both roles idle at 3.00 s, and measured their settled coast through 5.00 s.
Each body coasted 0.088228 m at most and remained within its inflated
reservation. The controlled injection does not characterize arbitrary
fault detection latency or establish camera/physical source validity.

The [dual walking camera pose experiment](../notes/exploration-dual-camera-walking-pose.md)
replaces the simulator pose input for a distinct empirical estimator
test with two surveyed RGB landmark references and a nominal inverse
camera mount. Three initial protocols exposed failed standing setup,
insufficient travel and landmark dropout. A separately declared redundant
marker configuration produced all 20 camera/body candidates, ten paired
pose checks and 891 local marker-depth consistency checks within the
frozen limits. Single marker loss is supported for the explicitly permitted
sets in the tested geometry; two missing markers still refuse. The
instrumented simulation and paused paired acquisition supply no physical
metrology, continuous pose validity or source-backed environment free space.

The development notes already contain many actual tests, counterexamples and
failed live attempts. Their existence is stronger than a citation list, but each
supports only its stated claim, revision and operating domain. The maintenance
check protects traceability; scientific judgment and meaningful validation remain
necessary.
