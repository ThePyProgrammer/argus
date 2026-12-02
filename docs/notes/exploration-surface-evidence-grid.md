# Retained surface evidence grid (E32 / #19, #13)

Follow-up: [E33 existing-camera free-space audit](exploration-free-space-source-audit.md)
tests actual clip/sample/representation blind-region mechanisms and preserves
closed source admission. It identifies the additional region/collision evidence
needed before this surface/unknown grid can acquire any supported free producer.

## Frozen decision and completion criteria

December 2, 2026. Start `a10f26b6e4bba1935bf4238770055fa681d1814d`; clean tree verified. Read AGENTS.md, the evidence/validation/source-to-map/retained-history notes and current #9/#12/#13/#14/#19/#21. E31 reduced payloads but left actual empirical observations disconnected from the map/frontier/planner information contract. Close that integration gap before introducing another sensor-bound refinement.

Select a deliberately restricted **categorical retained surface-support cover**, not a probabilistic inverse sensor model. Each admitted E29 sample supports a possible location of a sensing-surface witness at its original capture time. Its uncertainty neighbourhood is not a solid occupied ball. Raster cells intersecting a conservative outer box of that neighbourhood carry `surface_support`; others carry `unknown`. Neither state certifies present physical occupancy or collision clearance. **This version has no producer of supported free cells.** Missing surfaces, floor labels, trajectory presence, apparent visibility, unsupported free assertions and sensing/collision differences cannot create free space.

This partial selection does not replace #19's full original completion criteria. It supplies a working typed projection and constrained consumer adapter, not useful navigation or a complete occupied/free/unknown update model. #13 keeps temporal persistence, map/body/floor/trajectory/import/reintegration and future-motion ownership. All certified/current-world/body/collision/motion bounds remain unavailable. Nominal seed remains uncertified; simulator truth stays diagnostic-only.

### Implementation contract fixed before outcomes

1. Add a map-owned verified read transaction over immutable matching data/ledger records. Hold the map lock through projection; refuse reentrant insertions/reads, and check unchanged map/ledger/batch identity and known status before publishing a candidate. Exhaust storage integrity checks. Detected corruption makes history unavailable; an ordinary projection error must not poison otherwise unchanged history. A concurrent writer waits; same-thread invalidation discards the candidate. No snapshot/import dictionary can masquerade as owned history.
2. Add an immutable grid specification: explicit map frame, XY origin/metre resolution, integer width/height and closed Z slab. Numerical raster domain: resolution `[2^-10,1]` m; dimensions `1..256` each; finite grid boundaries/origin/Z and sample coordinates/radii within +/-1024 m (radii nonnegative). These are computational limits, not new camera applicability. Refuse unsupported values rather than clamp them into cells. Preserve all original data in the store; out-of-view samples are excluded only from this explicitly bounded projection.
3. For each sample `(x,y,z,r)`, intersect its outward-rounded `[z-r,z+r]` with the slab. Raster an outward-rounded XY box `[x-r,x+r] x [y-r,y+r]`, including cells touching its boundary, then clip to the finite view. Use bounded source chunks and a per-observation 2D difference accumulator; never select only the sample-centre cell or shrink a support radius. The box is an outer cover, not a sphere-intersection or filled-volume claim. Floating arithmetic is conditional on ordinary float64 behaviour, not a new certified geometric proof.
4. Retain a separate immutable cell mask for every original insertion and the complete original entry. Union masks without averaging/cancelling common bias, deleting old cells or replacing old stamps on a revisit. Repeated or displaced positive past observations coexist; without negative/empty-space evidence they are not contradictory measurements of a persistent world. Unsupported free/trajectory/floor/downsample/collision operations refuse through existing admission. Invalidated/imported/lost-rank/frame/lineage/partial histories cannot project. Cell queries distinguish unobserved, surface support, outside view and unavailable context; never promote unknown to free.
5. Add an explicit offline frontier/planner adapter. A compatibility grid may encode surface-support cells as `CELL_OCCUPIED` **only as conservative policy blockers**, unknown elsewhere, never `CELL_FREE`; expose that distinction in capabilities/results. Use the real FrontierDetector and a PathPlanner with `allow_unknown=False`, preserve clearance defaults, and require the current map UUID/frame/revision/known status. Old or foreign views refuse. Return an explicit unavailable result with zero free/reachable/frontier cells and no route; no production registration or motion permit. Do not return a bare compatibility grid as evidence of collision occupancy. Existing legacy floor/trajectory/default map/controller behaviour remains unchanged.

### Frozen meaningful verification

