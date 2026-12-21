"""未解析 vtable 调用的 fail-closed 契约回归测试。

历史：stage3 曾为无法解析的 `__vftable` 派发合成 `pal3_vtbl_unk_*` 空桩
（签名哈希）与 `pal3_vtbl_unk_va(...)` 变参空桩，让编译/链接"看起来通过"。
2026-12-20 起改为 fail-closed：

- 只有 **offset 0 且签名可证的裸 cast 调用**可以原文保留——随后由
  `_fold_vftable_mask` 折成等价的 `*(void **)(X)` 调用——并记账到
  `vtable_transform_failures.md`（测试用 tmp 路径注入）；
- 命名链 `X->__vftable->M`、非零槽偏移 `X->__vftable + N`、无签名等无法
  安全保留的形态直接 raise `UnresolvedVtableCallError`（带站点/类/槽/签名）。

本测试断言**契约**，并显式检查生成源中不再出现任何空桩标记。
"""
import os
import sys
import tempfile
from pathlib import Path

PROJECT_ROOT = Path(__file__).resolve().parents[1]
for p in ("pipeline/gen", "pipeline", "."):
    sys.path.insert(0, str(PROJECT_ROOT / p))

from stages.stage3_cleanup import (  # noqa: E402
    run as stage3_run,
    UnresolvedVtableCallError,
)

# 两个曾经会触发签名哈希空桩的输入（offset 0 的裸 cast 调用）
CALL_A = ("int CCBUI::F()\n{\n  int v2;\n"
          "  return ((int ( *)(UIStatic **, int))this->m_pAttackSequenBack->__vftable)"
          "(&this->m_pAttackSequenBack, v2);\n}\n")
CALL_B = ("int CCBUI::G()\n{\n"
          "  return (*(int (__thiscall **)(UIStatic *, int, int *, CCBUI *))v3->__vftable)"
          "(v3, 1, &v8, this);\n}\n")

# 无法安全保留的输入：非零槽偏移（+ N 是槽下标，折成 void* + N 会变字节偏移）
CALL_OFFSET = ("int CCBUI::H()\n{\n"
               "  (*(int (__thiscall **)(FakeCls *, int))"
               "(v3->__vftable + 4))(v3, 1);\n}\n")
# 无法安全保留的输入：命名链（_fold_vftable_mask 会跳过被当对象使用的 vptr）
CALL_NAMED = ("int CCBUI::I()\n{\n"
              "  v3->__vftable->ZzUnresolvedVtblCall(v3, 1);\n}\n")
# 旧 `[VTBL_DISPATCH]` 注释删除路径曾静默吞掉的 Hex-Rays 数字化 vtable 分发
CALL_NUMERIC_DISPATCH = (
    "int CCBUI::J()\n{\n"
    "  return ((int (__thiscall *)(CCBUI *))this->m_pObj->0)(this);\n}\n")

_FORBIDDEN = (
    'pal3_vtbl_unk_',
    'pal3_vtbl_unk_va',
    '// ---- synthesized vtable stubs (unresolved slots) ----',
    '[VFTABLE-STUB]',
)


class _Ctx:
    cls_name = 'CCBUI'
    is_free_function = False
    sig = ''

    def __init__(self, log, method_name='Test'):
        self.method_name = method_name
        self.vtable_failure_log = log
        self.stub_registry = set()


def _run(code, td, method_name='Test'):
    log = os.path.join(td, 'vtable_failures.md')
    out = stage3_run(code, _Ctx(log, method_name))
    return out, log


def test_unresolved_legacy_cast_preserved_and_recorded():
    """offset-0 有签名 cast：原文保留成等价裸调用，记账，不生成 stub。"""
    with tempfile.TemporaryDirectory() as td:
        out, log = _run(CALL_A, td)
        assert not any(x in out for x in _FORBIDDEN), out
        # 保留调用结构与实参；__vftable 已被折成 offset-0 等价读取
        assert '*(void **)(this->m_pAttackSequenBack)' in out, out
        assert '&this->m_pAttackSequenBack, v2' in out, out
        ledger = Path(log).read_text(encoding='utf-8')
        assert 'vftable_legacy' in ledger, ledger
        assert 'unresolved_vftable_call' in ledger, ledger
        assert 'UIStatic' in ledger, ledger


def test_generated_source_never_contains_vtable_stub_markers():
    """两类曾经产生空桩的签名输入都不得再出现合成 stub 标记。"""
    with tempfile.TemporaryDirectory() as td:
        for code in (CALL_A, CALL_B):
            out, _ = _run(code, td)
            for marker in _FORBIDDEN:
                assert marker not in out, (marker, out)
            assert 'pal3_vtbl_unk' not in out, out
        # CALL_B 的 offset-0 cast 同样保留 + 记账
        ledger = Path(os.path.join(td, 'vtable_failures.md')).read_text(
            encoding='utf-8')
        assert 'vftable_legacy' in ledger, ledger
        assert 'unresolved_vftable_call' in ledger, ledger


