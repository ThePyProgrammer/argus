"""D14-13 measured-input transfer, final-time refusal and isolated RGB renders."""
from dataclasses import replace
import hashlib
import json
import os
from pathlib import Path
import time
from types import SimpleNamespace

import cv2
import numpy as np
import pytest

import src.slam.rgb_proof_diagnostic as diagnostic
from src.bridge.sensor_types import CameraIntrinsics
from src.slam.enclosure_intervals import Interval
from src.slam.landmark_reference import LandmarkCandidate
from src.slam.pose_enclosure import PoseEnclosureResult
from src.slam.radial_pose_refinement import FixedRadialWeights
from src.slam.reference_evidence import (
    ARTIFACT_VERSION, BUNDLE_VERSION, CAPTURE_VERSION, UNITS, ROLES,
    ReferenceAuditContext, ReferenceEvidenceAuditor, configuration_sha256, rgb_sha256,
)
from src.slam.rgb_proof_diagnostic import (
    DiagnosticAssociation, DiagnosticCapture, DiagnosticPremises, RGBProofDiagnostic, SimulationClock,
    measured_model, run_rgb_proof_diagnostic,
)
from tests.slam.test_landmark_reference import observations, survey
from tests.slam.test_pose_enclosure import around, domains
from tests.slam.test_reference_evidence import pack, put_artifact


pytestmark = pytest.mark.timeout(180)
CAMERA = CameraIntrinsics.from_fov(1920, 1440, 70.)


def premises():
    return DiagnosticPremises(CAMERA, around([CAMERA.fx, CAMERA.fy, CAMERA.cx, CAMERA.cy], .0001),
        (DiagnosticAssociation('survey-A', {k: around(v, 1e-6) for k, v in survey().items()}, domains()),),
        .1, 'synthetic-world-A')


def context():
    return ReferenceAuditContext('camera-A', 'synthetic-world-A', 'life-A', 'domain-A', 'clock-A',
        configuration_sha256(dict(synthetic_only=True, width=1920, height=1440)), 1920, 1440)


def metadata(rgb, *, exposure, received, sequence=0, expiry=None, clock_error=0.):
    ctx = context()
    capture = dict(version=CAPTURE_VERSION, **ctx.bindings(), image_shape=ctx.image_shape,
        source_id='synthetic-render-only', capture_id=f'capture-{sequence}', sequence=sequence,
        exposure_at_s=exposure, received_at_s=received, clock_error_s=clock_error, rgb_sha256=rgb_sha256(rgb))
    case = dict(bundle=dict(version=BUNDLE_VERSION, bundle_id=f'bundle-{sequence}', **ctx.bindings(),
        image_shape=ctx.image_shape, capture=capture, artifacts={}), payloads={})
    for role in ROLES:
        support = pack(dict(synthetic_only=True, role=role, independent_error_evidence=False))
        support_hash = hashlib.sha256(support).hexdigest()
        case['payloads'][support_hash] = support
        artifact = dict(version=ARTIFACT_VERSION, artifact_id=role + ':synthetic-v1', role=role,
            evidence_class='conditional_analytic', source_id='synthetic-render-only', source_revision='fixture-v1',
            **ctx.bindings(), image_shape=ctx.image_shape, units=UNITS, valid_from_s=0.,
            valid_until_s=received + 10. if expiry is None else expiry, supporting_sha256=support_hash)
        put_artifact(case, role, artifact)
    return DiagnosticCapture(rgb, pack(case['bundle']), case['payloads'], 'simulated')


def candidate():
    points = {str(k): p.tolist() for k, p in reversed(observations(intrinsics=CAMERA))}
    return LandmarkCandidate(np.eye(4), 'test_only', dict(observed_corners=points))


