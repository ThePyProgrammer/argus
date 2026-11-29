# Issue #14 partial evidence and design decision D14-1

November 28, 2026. **#14 remains open and blocks #12.** No producer currently
supplies a justified independent calibration, reference or capture attestation.
The inventory and a conditional feasibility analysis are complete; an operational
independent-evidence bundle is not delivered. #9/#12/#13 remain open.

## Explain it to me like I'm 10: before and after

We checked where the robot's numbers come from. Its depth camera, starting
position and mounting drawing all come from the simulator/model. A timestamp
says when the program thinks it captured a picture; it does not prove the
picture is new. More agreement between these inputs cannot rule out a shared
wrong ruler or an identical room.

The proposed additional check is a separately justified position and tilt at
every capture, plus camera/mount calibration and trustworthy capture identity.
We tested what those inputs **could** distinguish if their error limits were
valid. We have not acquired those inputs, proved an available device can meet
the targets, or enabled movement. An enclosure is a region guaranteed to contain
the true value under its checked assumptions; a synthetic region is only a
mathematical test input.

| Ordered event | Before (`f37c4d7`) | After (`f9e107b`, actual execution unless labelled proposed) |
| --- | --- | --- |
| 1. Trace sensor inputs | Missing evidence listed broadly | **Producer-by-producer inventory**, including default-FOV SLAM setup, simulated IMU only on single-robot capture, and truth-based locomotion state |
| 2. Choose evidence requirement | Several possible additional inputs | **D14-1 proposes four required functions**: camera calibration, mount metrology, per-capture independent pose, and capture/time/domain binding; no device selected |
| 3. Test ambiguities | Thirteen indistinguishable-input fixtures | **Offline hypothetical independent measurements distinguish all 13**, conditional on real source enclosures; no physical observations obtained |
| 4. Compute useful scale | No positive bound from available inputs | **Synthetic restricted-domain budget: 19.7002 mm**, under a frozen 25 mm screen; excludes old maps and future motion |
| 5. Produce runtime metric evidence | Unavailable, seed explicitly uncertified | Same unavailable provider and uncertified seed; all 13 synthetic lifecycle checks retain null bounds |
| 6. Admit map/motion | Missing bounds stop; rank loss permanently disables | Same production behavior; no source, margin, obstacle or gate changes |

## How the current system works

`src/bridge/sim_bridge.py` and `multi_bridge.py::_capture_frame()` render axial
metric depth, sanitize it with `clean_metric_depth()`, and publish nominal fixed
mounting plus simulated camera truth. `ExplorationEpisode.from_scenario()`
passes default-70-degree `CameraIntrinsics.from_fov()` to SLAM; the current Go2
camera is also authored at 70 degrees. Reading compiled FOV in a different
bridge helper does not change this actual SLAM producer path.

`SLAMPipeline.process_frame()` seeds from simulator truth once, unprojects depth,
matches the last accepted cloud, and chains accepted relative transforms.
`DepthOnlyEvidenceProvider.observe()` receives lifecycle/time/support information,
never an independent reference or calibration envelope. It correctly cannot
supply metric bounds. `PoseChainSupport` retains permanent rank-loss protection;
the separate map consumer refuses missing/invalid/stale/empirical evidence.

Symbolic current algorithm, abridged pseudocode:

```text
nominal depth/calibration + uncertified simulator-assisted seed -> ICP estimate
accepted rank loss -> persistent navigation/map-insertion refusal
no independent error evidence -> unavailable bounds -> stop
```

The full nine-row evidence table, checkable assumptions, counterexample coverage,
derivations and frozen numerical domain/age/error targets are in the repository's
`docs/notes/exploration-independent-evidence-design.md` (local, unpushed).

## Code changes (TL;DR)

Small local commits, **not pushed**, so no public implementation commit/artifact
URLs are claimed:

- `7e1fc4f`: `exploration-independent-evidence-design.md` inventories translation,
  attitude, depth, rays, mount, freshness, association, accumulated bias and motion
  provenance; freezes D14-1 and numerical analytical targets before evaluation.
- `f9e107b`: `scripts/independent_evidence_analysis.py` tests conditional translation/
  SO(3)/point enclosures, disjoint evidence sets, age including clock error, and
  a restricted-domain budget. Report labels all positive inputs synthetic and
  never emits `certified_upper_bound` or feeds them into a live provider.
- `f9e107b`: `tests/slam/test_independent_evidence_analysis.py` scores independent
  constructed truths against those inequalities, including pi rotations, joint
  ray/depth errors, closed-set equality, invalid inputs and shared bias.

Representative actual added return expression from `translation_enclosure()`;
abridged diff, validation/context omitted:

```diff
+    result = float(np.linalg.norm(estimate - reference)) + radius
```

This is conditional mathematics, not source attestation. The proposal bounds
the existing estimate using independent-source radius plus estimate/reference
disagreement. It does not correct the estimate. Per-capture anchoring could
avoid deriving a global ICP association/chain-error certificate; sparse anchoring
would still require independently bounded increments and accumulated bias.

## Implementation plan: remaining operational work

1. Under D14-1, acquire versioned camera/depth/ray and mount calibration with
   reference metrology, domain and fault envelopes. Two known distances identify
   affine scale/offset only under an affine model; they do not certify noise,
   nonlinear behavior or materials. A frontal plane alone does not calibrate rays.
