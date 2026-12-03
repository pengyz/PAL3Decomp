"""C2664 回归：#320 pointer→reference 实参的 cast-deref 不得被 Case4 二次剥 *。"""
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from ref_params import _fix_single_ref_arg  # noqa: E402


def test_cast_deref_keeps_star():
    # Case2 生成形：*((T *)&expr)；Case4 必须保留
    assert _fix_single_ref_arg(' *((gbVec3D *)&g_pRoleSystem->m_fPosX)', {},
                               'struct gbVec3D') == ' *((gbVec3D *)&g_pRoleSystem->m_fPosX)'


def test_unknown_chain_failsafe_unchanged():
    # 成员类型表查不到时 Case4 fail-safe 原样返回（不猜）
    assert _fix_single_ref_arg(' *(v8.unknown_member)', {}, 'struct gbVec3D') == ' *(v8.unknown_member)'


def test_case2_pointer_still_starred():
    assert _fix_single_ref_arg(' (gbVec3D *)&x', {}, 'struct gbVec3D') == '* (gbVec3D *)&x'
