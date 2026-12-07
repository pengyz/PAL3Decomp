"""[#555] 合成内联类型不得发独立头。"""
import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parents[1] / 'pipeline' / 'gen'))
sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from pipeline.gen.stages.emit_headers import is_synthetic_inline_type


def test_inline_base_name():
    assert is_synthetic_inline_type('_inline_PalScript_m_RoleSlotArray')


def test_inline_hash_variant():
    assert is_synthetic_inline_type('_inline_PalScript_m_RoleSlotArray::$C73B8B6F')


def test_normal_class_not_skipped():
    assert not is_synthetic_inline_type('PalScript')
    assert not is_synthetic_inline_type('tagRoleSlot')


def test_union_anonymous_struct_variant():
    # union 内嵌匿名 struct 的成员合成名：_inline_<Cls>_<member>
    assert is_synthetic_inline_type('_inline_MUIDialog_m_btRc')
    assert is_synthetic_inline_type('_inline_tagCam_yaw')


def test_cross_class_same_member_still_synthetic():
    # 跨类同名成员：各自前缀仍按合成名跳过，不按成员名白名单
    assert is_synthetic_inline_type('_inline_ClassA_m_shared')
    assert is_synthetic_inline_type('_inline_ClassB_m_shared')
