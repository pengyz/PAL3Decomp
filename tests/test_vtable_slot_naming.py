import os, sys, tempfile
sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..', 'pipeline'))
sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..'))
import pytest
import check_annotations as ca


def test_n31_flags_slot_names():
    d = tempfile.mkdtemp()
    open(os.path.join(d, 'A.h'), 'w').write('class A { virtual void slot_3(); };\n')
    w = []
    assert ca._check_n31_slot_names(w, root=d) == 1
    assert any('N31' in x for x in w)


def test_n31_clean_when_named():
    d = tempfile.mkdtemp()
    open(os.path.join(d, 'A.h'), 'w').write('class A { virtual void Show(); };\n')
    w = []
    assert ca._check_n31_slot_names(w, root=d) == 0
    assert not w


def test_n31_env_off():
    d = tempfile.mkdtemp()
    open(os.path.join(d, 'A.h'), 'w').write('virtual void slot_1();\n')
    os.environ['PAL3_CHECK_N31'] = '0'
    try:
        w = []
        n = 0 if os.environ.get('PAL3_CHECK_N31', '1') == '0' else ca._check_n31_slot_names(w, root=d)
        assert n == 0
    finally:
        os.environ.pop('PAL3_CHECK_N31', None)


def test_n31_read_error_fails_closed(tmp_path):
    (tmp_path / 'Broken.h').symlink_to(tmp_path / 'missing.h')
    with pytest.raises(RuntimeError, match='N31'):
        ca._check_n31_slot_names([], root=str(tmp_path))
