"""#235: 注解 flags 含 noinline ⇒ 定义体发射内联抑制 pragma（数据驱动，不认名字/地址）。"""
import sys as _sys
from pathlib import Path as _Path
_sys.path.insert(0, str(_Path(__file__).resolve().parents[1]))
_sys.path.insert(0, str(_Path(__file__).resolve().parents[1] / 'pipeline' / 'gen'))
_sys.path.insert(0, str(_Path(__file__).resolve().parents[1] / 'pipeline' / 'gen' / 'stages'))

from stages.transform import make_context, run_transforms  # noqa: E402

CODE = """void C::Reset()
{
  this->m_x = 1;
}"""


def _run(flags):
    ctx = make_context('C', 'Reset', 'void __thiscall(C *)', flags=flags)
    return run_transforms(CODE, ctx)


def test_noinline_flag_wraps_definition():
    out = _run(['noinline'])
    assert '#pragma inline_depth(0)' in out
    assert '#pragma auto_inline(off)' in out
    assert out.index('#pragma auto_inline(off)') < out.index('void C::Reset()')
    assert '#pragma auto_inline(on)' in out


def test_without_flag_byte_identical():
    assert _run([]) == CODE
    assert _run(None) == CODE


def test_flag_does_not_touch_free_function_path():
    ctx = make_context('', 'freefun', sig='void __cdecl(void)', is_free=True, flags=['noinline'])
    out = run_transforms('void freefun(void)\n{\n  return;\n}', ctx)
    assert '#pragma auto_inline(off)' in out


if __name__ == '__main__':
    test_noinline_flag_wraps_definition()
    test_without_flag_byte_identical()
    test_flag_does_not_touch_free_function_path()
    print('ok')
