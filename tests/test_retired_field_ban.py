"""[#254] 退役字段门禁：schema 无残留 + scan_retired_fields 负向断言。"""
import json
import os
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, ROOT)
from pipeline.check_annotations import scan_retired_fields  # noqa: E402

SCHEMA = os.path.join(ROOT, 'data', 'annotations', 'annotation_schema.json')


def test_schema_has_no_retired_tokens():
    raw = open(SCHEMA, encoding='utf-8').read()
    for tok in ('declaration_only', 'signature', '"sig"'):
        assert tok not in raw, tok


def test_scan_flags_declaration_only_outside_methods():
    hard, warn = scan_retired_fields({'methods': {}, 'notes': {'declaration_only': True}})
    assert hard, 'declaration_only 应被硬拦'


def test_scan_methods_path_skipped_for_hard():
    hard, _ = scan_retired_fields({'methods': {'0x401000': {'declaration_only': True}}})
    assert not hard, 'methods 层重复上报由 banned 循环负责'


def test_scan_counts_signature_and_sig_warn():
    _, warn = scan_retired_fields({'known_methods': {'a': {'signature': 'int ()', 'sig': 'x'}}})
    assert warn['signature'] == 1 and warn['sig'] == 1


def test_new_declaration_only_in_methods_is_rejected_by_gate_text():
    # 门禁真实跑代价高；用规则级断言：KNOWN_DECL 之外的 methods 条目会报硬错（代码常量存在）
    src = open(os.path.join(ROOT, 'pipeline', 'check_annotations.py'), encoding='utf-8').read()
    assert '退役字段 declaration_only 存在(禁止新增)' in src
    assert "'GRPinput', '0x00402bd0'" in src


if __name__ == '__main__':
    for name, fn in list(globals().items()):
        if name.startswith('test_') and callable(fn):
            fn()
            print('ok', name)


def test_gate_rejects_new_declaration_only_in_methods():
    import tempfile
    import pipeline.check_annotations as ca
    root = tempfile.mkdtemp()
    os.makedirs(os.path.join(root, 'data', 'annotations', 'structs'))
    with open(SCHEMA, encoding='utf-8') as f:
        schema = json.load(f)
    with open(os.path.join(root, 'data', 'annotations', 'annotation_schema.json'), 'w') as f:
        json.dump(schema, f)
    with open(os.path.join(root, 'data', 'annotations', 'structs', 'Evil.json'), 'w') as f:
        json.dump({'name': 'Evil', 'binary_size': 8,
                   'methods': {'0x00401111': {'name': 'F', 'declaration_only': True}}}, f)
    with open(os.path.join(root, 'data', 'annotations', 'functions.json'), 'w') as f:
        json.dump({}, f)
    old = ca._PROJECT_ROOT
    try:
        ca._PROJECT_ROOT = root
        errs, warns = [], []
        ca._run_n16_schema_gate(errs, warns)
    finally:
        ca._PROJECT_ROOT = old
    hits = [e for e in errs if 'declaration_only' in e]
    assert hits and '禁止新增' in hits[0], hits
