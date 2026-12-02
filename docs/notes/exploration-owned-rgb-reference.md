# Owned simulated RGB reference (E25 / #14 -> #12)

Later contributions: [E26 scene consistency and shared RGB-D](exploration-scene-rgbd-contract.md),
[E27 explicit empirical policy](exploration-empirical-provider-policy.md), and
[E28 stepped capture with actual SLAM](exploration-stepped-owned-slam.md).
The E25 measurements and limitations below remain historical results; these
continuations do not convert them into all-domain guarantees.

December1,2026 (the criteria commit was just after midnight Eastern). Start `bf3318e04b4677fb19d8faae2aa2d539b7a3d0a7`, verified clean except ignored-cache access warnings. Read AGENTS.md, independent-evidence/pose notes, E22--E24 and current #9/#12/#13/#14/#19/#21. Continue simulator-only empirical evidence. All cameras/reference panels here exist in MuJoCo, not hardware.

## Demonstrated gap and selected contribution

E24 exercised the normal Go2 capture path, but that mutable bridge has no owned capture lifecycle and its independent absolute pose remains missing. Existing `OwnedCaptureSession` already enforces cooperative writer/capture/decision identity; existing `estimate_rgb()` can compute an independent-of-ICP surveyed-marker pose. They have not been composed into one per-capture reference output. **Close that integration gap**, with finite pose evaluation and refusal semantics; do not add another conditional enclosure refinement or claim completion of operational #14/#12.

Implement an opt-in `OwnedRGBReference` that runs actual RGB decoding/PnP inside the existing session's single-use `decide()` transaction. Accept only the source-owned immutable `OwnedCapture`, bound nominal intrinsics, immutable authored reference coordinates, named robot/camera/world and artifact identities. No pose estimate, ICP seed, simulator transform, depth points, projected corners or map is an estimator input. Rejected inputs must not return a cached candidate. An algorithm failure still spends the capture token.

Output: independently computed **empirical pose candidate** tied to the exact cooperative-owned capture decision, or explicit unavailable/invalid status. Candidate pose is `world_from_camera`, translation in metres, orientation as a proper3x3 rotation. Capture source/lifecycle/configuration/clock/robot/camera/epoch/sequence and RGB/depth byte digests remain visible; survey/intrinsics/reference artifact identity is retained separately. No operational translation/attitude/point bound, historical-map zero, free-volume or motion permit is created. Empirical validation criteria are not certified bounds or fitted per-capture allowances. Existing strict map gates and E23 still refuse the result.

Binding claim: exact pending in-memory capability, immutable bytes and same owned simulation epoch throughout decoding/PnP/decision. This is stronger than the prior caller-declared RGB/proof metadata, but scoped to cooperative owned writers. It does not verify malicious driver/cached GPU pixels, reference metrology, all global associations/rooms or integration into the exposed production bridge. The existing session implementation remains unchanged; no private simulator handles leave it.

## Frozen source and evaluation domain

1. Use existing decoder `edge_lines_half_tls`, DICT_4X4_50, SQPNP and existing noncoplanar/positive-depth/reprojection checks. No method fallback, post-observation tuning or conditional-proof radius substitution. Require the **exact four authored IDs20--23**; a3-marker fit after dropout is unavailable in this reference's domain. Keep unknown/duplicate IDs, failed edge refinement and ambiguous PnP refusal. No subset dropping to pass.
2. Nominal camera1920x1440, vertical FOV70, source camera axes unchanged. Previous empirical RGB work motivates this declared choice; it is not evaluated as a fresh resolution selection. This differs from E24's320x240 depth domain: no resolution transfer, combined point bound or production quality change is inferred. Save source/intrinsic/reference/texture/configuration hashes and actual wall costs. Use16 scoped OpenCV workers only in the unit harness, restoring global state afterwards. Library code never changes workers.
3. Build the actual Go2 body/camera and assets using `build_multi_robot_scene()`, merged with the unchanged connected_rooms environment. Add four noncontact reference panels only to these test fixtures; do not alter/remove any original obstacle or production scene. Session starts in model-default joints with no settling or physics, not E24's standing-joint setup. Camera remains the Go2 mount `(0.4,0,.05)`/authored axes. Other robot B stays at(-4,2,.3), yawpi, and is registered to test camera isolation; its positive reference domain is not evaluated.
4. Authored anchor camera pose is position(-3.6,-2,.35), columns `[(0,-1,0),(0,0,1),(-1,0,0)]` in world coordinates, matching A base(-4,-2,.3), yaw0. Panels are fixed in that authored world for all observations; never recenter them on actual pose. Local centres in this anchor's camera axes are `(-.65,.65,-1.6),(.65,.65,-2.0),(-.65,.10,-2.4),(.65,.10,-2.8)` for IDs20--23. Black marker size.4 m, white-border panel size.6 m, code texture512px with128px quiet border on every side; closed backing extends localz=-.002. Encoded corners TL/TR/BR/BL at local offsets(-.2,.2,0),(.2,.2,0),(.2,-.2,0),(-.2,-.2,0). World reference is computed from these authored values, never compiled camera/geom truth. MuJoCo compiled/model accuracy and rendering/calibration remain shared assumptions.

