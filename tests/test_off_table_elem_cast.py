#!/usr/bin/env python3
"""stage5 fresh-IDB `off_XXXX[0]` void* table element -> char* LHS cast (#650)."""
import importlib.util, os, sys
from pathlib import Path
REPO = Path(os.environ.get('PAL3_REPO', str(Path(__file__).resolve().parent.parent)))
S5_FILE = os.environ.get('S5_FILE', str(REPO / 'pipeline' / 'gen' / 'stages' / 'stage5_fixup.py'))
sys.path.insert(0, str(REPO)); sys.path.insert(0, str(REPO / 'pipeline')); sys.path.insert(0, str(REPO / 'pipeline' / 'gen'))
_spec = importlib.util.spec_from_file_location('stage5_off_table_test', S5_FILE)
s5 = importlib.util.module_from_spec(_spec); _spec.loader.exec_module(s5)

def test_char_ptr_lhs_gets_cast():
    line = '      v55 = off_5B9DF0[0];'
    out = s5._fix_line_off_table_elem_assign(line, {'v55': {'kind': 'ptr', 'base': 'char', 'stars': 1}}, None)
    assert out == '      v55 = (char *)off_5B9DF0[0];'

def test_non_char_lhs_untouched():
    line = '      v55 = off_5B9DF0[0];'
    assert s5._fix_line_off_table_elem_assign(line, {'v55': {'kind': 'ptr', 'base': 'int', 'stars': 1}}, None) == line
