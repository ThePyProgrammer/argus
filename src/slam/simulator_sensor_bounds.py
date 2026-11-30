"""Conditional subcomponent budgets for the MuJoCo 3.6 classic sensor path.

No GPU accuracy, image/geometry association, capture or operational certificate
is established. Exact rational calculations describe specified ideal mappings
and the inspected host arithmetic under explicit IEEE rounding premises.
"""
from dataclasses import asdict, dataclass, field
from fractions import Fraction
from itertools import product
import math

import numpy as np

from src.bridge.sensor_types import CameraIntrinsics


def _q(value):
    if type(value) in (int, Fraction):
        return Fraction(value)
    if isinstance(value, (float, np.floating)) and not isinstance(value, (bool, np.bool_)):
        if isinstance(value, np.floating) and value.dtype.itemsize > 8:
            raise ValueError('Wider floating endpoint unsupported')
        if math.isfinite(value):
            return Fraction(float(value))
    raise ValueError('Finite real nonboolean value required')


def _upper(value):
    result = float(value)
    if not math.isfinite(result):
        raise ValueError('Finite representable bound required')
    if Fraction(result) < value:
        result = math.nextafter(result, math.inf)
    if not math.isfinite(result) or Fraction(result) < value:
        raise ValueError('Outward conversion failed')
    return result


def _norm_upper(squared):
    # The final exact comparison, rather than an unchecked sqrt error claim,
    # establishes the returned binary64 radius. Unsupported sqrt behavior fails.
    candidate = math.sqrt(_upper(squared))
    for _ in range(4):
        if math.isfinite(candidate) and Fraction(candidate) ** 2 >= squared:
            return candidate
        candidate = math.nextafter(candidate, math.inf)
    raise ValueError('Unable to enclose exact norm')


def classic_depth_coefficients(near_m, far_m):
    """Reproduce the ordered NumPy float32 operations in Renderer.render()."""
    near, far = _q(near_m), _q(far_m)
    if not 0 < near < far:
        raise ValueError('Positive ordered clipping planes required')
    with np.errstate(over='ignore', under='ignore', invalid='ignore', divide='ignore'):
        n, f = np.float32(float(near)), np.float32(float(far))
        c = -(f + n) / (f - n)
        d = -(np.float32(2) * f * n) / (f - n)
        c = np.float32(-.5) * c - np.float32(.5)
        d = np.float32(-.5) * d
    if not (0 < n < f and np.isfinite([n, f, c, d]).all() and d > 0):
        raise ValueError('Unsupported float32 clipping/coefficient arithmetic')
    return tuple(float(v) for v in (n, f, c, d))


@dataclass(frozen=True)
class SensorSourceBudget:
    analysis_status: str
    reason: str
    conditional_depth_error_upper_m: float | None = None
    conditional_ideal_ray_discrepancy_upper: float | None = None
    diagnostics: dict = field(default_factory=dict)
    conditional_ideal_box_discrepancy_upper_m: float | None = None
    metric_status: str = 'unavailable'
    kind: str = 'conditional_simulator_sensor_subcomponents'
    translation_bound_m: None = None
    attitude_bound_rad: None = None
    point_measurement_bound_m: None = None

    def __post_init__(self):
        if (self.metric_status != 'unavailable' or self.kind != 'conditional_simulator_sensor_subcomponents'
                or self.analysis_status not in ('conditional', 'unavailable', 'invalid')
                or any(v is not None for v in (self.translation_bound_m, self.attitude_bound_rad,
                                               self.point_measurement_bound_m))):
            raise ValueError('Subcomponent analysis cannot authorize navigation')
        for value in (self.conditional_depth_error_upper_m, self.conditional_ideal_ray_discrepancy_upper,
                      self.conditional_ideal_box_discrepancy_upper_m):
            if value is not None and (type(value) is not float or not math.isfinite(value) or value < 0):
                raise ValueError('Finite nonnegative conditional subcomponent bound required')

    def snapshot(self):
        return dict(version='simulator_sensor_subcomponent_budget_v1', **asdict(self),
            missing_evidence=['reviewed_total_gpu_geometry_raster_resolve_readback_error',
                              'reviewed_image_sample_and_camera_frame_domain',
                              'trusted_capture_and_complete_pose_association_domain'])


def _affine_values(values, shape, *, scene=False):
    array = np.asarray(values, dtype=object)
    if array.shape != shape:
        raise ValueError('Affine position/size/matrix shape mismatch')
    exact = tuple(_q(value) for value in array.flat)
    if scene:
        with np.errstate(over='ignore', invalid='ignore'):
            if any(not np.isfinite(np.float32(float(value))) or
                   Fraction(float(np.float32(float(value)))) != value for value in exact):
                raise ValueError('Exactly represented float32 scene coefficients required')
    return exact


