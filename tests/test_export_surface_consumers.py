"""#450 export 面事实消费：vptr 首写补写 + .rdata 常量读还原。"""
import importlib.util
import os
from pathlib import Path

import pytest
import sys

ROOT = Path(__file__).resolve().parents[1]


def _load():
    spec = importlib.util.spec_from_file_location(
        'collect450', ROOT / 'pipeline/gen/stages/collect.py')
    m = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(m)
    return m

sys.path.insert(0, str(ROOT / 'pipeline/gen'))
C = _load()
VPTR = '0x0056f510'
RDATA = '0x0056ad3c'


def _code(*lines):
    return '\n'.join(lines)


def test_vptr_injected_after_base_ctor_call():
    code = _code('void __thiscall K::K(K *this)', '{',
                 '  K *_this = this;',
                 '  Base::Base((Base *)_this);',
                 '  _this->x = 1;', '}')
    out = C._apply_export_surface_facts(code, {'data_refs': [VPTR]})
    ls = out.splitlines()
    i = next(k for k, l in enumerate(ls) if 'Base::Base' in l)
    assert '0x56F510UL' in ls[i + 1]
    assert '_this' in ls[i + 1]
    assert ls[i + 2].strip().startswith('_this->x')


def test_vptr_not_injected_without_ctor_call():
    code = _code('void f(char *this)', '{', '  this->x = 1;', '}')
    out = C._apply_export_surface_facts(code, {'data_refs': [VPTR]})
    assert '56F510' not in out


def test_vptr_not_injected_when_already_present():
    code = _code('void __thiscall K::K(K *this)', '{',
                 '  this->__vftable = &off_56F510;', '}')
    out = C._apply_export_surface_facts(code, {'data_refs': [VPTR]})
    assert out.count('56F510') == 1


def test_rdata_constant_declared_at_body_start_even_inside_if():
    code = _code('void __thiscall K::F(K *this)', '{',
                 '  if (x > 255.0)', '    g_f = 255.0;',
                 '  y = 1;', '}')
    out = C._apply_export_surface_facts(code, {'data_refs': [RDATA]})
    ls = out.splitlines()
    assert 'static double g_rdata_56ad3c = 255.0' in ls[2]
    # 赋值仍是单条语句（不再被挤成两条）
    assert any(l.strip() == 'g_f = *(float *)&g_rdata_56ad3c;' for l in ls)
    assert out.count('static double g_rdata_') == 1
    assert sum(1 for l in ls if l.strip() == 'g_f = *(float *)&g_rdata_56ad3c;') == 1


def test_rdata_degrades_with_multiple_refs():
    code = _code('void f(void)', '{', '  g_f = 12.0;', '}')
    out = C._apply_export_surface_facts(code, {'data_refs': [RDATA, '0x00550001']})
    assert out == code


def test_env_switch_disables(monkeypatch):
    code = _code('void f(void)', '{', '  g_f = 12.0;', '}')
    monkeypatch.setenv('PAL3_DISABLE_450_RDATA', '1')
    assert C._apply_export_surface_facts(code, {'data_refs': [RDATA]}) == code


def test_vptr_not_injected_into_destructor():
    code = _code('K::~K()', '{', '  K *_this = this;', '  _this->x = 1;', '}')
    out = C._apply_export_surface_facts(code, {'data_refs': [VPTR]})
    assert '56F510' not in out
