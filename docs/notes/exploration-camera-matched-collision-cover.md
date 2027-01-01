# Camera-matched nominal collision coverage (#14, #13, #19)

## Frozen protocol

Baseline `11a6577`. Reuse E35's complete same-body nominal collision-volume
covers and the classic depth-participation diagnostic. Measure which of the
original triangle-referenced visual vertices can be matched to actual depth
and object labels. Recalculate the E35 upper component using this reduced
nominal vertex set to expose gaps in the camera observations.

### Inputs and matching rule

- Verify E35's report SHA-256
  `1a7b1936891d87a7c28257328858190e541471e67d7e8fc62e0b7e30efeb8b0a`
  and its 120 artifact hashes. Use both exact qualified `step-d` and
  `step-h` XML/assets, camera registry A/B, 1920×1440, MuJoCo 3.6.0 and
  the stationary initial state. Keep the 46 candidate associations and
  their referenced surfaces per model. Capture both cameras through
  `OwnedCaptureSession`. Run a separate classic depth and segmentation
  diagnostic at the identical nominal state, requiring the two depth
  acquisitions to match byte for byte. No new camera mount or joint
  positions are introduced.
- For each original same-body associated mesh, check actual draw-list
  submission and label counts for both cameras. Verify that the compiled
  mesh arrays and local transform match the E35 proof. Project each
  triangle-referenced vertex into each camera using the nominal
  initial body transform and camera optics. Check the two ways to form
  world vertices (body-local transform and compiled world geom transform)
  agree to 0.1 nm in this diagnostic.
- The match rule requires a submitted geom, a vertex projecting inside
  the viewport and nominal clip interval, and positive finite depth at
  the nearest pixel centre. The pixel's reported geom ID must equal the
  associated mesh geom ID. The Euclidean discrepancy between that
  vertex and the nominal unprojection of its recorded depth must be
  at most **0.005 m**. This 5 mm threshold is a project-selected empirical
  matching tolerance, frozen for this test. It is not a calibrated
  sensing or pose allowance. Use camera-local coordinate transforms only
  in offline scoring, and record rejected/out-of-view/hidden vertices
  and matches independently for each view. A label from a separate render
  remains a diagnostic attribution.
- Use the union of the matched vertex indices from A and B. No unmatched
  part or vertex can be substituted with a neighbouring articulated part.
  The matched vertex is a conditional nominal proxy, not a verified
  observation of an entire mesh triangle or solid volume.

### Cover calculation and acceptance

1. Account for all **46** excluded collision candidates and their
   original same-body mesh associations in each model. Reconstruct each
   archived cover's vertex-index order, verify its stored array hashes,
   and report which original cell witnesses remain matched.
2. For each part with at least one matched vertex, select witnesses only
   from that fixed subset while reusing E35's 10 mm box cell partition,
   exact affine coefficients, outward-rounded radius and distance
   calculation. A CPU KD tree selects actual indices only; the rational
   cover computes the distances. Independently verify every selected index
   and every cell upper value. Retain the original full-mesh component next
   to its new conditional value and the number of eligible witnesses.
   A part with zero matched vertices must have an unavailable component
   and retain all original cells as unmatched. Publish a whole-model
   component only if all 46 parts have a conditional component.
3. Preserve both models, the four captures and corresponding label arrays,
   original/source identities, per-view vertex match arrays, all restricted
   proofs and aggregate scores in a fresh directory. Pass means accounting
   for every part and validating any computed component, including cases
   where the match set is empty. The outcome may expose a coverage gap.
   Exercise a synthetic match and rejection for a wrong label, missing
   depth, excessive distance and out-of-view point. Independently verify
   all new archive hashes and reported subset counts.
4. Keep the cover and source/map admission contracts distinct. The new
   result is a conditional nominal distance to a set of pixel-matched
   reference vertices. It does not certify the actual metric depth,
   observed solid, source representation error, pair-contact envelope,
   first-hit empty range, persistence or motion. Sensing-free and
   collision-free preflight still refuse these diagnostics.

The CPU is the existing exact-cover reference and the screen is limited to
stored mesh vertices. The specialized renderer and backend are unchanged.
Measure matching and cover time separately. This is a stationary unit
fixture, with zero physics and exploration steps.

## Measured result

