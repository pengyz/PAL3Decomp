# -*- coding: utf-8 -*-
"""[#519] PMF 与整数比较 / _this 与整数比较：位面统一。

只改比较表达式：PMF 侧走 _PmfToInt(&Cls::Method)，整数侧 (unsigned long)；
不碰赋值、不碰实参、不按函数名/地址特例。
"""
import os
import sys

_ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
for p in (os.path.join(_ROOT, 'pipeline', 'gen', 'stages'),
          os.path.join(_ROOT, 'pipeline', 'gen'),
          os.path.join(_ROOT, 'pipeline')):
    sys.path.insert(0, p)
os.environ.setdefault('PROJECT_ROOT', _ROOT)

from stage5_fixup import _fix_line_pmf_int_cast  # noqa: E402


class _Store:
    method_sigs = {'CCBSystem::CheckBattleEnd': {}}


class _Ctx:
    store = _Store()


def _fix(line):
    return _fix_line_pmf_int_cast(line, {}, _Ctx())


def test_pmf_equal_int_lhs():
    out = _fix('  if ( a2 == CCBSystem::CheckBattleEnd')
    assert '(unsigned long)(a2) == _PmfToInt(&CCBSystem::CheckBattleEnd)' in out


def test_pmf_bang():
    out = _fix('    && (!CCBSystem::CheckBattleEnd || !nVal)')
    assert '!_PmfToInt(&CCBSystem::CheckBattleEnd)' in out


def test_this_ptr_compare_int():
    out = _fix('  if ( x || (int **)v1[1][1] != (unsigned long)v1 )')
    assert '(unsigned long)v1[1][1] != (unsigned long)v1' in out
    out2 = _fix('    if ( *(int **)(p) != (unsigned long)result )')
    assert '(unsigned long)(*(int **)(p)) != (unsigned long)result' in out2


def test_unknown_method_not_transformed():
    out = _fix('  if ( a2 == gbBinkVideo::Init )')
    assert out == '  if ( a2 == gbBinkVideo::Init )'


def test_assignment_not_touched():
    line = '  *((_DWORD *)v10 + 38) = a2;'
    assert _fix(line) == line
