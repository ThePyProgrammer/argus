# Stepped empirical allowance publication (E29 / #12 / #14)

Follow-up: [E30 retained surface history](exploration-empirical-map-history.md)
now consumes these packets in a genuine source-bound sample insertion/ledger.
The historical publication results below are unchanged; capture-time observation
support does not establish present-day occupancy or motion clearance.

## Frozen implementation and verification criteria

December 2, 2026. Start `162c423a3c3e9f1017b664eec817d04e7319bc53`, clean tree verified. Read AGENTS.md, E27/E28 and current #9/#12/#13/#14/#19/#21 criteria. The user approved converting the tested stepped path into experimental evidence for the mapper. This stage implements that first step; #13 owns accumulated-map/body/future-motion composition and #19 actual occupied/free/unknown updates.

Qualification basis is the **existing** E28 report SHA-256 `f7510e72721e422e2b0ced268b01eed67dbbed235b12a5a99e784d27202f8489`, validated implementation `b37db2cb4c02f3c03579e6d60e763c3bc450a604`. Preserve its two exact source configuration/audit pairs and four source-owned writer stages per configuration as a closed versioned policy `e29_stepped_owned_rgbd_empirical_v1`. No scoring pose, measured error, fitted maximum or simulator truth is read at runtime. The digest identifies reviewed finite qualification evidence; it is not authentication or an all-domain certificate.

Only cameraA/robot_a, world `connected-left-authored-v1`, the checked1920x1440/configuration1 recipe and MuJoCo3.6.0/OpenCV5.0.0/NumPy2.4.3 are supported. Require a fresh bootstrap capture sequence1/epoch0/time0; then exact frozen control/step history and sequence/epoch/time:

| Stage | Capture sequence | Epoch | Simulation time(s), represented float | Writer history after bootstrap |
| --- | ---: | ---: | ---: | --- |
| 0 | 1 | 0 | 0.0 | No writer |
| 1 | 2 | 2 | .002 | Both robots'24 position targets `(0,.9,-1.8)` repeated8; step1 |
| 2 | 3 | 3 | .008 | Then step3 |
| 3 | 4 | 4 | .024000000000000007 | Then step8 |

Match the exact configuration-rooted source writer digest, not merely epoch or time. The sequence must proceed in order within one owned source/localization lifecycle. Skipped/extra captures, changed controls/grouping, reset, wrong frame/source/audit/software, out-of-order stage or exhausted protocol are unavailable. A policy/ref/rank/domain refusal latches for that adapter; a later good relative match/reference cannot repair its qualification. Invalid capabilities rejected before tracking do not advance policy state; partial processing/acquisition/backend failures retain E28's adapter fault behavior. Permanent rank loss remains permanent, including after any later good fit.

Require actual current accepted tracker support (rank0 seed at stage0, rank6 observable at subsequent stages), explicit uncertified authored seed provenance, same capture for actual tracked pose and independent RGB-D, all4 reference IDs and complete finite cloud. Keep at least400000 points, source positive/finite/depth<=10 mask, and the unchanged E27 axial applicability span .4816175401210785--9.677408218383789 m. Refuse an entire out-of-domain cloud rather than trim it. No default-resolution or general-motion admission is added.

Publish the existing conditional empirical composition using unchanged declared allowances: translation discrepancy +.002 m; SO(3) attitude discrepancy +.0005 rad capped at pi; surface witness allowance .0021002 m. These are inherited pre-existing validation criteria used as explicit experimental assumptions, not certified maxima or calibrated probabilities. Every sample's sensing-surface support radius remains `translation_allowance + 2*norm(camera_point)*sin(attitude_allowance/2) + surface_allowance`. Retain the roughly25 mm/2 mrad seed discrepancy rather than correct it, average it away or infer accuracy from ICP fitness.

