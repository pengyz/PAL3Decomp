"""C++ file generation stage.

Transforms decomp output through the pipeline and emits .cpp files
organized by class and free functions.
"""
import os
import re
from pathlib import Path

from data import store
from stages.transform import run_transforms, make_context
from stages.collect import collect_functions, get_class_dir, CLASS_DIRS


# [#722] 空体/nullsub「少发符号」机制：IDA 的 nullsub_N 是编译器空折叠体，
# 调用它没有语义作用；但按普通函数发射会生成 `?nullsub_N@@YAXZZ` 引用，
# 链接期必然未解析。这里把调用整体化成「求值实参的逗号表达式」：
# 保留实参求值（副作用），不产生任何调用符号；默认开，env 可回退。
_NULLSUB_CALL_RE = re.compile(
    r'(?:\b[A-Za-z_]\w*\s*(?:->|\.|::)\s*)?\bnullsub(?:_\d+)?\s*\(')
_ATEXIT_NULLSUB_RE = re.compile(r'\batexit\s*\(\s*(?:nullsub(?:_\d+)?)\s*\)')
_NULLSUB_STRIP_ENV = 'PAL3_DISABLE_NULLSUB_STRIP'

def _rewind_receiver(code, arrow_pos):
    """从 `->` 位置向左回退到接收者表达式起点。"""
    k = arrow_pos - 1
    while k >= 0 and code[k] in ' \t':
        k -= 1
    if k < 0:
        return arrow_pos
    if code[k] == ')':
        depth = 0
        while k >= 0:
            if code[k] == ')':
                depth += 1
            elif code[k] == '(':
                depth -= 1
                if depth == 0:
                    return k
            k -= 1
        return arrow_pos
    while k >= 0 and (code[k].isalnum() or code[k] in '_.'):
        k -= 1
    return k + 1




def _split_top_level_args(text):
    """按顶层逗号切实参（括号/字符串感知）。"""
    parts, depth, cur, i, n = [], 0, [], 0, len(text)
    while i < n:
        c = text[i]
        if c in '([{':
            depth += 1
        elif c in ')]}':
            depth -= 1
        if c == ',' and depth == 0:
            parts.append(''.join(cur).strip()); cur = []
        else:
            cur.append(c)
        i += 1
    if ''.join(cur).strip():
        parts.append(''.join(cur).strip())
    return parts


def _strip_nullsub_calls(code):
    """把 nullsub[/_N] 调用替换为「(void)实参…」逗号表达式（#722）。"""
    if not code or os.environ.get(_NULLSUB_STRIP_ENV) == '1':
        return code
    # #724：atexit(nullsub_N) = 注册空处理器，语义 no-op，直接去掉调用符
    code = _ATEXIT_NULLSUB_RE.sub('((void)0)', code)
    out, i = [], 0
    while True:
        m = _NULLSUB_CALL_RE.search(code, i)
        if not m:
            out.append(code[i:]); break
        head = m.group(0)
        _ns_at = head.rfind('nullsub')
        _arrow = max(head.rfind('->', 0, _ns_at), head.rfind('.', 0, _ns_at),
                     head.rfind('::', 0, _ns_at))
        j, depth = m.end(), 1
        while j < len(code) and depth:
            if code[j] == '(':
                depth += 1
            elif code[j] == ')':
                depth -= 1
            j += 1
        _pre_arrow = -1
        if _arrow < 0:
            _k = m.start() - 1
            while _k >= 0 and code[_k] in ' \t\r\n':
                _k -= 1
            if _k >= 1 and code[_k] == '>' and code[_k - 1] == '-':
                _pre_arrow = _k - 1
            elif _k >= 0 and code[_k] == '.':
                _pre_arrow = _k
        _ls = code.rfind('\n', 0, m.start()) + 1
        _prefix = code[_ls:m.start()]
        _is_decl = bool(_prefix.strip()) and re.match(
            r'^[\sA-Za-z_][\w:\s\*&<>,\[\]]*$', _prefix) is not None
        _k = j
        while _k < len(code) and code[_k] in ' \t\r\n':
            _k += 1
        _is_def = _k < len(code) and code[_k] == '{'
        if _is_decl or _is_def:
            out.append(code[i:j]); i = j
            continue
        if _arrow >= 0 or _pre_arrow >= 0:
            _rstart = _rewind_receiver(code, m.start() + _arrow if _arrow >= 0 else _pre_arrow)
            # `recv->Cls::nullsub()`：再吃掉接收者与 `->`
            _q = _rstart - 1
            while _q >= 0 and code[_q] in ' \t\r\n':
                _q -= 1
            if _q >= 1 and code[_q] == '>' and code[_q - 1] == '-':
                # `recv->Cls::nullsub()`：保留 recv 求值，只删 `->Cls::nullsub()`
                out.append(code[i:_q - 1]); out.append(';')
                _repl_done = True
            else:
                _repl_done = False
            if not _repl_done:
                out.append(code[i:_rstart]); out.append('((void)0)')
        else:
            args = _split_top_level_args(code[m.end():j - 1])
            out.append(code[i:m.start()])
            if args:
                out.append('((void)(' + '), (void)('.join(args) + '), (void)0)')
            else:
                out.append('((void)0)')
        i = j
    return ''.join(out)

# nullsub functions that are referenced in code but skipped from codegen.
# These need empty function bodies generated in free_functions.cpp.
_nullsub_stubs = set()


# ---------------------------------------------------------------------------
# [折叠载体自由符号 2026-11-17] MSVC6 禁非静态成员限定名做函数指针表达式
# ---------------------------------------------------------------------------
# 形态: atexit((void ( *)())Cls::Method) ⇒ C2440 "cannot convert from ''"
# （149站/全corpus=CEffObj::DestroyEffect单一形态）。MSVC6语义下原始源码
# 不可能这样写——二进制实际是 push <空函数地址>(如0x401800, 注解"retn空实现",
# CEffObj槽3/4/6/7折叠载体)。原始注册符号被ICF折叠抹名, 不可恢复。
# 重建形态（用户裁决 2026-11-17）: 成员空体(thiscall角色) + 自由别名空体
# (注册角色) → 链接器ICF折叠一址, 与原始机制同构。
# 决策在数据层: data/annotations/fold_carrier_aliases.json 声明别名+证据链
# （ROWTABLE 同模式, 管线只机械执行——管线正则推导已退役）。
_ATEXIT_MFP_CAST_RE = re.compile(
    r'\(\s*void\s*\(\s*(?:__\w+\s*)?\*\s*\)\s*\(\s*\)\s*\)'
    r'\s*((?:[A-Za-z_]\w*::)+)([A-Za-z_]\w*)')
_atexit_member_aliases = {}   # bare_name -> qualifier class（声明文件登记项）


def _annotation_method_cc(cls_name, meth_name):
    """注解层方法调用约定查询（None=未知）。data/annotations/structs/Cls.json

    [对抗复核P2-7 2026-11-17] 同名多址（重载/误登记）时不再取首个——
    全部同名条目 cc 一致才返回该值；不一致返回 'AMBIGUOUS'（调用方按非
    thiscall 处理=fail-closed）。
    """
    if not cls_name or not meth_name:
        return None
    import json as _json
    from data import store as _store
    try:
        import annotation_view as _av
    except ImportError:  # pragma: no cover - 包/脚本双入口
        from pipeline.gen import annotation_view as _av
    fp = _av.struct_path(cls_name, project_root=_store.project_root)
    try:
        d = _json.load(open(fp, encoding='utf-8'))
    except Exception:
        return None
    _ccs = set()
    for m in (d.get('methods') or {}).values():
        if (m.get('name') or '') != meth_name:
            continue
        sm = m.get('sig_model') or {}
        if sm.get('cc'):
            _ccs.add(sm['cc'])
        else:
            # [sig退役迁移 2026-11-17] signature已清除——cc缺失时无文本兜底,
            # cc未知=不添加(与旧行为等价: 旧文本无thiscall/__cdecl也不添加)
            pass
    if len(_ccs) == 1:
        return _ccs.pop()
    if len(_ccs) > 1:
        return 'AMBIGUOUS'
    return None


def _load_fold_carrier_aliases():
    """读折叠载体自由符号声明（数据层决策）+ 机械校验（防漂移）。

    决策: data/annotations/fold_carrier_aliases.json（ROWTABLE 同模式：
    声明+证据链在数据层，管线只机械执行——2026-11-17 用户裁决：
    管线正则推导=决策越层，退役）。
    fail-loud（ROWTABLE CG-023 教训：静默缺省=149站退回C2440且无信号）。
    校验: 声明的 (qualifier, name) 必须在注解层是 thiscall 成员——
    类改名/方法除名后别名失绑在此显形，不静默带病运行。
    返回 {bare_name: qualifier_cls}。
    """
    import json as _json
    from pathlib import Path as _Path
    from data import store as _store
    try:
        import annotation_view as _av
    except ImportError:  # pragma: no cover - 包/脚本双入口
        from pipeline.gen import annotation_view as _av
    _atexit_member_aliases.clear()   # 进程内多次codegen的状态确定性
    _p = _Path(_av.annotation_json_path('fold_carrier_aliases.json',
                                       project_root=_store.project_root))
    if not _p.exists():
        raise RuntimeError(
            'emit_cpp: fold_carrier_aliases.json 缺失 (%s)。折叠载体别名是'
            '声明式输入契约——静默缺失会让折叠载体站点退回C2440。重建该文件'
            '（条目须带证据链）而非继续。' % _p)
    try:
        _data = _json.load(open(_p, encoding='utf-8'))
    except ValueError as _e:
        raise RuntimeError('emit_cpp: fold_carrier_aliases.json 解析失败: %s' % _e)
    _out = {}
    for _e in (_data.get('aliases') or []):
        _name, _qual = _e.get('name'), _e.get('qualifier')
        if not (_name and _qual and _e.get('addr')):
            raise RuntimeError('fold_carrier_aliases: 条目缺name/qualifier/addr: %r' % _e)
        if not _e.get('evidence'):
            raise RuntimeError('fold_carrier_aliases: %s 缺 evidence（决策必须留证据链）' % _name)
        if _name in _out:
            raise RuntimeError('fold_carrier_aliases: 重名条目 %s' % _name)
        _cc = _annotation_method_cc(_qual, _name)
        if _cc != 'thiscall':
            raise RuntimeError(
                'fold_carrier_aliases: %s.%s 校验失败(注解cc=%r≠thiscall)'
                '——声明漂移(类/方法已改名或除名?)，先修声明再跑' % (_qual, _name, _cc))
        # [对抗复核P2-6 2026-11-17] addr必须与注解methods键对得上——
        #   addr此前纯文书, 写错不loud, 污染证据链可查性
        import json as _json2
        _ann2 = _json2.load(open(_av.struct_path(_qual, project_root=_store.project_root),
                                 encoding='utf-8'))
        _addr_norm = _e['addr'].lower()
        if _addr_norm not in {str(k).lower() for k in (_ann2.get('methods') or {})}:
            raise RuntimeError(
                'fold_carrier_aliases: %s.%s addr=%s 不在注解methods键中——'
                '地址与注解脱钩, 证据链断裂, 先修声明' % (_qual, _name, _e['addr']))
        _out[_name] = _qual
    # 声明通道: free_func_sigs → free_functions.h 自动覆盖（既有通道，零新状态）。
    # [声明碰撞守卫] 同名已有**异形**声明(注解T27/decomp来源) ⇒ 头声明与别名定义
    # 签名失配(C2556/C2371)。同形=幂等复跑, 直接复用; 异形=fail-loud人工裁定。
    for _name in _out:
        _my_decl = 'void __cdecl %s(void)' % _name
        _ex = _store.free_func_sigs.get(_name)
        if _ex is not None and _ex != _my_decl:
            raise RuntimeError(
                'fold_carrier_aliases: %s 已有异形声明(%r ≠ %r)——头声明与'
                '别名定义将失配。裁定同一符号后统一声明' % (_name, _ex, _my_decl))
        if _ex is None:
            _store.free_func_sigs[_name] = _my_decl
    _atexit_member_aliases.update(_out)
    return _out


def _atexit_member_ref_rewrite(code):
    """体级重写: (void(*)())Cls::M → ::M（仅声明文件登记的 类+名 对）。

    :: 前缀强制全局域——派生类成员函数内裸名会命中继承成员
    （类域优先于全局域），成员类型无函数指针转换 ⇒ C2664 'void (void)'
    （CEffCylinder ×57 实证 2026-11-17）。
    [精度 2026-11-17] 限定前缀必须与声明项一致（qualifier+name 对）——
    只查裸名会把未登记类的同名成员一并误重写（COther::DestroyEffect
    反例自查 2026-11-17）。IDB 名址1:1 ⇒ 凡渲染声明项限定名即引用其址。
    """
    if not _atexit_member_aliases:
        return code
    def _sub(m):
        _q = m.group(1).rstrip(':').rsplit('::', 1)[-1]
        return '::' + m.group(2) if _atexit_member_aliases.get(m.group(2)) == _q else m.group(0)
    return _ATEXIT_MFP_CAST_RE.sub(_sub, code)