def ideal_box_transform_budget(*, reference_position, reference_matrix, reference_halfsize,
                               scene_position, scene_matrix, scene_halfsize):
    """Uniform corresponding-point discrepancy for two ideal box transforms.

    Matrices are row-major3x3. The reference and scene maps are respectively
    t+R*diag(s)*v and td+Rd*diag(sd)*v for the SAME v in [-1,1]^3. The squared
    norm of their affine difference is convex; its maximum over the cube is
    attained at a corner. Exact corner arithmetic plus outward norm conversion
    bounds every ideal corresponding point, including all surface points.

    No supplied pose/geometry is attested. Scene inputs must be exactly float32
    values. GL matrix arithmetic, primitive approximation, camera-frame error,
    clipping/raster/resolve/readback and actual fragment correspondence remain
    unbounded. General affine inputs do not assert physical rotation validity.
    """
    try:
        t = _affine_values(reference_position, (3,))
        r = _affine_values(reference_matrix, (3, 3))
        s = _affine_values(reference_halfsize, (3,))
        td = _affine_values(scene_position, (3,), scene=True)
        rd = _affine_values(scene_matrix, (3, 3), scene=True)
        sd = _affine_values(scene_halfsize, (3,), scene=True)
        if min(*s, *sd) <= 0:
            raise ValueError('Strictly positive reference/scene halfsizes required')
        offset = tuple(b-a for a, b in zip(t, td))
        linear = tuple(rd[3*i+j]*sd[j]-r[3*i+j]*s[j] for i in range(3) for j in range(3))
        corners = []
        for v in product((-1, 1), repeat=3):
            delta = [offset[i]+sum(linear[3*i+j]*v[j] for j in range(3)) for i in range(3)]
            squared = sum(value*value for value in delta)
            corners.append(dict(unit_corner=list(v), exact_squared_discrepancy_m2=str(squared)))
        maximum = max(Fraction(c['exact_squared_discrepancy_m2']) for c in corners)
        return SensorSourceBudget('conditional', 'ideal_box_only_missing_fragment_gpu_and_frame_evidence',
            conditional_ideal_box_discrepancy_upper_m=_norm_upper(maximum),
            diagnostics=dict(scope='ideal_corresponding_box_points_not_total_sensor_error',
                matrix_layout='row_major_3x3', reference_geometry_verified=False,
                gpu_affine_operations_verified=False, actual_fragment_correspondence_verified=False,
                maximum_justification='convex_squared_affine_norm_on_cube_has_a_corner_maximum',
                exact_maximum_squared_discrepancy_m2=str(maximum), corners=corners))
    except (ValueError, TypeError, OverflowError, ZeroDivisionError) as error:
        return SensorSourceBudget('invalid', str(error))


def depth_conversion_budget(near_m, far_m, axial_domain_m, *, raw_error_upper=None):
    """Uniform |reported float32 axial depth - ideal z|, conditional on |e|.

    Ideal r=D0/z-C0, actual raw32=r+e. The supplied absolute e bound must cover
    the entire upstream path, not merely readback quantization. Host addition,
    division and final float32 cast assume nearest IEEE rounding with gradual
    underflow, finite coefficients and no overflow/fast-math reassociation.
    """
    try:
        n, f, c, d = classic_depth_coefficients(near_m, far_m)
        a, b = map(_q, axial_domain_m)
        n, f, c, d = map(Fraction, (n, f, c, d))
        if not n <= a <= b <= f or a <= 0:
            raise ValueError('Positive axial interval inside float32 clips required')
        info = dict(float32_near_m=float(n), float32_far_m=float(f),
                    float32_c=float(c), float32_d=float(d), axial_domain_m=[float(a), float(b)],
                    upstream_error_bound_is_independently_justified=False,
                    rounding_premise='nearest_binary64_add_divide_and_binary32_cast_with_gradual_underflow')
        if raw_error_upper is None:
            return SensorSourceBudget('unavailable', 'total_raw_buffer_error_bound_missing', diagnostics=info)
        delta = _q(raw_error_upper)
        if delta < 0:
            raise ValueError('Nonnegative explicit upstream error premise required')
        c0, d0 = n / (f - n), f * n / (f - n)
        c_error, d_error = abs(c - c0), abs(d - d0)
        denominator_min = d0 / b - c_error - delta
        if denominator_min <= 0:
            raise ValueError('Denominator error envelope reaches zero')
        model_error = (d_error + b * (c_error + delta)) / denominator_min
        magnitude = d / denominator_min
        u64, eta64 = Fraction(1, 2 ** 53), Fraction(1, 2 ** 1074)
        u32, eta32 = Fraction(1, 2 ** 24), Fraction(1, 2 ** 149)
        relative_sum_error = u64 + eta64 / denominator_min
        if relative_sum_error >= 1:
            raise ValueError('Unsupported host denominator conditioning')
        error64 = magnitude * (relative_sum_error + u64) / (1 - relative_sum_error) + eta64
        error32 = u32 * (magnitude + error64) + eta32
        if magnitude + error64 + error32 > Fraction(float(np.finfo(np.float32).max)):
            raise ValueError('Host output may overflow float32')
        total = model_error + error64 + error32
        info.update(raw_error_upper=_upper(delta), coefficient_c_error_upper=_upper(c_error),
                    coefficient_d_error_upper=_upper(d_error),
                    denominator_lower=-_upper(-denominator_min),
                    conversion_model_error_upper_m=_upper(model_error),
                    host_rounding_error_upper_m=_upper(error64 + error32),
                    satisfies_1mm_necessary_screen=total <= Fraction(1, 1000),
                    exact_total_error_fraction=[str(total.numerator), str(total.denominator)])
        return SensorSourceBudget('conditional', 'missing_justification_of_upstream_premise',
                                  conditional_depth_error_upper_m=_upper(total), diagnostics=info)
    except (ValueError, TypeError, OverflowError, ZeroDivisionError) as error:
        return SensorSourceBudget('invalid', str(error))


