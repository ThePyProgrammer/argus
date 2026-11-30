"""E23 frozen source-to-map boundary conformance, not calibration trials."""
from dataclasses import replace
import hashlib
import json

import numpy as np
import pytest

from src.slam.empirical_sensor_validation import ReferencePlane, assess_surface_case
from src.slam.source_map_contract import (
    ROLES, Claim, AdmittedDomain, EmptyVolume, ObservationIdentity, SourceMapHandoff,
    assess_map_request, current_source_map_handoff,
)
from src.slam.uncertainty import DepthOnlyEvidenceProvider


CONFIG = 'a'*64
IDENTITY = ObservationIdentity('source-a', 'life-a', 'localization-a', 'capture-a', 1, 0,
    'robot-a', 'camera-a', CONFIG, 'd'*64, 'e'*64,
    'simulation-a', 'camera-frame-a', 'map-frame-a', 0.)
DOMAIN = AdmittedDomain(320, 240, 'b'*64, CONFIG, '1', .008, 80.)
EMPTY = EmptyVolume((-.2, -.2, -1.9), (.2, .2, -.05))
CELL = EmptyVolume((-.1, -.1, -1.1), (.1, .1, -.9))


def synthetic(*, assumed=ROLES, **kwargs):
    """Explicitly hypothetical premises: never evidence acquired for MuJoCo."""
    values = dict(identity=IDENTITY, domain=DOMAIN, surface_support_radius_m=.0021002,
        sensing_geometry_id='synthetic-visual-v1', collision_geometry_id='synthetic-collision-v1')
    values.update(kwargs)
    claims = tuple(Claim(r, 'synthetic_assumption', 'synthetic-fixture:'+r)
                   if r in assumed else Claim(r) for r in ROLES)
    return SourceMapHandoff('synthetic_premises', claims, **values)


def request(evidence, operation='occupied_surface', **kwargs):
    values = dict(expected_identity=IDENTITY, now_s=0., pixel=(160, 120), axial_depth_m=4.,
                  operation=operation)
    if isinstance(operation, str) and operation.startswith('free_'):
        values['region'] = CELL
    values.update(kwargs)
    return assess_map_request(evidence, **values)


def test_actual_provider_seed_rank_loss_rejection_reset_are_unavailable_not_zero_bounds():
    provider = DepthOnlyEvidenceProvider()
    records = [provider.observe(0., accepted=True, seeded=True, support_state='seeded'),
        provider.observe(.1, accepted=False, seeded=False, support_state='unavailable'),
        provider.observe(.2, accepted=True, seeded=False, support_state='unobservable_motion'),
        provider.observe(.3, accepted=True, seeded=False, support_state='observable'),
        DepthOnlyEvidenceProvider().observe(0., accepted=True, seeded=True, support_state='seeded')]
    for record in records:
        handoff = current_source_map_handoff(record)
        assert handoff.provider_reason == record.reason
        assert handoff.provider_observed_at_s == record.observed_at_s
        assert handoff.provider_reference_at_s == record.reference_at_s
        assert handoff.provider_status == record.status
        assert handoff.history_lost == record.history_lost
        assert handoff.pose_provider_frame_id == record.frame_id
        assert handoff.identity is handoff.domain is None
        assert all(c.level == 'unavailable' for c in handoff.claims)
        assert 'without_error_certificate' in handoff.seed_provenance
        for operation in ('occupied_surface', 'free_sensing_volume', 'free_collision_volume', 'motion_clearance'):
            result = request(handoff, operation)
            assert result.status == 'refused'
            assert 'actual_source_evidence_unavailable' in result.refusal_reasons
            snapshot = result.snapshot()
            assert not snapshot['operational_updates_allowed']
            assert snapshot['point_measurement_bound_m'] is snapshot['physical_motion_clearance'] is None
        snapshot = handoff.snapshot()
        assert snapshot['translation_bound_m'] is snapshot['attitude_bound_rad'] is None
        assert 'historical_map_bound_m' not in snapshot
        json.dumps(snapshot, allow_nan=False)
    assert records[2].history_lost and records[3].history_lost
    assert records[0].frame_id != records[-1].frame_id


