"""Synthetic metadata consistency checks never become independent evidence."""
from dataclasses import asdict, replace
import hashlib
import json
import os
from pathlib import Path

import numpy as np
import pytest

from src.slam.reference_evidence import (
    ARTIFACT_VERSION, BUNDLE_VERSION, CAPTURE_VERSION, CLAIM_CLASSES, IDENTITIES,
    MISSING_TRUST, ROLES, UNITS, ReferenceAuditContext, ReferenceEvidenceAuditor,
    configuration_sha256, rgb_sha256,
)


def pack(document, *, allow_nan=False):
    return json.dumps(document, sort_keys=True, separators=(',', ':'), allow_nan=allow_nan).encode()


def inputs(*, sequence=0, exposure=1., received=1.002, clock_error=.001, now=1.005,
           evidence_class='empirical', context=None):
    if context is None:
        context = ReferenceAuditContext('camera-A', 'survey-A', 'life-A', 'domain-A', 'clock-A',
            configuration_sha256(dict(resolution=[4, 3], color_order='RGB', pixel_center='integer',
                                      model='synthetic-test-only', nominal_mount=np.eye(4).tolist())), 4, 3)
    rgb = np.arange(context.height * context.width * 3, dtype=np.uint8).reshape(context.height, context.width, 3)
    capture = dict(version=CAPTURE_VERSION, **context.bindings(), image_shape=context.image_shape,
                   source_id='unreviewed-shared-source', capture_id=f'capture-{sequence}', sequence=sequence,
                   exposure_at_s=exposure, received_at_s=received, clock_error_s=clock_error,
                   rgb_sha256=rgb_sha256(rgb))
    bundle = dict(version=BUNDLE_VERSION, bundle_id=f'bundle-{sequence}', **context.bindings(),
                  image_shape=context.image_shape, capture=capture, artifacts={})
    case = dict(context=context, rgb=rgb, bundle=bundle, payloads={}, now=now)
    for role in ROLES:
        supporting = pack(dict(synthetic_only=True, role=role, source_revision='synthetic-test-v1',
                               note='Test attachment, not independent accuracy evidence'))
        supporting_digest = hashlib.sha256(supporting).hexdigest()
        case['payloads'][supporting_digest] = supporting
        document = dict(version=ARTIFACT_VERSION, artifact_id=role + ':synthetic-v1', role=role,
                        evidence_class=evidence_class, source_id='unreviewed-shared-source',
                        source_revision='synthetic-test-v1', **context.bindings(),
                        image_shape=context.image_shape, units=UNITS.copy(), valid_from_s=0., valid_until_s=10.,
                        supporting_sha256=supporting_digest)
        put_artifact(case, role, document)
    return case


def put_artifact(case, role, document=None, *, raw=None, allow_nan=False):
    payload = pack(document, allow_nan=allow_nan) if raw is None else raw
    digest = hashlib.sha256(payload).hexdigest()
    case['payloads'][digest] = payload
    case['bundle']['artifacts'][role] = digest


def artifact(case, role=ROLES[0]):
    return json.loads(case['payloads'][case['bundle']['artifacts'][role]])


def inspect(case, auditor=None, *, raw_bundle=None, allow_nan=False):
    auditor = ReferenceEvidenceAuditor(case['context']) if auditor is None else auditor
    bundle = (None if case['bundle'] is None else pack(case['bundle'], allow_nan=allow_nan)) if raw_bundle is None else raw_bundle
    result = auditor.inspect(bundle, case['payloads'], case['rgb'], decision_time_s=case['now'])
    assert result.translation_bound_m is result.attitude_bound_rad is result.point_measurement_bound_m is None
    assert result.missing_evidence == MISSING_TRUST
    assert result.kind == 'unavailable'
    json.dumps(result.snapshot(), allow_nan=False)
    return result


@pytest.mark.parametrize('claimed_class', CLAIM_CLASSES)
def test_complete_metadata_is_consistent_but_every_claim_class_remains_unavailable(claimed_class):
    case = inputs(evidence_class=claimed_class)
    result = inspect(case)
    assert result.status == 'unavailable' and result.consistency == 'consistent'
    assert result.integrity_checked_roles == ROLES
    assert result.declared_classes == tuple((role, claimed_class) for role in ROLES)
    assert result.issues == ('input_integrity_is_not_independent_evidence',)
    # Even an internally constructed result cannot accidentally become a bound.
    with pytest.raises(ValueError):
        replace(result, translation_bound_m=0.)
    with pytest.raises(ValueError):
        replace(result, kind='certified_upper_bound')