Before acquisition, implementation pins4 offscreen samples,112/64 slices/stacks,4 quads, disabled shadow map and emissive marker material, following the existing marker fixture's photometric setup. Reference panels add no contact masks. These explicit fixture choices are not a new production sensing domain or a post-outcome quality selection.
5. Preserve no prior poses as development inputs to this campaign. Freeze the six new A base states below; one owned source/session per state, one normal valid capture/decision per state. No live exploration. Test-only independently compiled model/data may read camera truth **after estimation**, offline scoring only; the owned source exposes none. These are deterministic simulator observations with shared configuration/model, not independent trials/population risk estimates.

| Reserved ID | A base position (metres) | A yaw (radians) |
| --- | --- | --- |
| o-left | (-4.025,-2.015,.305) | .012 |
| o-right | (-3.970,-1.982,.292) | -.016 |
| o-forward | (-3.955,-2.012,.310) | .021 |
| o-back | (-4.040,-1.975,.295) | -.023 |
| o-upper | (-4.010,-2.030,.322) | .008 |
| o-lower | (-3.985,-1.990,.280) | -.011 |

6. Frozen empirical accuracy criteria: every valid reserved capture must yield all four IDs, a candidate and **Euclidean translation error<=.002 m** and **SO(3) geodesic attitude error<=.0005 rad**. Score every failure/unavailable view and wall cost, no tail/case/marker omissions. Require exact capability consumption/binding and unchanged simulation epoch. The approved10 ms simulated-age policy is preserved; the transaction's logical clock must not advance. Report wall work separately, without asserting GPU freshness or an independent clock-error bound.
7. Fault checks before campaign: missing/wrong capture type, source/camera/robot mismatch, forged/relabelled/replayed/superseded token, source configuration/intrinsics mismatch, reset/step/control invalidation, close, decoding failure, missing/unknown/duplicate markers, mutation of caller-owned survey/intrinsics and nonfinite/malformed candidate outputs. Verify a consumer failure still consumes once, serialized records cannot redeem a capability and later success does not revive a rejected capture.
8. Scene/render faults: retain separate actual source captures with marker23 removed and with all panels removed. They must return unavailable, never a previous pose, while binding may be verified. Attempt wrong-camera and pre-reset-token decisions and retain their explicit refusals. These may reuse one reserved state's scene as fault fixtures; they are not additional heldout accuracy cases. A forged renderer/correctly relabelled cached frame remains outside the owned GPU freshness claim, as existing tests demonstrate.
9. Common reference bias/wrong-world counterexample: a caller-authorised survey shifted6 m can produce a plausible shifted pose from the same pixels. Do not claim that reprojection, byte binding or this candidate detects dishonest/common-mode survey coordinates. Record reference identity and the limitation; retain unavailable metric/navigation status even on a successful pose. Missing target-frame/artifact/configuration identity is refused, but authenticated-world/survey metrology is not fabricated.

## Implementable handoff and ownership

`OwnedRGBReference` receives a specific `OwnedCaptureSession` and immutable survey/intrinsic context. An explicit expected source configuration digest must match, dimensions and nominal calibration must be well formed, and source `decide()` enforces actual ownership. Successful output includes the session's genuine binding receipt and a pose candidate; failed decoding still includes its binding, while a rejected capability includes no successful receipt/candidate. Publication is unregistered/opt-in, not replacement of `DepthOnlyEvidenceProvider` or `MultiRobotBridge`.

