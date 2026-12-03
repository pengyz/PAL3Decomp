"""#391 G3 名字归一单测：IDA 同名消歧后缀（`_Cls_N`）不得让 dtor 对偶漏路由。"""
import sys, os
sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..', 'pipeline', 'gen'))
import reattrib


def _idx(addr, cls, method):
    return {int(addr, 16): (cls, method)}


def test_dedup_suffix_dtor_pair_routes():
    cands = [('_UIFrameContainer_2', '0x00442e80',
              'void __thiscall(UIFrameContainer *this, char a2)')]
    by_addr, by_name = reattrib.decide_routing(
        cands, _idx('0x00442e80', 'UIFrameContainer', '~UIFrameContainer'), {})
    assert by_addr.get(0x442e80) == ('UIFrameContainer', '~UIFrameContainer')
    assert by_name['_UIFrameContainer_2'][:2] == ('UIFrameContainer', '~UIFrameContainer')


def test_plain_dtor_bare_name_routes():
    cands = [('UIFrameContainer', '0x00442e80',
              'void __thiscall(UIFrameContainer *this)')]
    by_addr, _ = reattrib.decide_routing(
        cands, _idx('0x00442e80', 'UIFrameContainer', '~UIFrameContainer'), {})
    assert 0x442e80 in by_addr


def test_nonmatching_suffix_still_blocked():
    cands = [('_Other_2', '0x00442e80',
              'void __thiscall(UIFrameContainer *this)')]
    by_addr, by_name = reattrib.decide_routing(
        cands, _idx('0x00442e80', 'UIFrameContainer', '~UIFrameContainer'), {})
    assert by_addr == {} and by_name == {}


def test_normal_function_name_not_mangled():
    cands = [('_UIFrameContainer_2', '0x00440000',
              'void __thiscall(UIFrameContainer *this)')]
    by_addr, _ = reattrib.decide_routing(
        cands, _idx('0x00440000', 'UIFrameContainer', 'Render'), {})
    assert by_addr == {}


def test_dtor_multi_family_routes():
    cands = [('_UIFrameContainer_2', '0x00442e80',
              'void __thiscall(UIFrameContainer *this, char a2)')]
    idx = {0x442e60: ('UIFrameContainer', '~UIFrameContainer'),
           0x442e80: ('UIFrameContainer', '~UIFrameContainer')}
    by_addr, _ = reattrib.decide_routing(cands, idx, {
        ('UIFrameContainer', '~UIFrameContainer'): [0x442e60, 0x442e80]})
    assert 0x442e80 in by_addr


def test_non_dtor_multi_still_blocked():
    cands = [('_Cls_2', '0x00440000', 'void __thiscall(Cls *this)')]
    idx = {0x440000: ('Cls', 'Render'), 0x440010: ('Cls', 'Render')}
    by_addr, _ = reattrib.decide_routing(cands, idx, {('Cls', 'Render'): [0x440000, 0x440010]})
    assert by_addr == {}
