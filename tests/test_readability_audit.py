#!/usr/bin/env python3
"""Readability audit tests: lexer stripping, metric counting, baseline gate."""
import json
import sys
from pathlib import Path

import pytest

REPO = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(REPO / 'tools'))

import readability_audit as ra  # noqa: E402


def _write(root, rel, text):
    p = root / rel
    p.parent.mkdir(parents=True, exist_ok=True)
    p.write_text(text, encoding='utf-8')


def _count(code):
    return {m.name: len(m.pattern.findall(ra.active_code(code))) for m in ra.METRICS}


def test_comments_literals_and_preprocessor_are_ignored():
    code = r'''
/* param_1 _gap_000 sub_1234 (int) */
// nVal v1 qmemcpy(
#define MACRO(param_1) ((char *)param_1 + 0x10)
int f(int nVal)
{
    const char *s = "param_2 _tail_008 (int *) + 0x20 sub_ABCD";
    char c = '\'';
    return nVal + 0x8; /* (int) v2 */
}
'''
    counts = _count(code)
    assert counts['auto_parameters'] == 2  # nVal declaration + use
    assert counts['placeholder_fields'] == 0
    assert counts['placeholder_functions'] == 0
    assert counts['pointer_casts'] == 0  # macro line and comment/string ignored
    assert counts['scalar_casts'] == 0
    assert counts['hex_additions'] == 1
    assert counts['qmemcpy_calls'] == 0
    assert counts['auto_locals'] == 0


def test_all_metrics_counted_on_synthetic_source(tmp_path):
    _write(tmp_path, 'A.h', '''class A {
public:
    char _gap_000[4];
    _BYTE *m_ptr_4;
    int f(int param_1, int nVal);
};
''')
    _write(tmp_path, 'A.cpp', '''#include "A.h"
int A::f(int param_1, int nVal)
{
  int v2;
  int a3;
  char *p = (char *)this;
  int x = (int)((char *)this + 0x10);
  qmemcpy(p, "abc", 3);
  sub_1234();
  return param_1 + nVal + x;
}
''')
    report = ra.scan(tmp_path)
    m = report['metrics']
    # param_1: header decl(1) + cpp decl(1) + return use(1) = 3
    # nVal:     header decl(1) + cpp decl(1) + return use(1) = 3
    assert m['auto_parameters'] == 6, m
    assert m['auto_locals'] == 2, m       # v2, a3
    assert m['placeholder_fields'] == 2, m
    assert m['placeholder_functions'] == 1, m
    assert m['hex_additions'] == 1, m
    assert m['pointer_casts'] == 2, m     # (char *) twice
    assert m['scalar_casts'] == 1, m      # (int)
    assert m['qmemcpy_calls'] == 1, m


def test_parenthesized_identifiers_are_not_casts(tmp_path):
    _write(tmp_path, 'a.cpp', 'int f(int x) { return (x) + (foo); }\n')
    m = _count((tmp_path / 'a.cpp').read_text())
    assert m['pointer_casts'] == 0
    assert m['scalar_casts'] == 0


def test_baseline_update_and_check_passes_then_catches_regression(tmp_path):
    root = tmp_path / 'src'
    _write(root, 'a.cpp', 'int f(int param_1) { return param_1; }\n')
    baseline = tmp_path / 'baseline.json'
    rc = ra.run_cli(['--root', str(root), '--baseline', str(baseline), '--update-baseline'])
    assert rc == 0
    assert baseline.exists()
    data = json.loads(baseline.read_text())
    assert data['schema_version'] == ra.SCHEMA_VERSION
    assert data['metrics']['auto_parameters'] == 2

    # no change passes
    assert ra.run_cli(['--root', str(root), '--baseline', str(baseline), '--check']) == 0

    # renaming a parameter to a semantic name improves, does not regress
    _write(root, 'a.cpp', 'int f(int nCount) { return nCount; }\n')
    assert ra.run_cli(['--root', str(root), '--baseline', str(baseline), '--check']) == 0

    # a new placeholder marker regresses: gate must fail
    _write(root, 'a.cpp', 'int f(int param_1) { int v9; return param_1; }\n')
    assert ra.run_cli(['--root', str(root), '--baseline', str(baseline), '--check']) == 1


def test_check_without_baseline_fails_cleanly(tmp_path):
    root = tmp_path / 'src'
    _write(root, 'a.cpp', 'int f() { return 0; }\n')
    rc = ra.run_cli([
        '--root', str(root), '--baseline', str(tmp_path / 'missing.json'), '--check'
    ])
    assert rc == 2