Integrate via an explicit `OwnedSLAMReference(..., empirical_policy=POLICY_ID)` option; default E28 intake and E27 static policy stay compatible. Perform policy preparation after actual tracking and independent reconstruction **inside the same source decision**, and publish a typed packet only after the source postchecks mint its genuine binding. Refusals expose no retained pose/cloud/numeric allowance. Each packet carries the new policy/report/stage identity, current capture/source/acquisition/localization/frame/clock/pixel/writer identity, both immutable poses, complete immutable points, seed provenance and rank-history state. Rejected capabilities/partial failure must also return explicit unavailable/invalid policy diagnostics without manufacturing a capture identity or stale result.

Extend the existing experimental map preflight to preserve the packet's actual policy/report/stage metadata rather than stamping the static E27 report. It accepts only typed experimental sensing-surface support with exact caller-owned expected identity and age+clock uncertainty<=.010 s. Keep snapshots, free-space/first-visible/floor/trajectory/collision/motion requests refused. Surface neighbourhoods do not imply filled voxels or solid balls. All certified pose/sensor/history bounds remain null; no zero historical allowance, navigation permission or independent collision evidence is supplied.

## Meaningful frozen tests

1. Test all eight qualified configuration/stage combinations through the opt-in owned path. Verify positive actual-SLAM -> empirical packet -> experimental map preflight publication under the source lock, correct new report/stage labels and full point participation. Use fresh unit-test physics/render captures of the already qualified sequences; do not rerun the expensive mesh-scoring campaign or call repeated cases new reserved trials. Preserve raw captures/points/results, costs and actual end times. Unit-test fixtures do not execute exploration or require exploration videos.
2. Clearly label synthetic image/reference/alignment premises in boundary tests. Cover changed configuration/audit/software/world, same-time different controls, different step grouping, missing trace, skipped/extra stage, after-horizon capture, replay/stale/reset/backend/partial failures, missing/bad reference/cloud, rejected tracking, rank loss then good reference, common bias without averaging, invalid pose and nonfinite/wrong-domain points. Failures must contain no old positive values.
3. Test packet-copy/relabel invariants, wrong report/stage/capture identity, exact inclusive domain limits and next float outside, current-vs-old identity/clock age, and that the certified consumer still refuses even a zero-discrepancy empirical record. Keep source sensing proximity separate from occluded/unknown/free/collision representation via existing independent E23 fixtures and new consumer checks.
4. Preserve E27 static behavior, E28 default intake, actual ICP/camera/source/clearance algorithms and thresholds. Run relevant regressions, reviewed provenance ownership/receipts and required checker tests. Do not weaken criteria to obtain positive values. Publish partial #12/#14/#19/#21 contribution and #9/#13 ownership; verify saved notes/checklists/open states and commit small changes. Production registration, moving-domain expansion, actual map history and useful motion remain separate blockers.

## Results

Implemented after criteria commit `db459366fbdfbcdd657d08e16bd778e845c14c92`. Initial implementation `28d7b58e2cfb41bc9f6b93d55ac120755e0ff98b`; corrected/validated implementation **`a9e002d7d1b12f811bd9c1a157d2530ca96f0d9b`**, local and unpushed. The actual owned path now publishes positive experimental allowances for all eight qualified source/stage combinations and passes them to the experimental surface consumer. Default E28 intake, E27 static qualification and certified-only navigation admission stay compatible. No issue's full operational checklist is claimed complete.

### Explain it to me like I'm 10: before and after

The previous experiment showed that the real tracker kept its starting mistake and a separate camera reference could reveal it. The new rule carries that disagreement forward as an experimental allowance, attached to the exact picture and command history. It keeps the mistake visible; it does not move the robot to the reference pose or declare unseen space empty.