def test_measured_corner_order_and_all_branches_are_transferred_without_pose_prior():
    p = premises()
    room = DiagnosticAssociation('other-room', {k: v + [6., 0., 0.] for k, v in p.associations[0].marker_points.items()},
        domains(offset=6.))
    p = replace(p, associations=(*p.associations, room))
    measured = candidate()
    model = measured_model(measured, p)
    changed = replace(measured, pose=np.full((4, 4), 999.))
    again = measured_model(changed, p)
    expected = np.concatenate([v for _, v in observations(intrinsics=CAMERA)])
    np.testing.assert_array_equal(model.centers.lo, expected)
    np.testing.assert_array_equal(model.centers.lo, again.centers.lo)
    assert len(model.coordinate_problem.hypotheses) == 2
    for actual, supplied in zip(model.coordinate_problem.hypotheses, p.associations):
        assert actual.domains == supplied.domains
        assert len(actual.domains) == 4
        np.testing.assert_array_equal(actual.points.lo, np.concatenate([v.lo for v in supplied.marker_points.values()]))


@pytest.mark.parametrize('change', ['missing', 'unknown', 'duplicate-key-alias', 'bad-shape', 'nan', 'no-pnp'])
def test_missing_or_malformed_measured_corners_are_not_replaced(change):
    c = candidate()
    corners = c.diagnostics['observed_corners']
    if change == 'missing':
        del corners['0']
    elif change == 'unknown':
        corners['49'] = corners.pop('0')
    elif change == 'duplicate-key-alias':
        corners['00'] = corners['0']
    elif change == 'bad-shape':
        corners['0'] = np.zeros((3, 2)).tolist()
    elif change == 'nan':
        corners['0'][0][0] = float('nan')
    else:
        c = replace(c, pose=None)
    with pytest.raises(ValueError):
        measured_model(c, premises())


class Clock:
    def __init__(self):
        self.now = 100.

    def __call__(self):
        return self.now


def fake_run(monkeypatch, *, finish=100.005, audit_finish=None, expiry=200., fault=None, auditor=None,
             wall_finish=None, wall_audit_finish=None, clock_error=0., simulation_reader=None):
    clock, sim_clock = Clock(), Clock()
    capture = metadata(np.zeros((1440, 1920, 3), np.uint8), exposure=100., received=100. + clock_error,
                       expiry=expiry, clock_error=clock_error)
    if fault == 'missing':
        capture = replace(capture, bundle=None)
    elif fault in ('mismatch', 'clock-mismatch'):
        document = json.loads(capture.bundle)
        if fault == 'mismatch':
            document['capture']['rgb_sha256'] = '0' * 64
        else:
            document['clock_id'] = 'different-clock'
        capture = replace(capture, bundle=pack(document))
    elif fault in ('physical', 'replay'):
        capture = replace(capture, acquisition_kind=fault)
    def extract(*args, **kwargs):
        assert kwargs['corner_method'] == 'edge_lines_half_tls'
        if fault == 'extractor':
            raise RuntimeError('extractor stopped')
        return candidate()
    def proof(*args):
        sim_clock.now = finish
        clock.now = finish if wall_finish is None else wall_finish
        if fault == 'compiler':
            raise ImportError('optional compiler unavailable')
        enclosure = PoseEnclosureResult('bounded', True, 'test_only', 'synthetic-world-A')
        return SimpleNamespace(enclosure=enclosure, snapshot=lambda: dict(enclosure=enclosure.snapshot()))
    monkeypatch.setattr(diagnostic, 'estimate_rgb', extract)
    monkeypatch.setattr(diagnostic, 'solve_compiled_radial_pose', proof)
    auditor = auditor or ReferenceEvidenceAuditor(context())
    if audit_finish is not None:
        inspect = auditor.inspect
        def slow(*args, **kwargs):
            result = inspect(*args, **kwargs)
            sim_clock.now = audit_finish
            clock.now = audit_finish if wall_audit_finish is None else wall_audit_finish
            return result
        monkeypatch.setattr(auditor, 'inspect', slow)
    def acquire():
        if fault == 'source':
            raise OSError('capture stopped')
        return capture
    simulation = None if fault == 'missing-clock' else SimulationClock(
        'other-clock' if fault == 'reader-clock-mismatch' else 'clock-A',
        sim_clock if simulation_reader is None else simulation_reader)
    result = run_rgb_proof_diagnostic(acquire, premises(), FixedRadialWeights(Interval.point(np.zeros((866, 32)))),
                                      auditor, clock=clock, simulation_clock=simulation)
    return result, auditor


