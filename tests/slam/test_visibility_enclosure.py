"""D14-19 exact occupancy math; no rendering, physics or runtime trust."""
from dataclasses import replace
from fractions import Fraction as F
from itertools import product
import datetime
import hashlib
import json
import math
import os
from pathlib import Path
import time

import numpy as np
import pytest

from src.slam.visibility_enclosure import OccupancyEnvelope, joint_visibility_enclosure
from src.slam.simulator_sensor_bounds import _norm_upper


ZERO = ((0, 0), (0, 0))
WALL = ((-4, 4), (-4, 4), (4, 4))
FOREGROUND = ((-F(1, 32), F(1, 32)), (-1, 1), (2, 2))


def fixed(box):
    return OccupancyEnvelope(box, box)


def evaluate(objects, slopes=ZERO, *, complete=True, limit=10):
    return joint_visibility_enclosure(slopes, objects, max_depth_m=limit, complete_cover_assumed=complete)


def contains(result, depth):
    return any(lo <= depth <= hi for lo, hi in result.first_depth_outer_union)


def exact_first_hit(ray, boxes, limit=F(10)):
    """Independent per-world slab oracle with a fixed ray; not interval code."""
    hits = []
    for box in boxes:
        enter, leave = F(0), limit
        for direction, bounds in zip((*ray, F(1)), box):
            lo, hi = map(F, bounds)
            if direction == 0:
                if not lo <= 0 <= hi:
                    break
            else:
                a, b = sorted((lo / direction, hi / direction))
                enter, leave = max(enter, a), min(leave, b)
        else:
            if 0 < enter <= leave:
                hits.append(enter)
    return min(hits) if hits else None


def save_report(name, data):
    destination = os.environ.get('ARGUS_VISIBILITY_ARTIFACTS')
    if destination:
        folder = Path(destination)
        folder.mkdir(parents=True, exist_ok=True)
        path = folder / name
        assert not path.exists(), 'Preserve previous outcomes; choose a fresh directory'
        path.write_text(json.dumps(data, indent=2, allow_nan=False), encoding='utf-8')


def test_missing_complete_cover_erases_first_depth_and_free_prefix_claims():
    result = evaluate([fixed(WALL)], complete=False)
    assert result.analysis_status == 'unavailable'
    assert result.first_depth_outer_union is result.open_free_prefix is result.guaranteed_hit_by is None
    assert result.no_hit_not_excluded is None
    snapshot = result.snapshot()
    assert snapshot['conditional_first_depth_outer_union_m'] is None
    assert snapshot['conditional_open_free_prefix_m'] is None


def test_optional_foreground_retains_both_branches_despite_exact_wall_point():
    wall_only = evaluate([fixed(WALL)])
    hidden = evaluate([fixed(WALL), OccupancyEnvelope(FOREGROUND)])
    assert wall_only.first_depth_outer_union == ((F(4), F(4)),)
    assert hidden.first_depth_outer_union == ((F(2), F(2)), (F(4), F(4)))
    assert hidden.open_free_prefix == 2 and hidden.guaranteed_hit_by == 4
    # The returned (0,0,4) is an exact wall point in both worlds. That alone
    # supplies no evidence excluding occupancy at2 m or clearing that ray.
    assert exact_first_hit((F(0), F(0)), [WALL]) == 4
    assert exact_first_hit((F(0), F(0)), [WALL, FOREGROUND]) == 2
    assert not hidden.no_hit_not_excluded


def test_full_foreground_caps_all_first_hits_and_excludes_wall_branch():
    result = evaluate([fixed(WALL), fixed(FOREGROUND)])
    assert result.first_depth_outer_union == ((F(2), F(2)),)
    assert result.open_free_prefix == result.guaranteed_hit_by == 2


def test_definitely_missed_foreground_does_not_remove_wall():
    missed = ((1, 2), (-1, 1), (2, 3))
    assert evaluate([fixed(WALL), fixed(missed)]).first_depth_outer_union == ((F(4), F(4)),)


