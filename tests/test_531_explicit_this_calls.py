import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / 'pipeline' / 'gen'))
from stages.stage5_fixup import _fix_531_explicit_this_calls

SIG = 'void __thiscall(Foo *this, int a)'


class _Ctx:
    def __init__(self, cls_name):
        self.cls_name = cls_name


def test_thiscall_arity_match_accepts_and_idempotent():
    code = '  Foo x;\n  Foo::Bar(&x, 1);\n'
    out = _fix_531_explicit_this_calls(code, {'Foo::Bar': SIG}, set())
    assert out == '  Foo x;\n  ((Foo *)(&x))->Foo::Bar(1);\n'
    assert _fix_531_explicit_this_calls(out, {'Foo::Bar': SIG}, set()) == out


def test_thiscall_allowed_first_arg_forms():
    decls = {
        '&x': 'Foo x;\n', 'x': 'Foo *x;\n',
        '(Foo *)x': '', '*x': 'Foo **x;\n',
        '(Foo *)arr[i]': '',
    }
    for first in ('&x', 'x', '(Foo *)x', '*x', '(Foo *)arr[i]'):
        decl = decls[first]
        code = decl + 'Foo::Bar(%s, 1);\n' % first
        out = _fix_531_explicit_this_calls(code, {'Foo::Bar': SIG}, set())
        assert out == decl + '((Foo *)(%s))->Foo::Bar(1);\n' % first


def test_cast_subscript_first_arg_pure_index_only():
    for first in ('(Foo *)arr[i]', '(Foo *)arr[3]', '(Foo *)arr[0x10]',
                  '(Foo *)arr[i][j]'):
        code = 'Foo::Bar(%s, 1);\n' % first
        out = _fix_531_explicit_this_calls(code, {'Foo::Bar': SIG}, set())
        assert out == '((Foo *)(%s))->Foo::Bar(1);\n' % first
    for first in ('(Foo *)arr[i] + off', '(Foo *)arr[i]->x',
                  '(Foo *)arr[i].x', '(Foo *)arr[i + 1]',
                  '(Foo *)NS::arr[i]', '(Foo *)arr[i]::x'):
        code = 'Foo::Bar(%s, 1);\n' % first
        assert _fix_531_explicit_this_calls(code, {'Foo::Bar': SIG}, set()) == code


def test_non_thiscall_conventions_untouched():
    for sig in (
        'void __cdecl(Foo *this, int a)',
        'void __stdcall(Foo *this, int a)',
        'void __fastcall(Foo *this, int a)',
        'void __thiscall(Foo *this, ...)',
        'void __thiscall(int a)',
    ):
        code = 'Foo::Bar(&x, 1);\n'
        assert _fix_531_explicit_this_calls(code, {'Foo::Bar': sig}, set()) == code


def test_static_and_ctor_dtor_untouched():
    code = 'Foo::Bar(&x, 1);\n'
    assert _fix_531_explicit_this_calls(code, {'Foo::Bar': SIG}, {'Foo::Bar'}) == code
    for m in ('Foo::Foo', 'Foo::~Foo'):
        call = '%s(&x, 1);\n' % m
        assert _fix_531_explicit_this_calls(call, {m: SIG}, set()) == call


def test_ctor_dtor_multiline_untouched():
    for m in ('Foo::Foo', 'Foo::~Foo'):
        code = '  %s(\n    x,\n    1);\n' % m
        assert _fix_531_explicit_this_calls(code, {m: SIG}, set()) == code


def test_nosig_untouched_fail_closed(tmp_path):
    code = 'Foo::Bar(&x, 1);\n'
    assert _fix_531_explicit_this_calls(code, {}, set()) == code
    # SDK-looking call is still untouched when the SDK header is unavailable.
    sdk_code = 'gbVec3D::Normalize(&v42);\n'
    missing = str(tmp_path / 'missing_gbengine_api.h')
    assert _fix_531_explicit_this_calls(
        sdk_code, {}, set(), sdk_header=missing) == sdk_code


def test_sdk_header_thiscall_fallback_accepts():
    decls = 'gbVec3D v42;\ngbVec3D v43;\n'
    out = _fix_531_explicit_this_calls(
        decls + 'gbVec3D::Normalize(&v42);\n', {}, set())
    assert out == decls + '((gbVec3D *)(&v42))->gbVec3D::Normalize();\n'
    out = _fix_531_explicit_this_calls(
        decls + 'gbVec3D::Length(&v42);\n', {}, set())
    assert out == decls + '((gbVec3D *)(&v42))->gbVec3D::Length();\n'
    out = _fix_531_explicit_this_calls(
        decls + 'gbVec3D::DotProduct(&v42, &v43);\n', {}, set())
    assert out == decls + '((gbVec3D *)(&v42))->gbVec3D::DotProduct(&v43);\n'


