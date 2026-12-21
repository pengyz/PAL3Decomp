import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / 'pipeline' / 'gen'))
from stages.stage5_fixup import _fix_531_explicit_this_calls

SIG = 'void __thiscall(Foo *this, int a)'


def test_thiscall_arity_match_accepts_and_idempotent():
    code = '  Foo::Bar(&x, 1);\n'
    out = _fix_531_explicit_this_calls(code, {'Foo::Bar': SIG}, set())
    assert out == '  ((Foo *)(&x))->Foo::Bar(1);\n'
    assert _fix_531_explicit_this_calls(out, {'Foo::Bar': SIG}, set()) == out


def test_thiscall_allowed_first_arg_forms():
    for first in ('&x', 'x', '(Foo *)x', '*x', '(Foo *)arr[i]'):
        code = 'Foo::Bar(%s, 1);\n' % first
        out = _fix_531_explicit_this_calls(code, {'Foo::Bar': SIG}, set())
        assert out == '((Foo *)(%s))->Foo::Bar(1);\n' % first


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
    out = _fix_531_explicit_this_calls(
        'gbVec3D::Normalize(&v42);\n', {}, set())
    assert out == '((gbVec3D *)(&v42))->gbVec3D::Normalize();\n'
    out = _fix_531_explicit_this_calls(
        'gbVec3D::Length(&v42);\n', {}, set())
    assert out == '((gbVec3D *)(&v42))->gbVec3D::Length();\n'
    out = _fix_531_explicit_this_calls(
        'gbVec3D::DotProduct(&v42, &v43);\n', {}, set())
    assert out == '((gbVec3D *)(&v42))->gbVec3D::DotProduct(&v43);\n'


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
    out = _fix_531_explicit_this_calls(
        '  SdkThing::Work(&obj, 1);\n', {}, set(), sdk_header=hpath)
    assert out == '  ((SdkThing *)(&obj))->SdkThing::Work(1);\n'
    out = _fix_531_explicit_this_calls(
        'SdkThing::NoArgs(&obj);\n', {}, set(), sdk_header=hpath)
    assert out == '((SdkThing *)(&obj))->SdkThing::NoArgs();\n'
    for code in (
        'SdkThing::Cdecl(&obj, 1);\n',
        'SdkThing::Var(&obj, 1);\n',
        'SdkThing::Over(&obj, 1);\n',
        'Fake::Commented(&obj);\n',
        'Fake::Block(&obj);\n',
    ):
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
    code = '  Foo::Bar(\n    x,\n    1);\n'
    out = _fix_531_explicit_this_calls(code, {'Foo::Bar': SIG}, set())
    assert out == '  ((Foo *)(x))->Foo::Bar(1);\n'
    assert _fix_531_explicit_this_calls(out, {'Foo::Bar': SIG}, set()) == out
