"""Conditional global outer pose sets over an explicitly supplied domain union.

This prototype never issues an operational certificate. Unreviewed calibration,
survey, association/domain coverage and capture evidence remain missing even if
the complete conditional outer set fits a useful numerical accuracy screen.
"""
from collections import deque
from dataclasses import asdict, dataclass, field, fields
import time

import numpy as np

from src.slam.enclosure_intervals import Interval, IntervalArithmeticError, norm_upper


CHARTS = {'identity': (1., 1., 1.), 'half_turn_x': (1., -1., -1.),
          'half_turn_y': (-1., 1., -1.), 'half_turn_z': (-1., -1., 1.)}
MISSING_PREMISES = ('independently_justified_complete_pose_association_domain',
                    'independently_bounded_pixel_intrinsic_survey_errors',
                    'trusted_capture_identity_clock_and_scene_domain',
                    'independent_review_of_interval_implementation_and_platform')


@dataclass(frozen=True)
class PoseDomain:
    parameters: Interval
    chart: str = 'identity'

    def __post_init__(self):
        if not isinstance(self.parameters, Interval) or self.parameters.lo.shape != (6,):
            raise ValueError('Pose domain must bound three translations and three Gibbs coordinates')
        if not isinstance(self.chart, str) or self.chart not in CHARTS:
            raise ValueError('Unknown rational rotation chart')


@dataclass(frozen=True)
class AssociationHypothesis:
    hypothesis_id: str
    points: Interval
    domains: tuple[PoseDomain, ...]

    def __post_init__(self):
        if not isinstance(self.hypothesis_id, str) or not self.hypothesis_id.strip():
            raise ValueError('Explicit association identity required')
        if (not isinstance(self.points, Interval) or self.points.lo.ndim != 2
                or self.points.lo.shape[1] != 3 or len(self.points.lo) == 0):
            raise ValueError('Expected bounded nonempty 3D surveyed points')
        domains = tuple(self.domains)
        if not domains or any(not isinstance(value, PoseDomain) for value in domains):
            raise ValueError('Explicit nonempty pose domains required')
        object.__setattr__(self, 'domains', domains)


@dataclass(frozen=True)
class PoseEnclosureProblem:
    pixels: Interval
    intrinsics: Interval  # fx,fy,cx,cy; shared nuisance intervals, no averaging.
    hypotheses: tuple[AssociationHypothesis, ...]
    world_frame_id: str

    def __post_init__(self):
        if not isinstance(self.world_frame_id, str) or not self.world_frame_id.strip():
            raise ValueError('Explicit declared world frame required')
        if (not isinstance(self.pixels, Interval) or self.pixels.lo.ndim != 2
                or self.pixels.lo.shape[1] != 2 or len(self.pixels.lo) == 0):
            raise ValueError('Expected bounded nonempty image observations')
        if (not isinstance(self.intrinsics, Interval) or self.intrinsics.lo.shape != (4,)
                or (self.intrinsics.lo[:2] <= 0).any()):
            raise ValueError('Finite strictly positive focal intervals required')
        hypotheses = tuple(self.hypotheses)
        if not hypotheses or any(not isinstance(value, AssociationHypothesis) for value in hypotheses):
            raise ValueError('Explicit nonempty association/domain union required')
        if len({value.hypothesis_id for value in hypotheses}) != len(hypotheses):
            raise ValueError('Duplicate association identities')
        if any(len(value.points.lo) != len(self.pixels.lo) for value in hypotheses):
            raise ValueError('Every association must explain every observation')
        object.__setattr__(self, 'hypotheses', hypotheses)


@dataclass(frozen=True)
class EnclosureSettings:
    max_boxes: int = 200_000
    batch_size: int = 256
    terminal_widths: tuple[float, ...] = (.000125,) * 3 + (.000015625,) * 3

    def __post_init__(self):
        if any(type(value) is not int or value <= 0 for value in (self.max_boxes, self.batch_size)):
            raise ValueError('Positive integer budget and batch size required')
        widths = Interval.point(self.terminal_widths).lo
        if widths.shape != (6,) or (widths <= 0).any():
            raise ValueError('Six positive finite terminal widths required')
        object.__setattr__(self, 'terminal_widths', tuple(map(float, widths)))


@dataclass(frozen=True)
class OuterPoseBox:
    hypothesis_id: str
    chart: str
    lower: tuple[float, ...]
    upper: tuple[float, ...]
    disposition: str


