"""D14-20 exact ideal-affine subcomponent, never a GPU/source certificate."""
from dataclasses import replace
from fractions import Fraction as F
from itertools import product
import datetime
import hashlib
import json
import os
from pathlib import Path
import time

import numpy as np
import pytest

from src.slam.simulator_sensor_bounds import ideal_box_transform_budget


def arguments(name='identity'):
    result = dict(reference_position=np.zeros(3), reference_matrix=np.eye(3),
        reference_halfsize=np.ones(3), scene_position=np.zeros(3, dtype=np.float32),
        scene_matrix=np.eye(3, dtype=np.float32), scene_halfsize=np.ones(3, dtype=np.float32))
    if name == 'translation':
        result['scene_position'] = np.array([2.**-20, -2.**-21, 2.**-22], dtype=np.float32)
    elif name in ('rotation_and_scale', 'general_affine_not_physical_rotation'):
        result['reference_position'] = np.array([1./3, -1./7, 3./5])
        result['reference_halfsize'] = np.array([.123456789, .2, 1.00000012])
        result['reference_matrix'] = (np.array([[0., -1., 0.], [1., 0., 0.], [0., 0., 1.]])
            if name=='rotation_and_scale' else np.array([[1., .25, 0.], [0., 2., -.125], [.5, 0., 1.]]))
        signs = np.array([[1., -1., 1.], [-1., 1., -1.], [1., -1., 1.]])
        result['scene_matrix'] = np.float32(result['reference_matrix']+signs*2.**-20)
        result['scene_halfsize'] = np.float32(result['reference_halfsize']+np.array([1.,-1.,1.])*2.**-23)
        result['scene_position'] = np.float32(result['reference_position']+np.array([-1.,1.,-1.])*2.**-21)
    return result


def exact_array(values):
    raw = np.asarray(values)
    return np.array([F(float(v)) for v in raw.flat], dtype=object).reshape(raw.shape)


def exact_map(args, prefix, v):
    return (exact_array(args[prefix+'_position']) + exact_array(args[prefix+'_matrix']) @
            (exact_array(args[prefix+'_halfsize'])*np.array(v, dtype=object)))


def independently_squared(args, v):
    delta = exact_map(args, 'scene', v)-exact_map(args, 'reference', v)
    return sum(value*value for value in delta)


def save(name, report):
    folder = os.environ.get('ARGUS_BOX_TRANSFORM_ARTIFACTS')
    if folder:
        destination=Path(folder)
        destination.mkdir(parents=True, exist_ok=True)
        path=destination/(name+'.json')
        assert not path.exists(), 'Preserve prior outcomes; use a fresh output directory'
        path.write_text(json.dumps(report,indent=2,allow_nan=False),encoding='utf-8')


@pytest.mark.parametrize('name', ['identity','translation','rotation_and_scale','general_affine_not_physical_rotation'])
def test_all_exact_grid_points_and_independent_corner_maximum_are_enclosed(name):
    started=time.perf_counter()
    args=arguments(name)
    result=ideal_box_transform_budget(**args)
    assert result.analysis_status=='conditional'
    bound=F(result.conditional_ideal_box_discrepancy_upper_m)
    grid=(F(-1),-F(1,2),F(0),F(1,2),F(1))
    errors=[independently_squared(args,v) for v in product(grid,repeat=3)]
    corner_max=max(independently_squared(args,v) for v in product((-1,1),repeat=3))
    assert max(errors)==corner_max
    assert all(value<=bound*bound for value in errors)
    assert F(result.diagnostics['exact_maximum_squared_discrepancy_m2'])==corner_max
    assert result.diagnostics['matrix_layout']=='row_major_3x3'
    if name=='identity':assert bound==0
    if name=='translation':assert all(value==F(21,2**44) for value in errors)
    exact_inputs={key:np.array([str(v) for v in exact_array(values).flat]).reshape(np.shape(values)).tolist()
                  for key,values in args.items()}
    save(name,dict(criteria_revision='be1da50',case=name,result=result.snapshot(),
        exact_input_values=exact_inputs,exact_grid_size=len(errors),
        independent_corner_maximum_squared_m2=str(corner_max),all_grid_points_enclosed=True,
        elapsed_wall_s=time.perf_counter()-started,operational_bounds_available=False))


