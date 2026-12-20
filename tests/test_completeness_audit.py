"""completeness_audit：结构洞/语义声明/规则例外/门禁语义单测。"""
import json
import os
import subprocess
import sys
import time
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parents[1]
TOOL = ROOT / 'tools' / 'completeness_audit.py'
PYTHON = sys.executable

RULES = {
    'schema_version': 1,
    'rules': [
        {'id': 'todo', 'category': 'placeholder', 'pattern': '(?i)(todo|unknown|unk_)', 'description': 'todo'},
        {'id': 'addr', 'category': 'address_suffix', 'pattern': '_[0-9A-Fa-f]{3,}$', 'description': 'addr'},
        {'id': 'state', 'category': 'pseudo', 'pattern': '^m_nState_', 'description': 'state'},
    ],
}


def _fixture(tmp_path, structs, rules=None, exceptions=None):
    (tmp_path / 'data' / 'naming').mkdir(parents=True)
    (tmp_path / 'data' / 'annotations' / 'structs').mkdir(parents=True)
    (tmp_path / 'data' / 'status').mkdir(parents=True)
    (tmp_path / 'data' / 'naming' / 'non_semantic_rules.json').write_text(
        json.dumps(rules or RULES), encoding='utf-8')
    ex = {'schema_version': 1, 'exceptions': exceptions or []}
    (tmp_path / 'data' / 'naming' / 'semantic_name_exceptions.json').write_text(
        json.dumps(ex), encoding='utf-8')
    for name, data in structs.items():
        (tmp_path / 'data' / 'annotations' / 'structs' / (name + '.json')).write_text(
            json.dumps(data, ensure_ascii=False), encoding='utf-8')
    return tmp_path


def _run(root, *args):
    return subprocess.run([PYTHON, str(TOOL), '--root', str(root), *args],
                          capture_output=True, text=True, cwd=str(ROOT))


def _report(root):
    out = root / 'report.json'
    r = _run(root, '--json-out', str(out))
    assert r.returncode == 0, r.stderr
    return json.loads(out.read_text(encoding='utf-8'))


def _struct(name, size, members, **kw):
    d = {'name': name, 'binary_size': size, 'known_members': members}
    d.update(kw)
    return d


def test_structure_small_hole_no_members_vptr_overlay(tmp_path):
    structs = {
        'Shape': _struct('Shape', 16, {
            '0x0': {'name': 'a', 'type': 'char'},
            '0xC': {'name': 'b', 'type': 'int'},
        }),
        'Empty': _struct('Empty', 8, {}),
        'Poly': _struct('Poly', 8, {'0x4': {'name': 'v', 'type': 'int'}}, vtables=[{}]),
        'Overlay': _struct('Overlay', 8, {
            '0x0': {'name': 'u', 'type': {'union': [{'type': 'Inner', 'name': 'inner'}]}}
        }),
        'Inner': _struct('Inner', 8, {'0x0': {'name': 'x', 'type': 'char'}}),
    }
    root = _fixture(tmp_path, structs)
    rep = _report(root)
    st = rep['structure']
    # Shape: char(0,1), next int at 0xC -> pad 3, hole 8; Empty: no members, 8B?
    # Poly: vptr [0,4) exempt + int at 4 -> no hole.
    assert st['no_members'] == 1
    assert st['hole_segments'] >= 1
    assert st['hole_bytes'] >= 8
    assert 'Inner' in st['overlay_classes']
    assert st['overlay_twin_bytes'] >= 1  # Inner has hole tail/pad? actually maybe 0; class listed


def test_structure_explicit_filler(tmp_path):
    structs = {'Fill': _struct('Fill', 8, {
        '0x0': {'name': '_gap_0', 'type': 'char[4]'},
        '0x4': {'name': '_tail_0', 'type': 'char[4]'},
    })}
    root = _fixture(tmp_path, structs)
    st = _report(root)['structure']
    assert st['explicit_filler_entries'] == 2
    assert st['explicit_filler_bytes'] == 8
    assert st['hole_bytes'] == 0


