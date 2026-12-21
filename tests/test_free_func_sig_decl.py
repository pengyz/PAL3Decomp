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
for p in ("pipeline/gen", "pipeline", "."):
    sys.path.insert(0, str(PROJECT_ROOT / p))

try:
    from data import free_sig_decl
except ImportError:
    from pipeline.gen.data import free_sig_decl  # noqa: E402


def test_fastcall_free_decl_emitted_with_cc():
    # ABI 等价载体：fastcall int 参走 ecx = 原 thiscall 的 this 入口
    assert free_sig_decl('Destroy__ovl_03', 'void __fastcall(int self)') \
        == 'void __fastcall Destroy__ovl_03(int self)'


def test_cdecl_drops_cc_and_empty_params_become_void():
    assert free_sig_decl('crt_sub_00540070', 'int __cdecl()') \
        == 'int crt_sub_00540070(void)'


def test_thiscall_drops_cc_and_renames_this():
    assert free_sig_decl('f', 'void __thiscall(this)') == 'void f(_this)'


def test_free_thiscall_is_downgraded_to_cdecl_never_emitted():
    """MSVC6 C4234 实测回归锁（ev_0485, docs/audit/2026-12-21-free-helper-thiscall-msvc6-probe.md）。

    MSVC6 12.00.8168 对自由函数和自由 fnptr typedef 的 __thiscall 报 error C4234
    （/W0,/W1,/W4,/w 均 exit 2）；#pragma warning(disable:4234)（ida_defs.h:301 同款）
    下虽 exit 0，但 __thiscall 被静默忽略、按 cdecl 发射（与 __cdecl 同体）。
    因此 free_sig_decl 必须继续把自由函数 __thiscall 降为 cdecl，禁止改发
    __thiscall，也禁止用 dummy class/typedef 伪装 thiscall ABI。
    """
    cases = [
        ('f', 'void __thiscall(this)', 'void f(_this)'),
        ('f', 'void __thiscall(int a1, double fVal)', 'void f(int a1, double fVal)'),
        ('f', 'int __thiscall Destroy(int nMode)', 'int f(int nMode)'),
    ]
    for name, sig, expected in cases:
        decl = free_sig_decl(name, sig)
        assert decl == expected
        assert '__thiscall' not in decl


def test_stdcall_keeps_cc():
    assert free_sig_decl('g', 'void __stdcall(int a)') == 'void __stdcall g(int a)'


def test_named_sig_between_cc_and_paren_accepted():
    # decomp 渲染名字夹 cc 与 ( 间（T1 二诊：line428 _dd 源即此形）⇒ 同样产 decl
    assert free_sig_decl('Destroy__ovl_03', 'void __fastcall Destroy__ovl_03(int self)') \
        == 'void __fastcall Destroy__ovl_03(int self)'
    assert free_sig_decl('Destroy__ovl_03', 'int __thiscall Destroy(int nMode)') \
        == 'int Destroy__ovl_03(int nMode)'


def test_plain_free_sig_falls_back_to_cdecl():
    # 既有无-cc 兜底（2026-11-18，data.py:32-37）：'void(int)' 形按 cdecl 合成声明，
    # 不再返回 None；旧断言是 2026-10-28 初版行为，已过时（本测试更新仅为对齐现状）。
    assert free_sig_decl('h', 'void(int)') == 'void h(int)'
