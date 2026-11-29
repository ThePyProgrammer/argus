"""Reference-input consistency audit, never a certificate or trust authority.

Hashes bind supplied bytes and declared metadata; they cannot attest to exposure,
independence, calibration accuracy, hardware configuration or a global enclosure.
No pose/truth/map enters this audit and no successful metric state is available.
"""
from dataclasses import asdict, dataclass
from fractions import Fraction
import hashlib
import json
import math
import re

import numpy as np


BUNDLE_VERSION = 'reference_input_bundle_v1'
ARTIFACT_VERSION = 'reference_artifact_metadata_v1'
CAPTURE_VERSION = 'reference_capture_record_v1'
ROLES = ('camera_calibration', 'mount_calibration', 'survey_reference',
         'image_error_domain', 'capture_time', 'global_pose_enclosure')
CLAIM_CLASSES = ('nominal', 'empirical', 'conditional_analytic', 'probabilistic', 'claimed_upper_bound')
IDENTITIES = ('camera_id', 'world_frame_id', 'lifecycle_id', 'domain_id', 'clock_id', 'configuration_sha256')
UNITS = {'length': 'm', 'angle': 'rad', 'time': 's', 'image': 'px', 'ray': 'dimensionless'}
MISSING_TRUST = ('independently_reviewed_provenance', 'verified_exposure_attestation',
                 'independently_established_domain_error_envelopes',
                 'independently_verified_global_pose_enclosure')
MAX_AGE = Fraction(1, 100)


def _text(value):
    if not isinstance(value, str) or not value.strip():
        raise ValueError('invalid_text_identity')
    return value


def _digest(value):
    if not isinstance(value, str) or re.fullmatch('[0-9a-f]{64}', value) is None:
        raise ValueError('invalid_sha256_identity')
    return value


def configuration_sha256(configuration):
    """Identity of caller-declared effective settings, not hardware attestation."""
    if not isinstance(configuration, dict):
        raise ValueError('configuration_must_be_an_object')
    try:
        encoded = json.dumps(configuration, sort_keys=True, separators=(',', ':'),
                             allow_nan=False, ensure_ascii=False).encode('utf-8')
    except (ValueError, TypeError) as error:
        raise ValueError('invalid_declared_configuration') from error
    return hashlib.sha256(encoded).hexdigest()


def rgb_sha256(rgb):
    """Hash logical RGB pixels plus shape/type/convention, independent of strides."""
    if (not isinstance(rgb, np.ndarray) or rgb.dtype != np.uint8 or rgb.ndim != 3
            or rgb.shape[2] != 3 or min(rgb.shape[:2]) <= 0):
        raise ValueError('invalid_rgb_image')
    header = json.dumps(dict(version='rgb_uint8_c_order_v1', color_order='RGB',
                             shape=list(rgb.shape)), sort_keys=True, separators=(',', ':')).encode('utf-8')
    return hashlib.sha256(header + b'\0' + np.ascontiguousarray(rgb).tobytes()).hexdigest()


def _unique_pairs(pairs):
    result = {}
    for key, value in pairs:
        if key in result:
            raise ValueError('duplicate_json_key')
        result[key] = value
    return result


def _bad_constant(value):
    raise ValueError('nonfinite_json_number')


def _document(payload):
    if not isinstance(payload, bytes):
        raise ValueError('json_payload_must_be_bytes')
    try:
        result = json.loads(payload.decode('utf-8'), object_pairs_hook=_unique_pairs,
                            parse_float=Fraction, parse_constant=_bad_constant)
    except (UnicodeError, ValueError, TypeError, OverflowError) as error:
        raise ValueError('invalid_json_document') from error
    if not isinstance(result, dict):
        raise ValueError('json_document_must_be_an_object')
    return result


def _time(value):
    # JSON decimal seconds are exact rationals. External float decision times
    # use their shortest decimal form, avoiding a rounding epsilon at 10 ms.
    # This checks declared times, not the accuracy/trust of the source clock.
    if type(value) in (int, Fraction):
        result = Fraction(value)
    elif type(value) is float and math.isfinite(value):
        result = Fraction(str(value))
    else:
        raise ValueError('invalid_declared_time')
    if result < 0:
        raise ValueError('invalid_declared_time')
    return result