# ---------------------------------------------------------------------------
# 无 this 的编译器桩（等价变换：R1 thunk 尾跳）
# ---------------------------------------------------------------------------
# 二进制实证（2026-10-09）：
#   0x509090: e9 0b 00 00 00   jmp  0x5090a0   (5B) + 11 NOP 对齐
#   0x5090a0: a1 88 ff 56 00   mov  eax,ds:0x56ff88 ... 纯全局读写，**全程不读 ecx**
#   0x532a30: fld ds:0x5708ac / fadd st,st / fstp ds:0x17b02e8 / ret  同样不读 ecx
# Hex-Rays 按 ABI（jmp 不改 ecx）把 this 塞给目标 ⇒ 生成 `f(this)`；
# 而 emit 原发 `int f(...);`（可变参）⇒ MSVC6 **不能尾调用** ⇒ 编译成
# `51 E8 .. 59 C3`（push ecx/call/pop ecx/ret，8B）而非 `E9 ..`（jmp，5B）
# ⇒ 破 `data/status/_d1_ledger.md` 的「thunk 契约 = jmp->retn」⇒ 真字节回归
# （CCBStageEffect::PreLoadEffGroup @0x509090 L1→partial）。
#
# 修法（等价变换）：目标不读 ecx ⇒ ① 声明发 `void f(void)` 使 MSVC6 可尾调用
#   ② 调用点去掉多余的 this 实参。二者必须同改，缺一即 C2660。
# 判据（窄）：名字形如 `compiler_init_<hex>` / `compiler_global_init_*` /
#   `_todo_<hex>` / `todo_<hex>`。
_NOARG_STUB_RE = re.compile(
    r'^(?:compiler_init_[0-9A-Fa-f]+|compiler_global_init_\w+|_?todo_[0-9A-Fa-f]+)$')


def _is_noarg_stub(name):
    """编译器桩（不读 ecx ⇒ 无参）—— 判据窄，避免误伤真实函数。

    ⚠️ 阻断级护栏（对抗复核实测 2026-10-09）：`_todo_0047E536` 与 `todo_0047E536`
    是**同一桩的两种渲染**（decomp 吃前导下划线，见
    data/status/_attr_cards_20261009/FINDINGS_post_review.md G1），
    但 `free_functions.h:350-351` 按**带下划线**的拼写声明了 **3 个真参数**
    （DllMain 别名桩）。若只按裸名判"无参桩"，会覆盖注解签名 ⇒ C2660
    （实测 `UITitle_YXXX.cpp:400` / `RoleSystem.cpp:9751` 两文件 COMPILE-SKIP；
     A/B 因果明确：HEAD~1 编译出 .obj、HEAD 失败）。
    ⇒ 必须先按**两种拼写**查 `store.free_func_sigs`，命中即非无参桩。
    """
    if not _NOARG_STUB_RE.match(name):
        return False
    _alt = ('_' + name) if not name.startswith('_') else name.lstrip('_')
    try:
        _sigs = store.free_func_sigs
    except Exception:
        _sigs = {}
    return not (name in _sigs or _alt in _sigs)


def strip_noarg_stub_this_args(code):
    """`<stub>(this[, ...])` → `<stub>([, ...])`。等价：目标不读 ecx。"""
    def _repl(m):
        name, args = m.group(1), (m.group(2) or '').strip()
        if not _is_noarg_stub(name):
            return m.group(0)
        parts = [a for a in args.split(',') if a.strip()]
        if not parts or parts[0].strip() != 'this':
            return m.group(0)
        return '%s(%s)' % (name, ', '.join(p.strip() for p in parts[1:]))
    return re.sub(r'\b([A-Za-z_]\w*)\s*\(([^()]*)\)', _repl, code)


def collect_sub_refs(code):
    """Find all sub_XXXXX and named function references needing forward declaration."""
    # _todo_/todo_ after . or -> are FIELD references, not functions — skip them
    refs = set(re.findall(r'(?<![.>])\b(_todo_[0-9A-Fa-f]+|todo_[0-9A-Fa-f]+)\b', code))
    # sub_ after . or -> are method calls, not free functions — skip them
    refs.update(re.findall(r'(?<![.>])\b(sub_[0-9A-Fa-f]+)\b', code))
    # PascalCase game function calls (not preceded by . or -> or ::)
    for m in re.finditer(
        r'(?<![.>:])\b([A-Z][a-zA-Z0-9_]*'
        r'(?:Update|Init|Create|Destroy|Render|Sort|Check|Process|'
        r'SetState|GetState|Reset|Load|Save|Release|Free|Manager|Info|Cleanup))\s*\(',
        code
    ):
        refs.add(m.group(1))
    # Specific patterns: UIObj_XXX, GetXxxManager_N, etc.
    for m in re.finditer(
        r'(?<![.>:])(?<!\w)\b((?:UIObj_\w+|Get\w+Manager(?:_\d+)?|Texture_Info_\w+|GetGfxManager_\d+))\s*\(',
        code
    ):
        refs.add(m.group(1))
    return refs


def collect_undefined_refs(code):
    """Find likely undefined identifiers that need extern/forward decl."""
    refs = set()
    # IDA string constants: aXxxxx and asc_XXXXX (exclude those replaced by literals)
    refs.update(r for r in re.findall(r'\b(a[A-Z]\w{3,})\b', code)
                if r not in store.literals)
    refs.update(r for r in re.findall(r'\b(asc_[0-9A-Fa-f]+)\b', code)
                if r not in store.literals)
    # IDA unnamed globals (only as identifiers, not those replaced by literals)
    refs.update(r for r in re.findall(r'\b(dword_[0-9A-Fa-f]+)\b', code)
                if r not in store.literals)
    refs.update(r for r in re.findall(r'\b(byte_[0-9A-Fa-f]+)\b', code)
                if r not in store.literals)
    refs.update(re.findall(r'\b(word_[0-9A-Fa-f]+)\b', code))
    refs.update(r for r in re.findall(r'\b(flt_[0-9A-Fa-f]+)\b', code)
                if r not in store.literals)
    refs.update(re.findall(r'\b(off_[0-9A-Fa-f]+)\b', code))
    refs.update(re.findall(r'\b(unk_[0-9A-Fa-f]+)\b', code))
    refs.update(re.findall(r'\b(stru_[0-9A-Fa-f]+)\b', code))
    # pTarget: Hex-Rays synthesized local, NOT declared in decomp JSON's local_vars
    refs.update(re.findall(r'\b(pTarget)\b', code))
    # IDA named but unresolved
    refs.update(re.findall(r'\b(nullsub_\d+)\b', code))
    refs.update(re.findall(r'\b(unknown_libname_\d+)\b', code))
    # 【批 11 全撤（2026-09-29 零回归门）】函数形未声明名收集——生产实测 C2668 +79
    # （`int name(...)` 幻影声明与 free_functions.h 真声明成歧义重载）+C2199/C2059
    # 族 31 真新增。**声明面合成与 free_functions/globals/macros 互连过深**——
    # 三轮 review 全过但生产即爆（review 静态面≠生产实效面第三次实证）。
    # DllMain C2065 挂账【2026-10-06 方案复核翻案订正】：旧叙事"Hex-Rays 别名缓存"是错的——
    # `return DllMain(...)` 的渲染名属于 0x47E536/0x5329BE **另一函数**（jz 尾跳桩
    # `mov eax,1; retn 0xC`）——原名 _DllMain@12_* 无权威源（PAL3 字节串/PDB/FLIRT 三处
    # 零命中）。已按 E 案改名 _todo_+实参形收编（functions.json）。
    return refs


_undeclared_off_globals = set()


# [batch-link-imp] external SDK functions declared in ida_defs.h / SDK headers;
# never emit a game-side `int Name(...);` forward decl for these.
_SDK_DECLARED_FUNCS = frozenset(('DirectInput8Create',))


def generate_forward_decls(all_code):
    """Generate minimal forward declarations: only what this file actually references."""
    lines = []
    subs = collect_sub_refs(all_code)
    # Detect functions passed to atexit (need void __cdecl(void) signature)
    atexit_funcs = set(re.findall(r'atexit\(\s*(\w+)\s*\)', all_code))

    # free_functions.h is included when free_func_sigs is non-empty,
    # so skip per-file forward declarations for functions already declared there.
    _skip_free_funcs = bool(store.free_func_sigs)

    if subs:
        lines.append("// Forward declarations for unnamed functions")
        for s in sorted(subs):
            if _skip_free_funcs and s in store.free_func_sigs:
                continue
            # [batch-link-imp] Functions already declared by the SDK/ida_defs.h are
            # not game functions: emitting `int DirectInput8Create(...);` here used
            # to capture the call site and produce C++ `?DirectInput8Create@@YAHZZ`
            # instead of the stdcall import `_DirectInput8Create@20` (see
            # tools/vc6/Include/dinput.h:2685 + ida_defs.h pointer-form declare).
            if s in _SDK_DECLARED_FUNCS:
                continue
            # [#476] PascalCase 启发式会把**类名**当函数名（类名后缀命中
            # Update/Save/Cleanup/... 词表，如 UITitle_ArcSave）→ 发出
            # `int UITitle_ArcSave(...);`。类名当函数名会让 MSVC6 后续
            # 同类名用法解析失败（C2227/C2653/C2059 级联，实证 6 条）。
            # 只发真正的自由函数：类/结构体/别名名一律跳过。
            if not os.environ.get('PAL3_DISABLE_476_FWDCLS'):
                if s in store.game_classes or s in store.struct_members:
                    continue
                if s in getattr(store, 'struct_base_names', {}):
                    continue
            # Skip if the function has a definition in this file (::sub_XXXX)
            if re.search(r'(?:\w+::)?\b' + re.escape(s) + r'\s*\(', all_code):
                if re.search(r'::' + re.escape(s) + r'\s*\(', all_code):
                    continue
            # Filter out decompiler artifacts: addresses below .text section
            _saddr = None
            _sm = re.match(r'(?:sub|todo|_todo)_([0-9A-Fa-f]+)', s)
            if _sm:
                _saddr = int(_sm.group(1), 16)
            if _saddr is not None and _saddr < 0x401000:
                continue
            # Skip if the function has a definition in this file (::sub_XXXX)
            if re.search(r'(?:\w+::)?\b' + re.escape(s) + r'\s*\(', all_code):
                # Check if there's a definition (:: prefix) not just a declaration
                if re.search(r'::' + re.escape(s) + r'\s*\(', all_code):
                    continue
            if s in atexit_funcs:
                lines.append("void __cdecl %s(void);" % s)
            elif s in store.free_func_sigs:
                lines.append("%s; // from annotations" % store.free_func_sigs[s])
            else:
                if _is_noarg_stub(s):
                    # R1：无 this 编译器桩发 `void f(void)` ⇒ MSVC6 可尾调用成 `jmp`
                    lines.append("void %s(void); // no-arg compiler stub (does not read ecx)" % s)
                else:
                    lines.append("int %s(...);" % s)
        lines.append("")

    # Known free functions referenced in code but not caught by collect_sub_refs
    if not _skip_free_funcs:
        for fname, decl in store.free_func_sigs.items():
            if fname not in subs and re.search(r'\b' + re.escape(fname) + r'\s*\(', all_code):
                if fname not in store.declared_globals:
                    subs.add(fname)
                    lines.append("%s; // from annotations" % decl)
    if lines and lines[-1] != '':
        lines.append("")

    undef = collect_undefined_refs(all_code)
    undef -= store.declared_globals

    _seen_addrs = {}
    for _u in list(undef):
        if _u.startswith('unknown_libname'):
            undef.discard(_u)
            continue
        _ua = store.global_addrs.get(_u)
        if _ua is None:
            _m = re.match(r'(?:dword|byte|word|flt|unk|off|stru)_([0-9a-fA-F]+)', _u)
            if _m:
                _ua = int(_m.group(1), 16)
        if _ua is not None:
            # [#652] .data starts at 0x580000 but .rdata starts at 0x56a000.
            # `&off_56B794` (LineupUI message-ID table end, rdata) used to be
            # discarded by this threshold and left undeclared in fresh decomp
            # (C2065); main IDB inlined the same bytes as a string literal so
            # only fresh hit it.  Keep off_ table-start refs inside .rdata;
            # other sub-0x580000 addresses remain decompiler artifacts.
            if _ua < 0x580000 and not (_u.startswith('off_') and _ua >= 0x56a000):
                undef.discard(_u)
                continue
            if _ua >= 0x1897000:
                undef.discard(_u)
                continue
            if _ua in (0x01010101, 0x00FFFFFF, 0x01234567):
                undef.discard(_u)
                continue
            for _base, _end, _, _ in store.struct_instances:
                if _base < _ua < _end:
                    undef.discard(_u)
                    break
        if _u in undef:
            if _ua and any(ga == _ua for gn, ga in store.skip_globals.items()):
                undef.discard(_u)
                continue
            if _u in store.skip_globals:
                undef.discard(_u)
                continue
            if _u in store.globals_map:
                undef.discard(_u)
                continue
        if _ua is not None:
            for _base, _end, _, _ in store.struct_instances:
                if _base < _ua < _end:
                    undef.discard(_u)
                    break

    # Detect off_ variables used as arrays
    off_as_array = set()
    for u in undef:
        if u.startswith('off_'):
            if re.search(r'\b' + re.escape(u) + r'\s*\[', all_code) or \
               re.search(r'&' + re.escape(u) + r'\s*\)\s*\[', all_code) or \
               re.search(r'&' + re.escape(u) + r'\s*\)\s*[<>]', all_code):
                off_as_array.add(u)

    # Collect nullsub references for stub body generation in free_functions.cpp
    # Keep them in undef so per-file forward declarations are still emitted.
    for u in list(undef):
        if u.startswith('nullsub_') and u in store.skip_funcs:
            _nullsub_stubs.add(u)

    if undef:
        # 2026-09-27：extern 块里的自定义类类型（如 RoleCameraCtrl）在该 TU
        # 可能无定义 ⇒ extern 不完整类型前置声明（合法且足以链接）。
        # 复核：3 cpp 的 C2146/C2373 即缺此声明。
        _class_type_externs = []
        for u in sorted(undef):
            gt = store.global_types.get(u, '')
            # W3 修 2（复核 695bcbb4，2026-09-28）：**全大写形态=typedef 惯例**
            # （LPCSTR/HWND/HANDLE 族，windows.h 已定义）⇒ 不得发 class 前向声明——
            # 曾把 LPCSTR 当类前向 ⇒ 与 typedef 冲突 = C2040 'class LPCSTR' 族根因。
            if gt and re.match(r'^[A-Z]\w+$', gt) and gt not in ('int', 'float', 'char') \
                    and not gt.isupper():
                _class_type_externs.append((u, gt))
        if _class_type_externs:
            seen_t = set()
            # [C2371修 2026-11-17] POD typedef型排除(对抗复核P2-5, 现库无命中,
            #   latent防漂移)——typedef已在ida_types.h链全域可见
            # [P3b 2026-11-24] POD 扫描退役——别名表唯一通道(语义等价迁移)
            from stages.emit_headers import _scalar_alias_names as _alias_g
            _pod_gset = _alias_g()
            for _u, _t in _class_type_externs:
                if _t in seen_t or _t in _pod_gset:
                    continue
                seen_t.add(_t)
                lines.append('class %s;' % _t)
            lines.append('')
        lines.append("// Unnamed globals (extern)")
        for u in sorted(undef):
            if u in atexit_funcs:
                lines.append("void __cdecl %s(void);" % u)
                continue
            if u.startswith('nullsub_'):
                lines.append("void __cdecl %s(...);" % u)
                continue
            # Check if annotated in globals.json (non-IDA globals with semantic names)
            if u in store.annotated_globals:
                _ann_name, _ann_type = store.annotated_globals[u]
                lines.append("extern %s %s;" % (_ann_type, _ann_name))
                continue
            if u in store.global_types:
                gt = store.global_types[u]
                arr_m = re.match(r'^(.+?)(\[\d*\])$', gt)
                if arr_m:
                    lines.append("extern %s %s%s;" % (arr_m.group(1), u, arr_m.group(2)))
                else:
                    lines.append("extern %s %s;" % (gt, u))
            elif u.startswith('flt_'):
                if re.search(r'\b' + re.escape(u) + r'\s*\[', all_code):
                    lines.append("extern float %s[];" % u)
                else:
                    lines.append("extern float %s;" % u)
            # W3 类型源统一（复核 695bcbb4 条件②，2026-09-28）：前缀启发回退**必须走
            # emit_headers._prefix_type 同一函数**——此前本块自带 byte_→'char' 而
            # globals.h 侧是 'unsigned char' ⇒ C2371 redefinition×N。同源后即便
            # globals.h 与就地 extern 同名并存也是**相容重复声明**（无错）。
            elif u.startswith('asc_'):
                lines.append("extern char %s[];" % u)
            else:
                from stages.emit_headers import _prefix_type
                if u.startswith('off_'):
                    _undeclared_off_globals.add(u)      # 保留原状态记账
                _pt = _prefix_type(u) or 'int'
                _is_arr = bool(re.search(r'\b' + re.escape(u) + r'\s*\[', all_code)) \
                    or _pt.endswith('[]')
                _base = _pt[:-2].strip() if _pt.endswith('[]') else _pt
                if _is_arr:
                    lines.append("extern %s %s[];" % (_base, u))
                else:
                    lines.append("extern %s %s;" % (_pt, u))
        lines.append("")

    return '\n'.join(lines)


