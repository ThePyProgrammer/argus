"""D14-12 optional strict-kernel equivalence and conditional proof tests."""
from fractions import Fraction
from dataclasses import replace
import itertools
import json
import os
import platform
from pathlib import Path
import time

import numpy as np
import pytest

pytest.importorskip('numba', reason='Install the optional proof extra for native-kernel tests')

from src.slam import _compiled_interval_kernels as k
from src.slam.compiled_radial import solve_compiled_radial_pose
from src.slam.enclosure_intervals import Interval
from src.slam.interval_tape import coefficient_tape
from src.slam.pose_contraction import polynomial_observations
from src.slam.pose_contraction import outward_sum
from src.slam.radial_pose_refinement import FixedRadialWeights, solve_refined_radial_pose
from tests.slam.test_radial_pose import model_for
from tests.slam.test_pose_enclosure import witness_in_outer
from tests.slam.test_pose_enclosure import around, domains, nominal_intrinsics, rational_project
from tests.slam.test_landmark_reference import survey
from src.slam.pose_enclosure import CHARTS, AssociationHypothesis, PoseDomain, PoseEnclosureProblem
from src.slam.radial_pose import RadialPoseProblem


pytestmark = pytest.mark.timeout(300)
ROOT = Path('outputs/exploration-planning/independent-evidence-14')


def test_adjacent_float_bits_match_numpy_on_extremes_and_random_patterns():
    rng = np.random.default_rng(42)
    patterns = rng.integers(0, np.iinfo(np.uint64).max, size=1024, dtype=np.uint64).view(np.float64)
    values = [0., -0., np.nextafter(0., 1.), -np.nextafter(0., 1.), np.finfo(float).tiny,
              -np.finfo(float).tiny, np.finfo(float).max, -np.finfo(float).max, np.inf, -np.inf,
              *patterns[np.isfinite(patterns)]]
    with np.errstate(over='ignore', under='ignore'):
        for value in values:
            assert np.float64(k.down(value)).view(np.uint64) == np.nextafter(value, -np.inf).view(np.uint64)
            assert np.float64(k.up(value)).view(np.uint64) == np.nextafter(value, np.inf).view(np.uint64)


@pytest.mark.parametrize('a,b', [((-3., 2.), (-.7, 4.)), ((.1, .3), (.2, .4)),
    ((-4., -2.), (-3., -1.)), ((1e-300, 2e-300), (.25, .75)), ((1e100, 2e100), (-1e-100, 1e-100))])
def test_compiled_elementary_operations_enclose_exact_fraction_extremes(a, b):
    for result, op in ((k.add(*a, *b), lambda x,y:x+y), (k.sub(*a, *b), lambda x,y:x-y),
                       (k.mul(*a, *b), lambda x,y:x*y)):
        for x,y in itertools.product(a,b):
            target=op(Fraction(x),Fraction(y))
            assert Fraction(result[0]) <= target <= Fraction(result[1])
    if not b[0] <= 0 <= b[1]:
        result=k.divide(*a,*b)
        for x,y in itertools.product(a,b):
            assert Fraction(result[0]) <= Fraction(x)/Fraction(y) <= Fraction(result[1])
    with pytest.raises(ValueError):
        k.mul(np.finfo(float).max,np.finfo(float).max,2.,2.)