def test_unpreservable_named_chain_raises_with_context():
    """命名链 `X->__vftable->M` 不能原文保留 ⇒ 明确 raise（带站点/槽名）。"""
    with tempfile.TemporaryDirectory() as td:
        log = os.path.join(td, 'vtable_failures.md')
        try:
            stage3_run(CALL_NAMED, _Ctx(log, method_name='I'))
        except UnresolvedVtableCallError as exc:
            msg = str(exc)
        else:
            raise AssertionError(
                'UnresolvedVtableCallError was not raised for named chain')
        assert 'site=CCBUI::I' in msg, msg
        assert 'class=CCBUI' in msg, msg
        assert 'method=ZzUnresolvedVtblCall' in msg, msg
        assert 'call=v3->__vftable->ZzUnresolvedVtblCall(v3, 1)' in msg, msg
        assert not os.path.exists(log), (
            'raise path must not write a ledger row: %s' % log)


def test_unpreservable_nonzero_slot_raises_with_context():
    """`X->__vftable + N` 的 N 是槽下标 ⇒ 不可折成 void*+N ⇒ 明确 raise。"""
    with tempfile.TemporaryDirectory() as td:
        log = os.path.join(td, 'vtable_failures.md')
        try:
            stage3_run(CALL_OFFSET, _Ctx(log, method_name='H'))
        except UnresolvedVtableCallError as exc:
            msg = str(exc)
        else:
            raise AssertionError(
                'UnresolvedVtableCallError was not raised for offset form')
        assert 'site=CCBUI::H' in msg, msg
        assert 'cast_class=FakeCls' in msg, msg
        assert 'slot=4' in msg, msg
        assert 'signature=int (FakeCls *, int)' in msg, msg
        assert not os.path.exists(log), (
            'raise path must not write a ledger row: %s' % log)


def test_numeric_vtable_dispatch_raises_not_commented():
    """旧 `[VTBL_DISPATCH]` 匹配形态必须硬失败，不能注释删除语句。"""
    with tempfile.TemporaryDirectory() as td:
        log = os.path.join(td, 'vtable_failures.md')
        try:
            stage3_run(CALL_NUMERIC_DISPATCH, _Ctx(log, method_name='J'))
        except UnresolvedVtableCallError as exc:
            msg = str(exc)
        else:
            raise AssertionError(
                'UnresolvedVtableCallError was not raised for numeric dispatch')
        assert 'VTBL_DISPATCH' in msg, msg
        assert 'site=CCBUI::J' in msg, msg
        assert '->0)' in msg, msg
        assert '[VTBL_DISPATCH]' not in msg, msg
        assert not os.path.exists(log), (
            'raise path must not write a ledger row: %s' % log)


def test_comment_mentioning_numeric_dispatch_is_left_unchanged():
    """注释里提到 ->0) 不是活语句，保持原样、不触发误报。"""
    code = ("int CCBUI::K()\n{\n"
            "  // legacy note: obj->0) was a vtable dispatch\n"
            "  return 7;\n}\n")
    with tempfile.TemporaryDirectory() as td:
        out, _ = _run(code, td, method_name='K')
    assert '// legacy note: obj->0) was a vtable dispatch' in out, out
    assert 'return 7;' in out, out


def test_preserved_path_is_idempotent_in_ledger():
    """同一站点重复运行只记一行（幂等），且始终不产出 stub。"""
    with tempfile.TemporaryDirectory() as td:
        out1, log = _run(CALL_A, td)
        out2, _ = _run(CALL_A, td)
        assert not any(x in out1 for x in _FORBIDDEN), out1
        assert not any(x in out2 for x in _FORBIDDEN), out2
        ledger = Path(log).read_text(encoding='utf-8')
        assert ledger.count('unresolved_vftable_call') == 1, ledger


def test_generated_tree_has_no_vtable_stub_markers():
    """生成的 pal3/src 不得含任何合成 vtable 空桩标记（存在时扫描）。"""
    src_dir = PROJECT_ROOT / 'pal3' / 'src'
    if not src_dir.is_dir():
        return                       # 未生成的工作树不依赖生成物
    hits = []
    for p in sorted(src_dir.rglob('*')):
        if p.suffix not in ('.cpp', '.h'):
            continue
        text = p.read_text(encoding='utf-8', errors='replace')
        for marker in _FORBIDDEN:
            if marker in text:
                hits.append((str(p.relative_to(src_dir)), marker))
    assert not hits, hits[:20]


if __name__ == "__main__":
    tests = [v for k, v in sorted(globals().items()) if k.startswith("test_")]
    failed = 0
    for t in tests:
        try:
            t()
            print("  ✅ %s" % t.__name__)
        except AssertionError as e:
            print("  ❌ %s: %s" % (t.__name__, e))
            failed += 1
        except Exception as e:
            print("  ⚠️  %s: %s: %s" % (t.__name__, type(e).__name__, e))
            failed += 1
    print("\nResults: %d passed, %d failed" % (len(tests) - failed, failed))
    sys.exit(1 if failed else 0)
