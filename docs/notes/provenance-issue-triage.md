# Algorithm provenance review: issue triage and publication

November 30, 2026. Source/reproduction baseline:
`91d44eff554b680fc3ccbfe95918f3c067e97774`, verified to match the GitHub
default branch before issue publication. This work documents findings; it does
not implement the proposed corrections or change navigation permission.

## Duplicate check and existing ownership

Read the 14 existing open/closed issue records, checked their 60 comments for
related scope, and inspected native parent/subissue relationships before
creating issues. Existing ownership remains:

| Work already covered | Existing record |
| --- | --- |
| Pose/map uncertainty integration and useful-motion gate | [#9](https://github.com/ThePyProgrammer/argus/issues/9) |
| Low-feature preservation and floor ambiguity | [#10](https://github.com/ThePyProgrammer/argus/issues/10) |
| Sustained/repeated exploration and allocator-readiness campaign | [#11](https://github.com/ThePyProgrammer/argus/issues/11) |
| Operational absolute pose/sensor evidence provider | [#12](https://github.com/ThePyProgrammer/argus/issues/12) |
| Historical-map, body and future-motion uncertainty propagation | [#13](https://github.com/ThePyProgrammer/argus/issues/13) |
| Independent source/calibration/domain evidence and conditional-proof review prerequisites | [#14](https://github.com/ThePyProgrammer/argus/issues/14) and its existing field-note comments |

Closed #2/#4/#8 retain their original validated gait, guard and route/recovery
scope. No issue was reopened or closed. A simplified controller's difference
from a complete published method does not invalidate those historical results.

## New issues

Parent: [#15 — Algorithm provenance: resolve reproduced defects and method-fidelity gaps](https://github.com/ThePyProgrammer/argus/issues/15).

| Native child | Scope | Evidence class |
| --- | --- | --- |
| [#16 — Geometry-based Voronoi soft costs and non-wrapping borders](https://github.com/ThePyProgrammer/argus/issues/16) | Correct label-dependent propagation and false opposite-edge neighbors; preserve hard inflation | Reproduced offline defect |
| [#17 — Admissible partial tracker assignment](https://github.com/ThePyProgrammer/argus/issues/17) | Include distance feasibility and unmatched choices in assignment; preserve lifecycle/metadata | Reproduced offline defect |
| [#18 — Persistent fused identities and observation-based expiry](https://github.com/ThePyProgrammer/argus/issues/18) | Update one entity across observations; separate capture freshness from polling time | Reproduced duplicate-identity defect; additional freshness cases require tests |
| [#19 — Explicit occupied/free/unknown map update contract](https://github.com/ThePyProgrammer/argus/issues/19) | Choose and implement a justified categorical or probabilistic information model and consumer semantics | Missing-capability/design decision, not a demonstrated collision |
| [#20 — Shared-frame union versus estimated-pose registration](https://github.com/ThePyProgrammer/argus/issues/20) | Separate contracts/frame checks; validate a selected existing native registration alternative and graph-edge provenance | Code-observed limitation and unvalidated integration, not a proven team-speedup fix |
| [#21 — Accurate public method names/capabilities](https://github.com/ThePyProgrammer/argus/issues/21) | Seven method-fidelity decisions, compatible identifiers/presets and truthful runtime metadata | Source-verified naming/fidelity gap |

Each saved issue includes the four AGENTS.md sections, relevant code/functions,
labeled current excerpts/pseudocode, ordered implementation steps, assumptions,
dependencies, measurable unchecked completion criteria and explicit exclusions.
Every child links #15 and explains its contribution to the parent in everyday
language. Proposed approaches are not represented as validated fixes. #19/#20
require functional conformance work; completing naming changes alone cannot
close them. #21 does not require wholesale reproduction of every research paper.

## Offline reproduction evidence

Executed only deterministic numerical/data-association examples using Python
3.12.16, NumPy 2.4.3 and SciPy 1.17.1. No simulator was stepped.

| Fixture | Actual baseline result |
| --- | --- |
| `_voronoi_distance`: 7-by-9 grid, obstacles at `(1,1)` and `(5,7)`, 0.10 m/cell; swap only component labels | 22 distance-field cells change; maximum difference 0.10 m; opposite-border midrow distances both 0.0 m |
| Real `ByteTrackTracker`, 0.50 m gate; old centers `(0,0)`, `(0.4,0)` m, new centers `(0,0.1)`, `(-0.05,sqrt(0.1575))` m, same class/score | IDs `[0,1]` become `[0,2]`; feasible off-diagonal distances 0.41231056256/0.4 m could preserve `[1,0]` under maximum-admissible-cardinality matching |
| Real fuser plus semantic store, same robot/chair track 7, polls at 0/0.1 s, TTL 10 s | Fused IDs `[0,1]`; two semantic entries remain active at 0.1 s |

These counterexamples demonstrate local behaviors, not their live failure
frequency, coverage cost or collision consequences. The tracker solver correctly
solves the *unconstrained* objective it is given; the missing admissibility and
partial-matching objective belongs to Argus. The fusion fixture repeats one
observation and does not establish a complete stale-data failure distribution.

Local-only artifacts, not uploaded GitHub attachments:
`outputs/provenance-issues-20261130-01/` contains the complete reproduction
script/output and LF-normalized source hashes; before-publication issues,
comments and relationships; the reviewed draft bodies; request journal;
published-body snapshots; and `publication-verification.json`. No credentials
are stored in these artifacts.

## Saved-record and repository verification

Read every new issue back from GitHub and verified exact body/title, required
sections, unchecked criteria, open state and parent explanation. Read native
relationships back: #15 has exactly children #16 through #21; each child reports
#15 as parent. The original 14 issue bodies, titles and open/closed states were
verified unchanged. All new issues and the parent remain open; no algorithmic
acceptance criterion has been declared complete.

Provenance checker unit tests: **16 passed in 0.243 s** during documentation
work. The initial provenance check found generated pages stale relative to the
catalogue; regeneration restored consistency without acknowledging changed
runtime code. Other ongoing renderer/provenance edits in the shared workspace
belong to separate work and are not staged as issue-triage implementation.

No fresh live exploration, native-backend build, detector download or broad
robotics regression campaign was performed. There is no new live duration,
coverage/contact/fall result or video, and no missing export from this task.
Future live attempts remain subject to `scripts/validate_exploration.py`, new
output directories, preserved failures and verified recorded-coverage videos.
