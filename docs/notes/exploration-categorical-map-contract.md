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