def test_guarded_dot_encloses_reference_exact_arithmetic_and_overflow_refusal():
    rng=np.random.default_rng(42)
    for count in (1,3,16,32,37):
        for scale in (1.,1e-150,1e150):
            c=rng.normal(size=(6,count))/scale
            lo=rng.normal(size=(count,7))*scale
            hi=lo+abs(rng.normal(size=(count,7)))*scale
            low,high=k.combine(c,lo,hi)
            expected=outward_sum(Interval.point(c)[:,:,None]*Interval(lo,hi)[None],axis=1)
            assert (low<=expected.lo).all()
            assert (high>=expected.hi).all()
            for row in range(len(c)):
                for column in range(lo.shape[1]):
                    exact_low=sum(Fraction(float(c[row,i]))*Fraction(float(lo[i,column] if c[row,i]>=0 else hi[i,column])) for i in range(count))
                    exact_high=sum(Fraction(float(c[row,i]))*Fraction(float(hi[i,column] if c[row,i]>=0 else lo[i,column])) for i in range(count))
                    assert Fraction(float(low[row,column]))<=exact_low<=exact_high<=Fraction(float(high[row,column]))
    eta=np.nextafter(0.,1.)
    lo,hi=k.combine(np.array([[.5,-.5]]),np.array([[eta],[eta]]),np.array([[eta],[eta]]))
    assert float(lo[0,0])<=0<=float(hi[0,0])
    lo,hi=k.combine(np.full((1,37),.5),np.full((37,1),eta),np.full((37,1),eta))
    exact=37*Fraction(float(eta))/2
    assert Fraction(float(lo[0,0]))<=exact<=Fraction(float(hi[0,0]))
    assert k.arithmetic_ready(1.,2.**-53,eta)
    for c,lo,hi in ((np.array([[1.,1.]]),np.array([[np.finfo(float).max],[np.finfo(float).max]]),np.array([[np.finfo(float).max],[np.finfo(float).max]])),
                    (np.array([[np.finfo(float).max,-np.finfo(float).max]]),np.array([[2.],[2.]]),np.array([[2.],[2.]])),
                    (np.array([[np.nan]]),np.array([[0.]]),np.array([[1.]])),
                    (np.array([[1.]]),np.array([[2.]]),np.array([[1.]]))):
        with pytest.raises(ValueError):
            k.combine(c,lo,hi)


def test_shared_coefficient_tape_and_native_jacobian_match_reference():
    from src.slam.pose_polynomial import centered_projection_polynomial
    from src.slam.pose_enclosure import PoseDomain
    from src.slam.radial_pose import scaled_camera
    model=model_for();problem=model.centered_problem;h=problem.hypotheses[0]
    center=np.array([.0003,-.0002,.0001,.00003,-.00002,.00001])
    for chart in ('identity','half_turn_x','half_turn_y','half_turn_z'):
        tape=coefficient_tape(chart)
        cl,ch,_,_=k.coefficients(tape,h.points.lo,h.points.hi,problem.intrinsics.lo,problem.intrinsics.hi,model.centers.lo,center)
        keys,reference=centered_projection_polynomial(problem,h,center,chart)
        assert np.array_equal(np.asarray(keys),tape[6])
        assert np.allclose(cl,reference.lo,rtol=0,atol=1e-12)
        assert np.allclose(ch,reference.hi,rtol=0,atol=1e-12)
        root=PoseDomain(Interval(center-np.array([.001]*3+[.0001]*3),center+np.array([.001]*3+[.0001]*3)),chart)
        fl,fh,jl,jh,zl,zh=k.observations(root.parameters.lo,root.parameters.hi,h.points.lo,h.points.hi,
            problem.intrinsics.lo,problem.intrinsics.hi,model.centers.lo,np.array(CHARTS[chart]))
        values,jac=polynomial_observations(problem,h,root);depth=scaled_camera(h,root)[:,2]
        for actual,expected in ((fl,values.lo),(fh,values.hi),(jl,jac.lo),(jh,jac.hi),(zl,depth.lo),(zh,depth.hi)):
            assert np.allclose(actual,expected,rtol=0,atol=1e-10),np.max(np.abs(actual-expected))