def assert_unavailable(result):
    snapshot = result.snapshot()
    assert snapshot['metric_status'] == 'unavailable'
    assert snapshot['translation_bound_m'] is snapshot['attitude_bound_rad'] is snapshot['point_measurement_bound_m'] is None
    assert not snapshot['numerical_premises_bound_to_artifacts'] and not snapshot['exposure_clock_trusted']
    assert not snapshot['capture_epoch_verified']
    assert snapshot['clock_policy'] == 'simulation_age_wall_cost_v1' and snapshot['wall_deadline_s'] is None
    assert snapshot['version'] == 'rgb_proof_diagnostic_v2' and 'total_over_10ms' not in snapshot
    json.dumps(snapshot, allow_nan=False)


def test_fresh_synthetic_metadata_and_successful_proof_still_cannot_authorize(monkeypatch):
    result, _ = fake_run(monkeypatch)
    assert_unavailable(result)
    assert result.issues == () and result.declared_simulation_freshness == 'declared_only_within_10ms'
    assert result.elapsed_wall_s == pytest.approx(.005)
    assert result.wall_started_at_s == result.simulation_started_at_s == 100.
    assert result.wall_finished_at_s == result.simulation_decision_at_s == 100.005
    assert set(result.stage_wall_s) == {'acquisition', 'snapshot', 'extraction', 'model', 'proof', 'audit', 'deadline_inputs', 'result_snapshot'}
    with pytest.raises(ValueError):
        replace(result, metric_status='certified_upper_bound')
    from src.exploration.pose_uncertainty import PoseMapUncertainty
    gate = PoseMapUncertainty()
    assert gate.check(result.snapshot(), now=100.005, max_age=.010, pose=np.eye(4), points=np.empty((0, 3)),
        camera_offset=.4, budget=.05, body_xy=np.zeros(2)) == 'pose_uncertainty_unavailable'
    assert gate.navigation is None


@pytest.mark.parametrize('finish,passed', [(100.01, True), (float(np.nextafter(100.01, np.inf)), False)])
def test_exact_decimal_10ms_boundary_without_timing_epsilon(monkeypatch, finish, passed):
    result, _ = fake_run(monkeypatch, finish=finish)
    assert_unavailable(result)
    assert (result.declared_simulation_freshness == 'declared_only_within_10ms') == passed


def test_audit_overhead_can_expire_an_otherwise_fresh_proof(monkeypatch):
    result, _ = fake_run(monkeypatch, finish=100.009, audit_finish=100.011)
    assert result.audit['consistency'] == 'consistent'
    assert 'capture_age_exceeded_after_audit' in result.issues
    assert result.declared_simulation_freshness == 'expired'
    assert result.declared_simulation_age_upper_s == pytest.approx(.011)
    assert result.elapsed_wall_s == pytest.approx(.011)
    assert_unavailable(result)


def test_artifact_must_cover_the_end_of_audit_as_well_as_the_proof(monkeypatch):
    result, _ = fake_run(monkeypatch, finish=100.004, audit_finish=100.006, expiry=100.005)
    assert result.audit['consistency'] == 'consistent'
    assert 'artifact_expired_after_audit' in result.issues
    assert result.declared_simulation_freshness == 'expired'
    assert_unavailable(result)


@pytest.mark.parametrize('fault', ['missing', 'mismatch', 'clock-mismatch', 'extractor', 'compiler', 'source',
                                  'missing-clock', 'reader-clock-mismatch', 'physical', 'replay'])
def test_missing_metadata_and_source_algorithm_failures_keep_null_bounds(monkeypatch, fault):
    result, _ = fake_run(monkeypatch, fault=fault)
    assert result.issues
    assert_unavailable(result)


def test_expired_inputs_and_replay_are_never_carried_forward(monkeypatch):
    result, _ = fake_run(monkeypatch, expiry=99.)
    assert any('artifact_validity' in issue for issue in result.issues)
    first, auditor = fake_run(monkeypatch)
    assert not first.issues
    second, _ = fake_run(monkeypatch, auditor=auditor)
    assert 'capture_id_replayed' in second.issues
    assert_unavailable(second)


