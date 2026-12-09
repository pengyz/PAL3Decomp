"""#631 never_emitted_report 单测：四类判据 + 幂等 + --check 三类差异/退出码。"""
import json
import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..', 'tools'))
import unemitted_report as ur  # noqa: E402


def _row(sym, va, refs=1, insns=None, cls=None, method=None):
    return {'symbol': sym, 'bucket': 'never_emitted', 'body_va': va,
            'refs': refs, 'insns': insns or ['00400000: 55 push ebp'],
            'class': cls, 'method': method, 'kind': 'method', 'unit': 'x.cpp'}


DEC = {
    0x401000: ('A_00401000.json', 'A::m', 100),   # 有体
    0x402000: ('B_00402000.json', 'B::m', 100),   # 有体、无条目
}
IDA = {'A': {'methods': {'0x00401000': {'name': 'm'}}}, 'B': {'methods': {}}}
FUNCS = {}


def test_a_relocate():
    out = ur.classify([_row('?m@A@@QAEXXZ', '0x00401000', cls='A', method='m')],
                      DEC, IDA, FUNCS)
    assert out[0]['bucket'] == 'A_relocate'
    assert out[0]['ann_src'] == 'structs/A.json'


def test_b_body_no_entry():
    out = ur.classify([_row('?m@B@@QAEXXZ', '0x00402000', cls='B', method='m')],
                      DEC, IDA, FUNCS)
    assert out[0]['bucket'] == 'B_need_entry'


def test_c_bad_first_insn():
    out = ur.classify(
        [_row('?r@X@@QAEXXZ', '0x00403000',
              insns=['00403000: 1f pop ds'])], DEC, IDA, FUNCS)
    assert out[0]['bucket'] == 'C_no_body'


def test_d_same_va():
    rows = [_row('?u@X@@QAEXXZ', '0x00404000'), _row('?u@X@@QAEHN@Z', '0x00404000')]
    out = ur.classify(rows, DEC, IDA, FUNCS)
    assert all(x['bucket'] == 'D_icf' for x in out)
    assert len(out[0]['same_va_symbols']) == 2


def test_unknown_no_va():
    out = ur.classify([_row('?z@X@@QAEXXZ', None)], DEC, IDA, FUNCS)
    assert out[0]['bucket'] == 'unknown'


def test_diff_three_categories():
    old = [{'symbol': 'a', 'bucket': 'A_relocate'},
           {'symbol': 'b', 'bucket': 'B_need_entry'},
           {'symbol': 'c', 'bucket': 'C_no_body'}]
    new = [{'symbol': 'b', 'bucket': 'A_relocate'},
           {'symbol': 'c', 'bucket': 'C_no_body'},
           {'symbol': 'd', 'bucket': 'unknown'}]
    d = ur.diff_reports(old, new)
    assert d['added'] == ['d']
    assert d['removed'] == ['a']
    assert d['bucket_changed'] == ['b']


def _write_fixture(tmp):
    os.makedirs(os.path.join(tmp, 'decomp'), exist_ok=True)
    for va, (name, fn, n) in DEC.items():
        json.dump({'address': f'0x{va:08x}', 'name': fn,
                   'decompiled_c': 'x' * n},
                  open(os.path.join(tmp, 'decomp', name), 'w'))
    json.dump(IDA, open(os.path.join(tmp, 'ida.json'), 'w'))
    json.dump(FUNCS, open(os.path.join(tmp, 'functions.json'), 'w'))
    json.dump({'rows': [_row('?m@A@@QAEXXZ', '0x00401000', cls='A', method='m'),
                        _row('?m@B@@QAEXXZ', '0x00402000', cls='B', method='m')]},
              open(os.path.join(tmp, 'attr.json'), 'w'))


def _argv(tmp, out, check=None):
    a = ['--input', os.path.join(tmp, 'attr.json'),
         '--decomp-dir', os.path.join(tmp, 'decomp'),
         '--ida', os.path.join(tmp, 'ida.json'),
         '--functions', os.path.join(tmp, 'functions.json'),
         '--out', out, '--json']
    if check:
        a += ['--check', check]
    return a


def test_idempotent_bytes(tmp_path):
    tmp = str(tmp_path)
    _write_fixture(tmp)
    o1, o2 = os.path.join(tmp, 'r1.json'), os.path.join(tmp, 'r2.json')
    ur.main(_argv(tmp, o1))
    ur.main(_argv(tmp, o2))
    assert open(o1, 'rb').read() == open(o2, 'rb').read()


def test_check_exit_codes(tmp_path):
    tmp = str(tmp_path)
    _write_fixture(tmp)
    out = os.path.join(tmp, 'r.json')
    ur.main(_argv(tmp, out))
    assert ur.main(_argv(tmp, os.path.join(tmp, 'r2.json'), check=out)) == 0
    old = json.load(open(out))
    old['rows'][0]['bucket'] = 'D_icf'
    bad = os.path.join(tmp, 'old.json')
    json.dump(old, open(bad, 'w'))
    assert ur.main(_argv(tmp, os.path.join(tmp, 'r3.json'), check=bad)) == 2