| Order | Before E29 | After E29 |
| --- | --- | --- |
| 1. Track/capture | E28 actual ICP and RGB-D candidate inside one owned decision | Same algorithms and source |
| 2. Check scope | E27 static policy cannot admit E28 stepped configurations | **Explicit new policy checks the two exact configurations and four ordered writer/capture/time stages** |
| 3. Publish | E28 candidate carries no current empirical allowance packet | **Current tracked/reference discrepancy plus unchanged declared empirical allowances, published after source postchecks** |
| 4. Consume | No positive experimental stepped handoff | **Experimental sensing-surface preflight accepts all8 qualified packets with actual policy/report/stage labels** |
| 5. Handle unsupported input/map/motion | Unavailable metric bounds; no body/history/free/collision evidence | Same restrictions; **policy/protocol/reference/rank failures latch and publish no old numbers or points** |

### Code changes (TL;DR)

`src/slam/stepped_empirical_policy.py::SteppedEmpiricalPolicy` encodes the closed E28 source/audit/version/protocol qualification. `_prepare` runs after actual tracking and reconstruction inside the existing owned decision. It checks ordered stages, exact writer digest/capture/epoch/time/frame identity, current numerical support and complete cloud domain, and retains rank/protocol/refusal history. It reads no report file, scoring geometry/pose, measured maximum, ICP fitness-derived accuracy or truth input at runtime. The E28 report identifier and declared protocol constants are the qualification basis.

`src/slam/owned_slam_reference.py` adds the explicit `empirical_policy` option. Prepared values become a typed `EmpiricalRGBDEvidence` only after the source mints its successful postcheck binding. The result's `empirical` field, JSON `empirical_pose_surface`, `registration_snapshot()['pose_sensor_empirical']` and underlying actual pipeline registration diagnostics agree. A rejected capability returns an invalid packet without old numeric/point output; capability rejection before tracking does not advance policy state. Partial-processing and acquisition/backend faults keep the E28 latch.

Representative **actual API call**, with a previously constructed scene-checked reference and explicit uncertified nominal seed:

```python
owned = OwnedSLAMReference(reference, initial_pose=nominal_seed,
    empirical_policy='e29_stepped_owned_rgbd_empirical_v1')
observation = owned.process_capture(source.capture('A'))
packet = observation.empirical
```

`src/slam/empirical_rgbd_provider.py` reuses the unchanged E27 discrepancy formula and extends packet metadata with the selected qualification/report/stage. Positive copies must retain source/profile identity, full point participation and the current discrepancy. A stepped packet cannot relabel itself static, attach another stage/report or reduce an allowance below its retained pose discrepancy. Internal poses/points remain immutable; snapshots now use JSON-native pose lists. `src/slam/empirical_map_contract.py` carries actual packet metadata rather than always naming E27. Its legacy static metadata aliases and static factory behavior are preserved; unsupported operations and fixed10 ms expiry remain.

### Publication and claim contract

| Output | Meaning and ownership |
| --- | --- |
| `policy_id`, `qualification_report_sha256`, `qualification_stage` | Exact E29 policy, E28 evidence artifact, ordered stage0--3; unavailable/invalid packets use no qualified stage |
| Source/capture/acquisition/localization/frame/clock/pixel/writer identity | Same genuine source decision for tracking/reference/points; report/config identity is not global metrology or GPU authentication |
| `translation_allowance_m`, `attitude_allowance_rad` | Current discrepancy plus fixed .002 m/.0005 rad empirical premises, without averaging/correction; neither certified nor probabilistic |
| `surface_support_allowance_m` and `sensing_surface_samples()` | .0021002 m sensing-surface witness premise plus pose/range composition; proximity to at least one sensing surface, not first visibility, a solid ball/voxel or empty foreground |
| `pose_sensor_empirical` | Explicitly selected current empirical publication alongside the unchanged unavailable depth-only/certified provider output |
| Certified pose/point/history fields | Remain null, including on a positive packet; no fabricated historical0 |
| Experimental map preflight | Accepts typed sensing-surface support only with exact current expected identity and finite age+clock uncertainty<=.010 s; no ray/free/collision/floor/trajectory/motion permission |

