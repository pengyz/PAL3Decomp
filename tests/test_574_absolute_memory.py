"""#574 绝对地址伪名规则：MEMORY[addr]=v / _E68(x)。"""
import os, sys
sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..', 'pipeline', 'gen'))
from stages import stage5_fixup


def _run(code):
    os.environ['PAL3_ENABLE_574_ABS'] = '1'
    try:
        return stage5_fixup._fix_574_absolute_memory(code, None)
    finally:
        os.environ.pop('PAL3_ENABLE_574_ABS', None)


def test_memory_store():
    out = _run('    MEMORY[0x44] = v3;')
    assert out.strip() == '*(_DWORD *)(0x44) = v3;'


def test_abs_call():
    assert '((void (__cdecl *)(void *))0xE68)(this);' in _run('_E68(this);')


def test_off_identity():
    code = 'MEMORY[0x44] = v3; _E68(this);'
    assert stage5_fixup._fix_574_absolute_memory(code, None) == code
