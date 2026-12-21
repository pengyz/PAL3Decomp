import os, sys, tempfile
sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..'))
sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..', 'pipeline'))
import pytest
import check_annotations as ca


def _mk(files):
    d = tempfile.mkdtemp()
    for n, t in files.items():
        open(os.path.join(d, n), 'w').write(t)
    return d


def test_n32_flags_decl_without_def():
    d = _mk({'A.h': 'class A {\n virtual void Foo();\n};\n'})
    w = []
    assert ca._check_n32_virtual_no_def(w, src_root=d) == 1


def test_n32_ok_with_def():
    d = _mk({'A.h': 'class A {\n virtual void Foo();\n};\n', 'A.cpp': 'void A::Foo() {}\n'})
    w = []
    assert ca._check_n32_virtual_no_def(w, src_root=d) == 0


def test_n32_pure_virtual_not_counted():
    d = _mk({'A.h': 'class A {\n virtual void Foo() = 0;\n};\n'})
    w = []
    assert ca._check_n32_virtual_no_def(w, src_root=d) == 0


def test_n32_read_error_fails_closed(tmp_path):
    (tmp_path / 'Broken.cpp').symlink_to(tmp_path / 'missing.cpp')
    with pytest.raises(RuntimeError, match='N32'):
        ca._check_n32_virtual_no_def([], src_root=str(tmp_path))