2. Provide a uniquely referenced, independently enclosed camera pose at **every**
   admitted exposure, including initial capture, and a trustworthy exposure-to-
   reference/decision binding. Identify survey/common-mode faults, clock error,
   occlusion/false identity, dynamic objects and dropouts. Existing simulator
   truth, requested velocities and uncalibrated IMU are insufficient substitutes.
3. Only after those artifacts exist, extend the typed provider in
   `src/slam/uncertainty.py` under #12/#14 with real artifact/domain/lifecycle
   validity checks. Expired/missing/bad identity or calibration => unavailable;
   later good references never clear the permanent rank-loss latch.
4. Coordinate #13's map ledger, inverse-mount heading and full stopping/future-
   motion propagation. Freeze real reserved-case and useful-motion criteria
   under #9 before live evaluation; use the required new-directory video workflow.

## Validation and completion evidence

Starting revision `f37c4d76e7c6445be515b59c632433ea3f6b5137` verified clean except
Git access warnings for two ignored cache/output directories. Criteria committed
at `7e1fc4f`; analysis/test sources validated and committed as `f9e107b`. No runtime
source changed. Installed MuJoCo 3.6.0 renderer source and Open3D 0.19.0 inspected;
no package installation or sensor/backend change.

**76 focused tests passed in 15.37 s**, no failures or skips. Selection: new
analytical tests, existing SLAM evidence/provider and rank-support tests, and
exploration metric-consumer tests. This covers permanent rank-loss protection,
seed/rejection/reset identity, actual controlled ICP fixtures and rejection of
invalid/stale/empirical inputs. Windows IPC transport, full live episodes,
physical sensing and old-map integration are excluded from this run.

Local-only artifacts under
`outputs/exploration-planning/independent-evidence-14/`:
`analytical-01.json`, `analytical-01.log`, `focused-01.log` and before-publication
GitHub snapshots. The analytical report takes **0.2394727 s** excluding interpreter
startup; this is not a bound on source latency or physical performance.

| Original #14 completion criterion | Evidence / status |
| --- | --- |
| 1. Inventory independent inputs and ambiguity coverage | Complete inventory: existing inputs are nominal/model, simulator diagnostics or missing independent envelopes; nine-row producer table records gaps |
| 2. Freeze bundle and quantitative domain/age/error/latency targets | Complete **proposal/analytical freeze**, `7e1fc4f`: four functions, 0.2–3.5 m axial domain, ray norm <=1.4, 5 m nominal range, 10 ms age including clock uncertainty, explicit pose/sensor/mount targets and 25 mm necessary screen; no device feasibility asserted |
| 3. Supply genuine versioned artifacts and runtime validity | **Incomplete**: none acquired; production remains unavailable |
| 4. Paired-world and missing/expired/invalid/common-bias/rank validation | **Partial**: 13/13 hypothetical distinguishing witnesses, all 13 current-provider records unavailable with null bounds; boundary/shared-bias tests and existing consumer/rank regressions pass. No acquired-source fault attestation or artifact-expiry validation exists |
| 5. Reserved results/exceedances/unavailable/runtime/dependencies | **Partial**: predeclared analytical boundaries pass; unavailable 13/13 synthetic lifecycle cases. No physical reserved trials or calibrated bounds; physical exceedances and source latency **not available**, not zero |
| 6. Deliver usable independent evidence to #12 | **Incomplete**: conditional derivation only; #14 still blocks #12 |

Computed **synthetic** allowances: point 2.1002 mm, one-scan placement
13.10019964 mm, body origin 6.599999964 mm, combined 19.700199604 mm. The remaining
30.299800396 mm of the unchanged 50 mm comparison budget is not permission to
ignore historical-map/mount-heading/future-motion terms. Proposed limits are
requirements, not measurements, certified maxima or probability statements.
There were **zero physical trials**; constructed cases share fixtures/parameters
and are not independent sensor-calibration trials or globally held-out data.

No fresh live attempt: unchanged runtime and absent evidence would only repeat
the existing immediate stop. No new coverage, duration, contact/fall or motion
results are claimed; no new video is required/missing. Historical videos remain
in the prior pose-evidence validation notes and are not new evidence for #14.

## Follow-ups and remaining limits

- [#14](https://github.com/ThePyProgrammer/argus/issues/14) must acquire and verify
  the four bundle functions. **Additional independent evidence is necessary**
  under the retained deterministic absolute contract; a hardware selection is
  still open. Shared bias in a supposed independent reference can defeat the
  proposal unless its own enclosure covers that bias.
- [#12](https://github.com/ThePyProgrammer/argus/issues/12) needs the operational
  provider and real evidence delivery. [#13](https://github.com/ThePyProgrammer/argus/issues/13)
  owns old-map history, body mounting/heading and complete future-motion checks;
  it continues to depend on #12.
- [#9](https://github.com/ThePyProgrammer/argus/issues/9) retains the current
  absolute deterministic risk contract and useful nonzero-navigation gate.
  D14-1 is a proposed acquisition route, not approval of hardware or a new risk
  policy. Relative/joint-clearance or probabilistic policies need an explicit
  separate decision there. [#11](https://github.com/ThePyProgrammer/argus/issues/11)
  retains wider real reserved/repeatability evaluation; #10 retains classification.

No issue is resolved or closed, no parent acceptance criterion narrowed, and
no simulator truth, fake certificate, obstacle removal or reduced margin enables
production motion. Implementation commits/artifacts remain local unless
separately pushed; the GitHub field notes can document them without inventing
public code or video URLs.
