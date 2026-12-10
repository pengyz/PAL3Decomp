"""#639 六单元收尾：五条通用文本修的回归测试。"""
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


def test_class_name_arith_cast_dropped():
    src = '*(float *)&v44 = (float)((OpenSceneFile)(element - (_DWORD)v4));'
    out = _s5._fix_639_cleanup(src)
    assert '(float)((element - (_DWORD)v4))' in out
    # 基本类型 cast 不动
    keep = 'x = (float)((int)(element));'
    assert _s5._fix_639_cleanup(keep) == keep


def test_fogparam_member_alias():
    src = 'if ( gfxMgr->FogParam.type == 1 )'
    assert 'gfxMgr->FogParam.mode' in _s5._fix_639_cleanup(src)


def test_skip_call_gets_absolute_address():
    src = 'SceneMgr_FormatStatusCaption((int)this, this->m_gaugeIndex);'
    out = _s5._fix_639_cleanup(src)
    assert '0x00493E40' in out
    assert '__cdecl *)(...)' in out


def test_int_ptr_param_call_arg_cast():
    src = ('  (*(void (**)(int *, _DWORD))(unsigned long)&(this->m_Element[2].m_screenPt.y))'
           '( &this->m_Element[2].m_screenPt.y, 0);')
    out = _s5._fix_639_cleanup(src)
    assert '(int *)&this->m_Element[2].m_screenPt.y' in out
