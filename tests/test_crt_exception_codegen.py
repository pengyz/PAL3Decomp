"""CRT carrier transforms (2026-12-20).

Cover the two source-level equivalents that keep VC6-compatible code from
referencing external CRT helpers:

* ``NtCurrentTeb()->NtTib.ExceptionList`` -> inline fs:[0] helper
  (original CEffGrid::Create 0x4c98f0 uses ``mov eax,fs:0x0``);
* ``qmemcpy(dest, FormatException(...), size); _CxxThrowException(dest,
  &_TI1_AV_Exception__);`` -> real ``throw *(_Exception *)...;`` so the
  compiler emits ``__TI1?AV_Exception@@`` and no hand-written global.
"""
import os
import sys
import unittest

_ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), '..'))
sys.path.insert(0, _ROOT)
sys.path.insert(0, os.path.join(_ROOT, 'pipeline', 'gen'))
sys.path.insert(0, os.path.join(_ROOT, 'pipeline', 'gen', 'stages'))

from stages.stage3_cleanup import (  # noqa: E402
    fix_crt_exception_patterns,
    fix_nt_current_teb,
)


class TestCrtCarrierTransforms(unittest.TestCase):
    def test_nt_current_teb_becomes_inline_helper(self):
        code = 'ExceptionList = NtCurrentTeb()->NtTib.ExceptionList;\n'
        self.assertEqual(
            fix_nt_current_teb(code),
            'ExceptionList = pal3_GetExceptionList();\n',
        )
        self.assertIn('NtCurrentTeb()->', code)  # pure function

    def test_qmemcpy_throw_pair_becomes_real_throw(self):
        code = (
            '    qmemcpy(\n'
            '      pExceptionObject,\n'
            '      (((Logger *)&ArgList))->Logger::FormatException(&a, &b, 115),\n'
            '      sizeof(pExceptionObject));\n'
            '    _CxxThrowException(pExceptionObject, (_ThrowInfo *)&_TI1_AV_Exception__);\n'
        )
        out = fix_crt_exception_patterns(code)
        self.assertIn('    throw *(_Exception *)((((Logger *)&ArgList))->Logger::FormatException(&a, &b, 115));', out)
        self.assertNotIn('qmemcpy', out)
        self.assertNotIn('_CxxThrowException', out)
        self.assertNotIn('_TI1_AV_Exception__', out)

    def test_multiple_pairs_and_offset_dest(self):
        code = (
            'qmemcpy(&v19[24], f(1, g(2, 3)), 0x400u);\n'
            '_CxxThrowException(&v19[24], (_ThrowInfo *)&_TI1_AV_Exception__);\n'
            'qmemcpy(v19, TextureInfoFormatException(ArgList, "a,b", 552), sizeof(v19));\n'
            '_CxxThrowException(v19, (_ThrowInfo *)&_TI1_AV_Exception__);\n'
        )
        out = fix_crt_exception_patterns(code)
        self.assertEqual(
            out,
            'throw *(_Exception *)(f(1, g(2, 3)));\n'
            'throw *(_Exception *)(TextureInfoFormatException(ArgList, "a,b", 552));\n'
        )

    def test_unrelated_throw_call_is_untouched(self):
        code = '_CxxThrowException(buf, &otherInfo);\n'
        self.assertEqual(fix_crt_exception_patterns(code), code)

    def test_mismatched_dest_is_untouched(self):
        code = (
            'qmemcpy(a, f(), sizeof(a));\n'
            '_CxxThrowException(b, (_ThrowInfo *)&_TI1_AV_Exception__);\n'
        )
        self.assertEqual(fix_crt_exception_patterns(code), code)


if __name__ == '__main__':
    unittest.main()