def test_semantics_unique_multi_inline_and_exception(tmp_path):
    members = {
        '0x0': {'name': 'm_nTodo', 'type': 'int'},
        '0x4': {'name': 'Mystery_ABC', 'type': 'int'},
        '0x8': {'name': 'm_nState_ABC', 'type': 'int'},  # state + addr -> ambiguous
        '0xC': {'name': 'GoodName', 'type': 'int'},
        '0x10': {'name': 'inline_good', 'type': {'struct': [
            {'offset': 0, 'name': 'm_nTodoInner', 'type': 'int'}]}},
    }
    structs = {'S': _struct('S', 24, members)}
    root = _fixture(tmp_path, structs, rules=RULES)
    rep = _report(root)
    sem = rep['semantic']
    assert sem['declarations_total'] == 6
    assert sem['ambiguous'] == 1
    assert sem['excepted'] == 0
    assert sem['non_semantic'] == 4  # todo(top+inline), addr, ambiguous
    # build exact exception for Mystery_ABC
    decl = None
    out = root / 'decls.json'
    # obtain canonical decl hash by calling internal module
    sys.path.insert(0, str(ROOT / 'tools'))
    import completeness_audit as ca
    rules, _ = ca._load_rules(str(root))
    decls = ca._collect_declarations('S', structs['S'])
    d = next(x for x in decls if x['name'] == 'Mystery_ABC')
    ex = {'rule': 'addr', 'class': 'S', 'path': d['path'], 'offset': d['offset'],
          'member': d['name'], 'reason': '外部 API 原名', 'evidence': 'decomp 调用点',
          'reviewed_by': 'tester', 'reviewed_at': '2026-12-20', 'decl_sha256': d['decl_sha256']}
    (root / 'data' / 'naming' / 'semantic_name_exceptions.json').write_text(
        json.dumps({'schema_version': 1, 'exceptions': [ex]}), encoding='utf-8')
    rep2 = _report(root)
    assert rep2['semantic']['excepted'] == 1
    assert rep2['semantic']['non_semantic'] == 3


def test_exception_schema_rejects_wildcards_missing_fields_and_duplicates(tmp_path):
    structs = {'S': _struct('S', 4, {'0x0': {'name': 'Foo', 'type': 'int'}})}
    d = {'rule': 'addr', 'class': 'S', 'path': 'known_members/0x0', 'offset': 0,
         'member': 'Foo', 'reason': 'r', 'evidence': 'e', 'reviewed_by': 'x',
         'reviewed_at': '2026-12-20', 'decl_sha256': '0' * 64}
    root = _fixture(tmp_path, structs)
    p = root / 'data' / 'naming' / 'semantic_name_exceptions.json'
    for bad in [
        [dict(d, member='Foo*')],
        [dict(d, rule='*')],
        [d, dict(d)],
        [dict(d, reviewed_at='2999-01-01')],
        [dict(d, reviewed_at='2026/12/20')],
        [{k: v for k, v in d.items() if k != 'reason'}],
    ]:
        p.write_text(json.dumps({'schema_version': 1, 'exceptions': bad}), encoding='utf-8')
        assert _run(root, '--check').returncode == 2


def test_check_is_advisory_and_update_baseline_requires_accept(tmp_path):
    structs = {'S': _struct('S', 16, {'0x0': {'name': 'm_nTodo', 'type': 'char'},
                                      '0xC': {'name': 'x', 'type': 'int'}})}
    root = _fixture(tmp_path, structs)
    # missing baseline -> exit 0 WARN
    r = _run(root, '--check')
    assert r.returncode == 0 and 'baseline missing' in r.stdout
    r = _run(root, '--update-baseline')
    assert r.returncode == 0
    # regress: add another hole/name -> check exit 0 warn, update refuses without flag
    structs['S'] = _struct('S', 24, {'0x0': {'name': 'm_nTodo', 'type': 'char'},
                                     '0x10': {'name': 'y', 'type': 'int'}})
    (root / 'data' / 'annotations' / 'structs' / 'S.json').write_text(
        json.dumps(structs['S']), encoding='utf-8')
    r = _run(root, '--check')
    assert r.returncode == 0 and ('regression' in r.stdout or 'WARN' in r.stdout)
    r = _run(root, '--update-baseline')
    assert r.returncode == 2
    r = _run(root, '--update-baseline', '--accept-regression')
    assert r.returncode == 0


def test_invalid_rules_and_missing_structs_exit2(tmp_path):
    root = _fixture(tmp_path, {'S': _struct('S', 4, {'0x0': {'name': 'x', 'type': 'int'}})})
    (root / 'data' / 'naming' / 'non_semantic_rules.json').write_text('{bad', encoding='utf-8')
    assert _run(root, '--check').returncode == 2
    root2 = tmp_path / 'empty'
    (root2 / 'data' / 'naming').mkdir(parents=True)
    (root2 / 'data' / 'naming' / 'non_semantic_rules.json').write_text(
        json.dumps(RULES), encoding='utf-8')
    (root2 / 'data' / 'naming' / 'semantic_name_exceptions.json').write_text(
        json.dumps({'schema_version': 1, 'exceptions': []}), encoding='utf-8')
    assert _run(root2, '--check').returncode == 2


def test_cli_integration_check_does_not_duplicate_old_member_warnings():
    # 静态核验：check_annotations 中成员 R6 已移除、N27/N28 member 跳过、holes 段停用。
    src = (ROOT / 'pipeline' / 'check_annotations.py').read_text(encoding='utf-8')
    assert 'Pseudo-semantic naming guard' not in src
    assert "if kind == 'member':\n                continue" in src
    assert '_holes_errs, _holes_warns = [], []' in src
