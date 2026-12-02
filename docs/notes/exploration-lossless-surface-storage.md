# Lossless retained surface storage (E31 / #19 / #13)

Follow-up: [E32 surface grid and constrained consumers](exploration-surface-evidence-grid.md)
adds a verified projection/read transaction, original observation masks and an
explicit frontier/planner handoff. It does not strengthen source evidence or
turn retained surface support into empty space or physical collision occupancy.

## Frozen decision before implementation and evaluation

December 2, 2026. Start `f0b14de5ba7ba2e5ffe57ce140c13abb85beb4d6`, clean tree verified. Read AGENTS.md, E30 and current #19/#13/#12/#14/#21/#9 criteria. E30 retains about 301 MB of raw sample buffers per four-capture map. Close that demonstrated storage gap first with **lossless bounded-block compression**, preserving every coordinate, support radius and observation stamp. Do not introduce geometric voxel merging or reinterpret the retained observations as occupied/free/current-world evidence.

Add explicit storage selection `storage_encoding='byte_shuffle_zlib_blocks_v1'` to the existing empirical surface store. Default `raw_float64_v1` and E30 insertion/history semantics remain compatible. Changing representation is explicit per map; map restart preserves that choice and creates new storage/identity. Imported history remains unsupported, not reconstructed from a compressed data file.

## Representation and integrity contract

The logical data stays the exact little-endian float64 `(world_x,world_y,world_z,support_radius)` rows, 32 bytes/row. Split into ordered blocks of at most **65536 rows / 2097152 decoded bytes**. Reversibly transpose each block's `(row,32 bytes)` matrix into 32 byte planes, compress with Python zlib level 1, default zlib header/window. Keep a raw block instead when the compressed payload is not smaller. No rounding, quantization, sample selection, radius inflation, averaging, changed point order or source-bound change is permitted.

Each immutable block records row count, raw/compressed mode, payload digest and decoded raw digest. A versioned ordered manifest binds point count, block size/order/modes/digests and the unchanged logical sample SHA-256. Validate sizes/counts/modes/manifest before reading. Bounded decompression uses `decompressobj().decompress(..., max_length=expected_bytes+1)` and rejects wrong output length, missing end marker, trailing/concatenated input or unconsumed data; do not use an unbounded flush. Reject malformed counts/oversized blocks, altered bytes/hashes, reordered/truncated/missing blocks and wrong logical digest. Hashes provide data integrity under the cooperative contract, not authentication of calibration or sensor truth.