The contract continues to assume the declared nominal source/renderer/reference conditions and cooperative writers. The source binding/writer digest does not prove GPU pixel freshness, external/global reference truth, all-source calibration, separate depth scale/offset/intrinsics/mount envelopes or physical collision coverage. Fields for those unsupported claims remain false/unavailable. These finite correlated sequences do not establish a population failure probability or a general moving-world bound.

### Actual end-to-end results

The unpatched unit-render integration repeats all **8** qualified E28 captures, with **18,844,142** points, actual ICP, genuine source ownership, RGB reference and full reconstruction. **All8 publish positive empirical packets and positive experimental sensing-surface preflight results.** Independent array/SciPy computations agree with each pose allowance and every materialized world sample/support radius at the frozen tolerances. The actual tracker estimate remains unchanged. Two replay controls return invalid packets; two additional after-protocol captures return unavailable packets with `qualified_stepped_protocol_exhausted`. All four controls retain no old empirical points or numbers.

| Published quantity across8 supported observations | Actual range |
| --- | --- |
| Translation allowance | **.0269626197--.0270316885 m** |
| Attitude allowance | **.00247540352--.00252399234 rad** |
| Sensing-surface sample support radii, over all points | **.0305535237--.0542496402 m** |

These are current experimental allowances, not measured true errors or an old-map/body/motion budget. The earlier E28 qualification errors remain its separate .0954352 mm/.0436083 mrad reference and .691597 mm surface-witness results. Fresh RGB/depth/full-point digests are identical to the archived E28 inputs for all8 repeats, and reference/tracker poses agree within1e-12. These repeats are interface validation, not new reserved calibration trials. No expensive mesh-scoring campaign is rerun and no source criterion is loosened.

The successful reporting test passes in **65.07 s**. Its measured capture/processing/check/archive loop costs **62.234829 s**, finishes `2026-12-02T05:45:18.901244+00:00` (**December2,00:45:18 Eastern**). Per supported capture: acquisition.151--1.526 s (including lazy renderer setup), actual tracking/reference/policy publication.648--1.421 s, full support checking.429--1.111 s. Simulation is paused while the owned decision runs; represented age is0. These local wall costs are not a hard deadline or a controlled latency guarantee. Each sequence also has one extra physics step for its refusal control; there are26 total fixture steps across the two sources, with24 belonging to the repeated qualification windows. No exploration/navigation loop runs.

### Failure retained and corrected

The first actual attempt at28d7b58 **fails after7.70 s** at its first bootstrap because native snapshot pose tuples differ from the JSON registration snapshot's lists. The numeric packet and source checks succeeded, but this failed invocation is not counted as a completed handoff. `actual-handoff-01/` retains its original report, XML, raw first RGB/depth/points and failure log. The correction returns JSON-native pose lists without changing numeric values/algorithms, and adds an exact JSON/registration round-trip regression. The same correction strengthens copied-packet full-mask participation and discrepancy checks. All source/reference criteria, frozen source/writer stages and allowances remain unchanged. The successful retry uses a new `actual-handoff-02/` directory; no failed artifact is overwritten.

### Regression, archive and provenance verification

Initial **163 boundary/regression checks pass in68.90 s**; corrected selection **164 pass in63.43 s**. Final focused **37 policy checks pass in26.25 s** after missing-trace/snapshot/capability and current-vs-old identity cases are added. Final broader selection **640 tests pass in79.65 s**, one already completed long Go2 transfer campaign deliberately deselected. It includes default/explicit seed and actual ICP motion, E27 handoff, E28 default intake, source/writer/camera/reference, E23 occlusion/empty-volume/representation, rank retention and map-history/navigation refusal. Patched pixel/reference/alignment premises are explicitly synthetic software fixtures and establish no source accuracy.

