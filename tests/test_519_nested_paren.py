"""#519 形2：LHS 指针比较的 EXPR 括号嵌套（#752 扩任意嵌套）。"""
from __future__ import annotations

import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
for p in (ROOT / 'pipeline', ROOT / 'pipeline/gen', ROOT / 'pipeline/gen/stages'):
    if str(p) not in sys.path:
        sys.path.insert(0, str(p))
import stage5_fixup  # noqa: E402


def test_lhs_three_level_paren_is_cast():
    line = '  if ( *(int **)(*(_DWORD *)((UIWnd *)this) + 8) != (unsigned long)result )'
    out = stage5_fixup._fix_line_this_compare_bits(line, None)
    assert out == ('  if ( (unsigned long)(*(int **)(*(_DWORD *)((UIWnd *)this) + 8)) '
                   '!= (unsigned long)result )')


def test_lhs_two_level_paren_keeps_old_shape():
    line = '  if ( *(int **)(a) != (unsigned long)x )'
    out = stage5_fixup._fix_line_this_compare_bits(line, None)
    assert out == '  if ( (unsigned long)(*(int **)(a)) != (unsigned long)x )'