#12 can use this concrete acquisition-to-reference boundary when it implements a reviewed empirical provider; it still needs complete pose/source/mount/domain/association validity and estimate/reference discrepancy rules. No ICP correction or initial seed certification occurs. #13 owns uncertain camera-to-map placement, old-map/history/correlations, mount-to-body conversion and future motion. #19 receives no first-visible/empty-space/collision assertion from a pose candidate. #21 descriptions must say candidate plus scoped owned binding, not absolute accuracy certificate or integrated live-navigation source. Original issue checklists/states remain open unless their full criteria are actually supported.

## Artifacts and validation

Before acquisition commit criteria, implementation and meaningful fault tests. Run campaign in a fresh directory with an explicit per-test timeout180 s (repository default30 s is inadequate for a multi-source render campaign). Save partial JSON before acquisition/after each view, XML/reference/asset byte identities, all source-owned RGB/depth captures and candidate/binding results, exact case definitions, scoring truth in a separately labelled offline archive, stage/wall costs and finish timestamp. Never overwrite failed attempts. Unit renders require no exploration video; any future live validation must use the mandated fresh-directory video workflow.

Run affected landmark, capture, source/map refusal, rank/provider/consumer and bridge regressions plus provenance inventory/checker tests. Preserve protected production source/geometry/margins. Do not rerun old lengthy resolution/conditional-proof/source-transfer campaigns for unchanged code.

- [x] Implement the owned RGB reference adapter and meaningful refusal/immutability/transaction tests.
- [x] Acquire and report all six frozen simulated-Go2 reference cases and actual dropout/background/reset/camera controls, with every failure retained.
- [x] Crosscheck archives, update provenance/capabilities and publish verified #14/#12/#19/#21 contributions and #13 ownership.
- [ ] Deliver complete empirical provider/map/motion evidence. This integration alone cannot close #14/#12/#13/#19/#21/#9.

## Acquisition/archive correction before final verification

Implementation `978dd81` follows criteria `c8e3090`;33 pre-acquisition fault/fixture checks pass. The first reserved campaign produces six valid candidates meeting2 mm/.5 mrad and all seven control outcomes. Review then finds four control captures' pixel arrays were not archived, although their results/metadata were recorded. Preserve `campaign-01/` and its complete accuracy/control report, explicitly label its control-pixel archive incomplete. Add missing capture archives only; do not change the adapter, estimator, survey, case poses or accuracy criteria. Replay the identical campaign into `campaign-02/` for a complete archive. This is a regression/archiving replay, **not new held-out cases**. Compare original/replayed RGB/depth and candidate poses and retain both reports; the second run cannot replace the original validation history.

## E25 results: capture-bound empirical reference candidates

### Explain it to me like I'm 10: before and after

The earlier camera test checked surface dots, and the earlier marker test could estimate a camera pose. Now the marker calculation runs inside a source that owns its pictures and only lets each picture be used once before the simulated world changes. It can say which capture produced its answer. It still cannot prove that a supplied landmark map is honest or that the graphics driver returned fresh pixels.

| Ordered event | Before E25 | After, actual execution |
| --- | --- | --- |
| 1. Get pose input | RGB landmark candidates and owned captures exist separately | **Actual owned Go2-camera RGB goes directly to existing decoder/PnP inside `decide()`** |
| 2. Bind result | Earlier RGB/proof metadata only caller-declared | **Genuine owned session/capture/bytes/epoch/clock receipt**, scoped to cooperative writers |
| 3. Handle bad capture | No adapter joining ownership and estimator | **Replay/reset/wrong camera refuse before decoding; algorithm failure still consumes once** |
| 4. Score independent pose | Prior authored-camera fixtures | **All six new Go2-mounted reference cases meet frozen empirical targets** |
| 5. Detect bad reference coordinates | Missing global/survey evidence | Still missing: **6 m common survey bias produces a plausible wrong candidate**, with no operational authority |
| 6. Admit map/motion | Actual provider/gates unavailable | Same; **no source/pose certificate, historical zero, free-space or motion permission** |