def test_inner_occupancy_caps_uncertain_front_without_using_outer_as_guaranteed():
    outer = ((-1, 1), (-1, 1), (F(199, 100), F(211, 100)))
    inner = ((-F(1, 2), F(1, 2)), (-F(1, 2), F(1, 2)), (F(201, 100), F(209, 100)))
    result = evaluate([fixed(WALL), OccupancyEnvelope(outer, inner)])
    assert result.first_depth_outer_union == ((F(199, 100), F(201, 100)),)
    assert result.open_free_prefix == F(199, 100)
    assert result.guaranteed_hit_by == F(201, 100)
    no_inner = evaluate([fixed(WALL), OccupancyEnvelope(outer)])
    assert contains(no_inner, F(4)) and no_inner.guaranteed_hit_by == 4


def test_individually_insufficient_inner_witness_does_not_claim_a_miss_exists():
    left = ((-1, 0), (-1, 1), (2, 2))
    right = ((0, 1), (-1, 1), (2, 2))
    slopes = ((-F(1, 4), F(1, 4)), (0, 0))
    result = evaluate([fixed(left), fixed(right)], slopes)
    assert result.first_depth_outer_union == ((F(2), F(2)),)
    assert result.guaranteed_hit_by is None and result.no_hit_not_excluded
    # Their union covers all rays, but this sufficient inner-box method does
    # not solve coverage by multiple boxes. 'Not excluded' is deliberately weak.
    for x in (-F(1, 4), F(0), F(1, 4)):
        assert exact_first_hit((x, F(0)), [left, right]) == 2


def test_empty_cover_and_objects_past_limit_retain_no_hit_and_domain_boundary():
    for objects in ([], [fixed(((-1, 1), (-1, 1), (11, 12)))]):
        result = evaluate(objects)
        assert result.first_depth_outer_union == ()
        assert result.no_hit_not_excluded and result.guaranteed_hit_by is None
        assert result.open_free_prefix == 10


@pytest.mark.parametrize('slope', [-F(1, 2), F(0), F(1, 2)])
def test_signed_and_zero_slopes_closed_grazing_and_next_float(slope):
    x = 2 * slope
    contact = ((x, x), (0, 0), (2, 2))
    result = evaluate([fixed(contact)], ((slope, slope), (0, 0)))
    assert result.first_depth_outer_union == ((F(2), F(2)),)
    assert result.open_free_prefix == result.guaranteed_hit_by == 2
    moved = ((math.nextafter(float(x), math.inf), math.nextafter(float(x), math.inf)), (0, 0), (2, 2))
    miss = evaluate([fixed(moved)], ((slope, slope), (0, 0)))
    assert miss.first_depth_outer_union == () and miss.no_hit_not_excluded


def test_rounding_encloses_exact_depth_and_shortens_open_prefix():
    depth = F(1, 10)
    box = ((-1, 1), (-1, 1), (depth, depth))
    result = evaluate([fixed(box)])
    snapshot = result.snapshot()
    lo, hi = map(F, snapshot['conditional_first_depth_outer_union_m'][0])
    assert lo <= depth <= hi
    assert F(snapshot['conditional_open_free_prefix_m']) <= depth
    assert F(snapshot['conditional_guaranteed_hit_by_m']) >= depth
    assert snapshot['exact_first_depth_outer_union_m'] == [['1/10', '1/10']]
    # The exact boundary is occupied and is excluded from the OPEN prefix.
    assert exact_first_hit((F(0), F(0)), [box]) == depth


def test_union_merges_overlaps_but_preserves_disjoint_branches():
    objects = [OccupancyEnvelope(((-1, 1), (-1, 1), z)) for z in ((1, 2), (2, 3), (4, 5))]
    result = evaluate(objects)
    assert result.first_depth_outer_union == ((F(1), F(3)), (F(4), F(5)))
    assert result.no_hit_not_excluded and result.open_free_prefix == 1