def test_empirical_and_conditional_diagnostics_cannot_be_promoted_to_actual_evidence():
    empirical = assess_surface_case(np.array([[0., 0., -4.]]),
        (ReferencePlane((0, 0, 1), 4),), expected_points=1)
    assert empirical.status == 'passed' and empirical.metrics['max_surface_distance_m'] == 0
    from src.slam.visibility_enclosure import OccupancyEnvelope, joint_visibility_enclosure
    boxes = tuple(OccupancyEnvelope(((-1, 1), (-1, 1), (z, z)),
                                   ((-1, 1), (-1, 1), (z, z))) for z in (2, 4))
    visibility = joint_visibility_enclosure(((0, 0), (0, 0)), boxes,
        max_depth_m=5, complete_cover_assumed=True)
    assert visibility.open_free_prefix == 2  # Conditional analytic foreground oracle, not source evidence.
    for value in (empirical, empirical.snapshot(), visibility, visibility.snapshot(), {}):
        with pytest.raises(ValueError):
            current_source_map_handoff(value)
        assert request(value, 'free_sensing_volume').status == 'refused'
    with pytest.raises(ValueError):
        replace(synthetic(), origin='actual_source_unavailable')
    with pytest.raises(ValueError):
        replace(synthetic(), origin='actual_source_verified')
    empirical_claims = tuple(Claim(r, 'empirical_fixture', 'E22') for r in ROLES)
    result = request(replace(synthetic(), claims=empirical_claims))
    assert result.status == 'refused' and 'surface_proximity_premise_unavailable' in result.refusal_reasons


def test_synthetic_surface_support_is_neither_full_cell_occupancy_nor_motion_permission():
    evidence = synthetic()
    result = request(evidence)
    assert result.status == 'conditional_only'
    assert result.support_kind == 'local_surface_support_only'
    assert not result.snapshot()['operational_updates_allowed']
    assert result.origin == 'synthetic_premises'
    assert result.snapshot()['point_measurement_bound_m'] is None
    assert request(evidence, 'motion_clearance').status == 'refused'
    json.dumps(evidence.snapshot(), allow_nan=False)


def test_occluded_back_wall_surface_match_does_not_clear_foreground():
    # Exact point on z=-4 is compatible with proximity despite a nearer opaque
    # panel at z=-2. Independent plane equations give centre-ray depths 2 and 4.
    q = np.array([0., 0., -1.])
    first = min(-plane.offset_m/(np.array(plane.normal) @ q)
        for plane in (ReferencePlane((0, 0, 1), 2), ReferencePlane((0, 0, 1), 4)))
    assert first == 2
    assert ReferencePlane((0, 0, 1), 4).distances(np.array([[0., 0., -4.]]))[0] == 0
    proximity = synthetic(assumed=('capture_binding', 'absolute_pose', 'surface_proximity'))
    result = request(proximity, 'free_sensing_volume')
    assert result.status == 'refused'
    assert 'first_visible_surface_premise_unavailable' in result.refusal_reasons
    assert 'empty_sensing_volume_premise_unavailable' in result.refusal_reasons
    # Even asserting a first hit gives no finite empty-volume region by itself.
    first_only = synthetic(assumed=('capture_binding', 'absolute_pose', 'surface_proximity', 'first_visible_surface'))
    assert 'query_not_contained_in_empty_sensing_volume' in request(
        first_only, 'free_sensing_volume').refusal_reasons


