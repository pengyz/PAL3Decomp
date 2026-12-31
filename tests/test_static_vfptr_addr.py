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