- Independent small rational fixtures compare every grid cell against exact `Fraction` closed-box intersections: zero/positive radii, exact/adjacent floating boundaries, negative coordinates, grid/slab edges and samples outside the view. **No exact candidate cell may be omitted.** Additional outer-cover cells are allowed and labelled conservative. Synthetic premises remain distinguishable from actual source evidence.
- Counterexamples: a return on a back surface with a nearer possible occluder cannot clear its prefix/behind region; sensing meshes versus collision protrusions cannot grant collision cells; floor/trajectory/unsupported free requests preserve stored data and masks. Repeated/displaced past observations retain both stamp sets and monotone union. Missing/stale/frame-incompatible input and unknown/imported/reset/rank/lineage/partial/corrupt histories refuse. Test immutable views and real map-read concurrency/reentrancy/invalidation/exception ordering.
- Exercise actual existing FrontierDetector/PathPlanner on projected views, including unknown start/goal and start==goal, and stale/foreign/mutated compatibility-view controls. No free cells, false frontier, reachable unknown cell or route may appear. Show why the default planner's unknown traversal must be explicitly disabled; do not change its global default.
- Fresh unit-render integration repeats **one already-qualified development four-stage MuJoCo Go2/ICP/E29 sequence**. Project after each actual insertion with origin `(-16,-16)` m, resolution `.125` m, `256x256`, closed Z `[0,2]` m. Each view must have >=1 support and >=1 unknown cell, exact original stamps/point counts/digests, no removed old support and no free cells; each consumer result must be unavailable with zero frontiers/reachable cells/no route. Independently check all actual sample boxes against masks and preserve all source/point/sample/grid/consumer artifacts, counts/timing/finish/refusal outcomes. No source/calibration tuning, new reserved qualification or live exploration trial.
- Run affected source/history/map/frontier/planner/clearance tests and required provenance checks. Assign new files explicitly, review actual dependencies, make small commits and publish/read back scoped #19/#21 notes coordinated with #12/#13/#14/#9. Keep original issue bodies/checklists and open states unless their full criteria are actually supported. No issue closes from an all-stop projection.

## Implemented contribution and measured results

Criteria commit `a3036b92c441606e3aa926e07a6f984f4149b335`; implementation/actual validation revision `63291869c71c62502caf69ff1e245edb5bf8213a`. Commits are local/unpushed. This is a concrete #19/#13 observation-to-grid/consumer handoff, not completed operational mapping.

### Explain it to me like I'm 10: before and after

A camera return tells us about a surface near a measured point. The new grid marks where that old observation could belong and keeps the original capture's uncertainty attached. It does not colour the space in front green just because the camera returned a farther point. The planner now receives this restricted information through an explicit adapter and reports why it cannot choose a route from it.

| Ordered event | Before E32 | After E32 |
| --- | --- | --- |
| 1. Read retained observations | Immutable batches/ledger existed separately from a grid consumer | **One complete verified read transaction**, with write exclusion and postchecks |
| 2. Represent uncertainty | Stored per-point radii, no grid support-transfer rule | **Conservative closed-box cover of each original neighbourhood** |
| 3. Revisit | No empirical grid/stamp contract | **Per-capture masks and original ledger entries retained; union without erasing old support** |
| 4. Label absent/occluded space | Legacy grid had separate floor/trajectory heuristics | **New explicit grid leaves it unknown; no supported free-cell producer** |
| 5. Ask real consumers | No adapter from this empirical history | **Run frontier detection and strict-unknown A*; return explicit unavailable reasons, no route** |
| 6. Execute exploration | Existing source/history/body/collision/future-motion blockers | Same blockers; no production registration or motion permission |

### What the evidence establishes

| Claim | E32 result / owner |
| --- | --- |
| Proximity to a sensing surface | Inherited conditional empirical sample support, retained in the original estimated world frame at its capture time |
| Candidate grid location | Outward closed XY box cover of the sample neighbourhood, restricted to the explicit closed Z slab and bounded view |
| First-visible surface | Unavailable; a sample on a back wall cannot exclude a nearer occluder |
| Observed empty space | Unavailable; no ray, missing sample, floor label or trajectory creates a supported free cell |
| Filled/persistent physical occupancy | Unavailable; candidate cells are not solid balls/voxels or a persistence proof |
| Physical collision clearance | Unavailable; visual/sensing and collision representations can differ |
| Historical/current body/future motion | Original observation records retained; complete current-world/body/temporal/stopping composition remains #13 |

No sensor or pose bound is strengthened. This is the transfer of existing scoped support into a consumer-readable representation. Grid arithmetic is a local conditional derivation on represented float64 inputs; rational boundary fixtures are conformance evidence, not independent scientific review or an all-domain source certificate.

### Code changes (TL;DR) and implementable fields

`EmpiricalSurfaceMap.read_retained_observations` in `src/slam/empirical_surface_history.py` holds the map lock, verifies data/ledger count/identity/digests before a callback, refuses nested reads/insertions, verifies complete integrity again and checks unchanged known state before publishing its candidate. A concurrent writer waits. Reentrant invalidation discards output. Ordinary callback errors preserve otherwise unchanged history; detected corruption latches unavailable. Past-observation reads do not require a current camera receipt and do not re-label old records fresh.