def ideal_frustum_ray_budget(intrinsics, *, near_m, bottom_m, top_m, center_m=0., width_m=0.,
                             orthographic=False, stereo=False):
    """Exact ideal-frustum versus nominal-K ray discrepancy over all pixels.

    Inputs must be captured from the actual mono mjvGLCamera frustum. No camera
    pose enters. The result excludes GPU matrix/raster/sample-position errors
    and the float modelview's difference from the intended MuJoCo camera frame.
    """
    try:
        if (not isinstance(intrinsics, CameraIntrinsics) or type(intrinsics.width) is not int
                or type(intrinsics.height) is not int or min(intrinsics.width, intrinsics.height) <= 0
                or type(orthographic) is not bool or type(stereo) is not bool or orthographic or stereo):
            raise ValueError('Positive viewport and explicit mono perspective domain required')
        fx, fy, cx, cy = map(_q, (intrinsics.fx, intrinsics.fy, intrinsics.cx, intrinsics.cy))
        if min(fx, fy) <= 0:
            raise ValueError('Positive nominal focal lengths required')
        values = [near_m, bottom_m, top_m, center_m, width_m]
        if any(Fraction(float(np.float32(float(_q(v))))) != _q(v) for v in values):
            raise ValueError('Actual exactly represented float32 frustum fields required')
        near, bottom, top, center, width = map(lambda v: np.float32(float(_q(v))), values)
        if near <= 0 or bottom >= top or width < 0:
            raise ValueError('Invalid perspective frustum')
        w, h = intrinsics.width, intrinsics.height
        with np.errstate(over='ignore', under='ignore', invalid='ignore', divide='ignore'):
            # Source order: 0.5f * width / height * (top-bottom), then endpoints.
            half = width if width else np.float32(.5) * np.float32(w) / np.float32(h) * (top - bottom)
            left, right = center - half, center + half
        n, bt, tp, l, r = map(lambda v: Fraction(float(v)), (near, bottom, top, left, right))
        if not l < r:
            raise ValueError('Degenerate float32 frustum width')
        errors, corners = [], []
        for u, v in ((0, 0), (w-1, 0), (0, h-1), (w-1, h-1)):
            # Pixel-center location in an ideal glFrustum, after image Y flip.
            x = (l + Fraction(2*u+1, 2*w) * (r-l)) / n
            y = -(tp - Fraction(2*v+1, 2*h) * (tp-bt)) / n
            nominal_x, nominal_y = (u-cx) / fx, (v-cy) / fy
            errors.append((x-nominal_x) ** 2 + (y-nominal_y) ** 2)
            corners.append(dict(pixel=[u, v], exact_squared_discrepancy=[str(errors[-1].numerator), str(errors[-1].denominator)]))
        bound = _norm_upper(max(errors))
        return SensorSourceBudget('conditional', 'ideal_frustum_only_missing_gpu_sample_and_frame_bounds',
            conditional_ideal_ray_discrepancy_upper=bound,
            diagnostics=dict(float32_left=float(l), float32_right=float(r), corners=corners,
                maximum_justification='convex_norm_of_affine_ray_difference_on_pixel_rectangle',
                satisfies_0p0002_necessary_screen=max(errors) <= Fraction(1, 5000) ** 2))
    except (ValueError, TypeError, OverflowError, ZeroDivisionError) as error:
        return SensorSourceBudget('invalid', str(error))
