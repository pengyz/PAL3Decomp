import sys
sys.path.insert(0, 'pipeline/gen/stages')
sys.path.insert(0, 'pipeline/gen')
import stage5_fixup as sf


class _AV:
    def __init__(self, info):
        self.info = info
    def struct_by_class(self, cls):
        return self.info


def test_static_vfptr_addr_rewrites_dispatch_and_skips_comments(monkeypatch):
    info = {'vtables': [{'addr': '0x1'}], 'known_members': {'0x0': {'name': 'm_vptr'}}}
    monkeypatch.setattr(sf, '_annotation_view', lambda: _AV(info))
    code = ('void f() {\n'
            '  (*(void (**)(int))(*(_DWORD *)&this->m_vptr + 24))(1);\n'
            '  // &this->m_vptr in comment\n'
            '  const char *s = "&this->m_vptr";\n'
            '}\n')
    out = sf._fix_static_vfptr_addr(code, 'Cls')
    assert '*(_DWORD *)this + 24' in out
    assert '// &this->m_vptr in comment' in out
    assert '"&this->m_vptr"' in out


def test_static_vfptr_addr_no_vtables_untouched(monkeypatch):
    info = {'vtables': [], 'known_members': {'0x0': {'name': 'm_vptr'}}}
    monkeypatch.setattr(sf, '_annotation_view', lambda: _AV(info))
    code = 'x = &this->m_vptr;'
    assert sf._fix_static_vfptr_addr(code, 'Cls') == code


def test_static_vfptr_addr_skips_array_member(monkeypatch):
    info = {'vtables': [{'addr': '0x1'}],
            'known_members': {'0x0': {'name': '_tail_000', 'type': 'char[32]'}}}
    monkeypatch.setattr(sf, '_annotation_view', lambda: _AV(info))
    code = 'x = &this->_tail_000[28];'
    assert sf._fix_static_vfptr_addr(code, 'Cls') == code


def test_static_vfptr_addr_parenthesized(monkeypatch):
    info = {'vtables': [{'addr': '0x1'}], 'known_members': {'0x0': {'name': 'id'}}}
    monkeypatch.setattr(sf, '_annotation_view', lambda: _AV(info))
    code = '(*(void (**)(void))(*(unsigned long *)&(this->id)))();'
    out = sf._fix_static_vfptr_addr(code, 'Cls')
    assert '*(unsigned long *)this' in out
    assert '&(' not in out


def test_virtual_pmf_dispatch_rewrite(monkeypatch):
    info = {'vtables': [{'addr': '0x1'}], 'bases': None}
    monkeypatch.setattr(sf, '_annotation_view', lambda: _AV(info))
    code = ('(*(void (**)(CUtil *, int, int, _DWORD))(*(_DWORD *)this + 24))'
            '((CUtil *)(this), (int)(1000), (int)(1), (_DWORD)(0));')
    out = sf._fix_virtual_pmf_dispatch(code, 'CUtil')
    assert '((CUtil *)(this))->*' in out
    assert 'CUtil::**' in out
    assert '(int)(1000), (int)(1), (_DWORD)(0)' in out
    assert '(CUtil *)(this),' not in out


def test_virtual_pmf_dispatch_non_this_untouched(monkeypatch):
    info = {'vtables': [{'addr': '0x1'}], 'bases': None}
    monkeypatch.setattr(sf, '_annotation_view', lambda: _AV(info))
    code = ('(*(void (**)(CUtil *, int))(*(_DWORD *)v3 + 24))(v3, 1);')
    assert sf._fix_virtual_pmf_dispatch(code, 'CUtil') == code


def test_virtual_pmf_dispatch_multiple_inheritance_untouched(monkeypatch):
    info = {'vtables': [], 'bases': [{'name': 'UIFrameWnd', 'offset': 0},
                                     {'name': 'PalScriptWaitObj', 'offset': 72}]}
    monkeypatch.setattr(sf, '_annotation_view', lambda: _AV(info))
    code = ('(*(void (**)(ChoseCompose *, int))(*(_DWORD *)this + 24))'
            '((ChoseCompose *)(this), 1);')
    assert sf._fix_virtual_pmf_dispatch(code, 'ChoseCompose') == code