`src/slam/surface_evidence_grid.py` supplies immutable `SurfaceGridSpec`, `SurfaceObservationMask`, `RetainedSurfaceGrid` and `project_surface_history`. The specification names the exact map frame, metre origin/resolution, integer dimensions and closed metre Z limits. Each mask keeps the complete original `SurfaceHistoryEntry`: map/insertion/revision, source/capture/acquisition/localization/frame/clock/writer identities, original pixel/point/sample digests, provider/policy/report/stage, both poses, uncertified seed provenance, point count and original metre/radian allowances. Projection adds total/intersecting sample counts and mask SHA-256. It preserves the store's full samples and reports the explicitly bounded projection domain rather than silently reclassifying out-of-view samples.

Each sample's outward-rounded box uses its own radius. Closed boundary touches are included; prefix sums of per-sample candidate rectangles create one immutable mask per original insertion. Union never replaces earlier masks/stamps or reduces an old allowance. Displaced positive observations at different times coexist because neither includes negative or persistence evidence. The view's read-only uint8 states are `unknown=0` or `surface_support=1`; cell queries retain contributing insertion IDs and deny confirmed occupied/free claims. Outside-view queries are explicit. Unsupported history/frame inputs raise `SurfaceHistoryUnavailable` before publishing a view; a standalone prior view remains a snapshot of its stated past revision, not a current map certificate.

`src/exploration/surface_navigation_preview.py` constructs a private compatibility grid: support cells become conservative policy blockers using the old `CELL_OCCUPIED` code, others `CELL_UNKNOWN`. This does not claim physical collision occupancy. It calls the actual `FrontierDetector` and `PathPlanner(allow_unknown=False)` with unchanged clearance defaults. Map UUID/frame/revision/entry mismatches, unavailable history, invalid codes or a consumer that produces reachability/routes despite no free evidence refuse explicitly. The adapter returns JSON-native `status='unavailable'`, reasons, blocker/frontier/reachable/free counts and `candidate_route=None`. It returns no mutable bare compatibility grid and grants no motion permit. The default planner's permissive unknown traversal remains unchanged elsewhere.

Representative actual API, after genuine source-bound insertion:

```python
spec = SurfaceGridSpec(surface.map_frame_id, (-16., -16.), .125,
                       256, 256, 0., 2.)
view = project_surface_history(surface, spec, expected_map_id=surface.map_id)
result = surface_navigation_preview(surface, view,
    start_world=[-4., -2.], goal_world=[-3., -2.])
```

`result` is unavailable because supported free space, scene persistence and collision representation evidence are absent. Views from older revisions or another map cannot supply current consumer context. There is no fallback to legacy floor/trajectory frees.

### Meaningful boundary and transaction tests

**97 focused grid/history/compressed-history checks pass in 63.98 s**, including 46 new E32 cases. An independent exact-`Fraction` oracle compares every cell against closed-box intersections for represented positive/zero radii, decimal/binary resolutions, negative/exact/next-float coordinates, slab/grid boundaries and out-of-view samples. No exact candidate is omitted; conservative extras are permitted, not presented as exact sphere coverage. A back-wall/nearer-occluder and sensing-versus-collision-protrusion fixture leaves unsupported prefix/behind space unknown.

Controls preserve old masks/stamps under repeated bias and unsupported free/floor/trajectory/collision/downsample requests; distinguish empty owned maps from unknown imported/invalidated/rank-lost/partial histories; verify immutable arrays and finite computational-domain refusal; block reentrant insert/read and concurrent writers; discard invalidated candidates; preserve history after an ordinary read error; and detect corrupted compressed data even when the callback would read nothing. Actual existing consumer tests include unknown start/goal and start==goal, default unknown-route versus the strict local policy, stale/foreign views, invalid codes and an injected falsely free compatibility grid. Every adapter result remains unavailable with no route. Synthetic source/geometry premises are explicitly labelled and are not source calibration evidence.

### Actual Go2 source-to-grid-to-consumer evidence

The fresh unit-render test repeats the already-qualified development source/ICP/E29 four-stage sequence, without tuning the source, solver, radii or raster criteria. **All 4 insertions / 9,407,953 samples** retain exact original bytes and entry identities; every projected prefix/mask persists.

| Stage | Cumulative samples | Surface-support cells | Unknown cells | Free / frontier / reachable cells | Route |
| --- | ---: | ---: | ---: | --- | --- |
| 0 | 2,348,375 | 1,550 | 63,986 | 0 / 0 / 0 | None |
| 1 | 4,696,888 | 1,552 | 63,984 | 0 / 0 / 0 | None |
| 2 | 7,047,289 | 1,555 | 63,981 | 0 / 0 / 0 | None |
| 3 | 9,407,953 | 1,567 | 63,969 | 0 / 0 / 0 | None |

