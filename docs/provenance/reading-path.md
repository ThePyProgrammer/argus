# A reading path for understanding Argus

Read each method alongside its code and its **differences** paragraph in the
[catalogue](catalogue.md). Reading a paper alone can give a misleading picture of
Argus because several implementations use just one idea from it.

## First pass: understand the whole loop

| Order | Read | Question you should be able to answer |
| --- | --- | --- |
| 1 | [This provenance overview](README.md), then [exploration data flow](../exploration-data-flow.md) with the current [gate caveat](composition-and-gaps.md#the-current-operational-break) | Which inputs reach a decision, and which older walkthrough steps are now conditional on missing evidence? |
| 2 | [LaValle, Planning Algorithms](https://lavalle.pl/planning/), chapters 3-4; [projection documentation](sources.md#projection) | How does a camera point move into a map, and how do camera pose and robot-body pose differ? |
| 3 | [ICP point-to-plane tutorial](sources.md#icp), [Chen and Medioni](sources.md#chen-medioni), [ICP variants](sources.md#icp-variants), then [Zhang, Kaess and Singh on degeneracy](sources.md#degeneracy) | Which motion directions can visible surfaces constrain, and why does a small fitting error not guarantee a correct pose? |
| 4 | [Yamauchi frontier exploration](sources.md#frontier); inspect `FrontierDetector.detect` and `GoalSelector.navigation_candidates` | Why seek free cells next to unknown space, and why can a cluster centroid be a bad destination? |
| 5 | [Hart, Nilsson and Raphael A*](sources.md#astar); LaValle chapter 2; [planner record](catalogue.md#astar-planner) | What is the searched graph, what is its cost, and what does shortest mean before smoothing? |
| 6 | [Coulter lookahead report](sources.md#pursuit), [waypoint implementation differences](catalogue.md#waypoint-control), then [motion guard](catalogue.md#motion-guard) | How do a route, a velocity proposal, and a checked stopping motion differ? |
| 7 | [Coverage evaluator](catalogue.md#coverage-reference), [measurement guide](../exploration-measurements.md) | What exactly is the denominator in the coverage percentage, and where is truth allowed? |

Then trace a frame through `SLAMPipeline.process_frame`,
`ExplorationLoop._update_slam`, `GoalSelector.navigation_candidates`,
`PathPlanner.plan`, `WaypointRunner.get_velocity`,
`MotionClearanceGuard.filter`, and `TrotGaitController.compute`. The
[symbol index](code-index.md) links to each implementation. At the current
reviewed baseline, the absolute metric-evidence gate interrupts that intended
route to useful autonomous motion; do not mentally skip it.

## Mapping and multi-robot coordination

1. [Elfes occupancy grids](sources.md#occupancy) and [OctoMap](sources.md#octomap)
   explain probabilistic mapping and the occupied/free/unknown distinction.
   Compare with [Argus categorical XY evidence](catalogue.md#planning-grid) and
   [occupied-only voxel accumulator](catalogue.md#voxels). They do not implement
   those probabilistic mapping algorithms.
2. [Cortes et al. coverage control](sources.md#coverage-control) explains why
   Voronoi regions are useful. Compare its objective/controller with Argus's
   two-robot bisector and soft frontier-ranking preference.
3. [Open3D pose-graph tutorial](sources.md#open3d-pgo),
   [Choi et al.](sources.md#choi) and [iSAM2](sources.md#isam2) explain optional
   graph merging. First inspect which edges are measured registrations and which
   are spawn/identity fallbacks. These mergers are absent from the benchmark
   baseline and do not repair its per-robot navigation maps.
4. For optional estimators, read [ORB-SLAM3](sources.md#orbslam3),
   [OpenVINS](sources.md#openvins) or [DSO](sources.md#dso) only after checking
   the actual wrapper mode, required sensors, native build and truth offset.
   `svopro` invokes DSO; it is not evidence that SVO Pro is present.

## Pose enclosures, visibility and the independent-evidence work

This track needs more mathematical preparation. Its goal is to understand what
a conditional bound means and where its assumptions come from, not to infer
that navigation is currently certified.

| Order | Read | Match to Argus |
| --- | --- | --- |
| 1 | [Moore, Kearfott and Cloud](sources.md#intervals): elementary intervals, inclusion and dependency; [Goldberg](sources.md#floating): rounding/underflow | `enclosure_intervals.py`; rounding a computed interval outward is different from knowing the sensor's true input interval. |
| 2 | [Jaulin and Walter, SIVIA](sources.md#sivia): feasible sets and box exclusion | `pose_enclosure.py`; global scope covers only the supplied domain/association union, and unexcluded boxes need not contain a solution. |
| 3 | Interval equation-solving/mean-value sections of the interval text | `pose_contraction.py`; a numerical inverse chooses weights, while interval residual/remainder calculations justify exclusion. No existence theorem is claimed. |
| 4 | [Boyd and Vandenberghe](sources.md#convex): convex sets, support functions and norm duality | `radial_pose.py`, `radial_pose_refinement.py`, `pose_polynomial.py`; the complete cubic/direction-cover construction is an Argus derivation. |
| 5 | [ArUco](sources.md#aruco), [SQPnP](sources.md#sqpnp), [total least squares](sources.md#tls) | `landmark_reference.py` / `landmark_edges.py`; nominal pose fit and refined corners remain estimates without independent error envelopes. |
| 6 | [MuJoCo renderer](sources.md#mujoco), [OpenGL specification](sources.md#gl): rasterization, multisampling, depth/resolve/readback | `simulator_sensor_bounds.py`, `pixel_sampling_evidence.py`, `gl_readback_audit.py`; host arithmetic and ideal ray/box budgets cover only parts of the chain. |
| 7 | [Independent-evidence design](../notes/exploration-independent-evidence-design.md) and [its field notes](../notes/exploration-independent-evidence-field-notes.md) | `visibility_enclosure.py`: occupancy completeness and the selected-return/first-visibility relationship are additional premises, not supplied by interval arithmetic. |

Useful exercises: write the assumptions of one enclosure in your own words;
find the line where a missing premise produces `unavailable`; explain why repeated
measurements do not remove common bias; distinguish a surface point near a
reported point from the first surface on the center ray. These distinctions
matter more than memorizing solver names.

## Perception, objects and persistent representations

Read [DBSCAN](sources.md#dbscan), the [Open3D PCA box API](sources.md#open3d-cloud)
and the [two lifting records](catalogue.md#median-lifting). Ask which observed
points represent the object and what happens to hidden geometry. Then read
[SciPy assignment](sources.md#assignment) and the [published ByteTrack](sources.md#bytetrack)
to understand the difference between the tracker in Argus and its namesake.

For detector-specific internals use [YOLO11 software docs](sources.md#yolo11),
[RT-DETRv2's report](sources.md#rtdetrv2), or
[Meta Boxer](sources.md#boxer), with [OWLv2](sources.md#owlv2) and
[DINOv3](sources.md#dinov3) for Boxer's nested models. Verify the actual model
pin and preprocessing. The similarly named 2022 BoxeR publication describes a
different project.

Finally inspect [semantic fusion](catalogue.md#semantic-fusion) and
[BeliefGraph](catalogue.md#belief-graph). Neither supplies Bayesian world-model
inference. The claim graph's evidence links are runtime observation provenance;
this research catalogue's links describe method provenance. They solve different
problems and are not currently integrated into one inference system.

## Walking and evaluation

[Raibert's monograph](sources.md#raibert) is background for legged balance, not
the exact Argus trot. Read the [actual gait record](catalogue.md#analytical-gait)
and [locomotion benchmark](../locomotion-benchmark.md) before reading learned
control/MPC/WBC papers: those families are unavailable placeholders here.
The X2 NPZ affine adapter does not provide a trained walking-policy provenance.

For trajectory comparison read [Sturm et al.](sources.md#tum-metrics) and
[evo options](sources.md#evo); specify alignment, scale, timestamps and RPE delta.
For meshes read [screened Poisson](sources.md#poisson); a fitted display surface
does not establish observed navigable free space.