def test_virtual_pmf_dispatch_ignores_comments_and_preserves_strings(monkeypatch):
    info = {'vtables': [{'addr': '0x1'}], 'bases': None}
    monkeypatch.setattr(sf, '_annotation_view', lambda: _AV(info))
    code = ('// (*(void (**)(CUtil *, int))(*(_DWORD *)this + 24))((CUtil *)(this), 1);\n'
            'const char *s = "(*(void (**)(CUtil *, int))(*(_DWORD *)this + 24))((CUtil *)(this), 1);";\n'
            'f((*(void (**)(CUtil *, const char *))(*(_DWORD *)this + 24))((CUtil *)(this), "a,b"));\n')
    out = sf._fix_virtual_pmf_dispatch(code, 'CUtil')
    assert '// (*(void (**)(CUtil *, int))' in out
    assert 'const char *s = "(*(void (**)(CUtil *, int))' in out
    assert '((CUtil *)(this))->*' in out
    assert '"a,b"' in out


class _AVByClass:
    def __init__(self, m):
        self.m = m
    def struct_by_class(self, cls):
        return self.m.get(cls)


def test_virtual_pmf_dispatch_transitive_multiple_inheritance_untouched(monkeypatch):
    info = {'classes': {
        'D': {'bases': [{'name': 'M', 'offset': 0}]},
        'M': {'bases': [{'name': 'A', 'offset': 0}, {'name': 'B', 'offset': 0}]},
    }}
    monkeypatch.setattr(sf, '_annotation_view', lambda: _AVByClass(info['classes']))
    code = ('(*(void (**)(D *, int))(*(_DWORD *)this + 24))'
            '((D *)(this), 1);')
    assert sf._fix_virtual_pmf_dispatch(code, 'D') == code


def test_virtual_pmf_dispatch_nonzero_base_offset_untouched(monkeypatch):
    classes = {'D': {'bases': [{'name': 'B', 'offset': 4}]}, 'B': {'bases': None}}
    monkeypatch.setattr(sf, '_annotation_view', lambda: _AVByClass(classes))
    code = ('(*(void (**)(D *, int))(*(_DWORD *)this + 24))'
            '((D *)(this), 1);')
    assert sf._fix_virtual_pmf_dispatch(code, 'D') == code


def test_virtual_pmf_dispatch_non_vtable_expr_untouched(monkeypatch):
    classes = {'C': {'bases': None}}
    monkeypatch.setattr(sf, '_annotation_view', lambda: _AVByClass(classes))
    code = ('(*(void (**)(C *, int))(pfn))((C *)(this), 1);')
    assert sf._fix_virtual_pmf_dispatch(code, 'C') == code


def test_virtual_pmf_dispatch_offset0_vptr_member_rewritten(monkeypatch):
    info = {'bases': None, 'known_members': {'0x0': {'name': 'm_snaph'}}}
    monkeypatch.setattr(sf, '_annotation_view', lambda: _AV(info))
    code = ('(*(int (**)(PAL3 *, int))(this->m_snaph + 24))'
            '((PAL3 *)(this), 1);')
    out = sf._fix_virtual_pmf_dispatch(code, 'PAL3')
    assert '((PAL3 *)(this))->*' in out
    assert 'this->m_snaph + 24' in out


def test_virtual_pmf_dispatch_arbitrary_callback_untouched(monkeypatch):
    info = {'bases': None, 'known_members': {'0x0': {'name': 'm_snaph'}}}
    monkeypatch.setattr(sf, '_annotation_view', lambda: _AV(info))
    code = '(*(void (**)(C *, int))(*(pfn) + 24))((C *)(this), 1);'
    assert sf._fix_virtual_pmf_dispatch(code, 'C') == code


