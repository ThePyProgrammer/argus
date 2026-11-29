# Absolute pose/sensor evidence investigation — Issue #12

November 28, 2026. Starting revision `ea5b70e` (the successor to `a842242`
changes issue-resolution documentation only). No tracked or visible untracked
changes before editing; Git warns about inaccessible ignored pytest directories.
Read current GitHub #9/#12/#13 bodies, comments and native relationships:
#12 blocks #13; both are open children of #9. No comments existed at inspection.

## Frozen investigation criteria

Committed before new analytical, replay, regression, or live outcomes. These
criteria scope this investigation; they do not replace #12's operational
completion checklist or #9's useful-motion integration gate.

1. Preserve deterministic paired-input fixtures for initial translation and
   attitude ambiguity, unknown depth scale and offset, intrinsic and mounting
   errors, repeated-geometry correspondence ambiguity, frozen observations,
   weak geometry, accumulated drift, and correlated observations. Exact
   ambiguities must agree to at most `1e-6 m` in generated depth (or `1e-12`
   for double-precision algebra), while hypotheses for pose/point placement
   differ by at least `0.01 m` or `0.01 rad`. State each fixture's assumptions.
   For real full-rank frozen/repeated/scale registrations require rank 6,
   fitness > 0.99 and residual < `1e-6 m`; a plane must remain rank deficient.
   These are counterexamples, not estimates of failure prevalence.
2. Derive what depth ICP can establish under bounded sensor error, a justified
   starting reference, correct association, and bounded nonlinear remainder.
   Identify which assumptions current inputs cannot check. Do not claim a
   confidence level without a calibrated joint distribution or a certificate
   from fitness, rank, residuals, or observed maxima. Use worst-case addition
   for dependent bounded increments; explicitly exhibit common bias that
   does not decrease with repeated samples.
3. Implement a typed production evidence interface for pose and sensor evidence
   with units, observation/reference timestamps, seed provenance, reset identity,
   explicit unavailable/invalid states and missing assumptions. Keep ownership
   of historical map allowances in #13; publish no invented zero map history.
   With present inputs, all metric bounds remain unavailable, even at seed.
   Rejections retain the accepted reference; a good later match cannot repair
   rank loss or missing absolute evidence. Malformed/backward times must not
   produce valid evidence or non-JSON numbers. Never pass simulator truth into
   the provider. Existing simulator-assisted seed behavior is unchanged.
4. Test pipeline/provider/consumer behavior and existing permanent rank-loss,
   reference retention, per-robot independence and observer neutrality. No
   margin, geometry, floor/obstacle, controller or registration-threshold changes.
   The adapter to the existing map consumer stays unavailable; compatible
   *certified* provider-to-ledger integration remains a #12/#13 deliverable.
5. Offline, compare the preserved connected-101, clutter-101 and clutter-102
   rank-only and all-stop baselines. Hash archives; report evidence availability,
   missing-input limitations, runtime and empirical translation/attitude/range
   diagnostics. Reserve connected-102 and clutter-103 archives if available,
   before reading their diagnostic results. Do not fit a bound or count dependent
   scans as independent calibration trials. If unavailable, report missing
   reserved evidence. An unavailable provider has no bound to test for
   exceedances: report `not applicable`, never zero exceedances or calibration.
6. No live run is required to establish these ambiguities. If production output
   changes, run the unchanged-parameter connected_rooms/101/5 s,
   cluttered_room/101/16 s, cluttered_room/102/16 s matrix through
   `scripts/validate_exploration.py`, each in a new directory with scan recording.
   Expected outcome: missing evidence, 0.00 s, no admitted navigation map and no
   useful progress. Verify every coverage video and compare actual durations,
   coverage costs, contacts/falls and initial states to preserved baselines.
   All-stop outcomes cannot complete #12 or demonstrate moving-robot safety.
7. Record a concrete independent-evidence follow-up, checking existing issues
   first. Update #12 with partial field notes, checklist evidence and remaining
   blockers; keep #12/#9 open. Do not select or install a new sensor/backend in
   this investigation.

## Evidence ownership and operating domain

The present backend consumes sequential metric-looking axial depth images,
nominal pinhole intrinsics and optional fixed body/camera mounting. Its initial
pose is simulator assisted, without an error certificate. It has no trusted
live pose, certified noise/bias envelope, observation freshness attestation,
association uniqueness proof, or initial-reference uncertainty certificate.
The investigated model assumes rigid static surfaces and synchronized frames;
the current interface does not establish those assumptions either.

Pose/sensor evidence owns absolute camera translation (3D Euclidean metres),
attitude (SO(3) geodesic radians), and measured-point error (3D metres in camera
coordinates, including intrinsics). Body mounting uncertainty is a separate
missing assumption; a camera-pose bound cannot silently certify body pose.
All accepted increments and the starting reference must be covered. A reset
creates a new localization lifecycle, not permission to reuse an old map.
#13 owns prior/imported maps, admitted floor/obstacle/trajectory history, and
body/motion propagation. #9 owns the risk policy and combined integration;
#11 owns broader calibration/evaluation. The existing flat map certificate
cannot be populated from current depth-only evidence.

Evidence classes are distinct: empirical measurements describe recorded cases;
probabilistic statements need a declared joint model, confidence and operating
domain; certified upper bounds need a derivation and checked assumptions.
Unavailable/invalid evidence belongs to none of these accuracy classes.