### Code changes (TL;DR)

Criteria `c8e3090`, implementation `978dd81`, archive-only correction `139438c`, all local/unpushed. `src/slam/owned_rgb_reference.py::{OwnedRGBReference,OwnedReferenceResult}` freeze nominal survey/intrinsics/context by value, require explicit matching configuration identity and produce only empirical candidates or invalid/unavailable records. `evaluate()` calls the unchanged session's real `decide()`; exact marker set, pixel/pose validity and JSON-finite outputs are checked. No seed/current estimate/depth/truth input or candidate cache exists. Successful and failed algorithm decisions carry the real source receipt; refused capabilities carry neither a successful binding nor candidate. Public snapshots cannot mutate stored context/pose.

`tests/slam/test_owned_rgb_reference.py` exercises genuine session capability checks with isolated fake renderer/estimator fixtures, including wrong source/camera/robot, forged/serialized/superseded/replayed tokens, reset/step/control/close invalidation, missing/unknown/duplicate markers, failed refinement/ambiguity, exact landmark-set requirement, malformed/nonfinite outputs, context mutation, dimension mismatch and spending after exceptions. These are synthetic fault/conformance premises, not calibrated camera trials.

`tests/slam/test_owned_rgb_reference_campaign.py` builds actual Go2 cameras/assets and unchanged connected-room obstacles, adds fixed authored noncontact panels, invokes the owned source at1920x1440, and reads a separate scoring model's truth only after estimation. Existing session, landmark algorithms, exposed production bridge, provider, map/guard/rank/robot model code remain unchanged. This is a prototype capture path with a Go2-mounted camera, not migration of the mutable production bridge.

### Frozen reserved outcomes

| Case | Translation error (mm) | Attitude error (mrad) | 2 mm /0.5 mrad criterion |
| --- | --- | --- | --- |
| o-left | .158848 | .039766 | Pass |
| o-right | .110762 | .045704 | Pass |
| o-forward | .045381 | .021858 | Pass |
| o-back | .061334 | .025927 | Pass |
| o-upper | .095817 | .047195 | Pass |
| o-lower | .040762 | .022677 | Pass |

All six original observations produce the exact four-marker set and a genuine cooperative-owned decision receipt. No candidate/refinement fallback, pose/marker/case omission, threshold fitting or post-evaluation source change occurs. These are **six dependent simulator cases**, not a calibrated confidence interval or accuracy guarantee. The archive replay has **bit-identical RGB, depth, candidate poses and scored errors** in all six cases; it supplies no new independent trials.

The seven controls pass their specified expectations:

- Replayed token, other camera and pre-reset capture: invalid before decoding; no candidate/binding reused.
- New lifecycle capture: new genuine binding/candidate; this does not reset any navigation map or rank history.
- Removed marker23: unavailable `required_landmarks_missing` despite a possible3-marker fit, with a genuine consumed-capture binding.
- Background-only image: unavailable `insufficient_distinct_landmarks`, with a genuine consumed-capture binding.
- Authorised-but-biased survey coordinates: a **5.999977535 m** camera translation error remains a plausible candidate. This control passes by exposing the limitation and preserving null bounds/permission, **not by detecting/correcting the wrong survey**. Context/configuration identity is not metrology/global-world attestation.

### Validation, timing and archive evidence

**401 regressions pass in23.26 s**, two completed long campaigns deselected. Selection includes33 new adapter/fixture cases, existing landmark extraction/PnP, owned capture/freshness/reference audits, conditional-RGB adapter, source/map refusal, numerical rank/history, pipeline/provider and map-consumer regressions. The earlier30/31/33-case development runs pass and are retained; they are repeated software checks, not added calibration trials.

Both campaign reporting tests pass: original **20.80 s** (15.028452 s acquisition/control/scoring/archive loop), replay **541.94 s** (539.701494 s loop). Original finishes `2026-12-01T05:08:45.724749+00:00`, replay `2026-12-01T05:19:58.510107+00:00` (December1,00:08:45/00:19:58 Eastern). The replay's `o-lower` total case takes **529.407394 s**, while its separately measured reference transaction takes **19.914 ms**. The extra wait is not localised within source setup/capture/archive/scoring/cleanup; no cause or repeatability claim is invented. The nominal180 s test timeout did not prevent this observed total, and a passing test is not a hard response-time guarantee. No further timing rerun is justified under the approved simulation-age contract.

