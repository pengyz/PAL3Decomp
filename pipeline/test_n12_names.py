"""N12 fixture：注解层非语义名判据（#325 抽函数，#327 补裸 Method）。"""
import os
import sys

_ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, _ROOT)
sys.path.insert(0, os.path.join(_ROOT, 'pipeline'))
# 先确保 pipeline.gen 解析到真模块：test_rdata_skip_override 会往 sys.modules
# 注入同名桩模块（无 sm_text），整目录收集时需剔除后再导入真模块。
sys.modules.pop('pipeline.gen.annotation_view', None)
import pipeline.gen.annotation_view  # noqa: F401,E402
try:
    from check_annotations import is_nonsemantic_name  # noqa: E402
except ImportError:  # pytest 以包方式收集(pytest pipeline)时
    from pipeline.check_annotations import is_nonsemantic_name  # noqa: E402


def test_true_samples():
    assert is_nonsemantic_name('_todo_004B72C0')
    assert is_nonsemantic_name('Method_DB10')
    assert is_nonsemantic_name('sub_523B90')
    assert is_nonsemantic_name('slot_1')
    assert is_nonsemantic_name('Method')
    assert is_nonsemantic_name('method')


def test_bare_method_with_mangled_symbol_is_legit():
    assert is_nonsemantic_name(
        'Method', '?Method@gbBinkVideo@@QAEPAV_DWORD@@PAV3@@Z') is False


def test_semantic_names_allowed():
    assert not is_nonsemantic_name('GetCellStateByte')
    assert not is_nonsemantic_name('Update_2ff0')
    assert not is_nonsemantic_name('Reset')
    assert not is_nonsemantic_name('GetMethod')
    assert not is_nonsemantic_name('MethodId')