@pytest.mark.parametrize('finish', [99., float('nan'), float('inf')])
def test_invalid_or_backward_clock_cannot_report_a_timely_result(monkeypatch, finish):
    result, _ = fake_run(monkeypatch, finish=finish)
    assert result.issues and result.elapsed_wall_s is None
    assert_unavailable(result)


def test_replay_label_does_not_establish_acquisition_or_exposure_trust(monkeypatch):
    clock = Clock()
    c = metadata(np.zeros((1440, 1920, 3), np.uint8), exposure=100., received=100.)
    monkeypatch.setattr(diagnostic, 'estimate_rgb', lambda *a, **kw: LandmarkCandidate(None, 'blank_replay'))
    result = run_rgb_proof_diagnostic(lambda: replace(c, acquisition_kind='replay'), premises(),
        FixedRadialWeights(Interval.point(np.zeros((866, 32)))), ReferenceEvidenceAuditor(context()), clock=clock,
        simulation_clock=SimulationClock('clock-A', clock))
    assert result.acquisition_kind == 'replay' and result.proof is None
    assert result.audit['consistency'] == 'consistent'
    assert_unavailable(result)


def test_mismatched_numerical_world_is_rejected_before_acquisition():
    def forbidden():
        raise AssertionError('Acquisition must not be called')
    result = run_rgb_proof_diagnostic(forbidden, replace(premises(), world_frame_id='other-world'),
        FixedRadialWeights(Interval.point(np.zeros((866, 32)))), ReferenceEvidenceAuditor(context()),
        simulation_clock=SimulationClock('clock-A', lambda: 100.))
    assert any('Numerical context differs' in issue for issue in result.issues)
    assert result.proof is None and result.audit is None
    assert_unavailable(result)


def test_slow_wall_work_with_zero_simulated_age_is_only_declared_fresh(monkeypatch):
    result, _ = fake_run(monkeypatch, finish=100., wall_finish=100.060)
    assert result.issues == ()
    assert result.declared_simulation_age_upper_s == 0.
    assert result.declared_simulation_freshness == 'declared_only_within_10ms'
    assert result.elapsed_wall_s == pytest.approx(.060)
    assert result.simulation_decision_at_s == 100. and result.wall_finished_at_s == 100.060
    assert result.snapshot()['wall_elapsed_over_10ms'] is True
    assert_unavailable(result)


def test_fast_wall_work_cannot_make_a_stale_simulation_capture_fresh(monkeypatch):
    result, _ = fake_run(monkeypatch, finish=100.011, wall_finish=100.002)
    assert result.declared_simulation_freshness == 'expired'
    assert result.declared_simulation_age_upper_s == pytest.approx(.011)
    assert result.elapsed_wall_s == pytest.approx(.002)
    assert result.snapshot()['wall_elapsed_over_10ms'] is False
    assert 'capture_age_exceeded' in result.issues
    assert_unavailable(result)


@pytest.mark.parametrize('finish,passed', [(100.009, True), (float(np.nextafter(100.009, np.inf)), False)])
def test_simulation_clock_error_counts_toward_exact_10ms_limit(monkeypatch, finish, passed):
    result, _ = fake_run(monkeypatch, finish=finish, wall_finish=100.060, clock_error=.001)
    assert (result.declared_simulation_freshness == 'declared_only_within_10ms') == passed
    assert_unavailable(result)


@pytest.mark.parametrize('finish', [99., -1., True, float('nan'), float('inf')])
def test_bad_simulation_clock_never_falls_back_to_valid_wall_time(monkeypatch, finish):
    result, _ = fake_run(monkeypatch, finish=finish, wall_finish=100.004)
    assert result.declared_simulation_freshness == 'unavailable'
    assert result.simulation_decision_at_s is None and result.declared_simulation_age_upper_s is None
    assert result.elapsed_wall_s == pytest.approx(.004)
    assert any('simulation' in issue for issue in result.issues)
    assert_unavailable(result)