@dataclass(frozen=True)
class PoseEnclosureResult:
    enclosure_status: str
    search_complete: bool
    reason: str
    world_frame_id: str | None
    conditional_translation_radius_m: float | None = None
    conditional_attitude_radius_rad: float | None = None
    conditional_center_parameters: tuple[float, ...] | None = None
    conditional_center_chart: str | None = None
    parameter_hull_lower: tuple[float, ...] | None = None
    parameter_hull_upper: tuple[float, ...] | None = None
    evaluated_boxes: int = 0
    rejected_boxes: int = 0
    split_boxes: int = 0
    retained_boxes: int = 0
    frontier_boxes: int = 0
    outer_boxes: tuple[OuterPoseBox, ...] = field(default=(), repr=False)
    elapsed_wall_s: float = 0.
    version: str = 'conditional_pose_outer_enclosure_v1'
    kind: str = 'conditional_outer_enclosure'
    metric_status: str = 'unavailable'
    translation_bound_m: None = None
    attitude_bound_rad: None = None
    point_measurement_bound_m: None = None
    missing_evidence: tuple[str, ...] = MISSING_PREMISES
    coverage_scope: str = 'all_unexcluded_boxes_in_supplied_domain_union_only'
    feasible_pose_existence_verified: bool = False

    def __post_init__(self):
        if (self.metric_status != 'unavailable'
                or any(value is not None for value in (self.translation_bound_m, self.attitude_bound_rad,
                                                       self.point_measurement_bound_m))):
            raise ValueError('Conditional enclosure cannot represent operational bounds')

    def snapshot(self, *, include_boxes=False):
        # Avoid copying thousands of leaves when only counters are requested.
        result = {item.name: getattr(self, item.name) for item in fields(self)
                  if item.name != 'outer_boxes'}
        if include_boxes:
            result['outer_boxes'] = [asdict(box) for box in self.outer_boxes]
        result['remaining_hypotheses'] = sorted({box.hypothesis_id for box in self.outer_boxes})
        result['remaining_charts'] = sorted({box.chart for box in self.outer_boxes})
        return result


@dataclass(frozen=True)
class _Node:
    association: int
    chart: str
    lo: np.ndarray
    hi: np.ndarray


def rotation_intervals(g):
    """World-from-camera unit-quaternion rotation; elementary rational bounds."""
    x, y, z = (g[..., axis] for axis in range(3))
    xx, yy, zz = x.square(), y.square(), z.square()
    denominator = 1. + xx + yy + zz
    xy, xz, yz = x * y, x * z, y * z
    return ((1. - 2. * (yy + zz) / denominator, 2. * (xy - z) / denominator, 2. * (xz + y) / denominator),
            (2. * (xy + z) / denominator, 1. - 2. * (xx + zz) / denominator, 2. * (yz - x) / denominator),
            (2. * (xz - y) / denominator, 2. * (yz + x) / denominator, 1. - 2. * (xx + yy) / denominator))


def possible_pose_boxes(problem, associations, charts, lower, upper):
    """Necessary interval consistency test, never a local-fit acceptance test."""
    parameters = Interval(lower, upper)
    rotation = rotation_intervals(parameters[:, 3:])
    points = Interval(np.stack([problem.hypotheses[i].points.lo for i in associations]),
                      np.stack([problem.hypotheses[i].points.hi for i in associations]))
    displacement = points - parameters[:, None, :3]
    # Exact signed-diagonal chart base; then R(g).T transforms world vectors.
    displacement = displacement * np.array([CHARTS[chart] for chart in charts])[:, None, :]
    camera = []
    for column in range(3):
        value = rotation[0][column][:, None] * displacement[..., 0]
        for row in (1, 2):
            value = value + rotation[row][column][:, None] * displacement[..., row]
        camera.append(value if column == 0 else -value)
    x, y, z = camera
    positive = z.lo > 0
    # Crossing-zero depths cannot support a bounded projection. They remain
    # possible for this point; use a harmless denominator for masked arithmetic.
    safe_z = Interval(np.where(positive, z.lo, 1.), np.where(positive, z.hi, 1.))
    fx, fy, cx, cy = (problem.intrinsics[axis] for axis in range(4))
    horizontal, vertical = fx * (x / safe_z) + cx, fy * (y / safe_z) + cy
    incompatible = ((horizontal.hi < problem.pixels.lo[:, 0]) | (horizontal.lo > problem.pixels.hi[:, 0])
                    | (vertical.hi < problem.pixels.lo[:, 1]) | (vertical.lo > problem.pixels.hi[:, 1]))
    return ~np.any((z.hi <= 0) | (positive & incompatible), axis=1)