The six original `evaluate()` calls cost18.068--36.774 ms; replay12.990--19.914 ms. These exclude capture, model/renderer setup, archiving, separate scoring and cleanup; they are **not end-to-end sensor latency**. Every decision remains in the exact owned simulation epoch with represented simulation age0. The approved10 ms simulation-age policy and separate wall reporting are unchanged. No GPU stale-pixel guarantee or independent clock/metrology enclosure follows from the receipt.

Independent archive verification checks all22 original and30 complete-replay archive hashes, manually reconstructs all13 recorded configuration/pixel digest records (12 unique captures; replayed-token control references the original exposure), verifies20 source asset byte identities and confirms all six replayed images/depth/poses/errors match exactly. Four generated panel PNGs are saved separately; sixteen Go2 assets remain pinned to repository bytes. Twelve protected production/capture/landmark/map/guard/rank/model files match baseline `bf3318e`. The new candidate output and every archived result remain rejected by E23/current metric consumers as positive actual-source evidence.

Provenance passes **75 components/556 files/55 primary sources**; all **16 checker tests pass in.263 s** at final source content. No new dependency, core acquisition/solver change, margin/obstacle change, seed certification or rank reset. OpenCV16-worker scope is restored in both campaigns. All new images are unit renders, zero physics/settling/live exploration steps; no exploration video is required or missing. Existing regression fixtures retain their own unit simulations.

Local-only `outputs/exploration-planning/independent-evidence-14/owned-rgb-reference-01/` preserves original/replay reports/logs/XML/NPZ captures and separate scoring truth, `campaign-01-status.json` recording incomplete initial control pixels, complete control archives, `reference-assets-01/`, `verification-01.json`, and fault/regression/provenance logs. The first report is unchanged. This correction completes archiving, not a new source validation population.

## Handoff and explicit remaining blockers

#14 now supplies a **working capture-bound RGB reference candidate interface**, finite Go2-case accuracy results and scoped ownership refusal evidence to #12. It does not yet supply a reviewed empirical accuracy allowance/provider. The1920x1440/panel/default-joint/owned-source domain differs from E24's320x240/no-panel/standing-joint/mutable-bridge domain. Their manifests cannot silently compose into one pose-plus-point bound.

Next integration must pin the actual permitted survey/world/configuration/calibration domain, distinguish authorised nominal references from wrong/common-mode references, and unify the intended owned RGB/depth acquisition domain before a positive empirical provider policy is implemented. Unknown GPU/cached-pixel faults, source/mount/association/model errors and production writer exposure stay explicit. Do not repeat the same pose renders or extend conditional enclosure mathematics without resolving one of those named premises.

#12 owns that positive provider/policy and estimate/reference error treatment. #13 retains map placements/history/correlations, mount/body and future-motion evidence; no scalar history zero is inferred. #19 still needs explicit occupied/free/unknown semantics and cannot infer empty prefixes/physical collision clearance from this pose. #21 gains truthful prototype capability descriptions, not completed naming/alias migrations. Original #14/#12/#13/#19/#21/#9 checklists remain open and unchanged.

### Verified GitHub handoff

Published/read back exact saved notes on [#14 source contribution](https://github.com/ThePyProgrammer/argus/issues/14#issuecomment-7301823153), [#12 provider interface](https://github.com/ThePyProgrammer/argus/issues/12#issuecomment-7301823583), [#19 mapping limits](https://github.com/ThePyProgrammer/argus/issues/19#issuecomment-7301823987), [#21 capabilities](https://github.com/ThePyProgrammer/argus/issues/21#issuecomment-7301824334) and [#13 history/motion ownership](https://github.com/ThePyProgrammer/argus/issues/13#issuecomment-7301824738). Original #9/#12/#13/#14/#19/#21 bodies/checklists and open states remain unchanged. Native #14 blocking #12, #12 blocking #13 and #19/#21 parent#15 are verified. Local `publication-result.json` retains exact saved notes/readback. No issue closed or commit pushed.
