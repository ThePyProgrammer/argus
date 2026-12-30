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