def _detect_needed_includes(cls_name, methods):
    from stages.emit_headers import get_type_registry
    _reg_gb = get_type_registry()   # [S5] gb 前缀残余→registry 域判定(本函数作用域)
    """Auto-detect additional #include headers needed from code content."""
    header_dir = store.header_dir
    all_code_preview = '\n'.join(m['code'] for m in methods)
    needed_classes = set()

    def _header_exists(name):
        """Check if a class header exists, searching subdirectories."""
        _sub = get_class_dir(name)
        if _sub:
            return (header_dir / _sub / ("%s.h" % name)).exists()
        return (header_dir / ("%s.h" % name)).exists()

    # ClassName:: static calls
    for match in re.finditer(r'\b([A-Z]\w+)::', all_code_preview):
        c = match.group(1)
        if c != cls_name and _header_exists(c):
            needed_classes.add(c)

    # (ClassName *) casts -- accessing members requires full definition
    for match in re.finditer(r'\((\w+)\s*\*+\s*\)', all_code_preview):
        c = match.group(1)
        if c != cls_name and _header_exists(c):
            needed_classes.add(c)

    # Any word matching a known header file name in the code
    known_headers = {f.stem for f in header_dir.rglob("*.h")}
    for match in re.finditer(r'\b([A-Za-z_]\w+)\b', all_code_preview):
        c = match.group(1)
        if c != cls_name and c in known_headers and c not in needed_classes:
            needed_classes.add(c)

    # 2026-09-20 修复（用户指派，A 项）：**函数调用结果的解引用**同样需要完整定义。
    # 形态：`fn(...)->` / `fn()->` / `fn(...)[` —— 即"调用后立即成员访问/取下标"。
    # 返回类型是**已知类**时，必须 include 该类的头；否则生成 `X->member` 而只有前向声明
    # ⇒ `C2027 use of undefined type` + `C2227 left of '->m' must point to class`。
    #
    # 根因案例：`UIAnimateCtrlEX.cpp` 的 `(Role *)&UISceneUpdate()->m_roles[50]`
    # —— 需要完整定义的是 **Scene**，但 `Scene` 在代码里**不出现字面量**，
    # 故原有 4 条启发式（`X::` / `(X *)` / 类名字面量 / globals.h 前向声明）全部漏掉它。
    #
    # 性能：先用**子串**预筛（绝大多数函数名不会出现在本单元），再做正则 ⇒ 每单元只跑几条。
    _sigs = {}
    for _src in (getattr(store, 'free_func_sigs', None) or {},
                 getattr(store, 'method_sigs', None) or {}):
        try:
            _sigs.update(_src)
        except Exception:
            pass
    _DEREF_AFTER_CALL = r'\b%s\s*\([^;\n]{0,240}?\)\s*(?:->|\.|\[)'
    for _fn, _sig in _sigs.items():
        if not _fn or _fn == cls_name or _fn not in all_code_preview:
            continue
        if not re.search(_DEREF_AFTER_CALL % re.escape(_fn), all_code_preview):
            continue
        _rm = re.match(r'\s*(?:struct\s+|class\s+|enum\s+|union\s+)?([A-Za-z_]\w*)\s*(\**)',
                       str(_sig))
        if not _rm:
            continue
        _rt = _rm.group(1)
        if _rt and _rt != cls_name and _rt in known_headers:
            needed_classes.add(_rt)

    # Resolve indirect dependencies: check EACH header we're about to include
    # for forward-declared types. If a type is forward-declared in a header
    # we include AND that type name appears in the code, include its header too.
    # This handles the case where a->b->c needs c.h but only b is directly included.
    fwd_types = set()
    all_included = needed_classes | {cls_name}
    # Also scan globals.h for forward-declared types (included by all .cpp files)
    # AND for extern variable declarations (var name → type mapping)
    _globals_h = header_dir / "globals.h"
    if _globals_h.exists():
        with open(_globals_h, 'r', encoding='utf-8', errors='replace') as _gh:
            _extern_map = {}  # var_name → type_name
            for _hl in _gh:
                # Scan forward declarations: class X;
                _fwd = re.match(r'^\s*class\s+(\w+)\s*;\s*', _hl)
                if _fwd:
                    _t = _fwd.group(1)
                    if _t in known_headers and not _reg_gb.is_gbengine(_t):
                        # Check: exact class name, g_p+Name, or g_+Name in code
                        _in_code = _t in all_code_preview
                        _in_code = _in_code or ('g_p' + _t in all_code_preview)
                        _in_code = _in_code or ('g_' + _t in all_code_preview)
                        # Also check for common shortened prefixes: g_pCBSystem → CCBSystem
                        if _t.startswith('CCB') and 'g_pCB' + _t[3:] in all_code_preview:
                            _in_code = True
                        if _in_code:
                            all_included.add(_t)
                            needed_classes.add(_t)
                # Scan extern declarations: extern Type var_name;
                _ext = re.match(r'^\s*extern\s+(?:(?:class|struct)\s+)?(\w+)\s+(\w+)\s*;', _hl)
                if _ext:
                    _ext_type = _ext.group(1)
                    _ext_var = _ext.group(2)
                    if _ext_type in known_headers and not _reg_gb.is_gbengine(_ext_type):
                        _extern_map[_ext_var] = _ext_type
            # Check if any extern variable is used in the code with member access
            for _var, _typ in _extern_map.items():
                if _typ not in all_included and _var in all_code_preview:
                    all_included.add(_typ)
                    needed_classes.add(_typ)
    # Also add headers included by the class's own header
    _cls_sub = get_class_dir(cls_name)
    cls_hpath = (header_dir / _cls_sub / ("%s.h" % cls_name)) if _cls_sub else (header_dir / ("%s.h" % cls_name))
    if cls_hpath.exists():
        with open(cls_hpath, 'r', encoding='utf-8', errors='replace') as hf:
            for hline in hf:
                inc_m = re.match(r'#include\s+"([^"]*)"', hline)
                if inc_m:
                    inc_stem = inc_m.group(1).split('/')[-1].replace('.h', '')
                    if inc_stem in known_headers:
                        all_included.add(inc_stem)
    # One-level BFS: scan headers we're including for forward-declared types
    for inc_cls in list(all_included):
        _inc_sub = get_class_dir(inc_cls)
        hpath = (header_dir / _inc_sub / ("%s.h" % inc_cls)) if _inc_sub else (header_dir / ("%s.h" % inc_cls))
        if not hpath.exists():
            continue
        with open(hpath, 'r', encoding='utf-8', errors='replace') as hf:
            for hline in hf:
                fwd_m = re.match(r'^\s*class\s+(\w+)\s*;\s*(?://.*)?$', hline)
                if fwd_m:
                    fwd_type = fwd_m.group(1)
                    if fwd_type in known_headers and fwd_type not in all_included \
                            and not _reg_gb.is_gbengine(fwd_type):
                        # Check if the type is used: exact name, member access, or field type
                        _used = fwd_type in all_code_preview
                        # Check if any struct member type matches (e.g., ObjectCamera as field type)
                        if not _used:
                            for _sn, _sm in store.struct_members.items():
                                for _so, (_sfn, _sft) in _sm.items():
                                    if fwd_type in _sft and _sfn in all_code_preview:
                                        _used = True
                                        break
                                if _used:
                                    break
                        if _used:
                            fwd_types.add(fwd_type)
                            all_included.add(fwd_type)
    needed_classes |= fwd_types

    return needed_classes


# ---------------------------------------------------------------------------
# memfnptr ABI 槽赋值修复（P0.5 · T9 · 2026-10-12）
# ---------------------------------------------------------------------------
# 病灶层三问（实测定位）：
#   1. 病灶在 codegen：stage1_structural._find_cc_nodes 递归剥调用约定（本意只剥
#      定义头），把体内 `int (__thiscall **v13)(CEffect *, int)` 的 __thiscall
#      一并剥掉 ⇒ 槽视图坍为 __cdecl fnptr ⇒ `*v13 = CEffect::SetParam` 报 C2440。
#   2. 消费者：MSVC6 编译 .cpp 时读该槽类型（局部声明/类型转换表达式）。
#   3. C2440 只给两端类型，缺「RHS 是 __thiscall 非静态成员函数」这一事实。
# 二进制证据（A 级，objdump CEffCylinder::ProcInitTask @0x4c49e3 附近）：
#   `mov DWORD PTR [esi],edx`（edx=0x4CA400=CEffect::SetParam）后隔 3 条指令才
#   `mov DWORD PTR [esi+0x4],eax` ⇒ 槽是 4 字节裸指针、+4 是独立语句（非 PMF 拷贝）。
# MSVC6 实测（probe_compile 探针，2026-10-12）：
#   `typedef int (__thiscall *FP)(Cls*,int)` ⇒ C4234 非法；PMF↔fnptr 任何 cast 全
#   C2440；**sizeof(成员函数指针)==4**（单继承紧凑形）⇒ 用 PMF 视图存槽与二进制
#   的 4 字节单存一致；`*p = Cls::M`（裸名）与 `p[i]=0` 合法、`(PMF)整数` 非法
#   ⇒ 只能逐赋值点改 LHS 视图，不能整体改声明（整数槽 `v13[2]=(T)2` 会炸）。
# 修法（等价变换，仅动「RHS=__thiscall 成员函数」的赋值行）：
#   `*v13 = CEffect::SetParam;`
#     → `*(int (CEffect::**)(int))v13 = CEffect::SetParam;`        # LHS=*ptr 形
#   `v8 = CCBStage::UpdateTaskNormals;`
#     → `*(int (CCBStage::**)(int))&(v8) = CCBStage::UpdateTaskNormals;`  # LHS=变量形
#   PMF 形参表 = 方法签名去 this 形参；method_sigs 缺项时回退同体局部声明的
#   fnptr 元素型（错误文本 `void (__thiscall gbVFileSystem::*)…` 证明其为非静态成员）。
#   其余语句零改动 ⇒ 字节面不变。
# 实测（2026-10-12，probe 当场读 vs 前态 census）：C2440 389→335 · C2248 75→31
#   （_Tidy 访问面 hack 连带解掉 m_ParamHandle 等私有访问族）· 总错误 1720→1643 ·
#   S2 绿 101/209→106/209（CEffCylinder/CEffMeteor/CEffSParticle/CEffAction/
#   PalScriptIdleObj 五单元归零）· free_functions C1003 最大行号 5193→5205 后移。
#   已知漏网 2 形（非槽赋值，见任务报告）：逗号表达式内赋值 `v8 = Cls::M,` 与
#   实参位置整型 cast `f((unsigned int)Cls::M, …)`。
_TYPE_KEYWORDS = {
    'int', 'char', 'float', 'double', 'void', 'long', 'short', 'bool',
    'unsigned', 'signed', 'const', 'struct', 'class', 'enum', 'union',
    '__int64', '__int32', '__int16', '__int8', 'wchar_t',
    'BYTE', 'WORD', 'DWORD', 'UINT', 'BOOL', 'HANDLE', 'HWND', 'LPVOID',
}


