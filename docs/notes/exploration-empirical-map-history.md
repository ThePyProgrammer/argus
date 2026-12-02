# Retained empirical surface history (E30 / #13, #12, #19)

Follow-up: [E31 lossless surface storage](exploration-lossless-surface-storage.md)
adds optional bounded encoding with exact sample/support/stamp preservation and
verified corruption refusal. Its measured payload savings do not change the
original observation scope, missing current-world evidence or default integration.

## Frozen contract before implementation and evaluation

December 2, 2026. Start `7fd74ccf2f3a2b7b2ce040df87236fc5a44c02e6`, clean working tree verified. Read AGENTS.md, E29 and the current #9/#12/#13/#14/#19/#21 criteria. The user approved the retained map-history interface. E29 supplies actual current experimental pose/surface allowances, but no retained history or insertion transaction. The legacy mapper voxelizes sample coordinates and can remove floor points without per-observation provenance; do not silently treat those outputs as preserving E29's sample support.

Implement an opt-in **append-only historical sensing-surface sample store with a committed insertion ledger**. This is an actual in-memory insertion destination, not a ledger disconnected from map writes. Store each batch's original estimated world coordinates and per-sample support radii, without voxelization, downsampling, filtering, averaging, floor labels or ray clearing. Keep all existing obstacles, native map/floor/planner behavior, clearance margins and rank-loss protection. The default exploration mapper and certified-only navigation gate are unchanged.

The history refers to **observations at their original capture times**, in one declared fixed map frame. Moving geometry may no longer occupy those places; scene persistence is unverified. A retained positional allowance is not a bound on the current physical environment or collision map. Every certified history/current-environment/body/future-motion bound stays unavailable. #19 still owns the full occupied/free/unknown model; this contributes a restricted sample-stamp representation only.

## Close the source-to-map transaction gap

The provider has already consumed its single-use capture when it returns an E29 packet. Add a distinct source API to reuse only the **current, genuinely source-minted decision binding**, checked by object identity against one retained receipt per camera. Hold the existing source lock throughout map preparation/write and source postchecks. A new capture for that camera, accepted controls/step/reset, source fault or close invalidates the old receipt. Reject forged/copied/serialized bindings and nested source decisions; a map transaction may not reenter a source writer. This API creates no new image, metric certificate or motion permission, and does not make the capture capability redeemable twice.

Require the caller's current expected observation identity and declared clock uncertainty. Inside the bound context, read the actual simulation time and run the existing empirical preflight; retain its fixed age+clock uncertainty<=.010 s and sensing-only semantics. This first map interface deliberately requires the same source epoch/time as the bound observation. An old image within10 ms after a source writer still has no current receipt. This tighter applicability avoids assuming that scene geometry persisted through an unmodelled writer. Do not substitute an old timestamp or manufacture an initial identity.

## Ledger and data ownership

The store owns a fresh empty map UUID and explicit map-frame name. A new map is unobserved, not free, and publishes no numeric zero history allowance. Each successful insertion stores immutable float64 `(x,y,z,support_radius)` rows(m) and commits an immutable record containing map/insertion/revision identity, original capture/source/acquisition/localization/frame/clock/writer identity, provider/policy/report/stage, both poses, seed provenance, source/stored-data digests, sample count, declared translation/attitude/surface allowances, maximum camera range and maximum stored support radius. Poses are unitless rotations/metre translations, attitude radians. Public snapshots are JSON-native; returned array views cannot mutate stored data.

Retain every committed record unchanged. The aggregate experimental support allowance is the **maximum over retained original per-sample radii**, never an average, standard-error reduction or cancellation against a better current reference. It is only a uniform allowance for those original observations under their empirical premises. Bind the first committed source/provider/localization/policy lineage; valid input from a different lineage blocks further admission and makes the aggregate unavailable without deleting any entries or pretending the old map was restarted. A new map object is required for a coordinated fresh map; the old map retains its data and unavailable state. A new goal or observation does not reset history. No rank loss is repaired by a map restart.