The protocol was frozen at `4a7c2fa26e82d993e8c055cc4c010b8d3eee5102`.
Both actual-camera fixtures passed at
`fd7960185af5502186f82e9431b99cfdfcfcf7ee` on **2026-12-30 at
15:17:10 UTC**, in **18.50 s** of measured wall time. All four independent
diagnostic depth images matched the corresponding owned capture bytes.
The E35 source hashes and both model configuration identities agreed.

| Result | step-d | step-h |
| --- | ---: | ---: |
| Excluded collision primitives accounted for | 46/46 | 46/46 |
| Associated visual mesh instances submitted in each camera | 66/66 | 66/66 |
| Referenced vertices across those instances | 838,046 | 838,046 |
| Camera A or B pixels labelled with any of those mesh IDs | 0 | 0 |
| Unique vertices matched in either view | 0 | 0 |
| Conditional restricted components | 0/46 | 0/46 |
| Original E35 cells with a matched witness | 0/21,778 | 0/21,778 |

Each of the **3,352,184** vertex/view comparisons was behind the camera
plane. Independent reconstruction from the compiled mesh and camera
transforms confirmed the closest nominal vertex in every camera was
0.06804 m behind the plane. Camera A's minimum axial depths were
−0.668 m and −0.820 m in step-d and step-h, respectively. Camera B's
minima were −0.720 m and −0.748 m. The actual layout of these initial
poses causes a field-of-view exclusion of every same-body visual witness.
The closest-vertex matches therefore remain unavailable independent
of the chosen 5 mm proximity threshold in these poses.

The whole-model restricted component is null for both scenes. The original
full-mesh conditional component remains 0.09207098779734307 m. There was
no matched witness to support a restricted recomputation on any part.
Both free-space preflights refused. The matching loops took **4.28 s** and
**5.44 s**, and the empty-subset cover accounting took **0.07 s** and
**0.08 s**. These are offline timings.

The independent read verified all **138 output hashes**, eight owned
capture pixel digests, each recorded camera-space vertex and the full
missing-witness disposition. The local archive is
`outputs/exploration-planning/independent-evidence-14/camera-matched-collision-cover-01/`;
report SHA-256 is
`621780d5d5b45d046fad9c78c3149b1313aa0c69e8ba178b7c5226c2bb8a44f3`.
Reproduce with `ARGUS_CAMERA_MATCH_COVER_INPUT` pointing to the E35
`actual-model-covers-01` archive and `ARGUS_CAMERA_MATCH_COVER_ARTIFACTS`
pointing to a fresh directory, then run
`python -m pytest -q tests/slam/test_camera_matched_collision_cover.py`.

The real camera run did not exercise the nonempty subset branch. A new
synthetic one-witness control at `850fd80` exposed an incorrect unpacking
of the existing independent certificate checker's return value. The
regression log preserves the failure. The fix at `f3a56ae` changes only
that result unpacking, leaving the original measured empty subset
disposition attributable to the capture revision above.

The retry at `9dfb88ab9814f3f4a83ab435b48b02639eefd647`, with the
published RGB-D GPU benchmark merged, finished
**2026-12-30 at 15:22:15 UTC** in **19.11 s**. All 138 output artifact hashes
reproduced the first capture run exactly with fresh owned capture IDs, and
every part's disposition agreed. The additional archive is
`outputs/exploration-planning/independent-evidence-14/camera-matched-collision-cover-02/`.
Report SHA-256 is
`f14709ed86fc3ee411eac2ea5d26e2e05a8f53537c30798849884a04de6cfb2c`.

The merged-tree selection passed **251 tests and five subtests** in **73.33 s**,
including the corrected synthetic cover, both repeated actual camera
cases, nominal geometry, source/visibility, map, source policy, scene-prior
and RGB-D GPU contract tests. The optional CUDA-specific test skipped
because Warp was absent from the selected research Python environment.
All 16 provenance unit tests passed. The combined inventory check verified
87 components, 607 files and 61 primary sources.

## Remaining source and collision evidence

The camera poses evaluated here cannot independently observe any of the
robot-surface proxies. A production design needs a source-backed way to
obtain body geometry and placement evidence for self and peer robots,
including poses where those robots lie outside all configured views.
Possible camera observation at other poses remains a separate domain
question. #14 still needs a source-bound detection/first-return relation
for relevant environment obstacles, #12 owns valid pose and source
publication, #13 owns current body/peer/history/stop envelopes, and
#19 retains unknown where the source lacks support.

[MuJoCo 3.6.0 camera-frame convention](https://mujoco.readthedocs.io/en/3.6.0/XMLreference.html#body-camera)