def solve_pose_enclosure(problem, settings=EnclosureSettings()):
    """Cover the entire declared union or return an explicit unavailable failure.

    Leaves and unprocessed frontier are both retained. Bounded numeric output is
    conditional and still cannot authorize the production metric/map consumer.
    """
    started = time.perf_counter()
    frame = problem.world_frame_id if isinstance(problem, PoseEnclosureProblem) else None
    if not isinstance(problem, PoseEnclosureProblem) or not isinstance(settings, EnclosureSettings):
        return PoseEnclosureResult('invalid', False, 'explicit_validated_problem_and_settings_required', frame)
    pending = deque(_Node(index, domain.chart, domain.parameters.lo, domain.parameters.hi)
                    for index, hypothesis in enumerate(problem.hypotheses) for domain in hypothesis.domains)
    retained = []
    evaluated = rejected = split = 0
    unresolved = False
    try:
        widths = np.asarray(settings.terminal_widths)
        while pending and evaluated < settings.max_boxes:
            count = min(len(pending), settings.batch_size, settings.max_boxes - evaluated)
            batch = [pending.popleft() for _ in range(count)]
            keep = possible_pose_boxes(problem, [node.association for node in batch],
                                       [node.chart for node in batch],
                                       np.stack([node.lo for node in batch]), np.stack([node.hi for node in batch]))
            evaluated += count
            for node, possible in zip(batch, keep):
                if not possible:
                    rejected += 1
                    continue
                with np.errstate(over='ignore', invalid='ignore'):
                    size = node.hi - node.lo
                if not np.isfinite(size).all():
                    raise IntervalArithmeticError('Nonfinite domain width')
                if (size <= widths).all():
                    retained.append(node)
                    continue
                dimension = int(np.argmax(size / widths))
                midpoint = node.lo[dimension] / 2 + node.hi[dimension] / 2
                if not node.lo[dimension] < midpoint < node.hi[dimension]:
                    retained.append(node)
                    unresolved = True
                    continue
                first_hi, second_lo = node.hi.copy(), node.lo.copy()
                first_hi[dimension] = second_lo[dimension] = midpoint
                pending.append(_Node(node.association, node.chart, node.lo, first_hi))
                pending.append(_Node(node.association, node.chart, second_lo, node.hi))
                split += 1
        complete = not pending and not unresolved
        outer = tuple(OuterPoseBox(problem.hypotheses[node.association].hypothesis_id, node.chart,
                                  tuple(map(float, node.lo)), tuple(map(float, node.hi)), disposition)
                      for nodes, disposition in ((retained, 'retained'), (pending, 'frontier')) for node in nodes)
        counters = dict(evaluated_boxes=evaluated, rejected_boxes=rejected, split_boxes=split,
                        retained_boxes=len(retained), frontier_boxes=len(pending), outer_boxes=outer,
                        elapsed_wall_s=time.perf_counter() - started)
        if not outer:
            return PoseEnclosureResult('inconsistent', complete, 'no_possible_pose_in_declared_domain_union', frame, **counters)
        low = np.min(np.array([box.lower for box in outer]), axis=0)
        high = np.max(np.array([box.upper for box in outer]), axis=0)
        center = low / 2 + high / 2
        if not np.isfinite(center).all():
            raise IntervalArithmeticError('Nonfinite outer-set center')
        charts = {box.chart for box in outer}
        t = float(norm_upper(Interval(low[:3], high[:3]) - Interval.point(center[:3])))
        a = (float((2. * Interval.point(norm_upper(Interval(low[3:], high[3:])
                                                   - Interval.point(center[3:])))).hi)
             if len(charts) == 1 else 4.)
        if not complete:
            status = 'budget_exhausted' if pending else 'resolution_exhausted'
        else:
            status = 'bounded' if t <= .002 and a <= .0005 else 'too_wide'
        return PoseEnclosureResult(status, complete, 'conditional_outer_set_only_missing_independent_premises', frame,
                                   t, a, tuple(map(float, center)), sorted(charts)[0],
                                   tuple(map(float, low)), tuple(map(float, high)), **counters)
    except (IntervalArithmeticError, FloatingPointError, ValueError, OverflowError) as error:
        return PoseEnclosureResult('numerical_failure', False, str(error), frame,
                                   evaluated_boxes=evaluated, rejected_boxes=rejected, split_boxes=split,
                                   elapsed_wall_s=time.perf_counter() - started)