@pytest.mark.parametrize('box,inner', [
    (((-1, 1), (-1, 1)), None),
    (((-1, 1), (-1, 1), (0, 2)), None),
    (((1, -1), (-1, 1), (1, 2)), None),
    (((False, 1), (-1, 1), (1, 2)), None),
    (((-1, 1), (-1, 1), (1, float('nan'))), None),
    (WALL, ((-5, 5), (-1, 1), (4, 4))),
    (WALL, ((-1, 1), (-1, 1), (3, 4))),
])
def test_invalid_occupancy_envelopes_are_rejected(box, inner):
    with pytest.raises((ValueError, TypeError)):
        OccupancyEnvelope(box, inner)


@pytest.mark.parametrize('slopes,objects,limit,complete', [
    (((0, 0),), [], 10, True),
    (((1, -1), (0, 0)), [], 10, True),
    (((False, 0), (0, 0)), [], 10, True),
    (((0, float('inf')), (0, 0)), [], 10, True),
    (ZERO, [{}], 10, True), (ZERO, [], 0, True), (ZERO, [], -1, True),
    (ZERO, [], float('nan'), True), (ZERO, [], True, True),
    (ZERO, [], F(2)**4096, True), (ZERO, [], 10, 1),
])
def test_invalid_ray_domain_or_cover_premise_produces_no_claim(slopes, objects, limit, complete):
    result = joint_visibility_enclosure(slopes, objects, max_depth_m=limit, complete_cover_assumed=complete)
    assert result.analysis_status == 'invalid'
    assert result.first_depth_outer_union is result.open_free_prefix is None


def test_exact_grid_of_worlds_never_escapes_outer_union_or_enters_clear_prefix():
    started = time.perf_counter()
    domains = ((-F(1, 2), F(1, 2)), (F(0), F(1, 2)),
               (-F(1, 2), -F(1, 4)), (F(0), F(0)), (F(1, 4), F(1, 2)))
    centers = (-F(1, 2), F(0), F(1, 2))
    boxes = [((x-F(1, 8), x+F(1, 8)), (y-F(1, 8), y+F(1, 8)), (F(2), F(9, 4)))
             for x, y in product(centers, repeat=2)]
    hull = ((-F(5, 8), F(5, 8)), (-F(5, 8), F(5, 8)), (F(2), F(9, 4)))
    count, misses = 0, 0
    for qx, qy in product(domains, repeat=2):
        result = evaluate([fixed(WALL), OccupancyEnvelope(hull)], (qx, qy))
        xs, ys = (sorted({lo, (lo+hi)/2, hi}) for lo, hi in (qx, qy))
        for ray, optional in product(product(xs, ys), [None, *boxes]):
            world = [WALL] if optional is None else [WALL, optional]
            hit = exact_first_hit(ray, world)
            count += 1
            if hit is None:
                misses += 1
                assert result.no_hit_not_excluded
            else:
                assert contains(result, hit)
                assert result.open_free_prefix <= hit
                assert result.guaranteed_hit_by is None or hit <= result.guaranteed_hit_by
    save_report('grid-validation.json', dict(criteria_revision='099f372', grid_domains=repr(domains),
        worlds_per_ray=10, domain_pairs=25, checked_world_ray_pairs=count, no_hit_cases=misses,
        all_first_hits_enclosed=True, no_hit_before_open_prefix=True,
        elapsed_wall_s=time.perf_counter()-started, operational_bounds_available=False))