def _strip_param_names(params):
    """形参表 → 纯类型表（去尾部形参名；类型关键字结尾不动）。"""
    out = []
    for p in [x.strip() for x in params.split(',')]:
        if not p:
            continue
        m = re.match(r'^(.*\S)\s+([A-Za-z_]\w*)$', p)
        if m and re.match(r'^_\d+$', m.group(2)):
            out.append(m.group(1))
            continue
        if m and m.group(2) not in _TYPE_KEYWORDS:
            out.append(m.group(1))
        else:
            out.append(re.sub(r'\*+\s*[A-Za-z_]\w*$',
                              lambda mm: '*' * mm.group(0).count('*'), p))
    return ', '.join(out)


def _memberfn_pmf_type(cls, method, body=None, lhs_var=None):
    """cls::method（__thiscall 非静态成员）⇒ 成员函数指针类型串；定不出返回 None。"""
    sig = store.method_sigs.get('%s::%s' % (cls, method))
    if sig:
        if '__thiscall' not in sig:
            return None                      # static/cdecl 成员：现状可编译，不动
        m = re.match(r'^\s*(.+?)\s*__thiscall\s*\((.*)\)\s*$', sig)
        if m:
            ret = m.group(1).strip()
            plist = [x.strip() for x in m.group(2).split(',') if x.strip()]
            if plist and re.match(r'^[\w:]+\s*\*+\s*(this|_this)$', plist[0]):
                plist = plist[1:]
            return '%s (%s::*)(%s)' % (ret, cls,
                                       _strip_param_names(', '.join(plist)))
        return None
    if body and lhs_var:
        # 回退：同体局部声明的 fnptr 元素型（首参=对象指针 ⇒ 非静态成员）
        dm = re.search(r'^\s*([\w:<>,\s\*&]+?)\s*\(\s*\*+\s*' + re.escape(lhs_var) +
                       r'\s*\)\s*\(([^;]*?)\)\s*;', body, re.M)
        if dm:
            ret = dm.group(1).strip()
            plist = [x.strip() for x in dm.group(2).split(',') if x.strip()]
            pcls = None
            if plist:
                fm = re.match(r'^([\w:]+)\s*\*+', plist[0])
                if fm:
                    pcls = fm.group(1)
                    plist = plist[1:]
            if pcls:
                return '%s (%s::*)(%s)' % (ret, pcls,
                                           _strip_param_names(', '.join(plist)))
    return None


_MEMBERFN_ASSIGN_RE = re.compile(
    r'^(\s*)(\*?\s*[\w\[\]\.()>&\-]+?)\s*=\s*'
    r'((?:[A-Za-z_]\w*::)+[A-Za-z_~]\w*)\s*([;,])', re.M)
# [T14/T9-F-memfnptr] 实参整型 cast 形：`(uint)Cls::M` —— MSVC6 拒绝 PMF↔整型
# 直接 cast（C2440，T9 探针实测）⇒ 等价改写为 pmf_to_u32(Cls::M)（union 位拷贝，
# 单继承 PMF=4 字节纯地址 ⇒ 出参=原地址入参，字节不变；helper 在
# include/pal3/ida_defs.h，全生成单元经该头可见）。仅 __thiscall 成员触发
# （_memberfn_pmf_type 三段判据守卫，静态成员不动）。
_MEMBERFN_INTCAST_RE = re.compile(
    r'\(\s*(?:unsigned\s+int|unsigned|DWORD|int)\s*\)\s*'
    r'((?:[A-Za-z_]\w*::)+[A-Za-z_~]\w*)')


def rewrite_memberfn_slot_assignments(body):
    """RHS=__thiscall 成员函数的槽赋值 ⇒ LHS 视图 cast 成员函数指针指针。"""
    def _repl(m):
        indent, lhs, rhs, term = (m.group(1), m.group(2).strip(),
                                  m.group(3), m.group(4))
        if '::**' in lhs or '[' in lhs:
            return m.group(0)
        # 指针到成员函数指针的声明形（`*(int (Cls::**)(...))&v4[34]`）与数组
        # 下标槽（v13[2]）都不是「变量槽」，按 `&(var)` 重建会把下标挤进类型
        # （#312 回归：`int34`）。原样放行。
        if '::**' in lhs or '[' in lhs:
            return m.group(0)
        cls, method = rhs.rsplit('::', 1)
        lhs_var = None
        if lhs.startswith('*'):
            lhs_var = re.sub(r'\[.*', '', lhs[1:]).strip()
        pmf = _memberfn_pmf_type(cls, method, body=body, lhs_var=lhs_var)
        if not pmf:
            return m.group(0)               # 定不出类型 ⇒ 不动（禁止猜测）
        pmf_ptr = pmf.replace('::*)(', '::**)(')
        if lhs.startswith('*'):
            target = '*(%s)%s' % (pmf_ptr, lhs[1:].strip())
        else:
            target = '*(%s)&(%s)' % (pmf_ptr, lhs)
        if re.search(r'\b(?:int|char|unsigned\s+long|void|bool|DWORD)\s+\d+\s*\)', target) or re.search(r'\*\s*\d+\s*\)', target):
            return m.group(0)
        return '%s%s = %s%s' % (indent, target, rhs, term)

    def _repl_cast(m):
        rhs = m.group(1)
        cls, method = rhs.rsplit('::', 1)
        pmf = _memberfn_pmf_type(cls, method, body=body)
        if not pmf:
            return m.group(0)               # 静态/未名 ⇒ 不动
        # 显式 PMF cast 前缀：MSVC6 模板推导对裸成员名（PMF 常量）会退化为
        # fn 形（实测 C2664 'int (int)'→'int (__thiscall *)(int)'）⇒ 显式定型。
        return 'pmf_to_u32((%s)%s)' % (pmf, rhs)

    body = _MEMBERFN_ASSIGN_RE.sub(_repl, body)
    return _MEMBERFN_INTCAST_RE.sub(_repl_cast, body)


# [T9] std::string::_Tidy 是 MSVC6 STL 私有成员（C2248）。二进制里是裸 call
# （等价性要求保留调用本体）⇒ 只能开访问面：本单元先 include <string> 再恢复
# private。纯编译面变换，字节零变化；不丢失任何类型信息。
_STRING_PRIVATE_HACK = (
    '// [T9] std::string::_Tidy private-access workaround (compile-surface only)\n'
    '#define private public\n'
    '#include <string>\n'
    '#undef private\n\n')


_LVAR_OV_WARNED = set()


def _adapt_float_lvar_assignments(code, var):
    """[ev_0435] float lvar 赋值行的 `(double)` 精度适配。

    annotation `lvars` 声明某个局部为标量 `float` 时，Hex-Rays 发射的赋值右值
    可能仍保留 `(double)` 提升（如 `v7 = (double)nIndex;`）。原二进制若是 x87
    单精度生命期，该提升会多出 cvt/double 运算。本函数只在该变量的赋值行把
    `(double)` 改为 `(float)`；使用点不动，指针/非精确 float 类型不进入。
    """
    pat = re.compile(r'(?m)^(\s*)' + re.escape(var) + r'\s*=\s*(.*)$')

    def _repl(m):
        return m.group(1) + var + ' = ' + m.group(2).replace('(double)', '(float)')

    return pat.sub(_repl, code)


# [ev_0457] x87 单精度左值赋值：Hex-Rays 把 float 目标上的运算打印成 double
# （`(double)x ... - 1.0`），MSVC6 会发射 m64 常量 / double 运算，而原体是
# m32 常量（d8/da）与单精度存储（fstps）。仅当赋值左侧显式为 `(float *)`
# 左值且语句含 `(double)` 或十进制常量时，才把 RHS 的 `(double)` 改
# `(float)`、十进制常量补 `f`；不改比较式、不改 int 常量、不改目标表达式。
_FLOAT_LITERAL_RE = re.compile(
    r'(?<![\w.])(?:(?:\d+\.\d*|\d*\.\d+)(?:[eE][+-]?\d+)?|\d+[eE][+-]?\d+)'
    r'(?![fFlL\w])')
_FLOAT_LVALUE_ASSIGN_RE = re.compile(
    r'(?ms)^([ \t]*\*[^\n;]*\(float \*\)[^\n;]*?)(?<![=!<>])=(?!=)[ \t]*(.*?);')


def _adapt_float_lvalue_assignments(code):
    if not code or '(double)' not in code and '.' not in code:
        return code

    def _repl(m):
        rhs = m.group(2)
        new_rhs = rhs.replace('(double)', '(float)')
        new_rhs = _FLOAT_LITERAL_RE.sub(lambda mm: mm.group(0) + 'f', new_rhs)
        stmt = m.group(0)
        rel_start = m.start(2) - m.start(0)
        rel_end = m.end(2) - m.start(0)
        return stmt[:rel_start] + new_rhs + stmt[rel_end:]

    return _FLOAT_LVALUE_ASSIGN_RE.sub(_repl, code)


def _append_varargs_to_method_def(code, cls_name, method_name):
    """[varargs-method-defn 2026-12-20] 方法定义签名末尾补 `...`。

    annotation `methods[addr].sig_model.varargs=true` 时头声明会经
    `_add_varargs` 补 `...`，但 Hex-Rays 的 cpp 定义形不带 `...` ⇒
    C2511（方法重载签名与类内声明不同）。这里只改定义签名（`{` 之前），
    不触碰函数体；调用方按 annotation_view.varargs_index 的 (类,方法名)
    或地址索引判定是否适用。
    """
    if not code or not cls_name or not method_name:
        return code
    sig, brace, body = code.partition('{')
    if '...' in sig:
        return code
    m = re.search(r'\b' + re.escape(cls_name) + r'::' + re.escape(method_name)
                  + r'\s*\(([^()]*)\)', sig)
    if not m:
        return code
    inner = m.group(1).strip()
    inner = '...' if inner in ('', 'void') else inner + ', ...'
    return sig[:m.start(1)] + inner + sig[m.end(1):] + brace + body


def _fix_varargs_arglist(code):
    """[varargs-ArgList 2026-12-20] 把 Hex-Rays 的 varargs 伪局部 `char ArgList;`
    （`// [esp+...] [ebp+0x..] BYREF`，正 ebp 偏移=调用者栈参数区）改写为
    最后一个具名参数之后的首个可变参数地址，并删除该伪局部声明。

    Hex-Rays 常把 cdecl varargs 参数区折成 `char ArgList;` + `&ArgList`，
    MSVC6 会把它编译成 `lea [esp+4]`（当前函数形参区起点），而真实
    va_list 应指向首个可变参数 `&last_param + sizeof(last_param)` ⇒ 现有
    字节少一个栈槽（如 Combat::LogMessage 0x4dfd20：orig `lea [esp+0x14]`
    vs comp `lea [esp+8]`）。
    """
    if not code or '...' not in code.split('{', 1)[0]:
        return code
    sig, brace, body = code.partition('{')
    msig = re.search(r'\(([^()]*)\)\s*$', sig)
    if not msig:
        return code
    inner = msig.group(1).strip()
    if '...' not in inner:
        return code
    # 仅取最后一个具名参数（顶层逗号切分；当前签名形参均无嵌套逗号）
    parts = [p.strip() for p in inner.split(',')]
    named = [p for p in parts if p and p != '...']
    if not named:
        return code
    last = named[-1]
    mname = re.search(r'([A-Za-z_]\w*)\s*(?:\[[^\]]*\])?\s*$', last)
    if not mname:
        return code
    last_param = mname.group(1)
    decl_re = re.compile(
        r'^[ \t]*(?:char|__int8|signed char|unsigned char)[ \t]+ArgList;'
        r'[ \t]*//[^\n]*\[ebp\+0x[0-9A-Fa-f]+\][^\n]*BYREF[ \t]*\n?', re.M)
    mdecl = decl_re.search(body)
    if not mdecl or '&ArgList' not in body:
        return code
    body = decl_re.sub('', body, count=1)
    repl = '((char *)&%s + sizeof(%s))' % (last_param, last_param)
    body = body.replace('&ArgList', repl)
    return sig + brace + body


def _apply_lvar_overrides(code, addr):
    """[L-VAR 2026-11-11] 函数内 lvar 类型覆盖（annotation 层）。

    数据: 函数注解内的 `lvars` 字段（functions.json[addr].lvars /
    structs/<Cls>.json.methods[addr].lvars），形态 {var: "诚实 C 类型"}。
    每条覆盖必须带编译器/使用点证据，禁止猜测填充（annotation_view.lvar_overrides）。

    本函数以声明行为主；唯一的例外是标量 float 覆盖时的赋值精度适配
    （`[ev_0435]`：仅在 `var = ...` 行把 `(double)` 改为 `(float)`，对应 x87
    单精度原体；非赋值使用点不动）。其余 minority-life（另一类型生命期）的
    使用点适配**不在此做**——纯赢覆盖先行（声明改对后全部使用点自洽的），
    带双生命期的变量等 census 逐族取证后再决定适配形态，避免 P-A23 式
    "换血不消错"。
    """
    if not addr:
        return code
    try:
        import annotation_view as _av
        ov = _av.lvar_overrides(addr)
    except Exception as _e:
        key = ('reader', str(_e)[:40])
        if key not in _LVAR_OV_WARNED:
            _LVAR_OV_WARNED.add(key)
            print('[L-VAR] WARN: reader 失效 %s' % str(_e)[:80])
        return code
    if not ov:
        return code
    for var, newtype in ov.items():
        if not isinstance(newtype, str) or not newtype.strip():
            continue
        # [L-VAR fn-ptr 形 2026-11-13] fn-ptr 声明(`RET (__stdcall *var)(params);`)
        # 不匹配下方 `Type *var;` 形——标注型即完整 fn-ptr 文本, 整行替换。
        # 动机: UIRoleSelectDialog v10 = PtInRect —— IDB 诚实渲染 fn-ptr decl
        # 后, 下游变换剥 `__stdcall` ⇒ 与 PtInRect 型失配 C2440(实证×2站)。
        fnpat = re.compile(r'(?m)^(\s*)([^\n]*\([^()]*\*\s*' + re.escape(var) +
                           r'\s*\)\s*\([^;]*\))(\s*;)([^\n]*)$')
        mfn = fnpat.search(code)
        if mfn:
            tail = mfn.group(4) if mfn.group(4).lstrip().startswith('//') else ''
            # fn-ptr 变量声明: 星号必须连同 var 留在括号内
            # `BOOL (__stdcall *)(...)` → `BOOL (__stdcall *v10)(...)`
            # (2026-11-13: 首版产出 `TYPE(...) var;` 非法语法 C2059 实证)
            decl_text = re.sub(r'\*\s*\)', '*' + var + ')', newtype, count=1)
            if decl_text == newtype:  # 标注型非 fn-ptr 空括号形态 → 兜底
                decl_text = newtype + ' *' + var
            code = fnpat.sub(
                lambda mm: mm.group(1) + decl_text + ';' + tail,
                code, count=1)
            continue
        pat = re.compile(r'(?m)^(\s*)([\w ]+\**)\s*' + re.escape(var) + r'\s*;([^\n]*)$')
        m = pat.search(code)
        if not m:
            key = ('nodecl', addr, var)
            if key not in _LVAR_OV_WARNED:
                _LVAR_OV_WARNED.add(key)
                print('[L-VAR] WARN: %s 覆盖 %s 但函数体内无声明行（参数变量？）' % (addr, var))
            continue
        old_decl = m.group(2).strip()
        code = pat.sub(lambda mm: mm.group(1) + newtype + ' ' + var + ';' + mm.group(3),
                       code, count=1)
        if re.fullmatch(r'(?:const\s+)?float', newtype.strip()):
            code = _adapt_float_lvar_assignments(code, var)
    return code


