# Independent calibration and localization evidence — Issue #14

Investigation continuation: [producer inventory, proposed evidence bundle and
frozen analytical criteria](exploration-independent-evidence-design.md).

Mapping handoff: [E23 source-to-map contract](exploration-source-to-map-contract.md)
separates sensing proximity, first visibility, empty 3D regions and physical
collision clearance for #12/#13/#19, with distinct synthetic conformance and
actual-source refusal. The #21 capability contribution preserves existing APIs.
At E23, camera transfer and positive source/provider integration remained open.

Simulated Go2 transfer: [E24 normal-bridge camera results](exploration-go2-camera-transfer.md)
now score16 views in two benchmark scenes, with all source-distance screens met
(worst0.745 mm). The original independent-checker criterion fails14 views;
post-hoc exact-probed archive reanalysis diagnoses its small-triangle tolerance.
These are finite surface-consistency results, not first-visibility/free-space or
collision evidence. Production pose/provider/capture-lifecycle integration is still open.

Owned RGB reference: [E25 capture-bound simulated-Go2 candidate](exploration-owned-rgb-reference.md)
now combines actual owned capture consumption with RGB landmark pose estimation.
Six new1920x1440 cases meet2 mm/.5 mrad; replay/reset/camera/dropout controls
retain explicit refusals. Binding is verified only within the cooperative owned
prototype, with common survey bias still undetected. Production writer/provider
integration and compatible RGB/depth/calibration/map domains remain open.

Shared domain: [E26 scene-consistent owned RGB-D](exploration-scene-rgbd-contract.md)
now derives the nominal survey from checked scene geometry/texture and computes
pose plus full depth cloud within one1920x1440 owned decision. Four newly frozen
cases meet pose/surface screens across9.42 million points; the proposed6 m
survey shift is refused. This is restricted nominal consistency and empirical
joint-domain evidence. [E27 experimental provider policy](exploration-empirical-provider-policy.md)
now defines the opt-in current-pose and sensing-surface support handoff for the
four exact static configurations. Production integration, moving-domain evidence,
historical maps, physical free space and motion acceptance remain open.

Stepped actual tracker: [E28 owned Go2/SLAM qualification](exploration-stepped-owned-slam.md)
binds captures to source writer history and runs the actual ICP pipeline plus
independent RGB-D reference in one owned decision. It uses an explicitly
uncertified nominal seed with no simulator-truth input; the E27 static policy
and production navigation gate remain unchanged.

Current publication: [E29 stepped empirical policy](exploration-stepped-empirical-policy.md)
now publishes actual tracked/reference discrepancy allowances for the exact two
E28 configurations and four ordered writer stages, with a positive experimental
sensing-surface preflight. Map history, physical free/collision space, default
production registration and navigation acceptance remain open.

Retained history: [E30 empirical surface store and ledger](exploration-empirical-map-history.md)
now commits original sample/support batches only after an actual append and
source postchecks, retaining old error without averaging and latching uncertain
history. Its scope is past observations; current geometry persistence, physical
free/collision space, default map integration and motion handling remain open.

Storage continuation: [E31 lossless retained samples](exploration-lossless-surface-storage.md)
preserves all original sample bits, support radii and stamps in optional bounded
blocks. Both repeated qualified four-capture maps exceed the frozen 25% payload
reduction target. This closes a measured storage gap without geometric merging;
total growth, peak memory and #19/#13 production/operational semantics remain open.

Consumer handoff: [E32 retained surface evidence grid](exploration-surface-evidence-grid.md)
now projects original per-capture support into an explicit bounded surface/unknown
cover and runs real frontier/planner consumers under strict unknown exclusion.
The actual four-stage Go2 handoff preserves stamps and refuses unsupported free
claims; no supported free producer, current collision map or useful route is claimed.

Free-space source review: [E33 actual-camera blind-region audit](exploration-free-space-source-audit.md)
now tests near clipping, a small between-sample feature, excluded collision
geometry and a visible control through the unchanged Go2 capture path. The three
blind probes preserve exact RGB/depth; altered configuration identities are
correctly rejected by E29. This distinguishes pixel/point consistency from the
missing whole-region/collision/pose/temporal contract; no free cells are admitted.

Representation handoff: [E34 collision-to-rendered-part audit](exploration-collision-visual-correspondence.md)
now associates all 46 excluded collision candidates with 26 same-body mesh sets
in both qualified model recipes. Fixed nominal planes expose same-part
protrusions; separate joint-state outer-box checks retain the limits of borrowing
neighbouring visual parts. No uniform padding, visibility or free-space bound follows.