@pytest.mark.parametrize('role', ROLES)
@pytest.mark.parametrize('missing', ['reference', 'payload'])
def test_each_missing_role_or_payload_is_reported_unavailable(role, missing):
    case = inputs()
    if missing == 'reference':
        del case['bundle']['artifacts'][role]
    else:
        del case['payloads'][case['bundle']['artifacts'][role]]
    result = inspect(case)
    assert result.status == 'unavailable' and result.consistency == 'incomplete'
    assert f'artifact_{missing}_missing:{role}' in result.issues
    assert role not in result.integrity_checked_roles


def test_missing_bundle_remains_unavailable_without_manufacturing_a_seed():
    case = inputs()
    case['bundle'] = None
    result = inspect(case)
    assert result.status == 'unavailable' and result.consistency == 'incomplete'
    assert result.issues == ('reference_bundle_missing',)


@pytest.mark.parametrize('bad', [True, -.001, .011, float('nan'), float('inf')])
def test_audit_record_cannot_serialize_an_invalid_age_diagnostic(bad):
    result = inspect(inputs())
    with pytest.raises(ValueError):
        replace(result, declared_age_upper_s=bad)


@pytest.mark.parametrize('role', ROLES)
def test_corrupt_payload_latches_invalid_and_later_good_packet_cannot_repair(role):
    case = inputs()
    auditor = ReferenceEvidenceAuditor(case['context'])
    digest = case['bundle']['artifacts'][role]
    case['payloads'][digest] += b' '
    result = inspect(case, auditor)
    assert result.status == 'invalid' and result.issues == ('artifact_digest_mismatch:' + role,)
    later = inputs(sequence=1, exposure=1.01, received=1.012, now=1.015)
    assert inspect(later, auditor).issues == ('audit_lifecycle_invalid', result.issues[0])


@pytest.mark.parametrize('role', ROLES)
@pytest.mark.parametrize('fault', ['missing', 'corrupt'])
def test_supporting_documents_are_required_and_content_bound_but_not_trusted(role, fault):
    case = inputs()
    digest = artifact(case, role)['supporting_sha256']
    if fault == 'missing':
        del case['payloads'][digest]
        result = inspect(case)
        assert result.status == 'unavailable' and result.consistency == 'incomplete'
        assert result.issues == ('artifact_support_missing:' + role,)
    else:
        case['payloads'][digest] += b' changed'
        result = inspect(case)
        assert result.status == 'invalid'
        assert result.issues == ('artifact_support_digest_mismatch:' + role,)
    assert role not in result.integrity_checked_roles


@pytest.mark.parametrize('key', IDENTITIES)
@pytest.mark.parametrize('where', ['bundle', 'capture', 'artifact'])
def test_cross_identity_binding_is_invalid_even_when_artifact_hash_is_correct(key, where):
    case = inputs()
    changed = 'f' * 64 if key == 'configuration_sha256' else 'different-' + key
    if where == 'artifact':
        document = artifact(case)
        document[key] = changed
        put_artifact(case, ROLES[0], document)
    elif where == 'capture':
        case['bundle']['capture'][key] = changed
    else:
        case['bundle'][key] = changed
    result = inspect(case)
    assert result.status == 'invalid' and result.issues == ('binding_mismatch:' + key,)


@pytest.mark.parametrize('key,value', [
    ('version', 'unsupported'), ('role', 'wrong-role'), ('evidence_class', 'certified_upper_bound'),
    ('source_id', ''), ('source_revision', None), ('units', {**UNITS, 'time': 'ms'}),
    ('image_shape', [3, 4, True]), ('translation_bound_m', 0.),
])
def test_invalid_artifact_schema_claim_units_or_extra_bounds_are_rejected(key, value):
    case = inputs()
    document = artifact(case)
    document[key] = value
    put_artifact(case, ROLES[0], document)
    assert inspect(case).status == 'invalid'


@pytest.mark.parametrize('field', ['exposure_at_s', 'received_at_s', 'clock_error_s'])
@pytest.mark.parametrize('bad', [True, None, -1., float('nan'), float('inf')])
def test_invalid_capture_numbers_are_rejected_and_snapshot_stays_json_safe(field, bad):
    case = inputs()
    case['bundle']['capture'][field] = bad
    assert inspect(case, allow_nan=True).status == 'invalid'


@pytest.mark.parametrize('bad', [True, None, -1., float('nan'), float('inf')])
def test_invalid_decision_time_is_json_safe(bad):
    case = inputs()
    case['now'] = bad
    assert inspect(case).status == 'invalid'