Use two-phase ordering: validate/current-source preflight and materialize -> actual batch write -> successful source postchecks -> commit ledger state. Do not commit if no write occurred. Reject duplicate/out-of-order capture insertion without altering history. An ordinary missing/stale/wrong operation before the write leaves retained history intact. A bound rank-history-loss signal blocks admission permanently for that map relationship. Any exception after the data write starts, failed source postcheck or failed ledger commit makes history unavailable, including a possible partial write; do not claim rollback or unchanged known content. Preserve all existing ledger records, last committed maximum and diagnostic retained bytes in that state. No later good packet can clear it.

Explicit imported/pre-existing sample content has unknown history and cannot gain a numeric aggregate merely because a good current packet arrives. Untracked frame changes, resampling/downsampling, pruning or floor cleanup must explicitly invalidate history; this store does not implement those mutations or delete obstacles. Unsupported floor/free/trajectory/collision operations refuse. The API must describe these exclusions and scene-persistence/current-environment uncertainty instead of calling stored neighbourhoods confirmed occupied volume.

## Frozen meaningful checks

1. Source-binding tests: current genuine reuse, forged/copy/snapshot/replay after new capture, controls at unchanged time, step/reset/fault/close invalidation, denied reentry, writer blocking/concurrency and source postcheck failure. Preserve capture single-use and E29 behaviour.
2. Ledger tests with explicitly synthetic policy/pixel/rank premises: exact stored coordinates/radii/stamps; better later current pose without reducing old history; repeated common bias without averaging; old arrays/metadata immutability; duplicate/order/age/frame/source/localization/policy/robot mismatch; empty map and unknown imports; rejected/missing/rank-lost input; backend/source reset; pre-write refusal versus partial data/postcheck/commit exceptions; latched unavailability and explicit new-map identity. Verify no certified or free/collision/motion output and no hidden history reset.
3. Actual unpatched Go2/ICP/E29 -> source-bound surface-store insertion on both qualified four-stage sequences. Verify8 actual commits, exact full-mask participation, immutable insertion prefixes and per-sample radii, retained maximum after each commit, genuine map/source/capture/policy identities and all certified/motion fields unavailable. Repeat known qualified captures for integration, not new reserved calibration or a new mesh-scoring campaign. Archive raw captures/points, stored batch data, ledger snapshots, refusal/failure controls, digests, actual finish times and wall/storage costs in a fresh directory.
4. Preserve unsupported imported/floor/trajectory/resampling/frame-change behaviour and the current operational gate; run affected source/policy/map/floor/planner/navigation and historical replay regressions plus required provenance checks. Explicitly assign/review new files/components. These unit-test physics/render fixtures execute no exploration loop; no live attempt is justified while source-to-collision/free/future-motion evidence is absent. Use the required video workflow for any later live attempt.
5. Commit small changes, record partial #13/#12/#14/#19/#21/#9 contributions and verify saved issue bodies/checklists/open states and native dependencies. This interface alone cannot complete the original #13 or parent criteria.

## Results

Implemented and validated at local, unpushed **`323ce32bc4b0dc295361955f2682dde0141d2108`**, after frozen criteria `1a487435238691a3a6f480d8ab361f5728ef6e0a`. Source receipt guard is separately committed at `fa2c1ce658ab2eb031a63a5d928a96a3025c0722`. The interface now retains actual immutable sample data and its insertion history, with no fabricated map/body/motion certificate. The original #13 checklist is broader and remains open.

### Explain it to me like I'm 10: before and after

We now keep each old observation with its original error label. A sharper new picture does not erase an older mistake. If saving breaks halfway through, the store says it cannot account for the whole history. Old observations also do not prove where a moving object is now.

