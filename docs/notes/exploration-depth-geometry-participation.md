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