@pytest.mark.parametrize('bad', [True, None, -1, 1.5])
def test_capture_sequence_must_be_nonnegative_integer(bad):
    case = inputs()
    case['bundle']['capture']['sequence'] = bad
    assert inspect(case).issues == ('invalid_capture_sequence',)


@pytest.mark.parametrize('now,error,expected', [
    (1.010, 0., 'unavailable'), (1.010000000001, 0., 'invalid'),
    (1.009, .001, 'unavailable'), (1.009000000001, .001, 'invalid'),
])
def test_inclusive_ten_ms_age_boundary_includes_clock_uncertainty(now, error, expected):
    result = inspect(inputs(received=1.001, clock_error=error, now=now))
    assert result.status == expected
    if expected == 'unavailable':
        assert result.declared_age_upper_s == .010
    else:
        assert result.issues == ('capture_age_exceeded',)


@pytest.mark.parametrize('start,end,expected', [
    (.999, 1.009, 'unavailable'), (.999000000001, 1.009, 'invalid'),
    (.999, 1.008999999999, 'invalid'), (2., 1., 'invalid'),
])
def test_artifact_validity_covers_earliest_exposure_through_decision(start, end, expected):
    case = inputs(received=1.001, now=1.009)
    for role in ROLES:
        document = artifact(case, role)
        document.update(valid_from_s=start, valid_until_s=end)
        put_artifact(case, role, document)
    assert inspect(case).status == expected


@pytest.mark.parametrize('field', ['valid_from_s', 'valid_until_s'])
@pytest.mark.parametrize('bad', [True, None, -1., float('nan'), float('inf')])
def test_invalid_artifact_validity_numbers_are_rejected(field, bad):
    case = inputs()
    document = artifact(case)
    document[field] = bad
    put_artifact(case, ROLES[0], document, allow_nan=True)
    assert inspect(case).status == 'invalid'


def test_future_exposure_receive_order_and_backward_decision_are_rejected():
    assert inspect(inputs(received=1.0005)).issues == ('invalid_capture_time_order',)
    assert inspect(inputs(received=1.006, now=1.005)).issues == ('invalid_capture_time_order',)
    case = inputs()
    auditor = ReferenceEvidenceAuditor(case['context'])
    inspect(case, auditor)
    assert inspect(inputs(sequence=1, exposure=1.01, received=1.012, now=1.004), auditor).issues == ('decision_time_backwards',)


def test_replayed_capture_id_is_detected_after_an_intervening_fresh_packet():
    case = inputs()
    auditor = ReferenceEvidenceAuditor(case['context'])
    inspect(case, auditor)
    inspect(inputs(sequence=1, exposure=1.01, received=1.012, now=1.015), auditor)
    old_id = inputs(sequence=2, exposure=1.02, received=1.022, now=1.025)
    old_id['bundle']['capture']['capture_id'] = 'capture-0'
    assert inspect(old_id, auditor).issues == ('capture_id_replayed',)


def test_nonincreasing_capture_counter_and_exposure_are_rejected():
    case = inputs()
    for change, reason in [('sequence', 'capture_sequence_not_increasing'),
                           ('exposure', 'capture_time_not_increasing')]:
        auditor = ReferenceEvidenceAuditor(case['context'])
        inspect(case, auditor)
        later = inputs(sequence=1, exposure=1.001, received=1.003, now=1.006)
        later['bundle']['capture'][change if change == 'sequence' else 'exposure_at_s'] = 0 if change == 'sequence' else 1.
        assert inspect(later, auditor).issues == (reason,)


def test_stationary_or_relabelled_frozen_rgb_cannot_be_distinguished_by_metadata():
    case = inputs(evidence_class='claimed_upper_bound')
    auditor = ReferenceEvidenceAuditor(case['context'])
    first = inspect(case, auditor)
    later = inputs(sequence=1, exposure=1.01, received=1.012, now=1.015,
                   evidence_class='claimed_upper_bound')
    np.testing.assert_array_equal(case['rgb'], later['rgb'])
    second = inspect(later, auditor)
    assert first.consistency == second.consistency == 'consistent'
    assert first.status == second.status == 'unavailable'
    assert 'verified_exposure_attestation' in second.missing_evidence
    # Every role has the same unreviewed source. Matching labels/digests and a
    # fresh counter cannot rule out shared bias or a producer relabelling a freeze.
    assert all(artifact(later, role)['source_id'] == 'unreviewed-shared-source' for role in ROLES)