| Order | Before E30 | After E30 |
| --- | --- | --- |
| 1. Admit after tracking | E29 publishes a current empirical packet; capture capability is already consumed | **Reuse only the current source-minted receipt under a frozen source lock** |
| 2. Store | No empirical destination retaining full per-observation support; legacy voxel/floor semantics stay separate | **Append immutable original world samples and individual support radii** |
| 3. Commit | No matching empirical insertion ledger | **Actual data append -> successful source postchecks -> ledger commit** |
| 4. See a better current pose | No retained empirical contract | **Keep old coordinates/records and the largest retained radius; never average/cancel old bias** |
| 5. Lose insertion/history evidence | No explicit partial-write/import/lineage contract | **Unavailable history latches; old records/data stay visible diagnostically without claiming rollback** |
| 6. Navigate | Existing certified gate refuses unsupported evidence | Same gate; no current-environment/free/collision/body/future-motion permission |

### Code changes (TL;DR)

`src/bridge/capture_session.py::use_bound_decision` checks the binding **object** against one current receipt per camera, then holds the existing lock and writer-exclusion flag through the consumer and source postchecks. New capture for that camera, controls, step, reset, fault or close invalidates the receipt. Copies, snapshots and foreign receipts fail. The original capture still cannot be redeemed twice. This proves a cooperative current source context, not metric accuracy, GPU freshness or a successful external map write.

`src/slam/empirical_surface_history.py::EmpiricalSurfaceMap` owns an actual append-only sample destination and immutable `_Ledger` state. `insert` performs current-source/identity/empirical preflight, materializes full `(x,y,z,radius)` data, verifies the prepared batch really appended without removing its prefix, waits for source postchecks, then commits and verifies the exact prepared ledger record/maximum. No success return alone can substitute for actual data/record retention. Exceptions after a write attempt or a source/commit failure make history unavailable; no rollback is asserted. Pre-write refusals preserve old known history unless an explicit unknown-history event occurred.

Records retain map/insertion/revision, original source/capture/acquisition/localization/frame/clock/writer identity, provider/policy/report/stage, both poses, seed provenance, original/stored digests, all sample counts and declared pose/surface/range/support allowances. `history_snapshot()` and standalone entries are JSON-native and explicitly scoped to **sensing-surface observations at original capture times**. Arrays returned from immutable bytes cannot mutate the store. Map/frame identity is read-only; no in-place reset exists. `restart_empty` creates genuinely new storage/UUID with a predecessor link while preserving the old object, including its unavailable state. It cannot repair a lost source rank chain.

`from_existing_samples` copies finite external points but marks history unknown, even for an empty import. `invalidate_history` records unsupported resampling/floor cleanup/pruning/frame/import events without deleting stored observations. Source/provider/localization/policy lineage changes block admission and remove the aggregate allowance while preserving original entries and the last committed maximum. Wrong frame/robot/camera, missing/stale/duplicate input and unsupported free/floor/trajectory/collision operations refuse before writing. This does not change or wrap legacy voxel/floor mutations as though their support transfer were proven.

Representative **actual API**, given a current E29 packet and its owned source:

```python
surface = EmpiricalSurfaceMap(map_frame_id=packet.identity.map_frame_id)
insertion = surface.insert(packet, source=source,
    expected_identity=packet.identity)
history = surface.history_snapshot()
```

The caller still supplies its expected current observation identity and clock uncertainty. The source guard independently checks the real current receipt/epoch/time; a caller cannot make an old receipt current by copying the packet's timestamp. This interface is deliberately stricter than the10 ms upper limit after a source writer: old receipts are invalid even at unchanged simulation time or only2 ms later.

### History claims and units