@pytest.fixture(scope='module')
def compiled_cases():
    # Generate synthetic weights in a clean checkout; no ignored local artifact
    # is required to run this test. Preparation is outside measured proof calls.
    from scripts.prepare_radial_weights import prepare_radial_weights
    path=os.environ.get('ARGUS_COMPILED_PROOF_ARTIFACTS')
    folder=Path(path) if path else None
    if folder:
        folder.mkdir(parents=True,exist_ok=False)
    weights,preparation=prepare_radial_weights(model_for())
    model=model_for()
    started=time.perf_counter()
    first=solve_compiled_radial_pose(model,weights)
    first_time=time.perf_counter()-started
    report=dict(kind='D14-12_optional_compiled_proof',criteria_revision='d05a96e',artifact_complete=False,
                physical_trials=0,new_renders=0,operational_bounds=None,preparation=preparation,
                first_complete_call_wall_s=first_time,first_complete_result=first.snapshot(),cases={},
                first_call_cache_scope='Some scalar/coefficient/Jacobian signatures may already be cached by unit checks',
                runtime=dict(python=platform.python_version(),platform=platform.platform(),numpy=np.__version__,
                    numba=__import__('numba').__version__,llvmlite=__import__('llvmlite').__version__,
                    OMP_NUM_THREADS=os.environ.get('OMP_NUM_THREADS'),OPENBLAS_NUM_THREADS=os.environ.get('OPENBLAS_NUM_THREADS'),
                    MKL_NUM_THREADS=os.environ.get('MKL_NUM_THREADS'),fastmath=False,parallel_reductions=False))
    if folder:
        (folder/'compiled-report.json').write_text(json.dumps(report,indent=2,allow_nan=False),encoding='utf-8')
    results={}
    scoring=[
        ('origin',(0.,0.,0.),(0.,0.,0.)),
        ('a',(.0003,-.0002,.0001),(.00003,-.00002,.00001)),
        ('b',(-.0004,.00015,-.0001),(-.00004,.000025,-.000015)),
        ('c',(.0007,.00025,-.0003),(.00006,-.000035,.000025)),
        ('d',(-.0006,-.00035,.0002),(-.00005,.00004,-.00003)),
        ('e',(.0002,.0006,-.00025),(-.000025,.000055,.00004)),
        ('f',(-.0008,.0001,.00035),(.000045,-.00005,-.00002)),
        ('g',(.00045,-.00055,-.00015),(.000035,.00002,-.000055)),
        ('h',(-.00025,.00045,.0005),(-.00006,-.00003,.000035)),
        ('new-i',(.00055,.00035,-.00045),(-.00004,.000015,.00006)),
        ('new-j',(-.0007,-.0002,.00015),(.000055,.000035,-.000045))]
    for name,t,g in scoring:
        model=model_for(t,g)
        reference=solve_refined_radial_pose(model,weights,polynomial=True)
        native=solve_compiled_radial_pose(model,weights)
        results[name]=(model,reference,native)
        rt,nt=[],[]
        timed_reference,timed_native=[],[]
        for _ in range(5):
            started=time.perf_counter();call=solve_refined_radial_pose(model,weights,polynomial=True);rt.append(time.perf_counter()-started)
            timed_reference.append(call)
        for _ in range(10):
            started=time.perf_counter();call=solve_compiled_radial_pose(model,weights);nt.append(time.perf_counter()-started)
            timed_native.append(call)
        # Check after the measured interval, so failures cannot look like fast
        # successful proofs and assertion work does not contaminate runtimes.
        for calls,expected in ((timed_reference,reference),(timed_native,native)):
            for call in calls:
                assert call.enclosure.enclosure_status==expected.enclosure.enclosure_status
                for field in ('conditional_translation_radius_m','conditional_attitude_radius_rad','parameter_hull_lower','parameter_hull_upper'):
                    assert getattr(call.enclosure,field)==getattr(expected.enclosure,field)
        record=dict(reference=reference.snapshot(),compiled=native.snapshot(),reference_timings_s=rt,compiled_timings_s=nt,
                    compiled_over_10ms=sum(t>.01 for t in nt),scoring_translation=t,scoring_gibbs=g,
                    all_timed_results_verified=True,
                    compiled_statuses=[r.enclosure.enclosure_status for r in timed_native],
                    reference_statuses=[r.enclosure.enclosure_status for r in timed_reference],
                    scoring_witness_enclosed=witness_in_outer(native.enclosure,t,g),
                    inputs=dict(centers=model.centers.lo.tolist(),radius_px=model.radius_px,
                                intrinsic_lower=model.coordinate_problem.intrinsics.lo.tolist(),intrinsic_upper=model.coordinate_problem.intrinsics.hi.tolist()))
        report['cases'][name]=record
        if folder:
            (folder/'compiled-report.json').write_text(json.dumps(report,indent=2,allow_nan=False),encoding='utf-8')
        print(name,native.enclosure.enclosure_status,native.enclosure.conditional_translation_radius_m,
              native.enclosure.conditional_attitude_radius_rad,'median_ms',1000*float(np.median(nt)),flush=True)
    report['artifact_complete']=True
    if folder:
        (folder/'compiled-report.json').write_text(json.dumps(report,indent=2,allow_nan=False),encoding='utf-8')
    return weights,results,report


