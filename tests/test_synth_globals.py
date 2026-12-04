import sys, pathlib
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[1] / 'pipeline' / 'ida'))
from synth_globals import _synth_global_entries


def test_keeps_synthesized_with_type():
    ann = {'0x0058366c': {'name': 'aWd003', 'type': 'char[5]', 'synthesize': True}}
    assert _synth_global_entries(ann) == [('0x0058366c', 0x58366c, 'aWd003', 'char[5]')]


def test_skips_non_synth_and_skip_types():
    ann = {
        '0x1': {'name': 'x', 'type': 'int'},                      # 无 synthesize
        '0x2': {'name': 'y', 'type': 'skip', 'synthesize': True},  # skip 型
        '0x3': {'name': 'z', 'type': 'char[3]', 'synthesize': True},
    }
    out = _synth_global_entries(ann)
    assert [o[2] for o in out] == ['z']