All **22** successful integration XML/RGB/depth/point archive hashes verify. Source pixel/point digests, full-mask counts, all eight policy/writer/capture/stage identities, matching public/registration metadata and refusal records verify. The original E28 report hash, two configuration/audit pairs and eight writer stages match the new closed policy. **18 protected source/camera/ICP/rank/default-provider/map/clearance/bridge files remain unchanged from162c423.** The initial failed report digest is preserved separately in `verification-01.json`.

Provenance passes **78 components/571 files/55 primary sources**; all **16 checker tests pass in.201 s**. New policy/test files have explicit owners and reviewed receipts; capability descriptions distinguish E27 static, E28 default candidate intake and E29 selected stepped publication. Traceability does not certify implementation accuracy or its composition. No dependency, obstacle, clearance-margin, default resolution, source/ICP threshold or risk probability changes.

Local-only evidence is `outputs/exploration-planning/independent-evidence-14/stepped-empirical-policy-01/`: both original actual attempts, successful22-file archive, boundary/regression/provenance logs, qualification/reproduction verification and publication/readback records. These are unit-test physics/render fixtures, not live exploration attempts; no exploration video is required or missing.

### Completion mapping and next interface

| Frozen E29 deliverable | Evidence / status |
| --- | --- |
| Closed stepped policy with unchanged allowances | Exact two-config/four-stage constants, E28 artifact/writer verification, changed-command/stage/domain tests |
| Actual tracking/reference -> empirical publication under source ownership | Eight unpatched positive captures, identical binding, current registration/result metadata and postcheck-only packet construction |
| Current seed bias and unsupported behavior retained | Roughly27 mm/2.5 mrad allowances; copy/JSON/replay/reset/partial/rank/refusal tests; four actual refusal controls |
| Compatible experimental surface consumer | Actual report/stage metadata and eight positive preflights; static compatibility, age/frame and free/collision/motion refusals |
| Reviewed provenance and regression/artifacts | 640 broad/37 focused/16 provenance checks; successful and failed attempt archives retained |
| Verified partial issue handoffs | Saved GitHub notes/readback recorded below; original checklists remain unchanged/open |

The user-approved immediate provider/publication step is complete in this scoped opt-in path. Next, #13 needs a real map-history interface that records each admitted insertion's frame/capture/policy and placement/surface allowances, retains correlated/common error without averaging, refuses unsupported imported/floor/trajectory history and cannot erase old uncertainty after a better current reference or backend reset. Commit only after an actual successful insertion; a partial insertion failure must not masquerade as unchanged known history. No map-history bound is supplied by this current packet.

#19 still owns the actual occupied/free/unknown update/support/conflict model and cannot clear space from a surface witness. #12 still needs default production producer/consumer registration and broader source applicability; #14 remains scoped finite evidence with explicit calibration/world/GPU gaps. #9's useful nonzero navigation/risk/live comparisons and #21's full seven-method naming/alias work remain open. No unsupported criterion is narrowed, issue closed or operational motion permission introduced.

### Verified GitHub handoff

Exact saved field notes read back on [#12](https://github.com/ThePyProgrammer/argus/issues/12#issuecomment-7336412538), [#14](https://github.com/ThePyProgrammer/argus/issues/14#issuecomment-7336413027), [#19](https://github.com/ThePyProgrammer/argus/issues/19#issuecomment-7336413477), [#13](https://github.com/ThePyProgrammer/argus/issues/13#issuecomment-7336413854), [#21](https://github.com/ThePyProgrammer/argus/issues/21#issuecomment-7336414368), [#9](https://github.com/ThePyProgrammer/argus/issues/9#issuecomment-7336414831). Original #9/#12/#13/#14/#19/#21 bodies/checklists and open states are verified unchanged. Native #14 blocking #12, #12 blocking #13 and #14/#19/#21 parent relationships are preserved. Local `publication-result.json` retains the saved bodies/readbacks. No issue closed, original criterion narrowed or commit pushed.