def test_paired_frozen_cases_keep_accuracy_enclosures_and_all_operational_refusals(compiled_cases):
    _,results,report=compiled_cases
    for name,(_,reference,native) in results.items():
        assert report['cases'][name]['scoring_witness_enclosed'],native.snapshot()
        assert native.enclosure.enclosure_status=='bounded',native.snapshot()
        assert native.enclosure.conditional_translation_radius_m<=.002 and native.enclosure.conditional_attitude_radius_rad<=.0005
        assert native.processed_roots==native.input_roots and native.excluded_roots==reference.excluded_roots
        for field in ('conditional_translation_radius_m','conditional_attitude_radius_rad','parameter_hull_lower','parameter_hull_upper'):
            assert np.allclose(getattr(native.enclosure,field),getattr(reference.enclosure,field),rtol=0,atol=1e-9),(field,native.snapshot(),reference.snapshot())
        assert native.enclosure.metric_status=='unavailable' and native.enclosure.translation_bound_m is None


def test_compiled_ambiguity_numeric_failures_and_successful_consumer_refusal(compiled_cases):
    from src.exploration.pose_uncertainty import PoseMapUncertainty
    weights=compiled_cases[0];model=model_for();base=model.coordinate_problem
    other=AssociationHypothesis('other-room',base.hypotheses[0].points+[6.,0.,0.],domains(offset=6.))
    rooms=solve_compiled_radial_pose(replace(model,coordinate_problem=replace(base,hypotheses=(*base.hypotheses,other))),weights)
    assert rooms.enclosure.enclosure_status=='too_wide'
    assert witness_in_outer(rooms.enclosure,(0.,0.,0.),(0.,0.,0.))
    assert witness_in_outer(rooms.enclosure,(6.,0.,0.),(0.,0.,0.),hypothesis='other-room')
    broad=solve_compiled_radial_pose(replace(model,coordinate_problem=replace(base,hypotheses=(replace(base.hypotheses[0],domains=domains(all_rotations=True)),))),weights)
    assert broad.enclosure.enclosure_status=='too_wide'
    assert witness_in_outer(broad.enclosure,(0.,0.,0.),(0.,0.,0.))
    huge=replace(base.hypotheses[0],domains=(PoseDomain(Interval.point([0.,0.,0.,1e308,1e308,1e308])),))
    failed=solve_compiled_radial_pose(replace(model,coordinate_problem=replace(base,hypotheses=(huge,))),weights)
    assert failed.enclosure.enclosure_status=='numerical_failure' and failed.enclosure.conditional_translation_radius_m is None
    gate=PoseMapUncertainty();snapshot=compiled_cases[1]['origin'][2].snapshot()
    assert gate.check(snapshot,now=0.,max_age=.15,pose=np.eye(4),points=np.zeros((1,3)),camera_offset=.4,budget=.05,body_xy=np.zeros(2))=='pose_uncertainty_unavailable'


def test_compiled_retains_64_feasible_poses_with_common_calibration_and_pixel_errors(compiled_cases):
    from scipy.spatial.transform import Rotation
    weights=compiled_cases[0];rng=np.random.default_rng(42)
    points=np.concatenate(list(survey().values()));intrinsics=nominal_intrinsics()
    for index in range(64):
        chart=tuple(CHARTS)[index%4]
        nominal=points*CHARTS[chart]
        actual=nominal+rng.uniform(-.8e-6,.8e-6,3)
        actual_k=intrinsics+rng.uniform(-.8e-4,.8e-4,4)
        t,g=rng.uniform(-.005,.005,3),rng.uniform(-.001,.001,3)
        exact=rational_project(actual,t,g,actual_k,chart)
        centers=np.array([[float(v) for v in row] for row in exact])
        noise=rng.normal(size=(16,2));noise*=rng.uniform(0.,.08,(16,1))/np.linalg.norm(noise,axis=1)[:,None]
        centers+=noise
        h=AssociationHypothesis('perturbed',around(nominal,1e-6),(next(d for d in domains() if d.chart==chart),))
        base=PoseEnclosureProblem(around(centers,.1),around(intrinsics,.0001),(h,),'synthetic')
        result=solve_compiled_radial_pose(RadialPoseProblem(base,Interval.point(centers),.1),weights)
        assert result.enclosure.search_complete,result.snapshot()
        assert witness_in_outer(result.enclosure,t,g,hypothesis='perturbed',chart=chart)
        center=np.array(result.enclosure.conditional_center_parameters)
        assert np.linalg.norm(t-center[:3])<=result.enclosure.conditional_translation_radius_m+1e-13
        angle=(Rotation.from_quat([*center[3:],1.]).inv()*Rotation.from_quat([*g,1.])).magnitude()
        assert angle<=result.enclosure.conditional_attitude_radius_rad+1e-13
        assert result.enclosure.metric_status=='unavailable'