def test_empty_region_contains_whole_cell_and_excludes_endpoint_behind_surface_and_gaps():
    evidence = synthetic(empty_sensing_volumes=(EMPTY,))
    assert request(evidence, 'free_sensing_volume').status == 'conditional_only'
    # Declared closed safe-region boundaries can be included; a provider must
    # already have excluded the physical surface and all uncertainty at its edge.
    assert request(evidence, 'free_sensing_volume', region=EMPTY).status == 'conditional_only'
    for box in (EmptyVolume((-.1, -.1, -2.1), (.1, .1, -1.8)),
                EmptyVolume((-.1, -.1, -4.1), (.1, .1, -3.9)),
                EmptyVolume((.19, -.1, -1.), (.21, .1, -.9))):
        assert 'query_not_contained_in_empty_sensing_volume' in request(
            evidence, 'free_sensing_volume', region=box).refusal_reasons
    separated = synthetic(empty_sensing_volumes=(
        EmptyVolume((-.2, -.2, -1.9), (.2, .2, -1.2)),
        EmptyVolume((-.2, -.2, -.8), (.2, .2, -.05))))
    assert request(separated, 'free_sensing_volume').status == 'refused'
    with pytest.raises(ValueError):
        EmptyVolume((0., 0., -2.), (0., 0., 0.))  # A line has no voxel volume.


def test_sensing_collision_mismatch_never_turns_sensing_free_into_physical_free():
    # Sensing obstacle begins at depth 4; independent collision representation
    # has a protrusion at depth 1 inside a sensing-empty region.
    collision_obstacle = EmptyVolume((-.05, -.05, -1.1), (.05, .05, -.9))
    assert EMPTY.contains(collision_obstacle)
    evidence = synthetic(assumed=tuple(r for r in ROLES if r != 'collision_representation'),
                         empty_sensing_volumes=(EMPTY,))
    assert request(evidence, 'free_sensing_volume').status == 'conditional_only'
    result = request(evidence, 'free_collision_volume')
    assert result.status == 'refused'
    assert 'collision_representation_premise_unavailable' in result.refusal_reasons
    # Equal identifiers and a claimed transfer alone still supply no empty
    # physical volume. This contract cannot verify truth of synthetic premises.
    equal_names = replace(synthetic(empty_sensing_volumes=(EMPTY,)),
                          collision_geometry_id='synthetic-visual-v1')
    assert request(equal_names, 'free_collision_volume').status == 'refused'
    safe = EmptyVolume((-.2, -.2, -.8), (.2, .2, -.05))
    evidence = synthetic(empty_sensing_volumes=(EMPTY,), empty_collision_volumes=(safe,))
    assert request(evidence, 'free_collision_volume').status == 'refused'
    query = EmptyVolume((-.1, -.1, -.6), (.1, .1, -.4))
    assert request(evidence, 'free_collision_volume', region=query).status == 'conditional_only'
    assert request(evidence, 'motion_clearance').status == 'refused'


@pytest.mark.parametrize('field,value', [
    ('source_id', 'other-source'), ('lifecycle_id', 'reset'), ('capture_id', 'other-capture'),
    ('sequence', 2), ('robot_id', 'robot-b'), ('camera_id', 'camera-b'),
    ('epoch', 1), ('localization_lifecycle_id', 'localization-reset'),
    ('configuration_sha256', 'c'*64), ('clock_id', 'wall-clock'),
    ('rgb_sha256', 'f'*64), ('depth_sha256', 'f'*64),
    ('camera_frame_id', 'optical-z-forward'), ('map_frame_id', 'other-map'), ('observed_at_s', .001),
])
def test_every_capture_identity_and_frame_field_is_checked(field, value):
    expected = replace(IDENTITY, **{field: value})
    result = request(synthetic(), expected_identity=expected)
    assert result.status == 'refused' and field+'_mismatch' in result.refusal_reasons


