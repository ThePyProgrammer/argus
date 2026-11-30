"""Diagnostic facts from a classic GLFW renderer, never GPU accuracy evidence.

Queries preserve framebuffer/renderbuffer bindings and the previous GLFW
context. No model, simulator pose, physics step or calibration update enters.
Post-render matrices/sample queries are observed state, not error guarantees.
"""
from dataclasses import asdict, dataclass, field

import numpy as np


@dataclass(frozen=True)
class GLReadbackAudit:
    status: str
    reason: str
    facts: dict = field(default_factory=dict)
    context_restored: bool = False
    metric_status: str = 'unavailable'
    total_raw_error_upper: None = None
    point_measurement_bound_m: None = None

    def __post_init__(self):
        if (self.status not in ('observed', 'unavailable') or self.metric_status != 'unavailable'
                or self.total_raw_error_upper is not None or self.point_measurement_bound_m is not None):
            raise ValueError('GL metadata cannot certify sensor accuracy')

    def snapshot(self):
        return dict(version='classic_gl_readback_audit_v1', kind='diagnostic_gl_state', **asdict(self),
            queried_sample_positions_global_guarantee=False,
            missing_evidence=['gpu_transform_and_geometry_error', 'pixel_sample_surface_visibility',
                              'resolve_and_readback_total_error', 'camera_modelview_and_source_domain'])


def _int(gl, name):
    # Explicit scalar storage avoids wrapper size-table guesses for newer enums.
    value = np.full(1, -1, dtype=np.int32)
    gl.glGetIntegerv(name, value)
    if value[0] < 0:
        raise ValueError('Missing nonnegative scalar GL state')
    return int(value[0])


def _bindings(gl):
    return dict(read=_int(gl, gl.GL_READ_FRAMEBUFFER_BINDING),
                draw=_int(gl, gl.GL_DRAW_FRAMEBUFFER_BINDING), renderbuffer=_int(gl, gl.GL_RENDERBUFFER_BINDING))