def test_compiled_weak_contact_zero_radius_and_impossible_inputs(compiled_cases):
    from tests.slam.test_radial_pose import fixed_point_model
    weights=compiled_cases[0]
    for model in (fixed_point_model([.1,0.,-1.]),fixed_point_model([0.,0.,-1.],radius=0.)):
        result=solve_compiled_radial_pose(model,weights)
        assert witness_in_outer(result.enclosure,(0.,0.,0.),(0.,0.,0.),hypothesis='fixed')
    diagonal=solve_compiled_radial_pose(fixed_point_model([.09,.09,-1.]),weights)
    assert diagonal.enclosure.enclosure_status=='inconsistent'
    model=model_for();base=model.coordinate_problem;intrinsics=nominal_intrinsics()
    root=PoseDomain(Interval([0.,0.,-.01,0.,0.,-.0025],[0.,0.,.01,0.,0.,.0025]))
    h=AssociationHypothesis('weak',Interval.point([[0.,0.,-2.]]*4),(root,))
    centers=Interval.point([[intrinsics[2],intrinsics[3]]]*4)
    weak=RadialPoseProblem(PoseEnclosureProblem(centers+Interval(-.1,.1),around(intrinsics,.0001),(h,),'synthetic'),centers,.1)
    result=solve_compiled_radial_pose(weak,weights)
    assert result.enclosure.enclosure_status=='too_wide'
    for sign in (-1.,1.):
        assert witness_in_outer(result.enclosure,(0.,0.,sign*.01),(0.,0.,sign*.0025),hypothesis='weak')
    centers=Interval.point(model.centers.lo+10000.)
    impossible=RadialPoseProblem(replace(base,pixels=centers+Interval(-.1,.1)),centers,.1)
    assert solve_compiled_radial_pose(impossible,weights).enclosure.enclosure_status=='inconsistent'
    behind=replace(base.hypotheses[0],points=Interval.point([[0.,0.,2.]]*16),domains=(base.hypotheses[0].domains[0],))
    assert solve_compiled_radial_pose(replace(model,coordinate_problem=replace(base,hypotheses=(behind,))),weights).enclosure.enclosure_status=='inconsistent'


def test_missing_optional_compiler_and_changed_weights_never_create_permission(compiled_cases,monkeypatch):
    import builtins
    model=model_for();weights=compiled_cases[0]
    zero=FixedRadialWeights(Interval.point(np.zeros_like(weights.coefficients.lo)))
    assert solve_compiled_radial_pose(model,zero).enclosure.enclosure_status=='too_wide'
    with monkeypatch.context() as scope:
        scope.setattr(k,'arithmetic_ready',lambda *args:False)
        not_ready=solve_compiled_radial_pose(model,weights)
        assert not_ready.enclosure.enclosure_status=='numerical_failure'
        assert not_ready.enclosure.conditional_translation_radius_m is None
    original=builtins.__import__
    def missing(name,globals=None,locals=None,fromlist=(),level=0):
        if name=='src.slam' and '_compiled_interval_kernels' in (fromlist or ()):
            raise ImportError('optional compiler unavailable in this test')
        return original(name,globals,locals,fromlist,level)
    monkeypatch.setattr(builtins,'__import__',missing)
    result=solve_compiled_radial_pose(model,weights)
    assert result.enclosure.enclosure_status=='numerical_failure'
    assert result.enclosure.conditional_translation_radius_m is result.enclosure.translation_bound_m is None
    assert result.contracted_domains==()
