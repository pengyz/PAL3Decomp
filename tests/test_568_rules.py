import os
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(ROOT, 'pipeline', 'gen'))
sys.path.insert(0, os.path.join(ROOT, 'pipeline', 'gen', 'stages'))
os.environ.setdefault('PROJECT_ROOT', ROOT)

from stages import stage3_cleanup as s3, stage5_fixup as s5
from transform import make_context


def test_enum_pre_increment_rewritten():
    code = ('void x()\n{\n  ECPKMode i;\n  for (i = CPKM_Null; i < m; ++i) { }\n}\n')
    out = s5._fix_568_enum_incr(code)
    assert 'i = (ECPKMode)(i + 1)' in out
    assert '++i' not in out


def test_enum_post_increment_statement_rewritten():
    line = '    v4++;\n'
    n = 'ECPKMode v4;\n' + line
    out = s5._fix_568_enum_incr(n)
    assert 'v4 = (ECPKMode)(v4 + 1);' in out


def test_deref_of_array_element_removed():
    code = 'y = *(((gbVec3D *)&g_pCameraCtrl->m_vecLookAt)[1]);\n'
    out = s5._fix_568_deref_array_elem(code)
    assert 'y = ((gbVec3D *)&g_pCameraCtrl->m_vecLookAt)[1];' in out


def test_stage3_keeps_dtor_on_non_this_receiver():
    code = ('void gbBinkVideo::DestroyString(int *p, int *q)\n{\n  int *i;\n'
            '  for (i = p; i != q; i += 5)\n    (((std::string *)i))->~string();\n}\n')
    ctx = make_context('gbBinkVideo', 'DestroyString', sig='void __thiscall(int *, int *)', is_free=False)
    out = s3.run(code, ctx)
    assert '~string()' in out


def test_ptr_store_to_char_lvalue(monkeypatch):
    from stages import stage5_fixup as s5
    monkeypatch.setenv('PAL3_ENABLE_568_PTRSTORE', '1')
    out = s5._fix_568_ptr_store_to_char('  char *pNewBuffer;\n  *(v3 - 2) = pNewBuffer;\n  *(p - 2) = 0;\n  *(x - 1) = 5;\n')
    assert '*((char **)(v3 - 2)) = pNewBuffer;' in out
    assert '*(p - 2) = 0;' in out and '*(x - 1) = 5;' in out


def test_enum_prefix_increment_is_parenthesized_expression():
    code = 'ECPKMode i;\nfoo(++i);\n'
    out = s5._fix_568_enum_incr(code)
    assert 'foo((i = (ECPKMode)(i + 1)));' in out