def _query_current_context(gl, context):
    """Internal current-context query; all temporary bindings are restored."""
    before = _bindings(gl)
    try:
        if int(context.currentBuffer) != 1 or not int(context.offFBO):
            raise ValueError('Classic offscreen framebuffer required')
        facts = {}
        for name in ('VENDOR', 'RENDERER', 'VERSION', 'SHADING_LANGUAGE_VERSION', 'EXTENSIONS'):
            value = gl.glGetString(getattr(gl, 'GL_' + name))
            if not isinstance(value, bytes) or not value:
                raise ValueError('Missing GL string:' + name)
            facts[name.lower()] = value.decode('utf-8', errors='replace')
        extensions = set(facts.pop('extensions').split())
        facts['extensions'] = {name: name in extensions for name in (
            'GL_ARB_clip_control', 'GL_ARB_depth_buffer_float', 'GL_ARB_framebuffer_object',
            'GL_ARB_sample_locations', 'GL_NV_sample_locations')}
        facts['profile_mask'] = _int(gl, gl.GL_CONTEXT_PROFILE_MASK)
        if not facts['profile_mask'] & int(gl.GL_CONTEXT_COMPATIBILITY_PROFILE_BIT):
            raise ValueError('Classic compatibility GL profile required')
        facts['subpixel_bits'] = _int(gl, gl.GL_SUBPIXEL_BITS)
        facts['requested_or_context_samples'] = int(context.offSamples)
        if facts['requested_or_context_samples'] < 0:
            raise ValueError('Negative context sample count')
        facts['read_depth_map'] = int(context.readDepthMap)
        facts['multisample_rasterization_enabled'] = bool(gl.glIsEnabled(gl.GL_MULTISAMPLE))
        facts['clip_depth_mode'] = _int(gl, gl.GL_CLIP_DEPTH_MODE) if facts['extensions']['GL_ARB_clip_control'] else None
        depth_range = np.asarray(gl.glGetDoublev(gl.GL_DEPTH_RANGE), dtype=float).reshape(-1)
        if depth_range.shape != (2,) or not np.isfinite(depth_range).all() or (depth_range < 0).any() or (depth_range > 1).any():
            raise ValueError('Invalid depth range')
        facts['depth_range'] = depth_range.tolist()
        matrix = np.empty(16, dtype=np.float32)
        gl.glGetFloatv(gl.GL_PROJECTION_MATRIX, matrix)
        if not np.isfinite(matrix).all():
            raise ValueError('Nonfinite post-render projection matrix')
        facts['post_render_projection_raw_column_major'] = matrix.tolist()
        facts['projection_query_scope'] = 'post_render_state_only_not_a_gpu_error_guarantee'

        def framebuffer(name, framebuffer_id, expected_buffer):
            gl.glBindFramebuffer(gl.GL_DRAW_FRAMEBUFFER, framebuffer_id)
            complete = int(gl.glCheckFramebufferStatus(gl.GL_DRAW_FRAMEBUFFER))
            if complete != int(gl.GL_FRAMEBUFFER_COMPLETE):
                raise ValueError('Incomplete framebuffer:' + name)
            target = gl.GL_DRAW_FRAMEBUFFER
            kind = int(gl.glGetFramebufferAttachmentParameteriv(target, gl.GL_DEPTH_ATTACHMENT, gl.GL_FRAMEBUFFER_ATTACHMENT_OBJECT_TYPE))
            buffer = int(gl.glGetFramebufferAttachmentParameteriv(target, gl.GL_DEPTH_ATTACHMENT, gl.GL_FRAMEBUFFER_ATTACHMENT_OBJECT_NAME))
            if kind != int(gl.GL_RENDERBUFFER) or buffer != expected_buffer or buffer <= 0:
                raise ValueError('Unexpected depth attachment:' + name)
            gl.glBindRenderbuffer(gl.GL_RENDERBUFFER, buffer)
            result = dict(framebuffer_id=int(framebuffer_id), renderbuffer_id=buffer, complete=True)
            for label in ('INTERNAL_FORMAT', 'DEPTH_SIZE', 'STENCIL_SIZE', 'WIDTH', 'HEIGHT', 'SAMPLES'):
                result[label.lower()] = int(gl.glGetRenderbufferParameteriv(gl.GL_RENDERBUFFER, getattr(gl, 'GL_RENDERBUFFER_' + label)))
            result['internal_format_name'] = next((name for name in ('GL_DEPTH32F_STENCIL8', 'GL_DEPTH24_STENCIL8')
                if result['internal_format'] == int(getattr(gl, name))), 'unrecognized')
            if result['internal_format_name'] == 'unrecognized' or min(result['width'], result['height']) <= 0:
                raise ValueError('Unsupported depth renderbuffer storage')
            samples = _int(gl, gl.GL_SAMPLES)
            if not 0 <= samples <= 128 or samples != result['samples'] or result['depth_size'] <= 0:
                raise ValueError('Inconsistent depth/sample state:' + name)
            positions = []
            for index in range(samples):
                point = np.asarray(gl.glGetMultisamplefv(gl.GL_SAMPLE_POSITION, index), dtype=float).reshape(-1)
                if point.shape != (2,) or not np.isfinite(point).all() or (point < 0).any() or (point > 1).any():
                    raise ValueError('Invalid sample position')
                positions.append(point.tolist())
            result['queried_sample_positions'] = positions
            return result

        facts['source'] = framebuffer('source', int(context.offFBO), int(context.offDepthStencil))
        if int(context.offSamples):
            facts['resolve'] = framebuffer('resolve', int(context.offFBO_r), int(context.offDepthStencil_r))
            if facts['resolve']['samples'] != 0 or facts['source']['samples'] <= 0:
                raise ValueError('Unsupported multisample resolve topology')
        else:
            facts['resolve'] = None
        return facts
    finally:
        errors = []
        for function, args in ((gl.glBindFramebuffer, (gl.GL_READ_FRAMEBUFFER, before['read'])),
                               (gl.glBindFramebuffer, (gl.GL_DRAW_FRAMEBUFFER, before['draw'])),
                               (gl.glBindRenderbuffer, (gl.GL_RENDERBUFFER, before['renderbuffer']))):
            try:
                function(*args)
            except Exception as error:
                errors.append(error)
        if errors or _bindings(gl) != before:
            raise RuntimeError('GL binding restoration failed')


def inspect_classic_gl(renderer):
    """Query a live classic GLFW renderer, restoring the prior current context.

    Call synchronously while its owner excludes rendering/writers. This uses
    pinned renderer internals diagnostically and is not production attestation.
    Other backends, closed renderers and unsupported/malformed state fail closed.
    """
    facts, reason, restored = {}, 'unsupported_renderer_or_context', False
    try:
        import glfw
        from mujoco.glfw import GLContext
        from OpenGL import GL

        owner = getattr(renderer, '_gl_context', None)
        context = getattr(renderer, '_mjr_context', None)
        if not isinstance(owner, GLContext) or context is None or not getattr(owner, '_context', None):
            return GLReadbackAudit('unavailable', reason)
        previous = glfw.get_current_context()
        try:
            owner.make_current()
            facts = _query_current_context(GL, context)
        finally:
            glfw.make_context_current(previous)
            # ctypes pointer-wrapper equality is not handle equality.
            import ctypes
            address = lambda pointer: ctypes.cast(pointer, ctypes.c_void_p).value
            restored = address(glfw.get_current_context()) == address(previous)
        if not restored:
            raise RuntimeError('Previous GLFW context not restored')
        return GLReadbackAudit('observed', 'GL_facts_are_not_a_total_error_bound', facts, restored)
    except Exception as error:
        return GLReadbackAudit('unavailable', type(error).__name__ + ':' + str(error), facts, restored)
