"""Static configuration fixtures; not source accuracy or occupancy evidence."""
from dataclasses import FrozenInstanceError

import numpy as np
import pytest

from src.bridge.capture_session import OwnedCaptureSession
from src.slam.empirical_map_contract import assess_empirical_map_request
from src.slam.free_space_source_audit import audit_free_space_source


CAMERAS={'A':('robot_a','cam')}
XML='''<mujoco><statistic extent="8"/><visual><global offwidth="64" offheight="48"/>
<map znear=".001" zfar="10"/></visual><worldbody><camera name="cam"/>
<geom name="visual" type="box" size=".1 .1 .1" group="2" contype="0" conaffinity="0"/>
<geom name="excluded" type="box" pos="1 0 0" size=".1 .1 .1" group="3"/>
<geom name="pair_only" type="sphere" pos="2 0 0" size=".1" group="5" contype="0" conaffinity="0"/>
<body pos="0 0 1"><freejoint/><geom name="moving" type="sphere" size=".1" mass="1"/></body>
</worldbody><contact><pair geom1="pair_only" geom2="moving"/></contact></mujoco>'''


def test_actual_owned_input_digest_and_structural_visibility_are_distinct_from_free():
    with OwnedCaptureSession(XML,CAMERAS,width=64,height=48) as source:
        report=audit_free_space_source(XML,{},CAMERAS,width=64,height=48,
                                      expected_configuration_sha256=source.configuration_sha256)
    data=report.snapshot();assert data['status']=='unavailable'
    assert data['configuration_sha256']==source.configuration_sha256
    assert data['near_clip_m']==pytest.approx(.008) and data['far_clip_m']==80.
    geoms={g['name']:g for g in data['geoms']}
    assert geoms['visual']['render_group_enabled'] and not geoms['visual']['collision_candidate']
    assert not geoms['excluded']['render_group_enabled'] and geoms['excluded']['collision_candidate']
    assert not geoms['pair_only']['contact_mask_candidate'] and geoms['pair_only']['explicit_pair_candidate']
    assert geoms['pair_only']['id'] in data['collision_candidates_excluded_by_group']
    assert not data['configured_group_inclusion_is_pixel_visibility']
    assert data['empty_sensing_volumes']==data['empty_collision_volumes']==[]
    assert not data['operational_updates_allowed'] and not data['full_region_coverage_verified']
    assert not data['collision_candidates_are_active_contacts']
    with pytest.raises(FrozenInstanceError):report._json=b'{}'
    data['missing_premises'].clear();assert report.snapshot()['missing_premises']
    for value in (report,report.snapshot(),None):
        result=assess_empirical_map_request(value,expected_identity=None,now_s=0.,operation='free_sensing_volume')
        assert result.status=='refused'


@pytest.mark.parametrize('change', ({'width':True},{'height':0},{'expected_configuration_sha256':'0'*64},
                                  {'assets':{'asset':bytearray(b'x')}},{'cameras':{'A':('robot_a',)}},
                                  {'xml':'<mujoco>'},{'xml':'<other/>'}))
def test_malformed_or_mismatched_inputs_refuse(change):
    with OwnedCaptureSession(XML,CAMERAS,width=64,height=48) as source:expected=source.configuration_sha256
    kwargs=dict(xml=XML,assets={},cameras=CAMERAS,width=64,height=48,expected_configuration_sha256=expected)
    kwargs.update(change)
    with pytest.raises(ValueError):audit_free_space_source(**kwargs)


@pytest.mark.parametrize('xml', ('<mujoco><include file="outside.xml"/></mujoco>',
    '<mujoco><asset><mesh file="outside.obj"/></asset></mujoco>',
    '<mujoco><compiler meshdir="outside"/></mujoco>', '<mujoco><extension/></mujoco>'))
def test_external_inputs_cannot_be_compiled_as_bound_source(xml):
    with pytest.raises(ValueError,match='external'):
        audit_free_space_source(xml,{},CAMERAS,width=64,height=48,expected_configuration_sha256='0'*64)
