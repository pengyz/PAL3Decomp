import os, sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), 'pipeline'))
import check_annotations as C


def test_known_members_hit():
    sd = {'known_members': {'0x354': {'name': 'm_bFlag', 'type': 'char'},
                            '0x0_1': {'name': 'm_view1', 'type': 'int'},
                            '0x3e0': {'name': 'm_fSpeed', 'type': 'float'}}}
    m = C._member_offset_map(sd)
    assert m[0x354]['name'] == 'm_bFlag'
    assert 0x3e0 in m
    assert 0 in m and m[0]['name'] == 'm_view1'  # _N 后缀=同址第N视图


def test_data_members_fallback():
    sd = {'data_members': [{'offset': 0xc, 'name': 'm_nCapacity', 'type': 'int'},
                           {'offset': 0x4, 'name': 'm_nSize', 'type': 'int'}]}
    m = C._member_offset_map(sd)
    assert m[0xc]['name'] == 'm_nCapacity'
    assert m[0x4]['name'] == 'm_nSize'


def test_known_members_preferred_over_data_members():
    sd = {'known_members': {'0xc': {'name': 'm_from_known', 'type': 'int'}},
          'data_members': [{'offset': 0xc, 'name': 'm_from_data', 'type': 'int'}]}
    assert C._member_offset_map(sd)[0xc]['name'] == 'm_from_known'


def test_bad_offsets_ignored():
    sd = {'known_members': {'oops': {'name': 'x', 'type': 'int'},
                            '0x1c': {'name': 'm_ok', 'type': 'int'}}}
    m = C._member_offset_map(sd)
    assert list(m) == [0x1c]
