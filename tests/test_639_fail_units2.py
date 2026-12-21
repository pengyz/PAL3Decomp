"""#639 六单元收尾：2026-12-21 部分退役后的回归测试。

退役（当前生成源零命中，fail-closed 不改写）：LONG 参数、class cast、skip-call 绝对地址。
保留（活跃命中，修复 C2664）：operator PMF 形状、上下文 int* 实参 cast。
退役（2026-12-21 第二批，ev_0489）：FogParam.type→mode 把正确成员名改错（二进制
0x41f497 `cmp [gfxMgr+0x598],1` 证明 +0 是 type；header 已按 gbFogParam 注解修正）。
"""
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / 'pipeline'))
sys.path.insert(0, str(ROOT / 'pipeline' / 'gen'))

import importlib.util

_spec = importlib.util.spec_from_file_location(
    'gen.stages.stage5_fixup', str(ROOT / 'pipeline' / 'gen' / 'stages' / 'stage5_fixup.py'))
_s5 = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(_s5)


def test_operator_shape_repaired():
    src = 'v46 = ((gbVec3D *(*)(gbVec3D *, gbVec3D *))_PmfToInt(gbVec3D::operator)-)(\n &a, b);'
    out = _s5._fix_639_cleanup(src)
    assert '_PmfToInt(&gbVec3D::operator-)' in out
    assert '_PmfToInt(gbVec3D::operator)' not in out


def test_class_name_arith_cast_left_alone():
    src = '*(float *)&v44 = (float)((OpenSceneFile)(element - (_DWORD)v4));'
    out = _s5._fix_639_cleanup(src)
    assert out == src
    keep = 'x = (float)((int)(element));'
    assert _s5._fix_639_cleanup(keep) == keep


def test_long_param_fnptr_left_alone():
    src = '(*(void (__thiscall **)(LONG *, int))(v1 + 4))(&x, 0);'
    out = _s5._fix_639_cleanup(src)
    assert out == src
    assert 'int *' not in out


def test_fogparam_type_left_alone():
    src = 'if ( gfxMgr->FogParam.type == 1 )'
    assert _s5._fix_639_cleanup(src) == src
    assert 'FogParam.mode' not in _s5._fix_639_cleanup(src)


def test_skip_call_left_alone():
    src = '_sdtor_2((int)this, this->m_gaugeIndex);'
    out = _s5._fix_639_cleanup(src)
    assert out == src
    assert '0x00420430' not in out
    assert '__cdecl *)(...)' not in out


def test_int_ptr_param_call_arg_cast():
    src = ('  (*(void (**)(int *, _DWORD))(unsigned long)&(this->m_Element[2].m_screenPt.y))'
           '( &this->m_Element[2].m_screenPt.y, 0);')
    out = _s5._fix_639_cleanup(src)
    assert '(int *)&this->m_Element[2].m_screenPt.y' in out