@dataclass(frozen=True)
class ReferenceAuditContext:
    camera_id: str
    world_frame_id: str
    lifecycle_id: str
    domain_id: str
    clock_id: str
    configuration_sha256: str
    width: int
    height: int

    def __post_init__(self):
        for key in IDENTITIES[:-1]:
            _text(getattr(self, key))
        _digest(self.configuration_sha256)
        if any(type(v) is not int or v <= 0 for v in (self.width, self.height)):
            raise ValueError('invalid_context_dimensions')

    def bindings(self):
        return {key: getattr(self, key) for key in IDENTITIES}

    @property
    def image_shape(self):
        return [self.height, self.width, 3]


@dataclass(frozen=True)
class ReferenceInputAudit:
    lifecycle_id: str
    status: str
    consistency: str
    issues: tuple[str, ...]
    integrity_checked_roles: tuple[str, ...] = ()
    declared_classes: tuple[tuple[str, str], ...] = ()
    declared_age_upper_s: float | None = None
    version: str = 'reference_input_audit_v1'
    kind: str = 'unavailable'
    scope: str = 'reference_input_consistency_only'
    translation_bound_m: None = None
    attitude_bound_rad: None = None
    point_measurement_bound_m: None = None
    missing_evidence: tuple[str, ...] = MISSING_TRUST

    def __post_init__(self):
        if (self.status not in ('unavailable', 'invalid')
                or self.consistency not in ('consistent', 'incomplete', 'invalid')
                or self.kind != 'unavailable'
                or any(value is not None for value in (self.translation_bound_m, self.attitude_bound_rad,
                                                       self.point_measurement_bound_m))):
            raise ValueError('audit_cannot_represent_metric_permission')
        age = self.declared_age_upper_s
        if age is not None and (type(age) not in (int, float) or not math.isfinite(age) or not 0 <= age <= .010):
            raise ValueError('invalid_audit_age_diagnostic')

    def snapshot(self):
        return asdict(self)


