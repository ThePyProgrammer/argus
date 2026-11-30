# Independent calibration and localization evidence — Issue #14

Investigation continuation: [producer inventory, proposed evidence bundle and
frozen analytical criteria](exploration-independent-evidence-design.md).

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
