# Stepped empirical allowance publication (E29 / #12 / #14)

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

Pending implementation and verification. No new successful behavior claimed by this frozen record.
