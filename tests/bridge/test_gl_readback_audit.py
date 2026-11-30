"""D14-18 metadata, sampling ambiguity and isolated GPU falsification tests."""
from dataclasses import replace
from fractions import Fraction
import ctypes
import hashlib
import importlib.metadata
import json
import os
from pathlib import Path
from types import SimpleNamespace

import mujoco
import numpy as np
import pytest

from src.bridge.gl_readback_audit import GLReadbackAudit, _bindings, _query_current_context, inspect_classic_gl
from src.bridge.sensor_types import CameraIntrinsics
from src.slam.pixel_sampling_evidence import hidden_center_strip_witness, pixel_footprint_budget


SAMPLES = ((3/8, 1/8), (7/8, 3/8), (1/8, 5/8), (5/8, 7/8))
CONTEXT = SimpleNamespace(currentBuffer=1, offFBO=11, offDepthStencil=21,
    offFBO_r=12, offDepthStencil_r=22, offSamples=4, readDepthMap=1)


class FakeGL:
    def __init__(self, fault=None, samples=4):
        self.constants = {}
        self.read, self.draw, self.renderbuffer = 91, 92, 93
        self.fault, self.samples = fault, samples
        self.GL_CONTEXT_COMPATIBILITY_PROFILE_BIT = 2
    def __getattr__(self, name):
        if name.startswith('GL_'):
            return self.constants.setdefault(name, len(self.constants) + 100)
        raise AttributeError(name)
    def glGetIntegerv(self, name, out):
        values = {self.GL_READ_FRAMEBUFFER_BINDING: self.read, self.GL_DRAW_FRAMEBUFFER_BINDING: self.draw,
            self.GL_RENDERBUFFER_BINDING: self.renderbuffer, self.GL_CONTEXT_PROFILE_MASK: 2,
            self.GL_SUBPIXEL_BITS: 8, self.GL_CLIP_DEPTH_MODE: 1,
            self.GL_SAMPLES: self.samples if self.draw == 11 else 0}
        out[:] = values[name]
    def glGetString(self, name):
        if self.fault == 'string':
            return None
        if name == self.GL_EXTENSIONS:
            return b'GL_ARB_clip_control GL_ARB_depth_buffer_float'
        return b'diagnostic-fake'
    def glGetDoublev(self, name):
        return [0., float('nan')] if self.fault == 'depth-range' else [0., 1.]
    def glIsEnabled(self, name):
        return False
    def glGetFloatv(self, name, out):
        out[:] = np.eye(4, dtype=np.float32).ravel()
        if self.fault == 'matrix':
            out[0] = np.nan
    def glBindFramebuffer(self, target, value):
        if target == self.GL_READ_FRAMEBUFFER:
            self.read = value
        else:
            self.draw = value
    def glBindRenderbuffer(self, target, value):
        self.renderbuffer = value
    def glCheckFramebufferStatus(self, target):
        return 0 if self.fault == 'incomplete' else self.GL_FRAMEBUFFER_COMPLETE
    def glGetFramebufferAttachmentParameteriv(self, target, attachment, parameter):
        if parameter == self.GL_FRAMEBUFFER_ATTACHMENT_OBJECT_TYPE:
            return self.GL_RENDERBUFFER
        return 0 if self.fault == 'attachment' else 21 if self.draw == 11 else 22
    def glGetRenderbufferParameteriv(self, target, parameter):
        values = {self.GL_RENDERBUFFER_INTERNAL_FORMAT: self.GL_DEPTH32F_STENCIL8,
            self.GL_RENDERBUFFER_DEPTH_SIZE: 32, self.GL_RENDERBUFFER_STENCIL_SIZE: 8,
            self.GL_RENDERBUFFER_WIDTH: 320, self.GL_RENDERBUFFER_HEIGHT: 240,
            self.GL_RENDERBUFFER_SAMPLES: self.samples if self.renderbuffer == 21 else 0}
        if self.fault == 'storage' and parameter == self.GL_RENDERBUFFER_INTERNAL_FORMAT:
            return 0
        return values[parameter]
    def glGetMultisamplefv(self, name, index):
        if self.fault == 'sample':
            return [float('nan'), 2.]
        return SAMPLES[index]


def test_inspection_reads_actual_buffer_objects_and_restores_distinct_bindings():
    gl = FakeGL()
    before = _bindings(gl)
    result = _query_current_context(gl, CONTEXT)
    assert result['source']['internal_format_name'] == 'GL_DEPTH32F_STENCIL8'
    assert result['source']['samples'] == 4 and result['resolve']['samples'] == 0
    assert result['source']['queried_sample_positions'] == [list(p) for p in SAMPLES]
    assert _bindings(gl) == before


