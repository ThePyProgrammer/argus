# Geometry participation in the classic depth path (#14)

## Frozen protocol

Baseline `9eeae09`. The [second-view test](exploration-second-depth-view.md)
identified two different causes of missing depth measurements. This audit
distinguishes a model geom omitted before rasterization from a geom that
enters the scene but yields no reported object-ID pixels in the chosen
view. The difference determines whether a different viewpoint even has a
chance of producing a measurement. It supplies neither a complete scene
class nor positive camera-derived free-space evidence.

### Sources and acquisition

- Verify the restricted-panel report and 42 input files, plus the second-view
  report `e44a560b5d55892c67fcc592ac5d838342b418124ef7487066079f2e850123d9`
  and its 18 artifact files. Recreate the six exact XML variants and both
  fixed cameras at simulation time zero. Reuse the classic MuJoCo 3.6.0
  Renderer and its normal default options.
- Inspect entries of `Renderer.scene.geoms[:ngeom]` after
  `Renderer.update_scene()`, using model geom ID, object type and nonnegative
  segmentation ID. Count the geom's reported pixels using the official
  segmentation output. A submitted geom can have zero reported pixels
  because of occlusion, clipping, raster sampling, or other draw behavior.
  Report these stages separately. Full buffers, invalid/duplicate submitted
  IDs, or segmentation IDs absent from the render scene refuse the inventory.
- Render depth and segmentation in separate passes at the same stationary
  state. Compare all twelve original cleaned depth frames byte for byte
  with the previous capture archive. The separate segmentation readback
  is a diagnostic attribution, with no runtime proof of the producer or
  first hit of any individual metric depth.
- Compare cross-scene label images by object identity. Use the model body's
  ID and the geom's ordinal within that body, with object type and ID for
  other elements. The fixture changes only an appended world geom, so
  earlier body-local identities are retained when global numeric geom IDs
  shift. Preserve and verify the unmodified segmentation arrays as well.
- The pinned Python wrapper selects segmented ID-colour rendering for
  both modes. The classic C path disables multisample rasterization in
  that draw branch. The configured offscreen sample count and the use
  of a multisample framebuffer resolve are a separate stage. Record the
  configured sample count and runtime GL state when available. Do not use
  offscreen sample count or earlier post-frame metadata as an estimate of
  which areas of the pixel contribute to its depth.

### Expected distinctions and controls

1. For the group-3 sphere, require absence from both view scene lists and
   zero label pixels. The two depth frames and two label frames must match
   their corresponding empty controls. Its identical model geom still
   qualifies as a nominal collision candidate by masks.
2. Require the group-2 sphere in both occlusion pairs to be in both draw
   lists. It should have zero label pixels through A for both pairs, and
   through S for the double-occluded pair. In the single-occluder case S
   should report sphere label pixels inside its archived footprint.
3. Use three new fixtures derived from the render-excluded occupied XML.
   Enable its same sphere in group 2, without moving it or changing its
   size. For the first fixture, set only its material alpha to zero, using
   the compiled default geom RGBA. For the second, set that same material
   alpha to zero and give the geom an explicit red opaque RGBA. For the
   third, keep the material opaque and give the geom an explicit red zero
   alpha. Require both views to omit the sphere and reproduce their empty
   depth/labels for the first and third variants. Require it in the lists
   with positive label counts and shorter depth in both views for the
   opaque override. Record compiled geom, material and submitted alpha
   rather than deriving the result from raw XML by itself.
4. In every scene/view, count nominal contact candidates with a missing
   own render-list geom. Distinguish configured-disabled groups from
   enabled groups omitted before drawing, and distinguish explicit-pair
   participation from mask candidates. A missing exact geom does not rule
   out another renderable proxy. A submitted or labelled one does not
   establish whole-volume sensing-to-collision correspondence.
5. Preserve resulting XML, raw segmentation and cleaned depth arrays, the
   configured source facts and measured outcomes in a fresh local directory.
   Verify mismatches and archive fingerprints independently. Keep current
   source and map preflights unchanged. No ray-prefix claim, active-contact
   inference, world-frame occupancy update, or physics/exploration step is
   permitted by the diagnostic. Use the existing classic renderer and CPU
   for the small inventories, hashes and comparisons.

