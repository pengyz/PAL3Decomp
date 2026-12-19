#!/usr/bin/env python3
"""stage5 gbLightObj::LIGHT_TYPE enum-spelling normalization (fresh-IDB C2011)."""
import importlib.util
import os
import sys
from pathlib import Path

REPO = Path(os.environ.get('PAL3_REPO', str(Path(__file__).resolve().parent.parent)))
S5_FILE = os.environ.get('S5_FILE', str(REPO / 'pipeline' / 'gen' / 'stages' / 'stage5_fixup.py'))
sys.path.insert(0, str(REPO))
sys.path.insert(0, str(REPO / 'pipeline'))
sys.path.insert(0, str(REPO / 'pipeline' / 'gen'))

_spec = importlib.util.spec_from_file_location('stage5_light_type_test', S5_FILE)
s5 = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(s5)


def test_qualified_enum_normalized():
    src = 'gbLightObj::Init((gbLightObj *)v2, (enum gbLightObj::LIGHT_TYPE)0);'
    out = s5.fix_gb_light_type_qualified(src)
    assert '(enum LIGHT_TYPE)0' in out
    assert 'gbLightObj::gbLightObj' not in out


def test_unrelated_untouched():
    src = 'gbLightObj::Init(v2, 0);'
    assert s5.fix_gb_light_type_qualified(src) == src