@pytest.mark.parametrize('fault', ['string', 'matrix', 'incomplete', 'attachment', 'sample', 'depth-range', 'storage'])
def test_query_failures_restore_read_draw_and_renderbuffer_bindings(fault):
    gl = FakeGL(fault)
    before = _bindings(gl)
    with pytest.raises(ValueError):
        _query_current_context(gl, CONTEXT)
    assert _bindings(gl) == before


def test_no_msaa_is_observed_without_inventing_a_global_sample_pattern():
    gl = FakeGL(samples=0)
    context = SimpleNamespace(**{**vars(CONTEXT), 'offSamples': 0})
    result = _query_current_context(gl, context)
    assert result['resolve'] is None and result['source']['queried_sample_positions'] == []


def test_missing_renderer_is_unavailable_and_observed_facts_cannot_grant_bounds():
    result = inspect_classic_gl(SimpleNamespace())
    assert result.status == 'unavailable' and result.total_raw_error_upper is None
    with pytest.raises(ValueError):
        replace(result, total_raw_error_upper=0.)
    snapshot = GLReadbackAudit('observed', 'test-only', {'depth_bits': 32}, True).snapshot()
    assert snapshot['metric_status'] == 'unavailable' and snapshot['total_raw_error_upper'] is None
    assert not snapshot['queried_sample_positions_global_guarantee']
    json.dumps(snapshot, allow_nan=False)
    from src.exploration.pose_uncertainty import PoseMapUncertainty
    assert PoseMapUncertainty().check(snapshot, now=0., max_age=.010, pose=np.eye(4), points=np.empty((0,3)),
        camera_offset=.4, budget=.05, body_xy=np.zeros(2)) == 'pose_uncertainty_unavailable'


def test_exact_fixed_sample_witness_distinguishes_center_from_observed_support():
    result = hidden_center_strip_witness(SAMPLES)
    assert result['all_sample_depths_identical']
    assert result['world_a_sample_depths_m'] == result['world_b_sample_depths_m'] == [4.] * 4
    assert result['center_depths_m'] == [4., 2.]
    assert Fraction(result['center_separation_m']) > 2 * Fraction(1, 1000)
    assert result['refutes_uniform_center_first_surface_1mm_from_these_samples']
    control = hidden_center_strip_witness((*SAMPLES, (.5, .5)))
    assert not control['all_sample_depths_identical']
    assert not control['refutes_uniform_center_first_surface_1mm_from_these_samples']


def test_ideal_footprint_radius_is_verified_by_independent_exact_squares():
    k = CameraIntrinsics.from_fov(320, 240)
    full = pixel_footprint_budget(k.fx, k.fy)
    pattern = pixel_footprint_budget(k.fx, k.fy, sample_positions=SAMPLES)
    f = Fraction(k.fx)
    assert Fraction(full['ray_radius_upper']) ** 2 >= Fraction(1, 2) / (f*f)
    assert Fraction(pattern['ray_radius_upper']) ** 2 >= Fraction(10, 64) / (f*f)
    assert pattern['ray_radius_upper'] < full['ray_radius_upper']
    assert not full['satisfies_0p0002_ray_screen'] and not pattern['satisfies_0p0002_ray_screen']
    assert full['point_measurement_bound_m'] is None
    for record in (full,pattern):
        for depth,allowance in record['conditional_ideal_displacement_allowance_m'].items():
            assert Fraction(allowance) >= Fraction(record['ray_radius_upper'])*Fraction(depth)


@pytest.mark.parametrize('samples', [[], [(True, .5)], [(float('nan'), .5)], [(2., .5)], [(0., 0., 0.)]])
def test_malformed_or_unbounded_sample_support_is_rejected(samples):
    with pytest.raises((ValueError, TypeError)):
        hidden_center_strip_witness(samples)
    with pytest.raises((ValueError, TypeError)):
        pixel_footprint_budget(100., 100., sample_positions=samples)


