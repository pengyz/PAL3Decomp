"""#317：`.rdata` 前缀名全局的「类型判据先于段判据」回归测试。

`export_full.py` 依赖 IDA 模块，测试用占位模块注入后按文件路径加载，
只测纯函数 `_rdata_skip_verdict` 与导出分类规则。
"""
import importlib.util
import os
import sys
import types

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))


def _load_export_full():
    sys.path.insert(0, ROOT)
    class _Stub(object):
        def __init__(self, *a, **k):
            pass

        def __call__(self, *a, **k):
            return self

    def _stub_getattr(name):
        return _Stub
    for name in ('ida_auto', 'ida_funcs', 'ida_hexrays', 'ida_name', 'ida_typeinf',
                 'idautils', 'idc', 'ida_segment'):
        if name not in sys.modules:
            mod = types.ModuleType(name)
            mod.__getattr__ = _stub_getattr
            sys.modules[name] = mod
    pkg = types.ModuleType('pipeline.gen.annotation_view')
    pkg.iter_struct_files = lambda *a, **k: []
    pkg.iter_structs = lambda *a, **k: []
    pkg.load_struct = lambda *a, **k: {}
    sys.modules.setdefault('pipeline.gen.annotation_view', pkg)
    path = os.path.join(ROOT, 'pipeline', 'ida', 'export_full.py')
    spec = importlib.util.spec_from_file_location('export_full_317', path)
    m = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(m)
    return m


EXPORT = _load_export_full()


def test_non_char_array_kept():
    assert EXPORT._rdata_skip_verdict('dword_56B6F0', 'int[5]') == 'keep'
    assert EXPORT._rdata_skip_verdict('dword_573800', 'GUID') == 'skip'
    assert EXPORT._rdata_skip_verdict('unk_5D8DB8', 'tagRec[7]') == 'keep'


def test_scalars_and_strings_still_skipped():
    assert EXPORT._rdata_skip_verdict('dword_56B608', 'DWORD') == 'skip'
    assert EXPORT._rdata_skip_verdict('flt_56C000', 'float') == 'skip'
    assert EXPORT._rdata_skip_verdict('aUiText', 'char[8]') == 'skip'
    assert EXPORT._rdata_skip_verdict('dword_56B6F0', None) == 'skip'
    assert EXPORT._rdata_skip_verdict('dword_56B6F0', '') == 'skip'


def test_declared_type_export_kept():
    # keep 时导出器写回声明类型（模拟 _globals 条目），不再是 skip
    info = {'name': 'dword_56B6F0', 'type': 'skip', 'skip_reason': 'rdata:compiler_generated'}
    v = EXPORT._rdata_skip_verdict(info['name'], 'int[5]')
    if v == 'keep':
        info['type'] = 'int[5]'
        info.pop('skip_reason', None)
    assert info['type'] == 'int[5]'
    assert 'skip_reason' not in info