| Field / operation | Supported claim |
| --- | --- |
| Stored float64 `(x,y,z,radius)` rows | Metre coordinates and conditional empirical support radii for original capture-time sensing-surface samples; no filtering/downsampling |
| Record translation/attitude/surface/range | Metres/radians from the genuine current packet and actual full point set; poses retain unitless rotations/metre translations |
| `retained_observation_support_allowance_m` | Maximum over all retained original sample radii, only while the whole owned history is known; no independence/averaging/cancellation assumption |
| `last_committed_max_support_radius_m` | Diagnostic last committed maximum, retained even when aggregate history is unavailable; not permission to reuse unknown content |
| Map/capture/policy/clock lineage | Immutable original identities; a fresh map has a distinct UUID and no observations, not free space or a zero certificate |
| `historical_map_bound_m`, `current_environment_map_bound_m`, future motion | Always null. Current geometry persistence, floor/free/trajectory/collision/body/stopping evidence remains unavailable |
| Failed/partial transaction | No usable aggregate; original records and diagnostic raw data remain, including uncommitted batches. No silent recovery from a later good packet |

The conditional maximum is a uniform allowance for the retained **past observations**, not a bound on the current physical world. E28/E29 views include geometry that moves during the source's standing transients. The store does not prove scene persistence or that historical samples remain occupied. #13 must separately compose current robot/body and temporal-world assumptions; current error is not subtracted from old placement error. #19 still owns the selected occupied/free/unknown update model.

### Meaningful regression evidence

**77 source/receipt checks pass in6.05 s**: genuine post-provider reuse, unchanged capture single-use, copy/snapshot/foreign/new-capture/control/step/reset/fault/close rejection, nested/reentrant denial, writer blocking and postcheck invalidation. Source numerical/acquisition AST is unchanged except receipt bookkeeping for initialization, callback/writer handling, controls/steps/reset/capture/decision and writer hashing.

The initial32 ledger checks pass in22.39 s; after standalone-entry semantics and unknown-event outcome checks,33 pass in18.60 s. Final **35 history checks pass in13.50 s**, including actual-write/ledger-no-op failures. The synthetic80 mm initial pose error leaves an approximately85 mm retained support radius after a later zero-discrepancy current pose yields about5 mm support; repeated biased observations never divide it by count. Earlier records/arrays remain unchanged. Tests cover immutable/copy-safe snapshots, full sample/radius storage, duplicate/order/current-context/clock/frame/robot/camera/source/localization/rank conditions, unknown imports, invalidation, pre-write versus partial data/source/commit failures and explicit new-map identity. Synthetic pixel/reference/rank premises are labelled and do not certify actual-source accuracy.

Final broader source/policy/history/consumer selection: **692 tests pass in87.04 s**, one already completed long Go2 transfer campaign deselected. Existing legacy map/floor/frontier/planner/clearance selection: **75 tests pass in9.60 s**. This includes current E27/E29 publication, E28 default intake, numerical rank/ICP, source calibration/mount, E23 occlusion/representation and historical replay/navigation refusal. No default clearance margin, obstacle contents or pose/rank rule changes.

### Actual Go2 insertion and failure controls

The unpatched actual Go2/ICP/E29 integration repeats the two qualified four-stage sequences and commits **8 insertions /18,844,142 samples**. Every stored world coordinate, per-point support radius, source mask/count, capture/provider/policy identity and immutable ledger prefix verifies. Historical maxima stay when later batches have smaller radii:

| Map | Committed samples | Raw stored sample bytes | Final retained original-observation allowance |
| --- | ---: | ---: | ---: |
| Development | 9,407,953 | 301,054,496 | .05424964014924156 m |
| Reserved | 9,436,189 | 301,958,048 | .054003147262906295 m |

These raw buffers are about301 MB per four-capture map, excluding model/process/GPU/metadata/temporary memory. This intentionally retains every point, without silently discarding observations to fit memory. Long-run memory growth is an operational limitation; future support-preserving compaction/voxel transfer belongs with #19 and needs its own contract. No RSS or scalability guarantee is claimed.

There are six expected actual controls across the two sequences: two duplicate insertions refuse without changing history; two injected exceptions **after real full-batch writes** leave retained data but zero ledger records and unavailable aggregates; retries stay unavailable; two after-protocol packets refuse without altering the committed map. Failed-write sample archives match the corresponding real bootstrap batch exactly. These are expected failure controls, not successful insertions or erased traces. All required test/criteria outcomes pass in this stage.