def test_missing_metric_in_baseline_fails(tmp_path, capsys):
    root = tmp_path / 'src'
    _write(root, 'a.cpp', 'int f() { return 0; }\n')
    baseline = tmp_path / 'baseline.json'
    assert ra.run_cli(['--root', str(root), '--baseline', str(baseline), '--update-baseline']) == 0
    data = json.loads(baseline.read_text())
    del data['metrics']['auto_locals']
    baseline.write_text(json.dumps(data))
    assert ra.run_cli(['--root', str(root), '--baseline', str(baseline), '--check']) == 1
    assert 'missing metrics' in capsys.readouterr().err


def test_baseline_is_portable_and_json_out(tmp_path):
    root = tmp_path / 'src'
    _write(root, 'a.cpp', 'int f(int x) { return x; }\n')
    baseline = tmp_path / 'baseline.json'
    out = tmp_path / 'report.json'
    assert ra.run_cli([
        '--root', str(root), '--baseline', str(baseline),
        '--update-baseline', '--json-out', str(out), '--top', '1'
    ]) == 0
    data = json.loads(baseline.read_text())
    assert data['root'] == root.name  # not an absolute checkout-specific path
    report = json.loads(out.read_text())
    assert report['files']['cpp'] == 1
    assert 'per_file' in report


def test_check_and_update_are_mutually_exclusive(tmp_path):
    with pytest.raises(SystemExit) as exc:
        ra.run_cli(['--check', '--update-baseline'])
    assert exc.value.code == 2


def test_casts_ignore_prototypes_sizeof_and_member_pointers(tmp_path):
    _write(tmp_path, 'a.cpp', r'''
int f(int);
typedef void (*Fn)(char *);
void g(void *p)
{
    unsigned long n = (unsigned long)p;
    int x = (int)n;
    int sz = sizeof(char *);
    char *q = (char *)p;
}
''')
    m = _count((tmp_path / 'a.cpp').read_text())
    # (int) in `f(int)` / `g(void)` and (char *) in sizeof/typedef are not casts
    assert m['scalar_casts'] == 2, m   # (unsigned long), (int)
    assert m['pointer_casts'] == 1, m  # (char *)p only


def test_asm_blocks_are_not_hex_additions_or_casts(tmp_path):
    _write(tmp_path, 'a.cpp', r'''
int f(void *p)
{
    __asm {
        fld g_nCBStageFlags+0x18
        fadd [esp+0x2C+nVal]
        mov eax, [esi+0x10]
    }
    _asm mov eax, [edi+0x8];
    return (int)*(char *)p + 0x1;
}
''')
    m = _count((tmp_path / 'a.cpp').read_text())
    assert m['hex_additions'] == 1, m
    assert m['pointer_casts'] == 1, m


def test_pseudo_address_names_and_ida_auto_globals(tmp_path):
    _write(tmp_path, 'a.cpp', r'''
extern int dword_17A89C8;
extern unsigned char byte_5B0DA4;
extern char stru_56B364;
struct S { int m_nTodo_12F8; int m_nState_4968; };
int sink;
''')
    m = _count((tmp_path / 'a.cpp').read_text())
    assert m['ida_auto_globals'] == 3, m
    assert m['placeholder_fields'] == 2, m


def test_win32_typedef_and_named_casts(tmp_path):
    _write(tmp_path, 'a.cpp', r'''
int f(HWND h, int x, void *p)
{
    HWND a = (HWND)h;
    long b = (LPARAM)x;
    int c = (enum LIGHT_TYPE)2;
    char *q = static_cast<char *>(p);
    return a != 0 || b != 0 || c != 0 || q != 0;
}
''')
    m = _count((tmp_path / 'a.cpp').read_text())
    assert m['scalar_casts'] == 3, m   # HWND, LPARAM, enum
    assert m['cpp_casts'] == 1, m
    assert m['pointer_casts'] == 0, m  # named cast counted separately


