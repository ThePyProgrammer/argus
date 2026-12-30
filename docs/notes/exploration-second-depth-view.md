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

## Measured result

Frozen at `5600b62aa397bf6e48be68aaafea35e89b35911a`. The actual camera
panel passed at `aa342dec32d84d2cd3c6cb6d87de82090ba7fd4c` and finished
December 5, 2026 at 18:24:07 Eastern. The loop took **15.03 s**, including
archive I/O, using classic MuJoCo 3.6.0 and NumPy 2.4.3. Both views were at
simulation time 0 s in the same owned source session for each variant.
The four original A depth images reproduced byte for byte.

| Pair | Camera A, short returns | Camera S, short returns | Observed distinction |
| --- | --- | --- | --- |
| One occluder, empty / occupied | 94,864 / 94,864 | 0 / 30 | A's footprint matched. S distinguished the pair. |
| Two occluders, empty / occupied | 94,864 / 94,864 | 10,384 / 10,384 | Both footprint pairs matched. |
| Render-excluded obstacle, empty / occupied | 0 / 0 | 0 / 0 | Both full depth image pairs matched. |

Both footprints had zero invalid samples. The secondary footprint had
10,384 samples and a nominal cutoff of **0.690077 m**. Its smallest return
in the single-occluder empty case was **6.239595 m**. In the occupied case
the nominated pixel returned **0.644182 m**, within **1.73 µm** of the
independently evaluated sphere intersection at that pixel. Both view rays
hit the render-excluded sphere when the nominal CPU ray query ignored
group filtering. The default mask and actual depth images both missed it.
The measured residual at one pixel and these finite masks supply no
transferable depth-error or renderer bound.

The existing source reference refused the extra camera registry in all
six configurations. Sensing-free and collision-free preflights refused
throughout. No runtime source, map, or navigation admission was changed.

All 42 input artifact hashes, 18 newly archived artifact hashes, and 24
capture pixel digests verified. An independent read recomputed 631,488
footprint classifications and the pair equalities. The local archive is
`outputs/exploration-planning/independent-evidence-14/second-depth-view-01/`,
with report SHA-256
`e44a560b5d55892c67fcc592ac5d838342b418124ef7487066079f2e850123d9`.
To reproduce, set `ARGUS_SECOND_DEPTH_ARCHIVE` to the restricted-depth
source directory and `ARGUS_SECOND_DEPTH_ARTIFACTS` to a fresh directory,
then run `python -m pytest -q tests/slam/test_second_depth_view.py`.

The **280-test** regression selection passed in **61.91 s**, covering owned
capture, source audit, visibility, scene reference, stepped source policy,
retained-grid and source-to-map contracts. Provenance verified 85 components,
600 files, and 59 primary sources. All **16** provenance checker tests passed.

## Evidence needed for a free-space producer

One added view was enough to expose the original sphere behind A's
panel. The two controls separate view-dependent occlusion from a geometry
class excluded in every capture. A camera-only declaration needs a
source-backed relationship from each in-scope obstacle intersecting the
query to a detectable witness in at least one valid view. Each contributing
view then needs an independently justified footprint and empty ray
segment, including a check for earlier occlusion, clip, and first-return
ambiguities. A common blind representation must be detected or excluded
by a separately verified source contract. Outside that domain, #19 keeps
the region unknown. #12 owns placement and capture identity, and #13 owns
the world-frame, history, collision, and future-motion composition.