class ReferenceEvidenceAuditor:
    """Stateful receipt/metadata audit; intentionally cannot authorize motion.

    Missing inputs retain unavailable status. Schema, identity, time, digest or
    replay faults latch invalid for this instance. Complete metadata remains
    unavailable because independent scientific/source trust is not implemented.
    Capture IDs are retained for this instance's lifetime (O(captures) memory).
    Constructing another auditor does not reset any SLAM support or map ledger.
    """
    def __init__(self, context: ReferenceAuditContext):
        if not isinstance(context, ReferenceAuditContext):
            raise ValueError('explicit_audit_context_required')
        self.context = context
        self._invalid = None
        self._last_decision = None
        self._last_exposure = None
        self._last_sequence = None
        self._capture_ids = set()

    def _bindings(self, document):
        for key, expected in self.context.bindings().items():
            if document.get(key) != expected:
                raise ValueError('binding_mismatch:' + key)
        shape = document.get('image_shape')
        if (not isinstance(shape, list) or len(shape) != 3
                or any(type(value) is not int for value in shape) or shape != self.context.image_shape):
            raise ValueError('image_shape_mismatch')

    def inspect(self, bundle, payloads, rgb, *, decision_time_s):
        """Inspect raw JSON bundle/artifact bytes against an actual RGB array.

        Artifact metadata schema: version, artifact_id, role, evidence_class,
        source_id, source_revision, identities, image_shape, units, validity and
        supporting_sha256. Supporting document bytes are integrity-checked, not
        scientifically reviewed or authenticated by this API.
        """
        checked, claims, issues = [], [], []
        age = None

        def result(status, consistency, reasons):
            return ReferenceInputAudit(self.context.lifecycle_id, status, consistency, tuple(reasons),
                                       tuple(checked), tuple(claims), age)

        if self._invalid is not None:
            return result('invalid', 'invalid', ('audit_lifecycle_invalid', self._invalid))
        try:
            image_digest = rgb_sha256(rgb)
            if list(rgb.shape) != self.context.image_shape:
                raise ValueError('image_shape_mismatch')
            now = _time(decision_time_s)
            if self._last_decision is not None and now < self._last_decision:
                raise ValueError('decision_time_backwards')
            self._last_decision = now
            if bundle is None:
                return result('unavailable', 'incomplete', ('reference_bundle_missing',))
            document = _document(bundle)
            if document.get('version') != BUNDLE_VERSION:
                raise ValueError('unsupported_bundle_version')
            _text(document.get('bundle_id'))
            self._bindings(document)
            capture = document.get('capture')
            if not isinstance(capture, dict) or capture.get('version') != CAPTURE_VERSION:
                raise ValueError('invalid_capture_record')
            self._bindings(capture)
            _text(capture.get('source_id'))
            capture_id = _text(capture.get('capture_id'))
            sequence = capture.get('sequence')
            if type(sequence) is not int or sequence < 0:
                raise ValueError('invalid_capture_sequence')
            exposure, received, error = (_time(capture.get(key)) for key in
                                         ('exposure_at_s', 'received_at_s', 'clock_error_s'))
            if exposure - error < 0 or not exposure + error <= received <= now:
                raise ValueError('invalid_capture_time_order')
            if now - exposure + error > MAX_AGE:
                raise ValueError('capture_age_exceeded')
            age = float(now - exposure + error)
            if capture_id in self._capture_ids:
                raise ValueError('capture_id_replayed')
            if self._last_sequence is not None and sequence <= self._last_sequence:
                raise ValueError('capture_sequence_not_increasing')
            if self._last_exposure is not None and exposure <= self._last_exposure:
                raise ValueError('capture_time_not_increasing')
            if _digest(capture.get('rgb_sha256')) != image_digest:
                raise ValueError('capture_image_digest_mismatch')
            self._capture_ids.add(capture_id)
            self._last_sequence, self._last_exposure = sequence, exposure
            references = document.get('artifacts')
            if not isinstance(references, dict) or any(role not in ROLES for role in references):
                raise ValueError('invalid_artifact_references')
            if payloads is None:
                payloads = {}
            if not isinstance(payloads, dict):
                raise ValueError('invalid_artifact_payload_map')
            for role in ROLES:
                if role not in references:
                    issues.append('artifact_reference_missing:' + role)
                    continue
                digest = _digest(references[role])
                if digest not in payloads:
                    issues.append('artifact_payload_missing:' + role)
                    continue
                payload = payloads[digest]
                if not isinstance(payload, bytes) or hashlib.sha256(payload).hexdigest() != digest:
                    raise ValueError('artifact_digest_mismatch:' + role)
                artifact = _document(payload)
                if artifact.get('version') != ARTIFACT_VERSION or artifact.get('role') != role:
                    raise ValueError('artifact_schema_or_role_mismatch:' + role)
                required = {'version', 'artifact_id', 'role', 'evidence_class', 'source_id',
                            'source_revision', 'units', 'valid_from_s', 'valid_until_s',
                            'image_shape', 'supporting_sha256', *IDENTITIES}
                if set(artifact) != required:
                    raise ValueError('artifact_metadata_fields_mismatch:' + role)
                self._bindings(artifact)
                for key in ('artifact_id', 'source_id', 'source_revision'):
                    _text(artifact.get(key))
                claim = artifact.get('evidence_class')
                if claim not in CLAIM_CLASSES:
                    raise ValueError('unsupported_evidence_class:' + role)
                if artifact.get('units') != UNITS:
                    raise ValueError('artifact_units_mismatch:' + role)
                start, end = _time(artifact.get('valid_from_s')), _time(artifact.get('valid_until_s'))
                if not start <= exposure - error <= now <= end:
                    raise ValueError('artifact_validity_not_covering_capture_and_decision:' + role)
                supporting_digest = _digest(artifact.get('supporting_sha256'))
                if supporting_digest not in payloads:
                    issues.append('artifact_support_missing:' + role)
                    continue
                supporting = payloads[supporting_digest]
                if not isinstance(supporting, bytes) or hashlib.sha256(supporting).hexdigest() != supporting_digest:
                    raise ValueError('artifact_support_digest_mismatch:' + role)
                checked.append(role)
                claims.append((role, claim))
            return result('unavailable', 'incomplete' if issues else 'consistent',
                          issues or ('input_integrity_is_not_independent_evidence',))
        except (ValueError, TypeError, OverflowError, RecursionError) as error:
            self._invalid = str(error)
            return result('invalid', 'invalid', (self._invalid,))
