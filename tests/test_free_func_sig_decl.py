"""自由函数 decl 合成分类器（data.free_sig_decl）单元测试。

背景（T1 病灶实证 2026-10-28）：原内联判据仅认 __thiscall/__cdecl/__stdcall，
__fastcall 静默落空档 ⇒ Destroy__ovl_03 无声明 ⇒ 10 单元 C2065；
且签名形若把名字放在 cc 与 `(` 之间（`int __thiscall Destroy(int nMode)`）
正则不匹配 ⇒ 同样静默丢弃（NullCallback 机制的真身）。
__fastcall 是唯一 ABI 等价的自由形（ecx 传 this；MSVC6 禁自由 __thiscall）。

运行: python3 tests/test_free_func_sig_decl.py
"""
import sys
from pathlib import Path

PROJECT_ROOT = Path(__file__).resolve().parents[1]
for p in ("pipeline/gen/stages", "pipeline/gen", "pipeline", "."):
    sys.path.insert(0, str(PROJECT_ROOT / p))

try:
    from data import free_sig_decl, free_thiscall_fastcall_compatible
except ImportError:
    from pipeline.gen.data import free_sig_decl  # noqa: E402


def test_fastcall_free_decl_emitted_with_cc():
    # ABI 等价载体：fastcall int 参走 ecx = 原 thiscall 的 this 入口
    assert free_sig_decl('Destroy__ovl_03', 'void __fastcall(int self)') \
        == 'void __fastcall Destroy__ovl_03(int self)'


def test_cdecl_drops_cc_and_empty_params_become_void():
    assert free_sig_decl('crt_sub_00540070', 'int __cdecl()') \
        == 'int crt_sub_00540070(void)'


def test_thiscall_compatible_subset_uses_fastcall_abi_carrier():
    # 受控 __fastcall：this→ECX；无栈参数 ⇒ 与 thiscall ABI 等价（ev_0485 + probe）
    assert free_sig_decl('f', 'void __thiscall(this)') == 'void __fastcall f(_this)'


def test_free_thiscall_fastcall_only_when_abi_equivalent():
    """MSVC6 C4234 实测（ev_0485）→ 受控 __fastcall 仅限 this 后无整型/指针参数。

    this 后仅 float/double 或无栈参数时：fastcall 的 ECX=this、float/double 走栈，
    与 thiscall 等价；若含第二整型/指针参，fastcall 会改走 EDX，必须退回 cdecl。
    绝不发射自由 __thiscall（MSVC6 拒绝/忽略），也不伪装 dummy class。
    """
    cases = [
        ('f', 'void __thiscall(this)', 'void __fastcall f(_this)'),
        ('f', 'void __thiscall(int a1, double fVal)', 'void __fastcall f(int a1, double fVal)'),
        ('f', 'void __thiscall(int a1, float fA, double fB)', 'void __fastcall f(int a1, float fA, double fB)'),
        ('f', 'int __thiscall(int a1, int nMode2)', 'int f(int a1, int nMode2)'),
        ('f', 'int __thiscall(int a1, float fA, int nMode2)', 'int f(int a1, float fA, int nMode2)'),
        ('f', 'int __thiscall(int a1, float *p)', 'int f(int a1, float *p)'),
        ('f', 'int __thiscall(int a1, ...)', 'int f(int a1, ...)'),
    ]
    for name, sig, expected in cases:
        decl = free_sig_decl(name, sig)
        assert decl == expected
        assert '__thiscall' not in decl
    for sig in ('void __thiscall(int a1, double fVal)', 'void __thiscall(int a1, float fA, double fB)'):
        assert free_thiscall_fastcall_compatible(sig)
    for sig in ('int __thiscall(int a1, int nMode2)', 'int __thiscall(int a1, float *p)',
                'int __thiscall(int a1, float fA, int nMode2)'):
        assert not free_thiscall_fastcall_compatible(sig)


def test_stdcall_keeps_cc():
    assert free_sig_decl('g', 'void __stdcall(int a)') == 'void __stdcall g(int a)'


def test_named_sig_between_cc_and_paren_accepted():
    # decomp 渲染名字夹 cc 与 ( 间（T1 二诊：line428 _dd 源即此形）⇒ 同样产 decl
    assert free_sig_decl('Destroy__ovl_03', 'void __fastcall Destroy__ovl_03(int self)') \
        == 'void __fastcall Destroy__ovl_03(int self)'
    assert free_sig_decl('Destroy__ovl_03', 'int __thiscall Destroy(int nMode)') \
        == 'int __fastcall Destroy__ovl_03(int nMode)'


def test_plain_free_sig_falls_back_to_cdecl():
    # 既有无-cc 兜底（2026-11-18，data.py:32-37）：'void(int)' 形按 cdecl 合成声明，
    # 不再返回 None；旧断言是 2026-10-28 初版行为，已过时（本测试更新仅为对齐现状）。
    assert free_sig_decl('h', 'void(int)') == 'void h(int)'


def test_stage1_definition_uses_fastcall_for_compatible_free_this():
    """stage1 不能只剥 CC：兼容子集定义侧必须与声明侧同为 __fastcall（否则 C2373）。"""
    import stage1_structural as s1
    from stages.transform import make_context
    code = ('void *__thiscall InitSentinelRecord12(void *this)\n{\n  return this;\n}\n')
    out = s1.run(code, make_context('', 'InitSentinelRecord12',
                                    sig='void *__thiscall(void *this)', is_free=True))
    assert 'void *__fastcall InitSentinelRecord12(void *_this)' in out
    assert '__thiscall' not in out
    # 第二整型参不兼容：定义必须退回 cdecl（不能 fastcall 把 int 移入 EDX）
    code2 = ('int __thiscall f(int this, int x)\n{\n  return x;\n}\n')
    out2 = s1.run(code2, make_context('', 'f', sig='int __thiscall(int this, int x)', is_free=True))
    assert 'int f(int _this, int x)' in out2
    assert '__fastcall' not in out2


def test_regex_fallback_keeps_fastcall_for_compatible_free_thiscall():
    """InitUIListBox/j_Method_4D70B0 走 _regex_fallback；定义不能把 fastcall 剥成 cdecl。"""
    from types import SimpleNamespace
    from stages.stage1_structural import _regex_fallback
    ctx = SimpleNamespace(
        cls_name="", method_name="InitUIListBox", sig="void __thiscall(int a1)",
        is_ctor=False, is_dtor=False, is_free_function=True,
    )
    code = "void __thiscall InitUIListBox(int x)\n{\n}\n"
    out = _regex_fallback(code, ctx)
    assert "__fastcall InitUIListBox(" in out, out
    assert "__thiscall" not in out