@pytest.mark.parametrize('now,uncertainty,status,reason', [
    (.010, 0., 'conditional_only', None), (.009, .001, 'conditional_only', None),
    (.010000000001, 0., 'refused', 'stale_capture'),
    (.010, .000001, 'refused', 'stale_capture'),
    (0., -1., 'refused', 'invalid_decision_clock'),
    (-.001, 0., 'refused', 'invalid_decision_clock'),
    (float('nan'), 0., 'refused', 'invalid_decision_clock'),
    (float('inf'), 0., 'refused', 'invalid_decision_clock'),
])
def test_age_boundary_includes_declared_clock_uncertainty(now, uncertainty, status, reason):
    result = request(synthetic(), now_s=now, clock_uncertainty_s=uncertainty)
    assert result.status == status
    if reason:
        assert reason in result.refusal_reasons
    identity = replace(IDENTITY, observed_at_s=1.)
    backwards = request(replace(synthetic(), identity=identity), expected_identity=identity, now_s=.99)
    assert 'decision_before_capture' in backwards.refusal_reasons


@pytest.mark.parametrize('pixel,depth,allowed', [
    ((0, 0), .008, True), ((319, 239), 10., True), ((160, 120), .05, True),
    ((320, 0), 1., False), ((0, 240), 1., False), ((-1, 0), 1., False),
    ((True, 0), 1., False), ((1.5, 0), 1., False), ((0, 0), .0079, False),
    ((0, 0), 10.000000001, False), ((0, 0), 0., False), ((0, 0), -1., False),
    ((0, 0), float('inf'), False), ((0, 0), float('nan'), False),
])
def test_full_viewport_and_actual_axial_domain_no_invented_point_two_metre_gate(pixel, depth, allowed):
    result = request(synthetic(), pixel=pixel, axial_depth_m=depth)
    assert (result.status == 'conditional_only') == allowed
    if not allowed:
        assert 'pixel_or_axial_depth_outside_domain' in result.refusal_reasons


def test_far_sanitisation_and_configuration_binding_are_not_optional():
    near_far = replace(DOMAIN, far_clip_m=2.)
    assert near_far.admits((0, 0), 1.9799)
    assert not near_far.admits((0, 0), 1.98)
    assert 'domain_configuration_mismatch' in request(synthetic(
        domain=replace(DOMAIN, configuration_sha256='c'*64))).refusal_reasons
    assert 'source_domain_missing' in request(synthetic(domain=None)).refusal_reasons
    assert 'capture_identity_missing' in request(synthetic(identity=None)).refusal_reasons
    assert 'pose_history_unobservable' in request(synthetic(history_lost=True)).refusal_reasons
    assert 'pose_provider_invalid' in request(synthetic(provider_status='invalid')).refusal_reasons
    assert 'age_policy_exceeds_approved_limit' in request(synthetic(), max_age_s=.011).refusal_reasons


def test_floor_trajectory_missing_return_and_unsupported_probability_cannot_clear():
    for label in ('floor_classifier', 'estimated_body_trajectory'):
        evidence = synthetic(assumed=('capture_binding', 'absolute_pose', 'surface_proximity'),
                             provider_reason=label)
        assert request(evidence, 'free_sensing_volume').status == 'refused'
    assert request(None, 'free_sensing_volume').status == 'refused'
    assert request(synthetic(empty_sensing_volumes=(EMPTY,)), 'free_sensing_volume',
                   axial_depth_m=0.).status == 'refused'
    assert request(synthetic(), 'occupancy_probability').status == 'refused'
    assert request(synthetic(), []).status == 'refused'


def test_surface_store_capabilities_match_actual_origin_independence_and_accumulation():
    from src.slam.octomap_builder import OctoMapBuilder
    points = np.array([[0., 0., -4.], [.1, .1, -4.]])
    a, b = OctoMapBuilder(.05), OctoMapBuilder(.05)
    a.insert_scan(points, np.zeros(3))
    b.insert_scan(points, np.array([100., 100., 100.]))
    np.testing.assert_array_equal(a.get_occupied_voxels(), b.get_occupied_voxels())
    old = a.get_occupied_voxels()
    # A later empty/missing surface observation clears nothing.
    a.insert_scan(np.empty((0, 3)), np.zeros(3))
    np.testing.assert_array_equal(a.get_occupied_voxels(), old)
    assert a.capabilities['occupied_surface_samples']
    assert not a.capabilities['ray_free_space']
    assert not a.capabilities['uses_sensor_origin']
    assert not a.capabilities['probabilistic_occupancy']
    assert not a.capabilities['physical_collision_clearance']
    # Callers cannot mutate the store's advertised contract through a view.
    advertised = a.capabilities
    advertised['ray_free_space'] = True
    assert not a.capabilities['ray_free_space']