_VOID_RET_CALLS = None
_GBENGINE_DEF_TYPES = None

def _void_ret_calls():
    """[L-VOIDCAST 数据源] 全树 void*-返回函数集合 {(cls_lower_or_empty, name)}。

    从函数注解 signature 直读（decomp 真值），按类限定防裸名撞类。
    """
    global _VOID_RET_CALLS
    if _VOID_RET_CALLS is None:
        s = set()
        try:
            import annotation_view as _av
            for _p, sd in _av.iter_structs(None):
                sd_name = (sd.get('name') or '')
                for _a, m in (sd.get('methods') or {}).items():
                    sig = _av.sm_text(m)  # [sig退役迁移]
                    cn = (m.get('name') or '')
                    if not cn or not sig:
                        continue
                    if sig.startswith('void *') or sig.startswith('void*'):
                        cls = cn.split('::')[0] if '::' in cn else sd_name
                        s.add((cls.lower(), cn.split('::')[-1]))
            fns = _av.load_annotation_json('functions.json') or {}
            for _a, e in fns.items():
                sig = _av.sm_text(e)   # [sig 退役收尾 20261123]
                nm = e.get('name', '')
                if nm and (sig.startswith('void *') or sig.startswith('void*')):
                    s.add(('', nm))
        except Exception as _e:
            print('[L-VOIDCAST] WARN: 数据源失效 %s' % str(_e)[:80])
        _VOID_RET_CALLS = s
    return _VOID_RET_CALLS

_LV_PTR_DECL = re.compile(r'(?m)^\s*([\w ]+\*)\s*([A-Za-z_]\w*)\s*;')
_LV_ASSIGN = re.compile(r'\b([A-Za-z_]\w*)\s*=\s*([^;\n]+);')

def _apply_voidstar_casts(code):
    """[L-VOIDCAST 2026-11-11] void* 返回值显式 cast 律（用户裁决 2026-11-11 认可）。

    根因链（已逐站点枚举 68 处并分类，见 census 复盘）:
      callee 诚实泛型签名（void*，decomp 真值，GetAt/GetSceneObject 等）
      + VC6 禁 void*→T* 隐式下转（C++ 语言律，原源码必有显式 cast）
      + Hex-Rays 位视图剥除冗余 cast ⇒ 生成物炸 C2440。
    callee 注解无法编码 caller cast（重载=捏造、改返回型别=说谎）⇒
    annotation 不可修已证，用户裁决授权本律。

    形式: 赋值语句 `vN = EXPR;` 且 EXPR 含 void*-返回调用 →
          插入 (LHS 声明类型) 显式 C-cast（ptr→ptr 显式 cast 恒合法、位等价）。
    匹配按类限定（Cls::Name 与自由名双形态），防裸名撞类。
    幂等: RHS 已以同型 cast 开头则跳过。
    """
    decls = {}
    for m in _LV_PTR_DECL.finditer(code):
        decls.setdefault(m.group(2), m.group(1).strip())
    if not decls:
        return code
    vset = _void_ret_calls()
    if not vset:
        return code
    repl = []
    for m in _LV_ASSIGN.finditer(code):
        var, rhs = m.group(1), m.group(2)
        T = decls.get(var)
        if not T or '*' not in T or T.strip() == 'void *':
            continue  # void*←void* 本就合法（跳过噪声包装）
        rl = rhs.lstrip()
        if rl.startswith('(') and rl.startswith(T):
            continue  # 已是同型 cast 开头（幂等）
        hit = False
        for cm in re.finditer(r'(?:(\w+)::)?(\w+)\s*\(', rhs):
            cls = (cm.group(1) or '').lower()
            if (cls, cm.group(2)) in vset or (cls and ('', cm.group(2)) in vset):
                hit = True
                break
        if not hit:
            continue
        repl.append((m.start(), m.end(), '%s = (%s)(%s);' % (var, T, rhs)))
    for s_, e_, rep in reversed(repl):
        code = code[:s_] + rep + code[e_:]
    return code


def generate_class_cpp(cls_name, methods):
    """Generate .cpp content for a class."""
    lines = []
    header_dir = store.header_dir

    # 先变换全部方法代码：include 检测必须基于变换后的代码
    # （stage2 OOP 解析会引入 Class::Method 形态的类引用）
    methods.sort(key=lambda m: m['addr'])
    transformed = []
    transformed_methods = []
    # 本输出文件共享的 stub 去重集合（同一签名只发射一次定义，避免 C2084/C2371/C2556）
    _stub_reg = set()
    # [varargs-method-defn 2026-12-20] 方法定义侧 varargs 索引（头声明已由 emit_headers 补 `...`）。
    try:
        from pipeline.gen import annotation_view as _av_vm
    except ImportError:
        import annotation_view as _av_vm
    try:
        _vm_names, _vm_addrs, _vm_cm = _av_vm.varargs_index(store=store)
        _vm_addrs = {str(x).lower() for x in _vm_addrs}
    except Exception:
        _vm_addrs, _vm_cm = set(), set()
    # [declaration_only #212] 唯一数据源=plan 迁移字段；legacy 分支仅同窗口对照
    try:
        _decl_addrs = store.plan.declaration_only_addrs()
    except Exception:
        _decl_addrs = set()
    for m in methods:
        # [declaration_only 尊重 2026-11-15] 体借用垃圾(collect已置空code) → 跳过定义发射,
        # 头声明由 emit_headers 常规产出 (证据: 0x4C2640系4文件len全同=体借用实证)
        if not (m.get('code') or '').strip():
            continue
        # [declaration_only #212] 注解标记不发cpp定义（plan 集合查址，不再读注解文件）
        _addr_key = m.get('addr', '')
        try:
            _addr_norm = '0x%08x' % int(_addr_key, 16) if _addr_key else ''
        except (ValueError, TypeError):
            _addr_norm = ''
        if _addr_norm and _addr_norm in _decl_addrs:
            continue
        _mflags = list(dict.fromkeys(
            (_ida_flags_for(cls_name, m.get('addr', '')) or [])
            + _ann_flags_for(cls_name, m.get('addr', ''))))
        ctx = make_context(cls_name, m['method'], sig=m.get('sig', ''),
                           stub_registry=_stub_reg,
                           flags=_mflags)
        code = _apply_lvar_overrides(m['code'].strip(), m['addr'])
        code = run_transforms(code, ctx)
        code = _strip_nullsub_calls(code)  # [#722] 空体不发射调用符号
        code = rewrite_memberfn_slot_assignments(code)   # [T9] memfnptr 槽赋值
        code = _apply_voidstar_casts(code)               # [L-VOIDCAST] void* 显式 cast 律
        code = code.replace('(void *)(g_pScriptObjArray)', '(void **)(g_pScriptObjArray)')  # [#618] void** 槽
        code = _atexit_member_ref_rewrite(code)          # [atexit虚成员引用修正 2026-11-17]
        code = _apply_template_callform(code)            # [模板形直呼 2026-11-24·用户裁定]
        code = _normalize_deleting_dtor_def(code, cls_name,
                                            _ida_flags_for(cls_name, m.get('addr', '')))
        code = _inject_function_statics(code, m.get('addr', ''), cls_name)  # [#661] 函数内 static
        code = _adapt_float_lvalue_assignments(code)  # [ev_0457] float 左值 x87 精度
        _vm_akey = str(m.get('addr') or '').lower().replace('0x', '')
        if (cls_name, m.get('method')) in _vm_cm or _vm_akey in _vm_addrs:
            code = _append_varargs_to_method_def(code, cls_name, m.get('method'))
            code = _fix_varargs_arglist(code)
        transformed.append((m['addr'], code))
        transformed_methods.append({'code': code, 'method': m['method']})

    # Standard includes
    lines.append('#include "pal3/ida_defs.h"')
    lines.append('#include "globals.h"')
    lines.append('#include "pal3/pal3_constants.h"')
    _cls_subdir = get_class_dir(cls_name)
    _cls_header_subdir = header_dir / _cls_subdir
    header_path = _cls_header_subdir / ("%s.h" % cls_name)
    if header_path.exists():
        if _cls_subdir:
            lines.append('#include "%s/%s.h"' % (_cls_subdir, cls_name))
        else:
            lines.append('#include "%s.h"' % cls_name)

    # Auto-detect additional includes (on TRANSFORMED code)
    needed_classes = _detect_needed_includes(cls_name, transformed_methods)

    # [S5 退役 2026-11-24·用户批准v2] _SKIP_INCLUDE 局部集退役——14 名已全部
    #   在 domain_exclude system_names(逐名核对属实), 改消费统一标记。
    from stages.emit_headers import (_is_system_type as _sys_inc,
                                     get_type_registry, _template_callform_map)
    _reg_gb = get_type_registry()
    _cf_inc = _template_callform_map()

    for c in sorted(needed_classes):
        if c.startswith('vtbl_') or _sys_inc(c):
            continue
        # [模板形直呼] 调用形打平名→include 其定义头(别名垫片已退役)
        if c in _cf_inc:
            _ci = _cf_inc[c]
            _sub = get_class_dir(_ci['def_header'][:-2]) or 'Misc'
            lines.append('#include "%s/%s"' % (_sub, _ci['def_header']))
            continue
        _c_subdir = get_class_dir(c)
        if _c_subdir:
            lines.append('#include "%s/%s.h"' % (_c_subdir, c))
        else:
            lines.append('#include "%s.h"' % c)

    # [L-INC 2026-11-11] gbengine 聚合头类型探测——类定义可能住在
    # include/gbengine/*.h 聚合头（如 gbOBBox 全量定义在 gbengine_types.h:217
    # 且类无自有头）⇒ 现有启发式（per-class 头存在性 / X:: / (X*) / 类名字面量）
    # 全部按 header_dir 找 per-class 头，聚合头类型漏掉 ⇒ 定义不可见
    # （gbOBBox.cpp 44 错实证）。词 token 命中 gbengine 定义 ⇒ include 该头。
    global _GBENGINE_DEF_TYPES
    if _GBENGINE_DEF_TYPES is None:
        _GBENGINE_DEF_TYPES = {}
        import glob as _glob
        for _p in _glob.glob(str(store.project_root / 'include' / 'gbengine' / '*.h')):
            try:
                _txt = open(_p, encoding='utf-8', errors='ignore').read()
            except Exception:
                continue
            _hn = os.path.basename(_p)
            for _m2 in re.finditer(r'^[ \t]*(?:struct|class)\s+(?:GBAPI\s+)?(\w+)', _txt, re.M):
                _GBENGINE_DEF_TYPES.setdefault(_m2.group(1), _hn)
    _all_code_gi = '\n'.join(m['code'] for m in methods)
    _gb_inc = set()
    for _m2 in re.finditer(r'\b([A-Za-z_]\w+)\b', _all_code_gi):
        _h = _GBENGINE_DEF_TYPES.get(_m2.group(1))
        if _h:
            _gb_inc.add(_h)
    _already = set(lines)
    for _h in sorted(_gb_inc):
        _inc = '#include "gbengine/%s"' % _h
        if _inc not in _already:
            lines.append(_inc)
            _already.add(_inc)

    # Include free_functions.h if any free function is called or referenced
    free_func_h = header_dir / "free_functions.h"
    if free_func_h.exists() and cls_name != 'free_functions':
        all_code = '\n'.join(m['code'] for m in methods)
        if store.free_func_sigs:
            import re as _re_inc
            for fname in store.free_func_sigs:
                if _re_inc.search(r'\b' + _re_inc.escape(fname) + r'\b', all_code):
                    lines.append('#include "free_functions.h"')
                    break

    lines.append("")

    # Generate forward declarations based on all code in this file
    transformed = [(a, strip_noarg_stub_this_args(c)) for a, c in transformed]
    all_code = '\n'.join(code for _, code in transformed)
    fwd = generate_forward_decls(all_code)
    if fwd:
        lines.append(fwd)

    # Emit transformed code
    for addr, code in transformed:
        lines.append("// %s" % addr)
        lines.append(code)
        lines.append("")

    content = '\n'.join(lines)

    # [#246 数据化] PMF 地址实参→int 形参的显式 cast。
    #   规则与证据在 pipeline/gen/hardcode_policies.json 的 pmf_address_to_int_param，
    #   代码侧只按「实参是已知成员函数地址 + 被调函数首参为 int」通用判定，
    #   不再出现具体被调名/类名。
    import hardcode_policies as _hp
    _pmf_rule = _hp.pmf_cast_rule()
    if _pmf_rule:
        _method_keys = set(store.method_sigs)
        def _first_param_is_int(_sig):
            _m = re.search(r'\(\s*([^,)]+)', _sig or '')
            if not _m:
                return False
            _t = re.sub(r'\b(const|volatile|struct|class|unsigned|signed)\b', ' ', _m.group(1)).strip()
            return _t in ('int',) or _t.endswith(' int')
        def _pmf_sub(_m):
            _callee, _arg, _tail = _m.group(1), _m.group(2), _m.group(3)
            _sig = store.method_sigs.get(_arg) or store.method_sigs.get(_callee) or ''
            if _arg in _method_keys and _first_param_is_int(_sig):
                return '%s(%s%s%s' % (_callee, _pmf_rule.get('cast', ''), _arg, _tail)
            return _m.group(0)
        content = re.sub(r'([A-Za-z_]\w*)\s*\(\s*([A-Za-z_]\w*::[A-Za-z_]\w*)\s*([,)])', _pmf_sub, content)

    if '_Tidy(' in content:                 # [T9] 私有成员访问面 workaround
        content = _STRING_PRIVATE_HACK + content
    return content


