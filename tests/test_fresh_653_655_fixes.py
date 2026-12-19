#!/usr/bin/env python3
"""stage5 fresh-IDB body-type fixes (#653/#654/#655)."""
import importlib.util
import os
import sys
from pathlib import Path

REPO = Path(os.environ.get('PAL3_REPO', str(Path(__file__).resolve().parent.parent)))
S5_FILE = os.environ.get('S5_FILE', str(REPO / 'pipeline' / 'gen' / 'stages' / 'stage5_fixup.py'))
sys.path.insert(0, str(REPO))
sys.path.insert(0, str(REPO / 'pipeline'))
sys.path.insert(0, str(REPO / 'pipeline' / 'gen'))

_spec = importlib.util.spec_from_file_location('stage5_fresh_653_test', S5_FILE)
s5 = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(s5)


def test_alias_cast_uses_policy():
    src = 'sub_43E120((std::ios_base *)this->m_StuffList);'
    out = s5.fix_pseudo_type_alias_casts(src)
    assert '(UIWnd *)this->m_StuffList' in out
    assert 'std::ios_base' not in out


def test_alias_keeps_this_member_untouched():
    src = 'x = (std::ios_base *)&this->x; y = (stdiobuf *)p;'
    out = s5.fix_pseudo_type_alias_casts(src)
    assert 'x = (UIWnd *)&this->x;' in out
    assert 'y = (UIWnd *)p;' in out


def test_bare_this_float_coerce_only():
    out = s5.fix_bare_this_float_bitcast('m_bvisible = *(float *)&this;')
    assert out == 'm_bvisible = _pal3_coerce_f32(this);'
    keep = 'p = *(float *)&this->m_x;'
    assert s5.fix_bare_this_float_bitcast(keep) == keep
    keep2 = 'p = *(float *)&this[3];'
    assert s5.fix_bare_this_float_bitcast(keep2) == keep2


def test_gbcolorquad_member_cast():
    src = '(gbColorQuad *)(&this->m_btnPar[0].m_color), (int *)&this->m_btnPar[0].m_color'
    out = s5.fix_gbcolorquad_member_arg_cast(src)
    assert out == '(gbColorQuad *)(&this->m_btnPar[0].m_color), (gbColorQuad *)&this->m_btnPar[0].m_color'


def test_gbcolorquad_fix_survives_639_order():
    """639 adds (int *)&this-> after 653-655 if ordered wrongly (observed live)."""
    line = ("  (*(void (**)(int *, char *, gbColorQuad *, LineupUI *, char *, int, float))"
            "(v33 + 28))( this->stp_Effect.m_aSlots, g_nKeyCodeBound, "
            "&this->m_btnPar[0].m_color, this, strcpy((char *)v43, \"Lr[\"), 1, "
            "_pal3_coerce_f32(LODWORD(v31)));\n")
    out = s5._fix_639_cleanup(line)
    out = s5.fix_gbcolorquad_member_arg_cast(out)
    assert '(gbColorQuad *)&this->m_btnPar[0].m_color' in out