def test_archived_geometry_pair_retains_visibility_branches_without_rendering():
    started = time.perf_counter()
    folder = Path('outputs/exploration-planning/independent-evidence-14/gl-source-test-07')
    report_path = folder/'gl-source-report.json'
    if not report_path.exists():
        pytest.skip('Local-only D14-18 archive absent; synthetic exact cases still run')
    report = json.loads(report_path.read_text())
    for name, digest in report['artifact_sha256'].items():
        assert hashlib.sha256((folder/name).read_bytes()).hexdigest() == digest
    k = report['reference_pinhole']
    qx, qy = (F(160)-F(k['cx']))/F(k['fx']), -(F(120)-F(k['cy']))/F(k['fy'])
    boxes = []
    for profile in report['profiles'][-2:]:
        b = profile['authored_double_box']
        center = list(map(F, b['position']))
        center[2] = -center[2]  # Explicit optical axial-z convention.
        boxes.append(tuple((p-F(h), p+F(h)) for p, h in zip(center, b['halfsize'])))
    outer = tuple((min(a[0], b[0]), max(a[1], b[1])) for a, b in zip(*boxes))
    inner = tuple((max(a[0], b[0]), min(a[1], b[1])) for a, b in zip(*boxes))
    # Fixed finite patch covers these two diagnostic rays; not a production map.
    slopes = ((qx, qx), (qy, qy))
    result = evaluate([fixed(WALL), OccupancyEnvelope(outer, inner)], slopes)
    reference = [exact_first_hit((qx, qy), [box, WALL]) for box in boxes]
    assert [float(v) for v in reference] == report['geometry_pair']['reference_center_depths_m']
    assert all(contains(result, v) for v in reference)
    assert len(result.first_depth_outer_union) == 2
    assert result.guaranteed_hit_by == 4
    assert result.open_free_prefix == reference[1] < reference[0]
    assert not evaluate([fixed(WALL), OccupancyEnvelope(outer, inner)], slopes, complete=False).first_depth_outer_union
    arrays = [np.load(folder/(p['label']+'.npz'))['before'] for p in report['profiles'][-2:]]
    assert np.array_equal(*arrays)
    wall_point_radii = []
    wall_point_squared = []
    for image in arrays:
        measured = F(float(image[120, 160]))
        # A candidate occupied surface point, not necessarily the nominal
        # ray's first surface and not an independent source-return witness.
        delta = ((measured-4)*qx, (measured-4)*qy, measured-4)
        squared = sum(component**2 for component in delta)
        radius = _norm_upper(squared)
        assert squared == (measured-4)**2 * (qx*qx+qy*qy+1)
        assert F(radius)**2 >= squared and F(radius) <= F(1, 1000)
        assert -4 <= 4*qx <= 4 and -4 <= 4*qy <= 4
        wall_point_squared.append(str(squared))
        wall_point_radii.append(radius)
    optional = evaluate([fixed(WALL), OccupancyEnvelope(FOREGROUND)])
    save_report('archive-validation.json', dict(criteria_revision='099f372',
        source_archive=str(folder), source_report_sha256=hashlib.sha256(report_path.read_bytes()).hexdigest(),
        all_archived_digests_verified=True, reference_depths_exact=list(map(str, reference)),
        joint_visibility=result.snapshot(), optional_unseen_foreground=optional.snapshot(),
        actual_rendered_depths_m=report['geometry_pair']['observed_center_depths_m'],
        candidate_wall_point_error_upper_m=wall_point_radii,
        exact_candidate_wall_point_squared_error_m2=wall_point_squared,
        candidate_wall_point_scope='reused_authored_fixture_existential_point_only_not_source_attestation_or_free_space',
        authored_geometry_diagnostic_only=True, operational_bounds_available=False,
        live_exploration_attempts=0, new_render_calls=0, physical_trials=0,
        finished_utc=datetime.datetime.now(datetime.timezone.utc).isoformat(),
        elapsed_wall_s=time.perf_counter()-started))


def test_conditional_complete_cover_cannot_promote_metric_evidence_or_consumer():
    result = evaluate([fixed(WALL)])
    with pytest.raises(ValueError):
        replace(result, metric_status='certified_upper_bound')
    with pytest.raises(ValueError):
        replace(result, point_measurement_bound_m=0.)
    snapshot = result.snapshot()
    assert not snapshot['complete_cover_verified']
    assert snapshot['point_measurement_bound_m'] is snapshot['translation_bound_m'] is snapshot['attitude_bound_rad'] is None
    json.dumps(snapshot, allow_nan=False)
    from src.exploration.pose_uncertainty import PoseMapUncertainty
    gate = PoseMapUncertainty()
    assert gate.check(snapshot, now=0., max_age=.010, pose=np.eye(4), points=np.empty((0, 3)),
        camera_offset=.4, budget=.05, body_xy=np.zeros(2)) == 'pose_uncertainty_unavailable'