def test_image_hash_binds_pixels_shape_dtype_and_channel_convention():
    case = inputs()
    assert rgb_sha256(np.asfortranarray(case['rgb'])) == rgb_sha256(case['rgb'])
    same_bytes_new_shape = case['rgb'].reshape(4, 3, 3)
    assert same_bytes_new_shape.tobytes() == case['rgb'].tobytes()
    assert rgb_sha256(same_bytes_new_shape) != rgb_sha256(case['rgb'])
    case['rgb'] = case['rgb'][:, :, ::-1]
    assert inspect(case).issues == ('capture_image_digest_mismatch',)
    for bad in (np.zeros((3, 4, 3), np.float32), np.zeros((3, 4), np.uint8)):
        case = inputs()
        case['rgb'] = bad
        assert inspect(case).status == 'invalid'


def test_duplicate_json_keys_nonfinite_constants_and_invalid_utf8_are_rejected():
    case = inputs()
    duplicate = pack(case['bundle']).replace(b'{', b'{"bundle_id":"duplicate",', 1)
    assert inspect(case, raw_bundle=duplicate).status == 'invalid'
    assert inspect(case, raw_bundle=b'\xff').status == 'invalid'
    raw = case['payloads'][case['bundle']['artifacts'][ROLES[0]]]
    duplicate = raw.replace(b'{', b'{"role":"duplicate",', 1)
    put_artifact(case, ROLES[0], raw=duplicate)
    assert inspect(case).status == 'invalid'


def test_context_and_configuration_identity_are_explicit_and_do_not_reset_maps_or_rank():
    from src.slam.pose_support import PoseChainSupport
    from src.slam.uncertainty import DepthOnlyEvidenceProvider
    from src.exploration.pose_uncertainty import PoseMapUncertainty
    case = inputs()
    assert configuration_sha256({'b': 2, 'a': 1}) == configuration_sha256({'a': 1, 'b': 2})
    with pytest.raises(ValueError):
        replace(case['context'], width=True)
    with pytest.raises(ValueError):
        replace(case['context'], configuration_sha256='not-a-digest')
    new_context = replace(case['context'], lifecycle_id='life-B')
    assert inspect(case, ReferenceEvidenceAuditor(new_context)).status == 'invalid'
    reset = inputs(context=new_context)
    result = inspect(reset)
    assert result.status == 'unavailable' and result.lifecycle_id == 'life-B'
    support = PoseChainSupport()
    support.update(0., accepted=True, rank=0, seeded=True)
    support.update(.1, accepted=True, rank=5)
    support.update(.2, accepted=True, rank=6)
    assert not support.supported
    provider = DepthOnlyEvidenceProvider()
    seed = provider.observe(0., accepted=True, seeded=True, support_state='seeded')
    assert seed.translation_bound_m is None and 'without_error_certificate' in seed.seed_provenance
    gate = PoseMapUncertainty()
    assert gate.check(result.snapshot(), now=1.005, max_age=.15, pose=np.eye(4),
                      points=np.zeros((1, 3)), camera_offset=.4, budget=.05,
                      body_xy=np.zeros(2)) == 'pose_uncertainty_unavailable'
    assert gate.navigation is None and gate.frame_id is None


def test_reproducible_synthetic_audit_report():
    case = inputs(evidence_class='claimed_upper_bound')
    complete = inspect(case)
    missing = inputs()
    missing['bundle'] = None
    corrupt = inputs()
    digest = corrupt['bundle']['artifacts'][ROLES[0]]
    corrupt['payloads'][digest] += b' '
    auditor = ReferenceEvidenceAuditor(case['context'])
    inspect(case, auditor)
    relabelled = inputs(sequence=1, exposure=1.01, received=1.012, now=1.015)
    report = dict(kind='synthetic_reference_input_consistency_audit', criteria_revision='b968c32',
                  physical_trials=0, certified_pose_bounds=None, context=asdict(case['context']),
                  rgb_values=case['rgb'].tolist(), synthetic_bundle=case['bundle'],
                  synthetic_payloads={key: value.decode() for key, value in case['payloads'].items()},
                  outcomes=dict(complete_claimed_bound=complete.snapshot(), missing_bundle=inspect(missing).snapshot(),
                                corrupt_payload=inspect(corrupt).snapshot(),
                                relabelled_frozen_or_stationary_rgb=inspect(relabelled, auditor).snapshot()))
    assert all(row['translation_bound_m'] is None for row in report['outcomes'].values())
    encoded = json.dumps(report, indent=2, allow_nan=False)
    path = os.environ.get('ARGUS_REFERENCE_AUDIT_ARTIFACTS')
    if path:
        folder = Path(path)
        folder.mkdir(parents=True, exist_ok=False)
        (folder/'reference-input-audit-report.json').write_text(encoded, encoding='utf-8')