def test_scope_gate_rejects_empty_root_and_deleted_files(tmp_path):
    root = tmp_path / 'src'
    _write(root, 'a.cpp', 'int f(int param_1) { return param_1; }\n')
    _write(root, 'b.cpp', 'int g(void) { return 2; }\n')
    baseline = tmp_path / 'baseline.json'
    assert ra.run_cli(['--root', str(root), '--baseline', str(baseline), '--update-baseline']) == 0

    empty = tmp_path / 'empty'
    empty.mkdir()
    assert ra.run_cli(['--root', str(empty), '--baseline', str(baseline), '--check']) == 1
    # empty tree is always rejected; scope waiver cannot bless an empty scan
    assert ra.run_cli([
        '--root', str(empty), '--baseline', str(baseline), '--check',
        '--allow-scope-change'
    ]) == 1

    (root / 'b.cpp').unlink()
    assert ra.run_cli(['--root', str(root), '--baseline', str(baseline), '--check']) == 1
    assert ra.run_cli([
        '--root', str(root), '--baseline', str(baseline), '--check',
        '--allow-scope-change'
    ]) == 0


def test_update_baseline_requires_explicit_regression_acceptance(tmp_path, capsys):
    root = tmp_path / 'src'
    _write(root, 'a.cpp', 'int f(int x) { return x; }\n')
    baseline = tmp_path / 'baseline.json'
    assert ra.run_cli(['--root', str(root), '--baseline', str(baseline), '--update-baseline']) == 0
    before = baseline.read_text()

    _write(root, 'a.cpp', 'int f(int param_1) { int v9; return param_1; }\n')
    assert ra.run_cli(['--root', str(root), '--baseline', str(baseline), '--update-baseline']) == 1
    assert baseline.read_text() == before
    assert 'refusing to update baseline' in capsys.readouterr().err

    assert ra.run_cli([
        '--root', str(root), '--baseline', str(baseline), '--update-baseline',
        '--accept-regression'
    ]) == 0
    data = json.loads(baseline.read_text())
    assert data['metrics']['auto_parameters'] == 2


def test_baseline_records_source_files_and_unique_counts(tmp_path):
    root = tmp_path / 'src'
    _write(root, 'a.cpp', 'int f(int param_1, int param_2) { return param_1; }\n')
    baseline = tmp_path / 'baseline.json'
    assert ra.run_cli(['--root', str(root), '--baseline', str(baseline), '--update-baseline']) == 0
    data = json.loads(baseline.read_text())
    assert data['schema_version'] == 2
    assert data['source_files'] == ['a.cpp']
    assert data['unique']['auto_parameters'] == 2


def test_empty_tree_update_rejected_even_with_waiver(tmp_path, capsys):
    empty = tmp_path / 'empty'
    empty.mkdir()
    baseline = tmp_path / 'baseline.json'
    assert ra.run_cli([
        '--root', str(empty), '--baseline', str(baseline), '--update-baseline',
        '--allow-scope-change'
    ]) == 1
    assert not baseline.exists()
    assert 'refusing to write a baseline' in capsys.readouterr().err


def test_root_mismatch_and_line_shrink_boundary(tmp_path):
    root_a = tmp_path / 'a' / 'src'
    root_b = tmp_path / 'b' / 'src'
    _write(root_a, 'a.cpp', 'int f(void) { return 1; }\n')
    _write(root_b, 'a.cpp', 'int f(void) { return 1; }\n')
    baseline = tmp_path / 'baseline.json'
    assert ra.run_cli(['--root', str(root_a), '--baseline', str(baseline), '--update-baseline']) == 0
    # both roots are outside PROJECT_ROOT and _portable_root would use basename 'src';
    # force differing recorded roots to exercise the mismatch gate
    data = json.loads(baseline.read_text())
    data['root'] = 'other/src'
    baseline.write_text(json.dumps(data))
    assert ra.run_cli(['--root', str(root_b), '--baseline', str(baseline), '--check']) == 1

    base = {
        'root': 'src', 'source_files': ['a.cpp'], 'code_lines': 100,
        'files': {'cpp': 1, 'h': 0},
    }
    report = {
        'root': '/definitely/outside/src', 'files': {'cpp': 1, 'h': 0},
        'source_files': ['a.cpp'], 'code_lines': 95,
    }
    assert ra.scope_errors(report, base) == []
    report['code_lines'] = 89
    assert any('shrunk >10%' in e for e in ra.scope_errors(report, base))


def test_repository_baseline_is_schema_v2_and_default_check_passes():
    baseline = REPO / 'data/status/readability_baseline.json'
    data = json.loads(baseline.read_text())
    assert data['schema_version'] == 2
    assert len(data['metrics']) == len(ra.METRICS) == 10
    assert data['source_files']
    assert data['files']['cpp'] > 0
    assert ra.run_cli(['--baseline', str(baseline), '--check']) == 0
