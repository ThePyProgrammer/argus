# Where Argus's methods come from

Argus combines established techniques, external research software, custom
heuristics, and experimental mathematical derivations. **The assembled system
has not been shown to inherit the guarantees or performance of its individual
papers.** Some components closely implement a standard primitive; others merely
share a motivation with a paper. This guide makes those distinctions inspectable.

Think of a robot making a drawing while walking. It needs to know what the camera
saw, where the camera was, which parts of the drawing are clear, where to go next,
and how to stop. A good rule for choosing a destination cannot fix a drawing put
in the wrong place. A paper about that rule does not validate the drawing, the
walking controller, or their connection.

This audit was assembled on November 30, 2026. The exact baseline revision is
stored in [catalogue.json](catalogue.json); file-level review receipts and hashes
are in [inventory.json](inventory.json). Concurrent development advanced the
branch during this audit, so use those receipts rather than assuming an earlier
chat observation describes every later revision. A receipt records **traceability
review of the captured file content**, not an independent scientific review or a
passing experiment. Newly added provenance tooling is captured as working-tree
content against that baseline, before its implementation commit.

## Finding an answer

| Your question | Start here |
| --- | --- |
| What should I read first? | [Reading path](reading-path.md) |
| What does each implemented method actually do? | [Component catalogue](catalogue.md) |
| Which paper, book, standard, model or software project? | [55 primary sources and reading notes](sources.md) |
| Which file/function implements it? | [Complete file and Python symbol index](code-index.md) |
| Which pieces fit together, and where does evidence break? | [Composition and gaps](composition-and-gaps.md) |
| What must change when we edit an algorithm? | [Maintenance workflow](#keeping-the-provenance-current) |

The catalogue has 76 component records, including engineering and verification
groups. These counts do **not** represent independently validated research algorithms.
Every in-scope file has one explicit owner, including interface glue, UI code,
tests, scenes, model XML, presets and dependency locks. Individual method records
include implementation entrypoints, source relationships, assumptions,
differences, existing evidence and missing evidence. Conceptual dependencies
connect the records; they are not a complete Python import graph.

## What the labels mean

| Basis | Meaning |
| --- | --- |
| `upstream` | Argus invokes external software/model machinery; its wrapper still needs validation. |
| `standard` | Recognizable mathematical primitive implemented locally, such as pinhole projection. |
| `adaptation` | Established method family with meaningful local modifications. |
| `project` | Authored heuristic, state machine, measurement rule or integration policy. A related paper may be background only. |
| `conditional` | A mathematical enclosure/derivation under explicitly supplied premises. It does not establish those premises for the real input source. |
| `engineering` | Configuration, transport, interfaces, display, tests or other support code; no research paper is needed to justify every software edit. |
| `placeholder` | A named method family without an implemented algorithm. Unavailable locomotion families are also identified inside their registry record. |

Runtime labels distinguish the configured exploration path, optional alternatives,
offline diagnostics, prototypes and infrastructure. An `exploration` label means
the code is wired into that path; **it does not mean that the path can currently
execute useful motion**.

Source relationships are deliberately more precise than a bibliography:

- **upstream:** the external implementation/model actually called;
- **implements:** a recognizable method or primitive used locally;
- **adapts:** an established technique with specified differences;
- **background:** useful mathematics or motivation, without a faithful implementation claim;
- **contrast:** a source that explains what the implementation does *not* contain.

Publication status is separate. A journal/conference paper, technical report,
textbook, specification, official manual and model card are different kinds of
evidence. An arXiv posting alone does not demonstrate peer review. The source
records state what was checked and when, including access limitations. These
are targeted primary-source comparisons, not full reproductions or a systematic
literature review. Connections assigned retrospectively are labeled as such;
historical authorship is not inferred from mathematical similarity.

## Names that need care

| Repository name/claim | Actual implemented behavior |
| --- | --- |
| `OctoMapBuilder` | Open3D occupied-voxel accumulation; no probabilistic OctoMap octree or sensor-ray clearing. [Details](catalogue.md#voxels) |
| `icp_union` | World-frame voxel union; no inter-robot ICP or pose correction. [Details](catalogue.md#union-merge) |
| `ByteTrackTracker` | Class-gated 3D last-center assignment and expiry; lacks the published ByteTrack association stages/motion model. [Details](catalogue.md#object-tracking) |
| Pure pursuit | Lookahead selection with proportional heading control; different from Coulter's curvature law. [Details](catalogue.md#waypoint-control) |
| Raibert-style trot | Authored joint waveforms, not the complete balance/foot-placement controller. [Details](catalogue.md#analytical-gait) |
| Voronoi costmap | Exact obstacle distance plus approximate label-propagation gradient; not an exact generalized Voronoi graph. [Details](catalogue.md#costmap) |
| `svopro` | DSO subprocess harness, not SVO Pro. [Details](catalogue.md#dso-backend) |
| RT-DETRv2-S label | Actual pinned model repository is `PekingU/rtdetr_v2_r18vd`. [Details](catalogue.md#rtdetr-detection) |
| `BoxeR` in Argus | Meta's 2026 **Boxer: Robust Lifting of Open-World 2D Bounding Boxes to 3D**, not the unrelated CVPR 2022 BoxeR paper. [Actual authors' project](https://facebookresearch.github.io/boxer/) |
| `BeliefGraph` | Deterministic evidence/claim store, not probabilistic inference or a SLAM factor graph. [Details](catalogue.md#belief-graph) |
| Skill learning | Authored proposals and weighted scoring; no training algorithm implemented. Disabled in the exploration benchmark. [Details](catalogue.md#skill-selection) |
| Certified/bounded pose output | Conditional experimental enclosure is different from operational absolute-pose/sensor/map evidence. Current production provider reports unavailable. [Details](catalogue.md#metric-evidence) |

These are documentation findings, not behavior changes. This work does not rename
public interfaces, change algorithms, narrow acceptance criteria or clear issues.

## Which map is which?

A **pose** is position plus orientation. A **point cloud** is a set of measured
surface samples. A **voxel** is a small 3D cube. An **enclosure** is a set intended
to contain every possibility allowed by declared assumptions; it is not another
way to say a fitted point estimate is accurate.

| Representation | Contents / purpose | Principal owner |
| --- | --- | --- |
| Sensor capture | RGB, axial depth, capture time, nominal camera/mount and simulator truth fields | [Sensor bridge](catalogue.md#simulation) |
| Local surface cloud | Camera-relative samples for matching against the accepted reference | [Surface ICP](catalogue.md#surface-icp) |
| Estimated pose history | Composed estimated camera transforms, initially seeded from simulator truth | [Pose chain](catalogue.md#pose-chain) |
| Accumulated colored global cloud | Accepted scans placed using estimated poses; display/reconstruction branch | [Pose chain](catalogue.md#pose-chain) |
| Navigation obstacle voxels | Non-floor scan samples in occupied cubes; separate from global cloud | [Voxel accumulator](catalogue.md#voxels) |
| Observed floor / trajectory history | Free-space support assumptions in estimated map coordinates | [Planning grid](catalogue.md#planning-grid) |
| 2D occupancy grid | Free, occupied, unknown XY cells | [Planning grid](catalogue.md#planning-grid) |
| Costmap and planned path | Inflated obstacles, soft costs and searched/smoothed route | [Costmap](catalogue.md#costmap), [A*](catalogue.md#astar-planner) |
| Merged team voxels | Union output; no baseline feedback into individual planning maps | [Union merge](catalogue.md#union-merge) |
| Optional optimized pose graph | Trajectory nodes/constraints and corrected outputs for optional merger | [Open3D PGO](catalogue.md#pgo-open3d), [iSAM2](catalogue.md#pgo-gtsam) |
| Conditional pose-box/disk sets | Feasible-set outer approximations under supplied measurement/domain assumptions | [Pose enclosure](catalogue.md#pose-enclosure), [radial methods](catalogue.md#radial-enclosure) |
| Conditional visibility set | Possible first depths and open axial prefix under a hypothetical complete occupancy cover | [Visibility enclosure](catalogue.md#visibility-enclosure) |
| Detection/semantic objects | Fitted/inferred 3D boxes, IDs and TTL display persistence | [Lifting](catalogue.md#cluster-lifting), [semantic fusion](catalogue.md#semantic-fusion) |
| Claim graph | Prototype entities, timed claims, evidence links and conflicts | [Belief graph](catalogue.md#belief-graph) |
| Mesh | Reconstructed display surface; may extrapolate over unseen space | [Poisson](catalogue.md#mesh) |
| Evaluation reference / visibility masks | Fixed eligible floor denominator and depth-supported observations using truth | [Coverage scoring](catalogue.md#coverage-reference) |
| Replay archive | Raw scans, masks, estimated/truth poses and checksums for diagnosis | [Replay](catalogue.md#pose-map-replay) |

The current absolute-evidence gate can block navigation-map admission while
relative odometry still produces diagnostic poses/clouds. A displayed cloud is
therefore not evidence that a map has been authorized for planning.

## Keeping the provenance current

Run from the repository root using Python 3.12 (no robotics dependencies needed):

```text
python scripts/check_provenance.py --check
python -m unittest tests.test_provenance -v
```

On this Windows workspace the project interpreter is
`.venv/Scripts/python.exe`; use it in place of `python` if the system interpreter
is outside the repository's supported versions. `make check-provenance` runs
both commands. A read-only GitHub Actions workflow is included for pushes and
pull requests; its hosted execution has not been observed in this local task.
Branch-protection requirements are not changed.

To inspect a file:

```text
python scripts/check_provenance.py --file src/slam/visibility_enclosure.py
```

When editing an algorithm:

1. Find its record in [catalogue.json](catalogue.json). For a new file, assign an
   explicit owner; add a component when its algorithm, premises or evidence differ.
2. Review the real implementation and relevant primary source. State exactly
   which step is implemented, adapted, merely related or contradicted by the
   name. Keep original heuristics labeled as original; do not add a decorative
   paper citation to disguise missing evidence.
3. Update the summary, source relationship, differences, assumptions, wiring,
   conceptual inputs and gaps. Review downstream consumers whose assumptions may
   have changed. Add meaningful test/evidence links and record actual results
   separately. Preserve revision-specific historical failures and successes.
4. After reviewing the diff, explicitly record the reviewed component(s):

   ```text
   git rev-parse HEAD
   python scripts/check_provenance.py --record-review visibility-enclosure --reviewed-revision FULL_40_CHARACTER_COMMIT --render
   ```

   Replace the revision placeholder with the actual full Git commit. The tool
   records **current working-tree bytes** with that review context; it does not
   assert the file was already committed there. Repeat `--record-review ID` for
   every affected component in one call, including verification/configuration
   groups if their files changed. Deleted/moved files need owner-list updates.
5. Run `--check` and the checker unit tests, then commit the source/evidence and
   provenance changes in small logical commits. Follow the existing live
   validation/video rules if behavior requires a new live attempt.

`--render` only regenerates documentation after the inventory passes. It cannot
acknowledge stale source automatically. New files, changed source bytes, deleted
files, owner changes, broken Python entrypoints/evidence/source IDs, dependency
cycles and stale generated pages make the check fail. CRLF/LF checkout changes
are normalized; all other bytes, including comments, remain review-sensitive.
This is a review reminder, not a machine judge of paper fidelity. A human can
still make an incorrect claim or acknowledge an inadequate review.

## Audit coverage and exclusions

The scanner inventories text source in `src`, `backend`, `scripts`, `extern`,
`frontend/src`, `tests`, selected scene/model/preset roots, workflows and explicit
root dependency/build files. The exact roots/extensions are in
[`check_provenance.py`](../../scripts/check_provenance.py). Saved owner lists are
explicit; they are not directory wildcards that absorb future files unnoticed.
The Python index covers top-level functions, classes and methods, not nested
local functions. Other languages and configurations receive whole-file coverage.

This is comprehensive file coverage **within that declared scope**, with a
method-family review of algorithm-bearing code. It is not a formal verification
of every line or a proof that every helper has been assigned ideal granularity.
Vendored meshes, binary weights, ignored external environments and third-party
library internals are not fully audited. Git history preserves past edits; this
catalogue captures the reviewed current content and selected lineage, rather
than reconstructing a paper justification for every historical commit.

No fresh live exploration attempt is needed for this documentation/tooling
change. It supplies no new video, coverage, contact, duration, performance or
hardware result. Existing evidence links are carefully distinguished from
validation performed for this change in [validation.md](validation.md).