def test_virtual_pmf_dispatch_local_receiver_rewritten(monkeypatch):
    classes = {'CUtil': {'bases': None}, 'CScreenMode': {'bases': None}}
    monkeypatch.setattr(sf, '_annotation_view', lambda: _AVByClass(classes))
    code = ('(*(void (**)(CScreenMode *, int, _DWORD, _DWORD))'
            '(*(_DWORD *)((UIWnd *)m_pScreenMode) + 24))'
            '((CScreenMode *)(m_pScreenMode), (int)(1000), (_DWORD)(0), (_DWORD)(0));')
    out = sf._fix_virtual_pmf_dispatch(code, 'CUtil')
    assert '((CScreenMode *)(m_pScreenMode))->*' in out
    assert 'CScreenMode::**' in out
    assert '(_DWORD)(0)' in out


def test_virtual_pmf_dispatch_local_receiver_requires_receiver_in_expr(monkeypatch):
    classes = {'CUtil': {'bases': None}, 'CScreenMode': {'bases': None}}
    monkeypatch.setattr(sf, '_annotation_view', lambda: _AVByClass(classes))
    code = ('(*(void (**)(CScreenMode *, int))'
            '(*(_DWORD *)((UIWnd *)m_pOther) + 24))'
            '((CScreenMode *)(m_pScreenMode), 1);')
    assert sf._fix_virtual_pmf_dispatch(code, 'CUtil') == code


def test_virtual_pmf_dispatch_local_receiver_missing_annotation_untouched(monkeypatch):
    classes = {'CUtil': {'bases': None}}
    monkeypatch.setattr(sf, '_annotation_view', lambda: _AVByClass(classes))
    code = ('(*(void (**)(Unknown *, int))(*(_DWORD *)v + 24))'
            '((Unknown *)(v), 1);')
    assert sf._fix_virtual_pmf_dispatch(code, 'CUtil') == code


def test_virtual_pmf_dispatch_local_receiver_multi_inheritance_untouched(monkeypatch):
    classes = {'CUtil': {'bases': None},
               'CScreenMode': {'bases': [{'name': 'A', 'offset': 0},
                                         {'name': 'B', 'offset': 8}]},
               'A': {'bases': None}, 'B': {'bases': None}}
    monkeypatch.setattr(sf, '_annotation_view', lambda: _AVByClass(classes))
    code = ('(*(void (**)(CScreenMode *, int))'
            '(*(_DWORD *)((UIWnd *)m_pScreenMode) + 24))'
            '((CScreenMode *)(m_pScreenMode), 1);')
    assert sf._fix_virtual_pmf_dispatch(code, 'CUtil') == code


def test_virtual_pmf_dispatch_double_pointer_receiver_untouched(monkeypatch):
    classes = {'C': {'bases': None}}
    monkeypatch.setattr(sf, '_annotation_view', lambda: _AVByClass(classes))
    code = ('(*(void (**)(C *, int))(*(_DWORD *)v3 + 24))'
            '((C **)(v3), 1);')
    assert sf._fix_virtual_pmf_dispatch(code, 'C') == code


def test_virtual_pmf_dispatch_free_function_receiver_rewritten(monkeypatch):
    classes = {'C': {'bases': None}}
    monkeypatch.setattr(sf, '_annotation_view', lambda: _AVByClass(classes))
    code = ('(*(void (**)(C *, int))(*(_DWORD *)v + 24))'
            '((C *)(v), 1);')
    out = sf._fix_virtual_pmf_dispatch(code, None)
    assert '((C *)(v))->*' in out
    assert 'C::**' in out


def test_virtual_pmf_dispatch_cast_class_mismatch_untouched(monkeypatch):
    classes = {'C': {'bases': None}, 'D': {'bases': None}}
    monkeypatch.setattr(sf, '_annotation_view', lambda: _AVByClass(classes))
    code = ('(*(void (**)(C *, int))(*(_DWORD *)v + 24))'
            '((D *)(v), 1);')
    assert sf._fix_virtual_pmf_dispatch(code, 'C') == code


def test_virtual_pmf_dispatch_word_boundary_receiver_untouched(monkeypatch):
    classes = {'C': {'bases': None}}
    monkeypatch.setattr(sf, '_annotation_view', lambda: _AVByClass(classes))
    code = ('(*(void (**)(C *, int))(*(_DWORD *)v3x + 24))'
            '((C *)(v3), 1);')
    assert sf._fix_virtual_pmf_dispatch(code, 'C') == code