[MuJoCo 3.6.0 scene geom and material selection](https://github.com/google-deepmind/mujoco/blob/3.6.0/src/engine/engine_vis_visualize.c)
· [Classic segmentation draw branch](https://github.com/google-deepmind/mujoco/blob/3.6.0/src/render/classic/render_gl3.c)
· [Python rendering and readback](https://github.com/google-deepmind/mujoco/blob/3.6.0/python/mujoco/rendering/classic/renderer.py)

## Measured results

Criteria frozen at `763542a073acfaa1ba1c92ff701523532c98675b`. The nine-case,
18-view audit passed at `fce6274f7fe4b1b70f3805ded63c472e1787620c` and
finished December 5, 2026 at 18:55:35 Eastern. The loop took **14.40 s**
with classic MuJoCo 3.6.0 and NumPy 2.4.3, including archives. There were
zero physics and live exploration steps.

| Sphere control | Submitted to camera A / S | Reported pixels A / S |
| --- | --- | --- |
| One occluder | Yes / yes | 0 / 30 |
| Two occluders | Yes / yes | 0 / 0 |
| Disabled render group | No / no | 0 / 0 |
| Enabled group, transparent material | No / no | 0 / 0 |
| Explicit opaque geom over transparent material | Yes / yes | 824 / 122 |
| Explicit transparent geom over opaque material | No / no | 0 / 0 |

All 12 previous cleaned depth frames reproduced byte for byte. The group
and transparency omissions matched the corresponding empty-view depth
arrays and object identities. Raw S numeric label values changed after
the compiler inserted a new geom and shifted its later global IDs. An
independent check remapped by body and body-local ordinal and matched
all six omitted-vs-empty label arrays.

Both views of each original scene omit **46** nominal contact candidates
from disabled render groups before draw-list submission. The injected
group-3 sphere raised this count to 47. The two alpha-zero variants each
added an omitted geom in an enabled group. Other visual geoms may serve
as proxies. Counting absent original geom IDs does not establish the
presence or absence of complete proxy coverage.

Post-segmentation GL inspection succeeded for all **18** views. Each
recorded a four-sample offscreen context and disabled multisample
rasterization. This matches the segmented draw branch inspected in the
tagged source. The later resolve depends on the framebuffer sample count.
The state observation supplies no ray footprint or numerical bound.

All 60 source artifact hashes and all 27 new XML/array hashes verified.
An independent read checked the per-geom label counts over **49,766,400**
label pixels. The local report under
`outputs/exploration-planning/independent-evidence-14/depth-geometry-participation-01/`
has SHA-256 `d4c4c9630902266712096ddcaa6ac861bdcebec8f3a5bff8023332536c22358b`.
To reproduce, set `ARGUS_SECOND_DEPTH_ARCHIVE` to the original
`restricted-depth-screen-02` directory, `ARGUS_GEOM_PARTICIPATION_INPUT`
to the `second-depth-view-01` directory, and
`ARGUS_GEOM_PARTICIPATION_ARTIFACTS` to a fresh directory. Run
`python -m pytest -q tests/slam/test_depth_geometry_participation.py`.

## Regression and integration check

Local merge `c485823cb76247c44aae2f8f41107081637ec716` integrated the
published Warp benchmark branch without changing the classic audit or
existing SLAM and exploration source. The **284-test** regression selection
passed in **31.93 s** on the merged tree, including capture, source audit,
visibility, scene reference, source policy, retained grid, source-to-map,
and four Warp benchmark contract tests. The combined provenance check
verified 86 components, 603 files and 60 primary sources. All **16**
provenance checker tests passed.

## Remaining source evidence

The audit supplies three distinct observations for #14: configured group,
actual list submission, and reported object-ID pixels in a separate pass.
To extend source applicability, the next evidence must cover the omitted
collision geoms with independently justified visual proxies or explicit
exclusions for the declared operating domain. A contributing view still
needs conservative footprint and first-return evidence for the observed
geometry. #19 retains unknown space and its existing admission rules.