def test_sdk_header_path_balanced_params_and_comments(tmp_path):
    header = tmp_path / 'sdk.h'
    header.write_text(
        '// void __thiscall Fake::Commented(void);\n'
        '/* void __thiscall Fake::Block(void); */\n'
        'void __thiscall SdkThing::Work(\n'
        '    int value);\n'
        'void __thiscall SdkThing::NoArgs();\n'
        'void __stdcall SdkThing::Cdecl(int value);\n'
        'void __thiscall SdkThing::Var(int value, ...);\n'
        'void __thiscall SdkThing::Over(int value);\n'
        'void __thiscall SdkThing::Over(float value);\n',
        encoding='utf-8')
    hpath = str(header)
    decl = 'SdkThing obj;\n'
    out = _fix_531_explicit_this_calls(
        decl + '  SdkThing::Work(&obj, 1);\n', {}, set(), sdk_header=hpath)
    assert out == decl + '  ((SdkThing *)(&obj))->SdkThing::Work(1);\n'
    out = _fix_531_explicit_this_calls(
        decl + 'SdkThing::NoArgs(&obj);\n', {}, set(), sdk_header=hpath)
    assert out == decl + '((SdkThing *)(&obj))->SdkThing::NoArgs();\n'
    for code in (
        'SdkThing::Cdecl(&obj, 1);\n',
        'SdkThing::Var(&obj, 1);\n',
        'SdkThing::Over(&obj, 1);\n',
        'Fake::Commented(&obj);\n',
        'Fake::Block(&obj);\n',
    ):
        code = decl + code
        assert _fix_531_explicit_this_calls(
            code, {}, set(), sdk_header=hpath) == code


def test_namespace_chained_and_offset_untouched():
    for code in (
        'NS::Foo::Bar(&x, 1);\n',
        'Namespace::f(&x);\n',
        'Foo::Bar(x->y, 1);\n',
        'Foo::Bar(NS::x, 1);\n',
        'Foo::Bar(&x.field, 1);\n',
        'Foo::Bar(&x + 1, 1);\n',
        'Foo::Bar((Foo *)x + 1, 1);\n',
        'Foo::Bar(_this + 52, 1);\n',
        'Foo::Bar(*(_DWORD *)(x + 36), 1);\n',
    ):
        assert _fix_531_explicit_this_calls(code, {'Foo::Bar': SIG, 'NS::Foo': SIG}, set()) == code


def test_arity_mismatch_untouched():
    code = 'Foo::Bar(x, 1);\n'
    assert _fix_531_explicit_this_calls(code, {'Foo::Bar': 'void __thiscall(Foo *this)'}, set()) == code
    assert _fix_531_explicit_this_calls(code, {'Foo::Bar': 'void __thiscall(Foo *this, int, int)'}, set()) == code


def test_multiline_thiscall_accepts():
    code = 'Foo *x;\n  Foo::Bar(\n    x,\n    1);\n'
    out = _fix_531_explicit_this_calls(code, {'Foo::Bar': SIG}, set())
    assert out == 'Foo *x;\n  ((Foo *)(x))->Foo::Bar(1);\n'
    assert _fix_531_explicit_this_calls(out, {'Foo::Bar': SIG}, set()) == out


def test_untyped_or_mismatched_first_arg_fails_closed():
    cases = [
        'Foo::Bar(&x, 1);\n',                       # no declaration
        'Bar bar;\nFoo::Bar(&bar, 1);\n',           # wrong value class
        'Bar *bar;\nFoo::Bar(bar, 1);\n',           # wrong pointer class
        'Foo *x;\nFoo::Bar(&x, 1);\n',               # &x is Foo**
        'Foo x;\nFoo::Bar(x, 1);\n',                 # x is Foo value
        'Foo *x;\nFoo::Bar(*x, 1);\n',               # *x is Foo value
        'Foo **x;\nFoo::Bar(x, 1);\n',               # x is Foo**
        'Foo **x;\nFoo::Bar(&x, 1);\n',              # &x is Foo***
        'Foo *x;\nFoo::Bar((Bar *)x, 1);\n',         # cast names wrong class
        'Foo *x;\nBar *x;\nFoo::Bar(x, 1);\n',      # ambiguous declarations
        'Foo::Bar(x, 1);\nFoo *x;\n',                # declaration after call
    ]
    for code in cases:
        assert _fix_531_explicit_this_calls(
            code, {'Foo::Bar': SIG}, set()) == code


def test_declared_pointer_types_accept():
    cases = [
        ('Foo *x;\nFoo::Bar(x, 1);\n',
         'Foo *x;\n((Foo *)(x))->Foo::Bar(1);\n'),
        ('Foo **x;\nFoo::Bar(*x, 1);\n',
         'Foo **x;\n((Foo *)(*x))->Foo::Bar(1);\n'),
    ]
    for code, expected in cases:
        assert _fix_531_explicit_this_calls(
            code, {'Foo::Bar': SIG}, set()) == expected


