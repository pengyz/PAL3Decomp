import sys, pathlib
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[1] / 'tools'))
from asm_diff import align_disasm


def _i(m, ops):
    return (0, m, ops, 1)


def test_identical_sequences_all_equal():
    A = [_i('push', 'esi'), _i('mov', 'esi,ecx'), _i('ret', '0')]
    pairs = align_disasm(A, list(A))
    assert all(p['tag'] == '=' for p in pairs)


def test_opcode_change_is_squiggle_with_class():
    A = [_i('push', 'esi'), _i('jle', '@ADDR')]
    B = [_i('push', 'esi'), _i('jg', '@ADDR')]
    pairs = align_disasm(A, B)
    assert [p['tag'] for p in pairs].count('~') == 1
    assert pairs[-1]['cls'] is not None


def test_insertion_marks_greater_side():
    A = [_i('push', 'esi'), _i('ret', '0')]
    B = [_i('push', 'esi'), _i('mov', 'eax,1'), _i('ret', '0')]
    pairs = align_disasm(A, B)
    assert any(p['tag'] == '>' for p in pairs)   # B 侧独有