def generate_free_funcs_cpp(funcs, atexit_aliases=None):
    """Generate .cpp for free functions."""
    # [#411] 同名重复定义（同一 decomp 名对应多个地址，如 PAL3/PAL3A 残留）：
    # 只保留名字唯一出现的函数；重名组整体跳过（头里仍有原型，避免“定义与原型冲突”）。
    import os as _os411
    if not _os411.environ.get('PAL3_DISABLE_411_DEDUP'):
        from collections import Counter as _C411
        _cnt = _C411(f.get('name') for f in funcs)
        _dup = {n for n, c in _cnt.items() if c > 1}
        if _dup:
            _before = len(funcs)
            funcs = [f for f in funcs if f.get('name') not in _dup]
            print('  [#411] dropped duplicate free functions: %d -> %d' % (_before, len(funcs)))
    lines = []
    lines.append('#include "pal3/ida_defs.h"')
    lines.append('#include "globals.h"')
    lines.append('#include "free_functions.h"')

    # Scan all function bodies for ClassName:: and (ClassName *) references, add includes
    import re
    all_code_text = '\n'.join(f.get('code', '') for f in funcs)
    import os as _os494i
    if _os494i.environ.get('PAL3_DISABLE_494_INC') == '1':
        referenced_classes = set(re.findall(r'\b([A-Z][A-Za-z0-9_]+)::', all_code_text))
        referenced_classes |= set(re.findall(r'\b(_[A-Z][A-Za-z0-9_]*)::', all_code_text))
    else:
        # [#494] 有头文件的类无论大小写：`X::` 引用即 include（无头文件者跳过，见下方 hpath.exists）
        referenced_classes = set(re.findall(r'\b([A-Za-z_]\w*)::', all_code_text))
    # Also detect (ClassName *) casts — casting to a class pointer requires full definition
    def _is_class_name(c):
        # [R92 2026-10-24] 允许下划线前缀类（_Console/_Texture_Info——此前
        # c[0].isupper() 恒拒 ⇒ ScriptPoolPage_Alloc 的 _Console 定义不可见
        # ⇒ C2027+C2227+C2228 ×48，占 free_functions.cpp 截断单元错误 47%）
        return bool(c) and (c[0].isupper() or (c[0] == '_' and len(c) > 1 and c[1].isupper()))
    for m in re.finditer(r'\((\w+)\s*\*+\s*\)', all_code_text):
        c = m.group(1)
        if _is_class_name(c):
            referenced_classes.add(c)
    # [R92 2026-10-24] 签名指针参数类型 + 体内解引用 ⇒ 需完整定义。
    # 仅 cast 扫描抓不到 `(_Console *_this)` 参数声明形（括号内带参数名）——
    # 而体里 `_this->m_cmd` 恰恰需要 _Console 完整定义（前向声明不够）。
    for f in funcs:
        _sig, _body = f.get('sig', '') or '', f.get('code', '') or ''
        for m in re.finditer(r'\b([A-Za-z_]\w*)\s*\*+\s*(\w+)\s*[,)]', _sig):
            _t, _p = m.group(1), m.group(2)
            if _p in ('this', '_this', 'a1', 'a2') or \
                    re.search(r'\b%s\s*(->|\.)' % re.escape(_p), _body):
                referenced_classes.add(_t)
    header_dir = store.project_root / "pal3" / "src"
    for cls in sorted(referenced_classes):
        _subdir = get_class_dir(cls)
        hpath = (header_dir / _subdir / ("%s.h" % cls)) if _subdir else (header_dir / ("%s.h" % cls))
        if hpath.exists():
            if _subdir:
                lines.append('#include "%s/%s.h"' % (_subdir, cls))
            else:
                lines.append('#include "%s.h"' % cls)
    # [#494] 幻影类占位：`X::M` 引用但全库无 X.h 且非已发射类 ⇒ 发最小占位 class
    # （仅自由函数单元；不改其它单元）。名字/成员均由语料推导，无符号名特判。
    import os as _os494p
    if _os494p.environ.get('PAL3_ENABLE_494_PHANTOM') == '1':  # 默认关：幻影头 shim 缺 canonical，占位会与 SDK 类重定义
        _hd = store.header_dir
        _known = {f.stem for f in _hd.rglob('*.h')}
        _used = set(re.findall(r'\b([A-Za-z_]\w*)::([A-Za-z_]\w*)', all_code_text))
        _phantom = {}
        for _c, _m in _used:
            if _c in _known or _c == 'std':
                continue
            _phantom.setdefault(_c, set()).add(_m)
        for _c in sorted(_phantom):
            # 定义形先抓返回型（int/void/…）：`int X::M(args)`
            _decls = []
            for _m in sorted(_phantom[_c]):
                _dm = re.search(r'\b(int|void|unsigned long|char|long|float|double)\s+%s::%s\s*\(([^)]*)\)' % (re.escape(_c), re.escape(_m)), all_code_text)
                if _dm:
                    _decls.append('  %s %s(%s);' % (_dm.group(1), _m, _dm.group(2)))
                else:
                    _decls.append('  void %s(...);' % _m)
            lines.append('class %s {' % _c)
            lines.append('public:')
            lines.extend(_decls)
            lines.append('};')
            lines.append('')
            print('  [#494] phantom class placeholder: %s (%d methods)' % (_c, len(_phantom[_c])))
    lines.append("")
    lines.append("// Free functions (not belonging to any class)")
    lines.append("")

    funcs.sort(key=lambda f: f['addr'])

    # Transform all through the pipeline (as free functions)
    transformed = []
    _stub_reg = set()
    # P-A1 (2026-11-09): functions.json type=skip 的函数不生成定义体。
    # ArraySort 0x401820 双定义 C2084 实证——幻影指令边界已 A 级裁决 skip
    # (functions.json 2026-11-04)但 codegen 无 skip 消费 → 体照发。
    _fn_skip = {}
    try:
        import annotation_view as _av
        _fn_skip = _av.skip_functions(store=store) or {}
    except Exception:
        _fn_skip = {}
    # [declaration_only 尊重 2026-11-21] functions.json 的 declaration_only=true 条目
    #   不发定义体(头声明走 fwd-decl 通道)——StartCombat 0x4074c0 体借用双定义 C2084 实证:
    #   functions.json 2026-10-16 已注册 declaration_only(体借用垃圾防波堤), 自由函数发射器未消费。
    # [declaration_only #212] 唯一数据源=plan 迁移字段；legacy 分支仅同窗口对照
    try:
        _fn_decl_only = store.plan.declaration_only_addrs()
    except Exception:
        _fn_decl_only = set()
    def _is_skipped(f):
        _a = f.get('addr') or 0
        try:
            _ai = int(_a, 16) if isinstance(_a, str) else int(_a)
        except (ValueError, TypeError):
            return False
        _k = ('0x%08X' % _ai).lower()  # [KEYCASE 20261123] skip键已规范小写, 查找侧归一
        _e = _fn_skip.get(_k)
        if _e and _e.get('type') in ('skip', 'exclude'):
            return True
        return _k in _fn_decl_only
    funcs = [f for f in funcs if not _is_skipped(f)]
    # [varargs-defn 2026-12-17] functions.json sig_model.varargs=true 的自由函数：头里
    # 已补 `...`(_add_varargs)，但 cpp 定义形取自 decomp 文本（Hex-Rays 不带 `...`），
    # 定义 mangle 成非 varargs 版而调用方按 `...ZZ` 引用 ⇒ LNK2001（LogMessage 0x53d030
    # 实证）。这里对定义签名同样补 `...`（与声明同源 annotation_view.varargs_index）。
    try:
        import annotation_view as _av_va
        _va_def_names, _va_def_addrs, _va_def_cm = _av_va.varargs_index(store=store)
        _va_def_addrs = {str(x).lower() for x in _va_def_addrs}
    except Exception:
        _va_def_names, _va_def_addrs = set(), set()
    def _va_def_fix(_code, _nm, _addr):
        _nm0 = str(_nm or '').split('(')[0]
        try:
            _a0 = ('%x' % int(str(_addr or '0'), 0))
        except (ValueError, TypeError):
            _a0 = str(_addr or '').lower().replace('0x', '')
        if _nm0 not in _va_def_names and _a0 not in _va_def_addrs:
            return _code
        if '...' in _code.split('{', 1)[0]:
            return _code
        import re as _re_va
        _m = _re_va.search(r'(\b' + _re_va.escape(_nm0) + r'\s*\()([^()]*)(\))', _code)
        if not _m:
            return _code
        _inner = _m.group(2).strip()
        if _inner in ('', 'void'):
            _inner = '...'
        else:
            _inner += ', ...'
        return _code[:_m.start(2)] + _inner + _code[_m.end(2):]
    for f in funcs:
        ctx = make_context('', f['name'], sig=f.get('sig', ''), is_free=True,
                           stub_registry=_stub_reg)
        code = _apply_lvar_overrides(f['code'].strip(), f['addr'])
        code = run_transforms(code, ctx)
        code = _strip_nullsub_calls(code)  # [#722] 空体不发射调用符号
        code = rewrite_memberfn_slot_assignments(code)   # [T9] memfnptr 槽赋值
        code = _apply_voidstar_casts(code)               # [L-VOIDCAST] void* 显式 cast 律
        code = code.replace('(void *)(g_pScriptObjArray)', '(void **)(g_pScriptObjArray)')  # [#618] void** 槽
        code = _atexit_member_ref_rewrite(code)          # [atexit虚成员引用修正 2026-11-17]
        code = _apply_template_callform(code)            # [模板形直呼 2026-11-24·用户裁定]
        code = _inject_function_statics(code, f['addr'])  # [#661] 函数内 static
        code = _adapt_float_lvalue_assignments(code)  # [ev_0457] float 左值 x87 精度
        code = _va_def_fix(code, f.get('name'), f.get('addr'))
        code = _fix_varargs_arglist(code)
        transformed.append((f['addr'], code))

    # Forward declarations
    transformed = [(a, strip_noarg_stub_this_args(c)) for a, c in transformed]
    all_code = '\n'.join(code for _, code in transformed)
    fwd = generate_forward_decls(all_code)
    if fwd:
        lines.append(fwd)

    for addr, code in transformed:
        lines.append("// %s" % addr)
        lines.append(code)
        lines.append("")

    # Nullsub stubs for compiler-generated nop functions referenced in code
    if _nullsub_stubs:
        lines.append("")
        lines.append("// Nullsub stubs (compiler-generated empty bodies)")
        lines.append("")
        for ns in sorted(_nullsub_stubs):
            lines.append("void __cdecl %s(...) {}" % ns)
        lines.append("")

    # [折叠载体别名 2026-11-17] 自由符号定义（空体→ICF折叠回原址）。
    # 二进制语义: atexit注册的是空折叠载体地址（如CEffObj::DestroyEffect@0x401800,
    # 注解"retn空实现", 槽3/4/6/7共享）。条目来自声明文件（数据层决策）。
    # 类循环先于此运行 ⇒ 重写已完成。
    if atexit_aliases:
        # [定义碰撞守卫 2026-11-17] decomp自由函数若已有同名体（collect产出funcs），
        # 其定义在上方已发射 ⇒ 别名再定义=C2084重定义。同名的既有体即折叠符号本尊，
        # 直接复用（跳过别名定义），并在读取器校验环节报文要求人工裁定。
        _existing_free_names = {f.get('name') for f in funcs}
        _collided = sorted(_a for _a in atexit_aliases if _a in _existing_free_names)
        if _collided:
            raise RuntimeError(
                'fold_carrier_aliases: 别名与decomp自由函数重名 %s——'
                '同址双定义(C2084)。若系同一符号: 从声明文件移除（既有体即别名）；'
                '若系异址撞名: 别名须改名并重新裁定' % _collided)
        lines.append("")
        lines.append("// Address-bound free aliases: atexit-referenced empty member")
        lines.append("// functions (MSVC6 forbids qualified non-static member names")
        lines.append("// as function pointers; binary registers the empty fold-carrier)")
        lines.append("")
        for _a in sorted(atexit_aliases):
            lines.append("void __cdecl %s(void) {} // folded empty: %s::%s"
                         % (_a, atexit_aliases[_a], _a))
        lines.append("")

    content = '\n'.join(lines)
    if '_Tidy(' in content:                 # [T9] 私有成员访问面 workaround
        content = _STRING_PRIVATE_HACK + content
    return content


