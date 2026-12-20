"""#722 退役：不再为 nullsub_N 合成空体定义（fail-closed）。"""
from __future__ import annotations

import os
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
for p in (ROOT / 'pipeline', ROOT / 'pipeline/gen', ROOT / 'pipeline/gen/stages'):
    if str(p) not in sys.path:
        sys.path.insert(0, str(p))
import emit_cpp  # noqa: E402


def setup_function(_fn):
    os.environ.pop('PAL3_DISABLE_NULLSUB_STRIP', None)


def test_no_nullsub_stub_synthesis_state_or_emitter():
    assert not hasattr(emit_cpp, '_nullsub_stubs')
    src = Path(emit_cpp.__file__).read_text(encoding='utf-8')
    assert 'Nullsub stubs (compiler-generated empty bodies)' not in src
    assert 'void __cdecl %s(...) {}' not in src


def test_leftover_nullsub_ref_is_declared_but_never_defined():
    # 关掉调用剥离，模拟残留引用；应只出现外部声明（链接期 LNK2001），不得有空体定义。
    os.environ['PAL3_DISABLE_NULLSUB_STRIP'] = '1'
    try:
        f = {
            'name': 'LossNullsubProbe',
            'addr': '0x401000',
            'sig': 'void __cdecl LossNullsubProbe(int a)',
            'code': 'void __cdecl LossNullsubProbe(int a)\n{\n  nullsub_99(a);\n}\n',
        }
        out = emit_cpp.generate_free_funcs_cpp([f])
        assert 'void __cdecl nullsub_99(...);' in out
        assert 'void __cdecl nullsub_99(...) {}' not in out
        assert 'nullsub_99(a);' in out  # 剥离关闭时引用保留，交给链接器 fail-closed
    finally:
        os.environ.pop('PAL3_DISABLE_NULLSUB_STRIP', None)