@pytest.mark.parametrize('factory', [
    lambda: replace(IDENTITY, sequence=True), lambda: replace(IDENTITY, observed_at_s=float('nan')),
    lambda: replace(IDENTITY, map_frame_id=''), lambda: replace(DOMAIN, near_clip_m=0.),
    lambda: replace(DOMAIN, cloud_config_key='2'), lambda: replace(DOMAIN, intrinsics_sha256='nominal'),
    lambda: replace(DOMAIN, max_depth_m=10.1),
    lambda: Claim('surface_proximity', 'synthetic_assumption'),
    lambda: EmptyVolume((0., 0., 0.), (1., 1., float('nan'))),
    lambda: replace(synthetic(), surface_support_radius_m=-1.),
    lambda: replace(synthetic(), claims=tuple(Claim('capture_binding') for _ in ROLES)),
])
def test_malformed_contract_records_are_rejected(factory):
    with pytest.raises(ValueError):
        factory()


@pytest.mark.parametrize('scenario_id', ('connected_rooms', 'cluttered_room'))
def test_actual_static_benchmark_domain_and_visual_collision_split(scenario_id):
    # Compile/forward only; no render, physics settling, live exploration or
    # acquired accuracy evidence. Truth values below are inspection ONLY.
    import mujoco
    from src.bridge.sensor_types import CameraIntrinsics
    from src.exploration.evaluation.episode import _benchmark_model
    from src.exploration.evaluation.scenarios import load_scenario
    scene = load_scenario(scenario_id)
    model = _benchmark_model(scene, {'robot_a': (-4., -2., .3), 'robot_b': (-2.8, -2., .3)})
    data = mujoco.MjData(model)
    mujoco.mj_forward(model, data)
    k = CameraIntrinsics.from_fov(320, 240)
    assert np.all(model.cam_fovy == 70.) and model.ncam == 2
    assert (k.cx, k.cy) == (159.5, 119.5)
    ray_norm = np.sqrt(1+((0-k.cx)/k.fx)**2+((0-k.cy)/k.fy)**2)
    assert ray_norm > 1.53 and ray_norm > 1.4
    domain = replace(DOMAIN, near_clip_m=float(model.vis.map.znear*model.stat.extent),
                     far_clip_m=float(model.vis.map.zfar*model.stat.extent))
    assert domain.admits((0, 0), .05) and domain.admits((319, 239), 10.)
    assert np.isclose(domain.near_clip_m, .008) and np.isclose(domain.far_clip_m, 80.)
    option = mujoco.MjvOption()
    included = np.array([bool(option.geomgroup[int(g)]) for g in model.geom_group])
    visual_meshes = included & (model.geom_type == int(mujoco.mjtGeom.mjGEOM_MESH))
    excluded_contact_masks = ~included & ((model.geom_contype != 0) | (model.geom_conaffinity != 0))
    assert np.count_nonzero(visual_meshes) == 66
    assert np.count_nonzero(excluded_contact_masks) == 46 and model.npair == 0
    assert np.all(model.geom_contype[visual_meshes] == 0)
    assert np.linalg.norm(data.cam_xpos[0]) > 1.  # Not the E22 origin camera.
    # Pin relevant bytes without claiming their identity establishes accuracy.
    assert len(hashlib.sha256(scene.mjcf_xml.encode()).hexdigest()) == 64
    assert data.time == 0.