def test_this_type_requires_enclosing_class():
    code = 'Foo::Bar(this, 1);\n'
    assert _fix_531_explicit_this_calls(
        code, {'Foo::Bar': SIG}, set(), ctx=_Ctx('Foo')) == \
        '((Foo *)(this))->Foo::Bar(1);\n'
    assert _fix_531_explicit_this_calls(
        code, {'Foo::Bar': SIG}, set(), ctx=_Ctx('Bar')) == code
    assert _fix_531_explicit_this_calls(
        code, {'Foo::Bar': SIG}, set()) == code


def test_commented_out_local_decl_fails_closed():
    for code in (
        '/* Foo *x; */\nFoo::Bar(x, 1);\n',
        '// Foo *x;\nFoo::Bar(&x, 1);\n',
    ):
        assert _fix_531_explicit_this_calls(
            code, {'Foo::Bar': SIG}, set()) == code


def test_inline_comment_between_decl_tokens_still_accepts():
    code = 'Foo /* comment */ *x;\nFoo::Bar(x, 1);\n'
    out = _fix_531_explicit_this_calls(code, {'Foo::Bar': SIG}, set())
    assert out == 'Foo /* comment */ *x;\n((Foo *)(x))->Foo::Bar(1);\n'


def test_parameter_name_shadowing_fails_closed():
    # The inner Foo* does not shadow the Bar* parameter at the call site; the
    # lexical declaration scan must not use it as type evidence.
    code = (
        'void f(Bar *x)\n'
        '{\n'
        '  {\n'
        '    Foo *x;\n'
        '  }\n'
        '  Foo::Bar(x, 1);\n'
        '}\n'
    )
    assert _fix_531_explicit_this_calls(
        code, {'Foo::Bar': SIG}, set()) == code


def test_ctx_signature_parameter_name_fails_closed():
    ctx = _Ctx('Cls')
    ctx.sig = 'void __thiscall(Bar *x)'
    code = '  {\n    Foo *x;\n  }\n  Foo::Bar(x, 1);\n'
    assert _fix_531_explicit_this_calls(
        code, {'Foo::Bar': SIG}, set(), ctx=ctx) == code


def test_current_generated_531_sites_still_rewrite():
    cases = [
        ('ArcSceneObject::UpdateOscillation',
         '  ArcSceneObject::UpdateOscillation((ArcSceneObject *)v1[3], fDeltaa);\n',
         '  ((ArcSceneObject *)((ArcSceneObject *)v1[3]))->ArcSceneObject::UpdateOscillation(fDeltaa);\n',
         'void __thiscall(ArcSceneObject *this, float fDelta)', None),
        ('Object3D::RenderObjectScene',
         '  Object3D *m_aRoleSceneFrames;\n  Object3D::RenderObjectScene(m_aRoleSceneFrames, v8, v10);\n',
         '  Object3D *m_aRoleSceneFrames;\n  ((Object3D *)(m_aRoleSceneFrames))->Object3D::RenderObjectScene(v8, v10);\n',
         'void __thiscall(Object3D *this, gbVec3D, gbMatrixStack *)', None),
        ('gbVec3D::Normalize',
         '  gbVec3D v34;\n  gbVec3D::Normalize(&v34);\n',
         '  gbVec3D v34;\n  ((gbVec3D *)(&v34))->gbVec3D::Normalize();\n',
         'void __thiscall(gbVec3D *this)', None),
        ('gbVec3D::Normalize',
         '  gbVec3D v41;\n  gbVec3D::Normalize(&v41);\n',
         '  gbVec3D v41;\n  ((gbVec3D *)(&v41))->gbVec3D::Normalize();\n',
         'void __thiscall(gbVec3D *this)', None),
        ('RoleSystem::StartPathMove',
         '  RoleSystem *v208;\n  RoleSystem::StartPathMove(v208, arg1, arg2, arg3, arg4, arg5, arg6);\n',
         '  RoleSystem *v208;\n  ((RoleSystem *)(v208))->RoleSystem::StartPathMove(arg1, arg2, arg3, arg4, arg5, arg6);\n',
         'int __thiscall(RoleSystem *this, char *, int, char *, int, float, int)', None),
        ('ScriptVM::ExecuteOpcode',
         '  ScriptVM::ExecuteOpcode(this, v199, LOBYTE(nType), 0, 0);\n',
         '  ((ScriptVM *)(this))->ScriptVM::ExecuteOpcode(v199, LOBYTE(nType), 0, 0);\n',
         'int __thiscall(ScriptVM *this, void *, unsigned char, int, int)', _Ctx('ScriptVM')),
        ('gbVec3D::Length',
         '  gbVec3D v16;\n  gbVec3D::Length(&v16);\n',
         '  gbVec3D v16;\n  ((gbVec3D *)(&v16))->gbVec3D::Length();\n',
         'float __thiscall(gbVec3D *this)', None),
    ]
    for key, code, expected, sig, ctx in cases:
        assert _fix_531_explicit_this_calls(
            code, {key: sig}, set(), ctx=ctx) == expected