@pytest.mark.parametrize('value', [-1., True, None, float('nan'), float('inf')])
def test_invalid_simulation_clock_at_start_prevents_acquisition(monkeypatch, value):
    result, _ = fake_run(monkeypatch, simulation_reader=lambda: value)
    assert result.candidate is result.proof is result.audit is None
    assert result.declared_simulation_freshness == 'unavailable'
    assert_unavailable(result)


def test_only_simulation_time_advancing_during_audit_expires_capture(monkeypatch):
    result, _ = fake_run(monkeypatch, finish=100.009, audit_finish=100.011,
                         wall_finish=100.002, wall_audit_finish=100.003)
    assert result.audit['consistency'] == 'consistent'
    assert 'capture_age_exceeded_after_audit' in result.issues
    assert result.elapsed_wall_s == pytest.approx(.003)
    assert result.declared_simulation_freshness == 'expired'
    assert_unavailable(result)


def test_renderer_acquisition_through_conditional_proof_reports_every_timed_outcome():
    pytest.importorskip('numba')
    import mujoco
    import platform
    from scipy.spatial.transform import Rotation
    from scripts.prepare_radial_weights import prepare_radial_weights
    from src.slam.compiled_radial import solve_compiled_radial_pose
    from src.slam.radial_pose_refinement import solve_refined_radial_pose
    from tests.slam.test_landmark_reference import panel_model, project
    from tests.slam.test_landmark_oblique_performance import cv_workers
    from tests.slam.test_radial_pose import model_for

    folder = os.environ.get('ARGUS_RGB_PROOF_ARTIFACTS')
    folder = None if folder is None else Path(folder)
    if folder:
        folder.mkdir(parents=True, exist_ok=False)
    report = dict(kind='D14-15_simulation_age_wall_cost_rgb_proof', criteria_revision='2f237de',
        artifact_complete=False, physical_trials=0, live_exploration_attempts=0,
        operational_bounds=None, calibration_envelopes='hypothetical_unverified',
        clock_policy='simulation_age_wall_cost_v1',
        simulation_clock_scope='actual isolated-render data.time; no physics step inside a call',
        audit_lifecycle_scope='one synthetic auditor per isolated call; no persistent capture-epoch attestation',
        excluded_setup=['scene/renderer construction', 'fixed coefficient preparation', 'compiler warmup'],
        timing_scope='synchronous simulated acquisition including scene update/render/readback, metadata, snapshot, extraction, model, proof, audit and final checks',
        versions=dict(python=platform.python_version(), platform=platform.platform(), numpy=np.__version__,
            opencv=cv2.__version__, mujoco=mujoco.__version__, numba=__import__('numba').__version__,
            OMP_NUM_THREADS=os.environ.get('OMP_NUM_THREADS'),
            OPENBLAS_NUM_THREADS=os.environ.get('OPENBLAS_NUM_THREADS'), MKL_NUM_THREADS=os.environ.get('MKL_NUM_THREADS')),
        cases=[])
    def save():
        if folder:
            (folder / 'rgb-proof-report.json').write_text(json.dumps(report, indent=2, allow_nan=False), encoding='utf-8')
    save()
    weights, preparation = prepare_radial_weights(model_for())
    report['preparation'] = preparation
    p = premises()
    report['numerical_inputs'] = dict(radius_px=p.radius_px,
        intrinsic_lower=p.intrinsic_envelope.lo.tolist(), intrinsic_upper=p.intrinsic_envelope.hi.tolist(),
        world_frame_id=p.world_frame_id, associations=[dict(hypothesis_id=a.hypothesis_id,
            marker_points={str(k): dict(lower=v.lo.tolist(), upper=v.hi.tolist()) for k, v in a.marker_points.items()},
            domains=[dict(chart=d.chart, lower=d.parameters.lo.tolist(), upper=d.parameters.hi.tolist()) for d in a.domains])
            for a in p.associations])
    before = time.perf_counter()
    warmup = solve_compiled_radial_pose(model_for(), weights)
    report['compiler_warmup_wall_s'] = time.perf_counter() - before
    report['compiler_warmup'] = warmup.snapshot()
    before = time.perf_counter()
    scene, xml, assets = panel_model(1920, 1440, marker_pixels=512)
    data = mujoco.MjData(scene)
    report['scene_construction_wall_s'] = time.perf_counter() - before
    report['scene_sha256'] = hashlib.sha256(xml.encode()).hexdigest()
    report['texture_sha256'] = {k: hashlib.sha256(v).hexdigest() for k, v in assets.items()}
    definitions = [('origin', (0., 0., 0.), (0., 0., 0.)),
        ('prior-I', (.00055, .00035, -.00045), (-.00004, .000015, .00006)),
        ('prior-J', (-.0007, -.0002, .00015), (.000055, .000035, -.000045))]
    initial_workers = cv2.getNumThreads()
    with cv_workers(16) as workers:
        before = time.perf_counter()
        with mujoco.Renderer(scene, width=1920, height=1440) as renderer:
            report['renderer_construction_wall_s'] = time.perf_counter() - before
            report['actual_workers'] = workers
            sequence = 0
            latest_rgb = None
            latest_capture = None
            simulation_clock = SimulationClock('clock-A', lambda: float(data.time))
            def acquire():
                nonlocal sequence, latest_rgb, latest_capture
                exposure = float(data.time)
                renderer.update_scene(data, camera='camera')
                latest_rgb = renderer.render().copy()
                received = float(data.time)
                capture = metadata(latest_rgb, exposure=exposure, received=received, sequence=sequence)
                sequence += 1
                latest_capture = capture
                return capture
            # A separately reported first whole-path call includes initial driver/extractor work.
            mujoco.mj_forward(scene, data)
            before = time.perf_counter()
            startup = run_rgb_proof_diagnostic(acquire, premises(), weights, ReferenceEvidenceAuditor(context()),
                                               simulation_clock=simulation_clock)
            report['first_whole_path_wall_s'] = time.perf_counter() - before
            report['first_whole_path_result'] = startup.snapshot()
            save()
            for name, t, g in definitions:
                scene.cam_pos[0] = t
                scene.cam_quat[0] = np.r_[1., g] / np.linalg.norm(np.r_[1., g])
                mujoco.mj_forward(scene, data)
                truth = np.eye(4)
                truth[:3, 3] = data.cam_xpos[0]
                truth[:3, :3] = data.cam_xmat[0].reshape(3, 3)
                for repetition in range(3):
                    before = time.perf_counter()
                    result = run_rgb_proof_diagnostic(acquire, premises(), weights, ReferenceEvidenceAuditor(context()),
                                                     simulation_clock=simulation_clock)
                    outer_wall = time.perf_counter() - before
                    row = dict(name=name, repetition=repetition, outer_call_wall_s=outer_wall,
                        result=result.snapshot(), scoring_translation=t, scoring_gibbs=g,
                        audit_input_bundle=json.loads(latest_capture.bundle),
                        audit_payloads={digest: payload.decode('utf-8') for digest, payload in latest_capture.payloads.items()},
                        rgb_sha256=hashlib.sha256(latest_rgb.tobytes()).hexdigest())
                    # Scoring happens only after the measured decision boundary.
                    observed = result.candidate['diagnostics'].get('observed_corners', {}) if result.candidate else {}
                    errors = [np.linalg.norm(np.asarray(p) - project(truth, survey()[int(k)], CAMERA), axis=1)
                              for k, p in observed.items()]
                    row['max_corner_error_px'] = None if not errors else float(np.max(np.concatenate(errors)))
                    row['radial_premise_empirically_met'] = row['max_corner_error_px'] is not None and row['max_corner_error_px'] <= .1
                    proof = result.proof
                    row['conditional_accuracy_passed'] = bool(proof and proof['enclosure_status'] == 'bounded')
                    row['scoring_witness_in_outer_boxes'] = bool(proof and any(
                        r['hypothesis_id'] == 'survey-A' and r['chart'] == 'identity'
                        and (np.asarray(r['lower']) <= np.r_[t, g]).all()
                        and (np.r_[t, g] <= np.asarray(r['upper'])).all()
                        for r in proof['radial']['contracted_domains']))
                    center = None if not proof else proof.get('conditional_center_parameters')
                    row['scoring_witness_in_joint_balls'] = None
                    if center is not None and proof['conditional_center_chart'] == 'identity':
                        translation_distance = float(np.linalg.norm(np.asarray(t) - center[:3]))
                        cg = np.asarray(center[3:])
                        center_rotation = Rotation.from_quat(np.r_[cg, 1.] / np.linalg.norm(np.r_[cg, 1.]))
                        angular_distance = float((center_rotation.inv() * Rotation.from_matrix(truth[:3, :3])).magnitude())
                        row['scoring_center_translation_distance_m'] = translation_distance
                        row['scoring_center_attitude_distance_rad'] = angular_distance
                        row['scoring_witness_in_joint_balls'] = bool(
                            translation_distance <= proof['conditional_translation_radius_m']
                            and angular_distance <= proof['conditional_attitude_radius_rad'])
                    if folder:
                        assert cv2.imwrite(str(folder / f'{name}-{repetition}.png'), cv2.cvtColor(latest_rgb, cv2.COLOR_RGB2BGR))
                    row['all_timed_results_checked'] = False
                    report['cases'].append(row)
                    save()
                    assert_unavailable(result)
                    assert outer_wall >= result.elapsed_wall_s
                    assert result.declared_simulation_age_upper_s == 0.
                    assert result.declared_simulation_freshness == 'declared_only_within_10ms'
                    assert result.audit['consistency'] == 'consistent'
                    assert result.audit['integrity_checked_roles'] == ROLES
                    assert proof is not None and proof['search_complete'] and proof['radial']['input_roots'] == 4
                    assert proof['metric_status'] == 'unavailable'
                    if row['radial_premise_empirically_met']:
                        assert row['scoring_witness_in_outer_boxes'] and row['scoring_witness_in_joint_balls']
                    if repetition == 0:
                        # This separate software equivalence check is outside timing.
                        actual_candidate = LandmarkCandidate(np.asarray(result.candidate['candidate_world_from_camera']),
                            result.candidate['reason'], result.candidate['diagnostics'])
                        reference = solve_refined_radial_pose(measured_model(actual_candidate, p), weights, polynomial=True)
                        row['reference_proof'] = reference.snapshot()
                        row['native_reference_accuracy_agrees'] = reference.enclosure.enclosure_status == proof['enclosure_status']
                        row['native_reference_max_hull_difference'] = max(
                            np.max(np.abs(np.asarray(getattr(reference.enclosure, f)) - proof[f]))
                            for f in ('parameter_hull_lower', 'parameter_hull_upper'))
                        assert row['native_reference_accuracy_agrees']
                        for field in ('conditional_translation_radius_m', 'conditional_attitude_radius_rad'):
                            assert abs(getattr(reference.enclosure, field) - proof[field]) <= 1e-9
                        assert row['native_reference_max_hull_difference'] <= 1e-9
                    # No fast failure is counted as a successful proof/timing result.
                    row['all_timed_results_checked'] = True
                    save()
    report['restored_workers'] = cv2.getNumThreads()
    report['startup_workers'] = initial_workers
    report['all_9_returns_checked'] = len(report['cases']) == 9 and all(c['all_timed_results_checked'] for c in report['cases'])
    report['wall_calls_over_10ms_informational'] = sum(c['outer_call_wall_s'] > .010 for c in report['cases'])
    report['simulation_age_over_10ms'] = sum(c['result']['declared_simulation_age_upper_s'] > .010 for c in report['cases'])
    report['capture_epoch_verified'] = False
    report['artifact_complete'] = True
    save()
    assert report['all_9_returns_checked'] and report['startup_workers'] == report['restored_workers']
    assert all(c['result']['proof'] is not None for c in report['cases'])
    print(json.dumps({k: report[k] for k in ('wall_calls_over_10ms_informational', 'simulation_age_over_10ms',
                                           'all_9_returns_checked', 'first_whole_path_wall_s')}), flush=True)