@pytest.mark.parametrize('field,bad', [
    ('reference_position',None), ('reference_position',[True,0,0]),
    ('reference_position',[float('nan'),0,0]), ('reference_position',[float('inf'),0,0]),
    ('reference_matrix',[1]*9), ('scene_matrix',[[1,0,0],[0,1,0]]),
    ('reference_halfsize',[0,1,1]), ('scene_halfsize',[-1,1,1]),
    ('scene_position',[.1,0,0]), ('scene_position',[F(1,10),0,0]),
    ('scene_position',[False,0,0]), ('scene_position',[1e300,0,0]),
    ('scene_matrix',[[1,0,0],[0,1,0],[0,0,.1]]),
    ('reference_position',[1e300,0,0]), ('scene_halfsize',[1,True,1]),
])
def test_invalid_or_unrepresentable_affine_inputs_fail_closed(field,bad):
    args=arguments()
    args[field]=bad
    result=ideal_box_transform_budget(**args)
    assert result.analysis_status=='invalid'
    assert result.conditional_ideal_box_discrepancy_upper_m is None
    assert result.point_measurement_bound_m is None
    json.dumps(result.snapshot(),allow_nan=False)


def test_exact_float32_value_is_distinct_from_nominal_binary64_decimal():
    args=arguments()
    args['scene_position']=np.array([.1,0,0],dtype=np.float32)
    args['reference_position']=np.array([.1,0,0])
    result=ideal_box_transform_budget(**args)
    delta=abs(F(float(np.float32(.1)))-F(.1))
    assert F(result.conditional_ideal_box_discrepancy_upper_m)==delta


def test_archived_box_fields_are_only_a_diagnostic_ideal_transform_budget():
    started=time.perf_counter()
    folder=Path('outputs/exploration-planning/independent-evidence-14/gl-source-test-07')
    path=folder/'gl-source-report.json'
    if not path.exists():pytest.skip('Local-only D14-18 archive absent; exact synthetic checks still run')
    archive=json.loads(path.read_text())
    for filename,digest in archive['artifact_sha256'].items():
        assert hashlib.sha256((folder/filename).read_bytes()).hexdigest()==digest
    profiles=[]
    for profile in archive['profiles'][-2:]:
        reference=profile['authored_double_box'];draw=profile['draw_float32_box']
        args=dict(reference_position=reference['position'],reference_matrix=np.eye(3),
            reference_halfsize=reference['halfsize'],scene_position=draw['position'],
            scene_matrix=draw['matrix'],scene_halfsize=draw['halfsize'])
        # Source layout: mjvGeom.mat is row-major, transposed into column-major
        # glMultMatrixf storage. Ideal T*R*S applies the same 3x3 linear map.
        assert np.array_equal(draw['matrix'],np.eye(3))
        result=ideal_box_transform_budget(**args)
        assert result.analysis_status=='conditional'
        maximum=max(independently_squared(args,v) for v in product((-1,1),repeat=3))
        assert F(result.conditional_ideal_box_discrepancy_upper_m)**2>=maximum
        assert F(result.diagnostics['exact_maximum_squared_discrepancy_m2'])==maximum
        profiles.append(dict(label=profile['label'],result=result.snapshot(),
            independent_corner_maximum_squared_m2=str(maximum)))
    save('archived-boxes',dict(criteria_revision='be1da50',source_report_sha256=hashlib.sha256(path.read_bytes()).hexdigest(),
        all_source_archive_digests_verified=True,profiles=profiles,actual_GPU_fragment_correspondence_verified=False,
        authored_geometry_diagnostic_only=True,operational_bounds_available=False,
        live_exploration_attempts=0,new_render_calls=0,physical_trials=0,
        finished_utc=datetime.datetime.now(datetime.timezone.utc).isoformat(),elapsed_wall_s=time.perf_counter()-started))


def test_ideal_subcomponent_cannot_authorize_metric_consumer_or_promote_record():
    result=ideal_box_transform_budget(**arguments())
    assert result.conditional_ideal_box_discrepancy_upper_m==0
    with pytest.raises(ValueError):replace(result,point_measurement_bound_m=0.)
    with pytest.raises(ValueError):replace(result,metric_status='certified_upper_bound')
    snapshot=result.snapshot()
    assert snapshot['translation_bound_m'] is snapshot['attitude_bound_rad'] is snapshot['point_measurement_bound_m'] is None
    assert not snapshot['diagnostics']['reference_geometry_verified']
    from src.exploration.pose_uncertainty import PoseMapUncertainty
    assert PoseMapUncertainty().check(snapshot,now=0.,max_age=.010,pose=np.eye(4),points=np.empty((0,3)),
        camera_offset=.4,budget=.05,body_xy=np.zeros(2))=='pose_uncertainty_unavailable'
