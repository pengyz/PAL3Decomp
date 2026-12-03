"""[#394] collect 的编译器产物/IDA 消歧名判据。"""
import importlib.util
import sys
from pathlib import Path

_GEN = Path(__file__).resolve().parents[1] / "pipeline/gen"
sys.path.insert(0, str(_GEN))

_p = Path(__file__).resolve().parents[1] / "pipeline/gen/stages/collect.py"
_spec = importlib.util.spec_from_file_location("collect_stage", _p)
_collect = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(_collect)
is_syn = _collect._is_synthetic_product


def test_underscore_suffix_without_entry_is_synthetic():
    assert is_syn("_ArraySlots", None) is True
    assert is_syn("_ParticleEffect_0", None) is True


def test_adjustor_name_without_entry_is_synthetic():
    assert is_syn("gbLightObj_dtorAdjustorThunk", None) is True


def test_ida_unnamed_sub_without_entry_is_synthetic():
    assert is_syn("sub_44AB40", None) is True
    assert is_syn("sub_4BD850", None) is True


def test_normal_member_without_entry_is_kept():
    assert is_syn("Update", None) is False
    assert is_syn("_scalar_dtor", None) is False  # 已有专门路径，不由本判据拦


def test_adjustor_role_is_synthetic_even_with_entry():
    assert is_syn("gbLightObj_dtorAdjustorThunk",
                  {"role": "adjustor_thunk"}) is True
    assert is_syn("_0", {"role": "complete_dtor"}) is True


def test_real_dtor_and_plain_method_with_entry_kept():
    assert is_syn("~gbLightObj", {"role": "complete_dtor"}) is False
    assert is_syn("Create", {"role": None}) is False
