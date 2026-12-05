# Retained categorical map contract (#19)

## Frozen implementation and validation plan

Baseline `5d33f74`. Choose the retained categorical surface model for the
existing opt-in map and navigation preview. A probabilistic inverse sensor
model would need camera first-return and empty-segment evidence that #14 has
yet to establish. A long return, a floor observation, or an estimated past
robot position supplies no free label under this selected profile.

### Evidence and updates

Each admitted source packet supplies world-frame sensing-surface samples and
per-sample support radii at the original capture time. Reuse the owned
capture/pose/clock check, existing 10 ms age limit, immutable stored samples,
and append-only insertion ledger. Reuse the closed grid-cell and height slab
intersection rule and retain every observation's support mask and insertion
ID. Keep the original grid snapshot and cell API compatible.

Add a named, versioned cell-evidence query on the retained grid. A cell with
empirical sample support is a policy blocker for this planner. An unobserved
cell is unknown. Current physical occupancy and observed free space remain
unavailable in both. Distinguish an ordinary in-view unknown cell, an
out-of-view query, and an unsupported operation in query results. Refuse ray
prefix, occupancy probability, physical occupancy, free-space and conflict
resolution operations explicitly.

Historical positive observations accumulate by union. An overlapping
observation adds an insertion ID. A shifted observation cannot erase an
earlier stamp. Unsupported claims of absence, trajectory, floor, or clearing
are refused by the existing insertion transaction and leave the exact grid
and revision intact. The model records no negative or dynamic occupancy
updates. A reset uses a distinct empty owner and invalidated history stays
unavailable.

The existing offline navigation preview must consume the same revision and
owner. Verify candidate aggregate and per-observation masks against the owned
samples in the same read transaction as the planner call. A caller-substituted
mask with otherwise valid bytes must refuse. Translate canonical support into
a planner blocker and all other cells into unknown. Use the existing frontier
and path consumers with unknown traversal disabled. Production exploration,
collision clearance, obstacle geometry, history allowances, evaluator reference
and #9/#12/#13/#14 motion admission keep their existing requirements.

### Frozen conformance matrix

| Fixture | Required result |
| --- | --- |
| In-view observed cell, in-view unobserved cell, and outside cell | Three distinct query results. Only a supported cell reports a policy blocker and its original insertion IDs. Zero confirmed-free or physical-occupancy claims. |
| Ray prefix, probability, current occupancy, free and conflict queries | All explicitly unsupported, without losing existing support. An unknown operation also refuses. |
| Exact stamps and two positive revisits | Existing rational and shifted-stamp fixtures pass. No original cell or insertion ID disappears. |
| Contradictory revisit, floor or trajectory-only update, and missing or stale source evidence | No change to a valid earlier revision or its support. A known source-history loss still invalidates the projection. |
| Reset, untracked import and partial write | Old or foreign projection refused. Fresh empty owner has zero support and every in-view cell unknown. Unknown history remains unavailable. |
| Caller-supplied altered aggregate, altered masks with a matching aggregate, and stale revision | All refused by the navigation preview. A valid projection reports zero reachable cells, no route and no frontiers. |
| Eleven archived #14 clear, occupied, occluded and outside-class camera cases | Verify saved hashes and acquire fresh owned captures from the archived XML and assets. Compare depth bytes against the archive. Only the previously qualified baseline can append surface support. Saved arrays/metadata alone and all modified configurations refuse insertion. All cases produce zero free cells, zero reachable cells, zero frontiers and no route. The archived occluded and outside-class pairs retain their depth equivalences. |

Record raw outcomes, revisions and timings in a fresh local directory. Use
classic MuJoCo 3.6.0, the historical E29 OpenCV and NumPy versions, and CPU
raster and comparisons. Record projection and preview time separately so the
cost of verifying masks is visible. These stationary unit fixtures use no
exploration episodes. Wider production mapping, dynamic conflict resolution,
first-return evidence and live motion remain under #19, #14, #12 and #13.

## Measured camera replay

Frozen protocol `b2750c2ffb2ec035c035bd30549cb9adb86a5182`. The replay ran at
`a89b978bbc269a491a779a978dbf42b3e33a1a81` and finished December 5, 2026 at
18:15:46 Eastern. It took **28.53 s** on MuJoCo 3.6.0, OpenCV 5.0.0 and
NumPy 2.4.3. The camera captures were at simulation time zero with zero
physics steps.

| Replay check | Measured outcome |
| --- | --- |
| Source integrity and image reproduction | All 42 source artifact hashes matched. All 11 fresh captures reproduced archived RGB and depth byte for byte with matching configuration IDs and distinct capture IDs. |
| Archived evidence at the update boundary | All 22 insertion attempts using archived arrays or metadata refused. |
| Fresh owned updates | Only the qualified baseline committed. It produced 1,550 surface-support cells and 63,986 unknown cells in revision 1. Each of the other 10 maps remained at revision 0 with 65,536 unknown cells. |
| Ambiguous camera evidence | The occluded empty/occupied pair remained indistinguishable in depth. Both out-of-class captures still matched the clear baseline in depth. |
| Map-to-planner result | All 11 had zero free cells, zero reachable cells and zero frontiers. No route was produced. |

The admitted baseline's projection took **1.771 s**. The preview took
**1.627 s**, including owner-read checks, reprojection and navigation
consumers. These are single measured offline calls. The preview performs a
second projection to compare the supplied view against the owned samples.
No production performance or real-time claim follows from these timings.

The independently checked result is local under
`outputs/exploration-planning/independent-evidence-14/categorical-map-replay-01/`.
The report SHA-256 is
`995ef1b6259303f24310a1d3869b42c2eca88988b18ae65d6edbf833605656e4`.
To reproduce, set `ARGUS_CATEGORICAL_MAP_ARCHIVE` to the original
`restricted-depth-screen-02` directory and
`ARGUS_CATEGORICAL_MAP_ARTIFACTS` to a fresh directory, then run
`python -m pytest -q tests/slam/test_categorical_map_camera_replay.py`
with the historical OpenCV package on `PYTHONPATH`.

## Regressions and remaining scope

The **265-test** regression selection passed in **128.24 s** at the replay
revision. It covered supported, unknown, outside and unsupported cell
queries; unchanged rational support masks; replayed and shifted stamps;
refused negative, floor, trajectory, missing and expired updates; reset,
invalidated history and partial writes; and aggregate and per-insertion
mask substitution. The selection exercised the existing source preflight,
retained history, voxel builder, floor, frontier, path planner, pose
history and simulator scene-prior tests. The provenance check passed for
85 components, 599 files and 59 primary sources. All **16** provenance
checker tests passed.

The production exploration grid, its motion gates and the evaluator geometry
and denominator retain their existing contracts. This contribution covers
the retained offline path. #14 and #12 still need to establish usable
free-space and placement evidence. #13 owns the history and motion
composition needed before production integration. #19 remains open for
those consumers and any future supported negative or dynamic map updates.
