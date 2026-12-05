# Second depth view for the occluded query (#14)

## Frozen protocol

Start `695f014` from the verified [restricted depth panel](exploration-restricted-depth-screen.md).
Hold the region and scene fixed and add a second diagnostic view. This tests
whether changing viewpoint separates the original occluded pair and whether
two different kinds of ambiguity survive the added view.

### Views and scene cases

- Reuse the pinned restricted-depth report SHA-256
  `c6c1f40c8e9fb86b1122706c0e4fefd2727f292656e8fbc9edebb154bbfce59d`
  and verified XML/assets/images. Camera A retains its original Go2 mounting
  and settings. In its initial camera coordinates, positive axial depth is
  opposite MuJoCo camera Z. Use the original closed
  `Q = [-.030,.030]² × [.240,.260]` m and
  `B = [-.035,.035]² × [.235,.265]` m.
- Add only a diagnostic world-mounted camera S, 0.600 m along A's camera X,
  looking at A-local `(0, 0, .250)` m with A's up direction. Use the same
  70-degree vertical field of view, 1920×1440 image, optics/renderer path
  and original world clips. Acquire A then S in the same owned scene session
  with no step between them. The authored baseline between the cameras is
  available to fixture geometry and offline scoring. It supplies no
  operational second-camera pose, mount calibration or clock enclosure.
- In the double-occluded pair only, add an opaque group-2 box in S coordinates
  at `(0, 0, .200)` m, with half sizes `(.030,.030,.005)` m, axes aligned
  to S. The original camera-A occluder remains in place. The added box lies
  outside Q. Its depth is less than that of the Q-centre ray from S.

| Pair | Clear scene | Occupied scene | Expected depth result |
| --- | --- | --- | --- |
| One occluder | Original occluded empty query | Original occluded query with the 2 mm group-2 sphere | A footprints identical and short. S footprint long for empty and short for occupied. |
| Two occluders | Same empty query with S's box added | Same occupied query with S's box added | A and S footprint pairs each identical and short. |
| Render-excluded obstacle | Original clear baseline | Original query intersected by the 4 mm group-3 sphere | Both views have identical whole depth arrays and long footprints. |

### Checks and acceptance

1. Verify the source report and all 42 listed source artifact hashes before
   constructing the variants. Keep each of the six camera registries and scene
   configurations distinct from the qualified recipes. Require initial
   captures at sequence 1 (A) and 2 (S), in one epoch and at simulation time
   zero. For all four variants without the additional box, require Camera A
   to reproduce the archived entire depth image byte for byte. Record RGB
   equality as a separate diagnostic.
2. For each view, project all eight B corners using nominal perspective
   optics. Use the inclusive nearest-centre footprint rectangle and the
   farthest corner's local axial depth plus 2 mm as the strict long-return
   cutoff. Require both rectangles inside the viewport, every assessed return
   finite/positive, and the paired classification and equality above. The
   cutoff is a frozen numeric screen. Pose/model metadata is used offline
   to define the footprint, and fixture occupancy labels are used only for
   scoring. Neither is a runtime free-space input.
3. Nominate each view's closest pixel centre to the authored visible-sphere
   centre. With the existing CPU nominal ray API and default geom groups,
   require the original panel to be A's first hit in both occluded pairs, S's
   ray to hit the visible sphere in the single-occluder occupied scene, and S's
   box to be S's first hit in the double-occluded scenes. Require the measured
   depth of each nominated hit to be within 2 mm of the nominal axial hit. The
   cast is an independent geometry check on selected rays, with no claim of a
   bound on the rendered first return. Separately compare the sphere identity
   with the default group mask and with group filtering removed in the
   render-excluded occupied scene. The unfiltered CPU ray should hit the
   excluded sphere in both views.
4. Verify that the existing reference rejects this new source registry and
   that sensing-free and collision-free preflights remain refused. Preserve
   the six variant XMLs, 12 RGB-D captures, source binding and scores in a fresh
   local directory, including failures. Independently recompute raster counts
   and equality from the saved arrays. These are stationary unit-test
   fixtures with no physics steps and no exploration episodes.

Keep the same classic renderer. The analytic and array work is small and
uses the existing CPU path. Positive runtime evidence still needs independently
valid view placement and source applicability, whole-region visibility coverage,
and conservative first-return semantics. A second view helps only where it can
observe the relevant geometry. It cannot establish collision or swept-motion
clearance by itself.

[MuJoCo 3.6.0 camera frame and optical conventions](https://mujoco.readthedocs.io/en/3.6.0/XMLreference.html#body-camera)
· [MuJoCo 3.6.0 nominal CPU ray API](https://mujoco.readthedocs.io/en/3.6.0/APIreference/APIfunctions.html#mj-ray)