def test_real_profile_audit_neutrality_and_frozen_subpixel_probe(monkeypatch):
    import glfw
    from OpenGL import GL
    from src.exploration.evaluation.scenarios import load_scenario
    from src.exploration.evaluation.episode import _benchmark_model
    from src.bridge import gl_readback_audit as audit_module
    from src.slam.simulator_sensor_bounds import classic_depth_coefficients

    path = os.environ.get('ARGUS_GL_SOURCE_ARTIFACTS')
    folder = None if path is None else Path(path)
    if folder:
        folder.mkdir(parents=True, exist_ok=False)
    report = dict(kind='D14-18_active_GL_and_visibility', criteria_revision='3ae164a',
        artifact_complete=False, live_exploration_attempts=0, physical_trials=0,
        operational_bounds_available=False, profiles=[], probe=None, geometry_pair=None,
        exact_witness=hidden_center_strip_witness(SAMPLES))
    k = CameraIntrinsics.from_fov(320, 240)
    report['reference_pinhole'] = vars(k)
    report['versions'] = {name: importlib.metadata.version(name) for name in ('mujoco','numpy','glfw','PyOpenGL')}
    report['full_pixel_ideal_footprint'] = pixel_footprint_budget(k.fx, k.fy)
    report['frozen_pattern_ideal_footprint'] = pixel_footprint_budget(k.fx, k.fy, sample_positions=SAMPLES)
    def save():
        if folder:
            (folder/'gl-source-report.json').write_text(json.dumps(report, indent=2, allow_nan=False), encoding='utf-8')
    save()
    scene = load_scenario('connected_rooms')
    spawn = scene.sample(101)
    model = _benchmark_model(scene, {p.robot_id: (p.x, p.y, p.z) for p in spawn.spawn_poses})

    def observe(label, model):
        data = mujoco.MjData(model)
        mujoco.mj_forward(model, data)
        with mujoco.Renderer(model, width=320, height=240) as renderer:
            renderer.update_scene(data, camera=0)
            renderer.render()
            rgb_mode = inspect_classic_gl(renderer)
            renderer.enable_depth_rendering()
            before_depth = renderer.render().copy()
            bindings_before = _bindings(GL)
            audit = inspect_classic_gl(renderer)
            bindings_after = _bindings(GL)
            after_depth = renderer.render().copy()
            profile = dict(label=label, audit=audit.snapshot(), bindings_before=bindings_before,
                rgb_mode_audit=rgb_mode.snapshot(),
                bindings_after=bindings_after, exact_depth_parity=bool(np.array_equal(before_depth, after_depth)),
                requested_msaa=int(model.vis.quality.offsamples), extent=float(model.stat.extent),
                model_near=float(model.vis.map.znear*model.stat.extent), model_far=float(model.vis.map.zfar*model.stat.extent),
                simulation_time=float(data.time))
            _,_,host_c,host_d = classic_depth_coefficients(profile['model_near'],profile['model_far'])
            profile['host_conversion_coefficients'] = dict(c=host_c,d=host_d)
            if audit.status == 'observed':
                matrix = audit.facts['post_render_projection_raw_column_major']
                profile['post_render_queried_projection_coefficients'] = dict(c=matrix[10],d=matrix[14],
                    scope='observed_post_render_matrix_not_a_total_error_bound')
            if label.startswith('geometry-'):
                identity = model.geom('edge').id
                visual = next(g for g in renderer.scene.geoms[:renderer.scene.ngeom] if g.objid==identity and g.objtype==mujoco.mjtObj.mjOBJ_GEOM)
                profile['authored_double_box'] = dict(position=model.geom_pos[identity].tolist(), halfsize=model.geom_size[identity].tolist())
                profile['draw_float32_box'] = dict(position=visual.pos.tolist(), halfsize=visual.size.tolist(), matrix=visual.mat.tolist())
            report['profiles'].append(profile)
            if folder:
                np.savez_compressed(folder/(label+'.npz'), before=before_depth, after=after_depth)
            save()
            assert audit.status == 'observed', audit.reason
            assert audit.context_restored and bindings_before == bindings_after and profile['exact_depth_parity']
            assert audit.total_raw_error_upper is None
            # Verify restoration even when a different renderer owns the prior context.
            with mujoco.Renderer(model, width=32, height=24) as other:
                previous = ctypes.cast(glfw.get_current_context(), ctypes.c_void_p).value
                cross = inspect_classic_gl(renderer)
                assert cross.status == 'observed' and cross.context_restored
                assert ctypes.cast(glfw.get_current_context(), ctypes.c_void_p).value == previous
                profile['foreign_previous_context_restored'] = True
                if label == 'actual-connected-101':
                    def fail(*args):
                        raise RuntimeError('injected query failure')
                    with monkeypatch.context() as scoped:
                        scoped.setattr(audit_module,'_query_current_context',fail)
                        failed = inspect_classic_gl(renderer)
                    assert failed.status == 'unavailable' and failed.context_restored
                    assert ctypes.cast(glfw.get_current_context(),ctypes.c_void_p).value == previous
                    profile['failed_query_foreign_context_restored'] = True
            if audit.facts['source']['queried_sample_positions']:
                profile['queried_pattern_ideal_footprint'] = pixel_footprint_budget(k.fx, k.fy,
                    sample_positions=audit.facts['source']['queried_sample_positions'])
                profile['queried_pattern_witness'] = hidden_center_strip_witness(audit.facts['source']['queried_sample_positions'])
                profile['four_sample_witness_applies_to_observed_depth_rasterization'] = audit.facts['multisample_rasterization_enabled']
            save()
            return before_depth

    observe('actual-connected-101', model)
    # Frozen probe geometry; no tuning against the hardware's sample pattern.
    halfwidth = (2./k.fx)/32.
    x = 2.*(160-k.cx)/k.fx
    y = -2.*(120-k.cy)/k.fy
    base = '''<mujoco><statistic extent="8"/><visual><map znear=".001" zfar="10"/>
      <quality offsamples="4"/></visual><worldbody><camera name="camera" fovy="70"/>
      <geom type="plane" pos="0 0 -4" size="10 10 .1"/>{strip}</worldbody></mujoco>'''
    strip = f'<geom type="box" pos="{x} {y} -2.001" size="{halfwidth} .05 .001"/>'
    def model_from_probe_xml(label,text):
        if folder:
            (folder/(label+'.xml')).write_text(text,encoding='utf-8')
        return mujoco.MjModel.from_xml_string(text)
    background = observe('background', model_from_probe_xml('background',base.format(strip='')))
    foreground = observe('center-strip', model_from_probe_xml('center-strip',base.format(strip=strip)))
    z_bg, z_strip = float(background[120,160]), float(foreground[120,160])
    report['probe'] = dict(pixel=[160,120], strip_halfwidth_px=1/32, world_strip_halfwidth_m=halfwidth,
        authored_center_depths_m=[4.,2.], observed_center_depths_m=[z_bg,z_strip],
        center_errors_m=[abs(z_bg-4.),abs(z_strip-2.)],
        one_mm_screen_passes=[abs(z_bg-4.)<=.001,abs(z_strip-2.)<=.001],
        both_observed_pixel_depths_identical=z_bg==z_strip,
        complete_depth_images_identical=bool(np.array_equal(background,foreground)),
        interpretation='empirical_fixed_probe_not_a_uniform_sensor_or_GPU_bound')
    # Source-specific pair frozen after the first probe, before these outcomes.
    # Exact compiled-double reference is the nominal binary64 pinhole definition.
    z_center, z_half = Fraction(float(-2.001)), Fraction(float(.001))
    front = -(z_center+z_half)
    qx = (Fraction(160)-Fraction(k.cx))/Fraction(k.fx)
    qy = -(Fraction(120)-Fraction(k.cy))/Fraction(k.fy)
    center = float(qx*front-Fraction(1,2))
    pair_depths, references = [], []
    for label, sign in (('geometry-minus',-1),('geometry-plus',1)):
        pos = center+sign*2.**-35
        edge = f'<geom name="edge" type="box" pos="{pos} {y} -2.001" size=".5 .05 .001"/>'
        instance = model_from_probe_xml(label,base.format(strip=edge))
        image = observe(label,instance)
        pair_depths.append(image)
        idx=instance.geom('edge').id
        bx,by,bz=map(Fraction,map(float,instance.geom_pos[idx]))
        hx,hy,hz=map(Fraction,map(float,instance.geom_size[idx]))
        hit_front = bx-hx <= qx*front <= bx+hx and by-hy <= qy*front <= by+hy
        # qx>0; a ray beyond the right edge at the front moves farther away
        # through the box's z slab. Thus this miss cannot hit a side later.
        assert hit_front or qx*front > bx+hx
        references.append(float(front) if hit_front else 4.)
    minus,plus=report['profiles'][-2:]
    z_pair=[float(a[120,160]) for a in pair_depths]
    report['geometry_pair']=dict(pixel=[160,120], epsilon_m=2.**-35,
        exact_reference_pinhole='nominal_binary64_K_as_exact_rational',reference_center_depths_m=references,
        exact_reference_front_depth_fraction=[str(front.numerator),str(front.denominator)],
        observed_center_depths_m=z_pair,center_errors_m=[abs(a-b) for a,b in zip(z_pair,references)],
        draw_float32_geometry_identical=minus['draw_float32_box']==plus['draw_float32_box'],
        depth_images_identical=bool(np.array_equal(*pair_depths)),
        one_mm_screen_passes=[abs(a-b)<=.001 for a,b in zip(z_pair,references)],
        input_configurations_identical=False,
        scope='authored_double_center_first_surface_vs_float32_draw_geometry_not_all_estimators')
    if folder:
        report['artifact_sha256']={p.name:hashlib.sha256(p.read_bytes()).hexdigest() for p in sorted(folder.iterdir()) if p.suffix in ('.npz','.xml')}
    report['artifact_complete'] = True
    save()
    assert len(report['profiles']) == 5
    assert all(p['audit']['metric_status']=='unavailable' for p in report['profiles'])
    assert np.isfinite([z_bg,z_strip]).all()
    assert references == [4.,float(front)]
    assert report['geometry_pair']['draw_float32_geometry_identical']
    assert report['geometry_pair']['depth_images_identical']
