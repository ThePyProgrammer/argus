"""Static configured facts and missing free-space premises; never a verifier.

Compiles closed supplied inputs offline. No renderer, mjData, camera truth,
physics step, occupancy oracle or map write occurs. A digest is input identity,
not an attestation that pixels imply empty volume or collision clearance.
"""
from dataclasses import dataclass, field
import hashlib
import inspect
import json
from pathlib import Path
import xml.etree.ElementTree as ET

import numpy as np


def _text(value):
    return isinstance(value, str) and bool(value.strip())


def _sha(raw):
    return hashlib.sha256(raw).hexdigest()


def _canonical(value):
    return json.dumps(value, sort_keys=True, separators=(',', ':'), allow_nan=False).encode()


@dataclass(frozen=True)
class FreeSpaceSourceAudit:
    _json: bytes = field(repr=False)

    def snapshot(self):
        return json.loads(self._json)


def audit_free_space_source(xml, assets, cameras, *, width, height, expected_configuration_sha256):
    """Bind static configured facts, always leave positive free claims absent.

    ``cameras`` uses the same camera ID -> (robot ID, model camera name) registry
    as OwnedCaptureSession. The report is not a redeemable capture capability.
    """
    import mujoco

    if (not _text(xml) or not isinstance(assets, dict) or not isinstance(cameras, dict) or not cameras
            or any(not _text(k) or type(v) is not bytes for k, v in assets.items())
            or any(type(v) is not int or v <= 0 for v in (width, height))):
        raise ValueError('Closed source bytes, registry and positive viewport required')
    try:
        root = ET.fromstring(xml)
    except ET.ParseError as error:
        raise ValueError('Valid source XML required') from error
    if root.tag != 'mujoco':
        raise ValueError('MuJoCo source XML required')
    for element in root.iter():
        if (element.tag in ('include', 'plugin', 'extension')
                or ('file' in element.attrib and element.get('file') not in assets)
                or (element.tag == 'compiler' and any(element.get(k) for k in ('assetdir', 'meshdir', 'texturedir')))):
            raise ValueError('Unbound external source inputs unsupported')
    registry = {}
    for key, entry in cameras.items():
        if not _text(key) or not isinstance(entry, (tuple, list)) or len(entry) != 2 or not all(_text(v) for v in entry):
            raise ValueError('Explicit camera/robot registry required')
        registry[key] = tuple(entry)
    config = dict(version='owned_capture_configuration_v1', xml_sha256=_sha(xml.encode()),
                  assets={k:_sha(v) for k,v in sorted(assets.items())}, cameras=registry,
                  width=width, height=height, mujoco=mujoco.__version__, numpy=np.__version__)
    digest = _sha(_canonical(config))
    if digest != expected_configuration_sha256:
        raise ValueError('Static inputs differ from expected owned configuration')
    model = mujoco.MjModel.from_xml_string(xml, assets)
    if model.nplugin:
        raise ValueError('Plugin geometry outside this audit')
    near, far = float(model.vis.map.znear*model.stat.extent), float(model.vis.map.zfar*model.stat.extent)
    if (not np.isfinite([near,far]).all() or not 0 < near < far
            or width > model.vis.global_.offwidth or height > model.vis.global_.offheight):
        raise ValueError('Valid configured clip interval and framebuffer required')
    camera_facts = {}
    for key, (robot, name) in registry.items():
        index = model.camera(name).id
        if int(model.cam_mode[index]) != 0:
            raise ValueError('Only fixed-mode camera attachments supported')
        camera_facts[key] = dict(robot_id=robot, camera_name=name, body_id=int(model.cam_bodyid[index]),
            authored_mount_position_m=model.cam_pos[index].tolist(), authored_mount_quaternion=model.cam_quat[index].tolist(),
            fovy_degrees=float(model.cam_fovy[index]))
    if len({v['camera_name'] for v in camera_facts.values()}) != len(registry):
        raise ValueError('Camera aliases unsupported')
    groups = np.asarray(mujoco.MjvOption().geomgroup, dtype=bool)
    paired = set(map(int, model.pair_geom1)) | set(map(int, model.pair_geom2))
    geoms = []
    for index in range(model.ngeom):
        group = int(model.geom_group[index])
        mask_candidate = bool(model.geom_contype[index] or model.geom_conaffinity[index])
        geoms.append(dict(id=index, name=mujoco.mj_id2name(model,mujoco.mjtObj.mjOBJ_GEOM,index),
            body_id=int(model.geom_bodyid[index]), type=int(model.geom_type[index]), group=group,
            render_group_enabled=bool(groups[group]) if 0 <= group < len(groups) else False,
            contype=int(model.geom_contype[index]), conaffinity=int(model.geom_conaffinity[index]),
            contact_mask_candidate=mask_candidate, explicit_pair_candidate=index in paired,
            collision_candidate=mask_candidate or index in paired,
            contact_margin_m=float(model.geom_margin[index]), contact_gap_m=float(model.geom_gap[index])))
    collision = [g for g in geoms if g['collision_candidate']]
    excluded = [g['id'] for g in collision if not g['render_group_enabled']]
    document = dict(version='static_free_space_source_audit_v1', kind='offline_configured_facts_not_capture_evidence',
        status='unavailable', reason='first_return_volume_collision_and_pose_premises_not_established',
        configuration_sha256=digest, configured_inputs=config,
        python_renderer_sha256=_sha(Path(inspect.getfile(mujoco.Renderer)).read_bytes()),
        viewport=dict(width=width,height=height), cameras=camera_facts,
        near_clip_m=near, far_clip_m=far, configured_offsamples=int(model.vis.quality.offsamples),
        default_render_geom_groups=groups.astype(int).tolist(), geoms=geoms,
        contact_mask_or_explicit_pair_candidate_count=len(collision),
        collision_candidates_excluded_by_group=excluded,
        explicit_pair_count=int(model.npair), body_exclusion_count=int(model.nexclude),
        flex_count=int(model.nflex), skin_count=int(model.nskin),
        option_disableflags=int(model.opt.disableflags),
        host_depth_policy=dict(missing_value=0., cleaning_max_axial_m=20., far_exclusion_fraction=.99,
                               cloud_max_axial_m=10., zero_means='missing_not_empty'),
        configured_group_inclusion_is_pixel_visibility=False, collision_candidates_are_active_contacts=False,
        no_current_simulator_state_read=True, source_capture_capability=False,
        first_visible_surface_verified=False, full_region_coverage_verified=False,
        sensing_to_collision_coverage_verified=False, empty_space_verified=False,
        empty_sensing_volumes=[], empty_collision_volumes=[], collision_clearance_verified=False,
        point_measurement_bound_m=None, historical_map_bound_m=None, future_motion_bound_m=None,
        operational_updates_allowed=False,
        missing_premises=[
            'source_bound_first_return_ray_numeric_clip_and_readback_contract',
            'whole_region_coverage_or_minimum_feature_model_not_just_sampled_rays',
            'complete_sensing_to_collision_coverage_including_excluded_geometry_and_contact_envelopes',
            'joint_pose_mount_frame_capture_error_and_conservative_region_inclusion',
            'current_world_persistence_body_stopping_and_future_motion_issue_13'])
    document['audit_sha256'] = _sha(_canonical(document))
    return FreeSpaceSourceAudit(_canonical(document))