The fixed origin `(-16,-16)` m, `.125` m resolution, `256x256`, closed Z `[0,2]` m view passes the frozen support/unknown/non-erasure/stamp and no-free/no-route criteria at every stage. Direct per-sample cell-box checking exercises **23,678,787** actual sample/candidate-cell overlaps independently of the difference accumulator. Independent archive reconstruction produces the same complete per-observation masks, with **zero extra outer-cover cells on these actual cases**; this does not promise exact sphere coverage or zero extras for arbitrary inputs.

Eight expected controls pass: four genuine-packet free requests refuse without changing history, three older views refuse after new insertions, and the final untracked-history invalidation denies consumer reuse. No failed control is erased or treated as successful motion.

The reporting test passes in **88.38 s**, measured capture/processing/insertion/projection/consumer/check/archive loop **83.067070 s**, finishing `2026-12-02T19:24:32.372540+00:00` (**December 2, 14:24:32 Eastern**). Acquisition .265--.504 s; owned processing 1.369--1.552 s; insertion .639--.686 s; full-prefix projection 1.333--5.847 s; consumer including complete verified reads .162--.657 s; archiving 10.450--14.219 s. These are measured offline wall costs, not deadlines or useful-navigation performance. They include repeated complete retained-history verification. Camera/source age and all production criteria remain unchanged.

All **17** XML/capture/point/sample/grid archive hashes verify. Independent world-coordinate/radius recomputation matches every original sample byte and logical digest; pixel/point/sample/writer/configuration data match E31, its E30 comparison and verified E29 source data. All original mask hashes/unions/stamps verify. **25 protected source/reference/provider/rank/legacy map/floor/guard/frontier/planner/costmap files** remain unchanged from the E31 baseline. No simulator truth is read for runtime correction, no seed is certified and no source domain is broadened.

Final broader regression: **783 affected source/provider/history/grid/consumer checks pass in 154.07 s**, with one unchanged long Go2 calibration campaign deselected. **75 existing map/floor/frontier/planner/clearance checks pass in 16.00 s**. The actual four-stage handoff runs separately as reported above. Provenance passes **80 components / 583 files / 56 primary sources**, with all **16 checker tests in .234 s**. The four new code/test files are explicitly assigned to `retained-surface-grid`; the changed owned read transaction is reviewed under `empirical-surface-history`. No new paper-derived method or peer review is claimed. No software validation failure occurred in this stage.

Local-only evidence: `outputs/exploration-planning/independent-evidence-14/surface-evidence-grid-01/`, with `actual-handoff-01/report.json`, 17 source/output archives, focused/broad/mapping/provenance logs, `verification-01.json` and issue publication/readback records. These are unit-test render/physics fixtures. No exploration loop/navigation execution or live validation occurs; no exploration video is required or missing.

### Contribution versus full issue completion

#19 now has an explicit restricted categorical projection, complete original support/stamp transfer and a real constrained consumer adapter. This contributes to its model/interface/history/consumer-test/capability criteria, without completing the selected full occupied/free/unknown model, negative-evidence conflict handling, justified free-space updates or default frontier/planner integration. Do not silently narrow its checklist to this all-stop profile.

#13 retains current-world persistence, original-plus-current-body/camera uncertainty, floor/trajectory/import/reintegration, stopping/future-motion and useful-motion ownership. #12/#14 source applicability, global/calibration/GPU and production provider integration remain open. #21 gains truthful prototype state/compatibility descriptions, not the complete seven-method names/aliases/UI/preset migration. #9 still requires evidence-backed useful movement under unchanged criteria. All six issues remain open with original bodies/checklists intact. No obstacles, margins, source filters, risk contract or permanent-rank-loss rule change.

### Verified GitHub handoff

Exact saved partial field notes read back on [#19](https://github.com/ThePyProgrammer/argus/issues/19#issuecomment-7356279402), [#13](https://github.com/ThePyProgrammer/argus/issues/13#issuecomment-7356280610), [#12](https://github.com/ThePyProgrammer/argus/issues/12#issuecomment-7356281758), [#14](https://github.com/ThePyProgrammer/argus/issues/14#issuecomment-7356283254), [#21](https://github.com/ThePyProgrammer/argus/issues/21#issuecomment-7356284498), [#9](https://github.com/ThePyProgrammer/argus/issues/9#issuecomment-7356285736). All six original bodies/checklists and open states are verified unchanged. Native #14 parent/blocking #12, #12 blocking #13, and #19/#21 parent #15 relationships are preserved. Local `publication-result.json` retains exact bodies/readbacks and relationship checks. No issue closed, criterion narrowed or commit pushed.
