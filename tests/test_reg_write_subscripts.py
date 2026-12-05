import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..', 'pipeline', 'gen'))
sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..', 'pipeline'))

from pipeline.gen.stages.stage5_fixup import fix_reg_write_and_literal_subscripts as f


def test_reg_write_basic():
    assert f('reg_EDI[2] = _ET1;').strip() == '((_DWORD *)reg_EDI)[2] = _ET1;'


def test_reg_write_no_space():
    assert f('reg_EAX[1]=_ET1;').strip() == '((_DWORD *)reg_EAX)[1] =_ET1;'


def test_reg_write_not_member_chain():
    src = 'x->reg_EAX[1] = 0;'
    assert f(src) == src


def test_literal_base_read_and_compare():
    assert f('v6 = 0x3[v2] - 1;').strip() == 'v6 = ((_DWORD *)0x3)[v2] - 1;'
    assert f('if ( 0x3[v2] == 1 )').strip() == 'if ( ((_DWORD *)0x3)[v2] == 1 )'


def test_literal_base_not_nonliteral_array():
    src = 'v6 = v2[v2];'
    assert f(src) == src