def _emit_free_functions_header(store, header_dir):
    """[R75 修 2026-10-22·对抗复核 must-fix] 单一 free_functions.h 生成函数。

    合并原双写点（预生成无前向声明 + 全量有前向声明）
    => 前向声明恒生成，filter_classes 跑不再留编译破坏态。

    [R90 修 2026-10-24·恢复会话] 双址写出（_ns_udts.h C2143 同法）：
    本文件是唯一跟随 cfg.output_headers（机器本地 gitignored toml）漂移的产物，
    而全部消费者只认 pal3/src（probe /I 无 include/pal3/gen；
    stage5_fixup._load_free_func_names 硬编码 pal3/src；include 是裸名）。
    2026-10-24 实测：toml 漂到 include/pal3/gen ⇒ 头写进无人引用的地址
    ⇒ C1083 ×152、S2 122→11。修：canonical pal3/src 恒写，
    header_dir 异址补写，同址去重（健康配置 output_headers=pal3/src 行为不变）。
    """
    h_lines = ['#pragma once',
               '// Auto-generated: free function forward declarations',
               '#include "pal3/ida_defs.h"', '']
    # Forward declare game struct types used as pointers in signatures
    _SYSTEM_TYPES = {'int', 'void', 'char', 'float', 'double', 'short', 'long',
                     'unsigned', 'const', 'BYTE', 'WORD', 'DWORD', 'UINT', 'BOOL',
                     'LPCSTR', 'LPSTR', 'CHAR', 'HRESULT', 'HANDLE', 'HWND', 'RECT',
                     'FILE', '_DWORD', '_BYTE', '_WORD', 'POINT', 'SIZE',
                     'WPARAM', 'LPARAM', 'LRESULT', 'LCID',
                     'INT_PTR', 'UINT_PTR', 'LONG_PTR', 'ULONG_PTR', 'DWORD_PTR',
                     '__int8', '__int16', '__int32', '__int64',
                     'unsigned __int8', 'unsigned __int16', 'unsigned __int32', 'unsigned __int64',
                     # MSVC 内建/向量/编译器内部类型（class 前置=必然 C2371）
                     '__m64', '__m128', '__m128d', '__m128i', '_PMD', '_ThrowInfo'}
    fwd_types = set()
    for fname, decl in store.free_func_sigs.items():
        for m in re.finditer(r'\b(\w+)\s*\*', decl):
            t = m.group(1)
            # [#246 数据化] 伪类型→真类型映射读 hardcode_policies.json
            #   （原写死 stdiobuf；emit_headers 声明侧同表）。
            import hardcode_policies as _hp
            _alias = _hp.type_aliases()
            if t in _alias:
                t = _alias[t]
            if t not in _SYSTEM_TYPES:
                fwd_types.add(t)
    # [C2371修 2026-11-17] POD标量typedef型排除（scalar_typedefs.h已有typedef,
    #   ida_types.h全域可见 ⇒ class前置=重定义）。延迟import避免环。
    # [对抗复核P2-4 2026-11-17] fail-open退役——import失败=管线已坏,
    #   静默跳过滤会让C2371复活无信号, 直接raise(fail-loud铁律)
    # [P3b 2026-11-24] POD 扫描退役——别名表唯一通道(语义等价迁移)
    from stages.emit_headers import _scalar_alias_names as _alias_names
    fwd_types = {t for t in fwd_types if t not in _alias_names()}
    # [S1 fwd gate 2026-11-24·用户批准②] external typedef/macro/enum 抑制
    #   (prelude 已供, class 前置必炸 C2040); 未知名裁决队列(fail-loud)——
    #   free_functions.h 同律。
    from stages.emit_headers import get_type_registry, _adjudicate_type
    _reg_ff = get_type_registry()
    try:
        import annotation_view as _av_ff
    except ImportError:
        from pipeline.gen import annotation_view as _av_ff
    _ff_emitted = []
    for t in sorted(fwd_types):
        # [C2371修 #223] 只有 annotation 里确实是类（struct_by_class 非 None）才发
        # `class X;`。IID/_ThrowInfo 是 Windows SDK typedef（registry external），
        # __m64 是 MSVC 内建——它们已由 prelude/ida_defs 提供，再 class 前置即
        # redefinition C2371（188 单元首因）。非类/未知名一律不发，未知入裁决队列。
        if _av_ff.struct_by_class(t) is None:
            _dom, _ = _reg_ff.resolve(t)
            if _dom == 'external':
                continue
            if t not in _ida_known_ff():
                _adjudicate_type(t, 'free_functions.h', sample='free-func decl')
                continue
        _ff_emitted.append(t)
        h_lines.append('class %s;' % t)
    if _ff_emitted:
        h_lines.append('')
    # [作用域限定声明守卫 2026-11-14] `Class::Method(...)` 形的类外成员声明
    # = 非法C++(C2653/C2039) —— free_functions.h 只发真自由函数。
    # 限定名函数 = 方法错归属(collect按显示名路由, sig类域泄漏) → 跳过+计数。
    # [P0 #223] 排除集（plan payload 1909）里的函数不发声明的唯一入口：
    # #212 删掉 skip/declaration_only 副本后，这些 decomp 名（sub_*/stdiobuf 族）
    # 重新进入 free_func_sigs；定义侧已由 _fn_skip 过滤，头侧若不过滤 →
    # 无类型名的垃圾声明 + fwd 类型（C2501/C2086/C2556 群）。
    try:
        _skip_names = {v.get('name') for v in (_av_ff.skip_functions(store=store) or {}).values()
                       if isinstance(v, dict) and v.get('name')}
    except Exception:
        _skip_names = set()
    _scoped_skipped = 0
    _skip_decl = 0
    try:
        import annotation_view as _av_vf
    except ImportError:
        from pipeline.gen import annotation_view as _av_vf
    _va_free_names, _va_addrs_free, _va_cm_free = _av_vf.varargs_index(store=store)
    from pipeline.gen.stages.emit_headers import _add_varargs
    for fname, decl in sorted(store.free_func_sigs.items()):
        if fname in _skip_names:
            _skip_decl += 1
            continue
        if fname in _va_free_names:
            decl = _add_varargs(decl)
        # [#364 单一映射点] 自由函数声明同样走 type_names：__int8/16/32 → 标准 C
        # （否则头里 unsigned __int8*、体里 unsigned char* ⇒ C2664 假不匹配）。
        try:
            from type_names import normalize_ida_int_types as _norm_tn
        except ImportError:
            from pipeline.gen.type_names import normalize_ida_int_types as _norm_tn
        decl = _norm_tn(str(decl))
        import hardcode_policies as _hp_sd
        for _old_t, _new_t in _hp_sd.type_aliases().items():
            if _old_t in str(decl):
                decl = str(decl).replace(_old_t + ' *', _new_t + ' *').replace(_old_t, _new_t)
        if re.search(r'\b\w+::\w+\s*\(', str(decl)) and not str(decl).strip().startswith('//'):
            _scoped_skipped += 1
            continue
        h_lines.append('%s;' % decl)
    h_lines.append('')
    if _scoped_skipped:
        print('[free_functions.h] 跳过作用域限定声明 %d 条(方法错归属, C2653守卫)' % _scoped_skipped)
    if _skip_decl:
        print('[free_functions.h] 跳过 plan 排除集声明 %d 条(#223)' % _skip_decl)
    # [#270] 最终行级兜底：按声明函数名补 `...`（防签名来自非注解通道）
    _va_final = set(_va_free_names)
    _fixed = []
    for _l in h_lines:
        if _l.endswith(';') and '(' in _l:
            _mfn = re.search(r'\b([A-Za-z_]\w*)\s*\(', _l)
            if _mfn and _mfn.group(1) in _va_final:
                _l = _add_varargs(_l[:-1]) + ';'
        _fixed.append(_l)
    h_lines = _fixed
    content = '\n'.join(h_lines)
    canonical = store.project_root / 'pal3' / 'src' / 'free_functions.h'
    targets = [canonical]
    mirror = Path(header_dir) / 'free_functions.h'
    if mirror != canonical:
        targets.append(mirror)
    for t in targets:
        t.parent.mkdir(parents=True, exist_ok=True)
        with open(t, 'w', encoding='utf-8') as f:
            f.write(content)


def _normalize_deleting_dtor_def(code, cls_name, flags):
    """[删除形 ABI 发射形 2026-11-24] flags=deleting 的 dtor 定义行归一：
    - 剥 IDB 泄漏返回型(析构无返回类型=C++ 硬语义; hexrays 对 ??_G 的类型推断
      伪影 CCBAIWindow*/void*/int 全族实证)——C2631×22 根因
    - flag 形参降级为局部声明(定义形 ~X() 与头声明 virtual ~X() 配对——
      工作先例 CEffBink.cpp: def ~X() + 'char v2;' 局部 + body (v2 & 1))
    数据驱动判据 = 注解 flags 通道(deleting), 非名形猜测。"""
    if not code or not cls_name or not flags or 'deleting' not in flags:
        return code
    dtor_name = '~%s' % cls_name
    if dtor_name not in code:
        return code
    # 定义行: [泄漏ret] Cls::~Cls(int flag) → Cls::~Cls() + 局部声明
    _def_re = re.compile(
        r'^(?:[A-Za-z_][\w\s\*]*\*\s*|[A-Za-z_]\w*\s+)?%s::~%s\s*\((\w+)(?:\s+(\w+))?\)'
        % (re.escape(cls_name), re.escape(cls_name)), re.M)
    m = _def_re.search(code)
    if not m:
        return code
    _pt, _pn = m.group(1), (m.group(2) or 'a2')
    code = code[:m.start()] + '%s::~%s()' % (cls_name, cls_name) + code[m.end():]
    # flag 局部声明注入到体首(若体未自带同名局部)
    _brace = code.find('{', m.start())
    if _brace >= 0 and not re.search(r'\b%s\b[^;]*//' % re.escape(_pn), code[_brace:_brace + 200]):
        code = code[:_brace + 1] + '\n  char %s; // deleted-form flag (ABI 形参降级局部)' % _pn + code[_brace + 1:]
    return code


def _apply_template_callform(code):
    """[模板形直呼 2026-11-24·用户裁定] 打平模板名 → template-id 直呼形。
    数据源 = emit_headers._template_callform_map()(templates.json +
    template_bases.json); 词边界替换, 定义头可见性由类头 include 链供给
    (CEffXxx.h → 特化定义头)。"""
    if not code:
        return code
    from stages.emit_headers import _template_callform_map
    _cf = _template_callform_map()
    for _flat, _ci in _cf.items():
        if _flat in code:
            code = re.sub(r'\b%s\b' % re.escape(_flat),
                          _ci['template_id'].replace('\\', '\\\\'), code)
    return code


def _ida_known_ff():
    """free_functions fwd gate 的 known 集 = ida_structs 键(生成头拥有者)。
    [S1 2026-11-24] 注解∧ida 双源; 过严判据误杀 C2501×284 实证修正。"""
    global _IDA_KNOWN_FF
    if _IDA_KNOWN_FF is not None:
        return _IDA_KNOWN_FF
    from stages.emit_headers import _get_ida_structs, should_skip_class
    _IDA_KNOWN_FF = {k for k, v in (_get_ida_structs() or {}).items()
                     if isinstance(v, dict) and not should_skip_class(k)}
    return _IDA_KNOWN_FF


_IDA_KNOWN_FF = None

def _flush_adjudication_queue():
    """[S1] cpp 阶段收尾 flush——emit_headers main 在 headers 阶段已 flush 过,
    cpp 阶段(fill_functions gate)新增项在此落盘。"""
    from stages.emit_headers import _ADJUDICATION_QUEUE
    import json as _json, time as _time
    if _ADJUDICATION_QUEUE:
        import sys as _sys
        _sys.stderr.write('[adjudication-queue][cpp] %d 未知名: %s\n'
                          % (len(_ADJUDICATION_QUEUE),
                             ', '.join(sorted(_ADJUDICATION_QUEUE)[:12])))
        _rp = store.project_root / 'data' / 'status' / 'adjudication_queue.json'
        with open(_rp, 'w', encoding='utf-8') as _qf:
            _json.dump({'generated_at': _time.strftime('%Y-%m-%d %H:%M:%S'),
                        'queue': _ADJUDICATION_QUEUE}, _qf,
                       ensure_ascii=False, indent=1)


# [N18 2026-11-19] ida_structs flags 通道——export 盖章的注解复制(单向流合法),
# 与直读 data/annotations 划清界限; 缓存一次加载。
_IDA_STRUCTS_FLAGS_CACHE = None
def _ann_flags_for(cls_name, addr):
    """注解 methods[addr].flags（数据驱动通道）；经 annotation_view 单读点加载。
    ida_structs 的 flags 不保证携带注解新词（#235 实测 noinline 未透传），
    故这里直接读注解文件——与 _ida_flags_for 合并，供 noinline 等通用 flag 消费。"""
    global _ANN_FLAGS_CACHE
    try:
        _ANN_FLAGS_CACHE
    except NameError:
        _ANN_FLAGS_CACHE = {}
    key = (cls_name, str(addr).lower())
    if key in _ANN_FLAGS_CACHE:
        return _ANN_FLAGS_CACHE[key]
    flags = []
    try:
        import annotation_view as _av
        _p = os.path.join(_av.structs_dir(store), '%s.json' % cls_name)
        _d = _av.load_struct(_p)
        _m = (_d or {}).get('methods', {}).get(str(addr))
        if isinstance(_m, dict):
            flags = list(_m.get('flags') or [])
    except Exception:
        flags = []
    _ANN_FLAGS_CACHE[key] = flags
    return flags


_FN_STATICS_CACHE = {}


def _function_statics_for(addr, cls_name=None):
    """注解显式声明的「函数内 static」列表（#661）。

    成员函数：`structs/<Cls>.json` 的 `methods[addr].function_statics`
    自由函数：`functions.json[addr].function_statics`
    条目形：`{"name": "g_x", "type": "float", "init": "0.0f"}`（init 可省）。
    数据损坏时返回空表，不抛异常（保持默认零影响）。
    """
    import os as _os
    if _os.environ.get('PAL3_DISABLE_FN_STATICS') == '1':
        return []
    key = (cls_name or '', str(addr or '').lower())
    if key in _FN_STATICS_CACHE:
        return _FN_STATICS_CACHE[key]
    out = []
    try:
        import annotation_view as _av
        if cls_name:
            _p = _os.path.join(_av.structs_dir(store), '%s.json' % cls_name)
            _d = _av.load_struct(_p) or {}
            _m = (_d.get('methods') or {}).get(str(addr))
        else:
            _d = _av.load_annotation_json('functions.json') or {}
            _m = _d.get(str(addr))
        if isinstance(_m, dict) and isinstance(_m.get('function_statics'), list):
            for _s in _m['function_statics']:
                if isinstance(_s, dict) and _s.get('name') and _s.get('type'):
                    out.append(_s)
    except Exception:
        out = []
    _FN_STATICS_CACHE[key] = out
    return out


