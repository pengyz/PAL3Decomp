#!/usr/bin/env python3
"""[link 门禁 2026-10-16] link_probe 纯函数单测（R15）+ 最小 smoke。

覆盖：
  ① parse_link_output：LNK2001/LNK2019（unresolved 归并）、LNK2005/LNK4006
     （duplicate 或 import-lib override）、LNK1120/杂行（by_code 计数）
  ② diff_census：棘轮判据
     - LNK2005/LNK1169 出现 ⇒ 硬回归（即使没有增长）
     - duplicate / lib_overrides 增长 ⇒ 硬回归
     - units_linked 未增而 unresolved 增长 ⇒ 硬回归
     - units_linked 增长期 unresolved 增长 ⇒ 仅 advisory
     - 改善/持平 ⇒ 无回归
  ③ run_link 不带 /FORCE，使用严格 import lib（原版 local+import 混合，ev_0439）
  ④ smoke：census 结构可写可读（round-trip）

不触 wine/链接器（纯函数面）——真跑链路见 `python pipeline/link_probe.py --check`。
"""
import json
import sys
from pathlib import Path
from unittest import mock

REPO = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(REPO))
sys.path.insert(0, str(REPO / 'pipeline'))

import link_probe as lp  # noqa: E402


LINK_OUT = """
x.obj : error LNK2001: unresolved external symbol "?Foo@@YAXXZ"
y.obj : error LNK2019: unresolved external symbol "?Bar@@YAXXZ" referenced in function "?Baz@@YAXXZ"
z.obj : error LNK2001: unresolved external symbol "?Bar@@YAXXZ"
a.obj : error LNK2005: "?Dup@@YAXXZ" already defined in b.obj
c.obj : fatal error LNK1120: 2 unresolved externals
noise line that should be ignored
"""

FORCE_OUT = """
gbengine.lib(gbengine.dll) : warning LNK4006: "public: __thiscall gbChain1DNode::gbChain1DNode(void)" (??0gbChain1DNode@@QAE@XZ) already defined in 23392639.obj; second definition ignored
gbengine.lib(gbengine.dll) : warning LNK4006: "public: virtual __thiscall gbChain1DNode::~gbChain1DNode(void)" (??1gbChain1DNode@@UAE@XZ) already defined in 23392639.obj; second definition ignored
LINK : warning LNK4088: image being generated due to /FORCE option; image may not run
"""


def test_parse_link_output_codes():
    by_code, unresolved, duplicates, lib_overrides = lp.parse_link_output(LINK_OUT)
    assert by_code['LNK2001'] == 2
    assert by_code['LNK2019'] == 1
    assert by_code['LNK2005'] == 1
    assert by_code['LNK1120'] == 1
    # Foo 1 站点 · Bar 跨 x/y 两 TU 归并为 1 符号 2 站点
    assert '?Foo@@YAXXZ' in unresolved
    assert len(unresolved['?Bar@@YAXXZ']) == 2
    assert len(duplicates) == 1
    assert not lib_overrides


def test_parse_link_output_duplicate_where():
    _, _, duplicates, _ = lp.parse_link_output(
        'a.obj : error LNK2005: "?Dup@@YAXXZ" already defined in b.obj')
    assert duplicates['?Dup@@YAXXZ'] == ['b.obj']


def test_parse_link_output_force_lnk4006_import_override():
    by_code, unresolved, duplicates, lib_overrides = lp.parse_link_output(FORCE_OUT)
    assert 'LNK4006' not in by_code
    assert not unresolved and not duplicates
    assert set(lib_overrides) == {
        '??0gbChain1DNode@@QAE@XZ', '??1gbChain1DNode@@UAE@XZ'}


def _census(units, unr, dup, ov=0, errors=None):
    return {'units_linked': units,
            'unresolved': {('s%d' % i): [] for i in range(unr)},
            'duplicates': {('d%d' % i): [] for i in range(dup)},
            'lib_overrides': {('o%d' % i): [] for i in range(ov)},
            'errors_by_code': errors or {}}


