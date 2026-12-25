"""vtable 转换的签名兼容 guard 测试（fail-closed）。"""
import sys
from pathlib import Path

_REPO = Path(__file__).resolve().parents[1]
for _p in (str(_REPO), str(_REPO / 'pipeline' / 'gen'), str(_REPO / 'pipeline' / 'gen' / 'stages')):
    if _p not in sys.path:
        sys.path.insert(0, _p)

from pipeline.gen.stages import stage3_cleanup as s3


def test_signature_integer_and_const_pointer_ok():
    d = {'params': 'UIPushButton *, int, int *, UIWnd *, char *, int'}
    sig = {'params': [
        {'type': 'int'}, {'type': 'void *'}, {'type': 'UIWnd *'},
        {'type': 'const char *'}, {'type': 'char'},
    ]}
    assert s3._vtable_signature_compatible(d, sig)


def test_signature_pointer_vs_integer_mismatch():
    d = {'params': 'UIWnd *, int, char *, int'}
    sig = {'params': [{'type': 'int'}, {'type': 'unsigned int'}, {'type': 'int'}]}
    assert not s3._vtable_signature_compatible(d, sig)


def test_signature_pointer_base_mismatch():
    d = {'params': 'UIWnd *, int, int *, UIWnd *'}
    sig = {'params': [{'type': 'int'}, {'type': 'tagRECT *'}, {'type': 'UIWnd *'}]}
    assert not s3._vtable_signature_compatible(d, sig)


def test_signature_arg_count_mismatch():
    d = {'params': 'UI3DModelNode *, int'}
    sig = {'params': []}
    assert not s3._vtable_signature_compatible(d, sig)


def test_signature_return_void_vs_int_mismatch():
    d = {'ret': 'char', 'params': 'CEffObj *'}
    sig = {'return': 'void', 'params': []}
    assert not s3._vtable_signature_compatible(d, sig)


def test_signature_return_void_both_ok():
    d = {'ret': 'void', 'params': 'CEffObj *'}
    sig = {'return': 'void', 'params': []}
    assert s3._vtable_signature_compatible(d, sig)