def _function_static_decls(addr, cls_name=None):
    """把注解条目渲染成 C++ 声明行（缩进两格，供体首注入）。"""
    decls = []
    for s in _function_statics_for(addr, cls_name):
        if not (isinstance(s, dict) and s.get('name') and s.get('type')):
            continue
        _ty = str(s['type'])
        import re as _re2
        _am = _re2.match(r'^(.*?)\s*\[(\d+)\]$', _ty)
        if _am:
            line = 'static %s %s[%s]' % (_am.group(1).strip(), s['name'], _am.group(2))
        else:
            line = 'static %s %s' % (_ty, s['name'])
        init = s.get('init')
        if init not in (None, ''):
            line += ' = %s' % init
        decls.append('  %s;' % line)
    return decls


def _inject_function_statics(code, addr, cls_name=None):
    """在函数定义体开头插入 `static <type> <name> = <init>;`（#661）。

    只在「首行以 { 收尾」的函数体上生效；找不到体首则原样返回。
    """
    decls = _function_static_decls(addr, cls_name)
    if not decls or not code:
        return code
    import re as _re
    m = _re.search(r'^[^\n]*\{\s*$', code, _re.M)
    if not m:
        return code
    pos = m.end()
    return code[:pos] + '\n' + '\n'.join(decls) + '\n' + code[pos:]


def _ida_flags_for(cls_name, addr):
    global _IDA_STRUCTS_FLAGS_CACHE
    if _IDA_STRUCTS_FLAGS_CACHE is None:
        import json as _json
        _p = os.path.normpath(os.path.join(os.path.dirname(
            os.path.abspath(__file__)), '..', '..', '..', 'asm', 'pal3', 'ida_structs.json'))
        _cache = {}
        try:
            _d = _json.load(open(_p, encoding='utf-8'))
            for _cls, _st in (_d or {}).items():
                # [P2a 留痕段守卫] _shadowed(list) 等非条目段跳过——
                #   无守卫时 .get 崩溃 → flags 通道恒降级为空 →
                #   删除形 dtor 归一/全部 flags 消费面失明(N18-FLAGS 降级日志实证)
                if not isinstance(_st, dict):
                    continue
                for _ka, _mm in (_st.get('methods') or {}).items():
                    if isinstance(_mm, dict):
                        _cache[(_cls, str(_ka).lower())] = _mm.get('flags') or []
        except Exception as _e:
            print('[N18-FLAGS] ida_structs 读取失败(%s) — flags 通道降级为空' % str(_e)[:60])
            _cache = {}
        _IDA_STRUCTS_FLAGS_CACHE = _cache
    return _IDA_STRUCTS_FLAGS_CACHE.get((cls_name, str(addr).lower()), [])



# [#587] 为 c 类「有声明无定义且进 unresolved」的虚函数生成空桩定义（独立 TU）
def _emit_virtual_stubs(output_dir):
    import json as _j, re as _re, os as _os
    if _os.environ.get('PAL3_DISABLE_587_STUBS') == '1':
        return 0
    _root = store.project_root
    try:
        _un = _j.load(open(_root / 'data' / 'status' / 'link_census.json', encoding='utf-8')).get('unresolved') or []
    except Exception:
        return 0
    # 现有定义集合
    _defs = set()
    for _dp, _, _fs in _os.walk(output_dir):
        for _f in _fs:
            if _f.endswith('.cpp'):
                try:
                    _t = open(_os.path.join(_dp, _f), encoding='utf-8', errors='ignore').read()
                except Exception:
                    continue
                _defs.update((m.group(1), m.group(2)) for m in _re.finditer(r'\b(\w+)::(\w+)\s*\(', _t))
    _want = set()
    for _sym in _un:
        m = _re.match(r'\?(\w+)@(\w+)@@', _sym)
        if m:
            _want.add((m.group(2), m.group(1)))
    # 头文件声明
    _decls = {}
    _hdr_of = {}
    for _dp, _, _fs in _os.walk(output_dir):
        for _f in _fs:
            if not _f.endswith('.h'):
                continue
            try:
                _lines = open(_os.path.join(_dp, _f), encoding='utf-8', errors='ignore').read().splitlines()
            except Exception:
                continue
            _cls = None
            _rel = _os.path.relpath(_os.path.join(_dp, _f), output_dir)
            _hdr_of.setdefault(_f[:-2], _rel)
            for _ln in _lines:
                mc = _re.match(r'\s*(?:class|struct)\s+(\w+)', _ln)
                if mc:
                    _cls = mc.group(1)
                    continue
                mv = _re.search(r'virtual\s+(.+?)\s+(\w+)\s*\(([^;()]*)\)\s*;', _ln)
                if _cls and mv and (mv.group(2) not in ('operator',)):
                    _decls.setdefault((_cls, mv.group(2)), (mv.group(1).strip(), mv.group(3).strip()))
    # N33 gate (#599): only empty-body stubs get stubbed; has_body/shared/unknown -> pending list
    _n33_on = _os.environ.get('PAL3_DISABLE_599_N33') != '1'
    _n33 = {}
    if _n33_on:
        try:
            _n33d = _j.load(open(_root / 'data' / 'status' / 'n33_reclassify_20261209.json', encoding='utf-8'))
            for _r in _n33d.get('rows') or []:
                _ms = _re.match(r'\?(\w+)@(\w+)@@', _r.get('symbol') or '')
                if _ms:
                    _n33[(_ms.group(2), _ms.group(1))] = _r
        except Exception:
            _n33_on = False
    # [#603] N33 自身是 empty_stub 人口来源：link_census 可能滞后（上一轮桩已在时它不含这些符号），
    # 只看 census 会自我 reinforcing 地不再打桩；这里补回「N33 判 empty 且仍 unresolved」的符号。
    if _n33_on:
        for (_c, _n), _r in _n33.items():
            if _r.get('category') == 'empty_stub' and _r.get('still_unresolved'):
                _want.add((_c, _n))
    _pending = []
    out = []
    seen = set()
    for _cls, _nm in sorted(_want):
        if (_cls, _nm) in _defs or (_cls, _nm) in seen:
            continue
        d = _decls.get((_cls, _nm))
        if not d:
            continue
        _row = _n33.get((_cls, _nm)) if _n33_on else None
        if _n33_on and (not _row or _row.get('category') != 'empty_stub'):
            _pending.append({
                'class': _cls, 'method': _nm,
                'category': (_row or {}).get('category') or 'not_in_population',
                'va': (_row or {}).get('va'),
                'reason': (_row or {}).get('reason'),
                'symbol': (_row or {}).get('symbol'),
            })
            continue
        _ret, _par = d
        _par = _re.sub(r'\s*=\s*[^,]+', '', _par).strip()
        _pars = ', '.join(_p.strip() for _p in _par.split(',') if _p.strip())
        if _ret in ('void', ''):
            _body = '{}'
        elif '*' in _ret or '&' in _ret:
            _body = '{ return 0; }'
        elif _ret in ('int', 'long', 'unsigned int', 'unsigned long', 'unsigned char', 'char', 'short', 'float', 'double', 'BOOL'):
            _body = '{ return 0; }'
        else:
            continue
        _tag = ('// N33: empty body @0x%08X' % int(str(_row['va']), 0)) if (_row and _row.get('va')) else '// N33: empty body'
        out.append('%s %s::%s(%s) %s  %s' % (_ret, _cls, _nm, _pars, _body, _tag))
        seen.add((_cls, _nm))
    if _n33_on:
        _pj = _root / 'data' / 'status' / 'link_emit_pending.json'
        _cats = {}
        for _e in _pending:
            _cats[_e['category']] = _cats.get(_e['category'], 0) + 1
        try:
            _old = _j.load(open(_pj, encoding='utf-8')) if _pj.exists() else {}
        except Exception:
            _old = {}
        _j.dump({
            'schema': 'link_emit_pending/1',
            'generated_at': __import__('datetime').datetime.now().isoformat(timespec='seconds'),
            'unresolved': len(_un),
            'stub_count': len(out),
            'pending_count': len(_pending),
            'categories': _cats,
            'entries': sorted(_pending, key=lambda e: (e['class'], e['method'])),
        }, open(_pj, 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
    if not out:
        # [#603] 无桩时也保留一个空 TU：单元数稳定（ok 口径不因“无桩可打”掉 1）。
        _empt = output_dir / '_virtual_stubs.cpp'
        _empt.write_text('// [#587] auto-generated: no unresolved empty-body virtual methods\n'
                         '// [#603] kept as an empty TU so unit count stays stable\n', encoding='utf-8')
        return 0
    _p = output_dir / '_virtual_stubs.cpp'
    _cls_used = sorted({c for c, _ in seen})
    _incs = sorted({_hdr_of[c] for c in _cls_used if c in _hdr_of})
    with open(_p, 'w', encoding='utf-8') as f:
        f.write('// [#587] auto-generated: empty stubs for unresolved virtual methods\n')
        for _inc in _incs:
            f.write('#include "%s"\n' % _inc.replace('\\', '/'))
        f.write('\n'.join(out) + '\n')
    print('  [587] virtual stubs -> _virtual_stubs.cpp: %d' % len(out))
    return len(out)

def run_cpp_generation(filter_classes=None):
    """Main entry point: generate .cpp files from decomp JSONs.

    Always performs full generation (no incremental caching).

    Args:
        filter_classes: If set, only generate these class names.
    """
    output_dir = store.project_root / "pal3" / "src"

    print("Collecting functions from decomp...")
    by_class, free_funcs = collect_functions()

    print("  Classes with methods: %d" % len(by_class))
    print("  Free functions: %d" % len(free_funcs))

    # [折叠载体别名 2026-11-17] 读声明文件（数据层决策），须先于free_functions.h发射
    # （声明经store.free_func_sigs通道进头）
    _atexit_aliases = _load_fold_carrier_aliases()
    if _atexit_aliases:
        print("  [fold-carrier] 折叠载体自由符号: %s" %
              ', '.join('%s→%s' % (v, k) for k, v in sorted(_atexit_aliases.items())))

    output_dir.mkdir(parents=True, exist_ok=True)
    generated = 0
    total_funcs = 0

    # [R75 修 2026-10-22·对抗复核 must-fix] 合并 free_functions.h 双写点
    # 原双写点：预生成（无前向声明）+ 全量（有前向声明）=> filter_classes 跑即留编译破坏态（102 error）
    # 修：单一 _emit_free_functions_header()，前向声明恒生成
    _header_dir = store.header_dir
    if os.environ.get('EXPORT_FUNC') or os.environ.get('EXPORT_CLASS') or \
       os.environ.get('CODEGEN_CLASS') or os.environ.get('PROBE_ONLY'):
        print('[S3] scoped mode: skip free_functions.h regeneration (keep full)')
    else:
        _emit_free_functions_header(store, _header_dir)
        _flush_adjudication_queue()   # [S1] cpp 阶段裁决队列落盘

    for cls_name, methods in sorted(by_class.items()):
        if filter_classes and cls_name not in filter_classes:
            total_funcs += len(methods)
            continue

        subdir = get_class_dir(cls_name)
        out_dir = output_dir / subdir
        out_dir.mkdir(parents=True, exist_ok=True)

        # [F-CG#2 防御补丁 2026-10-15] 替换表补 `(`/`)`：collect 侧 name 参数表含 `::`
        # 嵌套型的根因已修（先剥参数表再 rsplit）；此处兜底防文件名再带括号
        safe_name = cls_name.replace('<', '_').replace('>', '_').replace(':', '_').replace('"', '_').replace('?', '_').replace('*', '_').replace('|', '_').replace('\\', '_').replace('/', '_').replace('(', '_').replace(')', '_').strip()
        out_path = out_dir / ("%s.cpp" % safe_name)
        content = generate_class_cpp(cls_name, methods)
        # [__ovl_ 剥离退役 2026-11-04] 戳归一已下沉 annotation 层（17 处剥除，撞名如实显形）。
        # 发射层不再剥戳——原正则 `::(\w+?)__ovl_[0-9A-F]+\(` 会连**定义行**一起剥
        # （`void Cls::f__ovl_X() {` 同样命中），是 C2084 隐性撞名的制造点（2026-11-04 定谳）。
        with open(out_path, 'w', encoding='utf-8') as f:
            f.write(content)
        generated += 1
        total_funcs += len(methods)


    # Free functions
    if free_funcs and not filter_classes:
        out_path = output_dir / "free_functions.cpp"
        content = generate_free_funcs_cpp(free_funcs, atexit_aliases=_atexit_aliases)
        # [__ovl_ 剥离退役 2026-11-04] 同上，不再剥戳。
        with open(out_path, 'w', encoding='utf-8') as f:
            f.write(content)
        generated += 1
        total_funcs += len(free_funcs)




    if not filter_classes:
        _emit_virtual_stubs(output_dir)
    print("\nGenerated %d .cpp files (%d functions) in %s" % (
        generated, total_funcs, output_dir))

    # Summary by directory
    for subdir in sorted(set(CLASS_DIRS.values()) | {'Misc'}):
        d = output_dir / subdir
        if d.exists():
            count = len(list(d.glob("*.cpp")))
            if count > 0:
                print("  %s/: %d files" % (subdir, count))

    if _undeclared_off_globals:
        print("\n  [WARN] %d off_ globals without type annotation (undeclared)" % len(_undeclared_off_globals))