def test_diff_census_duplicate_growth_is_hard_regression():
    d = lp.diff_census(_census(10, 5, 1), _census(10, 5, 2))
    assert d['regressed'] and any('duplicate' in r for r in d['reasons'])


def test_diff_census_unhandled_lnk2005_lnk1169_fail_even_without_growth():
    d = lp.diff_census(_census(10, 0, 0), _census(10, 0, 0, errors={'LNK2005': 3, 'LNK1169': 1}))
    assert d['regressed']
    assert any('LNK2005' in r for r in d['reasons'])
    assert any('LNK1169' in r for r in d['reasons'])


def test_diff_census_lib_override_growth_is_hard_regression():
    d = lp.diff_census(_census(10, 0, 0, ov=2), _census(10, 0, 0, ov=3))
    assert d['regressed'] and any('import-lib overrides' in r for r in d['reasons'])


def test_diff_census_nonempty_lib_overrides_are_hard_even_when_flat():
    d = lp.diff_census(_census(10, 0, 0, ov=2), _census(10, 0, 0, ov=2))
    assert d['regressed']
    assert any('import-lib overrides' in r for r in d['reasons'])


def test_parse_strict_lnk2005_from_import_lib_remains_hard_error():
    text = ('gbengine.lib(gbengine.dll) : error LNK2005: '
            '"public: virtual __thiscall gbLightObj::~gbLightObj(void)" '
            '(??1gbLightObj@@UAE@XZ) already defined in a.obj\n'
            'LINK : fatal error LNK1169: one or more multiply defined symbols found\n')
    by_code, unresolved, duplicates, lib_overrides = lp.parse_link_output(text)
    assert by_code['LNK2005'] == 1 and by_code['LNK1169'] == 1
    assert '??1gbLightObj@@UAE@XZ' in lib_overrides
    cur = _census(10, 0, 0, errors=dict(by_code))
    cur['lib_overrides'] = lib_overrides
    hard = lp.hard_errors(cur)
    assert any('LNK2005' in r for r in hard)
    assert any('LNK1169' in r for r in hard)
    assert any('import-lib overrides' in r for r in hard)


def test_diff_census_unresolved_growth_without_unit_growth_is_regression():
    d = lp.diff_census(_census(10, 5, 0), _census(10, 7, 0))
    assert d['regressed'] and any('unresolved' in r for r in d['reasons'])


def test_diff_census_unresolved_growth_with_unit_growth_is_advisory_only():
    d = lp.diff_census(_census(10, 5, 0), _census(14, 9, 0))
    assert not d['regressed']
    assert d['advisory'] and not d['reasons']


def test_diff_census_improvement_or_flat_is_clean():
    assert not lp.diff_census(_census(10, 9, 2), _census(10, 5, 0))['regressed']
    assert not lp.diff_census(_census(10, 5, 1), _census(10, 5, 1))['regressed']


def test_run_link_never_uses_force_multiple(tmp_path):
    out = tmp_path / 'x.exe'
    strict = tmp_path / 'gbengine_strict.lib'
    strict.write_bytes(b'x')
    fake = mock.Mock(stdout='', stderr='')
    with mock.patch.object(lp, 'ensure_strict_implib', return_value=strict), \
            mock.patch.object(lp.subprocess, 'run', return_value=fake) as run:
        lp.run_link([Path('a.obj')], out)
    cmd = run.call_args[0][0]
    assert not any(a.startswith('/FORCE') for a in cmd)
    assert '/FORCE:MULTIPLE' not in cmd
    assert lp.pc.wpath(str(strict)) in cmd


def test_census_schema_roundtrip(tmp_path):
    p = tmp_path / 'link_census.json'
    summary = {'generated_at': '2026-10-16T00:00:00', 'units_linked': 3,
               'units_skipped': 0, 'skipped': [], 'errors_by_code': {'LNK2001': 2},
               'unresolved': {'?Foo@@YAXXZ': ['x.obj']}, 'duplicates': {},
               'lib_overrides': {}}
    p.write_text(json.dumps(summary, indent=1), encoding='utf-8')
    back = json.loads(p.read_text(encoding='utf-8'))
    assert back == summary
    assert not lp.diff_census(back, summary)['regressed']