Primary implementation source: [Python 3.12 zlib documentation](https://docs.python.org/3.12/library/zlib.html), read December 2, 2026, especially level 1, bounded `Decompress.decompress`, `eof`, `unused_data`, `unconsumed_tail` and runtime/build version fields. Byte-plane transposition is a locally authored reversible data permutation, not a new sensor/map proof or a claimed paper reproduction. Record actual Python/zlib versions in evaluation artifacts.

The store must not retain a second decoded copy in the compressed profile. Preserve immutable full-array `.samples` reads as explicit materialization; add bounded chunk reads that do not build the full decoded batch. Expose encoded payload bytes separately from logical sample bytes and preserve old default raw `storage_bytes` meaning. These metrics exclude Python/metadata/process/GPU memory and caller-held decoded arrays; do not call them RSS or peak-memory measurements.

Preserve E30's actual append -> source postchecks -> verified ledger commit. Verify the written compressed representation decodes to the original logical digest before history can commit. Codec failure before writing is a pre-write refusal; partial writes, failed postchecks/commit and detected retained-storage corruption make history unavailable without claiming rollback or silently dropping old observations. Map-owned verified reads/integrity checks latch detected corruption; raw diagnostic access remains non-authoritative. Encoded buffers, block iteration and decoded arrays are immutable. Old capture-time history/radii/maxima never shrink, and all current-environment/free/collision/body/future-motion bounds remain unavailable.

## Frozen verification and completion criteria

1. Codec tests use independent byte-plane inverse/original bytes and boundary lengths 0/1/65535/65536/65537/multiple blocks, negative zero and arbitrary IEEE-bit patterns, compressible/incompressible data with raw fallback, corruption/length/order/count/mode/hash/EOF/trailing input and over-expansion controls. A decoded block never exceeds 2097152 bytes; no persistent full decoded cache is added.
2. Store tests cover default raw compatibility, exact logical bytes/point counts/digests/radii/ledger stamps across storage choices, bounded map reads, immutable arrays/metadata, retained maxima after better current estimates, repeated common bias, explicit restart/profile identity, unknown imports/lineages/rank and corruption/encoding/write/commit failures. Unsupported floor/trajectory/ray/voxel/free/collision queries stay unsupported.
3. Fresh unit-render integration repeats both already-qualified four-capture Go2/ICP/E29 sequences. Insert each genuine packet into raw and compressed stores under current source receipts. Verify all 8 paired insertions, block-by-block byte equality, unchanged logical hashes/ledger semantics and source identity, no stamp/radius loss, positive chunk-size bound and no stored raw duplicate. These are interface/storage checks on known cases, not new reserved sensor calibration or live exploration. Preserve actual raw/encoded costs, counts, ratios, maxima, finish times, refusal/failure artifacts and source/capture/point/block manifests in a fresh directory.
4. **Storage target fixed before evaluation:** each four-capture compressed map's retained encoded sample payload must be<=75% of its corresponding raw sample payload (at least25% reduction), while every bit/provenance/support criterion passes. Report failure honestly if not met; do not retune level/block size or weaken the target using these outcomes. Raw fallback promises no block-payload expansion, not universal25% savings or bounded total map growth. Lossless storage still grows with observations, and full materialization/source-processing peak memory is not solved here.
5. Review changed/new provenance ownership and primary source/assumptions; run affected codec/source/history/mapping/planner/navigation and required provenance checks. Commit small changes and publish/read back partial #19/#13/#12/#14/#21/#9 notes, preserving original issue bodies/checklists/open states. No issue closes merely because storage shrinks. Motion/live integration remains blocked by current-world/body/free/collision/future-motion evidence; use the required video workflow for any later live attempt. These unit fixtures need no exploration video.

## Implementation and measured results

Criteria commit `44026cf96026df85eae13406394bfd12fd38ef99`; implementation and actual validation revision `4ac12747a89fe4be8c5c415ee067219f5feaf8f4`. Both are local/unpushed. This is a partial #19 storage and #13 retained-history contribution, not issue closure or production admission.

### Explain it to me like I'm 10: before and after

The earlier store kept every observed point and its uncertainty radius as ordinary numbers. Four camera captures needed about 301 MB of sample buffers. This change packs the same numbers into smaller blocks and checks that unpacking gives exactly the original bytes. It does not move a point, make its uncertainty smaller, or tell us that space before it is empty.

| Ordered event | Before (E30) | After (E31) |
| --- | --- | --- |
| 1. Prepare observation | Full world coordinates and per-sample support | Same coordinates, radii, capture and policy records |
| 2. Retain data | Raw immutable float64 bytes | **Optional lossless blocks, raw fallback, no retained decoded duplicate** |
| 3. Commit history | Actual append, source postchecks, ledger commit | **Verify retained representation before source postchecks and ledger commit** |
| 4. Read | Full immutable array | **Bounded verified chunks, or explicit uncached full materialization** |
| 5. Detect corruption | No dedicated block-integrity read | **Map-owned reads latch unavailable; preserve diagnostic records/data** |
| 6. Decide motion | Unsupported current-world/body/free/collision/future-motion evidence | Same unavailable claims and production gate |

### Code changes (TL;DR)

`src/slam/surface_sample_storage.py` implements the frozen byte permutation, level-1 zlib compression, raw fallback, immutable blocks/ordered manifest and strict bounded decoder. The original logical sample SHA remains unchanged. Block digests check encoded and decoded bytes; the whole logical digest checks order/content after complete iteration. A partial iterator verifies only visited blocks, not complete history integrity. This is cooperative integrity checking, not authentication or a calibration certificate.

`src/slam/empirical_surface_history.py` keeps raw storage as the default and adds the explicit option, representation fields in each entry, payload/logical byte metrics, verified chunk reads and whole-store integrity checks. Encoding/reversibility failure before writing refuses without poisoning prior known history. Failure after a write attempt, failed source postchecks/commit or detected retained corruption makes aggregate history unavailable, retaining diagnostic data. `retained_batches()` verifies before returning; direct diagnostic batch access supplies no support claim. Restart creates a new UUID and preserves the selected profile. No import of archived bytes restores history authority.

Actual API with a genuine current packet and its owned source:

```python
surface = EmpiricalSurfaceMap(map_frame_id=packet.identity.map_frame_id,
    storage_encoding='byte_shuffle_zlib_blocks_v1')
outcome = surface.insert(packet, source=source, expected_identity=packet.identity)
for samples in surface.iter_sample_blocks():
    # Read-only float64 Nx4: world x/y/z and original support radius, in metres.
    # Exhaust this iterator for complete logical-integrity verification.
    consume(samples)
```

This API is an experimental observation store, not a production map backend. `storage_bytes` counts encoded sample payload only; `logical_sample_bytes` counts original sample bytes. Python/manifest/model/GPU overhead, temporary source materialization and caller-held decoded arrays are excluded. Neither is RSS or peak memory.

### Actual Go2 paired storage evidence

The fresh unit-render integration repeats both already-qualified four-stage MuJoCo Go2/ICP/E29 cases without source/solver tuning. Each genuine source-bound packet is inserted into one raw and one compressed map. **All 8 paired insertions / 18,844,142 samples pass bit-for-bit equality**, including coordinates, support radii, original stamps/poses/policy records, logical digests, retained prefixes and monotone historical maxima. Compressed batches retain no raw duplicate.

| Four-capture map | Samples | Raw payload bytes | Encoded payload bytes | Encoded/raw | Reduction | Retained original-observation maximum |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| Development | 9,407,953 | 301,054,496 | 159,314,099 | .529186912 | 47.0813% | .05424964014924156 m |
| Reserved | 9,436,189 | 301,958,048 | 160,441,127 | .531335820 | 46.8664% | .054003147262906295 m |

Both maps satisfy the predeclared <=.75 ratio. No block-size/level/threshold tuning or weakened acceptance criterion follows these outcomes. Raw fallback prevents block-payload expansion, but these finite cases do not promise 25% savings on arbitrary data. All historical maxima remain identical to E30; storage changes no uncertainty budget.

Six actual controls pass: two duplicates refuse without mutation; two injected exceptions after actual compressed appends retain complete payloads but zero ledger records and unavailable aggregates, with retries still unavailable; two after-protocol inputs refuse without changing committed maps. Expected failures and their manifests/payloads remain archived. No successful rollback is claimed.

The reporting test passes in **133.95 s**, with measured capture/processing/insertion/check/archive loop **128.104717 s**, finishing `2026-12-02T18:51:30.110625+00:00` (**December 2, 13:51:30 Eastern**). Acquisition .246--1.261 s, owned tracking/reference processing 1.152--1.537 s, raw insertion .597--.767 s, compressed insertion 3.649--5.039 s, capture/point archiving 3.343--7.278 s. Compression trades additional wall cost for smaller retained payloads; the source is frozen through insertion and the existing simulation-age policy is unchanged. There is no hard real-time or peak-memory claim. Actual interpreter Python 3.12.16, zlib build/runtime 1.3.2.

Independent archive verification checks all **38** XML/capture/point/encoded-payload/manifest hashes, reconstructs every world coordinate/radius and logical SHA, compares all encoded chunks against the original logical bytes, and verifies both partial-write payloads equal their bootstrap data. Pixels, full camera-point and stored-sample digests match E30 (and its verified E29 source data). All **22 protected source/reference/provider/rank/map/floor/guard files**, including the owned capture session, are unchanged from the E30 baseline. No new sensor calibration, source error envelope, simulator truth correction or exploration command is introduced.

### Boundary and regression checks

The initial focused run records 78 passes and two test-fixture errors (tuple bookkeeping and invalid rank-loss construction), followed by 15 passes and the remaining refused-packet fixture error. The corrected compressed-history selection passes **16 tests in 22.92 s**. These failed logs remain preserved; no runtime criterion was weakened. The codec's 29 checks and original raw history's 35 checks passed in the initial selection. Final **737 storage/source/provider/history/consumer checks pass in 176.09 s**, with one unchanged long Go2 calibration campaign deselected. **75 existing mapping/floor/frontier/planner/clearance checks pass in 16.74 s**. The new actual paired-camera integration runs separately as reported above.

Provenance passes **79 components / 579 files / 56 primary sources** and all **16 checker tests in .286 s**. The four new code/test files are explicitly assigned to the reviewed empirical-surface-history component. Python's actual maintained zlib API is recorded as a primary implementation source; the local byte-plane permutation, size/level choices and empirical saving target are project-authored, not a published mapping method or calibration proof.

Codec controls include independent byte-plane inversion, arbitrary IEEE bits/signed zero/NaNs, boundary lengths through multiple blocks, deterministic incompressible raw fallback, invalid modes/counts/lengths/digests, missing/reordered blocks, truncated/trailing/concatenated streams and bounded over-expansion rejection. Store controls exercise bias retention without averaging, immutable/no-duplicate storage, source/frame/lifecycle/rank/refusal compatibility, explicit restart and detected corruption through all map-owned readers. Synthetic source/pose fixtures remain explicitly labelled and establish no actual-source accuracy envelope.

Local-only artifacts: `outputs/exploration-planning/independent-evidence-14/lossless-surface-storage-01/`, with fresh `actual-handoff-01/report.json`, 38 archives, original unsuccessful unit logs, corrected tests, broader/mapping/provenance logs, `verification-01.json` and GitHub publication/readbacks. These are unit-test physics/render fixtures, not live exploration attempts; no exploration video is required or missing.

### Remaining ownership and operational blocker

This closes the frozen lossless-payload storage gap for the measured cases. It does not bound total growth, solve source-processing/full-array peak memory, implement geometric compaction or authorize dropping observations. Voxel merging requires a separate support-transfer contract under #19.

#19 still owns the complete occupied/free/unknown interface, conflict/revisit semantics and planner/frontier integration. A point near a sensing surface cannot clear a prefix, fill a collision volume or prove current occupancy. #13 retains historical-map/body/floor/trajectory/import/persistence/stopping/future-motion ownership and production composition; all current-world/certified/motion bounds remain null. #12/#14 source-domain/default-provider/global/calibration/GPU gaps and #21's seven-method naming/alias work remain. #9 still requires evidence-backed useful motion under its unchanged criteria. Preserve obstacles, clearance margins, the uncertified seed and permanent rank-loss behavior. All six issues remain open with original criteria intact.

### Verified GitHub handoff

Exact saved partial field notes read back on [#19](https://github.com/ThePyProgrammer/argus/issues/19#issuecomment-7355417462), [#13](https://github.com/ThePyProgrammer/argus/issues/13#issuecomment-7355418369), [#12](https://github.com/ThePyProgrammer/argus/issues/12#issuecomment-7355419422), [#14](https://github.com/ThePyProgrammer/argus/issues/14#issuecomment-7355420687), [#21](https://github.com/ThePyProgrammer/argus/issues/21#issuecomment-7355421719), [#9](https://github.com/ThePyProgrammer/argus/issues/9#issuecomment-7355422775). Original issue bodies/checklists and all six open states are verified unchanged. Native #14 parent/blocking #12, #12 blocking #13 and #19/#21 parent #15 relationships are preserved. Local `publication-result.json` retains exact saved text/readbacks and relationship checks. No issue closed, original criterion narrowed or commit pushed.