Complete nominal component: [E35 collision-volume surface cover](exploration-collision-volume-cover.md)
now covers all 46 collision primitives in each existing recipe, including interiors,
with an independently checked conditional upper component of 0.09207098779734307 m.
Same-body rigidity avoids assuming joint feedback. This is proximity to full nominal
mesh surfaces; observation/visibility, physical free space and motion remain unavailable.

Initial RGB experiment: [rendered landmark reference results](exploration-independent-evidence-design.md#d14-2-results-rendered-rgb-reference-prototype-november-29-2026). The prototype passes its smoke tests but misses the unchanged useful-reference targets in all six cases; #14 remains open and blocks #12.

Continuation: [joint-error requirements and higher-resolution results](exploration-independent-evidence-design.md#d14-3-results-conditional-requirements-and-resolution-evaluation-november-29-2026). At 1920x1440 all eight empirical pose cases pass, but proposed pixel/ray requirements and timing still fail; no operational certificate is delivered.

Edge refinement: [geometric comparison](exploration-independent-evidence-design.md#d14-4-results-geometric-edge-refinement-comparison-november-29-2026). Across ten identical images, opt-in refinement reduces corner-limit failures from 132/160 to 6/160 and conditional ray failures from 17/160 to zero, but remains over the pixel and timing requirements. Production evidence remains unavailable.

Renderer response: [half decoding and phase/roll sweep](exploration-independent-evidence-design.md#d14-5-results-half-decoding-and-renderer-response-characterization-november-29-2026). Half decoding improves paired timing but still misses the deadline and adds one corner-limit failure. Larger textures have no observed failures in this restricted sweep.

Oblique evaluation: [texture, worker policy and equivalent TLS](exploration-independent-evidence-design.md#d14-6-and-d14-7-results-oblique-response-rejected-worker-policy-and-equivalent-tls-november-29-2026). Larger textures pass all finite pixel/ray/pose screens across sixteen poses. The one-worker hypothesis is rejected; opt-in analytic TLS preserves accuracy but still misses the measured deadline in 19/48 calls.

Reference-input audit: [consistency and capture lifecycle results](exploration-independent-evidence-design.md#d14-8-results-reference-input-consistency-and-capture-lifecycle-audit-november-29-2026). Versioned artifact/supporting-byte, identity, validity, time and replay checks are implemented; complete synthetic metadata still yields unavailable bounds.

Conditional enclosure: [global outer-set results](exploration-independent-evidence-design.md#d14-9-results-conditional-global-pose-enclosure-november-29-2026). All three tight-input synthetic cases complete below 2 mm /0.5 mrad; both room hypotheses survive, and wider-input/weak/broad cases exhaust their budgets.

Coordinate-box feasibility: [exact ambiguity](exploration-independent-evidence-design.md#d14-10-results-original-input-feasibility-and-a-verified-ambiguity-november-29-2026). A verified1.178 mrad pair rules out a common0.5 mrad bound for +/-0.10 px coordinate boxes; this does not rule out a stricter radial model. All50 timed calls miss10 ms.

Joint radial accuracy: [conditional targets met](exploration-independent-evidence-design.md#d14-11-results-joint-radial-bounds-meet-conditional-accuracy-targets-november-29-2026). The original 0.10 px radial premise supports a complete cubic interval proof below 2 mm /0.5 mrad in the frozen local domains; the initial successful Python path still misses timing.

Compiled proof: [optional performance results](exploration-independent-evidence-design.md#d14-12-results-optional-compiled-proof-fits-the-measured-warm-budget-november-29-2026). All eleven cases retain conditional accuracy; all 110 final verified warm proof calls take 3.724–6.618 ms (median 3.873 ms, paired Python median 217.767 ms). The 259-test surrounding regression and final 13-test native revalidation pass. Cold initialization takes 49.897 s; these proof-only timings exclude acquisition and extraction.

Latest: [diagnostic RGB-to-proof integration](exploration-independent-evidence-design.md#d14-13-results-the-complete-simulated-source-misses-age-and-attitude-targets-november-29-2026). The adapter transfers actual extracted corners and checks age after proof/audit. All nine final simulated calls miss the unchanged 10 ms age screen: 47.413–54.682 ms including caller setup; actual declared exposure ages are 46.642–53.848 ms. Conditional attitude radii are 0.513–0.552 mrad, above 0.5 mrad, despite finite measured corner errors below 0.10 px. Both implementations agree and all scoring poses are enclosed. The 205-test regression passes, including 25 new diagnostic tests. Keep this source diagnostic-only; acquire independently justified error/domain/capture evidence and decide its actual latency contract under #14/#9 before further numerical tuning. #14 still blocks #12; all operational bounds remain unavailable.

Source acquisition: [D14-14 simulator-only intake specification](#d14-14-simulator-only-source-specification-and-intake-gate) maps all six audit roles to reviewed simulation-source deliverables and prepares the simulation-age versus wall-latency decision. User-confirmed simulation-only scope does not require hardware acquisition or approve a timing-policy change. The source derivations, capture invariant, complete domain and operational provider remain unavailable.

Current approved clock contract: [D14-15](#d14-15-approved-simulation-age-and-separate-wall-cost) applies the 10 ms limit to simulation-world observation age, including declared clock uncertainty, and reports wall-clock cost separately. The user explicitly approved this recommendation after the D14-14 proposal. The v2 diagnostic requires a matching simulation-clock reader and retains null operational bounds. Historical wall-time failures above remain historical; source/capture/domain and attitude requirements are unchanged.

Sensor-source derivation: [D14-16 conditional depth/frustum budgets](exploration-independent-evidence-design.md#d14-16-results-conditional-cpu-depth-and-ideal-frustum-bounds-november-29-2026) pins the installed renderer and derives conversion bounds without fitting observed errors. All 279 selected tests pass (one unchanged RGB campaign deselected). Missing GPU/modelview/raster/resolve/readback evidence still prevents a total sensor bound. At actual benchmark clips, a hypothetical raw error of 2^-24 fits the restricted 3.5 m budget but misses the 1 mm screen at 10 m; the whole viewport also exceeds D14-1's nominal ray-norm<=1.4 restriction. No production filters or source bounds change.

Owned capture binding: [D14-17](exploration-independent-evidence-design.md#d14-17-results-owned-capture-and-single-use-decision-transactions-november-29-2026) adds an opt-in source that owns model/data/renderers, freezes RGB/depth bytes, binds camera/robot/lifecycle/configuration/epoch and consumes each capture once under the same lock. All 334 selected tests pass (55 new binding tests; one unchanged RGB campaign deselected). Binding is verified within that owned cooperative-writer session only. The production bridge remains unchanged; GPU stale readback, calibration/domain/attitude limits and genuine provider adoption remain open. No metric permission is issued.

Active GL source: [D14-18](exploration-independent-evidence-design.md#d14-18-results-active-depth-rasterization-and-a-visibility-edge-gap) verifies actual 32-bit floating depth storage and disables the mistaken inference from four-sample storage to effective depth sampling: depth rasterization has multisampling off. The frozen narrow strip passes 1 mm. A separately frozen geometry-edge pair has identical float32 draw geometry/depth images but nominal center-ray first surfaces at 4/2 m; one scalar depth error is 1.99988 m. This refutes that uniform center-first-surface screen over these scenes, not every joint ray/surface model. All 352 selected tests pass (one unchanged RGB campaign deselected); the same 18 final probe tests recheck successfully at b174373. Next: specify and justify joint projection/geometry/visibility support with explicit unavailable pixels, or propose a separate source/risk decision. No source/domain/risk change is adopted and #14 still blocks #12.

Joint visibility: [D14-19](exploration-independent-evidence-design.md#d14-19-results-conditional-visibility-unions-and-the-pointfree-space-distinction) adds exact conditional ray/occupancy outer sets. The archived edge retains both 2/4 m branches; missing complete cover erases first-depth/free-prefix claims. All 361 selected tests pass (one unchanged RGB campaign deselected), including 33 new cases and 1,690 independent per-world exact ray checks; the same 33 final cases recheck successfully. A reused-fixture contrast also places both reconstructed points within 0.119211 mm of a candidate wall point. Complete nearer-occupancy coverage is needed for this optional free-prefix proof, not every returned-point bound; current planning uses observed floor/trajectory rather than that prefix. Next target is a justified selected-surface/ray/geometry/readback error argument under the existing point-placement contract. No actual source premise or complete cover is verified and #14 still blocks #12.

Ideal box source component: [D14-20](exploration-independent-evidence-design.md#d14-20-results-exact-ideal-box-transforms-and-the-remaining-gpu-contract) adds an exact whole-box corresponding-point bound for supplied reference/float32 affine coefficients, with unchanged unavailable operational fields. Archived ideal geometry discrepancies are about 0.073 micrometres, yet the nominal first-surface ambiguity persists. All 401 selected tests pass (22 new box cases; one unchanged RGB campaign deselected). OpenGL's general arithmetic requirements do not establish a correctly rounded full-GPU computation model. Actual primitive/fragment/frame/raster/readback correspondence remains unbounded; next obtain that source contract or separately specify an inspectable simulated-sensor alternative. No sensor/risk/domain change adopted; #14 still blocks #12.

Existing-renderer decision: [bounded feasibility review](exploration-renderer-feasibility.md) retains MuJoCo depth and finds the useful deterministic bound **not established, not disproved**. No replacement is required or selected. The review specifies the sensing/collision distinction, full error ledger, admitted-domain gaps and precise missing source/correspondence envelopes. Actual configured visibility/contact representations differ; disabled multisample rasterization does not prove identical depth samples. The same hypothetical component allowances propagate to 3.534 mm over the full 10 m viewport versus the restricted 2.1002 mm allowance, a sufficient-allocation gap rather than measured error. Original targets and unavailable production behavior remain unchanged; #14 still blocks #12.

Empirical direction approved: [E22 contract and first source results](exploration-empirical-evidence-contract.md) retain the renderer and freeze finite-case empirical claims, not certificates. Default quality passes 9/10 development cases; the large analytic sphere misses 2.1002 mm at 8.432 mm. The predeclared dense 112/64 profile passes 10/10 development and 12/12 reserved cases, with reserved maximum 0.6863 mm. All source data/failures are preserved and independently crosschecked. The profile is a fixture-validation candidate, not adopted production settings or complete source/pose/map evidence. Existing strict consumer, seed/rank/margins/clock behavior remain; a distinct empirical admission policy still needs complete evidence under #9/#12/#13/#14. Historical deterministic failures are not relabelled successes.

Published as [#14](https://github.com/ThePyProgrammer/argus/issues/14) with user
approval. Native child of #12 and blocking dependency of #12; relationships
and open issue states verified after publication. No implementation scope or
acceptance criteria changed during publication.

Parent: [#12](https://github.com/ThePyProgrammer/argus/issues/12), which is an
open child of [#9](https://github.com/ThePyProgrammer/argus/issues/9).
The companion map/motion work is #13; wider evaluation remains #11.

## Explain it to me like I'm 10

Two rooms can look exactly alike. A camera can also consistently report a wall
slightly nearer than it really is. Comparing more pictures from that same
camera cannot always reveal those mistakes. We need another trustworthy way
to check the ruler and the robot's starting point, and enough information to
tell look-alike places apart. This is a demonstrated ambiguity in controlled
examples; it is not a claim that every real measurement has those faults.

## How this helps the parent issue (like I'm 10)

#12 needs a justified ruler for errors. This follow-up establishes which
independent measurements and calibration records can supply that ruler and
how their assumptions can be checked. #12 still owns the operational provider;
#13 still owns old map errors and movement checks. It does not authorize a new
sensor purchase, a backend replacement, reduced margins, or closing #9.

## How the current system works

`src/slam/slam_pipeline.py::process_frame()` unprojects axial depth using
`depth_to_pointcloud()`, aligns it with the last accepted reference through
`surface_odometry.py::align_surfaces()`, and chains relative transforms to a
simulator-assisted seed. `PoseChainSupport` permanently disables navigation
and map insertion on accepted rank loss. `DepthOnlyEvidenceProvider` in
`src/slam/uncertainty.py` records missing metric evidence separately; it never
reads truth or manufactures bounds. These new files/changes are local commits
until published; the existing public starting pipeline is at `599b1c0`.

Abridged symbolic description of current behavior, not a literal code excerpt:

```text
depth + nominal calibration -> local cloud -> nearest-neighbor relative ICP
relative ICP + nominal initial pose -> camera estimate
numerical support -> persistent rank-loss gate
missing independent error evidence -> unavailable -> navigation stop
```

The derivation and deterministic paired-world fixtures are in
`docs/notes/exploration-pose-evidence-validation.md` and
`scripts/pose_evidence_counterexamples.py`. Rich geometry can produce rank six,
fitness one and zero residual despite unresolved scale/reference/association
ambiguity. The most recent live matrix's immediate stop supplies no evidence
of moving-robot safety or operational error bounds.

## Implementation plan

1. Inventory available **independent** inputs and their provenance. Establish
   an externally referenced initial camera position/attitude envelope, a
   metric depth scale/offset/noise envelope, intrinsic and mount calibration
   envelopes, synchronization/capture-age checks and a declared static-scene
   domain. Nominal simulator parameters and truth used offline are not runtime
   certificates. Different ambiguities may require different evidence.
2. Define the minimum evidence bundle before selecting hardware or software.
   Possibilities to evaluate include surveyed identifiable landmarks or an
   independently calibrated absolute localization source; independently measured
   motion/domain constraints may exclude repeated-room branches. An IMU alone
   does not establish absolute translation or depth scale calibration, and
   wheel/leg odometry alone need not resolve slip or shared bias. Each proposal
   must name what it bounds, under which checkable conditions, and what remains
   unavailable. No particular sensor/backend is selected by this issue.
3. Derive the operating-domain and error contract in `src/slam/uncertainty.py`
   before implementing any positive certificate. Provide units, frame/lifecycle
   identity, maximum age, seed/chain coverage, correlated-bias treatment,
   calibration provenance, fault exclusions and explicit invalid/unavailable
   transitions. A probabilistic alternative requires a declared joint model,
   confidence and a separate #9 risk-policy decision; do not rename it certified.
4. Use the paired-world fixtures to verify that each proposed independent
   measurement distinguishes the intended hypotheses or bounds their effect.
   Withheld/expired/malformed calibration, common-mode error, wrong room,
   missing capture attestation and missing initial evidence must remain failures.
   Preserve the existing rank-loss latch regardless of additional evidence.
5. Freeze numerical domain limits, enclosure or probabilistic-coverage targets,
   latency limits and reserved cases **before** collecting new outcomes. Score
   truth offline only. Report failures, dependence and domain exclusions.
   Deliver the evidence bundle to #12; provider/map and useful-motion integration
   remain #12/#13/#9. Do not run another all-stop matrix just to claim completion.

## Subtasks and completion criteria

- [ ] Inventory existing independent inputs and document which ambiguity each
  resolves. Explicitly record missing inputs; do not equate nominal values with
  bounded errors.
- [ ] Freeze a concrete evidence bundle and numerical domain, age, error and
  latency targets before new evaluation. Explain any remaining impossibility;
  a design document alone does not fulfill the parent's operational requirement.
- [ ] Supply versioned calibration/reference artifacts and runtime validity
  checks, including translation, attitude, depth, intrinsics, mount and capture
  freshness. Label empirical, probabilistic and certified claims separately.
- [ ] Verify all paired-world mechanisms with positive distinguishing evidence
  or conservative unavailable behavior; test missing/expired/invalid inputs,
  correlated bias and unchanged permanent rank-loss protection.
- [ ] Report reserved-case results, exceedances, unavailable frequency, runtime
  and dependencies. Independent trials, correlated observations and exclusions
  must be identified. No finite empirical maximum becomes a certificate.
- [ ] Deliver usable independent evidence to #12 and verify the saved issue
  notes. Keep #12/#13/#9 open until their own operational criteria are met.

This follow-up excludes choosing/installing hardware without a subsequent
supported design decision, repairing old maps, and the broad #11 campaign.
For any fresh live attempt, freeze criteria and use
`scripts/validate_exploration.py` with a new directory, scan recording and a
verified top-view coverage video. Preserve failures and report actual duration,
coverage cost, contacts/falls and missing exports. Simulator truth stays
diagnostic-only; obstacle contents, rank protection and margins stay intact.

## D14-14: simulator-only source specification and intake gate

November 29, 2026. Starting revision `1086c276ba8bc0043266b9dbcd868af5263ecfd1`, working tree verified before editing. The user explicitly confirmed **simulator-only project**. README.md already gives that scope. Physical hardware acquisition/metrology is outside this continuation. Independent evidence may be a reviewed analytical enclosure of the simulated sensor implementation and operating domain; it need not come from a second physical device. Nominal model constants, finite rendered maxima and runtime truth are still insufficient substitutes for that derivation.

### Explain it to me like I'm 10

The robot lives in a simulated world. We need a checked description of how its simulated camera measures things, which places could match its pictures, and which simulation step produced each picture. We can study the simulator's rules to establish those facts. Reading the robot's hidden correct position to tell it where it is would bypass the localization problem. The current program has model settings and experiments, but has not supplied the complete checked measurement rules.

**How this helps the parent issue (like I'm 10):** #12 needs trustworthy limits for its existing estimate. This specification names the simulation records and derivations that could supply them, plus the conditions that must reject a record. It does not supply those derivations, clear #14, certify the existing seed, or cover #13's old maps and future motion.

### How the current system works and what the inventory establishes

The reinspection covered tracked calibration/reference candidates, data/model filenames and the actual bridge, frame, coordinator, episode, audit and provider sources. No independently justified input bundle was supplied or acquired. `exploration-camera-calibration-validation.md` records a corrected nominal projection and finite oblique-plane/render checks; those are useful empirical consistency evidence, not a domain-wide sensor-error enclosure. `reference_evidence.py` checks metadata integrity but does not interpret a supporting attachment as scientific proof. Its `claimed_upper_bound` class is a claim, not a recognized trust authority.

`MultiRobotBridge.step()` advances physics, calls `mj_forward()`, then captures every robot. `_capture_frame()` renders RGB/depth without another physics step and stamps `step_count * dt`. `Coordinator.advance()` takes the decision timestamp from those frames, runs each exploration decision, buffers commands, then calls the next `bridge.step()`. `ExplorationEpisode.advance()` uses this coordinator path. This inspected synchronous program order supports a **candidate** simulation-state binding, but is not yet an enforced capture/decision attestation: there is no single-use exposure token or checked prohibition on intervening state writes. A timestamp copied onto frozen bytes remains insufficient.

Abridged current-code pseudocode; error/termination branches omitted:

```text
bridge.step: physics substeps -> mj_forward -> render RGB/depth -> SensorFrame(sim_time)
coordinator.advance: stored frames -> per-robot step_once -> buffer commands -> bridge.step
evidence provider: missing independent envelopes -> unavailable operational bounds
```

### Minimum acquisition package, using the existing six audit roles

This table specifies **deliverables to obtain or derive**, not available certificates. Shared errors must be bounded jointly; collecting more samples does not remove them. Every numerical assertion needs units, scope, exact source/configuration revisions, checkable premises, an analytical error argument and an independent review record. A digest establishes byte identity only.

| Existing role | Simulator-only deliverable and checkable assumptions | Ambiguity it must distinguish / current gap |
| --- | --- | --- |
| `camera_calibration` | Pin exact model/compiled camera settings, renderer source/binary, projection/depth conversion, image size, pixel/axis conventions, near/far planes and admitted range/pixels. Derive outward depth scale/offset/quantization/raster and ray/intrinsic/distortion envelopes for this implementation/domain. Identify unsupported pixels/materials/visibility and reject them. Cross-check the actual SLAM intrinsics producer, not only a bridge helper. | Depth scale/offset and focal/principal bias; existing finite tests and nominal FOV do not bound all admitted readings. No reviewed payload exists. |
| `mount_calibration` | Pin robot/model and the fixed camera-to-body transform/topology. Derive its inversion/numeric error and declared rigidity domain from the compiled-model contract; reject changed or unsupported attachments. Treat this as a simulation-only model statement, with no hardware-flex claim. | Camera/body mounting ambiguity; current transform is nominal and does not prove the complete body/future-path budget. |
| `survey_reference` | Version all identifiable landmark geometry, encoded-corner conventions, metric/world-frame definition and full association alternatives. Bound coordinate construction and common frame errors analytically. Establish global identity/uniqueness in the declared scene domain independently of ICP or the estimated seed. | Global translation/attitude gauge and repeated-room identity; authored test coordinates alone do not establish the runtime source or globally unique identity. |
| `image_error_domain` | Bound the actual extractor's measured-corner error under a specified image-formation domain, including interpolation/rasterization, visibility, occlusion, decoding, photometric and numeric behavior. Reject unsupported corners/frames. Bound or exclude false IDs and dynamic-scene violations explicitly. | Correspondence/image ambiguity and shared measurement bias; observed 0.055–0.059 px D14-13 maxima are not an error certificate. The 0.10 px premise has no supporting domain proof. |
| `capture_time` | Produce a lifecycle/robot/camera/configuration-bound capture ID and sequence at a controlled physics epoch, tied to the actual RGB/depth bytes and clock identity. Establish allowed simulation writers, capture/decision ordering, reset behavior and atomic token consumption before physics advances. Record host-monotonic acquisition/decision times separately. | Frozen/relabelled images, wrong robot/lifecycle and stale-state use; current `SensorFrame.sim_time` and raw hashes do not establish these facts. |
| `global_pose_enclosure` | Enclose every pose/association compatible with the admitted inputs, from an independently justified complete scene/domain union. Include initial capture, all repeated rooms and permitted rotations; bound common survey/calibration bias. Document arithmetic/platform review. | Wrong branch, weak geometry, initial ambiguity and accumulated drift. Four small chart boxes around the uncertified seed are not a complete physical domain. Existing interval results are conditional and do not establish pose existence. |

The six roles collectively cover D14-1's four functions. Depth/camera calibration is still required even if an external landmark camera pose were exact. A per-capture independent enclosure can bound the unchanged ICP estimate by reference radius plus estimate/reference disagreement; agreement is not correction, and a later good reference never repairs permanent accepted rank loss. Old-map/future-motion bounds remain separate #13 inputs.

### Clock decision to prepare under #9; no policy change adopted

Two distinct times must appear in any source evaluation: (1) age in the simulated world's clock, and (2) elapsed host wall time/throughput. Physics normally waits while the synchronous decision computes, so equal frame/decision simulation timestamps can coexist with tens of milliseconds of wall computation. Neither clock reading proves the image producer is fresh, and setting simulation age to zero does not make the D14-13 wall measurements pass.

The retained evaluated contract remains **10 ms exposure-to-decision including clock uncertainty**, with D14-13's wall-clock failures preserved. Before adopting a different interpretation under #9, state explicitly whether the operational claim is synchronous simulation-state freshness, wall-real-time responsiveness, or both. A simulator-only state-freshness contract would require an enforced same-epoch/single-use capture invariant and continued reporting of all wall cost. It would exclude asynchronous stepping, another physics/state writer, unbounded rendering/driver faults and any hardware-real-time claim unless separately handled. It would not fix the 0.513–0.552 mrad attitude-screen failures or missing sensor/domain evidence.

User confirmation of simulation-only scope does **not** approve that clock-policy change. No threshold, clock implementation, consumer policy or production record changes here. Rewriting wall times as simulation times or silently reclassifying past failures would not satisfy acceptance criteria.

### Concrete implementation order and predeclared completion criteria

1. Decide/document the source's simulation clock/domain claim under #14/#9 before modifying timing semantics. Keep both clocks in all subsequent reports and retain the original failed results. No new live run is needed for that decision.
2. Derive the camera/depth/ray/mount source envelopes for pinned actual producer versions first. Start at `src/bridge/multi_bridge.py::_capture_frame()`, `src/bridge/sensor_types.py::{CameraIntrinsics,fixed_camera_mount}`, the installed MuJoCo renderer implementation and the actual `ExplorationEpisode.from_scenario()` intrinsics setup. Finite controlled renders can refute a proposed envelope; a pass alone cannot prove it. Declared simulator/model fault exclusions must be explicit and reviewed. Unavailable remains the result where the proof is absent.
3. Implement the reviewed capture-epoch/byte binding at bridge acquisition and atomic decision consumption, scoped initially to an unregistered diagnostic path. Inspect `Coordinator.advance()` and `ExplorationEpisode.advance()` for every simulation writer/reset path. The reviewed design must explain legitimate repeated stationary images, stale bytes with a new timestamp, wrong-camera packets, resets and multi-robot ordering. A dictionary counter alone is insufficient.
4. Supply the complete landmark/pose-domain argument independently of the existing seed, and obtain reviewed measured-corner/association bounds. Preserve all branches in the current enclosure API. Do not tighten 0.10 px, intrinsics, survey or roots using the failed dataset. If actual justified envelopes do not meet 2 mm/0.5 mrad, report infeasibility of that proposed source/proof or make an explicit new design decision; do not rename a conditional estimate certified.
5. Only after those supporting documents exist, define typed, reviewed supporting-payload schemas and a trust-to-model binding adapter. The present v1 audit treats payloads as opaque bytes and cannot grant positive trust. Map the declared configuration/domain to the exact numerical inputs and reject any missing role, mismatch, expiry, reset, unsupported pixel or unresolved branch. Merely adding numeric fields to the metadata is not implementation of scientific verification.
6. Under #12, integrate genuine bounded reference/measurement evidence and estimate/reference disagreement, preserving every rank-loss/unavailable transition. Coordinate #13 before claiming map/motion admission. Freeze new reserved cases and numerical targets before any further evaluation, and run live validation only to answer a new operational question through the required video workflow.

- [x] Verify current revision/working tree, reread required instructions/notes and current #9/#12/#13/#14; identify simulation-only scope and actual producer/clock paths.
- [x] Specify all six role deliverables and which original ambiguity each must resolve; distinguish current metadata integrity from future reviewed payload interpretation.
- [x] Keep original 2 mm/0.5 mrad, depth/ray/mount/domain targets and 10 ms failures visible; specify the clock decision without adopting it.
- [ ] Obtain independently reviewed source/domain/numeric derivations with pinned revisions and complete payloads. No reviewed bundle is available in this continuation.
- [ ] Verify 13/13 original paired-world mechanisms using justified distinguishing inputs or explicit unavailable behavior; include stale/relabelled captures, extra state writers, reset/multi-robot identity, correlated bias and permanent rank loss. This is a future regression gate, not a new passing result.
- [ ] For every admitted capture, check completeness/validity/configuration and enclose actual measured inputs, including the entire pose/association union. Retain <=2 mm /0.5 mrad source envelopes and <=2 mm /0.5 mrad estimate/reference disagreement targets; D14-1's combined budget and #13's exclusions still apply.
- [ ] Freeze reserved source cases before observation, record both clocks, quantify actual end-to-end age against the approved contract, and report every unavailable outcome/exceedance and wall-time/memory cost. Finite trials remain empirical and cannot replace analytical premises.
- [ ] Deliver a real provider to #12 and verified issue evidence. Keep #14/#12/#13/#9 open while their original criteria remain unmet.

This continuation changes documentation only; there are no new numerical experiments, unit tests, render attempts or live exploration attempts. Validation is source/schema/reference review and unchanged-production diff verification. D14-13's 205 passing tests and failed simulated screens remain historical evidence, not tests rerun for this specification. `outputs/exploration-planning/independent-evidence-14/source-intake-inventory.json` records the scoped inventory and source hashes; unprovided external data was not searched or presumed available. No exploration video is required/missing. The concrete remaining input is a reviewed simulator-source derivation and a declared clock contract, rather than a hardware purchase.

## D14-15: approved simulation age and separate wall cost

November 29, 2026. After asking which clock rule was more logical, the user approved **simulation age <=10 ms with wall-clock cost reported separately**. This supersedes the pending clock proposal in the historical D14-14 section. Criteria were frozen at `2f237de`; local unpushed implementation/test revision is `4330051`. The policy name is `simulation_age_wall_cost_v1`.

Exposure, receipt, validity and decision timestamps must share an explicitly identified simulation clock. The original inclusive 0.010 s limit includes declared clock error and is checked after audit/result-snapshot work. The v2 diagnostic retains separate wall start/finish, stage costs and total elapsed wall cost, without a wall deadline. Missing/mismatched/backward/nonfinite/boolean simulation-clock readings are unavailable; the adapter never substitutes wall time, a previous reading or an assumed zero. Only explicitly simulated acquisitions are supported by this policy.

`src/slam/rgb_proof_diagnostic.py::SimulationClock` names the caller's simulation-clock reader; `run_rgb_proof_diagnostic()` samples it before acquisition, during the audit and at the final boundary. `RGBProofDiagnostic.snapshot()` uses version `rgb_proof_diagnostic_v2` with clearly named simulation and wall fields, `wall_deadline_s=None`, `capture_epoch_verified=False` and `exposure_clock_trusted=False`. A caller declaration still does not enforce the required capture-epoch/byte identity or restrict other state writers. All metric bounds remain unavailable/null. No production provider, bridge/coordinator/seed/controller/map/obstacle/margin or interval implementation changes.

**224 tests pass in 32.20 s**, including 44 diagnostic tests and 180 surrounding reference-audit/provider/permanent-rank-loss/exploration-consumer checks. Deterministic cases distinguish 60 ms wall/zero simulation age from 2 ms wall/11 ms simulation age, exact 10 ms versus the next representable value, clock-error inclusion, simulation advancement during audit, post-audit expiry, missing/wrong/reset/replayed/invalid input and source/compiler failures. The map consumer still refuses the diagnostic record.

The new unit-render report reuses origin/prior I/prior J, three repetitions each, with the original hypothetical errors/roots/weights. The reader uses actual isolated-render `data.time`, not host time; no physics step occurs inside the call. All nine records have **zero declared simulation age** and internally consistent synthetic six-role audits, while outer wall calls cost **87.098–103.918 ms**, median **96.378 ms**. This measures the approved clock separation, not enforced source freshness: each isolated call has its own synthetic auditor and no persistent exposure/epoch attestation. These dependent reused poses are not newly reserved calibration trials.

All nine attitude enclosures still miss 0.5 mrad: **0.512580/0.546337/0.552309 mrad**, exactly the D14-13 measured-pixel results for these poses. Translation radii remain 1.953603–1.954672 mm. All scoring poses remain enclosed; Python/native statuses agree, maximum hull difference 5.287e-16. Finite corner errors remain below 0.10 px but do not establish a sensor envelope. No accuracy/performance tuning or historical artifact rewrite occurred. The clock-policy change supplies no calibrated source, complete initial domain or useful navigation.

Local evidence is `outputs/exploration-planning/independent-evidence-14/simulation-clock-test-01/rgb-proof-report.json`, its nine images, `simulation-clock-regressions-01.log`, issue snapshots and `simulation-clock-verification.json`. All wall setup/stage times, raw synthetic bundles/payloads, numerical inputs, reference comparisons and version details are preserved. The preexisting D14-13 artifact hashes remain unchanged. There are no physical trials or live exploration attempts; this unit-render validation needs no exploration video. #14 still blocks #12. Next prerequisites remain reviewed simulator-source/domain derivations, enforced capture/epoch/byte identity and a useful actual-input pose enclosure before a genuine #12 provider and #13 map/motion integration.
