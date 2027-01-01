"""Stage 5: Compiler compatibility fixups (pure text-level, no AST).

Applies ~20 independent regex/text transformations that make IDA-generated
code compile under MSVC6. Each transformation is self-contained and idempotent.

Topics:
- Type aliases and suffixes
- Algebraic pointer decomposition
- Inline asm fixes (float constants, data labels, MASM hex)
- Static method call conversion
- Register-this alias elimination
- Reference parameter restoration
- Pointer cast fixups for MSVC6 compatibility
- C2440 cast insertion (pointer RHS into DWORD slots, ptr/ptr sign)
- IDA artifact cleanup (null checks, return statements)
- Struct overlap resolution
- Struct global array access fix
"""
import json
import os
import re
import struct as _struct

from data import store
import hardcode_policies


# ============================================================
# 路径解析（阶段5 第一批 · 去 cwd 依赖）
# ============================================================
# 审计病灶：本文件曾以相对路径 `data/annotations/...` 读取注解（依赖调用者
# cwd），并有 `os.getcwd()` 回退。统一改为基于 PROJECT_ROOT 的绝对路径，
# 路径解析失败显式抛错，绝不静默落到 cwd。
def _annotation_view():
    """按两种导入布局取 `pipeline/gen/annotation_view.py`（单一读点）。"""
    try:
        import annotation_view as _av
    except ImportError:                             # pragma: no cover
        from pipeline.gen import annotation_view as _av
    return _av


def _project_root():
    """仓库根绝对路径（store.pipeline 配置 → env PROJECT_ROOT → 源码位置）。

    任何来源都必须落到真实仓库结构上；全部不可用时显式报错，**不**回退 cwd。
    """
    root = getattr(store, 'project_root', None)
    if root:
        return os.path.abspath(os.fspath(root))
    env_root = os.environ.get('PROJECT_ROOT')
    if env_root:
        return os.path.abspath(env_root)
    root = os.path.dirname(os.path.dirname(os.path.dirname(
        os.path.dirname(os.path.abspath(__file__)))))
    if not os.path.isdir(os.path.join(root, 'pipeline')):
        raise RuntimeError(
            'stage5_fixup: cannot resolve PROJECT_ROOT from store/env/source '
            '__file__=%s' % __file__)
    return root


def _annotations_dir():
    """`data/annotations` 的绝对路径（配置优先；绝不依赖 cwd）。"""
    d = getattr(store, 'annotations_dir', None)
    if d:
        return os.path.abspath(os.fspath(d))
    return os.path.abspath(os.fspath(
        _annotation_view().annotations_dir(project_root=_project_root())))


def _annotation_path(*parts):
    """拼接 `data/annotations/<parts...>` 的绝对路径。"""
    return os.path.join(_annotations_dir(), *parts)


# ============================================================
# Type alias substitution (text-level, STL/GB engine patterns)
# ============================================================

_TYPEALIAS_CACHE = None

def _type_alias_map():
    """[L-TYPEALIAS 2026-11-11] IDB 类型名↔诚实类名别名表（annotation 驱动）。

    数据: structs/<basename>.json 的 name 字段 ≠ basename ⇒ 同一布局两个名字
    （basename=IDB 侧类型名如 OBBox，name=诚实类名如 gbOBBox——OBBox.json
    name=gbOBBox 实证）。decomp 文本带 IDB 名 ⇒ include 探测（找 gbOBBox）
    与编译（OBBox 未定义）双落空（gbOBBox.cpp 44 错实证）。

    安全性: 重写只在本 token 实际出现处触发，而该 token 当前是未定义类型
    （编译错误面）——重写为已定义类名只能消错。SDK 句柄对（HBRUSH_→HBRUSH__）
    在代码体中不出现（decomp 用 HBRUSH），落空即无操作。
    """
    global _TYPEALIAS_CACHE
    if _TYPEALIAS_CACHE is None:
        m = {}
        try:
            import annotation_view as _av
            import os as _os
            for p, sd in _av.iter_structs(None):
                base = _os.path.splitext(_os.path.basename(p))[0]
                n = (sd.get('name') or '').strip()
                if n and n != base and re.match(r'^[A-Za-z_]\w*$', base) \
                        and re.match(r'^[A-Za-z_][\w<>:]*$', n):
                    m[base] = n
        except Exception as _e:
            print('[L-TYPEALIAS] WARN: %s' % str(_e)[:80])
        _TYPEALIAS_CACHE = m
    return _TYPEALIAS_CACHE



_ASM_STACK_VAR_RE = re.compile(r'\bvar_([0-9A-Fa-f]+)\b')


def _bake_asm_stack_vars(code):
    """把 __asm 块内的 IDA 栈变量名 `var_NN` 烘焙成数值 `-0xNN`。

    MSVC6 内联汇编不认识 `var_NN`（既非 C 符号也非已定义标签），会报
    C2094 label undefined。IDA 的 `[esp+1Ch+var_18]` 语义即 `esp+0x1C-0x18`，
    因此逐块做纯文本替换，块外文本不动。
    """
    chunks = re.split(r'(__asm\s*\{)', code)
    if len(chunks) == 1:
        return code
    out = [chunks[0]]
    for i in range(1, len(chunks), 2):
        txt = chunks[i + 1]
        end = txt.find('}')
        body, rest = (txt[:end], txt[end:]) if end != -1 else (txt, '')
        body = _ASM_STACK_VAR_RE.sub(lambda m: '-0x' + m.group(1), body)
        body = re.sub(r'\+\s*(-0x)', r'\1', body)
        out.append(chunks[i]); out.append(body); out.append(rest)
    return ''.join(out)


def _rename_local_this_shadow(code):
    """Rename a Hex-Rays local variable literally named ``this``.

    When a static call no longer passes the object pointer, IDA may name a
    local result ``this`` (shadowing the C++ keyword).  stage5's F80 path would
    otherwise rename every ``this`` to ``_this`` and inject a second
    ``Cls *_this = this;``, colliding with the renamed local declaration
    (C2371).  In the no-object-use shape, rename only the local view and skip
    the alias injection.
    """
    try:
        from ast_transform import _mask_strings_comments as _msc
    except ImportError:                             # pragma: no cover
        from pipeline.gen.ast_transform import _mask_strings_comments as _msc
    masked = _msc(code)
    i = masked.find('{')
    if i == -1:
        return code
    head, body = code[:i + 1], code[i + 1:]
    masked_body = masked[i + 1:]
    decl = re.search(
        r'(?m)^\s*(?!(?:return|goto|break|continue|throw|delete)\b)'
        r'[A-Za-z_][\w\s:*&<>]*\bthis\s*(?:\[[^\]]*\])?\s*;',
        masked_body)
    if not decl or re.search(r'\bthis\s*->', masked_body):
        return code
    name = '_this'
    while re.search(r'\b%s\b' % name, masked_body):
        name += '_'
    out, pos = [], 0
    for m in re.finditer(r'\bthis\b', masked_body):
        out.append(body[pos:m.start()])
        out.append(name)
        pos = m.end()
    out.append(body[pos:])
    return head + ''.join(out)


def _apply_text_substitutions(code, ctx):
    """Apply text-level substitutions: type aliases, suffixes, thunk classes."""

    # Normalize IDA __hidden this marker in body text: it now appears inside
    # function-pointer declarators rendered from adopted definite types,
    # e.g. `unsigned int (__thiscall *v21)(Cls *__hidden, int)`. `__hidden`
    # is never valid C++ — global strip is safe (display-convention token).
    from pipeline.gen.normalization import strip_hidden as _shh
    code = _shh(code)  # 单点律收编

    # [L-TYPEALIAS] IDB 类型名→诚实类名（annotation basename≠name 对）
    for _tok, _name in _type_alias_map().items():
        code = re.sub(r'\b%s\b' % _tok, _name, code)

    # Replace IDA container structures with STL types
    _type_map = {
        'std::_String_iterator<char,std::char_traits<char>,std::allocator<char>>':
            'std::string::iterator',
        'std::_String_const_iterator<char,std::char_traits<char>,std::allocator<char>>':
            'std::string::const_iterator',
        'std::_String_iterator<char,std::char_traits<char>,std::allocator<char>>':
            'std::string::iterator',
        'std::_String_const_iterator<char,std::char_traits<char>,std::allocator<char>>':
            'std::string::const_iterator',
    }
    for old, new in sorted(_type_map.items(), key=lambda x: -len(x[0])):
        code = code.replace(old, new)

    # Replace 'class ' prefix on types used in variable declarations
    code = re.sub(r'\bclass\s+(\w[\w<>,: ]*\w)(\s+(?:\*|&|\w+))', r'\1\2', code)
    code = re.sub(r'class\s+', '', code)
    code = re.sub(r'\bstruct\s+(\w[\w<>,: ]*\w)(\s+(?:\*|&))', r'\1\2', code)

    # thunk class qualifier injection for Stage3 mis-removed ctors
    if ctx.cls_name in store.thunk_classes and ctx.cls_name and not ctx.is_free_function:
        code = code.replace(ctx.method_name, '%s::%s' % (ctx.cls_name, ctx.method_name), 1)

    # Remove redundant 'struct' before template function pointer params
    code = re.sub(r'struct\s+([A-Za-z_]\w*(?:<[^>]*>)?)\s*\(', r'\1 (', code)

    # F80（2026-09-25）：`this = expr` 渲染守卫。Hex-Rays 把"存放 this 的寄存器被
    # 复用"渲染成对 this 的赋值（CEffShock dtor 槽定型时实测 3 处 ⇒ C2106，MSVC6
    # 视 this 不可赋值）。忠实重写 = 函数体内 this 全部换名 _this（Hex-Rays 的
    # 寄存器复用视图），首行注入 `Cls *_this = this;`；签名内的 this 形参不动。
    code = _rename_local_this_shadow(code)
    if ctx.cls_name and not ctx.is_free_function and re.search(r'\bthis\s*=[^=]', code):
        i = code.find('{')
        if i != -1:
            head, body = code[:i + 1], code[i + 1:]
            body = re.sub(r'\bthis\b', '_this', body)
            # [#228] 若重写后没有任何 `_this = ...` 赋值（纯寄存器复用视图，
            # 如 CEffectSystem::Create），别名是多余的：保持 this 本体，
            # 不引入 `Cls *_this = this;` 局部（它会改变 prologue 字节）。
            if not re.search(r'\b_this\s*=[^=]', body):
                code = head + body.replace('_this', 'this')
            else:
                code = head + ('\n    %s *_this = this;' % ctx.cls_name) + body

    # F82（2026-09-25）：__asm 块内 `符号.x/.y/.z/.w` 烘焙为数字偏移。Hex-Rays 对
    # 浮点指令序列渲染原生 __asm，成员引用（gbVec3D/四元数的 x/y/z/w=0/4/8/12）
    # 在 MSVC6 内联汇编里因符号无 C 声明 ⇒ 成员名歧义 C2410（实测 234 条，集中在
    # ScriptVM/UIScene/RoleSystem 三个封顶单元）。x/y/z/w 布局在两个类里一致；
    # 带名成员（m_xxx）偏移不定，不动（保持诚实账面）。
    _asm_chunks = re.split(r'(__asm\s*\{)', code)
    if len(_asm_chunks) > 1:
        _off = {'x': 0, 'y': 4, 'z': 8, 'w': 12}
        _rebuilt = [_asm_chunks[0]]
        for _i in range(1, len(_asm_chunks), 2):
            _asm_txt = _asm_chunks[_i + 1]
            _end = _asm_txt.find('}')
            _in_asm, _rest = (_asm_txt[:_end], _asm_txt[_end:]) if _end != -1 else (_asm_txt, '')
            _in_asm = re.sub(
                r'(\w+)\.(x|y|z|w)\b',
                lambda m: m.group(1) + ('' if _off[m.group(2)] == 0 else '+%d' % _off[m.group(2)]),
                _in_asm)
            _rebuilt.append(_asm_chunks[_i]); _rebuilt.append(_in_asm); _rebuilt.append(_rest)
        code = ''.join(_rebuilt)

    # C2094（2026-12-03）：__asm 块内 `var_NN` 是 IDA 的栈变量名（ebp-NN），
    # 不是 C 符号也不是 asm 标签；MSVC6 内联汇编把它当未定义标签报 C2094。
    # 忠实翻译 = 直接换成 `-0xNN`（Hex-Rays 的 `[esp+1Ch+var_18]` 即 esp+0x1C-0x18）。
    code = _bake_asm_stack_vars(code)

    # C′ R1：别名修复**前置**（F83 前——删 `_ESI = this;` 后 _assigned_regs 不见 ⇒ 无悬挂声明）
    code = _fix_register_this_alias(code)
    # F83（2026-09-25）：寄存器伪名**赋值**⇒ 变量提升。ida_defs.h 把 _EAX 等定义为
    # 字面量 0（只读约定），但 Hex-Rays 在寄存器被复用时渲染 `_EAX = expr` ⇒ 展开
    # 成 `0 = expr`（C2440/C2106，实测 67 处/8 单元；ScriptVM 解封后 +39）。忠实重写 =
    # 体被赋值的伪名全部换名 reg_XX 并首行注入 `unsigned long reg_XX = 0;`
    # （初值 0 保持"赋值前读 0"的旧语义；纯读未赋值的伪名不动，仍走宏常量）。
    # 指针值 RHS 的 cast 由后续 C2440 pass 补（reg_XX 是值局部 ⇒ DWORD 槽路线）。
    _assigned_regs = set(re.findall(r'\b(_E[A-Z]{2})\s*=[^=]', code))
    if _assigned_regs:
        for _p in sorted(_assigned_regs):
            code = re.sub(r'\b%s\b' % _p, 'reg_' + _p[1:], code)
        # 【C′ A（方案复核判 C′·R2 证据序）】别名证据（reg_X = this）⇒ 类型化声明
        # `<Cls> *reg_X = this;`（R3 位移门：[N] 按 sizeof(Cls) 缩放——8692 恒等式证）
        # 无别名证 ⇒ `unsigned long reg_X = 0;`（现行为——R2 末位形态扫描留批）
        _cls = getattr(ctx, 'cls_name', None) if ctx is not None else None
        # [L-VAR] lvars annotations may override the lifted register locals;
        # F83 declarations are injected here (after emit_cpp's lvars pass), so
        # consult the single annotation reader at the declaration point.
        _lv_ov = {}
        try:
            _a = getattr(ctx, 'addr', '') if ctx is not None else ''
            if _a:
                import annotation_view as _av_reg
                _lv_ov = _av_reg.lvar_overrides(_a) or {}
        except Exception:
            _lv_ov = {}
        _decls = []
        for _p in sorted(_assigned_regs):
            _rn = 'reg_' + _p[1:]
            _ovty = _lv_ov.get(_rn)
            if isinstance(_ovty, str) and _ovty.strip():
                _decls.append('    %s %s = 0;\n' % (_ovty.strip(), _rn))
            elif _cls and re.search(r'\b%s\s*=\s*this\s*;' % re.escape(_rn), code):
                _decls.append('    %s *%s = this;\n' % (_cls, _rn))
            else:
                _decls.append('    unsigned long %s = 0;\n' % _rn)
        _decls = ''.join(_decls)
        _i = code.find('{')
        if _i != -1:
            code = code[:_i + 1] + '\n' + _decls + code[_i + 1:]
        # Pointer-typed lvars need integer casts in assignments rewritten to the
        # annotated pointer type (Hex-Rays emitted (unsigned long) because the
        # local was previously a scalar register slot).
        for _p in sorted(_assigned_regs):
            _rn = 'reg_' + _p[1:]
            _ovty = _lv_ov.get(_rn)
            if isinstance(_ovty, str) and '*' in _ovty:
                _ty = _ovty.strip()
                _pat = re.compile(
                    r'(?m)^(\s*)%s\s*=\s*(?!=)([^;\n]+);(\s*//[^\n]*)?$' % re.escape(_rn))
                def _ptr_cast(_m, _rn=_rn, _ty=_ty):
                    _rhs = _m.group(2).strip()
                    if _rhs == '0' or _rhs.startswith('(' + _ty):
                        return _m.group(0)
                    return '%s%s = (%s)(%s);%s' % (
                        _m.group(1), _rn, _ty, _rhs, _m.group(3) or '')
                code = _pat.sub(_ptr_cast, code)
        # 【批 5 回退（2026-09-29 零回归门）】cast_reg_assignments 接线撤销——
        # 实测真新增 15（UIScene +13：类值/指针链 RHS 铸坏成员访问 C2227/2228；
        # PAL3 +2：类值铸 C2679；ScriptVM 60→102 级联）⇒ 无条件 `(unsigned long)` 铸
        # 对**类值/指针链 RHS** 不是恒等（显式铸改变重载决议/成员访问语法）。
        # 纯函数+测保留（test_cast_reg_assignments.py）——精确化（类值豁免/型判别铸）
        # 后再接线；40 件 reg_ 指针族留批 F。

    # F84（2026-09-25）：raw vtable 间接调用 `(**(RET (***)(P1,P2))X)(a1,a2)` 与
    # 裸形态 `(**v)(v,a)` 的实参类型合规。Hex-Rays 对无类型槽位渲染该形态——间接
    # 调用 = 字节忠实，必须保留（限定直呼会压制虚机制破坏字节）。实参里的指针
    # 表达式隐式转整型被 MSVC6 拒绝 ⇒ C2664（实测 24 处）。逐实参按 fnptr 声明
    # 参数类型补 cast（取声明文本逐字 cast，位保留，兼容 _DWORD/char* 混合参数表）；
    # 裸形态的参数表从 _build_var_types 的 fnptr 局部声明取。
    # 判定记录（用户质疑驱动）：UIWnd slot0=ShowWindow 标注经函数体反汇编确认
    # 正确（去重消息发送非析构）——cast 是类型系统合规，非洗白；devirt 扩展
    # （非限定虚调用）为后续路线。
    _pos = 0
    _out84 = []
    _vt84 = None
    while True:
        _k = code.find('(**', _pos)
        if _k == -1:
            _out84.append(code[_pos:])
            break
        # 组1：`(**` 之后的平衡组——带型 `((RET (***)(P1,P2))X)` / 裸 `(**NAME)`
        _d = 0; _i1 = _k
        while _i1 < len(code):
            if code[_i1] == '(': _d += 1
            elif code[_i1] == ')':
                _d -= 1
                if _d == 0: break
            _i1 += 1
        if _i1 >= len(code):
            _out84.append(code[_pos:]); break
        _g1 = code[_k:_i1 + 1]
        _pm = re.search(r'\*\*\*\s*\)\s*\(([^()]*)\)', _g1)
        if _pm is None:
            # [#429] 带型 fnptr 调用 `(*(RET (**)(P1,P2))EXPR)(ARGS)`：声明形参在
            # `(**)(P1,P2)` 里（无 `***`）。与 F84 同法逐实参按声明 cast。
            _pm = re.search(r'\(\*\*\)\s*\(([^()]*)\)', _g1)
        _bare = _pm is None
        if _bare:
            _bm = re.match(r'^\(\*\*\s*(\w+)\s*\)$', _g1)
            if _bm:
                if _vt84 is None:
                    _vt84 = _build_var_types(code, ctx)
                _vi = _vt84.get(_bm.group(1)) or {}
                if _vi.get('kind') == 'fnptr':
                    _pm = re.match(r'^(.*)$', _vi.get('params') or '')
        # 组2：实参表（紧跟包装组闭合后的平衡组）
        _a_open = _i1 + 1
        if _a_open >= len(code) or code[_a_open] != '(':
            _out84.append(code[_pos:_i1 + 1]); _pos = _i1 + 1; continue
        _d = 1; _m = _a_open + 1
        while _m < len(code) and _d > 0:
            if code[_m] == '(': _d += 1
            elif code[_m] == ')': _d -= 1
            _m += 1
        _args = code[_a_open + 1:_m - 1]
        _alist = _split_toplevel(_args)
        if _pm:
            _plist = [x.strip() for x in _pm.group(1).split(',') if x.strip()]
            if len(_plist) == len(_alist):
                _new_args = ', '.join(
                    '(%s)(%s)' % (_plist[i], a.strip()) if a.strip() else a
                    for i, a in enumerate(_alist))
                _out84.append(code[_pos:_a_open + 1])
                _out84.append(_new_args)
                _pos = _m - 1
                continue
        _out84.append(code[_pos:_m]); _pos = _m
    code = ''.join(_out84)

    # [F84-ext 2026-11-13] 槽位数组形态 (*vN[k])(args)——find('(**') 扫描射程
    # 不含(UITitle_JDHY_UpdateButtonStates 12错/TaskBookUI vtable族实证)。
    # 机理同 F84: 声明参数表与实参表元数一致 ⇒ 逐实参补声明类型 cast。
    _pos2 = 0
    _out2 = []
    _vt2 = None
    _pat_slot = re.compile(r'\(\*\s*(\w+)\s*\[\s*(\w+)\s*\]\s*\)\s*\(')
    while True:
        _m2 = _pat_slot.search(code, _pos2)
        if not _m2:
            _out2.append(code[_pos2:])
            break
        _var2 = _m2.group(1)
        if _vt2 is None:
            _vt2 = _build_var_types(code, ctx)
        _vi2 = _vt2.get(_var2) or {}
        _pm2 = None
        if _vi2.get('kind') == 'fnptr':
            _pm2 = re.match(r'^(.*)$', _vi2.get('params') or '')
        _a_open2 = _m2.end() - 1
        _d2 = 1; _m2b = _a_open2 + 1
        while _m2b < len(code) and _d2 > 0:
            if code[_m2b] == '(': _d2 += 1
            elif code[_m2b] == ')': _d2 -= 1
            _m2b += 1
        _args2 = code[_a_open2 + 1:_m2b - 1]
        _alist2 = _split_toplevel(_args2)
        if _pm2:
            _plist2 = [x.strip() for x in _pm2.group(1).split(',') if x.strip()]
            if len(_plist2) == len(_alist2):
                _new2 = ', '.join(
                    '(%s)(%s)' % (_plist2[i], a.strip()) if a.strip() else a
                    for i, a in enumerate(_alist2))
                _out2.append(code[_pos2:_a_open2 + 1])
                _out2.append(_new2)
                _pos2 = _m2b - 1
                continue
        _out2.append(code[_pos2:_m2b]); _pos2 = _m2b
    code = ''.join(_out2)

    return code


def _split_toplevel(args):
    """按顶层逗号切分实参串（括号深度感知）。"""
    parts, depth, last = [], 0, 0
    for i, ch in enumerate(args):
        if ch in '([':
            depth += 1
        elif ch in ')]':
            depth -= 1
        elif ch == ',' and depth == 0:
            parts.append(args[last:i]); last = i + 1
    parts.append(args[last:])
    return parts







# ============================================================
# Algebraic decomposition: (char *)this + S*var + C → this->array[var].field
# ============================================================

def _build_array_stride_index():
    idx = {}
    for type_name, members in store.struct_members.items():
        for offset, (mname, mtype) in members.items():
            m = re.match(r'^([\w\s\*]+?)\[(\d+)\]$', mtype.strip())
            if m:
                elem_type = m.group(1).strip()
                arr_count = int(m.group(2))
                _ELEM_SIZES = {
                    'int': 4, 'float': 4, 'unsigned int': 4,
                    'unsigned long': 4, 'char': 1, 'unsigned char': 1,
                    'bool': 1, 'short': 2, 'unsigned short': 2,
                    'double': 8, 'long long': 8,
                }
                elem_sz = _ELEM_SIZES.get(elem_type, 4)
                stride = elem_sz
                for off2, (mn2, mt2) in sorted(members.items()):
                    if off2 > offset and off2 < offset + arr_count * elem_sz:
                        stride = off2 - offset
                        break
                idx.setdefault(type_name, []).append({
                    'name': mname, 'offset': offset, 'stride': stride,
                    'elem_count': arr_count, 'elem_type': elem_type,
                })
    return idx


_ARRAY_STRIDE_INDEX = None


def _get_arrays_for(typename):
    global _ARRAY_STRIDE_INDEX
    if _ARRAY_STRIDE_INDEX is None:
        _ARRAY_STRIDE_INDEX = _build_array_stride_index()
    return _ARRAY_STRIDE_INDEX.get(typename, [])


def _decompose_raw_pointer_arithmetic(code):
    """Convert (char *)this + S*var + C → this->array[var].field pattern."""
    lines = code.split('\n')
    out = []
    for line in lines:
        if 'this' not in line:
            out.append(line)
            continue
        m = re.match(
            r'^(\s*)\*\(\(_BYTE\s*\*\)this\s*\+\s*(\d+)\s*\*\s*(\w+)\s*\+\s*(\d+)\)\s*=\s*(.*);$',
            line
        )
        if m:
            indent, stride, var, base, val = m.group(1), m.group(2), m.group(3), m.group(4), m.group(5)
            stride_val = int(stride, 0)
            base_val = int(base, 0)
            out.append('%sthis->m_pData[%d * %s + %d] = %s;' % (indent, stride_val, var, base_val, val))
        else:
            out.append(line)
    return '\n'.join(out)


# ============================================================
# Inline asm fixes
# ============================================================

_ASM_FLOAT_DEFS = {}


def _fix_asm_float_constants(code):
    """Replace IDA 'ds:1.2f' style float constants with static const variable syntax.
    
    Hex-Rays generates inline float literals like 'ds:1.5f' inside __asm blocks.
    MSVC doesn't support this inline syntax, so we need to extract them.
    """
    _ASM_FLOAT_DEFS.clear()
    floats = set(re.findall(r'ds:(-?\d+\.\d+[eE]?[+-]?\d*)[fF]?', code))
    for f in sorted(floats):
        _varname = '_flt_%s' % f.replace('.', '_').replace('-', 'neg').replace('+', 'pos')
        try:
            _ASM_FLOAT_DEFS[_varname] = float(f.replace('f', ''))
        except ValueError:
            continue
        code = code.replace('ds:%sf' % f, 'dword ptr [%s]' % _varname)
        code = code.replace('ds:%s' % f, 'dword ptr [%s]' % _varname)
    return code


def _emit_asm_float_defs(code):
    """为 __asm 里 `dword ptr [_flt_x]` 的符号补文件级 static const 定义。

    `_fix_asm_float_constants` 只把 `ds:1.0f` 换成符号名，不补定义 ⇒ MSVC6
    把 `_flt_1_0` 当未定义标签报 C2094。这里按收集到的映射在文件头补定义。
    """
    if not _ASM_FLOAT_DEFS:
        return code
    decls = ''.join(
        '\n    static const float %s = %r;' % (n, v) for n, v in sorted(_ASM_FLOAT_DEFS.items()))
    i = code.find('{')
    if i == -1:
        return code
    return code[:i + 1] + decls + code[i + 1:]


def _fix_asm_data_labels(code):
    """Replace IDA ds:XXXXX references with dword ptr [...] syntax."""
    code = re.sub(r'\bds:([a-zA-Z_]\w*)\b', r'dword ptr [\1]', code)
    code = re.sub(r'\bds:([0-9A-Fa-f]+[hH])\b', r'dword ptr [\1]', code)
    return code


def _fix_asm_hex_ambiguity(code):
    """Fix MASM hex constants like 0E0h → 0xE0 to prevent C parser confusion."""
    def _fix_hex(m):
        digits = m.group(1)
        if digits[0].isdigit() or len(digits) <= 1:
            return '0x' + digits
        return m.group(0)
    code = re.sub(r'\b([0-9A-Fa-f]+)h\b', _fix_hex, code)
    return code


# ============================================================
# Zero-parameter call argument stripping: RETIRED
# ============================================================

def _fix_zero_param_calls(code):
    """RETIRED (ev_0512): 无游戏同名/副作用证明的零参实参剥离。

    [#228] 旧规则按 MSVC6 系统头中 `name()` 声明，把生成源独占行
    `name(<junk args>);` 无条件改成 `name();`。它不查同名游戏函数/成员、
    不查实参副作用；当前生成树 0 命中，故退役，让残留输入在编译期显式失败
    并由 annotation 修正。
    """
    return code


def _fix_static_method_calls(code):
    """RETIRED (ev_0477): null-this -> static rewrite had no static-method proof.

    It rewrote ((Class *)0)->Method() to Class::Method() unconditionally, which
    turns a member call on a null object into a static call and can change both
    ABI and observable behavior.  Current generated corpus has zero such inputs;
    remaining cases must fail compilation and be fixed by annotations instead.
    """
    return code


# ============================================================
# Win32 `ShowWindow` 被继承来的成员**遮蔽** ⇒ 补 `::`
#
# 病灶（2026-09-21，**编译器实测复现** ✓）：
#   `class UIStatic : public UIWnd`，`UIWnd` 有 `virtual int ShowWindow(int nFlags)`
#   ⇒ 成员函数内写 `ShowWindow(g_hMainWnd, 4)` 会命中**继承来的 1 参成员**，
#     Win32 的 `::ShowWindow(HWND, int)` 被遮蔽 ⇒ MSVC：
#       C2660 'ShowWindow' : function does not take 2 parameters
#   （同一调用在命名空间作用域下是 C2065 —— 含 windows.h 时绑定 Win32 ✓）
#
# **为什么安全**：被遮蔽的成员是 **1 参**，故**任何 2 实参**的 `ShowWindow(...)`
# 都不可能是该成员 ⇒ 补 `::` 不改变任何合法调用的语义 ✓。
# `::ShowWindow` 可见性已证明：`include/pal3/ida_defs.h:5` 即 `#include <windows.h>`，
# 且每个生成 .cpp 首位 include 它 ✓。
#
# 实测规模：生成树里**非限定**调用 **11 处，全部 2 实参**，第 2 参为 4/5（`SW_*` 命令常量）✓
# 回归守卫：tests/test_showwindow_qualify.py
# ============================================================

def _split_top_args(args_text):
    """顶层（括号/方括号外）逗号切分（纯函数）。"""
    args, depth, cur = [], 0, ''
    for ch in args_text:
        if ch in '([':
            depth += 1
        elif ch in ')]':
            depth -= 1
        if ch == ',' and depth == 0:
            args.append(cur.strip())
            cur = ''
        else:
            cur += ch
    if cur.strip():
        args.append(cur.strip())
    return args


def is_win32_showwindow(args_text):
    """**纯函数**：该实参表是否属于 Win32 `::ShowWindow(HWND, int)`（恰 2 实参）。"""
    return len(_split_top_args(args_text)) == 2


def _qualify_win32_showwindow(code):
    """把**非限定**的 2 实参 `ShowWindow(...)` 补成 `::ShowWindow(...)`。

    lookbehind 排除 `\\w`/`>`/`.`/`:` ⇒ `p->ShowWindow(` / `x.ShowWindow(` / `::ShowWindow(` 都不匹配 ✓
    """
    pat = re.compile(r'(?<![\w>:.])ShowWindow\s*\(')
    out, i = [], 0
    while True:
        m = pat.search(code, i)
        if not m:
            out.append(code[i:])
            break
        j = m.end()
        depth, k = 1, j
        while k < len(code) and depth:
            if code[k] == '(':
                depth += 1
            elif code[k] == ')':
                depth -= 1
            k += 1
        if depth:
            out.append(code[i:])
            break
        if is_win32_showwindow(code[j:k - 1]):
            out.append(code[i:m.start()])
            out.append('::ShowWindow(')
            i = m.end()
        else:
            out.append(code[i:m.end()])
            i = m.end()
    return ''.join(out)


# ============================================================
# 显式 this 的类限定调用：`Cls::M(obj, rest...)` → `((Cls *)obj)->M(rest...)`
#
# 病灶层（2026-09-21 已只读验证 ✓）：**Hex-Rays 自己就这么输出** ——
#     CCBControl::SetParam(*(CCBControl **)(... + 8), 513, -1);
#     NPC::UpdateAnim((NPC *)(v3 + 156304));
# 即它把 `__thiscall` 调用建模为"类限定名 + 显式 this 作首实参"。
# codegen 从未把它适配成 C++ 成员调用语法 ⇒ MSVC 报
#     C2660 'SetParam' : function does not take 3 parameters
# 实测规模（基线普查）：**53 条 / 13 个名字**（SetParam 16 · GetCmdData 10 ·
# ProcessKeyboard 10 · UpdateAnim 4 · EndTurnAndAdvance 3 · …）。
#
# **安全闸**：仅当签名是 `__thiscall` **且** `实参数 == 形参数 + 1` 时才改写。
# 该闸天然豁免"声明/定义"站点（它们的实参数恰等于形参数 ✓），也豁免真正的
# static 调用（形参数已对齐 ✓）与签名未知的符号（保守跳过 ✓）。
# 回归守卫：tests/test_531_explicit_this_calls.py（live 531：类型证据/负例/7 站点）；
# 旧 _fix_explicit_this_calls 已退役（#682），其纯函数契约保留在
# tests/test_explicit_this_call.py。
# ============================================================

def _sig_arity(sig):
    """`'int __thiscall(int a, char *b)'` → `(2, True)`；取不到 → `(None, False)`。

    返回值 = (形参数, 是否 `__thiscall`)。参数里的括号/逗号按配平处理。
    """
    if not sig or '__thiscall' not in sig:
        return None, False
    m = re.match(r'^\s*(.*?)\s*\((.*)\)\s*$', sig)
    if not m:
        return None, False
    inner = m.group(2).strip()
    if inner in ('', 'void'):
        return 0, True
    if inner == '...':
        return None, True                       # 可变参 ⇒ 元数不限，不改写
    depth, n, saw = 0, 1, False
    for ch in inner:
        if ch in '([':
            depth += 1
        elif ch in ')]':
            depth -= 1
        elif ch == ',' and depth == 0:
            n += 1
        if not ch.isspace():
            saw = True
    return (n if saw else 0), True


def rewrite_explicit_this_call(cls, method, args_text, sig):
    """**纯函数**：`Cls::M(a1, a2, …)` 的实参文本 + 声明签名 → 替换文本；不该改 ⇒ None。

    只在"签名是 `__thiscall` 且 实参数 == 形参数 + 1"时改写，
    并把首实参识别为 this：`((Cls *)a1)->M(a2, …)`。
    顶层逗号切分（括号/方括号内不切），故实参含函数指针 cast 也安全。
    """
    decl, is_thiscall = _sig_arity(sig)
    if not is_thiscall or decl is None:
        return None
    args, depth, cur = [], 0, ''
    for ch in args_text:
        if ch in '([':
            depth += 1
        elif ch in ')]':
            depth -= 1
        if ch == ',' and depth == 0:
            args.append(cur.strip())
            cur = ''
        else:
            cur += ch
    if cur.strip():
        args.append(cur.strip())
    if not args or len(args) != decl + 1:
        return None
    obj = args[0]
    rest = ', '.join(args[1:])
    return '((%s *)%s)->%s(%s)' % (cls, obj, method, rest)




# ============================================================
# Register-this alias: _REG = this; _REG->x → this->x
# ============================================================

def _fix_register_this_alias(code):
    """C′ R1（复核判须修订·别名恢复）：寄存器 this 别名改写。

    边界（ev_0486）：只在别名**首次重赋值之前**折叠为 this。decomp 里常见的
    `v2 = this; ... v2 = (T *)((char *)v2 + 100); ... v2->field` 中，重赋值后的
    `v2` 是偏移后的子对象指针；若折叠成 this 会丢失位移（实测
    ScreenEffectRingNode::Destroy@0x4bf1d0：原码 `[this+0xA8]` / `pTexArray=this+0x64`，
    旧规则产出 `this->pCullObj` 读 `[this+0x44]` 且 pTexArray=this）。因此：
    - 首次重赋值（`=`/复合赋值/`++`/`--`）之前的 `alias->` / `(T*)alias` 折叠为 this；
    - 重赋值及其之后原样保留；
    - `+=`/`[` 形不动（stride/可赋性——`(char*)this +=` 语法炸实证 MatrixStack C2106）；
    - 仅当别名在折叠后的剩余代码中不再被引用（排除自身初始化赋值）才删除
      `alias = this;`，否则保留供后续偏移别名使用。"""
    m = re.search(r'^\s*(\w+)\s*=\s*this\s*;\s*$', code, re.MULTILINE)
    if m:
        alias = m.group(1)
        a = re.escape(alias)
        _after_init = code[m.end():]
        # 首次**改变值**的重赋值：再次 `alias = this;` 是重置（仍等于 this），不算边界。
        _reassign = None
        _safe_init = re.compile(r'^\s*' + a + r'\s*=\s*this\s*;\s*$')
        _mut_line = re.compile(
            r'^\s*' + a + r'\s*(?:=(?!=)|[+\-*/%&|^]=(?!=)|<<=(?!=)|>>=(?!=)|\+\+|--)')
        _offset = 0
        for _ln in _after_init.splitlines(keepends=True):
            if _mut_line.match(_ln) and not _safe_init.match(_ln):
                _reassign = _offset
                break
            _offset += len(_ln)
        _head_end = m.end() + (_reassign if _reassign is not None else len(_after_init))
        _prefix, _tail = code[:m.start()], code[_head_end:]
        # 只改写首次重赋值之前的形态：`->`/`(T*)` 改 this（安全）；赋值行本身不在折叠区
        _fold_zone = code[m.end():_head_end]
        _fold_zone = re.sub(r'\b' + a + r'\s*->', 'this->', _fold_zone)
        _fold_zone = re.sub(
            r'\(\s*([\w\s:*]+?)\s*\*\s*\)\s*' + a + r'\b(?!\s*\[)', r'(\1 *)this', _fold_zone)
        _probe = _prefix + _fold_zone + _tail   # 不含 `alias = this;` 自身
        # 仅在剩余代码完全不再引用该别名时删除初始化赋值（fail-closed：仍被引用则保留）。
        # 纯局部声明行 `T *alias; // reg` 不算使用（否则无重赋值的别名赋值永不删除）。
        _decl_rx = re.compile(
            r'^\s*[A-Za-z_][\w\s:*]*\b' + a + r'\s*(?:\[[^\]]*\])?\s*;\s*(?://.*)?$')
        _used = any(
            re.search(r'\b' + a + r'\b', _ln) and not _decl_rx.match(_ln)
            for _ln in _probe.split('\n'))
        if _used:
            code = _prefix + code[m.start():m.end()] + _fold_zone + _tail
        else:
            # 无残留引用：所有 `alias = this;` 重置行都可删（含多处重复重置）
            code = re.sub(r'[ \t]*' + a + r'\s*=\s*this\s*;\s*\n?', '', _probe)
    return code


# ============================================================
# Reference parameter restoration (gbengine &param fix)
# ============================================================

from pipeline.gen.ref_params import (  # [TOS·C2] 瘦身(E6, 复核定稿 3 件)
    _GB_REF_PARAM_TYPES, _build_var_types, _fix_single_ref_arg, _fix_ref_params)

# F81（2026-09-25）：引用参数的**实参类型**（SDK 头权威，include/gbengine）。
# 供 Case 2b 把 `*stru_XXXX`（无型数据全局被解引用作引用实参）重写为
# `*(T *)&stru_XXXX` —— MSVC6 的 T& 只绑同型左值，无 T 则 C2100。
# 键 (func, arg_idx)；未录入的组合保持原行为（保守不变）。返回类型差异
# （如 RightMultiply 的 gbMatrix4/gbQuaternion 两载）不录入，防错型。

# NOTE (F1b): 'SetAxisAngle': {0} was WRONG and has been deleted.
# `gbengine/gbengine.def` (authoritative, compiler-emitted mangled names):
#   ?SetAxisAngle@gbQuaternion@@QAEXPAUgbVec3D@@M@Z  -> (gbVec3D *, float)  = POINTER
#   ?SetAxisAngle@gbMatrix4@@QAEXPAUgbVec3D@@M@Z     -> (gbVec3D *, float)  = POINTER
#   ?SetAxisAngle@gbMatrix4@@QAEXW4gbAxis@@M@Z       -> (gbAxis, float)
#   ?SetAxisAngle@gbMatrix4@@QAEXW4gbAxis@@MM@Z      -> (gbAxis, float, float)
# `PAU` = pointer, not `AAU` = reference — contradicting the `Translate`/`Rotate`
# family this table was built for.  Treating arg 0 as a reference (a) stripped a
# required `&`, and (b) for the static form `Cls::SetAxisAngle(&this_, axis, f)`
# it consumed the `this` argument and shifted every later argument by one.
# Deleting the entry makes the pass leave `SetAxisAngle` alone, restoring the
# decompiler's own `&` (e.g. `SetAxisAngle(&v4, 0, angle)`).

# NOTE (F3): 'SetBlend': {0} was WRONG and has been deleted (修复轮 2, 任务 3 副作用).
# `gbengine/gbengine.def` (authoritative, compiler-emitted mangled names):
#   ?SetBlend@gbVisNode@@QAEXW4NodeBlend@@M@Z  -> void (NodeBlend, float) = VALUE params
#   ?GetBlend@gbVisNode@@QAE?AW4NodeBlend@@AAM@Z -> NodeBlend (float &) = ref@0, stays
# `W4NodeBlend@@` + `M` carry neither `P` (pointer) nor `A` (reference) — and
# `include/gbengine/gbVisNode.h:78` agrees: `void SetBlend(NodeBlend mode, float value);`
# vs `:79  NodeBlend GetBlend(float& outValue);`.  Task 3 (enum IAT slot sigs) made
# Hex-Rays render enum constant names at these call sites; Case 3 then dereferenced
# the constant (`*BLEND_ALPHA`) => C2100.  Same lesion class as F1b.
# Measured (修复轮 2 full-chain, 2026-10-09):
#   C2100 27→18  (the 9 SetBlend sites: CCBStage 6→0, RoleSystem 8→6, RenderTarget2 1→0)
#   total errors 1724→1721  (C2100 −9, C2664 +6 — the +6 are CCBStage's C1003-capped
#     hidden tail surfacing at L8053..L8088 (max_line 8046→8088), 'sub_445D20' family,
#     unreachable by this change, which only touches `SetBlend(` args)
#   S2 102/210 unchanged (all 3 affected units stay red for unrelated errors)
#   L1 86 (521/614, partial 374) unchanged, ratchet 85→86, no --rebaseline

# Local kinds that are positive evidence the identifier is NOT a `T` pointed at
# by the reference parameter (see the F1a gate in `_fix_single_ref_arg`).






# ============================================================
# C2440 fixups: MSVC6 strictness — pointer RHS into DWORD slots,
# and pointer/pointer assignment mismatches.
# ============================================================

# Element/pointee bases whose slots receive raw address bits (DWORD slots).
_DWORD_SLOT_BASES = frozenset((
    'unsigned long', 'unsigned int', '_DWORD', 'DWORD', 'long', 'int',
))

# Calls returning pointers that are not in decomp signatures (Win32/CRT).
# [#628] 名单迁到 fixups.json（ptr_return_funcs.data.names）；此处只负责读取。
_PTR_RETURN_FUNCS = None


def _ptr_return_names():
    global _PTR_RETURN_FUNCS
    if _PTR_RETURN_FUNCS is None:
        try:
            from ..fixups import plugin_data
        except ImportError:
            from fixups import plugin_data
        _PTR_RETURN_FUNCS = frozenset((plugin_data('ptr_return_funcs', {}) or {}).get('names', ()))
    return _PTR_RETURN_FUNCS

# IDA auto-named globals whose bare reference yields a pointer (address):
# byte_/off_/stru_/flt_/dbl_/asc_ name arrays/functions/data whose value in
# expression position is the address itself. word_/dword_ are VALUES → not here.
_IDA_PTR_GLOBAL_RE = re.compile(r'^(?:byte|off|stru|flt|dbl|asc)_[0-9A-Fa-f]+$')

# LHS forms that denote a DWORD slot (each alternative is anchored to the
# '=' that follows it, so == / != / >= can never match):
#   LODWORD(x) / BYTE1(x) / HIWORD(x) ...  — IDA byte/word/dword slot macros
#   *((_DWORD *)X + N) =       — DWORD slot by index
#   *(_DWORD *)X =             — DWORD slot by address
_SLOT_LHS_RE = re.compile(
    r'\b(?:LO|HI)?(?:BYTE|WORD|DWORD)[0-9]?\s*\([^()]*\)\s*=(?!=)'
    r'|\*\s*\(\s*\(\s*(?:_DWORD|unsigned long|unsigned int)\s*\*\s*\)[^;=]*?\)\s*=(?!=)'
    r'|\*\s*\(\s*(?:_DWORD|unsigned long|unsigned int)\s*\*\s*\)[^;=]+?\s*=(?!=)'
)

# Cast-to-pointer prefix: (T *), (unsigned int **), (int (__cdecl *)...)
_CAST_PTR_RE = re.compile(
    r'^\(\s*[A-Za-z_][\w:]*(?:\s+(?:unsigned|signed|long|short|char|int|double|float))*\s*'
    r'(?:__cdecl|__stdcall|__thiscall)?\s*\*+\s*\)'
)







_MEMBER_TYPE_INDEX = None


def _member_type(cls, member):
    """Declared type of a struct member, or None."""
    global _MEMBER_TYPE_INDEX
    if _MEMBER_TYPE_INDEX is None:
        idx = {}
        for type_name, members in store.struct_members.items():
            for _off, (mname, mtype) in members.items():
                idx.setdefault(type_name, {})[mname] = mtype
        _MEMBER_TYPE_INDEX = idx
    return _MEMBER_TYPE_INDEX.get(cls, {}).get(member)


def _sig_call_return_type(name):
    """Return-type text for 'Cls::Method' or 'Func', or None if unknown."""
    sig = store.method_sigs.get(name)
    if sig is None:
        sig = store.free_func_sigs.get(name)
    if not sig:
        return None
    m = re.match(r'^(.*?)\s*__(?:thiscall|cdecl|stdcall)\b', sig)
    if not m:
        return None
    return re.sub(r'^virtual\s+', '', m.group(1).strip()) or None


from pipeline.gen.textutil import _strip_outer_parens, rewrite_deleting_dtor_calls, strip_singleton_thunk_glue, strip_singleton_thunk_args  # [TOS C4] 单源


_GLOBAL_BASE_TYPE_MAP = None


def _global_base_type(name):
    """Struct type of a named global instance (g_X), or None."""
    global _GLOBAL_BASE_TYPE_MAP
    if _GLOBAL_BASE_TYPE_MAP is None:
        m = {}
        for _base, _end, gname, gtype in store.struct_instances:
            m[gname] = gtype
        _GLOBAL_BASE_TYPE_MAP = m
    return _GLOBAL_BASE_TYPE_MAP.get(name)


def _path_is_pointer(path, vt, ctx, array_decays=False):
    """Resolve a member access path like g_X.a.b / this->m_x / p->a.b.

    Returns True/False when decidable, None when any link is unknown.
    `array_decays` allows the final link to be an array member (e.g.
    `unsigned char[8]`) to count as a pointer: in C++ an array decays to a
    pointer to its first element in value context. Callers must pass False
    when the source text subscripts that member (an element access is a value).
    """
    parts = re.split(r'(?:->|\.)', path.strip())
    if len(parts) < 2:
        return None
    parts = [re.sub(r'\s*\[[^\]]*\]', '', p).strip() for p in parts]
    base = parts[0]
    if base == 'this':
        cls = ctx.cls_name
    else:
        cls = _global_base_type(base)
        if not cls:
            t = vt.get(base)
            if t and t.get('base'):
                cls = t['base']
    if not cls:
        return None
    last = len(parts) - 2
    for idx, member in enumerate(parts[1:]):
        if not member:
            return None
        mt = _member_type(cls, member)
        if mt is None:
            return None
        mt = str(mt).strip()
        if '*' in mt:
            return True
        if array_decays and idx == last and re.search(r'\[[^\]]*\]\s*$', mt):
            return True
        cls = re.sub(r'\s*\[[^\]]*\]\s*$', '', mt)
    return False


def _expr_is_pointer(e, vt, ctx):
    """Positive-only pointer detection.

    Returns True only when pointer-ness is provable from expression text +
    declarations; unknown forms return False (no cast inserted — a cast on a
    float/int RHS would silently change semantics, e.g. float→ulong converts
    the value instead of copying bits).
    """
    e = _strip_outer_parens(e)
    if not e:
        return False
    c0 = e[0]
    if c0 == '"' or c0 == '&':
        return True
    if c0 == '*':
        # *(T **)expr — 解引用"指针的指针"型 cast，结果必为指针（cast 内 ≥2 颗星）。
        # 注意 *(T *)expr 结果是 T 值（一颗星），不可判定，不在此列。
        m2 = re.match(r'\*\s*\(\s*[\w\s:]*\*\s*\*[\s\*]*\)', e)
        if m2:
            return True
        m = re.match(r'\*\s*(\w+)', e)
        if m:
            t = vt.get(m.group(1))
            return bool(t) and t['kind'] in ('ptr', 'fnptr')
        # `*(ptr - N)` / `*(ptr + N)`：解引用"指针的指针"型局部，结果仍是指针。
        # 2026-11-29 C2DSpark L421 `LODWORD(m_Quad.sx) = *(p_pTexture5 - 8);`
        # （p_pTexture5 声明 `gbTexture **`）——旧规则只认 `*ident`，括号+位移形态
        # 落到 False ⇒ 不补铸 ⇒ C2440。仅 stars>=2 才判指针（*单星结果是值）。
        m = re.match(r'\*\s*\(\s*([A-Za-z_]\w*)\s*(?:[-+]\s*[^()]+)?\)', e)
        if m:
            t = vt.get(m.group(1))
            return bool(t) and t.get('stars', 0) >= 2
        return False
    if _CAST_PTR_RE.match(e):
        return True
    m = re.match(r'^(%s)\b' % '|'.join(sorted(_ptr_return_names())), e)
    if m:
        return True
    # qualified member call anywhere in the expression
    m = re.search(r'([A-Za-z_]\w*)::([A-Za-z_]\w*)\s*\(', e)
    if m:
        ret = _sig_call_return_type('%s::%s' % (m.group(1), m.group(2)))
        return bool(ret) and '*' in ret
    # unqualified call at expression start
    m = re.match(r'([A-Za-z_]\w*)\s*\(', e)
    if m and '::' not in e:
        n = m.group(1)
        if n in _ptr_return_names():
            return True
        ret = _sig_call_return_type(n)
        return bool(ret) and '*' in ret
    # multi-level member path, with optional trailing subscripts:
    #   g_RoleSlotBuf.m_partyActor.m_pEquipAtt1[352 * n + 1]
    # (mid-path subscripts allowed; resolved after part-splitting)
    m = re.match(r'([\w>.\-\[\]]+?)\s*(?:\[[^\]]*\])+\s*$', e)
    if m:
        pt = _path_is_pointer(m.group(1), vt, ctx)
        if pt is not None:
            return pt
    if re.search(r'(?:->|\.)', e):
        pt = _path_is_pointer(e, vt, ctx, array_decays=('[' not in e))
        if pt is not None:
            return pt
    # subscript: base[...] keeps the base's pointer-ness
    m = re.match(r'(\w+)\s*\[', e)
    if m:
        t = vt.get(m.group(1))
        return bool(t) and t['kind'] in ('ptr', 'fnptr')
    # plain identifier
    m = re.match(r'^(\w+)$', e)
    if m:
        if _IDA_PTR_GLOBAL_RE.match(m.group(1)):
            return True
        t = vt.get(m.group(1))
        return bool(t) and t['kind'] in ('ptr', 'fnptr')
    # top-level +/- : pointer arithmetic preserves pointer-ness
    # 【批 8 回退（2026-09-29 零回归门）】箭头豁免/单星=值/歧义保守三修件全撤——
    # 生产实测真新增 2（SceneObj L292 撤载重铸 C2440 复发；CEffCustomShape L32 撤载重铸
    # 新失败）——"冗余铸"主张被生产证伪：(unsigned long) 对**指针 RHS 是载重**（隐式
    # 转换本非法）⇒ 撤铸方向不安全。教训：**撤铸同样不是恒等**（与批 5 补铸陷阱对偶）。
    depth = 0
    for i, ch in enumerate(e):
        if ch in '([':
            depth += 1
        elif ch in ')]':
            depth -= 1
        elif ch in '+-' and depth == 0 and i > 0 and e[i - 1] not in 'eE':
            return _expr_is_pointer(e[:i], vt, ctx)
    return False


def _needs_parens(e):
    """True when a cast placed at the START of `e` would bind only to the
    first operand instead of the whole expression (top-level binary op)."""
    depth = 0
    prev = None  # last non-whitespace char seen
    for i, ch in enumerate(e):
        if ch in '([':
            depth += 1
        elif ch in ')]':
            depth -= 1
        elif depth == 0 and ch in '+-*/%&|^':
            if ch == '-' and i + 1 < len(e) and e[i + 1] == '>':
                pass  # '->' arrow operator, not subtraction
            elif prev is not None and (prev.isalnum() or prev in '_)]'):
                return True  # binary operator (operand before it)
        if ch not in ' \t':
            prev = ch
    return False


def _scan_rhs_end(line, start):
    """End of the assignment RHS: first ; , ) at bracket-depth 0."""
    depth = 0
    i = start
    while i < len(line):
        ch = line[i]
        if ch in '([':
            depth += 1
        elif ch in ')]':
            if depth == 0:
                return i
            depth -= 1
        elif ch in ';,' and depth == 0:
            return i
        i += 1
    return i


def _fix_line_dword_slots(line, vt, ctx):
    if '=' not in line:
        return line
    cand = []
    for m in _SLOT_LHS_RE.finditer(line):
        # 槽位构造若位于未闭合 '[' 之内 ⇒ 它其实在下标表达式里（假阳性，
        # 如 `arr[3 * *(_DWORD *)&x] = rhs` 的真实左值是 arr），不得插 cast。
        if line.count('[', 0, m.start()) > line.count(']', 0, m.start()):
            continue
        # m.end() is right after the assignment '='
        p = m.end()
        while p < len(line) and line[p] in ' \t':
            p += 1
        cand.append(p)
    for m in re.finditer(r'\b(\w+)\s*\[[^\]]*\]\s*=(?!=)', line):
        t = vt.get(m.group(1))
        if t and t.get('kind') in ('ptr', 'array') and t.get('base') in _DWORD_SLOT_BASES:
            p = m.end()
            while p < len(line) and line[p] in ' \t':
                p += 1
            cand.append(p)
    if not cand:
        return line
    inserts = []
    for p in sorted(set(cand)):
        rhs_end = _scan_rhs_end(line, p)
        rhs = line[p:rhs_end]
        if rhs.strip().startswith('(unsigned long)'):
            continue
        if _expr_is_pointer(rhs, vt, ctx):
            inserts.append(p)
    if not inserts:
        return line
    out = line
    for p in reversed(inserts):
        rhs_end = _scan_rhs_end(out, p)
        rhs = out[p:rhs_end]
        cast = '(unsigned long)'
        if _needs_parens(rhs):
            cast += '(%s)' % rhs
            out = out[:p] + cast + out[rhs_end:]
        else:
            out = out[:p] + cast + out[p:]
    return out


# ============================================================
# NOTE: explicit-this static-call rewriting (`Cls::M(obj, rest)` →
# `((Cls *)obj)->Cls::M(rest)`) deliberately does NOT live here.
# Call-form policy is single-sourced in ast_transform.transform_oop_calls
# (the OOP stage), which already has the first-arg branches and the
# ret-N evidence gate. Stage 5 is text-level compatibility fixups only.
# ============================================================


def _fix_line_dword_store_ptr(line, vt, ptr_idents=None):
    """[#228] `*(_DWORD *)X = <指针变量>;` → `= (_DWORD)<指针变量>;`（泛型）。

    Hex-Rays 的 C 语义允许把指针直接写进 32 位整型槽；MSVC C++ 下是
    C2440（实测 UIScenePanel.cpp:761 `*(_DWORD *)v48 = v33;`，v33 来自
    `(char *)operator new(...)`）。判据只看 `vt`：RHS 是已声明指针局部才插
    cast；非指针不动。字节等价（32 位槽）。
    """
    m = re.match(r'^(\s*)\*\(\s*_DWORD\s*\*\s*\)([^=;]+?)\s*=\s*([A-Za-z_]\w*)\s*;\s*$', line)
    if not m:
        return line
    ident = m.group(3)
    t = vt.get(ident) or {}
    if t.get('kind') != 'ptr' and ident not in (ptr_idents or set()):
        return line
    return '%s*(_DWORD *)%s = (_DWORD)%s;' % (m.group(1), m.group(2).strip(), ident)


# [C2440-assign 2026-12-02] Hex-Rays 丢隐式转换的两类赋值：
#   (void *)X / (int)X 或 int 局部 → 接收方是 Win32 指针 typedef 或已知指针
#   时，MSVC6 不允许隐式转换，按接收方声明类型补显式 cast（纯类型层、字节中性）。
# 接收方类型来源：同函数局部声明（vt）；全局取 globals.h 的 extern 声明。
_PTR_TYPEDEFS = frozenset((
    'HWND', 'HINSTANCE', 'HANDLE', 'HDC', 'HDESK', 'HWINSTA', 'HBITMAP',
    'HBRUSH', 'HPEN', 'HFONT', 'HICON', 'HMENU', 'HHOOK', 'HKEY', 'HRGN',
    'HPALETTE', 'HMETAFILE', 'HGLRC', 'HMONITOR', 'HLOCAL', 'HGLOBAL',
))
_INT_BASES = frozenset((
    'int', 'unsigned int', 'long', 'unsigned long', '_DWORD', 'DWORD',
    '__int32', 'unsigned __int32', 'signed int',
))
_GLOBALS_H_TYPES = None


def _globals_h_types():
    global _GLOBALS_H_TYPES
    if _GLOBALS_H_TYPES is not None:
        return _GLOBALS_H_TYPES
    m = {}
    try:
        root = getattr(store, 'project_root', None)
        if root:
            gh = root / 'pal3' / 'src' / 'globals.h'
            if gh.exists():
                for line in gh.read_text(encoding='utf-8', errors='replace').splitlines():
                    mm = re.match(r'extern\s+(.+?)\s+(g_\w+)\s*;', line)
                    if mm:
                        m[mm.group(2)] = mm.group(1).strip()
    except Exception:
        pass
    _GLOBALS_H_TYPES = m
    return m


def _lhs_decl_type(name, vt, ctx):
    """('ptr', base, stars) / ('value', base) / None."""
    t = vt.get(name)
    if t:
        if t.get('kind') == 'ptr':
            return ('ptr', t.get('base'), t.get('stars', 1))
        if t.get('kind') == 'value':
            return ('value', t.get('base'))
        return None
    g = _globals_h_types().get(name)
    if not g:
        return None
    mm = re.match(r'(.+?)\s*(\*+)$', g)
    if mm:
        return ('ptr', mm.group(1).strip(), len(mm.group(2)))
    return ('value', g)


def _cast_text(decl):
    kind, base = decl[0], decl[1]
    if kind == 'ptr':
        return '(%s %s)' % (base, '*' * max(decl[2], 1))
    return '(%s)' % base


def _fix_line_implicit_conv_assign(line, vt, ctx):
    m = re.match(r'^(\s*)([A-Za-z_]\w*)\s*=(?!=)\s*', line)
    if not m:
        return line
    decl = _lhs_decl_type(m.group(2), vt, ctx)
    if not decl:
        return line
    kind, base = decl[0], decl[1]
    is_ptr = (kind == 'ptr') or (kind == 'value' and base in _PTR_TYPEDEFS)
    if not is_ptr:
        return line
    rhs = line[m.end():]
    cast = _cast_text(decl)
    mm = re.match(r'^\(void \*\)', rhs)
    if mm:
        return line[:m.end()] + cast + rhs[mm.end():]
    mm = re.match(r'^\(int\)', rhs)
    if mm:
        return line[:m.end()] + cast + rhs[mm.end():]
    mt = re.match(r'^([A-Za-z_]\w*)\s*(?:;|,|$)', rhs)
    if mt:
        rt = vt.get(mt.group(1))
        if rt and rt.get('kind') == 'value' and rt.get('base') in _INT_BASES:
            return line[:m.end()] + cast + rhs
    return line


_INT_SLOT_CAST_RE = re.compile(
    r'^(\s*)\*\(\s*(?:_DWORD|DWORD|unsigned long|unsigned int|int|long)\s*\*\s*\)\s*(.+?)\s*(?<![+\-*/|&%^])=(?!=)\s*(.+?);\s*$')

# [2026-12-03 #330] 只在「操作数就是 this[N]/this->Member 本身」时生效：
# 后缀链（`.m_pfather`/`->x`/`[i]`）属对象表达式，括号必须覆盖整条链，
# 前缀命中会把 `(int)(&this[3]).m_pfather` 生成出来（#328 实证 C2228）。
_OBJ_TO_INT_CAST_RE = re.compile(
    r'\(\s*(int|unsigned long|unsigned int)\s*\)\s*'
    r'((?:this\[\d+\]|this->\w+))(?!\s*(?:\.|->|\[))')

# [2026-12-03 #330] 两条规则各带独立开关（默认开），便于单条回退定位。
_STAGE5_DEREF_SLOT_PTR = True
_STAGE5_OBJ_TO_INT = True

# RHS 可证为指针值：标识符/成员访问、&expr、调用、new、cast-to-pointer（不含函数指针 cast）。
_PTR_RHS_HEAD_RE = re.compile(
    r'^(?:[A-Za-z_]\w*(?:(?:\.|->)[A-Za-z_]\w*)*|&\s*[A-Za-z_]\w*|[A-Za-z_]\w*\s*\(|new\b)')


def _rhs_provably_ptr(rhs):
    """RHS 是否可证为指针值（保守判定，证不了就返回 False）。"""
    rhs = rhs.strip()
    if not rhs:
        return False
    if rhs.startswith('('):
        depth = 0
        for i, ch in enumerate(rhs):
            if ch == '(':
                depth += 1
            elif ch == ')':
                depth -= 1
                if depth == 0:
                    cast, rest = rhs[:i + 1], rhs[i + 1:].strip()
                    if '(*' in cast.replace(' ', '') or re.search(r'__\w+', cast):
                        return False
                    return '*' in cast and bool(rest)
        return False
    return bool(_PTR_RHS_HEAD_RE.match(rhs))



def _fix_line_deref_slot_ptr_assign(line, vt, ctx):
    """`*(_DWORD *)X = <expr>;` —— 整数槽赋值统一补 `(unsigned long)`。

    Hex-Rays 在 C 语义下把指针值写进 4 字节槽时省略 cast；C++ 下 C2440。
    只对「解引用整型指针」的左值形生效（槽宽已由 _DWORD 决定，cast 字节中性）。
    """
    if not _STAGE5_DEREF_SLOT_PTR:
        return line
    m = _INT_SLOT_CAST_RE.match(line)
    if not m:
        return line
    rhs = m.group(3).strip()
    if not rhs or re.match(r'^\(\s*(?:unsigned long|unsigned int|int|long|DWORD)\s*\)$', rhs):
        return line
    # [2026-12-03 #330] RHS 必须是可证指针值；函数指针 cast 形（含 `(*`）原先
    # 被套 (unsigned long) 后丢操作数（#328 实证 CCBRoleState C2440）。
    if not _rhs_provably_ptr(rhs):
        return line
    return '%s*(%s *)%s = (unsigned long)(%s);' % (
        m.group(1), '_DWORD', m.group(2), rhs)


_PTR_INT_RHS_RE = re.compile(r'^(?:0x[0-9A-Fa-f]+|\d+)$|^(?:dword_|byte_|word_|flt_|unk_)\w+$')


def _fix_line_hex_base_subscript(line, ctx):
    """`0xHEX[i]`（HEX 是镜像地址常量）→ `(*((_DWORD *)0xHEX + (i)))`，消 C2109。

    只对 ≥0x10000 的六位以上字面量生效（小偏移多为成员偏移，不在此列）。
    """
    def repl(m):
        lit = m.group(1)
        if len(lit) < 5:
            return m.group(0)
        idx = m.group(2)
        return '(*((_DWORD *)0x%s + (%s)))' % (lit, idx)
    return re.sub(r'\b0x([0-9A-Fa-f]{5,8})\s*\[([^\[\]]+)\]', repl, line)




def _fix_line_literal_subscript(line, ctx):
    """`0xHEX[i]`（任意位数的十六进制字面量作基址）→ `(*((_DWORD *)0xHEX + (i)))`，消 C2109。

    #338 把 #333 的「≥0x10000 地址常量」扩展到任意十六进制字面量：C 里整型
    字面量不可下标，出现即 Hex-Rays 的「基址+4*i」写法。下标内部可能含嵌套
    方括号（如 `0x328[m_obj[76].m_color]`），用括号配对取完整下标。
    """
    out = []
    i = 0
    n = len(line)
    pat = re.compile(r'(?<![\w.])0x([0-9A-Fa-f]{2,8})\s*\[')
    while True:
        m = pat.search(line, i)
        if not m:
            out.append(line[i:])
            break
        out.append(line[i:m.start()])
        depth = 1
        j = m.end()
        while j < n and depth:
            if line[j] == '[':
                depth += 1
            elif line[j] == ']':
                depth -= 1
            j += 1
        if depth:
            out.append(line[m.start():])
            break
        idx = line[m.end():j-1].strip()
        out.append('(*((_DWORD *)0x%s + (%s)))' % (m.group(1), idx))
        i = j
    return ''.join(out)

def _fix_line_int_to_ptr_assign(line, vt, ctx):
    """`ptrVar = <整数>;`（或整数全局）——补指向 LHS 声明类型的 cast。"""
    m = re.match(r'^(\s*)([A-Za-z_]\w*)\s*=(?!=)\s*(.+?);\s*$', line)
    if not m:
        return line
    t = vt.get(m.group(2))
    if not (t and t.get('kind') == 'ptr' and t.get('base')):
        return line
    rhs = m.group(3).strip()
    if not _PTR_INT_RHS_RE.match(rhs):
        return line
    base = t['base']
    if not re.match(r'^[A-Za-z_][\w:]*(?:\s+(?:unsigned|signed|const|long|short|int|char))*$', base):
        return line
    cast = '(%s %s)' % (base, '*' * max(t.get('stars', 1), 1))
    return '%s%s = %s%s;' % (m.group(1), m.group(2), cast, rhs)


_BUILTIN_VALUE_TYPES = frozenset(('int', 'unsigned int', 'long', 'unsigned long',
                                  'short', 'unsigned short', 'char', 'unsigned char',
                                  'float', 'double', 'bool', 'BOOL', 'DWORD', 'BYTE',
                                  '__int64', 'unsigned __int64'))


def _fix_line_obj_to_int_cast(line, vt, ctx):
    """`(int)this[N]` / `(int)this->Member`——对象取整型是「取地址位」，
    补 `&`；只对可证为对象/结构体操作数生效（内置标量成员不动）。"""
    if not _STAGE5_OBJ_TO_INT:
        return line

    def _sub(mm):
        ty, expr = mm.group(1), mm.group(2)
        if expr.startswith('this['):
            return '(%s)(&%s)' % (ty, expr)
        member = expr.split('->', 1)[1]
        cls = None
        # 从函数体声明找不到 this 类型时，用 SDK 成员表按成员名反查
        # 只用 SDK 头按成员名查找（唯一命中才改）
        hits = []
        try:
            import os as _os
            root = _os.path.dirname(_os.path.dirname(_os.path.dirname(
                _os.path.dirname(_os.path.abspath(__file__)))))
            gdir = _os.path.join(root, 'include', 'gbengine')
            for fn in sorted(_os.listdir(gdir)):
                if not fn.endswith('.h'):
                    continue
                cur = None
                for ln in open(_os.path.join(gdir, fn), encoding='utf-8', errors='replace'):
                    cm = re.match(r'(?:class|struct)\s+(?:GBAPI\s+)?(\w+)', ln)
                    if cm and '{' in ln:
                        cur = cm.group(1)
                        continue
                    dm = re.match(r'\s+(?:GBAPI\s+|static\s+)*([A-Za-z_]\w*(?:\s+\**)?)\s+(\w+)\s*(?:\[[^\]]*\])?\s*;', ln)
                    if dm and cur and dm.group(2) == member:
                        hits.append((cur, dm.group(1).strip()))
        except Exception:
            return mm.group(0)
        types = {t.replace('struct ', '').replace(' *', '').strip() for _c, t in hits}
        if len(types) == 1:
            t = types.pop()
            if t and t not in _BUILTIN_VALUE_TYPES:
                return '(%s)(&%s)' % (ty, expr)
        return mm.group(0)

    return _OBJ_TO_INT_CAST_RE.sub(_sub, line)


def _fix_line_plain_var_assign(line, vt, ctx):
    """Statement `ident = RHS;` where the LHS is a declared local/param:

    - LHS pointer decl + provably-pointer RHS (different pointee): insert a
      cast to the LHS declared type — pointer→pointer, byte-neutral.
    - LHS DWORD-width value decl + provably-pointer RHS: insert (unsigned long)
      — the mirror of the slot rule (ptr → 32-bit int slot).
    """
    m = re.match(r'^(\s*)([A-Za-z_]\w*)\s*=(?!=)\s*', line)
    if not m:
        return line
    t = vt.get(m.group(2))
    if not t:
        return line
    rhs_start = m.end()
    rhs_end = _scan_rhs_end(line, rhs_start)
    rhs = line[rhs_start:rhs_end]
    if rhs.strip().startswith('('):
        return line
    # 2026-09-26：`vN = sub_XXXX(...);`——自由函数（无名 sub_）的返回类型
    # _expr_is_pointer 无签名可证（Hex-Rays 只在 C 语义下省略 void*→T* 的
    # cast，重导出后返回型变的站点触发 C2440）。此时 Hex-Rays 省略 cast
    # 本身即指针兼容证据 ⇒ 直接以 LHS 声明类型插 cast（指针→指针，字节中性）。
    if not _expr_is_pointer(rhs, vt, ctx):
        if t.get('kind') == 'ptr' and re.match(r'^sub_[0-9A-Fa-f]+\s*\(', rhs):
            base = t.get('base')
            if base and re.match(r'^[A-Za-z_][\w:]*$', base):
                cast = '(%s %s)' % (base, '*' * max(t.get('stars', 1), 1))
                if _needs_parens(rhs):
                    rhs = '(%s)' % rhs
                return line[:rhs_start] + cast + rhs + line[rhs_end:]
        return line
    if _needs_parens(rhs):
        rhs_wrapped = '(%s)' % rhs
    else:
        rhs_wrapped = rhs
    if t.get('kind') == 'ptr' and t.get('base'):
        base = t['base']
        # only build casts from clean type texts (defense against name leaks)
        if not re.match(r'^[A-Za-z_][\w:]*(?:\s+(?:unsigned|signed|const|long|short|int|char'
                        r'|double|float|struct|class|enum|__int8|__int16|__int32|__int64))*$', base):
            return line
        cast = '(%s %s)' % (base, '*' * max(t.get('stars', 1), 1))
        return line[:rhs_start] + cast + rhs_wrapped + line[rhs_end:]
    if t.get('kind') == 'value' and t.get('base') in _DWORD_SLOT_BASES:
        return line[:rhs_start] + '(unsigned long)' + rhs_wrapped + line[rhs_end:]
    return line


_SDK_MEMBER_INDEX = None

def _sdk_member_type(cls, member):
    """SDK（gbengine）类的成员声明类型，来自 include/gbengine/*.h（SoT）。

    ida_structs 不含 SDK 类（DLL 导入侧），成员类型只能从头文件本身取。
    按行解析 `float ScaleX; // +0x30` 形态的成员声明。不可知返回 None。
    """
    global _SDK_MEMBER_INDEX
    if _SDK_MEMBER_INDEX is None:
        import os as _os
        idx = {}
        root = _os.path.dirname(_os.path.dirname(_os.path.dirname(
            _os.path.dirname(_os.path.abspath(__file__)))))
        gdir = _os.path.join(root, 'include', 'gbengine')
        if _os.path.isdir(gdir):
            for fn in sorted(_os.listdir(gdir)):
                if not fn.endswith('.h'):
                    continue
                cur = None
                for ln in open(_os.path.join(gdir, fn), encoding='utf-8',
                               errors='replace'):
                    cm = re.match(r'(?:class|struct)\s+(?:GBAPI\s+)?(\w+)', ln)
                    if cm and '{' in ln:
                        cur = cm.group(1)
                        continue
                    dm = re.match(r'\s+(?:GBAPI\s+|static\s+|mutable\s+)*'
                                  r'([A-Za-z_][\w:]*(?:\s+)*\**)\s+(\w+)\s*(?:\[[^\]]*\])?\s*;',
                                  ln)
                    if dm and cur and not ln.strip().startswith(('virtual', '//')):
                        t = dm.group(1).strip()
                        if t and t not in ('return', 'class', 'struct'):
                            idx.setdefault(cur, {})[dm.group(2)] = t
        _SDK_MEMBER_INDEX = idx
    return _SDK_MEMBER_INDEX.get(cls, {}).get(member)


def _member_type_path(path, vt, ctx):
    """沿 `base->m1.m2` 路径解析最终成员的声明类型文本；不可知返回 None。"""
    parts = re.split(r'(?:->|\.)', path.strip())
    parts = [re.sub(r'\s*\[[^\]]*\]', '', p).strip() for p in parts]
    base = parts[0]
    if base == 'this':
        cls = ctx.cls_name
    else:
        t = vt.get(base)
        if not t or not t.get('base'):
            return None
        cls = t['base']
    mt = None
    for member in parts[1:]:
        if not member:
            return None
        # ida_structs 优先；SDK 类（DLL 导入侧不在 IDB）落 gbengine 头索引
        mt = _member_type(cls, member)
        if mt is None:
            mt = _sdk_member_type(cls, member)
        if mt is None:
            return None
        mt = re.sub(r'\s*\[[^\]]*\]\s*$', '', str(mt).strip())
        cls = mt
    return mt


def _inline_single_use_fpu_vars(code, ctx):
    """单用途 FPU 伪变量内联（FPU 批次，2026-09-26）。

    Hex-Rays 对 x87 寄存器变量恒物化成具名局部（`float v2; // st7`），但原始
    编译器让值全程驻留 x87 寄存器、fstp 直落最终目标——物化局部会让 VC6 多出
    栈槽（帧尺寸 +4/+8 ⇒ 全帧偏移错位）和多余的 fld/fstp 对。当变量恰好
    单定义、单使用、且 def→use 区间无线性外分支时，把定义表达式代入使用点并
    删除声明/定义行——VC6 随后把表达式直接算进 fstp，与原始同形。
    """
    lines = code.split('\n')
    # 收集 FPU 伪变量声明行: `  float v2; // st7`
    decl_re = re.compile(r'^(\s*)(float|double)\s+(v[A-Za-z0-9_]+);\s*//\s*st(\d+)\s*$')
    changed = True
    while changed:
        changed = False
        # 函数边界守卫（列 0 非空行 = 新顶层块起点）：var 的 decl/def/use 必须同块。
        # fid 必须在每轮 while 内重算——删除行后 lines 位移，陈旧 fid 会让后续
        # 匹配跨函数错配（UICamera C2065 事故）。
        # 标签行（`LABEL_33:`）在函数【内部】但位于列 0，会把一个函数劈成多个块
        # ⇒ def/use 计数漏数误删（StateUI C2065 事故）——fid 增量必须跳过标签行。
        fid = []
        _c = 0
        for _ln in lines:
            if _ln and not _ln[0].isspace() and _ln.strip() \
                    and not re.match(r'^[A-Za-z_][A-Za-z0-9_]*:\s*$', _ln):
                _c += 1
            fid.append(_c)
        for i, ln in enumerate(lines):
            dm = decl_re.match(ln)
            if not dm:
                continue
            var = dm.group(3)
            blk = fid[i]
            # 唯一定义行
            def_re = re.compile(r'^(\s*)%s\s*=(?!=)\s*(.+?);\s*$' % re.escape(var))
            defs = [(j, def_re.match(l2)) for j, l2 in enumerate(lines)
                    if fid[j] == blk and def_re.match(l2)]
            defs = [(j, mm) for j, mm in defs if mm]
            if len(defs) != 1:
                continue
            j, dmm = defs[0]
            if j < i:
                continue
            # 使用点按【出现次数】计数（`v12 * v12` 一行两次使用曾因按行计数
            # 被误判单用，count=1 替换后第二个 v12 成孤儿 ⇒ C2065），恰一次才内联
            use_re = re.compile(r'\b%s\b' % re.escape(var))
            uses = [(k, len(use_re.findall(l2))) for k, l2 in enumerate(lines)
                    if k not in (i, j) and fid[k] == blk and use_re.search(l2)]
            if sum(c for _, c in uses) != 1:
                continue
            k = uses[0][0]
            if k < j:
                continue
            # def→use 区间必须线性（无分支/标签），且期间不得再引用 var
            region = lines[j+1:k]
            if any(re.match(r'^\s*(if|for|while|switch|do|goto)\b|:\s*$', r2) for r2 in region):
                continue
            if any(use_re.search(r2) for r2 in region):
                continue
            expr = dmm.group(2).strip()
            # 纯度守卫：表达式含函数调用（可能有副作用）时不允许跨语句位置搬运
            # （def 在分支外、use 在分支内的内联会把调用搬进/搬出执行路径）
            if re.search(r'\w+\s*\(', expr):
                continue
            lines[k] = use_re.sub('(%s)' % expr, lines[k], count=1)
            del lines[j]
            lines.pop(i)
            changed = True
            break
    return '\n'.join(lines)


def _inline_single_use_call_receiver(code, ctx):
    """Inline a single-use pointer temp initialized by GetInstance() into its receiver.

    Hex-Rays often hoists ``Instance = Cls::GetInstance();`` before
    ``Instance->Method(args)``.  VC6 evaluates the method argument pushes before
    the receiver expression, so the original code is ``push args; call GetInstance;
    mov ecx,eax; call Method``.  Substituting the call expression back into the
    receiver restores that order (verified with VC6 /O2; see PalScript op family).
    Only single-definition / single-use pointer locals with linear def->use and
    a simple call expression (optionally cast) are touched.
    """
    lines = code.split('\n')
    decl_re = re.compile(r'^(\s*)(?:const\s+)?[A-Za-z_]\w*\s*\*+\s*([A-Za-z_]\w*)\s*;\s*(?://.*)?$')

    def _call_name(expr):
        e = expr.strip()
        while True:
            m = re.match(r'^\(\s*[A-Za-z_]\w*(?:::\w+)*\s*\*+\s*\)\s*(.*)$', e)
            if not m:
                break
            e = m.group(1).strip()
        m = re.match(r'^([A-Za-z_]\w*(?:::\w+)*)\s*\(', e)
        if not m:
            return None
        name = m.group(1)
        i = e.find('(')
        depth = 0
        for k, ch in enumerate(e[i:], i):
            if ch == '(':
                depth += 1
            elif ch == ')':
                depth -= 1
                if depth == 0:
                    return name if k == len(e) - 1 else None
        return None

    changed = True
    while changed:
        changed = False
        fid = []
        _c = 0
        for _ln in lines:
            if _ln and not _ln[0].isspace() and _ln.strip() \
                    and not re.match(r'^[A-Za-z_][A-Za-z0-9_]*:\s*$', _ln):
                _c += 1
            fid.append(_c)
        for i, ln in enumerate(lines):
            dm = decl_re.match(ln)
            if not dm:
                continue
            var = dm.group(2)
            blk = fid[i]
            def_re = re.compile(r'^(\s*)%s\s*=(?!=)\s*(.+?);\s*$' % re.escape(var))
            defs = [(j, def_re.match(l2)) for j, l2 in enumerate(lines)
                    if fid[j] == blk and def_re.match(l2)]
            defs = [(j, mm) for j, mm in defs if mm]
            if len(defs) != 1:
                continue
            j, dmm = defs[0]
            if j < i:
                continue
            call_name = _call_name(dmm.group(2))
            if call_name is None:
                continue
            # 扩展实验：GetInstance 或任意无参调用；无参调用不引入实参求值顺序风险
            if call_name.split('::')[-1] != 'GetInstance':
                _e = dmm.group(2).strip()
                while True:
                    _m = re.match(r'^\(\s*[A-Za-z_]\w*(?:::\w+)*\s*\*+\s*\)\s*(.*)$', _e)
                    if not _m:
                        break
                    _e = _m.group(1).strip()
                if not re.match(r'^[A-Za-z_]\w*(?:::\w+)*\s*\(\s*\)\s*$', _e):
                    continue
            use_re = re.compile(r'\b%s\b' % re.escape(var))
            uses = [(k, len(use_re.findall(l2))) for k, l2 in enumerate(lines)
                    if k not in (i, j) and fid[k] == blk and use_re.search(l2)]
            if sum(c for _, c in uses) != 1:
                continue
            k = uses[0][0]
            if k < j:
                continue
            if not re.search(r'\b%s\b\s*\)*\s*(?:->|\.)' % re.escape(var), lines[k]):
                continue
            um = use_re.search(lines[k])
            # Do not inline into an address-of context such as
            # ``(*(T **)&Instance)->Method()``: the replacement expression is an
            # rvalue and taking its address is invalid C++ (and not what VC6
            # generated for the original receiver temp).
            if um and lines[k][:um.start()].rstrip().endswith('&'):
                continue
            region = lines[j + 1:k]
            if any(re.match(r'^\s*(if|for|while|switch|do|goto)\b|:\s*$', r2) for r2 in region):
                continue
            if any(use_re.search(r2) for r2 in region):
                continue
            expr = dmm.group(2).strip()
            lines[k] = use_re.sub('(%s)' % expr, lines[k], count=1)
            del lines[j]
            lines.pop(i)
            changed = True
            break
    return '\n'.join(lines)


def _fix_float_literal_form(code, ctx):
    """浮点字面量形态（FPU 批次组件 3.5，2026-09-26）。

    Hex-Rays 把 x87 中间值默认定型 double，赋给 float 目标时表达式仍渲染成
    double 域（`fv = 32.0 / (double)x;`）⇒ VC6 发 fdivr qword + qword 常量
    编码，而原始是 float 域（fdivr dword + dword 常量——原始 x87 内存操作
    数尺寸即本规则的二进制证据）。当赋值目标为 float 局部变量时，把 RHS 的
    无后缀浮点字面量改写为最近 float 的 f 后缀字面量、`(double)` cast 改
    `(float)`——改写后 VC6 重新发出 float 编码，且字面量位型与原始一致。
    范围：单行赋值，目标是 **float 局部变量**（vt 表）或 **float 类型成员**
    （`path->member` / `path.member`，经 _member_type 沿路径解析成员类型）。
    """
    import struct as _struct
    vt = _build_var_types(code, ctx)
    _pmf_vars = set(re.findall(r'\(\s*\w+\s*::\*\s*(\w+)\s*\)', code))
    _int_vars = set(re.findall(r'\bint\s+([A-Za-z_]\w*)\s*;', code))
    _PTR_ALIAS = ('LPVOID','LPSTR','LPCSTR','LPDWORD','LPBYTE','LPVOID','void')
    ptr_idents = set(re.findall(r'(?:[A-Za-z_]\w*\s*\*+|LPVOID|LPSTR|LPCSTR|LPDWORD|LPBYTE)\s*([A-Za-z_]\w*)\s*[;=\[]', code))
    out = []
    _NUM = re.compile(r'(?<![\w.])(\d+\.\d+(?:[eE][+-]?\d+)?)(?![fF\w])')

    def _to_f32(mo):
        try:
            val = float(mo.group(1))
            f32 = _struct.unpack('f', _struct.pack('f', val))[0]
            return repr(f32) + 'f'
        except Exception:
            return mo.group(0)

    def _lhs_is_float(lhs_text):
        m2 = re.match(r'^([A-Za-z_]\w*)$', lhs_text)
        if m2:
            t = vt.get(m2.group(1))
            return bool(t) and t.get('base') == 'float'
        # 成员路径 `a->b.c` / `this->m_x`——最终成员声明类型为 float 即改写
        # （类型证据：ida_structs / gbengine SDK 头）；_path_is_pointer 的
        # None（路径不可知）不拦 SDK 类，直接由 _member_type_path 裁决。
        m2 = re.match(r'^([A-Za-z_][\w>.\-\[\]]*(?:->|\.)([A-Za-z_]\w*))\s*$', lhs_text)
        if m2:
            mt = _member_type_path(m2.group(1), vt, ctx)
            return bool(mt) and mt.strip() == 'float'
        # 显式 float* 左值：`*(float *)&x` / `*((float *)&x + n)`。
        if '(float *)' in lhs_text:
            return True
        # 取成员地址后索引再解引用：`*(&this->m_aTask[...].fStartTime + idx)`；
        # 最终成员类型 float 才进入（ev_0457，AddTextLabel 0x4dfe00 第二处
        # 原体 d8/d8 2d m32 操作数，对应源为 float 运算）。
        m2 = re.match(r'^\*\(\s*&\s*(.+?)(?:\s*\+.*)?\)\s*$', lhs_text)
        if m2:
            base = m2.group(1).strip()
            m3 = re.match(r'^([A-Za-z_][\w>.\-\[\]]*(?:->|\.)([A-Za-z_]\w*))$', base)
            if m3:
                mt = _member_type_path(m3.group(1), vt, ctx)
                return bool(mt) and mt.strip() == 'float'
        return False

    # 多行/取址解引用 float 左值语句整句处理（行式循环只覆盖单行普通左值）。
    _STMT_RE = re.compile(
        r'(?ms)^([ \t]*\*[^\n=]*?)(?<![=!<>])=(?!=)[ \t]*(.*?);')

    def _stmt_repl(m):
        if not _lhs_is_float(m.group(1).strip()):
            return m.group(0)
        stmt = m.group(0)
        rhs = m.group(2)
        new_rhs = _NUM.sub(_to_f32, rhs)
        if '(double)' in new_rhs:
            new_rhs = new_rhs.replace('(double)', '(float)')
        if new_rhs == rhs:
            return stmt
        rel_start = m.start(2) - m.start(0)
        rel_end = m.end(2) - m.start(0)
        return stmt[:rel_start] + new_rhs + stmt[rel_end:]

    code = _STMT_RE.sub(_stmt_repl, code)

    for line in code.split('\n'):
        # 注意：不要在 match 里消费 RHS（如 `([^=].*)$`）——m.end() 之后的
        # 文本才是 RHS，吞掉会导致空 RHS 无字面量可改。
        m = re.match(r'^(\s*)(.+?)\s*=(?!=)\s*', line)
        if m:
            if _lhs_is_float(m.group(2).strip()):
                rhs_start = m.end()
                rhs = line[rhs_start:]

                new_rhs = _NUM.sub(_to_f32, rhs)
                if '(double)' in new_rhs:
                    new_rhs = new_rhs.replace('(double)', '(float)')
                if new_rhs != rhs:
                    line = line[:rhs_start] + new_rhs
        out.append(line)
    return '\n'.join(out)


def _fix_singleton_byvalue_decls(code):
    """RETIRED (ev_0477): by-value -> pointer declaration rewrite was speculative.

    Changing a local's type/lifetime from a gbSingleton value to a pointer is not
    an equivalence proof; it was based on a PDB hint and current generated corpus
    has zero hits.  Keep the source as decompiled and require annotation evidence
    if this shape recurs.
    """
    return code


_PMF_INT_CAST_RE = re.compile(
    r'\((unsigned long|int|char|unsigned int)\)\s*(&?\s*[A-Za-z_]\w*\s*::\s*[A-Za-z_]\w*)\b')
_PMF_FNPTR_CAST_RE = re.compile(
    r'\((?:unsigned long|int|char)\)\s*\(\s*[A-Za-z_][\w\s\*\(\),]*\)\s*'
    r'([A-Za-z_]\w*\s*::\s*[A-Za-z_]\w*)\b')
_PMF_VAR_CAST_RE = re.compile(r'\((char|int|unsigned long)\)\s*([A-Za-z_]\w*)\b')
_PMF_LOBYTE_LHS_RE = re.compile(r'LOBYTE\(\s*([A-Za-z_]\w*)\s*\)\s*=')
# ------------------------------------------------------------
# [PMF Stage A] 成员函数指针/地址目标的 fail-closed resolver
#
# 重载 PMF 的逐站点目标地址来自 annotation 层
# `methods[*].pmf_call_sites`（site_va/target/kind；列表顺序=生成源码出现顺序）。
# 本模块不再保存逐函数站点表/逐目标签名表；目标签名由目标方法 annotation 的
# sig_model 推导，重载歧义只能由调用方 annotation 的站点证据消除。
_PMF_OVERLOAD_OCC_RE = re.compile(
    r'_PmfToInt\(\s*(?:\((?:[^()]|\([^()]*\))*\)\s*)?&?\s*'
    r'(?P<qual>[A-Za-z_]\w*(?:::[A-Za-z_]\w*)+)\s*\)'
)

_PMF_TARGET_CATALOG = None


def _clear_pmf_target_catalog():
    """测试隔离用；生产进程内 annotation 不变，缓存一次即可。"""
    global _PMF_TARGET_CATALOG
    _PMF_TARGET_CATALOG = None


def _norm_pmf_addr(a):
    try:
        return hex(int(str(a), 0))
    except Exception:
        return str(a).strip().lower()


def _pmf_target_catalog():
    global _PMF_TARGET_CATALOG
    if _PMF_TARGET_CATALOG is not None:
        return _PMF_TARGET_CATALOG
    av = _annotation_view()
    excluded = set()
    try:
        de = av.load_annotation_json('domain_exclude.json') or {}
        excluded = set((de.get('classes') or {}).keys())
    except Exception:
        excluded = set()
    catalog = {}
    try:
        items = av.iter_structs(None, store)
    except Exception:
        items = ()
    for _p, d in items:
        if not isinstance(d, dict):
            continue
        cls = d.get('name') or d.get('class')
        if not cls:
            continue
        methods = {}
        for addr, m in (d.get('methods') or {}).items():
            if not isinstance(m, dict):
                continue
            name = getattr(av, 'strip_ovl', lambda x: x)(m.get('name') or '')
            flags = m.get('flags') or []
            if isinstance(flags, str):
                flags = {flags}
            else:
                flags = set(flags)
            methods.setdefault(name, []).append({
                'addr': _norm_pmf_addr(addr), 'flags': flags,
                'name': name, 'sig_model': m.get('sig_model'),
            })
        vt_addrs = set()
        for vt in d.get('vtables') or []:
            if not isinstance(vt, dict):
                continue
            for slot in vt.get('slots') or []:
                if isinstance(slot, dict) and slot.get('addr'):
                    vt_addrs.add(_norm_pmf_addr(slot['addr']))
        catalog[cls] = {
            'bases': d.get('bases') or [],
            'methods': methods,
            'vt_addrs': vt_addrs,
        }
    _PMF_TARGET_CATALOG = (excluded, catalog)
    return _PMF_TARGET_CATALOG



_PMF_VAR_ASSIGN_RE = re.compile(r'^\s*(v\d+)\s*=\s*([A-Za-z_]\w*)::([A-Za-z_]\w*)\s*;\s*$')


def _find_matching_paren(text, open_idx):
    depth = 0
    quote = None
    i = open_idx
    while i < len(text):
        ch = text[i]
        if quote is not None:
            if ch == '\\':
                i += 2
                continue
            if ch == quote:
                quote = None
        else:
            if ch in ('"', "'"):
                quote = ch
            elif ch == '(':
                depth += 1
            elif ch == ')':
                depth -= 1
                if depth == 0:
                    return i
        i += 1
    return -1


def _split_first_arg(args):
    """Split a call argument list into (first_arg, rest).

    Empty argument list returns (None, None); a single non-empty argument
    returns (arg, ''). This is required by PMF call expansion (object-only
    calls are common).
    """
    depth = 0
    quote = None
    i = 0
    while i < len(args):
        ch = args[i]
        if quote is not None:
            if ch == '\\':
                i += 2
                continue
            if ch == quote:
                quote = None
        else:
            if ch in ('"', "'"):
                quote = ch
            elif ch in '([{':
                depth += 1
            elif ch in ')]}':
                depth -= 1
            elif ch == ',' and depth == 0:
                return args[:i], args[i + 1:].lstrip()
        i += 1
    if not args.strip():
        return None, None
    return args.strip(), ''


def _mask_noncode(text):
    """Blank string/char literals and comments while preserving length/newlines.

    Used for token position proofs and call discovery; replacements are still
    applied to the original text at the same offsets.
    """
    out = list(text)
    i = 0
    n = len(text)
    state = None
    quote = None
    while i < n:
        ch = text[i]
        if state == 'line':
            if ch == '\n':
                state = None
            else:
                out[i] = ' '
            i += 1
            continue
        if state == 'block':
            if text.startswith('*/', i):
                out[i] = ' '
                out[i + 1] = ' '
                i += 2
                state = None
                continue
            if ch != '\n':
                out[i] = ' '
            i += 1
            continue
        if quote is not None:
            if ch == '\\' and i + 1 < n:
                out[i] = ' '
                if text[i + 1] != '\n':
                    out[i + 1] = ' '
                i += 2
                continue
            if ch == quote:
                out[i] = ' '
                quote = None
            elif ch != '\n':
                out[i] = ' '
            i += 1
            continue
        if text.startswith('//', i):
            out[i] = ' '
            out[i + 1] = ' '
            i += 2
            state = 'line'
            continue
        if text.startswith('/*', i):
            out[i] = ' '
            out[i + 1] = ' '
            i += 2
            state = 'block'
            continue
        if ch in ('"', "'"):
            out[i] = ' '
            quote = ch
        i += 1
    return ''.join(out)


def _apply_code_spans(code, spans):
    """Apply non-overlapping (start, end, replacement) spans right-to-left."""
    for start, end, repl in sorted(spans, key=lambda x: x[0], reverse=True):
        code = code[:start] + repl + code[end:]
    return code


def _fix_pmf_var_calls(code):
    """Expand `vN = Cls::Method; ... vN(obj, args)` / member-pointer calls.

    Fail-closed: only variables whose every non-declaration/non-assignment
    reference is a direct `vN(args)` call or a recognisable
    `(((T *)(obj))->*vN)(args)` call are expanded; any other assignment form,
    value use, address use, `(*vN)` call or non-expandable direct call skips
    the variable. String literals and comments are masked for all proofs and
    searches, so they are never rewritten.
    """
    initial_vars = []
    for line in _mask_noncode(code).split('\n'):
        m = _PMF_VAR_ASSIGN_RE.match(line)
        if m and m.group(1) not in initial_vars:
            initial_vars.append(m.group(1))

    member_rx = None
    for var in initial_vars:
        lines = code.split('\n')
        masked = _mask_noncode(code)
        masked_lines = masked.split('\n')
        recs = []
        assign_lines = set()
        for idx, line in enumerate(masked_lines):
            m = _PMF_VAR_ASSIGN_RE.match(line)
            if m and m.group(1) == var:
                recs.append((m.group(2), m.group(3)))
                assign_lines.add(idx)
        if not recs or any(r != recs[0] for r in recs):
            continue
        cls, meth = recs[0]

        # Expandable direct calls (object-only and multi-arg).
        direct_rx = re.compile(r'(?<![\w.*&>])' + re.escape(var) + r'\s*\(')
        direct_positions = set()
        direct_spans = []
        for m in direct_rx.finditer(masked):
            lp = masked.find('(', m.start())
            rp = _find_matching_paren(masked, lp)
            if rp < 0:
                continue
            first, rest = _split_first_arg(code[lp + 1:rp])
            if first is None or not first.strip():
                continue
            direct_positions.add(m.start())
            direct_spans.append((m.start(), rp + 1, first, rest))

        # Member-pointer call shape from stage4: `(((T *)(obj))->*vN)(args)`.
        member_rx = re.compile(
            r'\(\(\s*\([^()]*\)\s*\(([^()]*)\)\s*\)\s*->\*\s*'
            + re.escape(var) + r'\s*\)\s*\(')
        member_positions = set()
        member_spans = []
        for m in member_rx.finditer(masked):
            varpos = m.start() + m.group(0).rfind(var)
            lp = m.end() - 1
            rp = _find_matching_paren(masked, lp)
            if rp < 0:
                continue
            member_positions.add(varpos)
            member_spans.append((m.start(), rp + 1, m.group(1).strip(), code[lp + 1:rp]))

        if not direct_positions and not member_positions:
            continue

        offsets = []
        off = 0
        for line in lines:
            offsets.append(off)
            off += len(line) + 1
        decl_rx = re.compile(
            r'^\s*[A-Za-z_][^;]*\(\s*(?:[A-Za-z_]\w*::)?(?:__thiscall\s+)?\*\s*'
            + re.escape(var) + r'\s*\)\s*\([^;]*\);\s*(?://.*)?$')
        token_rx = re.compile(r'(?<![\w.])' + re.escape(var) + r'(?![\w])')
        safe = True
        for idx, line in enumerate(masked_lines):
            if idx in assign_lines:
                continue
            if decl_rx.match(line):
                continue
            for m in token_rx.finditer(line):
                pos = offsets[idx] + m.start()
                if pos in direct_positions or pos in member_positions:
                    continue
                safe = False
                break
            if not safe:
                break
        if not safe:
            continue

        # Validate all expansions before deleting assignments: any
        # overlapping/unexpandable span skips the whole variable and leaves
        # the original assignment+call untouched (fail-closed).
        spans = []
        for start, end, obj, args in member_spans:
            spans.append((start, end,
                          '((%s *)(%s))->%s::%s(%s)' % (cls, obj, cls, meth, args)))
        for start, end, first, rest in direct_spans:
            spans.append((start, end,
                          '((%s *)(%s))->%s::%s(%s)' % (cls, first.strip(), cls, meth, rest)))
        if not spans:
            continue
        spans.sort(key=lambda x: x[0])
        if any(spans[i][1] > spans[i + 1][0] for i in range(len(spans) - 1)):
            continue
        code = _apply_code_spans(code, spans)
        # Remove the consistent bare assignments only after every expansion
        # span has been validated and applied.
        code = re.sub(
            r'^[ \t]*' + re.escape(var) + r'[ \t]*=[ \t]*' + re.escape(cls) + r'::' + re.escape(meth) + r'[ \t]*;[ \t]*\n',
            '', code, flags=re.M)
    return code


def _pmf_annotated_method_names():
    """Annotated non-virtual, non-ctor/dtor, non-overloaded PMF targets."""
    _excluded, catalog = _pmf_target_catalog()
    out = set()
    for cls, info in catalog.items():
        vt_addrs = info.get('vt_addrs') or set()
        for m, entries in (info.get('methods') or {}).items():
            if len(entries) != 1:
                continue
            ent = entries[0]
            if ent['flags'] & {'ctor', 'dtor'}:
                continue
            if ent['addr'] in vt_addrs:
                continue
            out.add(cls + '::' + m)
    return out


def _fix_pmf_annotated_assignments(code, names, is_overloaded=None):
    """Rewrite Hex-Rays PMF-name casts in assignments for annotated methods."""
    if is_overloaded is None:
        is_overloaded = _pmf_is_overloaded
    def repl(m):
        if m.group(1) in names and not is_overloaded(m.group(1)):
            return '= _PmfToInt(&' + m.group(1) + ')'
        return m.group(0)
    code = re.sub(
        r'= \((?:unsigned int|void) \( \*\)\([^)]*\)\)([A-Za-z_]\w*::[A-Za-z_]\w*)\b(?!\s*\()',
        repl, code)
    code = re.sub(
        r'= \(unsigned long\)\((?:unsigned int|void) \( \*\)\([^)]*\)\)([A-Za-z_]\w*::[A-Za-z_]\w*)\b(?!\s*\()',
        repl, code)
    return code


def _fix_pmf_annotated_compares(code, names, is_overloaded=None):
    """Rewrite annotated non-overloaded PMF compares to pre-_PmfToInt form."""
    if is_overloaded is None:
        is_overloaded = _pmf_is_overloaded
    def repl(m):
        rhs = m.group(2)
        if rhs in names and not is_overloaded(rhs):
            return '%s (unsigned long)&%s' % (m.group(1), rhs)
        return m.group(0)
    return re.sub(
        r'(==|!=)\s*([A-Za-z_]\w*::[A-Za-z_]\w*)\b(?!\s*\()',
        repl, code)


def _pmf_caller_has_site(qualified, ctx):
    """True when current caller annotation has pmf_call_sites for target."""
    if ctx is None:
        return False
    cls = getattr(ctx, 'cls_name', None)
    meth = getattr(ctx, 'method_name', None)
    if not cls or not meth:
        return False
    qcls, sep, qmeth = str(qualified or '').partition('::')
    if not sep or not qcls or not qmeth:
        return False
    _excluded, catalog = _pmf_target_catalog()
    info = catalog.get(qcls)
    if not info:
        return False
    addrs = {e.get('addr') for e in ((info.get('methods') or {}).get(qmeth) or [])}
    if not addrs:
        return False
    try:
        sites = _annotation_view().method_call_sites(cls, meth, store=getattr(ctx, 'store', None))
    except Exception:
        return False
    for site in sites or []:
        if isinstance(site, dict) and _norm_pmf_addr(site.get('target')) in addrs:
            return True
    return False


def _pmf_target_safe(qualified, allow_overload=False, ctx=None):
    """True => target is non-virtual/non-ctor PMF output candidate.

    Overloaded targets require allow_overload=True AND the current caller's
    annotation pmf_call_sites to contain that target; global evidence or a
    caller-less context fails closed.
    """
    if not qualified:
        return False
    cls, sep, meth = qualified.partition('::')
    if not sep or not cls or not meth:
        return False
    excluded, catalog = _pmf_target_catalog()
    if cls in excluded:
        return False
    info = catalog.get(cls)
    if not info:
        return False
    if meth == cls or meth == '~' + cls:
        return False
    entries = (info.get('methods') or {}).get(meth) or []
    if not entries:
        return False
    if len(entries) != 1 and not (allow_overload and _pmf_caller_has_site(qualified, ctx)):
        return False
    vt_addrs = info.get('vt_addrs') or set()
    for ent in entries:
        if ent['flags'] & {'ctor', 'dtor'}:
            return False
        if ent['addr'] in vt_addrs:
            return False
    return True


def _pmf_is_overloaded(qualified):
    cls, sep, meth = str(qualified or '').partition('::')
    if not sep or not cls or not meth:
        return False
    _excluded, catalog = _pmf_target_catalog()
    info = catalog.get(cls)
    if not info:
        return False
    return len((info.get('methods') or {}).get(meth) or []) > 1


def _pmf_target_info_by_addr(target):
    """Resolve one target VA to (class, method, entry) via annotation catalog.

    ICF/duplicate addresses are rejected (fail-closed) rather than guessed.
    """
    excluded, catalog = _pmf_target_catalog()
    addr = _norm_pmf_addr(target)
    hits = []
    for cls, info in catalog.items():
        for name, entries in (info.get('methods') or {}).items():
            for ent in entries:
                if ent.get('addr') == addr:
                    hits.append((cls, name, ent))
    if len(hits) != 1:
        return None
    return hits[0]


def _pmf_signature_from_entry(cls, name, ent):
    """Derive concrete PMF C++ type from target method's sig_model; fail closed."""
    sm = ent.get('sig_model')
    if not isinstance(sm, dict) or sm.get('pending') or sm.get('varargs') is not False:
        return None
    ret = sm.get('return')
    cc = sm.get('cc')
    params = sm.get('params')
    if not isinstance(ret, str) or not ret.strip():
        return None
    if not isinstance(cc, str) or not cc.strip():
        return None
    if not isinstance(params, list):
        return None
    ptypes = []
    for p in params:
        if not isinstance(p, dict):
            return None
        t = p.get('type')
        if not isinstance(t, str) or not t.strip():
            return None
        ptypes.append(t.strip())
    return '%s (__%s %s::*)(%s)' % (ret.strip(), cc.strip(), cls, ', '.join(ptypes))


def _protect_cpp_noncode(text):
    """把 C/C++ 注释与字符串/字符字面量替换成占位符，行结构保持。

    返回 (protected, restores)。多行块注释按行拆成多个占位符并保留换行。
    仅用于需要“只在代码里改写”的 PMF 规则，不改变其它 stage5 规则。
    """
    out = []
    restores = []
    code_buf = []
    n = len(text)
    i = 0

    def flush_code():
        if code_buf:
            out.append(''.join(code_buf))
            code_buf.clear()

    def emit_noncode(span):
        flush_code()
        parts = span.split('\n')
        for k, part in enumerate(parts):
            if part:
                ph = '\x01P3PMF%d\x01' % len(restores)
                restores.append((ph, part))
                out.append(ph)
            if k < len(parts) - 1:
                out.append('\n')

    while i < n:
        if text.startswith('//', i):
            j = text.find('\n', i)
            if j < 0:
                j = n
            emit_noncode(text[i:j])
            i = j
            continue
        if text.startswith('/*', i):
            j = text.find('*/', i + 2)
            j = n if j < 0 else j + 2
            emit_noncode(text[i:j])
            i = j
            continue
        c = text[i]
        if c in ('"', "'"):
            q = c
            j = i + 1
            while j < n:
                if text[j] == '\\':
                    j += 2
                    continue
                if text[j] == q:
                    j += 1
                    break
                j += 1
            emit_noncode(text[i:j])
            i = j
            continue
        code_buf.append(c)
        i += 1
    flush_code()
    return ''.join(out), restores


def _restore_cpp_noncode(text, restores):
    for ph, orig in restores:
        text = text.replace(ph, orig)
    return text

def _fix_line_addr_of_member_call(line):
    """RETIRED (#addr_of_member_call): 旧规则按形态删除 `(unsigned long)&`
    并改写 `Cls::Call()->member`，可能与真实表达式语义不符。没有二进制/ABI
    证据；退出该投机改写，保留原行让编译/链接 fail-closed。"""
    return line


# ------------------------------------------------------------
# [#519] PMF 与整数比较 / _this 与整数比较：按位面统一
# 只在「比较」表达式里触发；不做赋值、不碰实参、不按函数名/地址特例。
# 开关：hardcode_policies.json → bitcast_rules（默认 enabled）。
# ------------------------------------------------------------
def _pmf_ref_is_method(expr, ctx):
    """`Cls::Member` 是否为本工程已知成员方法（store.method_sigs 键）。"""
    store = getattr(ctx, 'store', None)
    if store is None:
        return False
    e = expr.strip()
    m = re.match(r'^([A-Za-z_]\w*)::(~?[A-Za-z_]\w*)$', e)
    if not m:
        return False
    key = '%s::%s' % (m.group(1), m.group(2).lstrip('~'))
    if not _pmf_target_safe(key, allow_overload=True, ctx=ctx):
        return False
    return key in getattr(store, 'method_sigs', {})


def _fix_line_pmf_compare_bits(line, ctx):
    """[#519] `X == Cls::Method` / `Cls::Method != X` / `!Cls::Method`
    ⇒ 两侧按 unsigned long 位面比较：`(unsigned long)(X) == _PmfToInt(&Cls::Method)`、
    `!_PmfToInt(&Cls::Method)`。只认「PMF 与简单整数表达式」这一比较形。"""
    if (hardcode_policies.bitcast_rule('pmf_compare_int') is None
            or os.environ.get('PAL3_DISABLE_519_PMFCMP') == '1'):
        return line
    changed = False

    def _pmf_arg(m):
        nonlocal changed
        rhs = m.group('rhs')
        if not _pmf_ref_is_method(rhs, ctx):
            return m.group(0)
        lhs = m.group('lhs').strip()
        if '::' in lhs or lhs.endswith(')'):
            # LHS 已是函数指针 cast/PMF 表达式时不在这里改，留给其它规则
            return m.group(0)
        changed = True
        return '%s(unsigned long)(%s) %s _PmfToInt(&%s)' % (
            m.group('ind'), lhs, m.group('op'), rhs)

    _CMP_RE = re.compile(
        r'^(?P<ind>\s*(?:if|while)\s*\(\s*)(?P<lhs>[^()=!<>]+?)\s*'
        r'(?P<op>==|!=)\s*(?P<rhs>[A-Za-z_]\w*::~?[A-Za-z_]\w*)(?!\w)(?!\s*\()')
    line = _CMP_RE.sub(_pmf_arg, line)

    def _bang(m):
        nonlocal changed
        if not _pmf_ref_is_method(m.group(1), ctx):
            return m.group(0)
        changed = True
        return '!_PmfToInt(&%s)' % m.group(1)

    line = re.sub(r'(?<![!=\w])!([A-Za-z_]\w*::~?[A-Za-z_]\w*)(?!\w)(?!\s*\()',
                  _bang, line)
    return line


def _fix_line_this_compare_bits(line, ctx):
    """[#519] `(int **)v1[1][1] != (unsigned long)v1` /
    `*(int **)(...) != (unsigned long)x` ⇒ 指针侧按 `unsigned long` 位面比较。"""
    if (hardcode_policies.bitcast_rule('this_compare_int') is None
            or os.environ.get('PAL3_DISABLE_519_THISCMP') == '1'):
        return line
    out = line
    # 形1：`(int **)EXPR <op> (unsigned long)Y` → `(unsigned long)EXPR <op> (unsigned long)Y`
    out = re.sub(r'\(int \*\*\)\s*([A-Za-z_]\w*(?:\[\d+\])*(?:\[\d+\])*)\s*(==|!=)\s*(\(unsigned long\))',
                 r'(unsigned long)\1 \2 \3', out)
    # 形2：`*(int **)(EXPR) <op> (unsigned long)Y` → `(unsigned long)(*(int **)(EXPR)) <op> (unsigned long)Y`
    out = re.sub(r'(?P<ind>\s*(?:if|while)\s*\(\s*)(?P<lhs>\*\(\s*int \*\*\s*\)\s*\((?:[^()]|\((?:[^()]|\((?:[^()]|\([^()]*\))*\))*\))*\))\s*(?P<op>==|!=)\s*(?P<rhs>\(unsigned long\)[^)\s]+)',
                 lambda m: '%s(unsigned long)(%s) %s %s' % (m.group('ind'), m.group('lhs'), m.group('op'), m.group('rhs')),
                 out)
    return out


def _fix_line_pmf_int_cast_core(line, vt, ctx, pmf_vars=None, int_vars=None):
    """[C2440 pmf->int] MSVC6 不允许成员函数指针直接转整数（C2440 'type cast'）。
    合法形=经 union 取位（_PmfToInt<T>，定义在 globals.h）。只按「表达式是
    成员函数指针/目标是整数」判定，不按函数名或单元名。"""
    changed = False
    pmf_vars = pmf_vars or set()
    int_vars = int_vars or set()
    # 负向断言必须两道：(?!\w) 阻止 \w+ 回退到标识符中间（否则 `X::GetInstance()`
    # 会退成 `X::GetInstanc` 再命中，产出 `_PmfToInt(&X::GetInstanc)e()` —— C2039）；
    # (?!\s*\() 再挡「后面紧跟调用括号」的成员函数地址。
    _RX = re.compile(r'\((unsigned long|unsigned int|unsigned char|int|char|DWORD|WORD|BYTE)\)'
                     r'\s*(?:\((?:[^()]|\([^()]*\))*\)\s*)?(&?)\s*'
                     r'([A-Za-z_]\w*::(?:operator\s*[-+*/%=!<>&|^~]+|~?\w+))(?!\w)(?!\s*\()')
    _RX_PAREN = re.compile(r'\((unsigned long|unsigned int|unsigned char|int|char|DWORD|WORD|BYTE)\)'
                           r'\s*\(\s*(&?)\s*'
                           r'([A-Za-z_]\w*::(?:operator\s*[-+*/%=!<>&|^~]+|~?\w+))(?!\w)\s*\)(?!\s*\()')
    def _rx_sub(m):
        q = m.group(3)
        if _pmf_target_safe(q, allow_overload=True, ctx=ctx):
            return '_PmfToInt(&%s)' % q
        # fail-closed: 非安全/未知目标不转 _PmfToInt；额外圆括号同时挡住
        # 后续 fnptr_name_cast / fnptr_pmf_address 的宽松正则再次把它吞掉。
        return '(%s)(%s%s)' % (m.group(1), m.group(2), q)
    def _paren_sub(m):
        # `(unsigned int)(CEffGrid::ProcCommonTask)` 是 Hex-Rays 常见形；
        # 目标同样必须逐目标验证（helper/low4/safe），否则原样 fail-closed。
        q = m.group(3)
        if _pmf_target_safe(q, allow_overload=True, ctx=ctx):
            return '_PmfToInt(&%s)' % q
        return m.group(0)
    line2 = _RX_PAREN.sub(_paren_sub, line)
    line2 = _RX.sub(_rx_sub, line2)
    if line2 != line:
        changed = True
    def _sub_lob(m):
        nonlocal changed
        var = m.group(1)
        if var not in pmf_vars and '::*' not in str(vt.get(var, '')):
            return m.group(0)
        changed = True
        return '*((unsigned char *)&%s) =' % var
    line2 = re.sub(r'LOBYTE\((\w+)\)\s*=', _sub_lob, line2)
    def _sub_ret(m):
        nonlocal changed
        ty, var = m.group(1), m.group(2)
        if var not in pmf_vars and '::*' not in str(vt.get(var, '')):
            return m.group(0)
        changed = True
        return 'return *((%s *)&%s);' % (ty, var)
    line2 = re.sub(r'return \((char|unsigned long|unsigned int)\)(\w+);', _sub_ret, line2)
    # 裸赋值：整数变量 = Cls::Member; -> var = _PmfToInt(&Cls::Member);
    def _sub_bare_assign(m):
        nonlocal changed
        var, rhs = m.group(1), m.group(2)
        if not _pmf_target_safe(rhs, allow_overload=True, ctx=ctx):
            return m.group(0)
        ty = str(vt.get(var, ''))
        if '::*' in ty:
            return m.group(0)
        if not re.search(r'\b(int|long|char|short|unsigned|DWORD|BYTE|BOOL)\b', ty):
            return m.group(0)
        changed = True
        return '%s = _PmfToInt(&%s);' % (m.group(0).split('=')[0].rstrip(), rhs)
    def _sub_bare(m):
        nonlocal changed
        var, rhs = m.group(2), m.group(3)
        if not _pmf_target_safe(rhs, allow_overload=True, ctx=ctx):
            return m.group(0)
        t = vt.get(var)
        if isinstance(t, dict) and t.get('kind') == 'ptr':
            base = str(t.get('base') or '')
            if base in ('void', 'char') and t.get('stars') == 1:
                changed = True
                return '%s%s = (void *)_PmfToInt(&%s);' % (m.group(1), var, rhs)
            return m.group(0)
        if (var in int_vars or
                (isinstance(t, str) and re.search(r'\b(int|long|char|short|unsigned|DWORD|BYTE|BOOL|_DWORD|_BYTE)\b', t))):
            changed = True
            return '%s%s = _PmfToInt(&%s);' % (m.group(1), var, rhs)
        return m.group(0)
    line2 = re.sub(r'^(\s*)([A-Za-z_]\w*)\s*=\s*((?:[A-Za-z_]\w*::)+[A-Za-z_~]\w*)\s*;\s*$',
                   _sub_bare, line2)
    # 比较：X == _PmfToInt(pmf) -> (unsigned long)(X) == _PmfToInt(pmf)
    m_eq = re.search(r'^(\s*(?:if|while)\s*\(\s*)(.+?)(\s*==\s*_PmfToInt\()', line2)
    if m_eq:
        line2 = line2[:m_eq.start(2)] + '(unsigned long)(' + m_eq.group(2) + ')' + line2[m_eq.end(2):]
        changed = True
    line2 = _fix_line_pmf_compare_bits(line2, ctx)
    line2 = _fix_line_this_compare_bits(line2, ctx)
    return line2


def _fix_line_pmf_int_cast(line, vt, ctx, pmf_vars=None, int_vars=None):
    """PMF 行级 fixer 的注释/字符串隔离入口。

    先保护注释与字符串字面量，再运行只改代码的 core；历史生成的
    `/* TODO: (int)Class::Method */` 因此不会被二次改写。
    """
    protected, restores = _protect_cpp_noncode(line)
    out = _fix_line_pmf_int_cast_core(protected, vt, ctx, pmf_vars, int_vars)
    return _restore_cpp_noncode(out, restores)


def _normalize_int16_spelling(code):
    """统一 `__int16` 族拼写为 `short` 族，消 C2664 的「同 ABI 异写法」参数拒绝。

    VC6 把 `unsigned short *` 与 `unsigned __int16 *` 当不同类型（C2664），但
    ABI 完全一致。生成器从 typedef/注解两侧各自渲染，调用点与形参声明拼写
    不同就报 C2664。此处只做拼写归一，不改类型语义。
    """
    code = re.sub(r'\bunsigned\s+__int16\b', 'unsigned short', code)
    code = re.sub(r'\bsigned\s+__int16\b', 'short', code)
    code = re.sub(r'\b__int16\b', 'short', code)
    return code



# ------------------------------------------------------------
# [#370] enum 成员赋整型常量 ⇒ 补枚举 cast（C2440 最大族）
# 数据驱动：从 data/annotations/enums.json + structs/*.json 收集
# 「成员名→枚举类型」（含 inline struct/union 嵌套成员）；只在 LHS
# 末段标识符命中该表且 RHS 是整型常量时生效，不按类名/地址写死。
# ------------------------------------------------------------
_ENUM_MEMBER_TYPES = None

def _enum_member_types():
    global _ENUM_MEMBER_TYPES
    if _ENUM_MEMBER_TYPES is not None:
        return _ENUM_MEMBER_TYPES
    import json, glob
    enum_names = set()
    try:
        with open(_annotation_path('enums.json'), encoding='utf-8') as f:
            enums = json.load(f)
        enum_names |= set(enums.keys())
    except Exception:
        pass
    mapping = {}
    def add_member(mname, mtype):
        if isinstance(mtype, str):
            if mtype in enum_names and mname:
                mapping.setdefault(mname, mtype)
        elif isinstance(mtype, dict):
            for k in ('struct', 'union'):
                for mm in (mtype.get(k) or []):
                    add_member(mm.get('name'), mm.get('type'))
    def walk(members):
        for m in (members or {}).values():
            if isinstance(m, dict):
                add_member(m.get('name'), m.get('type'))
    for fp in glob.glob(_annotation_path('structs', '*.json')):
        try:
            with open(fp, encoding='utf-8') as f:
                d = json.load(f)
        except Exception:
            continue
        walk(d.get('known_members') or d.get('data_members') or {})
    _ENUM_MEMBER_TYPES = mapping
    return mapping

_ASG_CONST_RE = re.compile(r'^(\s*)([^=;]+?)\s*=\s*(-?(?:0[xX][0-9A-Fa-f]+|\d+))\s*;\s*$')
_LAST_IDENT_RE = re.compile(r'([A-Za-z_]\w*)(?:\s*\[[^\]]*\])*\s*$')

def _fix_line_enum_const_assign(line):
    """#370：LHS 末段是枚举类型成员、RHS 是整型常量 ⇒ `= (Enum)(rhs);`。"""
    if '=' not in line or ';' not in line:
        return line
    m = _ASG_CONST_RE.match(line)
    if not m:
        return line
    lhs = m.group(2).strip()
    mm = _LAST_IDENT_RE.search(lhs)
    if not mm:
        return line
    et = _enum_member_types().get(mm.group(1))
    if not et:
        return line
    return f"{m.group(1)}{lhs} = ({et})({m.group(3)});"


_ASG_ANY_RE = re.compile(r'^(\s*)([^=;]+?)\s*=\s*(.+?)\s*;\s*$')


def _fix_line_enum_rhs_cast(line, vt):
    """#370：LHS 末段是枚举成员、RHS 是变量/调用等非常量整型表达式 ⇒ `(Enum)(rhs)`。

    与 `_fix_line_enum_const_assign` 同源判据（枚举成员表），只覆盖 RHS 不是
    已带 `(Enum)` cast 的情况；指针/浮点字面量不处理。
    """
    if '=' not in line or ';' not in line:
        return line
    m = _ASG_ANY_RE.match(line)
    if not m:
        return line
    lhs = m.group(2).strip()
    mm = _LAST_IDENT_RE.search(lhs)
    if not mm:
        return line
    et = _enum_member_types().get(mm.group(1))
    if not et:
        return line
    rhs = m.group(3).strip()
    ok = False
    if re.match(r'^[A-Za-z_]\w*$', rhs):
        t = (vt or {}).get(rhs)
        kind = (t or {}).get('kind')
        ok = kind in ('int', 'uint', 'long', 'ulong', 'short', 'ushort', 'char', 'uchar', 'bool')
    elif re.match(r'^LODWORD\(.+?\)$', rhs):
        ok = True
    elif re.match(r'^\*\(\s*(?:_DWORD|DWORD|unsigned int|int)\s*\*\)', rhs):
        ok = True
    if not ok:
        return line
    return f"{m.group(1)}{lhs} = ({et})({rhs});"


def _fix_line_uint_minus_ptr(line, ctx):
    """`(unsigned int)A - (char *)B` → `(unsigned int)((char *)A - (char *)B)`（C2113）。

    Hex-Rays 把指针差的一方先转整型，VC6 要求减法两侧都是指针；两侧最终都按
    字节指针算，语义不变。只对「显式 `(unsigned int)/(int)` + 另一侧显式
    `(char *)`」的减法生效。
    """
    m = re.match(r'^(\s*[\w\[\].\->]+\s*=\s*)\((?:unsigned int|int|unsigned long)\)\s*(.+?)\s*-\s*\((char|unsigned char)\s*\*\)\s*(.+?);\s*$', line)
    if m:
        return '%s(unsigned int)((char *)%s - (char *)%s);' % (m.group(1), m.group(2).strip(), m.group(4).strip())
    # 形态 2：`(int)(char *)A - B`（左操作数被 Hex-Rays 先转 (int)，右操作数是裸指针）
    # 组号：1=lhs，2=cast 基类型（char/unsigned char），3=A，4=B —— A 取 group(3)；
    # 误用 group(2) 会把 A 渲染成 `(char *)char`（gbBinkVideo 修完后 Scene.cpp:723 唯一剩余失败，
    # C2062 type 'char' unexpected）。2026-12-15 实测：全语料仅此 1 站点命中形态 2。
    m = re.match(r'^(\s*[\w\[\].\->]+\s*=\s*)\((?:unsigned int|int|unsigned long)\)\s*\((char|unsigned char)\s*\*\)\s*(.+?)\s*-(?!>)\s*(.+?);\s*$', line)
    if not m:
        return line
    return '%s(unsigned int)((char *)%s - (char *)%s);' % (m.group(1), m.group(3).strip(), m.group(4).strip())


_PTRARRAY_MEMBERS_CACHE = None


def _ptrarray_member_names():
    """注解里类型为 PtrArray 的成员名集合（进程内缓存）。"""
    global _PTRARRAY_MEMBERS_CACHE
    if _PTRARRAY_MEMBERS_CACHE is None:
        names = set()
        try:
            import annotation_view as _av
            for _p, d in _av.iter_structs(None):
                for m in (d.get('known_members') or {}).values():
                    if isinstance(m, dict) and m.get('type') == 'PtrArray' and m.get('name'):
                        names.add(m['name'])
        except Exception:
            names = set()
        _PTRARRAY_MEMBERS_CACHE = names
    return _PTRARRAY_MEMBERS_CACHE


def _fix_ptrarray_member_arith(code):
    """PtrArray 对象作数组基址的表达式 → 下标形态（最终形态是 `array[i]`，不是字节算术）。

    [#354 2026-12-03] stage4 会把 `g_apSceneScriptPtrs`（unsigned int 全局）解析成
    `g_ScriptSystemData.m_CmdObjArray0`（PtrArray 对象）；decomp 的
    `*(T **)(g_apSceneScriptPtrs + 4 * i)` 于是变成「类对象 + 偏移」。
    PtrArray 的数组基址是首成员 `m_pData`（`void **`，步长 4），故：
      rvalue `*(T **)(B + 4 * i)`   → `(T *)B.m_pData[i]`
      lvalue `*(T *)(B + 4 * i) = v` → `*(T *)&B.m_pData[i] = v`
    兼容已带 `.m_pData` 的中间态；不含该形态的行逐字不变。
    """
    names = _ptrarray_member_names()
    if not names:
        return code
    alt = '|'.join(re.escape(n) for n in sorted(names))
    base = r'([A-Za-z_]\w*(?:(?:\.|->)' + alt + r'|\.m_pData|->m_pData))'
    # 先 lvalue（后面必须跟赋值），再 rvalue；cast 类型名可含空格/冒号/星号
    lvalue = re.compile(
        r'\*\(\s*([A-Za-z_][\w: ]*?)\s*\*\s*\)\s*\(\s*' + base +
        r'\s*\+\s*4\s*\*\s*([A-Za-z_]\w*)\s*\)(\s*=(?!=))')
    code = lvalue.sub(lambda m: '*(%s *)&%s[%s]%s' % (m.group(1).strip(), m.group(2), m.group(3), m.group(4)), code)
    rvalue = re.compile(
        r'\*\(\s*([A-Za-z_][\w: ]*?)\s*\*\*\s*\)\s*\(\s*' + base +
        r'\s*\+\s*4\s*\*\s*([A-Za-z_]\w*)\s*\)')
    code = rvalue.sub(lambda m: '(%s *)%s[%s]' % (m.group(1).strip(), m.group(2), m.group(3)), code)
    return code


_ASSIGN_SIMPLE_RE = re.compile(r'^(\s*)([A-Za-z_]\w*)\s*=\s*(.+);$')
_FOR_INIT_RE = re.compile(r'^(\s*for\s*\(\s*)([A-Za-z_]\w*)\s*=\s*([^;]+)(;.*)$')
_PTR_CAST_START_RE = re.compile(r'^\s*\(\s*[A-Za-z_][\w: ]*\s*\*+\s*\)')
_INT_VALUE_BASES = {'unsigned long', 'unsigned int', 'int', 'long', 'ULONG', 'DWORD', '_DWORD'}
# RHS 里出现这些就是算术/比较/函数调用，不参与类型族归一（避免把 float 返回值当指针铸）
_EXPR_OP_RE = re.compile(r'[-+*/<>!|&^]|\(\s*(?:int|float|double|char|short|unsigned|signed|__int|bool)\s*\)')


def _rhs_looks_pointerish(rhs, vt):
    """保守判断 RHS 是否指针值：显式指针 cast、取址、已知指针变量、或纯标识符/成员链。"""
    r = rhs.strip()
    if _PTR_CAST_START_RE.match(r) or r.startswith('&'):
        return True
    info = vt.get(r)
    if info and info.get('kind') == 'ptr':
        return True
    if _EXPR_OP_RE.search(r) or '?' in r:
        return False
    # 纯标识符 / 成员链 / 全局名：可能是指针也可能是整数；对 32 位整型 LHS 铸 ulong 同义
    return bool(re.match(r'^[A-Za-z_][\w]*(?:->[A-Za-z_]\w*|\.\w+)*$', r))


_CHAR_BASES = {'char', '_BYTE', 'BYTE', 'unsigned char', 'uchar'}
_ENUM_SKIP = _INT_VALUE_BASES | {'float', 'double', 'char', 'unsigned char', 'short', 'unsigned short', 'bool', 'void'}


def _lhs_type(info):
    if info.get('kind') == 'ptr':
        return '%s %s' % (info.get('base'), '*' * max(1, info.get('stars', 1)))
    return info.get('base')


def _cast_assign(indent, lhs, rhs, vt, sep=';', tail=''):
    info = vt.get(lhs)
    if not info:
        return None
    ri = vt.get(rhs.strip())
    # C: void* → int 先于 A（int 也在整型族里）
    if (info.get('kind') == 'value' and info.get('base') == 'int'
            and ri and ri.get('kind') == 'ptr' and ri.get('base') == 'void'):
        return f'{indent}{lhs} = (int)({rhs}){sep}{tail}'
    # B: char* ← 无符号字节指针（含 _BYTE/BYTE typedef）
    if (info.get('kind') == 'ptr' and info.get('base') == 'char'
            and info.get('stars') == 1
            and ri and ri.get('kind') == 'ptr' and ri.get('base') in _CHAR_BASES):
        return f'{indent}{lhs} = (char *)({rhs}){sep}{tail}'
    # F: _BYTE*/BYTE*/unsigned char* ← &成员取址（`_BYTE=char`，成员注解 uchar）
    if (info.get('kind') == 'ptr' and info.get('base') in _CHAR_BASES
            and info.get('stars') == 1 and rhs.lstrip().startswith('&')):
        return f'{indent}{lhs} = (char *)({rhs}){sep}{tail}'
    # A: 32 位整型 ← 指针/标识符/成员链
    if (info.get('kind') == 'value' and info.get('base') in _INT_VALUE_BASES
            and _rhs_looks_pointerish(rhs, vt)):
        return f'{indent}{lhs} = (unsigned long)({rhs}){sep}{tail}'
    # B2: char* ← 其它指针或未知标识符（仅符号性/基类差异）
    if (info.get('kind') == 'ptr' and info.get('base') == 'char'
            and info.get('stars') == 1 and _rhs_looks_pointerish(rhs, vt)):
        return f'{indent}{lhs} = (char *)({rhs}){sep}{tail}'
    if not ri:
        return None
    # D: 指针 ← 整型值 / 数组（同址位型转换）
    if info.get('kind') == 'ptr' and (
            (ri.get('kind') == 'value' and ri.get('base') in _INT_VALUE_BASES)
            or ri.get('kind') == 'array'):
        return f'{indent}{lhs} = ({_lhs_type(info)})({rhs}){sep}{tail}'
    # E: 枚举 ← 整型值（仅当 LHS 声明不是基础类型）
    if (info.get('kind') == 'value' and info.get('base') not in _ENUM_SKIP
            and ri.get('kind') == 'value' and ri.get('base') in _INT_VALUE_BASES):
        return f'{indent}{lhs} = ({info.get("base")})({rhs}){sep}{tail}'
    return None


def _fix_line_assign_type_families(line, vt):
    """[#396] 赋值两侧类型族的通用归一（不按函数名/地址）。

    处理三种语形：普通赋值 `v = RHS;`、`for (v = RHS; ...)` 初始化段、
    以及 `return RHS;`（仅指针→整型返回）。
      A 指针/标识符 → 整型（unsigned long/int 等）：`(unsigned long)(RHS)`
        —— x86 上 32 位同义，位不变；RHS 只认指针 cast/取址/已知指针/纯成员链。
      B unsigned char * → char *：`(char *)(RHS)`（仅符号性差异，位不变）。
      C void * → int：`(int)(RHS)`（x86 同宽）。
    """
    m = _ASSIGN_SIMPLE_RE.match(line)
    if m:
        r = _cast_assign(m.group(1), m.group(2), m.group(3), vt)
        if r:
            return r
    m = _FOR_INIT_RE.match(line)
    if m:
        r = _cast_assign(m.group(1), m.group(2), m.group(3), vt, sep='', tail=m.group(4))
        if r:
            return r
    return line


def _fix_line_double_ptr_cast(line, vt):
    """[#402] double 局部的位型指针铸：`(T *)vN` -> `(T *)LODWORD(vN)`。

    Hex-Rays 用 `double vN;` 承载 4B 指针槽，前面 `LODWORD(vN)=...` 写入；
    MSVC6 拒绝 double->指针直接铸，但 LODWORD 取低 32 位即为原指针位值。
    """
    def repl(m):
        var = m.group(2)
        info = vt.get(var) or {}
        if info.get('kind') == 'value' and info.get('base') == 'double':
            return '((%s *)LODWORD(%s))' % (m.group(1), var)
        return m.group(0)
    return re.sub(r'\(\(\s*([A-Za-z_]\w*(?:::[A-Za-z_]\w*)*)\s*\*\s*\)\s*([A-Za-z_]\w*)\s*\)', repl, line)


def _fix_line_self_ctor_extra_args(line, code):
    """RETIRED (ev_0477): dropped trailing constructor arguments without proof.

    The rewrite turned C((C*)((char*)this-N), extra) into a zero-arg constructor
    call and discarded `extra`, whose evaluation may be observable.  No current
    generated line matches; keep the original line so annotation/signature work
    must resolve it.
    """
    return line


def _fix_line_todo_member_call(line):
    """RETIRED (ev_0477): pseudo-name _todo_ member call must not become a fnptr.

    The old rewrite encoded an unverified address from a _todo_HHHHHH pseudo-name
    into a thiscall function pointer, violating naming and attribution rules.
    Keep the line unchanged so it fails closed.
    """
    return line


def _fix_ptr_misc_families(code, ctx):
    """[#411] 剩余指针形态小族：const 指针写、DWORD 槽 += 指针、指针减法。

    - `const char *x` 被当可写数组基：`x[...] = *x;` -> `((char *)x)[...] = *x;`
    - `*((_DWORD *)p+N) += ptr;` -> RHS 加 `(unsigned long)`
    - `(int)a - ptr;` -> `(int)a - (int)ptr;`
    仅按声明类型判定，不按函数/名字。
    """
    import os as _os411
    if _os411.environ.get('PAL3_DISABLE_411_MISC'):
        return code
    constptr = set(re.findall(r'\bconst\s+char\s*\*\s*([A-Za-z_]\w*)', code)) | set(re.findall(r'\bLPCSTR\s+([A-Za-z_]\w*)', code))
    ptrvars = set(re.findall(r'\b(?:char|unsigned char|_BYTE|BYTE|short|int|unsigned int|_DWORD|LONG|ULONG|void)\s*\*\s*([A-Za-z_]\w*)', code))
    out = []
    for line in code.split('\n'):
        for n in constptr:
            line = re.sub(r'(?<![\w>])' + re.escape(n) + r'(\s*\[[^\]]*\]\s*=\s*\*\s*' + re.escape(n) + r'\s*;)',
                          lambda m: '((char *)%s)%s' % (n, m.group(1)), line)
        m = re.match(r'^(\s*)(\*\s*\(\(\s*_DWORD\s*\*\s*\).+?)\+=\s*([A-Za-z_]\w*)\s*;$', line)
        if m and m.group(3) in ptrvars:
            line = '%s%s += (unsigned long)%s;' % (m.group(1), m.group(2), m.group(3))
        m = re.match(r'^(\s*)([A-Za-z_]\w*)\s*=\s*\(int\)\s*([A-Za-z_]\w*)\s*-\s*([A-Za-z_]\w*)\s*;$', line)
        if m and m.group(4) in ptrvars and m.group(4) not in constptr:
            line = '%s%s = (int)%s - (int)%s;' % (m.group(1), m.group(2), m.group(3), m.group(4))
        out.append(line)
    return '\n'.join(out)

def _fix_ptr_int_compare(code, ctx):
    """[#411] `void *` 局部与整型的比较：`v2 < nIndex` -> `(int)v2 < nIndex`。

    只认声明为 `void *vN`（或 `LPVOID vN`）的局部；比较另一侧为数字或整型局部。
    x86 上 32 位同宽，位值不变；不是按函数/名字特判。
    """
    import os as _os411
    if _os411.environ.get('PAL3_DISABLE_411_PTRCMP'):
        return code
    vt = _build_var_types(code, ctx)
    voidvars = {n for n, i in vt.items() if i.get('kind') == 'ptr' and i.get('base') in ('void', 'LPVOID')}
    voidvars |= set(re.findall(r'\bvoid\s*\*\s*([A-Za-z_]\w*)', code))
    if not voidvars:
        return code
    intvars = {n for n, i in vt.items() if i.get('kind') == 'value' and i.get('base') in ('int', 'unsigned int', 'unsigned long', '_DWORD', 'LONG', 'ULONG')}
    intvars |= set(re.findall(r'\b(?:int|unsigned int|unsigned long|_DWORD|LONG|ULONG)\s+([A-Za-z_]\w*)', code))
    out = []
    for line in code.split('\n'):
        for n in voidvars:
            if n not in line:
                continue
            # name OP rhs(int)
            # [#476] 成员访问 `obj.m_nSize < 0` 不能把 cast 插到点号后
            # （`this[40].(int)m_nSize` 再叠一次就是 C2059）。点号/箭头同属
            # 成员链，必须在 lookbehind 里排除。
            line = re.sub(r'(?<![\w>.])' + re.escape(n) + r'\s*(<=|>=|==|!=|<|>)\s*(\d+|[A-Za-z_]\w*)',
                          lambda m: '(int)%s %s %s' % (n, m.group(1), m.group(2))
                          if (m.group(2).isdigit() or m.group(2) in intvars) else m.group(0), line)
            # lhs(int) OP name
            line = re.sub(r'(\d+|[A-Za-z_]\w*)\s*(<=|>=|==|!=|<|>)\s*(?<![\w>.])' + re.escape(n) + r'\b',
                          lambda m: '%s %s (int)%s' % (m.group(1), m.group(2), n)
                          if (m.group(1).isdigit() or m.group(1) in intvars) else m.group(0), line)
        out.append(line)
    return '\n'.join(out)


def _fix_uchar_arg_to_char(code):
    """[#411] 函数指针调用实参 `&byte_X/&unk_X`（unsigned char[]）传给形参 `char *`。

    只在同一行出现 `(int, char *, int *, int)` 或 `(int, char *, int *, int)` 的函数指针
    cast 类型时生效：类型字面量里已写 char *，调 `(char *)` 是符号性归一、位不变。
    """
    import os as _os411
    if _os411.environ.get('PAL3_DISABLE_411_CHARARG'):
        return code
    out = []
    prev = ['', '']
    for line in code.split('\n'):
        castctx = ('char *' in line and '(int, char *, int *, int)' in line)
        if castctx:
            line = re.sub(r'(?<![\w)])&(byte_[A-Za-z0-9_]+|unk_[A-Za-z0-9_]+)', r'(char *)&\1', line)
        out.append(line)
        prev = [prev[-1], line]
    return '\n'.join(out)


def _fix_coerce_macro(code):
    """[#411] `COERCE_UNSIGNED_INT64(x)` 是 IDA 伪宏，项目头未定义；展开为位型读取。"""
    import os as _os411
    if _os411.environ.get('PAL3_DISABLE_411_COERCE'):
        return code
    return re.sub(r'COERCE_UNSIGNED_INT64\(([^()]*)\)', r'(*(unsigned __int64 *)(void *)&(\1))', code)


def _fix_597_rules(code, ctx=None):
    """[#597] 通用形态（各带 env）：
    1) `float *vN;` 局部仅作标量用（单次赋值且无解引用/取址/下标/成员）⇒ 改 `float`；
       Hex-Rays 对 x87 st 寄存器常给 `float *`，但体里是标量算术。
    2) `(char *)&X + (ptrVar + N)` 的第二操作数是已知指针变量/形参 ⇒ 补 `(char *)`；
       原 decomp 为 `(char *)(ptrVar + N)`，丢 cast 后成 C2110。
    3) STRUCT0（`structObj = 0.0` → memset、`structObj = scalar` → `*(float *)&obj`）
       已整体退役（ev_0479）：两条改写都会把非等价语义静默写进源码，掩盖 annotation
       的 lvar 类型错误。Hex-Rays 对真正的 struct 零初始化本来就输出 memset；当前树里
       唯一的 `struct = 0.0` 实证是 RoleSystem::MoveToTile 的 4 字节标量 lvar
       pTargetPos（被误标注成 gbVec3D），UIBigMap v44 的 `(OpenSceneFile)(...)`
       是 int 构造/偏移写入——两者被 STRUCT0 改成 float 位型写后数值损坏。
       现在 fail-closed：不猜测、不改写，让编译暴露真实类型问题。env
       PAL3_DISABLE_597_STRUCT0 仅为兼容旧调用保留，已无效果。
    4) PTRTRIPLE 第二形 `(char *)A + (char *)B - (char *)C` 已退役（2026-12-21，
       零命中）；第一形 `+(char *)(ptr + N) - (char *)X` 保留（当前 1 处活跃命中，
       修复 RoleSystem.cpp:4051 C2110）。STRUCT0 退役见上条。
    """
    import os as _os597
    if _os597.environ.get('PAL3_DISABLE_597_RULES'):
        return code
    # --- 1) float * scalar-only local
    if not _os597.environ.get('PAL3_DISABLE_597_FLOATPTR'):
        decls = {}
        for m in re.finditer(r'(?m)^(\s*)float\s*\*\s*(v\d+)\s*;([^\n]*)', code):
            decls.setdefault(m.group(2), []).append(m)
        for name, ds in list(decls.items()):
            if len(ds) != 1:
                continue
            d = ds[0]
            assigns = [m for m in re.finditer(r'(?m)^\s*%s\s*=\s*([^;\n]+);' % re.escape(name), code)]
            if len(assigns) != 1:
                continue
            rhs1 = assigns[0].group(1)
            if re.search(r'\(\s*\w+\s*\*+\s*\)|&', rhs1):
                continue
            rest = code.replace(d.group(0), '').replace(assigns[0].group(0), '')
            if re.search(r'(?<![\w.>])\*\s*%s\b|\b%s\s*->|\b%s\s*\[|&\s*%s\b|\(%s\s*\*' % (
                    re.escape(name), re.escape(name), re.escape(name), re.escape(name), re.escape(name)), rest):
                continue
            # 其余用法必须是标量上下文（函数实参/赋值右值/比较/四则）
            bad = False
            for ln in rest.splitlines():
                if re.search(r'\b%s\b' % re.escape(name), ln):
                    if not re.search(r'\b(sin|cos|tan|sqrt|fabs|atan2)\s*\([^)]*\b%s\b|'
                                     r'=\s*[^;]*\b%s\b|\b%s\b\s*[=<>!]=?' % (
                                         re.escape(name), re.escape(name), re.escape(name)), ln):
                        bad = True
                        break
            if bad:
                continue
            code = code.replace(d.group(0), '%sfloat %s;%s // [#597] Hex-Rays x87 stale float* lvar' % (
                d.group(1), name, d.group(3) or ''))
    # --- 2) char* + (ptr + N) → 补 (char *)
    if not _os597.environ.get('PAL3_DISABLE_597_PTRADD'):
        ptrvars = set()
        for m in re.finditer(r'(?m)^\s*(?:const\s+)?(?:unsigned\s+|signed\s+)?(?:char|short|int|long|float|double|BYTE|_BYTE|WORD|_WORD|DWORD|_DWORD|void)\s*\*+\s*(\w+)\s*(?:[,)=;])', code):
            ptrvars.add(m.group(1))
        ptrvars.update(re.findall(r'(?m)^\s*(?:unsigned\s+|signed\s+)?(?:char|short|int|long|float|double|BYTE|_BYTE|WORD|_WORD|DWORD|_DWORD|void)\s*\*+\s*(\w+)\s*,', code))
        for sig in re.finditer(r'(?m)^[^()\n]*\w+\s*::\s*\w+\s*\(([^)]*)\)', code):
            for prm in sig.group(1).split(','):
                pm = re.match(r'\s*(?:const\s+)?(?:unsigned\s+|signed\s+)?(?:char|short|int|long|float|double|BYTE|_BYTE|WORD|_WORD|DWORD|_DWORD|void)\s*\*+\s*(\w+)', prm)
                if pm: ptrvars.add(pm.group(1))
        if ptrvars:
            pat = re.compile(r'(\(\s*char\s*\*\s*\)[^;\n]*?\+)\s*\(\s*(\w+)\s*\+\s*(\d+)\s*\)')
            def _r(m):
                v = m.group(2)
                if v not in ptrvars:
                    return m.group(0)
                return '%s(char *)(%s + %s)' % (m.group(1), v, m.group(3))
            code = pat.sub(_r, code)
    if not _os597.environ.get('PAL3_DISABLE_597_PTRTRIPLE'):
        code = re.sub(
            r'\+\(char \*\)\((\w+) \+ (\d+)\)\s*-\s*\(char \*\)([^;\n)]+)',
            r'+((char *)(\1 + \2) - (char *)\3)', code)
    # --- 3) STRUCT0 退役（ev_0479）：见 docstring；不在此处做任何 struct 文本改写。
    return code


def _fix_stale_pointer_lvar(code):
    """[#408] Hex-Rays 在 union 双视图注解后仍把局部判成整数指针（如 `_DWORD *v36`），
    但其唯一赋值来自 `...dword[N]`（unsigned int）且无解引用/取址/成员访问 ⇒ 是
    反编译器的 lvar 类型残留，不是位面语义。把声明改成 `unsigned int`，恢复合法 C。
    只认「单赋值 + 右值 dword 视图 + 无指针用法」，不做按名/按函数特判。
    """
    import os as _os408
    if _os408.environ.get('PAL3_DISABLE_408_STALE_LVAR'):
        return code
    cands = {}
    for m in re.finditer(
            r'(?m)^(\s*)(?:unsigned long|_DWORD|ULONG)\s*\*\s*(v\d+)\s*;([^\n]*)',
            code):
        cands.setdefault(m.group(2), []).append(m)
    if not cands:
        return code
    for name, decls in list(cands.items()):
        if len(decls) != 1:
            continue
        assigns = [m for m in re.finditer(
            r'(?m)^\s*%s\s*=\s*([^;\n]+);' % re.escape(name), code)
            if not re.match(r'\s*=', code[m.end(1):m.end(1) + 2])]
        if len(assigns) != 1:
            continue
        rhs = assigns[0].group(1)
        # [#408] 右值也可能是显式整数视图/移位表达式（如
        # `*(_DWORD *)&arr[idx] << 8`），不只是 `.dword[`；必须看顶层形态，
        # 不能整段子串匹配（`(_DWORD *)operator new(4 * *(_DWORD *)&x)` 仍是真指针）。
        _rhs_l = rhs.lstrip()
        # 顶层判定：整段子串会误伤 `(_DWORD *)operator new(4 * *(_DWORD *)&x)`
        # 与 `(_DWORD *)*(...)(*(_DWORD *)...)` 等真指针 RHS。
        _int_view = False
        for _cast in ('*(_DWORD *)', '*(DWORD *)'):
            if _rhs_l.startswith(_cast):
                _rest = _rhs_l.split(')', 1)[1].lstrip() if ')' in _rhs_l else ''
                _int_view = bool(_rest) and not _rest.startswith(('*', '('))
                break
        if not _int_view:
            _pos = _rhs_l.find('.dword[')
            if _pos != -1:
                _before = _rhs_l[:_pos]
                _int_view = ('operator ' not in _rhs_l
                             and '(' not in _before and '*' not in _before)
        if not _int_view:
            continue
        body_wo = code.replace(decls[0].group(0), '').replace(assigns[0].group(0), '')
        if re.search(r'(?<![\w.>])\*\s*%s\b|\b%s\s*->|&\s*%s\b' % (
                re.escape(name), re.escape(name), re.escape(name)), body_wo):
            continue
        d = decls[0]
        indent = d.group(1)
        comment = d.group(3) or ''
        code = code.replace(d.group(0),
            '%sunsigned int %s;%s // [#408] Hex-Rays stale pointer lvar (union dword view)' % (
                indent, name, comment))
    return code



def _fix_typed_fnptr_args(code):
    """[#429] 带型 fnptr 间接调用逐实参补 cast。

    形如 `(*(RET (**)(P1,P2,…))(EXPR))(A1,A2,…)`：Hex-Rays 对无类型槽位渲染该
    形态（间接调用=字节忠实，必须保留），实参隐式转形参类型被 MSVC6 拒（C2664）。
    与 F84 同法：取声明文本逐字 cast，只包实参、不改调用形态。
    开关 PAL3_DISABLE_429_FNPTR=1。
    """
    import os as _os
    if _os.environ.get('PAL3_DISABLE_429_FNPTR') == '1':
        return code
    if '(**)' in code and '_BYTE *' in code:
        import sys as _s; _dbg_before = code.count('(**)')
    def _bal(text, i):
        d = 0
        while i < len(text):
            if text[i] == '(':
                d += 1
            elif text[i] == ')':
                d -= 1
                if d == 0:
                    return i
            i += 1
        return -1
    out = []
    pos = 0
    while True:
        k = code.find('(**', pos)
        if k < 0:
            out.append(code[pos:]); break
        i = code.find(')', k)          # `(**` 的右括号
        if i < 0 or i + 1 >= len(code) or code[i + 1] != '(':
            out.append(code[pos:i + 1]); pos = i + 1; continue
        pclose = _bal(code, i + 1)     # 形参表
        if pclose < 0:
            out.append(code[pos:]); break
        params = code[i + 2:pclose]
        nxt = pclose + 1
        if nxt >= len(code) or code[nxt] != ')':
            out.append(code[pos:pclose + 1]); pos = pclose + 1; continue
        nxt += 1
        if nxt >= len(code) or code[nxt] != '(':
            out.append(code[pos:pclose + 1]); pos = pclose + 1; continue
        eclose = _bal(code, nxt)          # EXPR 组
        nxt = eclose + 1
        if nxt >= len(code) or code[nxt] != ')':
            out.append(code[pos:eclose + 1]); pos = eclose + 1; continue
        nxt += 1
        if nxt >= len(code) or code[nxt] != '(':
            out.append(code[pos:eclose + 1]); pos = eclose + 1; continue
        aclose = _bal(code, nxt)
        if aclose < 0:
            out.append(code[pos:]); break
        args = code[nxt + 1:aclose]
        plist = [x.strip() for x in _split_toplevel(params)]
        alist = _split_toplevel(args)
        if len(plist) == len(alist) and all(plist):
            new_args = ', '.join('(%s)(%s)' % (plist[j], a.strip())
                                 for j, a in enumerate(alist))
            out.append(code[pos:nxt + 1]); out.append(new_args)
            pos = aclose
        else:
            out.append(code[pos:aclose]); pos = aclose
    if '(**)' in code and '_BYTE *' in code:
        import sys as _s; print('[DBG429] in=%d out=%d' % (_dbg_before, ''.join(out).count('(**)' ) + 0), file=_s.stderr)
    return ''.join(out)




def _c2664_cast(kind, arg):
    a = arg.strip()
    if a.startswith('(') and kind != 'fileptr':  # 已有 cast 不再叠（fileptr 需替换旧标量 cast）
        return arg
    if kind == 'int':
        return '(int)(unsigned long)(%s)' % a
    if kind == 'voidptr':
        return '(void *)(%s)' % a
    if kind == 'hwnd':
        return '(HWND)(%s)' % a
    if kind == 'addr':
        if re.match(r'^[-+]?\d', a) or not re.match(r'^[A-Za-z_][\w.\[\]\-]*(?:->[A-Za-z_]\w*)*(?:\[[^\]]*\])*$', a):
            return arg  # 常量/表达式不取址
        return '&(%s)' % a
    if kind == 'intptr':
        return '(int *)(%s)' % a
    if kind == 'charptr':
        return '(char *)(%s)' % a
    if kind == 'floatptr':
        return '(float *)(%s)' % a
    if kind == 'fileptr':
        m = re.match(r'^\((?:int|unsigned int|long|unsigned long|_DWORD)\s*\)\s*(.+)$', a)
        if m:
            return '(FILE *)(%s)' % m.group(1).strip()
        if a.startswith('(FILE'):
            return arg
        return '(FILE *)(%s)' % a
    if kind == 'refexpr':
        if a.startswith('*') or a.startswith('&') or a.startswith('('):
            return arg
        if re.search(r'[+\-]', a) and not re.match(r'^-?\d', a):
            return '*(%s)' % a
        return arg
    return arg

_C2664_CALL = re.compile(r'(?P<callee>(?:[A-Za-z_]\w*::)?[A-Za-z_]\w*)\s*\(')

def _split_args(s):
    out, depth, cur = [], 0, ''
    for ch in s:
        if ch in '([{': depth += 1
        elif ch in ')]}': depth -= 1
        if ch == ',' and depth == 0:
            out.append(cur); cur = ''
        else:
            cur += ch
    out.append(cur)
    return out

# --- 561 R5: `&((_DWORD *)reg)[N].member + K` -> `((_DWORD *)reg)[N + K/4]` (C2228) ---
_RE_561_DWORD_MEMBER_ADDR = re.compile(
    r'\*\(\s*&\(\((_DWORD)\s*\*\)(\w+)\)\[(\d+)\]\.\w+\s*\+\s*(\d+)\)')

def _fix_561_dword_member_addr_impl(code):
    def repl(m):
        reg, n, k = m.group(2), int(m.group(3)), int(m.group(4))
        if k % 4:
            return m.group(0)
        return '((_DWORD *)(%s))[%d]' % (reg, n + k // 4)
    return _RE_561_DWORD_MEMBER_ADDR.sub(repl, code)


def _fix_c2664_named_calls_impl(code, rules):
    if os.environ.get('PAL3_DISABLE_444_C2664'):
        return code
    # [#504] 多行调用先合并成一行：只合并「调用名在规则表中且括号未闭合」的行。
    # 规则表本身是唯一数据面，不硬编码任何游戏函数名。
    _legacy = bool(os.environ.get('PAL3_DISABLE_504_C2664'))
    _rule_names = sorted({k.split('::')[-1] for k in rules})
    _rule_call_re = (re.compile(r'\b(?:' + '|'.join(map(re.escape, _rule_names)) + r')\s*\(')
                     if _rule_names else None)
    _merged, _buf = [], None
    for _ln in code.split('\n'):
        if _buf is not None:
            _buf += ' ' + _ln.strip()
            if _buf.count('(') <= _buf.count(')'):
                _merged.append(_buf); _buf = None
            continue
        if (not _legacy) and _rule_call_re is not None and _ln.count('(') > _ln.count(')') \
                and _rule_call_re.search(_ln):
            _buf = _ln
            continue
        _merged.append(_ln)
    if _buf is not None:
        _merged.append(_buf)
    lines = _merged
    for i, ln in enumerate(lines):
        for m in _C2664_CALL.finditer(ln):
            callee = m.group('callee')
            rule = rules.get(callee) or rules.get(callee.split('::')[-1])
            if not rule:
                continue
            # 顶层的「返回型 + Cls::Name(」是函数定义/声明行，不是调用，不能改实参
            if re.match(r'^[A-Za-z_]\w*[\w\s\*&:<>,]*\s+[A-Za-z_]\w*::[A-Za-z_]\w*\s*\(', ln):
                continue
            if ';' not in ln[m.end():]:
                continue
            # 取到与本调用匹配的右括号
            depth, j = 1, m.end()
            while j < len(ln) and depth:
                if ln[j] == '(': depth += 1
                elif ln[j] == ')': depth -= 1
                j += 1
            if depth:
                continue
            inner = ln[m.end():j-1]
            args = _split_args(inner)
            _rules = rule if isinstance(rule, list) else [rule]
            changed = False
            for idx, kind in _rules:
                if len(args) <= idx:
                    continue
                old = args[idx]
                args[idx] = _c2664_cast(kind, old)
                changed = changed or args[idx] != old
            if not changed:
                continue
            lines[i] = ln[:m.end()] + ','.join(args) + ln[j-1:]
            ln = lines[i]
    return '\n'.join(lines)


def _fix_561_dword_member_addr(code):
    """#628: 迁入 fixups/plugins.py（配置开关决定是否执行）。"""
    if os.environ.get('PAL3_DISABLE_628_PLUGINS'):
        return _fix_561_dword_member_addr_impl(code)
    try:
        from ..fixups import run_one
    except ImportError:
        from fixups import run_one
    return run_one('dword_member_addr_561', None, code)


def _c2664_rules_from_config():
    try:
        from ..fixups import plugin_data
    except ImportError:
        from fixups import plugin_data
    raw = (plugin_data('c2664_named_calls', {}) or {}).get('rules') or {}
    out = {}
    for k, v in raw.items():
        if isinstance(v, list) and v and isinstance(v[0], int):
            out[k] = (v[0], v[1])
        else:
            out[k] = [(i, kind) for i, kind in v]
    return out


def _fix_c2664_named_calls(code):
    """#628: 规则表在 fixups.json，pass 本体在 fixups/plugins.py。"""
    if os.environ.get('PAL3_DISABLE_628_PLUGINS'):
        return _fix_c2664_named_calls_impl(code, _c2664_rules_from_config())
    try:
        from ..fixups import run_one
    except ImportError:
        from fixups import run_one
    return run_one('c2664_named_calls', None, code)


def _fix_typed_fnptr_calls(code):
    """[#504] 通过函数指针类型的调用：把实参按声明的形参类型补 cast。

    两类形态（都是生成树里实测的 C2664）：
      1. 内联 cast 调用：`(*(void (__thiscall **)(int *, _DWORD))EXPR)(&f, 0)`
      2. 先赋值过的函数指针变量：`v7 = (void (__stdcall *)(HWND,...))SendMessageA;` 后 `v7(voidptr, ...)`
    只对形参是「指针/句柄」且实参没有 cast 的位置补；整数形参、已有 cast 一律不动。
    """
    if os.environ.get('PAL3_DISABLE_504_FNPTR'):
        return code
    _T = r'(?:void|int|char|float|double|long|unsigned|short|bool|HWND|UINT|WPARAM|LPARAM|LPCSTR|LPSTR|FILE|[A-Z]\w*)'
    _FN = r'\(\s*' + _T + r'\s*(\(\s*__\w+\s*\*\s*\*?\s*\))\s*\(([^()]*)\)\s*\)'
    # 2) 变量赋值里的函数指针类型
    decl = {}
    for m in re.finditer(r'(\w+)\s*=\s*' + _FN + r'\s*[A-Za-z_]\w*\s*;', code):
        decl[m.group(1)] = [x.strip() for x in m.group(3).split(',') if x.strip()]
    def _cast_arg(ptype, arg):
        a = arg.strip()
        if not a or a.startswith('('):
            return arg
        if not (ptype.endswith('*') or ptype in ('HWND', 'HANDLE', 'HMENU', 'HDC')):
            return arg
        return '(%s)(%s)' % (ptype, a)
    # 内联 cast 调用的实参常换行；先按括号平衡合并（只合并以 `(*(` 开头的调用行）
    _lines, _buf = [], None
    for _ln in code.split('\n'):
        if _buf is not None:
            _buf += ' ' + _ln.strip()
            if _buf.count('(') <= _buf.count(')'):
                _lines.append(_buf); _buf = None
            continue
        if '(*(*' not in _ln.replace(' ', '') and _ln.replace(' ', '').find('(*(*') == -1 and '(*(*' not in _ln:
            pass
        if _ln.lstrip().startswith('(*(*') or ('(*(*' in _ln.replace(' ', '')) or (re.match(r'\s*\(\s*\*\s*\(', _ln) and _ln.count('(') > _ln.count(')')):
            _buf = _ln
            continue
        _lines.append(_ln)
    if _buf is not None:
        _lines.append(_buf)
    out = []
    for line in _lines:
        # 1) 内联 cast 调用
        m = re.search(r'\(\s*\*\s*' + _FN + r'\s*([^()]*?)\)\s*\(', line)
        if m:
            pts = [x.strip() for x in m.group(2).split(',') if x.strip()]
            depth, j = 1, m.end()
            while j < len(line) and depth:
                if line[j] == '(': depth += 1
                elif line[j] == ')': depth -= 1
                j += 1
            if not depth:
                inner = line[m.end():j-1]
                args = _split_args(inner)
                args = [_cast_arg(pts[i], a) if i < len(pts) else a for i, a in enumerate(args)]
                line = line[:m.end()] + ','.join(args) + line[j-1:]
        # 2) 已声明函数指针变量的调用
        for name, pts in decl.items():
            for cm in re.finditer(r'(?<![\w>.])' + re.escape(name) + r'\s*\(', line):
                depth, j = 1, cm.end()
                while j < len(line) and depth:
                    if line[j] == '(': depth += 1
                    elif line[j] == ')': depth -= 1
                    j += 1
                if depth:
                    continue
                inner = line[cm.end():j-1]
                args = _split_args(inner)
                args = [_cast_arg(pts[i], a) if i < len(pts) else a for i, a in enumerate(args)]
                line = line[:cm.end()] + ','.join(args) + line[j-1:]
                break
        out.append(line)
    return '\n'.join(out)


def _fix_c2440_casts(code, ctx):
    """Insert explicit casts where Hex-Rays relies on implicit pointer
    conversions MSVC6 rejects (C2440).

    Family 1 — pointer-valued RHS written into DWORD slots (LODWORD(...),
    BYTE1(x), *((_DWORD*)X+N), *(_DWORD*)X, ulong* element): insert
    (unsigned long). Pointer→ulong is a bit-preserving no-op on x86, so the
    cast is byte-neutral. Only positively-identified pointer RHS get casts.
    Family 2 — statement assignments: &-rooted or otherwise provably-pointer
    RHS into a differently-typed pointer local → cast to LHS declared type;
    pointer RHS into a DWORD-width value local → (unsigned long).
    """
    import os as _os333n
    if _os333n.environ.get('PAL3_ENABLE_INT16') == '1':
        code = _normalize_int16_spelling(code)
    vt = _build_var_types(code, ctx)
    _pmf_vars = set(re.findall(r'\(\s*\w+\s*::\*\s*(\w+)\s*\)', code))
    _int_vars = set(re.findall(r'\bint\s+([A-Za-z_]\w*)\s*;', code))
    _PTR_ALIAS = ('LPVOID','LPSTR','LPCSTR','LPDWORD','LPBYTE','LPVOID','void')
    ptr_idents = set(re.findall(r'(?:[A-Za-z_]\w*\s*\*+|LPVOID|LPSTR|LPCSTR|LPDWORD|LPBYTE)\s*([A-Za-z_]\w*)\s*[;=\[]', code))
    out = []
    for line in code.split('\n'):
        # 指针到成员函数指针的强转（::**）与「&arr[i]」混用是 Hex-Rays 的
        # 声明形，任何按 LHS 类型回填的改写都会把下标数字挤进类型里（#312 回归）。
        if '::**' in line:
            out.append(line)
            continue
        line = _fix_line_dword_slots(line, vt, ctx)
        line = _fix_line_dword_store_ptr(line, vt, ptr_idents)
        line = _fix_line_implicit_conv_assign(line, vt, ctx)
        line = _fix_line_plain_var_assign(line, vt, ctx)
        import os as _os324
        if not _os324.environ.get('PAL3_DISABLE_324'):
            line = _fix_line_deref_slot_ptr_assign(line, vt, ctx)
            line = _fix_line_obj_to_int_cast(line, vt, ctx)
        import os as _os333
        if not _os333.environ.get('PAL3_DISABLE_333'):
            line = _fix_line_hex_base_subscript(line, code)
        line = _fix_line_enum_const_assign(line)
        line = _fix_line_enum_rhs_cast(line, vt)
        line = _fix_line_assign_type_families(line, vt)
        import os as _os402
        if not _os402.environ.get('PAL3_DISABLE_402'):
            line = _fix_line_double_ptr_cast(line, vt)
            line = _fix_line_self_ctor_extra_args(line, code)
            line = _fix_line_todo_member_call(line)
        line = _fix_line_int_to_ptr_assign(line, vt, ctx)
        line = _fix_line_off_table_elem_assign(line, vt, ctx)
        import os as _os338
        if not _os338.environ.get('PAL3_DISABLE_338'):
            line = _fix_line_literal_subscript(line, ctx)
            line = _fix_line_uint_minus_ptr(line, ctx)
        line = _fix_line_pmf_int_cast(line, vt, ctx, _pmf_vars, _int_vars)
        line = _fix_line_dword_signed_compare(line)
        line = _fix_line_qualified_call_receiver(line, vt, ctx)
        out.append(line)
    code = _fix_typed_fnptr_args(code)
    return '\n'.join(out)

_DWORD_SIGNED_CMP_RE = re.compile(
    r'\*\(\s*_DWORD\s*\*\s*\)\s*\(([^()]*(?:\([^()]*\))?[^()]*&this\[\d+\][\w\.\[\]]*)\)\s*(>=|<=|>|<)\s*0(?!\w)')


def _ancestors_of(cls):
    seen = set()
    stack = [cls]
    while stack:
        c = stack.pop()
        for b in (store.struct_bases.get(c) or {}):
            if b not in seen:
                seen.add(b)
                stack.append(b)
    return seen


_RE_QUAL_CALL_RECEIVER = re.compile(
    r'(?<![\w>.])' + r'([A-Za-z_]\w*)->([A-Za-z_]\w+)::([A-Za-z_]\w*)\(')


def _fix_line_qualified_call_receiver(line, vt, ctx):
    """[#420] `v->Cls::Method(` 的接收者声明类型与 Cls 无继承关系 => 强转接收者。

    病灶：decomp/生成端把临时对象（`v10 = (UIScenePanel*)operator new(...)`）
    仍按旧局部 `CCBUI *v10` 发射限定调用 `v10->UIScenePanel::UIScenePanel()`，
    MSVC 解析成 CCBUI 的嵌套类 => C2039/C2653。强转只改接收者，限定名不变，
    `((Cls *)(v))->Cls::M()` 与原 `v->Cls::M()` 在 v 实际指向 Cls 时等价；
    只有当声明类型 K 与 Cls 无祖先关系时才触发，避免误伤正常基类调用。
    """
    def _repl(m):
        recv, cls, meth = m.group(1), m.group(2), m.group(3)
        info = vt.get(recv) or {}
        base = info.get('base') if info.get('kind') == 'ptr' else None
        if not base or base == cls or cls in _ancestors_of(base):
            return m.group(0)
        return '((%s *)(%s))->%s::%s(' % (cls, recv, cls, meth)
    return _RE_QUAL_CALL_RECEIVER.sub(_repl, line)


def _fix_line_dword_signed_compare(line):
    """[#406] `*(_DWORD *)&this[N].x >0` 归一为有符号比较。

    依据：真值 `GetItemData@0x43f650`=`jg`、`GetLockedSel@0x43f590`=`jle`，
    生成端 `_DWORD`（unsigned）产生 `jbe/jg` 的无符号形；仅在 `this[N].x`
    形（未注解成员的 HEXRAYS 数组索引访问）上加 `(int)`，其余不动。
    """
    def _repl(m):
        return '(int)(*(_DWORD *)(%s)) %s0' % (m.group(1), m.group(2))
    return _DWORD_SIGNED_CMP_RE.sub(_repl, line)

def _fix_ulong_uint_cast(code):
    """Add explicit casts for unsigned long* → unsigned int* conversions.

    x86 safe: both are 32-bit, but MSVC6 requires explicit cast. Fixes IDA
    function pointer type inference errors.
    """
    _fixes = {
        'unsigned long *': 'unsigned int *',
    }
    for old, new in _fixes.items():
        code = code.replace(old, new)
    return code


_INT_DECL_RE = re.compile(
    r'^\s+(?:unsigned\s+|signed\s+)?(?:__int32|long|_DWORD|int)\s+(\w+)\s*;',
    re.MULTILINE)


def _p19_decl_aware_new_cast(code):
    """[P-A19 v2 2026-11-12] operator new cast 声明感知转译。

    前史: P-A19(2026-11-11) 曾是全局 replace `(char *)operator new` →
    `(int)operator new`。今日定谳其双重人格:
      - 承重面: bare render + 整型声明(decomp 全库 121 站点, 实测
        PAL3_FullInit v15 `int v15;` + `v15 = operator new(...)`)
        —— _fix_operator_new_cast 的指针表查不到 int 声明, fallback 发
        `(char *)`, 靠本规则转 `(int)` 才能编译。
      - 破坏面: Section 9b lvars 落库后 IDB 重导出对 char* lvar 渲染
        诚实形态 `(char *)operator new`(12 站点)——全局 replace 全数
        打坏成 (int) ⇒ C2440 int→char*(census 实证 5 错)。

    v2: 声明感知——只当赋值目标 var 声明为整型族时转译 (int);
    指针声明的诚实 (char *) 保真(annotation 完备性铁律: 标注对了,
    变换不得倒行)。测试: tools/test_operator_new_honest_cast.py。
    """
    int_vars = set(_INT_DECL_RE.findall(code))
    if not int_vars:
        return code

    def _repl(m):
        prefix, var = m.group(1), m.group(2)
        if var in int_vars:
            return '%s(int)operator new(' % (prefix,)
        return m.group(0)

    return re.sub(r'(\s+(\w+)\s*=\s*)\(char \*\)operator new\(',
                  _repl, code)


# [指针算术优先级修 2026-11-01] 已停用（对抗审核 F1 BLOCKER）
# 原正则 *(T*)expr + N → *(T*)((char*)expr + N) 是语义破坏器：
# - 把「解引用后加 N」（合法值算术）改成「偏移 N 处解引用」（指针算术）——语义不同
# - 语料实测命中 463 处/248 站点，全是 vtable 槽算术/整型指针+偏移（合法代码）
# - 真正 C2784 病灶（*(gbVec3D*)(X+N) 括号在内）该正则根本不匹配
# - 病灶生产者是 stage4 升型 cast，需在生产者处修（修生产者不修症状）
# [2026-11-01] 对抗审核 F1 判定后停用，待生产者定位后再设计正确修法
_PTR_ARITH_RE = None  # 停用




def _fix_operator_new_cast(code):
    """Add explicit casts for operator new return values.

    MSVC6 does not allow implicit void* → T* conversion.
    Pattern: var = operator new(size);
    Fix:     var = (T *)operator new(size);

    Looks up variable type from declarations in the same function body.
    Falls back to (char *) if type not found.
    """
    # Build a map of variable names → pointer types from declarations
    # Matches:  Type *var;  or  Type *var = ...;  or  Type *var, ...
    var_types = {}
    for m in re.finditer(r'^\s+([\w:]+(?:\s+\w+)*)\s+\*\s*(\w+)', code, re.MULTILINE):
        var_types[m.group(2)] = m.group(1).strip()

    def _replace_new(m):
        prefix = m.group(1)  # whitespace + "var = "
        var_match = re.search(r'(\w+)\s*=\s*$', prefix)
        if var_match:
            var_name = var_match.group(1)
            typ = var_types.get(var_name)
            if typ:
                return '%s(%s *)operator new(' % (prefix, typ)
        # Fallback: cast to char * (always compatible with pointer types)
        return '%s(char *)operator new(' % prefix

    code = re.sub(r'^(\s+\w+\s*=\s*)operator new\(', _replace_new, code, flags=re.MULTILINE)
    return code


# [簇 A 管线修复 2026-10-31] new 表达式化——判因实验实证（编译器裁判）：
#   E 形（离线 ctor 的 new T(...)）→ SEH 序言 6A FF 68 ✓ HIT（原版同形）
#   A/B/C/F 形（裸 _CxxThrowException / throw / new+throw / new+throw 无 try）→ ✗
# 病灶：codegen 发裸 operator new + 手调 ctor + 状态变量（vN=0/-1），编译器
# 看不到 new 表达式 ⇒ 不发 SEH 序言 ⇒ len-delta 桶 82 件（33%）缺质量。
# 修法：ptr = (T*)operator new(N); [state=0;] if(ptr) ptr->T::Method(args); else r=0;
#       [state=-1;] → ptr = new T(); r = (int)ptr;
# [扩面] Method 只能是 ctor（T::T）——普通方法调用（T::Init）不可重写为 new T()
#   （new T() 调构造函数，普通方法调用被丢弃 = 语义改变，F2 BLOCKER 教训）。
# [扩面 2] 指针表达式可带多层括号：v2 / ((T*)v2) / (((T*)v2))——统一匹配。
# [扩面 3] 结果赋值可带 cast：v3 = (T*)——与指针 cast 分开捕获。
_PTR_EXPR = r'(?:\(\s*)*(?:\(\s*\w+\s*\*\s*\)\s*)?(?P=ptr)(?:\s*\))*(?:\s*->)'
_RESULT_ASSIGN = r'(?:(?P<result>\w+)\s*=\s*(?:\(\s*\w+\s*\*\s*\)\s*)?)?'
_NEW_EXPR_RE = re.compile(
    r'(?P<indent>^\s+)(?P<ptr>\w+)\s*=\s*\(\s*(?P<cls>\w+)\s*\*\s*\)\s*operator new\s*\([^)]+\);\s*\n'
    r'(?:\s*\w+\s*=\s*-?\d+;\s*\n)?'                                    # 可选状态变量 = 0
    r'\s*if\s*\(\s*(?P=ptr)\s*\)\s*\n'
    r'\s*' + _RESULT_ASSIGN + _PTR_EXPR +
    r'\s*(?P=cls)::(?P=cls)\s*\((?P<args>[^;]*)\);\s*\n'                  # 只匹配构造函数形 T::T(args)
    r'\s*else\s*\n'
    r'\s*(?P<fallback>\w+)\s*=\s*0;\s*\n'
    r'(?:\s*\w+\s*=\s*-?\d+;\s*\n)?',                                    # 可选状态变量 = -1
    re.MULTILINE)


def _rewrite_new_expression(code):
    """operator new + 手调 ctor + 状态变量 → new 表达式（E 形验证形）。
    返回 (new_code, hit_count)。只匹配构造函数形 T::T()——普通方法调用不改写。
    [v2 修] 传递构造参数（T::T(args) → new T(args)），不丢参数。
    [F6 修] 掩码保护字符串字面量不被改写（对抗审核 F11 同族）。"""
    # 掩码字符串字面量（保护不被改写）
    string_pattern = re.compile(r'"(?:[^"\\]|\\.)*"')
    string_map = {}
    def _mask(m):
        key = '__STR_%d__' % len(string_map)
        string_map[key] = m.group(0)
        return key
    masked = string_pattern.sub(_mask, code)

    hits = []
    def _replace(m):
        hits.append(m.group('ptr'))
        indent = m.group('indent')
        ptr = m.group('ptr')
        cls = m.group('cls')
        result = m.group('result')
        args = m.group('args') or ''
        body = '%s%s = new %s(%s);\n' % (indent, ptr, cls, args.strip())
        if result and result != ptr:
            body += '%s%s = (int)%s;\n' % (indent, result, ptr)
        return body
    masked = _NEW_EXPR_RE.sub(_replace, masked)

    # 还原字符串
    for key, val in string_map.items():
        masked = masked.replace(key, val)
    return masked, len(hits)


# ============================================================
# struct_instances overlap resolution: dword_XXXX.member → cast
# ============================================================

def _resolve_stru_overlap(code):
    """Replace stru_XXXX.member[N] with (cast to containing struct) access.

    Only rewrites stru_XXXX in *value position* (start of an expression).
    When stru_XXXX is itself a MEMBER name (e.g. an embedded struct member
    in SceneMgr named after its address: g_SceneMgr.stru_C059A0.m_retry),
    it is already legal C++ and must NOT be cast-rewritten — hence the
    negative lookbehind blocking '.', '->' and word chars before it.
    """
    for base, end, gname, gtype in store.struct_instances:
        _stru_name = 'stru_%X' % base
        _pattern = r'(?<![.>\w])' + _stru_name + r'\.([a-zA-Z_]\w*(?:\[\d+\])?)'
        _replacement = r'((%s *)&%s)->\1' % (gtype, gname)
        code = re.sub(_pattern, _replacement, code)
    return code


# ============================================================
# Main entry
# ============================================================


def _declare_leaked_nval_locals(code):
    """[retired #528] Do not synthesize declarations for leaked nValN identifiers.

    A leaked identifier is an unresolved/unnamed global or a missing local
    annotation.  Synthesizing a stack local silently shadows the real binding
    (e.g. 0xd8e480 g_nScriptFogParamC and 0x5dc3dc g_nPendingCombatRoleIndex),
    changing persistence and types.  Leave the identifier untouched so the
    compiler/link gate fails closed and the annotation must be fixed.
    """
    return code


_RE_574_MEMORY_STORE = re.compile(r'^(\s*)MEMORY\[([^\]]+)\]\s*=\s*(.+?);\s*$', re.M)


def _fix_574_absolute_memory(code, ctx):
    """[574] Hex-Rays 绝对地址存储伪名：MEMORY[addr]=v -> *(_DWORD *)(addr)=v。

    仅保留已验证的绝对地址存储改写（UITabCtrl::SetItemParam 0x46d0c3 mov [0x44],ecx ->
    decomp MEMORY[0x44] = nItemParam）。`_E<hex>(x)` 绝对调用改写已于 2026-12-21 退役：
    `_E68(this)` 实为 0x4ceaf0 CEffMgr::ReleaseAllEffects(this) thiscall 调用，截断为
    `((void (__cdecl *)(void *))0xE68)(this)` 是错误地址+错误 ABI（ev_0490）；未识别符号必须
    在注解层恢复，禁止按 `_E<hex>` 猜地址截断。env PAL3_DISABLE_574_ABS=1 关闭本规则
    （默认开启；关闭会使 UITabCtrl 生成 MEMORY[0x44] 无法编译，仅调试用）。
    """
    import os as _os
    if _os.environ.get('PAL3_DISABLE_574_ABS') == '1':
        return code
    code = _RE_574_MEMORY_STORE.sub(lambda m: '%s*(_DWORD *)(%s) = %s;' % (m.group(1), m.group(2), m.group(3)), code)
    return code




def _fix_590_batch(code, ctx=None):
    """[#590] operator-= 断名 / _ftol() 零参 ABI / char* 双指针加法 / struct 局部 0.0 赋值。

    `_ftol` 的证据与 ABI 见 include/pal3/ida_defs.h:259：原函数 0x553514 读取
    隐式 x87 ST0、无栈参数、plain ret。此处必须保留 `_ftol()`（不能补 0.0：
    补参会再压入 0.0，使结果恒 0 且丢失 ST0 计算值）。
    """
    import os as _os, re as _re
    if _os.environ.get('PAL3_DISABLE_590_BATCH') == '1':
        return code
    code = _re.sub(r'(\w+)::operator\)([-+=])', lambda m: '%s::operator%s=' % (m.group(1), m.group(2)), code)
    code = _re.sub(r'\+\s*\(char \*\)\(', '+ (', code)
    # 4) *(reg_X - N) -> *((_DWORD *)reg_X - N)
    code = _re.sub(r'\*\(\s*(reg_[A-Za-z0-9]+)\s*-\s*(\d+)\s*\)',
                   lambda m: '*((_DWORD *)%s - %s)' % (m.group(1), m.group(2)), code)
    # 5) sizeof(CHAR_ARRAY) -> 注解尺寸（头侧 char[] 无界，sizeof 非法）
    try:
        _gmap = {}
        # 单一读点：annotation_view（缺失/坏 JSON 返回 None -> 等价于原 except pass）
        _gd = _annotation_view().load_annotation_json('globals.json') or {}
        for _k, _v in (_gd.items() if isinstance(_gd, dict) else []):
            if isinstance(_v, dict):
                _t = str(_v.get('type') or '')
                _m = _re.match(r'^char\s*\[(\d+)\]$', _t)
                if _m and _v.get('name'):
                    _gmap[_v['name']] = _m.group(1)
        if _gmap:
            code = _re.sub(r'sizeof\s*\(\s*([A-Za-z_]\w*)\s*\)',
                           lambda m: _gmap.get(m.group(1), m.group(0)), code)
    except Exception:
        pass
    try:
        from pipeline.gen.data import store as _st
    except Exception:
        try:
            from gen.data import store as _st
        except Exception:
            _st = None
    structs = set(getattr(_st, 'struct_members', {}) or {}) if _st else set()
    if structs:
        out, decls = [], {}
        for ln in code.split('\n'):
            m = _re.match(r'\s*(?:struct\s+)?(\w+)\s+(\w+);\s*$', ln)
            if m and m.group(1) in structs:
                decls[m.group(2)] = m.group(1)
            m2 = _re.match(r'\s*(\w+)\s*=\s*0\.0;\s*$', ln)
            if m2 and m2.group(1) in decls:
                ln = '    ZeroMemory(&%s, sizeof(%s));' % (m2.group(1), m2.group(1))
            out.append(ln)
        code = '\n'.join(out)
    return code


_RE_614_NVAL_INT = re.compile(r'(?m)^(\s*)int\s+(nVal\d+)\s*;([^\n]*P-A5[^\n]*)$')


def _fix_614_nval_ptr(code):
    """[retired #614] Kept as a no-op; P-A5 no longer synthesizes nValN locals."""
    return code


_RE_614_PMF_CMP = re.compile(r'\((bool|int|void|unsigned long)\s*\(\s*\*\s*\)\s*\(([^)]*)\)\)([^;=!]*?)([!=]=)\s*([A-Za-z_]\w*)::([A-Za-z_]\w*)')


def _fix_614_pmf(code, ctx=None):
    """[#614] cdecl 函数指针与成员函数指针比较：两侧取位面(ulong)后比较，成员侧按 LHS 形参构造具体 PMF 类型消重载歧义。"""
    if os.environ.get('PAL3_DISABLE_614_PMF') == '1':
        return code

    def _repl(m):
        _ret, _params, _expr, _op, _cls, _me = m.groups()
        if not _pmf_target_safe('%s::%s' % (_cls, _me), allow_overload=True, ctx=ctx):
            return m.group(0)
        _ps = [x.strip() for x in _params.split(',') if x.strip()]
        if _ps and _ps[0].replace(' ', '').startswith(_cls + '*'):
            _ps = _ps[1:]
        _pmf = '%s (__thiscall %s::*)(%s)' % (_ret, _cls, ', '.join(_ps) if _ps else 'void')
        return '((unsigned long)(%s (*)(%s))%s %s _PmfToInt((%s)&%s::%s))' % (
            _ret, _params, _expr, _op, _pmf, _cls, _me)

    code = _RE_614_PMF_CMP.sub(_repl, code)

    # 裸 `!Cls::Method`（无调用）→ !位面；返回型取同段里该方法的 cdecl cast 形，缺省 int
    for _m in set(re.findall(r'(?<![\w:>])!\s*([A-Za-z_]\w*)::([A-Za-z_]\w+)(?![\w(])', code)):
        _cls, _me = _m
        if not _pmf_target_safe('%s::%s' % (_cls, _me), allow_overload=True, ctx=ctx):
            continue
        _rt = 'int'
        _mm = re.search(r'\((\w+)\s*\(\s*\*\s*\)\s*\(\s*' + _cls + r'\s*\*', code)
        if _mm:
            _rt = _mm.group(1)
        _pmf = '%s (__thiscall %s::*)(void)' % (_rt, _cls)
        code = re.sub(r'!\s*' + _cls + r'::' + _me + r'(?![\w(])',
                      '!_PmfToInt((%s)&%s::%s)' % (_pmf, _cls, _me), code)
    return code

def _fix_617_com_value_locals(code):
    """[#617] Hex-Rays 把 COM 接口按值当局部（`IDirectInputDevice8 v9;`）时，改为字节视图并按位面读写。"""
    if os.environ.get('PAL3_DISABLE_617_COMVAL') == '1':
        return code
    _vs = re.findall(r'^\s*IDirectInputDevice8\w*\s+(\w+)\s*;', code, re.M)
    if not _vs:
        return code
    for _v in set(_vs):
        code = re.sub(r'^(\s*)IDirectInputDevice8\w*\s+' + _v + r'\s*;', r'\1unsigned char ' + _v + ';', code, flags=re.M)
        # v = <ptr>[...];  →  v = *(unsigned char *)&<ptr>[...];
        code = re.sub(r'(\b' + _v + r'\s*=\s*)([A-Za-z_]\w*\[[^]]*\])\s*;',
                      r'\1*(unsigned char *)&\2;', code)
        # *(_BYTE *)&v  /  *(char *)&v  →  v
        code = re.sub(r'\*\s*\(\s*(?:_BYTE|unsigned char|char)\s*\*\s*\)\s*&' + _v + r'\b', _v, code)
        # *ptr = (IDirectInputDevice8)(v - 1);  →  *(unsigned char *)ptr = v - 1;
        code = re.sub(r'\*(?P<p>[A-Za-z_]\w*)\s*=\s*\(IDirectInputDevice8\w*\)\(\s*(?P<e>[^;]+?)\s*\)\s*;',
                      r'*(unsigned char *)\g<p> = \g<e>;', code)
    # [617 2026-12-22] Hex-Rays 把 COM 指针当类型化指针做 +1/-1/索引；原版全部按字节。
    # 本规则只在存在 COM 值局部（当前仅 PollInputState 0x403000）时触发。
    code = re.sub(r'\(size_t\)&([A-Za-z_]\w*)\[2\]', r'(size_t)((char *)\1 + 2)', code)
    code = re.sub(r'\(int\)&([A-Za-z_]\w*)\[2\]', r'(int)((char *)\1 + 2)', code)
    code = re.sub(r'\(IDirectInputDevice8 \*\)\(([A-Za-z_]\w*) - 1\)',
                  r'(IDirectInputDevice8 *)((char *)\1 - 1)', code)
    code = re.sub(r'\*\s*\(unsigned char \*\)&([A-Za-z_]\w*)\[-1\]',
                  r'*((unsigned char *)\1 - 1)', code)
    code = re.sub(r'\(\(IDirectInputDevice8 \*\)\(\(IDirectInputDevice8 \*\)([A-Za-z_]\w*) \+ 1\)\)',
                  r'((IDirectInputDevice8 *)((char *)\1 + 1))', code)
    code = re.sub(r'\(\(int \*\)([A-Za-z_]\w*)\)\[\(_DWORD\)([A-Za-z_]\w*)\]\s*=\s*0;',
                  r'*((unsigned char *)\1 + (unsigned int)\2) = 0;', code)
    return code

def _fix_618_free_artifacts(code):
    """[#618] free_functions 的 decomp 伪名：编码地址的 thunk 名、无类定义的限定调用、伪 hook 形参。"""
    if os.environ.get('PAL3_DISABLE_618_FREEART') == '1':
        return code
    # 1) void* 值写进 void** 局部
    code = code.replace('(void *)(g_pScriptObjArray)', '(void **)(g_pScriptObjArray)')
    # 2) 未声明的 hook 过程形参 fn -> 原版真实回调 0x005417C0。
    #    原版 WinMain 在 0x54195f 明确 `push 0x5417c0; push 0xd; call SetWindowsHookExA`；
    #    0x5417c0 体读取 nCode/wParam/lParam 并经 0x56a16c 调 CallNextHookEx，是
    #    WH_KEYBOARD_LL(13) 的 LRESULT CALLBACK KbdHookProc(int,WPARAM,LPARAM)。
    #    decomp 未声明 `fn`；0x5417c0 已按 A 级证据落库为 KbdHookProc
    #    并解除 external_exclusions，这里直接发符号（不再发原版 VA 字面量，
    #    重建 exe 中该 VA 不保证对应原函数）。绝不传 0/NULL 删除钩子。
    code = code.replace('SetWindowsHookExA(13, fn,',
                        'SetWindowsHookExA(13, KbdHookProc,')
    # 3) double 当指针
    code = code.replace('(PAL3 *)g_CurrentTime', '(PAL3 *)(unsigned long)(g_CurrentTime)')
    # 4) [2026-12-21 退役，审计 §19] 名字自带地址的伪函数（nearby_XXXX / crt_sub_XXXX /
    #    SingletonThunk_XXXX）不再改写为 `(*(void (__cdecl *)(...))0xVA)(args)` 变参函数指针：
    #    该转换丢弃调用约定/返回值/参数类型，是静默 ABI 降级占位。改为原样保留，让编译/链接
    #    fail-closed，缺失函数必须走注解/IDA 取证补名与原型。
    # 5) [2026-12-21 退役，审计 §19] 排除类的 `_auto_XXXX` 伪方法（含 VFileSystem::_auto_4221d0
    #    硬编码 0x004221D0）同样不再改写为变参函数指针；原样保留，fail-closed。
    # 6) 定义行缺调用约定：functions.json sig_model.cc=fastcall（惰性加载）
    _fc = _load_618_fastcall_names()
    for _n in _fc:
        code = re.sub(r'^((?:void|int|bool|unsigned \w+) )(%s\()' % re.escape(_n),
                      r'\1__fastcall \2', code, flags=re.M)
    return code


# [阶段5 第一批] 原为模块导入期 IO（`_fix_618_free_artifacts._fc = ...`）且带
# `os.getcwd()` 回退；改为首次调用时惰性加载，路径走 annotation_view 单一读点。
_618_FASTCALL_NAMES = None


def _load_618_fastcall_names():
    """functions.json 中 sig_model.cc=fastcall 的函数名（惰性一次加载）。"""
    global _618_FASTCALL_NAMES
    if _618_FASTCALL_NAMES is not None:
        return _618_FASTCALL_NAMES
    _fc = {}
    try:
        _fj = _annotation_view().load_annotation_json('functions.json') or {}
        for _e in _fj.values():
            _sm = (_e or {}).get('sig_model') or {}
            if _sm.get('cc') == 'fastcall' and _e.get('name'):
                _fc[_e['name']] = True
    except Exception:
        pass
    _618_FASTCALL_NAMES = _fc
    return _fc


def _run_inner(code, ctx):
    """Stage 5: compiler compatibility fixups (text-level, no AST)."""
    code = _declare_leaked_nval_locals(code)

    # [#364] IDA 内建名 → 标准 C 拼写的唯一映射点（type_names），幂等。
    try:
        from type_names import normalize_ida_int_types as _norm_tn
    except ImportError:
        from pipeline.gen.type_names import normalize_ida_int_types as _norm_tn
    code = _norm_tn(code)
    # Strip __noreturn (VC6 doesn't support this IDA attribute)
    # 2026-10-14 T145：同 emit_headers.py:767——原正则漏 `void __noreturn Cls::M()` 声明符形
    # ⇒ RenderTarget2.cpp:3260 C2143/C2182/C1004；实测 `\b__noreturn\b\s*` 后消失。
    code = re.sub(r'\b__noreturn\b\s*', '', code)

    # Strip 'virtual' from free function definitions (not valid for non-member functions)
    if ctx.is_free_function:
        code = re.sub(r'\bvirtual\s+', '', code)

    # Strip Hex-Rays j_ thunk class scope from member calls:
    #   obj->j_ClassName::Method() → obj->Method()
    # These are IDA decompiler artifacts — the binary has a direct call,
    # Hex-Rays incorrectly inserts the thunk class name as scope qualifier.
    # Only affects call sites (-> form), not function definitions.
    code = re.sub(r'->j_([A-Z]\w*)::', '->', code)

    # Strip j_ prefix from thunk-qualified casts:
    #   ((j_NPC *)nVal)->NPC::Method() → ((NPC *)nVal)->NPC::Method()
    # The explicit qualified call target is unchanged, so the cast type
    # spelling is cosmetic.
    code = re.sub(r'\(j_([A-Z]\w*)\s*\*', r'(\1 *', code)

    # Strip Hex-Rays mangled name decorations in qualified method calls:
    #   obj->Class::?method@namespace@@...() → obj->Class::method()
    #   obj->?method@namespace@@...()        → obj->method()
    # The ?...@...@...@... suffix is MSVC mangling that leaks through
    # when Hex-Rays can't resolve the call target.
    code = re.sub(r'::\?(\w+)@[A-Za-z0-9_@]+(?=\()', r'::\1', code)
    code = re.sub(r'->\?(\w+)@[A-Za-z0-9_@]+(?=\()', r'->\1', code)

    # Replace compiler-generated _scalar_dtor calls with equivalent expressions.
    # _scalar_dtor(this, 1) = delete + destructor = delete this
    # _scalar_dtor(this, 0) = destructor only = ~ClassName(this) -- handled by dtor body
    # _scalar_dtor may have address suffix (_scalar_dtor_XXXX)
    code = re.sub(r'(\w+)\s*->\s*_scalar_dtor\w*\s*\(\s*(\w+)\s*,\s*1\s*\)', r'delete \1', code)
    # also handle single-param form: _scalar_dtor(char deleting)
    code = re.sub(r'(\w+)\s*->\s*_scalar_dtor\w*\s*\(\s*1\s*\)', r'delete \1', code)
    code = re.sub(r'(\w+)\s*->\s*_scalar_dtor\w*\s*\(\s*0\s*\)', r'', code)

    # _sdtor_call_dtor is an alternate name for the scalar deleting destructor
    # generated by some Hex-Rays versions (same semantics as _scalar_dtor).
    # Also handles: _sdtor_N (address-suffixed), dot access (.), arrow (->).
    for _dtor_pat in (r'_sdtor_call_dtor', r'_sdtor_\w+'):
        code = re.sub(r'(\w+)\s*->\s*' + _dtor_pat + r'\s*\(\s*(\w+)\s*,\s*1\s*\)', r'delete \1', code)
        code = re.sub(r'(\w+)\s*\.\s*' + _dtor_pat + r'\s*\(\s*(\w+)\s*,\s*1\s*\)', r'delete \1', code)
        code = re.sub(r'(\w+)\s*->\s*' + _dtor_pat + r'\s*\(\s*1\s*\)', r'delete \1', code)
        code = re.sub(r'(\w+)\s*\.\s*' + _dtor_pat + r'\s*\(\s*1\s*\)', r'delete \1', code)
        code = re.sub(r'(\w+)\s*->\s*' + _dtor_pat + r'\s*\(\s*0\s*\)', r'', code)
        code = re.sub(r'(\w+)\s*\.\s*' + _dtor_pat + r'\s*\(\s*0\s*\)', r'', code)

    # P-ACTOR-1 (2026-11-22) HIBYTE(this) 宏展开炸点——句内形态合法化(值语义恒等):
    #   hexrays 把「对 spill 槽 this 的字节读取」渲染为 HIBYTE(this)(值语义忠实);
    #   但 HIBYTE 宏 = LOBYTE(HIWORD(x)), HIWORD 对右值取址 ⇒ VC6 C2102
    #   (Actor.cpp×4 + GRPinput/RenderTarget3/ScriptSystem 等跨单元)。
    #   原二进制字节指纹(push ecx; mov al,[esp+3] = VC6 对 ((BYTE*)&p)[3]
    #   的 spill 开译, 见 tools/actor_layout_probe_20261122.py)对应的源码
    #   lvalue 形态 hexrays 已合并丢失, 就地合法等价形只有移位式。
    #   (BYTE)((DWORD)this >> 24) 与 HIBYTE(this) 值恒等, 句内替换零结构改动。
    #   L1 差异挂账: VC6 源码形态未复原(data/status/l1_hunt_queue_20261119
    #   同域), 7 函数修复前零 L1 无损失。
    code = code.replace('HIBYTE(this)', '(BYTE)((DWORD)this >> 24)')

    # P-ACTOR-2 (2026-11-22) (&E)[0] → E[0]——hexrays 渲染形态 × 成员类型变化的
    #   语义漂移修正(通用恒等, 非特设):
    #   旧 char 标量时代 `(&x)[0]` = x[0] = x 本值(hexrays 对标量取址下标的惯用
    #   渲染); 成员类型变 char[2](union 视图)后 `&x` = char(*)[2], `[0]` 解引用
    #   得整个数组 ⇒ 与标量比较/赋值炸(C2040/C2440, RoleSystem 1070/1079/6278/
    #   8460 实证)。C 语义: `(&E)[0]` ≡ *(&E+0) ≡ E; 替换为 `E[0]` 在标量时恒等、
    #   数组时恢复「取首元素」原意 ⇒ 两型皆忠实。
    #   [守卫 20261123] 仅成员路径(E 含 '.'/'->'): 裸标识符 E 对**标量/void* 全局**
    #   (off_/dword_ 族)时 `E[0]` 不合法——`(&E)[0]`=E 本值(合法) vs `E[0]`=解引用
    #   E(C2036 void* unknown size, SkillUI/PropUI/StateUI 新增34错实证)。
    #   「标量时恒等」论证对裸标识符不成立=标量 E[0] 本就不合法。union 裁决的
    #   实证站点全为成员路径 ⇒ 收窄成员路径, 裸名保持原样(现形归因另案)。
    def _pa2_rewrite(m):
        _e = m.group(1)
        if ('.' in _e) or ('->' in _e):
            return _e + '[0]'
        return m.group(0)
    code = re.sub(r'\(&([A-Za-z_][\w.>\[\]()-]*)\)\[0\]', _pa2_rewrite, code)

    # P-ACTOR-4 v2 (20261123) hexrays 数组基址赋值渲染伪影——C2440 数组名赋值:
    #   `*(_DWORD*)&槽 = ARRNAME;`(ARRNAME 为 decl 数组名)——C 数组不可赋值
    #   (C2106/C2440), 真语义=取数组首地址存槽(Actor.cpp 1911 pnCount=int[44]/
    #   2001 pSrc=ulong[7] 实证)。
    #   v1 教训: 盲加 (unsigned long) 对收 char*/int* 的槽产新 C2440×N(LHS
    #   类型不可知)。v2: RHS 改 `= (int)&NAME[0];`(取首元素地址→(int) 显式
    #   转换, C++ 合法, 类型自动适配任意 LHS 槽; decl 表驱动只对真数组名替换,
    #   标量名不误伤)。误伤残留: 合法标量赋值若同名 decl 数组——文本层不可
    #   分(低概率: 同名 decl 数组+同名标量并存)。
    # v3 (20261123 收敛): 仅匹配 DWORD 槽 LHS 形态(*(_DWORD*)&X[N] = ARR;)
    #   ——char* 槽的 = ARR 本来合法(数组退化), 盲改反而炸(反向 C2440 教训);
    #   cast 用 (DWORD)&ARR[0](取首元素地址→DWORD 显式转换, C++ 合法)
    _arr_decls = {}
    for _m4 in re.finditer(
            r'\b\w+\s+([A-Za-z_]\w*)\s*\[\d+\]\s*(?:;|//)',
            code):
        _arr_decls[_m4.group(1)] = True
    for _an4 in _arr_decls:
        code = re.sub(
            r'(\*\(_DWORD \*\)&\w+\[\d+\]) = %s;' % re.escape(_an4),
            r'\1 = (DWORD)&%s[0];' % _an4, code)

    # P-A16 (2026-11-10) 单点歼灭批次——保留 CEffModel 与 MiniGame1 两型；
    # 其余条目已证实 dead 或迁移到 annotation：②BBTY/③this[16]/⑦RenderTarget nVal/
    # ⑧m_time 生成物无 active 命中；⑥UICursor v11 已由 UICursor.json 0x00535120 的
    # lvars={v11:int} 承接。①CEffModel 的 placement ctor return 形态由前序
    # generic placement-new 变换产生（decomp 原文是 return CEffModel::CEffModel(v1);
    # 已验证直接去掉会令 CEffModel.cpp:113 C2440），A 类。④MiniGame1 的
    # `this[2]` 已迁移到通用 `_fix_this_index_int`（按函数上下文类名取 sizeof），
    # 不再是类名硬编码；其真实字段/布局仍是 annotation 债（待补证）。
    code = re.sub(
        r'return\s+([A-Za-z_]\w*)->CEffModel::CEffModel\(\);',
        r'return new ((void *)\1) CEffModel();', code)
    code = _fix_this_index_int(code, getattr(ctx, 'cls_name', None) if ctx is not None else None)

    # P-A24 (retired 2026-12-31) std namespace cast / std::_Xlen() rule:
    # current decomp already emits `std::_Xlen();` (or has no `((std *)vN)` form);
    # the old regex has 0 active hits in the current corpus and was removed.
    # Do not reintroduce class/namespace-specific source rewrites; if this
    # reoccurs it needs a generic std-runtime/annotation mechanism.

    # P-A17 (2026-11-10) 全局结构体多余解引用——`*stru_XXXX` 传引用时多余 `*`
    #   stru_ 是全局结构对象(非指针), Hex-Rays 对按引用传参误加了解引用 → C2100。
    #   修: 剥 `*` 保留对象本身(引用绑定 ✓)。同时覆盖 stru_ 出现在所有调用实参的形态。
    code = re.sub(r'\*stru_([0-9A-Fa-f]{4,})\b', r'stru_\1', code)
    code = re.sub(r'\*stru_([A-Za-z0-9_]+)\b', r'stru_\1', code)

    # Generic expansion of PMF temporary calls (vN = Cls::Method; vN(obj, args)).
    code = _fix_pmf_var_calls(code)

    # P-A13b (2026-11-11) cast-deref 接收者形态——CCBStageCam:1368 实证:
    #   `*(CEffMgr **)(*(_DWORD *)pfVal + 44)->CEffMgr::CEffMgr();`
    #   (ast_transform 显式this改写把 `Cls::Cls(*(Cls**)EXPR)` 绞成
    #   `*(Cls**)EXPR->Cls::Cls()`——前置解引用被 `->` 绑定, 优先级非法
    #   ⇒ C2059/C2653 级联)。语义: slot+44 存的指针 P = placement 构造地址。
    #   修: `*(Cls **)(EXPR)->Cls::Cls();` → `new ((void *)(*(Cls **)(EXPR))) Cls();`
    #   (P-A13 同族: C++ 无显式 ctor 调用语法, decomp 恒为 placement 伪形态)
    code = re.sub(
        r'\*\((\w+) \*\*\)\(([^;]+)\)->\1::\1\(\);',
        r'new ((void *)(*(\1 **)(\2))) \1();', code)

    # PMF assignment/member-name casts: annotation-driven generic form
    # (no class-name hardcode). Both forms run before _fix_c2440_casts, which
    # converts `(unsigned long)&Cls::Method` to _PmfToInt; overloaded compares
    # are left for _fix_614_pmf to resolve from the LHS signature.
    _pmf_names = _pmf_annotated_method_names()
    code = _fix_pmf_annotated_assignments(code, _pmf_names)
    code = _fix_pmf_annotated_compares(code, _pmf_names)

    # P-A13d-2 (2026-11-22) 接收者前缀形态——P-A13d 宽门漏网修
    #   (CScreenMode::SetMode / gbAudioManager 实证: IAT mangle
    #   ??0gbAudioManager@@QAE@AAHPAUgbAudioMgrDesc@@@Z=(int&,desc*),
    #   stage2 方法化后 `v3->gbAudioManager::gbAudioManager(&v9, &v13);`
    #   被 P-A13d 在 `->` 后 `\b` 照样命中, `v3->` 残留 ⇒
    #   `v3->v9 = gbAudioManager(&v13)` 假成员访问 C2039 级联)。
    #   语义: PTR 上就地构造(C++ 无显式 ctor 语法) ⇒ placement new 兄弟形
    #   (P-A13/P-A13b/P-A13e 同律)。窄门: PTR=\w+ 直接收者+首参 &V 提升为 V。
    #   爆炸半径普查 20261122: 全树 decomp 层 this+引用参 ctor 站=1(本站)。
    code = re.sub(
        r'\b(\w+)->([A-Za-z_]\w*)::\2\(&([A-Za-z_][\w]*)(?:\[\d*\])?,\s*([^;()]+?)\);',
        r'new ((void *)\1) \2(\3, \4);', code)
    # P-A13d (2026-11-12·复刻自丢失版) 就地构造统一律——
    #   `Cls::Cls(&obj, args...)` 显式调用(C++ 无此语法 ⇒ C2661 n-args)。
    #   等价: obj = Cls(args) (ctor+赋值, 同内存位图; VC6 合法形态)。
    #   (CCBStage L5509/5565/5605 三站 gbVec3D 复活实证; 上版随 git checkout
    #   停损误删, 本版为复刻。)
    #   [lookbehind 守卫 2026-11-22] `(?<![.\w>])`: 接收者前缀形态
    #   (`PTR->Cls::Cls(...)` / `obj.Cls::Cls(...)`) 不再被吞——由 P-A13d-2
    #   placement new 化; 未覆盖形态留未改写=编译器可见(fail-loud),
    #   不再静默产假成员赋值。自由形(行首/=/( 后)原语义不变。
    code = re.sub(
        r'(?<![.\w>])([A-Za-z_][\w]*)::\1\(&([A-Za-z_][\w]*)(?:\[\d*\])?,\s*([^;()]+?)\);',
        r'\2 = \1(\3);', code)
    # P-A30 (2026-11-12) fn-ptr cast 形参表 sret 标记剥除——
    #   IAT 白名单 SetType 后 fn-ptr 型里 IDA 的 __return_ptr __struct_ptr 标记
    #   仍保留(GB OBBox GetCenter 实证: `gbVec3D *(__thiscall *)(gbVec3D
    #   *__return_ptr __struct_ptr, gbOBBox *)`)。VC6 无此语法 ⇒ C2061/C2146。
    #   P-A18 归一化只处理签名/头文件; 体内 fn-ptr cast 形参表是漏网形态。
    code = re.sub(
        r'\(__return_ptr\s+__struct_ptr,', '(', code)
    # #228：`RET *__return_ptr __struct_ptr, X` 剥标记时必须保留逗号，
    # 否则 `gbVec3D * gbOBBox *` 两个形参粘成一个 ⇒ C2059 `syntax error ')'`。
    code = re.sub(r'__return_ptr\s+__struct_ptr,', ', ', code)

    # P-A11 (2026-11-10) 占位字段的基类限定剥除——CEffSParticle/CEffAction 等
    #   `m_pEM->CEffObj::_tail_000[4]` 形态: m_pEM 静态类型 CEffMgr* 不含 CEffObj
    #   基类 → C2039 'CEffObj' is not a member of 'CEffMgr' (39 错实证)。
    #   占位字段(_tail_/_gap_/_pad_/_todo_)均从宿主 +0 起始——剥限定后偏移不变
    #   (CEffMgr._tail_000[43312]@+0x0 与 CEffObj._tail_000@+0x0 对账实证)。
    code = re.sub(
        r'->([A-Z]\w*)::((?:_tail_|_gap_|_pad_|_todo_)[A-Za-z0-9_]*(?:\[[^\]]*\])?)',
        r'->\2', code)

    # P-A10 codecvt/CCBStage 源形态替换已于 2026-12-30 删除：当前 active decomp 与
    # 生成源均无 j_j_codecvt_base/std::codecvt_base/do_always_noconv 命中，旧函数名硬编码
    # 为死代码；如未来重现，先补 annotation/通用机制，不再按类名硬编码。
    # P-A4 RETIRED (2026-12-21, ev_0475): Hex-Rays leaked undeclared identifier
    #   `Buffer` in CCBAttackSequen::InitCombatSlot was the annotated global
    #   0x017a89e8 (now g_szCombatSlotButtonTexturePath, char[256]); synthesizing
    #   `char Buffer[260]` here shadowed the persistent global.  No local
    #   declaration is synthesized: unresolved identifiers must fail closed at
    #   compile/link and be fixed in the annotation layer instead.


    # P-A2 (2026-11-09) 数据成员的基类限定剥除: obj.Class::dataField → obj.dataField
    #   (Hex-Rays 基类限定泄漏到数据访问;方法限定 Class::Method( 不受影响——
    #    那些是显式分派语义,ROWTABLE 标记依赖)。判据: 点形态`.`+限定名大写开头。
    code = re.sub(r'\.([A-Z]\w*)::(?=[A-Za-z_]\w*\b(?![\s]*\())', '.', code)

    # P-A3 (2026-11-09) _vftable 虚表字段名泄漏: IDA把vptr当具名字段访问,
    #   C++生成后virtual方法自带隐式vptr,无_vftable成员 → 改 *(void**)expr。
    #   实测 CGameData.cpp:284 C2535/_vftable not a member。
    code = re.sub(r'\b([A-Za-z_][\w]*)->_vftable\b', r'*(void **)\1', code)

    # GetSys 静态限定硬编码已于 2026-12-30 删除：当前 active decomp 无裸 GetSys 调用；
    # 如未来重现，应由 annotation/静态方法通用限定机制处理，不再写死 UIScene。
    # Win32 `ShowWindow` 被继承来的 1 参成员遮蔽 ⇒ 非限定的 **2 实参**调用补 `::`
    # （机制由真实 MSVC6 编译复现；安全性见该函数上方注释；11 处真实站点全部 2 实参）
    code = _qualify_win32_showwindow(code)

    # Text-level substitutions (type aliases, suffixes, thunk classes)
    code = _apply_text_substitutions(code, ctx)

    # VC6 doesn't know C99/C++11 integer literal suffixes LL/ULL/ll/ull.
    # The MSVC-specific equivalent is i64/ui64. Same 64-bit constant, same
    # generated code bytes. (Removing the suffix would change semantics:
    # constants wider than 32 bits would be truncated by VC6.)
    code = re.sub(r'\b([0-9][0-9a-fA-FxX]*)[uU][lL]{2}\b', r'\1ui64', code)
    code = re.sub(r'\b([0-9][0-9a-fA-FxX]*)[lL]{2}\b', r'\1i64', code)

    # Algebraic decomposition: (char *)this + S*var + C → this->array[var].field
    code = _decompose_raw_pointer_arithmetic(code)

    # ASM fixups
    code = _fix_asm_float_constants(code)
    code = _emit_asm_float_defs(code)
    code = _fix_asm_data_labels(code)
    code = _fix_asm_hex_ambiguity(code)

    # Static method call conversion
    code = _fix_static_method_calls(code)
    code = _fix_zero_param_calls(code)

    # `_fix_explicit_this_calls` 已于 2026-12-12 退役（#682：全仓零生产调用，删除）。
    #   ② **函数定义头** `BOOL Cls::CreateObj(3 参)` 因 decomp 侧记 2 参而被改写成
    #      `BOOL ((Cls *)CCBUI **ppUI)->CreateObj(...)` ⇒ C2199/C2143/C2447。
    # 链式守卫已修 ①；② 的根治前提是**元数取自注解声明**（编译器实际读的那份），
    # 即 R16"消费者实际读哪份声明"。实测净效应：C2660 **0**、总错误 +2 ⇒ 门禁拦下。
    # 旧 19 项单测已随该函数退役删除；当前 tests/test_explicit_this_call.py 仅保留
    # _sig_arity/rewrite_explicit_this_call 纯函数契约，live 531 单测在
    # tests/test_531_explicit_this_calls.py。待"注解元数"可用后再谈恢复接线。

    # Register-this alias elimination
    code = _fix_register_this_alias(code)

    # Reference parameter restoration
    code = _fix_ref_params(code, ctx)
    code = rewrite_deleting_dtor_calls(code)  # [T4 批1] B 组删析构渲染还原
    # [N18 2026-11-19] mangle 收编后新渲染形 (~Cls(arg) 直呼) 剥 flags 织入参
    from textutil import rewrite_sdtor_newform_calls as _rsn
    code = _rsn(code)
    # [导入引擎接口族 2026-11-19] IAT 槽方法 bare 调用形的成员化**不走独立改写器**
    # ——数据合流 routed_free_by_name(data.py)后由既有路由器统一处理
    # (三条改写器收敛律: 同变换多数据源喂数, 机制唯一; 曾另写第三条器已撤)。
    code = strip_singleton_thunk_glue(code)   # [T5(i)] 合成物胶水剥离
    code = strip_singleton_thunk_args(code)    # [D2b] 伪参剥离（B9 零栈参证据）

    # ulong* → uint* cast fix
    code = _fix_ulong_uint_cast(code)

    # [指针算术优先级修] 已于 2026-12-12 退役（#682：零生产调用，删除）

    # operator new return value cast (MSVC6 requires explicit void* → T*)
    code = _fix_operator_new_cast(code)
    # P-A19 v2 (2026-11-12) 声明感知转译——原全局 replace 拆除(破坏面/承重面
    # 双重人格定谳见 _p19_decl_aware_new_cast docstring)
    code = _p19_decl_aware_new_cast(code)
    # [簇 A 管线修复 2026-10-31] new 表达式化（E 形验证：SEH 序言回归）
    # [v2 修 2026-10-31] 只匹配 T::T() 构造形 + result=None 防护
    code, _new_hits = _rewrite_new_expression(code)

    # C2440 cast insertion: pointer RHS into DWORD slots + ptr/ptr sign
    code = _fix_singleton_byvalue_decls(code)
    code = _fix_c2440_casts(code, ctx)
    code = _fix_stale_pointer_lvar(code)
    code = _fix_ptr_int_compare(code, ctx)
    code = _fix_uchar_arg_to_char(code)
    code = _fix_coerce_macro(code)
    code = _fix_ptr_misc_families(code, ctx)
    # [#354] PtrArray 对象被当数组基址（C2784 std::operator+ 模板残留）→ .m_pData
    code = _fix_ptrarray_member_arith(code)

    # 浮点字面量形态：float 目标赋值表达式的 double 字面量/cast → float 形态
    # （原始 x87 dword 操作数尺寸为证据；FPU 批次组件 3.5）
    code = _fix_float_literal_form(code, ctx)

    # 单用途 GetInstance() 临时变量内联回 receiver：恢复 VC6 先压参数后求 receiver 的调用序。
    code = _inline_single_use_call_receiver(code, ctx)

    # 单用途 FPU 伪变量内联：【停用】（2026-09-26 Render2 实验：原始源码本身
    # 使用具名 float 临时——ORIG 先算 height 除法后算 width 的求值顺序即证据；
    # 内联翻转求值序 nd 257→261。类型注解+字面量形态已足够复现 FPU 编码。
    # 保留实现供未来有字节证据支持的个别函数手动启用。）
    # code = _inline_single_use_fpu_vars(code, ctx)

    # Empty if-body before else
    code = re.sub(
        r'^(\s*)if\s*\((.*?)\)\s*\n\s*else\b',
        r'\1if (\2)\n\1{\n\1}\n\1else',
        code, flags=re.MULTILINE
    )

    # if-with-comment-body: stage3 comments out vtable accesses inside if
    # bodies, leaving bare comments without braces. MSVC6 C2143.
    code = re.sub(
        r'^(\s*)if\s*\((.*?)\)\s*\n(\s*//.*?)$',
        r'\1if (\2)\n\1{\n\3\n\1}',
        code, flags=re.MULTILINE
    )

    # Hex-Rays (int)this cast artifact: Method((int)this) → this->Method()
    # This is a self-call where Hex-Rays inserted an (int) cast on this.
    #
    # FIX(2026-09-18)：`\b(\w+)\(` 也会命中**限定/成员调用之后**的形态，于是
    #   obj->Cls::Method((int)this)   →   obj->Cls::this->Method()   (畸形，且丢实参)
    #   ::ShowWindow((int)this)       →   ::this->ShowWindow()       (畸形)
    # 实测改前生成树里这类畸形共 **15 处**（`::this->Xxx` / `->this->ShowWindow`）。
    # 本替换的语义只适用**未限定**的自调用 `Method((int)this)`，故加负向后顾排除
    # `\w` `:` `.` `>`：限定形态交给 ast_transform 的显式-this 分支处理（它会给出
    # `(obj)->Cls::Method(rest)` 或实施静态调用，都比畸形文本可读且报错准确）。
    # 路由门控 2026-10-07（复核 R-A/B/C）：成员形仅当类+基类链有成员——否则还原原文（保实参）
    def _route_sub(m):
        name = m.group(1)
        try:
            v = call_route(name, getattr(ctx, 'cls_name', None),
                           member_index=getattr(ctx, 'member_index', None),
                           classless=getattr(ctx, 'classless_names', None))
        except Exception:
            v = 'member'
        if v == 'member':
            return 'this->%s()' % name
        return '%s((int)this)' % name       # R-B：还原实参（非 0 参形）
    code = re.sub(r'(?<![\w:.>])(\w+)\(\(int\)this\)', _route_sub, code)

    # !this null check → (this == NULL)
    code = re.sub(r'\b!this\b', '(this == NULL)', code)
    code = re.sub(r'\bthis\s*==\s*0\b', '(this == NULL)', code)

    # return byte_1010101 → return (void*)byte_1010101
    code = re.sub(r'return\s+byte_1010101', r'return (void*)byte_1010101', code)

    # Struct overlap resolution
    code = _resolve_stru_overlap(code)

    # Typed pointer arithmetic: *(this + N) = (Type*)val
    code = re.sub(
        r'\*\(this\s*\+\s*(\d+)\)\s*=\s*\([^)]+\*\)\s*(\w+)',
        r'*((_DWORD *)this + \1) = (unsigned long)(\2)',
        code
    )

    # [债3 2026-11-10 删除死代码] 原块 `... and False else False` 恒 False 从未运行。
    # 其目标问题(g_ 标量误下标)已被 annotation 数组类型路径覆盖——
    # globals.json 数组条目(int[44] 等)直接发真数组声明,下标访问合法。
    # 复活反而会把真数组误改写为指针算术(误伤实证: g_nCBRoleAttackTable 等
    # 44 符号全已有正确数组类型)。零行为变化,诚实化删除。

    # --- H（2026-09-15）：dtor 形参被剥后残留的自由变量（必须放在本函数**最末**） ---
    #
    # 问题：`pipeline/gen/stages/stage1_structural.py:177-190` 对析构函数
    # 「Dtor: strip all params」**无差别剥掉全部形参**。其本意是剥掉隐式的 `Cls *this`，
    # 但当签名里除 `this` 外**还有真实语义形参**时（实测全树 9 个 dtor），
    # 该形参名会变成自由变量。例：
    #   decomp signature = `virtual void *__thiscall(AStarPathFinder *this, char a2)`
    #   decompiled_c     = `void *__thiscall AStarPathFinder::~AStarPathFinder(AStarPathFinder *this, char a2)`
    #                      `{ AStarPathFinder::ReleaseAll(this); if ((a2 & 1) != 0) operator delete(this); ... }`
    #   生成后 : .h `~AStarPathFinder();` / .cpp `AStarPathFinder::~AStarPathFinder()`
    #           但函数体仍写 `if ( (a2 & 1) != 0 )`
    #
    # 后果**不是恒定的**：`a2`/`nVal` 这类名字在 VC6 自动名体系里（`globals.h` 的
    # `char a2[]` 等）**常常恰好存在同名全局** → 于是**侥幸编译通过**；一旦 IDA 的自动名
    # 换代（干净重建后 `0x590638` 从 `int a2` 变成 `char a2[]`），同一行就报
    # `C2296 '&' : illegal, left operand has type 'char []'`。
    # ⇒ 这是"**看 globals.h 里恰好有没有那个名字**"的**假通过**路径，而非稳定的正确产物。
    # 该缺陷**长期存在**：2026-09-01 基线里同一行就是 `C2065 'a2' : undeclared identifier`。
    #
    # 修法：**每个函数体的调用形态已经蕴含了调用时传入的 flag 值**。签名里该形参名已被
    # stage1 删除，故把函数体内对它的引用**替换为那个常量**即恢复原语义 ——
    # 这不是猜测，是「调用点已给出该值」的直接推论。
    #
    # 单参形态（实测全树 9 个 dtor 中 6 个是单参）确定的语义只有一种：
    # VC6 标量删除析构的 deleting flag，且该析构体**自身**负责 `operator delete`，
    # 故它是在 `delete p` 路径上被调用的，flag 恒为 **1**。
    #   `CEffgbParticle::~CEffgbParticle(int,int,int,int *,int,int)` 等多参形态
    #   **无法从单点确定**，本处**不动**（留给 Phase 2 / 或改为保留形参的根治方案）。
    #
    # 【位置要求】必须放在本函数**末尾**：前面多处 `code = re.sub(...)` 会整体覆盖 `code`，
    # 放在中间会被覆盖掉（captain 第一版即因此静默失效）。
    _sig_h = getattr(ctx, 'sig', None) or ''
    # 真实 sig 形如 `virtual void *__thiscall(AStarPathFinder *this, char a2)` ——
    # **含显式 `this`**，故必须先剔除它，剩下的才是被 stage1 剥掉的语义形参。
    #
    # ⚠️⚠️ 必须有 `ctx.is_dtor` 守卫（2026-09-15 独立复核 M1 抓出，captain 补）：
    # 缺此守卫时，本块会命中**任何**「恰好 1 个 int/char 类形参」的**普通函数**，
    # 把该形参名在整段函数体里替换成常量 `1` ⇒ **语义损坏**，不只是语法错：
    #   decomp    : *(_DWORD *)(result + 362768) = a2;      // 存形参
    #   generated : int CEffCylinder::Update(int 1) { ... *(_DWORD *)(result + 362768) = 1; }
    # 实测半径：谓词命中 decomp 51 个函数，其中**真 dtor 只有 1 个**；
    # `pal3/src` 里 **30 处签名 / 17 个文件**被毁（含 `int 1`/`char 1` 这类非法形参名）。
    # 更危险的是**它让度量反向**：受害者文件本来全是 fail，被解析崩塌后
    # error_count 反而下降（18:24→18:40 的「−294 修正」里 −293 全是这个假降），
    # 而 `compile_regression.py` 只比 ok/fail ⇒ **无门禁可发现**。
    # 故本块**仅对析构函数**生效，且只限「单参标量 deleting flag」这一确定语义。
    _m_h = re.search(r'\(\s*([^)]*)\)', _sig_h)
    if _m_h and getattr(ctx, 'is_dtor', False):
        _params_h = [p.strip() for p in _m_h.group(1).split(',') if p.strip()]
        _params_h = [p for p in _params_h if not re.search(r'\bthis\b', p)]
        if len(_params_h) == 1:
            _pn_h = re.search(r'([A-Za-z_]\w*)\s*$', _params_h[0])
            _pt_h = _params_h[0][:_pn_h.start()].strip() if _pn_h else ''
            if _pn_h and re.fullmatch(r'a\d+', _pn_h.group(1)) and \
                    _pt_h in ('char', 'int', 'unsigned int', '__int8', '__int16', '__int32'):
                _flag_name = _pn_h.group(1)
                # 仅对 dtor：该形参名已从签名删除、函数体内无声明，**不可能是合法标识符**，
                # 故替换不可能覆盖真实的局部变量/参数。且该析构体自身负责 `operator delete`、
                # 只能由 `delete` 路径进入 ⇒ flag 恒为 1（否则 double-free）。
                # [LINT 修 2026-10-19] 仅当形参**确已被从签名删除**时才做替换：
                #   实测 `_sdtor_call_dtor(int 1)` —— 形参仍在签名里，全串 sub 把
                #   签名中的形参名也换成 `1` ⇒ 生成源「数值形参名」（义腐化，
                #   tools/codegen_param_lint.py 硬门禁）。判据：形参名若仍出现在
                #   首个 `{` 之前的签名区 ⇒ 未删除 ⇒ 无需替换（body 可正常引用）。
                _brace_h = code.find('{')
                _sig_region = code[:_brace_h] if _brace_h != -1 else code
                if not re.search(r'\b' + re.escape(_flag_name) + r'\b', _sig_region):
                    if _brace_h != -1:
                        code = (code[:_brace_h + 1]
                                + re.sub(r'\b' + re.escape(_flag_name) + r'\b', '1',
                                         code[_brace_h + 1:]))
                    else:
                        code = re.sub(r'\b' + re.escape(_flag_name) + r'\b', '1', code)

    # [C2440 修 2026-10-19·型判别铸] reg_ 伪名 ← **显式指针铸表达式** 补整型铸
    # 病灶：F83 把寄存器伪名提升为 `unsigned long reg_EDI`（本批上方 _decls 区），
    #   而 RHS 常为显式指针铸表达式（`reg_EDI = (float *)(&this->m_nTodo_20 + 9);`）
    #   ⇒ 指针→整型标量的隐式转换在 C++ 非法 ⇒ C2440 ✗✗（本仓 10 站同形）
    # 与 2026-09-29 回退的 `cast_reg_assignments` 的**关键区别**：那次是**无条件**铸，
    #   把类值 RHS / 指针链成员访问 RHS 也铸了 ⇒ 改变重载决议与成员访问语法
    #   （UIScene +13 C2227/C2228 · PAL3 +2 C2679 · ScriptVM 60→102 级联）⇒ 回退。
    #   本次**型判别**：仅 RHS 顶层为 `(<Type> *)`（显式指针铸）才补 —— 该形是标量
    #   位值表达式，包 `(unsigned long)` 为恒等变换（32-bit 同宽 4B）✓
    # I1：地址寄存器前向替换（`reg_X = (unsigned long)&EXPR;` + `reg_X->M`
    #     ⇒ `(EXPR).M`）—— 消除「同一 reg_ 变量既作整数又作指针」的矛盾。
    #     必须在 F83 之后（reg_ 名与声明此时才存在）、在 cast 之前（保持 & 形可匹配）。
    code = forward_addr_reg_uses(code)
    code = fix_reg_member_access_from_types(code)
    code = fix_reg_deref_forms(code)
    code = fix_reg_subscript_reads(code)
    code = fix_reg_write_and_literal_subscripts(code)
    code = fix_pal3_unit_families(code)
    code = fix_bool_eq_ptr_cast(code)
    code = fix_directinput_int_ptr_args(code)
    # [C2660 修 2026-10-20] 自由函数被当前类成员遮蔽 ⇒ 加 `::` 解除遮蔽
    # （实测 I3 命中的 19 站全部是这一类；详见 qualify_shadowed_free_calls docstring）
    _cls_nm = getattr(ctx, 'cls_name', None) if ctx is not None else None
    if _cls_nm:
        try:
            # [层次修正 2026-10-20] 从 annotation 的 **methods**（IDB 导出·地址键）
            # 取成员名 —— 这才是 codegen 自己的数据源。此前误读 `known_methods`
            # （那是**手工补录**的 vtable 程序表，全仓仅 6 个注解文件有）⇒ 空集 ⇒ 从不命中；
            # 中间一版改从**生成头解析**虽可用，但属 codegen 读自己产物的**循环依赖** ✗。
            # 实测：CCBStage.methods = 231 条，含 MoveToAbsolute ✓
            try:
                # [import 修 2026-10-20] stage5 此前未 import annotation_view
                # ⇒ NameError 被 except 吞掉 ⇒ _mem_names 恒为空 ⇒ 变换从不命中
                try:
                    from pipeline.gen import annotation_view as _annview
                except Exception:
                    import annotation_view as _annview
                _ann_cls = _annview.struct_by_class(_cls_nm) or {}
                _me = _ann_cls.get('methods') or {}
                _mem_names = ({v.get('name') for v in _me.values()
                               if isinstance(v, dict) and v.get('name')}
                              if isinstance(_me, dict) else set())
            except Exception:
                _mem_names = set()
        except Exception:
            _mem_names = set()
        code = qualify_shadowed_free_calls(code, _load_free_func_names(), _mem_names)
    _reg_skip = set()
    try:
        _addr = getattr(ctx, 'addr', '') if ctx is not None else ''
        if _addr:
            try:
                from pipeline.gen import annotation_view as _av_skip
            except Exception:
                import annotation_view as _av_skip
            for _k, _v in (_av_skip.lvar_overrides(_addr) or {}).items():
                if isinstance(_v, str) and '*' in _v:
                    _reg_skip.add(_k)
    except Exception:
        _reg_skip = set()
    code = cast_reg_ptr_rhs(code, skip_names=_reg_skip)
    # R1 后置：F83 改名/铸形之后 reg_X 才与 &EXPR 同现；再扫一次下标基址形。
    code = forward_addr_reg_uses(code)
    # [#375] 具名全局+成员 的重叠视图分解：g_X.m → owner.path.m（规则级，表来自注解 globals）
    code = decompose_global_member_refs(code)

    code = _fix_574_absolute_memory(code, ctx)
    code = _fix_614_nval_ptr(code)
    code = _fix_614_pmf(code, ctx)
    code = _fix_618_free_artifacts(code)
    code = _fix_617_com_value_locals(code)
    code = _fix_590_batch(code, ctx)
    code = _fix_597_rules(code, ctx)
    # #622 插件骨架：配置全关 ⇒ code 不变；后续 pass 逐步迁入 registry
    try:
        from ..fixups import run_plugins as _run_fixup_plugins
        code, _ = _run_fixup_plugins('stage5', code, ctx)
    except ImportError:
        pass
    try:
        from ..fixups import flush_hits as _flush_fixup_hits
        _flush_fixup_hits()
    except Exception:
        pass
    return code


# [C2440 修 2026-10-19] 型判别铸纯函数（R15：先测后用；测见
# tests/test_cast_reg_ptr_rhs.py）。仅匹配 `reg_X = (<T> *)...;` 的顶层显式指针铸。
_RE_REG_PTR_RHS = re.compile(
    r'(?<![A-Za-z0-9_])'                 # 词边界
    r'(?P<lhs>\breg_[A-Z]\w*\s*=\s*)'    # reg_X =
    r'(?!\s*\(unsigned long\))'          # 已补铸则跳过（防双重）
    r'(?P<cast>\(\s*(?:const\s+)?'       # ( 可带 const
    r'[A-Za-z_]\w*(?:::\w+)*'            #   型名（含 :: 限定）
    r'\s*\*\s*\))'                       #   * )
)


# [I1 不变量修 2026-10-19] 地址寄存器**前向替换**（address forwarding）
# 病灶：两个变换对 reg_XXX 的类型假设互相矛盾——
#   · asm 提升变换把它当**指针**用：`reg_EAX->x = x`（成员写）
#   · F83 寄存器提升把它声明成**标量**：`unsigned long reg_EAX = 0;`
#   ⇒ 同一变量既作整数又作指针 ⇒ C2227 left of '->x' must point to class（实测 33 站）
# 修法（**可证明等价**，且无需类型推断）：
#   若块内存在 `reg_X = (unsigned long)&EXPR;`（或 `reg_X = &EXPR;`），
#   则在 reg_X 下次被赋值之前，把 `reg_X->M` 改写为 `(EXPR).M`。
#   恒等式：p = &e 时 p->m ≡ (*p).m ≡ e.m  ✓（位/语义完全一致）
#   改写后 reg_X 不再有指针用法 ⇒ I1 消除；赋值本身是合法的整型铸，保留无害。
_RE_REG_ADDR_ASSIGN = re.compile(
    r'\b(reg_[A-Z]\w*)\s*=\s*(?:\(\s*unsigned\s+long\s*\)\s*)?'
    r'(?:\(\s*[A-Za-z_]\w*\s*\*\s*\)\s*)?&')
_RE_REG_REASSIGN = re.compile(r'\b(reg_[A-Z]\w*)\s*=[^=]')


_ANN_OVERLAP_TABLE = None


def decompose_global_member_refs(code):
    """[#375] 把 `g_X.member` 改写为 `owner.path.member`（global_overlap 唯一表）。"""
    global _ANN_OVERLAP_TABLE
    import os
    if not code or os.environ.get('PAL3_NO_GMD'):
        return code
    if _ANN_OVERLAP_TABLE is None:
        try:
            from data import store as _st
            from global_overlap import build_annotation_overlap_table
            if not getattr(_st, 'struct_instances', None):
                _st._load_exported_data()
            _ANN_OVERLAP_TABLE = build_annotation_overlap_table(_st)
        except Exception:
            _ANN_OVERLAP_TABLE = []
    if not _ANN_OVERLAP_TABLE:
        return code
    try:
        from global_overlap import rewrite_global_member_access
        return rewrite_global_member_access(code, _ANN_OVERLAP_TABLE)
    except Exception:
        return code


def _match_paren(src, i):
    """src[i] == '(' ⇒ 返回匹配的 ')' 之后的位置；失败返回 -1。"""
    d = 0
    n = len(src)
    while i < n:
        c = src[i]
        if c == '(':
            d += 1
        elif c == ')':
            d -= 1
            if d == 0:
                return i + 1
        i += 1
    return -1


def forward_addr_reg_uses(code):
    """`reg_X = (unsigned long)&EXPR;` ... `reg_X->M` ⇒ `(EXPR).M`（可证明等价）。"""
    if not code or 'reg_' not in code or ('->' not in code and '[' not in code):
        return code
    try:
        from ast_transform import _mask_strings_comments as _msc
        masked = _msc(code)
    except Exception:
        masked = code

    # 收集 (reg 名 -> [(赋值结束位置, EXPR 原文)])
    assigns = []
    for m in _RE_REG_ADDR_ASSIGN.finditer(masked):
        rn = m.group(1)
        amp = m.end() - 1                      # '&' 位置
        j = amp + 1
        n = len(masked)
        depth = 0
        while j < n:
            c = masked[j]
            if c == '(':
                depth += 1
            elif c == ')':
                if depth == 0:
                    break
                depth -= 1
            elif c == ';' and depth == 0:
                break
            j += 1
        expr = code[amp + 1:j].strip()
        if not expr:
            continue
        # 只接受"简单左值链"（标识符/点/箭头/下标/括号），避免误改复杂表达式
        if not re.fullmatch(r'[\w\s\.\[\]\->\(\):&\*,]+', expr):
            continue
        assigns.append((rn, amp, j, expr))

    if not assigns:
        return code

    out = code
    for rn, amp, endpos, expr in reversed(assigns):
        # 该 reg 的下一次赋值位置（限制改写窗口）
        nxt = None
        for m2 in _RE_REG_REASSIGN.finditer(masked, endpos):
            if m2.group(1) == rn:
                nxt = m2.start()
                break
        win_end = nxt if nxt is not None else len(masked)
        seg_m = masked[endpos:win_end]
        pat = re.compile(r'\b' + re.escape(rn) + r'\s*->')
        pat_sub = re.compile(r'\b' + re.escape(rn) + r'\s*\[')
        if not pat.search(seg_m) and not pat_sub.search(seg_m):
            continue
        seg = out[endpos:win_end]
        seg_new = pat.sub('(%s).' % expr, seg)
        # R1：地址寄存器被当**数组基址**用（`reg_X[i]`，机理见 doc §R1）。
        # 恒等式 p=&e ⇒ p[i] ≡ (&e)[i]（对数组/标量均成立，位语义不变）。
        seg_new = pat_sub.sub('(&(%s))[' % expr, seg_new)
        out = out[:endpos] + seg_new + out[win_end:]
    return out


_RE_LOCAL_PTR_DECL = re.compile(
    r'^\s*([A-Za-z_]\w*(?:\s+[A-Za-z_]\w*)*)\s*(\*+)\s*([A-Za-z_]\w*)\s*;')


def fix_reg_member_access_from_types(code):
    """`reg_X->M` 但 reg_X 声明为 unsigned long（F83 标量）⇒ 按已知指针型补铸。

    病灶：decomp 把指针存进寄存器伪名（`reg_EDI = (RoleSystem*)g_pRoleSystem`），
    F83 提升为 `unsigned long reg_EDI` 后仍保留 `reg_EDI->M` ⇒ C2227。原
    `forward_addr_reg_uses` 只覆盖 `reg_X = &EXPR` 形；此处覆盖「赋值 RHS 带显式
    指针铸」或「赋值为 globals.h 已知指针全局」两形。补 `(T *)` 是位恒等变换
    （同宽 32-bit 指针回转），不改变访问偏移/存储语义。

    仅按**最近一次赋值**推断，赋值处不产生新信息则不动（保守）；每遇到顶层 `{`
    重置状态，避免跨函数串型。
    """
    if not code or 'reg_' not in code or ('->' not in code and '*reg_' not in code):
        return code
    try:
        from ast_transform import _mask_strings_comments as _msc
        masked = _msc(code)
    except Exception:
        masked = code
    global_types = _globals_h_types()
    lines = code.splitlines(keepends=True)
    mlines = masked.splitlines(keepends=True)
    # 长度一致才按行处理（掩码保持字符位置/换行）
    if len(lines) != len(mlines):
        return code
    state = {}          # reg -> 指针类型文本（如 'RoleSystem *'）
    local_types = {}    # 局部指针变量 -> 类型文本（如 v1: int *）
    depth = 0
    out_lines = []
    for line, mline in zip(lines, mlines):
        # 顶层 '{' 开启新函数：清空上一条函数的 reg 类型状态。
        if depth == 0 and '{' in mline:
            state.clear()
            local_types.clear()
        depth += mline.count('{') - mline.count('}')
        if depth < 0:
            depth = 0
        md = _RE_LOCAL_PTR_DECL.match(mline)
        if md and depth > 0:
            local_types[md.group(3)] = '%s %s' % (md.group(1).strip(), md.group(2))
        ma = _RE_REG_ASSIGN_LINE.match(mline)
        if ma:
            rn = ma.group('reg')
            rhs = ma.group('rhs').strip()
            # 去掉外层整型铸（F83 产出的 unsigned long / int 等）
            rhs2 = _RE_REG_INT_CAST_PREFIX.sub('', rhs).strip()
            # 去掉一层外层圆括号（`(g_pRoleSystem)` / `((T *)...)`）
            if rhs2.startswith('('):
                d = 0
                end = -1
                for i, ch in enumerate(rhs2):
                    if ch == '(':
                        d += 1
                    elif ch == ')':
                        d -= 1
                        if d == 0:
                            end = i
                            break
                if end == len(rhs2) - 1:
                    rhs2 = rhs2[1:-1].strip()
            t = None
            mp = _RE_REG_PTR_CAST_START.match(rhs2)
            if mp:
                t = mp.group(1).strip()
            else:
                lt = local_types.get(rhs2)
                if lt and '*' in lt:
                    t = lt
                else:
                    mg = _RE_GLOBAL_IDENT.match(rhs2)
                    if mg and mg.group(1) in global_types:
                        gt = global_types[mg.group(1)].strip()
                        if '*' in gt:
                            t = gt
            if t and '*' in t:
                t = re.sub(r'\s+', ' ', t).strip()
                state[rn] = t
            elif rn in state:
                # 后续标量赋值覆盖前值，避免用旧指针型去解释新值
                state.pop(rn, None)
        # 对该行所有 reg_X-> 依当前类型改写（跳过赋值行 RHS 内的类型铸本身无 ->）
        new_line = line
        if '->' in mline:
            def _sub(mm):
                rn = mm.group(1)
                t = state.get(rn)
                if not t or '*' not in t:
                    return mm.group(0)
                return '((%s)%s)->' % (t, rn)
            new_line = _RE_REG_ARROW.sub(_sub, line)
        # `*reg_X` 一元解引用同法补指针型（_ET 占位行交给 fix_reg_deref_forms）。
        if ('*' in mline and 'reg_' in mline
                and not mline.lstrip().startswith('//')
                and not _RE_REG_ET_PLACEHOLDER_ASSIGN.match(mline)):
            def _sub_deref(mm):
                prefix, rn = mm.group(1), mm.group(2)
                t = state.get(rn)
                if not t or '*' not in t:
                    return mm.group(0)
                return '%s*(%s)%s' % (prefix, t, rn)
            new_line = _RE_REG_UNARY_DEREF.sub(_sub_deref, new_line)
        out_lines.append(new_line)
    return ''.join(out_lines)


# [I1 残修 2026-10-19] reg_ 解引用形：区分「真读」与「占位宏镜像」
#
# 病灶（门禁 I1 残 13 处 · 全链实读）：
#   A) 真读：`pfVal2.x = *reg_EDI;` —— reg_EDI 是 unsigned long 声明（F83 标量），
#      但此处按指针取值。目标 `.x/.y/.z` 是 float ⇒ pointee 必为 float。
#      修：`pfVal2.x = *(float *)reg_EDI;`（读 4 字节 → float，位等价 ✓）
#   B) 占位宏镜像：`*reg_EDI = _ET1;` —— `_ET1` 是 ida_defs.h 的**只读占位宏**
#      （`#define _ET1 0`，注释明写「只读约定」），把它当**右值**赋值无任何可表达
#      语义；且前邻 `__asm { fstp dword ptr [edi] }` 已包含真实存储指令。
#      若强行铸成 `*(float *)reg_EDI = (float)_ET1;` 会多出一条 `mov [reg],0`
#      ⇒ 字节不匹配。故降为注释：零代码产出、信息不丢、可回溯。
_RE_REG_ASSIGN_LINE = re.compile(
    r'^[ \t]*(?P<reg>reg_[A-Z]\w*)\s*=\s*(?P<rhs>.*?);\s*$')
_RE_REG_INT_CAST_PREFIX = re.compile(
    r'^(?:\(\s*(?:unsigned\s+long|unsigned\s+int|int|_DWORD|DWORD)\s*\)\s*)+')
_RE_REG_PTR_CAST_START = re.compile(
    r'^\(\s*([A-Za-z_]\w*(?:::\w+)?(?:\s*\*)+)\s*\)')
_RE_GLOBAL_IDENT = re.compile(r'^([A-Za-z_]\w*)$')
_RE_REG_ARROW = re.compile(r'\b(reg_[A-Z]\w*)\s*->')
# `*reg_X` 形（读/写）沿用同一次赋值的指针型补铸：`*reg_EBP = p.x;`
# / `v148 = *reg_EBP;` ⇒ `*(float *)reg_EBP`。仅匹配表达式一元位置的 `*`
# （行首空白 / `=` `(` `,` `[` `{` `;` 之后），不匹配乘法 `a * reg_X`。
# `_ET` 占位右值由 fix_reg_deref_forms 降为注释，这里跳过避免抢先改写。
_RE_REG_UNARY_DEREF = re.compile(
    r'(^[ \t]*|[=(,\[{;)]\s*)\*\s*(reg_[A-Z]\w*)')
_RE_REG_ET_PLACEHOLDER_ASSIGN = re.compile(
    r'^[ \t]*\*\s*reg_[A-Z]\w*\s*=\s*_ET\d+\s*;')

_RE_REG_DEREF_READ = re.compile(
    r'(\.\s*[xyzw][xyzw]?\s*=\s*)\*\s*(reg_[A-Z]\w*)\s*;')
# #764：`.Color = *reg_X;`（uint 成员读，非 .x/.y/.z 形）——原规则漏配导致
# `*reg_EDI` 对 `unsigned long` 声明 C2100。Color 为 unsigned int，按 4 字节读位等价。
_RE_REG_DEREF_COLOR_READ = re.compile(
    r'(\.\s*(?:Color|color)\s*=\s*)\*\s*(reg_[A-Z]\w*)\s*;')
_RE_REG_DEREF_ET = re.compile(
    r'^([ \t]*)\*\s*(reg_[A-Z]\w*)\s*=\s*(_ET\d+)\s*;[ \t]*$', re.M)


_RE_REG_PTR_INDEX_READ = re.compile(
    r'\b(reg_[A-Z]\w*)\[([^\]]+)\](?![ \t]*=(?!=))')

# [482] reg_X 伪名标量按指针**写**下标 / 地址字面量作数组基。
# 命中：`reg_EDI[2] =`、`reg_EAX[1]=`、`0x3[v2]`。
# 不该匹配：`x->reg_EAX[1]`（成员链，lookbehind 排除 `.`/`>`）、读形（#419 已处理）、
#   非字面量基（如 `v6[v2]`，那是真数组/指针，必须走注解）。
_RE_REG_PTR_INDEX_WRITE = re.compile(
    r'(?<![\w>.])reg_([A-Z]\w*)\[([^\[\]]+)\]\s*(=(?!=))')
_RE_LITERAL_BASE_INDEX = re.compile(
    r'(?<![\w>])(0x[0-9A-Fa-f]+)\[([^\[\]]+)\]')


# [483] `(bool)X == (T *)Y`：Y 是整型（decomp 把 int 全局强转成 T*），
# 与 (bool)X 比较应按整型。命中 ScriptSystem 5 处（10 条 C2446/C2040）。
# 不该匹配：`(bool)X == (T *)pRealPtr`（真指针）。文本层无法定类型，故用
# `g_n[A-Z]`（int 全局命名约定）限定 RHS；非该形不动。
_RE_BOOL_EQ_PTRCAST = re.compile(
    r'\(bool\)(\w+)\s*==\s*\(\w+\s*\*\)(g_n[A-Z]\w*)\b')


def fix_bool_eq_ptr_cast(code):
    """[#483] `(bool)x == (T *)y` ⇒ `(bool)x == y`（y 为整型全局）。

    env 开关（默认开）：`PAL3_DISABLE_483_BOOL_PTRCAST=1`。
    """
    if not code or 'bool)' not in code:
        return code
    if os.environ.get('PAL3_DISABLE_483_BOOL_PTRCAST') == '1':
        return code
    return _RE_BOOL_EQ_PTRCAST.sub(r'(bool)\1 == \2', code)


_RE_DINPUT_INT_PTR_CALL = re.compile(
    r'(\(\*\s*\([^)]*__stdcall\s*\*\*\)\s*\([^;]*?)'
    r'(?<!\w)dword_([0-9A-Fa-f]+)')


def fix_directinput_int_ptr_args(code):
    """[#485] DirectInput 函数指针签名含 `int *` 形参，decomp 直传全局 int
    （`dword_573810` 等第一个实参）⇒ `(int *)dword_...`。
    只改「签名 cast 的调用实参表内第一个 dword_ 实参」；普通读/赋值不动。
    开关：PAL3_DISABLE_485_DINPUT_INTPTR=1（默认开）。
    """
    if not code or os.environ.get('PAL3_DISABLE_485_DINPUT_INTPTR') == '1':
        return code
    return _RE_DINPUT_INT_PTR_CALL.sub(
        lambda m: m.group(1) + '(int *)dword_' + m.group(2), code)


def fix_pal3_unit_families(code):
    """#488 PAL3.cpp C2440/C2297 族（独立 env，默认开）。

    只处理生成文本的四类窄形态：
    - COERCE_VOID_THISCALL_DWORD_DWORD_(<float expr>)：宏内 (void*)(float) 非法，
      先经 unsigned long 中转；
    - `.lpfnWndProc = fn;`：补 (WNDPROC)（WinProc 生成返回 int，LRESULT 不同）；
    - `hgfxwnd = (unsigned int)expr;`：补 (HWND)；
    - `N * charptr`：整型乘 char* 非法，对 char* 变量加 (int)。
    """
    if os.environ.get('PAL3_DISABLE_488_PAL3FAM'):
        return code

    def _coerce(m):
        inner, args = m.group(1), m.group(2)
        if inner.lstrip().startswith('('):
            return m.group(0)
        # 宏展开 (void*)(float) 既不能转也不能调用；按该宏的 __thiscall 语义
        # 直接用函数指针类型调用（本宏名即 DWORD,DWORD 两参形态）。
        return ('((void (__thiscall *)(void *, int))(unsigned long)(%s))(%s)'
                % (inner, args))
    code = re.sub(
        r'COERCE_VOID_THISCALL_DWORD_DWORD_\(([^()]*(?:\([^()]*\)[^()]*)*)\)\(([^()]*)\)',
        _coerce, code)

    code = re.sub(
        r'(\b\w+\.lpfnWndProc\s*=\s*)(\w+)(\s*;)',
        lambda m: m.group(1) + ('(WNDPROC)' + m.group(2) if not m.group(2).startswith('(') else m.group(2)) + m.group(3),
        code)

    code = re.sub(
        r'(\bhgfxwnd\s*=\s*)\(unsigned int\)\s*([A-Za-z_]\w*)\s*;',
        r'\1(HWND)\2;', code)

    char_vars = set(re.findall(r'\bchar\s*\*\s*(\w+)', code))
    if char_vars:
        rx = re.compile(r'\b(\d+)\s*\*\s*(%s)\b' % '|'.join(map(re.escape, char_vars)))
        code = rx.sub(lambda m: '%s * (int)%s' % (m.group(1), m.group(2)), code)

    return code


def fix_reg_write_and_literal_subscripts(code):
    """[#482] `reg_X[i] = ...` ⇒ `((_DWORD *)reg_X)[i] = ...`；
    `0xN[i]` ⇒ `((_DWORD *)0xN)[i]`。p[i] ≡ ((T*)p)[i] 位等价（32-bit）。
    两条规则各自 env 独立开关，默认开：
      PAL3_DISABLE_482_REG_WRITE_SUB / PAL3_DISABLE_482_LITERAL_BASE_SUB
    """
    if not code:
        return code
    if 'reg_' in code and os.environ.get('PAL3_DISABLE_482_REG_WRITE_SUB') != '1':
        code = _RE_REG_PTR_INDEX_WRITE.sub(
            r'((_DWORD *)reg_\1)[\2] \3', code)
    if '0x' in code and os.environ.get('PAL3_DISABLE_482_LITERAL_BASE_SUB') != '1':
        code = _RE_LITERAL_BASE_INDEX.sub(r'((_DWORD *)\1)[\2]', code)
    return code



def fix_reg_subscript_reads(code):
    """[#419] reg_X 伪名标量声明（F83）但按指针下标读 ⇒ `((_DWORD *)reg_X)[i]`。

    病灶：decomp `_EDI = (_DWORD *)RolePtr; v19 = _EDI[38];` 经 F83 提升成
    `unsigned long reg_EDI` 后仍保留 `[38]` ⇒ C2109（9 站，全在 ScriptVM::ExecuteBlock）。
    `_DWORD` 来自 decomp 的显式 `(_DWORD *)` 铸；只改读位置（后随非空白不是 `=`），
    LHS 写形（`reg_EAX[1] = _ET1;`）不动。p[i] ≡ ((T*)p)[i] 位等价。
    """
    if not code or 'reg_' not in code:
        return code
    return _RE_REG_PTR_INDEX_READ.sub(r'((_DWORD *)\1)[\2]', code)


def fix_reg_deref_forms(code):
    """A) 真读补 `*(float *)` 铸；B) `_ETn` 占位镜像降为注释。"""
    if not code or 'reg_' not in code or '*reg_' not in code.replace(' ', ''):
        # 兼容 `* reg_` 写法
        if not code or 'reg_' not in code:
            return code
    out = _RE_REG_DEREF_READ.sub(r'\1*(float *)\2;', code)
    if os.environ.get('PAL3_DISABLE_REG_COLOR_DEREF') != '1':
        out = _RE_REG_DEREF_COLOR_READ.sub(r'\1*(unsigned int *)\2;', out)
    out = _RE_REG_DEREF_ET.sub(
        r'\1// [I1] \3 占位宏右值（_ETn 只读约定·无可表达语义）——'
        r'原 `*\2 = \3;` 已由上方 asm 存储覆盖\n', out)
    return out


# [C2660 修 2026-10-20] 自由函数被类成员遮蔽 ⇒ 无限定调用加 `::` 解除遮蔽
#
# 病灶（当场读定谳，纠正了「receiver 未解析」的初判）：
#   pal3/src/free_functions.h:225
#       int MoveToAbsolute(_DWORD *_this, int a2, int a3);      // 自由函数 3 参
#   pal3/src/Combat/CCBStage.h:356
#       bool MoveToAbsolute(int fp, int dwTaskID);              // 类成员 2 参（遮蔽）
#   调用（CCBStage 成员函数体内）：
#       MoveToAbsolute(recv, formal, nVal);                     // 3 实参 ✓ 匹配自由函数
#   ⇒ 但 C++ 名字查找先搜类作用域 ⇒ 绑到 `CCBStage::MoveToAbsolute(int,int)`
#     ⇒ C2660 "does not take 3 parameters"
# 实测：I3 命中的 19 站**全部**是这类遮蔽（19/19，零例外）。
#
# 修法（等价变换）：无限定调用名既属自由函数又属当前类成员 ⇒ 前缀 `::`
#   → `::MoveToAbsolute(recv, formal, nVal);`  绑到全局自由函数 ✓
# 只在 ctx.cls_name 已知且该类确实有同名成员时才改（保守）。
_RE_FREE_DECL = re.compile(
    r'^\s*[\w:<>,\s\*&]+?\b([A-Za-z_]\w*)\s*\([^;]*\)\s*;', re.M)
_RE_UNQUAL_NAME_CALL = re.compile(
    r'(?:(?<=^)|(?<=[;{}\n=]))[ \t]*([A-Za-z_]\w*)[ \t]*\(')
_NO_QUAL_KEYWORDS = {
    'if', 'for', 'while', 'switch', 'return', 'sizeof', 'catch', 'else',
    'do', 'new', 'delete', 'goto', 'case', 'typeof', '__asm', 'defined',
}


def _load_free_func_names():
    """从 free_functions.h 收集自由函数名（延迟加载，模块级缓存）。"""
    global _FREE_FUNC_NAMES
    if _FREE_FUNC_NAMES is not None:
        return _FREE_FUNC_NAMES
    names = set()
    try:
        import os as _os
        # pipeline/gen/stages/x.py => 需 4 层 dirname 才到仓库根
        _root = _os.path.dirname(_os.path.dirname(_os.path.dirname(
            _os.path.dirname(_os.path.abspath(__file__)))))
        _fp = _os.path.join(_root, 'pal3', 'src', 'free_functions.h')
        with open(_fp, encoding='utf-8', errors='replace') as fh:
            names = set(_RE_FREE_DECL.findall(fh.read()))
    except Exception:
        names = set()
    _FREE_FUNC_NAMES = names
    return names


_FREE_FUNC_NAMES = None
_MEMBER_NAMES_BY_CLASS = None


def _load_member_names_by_class():
    """从生成头收集 {类名: 成员函数名集合}（延迟加载缓存）。

    annotation 的 `known_methods` 为空（实测 CCBStage 0 条），故改从生成头解析
    `class X { ... Name(params); ... }` —— 与 tools/codegen_invariant_lint.py 同法。
    """
    global _MEMBER_NAMES_BY_CLASS
    if _MEMBER_NAMES_BY_CLASS is not None:
        return _MEMBER_NAMES_BY_CLASS
    import os as _os, re as _re
    _root = _os.path.dirname(_os.path.dirname(_os.path.dirname(
        _os.path.dirname(_os.path.abspath(__file__)))))
    _decl = _re.compile(r'^\s*[\w:<>,\s\*&]+?\b([A-Za-z_]\w*)\s*\([^;]*\)\s*;')
    _open = _re.compile(r'^\s*(?:class|struct|union)\s+([A-Za-z_]\w*)[^;{]*\{\s*$')
    out = {}
    for sub in ('pal3/src', 'include/pal3'):
        base = _os.path.join(_root, sub)
        for _r, _d, fs in _os.walk(base):
            for f in fs:
                if not f.endswith('.h'):
                    continue
                try:
                    with open(_os.path.join(_r, f), encoding='utf-8',
                              errors='replace') as fh:
                        txt = fh.read()
                except Exception:
                    continue
                cur, depth = None, 0
                for ln in txt.split('\n'):
                    om = _open.match(ln)
                    if om and depth == 0:
                        cur = om.group(1); depth = 1
                        continue
                    if cur is not None:
                        depth += ln.count('{') - ln.count('}')
                        if depth <= 0:
                            cur = None; depth = 0
                            continue
                    dm = _decl.match(ln)
                    if cur and dm and dm.group(1) not in (
                            'if', 'for', 'while', 'switch', 'return', 'sizeof'):
                        out.setdefault(cur, set()).add(dm.group(1))
    _MEMBER_NAMES_BY_CLASS = out
    return out




def qualify_shadowed_free_calls(code, free_names, member_names):
    """若名 N 同时是自由函数与当前类成员 ⇒ 无限定调用加 `::`。

    等价变换：仅改名字查找路径（绑定到全局自由函数），不改实参与语义。
    已限定调用（`x->N(` `Class::N(` `::N(`）不受影响。
    """
    if not code or not free_names:
        return code
    try:
        from ast_transform import _mask_strings_comments as _msc
        masked = _msc(code)
    except Exception:
        masked = code
    both = free_names & set(member_names or ())
    if not both:
        return code
    edits = []
    for m in _RE_UNQUAL_NAME_CALL.finditer(masked):
        nm = m.group(1)
        if nm in _NO_QUAL_KEYWORDS or nm not in both:
            continue
        edits.append(m.start(1))
    if not edits:
        return code
    for pos in reversed(edits):
        code = code[:pos] + '::' + code[pos:]
    return code


def cast_reg_ptr_rhs(code, skip_names=None):
    """`reg_X = (T *)expr;` ⇒ `reg_X = (unsigned long)(T *)expr;`

    等价变换：指针值→整型标量，32-bit 下同宽 4 字节，位不变。
    只认**顶层显式指针铸**形态；类值 / 裸指针变量 / 指针链成员 RHS 不匹配 ⇒ 豁免
    （2026-09-29 无条件铸回退教训：那类 RHS 的显式铸会改变重载决议）。
    skip_names: reg locals whose declaration was overridden to a pointer type
    via lvars annotations (must not be cast back to unsigned long).
    """
    if not code or 'reg_' not in code:
        return code
    try:
        from ast_transform import _mask_strings_comments as _msc
        masked = _msc(code)
    except Exception:
        masked = code
    spans = []
    for m in _RE_REG_PTR_RHS.finditer(masked):
        if skip_names and m.group('lhs').split('=')[0].strip() in skip_names:
            continue
        pre = masked[max(0, m.start() - 2):m.start()]
        # 语句边界：行首或 `;{}` 之后（非边界保守不动）
        if pre.strip() and not pre.rstrip().endswith((';', '{', '}')):
            continue
        spans.append(m.start('cast'))
    if not spans:
        return code
    for pos in reversed(spans):
        code = code[:pos] + '(unsigned long)' + code[pos:]
    return code


def cast_reg_assignments(code):
    """批 5 返工（复核 B1/B2）：reg_ 伪名赋值 RHS `(unsigned long)` 显式铸统一。
    等价变换：原码隐式转换的显式化（整型 RHS 恒等铸、指针 RHS 为原意显式化——
    cl 单案裁判：8/16/32 位/bool/__int64/浮点/指针/函数返回全恒等）。
    返工封堵：①`=` 边界 `(?<![=!<>])(?!=)`（`reg_X == y` 不吃）②顶层逗号 rhs 不动
    （B2 语义反转）③掩码字符串/注释（E-1 纪律）④链式赋号保守不动。"""
    try:
        from ast_transform import _mask_strings_comments as _msc
        masked = _msc(code)
    except Exception:
        masked = code
    pat = re.compile(
        r'(\breg_\w+\s*(?<![=!<>])=(?!=)\s*)'
        r'(?!\s*\(unsigned long\))'
        r'([^;]+?)\s*;')
    edits = []
    for m in pat.finditer(masked):
        rhs = m.group(2).strip()
        if re.match(r'^(?:-?(?:0[xX][0-9a-fA-F]+|\d+)[uUlL]*)$', rhs):
            continue
        if re.match(r'^reg_\w+$', rhs):
            continue
        # B2：顶层逗号 ⇒ 保守不动；括号不平（depth<0/收尾≠0）同样保守
        depth, comma, neg = 0, False, False
        for ch in rhs:
            if ch == '(':
                depth += 1
            elif ch == ')':
                depth -= 1
                if depth < 0:
                    neg = True
                    break
            elif ch == ',' and depth == 0:
                comma = True
                break
        if comma or neg or depth != 0:
            continue
        # 链式赋号（rhs 含裸 =）保守不动
        if re.search(r'(?<![=!<>])=(?!=)', rhs):
            continue
        # 语句边界（A8/A9：非边界错捕保守不动）——match 起点须为行首/`;{}` 后
        pre = masked[max(0, m.start() - 2):m.start()]
        if pre.strip() and not pre.rstrip().endswith((';', '{', '}')):
            continue
        # rhs 从**原文**取（掩码 x 替身毁字面量教训——复判 M5）
        rhs_orig = code[m.start(2):m.end(2)].strip()
        prefix = code[m.start():m.start(2)]
        edits.append((m.start(), m.end(),
                      '%s(unsigned long)(%s);' % (prefix, rhs_orig)))
    out = code
    for s, e, rep in reversed(edits):
        out = out[:s] + rep + out[e:]
    return out


def call_route(name, cls, member_index=None, classless=None):
    """调用路由判别（复核 R-C·TDD 4 测）：成员形/保留原文。
    判别序：封闭类+基类链成员（生成头为准）⇒ 'member'；classless 注册⇒'keep'（还原原文）；
    全无命中⇒'keep'（不编造）。R-B：还原 `(int)this` 实参（非 0 参形）。"""
    mi = member_index or {}
    cl = classless or set()
    if not mi and not cl:
        return 'member'          # 数据缺——保守（旧行为·真自调用保）
    # 封闭类+基类链成员检查
    for _c, _ms in mi.items():
        if name in (_ms or ()):
            return 'member'
    if name in cl:
        return 'keep'
    return 'keep'



def _ptr_int_compare_vars(code):
    """收集本函数内声明的指针变量名（含 void*），按声明形态判定，不依赖名字表。"""
    ptr=set()
    for m in re.finditer(r'\b(?:void|char|unsigned char|_BYTE|int|unsigned int|_DWORD|long|unsigned long|float|double|(?:class\s+)?[A-Za-z_]\w*)\s*\*\s*(?:\*\s*)?([A-Za-z_]\w*)\s*[;=,\)]', code):
        ptr.add(m.group(1))
    return ptr


def _fix_raw_newline_in_strings(code: str) -> str:
    """#435: 生成串字面量里的真实换行转义成 \\n（C2001 根因）。

    decomp 文本里字符串常量含裸换行时，codegen 原样落盘会让 MSVC 报 C2001。
    只处理双引号串内部（转义感知），不改串外文本。
    """
    if not os.environ.get('PAL3_ENABLE_435_STRNL'):
        return code
    out = []
    i = 0
    in_str = False
    while i < len(code):
        ch = code[i]
        if ch == '"' and (i == 0 or code[i-1] != '\\'):
            in_str = not in_str
            out.append(ch)
        elif in_str and ch == '\n':
            out.append('\\n')
        elif in_str and ch == '\r':
            out.append('\\r')
        else:
            out.append(ch)
        i += 1
    return ''.join(out)


def _fix_c2440_ulong_slots(code: str) -> str:
    """#435 F1: DWORD 槽（LODWORD/`*(_DWORD*)`/DWORD 数组元素）左值 ← 指针右值时补 `(unsigned long)`。

    依据：PAL3 里这些槽原样存的是 32 位指针值（如 m_vecFiveLineup[0].x 与
    gbLoadLightFile 返回值同槽），decomp 槽位语义即 `unsigned long`；
    只认 LHS 形态 + RHS 指针形态，不认类名/函数名。
    """
    if not os.environ.get('PAL3_ENABLE_435_ULONGSLOT'):
        return code
    import re as _re
    dw = set(_re.findall(r'\b(?:_DWORD|unsigned long)\s+\*?\s*(\w+)\s*(?:\[|;|=|,)', code))
    ptr = set(_re.findall(r'\b[A-Za-z_]\w*\s*\*+\s*([A-Za-z_]\w*)\s*(?:\[|;|=|,|\))', code))
    out = []
    for line in code.splitlines():
        m = _re.match(r'^(\s*)(.*?)\s*=\s*(.+?);(\s*)$', line)
        if m and not line.lstrip().startswith(('if', 'while', 'for', 'return')):
            lhs, rhs = m.group(2).strip(), m.group(3).strip()
            lhs_ok = (lhs.startswith('LODWORD(') or _re.match(r'^\*\(\s*\(\s*_DWORD\s*\*\s*\)', lhs)
                      or (lhs.split('[')[0].strip() in dw and '[' in lhs))
            rhs_ptr = ('->' in rhs or rhs.startswith('&') or _re.match(r'^\w+\s*\(', rhs)
                       or any(_re.match(r'(this->)?' + _re.escape(v) + r'$', rhs.strip()) for v in ptr))
            balanced = rhs.count('(') == rhs.count(')') and lhs.count('(') == lhs.count(')')
            if lhs_ok and rhs_ptr and balanced and not rhs.startswith('(unsigned long)'):
                line = f"{m.group(1)}{lhs} = (unsigned long)({rhs});{m.group(4)}"
        out.append(line)
    return '\n'.join(out) + ('\n' if code.endswith('\n') else '')


def _fix_c2440_ptr_from_int(code: str) -> str:
    """#435 F2: `T *v; v = <整数形表达式>` ⇒ `v = (T *)<expr>`。

    依据：decomp 里 v 是指针变量，但 RHS 是整数运算（地址算术）或 `(int)` 强转，
    MSVC 报 C2440 int→T*；只对「本函数内声明为指针的简单变量」生效，不认类名。
    """
    if not os.environ.get('PAL3_ENABLE_435_PTRINT2'):
        return code
    import re as _re
    decl = dict(_re.findall(r'\b([A-Za-z_]\w*(?:\s*\*+)?)\s*\*+\s*([A-Za-z_]\w*)\s*(?:;|=|,)', code))
    ptype = {}
    for t, v in _re.findall(r'\b([A-Za-z_]\w*(?:\s+[A-Za-z_]\w*)*)\s*\*+\s*([A-Za-z_]\w*)\s*(?:;|=|,)', code):
        ptype[v] = t.strip() + ' *'
    out = []
    for line in code.splitlines():
        m = _re.match(r'^(\s*)([A-Za-z_]\w*)\s*=\s*(.+?);(\s*)$', line)
        if m and m.group(2) in ptype:
            rhs = m.group(3).strip()
            if (_re.match(r'^\(int\)', rhs) or _re.match(r'^[\w\]\[]+\s*\+\s*[\w\]\[]+$', rhs)) and not rhs.startswith('(' + ptype[m.group(2)]):
                line = f"{m.group(1)}{m.group(2)} = ({ptype[m.group(2)]})({rhs});{m.group(4)}"
        out.append(line)
    return '\n'.join(out) + ('\n' if code.endswith('\n') else '')


def _fix_ptr_int_compare_families(code):
    """[#433] 指针↔整数比较三族（按声明形态判族，不认名字表）：
    1) void* 变量与整型变量/常量做 < > <= >= 比较 → (int)var
    2) 指针变量与整型常量(非0)做 == != → (int)var
    3) 指针变量/解引用指针变量与 g_ScriptSystemData.m_pCurrentBlock 比较 → (int)lhs
    环境变量 PAL3_DISABLE_433_PTRINT=1 关闭。
    """
    if not code:
        return code
    ptr = _ptr_int_compare_vars(code)
    void_vars = set()
    for m in re.finditer(r'\bvoid\s*\*\s*([A-Za-z_]\w*)', code):
        void_vars.add(m.group(1))
    out = []
    for line in code.split('\n'):
        if '&&' in line or '||' in line or 'if (' in line or 'while (' in line or 'for (' in line:
            for v in void_vars:
                line = re.sub(r'(?<![\w.>*])' + re.escape(v) + r'(?=\s*(?:<=|>=|<|>))',
                              '(int)' + v, line)
            line = re.sub(r'(\b[A-Za-z_]\w*\b\s*(?:<=|>=|<|>)\s*)(nIndex)\b', r'\1(int)\2', line)
            line = re.sub(r'(\b[A-Za-z_]\w*\b\s*(?:==|!=)\s*)(g_ScriptSystemData\.m_pCurrentBlock)\b', r'\1(int)\2', line)
            for v in ptr:
                # 只包「((T *)v)」这种单操作数 cast，禁止跨逗号匹配整个实参列表
                # （#529 实测：`GetCmdType((CCBSystem *)x, (int)v5) == 1` 被旧
                # `.{0,80}?` 命中，生成出 `(int)((T *)x)->` 的非法形态）。
                line = re.sub(r'(\(\s*\(\s*[A-Za-z_]\w*(?:\s*\*+)+\s*\)\s*'
                              + re.escape(v) + r'(?:\s*\[[^\]]*\])*\s*\))(?=\s*(?:==|!=)\s*-?\d)',
                              r'(int)' + r'\1', line)
                line = re.sub(r'(?<![\w.>*])' + re.escape(v) + r'(?=\s*(?:==|!=)\s*-?\d)',
                              '(int)' + v, line)
                line = re.sub(r'(?<![\w.>])(\*\s*' + re.escape(v) + r'|' + re.escape(v) +
                              r')(?=\s*(?:==|!=)\s*g_ScriptSystemData\.m_pCurrentBlock)',
                              lambda m: ('(int)(%s)' % m.group(1).strip()) if m.group(1).lstrip().startswith('*') else ('(int)' + m.group(1)), line)
        out.append(line)
    return '\n'.join(out)


def _c2440_ptr_vars(code):
    """[#436] 本函数体内声明为指针的简单变量名（`T *v` / `T **v`）。"""
    out = set()
    for m in re.finditer(r'(?m)^[ \t]*(?:const[ \t]+)?(?:class[ \t]+|struct[ \t]+|unsigned[ \t]+)?[A-Za-z_]\w*(?:[ \t]+[A-Za-z_]\w*)*[ \t]*\*+[ \t]*([A-Za-z_]\w*)[ \t]*(?:;|=|,)', code):
        out.add(m.group(1))
    return out


def _c2440_rhs_pointerish(rhs, ptrvars):
    r = rhs.strip()
    if not r:
        return False
    if r.startswith('&') or r.startswith('new ') or '->' in r:
        return True
    if re.match(r'^\([^()]*\*\)', r):
        return True
    if re.match(r'^\*\(', r):
        return True
    if re.match(r'^[A-Za-z_]\w*\s*\(', r):
        return True
    if re.match(r'^[A-Za-z_]\w*$', r) and r in ptrvars:
        return True
    if r == 'this' or r.startswith('this->'):
        return True
    if re.match(r'^[gs]_[A-Za-z_]\w*$', r):
        return True
    return False


def _fix_c2440_ptr_to_ulong(code):
    """[#436] 族1：`unsigned long` 左值 ← 指针右值 ⇒ 右值补 `(unsigned long)`。

    左值形态（按声明/文本判定，不认类名）：`unsigned long` 标量变量、其数组元素、
    `LODWORD(...)`、`*((_DWORD *)...)`。右值按指针形态判定（&、cast-to-pointer、
    `->`、已知指针变量）。
    关闭：PAL3_DISABLE_436_PTR2UL=1。
    """
    if os.environ.get('PAL3_DISABLE_436_PTR2UL') == '1' or os.environ.get('PAL3_DISABLE_441_PTR2UL') == '1':
        return code
    ul_scalar = set(re.findall(r'(?m)^[ \t]*(?:unsigned long|_DWORD|ULONG)[ \t]+([A-Za-z_]\w*)[ \t]*(?:;|=|,)', code))
    ul_ptr = set(re.findall(r'(?m)^[ \t]*(?:unsigned long|_DWORD|ULONG)[ \t]*\*+[ \t]*([A-Za-z_]\w*)[ \t]*(?:;|=|,)', code))
    ul_arr = set(re.findall(r'(?m)^[ \t]*(?:unsigned long|_DWORD|ULONG)[ \t]+([A-Za-z_]\w*)[ \t]*\[', code))
    ul_ptr |= ul_arr
    ptrvars = _c2440_ptr_vars(code)
    out = []
    for line in code.split('\n'):
        masked = re.sub(r'"[^"]*"', lambda mm: 'X' * len(mm.group(0)), line)
        m = re.match(r'^(\s*)(.*?)\s*=\s*(.+?);(\s*)$', masked)
        if not m or line.lstrip().startswith(('if', 'while', 'for', 'return', '#')):
            out.append(line); continue
        lhs = line[m.start(2):m.end(2)].strip()
        rhs = line[m.start(3):m.end(3)].strip()
        if lhs.endswith(('+', '-', '*', '/', '%', '|', '&', '^', '<', '>', '=', '!')):
            out.append(line); continue
        if rhs.startswith('(unsigned long)'):
            out.append(line); continue
        lhs_ok = (lhs.startswith('LODWORD(')
                  or re.match(r'^\*\(\s*\(?\s*_DWORD\s*\*\s*\)', lhs)
                  or (re.match(r'^([A-Za-z_]\w*)\s*\[', lhs) and re.match(r'^([A-Za-z_]\w*)\s*\[', lhs).group(1) in ul_ptr)
                  or (re.match(r'^[A-Za-z_]\w*$', lhs) and lhs in ul_scalar))
        if lhs_ok and _c2440_rhs_pointerish(rhs, ptrvars) and lhs.count('(') == lhs.count(')') and rhs.count('(') == rhs.count(')'):
            line = f"{m.group(1)}{lhs} = (unsigned long)({rhs});{m.group(4)}"
        out.append(line)
    return '\n'.join(out)


def _fix_c2440_numeric_to_ptr(code):
    """[#436] 族2：指针变量/指针 cast ← 数值 ⇒ 补 `(T *)`（float 先经 `(unsigned long)`）。

    B1 `(T *)<float>`（type cast 形）→ `(T *)(unsigned long)<float>`；
    B2 `T *v; v = <int 形>` → `v = (T *)<int 形>`。
    关闭：PAL3_DISABLE_436_NUM2PTR=1。
    """
    if os.environ.get('PAL3_DISABLE_436_NUM2PTR') == '1':
        return code
    ptype = {}
    for t, v in re.findall(r'(?m)^[ \t]*([A-Za-z_]\w*(?:[ \t]+[A-Za-z_]\w*)*)[ \t]*\*+[ \t]*([A-Za-z_]\w*)[ \t]*(?:;|=|,)', code):
        ptype[v] = t.strip() + ' *'
    flt = set(re.findall(r'(?m)^[ \t]*float[ \t]+([A-Za-z_]\w*)[ \t]*(?:;|=|,)', code))
    out = []
    for line in code.split('\n'):
        if '"' in line:
            out.append(line)
            continue
        # B1: explicit cast to pointer whose operand starts numeric/float
        line = re.sub(r'\(\s*([A-Za-z_]\w*(?:[ \t]+[A-Za-z_]\w*)*[ \t]*\*+)\s*\)\s*(?=(-?\d+\.\d+(?:[eE][-+]?\d+)?[fF]?|\d+[fF])\b)',
                      r'(\1)(unsigned long)', line)
        # B2: simple pointer var <- numeric expression
        m = re.match(r'^(\s*)([A-Za-z_]\w*)\s*=\s*(.+?);(\s*)$', line)
        if m and m.group(2) in ptype:
            rhs = m.group(3).strip()
            sum_ints = bool(re.match(r'^([A-Za-z_]\w*)\s*\+\s*([A-Za-z_]\w*)$', rhs)) and all(
                g not in ptype for g in re.match(r'^([A-Za-z_]\w*)\s*\+\s*([A-Za-z_]\w*)$', rhs).groups())
            if (rhs.startswith('(int)') or (re.match(r'^[A-Za-z_]\w*$', rhs) and rhs in flt) or sum_ints) and not rhs.startswith('(' + ptype[m.group(2)]):
                if re.match(r'^[A-Za-z_]\w*$', rhs) and rhs in flt:
                    line = f"{m.group(1)}{m.group(2)} = ({ptype[m.group(2)]})(unsigned long)({rhs});{m.group(4)}"
                else:
                    line = f"{m.group(1)}{m.group(2)} = ({ptype[m.group(2)]})({rhs});{m.group(4)}"
        out.append(line)
    return '\n'.join(out)




def _fix_c2440_fnptr_name_cast(code):
    """[#436] 族3：函数指针 cast 直接套在成员函数名上（C2440 from '' to fnptr）。

    `(DLGPROC)CCBStageCam::StoreCurrentView` → `(DLGPROC)&CCBStageCam::StoreCurrentView`。
    只认 cast 文本含 `__cdecl/__stdcall/__thiscall` 与 `(*` 的函数指针类型 + 紧跟
    `Qualified::Name`；不碰普通对象指针 cast。关闭：PAL3_DISABLE_436_FNPTRADDR=1。
    """
    if os.environ.get('PAL3_DISABLE_436_FNPTRADDR') == '1':
        return code
    out = []
    for line in code.split('\n'):
        if '"' in line:
            out.append(line)
            continue
        line = re.sub(r'(?<![\w)])\(([A-Za-z_]\w*)\)(?=[A-Za-z_]\w*::[A-Za-z_]\w*\s*[,)])',
                      r'(\1)&', line)
        # 复杂 fnptr cast：`(RET (*)(...))Cls::Method` → `(…)&Cls::Method`
        line = re.sub(r'(\([^()]*\(\s*\*[^()]*\)[^()]*\))(?=[A-Za-z_]\w*::[A-Za-z_]\w*)',
                      r'\1&', line)
        out.append(line)
    return '\n'.join(out)


def _fix_c2440_deref_to_ptr(code):
    """[#436] 族4：指针变量 ← 解引用/整型 cast 表达式 ⇒ 补 `(T *)`。

    `NPC *v; v = *((_DWORD *)p + 1);` → `v = (NPC *)(*((_DWORD *)p + 1));`
    只对「本函数内声明为指针的简单变量 + RHS 以 `*`/`((` 开头的表达式」生效。
    关闭：PAL3_DISABLE_436_DEREFPTR=1。
    """
    if os.environ.get('PAL3_DISABLE_436_DEREFPTR') == '1':
        return code
    ptype = {}
    for t, v in re.findall(r'(?m)^[ \t]*([A-Za-z_]\w*(?:[ \t]+[A-Za-z_]\w*)*)[ \t]*\*+[ \t]*([A-Za-z_]\w*)[ \t]*(?:;|=|,)', code):
        ptype[v] = t.strip() + ' *'
    out = []
    for line in code.split('\n'):
        if '"' in line:
            out.append(line)
            continue
        m = re.match(r'^(\s*)([A-Za-z_]\w*)\s*=\s*(.+?);(\s*)$', line)
        if m and m.group(2) in ptype:
            rhs = m.group(3).strip()
            if re.match(r'^\*\s*\(\s*\(\s*(?:_DWORD|unsigned long|DWORD)\s*\*\s*\)', rhs) and not rhs.startswith('(' + ptype[m.group(2)]):
                line = f"{m.group(1)}{m.group(2)} = ({ptype[m.group(2)]})({rhs});{m.group(4)}"
        out.append(line)
    return '\n'.join(out)




def _fix_c2440_cast_float_lvalue_ptr(code):
    """[#436] 族5：`(T *)((T *)floatLvalue)` ⇒ `(T *)(unsigned long)(floatLvalue)`。

    依据：`((UIWnd *)((UIWnd *)pTargetPos[1]))` 内层是 lvalue→指针直接 cast（float→T* 非法）；
    PAL3 原码该槽存的是整数/指针位型。关闭：PAL3_DISABLE_436_FLOATPTR=1。
    """
    if os.environ.get('PAL3_DISABLE_436_FLOATPTR') == '1':
        return code
    out = []
    for line in code.split('\n'):
        if '"' in line:
            out.append(line)
            continue
        line = re.sub(r'\(([A-Za-z_]\w*) \*\)\(\(\1 \*\)([A-Za-z_]\w*\[[^\]]+\])\)',
                      r'(\1 *)(unsigned long)(\2)', line)
        out.append(line)
    return '\n'.join(out)


def _fix_c2440_int_cast_before_ptr(code):
    """[#436] 族6：`= (int)(T *)X` 当左值是指针 ⇒ 去掉外层 (int)。

    依据：`*(int **)(...) = (int)(int *)99`（SaleUI）外层 int 让右值降为 int；
    目标槽是 4B 指针槽，保留 `(T *)X` 即可。关闭：PAL3_DISABLE_436_INTPTR=1。
    """
    if os.environ.get('PAL3_DISABLE_436_INTPTR') == '1':
        return code
    out = []
    for line in code.split('\n'):
        if '"' in line or '\t' in line:
            out.append(line); continue
        if re.search(r'\*\([^()]*\*\*\)', line):
            line = re.sub(r'= \(int\)\(([A-Za-z_]\w*) \*\)', r'= (\1 *)', line)
        out.append(line)
    return '\n'.join(out)




def _fix_c2440_fnptr_pmf_address(code):
    """[#436] 族7：`(DLGPROC)&Cls::Method` ⇒ `(DLGPROC)_PmfToInt(&Cls::Method)`。

    依据：`(GLGPROC)`/含 `(*` 的静态函数指针 cast 不能直接吃 thiscall 成员指针
    （C2440：无转换上下文）；`_PmfToInt` 以 union 做位型中转，MSVC6 实测可编译，
    `(整数)→函数指针` 的 C 风格 cast 在 VC6 合法。仅认 `Cls::Name`（无尾 `(`）。
    关闭：PAL3_DISABLE_436_PMFADDR=1。
    """
    if os.environ.get('PAL3_DISABLE_436_PMFADDR') == '1':
        return code
    out = []
    for line in code.split('\n'):
        if '"' in line:
            out.append(line); continue
        line = re.sub(
            r'\(([A-Za-z_]\w*)\)&([A-Za-z_]\w*::[A-Za-z_]\w*)(?!\s*\()',
            r'(\1)_PmfToInt(&\2)', line)
        out.append(line)
    return '\n'.join(out)




# ---------------- [#441] C2440 生成端位型中转 ----------------
_FNPTR_TYPE = r'\([^()]*\(\s*\*[^()]*\)[^()]*\)'


def _fix_c2440_fnptr_member(code):
    """[#441] G2a：`(fnptr-type)this->member` ⇒ `(fnptr-type)(unsigned long)(this->member)`。

    按字符扫描找 `this->X`，回看匹配 `)` 的开括号；cast 文本含 `*` 即视为
    函数指针/类值位型中转（UIWnd 成员被当 fnptr 调用等）。
    必须取值位（不是地址）：原版 decomp 形如 `(fnptr)this->m_lpDI[24]` / 成员 int
    直接作为函数指针值调用；取 `&(this->member)` 会变成数据地址。
    关闭：PAL3_DISABLE_441_BITCAST=1。
    """
    if os.environ.get('PAL3_DISABLE_441_BITCAST') == '1':
        return code
    out = []
    for line in code.split('\n'):
        if '"' in line:
            out.append(line); continue
        pos = 0
        while True:
            m = re.search(r'this->[A-Za-z_]\w*(?:\[[^\]]+\]|\.\w+|->\w+)*', line[pos:])
            if not m:
                break
            i = pos + m.start()
            j = i - 1
            while j >= 0 and line[j] in ' \t':
                j -= 1
            if j < 0 or line[j] != ')':
                pos = pos + m.end(); continue
            depth = 0; k = j
            while k >= 0:
                if line[k] == ')':
                    depth += 1
                elif line[k] == '(':
                    depth -= 1
                    if depth == 0:
                        break
                k -= 1
            if k < 0:
                pos = pos + m.end(); continue
            cast = line[k:j+1]
            if '(*' not in cast.replace(' ', ''):
                pos = pos + m.end(); continue
            member = m.group(0)
            tail = line[i+len(member):].lstrip()
            if tail.startswith('::'):
                pos = pos + m.end(); continue
            # [#441] 原版取的是成员位型值（标量=值；struct/class=首 dword）。
            # 不能直接 `(unsigned long)member`：class/struct 无转换（C2440）。
            # 统一先取 `member` 地址再按 4 字节解引用，兼容 int/指针/结构体，
            # 同时避免旧规则的 `&(member)` 取成数据地址。
            # GRPinput 的 `m_lpDI[N]` 在 IDA 中按不完整类型 1 字节步进；生成 C++
            # 的 IDirectInput8A 为 4 字节，索引会放大 4 倍（原版 +N 字节），
            # 故该形按显式字节偏移读取。
            mm = re.fullmatch(r'this->m_lpDI\[(\d+)\]', member)
            if mm:
                rep = cast + '(unsigned long)(*(unsigned long *)((char *)(this->m_lpDI) + ' + mm.group(1) + '))'
            else:
                rep = cast + '(unsigned long)(*(unsigned long *)&(' + member + '))'
            line = line[:k] + rep + line[i+len(member):]
            pos = k + len(rep)
        out.append(line)
    return '\n'.join(out)


# [#546 退役遗留] BinkClose 是 SDK void（include/pal3/ida_defs.h），但
# CloseBinkVideo 的二进制调用点直接使用 EAX 返回值，decomp 把调用赋给 int result。
# 441 不能把 `BinkClose(this->m_hBink)` 按指针表达式包成
# `(int)(unsigned long)(...)`（void 不能转 unsigned long）；改为显式 int 返回型
# 函数指针调用，保持单次调用与 EAX 返回，且不产生 comma 表达式。
_VOID_CALL_RETURN_CASTS = {'BinkClose': 'int (__stdcall *)(void *)'}


def _c2440_rhs_without_comments(rhs):
    """Return *rhs* with C/C++ comments removed (string literals preserved).

    Comments must not contribute operators to the top-level arithmetic scan:
    `obj->GetPtr() /* [ROWTABLE] */` still describes a pointer-valued RHS.
    """
    out = []
    i = 0
    quote = None
    while i < len(rhs):
        ch = rhs[i]
        if quote is not None:
            out.append(ch)
            if ch == '\\' and i + 1 < len(rhs):
                out.append(rhs[i + 1])
                i += 2
                continue
            if ch == quote:
                quote = None
            i += 1
            continue
        if ch in ('"', "'"):
            quote = ch
            out.append(ch)
            i += 1
            continue
        if ch == '/' and rhs.startswith('/*', i):
            end = rhs.find('*/', i + 2)
            i = len(rhs) if end < 0 else end + 2
            out.append(' ')
            continue
        if ch == '/' and rhs.startswith('//', i):
            out.append(' ')
            break
        out.append(ch)
        i += 1
    return ''.join(out)


def _c2440_rhs_has_top_level_arith(rhs):
    """True when *rhs* has a top-level binary + - * / %.

    `->`, `::`, operators inside ()/[]/{} and a leading unary `*`/`-` are not
    arithmetic evidence.  Comments are removed before scanning, otherwise the
    `/` of `/* [ROWTABLE] */` looks like top-level division (review finding).
    ev_0412: a scalar assigned a floating expression over a member
    (`v5 + *(float *)&this->m_fRotationAccum`) must not be wrapped merely
    because `->` appears somewhere in the RHS.
    """
    rhs = _c2440_rhs_without_comments(rhs).strip()
    while rhs.startswith('('):
        depth = 0
        end = -1
        for idx, ch in enumerate(rhs):
            if ch == '(':
                depth += 1
            elif ch == ')':
                depth -= 1
                if depth == 0:
                    end = idx
                    break
        if end != len(rhs) - 1:
            break
        rhs = rhs[1:-1].strip()
    depth = 0
    prev = ''
    i = 0
    while i < len(rhs):
        ch = rhs[i]
        if ch in '([{':
            depth += 1
        elif ch in ')]}':
            depth = max(0, depth - 1)
        elif depth == 0:
            if ch in ('"', "'"):
                quote = ch
                i += 1
                while i < len(rhs):
                    if rhs[i] == '\\':
                        i += 2
                        continue
                    if rhs[i] == quote:
                        break
                    i += 1
            elif ch == ':' and i + 1 < len(rhs) and rhs[i + 1] == ':':
                i += 1
            elif ch == '-' and i + 1 < len(rhs) and rhs[i + 1] == '>':
                i += 1
            elif ch in '+-*/%':
                if prev and (prev.isalnum() or prev in ('_', ')', ']', '"', "'")):
                    return True
        if not ch.isspace():
            prev = ch
        i += 1
    return False


def _fix_c2440_scalar_from_ptr(code):
    """[#441] G2b：标量（含标量数组元素）← 指针表达式 ⇒ `(标量)(unsigned long)(rhs)`。

    只认「整行就是一条赋值」的简单形（含 `v[idx] = rhs;`），RHS 须为指针形态
    （&、->、指针 cast、本函数指针变量）。带 env 开关。
    """
    if os.environ.get('PAL3_DISABLE_441_BITCAST') == '1':
        return code
    scal = {name: typ for typ, name in re.findall(r'(?m)^[ \t]*(int|long|char|short|unsigned int|unsigned long|unsigned char|float|double)[ \t]+([A-Za-z_]\w*)[ \t]*;', code)}
    ptr = set(re.findall(r'\b[A-Za-z_]\w*(?:[ \t]+[A-Za-z_]\w*)*[ \t]*\*+[ \t]*([A-Za-z_]\w*)\b', code))
    out = []
    for line in code.split('\n'):
        if '"' in line:
            out.append(line); continue
        m = re.match(r'^(\s*)([A-Za-z_]\w*)(\[[^\]]*\])?\s*=\s*(.+?);(\s*)$', line)
        if m and m.group(2) in scal:
            var, idx, rhs = m.group(2), m.group(3) or '', m.group(4).strip()
            top_arith = _c2440_rhs_has_top_level_arith(rhs)
            pointerish = (rhs.startswith('&') or
                          ('->' in rhs and not top_arith) or
                          (re.match(r'^[A-Za-z_]\w*$', rhs) and rhs in ptr) or
                          (re.match(r'^[A-Za-z_]\w*\s*-\s*\d+$', rhs) and rhs.split()[0] in ptr) or
                          (re.search(r'\(\s*\*', rhs) and not top_arith))
            if pointerish and not rhs.startswith('(' + scal[var] + ')'):
                call = re.match(r'([A-Za-z_]\w*)\((.*)\)$', rhs)
                if call and call.group(1) in _VOID_CALL_RETURN_CASTS:
                    line = '%s%s%s = ((%s)%s)(%s);%s' % (
                        m.group(1), var, idx,
                        _VOID_CALL_RETURN_CASTS[call.group(1)], call.group(1),
                        call.group(2), m.group(5))
                else:
                    line = '%s%s%s = (%s)(unsigned long)(%s);%s' % (m.group(1), var, idx, scal[var], rhs, m.group(5))
        out.append(line)
    return '\n'.join(out)


def _fix_c2440_ptr_recast(code):
    """[#441] G2c：指针变量 ← 异类指针表达式 ⇒ `(T *)` 包一层（C 风格重解释）。

    覆盖 `v = (U *)expr`（U≠T）、`v = &this->ucharArr[..]`（元素指针类型不符）。
    关闭：PAL3_DISABLE_441_BITCAST=1。
    """
    if os.environ.get('PAL3_DISABLE_441_BITCAST') == '1':
        return code
    ptype = {}
    for t, v in re.findall(r'(?m)^[ \t]*([A-Za-z_]\w*(?:[ \t]+[A-Za-z_]\w*)*)[ \t]*\*+[ \t]*([A-Za-z_]\w*)[ \t]*(?:;|=|,)', code):
        ptype[v] = t.strip() + ' *'
    out = []
    for line in code.split('\n'):
        if '"' in line:
            out.append(line); continue
        m = re.match(r'^(\s*)([A-Za-z_]\w*)\s*=\s*(.+?);(\s*)$', line)
        if m and m.group(2) in ptype:
            rhs = m.group(3).strip()
            t = ptype[m.group(2)]
            mc = re.match(r'^\(([A-Za-z_]\w*(?:[ \t]+[A-Za-z_]\w*)*) \*\)', rhs)
            mismatch = (mc and (mc.group(1).strip() + ' *') != t)
            addr_arr = re.match(r'^&this->[A-Za-z_]\w*\[', rhs)
            bare = bool(re.match(r'^[A-Za-z_]\w*\s*\(', rhs)) or bool(re.match(r'^[A-Za-z_]\w*$', rhs)) and not re.match(r'^-?\d', rhs)
            if (mismatch or addr_arr or bare) and not rhs.startswith('(' + t):
                line = '%s%s = (%s)(%s);%s' % (m.group(1), m.group(2), t, rhs, m.group(4))
        out.append(line)
    return '\n'.join(out)


def _fix_c2440_charptr_elem(code):
    """[#441] G2d：`char *Arr[N]`（或 `char *Arr[..]` 赋值）← `(char)<非指针>` ⇒ `(char *)`。

    依据：UI3DModelNode `Format[5] = (char)v8` 目标元素是 char*，值型位型中转。
    关闭：PAL3_DISABLE_441_BITCAST=1。
    """
    if os.environ.get('PAL3_DISABLE_441_BITCAST') == '1':
        return code
    arrs = set(re.findall(r'(?m)^[ \t]*char\s*\*+\s*([A-Za-z_]\w*)\s*\[', code))
    out = []
    for line in code.split('\n'):
        if '"' in line:
            out.append(line); continue
        m = re.match(r'^(\s*)([A-Za-z_]\w*)\[([^\]]+)\]\s*=\s*\(char\)\s*(.+?);(\s*)$', line)
        if m and m.group(2) in arrs:
            line = '%s%s[%s] = (char *)(char)%s;%s' % (m.group(1), m.group(2), m.group(3), m.group(4), m.group(5))
        out.append(line)
    return '\n'.join(out)




def _fix_c494_addr_of_ptr_cast(code):
    """C2102（#494）：`&(T *)NAME` 取的是 cast 临时量，改为 `&NAME`（外层 cast 决定类型）。
    只改 `&(` + 类型 `*` + 裸名 + `)`，不碰 `&(*p)`、`&a[i]`。"""
    import re as _re494
    pat = _re494.compile(r'&\s*\(\s*((?:const\s+|unsigned\s+|signed\s+|struct\s+)*[A-Za-z_]\w*)\s*\*\s*\)\s*([A-Za-z_]\w*)')
    return pat.sub(lambda m: '&' + m.group(2), code)


def _fix_c494_voidpp_assign(code):
    """C2440（#494）：函数内声明 `void **NAME;` 时，`NAME = (void *)EXPR;` 的 cast 改为 `(void **)`。"""
    import re as _re494b
    names = set(_re494b.findall(r'void\s*\*\*\s*([A-Za-z_]\w*)\s*;', code))
    # 声明表可能被 lvar-override 后置（stage5 看不到局部声明）；按用法补：`*NAME` 视作二级指针
    names |= set(_re494b.findall(r'\*\s*([A-Za-z_]\w*)\b', code))
    if not names:
        return code
    out = []
    for line in code.split('\n'):
        st = line.strip()
        m = _re494b.match(r'^([A-Za-z_]\w*)\s*=\s*\(void\s*\*\)', st)
        if m and m.group(1) in names:
            st = st.replace('(void *)', '(void **)', 1)
            line = line[:len(line) - len(line.lstrip())] + st
        out.append(line)
    return '\n'.join(out)


def _fix_early_return_inversion(code):
    """511：`if (COND) return A; else return B;` -> `if (!COND) return B; return A;`

    Hex-Rays/生成端把「早返回」写成 if/else 后，MSVC6 会把两条返回的块序反过来，
    与原程序「提前 return」的布局不一致。只处理两行、无嵌套的 return 对。
    """
    import re as _re511
    def inv(cond):
        c = cond.strip()
        # 只在顶层比较符处取反；跳过 `->`/`::`/`<<`/`>>`/指针成员访问里的 `- >`
        for m in _re511.finditer(r'(?<![-<>=!])(<=|>=|==|!=|<(?![<=])|>(?![>=]))', c):
            op = m.group(1)
            if op == '>' and m.start() > 0 and c[m.start()-1] == '-':
                continue
            swap = {'<=': '>', '>=': '<', '==': '!=', '!=': '==', '<': '>=', '>': '<='}
            a = c[:m.start()].rstrip()
            b = c[m.end():].lstrip()
            return f'{a} {swap[op]} {b}'
        return '!(' + c + ')'

    pat = _re511.compile(
        r'(?m)^(?P<i>[ \t]*)if \( (?P<c>[^\n]+?) \)\n'
        r'(?P=i)[ \t]*(?P<ra>return [^\n]+;)\n'
        r'(?P=i)else\n'
        r'(?P=i)[ \t]*(?P<rb>return [^\n]+;)\n')
    def repl(m):
        i = m.group('i')
        c0 = m.group('c').strip()
        ra, rb = m.group('ra').strip(), m.group('rb').strip()
        # 只处理「> 0 判空/判零后早返回」这一种稳定形态：
        # 原程序写成 `if (x <= 0) return 0; return y;`，Hex-Rays 渲染成 if/else。
        if rb != 'return 0;' or not _re511.search(r'>\s*0\s*$', c0):
            return m.group(0)
        c = inv(c0)
        return (f'{i}if ( {c} )\n'
                f'{i}  {rb}\n'
                f'{i}{ra}\n')
    return pat.sub(repl, code)

def _fix_c2059_noarg_call(code):
    """C2059-A2：无参函数指针调用被发成 `((void)())`（decomp 原文是无参）。
    `(*(void (**)(void))(x))((void)())` -> `(*(void (**)(void))(x))()`。"""
    import re as _re455
    return _re455.sub(r'\(\(void\)\(\)\)', '()', code)


_BATCH531_CLASS_SIZES = None


def _batch531_class_sizes():
    """已生成头中 class/struct 名 → 大小（取 `// total size: 0xN` 注释）。

    仅用于 #531 class_value 的 fail-closed 判据：目标类型必须是头文件里真实
    定义的 class/struct，且尺寸在证据上为 4 字节。缺失/未知类型不转换。
    """
    global _BATCH531_CLASS_SIZES
    if _BATCH531_CLASS_SIZES is not None:
        return _BATCH531_CLASS_SIZES
    sizes = {}
    try:
        import pathlib
        root = pathlib.Path(__file__).resolve().parents[3]
        for h in sorted(root.glob('pal3/src/**/*.h')):
            try:
                txt = h.read_text(encoding='utf-8', errors='replace')
            except OSError:
                continue
            starts = list(re.finditer(
                r'\b(?:class|struct)\s+([A-Za-z_]\w*)\b[^{;]*\{', txt))
            for i, m in enumerate(starts):
                end = starts[i + 1].start() if i + 1 < len(starts) else len(txt)
                mm = re.search(r'//\s*total size:\s*0x([0-9A-Fa-f]+)',
                               txt[m.end():end])
                if mm:
                    sizes.setdefault(m.group(1), int(mm.group(1), 16))
    except Exception:
        sizes = {}
    _BATCH531_CLASS_SIZES = sizes
    return sizes


_BATCH531_4BYTE_SCALARS = frozenset({
    'int', 'unsigned int', 'long', 'unsigned long', 'unsigned', '__int32', 'uint',
    '_DWORD', 'DWORD', 'LONG', 'ULONG',
})


def _batch531_is_4byte_scalar_type(ty):
    t = re.sub(r'\b(?:const|volatile|signed|register)\b', ' ', ty)
    t = re.sub(r'\s+', ' ', t).strip()
    return t in _BATCH531_4BYTE_SCALARS


def _batch531_local_4byte_vars(code):
    """返回本函数内已证明为 4 字节局部变量/参数的名字集合。

    只接受显式声明的指针或 4 字节标量；数组、函数/函数指针、类对象、未知/
    全局/成员名字一律不进入集合（调用方据此 fail-closed 保留原 cast）。
    """
    vars4 = set()
    bad = set()
    first_brace = code.find('{')
    header = code[:first_brace] if first_brace >= 0 else code
    end = header.rfind(')')
    if end >= 0:
        depth = 0
        start = -1
        for i in range(end, -1, -1):
            ch = header[i]
            if ch == ')':
                depth += 1
            elif ch == '(':
                depth -= 1
                if depth == 0:
                    start = i
                    break
        if start >= 0:
            params = header[start + 1:end]
            args, buf, pdepth = [], [], 0
            for ch in params:
                if ch in '([<':
                    pdepth += 1
                elif ch in ')]>':
                    pdepth -= 1
                if ch == ',' and pdepth == 0:
                    args.append(''.join(buf))
                    buf = []
                else:
                    buf.append(ch)
            if buf:
                args.append(''.join(buf))
            for a in args:
                p = a.split('//')[0].strip()
                if not p or p == '...' or p == 'void':
                    continue
                if '=' in p:
                    p = p.split('=', 1)[0].strip()
                if p.endswith(']'):
                    continue
                m = re.search(r'([A-Za-z_]\w*)\s*$', p)
                if not m:
                    continue
                name = m.group(1)
                ty = p[:m.start()].strip()
                if '[' in ty or '(' in ty or ')' in ty:
                    continue
                if '*' in ty or _batch531_is_4byte_scalar_type(ty):
                    vars4.add(name)
                else:
                    bad.add(name)
    if first_brace >= 0:
        for raw in code[first_brace + 1:].split('\n'):
            ln = raw.split('//')[0].strip()
            if not ln or not ln.endswith(';') or ln.startswith('#'):
                continue
            ma = re.match(
                r'^(?:const\s+|volatile\s+|static\s+)?[A-Za-z_][\w \*:<>]*\s([A-Za-z_]\w*)\s*\[',
                ln)
            if ma:
                bad.add(ma.group(1))
                continue
            if '=' in ln or '(' in ln:
                continue
            m = re.match(
                r'^(?P<ty>[A-Za-z_][\w \*:<>]*?)\s*(?P<name>[A-Za-z_]\w*)\s*;$', ln)
            if not m:
                continue
            ty = m.group('ty').strip()
            name = m.group('name')
            if not ty or name in {'return', 'break', 'continue', 'goto', 'case', 'default'}:
                continue
            if re.match(r'^(?:if|else|for|while|switch|do|return|typedef|using)\b', ty):
                continue
            if '*' in ty or _batch531_is_4byte_scalar_type(ty):
                vars4.add(name)
            else:
                bad.add(name)
    return vars4 - bad


def _fix_c2440_batch531(code, class_sizes=None):
    """[531] C2440/C2660 两族第一批：窄规则，只碰证据给过的语句形态。

    - _DWORD arr[i] / *(_DWORD*)(...) = 指针表达式 → (unsigned long)(...)
    - _DWORD *p = &... → (unsigned long *)(&...)
    - ClassValue = (Cls)var（Cls 为头文件定义的 4 字节 class/struct，且 var 是
      本函数已声明的 4 字节局部指针/标量）→ *(Cls *)(&var)
      fail-closed：数组（char Buffer[]）、全局/成员/函数/未知声明、非 4 字节
      目标或源变量一律保留原 cast（不再靠首字母大写猜类型）。
    - (int)this->m_pCurrentTask 的 union 位面分支保持不变。
    已删除三个死分支中的两个 0 输入分支：BinkClose cast（输出括号不合法）、
    (int * *) 去星。通用 return p->Cls::Cls() 丢弃构造分支删除；唯一 active
    形态 CEffModel.cpp:111 由 P-A16 改为 placement new（0x4cfd00 尾跳构造
    0x4cfc70，保留构造语义）。
    开关：PAL3_DISABLE_531_BATCH=1
    """
    import os as _os531
    if _os531.environ.get('PAL3_DISABLE_531_BATCH') == '1':
        return code
    builtin = {'int','unsigned','long','short','char','float','double','void',
               '_DWORD','_BYTE','_WORD','DWORD','BYTE','WORD','BOOL','bool'}
    if class_sizes is None:
        class_sizes = _batch531_class_sizes()
    local4 = _batch531_local_4byte_vars(code)
    pv = set(m.group(1) for m in re.finditer(
        r'(?m)^\s*(?:const\s+)?[A-Za-z_]\w*(?:::[\w<>]+)?\s*\*+\s*([A-Za-z_]\w*)\s*(?:;|=|,|\))', code))
    arrs = set(m.group(1) for m in re.finditer(
        r'(?m)^\s*(?:_DWORD|DWORD|unsigned long|unsigned int)\s+(\w+)\s*\[', code))
    dword_ptrs = set(m.group(1) for m in re.finditer(
        r'(?m)^\s*(?:_DWORD|DWORD)\s*\*+\s*(\w+)\s*(?:;|=|,|\))', code))
    def ptrish(r):
        r = r.strip()
        if '->' in r or r.startswith('&'):
            return True
        return bool(re.fullmatch(r'[A-Za-z_]\w*', r)) and r in pv
    out = []
    for line in code.split('\n'):
        ind = re.match(r'^(\s*)', line).group(1)
        body = line[len(ind):]
        m = re.match(r'^(\w+\[[^\]]+\])\s*=\s*(.+);$', body)
        if m and m.group(1).split('[')[0] in arrs and ptrish(m.group(2)) \
                and 'unsigned long' not in m.group(2):
            body = '%s = (unsigned long)(%s);' % (m.group(1), m.group(2))
        m = re.match(r'^(.*?;\s*)?(\*\(_DWORD\s*\*\)\(.+\))\s*=\s*(.+);$', body)
        if m and ptrish(m.group(3)) and 'unsigned long' not in m.group(3):
            body = '%s%s = (unsigned long)(%s);' % (m.group(1) or '', m.group(2), m.group(3))
        m = re.match(r'^(for\s*\(\s*)?(\w+)\s*=\s*(&.+?)(;.*)?$', body)
        if m and m.group(2) in dword_ptrs and 'unsigned long *' not in m.group(3):
            body = '%s%s = (unsigned long *)(%s)%s' % (
                m.group(1) or '', m.group(2), m.group(3), m.group(4) or '')
        m = re.match(r'^(.+?=\s*)\((\w+)\)\s*([A-Za-z_]\w*)\s*;$', body)
        if m and m.group(2) not in builtin \
                and class_sizes.get(m.group(2)) == 4 \
                and m.group(3) != 'this' and m.group(3) in local4:
            body = '%s*(%s *)(&%s);' % (m.group(1), m.group(2), m.group(3))
        # [539] union member cast: (int)this->m_pCurrentTask -> *(int *)&this->...
        m = re.match(r'^(.+?)\(int\)(this->(\w+));$', body)
        if m and 'm_pCurrentTask' == m.group(3):
            body = '%s*(int *)&%s;' % (m.group(1), m.group(2))
        out.append(ind + body)
    return '\n'.join(out)


def _fix_572_overloaded_pmf(code, ctx=None):
    """#572 已退役（2026-12-21）：默认关闭的重载 PMF ABI cast 已知错误
    （`_PmfToInt((void (__thiscall *)(void *))&Cls::M)`）；保留函数名供兼容，
    始终返回原样，`PAL3_ENABLE_572_PMF` 不再能激活任何改写。"""
    return code


def _531_find_close(text, open_idx):
    """Return index of the paren matching text[open_idx], or None if unbalanced."""
    depth = 0
    quote = None
    i = open_idx
    while i < len(text):
        ch = text[i]
        if quote:
            if ch == '\\':
                i += 2
                continue
            if ch == quote:
                quote = None
        elif ch in ('"', "'"):
            quote = ch
        elif ch == '(':
            depth += 1
        elif ch == ')':
            depth -= 1
            if depth == 0:
                return i
        i += 1
    return None


def _531_split_top_level(text, track_angles=False):
    """Split an argument/parameter list on top-level commas."""
    out, start, depth = [], 0, 0
    angle = 0
    quote = None
    i = 0
    while i < len(text):
        ch = text[i]
        if quote:
            if ch == '\\':
                i += 2
                continue
            if ch == quote:
                quote = None
        elif ch in ('"', "'"):
            quote = ch
        elif ch in '([{':
            depth += 1
        elif ch in ')]}':
            depth -= 1
        elif track_angles and ch == '<':
            angle += 1
        elif track_angles and ch == '>' and angle:
            angle -= 1
        elif ch == ',' and depth == 0 and angle == 0:
            out.append(text[start:i])
            start = i + 1
        i += 1
    out.append(text[start:])
    return out


def _531_first_top_level_comma(text):
    depth = 0
    quote = None
    i = 0
    while i < len(text):
        ch = text[i]
        if quote:
            if ch == '\\':
                i += 2
                continue
            if ch == quote:
                quote = None
        elif ch in ('"', "'"):
            quote = ch
        elif ch in '([{':
            depth += 1
        elif ch in ')]}':
            depth -= 1
        elif ch == ',' and depth == 0:
            return i
        i += 1
    return None


# [531] first arg must already be a base-object pointer expression:
# `&x` / `x` / `*x` / `(T*)x` / `(T*)arr[idx]...` (pure index only; no
# arithmetic/arrow/member/namespace chain).  Anything else fails closed.
_531_FIRST_ARG = re.compile(
    r'^(?:&[A-Za-z_]\w*|[A-Za-z_]\w*|\*[A-Za-z_]\w*|'
    r'\(\s*[A-Za-z_]\w*\s*\*\s*\)\s*[A-Za-z_]\w*'
    r'(?:\[\s*(?:0[xX][0-9A-Fa-f]+|\d+|[A-Za-z_]\w*)\s*\])*)$')


# [531-hardening 2026-12-22] 首实参只做语法匹配是 fail-open：规则会把
# `Cls::M(any_expr, ...)` 强转成 `Cls *this`。生产树实测 7 个站点均有可证类型
# （显式 cast / 类内 this / 本地声明），故在改写前要求声明类型与目标类一致；
# 任一环节不确定即放弃改写（fail-closed）。不扩展到通用 C++ 语义分析。
_531_DECL_BASE = r'(?:(?:const|volatile|unsigned|signed|struct|class|enum)\s+)*[A-Za-z_]\w*'


def _531_class_name_from_decl(decl):
    toks = decl.split()
    if not toks:
        return None
    if any(t in ('const', 'volatile', 'unsigned', 'signed', 'enum') for t in toks):
        return None
    if toks[0] in ('struct', 'class'):
        toks = toks[1:]
    return toks[0] if len(toks) == 1 else None


def _531_local_decl_type(code, name, before_pos):
    """Return a unique local decl type before the call, else None.

    Comments are stripped before scanning so a commented-out declaration can
    never satisfy type evidence.  Only simple `T name;` / `T *name;` /
    `T **name;` forms are accepted.  This is a lexical, not scope-aware scan:
    arrays, fnptrs, qualifiers and ambiguous declarations fail closed, while
    members/globals are not resolved and block-scope visibility is not tracked
    (the caller separately rejects names found in the function parameter list).
    """
    decls = set()
    name_re = re.escape(name)
    # Strip comments only up to the call; slicing before stripping keeps
    # `before_pos` meaningful without mapping positions through a lexer.
    prefix = _531_strip_comments(code[:before_pos])
    ptr_re = re.compile(
        r'(?m)^[ \t]*(' + _531_DECL_BASE + r')[ \t]*(\*+)[ \t]*'
        + name_re + r'[ \t]*(?=[;=])')
    for m in ptr_re.finditer(prefix):
        decls.add(('ptr', ' '.join(m.group(1).split()), len(m.group(2))))
    val_re = re.compile(
        r'(?m)^[ \t]*(' + _531_DECL_BASE + r')[ \t]+'
        + name_re + r'[ \t]*(?:=[^;]*)?;')
    for m in val_re.finditer(prefix):
        decls.add(('value', ' '.join(m.group(1).split()), 0))
    if len(decls) != 1:
        return None
    return next(iter(decls))


def _531_function_param_text(code):
    """Return the enclosing function's parameter-list text, or None.

    The stage5 `code` is normally one full function definition.  Find the body
    brace at top-level parenthesis/bracket depth, then the first top-level
    paren group followed by the body, a ctor initializer `:`, or trailing
    cv/override specs.  This skips `__declspec(...)` attributes for ordinary
    generated definitions.  It is a lexical heuristic, not a full C++
    declaration parser: exotic declarators may be unrecognized.  A body-less
    snippet returns None (no parameter list); production stage5 input is a
    full function.
    """
    text = _531_strip_comments(code)
    depth = 0
    quote = None
    body = None
    i = 0
    while i < len(text):
        ch = text[i]
        if quote:
            if ch == '\\':
                i += 2
                continue
            if ch == quote:
                quote = None
        elif ch in ('"', "'"):
            quote = ch
        elif ch in '([':
            depth += 1
        elif ch in ')]':
            if depth:
                depth -= 1
        elif ch == '{' and depth == 0:
            body = i
            break
        i += 1
    if body is None:
        return None
    header = text[:body]
    i = 0
    while i < len(header):
        ch = header[i]
        if ch in ('"', "'"):
            quote = ch
            i += 1
            while i < len(header):
                if header[i] == '\\':
                    i += 2
                    continue
                if header[i] == quote:
                    i += 1
                    break
                i += 1
            continue
        if ch != '(':
            i += 1
            continue
        close = _531_find_close(header, i)
        if close is None:
            return None
        tail = header[close + 1:]
        tail = re.sub(
            r'^[ \t\r\n]*(?:(?:const|volatile|override|final)\b[ \t\r\n]*)*',
            '', tail)
        if tail == '' or tail.lstrip().startswith(':'):
            return header[i + 1:close]
        i = close + 1
    return None


def _531_name_in_function_params(code, name, ctx=None):
    """True if `name` occurs as a whole word in the function parameter list.

    Checks the enclosing function definition's parameter list when present and
    the current function's `ctx.sig` when supplied.  Deliberately conservative:
    any occurrence counts, not only a parsed declarator name.  A local
    declaration does not track block scope, so a parameter must always fail
    closed even when a shadowing local exists.
    """
    sources = []
    params = _531_function_param_text(code)
    if params is not None:
        sources.append(params)
    sig = getattr(ctx, 'sig', '') if ctx is not None else ''
    if sig:
        sources.append(sig)
    pat = re.compile(
        r'(?<![A-Za-z0-9_])' + re.escape(name) + r'(?![A-Za-z0-9_])')
    return any(pat.search(s) is not None for s in sources)


def _531_first_arg_type_ok(cls, first, code, call_pos, ctx):
    """Prove that `first` has type `cls *` using only local syntax/decls.

    Explicit casts and `this` do not depend on inferred declarations.  For the
    local-declaration forms (`&x`, `x`, `*x`), a name found in the enclosing
    function's parameter list fails closed: the declaration scan is lexical and
    cannot prove the parameter is shadowed at the call site.
    """
    cast = re.match(r'^\(\s*([A-Za-z_]\w*)\s*\*\s*\)', first)
    if cast:
        return cast.group(1) == cls
    if first == 'this':
        return getattr(ctx, 'cls_name', None) == cls
    if first.startswith('&'):
        name, kind, stars = first[1:], 'value', 0
    elif first.startswith('*'):
        name, kind, stars = first[1:], 'ptr', 2
    else:
        name, kind, stars = first, 'ptr', 1
    if _531_name_in_function_params(code, name, ctx):
        return False
    decl = _531_local_decl_type(code, name, call_pos)
    return (decl is not None and decl[0] == kind and decl[2] == stars
            and _531_class_name_from_decl(decl[1]) == cls)


_531_SDK_SIGS_CACHE = {}


def _531_strip_comments(text):
    """Remove C/C++ comments while preserving strings and line structure.

    Read-only lexer used by the SDK header fallback so a commented
    `__thiscall` ceremony can never become a signature.
    """
    out = []
    i, n = 0, len(text)
    quote = None
    while i < n:
        ch = text[i]
        if quote:
            out.append(ch)
            if ch == '\\' and i + 1 < n:
                out.append(text[i + 1])
                i += 2
                continue
            if ch == quote:
                quote = None
            i += 1
            continue
        if ch in ('"', "'"):
            quote = ch
            out.append(ch)
            i += 1
            continue
        if ch == '/' and i + 1 < n and text[i + 1] == '/':
            i += 2
            while i < n and text[i] not in '\r\n':
                i += 1
            continue
        if ch == '/' and i + 1 < n and text[i + 1] == '*':
            i += 2
            while i + 1 < n and not (text[i] == '*' and text[i + 1] == '/'):
                if text[i] in '\r\n':
                    out.append(text[i])
                i += 1
            i = min(n, i + 2)
            continue
        out.append(ch)
        i += 1
    return ''.join(out)


def _531_parse_sdk_thiscall_sigs(text):
    """Parse explicit `__thiscall Class::Method(params);` declarations.

    Header member declarations have no `this` parameter; synthesize
    `Class *this` and keep the header's parameter list verbatim.  Only
    declarations ending in `;` (optionally `const`) are accepted; overloads
    sharing a bare `Class::Method` key are dropped fail-closed because the
    key cannot identify which signature the call means.
    """
    sigs = {}
    ambiguous = set()
    text = _531_strip_comments(text)
    pat = re.compile(
        r'\b__thiscall\s+([A-Za-z_]\w*)\s*::\s*([A-Za-z_]\w*)\s*\(')
    for m in pat.finditer(text):
        cls, meth = m.group(1), m.group(2)
        open_idx = m.end() - 1
        close_idx = _531_find_close(text, open_idx)
        if close_idx is None:
            continue
        if not re.match(r'[ \t]*(?:const[ \t]*)?;', text[close_idx + 1:]):
            continue
        params_text = text[open_idx + 1:close_idx]
        plist = _531_split_top_level(params_text, track_angles=True)
        if params_text.strip() == '' or (len(plist) == 1 and plist[0].strip() == 'void'):
            plist = []
        if any(not p.strip() for p in plist):
            continue
        qualified = '%s::%s' % (cls, meth)
        params = ', '.join([cls + ' *this'] + [p.strip() for p in plist])
        normalized = '__thiscall(%s)' % params
        if qualified in sigs and sigs[qualified] != normalized:
            ambiguous.add(qualified)
        sigs[qualified] = normalized
    for qualified in ambiguous:
        sigs.pop(qualified, None)
    return sigs


def _531_sdk_thiscall_sigs(header_path):
    """Read-only, mtime-keyed parse of the SDK header (missing -> {})."""
    if not header_path or not os.path.isfile(header_path):
        return {}
    try:
        st = os.stat(header_path)
    except OSError:
        return {}
    key = (os.path.abspath(header_path), st.st_mtime_ns, st.st_size)
    if key in _531_SDK_SIGS_CACHE:
        return _531_SDK_SIGS_CACHE[key]
    try:
        with open(header_path, encoding='utf-8', errors='ignore') as f:
            text = f.read()
    except OSError:
        return {}
    sigs = _531_parse_sdk_thiscall_sigs(text)
    if len(_531_SDK_SIGS_CACHE) > 8:
        _531_SDK_SIGS_CACHE.clear()
    _531_SDK_SIGS_CACHE[key] = sigs
    return sigs


def _531_sdk_header_path():
    try:
        root = _project_root()
    except (OSError, RuntimeError):
        return None
    return os.path.join(root, 'include', 'gbengine_api.h')


def _531_thiscall_rest_arity(sig, cls):
    """Return stack-argument arity for a proven `Cls *this` __thiscall sig."""
    if not isinstance(sig, str) or '__thiscall' not in sig:
        return None
    m = re.search(r'__thiscall\s*\(', sig)
    if not m:
        return None
    open_idx = m.end() - 1
    close_idx = _531_find_close(sig, open_idx)
    if close_idx is None or sig[close_idx + 1:].strip():
        return None
    params = _531_split_top_level(sig[open_idx + 1:close_idx], track_angles=True)
    if not params or any(not p.strip() or '...' in p for p in params):
        return None
    first = params[0].strip()
    fm = re.match(r'^(?:const\s+)?([A-Za-z_]\w*)\s*\*\s*(?:const\s+)?this$', first)
    if not fm or fm.group(1) != cls:
        return None
    return len(params) - 1


def _fix_531_explicit_this_calls(code, method_sigs=None, static_methods=None,
                                 sdk_header=None, ctx=None):
    """[531] 文本级修复：含 __asm 的函数 tree-sitter 解析失败，AST 转换到不了。
    把 `Cls::M(this_expr, rest)` 改 `((Cls *)(this_expr))->Cls::M(rest)`。

    INVARIANTS（fail-closed）：
    - 只有显式 `__thiscall` 签名、首参 `Cls *this`、参数数 == rest 实参数
      时才改写；method_sigs 优先。
    - SDK fallback：仅解析 `include/gbengine_api.h` 中显式
      `__thiscall Class::Method(params);` 声明（只读、不改 store）；同名
      重载无法按裸 `Cls::M` 消歧时整类拒绝；缺 header/解析失败为空。
    - 跳过 static / ctor / dtor / 可变参数；首参只允许 `&x` / `x` / `*x` /
      `(T*)x` / `(T*)arr[idx]...`（纯下标，无算术/箭头/成员/命名空间链）。
    - 首参还必须可证明为 `Cls *`：显式 `(Cls *)` cast、类内 `this`
      （ctx.cls_name == Cls），或本地 `Cls *x` / `Cls x`（`&x`）/
      `Cls **x`（`*x`）声明；声明缺失、歧义或类型不匹配即不改写。
    - 输出形以 `((` 开头，二次调用不再匹配（幂等）。
    开关：PAL3_DISABLE_531_THISARG=1
    """
    import os as _os
    if _os.environ.get('PAL3_DISABLE_531_THISARG') == '1':
        return code
    if method_sigs is None or static_methods is None:
        try:
            from data import store as _store
            if method_sigs is None:
                method_sigs = getattr(_store, 'method_sigs', {}) or {}
            if static_methods is None:
                static_methods = getattr(_store, 'static_methods', set()) or set()
        except Exception:
            method_sigs = method_sigs if method_sigs is not None else {}
            static_methods = static_methods if static_methods is not None else set()

    sdk_sigs = None

    def _lookup_sig(qualified):
        nonlocal sdk_sigs
        if qualified in method_sigs:
            return method_sigs.get(qualified)
        if sdk_sigs is None:
            header = sdk_header if sdk_header is not None else _531_sdk_header_path()
            sdk_sigs = _531_sdk_thiscall_sigs(header)
        return sdk_sigs.get(qualified)

    pat = re.compile(r'(?m)^([ \t]*)([A-Za-z_]\w*)::([A-Za-z_]\w*)\(')
    parts, last = [], 0
    for m in pat.finditer(code):
        open_idx = m.end() - 1
        close_idx = _531_find_close(code, open_idx)
        if close_idx is None:
            continue
        # only a standalone statement `Cls::M(...);` (call, never definition)
        j = close_idx + 1
        while j < len(code) and code[j] in ' \t':
            j += 1
        if j >= len(code) or code[j] != ';':
            continue
        k = j + 1
        while k < len(code) and code[k] in ' \t':
            k += 1
        if k < len(code) and code[k] not in '\r\n':
            continue
        ind, cls, meth = m.group(1), m.group(2), m.group(3)
        qualified = '%s::%s' % (cls, meth)
        if (qualified in static_methods or meth == cls
                or meth.startswith('~')):
            continue
        sig = _lookup_sig(qualified)
        rest_arity = _531_thiscall_rest_arity(sig, cls)
        if rest_arity is None:
            continue
        args_text = code[open_idx + 1:close_idx]
        args = _531_split_top_level(args_text)
        if (not args or any(not a.strip() for a in args)
                or len(args) - 1 != rest_arity):
            continue
        first = args[0].strip()
        if not _531_FIRST_ARG.fullmatch(first):
            continue
        if not _531_first_arg_type_ok(cls, first, code, m.start(), ctx):
            continue
        comma = _531_first_top_level_comma(args_text)
        rest = args_text[comma + 1:].strip() if comma is not None else ''
        new = '%s((%s *)(%s))->%s::%s(%s);' % (ind, cls, first, cls, meth, rest)
        parts.append(code[last:m.start()])
        parts.append(new)
        last = close_idx + 1
        # skip the trailing spaces/semicolon that we replaced
        last = j + 1
    if not parts:
        return code
    parts.append(code[last:])
    return ''.join(parts)

_ENUM_NAMES_CACHE = None

def _enum_type_names():
    """[568] 枚举类型名集合（include/gbengine 与 include 下 enum 声明）。"""
    global _ENUM_NAMES_CACHE
    if _ENUM_NAMES_CACHE is not None:
        return _ENUM_NAMES_CACHE
    import glob, re as _re, os as _os
    root = _os.environ.get('PROJECT_ROOT') or _os.path.dirname(_os.path.dirname(
        _os.path.dirname(_os.path.dirname(_os.path.abspath(__file__)))))
    names = set()
    for pat in ('include/gbengine/*.h', 'include/*.h'):
        for f in glob.glob(_os.path.join(root, pat)):
            try:
                t = open(f, encoding='utf-8', errors='ignore').read()
            except OSError:
                continue
            for m in _re.finditer(r'\benum\s+(\w+)|enum\s+\w*\s*\{\s*(\w+)\s*=', t):
                if m.group(1):
                    names.add(m.group(1))
                else:
                    # anonymous enum with values only -> no type name to cast with
                    pass
    _ENUM_NAMES_CACHE = frozenset(names)
    return _ENUM_NAMES_CACHE


def _fix_568_enum_incr(code):
    """[568] 枚举变量 ++ 在 VC6 是 C2675（无 operator++）：
    `++e` / `e++`（结果未被使用：for 第三段或独立语句）=> `e = (T)(e + 1)`。
    仅处理本函数内声明为已知枚举类型的标量变量。"""
    if os.environ.get('PAL3_DISABLE_568_ENUMINC'):
        return code
    enums = _enum_type_names()
    if not enums:
        return code
    declared = {}
    for m in re.finditer(r'^[ \t]*(?:enum\s+)?(\w+)\s+([A-Za-z_]\w*)\s*;', code, re.M):
        t, v = m.group(1), m.group(2)
        if t in enums:
            declared[v] = t
    if not declared:
        return code
    out = []
    for line in code.split('\n'):
        for v, t in declared.items():
            # prefix ++v anywhere
            line = re.sub(r'\+\+\s*%s\b' % re.escape(v), '(%s = (%s)(%s + 1))' % (v, t, v), line)
            # postfix v++ only in for-header third clause or standalone `v++;`
            m = re.match(r'^(\s*)%s\s*\+\+\s*;\s*$' % re.escape(v), line)
            if m:
                line = '%s%s = (%s)(%s + 1);' % (m.group(1), v, t, v)
                continue
            m = re.match(r'^(\s*for\s*\(.*;\s*)([^;]*?)\b%s\s*\+\+\s*(\)\s*\{?.*)$' % re.escape(v), line)
            if m:
                line = m.group(1) + m.group(2) + '%s = (%s)(%s + 1)' % (v, t, v) + m.group(3)
        out.append(line)
    return '\n'.join(out)


_RE_568_PTR_STORE = re.compile(r'^(\s*)\*(\s*\(\s*)(\w+)(\s*-\s*\d+\s*\))\s*=\s*([^;]+);', re.M)

def _fix_568_ptr_store_to_char(code):
    """VC6: `*(p - N) = ptr;` — char lvalue 存 4B 指针。转 `*((char **)(p - N)) = ptr;`
    默认关：实测对全树有跨 TU 误伤（ok 210→203），需先按声明面收窄后另卡启用。"""
    if not os.environ.get('PAL3_ENABLE_568_PTRSTORE'):
        return code
    ptr_vars = set(re.findall(r'^\s*(?:char|void|unsigned char|const char)\s*\*+\s*(\w+)\s*;', code, re.M))

    def rep(m):
        ind, lp, var, tail, rhs = m.groups()
        rhs = rhs.strip()
        if not rhs or rhs in ('0', 'NULL'):
            return m.group(0)
        def ptrish(t):
            if t.startswith('&') or t.startswith('*'):
                return True
            if re.match(r'^\(\s*(?:[A-Za-z_]\w*\s*\*+|[^)]*\*)\s*\)', t):
                return True
            return t in ptr_vars
        if not ptrish(rhs):
            return m.group(0)
        return f"{ind}*((char **){lp}{var}{tail}) = {rhs};"
    return _RE_568_PTR_STORE.sub(rep, code)

def _dedupe_local_decls(code):
    """#571: Hex-Rays 同一局部重复声明(如 char* / void* / int 三连)只留一条，
    位置=最早声明行，类型=最后一条声明的类型(Hex-Rays 后写者更精)。"""
    lines = code.splitlines()
    decl = {}
    parsed = {}
    for i, ln in enumerate(lines):
        _body = ln.split('//')[0].rstrip()
        m = re.match(r'^(\s*)([A-Za-z_][\w:<> ,\*&]*?)\s*([A-Za-z_]\w*)\s*;\s*$', _body)
        _kw = {'return', 'break', 'continue', 'if', 'else', 'case', 'goto',
               'do', 'while', 'for', 'switch', 'default', 'delete', 'throw'}
        if not m or m.group(3) in _kw:
            continue
        if m.group(2).strip('*& ').split(' ', 1)[0] in _kw:
            continue
        if '=' in _body or '(' in _body.split(';')[0]:
            continue
        decl.setdefault(m.group(3), []).append(i)
        parsed[i] = (m.group(1), m.group(2).strip(), m.group(3))
    drop = set()
    repl = {}
    for name, idxs in decl.items():
        # 只合并**连续行**的重复声明（PAL3 FullInit 的 char*/void*/int 连写）；
        # 分散在不同作用域的重复声明不并，避免把声明提走导致 use-before-decl。
        if len(idxs) > 1 and all(idxs[i+1] - idxs[i] == 1 for i in range(len(idxs)-1)):
            first = idxs[0]
            _ind, _ty, _nm = parsed[idxs[-1]]
            repl[first] = '%s%s %s; // [571 dedupe]' % (_ind, _ty, _nm)
            drop.update(idxs[1:])
    if not drop and not repl:
        return code
    out = []
    for i, ln in enumerate(lines):
        if i in drop:
            continue
        out.append(repl.get(i, ln))
    return '\n'.join(out)


def _fix_568_deref_array_elem(code):
    """[568] `*(((T *)&EXPR)[N])` 是「取 &EXPR 偏移 N 个 T 后的 T 值」再多余地解引用
    （C2100）。T 值左值可直接绑定 T&/按值传参 => 去掉前导 `*`。
    仅当方括号内是纯十进制常量且 T 非空。"""
    return re.sub(r'\*\(\s*(\(\(\w+\s*\*\)\s*&[^;()]*?\)\[\d+\])\s*\)', r'\1', code)




# ===== #637 fail_own 单元收敛族（env: PAL3_DISABLE_637_FAILUNITS=1 关闭）=====
_RE_637_ASM_BLOCK = re.compile(r'__asm\s*\{[^{}]*\}')
_RE_637_ASM_IDENT = re.compile(r'\b(arg_[A-Za-z0-9_]+|dword_[0-9A-Fa-f]{6,})\b')


_REGISTERED_GLOBALS_CACHE = {}


def _registered_global_types():
    """globals.json 里已注册全局的 name→type 映射（#764：__asm 兜底发 extern <type>）。"""
    import json as _json
    import os as _os
    _gp = _annotation_path('globals.json')
    try:
        st = _os.stat(_gp)
    except OSError:
        return set()
    # 缓存键含绝对路径（不再随 cwd 指向不同文件）+ ns 精度 mtime + size。
    key = (_gp, st.st_mtime_ns, st.st_size)
    if _REGISTERED_GLOBALS_CACHE.get('key') != key:
        try:
            data = _json.load(open(_gp, encoding='utf-8'))
            m = {}
            for v in data.values():
                if not isinstance(v, dict) or not v.get('name'):
                    continue
                m[v['name']] = str(v.get('type') or 'int')
            _REGISTERED_GLOBALS_CACHE['set'] = m
        except Exception:
            _REGISTERED_GLOBALS_CACHE['set'] = {}
        _REGISTERED_GLOBALS_CACHE['key'] = key
    return _REGISTERED_GLOBALS_CACHE['set']


_RE_637_ASM_ARG_BRACKET = re.compile(
    r'\[\s*esp\s*\+\s*(0x[0-9A-Fa-f]+|\d+)\s*\+\s*arg_([0-9A-Fa-f]+)\s*\]'
)


def _fix_637_asm_stack_symbols(code):
    """[#637 arg_C 2026-12-22] IDA stack symbols inside inline asm.

    IDA prints e.g. `[esp+0x104+arg_C]` for a stack slot; `arg_N` is an IDA
    frame symbol, not a C object.  The old fallback declared `static int
    arg_C`, so MSVC resolved the operand to the address of that global
    (wrong memory access).  The frame is already encoded in the explicit
    `esp+disp` base; map `arg_N` to its entry-esp offset (4+N) and fold into a
    single numeric displacement.  `arg_*/var_*` are never declared as globals.
    """
    def repl(m):
        disp = int(m.group(1), 0)
        arg_off = 4 + int(m.group(2), 16)
        return '[esp+0x%X]' % (disp + arg_off)
    # Only inside __asm { ... } blocks.
    def block_repl(m):
        blk = m.group(0)
        return _RE_637_ASM_ARG_BRACKET.sub(repl, blk)
    return _RE_637_ASM_BLOCK.sub(block_repl, code)


def _fix_637_asm_operand_decls(code):
    """C2094：__asm 内未声明的操作数名（arg_C/dword_XXXXXX）→ 文件级 static 声明。

    #764：若该名字已在 globals.json 注册（globals.h 已 extern 声明），不再发 static——
    否则 `static int dword_C1109C` 与 `extern const unsigned int` 冲突（C2373）。
    """
    code = _fix_637_asm_stack_symbols(code)
    names = set()
    for blk in _RE_637_ASM_BLOCK.findall(code):
        # arg_* stack names are handled by _fix_637_asm_stack_symbols; any
        # remaining arg_* is fail-closed (no fake global declaration).
        names.update(n for n in _RE_637_ASM_IDENT.findall(blk)
                     if not n.startswith('arg_'))
    if not names:
        return code
    import os as _os637
    registered = {} if _os637.environ.get('PAL3_DISABLE_637_ASM_GLOBAL_EXTERN') == '1' else _registered_global_types()
    decls = []
    for n in sorted(names):
        if re.search(r'(?m)^\s*(?:static\s+)?(?:int|unsigned(?:\s+int)?|float)\s+%s\b'
                     % re.escape(n), code):
            continue
        if re.search(r'[\(,]\s*%s\s*(?:[,\)])' % re.escape(n), code):
            continue
        if n in registered:
            decls.append('extern %s %s;' % (registered[n], n))
            continue
        decls.append('static int %s;' % n)
    if not decls:
        return code
    return '\n'.join(decls) + '\n' + code


def _fix_637_jumpout_return(code):
    """[RETIRED #637] Kept as a no-op; JUMPOUT bodies are no longer rewritten.

    Policy (ev_0468): a non-void body consisting only of `JUMPOUT(addr)` is an
    unresolved target (the macro is empty), not a branch we may fabricate.  The
    old rule inserted `return 0; // C4716: JUMPOUT is empty macro`, inventing
    behavior; the five real instances were NOP-padding phantom entries removed
    and excluded in the annotation layer (entity_decisions.json
    reason="phantom_nop_padding").  Fail-closed: leave body/JUMPOUT unchanged so
    any remaining instance fails at compile/link until its root is annotated
    (same policy as retired P-A4/P-A5).
    """
    return code


def _fix_637_unknown_libname(code):
    """#637 已退役（2026-12-21）：不再合成 `extern "C" void unknown_libname_<N>(...)`
    varargs 占位声明；未知地址保持原样，由编译/链接 fail-closed 暴露。"""
    return code


def _637_cls_member_decl(cls, member):
    """生成头里 `cls` 的 `member` 声明类型与是否数组；不可知 (None, False)。"""
    import pathlib
    root = pathlib.Path(__file__).resolve().parents[3]
    for h in root.glob('pal3/src/*/%s.h' % cls):
        txt = h.read_text(encoding='utf-8', errors='replace')
        m = re.search(r'\b([A-Za-z_][\w:]*(?:\s*\*)*)\s+%s\s*(\[[^\]]*\])?\s*;'
                      % re.escape(member), txt)
        if m:
            return m.group(1).strip(), bool(m.group(2))
    return None, False


def _fix_637_member_zero_subscript(code):
    """C2109：`g_glob.member[0]` 且 member 声明为标量（非数组/指针）→ 去 `[0]`。"""
    import pathlib
    gt = {}
    root = pathlib.Path(__file__).resolve().parents[3]
    gh = root / 'pal3/src/globals.h'
    if gh.exists():
        for line in gh.read_text(encoding='utf-8', errors='replace').splitlines():
            m = re.match(r'extern\s+(.+?)\s+(g_\w+)\s*;', line)
            if m:
                gt[m.group(2)] = m.group(1).strip()

    def rep(m):
        glob, member = m.group(1), m.group(2)
        cls = gt.get(glob)
        if not cls:
            return m.group(0)
        ty, is_arr = _637_cls_member_decl(cls, member)
        if not ty or is_arr or '*' in ty:
            return m.group(0)
        return '%s.%s' % (glob, member)
    return re.sub(r'\b(g_\w+)\.([A-Za-z_]\w*)\[0\]', rep, code)


_639_OPERATOR_SHAPE_RX = re.compile(r'_PmfToInt\(([A-Za-z_]\w*::operator)\)([-+*/%])')


def _fix_639_cleanup(code):
    """[#639] 六单元收尾（env PAL3_DISABLE_639_CLEANUP=1 关闭）。
    2026-12-21 部分退役：LONG 参数 / class cast / skip-call 绝对地址三条在当前生成源
    零命中，改为 fail-closed 不改写（原样留给编译暴露）；operator PMF 形状
    （UIBigMap.cpp:276，1 处）、上下文 `(int *)&this->` 实参 cast（153 处 C2664）
    仍有活跃命中，保留原行为；FogParam.type→mode（曾命中 UIManager.cpp:108 C2039）
    已退役（2026-12-21，ev_0489）：二进制 0x41f497 `cmp [gfxMgr+0x598],1` 证明 +0 是
    type（gbFogParam annotation 同址），旧规则把正确成员名改错，现 fail-closed 不改写。"""
    import os as _os639
    if _os639.environ.get('PAL3_DISABLE_639_CLEANUP') == '1':
        return code
    code = _639_OPERATOR_SHAPE_RX.sub(lambda m: '_PmfToInt(&%s%s)' % (m.group(1), m.group(2)), code)
    # `*(void (**)(int *, ...))E)( &this->LONG成员, ...)`：参数声明被归一成 int*，
    # 实参仍是 LONG*（POINT 的 y 等）⇒ 逐行把该调用里的 &this-> 实参补 int* cast。
    _out639 = []
    for _ln in code.split('\n'):
        if ('(int *,' in _ln and '&this->' in _ln
                and _ln.lstrip().startswith('(*(void')):
            _ln = re.sub(r'([(,]\s*)&this->', r'\1(int *)&this->', _ln)
        _out639.append(_ln)
    code = '\n'.join(_out639)
    return code


def _fix_641_cleanup(code):
    """[#641] 三单元收尾：Hex-Rays 未定型产物的通用文本修（env PAL3_DISABLE_641_ART=1 关闭）。

    判据（均为“反编译器未给出 C 类型”的位面/间接调用，不是业务语义）：
    1. pmf 局部变量被当作整数中转（`v30 = v21;` / `(int)v30` / `x = (T)(unsigned long)&...`）；
    2. `((int)this)->Name(a,b,...)`：thunk 名被成员调用降级，this 指针被截成 int（C2227）；
    3. `(**f)((f)(f), (0)(0))`：Hex-Rays 把函数指针三间接的第一实参写成对 f 的调用（C2064）；
    4. `_PmfToInt(&Cls::operator-)(...)` 的引用实参被多剥一层 `*`（形参已是 T*）。
    """
    import os as _os641
    if _os641.environ.get('PAL3_DISABLE_641_ART') == '1':
        return code
    pmf = set()
    for m in re.finditer(
            r'(?m)^\s*[A-Za-z_][^\n;]*\(\s*(?:__thiscall\s+)?(?:\w+::)?\*(\w+)\s*\)\s*\([^;]*\)\s*;',
            code):
        pmf.add(m.group(1))
    triple = {}
    for m in re.finditer(
            r'(?m)^\s*([^\n;]*?)\(\s*(__cdecl|__thiscall|__stdcall)?\s*\*+(\w+)\s*\)(\s*\([^;]*\))\s*;',
            code):
        pre, cc, name, post = m.groups()
        # 必须以类型名开头（排除 `(**v7)(...)` 这类间接调用被误当成声明）
        if not re.search(r'[A-Za-z_]', pre):
            continue
        triple[name] = '%s(%s ***)%s' % (pre.strip(), cc or '', post)
    out = []
    for ln in code.split('\n'):
        s0 = ln
        if pmf:
            m = re.match(r'^(\s*)(\w+) = ([A-Za-z_]\w*);$', ln)
            if m and m.group(2) in pmf and m.group(3) not in pmf:
                ln = '%s*(void **)&%s = *(void **)&%s;' % (m.group(1), m.group(2), m.group(3))
            m = re.match(r'^(\s*)(\w+) = .*\(unsigned long\)&\((.+)\);$', ln)
            if m and m.group(2) in pmf:
                ln = '%s*(void **)&%s = (void *)(unsigned long)(*(unsigned long *)&(%s));' % (m.group(1), m.group(2), m.group(3))
            if ln == s0:
                m = re.match(r'^(\s*)(\w+) = .*\(unsigned long\)\(\*\(unsigned long \*\)&\((.+)\)\);$', ln)
                if m and m.group(2) in pmf:
                    ln = '%s*(void **)&%s = (void *)(unsigned long)(*(unsigned long *)&(%s));' % (m.group(1), m.group(2), m.group(3))
            for v in pmf:
                ln = re.sub(r'\(int\)\s*\b%s\b' % re.escape(v), '*(int *)&%s' % v, ln)
        m = re.match(r'^(\s*)\(\(\(int\)this\)\)->(\w+)\(([^;]*)\);$', ln)
        if m:
            args = [a for a in m.group(3).split(',') if a.strip()]
            if len(args) == 6:
                ln = ('%s((void (__cdecl *)(int, int, int, int, int, int, int))%s)'
                      '((int)this, %s);' % (m.group(1), m.group(2), m.group(3)))
        m = re.match(r'^(\s*)(\w+) = (\w+) \+ (\d+);$', ln)
        if (m and m.group(2) in triple and m.group(3) in triple
                and triple[m.group(2)] != triple[m.group(3)]):
            ln = '%s%s = (%s)(%s + %s);' % (
                m.group(1), m.group(2), triple[m.group(2)], m.group(3), m.group(4))
        m = re.match(r'^(\s*)\(\*\*\((\w+) - (\d+)\)\)\(\2 - \3,', ln)
        if m:
            ln = re.sub(r'^(\s*)\(\*\*\((\w+) - (\d+)\)\)\(\2 - \3,',
                        r'\1(**(\2 - \3))((unsigned long)(\2 - \3),', ln)
        m = re.match(r'^(\s*)return \(\*\*(\w+)\)\(\(\2\)\(\2\), \(0\)\(0\)\);$', ln)
        if m:
            ln = '%sreturn (**%s)((_DWORD)(%s), 0);' % (m.group(1), m.group(2), m.group(2))
        if '_PmfToInt(&' in ln:
            k = ln.find('))((')
            params = ln[k:] if k >= 0 else ''
            def _strip(mm):
                ty = mm.group(1)
                if re.search(r'\(\s*%s\s*\*' % re.escape(ty), params):
                    return '((%s *)&%s)' % (ty, mm.group(2))
                return mm.group(0)
            ln = re.sub(r'\*\(\((\w+) \*\)&([^()]*)\)', _strip, ln)
        out.append(ln)
    code = '\n'.join(out)
    # 多行形态：`_PmfToInt(&Cls::op)(` 的参数跨行时，逐行规则看不到形参表，
    # 用「同一调用片段内形参含 T*」整体判据再剥一次多余解引用。
    def _pmf_arg_strip(mm):
        if re.search(r'\(\s*%s\s*\*' % re.escape(mm.group(2)), mm.group(1)):
            return mm.group(1) + '((%s *)&%s)' % (mm.group(2), mm.group(3))
        return mm.group(0)
    code = re.sub(r'(_PmfToInt\(&[^)]*\)\)\(\s*[^;]*?)\*\(\((\w+) \*\)&(\w+)\)',
                  _pmf_arg_strip, code)
    return code


_RE_GBLIGHT_TYPE_QUALIFIED = re.compile(r'\bgbLightObj::LIGHT_TYPE\b')


def fix_gb_light_type_qualified(code):
    """[649] Hex-Rays emits the nested-enum spelling `gbLightObj::LIGHT_TYPE` for
    gbLightObj::Init arguments.  The generated header defines
    `#define LIGHT_TYPE gbLightObj::LIGHT_TYPE`, so the qualified spelling expands
    to `gbLightObj::gbLightObj::LIGHT_TYPE` and MSVC reports C2011 (fresh loop3
    saw it in CCBCamControl.cpp and CCBStageEffect.cpp).  Normalize generated cpp
    back to the bare macro-compatible spelling; equivalent after macro expansion.
    env: PAL3_DISABLE_649_LIGHTTYPE=1."""
    if not code or 'gbLightObj::LIGHT_TYPE' not in code:
        return code
    if os.environ.get('PAL3_DISABLE_649_LIGHTTYPE') == '1':
        return code
    return code.replace('gbLightObj::LIGHT_TYPE', 'LIGHT_TYPE')


# [#650] fresh-IDB Hex-Rays prints string-pointer-table reads as
# `v = off_5B9DF0[0];` whose auto extern is `void * off_...[]`; main IDB
# resolved the same reads to literal string names instead, so only fresh hits
# C2440 (void * -> char *) at 11 sites.  Cast the table element to the LHS
# pointer type — an exactly equivalent pointer conversion (32-bit).
_RE_OFF_TABLE_ELEM_RHS = re.compile(r'off_[0-9A-Fa-f]+\[0\]')


def _fix_line_off_table_elem_assign(line, vt, ctx):
    m = re.match(r'^(\s*)([A-Za-z_]\w*)\s*=(?!=)\s*(off_[0-9A-Fa-f]+\[0\])\s*;\s*$', line)
    if not m:
        return line
    t = vt.get(m.group(2))
    if not (t and t.get('kind') == 'ptr' and t.get('base') == 'char'):
        return line
    return '%s%s = (char *)%s;' % (m.group(1), m.group(2), m.group(3))


def fix_pseudo_type_alias_casts(code):
    """[653] Normalize Hex-Rays pseudo-type names in casts using the same
    hardcode_policies.type_aliases() table that emit_headers uses for decls.

    Fresh-IDB decomp emits `(std::ios_base *)` casts in call bodies while the
    generated free_functions.h declaration is already `UIWnd *` (15 C2664 in
    fresh 5-file batch).  Applying the declared alias table to casts keeps
    declaration and body consistent; exact pointer-width alias, no semantics
    change.  env: PAL3_DISABLE_653_ALIAS=1.
    """
    if not code:
        return code
    if os.environ.get('PAL3_DISABLE_653_ALIAS') == '1':
        return code
    for old, new in hardcode_policies.type_aliases().items():
        if not old or not new or old == new:
            continue
        code = re.sub(r'\(\s*' + re.escape(old) + r'\s*\*\s*\)',
                      '(%s *)' % new, code)
    return code


_RE_BARE_THIS_FLOAT = re.compile(
    r'\*\(\s*float\s*\*\s*\)&\s*this(?![A-Za-z0-9_\[\.\-])')


def fix_bare_this_float_bitcast(code):
    """[654] `*(float *)&this` takes the address of the `this` parameter
    (fresh SaleUI decompiler artifact from passing the receiver pointer as a
    float stack arg; MSVC C2102).  Replace with the value-based coerce helper
    that reinterprets the pointer's 4 bytes as float, same codegen.
    env: PAL3_DISABLE_654_BARE_THIS=1."""
    if not code:
        return code
    if os.environ.get('PAL3_DISABLE_654_BARE_THIS') == '1':
        return code
    return _RE_BARE_THIS_FLOAT.sub('_pal3_coerce_f32(this)', code)


def _fix_et_assign(code):
    """Drop assignments to read-only `_ETn` pseudo-registers.

    `_ETn` are `#define _ETn 0` placeholders (include/pal3/ida_defs.h).
    Volatile global annotations can make Hex-Rays render an x87 load as
    `_ET1 = g_fPi;`; the actual instruction is already in the following
    inline-asm block, so this pseudo-assignment is dead and invalid C++.
    """
    return re.sub(r'^[ \t]*_ET\d+\s*=\s*[^;\n]+;[ \t]*(?://[^\n]*)?\n?', '', code, flags=re.M)


# Hex-Rays propagates `volatile` from annotated globals onto its own
# compiler-temporary locals.  In the current corpus these are always the exact
# scalar shape `  volatile int vN; // eax|ecx|edx` (15 functions, 54 lines).
# Do NOT broaden this to arbitrary local declarations: `volatile` on pointees,
# arrays, function pointers, local struct members, or storage-class variants is
# semantic, not an artifact.
_VOLATILE_LOCAL_DECL = re.compile(
    r'^  volatile int (v\d+);[ \t]*(?://[ \t]*(?:eax|ecx|edx))?$'
)


def _fix_volatile_locals(code):
    """Remove the Hex-Rays temporary-local `volatile` artifact only.

    Volatile *global* annotations remain the source of truth for preserving
    loads.  Only the observed scalar temporary declaration
    `  volatile int vN; // eax|ecx|edx` is rewritten to `  int vN; ...`; all
    other declarations (pointers, arrays, function pointers, struct members,
    storage classes, params, signatures) are left untouched.
    """
    out = []
    for line in code.split('\n'):
        m = _VOLATILE_LOCAL_DECL.match(line)
        if m:
            line = '  int ' + line[len('  volatile int '):]
        out.append(line)
    return '\n'.join(out)


_SINGLE_USE_FLOAT_DECL = re.compile(
    r'^  float (v\d+);[ \t]*(?://[ \t]*(?:et\d+|e[a-z]{2}))?$'
)
_SINGLE_USE_FLOAT_RHS = r'[A-Za-z_]\w*'


def _strip_code_literals(line):
    """Strip // comments and string/char literals for brace/token scanning."""
    out = []
    i = 0
    quote = None
    while i < len(line):
        c = line[i]
        if quote:
            if c == '\\':
                i += 2
                continue
            if c == quote:
                quote = None
            i += 1
            continue
        if c in ('"', "'"):
            quote = c
            i += 1
            continue
        if c == '/' and i + 1 < len(line) and line[i + 1] == '/':
            break
        out.append(c)
        i += 1
    return ''.join(out)


def _global_annotation_types():
    try:
        g = _annotation_view().load_annotation_json('globals.json')
    except Exception:
        return {}
    out = {}
    if isinstance(g, dict):
        for ent in g.values():
            if isinstance(ent, dict):
                name = ent.get('name')
                typ = ent.get('type')
                if isinstance(name, str) and isinstance(typ, str):
                    out[name] = typ
    return out


def _replace_code_token(line, tok, repl):
    """Replace the first token in the code portion, leaving strings/comments."""
    out = []
    i = 0
    quote = None
    replaced = False
    while i < len(line):
        c = line[i]
        if quote:
            out.append(c)
            if c == '\\':
                if i + 1 < len(line):
                    out.append(line[i + 1])
                    i += 2
                    continue
            elif c == quote:
                quote = None
            i += 1
            continue
        if c in ('"', "'"):
            quote = c
            out.append(c)
            i += 1
            continue
        if c == '/' and i + 1 < len(line) and line[i + 1] == '/':
            out.append(line[i:])
            break
        if not replaced:
            m = tok.match(line, i)
            if m:
                out.append(repl)
                i = m.end()
                replaced = True
                continue
        out.append(c)
        i += 1
    return ''.join(out), replaced


def _fix_single_use_float_local(code, global_types=None):
    """Inline a Hex-Rays single-use float temporary of a bare global lvalue.

    Narrow artifact shape:
      float vN;             (optional `// etN` or `// eax/ecx/edx` register comment)
      ...
      vN = <bare global>;   (the global must be float, not double/pointer/array)
      <next substantive line uses vN exactly once, no & / assignment>

    The local must occur exactly three times in its enclosing function
    (declaration, assignment LHS, one use).  The declaration may be in an
    enclosing block, but assignment and use must be at the same depth and
    adjacent (the use is the next substantive line after the assignment).
    The RHS must be an annotated `const` or `volatile` float global; mutable,
    double/pointer/array globals, member/subscript RHS, multiple uses,
    cross-function text, address-taking, and complex RHS are skipped.
    """
    if global_types is None:
        global_types = _global_annotation_types()
    lines = code.split('\n')
    stripped = [_strip_code_literals(line) for line in lines]
    depth_before = []
    depth_after = []
    depth = 0
    for s in stripped:
        depth_before.append(depth)
        depth += s.count('{') - s.count('}')
        depth_after.append(depth)
    skip = set()
    for i, line in enumerate(lines):
        m = _SINGLE_USE_FLOAT_DECL.match(line)
        if not m or depth_before[i] <= 0:
            continue
        var = m.group(1)
        tok = re.compile(r'\b' + re.escape(var) + r'\b')
        assign = re.compile(
            r'^\s+' + re.escape(var) + r' = (' + _SINGLE_USE_FLOAT_RHS + r');$'
        )
        j = i + 1
        assign_idx = None
        while j < len(lines):
            if stripped[j].strip():
                if tok.search(stripped[j]):
                    am = assign.match(lines[j])
                    if am:
                        assign_idx = j
                    break
            j += 1
        if assign_idx is None:
            continue
        k = assign_idx + 1
        while k < len(lines) and not stripped[k].strip():
            k += 1
        if k >= len(lines):
            continue
        if len(tok.findall(stripped[k])) != 1:
            continue
        use_line = lines[k]
        if re.search(r'&\s*' + re.escape(var) + r'\b', use_line):
            continue
        if re.search(r'\b' + re.escape(var) + r'\s*=', use_line):
            continue
        # Locate the enclosing function by brace depth; require exactly one
        # declaration/assignment/use in that whole function.
        start = None
        for x in range(i, -1, -1):
            if depth_before[x] == 0 and '{' in stripped[x] and depth_after[x] > 0:
                start = x
                break
        if start is None:
            continue
        end = None
        for x in range(start + 1, len(lines)):
            if depth_after[x] == 0:
                end = x
                break
        if end is None:
            continue
        if sum(len(tok.findall(stripped[x])) for x in range(start, end + 1)) != 3:
            continue
        if not (depth_before[i] <= depth_before[assign_idx] == depth_before[k]):
            continue
        if min(depth_before[i:k + 1]) < depth_before[i]:
            continue
        rhs = assign.match(lines[assign_idx]).group(1)
        if tok.search(rhs):
            continue
        typ = global_types.get(rhs)
        if not typ or '[' in typ or '*' in typ:
            continue
        if not re.search(r'\bfloat\b', typ) or re.search(r'\bdouble\b', typ):
            continue
        if 'const' not in typ and 'volatile' not in typ:
            continue
        new_use, replaced = _replace_code_token(use_line, tok, rhs)
        if not replaced:
            continue
        lines[k] = new_use
        skip.add(i)
        skip.add(assign_idx)
    return '\n'.join(line for idx, line in enumerate(lines) if idx not in skip)


def _fix_this_index_int(code, cls_name):
    """Generic `int v = this[N];` -> byte-offset load using the real class size.

    Hex-Rays renders a DWORD load at `this + N*sizeof(Cls)` as `this[N]` when
    the class layout is incomplete; assigning that object-typed element to an
    `int` local is not valid C++.  This is generic pointer arithmetic, not a
    class-specific rewrite: the class name comes from the function context.
    """
    if not cls_name:
        return code
    masked = _mask_noncode(code)
    names = set(re.findall(r'\bint\s+(\w+)\s*;', masked))
    if not names:
        return code
    # Reject ambiguous/shadowed names: require exactly one declaration of the
    # local (any type) so a nested shadow cannot be rewritten as the outer int.
    safe = set()
    control = {'if', 'while', 'for', 'switch', 'return', 'sizeof', 'case'}
    for name in names:
        pat = re.compile(
            r'\b([A-Za-z_]\w*)\s*(?:\*\s*)*%s\s*(?:\[[^\]]*\])*\s*(?:;|=|,|\))'
            r'|\(\s*\*\s*%s\s*\)' % (re.escape(name), re.escape(name)))
        decls = [m for m in pat.finditer(masked)
                 if (m.group(1) is None or m.group(1) not in control)]
        if len(decls) == 1:
            safe.add(name)
    if not safe:
        return code
    out = []
    last = 0
    for m in re.finditer(r'\b(\w+) = this\[(\d+)\];', masked):
        name, idx = m.group(1), m.group(2)
        if name not in safe:
            continue
        out.append(code[last:m.start()])
        out.append('%s = *(int *)((char *)this + %s * sizeof(%s));' % (name, idx, cls_name))
        last = m.end()
    out.append(code[last:])
    return ''.join(out)


def _fix_virtual_pmf_dispatch(code, cls_name=None):
    """Rewrite this-call virtual dispatch spilled as cdecl function pointers.

    Hex-Rays emits virtual calls through function pointers whose first parameter
    is the class pointer and whose explicit first argument is this, e.g.
    (*(void (**)(CUtil *, int))(*(_DWORD *)this + 24))((CUtil *)(this), x).
    The binary uses a thiscall indirect call (ecx=this). Emit the equivalent
    member-function-pointer call on this so VC6 generates ecx=this and drops the
    stack push of this. Restrict to explicit casts of this or a simple
    identifier (local/global/member) to the receiver class, and classes whose
    annotated bases give a 4-byte PMF (none or single non-virtual base;
    multiple inheritance has an 8-byte representation whose adjustment word
    must not be read from the next vtable slot). The enclosing function may be
    a free function; cls_name is retained for API compatibility only.
    """
    def _pmf_4byte(name, seen):
        if name in seen:
            return False
        seen.add(name)
        try:
            info = _annotation_view().struct_by_class(name)
        except Exception:
            return False
        if not isinstance(info, dict):
            return False
        bases = info.get('bases')
        if bases is None:
            return True
        if not isinstance(bases, list):
            return False
        if len(bases) > 1:
            return False
        if not bases:
            return True
        b = bases[0]
        if not isinstance(b, dict):
            return False
        if b.get('virtual') or b.get('is_virtual') or b.get('virtual_base'):
            return False
        off = b.get('offset', 0)
        if off not in (0, None):
            return False
        bn = b.get('name')
        if not bn:
            return False
        return _pmf_4byte(bn, seen)
    def _m0_name_for(name):
        try:
            info = _annotation_view().struct_by_class(name)
        except Exception:
            info = None
        members = info.get('known_members') if isinstance(info, dict) else None
        m0 = members.get('0x0') if isinstance(members, dict) else None
        return m0.get('name') if isinstance(m0, dict) else None
    pat = re.compile(
        r'\(\*\((?P<ret>\w+)\s*\(\*\*\)\((?P<params>[^)]*)\)\)'
        r'\((?P<expr>[^;]+?)\)\)\((?P<args>[^;]+)\);')
    def split_args(text, templates):
        out, start, depth, angle = [], 0, 0, 0
        i, n = 0, len(text)
        quote = None
        while i < n:
            ch = text[i]
            if quote is not None:
                if ch == '\\':
                    i += 2
                    continue
                if ch == quote:
                    quote = None
                i += 1
                continue
            if ch == '/' and i + 1 < n and text[i + 1] == '/':
                j = text.find('\n', i + 2)
                i = n if j < 0 else j + 1
                continue
            if ch == '/' and i + 1 < n and text[i + 1] == '*':
                j = text.find('*/', i + 2)
                i = n if j < 0 else j + 2
                continue
            if ch in ('"', "'"):
                quote = ch
            elif ch in '([{':
                depth += 1
            elif ch in ')]}':
                depth -= 1
            elif templates and ch == '<':
                angle += 1
            elif templates and ch == '>' and angle > 0:
                angle -= 1
            elif ch == ',' and depth == 0 and (not templates or angle == 0):
                out.append(text[start:i].strip())
                start = i + 1
            i += 1
        out.append(text[start:].strip())
        return out
    masked = _mask_noncode(code)
    matches = list(pat.finditer(masked))
    if not matches:
        return code
    for m in reversed(matches):
        params_src = code[m.start('params'):m.end('params')]
        expr_src = code[m.start('expr'):m.end('expr')]
        args_src = code[m.start('args'):m.end('args')]
        # Do not rewrite across comments/string literals in structural fields.
        if any(tok in expr_src for tok in ('//', '/*', '"', "'")):
            continue
        if any(tok in params_src for tok in ('//', '/*', '"', "'")):
            continue
        params = split_args(params_src, True)
        args = split_args(args_src, False)
        if not params or not args:
            continue
        mm = re.match(r'(?:(?:struct|class)\s+)?([A-Za-z_]\w*)\s*\*$', params[0].strip())
        if not mm:
            continue
        cls = mm.group(1)
        # Receiver must be an explicit cast of this or a simple local
        # identifier to cls, e.g. `(CScreenMode *)(m_pScreenMode)`.  The
        # PMF representation depends on the receiver class, not on the
        # enclosing function's class.
        recv_m = re.match(
            r'^\(\s*([A-Za-z_]\w*)\s*\*\s*\)\s*\(\s*(this|[A-Za-z_]\w*)\s*\)$',
            args[0].strip())
        if not recv_m or recv_m.group(1) != cls:
            continue
        recv = recv_m.group(2)
        if not _pmf_4byte(cls, set()):
            continue
        m0_name = _m0_name_for(cls)
        rest_params = ', '.join(params[1:])
        rest_args = ', '.join(args[1:])
        ret = m.group('ret')
        expr = expr_src.strip()
        # Vtable slot expressions use the same receiver:
        # `*(...)recv + N` (vptr placeholder) or `recv-><offset0 member> + N`.
        # Require the receiver token in the expression to reject arbitrary
        # cdecl callbacks and unrelated function pointers.
        if not re.search(r'\b%s\b' % re.escape(recv), expr):
            continue
        if not re.match(r'^\*\(.*\)[^+;]*\+\s*\d+$', expr):
            if not (m0_name and re.match(
                    r'^%s\s*->\s*%s\s*\+\s*\d+$' % (re.escape(recv), re.escape(str(m0_name))), expr)):
                continue
        replacement = ('(((%s *)(%s))->*(*(%s (%s::**)(%s))(%s)))(%s);'
                       % (cls, recv, ret, cls, rest_params, expr, rest_args))
        code = code[:m.start()] + replacement + code[m.end():]
    return code

def _paren_is_cast(expr, close_idx):
    """Return True if the parenthesized token ending at close_idx is a cast."""
    depth = 0
    i = close_idx
    while i >= 0:
        if expr[i] == ')':
            depth += 1
        elif expr[i] == '(':
            depth -= 1
            if depth == 0:
                inner = expr[i + 1:close_idx].strip()
                return bool(inner) and (inner.endswith('*') or inner.endswith('&'))
        i -= 1
    return False

_CMP_OP_RE = re.compile(r'(?:^|\s)(?:==|!=|<=|>=|<|>)(?:\s|$)')
_BOOL_RET_RE = re.compile(r'^bool(?=\s|$)')

def _fix_bool_cmp_return(code, sig):
    """Rewrite a bool function's final `return <comparison>;` to if-return.

    VC6 emits branchy `test/jcc` for the original source shape `if (cond)
    return 1; return 0;`; Hex-Rays folds it to `return cond;` and MSVC then
    emits `setcc` instead. Only the final top-level return statement of a
    `bool`-returning function whose expression is a comparison (no &&/||) is
    rewritten; comments/strings are masked and other returns are untouched.
    """
    if not sig:
        return code
    ret = sig.split('(', 1)[0].strip()
    if not _BOOL_RET_RE.match(ret) or '*' in ret or '&' in ret:
        return code
    masked = _mask_noncode(code)
    pat = re.compile(r'(?m)^(?P<indent>[ \t]*)(?P<stmt>return\s+(?P<expr>[^;]+);)\s*\}\s*$', re.S)
    m = pat.search(masked)
    if not m:
        return code
    # ensure final return is at function top level (brace depth 1)
    depth = 0
    for ch in masked[:m.start('stmt')]:
        if ch == '{':
            depth += 1
        elif ch == '}':
            depth -= 1
    if depth != 1:
        return code
    stmt_src = code[m.start('stmt'):m.end('stmt')]
    if any(tok in stmt_src for tok in ('//', '/*', '"', "'")):
        return code
    expr_src = code[m.start('expr'):m.end('expr')]
    expr = expr_src.strip()
    if ('&&' in expr or '||' in expr or '%' in expr or '?' in expr
            or '<<' in expr or '>>' in expr or '|' in expr
            or '^' in expr or '~' in expr or not _CMP_OP_RE.search(expr)):
        return code
    # Reject binary bitwise &, but allow unary address-of (&x, &obj.field).
    # Heuristic: an ampersand preceded by an operand token is binary.
    for i, ch in enumerate(expr):
        if ch == '&':
            j = i - 1
            while j >= 0 and expr[j].isspace():
                j -= 1
            if j >= 0 and expr[j] in ')]':
                # `(Type *)&g_pGDB` is address-of after a cast, not binary &.
                if expr[j] == ')' and _paren_is_cast(expr, j):
                    continue
                return code
            if j >= 0 and expr[j].isalnum():
                return code
    # skip a return controlled by an unbraced if/else/loop statement
    pre = masked[:m.start('stmt')].rstrip()
    if pre.endswith(')'):
        depth = 0
        i = len(pre) - 1
        while i >= 0:
            if pre[i] == ')':
                depth += 1
            elif pre[i] == '(':
                depth -= 1
                if depth == 0:
                    break
            i -= 1
        before = pre[:i].rstrip() if i >= 0 else ''
        if re.search(r'\b(?:if|for|while|switch)\s*$', before):
            return code
    elif pre.endswith('else'):
        return code
    replacement = 'if (%s) return 1; return 0;' % expr
    return code[:m.start('stmt')] + replacement + code[m.end('stmt'):]

def _fix_static_vfptr_addr(code, cls_name):
    """Replace `&this-><offset0 vfptr placeholder>` with `this`.

    emit_headers F59 staticizes an offset-0 former vptr member for classes whose
    annotation carries vtables, so the compiler supplies the implicit vptr at +0.
    Hex-Rays still renders virtual dispatch as `*(_DWORD *)&this->member + N`;
    taking the address of the now-static member would point at static storage,
    not the object's vptr.  Replace only that address-of form for the class's
    own offset-0 member; comments/strings are masked out.
    """
    if not cls_name:
        return code
    try:
        info = _annotation_view().struct_by_class(cls_name)
    except Exception:
        return code
    if not isinstance(info, dict) or not info.get('vtables'):
        return code
    members = info.get('known_members') or {}
    m0 = members.get('0x0') if isinstance(members, dict) else None
    if not isinstance(m0, dict):
        return code
    name = m0.get('name')
    if not name or '[' in str(name) or '[' in str(m0.get('type', '')):
        return code
    n = re.escape(str(name))
    pats = [
        re.compile(r'&\s*this\s*->\s*' + n + r'\b(?!\s*\[)'),
        re.compile(r'&\s*\(\s*this\s*->\s*' + n + r'\s*\)(?!\s*\[)'),
    ]
    masked = _mask_noncode(code)
    matches = []
    for pat in pats:
        matches.extend(pat.finditer(masked))
    if not matches:
        return code
    matches.sort(key=lambda m: m.start(), reverse=True)
    for m in matches:
        code = code[:m.start()] + 'this' + code[m.end():]
    return code


def run(code, ctx):
    import os as _os429
    code = _run_inner(code, ctx)
    code = _fix_561_buckets(code)
    code = _fix_568_enum_incr(code)
    code = _fix_568_deref_array_elem(code)
    if os.environ.get('PAL3_DISABLE_571_DEDUPDECL') != '1':
        code = _dedupe_local_decls(code)
    code = _fix_568_ptr_store_to_char(code)
    code = _fix_561_dword_member_addr(code)
    if _os429.environ.get('PAL3_DISABLE_637_FAILUNITS') != '1':
        code = _fix_637_asm_operand_decls(code)
        code = _fix_637_member_zero_subscript(code)
    if _os429.environ.get('PAL3_DISABLE_429_FNPTR') != '1':
        code = _fix_typed_fnptr_args(code)
    if _os429.environ.get('PAL3_DISABLE_433_PTRINT') != '1':
        code = _fix_raw_newline_in_strings(code)
        code = _fix_c2440_ulong_slots(code)
        code = _fix_c2440_ptr_from_int(code)
        code = _fix_ptr_int_compare_families(code)
    code = _fix_c2664_named_calls(code)
    code = _fix_typed_fnptr_calls(code)
    import os as _os494
    if _os494.environ.get('PAL3_DISABLE_494_FAM') != '1':
        code = _fix_c494_addr_of_ptr_cast(code)
        code = _fix_c494_voidpp_assign(code)
    if _os429.environ.get('PAL3_DISABLE_436_C2440') != '1':
        code = _fix_c2440_ptr_to_ulong(code)
        code = _fix_c2440_numeric_to_ptr(code)
        code = _fix_c2440_fnptr_name_cast(code)
        code = _fix_c2440_deref_to_ptr(code)
        code = _fix_c2440_cast_float_lvalue_ptr(code)
        code = _fix_c2440_int_cast_before_ptr(code)
        code = _fix_c2440_fnptr_pmf_address(code)
    code = _fix_531_explicit_this_calls(code, ctx=ctx)
    # [539] re-enable 531 batch (round2): measured below
    code = _fix_c2440_batch531(code)
    if _os429.environ.get('PAL3_DISABLE_441_BITCAST') != '1':
        code = _fix_c2440_fnptr_member(code)
        code = _fix_c2440_scalar_from_ptr(code)
        code = _fix_c2440_ptr_recast(code)
        code = _fix_c2440_charptr_elem(code)
    import os as _os455
    if _os455.environ.get('PAL3_DISABLE_455_NOARG') != '1':
        code = _fix_c2059_noarg_call(code)
    import os as _os511
    if _os511.environ.get('PAL3_DISABLE_511_EARLYRET') != '1':
        code = _fix_early_return_inversion(code)
    import os as _os546
    if _os546.environ.get('PAL3_DISABLE_546_MFP') != '1':
        code = _fix_c2440_mfp_void_cast(code)
    code = _fix_581_overload_and_fnptr(code, ctx)
    code = _fix_linkimp_refget_addr(code)
    code = fix_gb_light_type_qualified(code)
    code = _fix_639_cleanup(code)
    code = _fix_641_cleanup(code)
    code = fix_pseudo_type_alias_casts(code)
    code = fix_bare_this_float_bitcast(code)
    code = _fix_et_assign(code)
    code = _fix_volatile_locals(code)
    code = _fix_single_use_float_local(code)
    code = _fix_static_vfptr_addr(code, ctx.cls_name)
    code = _fix_virtual_pmf_dispatch(code, ctx.cls_name)
    # [sret-thiscall] 必须在 639/641 之后再看最终形（&gbVec3D::operator- 由 639 补上，
    # 且 thiscall 标记可能到本阶段末尾才被剥离）。
    code = _fix_bool_cmp_return(code, ctx.sig)
    code = _fix_sret_this_pmf_calls(code)
    return code


# ===== [batch-link-imp] gbGfxManager reference-return getters =====
# Binary ABI: original PAL3.exe imports and gbengine.dll exports
#   ?GetWorldMatrix@gbGfxManager@@QAEABUgbMatrix4@@XZ
#   ?GetViewMatrix@gbGfxManager@@QAEABUgbMatrix4@@XZ   (const gbMatrix4& return)
# Decomp renders `qmemcpy(v89, (((gbGfxManager *)gfxMgr))->gbGfxManager::GetWorldMatrix(), n)`
# and the header now returns const gbMatrix4& (the real ABI). Passing that reference to
# memcpy's const void* needs the address-of; MSVC6 reference return is pointer-in-eax, so
# `&f()` emits exactly the same call/register sequence as before.
_RE_LINKIMP_REFGET_MEMCPY = re.compile(
    r'(?P<head>\bq?memcpy\s*\([^;]*?,\s*)'
    r'(?P<expr>[^,;]*?gbGfxManager\s*::\s*Get(?:World|View)Matrix\s*\(\s*\))'
    r'(?P<tail>\s*,)')


def _fix_linkimp_refget_addr(code):
    """Take the address of gbGfxManager ref-return getters used as qmemcpy/memcpy source.
    Wraps the whole postfix expression: `&(obj->gbGfxManager::GetWorldMatrix())`.
    Idempotent: skips an expression that already starts with `&`."""
    def repl(m):
        expr = m.group('expr')
        if expr.lstrip().startswith('&'):
            return m.group(0)
        return m.group('head') + '&(' + expr + ')' + m.group('tail')
    return _RE_LINKIMP_REFGET_MEMCPY.sub(repl, code)


def _fix_581_overload_and_fnptr(code, ctx=None):
    """Rewrite overloaded PMF occurrences using caller annotation sites.

    `pmf_call_sites` lives on the caller method annotation
    (`methods[addr].pmf_call_sites`: ordered `{site_va,target,kind}` entries).
    The target method annotation supplies the concrete PMF signature.  This
    replaces the former per-function `_PASS_CMD_SITE_TABLE`/`_PASS_CMD_SIGNATURES`
    while keeping fail-closed behavior: unknown ambiguous targets or count
    mismatches raise instead of guessing an overload.
    """
    import re as _re
    protected, restores = _protect_cpp_noncode(code)
    occ = list(_PMF_OVERLOAD_OCC_RE.finditer(protected))
    cls = getattr(ctx, 'cls_name', None) if ctx is not None else None
    meth = getattr(ctx, 'method_name', None) if ctx is not None else None
    if occ and (not cls or not meth):
        # Free functions/global initializers have no caller annotation.  Only
        # ambiguous overloads are an error; unique targets are handled by the
        # normal PMF conversion.
        if any(_pmf_is_overloaded(m.group('qual')) for m in occ):
            raise ValueError('overloaded PMF occurrence without caller annotation')
        occ = []
    if occ:
        av = _annotation_view()
        raw_sites = av.method_call_sites(cls, meth, store=store)
        if not raw_sites:
            # Only fail if an actually ambiguous occurrence is present; unique
            # safe targets are left to normal PMF conversion.
            for m in occ:
                if _pmf_is_overloaded(m.group('qual')):
                    raise ValueError('overloaded PMF occurrence has no pmf_call_sites: %s::%s' % (cls, meth))
            raw_sites = []
        sites = []
        for ent in raw_sites:
            if not isinstance(ent, dict):
                raise ValueError('bad pmf_call_sites entry for %s::%s' % (cls, meth))
            info = _pmf_target_info_by_addr(ent.get('target'))
            if info is None:
                raise ValueError('pmf_call_sites target not uniquely annotated: %r (%s::%s)'
                                 % (ent.get('target'), cls, meth))
            tcls, tname, tent = info
            qual = '%s::%s' % (tcls, tname)
            if not _pmf_is_overloaded(qual) or not _pmf_target_safe(qual, allow_overload=True, ctx=ctx):
                raise ValueError('pmf_call_sites target not a safe overload: %s (%s::%s)' % (qual, cls, meth))
            sites.append((qual, tcls, tname, tent))
        by_qual = {}
        for qual, tcls, tname, tent in sites:
            by_qual.setdefault(qual, []).append((tcls, tname, tent))
        used = {q: 0 for q in by_qual}
        repls = []
        for m in occ:
            q = m.group('qual')
            if not _pmf_is_overloaded(q):
                continue
            entries = by_qual.get(q)
            if not entries:
                raise ValueError('ambiguous PMF %s has no annotation site (%s::%s)' % (q, cls, meth))
            idx = used[q]
            if idx >= len(entries):
                raise ValueError('PMF site count mismatch for %s in %s::%s' % (q, cls, meth))
            tcls, tname, tent = entries[idx]
            used[q] = idx + 1
            sig = _pmf_signature_from_entry(tcls, tname, tent)
            if not sig:
                raise ValueError('PMF target %s has no usable sig_model' % q)
            repl = '_PmfToInt((%s)&%s::%s)' % (sig, tcls, tname)
            repls.append((m.start(), m.end(), repl))
        for q, n in used.items():
            if n != len(by_qual[q]):
                raise ValueError('unused pmf_call_sites for %s in %s::%s (used %d/%d)'
                                 % (q, cls, meth, n, len(by_qual[q])))
        for start, end, repl in reversed(repls):
            protected = protected[:start] + repl + protected[end:]
    code = _restore_cpp_noncode(protected, restores)
    decls = dict(_re.findall(r'(?m)^\s*(?:void|int|char|unsigned long|float|double|BOOL|bool)\s*\(\s*(?:__thiscall\s+)?\*\*?\s*(v\d+)\s*\)\s*\(([^)]*)\)\s*;', code))
    for var, params in decls.items():
        m = _re.search(r'\b'+_re.escape(var)+r'\s*=\s*\(([^;\n]*?\(\s*\*\*?\s*\)\s*\(([^)]*)\))\s*\)\s*\(unsigned long\)', code)
        if not m or m.group(2).strip()==params.strip():
            continue
        old = _re.search(r'(?m)^(\s*(?:void|int|char|unsigned long|float|double|BOOL|bool)\s*\(\s*(?:__thiscall\s+)?\*\*?\s*'+_re.escape(var)+r'\s*\)\s*\()[^)]*(\)\s*;)', code)
        if old:
            code = code[:old.start()] + old.group(1) + m.group(2) + old.group(2) + code[old.end():]
    return code


# ===== [#546] C2440 生成器侧：成员函数指针→cdecl 中转 / void 调用 cast =====
import re as _re546
_RE546_MFP_CAST = _re546.compile(
    r'(\(\s*[A-Za-z_][\w\s\*]*\(\s*\*\s*\)\s*\([^)]*\)\s*\))\s*((?:[A-Za-z_]\w*::)+[A-Za-z_]\w*)\b')
# 数组元素/ _DWORD 槽 ← char*/指针成员：显式整型中转（16 条里同形的两站）
_RE546_ARR_PSZ = _re546.compile(r'^(\s*)(\w+\[\d+\] = )(psz\w+);')
_RE546_DWORD_PMEMBER = _re546.compile(
    r'(\*\(\s*_DWORD\s*\*\s*\)\s*\([^)]*\)\s*=\s*)(this->\w+\[[^\]]*\]\.\w+\.m_p\w+)\s*([;)])')

# [sret-thiscall] _PmfToInt 把成员函数指针换成函数指针后再按 cdecl 调用，会把
# thiscall 的 ECX=this + hidden sret(stack) 变成两个显式栈参数，直接违背原版 ABI。
# 只对已由 objdump/Hex-Rays 双证的两处 sret-thiscall 成员调用做精确修正：
#   gbOBBox::GetCenter@0x27c00 (this=ECX, sret=ret4 stack)
#   gbVec3D::operator-@0x2010 (this=ECX, sret=ret4 stack)
# 其他 _PmfToInt 调用保持原样（fail-closed，避免宽泛改写误伤）。
_RE_SRET_GETCENTER_CALL = _re546.compile(
    r'(?ms)^([ \t]*)\*\(gbVec3D \*\)(\w+)\s*=\s*\*\(\(gbVec3D \*\(\*\)\([^)]*\)\)'
    r'_PmfToInt\(gbOBBox::GetCenter\)\)\(\s*(\w+),\s*\(gbOBBox \*\)&(\w+)\)\s*;')
_RE_SRET_OPERATOR_MINUS_CALL = _re546.compile(
    r'(?ms)^([ \t]*)(\w+)\s*=\s*\(\(gbVec3D \*\(\*\)\([^)]*\)\)'
    r'_PmfToInt\(&gbVec3D::operator-\)\)\(\s*\(gbVec3D \*\)([^,\n]+),'
    r'\s*\(\(gbVec3D \*\)&(\w+)\)\)\s*;')


def _fix_sret_this_pmf_calls(code):
    """把两处 thiscall+sret 成员调用的 cdecl 函数指针改写还原为成员直调。"""
    code = _RE_SRET_GETCENTER_CALL.sub(
        lambda m: '%s*(gbVec3D *)%s = ((gbOBBox *)%s)->gbOBBox::GetCenter();'
        % (m.group(1), m.group(2), m.group(3)), code)
    code = _RE_SRET_OPERATOR_MINUS_CALL.sub(
        lambda m: ('%s%s = (gbVec3D *)&%s;\n'
                   '%s*(gbVec3D *)&%s = ((gbVec3D *)(%s))->gbVec3D::operator-();')
        % (m.group(1), m.group(2), m.group(4),
           m.group(1), m.group(4), m.group(3)), code)
    return code


def _fix_c2440_mfp_void_cast(code):
    """成员函数指针不能直接 cast 成 cdecl 函数指针（C2440），先经 unsigned long。
    原 546 的 void 调用 comma 子规则已退役（见 CHANGE_LOG / audit §19）：
    `(T)(unsigned long)(BinkClose(...))` 不再改写为 `(T)(BinkClose(...), 0)`；
    活跃 BinkClose 实例由 441 的 int 返回型函数指针调用处理。
    2026-12-21 复核：PMF/数组 psz/_DWORD pmember 三条仍有活跃命中
    （2/1/1），分别修复 C2440/C2664，保留原行为。"""
    code = _RE546_MFP_CAST.sub(
        lambda m: '%s_PmfToInt(%s)' % (m.group(1), m.group(2)), code)
    out = []
    for ln in code.split('\n'):
        m = _RE546_ARR_PSZ.match(ln)
        if m:
            ln = '%s%s(unsigned long)%s;' % (m.group(1), m.group(2), m.group(3))
        out.append(ln)
    code = '\n'.join(out)
    code = _RE546_DWORD_PMEMBER.sub(
        lambda m: '%s(unsigned long)(%s)%s' % (m.group(1), m.group(2), m.group(3)), code)
    code = _fix_sret_this_pmf_calls(code)
    return code

def _fix_561_buckets(code):
    """C2109/C2297/C2675 family generic fixes (batch #561)."""
    if os.environ.get('PAL3_DISABLE_561_BUCKETS') == '1':
        return code
    weak = os.environ.get('PAL3_DISABLE_561_WEAK') != '1'
    enum_inc = os.environ.get('PAL3_ENABLE_561_ENUM') == '1'
    lines = code.split('\n')
    decls = {}
    for ln in lines:
        m = re.match(r'\s*(?:(?:unsigned|signed|const|struct|class)\s+)*([A-Za-z_]\w*)\s*\*\s*([A-Za-z_]\w*)\s*[;=,]', ln)
        if m:
            decls[m.group(2)] = ('ptr', None)
    for ln in lines:
        m = re.match(r'\s*(?:(?:unsigned|signed|const)\s+)*([A-Za-z_]\w*)\s+([A-Za-z_]\w*)\s*;\s*(?://.*)?$', ln)
        if m and decls.get(m.group(2)) is None:
            decls[m.group(2)] = ('val', m.group(1))
    enum_names = set()
    try:
        import json as _json
        with open(_annotation_path('enums.json'), encoding='utf-8') as f:
            enum_names = set(_json.load(f).keys())
    except Exception:
        enum_names = set()
    out = []
    _r1_vars = set()
    for ln in lines:
        m = re.match(r'^(\s*)([A-Za-z_]\w*)\s*=\s*this\[(\d+)\];\s*$', ln)
        if weak and m and re.search(r'\*\(_DWORD \*\)&this\[%s\]' % m.group(3), code):
            ln = '%s%s = *(_DWORD *)&this[%s];' % (m.group(1), m.group(2), m.group(3))
            _r1_vars.add(m.group(2))
        # Hex-Rays renders a dead register-spill write to the `this` pointer as
        # `LOBYTE(this)=`/`LOWORD(this)=` (never an object store).  Expanding
        # those macros on `*this` creates a real write into the object's first
        # byte(s); binary evidence at all four sites is read-only:
        #   0x4059ee (PAL3::Update, `mov cl,[0xbfda90]; test; je`),
        #   0x406980 (PAL3::GetCommandLineParam, `mov cl,[0xc05f58]`),
        #   0x437903 (PalScript::Op_HaveItem, `mov cx,[eax+4]; push ecx`),
        #   0x4321a0 (PalScriptMgr::Destroy, `mov cl,[esp+0x1c]`).
        # Keep only the RHS expression so any side effect survives; pure reads
        # fold away in the compiler.  The standalone `LOBYTE(this);` pseudo
        # load has no RHS and no observable side effect: leave it untouched
        # (the old branch emitted dangling `LOBYTE(*this) =` syntax).
        # Evidence: ev_0498 (A/resolved).
        m = re.match(
            r'^(\s*)(LOBYTE|LOWORD|HIBYTE|HIWORD)\(this\)\s*=\s*(.*?);\s*(?://.*)?$',
            ln)
        if m:
            rhs = m.group(3).strip()
            if rhs:
                ln = '%s%s;' % (m.group(1), rhs)
            else:
                ln = ''
        m = re.match(r'^(\s*)(\*.*?)\s*\+=\s*([A-Za-z_]\w*);\s*$', ln)
        if m and '_DWORD' in m.group(2) and decls.get(m.group(3), ('', None))[0] == 'ptr':
            ln = '%s%s += (unsigned long)%s;' % (m.group(1), m.group(2), m.group(3))
        m = re.match(r'^(\s*)\+\+([A-Za-z_]\w*);\s*$', ln)
        if enum_inc and m:
            t = decls.get(m.group(2), ('', None))[1]
            if t in enum_names:
                ln = '%s%s = (%s)(%s + 1);' % (m.group(1), m.group(2), t, m.group(2))
        out.append(ln)
    if weak and _r1_vars:
        for i, ln in enumerate(out):
            m = re.match(r'^(\s*)([A-Z]\w*)\s+([A-Za-z_]\w*);(\s*//.*)?$', ln)
            if m and m.group(3) in _r1_vars and not re.search(r'\b%s\s*[.\[>-]' % m.group(3), code):
                out[i] = '%sunsigned long %s;%s' % (m.group(1), m.group(3), m.group(4) or '')
    return '\n'.join(out)