The actual reporting test passes in **98.74 s**. Measured capture/processing/insertion/check/archive loop **94.313200 s**, finishes `2026-12-02T14:36:02.127847+00:00` (**December2,09:36:02 Eastern**). Supported-capture acquisition.150--1.399 s, owned tracking/reference processing.635--.892 s, source-bound insertion.242--.313 s, stored-batch archive3.820--4.448 s. Simulation is paused through each map data/source-postcheck transaction; wall costs remain separate and are not hard deadlines. Ledger commit follows successful source postchecks and records original capture-time validity; later source movement does not turn that into a current-environment claim.26 fixture physics steps include the two out-of-protocol controls; no exploration loop or navigation command runs.

### Archive and provenance verification

All **32** XML/RGB/depth/camera-point/stored-sample/failure-data archive hashes verify. Each of8 positive sources has the same RGB/depth/full-point digests as E29. Full stored sample/radius recomputation, all data/record digests, exact counts, capture/policy/map identities and monotone maximum/prefix records verify. Both real partial-write controls preserve their uncommitted data and deny history. **21 protected pipeline/rank/provider/reference/depth/native-map/floor/clearance/bridge files remain unchanged from7fd74cc**. The owned acquisition/physics/decision AST matches after removing only new receipt bookkeeping. No source-calibration campaign, new reserved scientific trial or truth correction is introduced.

Provenance passes **79 components/575 files/55 primary sources**, with all **16 checker tests passing in.269 s**. New source/ledger/test files are explicitly owned and reviewed; component records label append-only historical observations, receipt reuse and all missing current-environment/operational evidence. This is traceability, not scientific certification or a published-method reproduction.

Local-only artifacts are under `outputs/exploration-planning/independent-evidence-14/empirical-map-history-01/`: original8-insertion/six-control report,32 successful/expected-failure archives, all source/history/broad/mapping/provenance logs, `verification-01.json` and issue publication/readback records. These unit-test physics/render fixtures need no exploration video; none is missing.

### Completion and remaining operational work

The frozen retained-history interface is implemented and exercised through actual owned-source insertion. It provides original-observation support stamps, monotone retained uncertainty, true data/source/ledger ordering, partial-failure handling and explicit unavailable lifecycle/import/mutation behavior. It neither repairs nor replaces the default production map pipeline.

#13 still owns production wiring, current robot/body/mount error, historical floor/trajectory/import/persistence semantics, scene motion, complete stopping/future-motion budgets and live useful-navigation comparisons. #19 needs a selected occupied/free/unknown representation, conflict/revisit semantics and support-preserving compaction; a sample neighbourhood cannot clear a ray or prove persistent collision volume. #12/#14 source applicability, default registration and global/calibration/GPU gaps remain, as do #21 broader names/aliases and #9 combined useful-motion/risk criteria. All six issues remain open with original checklists intact; no unsupported criterion is narrowed or motion permission added.

### Verified GitHub handoff

Exact saved field notes read back on [#13](https://github.com/ThePyProgrammer/argus/issues/13#issuecomment-7349222202), [#12](https://github.com/ThePyProgrammer/argus/issues/12#issuecomment-7349223058), [#14](https://github.com/ThePyProgrammer/argus/issues/14#issuecomment-7349223990), [#19](https://github.com/ThePyProgrammer/argus/issues/19#issuecomment-7349224861), [#21](https://github.com/ThePyProgrammer/argus/issues/21#issuecomment-7349225753), [#9](https://github.com/ThePyProgrammer/argus/issues/9#issuecomment-7349226580). Original #9/#12/#13/#14/#19/#21 bodies/checklists and open states are verified unchanged. Native #14 blocking #12, #12 blocking #13 and #14/#19/#21 parent relationships are preserved. Local `publication-result.json` retains saved bodies/readbacks. No issue closed, original criterion narrowed or commit pushed.
