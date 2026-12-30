"""[TOS 2026-10-28·ref 参数机制单一真相源] 唯一实现体。

合并自 stage3_cleanup._fix_ref_params（85 行子集+_tail_000 尾折叠）与
stage5_fixup._fix_ref_params（80 行超集：Case1 剥 & / Case2 指针→ref 补 * /
Case3 ctx 证据门 / 元数感知）。设计对抗复核定稿：
data/status/review_ref_tos_merge_design_20261028.md（D0 尾折叠随迁、
D0' 调用点必传 ctx 防无证据门退化）。宪法：stage↔stage 零互引，共享物下沉于此。

导入约定：`from pipeline.gen.ref_params import ...`（绝对形，禁相对/平铺形
——双注册会致 is 身份断言假红）；本模块内 store 用平铺形与 stage 同对象。
"""
import re
import os
import collections
import json as _json

from data import store

def _build_ref_tables():
    """[Phase1 单源化 2026-11-25 用户裁定] gbengine_registry.jsonl → ref 参数表。

    硬编码表(47 条 TYPES + 34 键 FUNCS)退役——数据真值=registry 的 demangled
    name(AAU/ABU 引用拼写=A 级 mangle 证据, backref 已展开)。规则:
    - 限定键 (Cls::meth, {arity: {idx: type}}) 恒发(每类每元数精确)
    - 裸名集合键仅当跨类 idx-集与逐 idx 型一致(元数无关=保现行为); 冲突类
      (SetPosition: gbVec3D vs gbMatrix4)保守省略=复核旗舰案
    - 8 条无 mangle 背书死条目自动清(复核任务 D)
    golden-lock: data/status/gen_ref_funcs_golden_20261125.json
    """
    path = os.path.join(os.path.dirname(__file__), '..', '..', 'data',
                        'gbengine_registry.jsonl')
    qual = {}
    # 反证据账本: 同名同元数的指针/值形行 (B 修跨类纪律——任一非 ref 形即禁裸键,
    # 实证: GetAABBox gbOBBox=AAU vs gbVisNode=PAU, 裸键曾误解引用实参 ⇒ C2664)
    anti = collections.defaultdict(set)
    with open(path, encoding='utf-8') as f:
        for line in f:
            line = line.strip()
            if not line:
                continue
            try:
                r = _json.loads(line)
            except Exception:
                continue
            m = re.match(r'^(\w[\w<>:]*)::(\w+)\((.*)\)$', r.get('name', ''))
            if not m:
                continue
            cls, meth, params_s = m.groups()
            if not params_s.strip() or params_s.strip() == 'void':
                continue
            depth, parts, buf = 0, [], ''
            for ch in params_s:
                if ch in '(<[':
                    depth += 1
                elif ch in ')>]':
                    depth -= 1
                if ch == ',' and depth == 0:
                    parts.append(buf)
                    buf = ''
                else:
                    buf += ch
            if buf.strip():
                parts.append(buf)
            bare_key = (meth, len(parts))
            for i, p in enumerate(parts):
                p = p.strip()
                ref = p.endswith('&')
                t = re.sub(r'\bconst\b', '', p[:-1] if ref else p).strip()
                t = re.sub(r'\s+', ' ', t)
                # [golden 对齐 2026-11-25] registry demangle 短形 'gbVec3D &' → 旧表拼写
                # 'struct gbVec3D &' (UDT 补 struct 前缀, 与旧表/gbengine 头一致)
                if t and t[0].islower() and '*' not in t and '&' not in t and '.' not in t \
                        and t not in ('float', 'int', 'ulong', 'char', 'bool', 'double', 'short', 'long', '__int64'):
                    t = 'struct ' + t
                if ref:
                    qual.setdefault(cls + '::' + meth, {}).setdefault(len(parts), {})[i] = t
                else:
                    anti[bare_key].add((cls, i))
    funcs, types = {}, {}
    # 裸名跨元数组判: idx-集跨元数一致的 bare 名才发集合键 (多载异型如 Rotate
    # {1}/{0} → 仅限定键, 杜绝 last-write-wins 覆写); 反证据(指针/值形同名行)禁裸键
    by_bare_all = {}
    for qm, arities in qual.items():
        bare = qm.split('::')[-1]
        for arity, idxmap in arities.items():
            by_bare_all.setdefault(bare, {})[(qm, arity)] = idxmap
    for bare, combos in sorted(by_bare_all.items()):
        # 限定键恒发 (ref 行精确入表, 与反证据无关)
        for (qm, arity), idxmap in sorted(combos.items()):
            slots = funcs.setdefault(qm, {})
            slots[arity] = dict(idxmap)
            for i, t in idxmap.items():
                types[(qm, i)] = t
        # 裸键三重门: ①反证据(同名指针/值形行)禁入(B 修跨类纪律) ②idx-集跨元数
        # 一致(多载异型 Rotate 仅限定键) ③逐 idx 型跨类一致(SetPosition gbVec3D
        # vs gbMatrix4 冲突=复核旗舰案)
        if any(k[0] == bare for k in anti):
            continue
        idx_sets = [frozenset(v) for v in combos.values()]
        if len(set(idx_sets)) != 1:
            continue
        ref_view = next(iter(combos.values()))
        qm0 = next(iter(combos))[0]
        if not all(types[(qm0, i)] == t for i, t in ref_view.items()):
            continue
        funcs[bare] = set(ref_view)
        for i, t in ref_view.items():
            types[(bare, i)] = t
    return funcs, types


_GB_REF_PARAM_FUNCS, _GB_REF_PARAM_TYPES = _build_ref_tables()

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

_NON_POINTER_LOCAL_KINDS = frozenset(('value', 'array', 'fnptr'))





_DECL_KEYWORDS = frozenset(('return', 'goto', 'case', 'delete', 'new', 'else', 'sizeof'))




def _split_top_commas(s):
    parts, depth, cur = [], 0, []
    for ch in s:
        if ch in '(<[':
            depth += 1
        elif ch in ')>]':
            depth -= 1
        if ch == ',' and depth == 0:
            parts.append(''.join(cur))
            cur = []
        else:
            cur.append(ch)
    if cur:
        parts.append(''.join(cur))
    return parts

def _build_var_types(code, ctx):
    """Map local/param names to declared types for pointer-ness decisions.
    批 8 修（vt 跨函数混淆）：同名多 kind ⇒ 标 ambiguous（判别保守 False——
    不按别的函数的声明裁决本函数表达式）。"""
    vt = {}
    # fnptr locals:  int ( **v12)(CEffect *, int);
    # [F84扩 2026-11-13] 容调用约定词: void (__thiscall ***v5)(_DWORD, _DWORD)
    # (free_functions 16处/StateUI/LineupComp 主战场声明形态, 旧正则 NO MATCH
    # ⇒ F84 在最多错的单元静默失效——对抗复核 Q5 定谳)
    for m in re.finditer(r'^\s+([A-Za-z_]\w*)\s*\(\s*(?:(?:__thiscall|__cdecl|__stdcall|__fastcall)\s+)?(\*+)\s*(\w+)\s*\)\s*\(([^()]*)\)\s*;',
                         code, re.M):
        vt[m.group(3)] = {'kind': 'fnptr', 'ret': m.group(1).strip(),
                          'params': m.group(4), 'stars': len(m.group(2))}
    # pointer locals:  UIButton *pButton;  unsigned char *v2;
    for m in re.finditer(r'^\s+((?:(?:unsigned|signed|const|struct|class|enum)\s+)*[A-Za-z_]\w*)'
                         r'\s*(\*+)\s*(\w+)\s*;', code, re.M):
        if m.group(1) not in _DECL_KEYWORDS:
            vt.setdefault(m.group(3), {'kind': 'ptr', 'base': m.group(1),
                                       'stars': len(m.group(2))})
    # value locals:  int v10;  unsigned long v3;  unsigned long reg_EDI = 0;（含初始化）
    # 批 7（2026-09-29）：初始化形补——F83 注入的 `unsigned long reg_X = 0;` 此前不入 vt
    # ⇒ reg_ 族 C2440 精确铸不触发（三判别器仅 vt 间隙，实测定位）
    for m in re.finditer(r'^\s+((?:(?:unsigned|signed|const|struct|class|enum)\s+)*[A-Za-z_]\w*)'
                         r'\s+(\w+)\s*(?:=\s*[^;]+)?;', code, re.M):
        if m.group(1) not in _DECL_KEYWORDS:
            vt.setdefault(m.group(2), {'kind': 'value', 'base': m.group(1), 'stars': 0})
    # array locals:  unsigned long v10[4];  (element type = base)
    for m in re.finditer(r'^\s+((?:(?:unsigned|signed|const|struct|class|enum)\s+)*[A-Za-z_]\w*)'
                         r'\s+(\w+)\s*\[[^\]]+\]\s*;', code, re.M):
        if m.group(1) not in _DECL_KEYWORDS:
            vt.setdefault(m.group(2), {'kind': 'array', 'base': m.group(1), 'stars': 0})
    # parameters from ctx.sig: "... __cc(Cls *this, int nVal)"
    sig = getattr(ctx, 'sig', '') or ''
    pm = re.search(r'__(?:thiscall|cdecl|stdcall)\s*(?:[A-Za-z_][\w:]*\s*)?\((.*)\)\s*$', sig)
    if pm:
        for p in _split_top_commas(pm.group(1)):
            p = p.strip()
            if not p or p == 'void':
                continue
            nm = re.search(r'(\w+)\s*(?:\[[^\]]*\])?\s*$', p)
            if not nm:
                continue
            name = nm.group(1)
            if name == 'this':
                continue  # `this` is never an assignable local; assigning to
                # it (Hex-Rays ctor artifact) must stay uncast
            # base = param text without the name (else the name leaks into
            # synthesized casts, e.g. `(Cls *this *)`)
            base = p[:nm.start()].strip() or p
            # array params decay to pointers
            is_ptr = '*' in p or '[' in p
            vt.setdefault(name, {'kind': 'ptr' if is_ptr else 'value',
                                 'base': base, 'stars': max(p.count('*'), 1)})
    return vt

import os
import json as _json

_MEMBER_TYPE_CACHE = None
_GAME_METHOD_PARAMS_CACHE = None


def _game_method_params():
    """name -> list of parameter-type lists from game struct annotations.

    The gbengine registry also emits arity-insensitive bare-name keys; a bare
    key such as ``GetPosition`` would otherwise rewrite a game method call
    (e.g. ``RoleSystem::GetPosition(float*, int)``) using the gbengine
    reference signature.  These are game-owned methods and must not be
    governed by the gbengine table.  Lazy + cached; read via annotation_view.
    """
    global _GAME_METHOD_PARAMS_CACHE
    if _GAME_METHOD_PARAMS_CACHE is None:
        try:
            import annotation_view as _av
        except ImportError:  # pragma: no cover - package/script dual entry
            from pipeline.gen import annotation_view as _av
        out = {}
        root = _av.structs_dir()
        for _path, d in _av.iter_structs(root):
            for _addr, m in (d.get('methods') or {}).items():
                if not isinstance(m, dict):
                    continue
                name = m.get('name')
                if not name:
                    continue
                params = (m.get('sig_model') or {}).get('params') or []
                out.setdefault(name, []).append(params)
        _GAME_METHOD_PARAMS_CACHE = out
    return _GAME_METHOD_PARAMS_CACHE


def _bare_ref_name_shadowed_by_game(name, ref_indices):
    """True when a game annotation has a same-name method whose ref slot is
    not a reference (or is absent).  A bare gbengine key is unsafe then."""
    methods = _game_method_params().get(name)
    if not methods:
        return False
    if isinstance(ref_indices, dict):
        indices = set()
        for idxmap in ref_indices.values():
            indices.update(idxmap)
    else:
        indices = set(ref_indices)
    for params in methods:
        for i in indices:
            t = ''
            if i < len(params) and isinstance(params[i], dict):
                t = str(params[i].get('type') or '').strip()
            if not t.endswith('&'):
                return True
    return False


def _member_type_index():
    """成员名 → 类型 映射(来自注解 structs jsons, 惰性一次)——Case 4 终端证据源。"""
    global _MEMBER_TYPE_CACHE
    if _MEMBER_TYPE_CACHE is None:
        try:
            import annotation_view as _av
        except ImportError:  # pragma: no cover - 包/脚本双入口
            from pipeline.gen import annotation_view as _av
        idx = {}
        root = _av.structs_dir()
        # 原实现用 glob.glob（未排序）且 setdefault 的首见类型胜出：保留遍历顺序。
        for p in _av.iter_struct_files(root, sort=False):
            try:
                d = _json.load(open(p, encoding='utf-8'))
            except Exception:
                continue
            for k, v in (d.get('known_members') or {}).items():
                if isinstance(v, dict) and v.get('name'):
                    t = str(v.get('type') or '').strip()
                    if t:
                        idx.setdefault(v['name'], t)
        _MEMBER_TYPE_CACHE = idx
    return _MEMBER_TYPE_CACHE


def _fix_single_ref_arg(arg, vt=None, ref_type=None):
    """Fix a single argument for a reference parameter.

    Case 1: starts with '&'  → strip '&'
    Case 2: cast-to-pointer  → add '*' before the cast: (T*)x → *(T*)x
    Case 2b (F81): `*IDA-artifact global` with known ref type → *(T *)&global
    Case 3: plain identifier  → add '*':  pBox → *pBox  **only with evidence**

    Case 3 evidence gate (F1a).  Case 3 used to fire on the *text shape*
    alone (`^\\s*\\w+\\s*$`), which double-applies the `&`-strip that stage 3
    already performed on the SAME table:

        decomp `Rotate(v10, &v15)`  --stage3 Case1-->  `Rotate(v10, v15)`
                                    --stage5 Case3-->  `Rotate(v10,  *v15)`  (C2100)

    The generated text carries a reproducible fingerprint of this: the extra
    `', '` separator emitted by `_fix_ref_params` plus Case 3's preserved
    leading whitespace yields a DOUBLE space — `Rotate(v10,  *v15)`.  A
    decompiler-authored `*v15` would give a single space.

    The fix requires positive evidence from this function's own declarations
    (`_build_var_types`, the same table the C2440 fixer uses):

      * `ptr`               → keep the legacy `*`  (e.g. `Translate(*v5)`
                              where `gbVec3D *v5;` — genuinely a pointer)
      * `value`/`array`/
        `fnptr`             → leave the bare identifier alone.  `&`-stripping
                              is what produced this shape, so the reference
                              argument is the object itself (`Rotate(…, v15)`
                              with `struct gbVec3D v15; // BYREF`).
      * unknown (globals,
        members, …)         → keep the legacy `*` — conservative, no change.

    This is an equivalence-preserving transform, not invention: the verdict
    comes from declarations already present in the same function text.
    """
    arg_stripped = arg.lstrip()
    # [F1/F3 修 2026-11-02·对抗复核] 条件化包括号：仅顶层二元算符时包整体
    # 简单形不动（金测锁旧形）；深度内算符不触发（&f(a+b) / &arr[i+1]）
    # [F4 作用域] 仅 ref 实参位（左值绑定强制解引用，无值算术读法）
    def _has_toplevel_binop(s):
        depth = 0
        for ch in s:
            if ch in '([{':
                depth += 1
            elif ch in ')]}':
                depth -= 1
            elif depth == 0 and ch in '+-*/%':
                return True
        return False
    # Case 1: &arg → arg（仅 & 覆盖整个实参才剥；&X + N 形 → *(&X + N)）
    if arg_stripped.startswith('&') and not arg_stripped.startswith('&&'):
        rest = arg_stripped[1:]  # & 之后的部分
        if _has_toplevel_binop(rest):
            # & 不覆盖整个实参 → 整体解引用
            return arg_stripped[:1] + '*(' + rest + ')' if arg_stripped[0].isspace() else '*(' + rest + ')'
        return arg_stripped[1:]  # 全覆盖 → 剥 &
    # Case 2: cast-to-pointer  (Type *)expr  or  (Type *)__thiscall
    cast_m = re.match(r'^(\s*\([^)]*\*\)\s*)', arg)
    if cast_m:
        rest = arg[cast_m.end():]
        if _has_toplevel_binop(rest):
            # cast 未覆盖整个实参 → 包整体
            return '*(' + arg.strip() + ')'
        return '*' + arg  # 简单形保持
    # Case 2b (F81): `*无型数据全局` 作引用实参 —— Hex-Rays 对未定型 stru_/dword_
    # 等全局渲染裸解引用，MSVC6 的 T& 只绑同型左值 ⇒ C2100。用被调方 SDK 头的
    # 参数类型重写为 `*(T *)&全局`（同一对象的再解释绑定，语义等价）。
    deref_m = re.match(r'^\s*\*\s*((?:stru|byte|word|dword|flt|dbl|unk)_[0-9A-Fa-f]+)\s*$', arg)
    if deref_m and ref_type:
        return '*(%s *)&%s' % (ref_type, deref_m.group(1))
    # Case 3a: pointer arithmetic on a local pointer (`p + 1`) for a reference
    # parameter.  Evidence: the local is declared as a pointer in this
    # function; taking a reference to the addressed element is `*(p + 1)`.
    # gbRay::IsColTriangle(&v7[1], ...) is decompiled as `v7+1` and previously
    # required a per-function c2664 refexpr rule.
    arith_m = re.match(r'^(\s*)(\w+)\s*([+-])\s*([0-9]+)\s*$', arg)
    if arith_m:
        _kind = (vt.get(arith_m.group(2)) or {}).get('kind')
        if _kind == 'ptr':
            return arith_m.group(1) + '*(' + arg.strip() + ')'
    # Case 3: plain identifier (simple variable name, NOT numeric constants)
    ident_m = re.match(r'^(\s*)(\w+)\s*$', arg)
    if ident_m and not ident_m.group(2).isdigit():
        vt = vt or {}
        kind = (vt.get(ident_m.group(2)) or {}).get('kind')
        if kind in _NON_POINTER_LOCAL_KINDS:
            # Positive evidence this is not a pointer: the `&` stage 3 removed
            # was the reference-taking one.  Leave the object expression.
            # 【批 E】array 形补 [0]（Camera:165 pTarget gbVec3D[2]→gbVec3D& C2664
            # 缺角）：数组实参绑引用=首元素绑定，`arg[0]` 与基址传递字节等价。
            if kind == 'array':
                return ident_m.group(1) + ident_m.group(2) + '[0]'
            return arg
        # F81b: the identifier is an already-typed global - decide based on the emitted type. Example: stru_17A7E78 is
        # `struct gbVec3D` in globals.h (object not pointer), and the reference binding of Rotate(_, gbVec3D&)
        # wants the object itself => bare name; only pointer slots (`T *`) get `*` added.
        if ref_type:
            _gt = (store.global_types.get(ident_m.group(2)) or '').strip()
            if _gt:
                _norm = lambda t: re.sub(r'^(?:struct|class|enum|union)\s+', '', t.strip())
                if not _gt.endswith('*') and _norm(_gt) == _norm(ref_type):
                    return arg  # object-type global: bare name binds reference
                # 【批 E】全局数组型→引用参：`gbVec3D [2]` 形补 [0]（同局部 array 分支）
                if re.match(r'^%s\s*\[[0-9]+\]$' % re.escape(_norm(ref_type)), _norm(_gt)):
                    return ident_m.group(1) + ident_m.group(2) + '[0]'
                if _gt.endswith('*'):
                    return ident_m.group(1) + '*' + ident_m.group(2)
        return ident_m.group(1) + '*' + ident_m.group(2)
    # Case 4 (W2 2026-11-25): 值参槽渲染的解引用拷贝形 *(lvalue 链) → lvalue 链。
    # 根因: parse_decl 无法持 ref(实证: 'gbVec3D const &' parse → 'const gbVec3D *')
    # ⇒ IAT 槽为值/指针形 ⇒ hexrays 渲染 *(obj) 拷贝形; 编译头为 T& ⇒ 对象本身绑定。
    # 4a: *(chain) 终端为值型成员(证据=_member_type_index 非指针) → 剥解引用
    # 4b: *(chain + N) → ((T *)&chain)[N] —— 邻接元素绑定, 批 E array[0] 先例的
    #     指针算术形(语义等价: 基址+N*sizeof(T) 的引用绑定)
    deref_chain_m = re.match(r'^\s*\*\s*\(\s*(.+?)\s*\)\s*$', arg)
    if deref_chain_m and ref_type:
        inner = deref_chain_m.group(1)
        # [C2664 修 2026-12-02 #320] inner 是 cast-to-pointer 时不是「lvalue 链」：
        # `*((gbVec3D *)&x)` 是 Case2 刚生成的解引用，Case4 再剥 * 会把引用实参
        # 退回指针（Camera.cpp:221/RoleCamera.cpp:174 实证 C2664）。cast 形 fail-safe 保留。
        if re.match(r'^\s*\(', inner):
            return arg
        _norm_t = lambda t: re.sub(r'^(?:struct|class|enum|union)\s+', '', t.strip())
        plus_m = re.match(r'^(.+?)\s*\+\s*([0-9]+)\s*$', inner)
        if plus_m:
            chain, k = plus_m.group(1).strip(), int(plus_m.group(1) and plus_m.group(2))
            term = re.split(r'->|\.', chain)[-1].strip()
            _t = _norm_t(_member_type_index().get(term, ''))
            if _t == _norm_t(ref_type) and k >= 0:
                return '((%s *)&%s)[%d]' % (_norm_t(ref_type), chain, k)
            return arg  # 证据不足 fail-safe
        term = re.split(r'->|\.', inner)[-1].strip()
        _t = _norm_t(_member_type_index().get(term, ''))
        if _t and not _t.endswith('*'):
            return inner  # 值型对象本身绑引用 → 剥解引用
        return arg  # 未知终端 fail-safe
    # Unknown pattern — leave unchanged to be safe
    return arg

def _fix_ref_params(code, ctx=None):
    """Fix arguments passed to functions that take reference params.

    Two cases handled:
    1. Hex-Rays outputs &arg for reference params  → strip &:
       obj->Translate(&vec)   → obj->Translate(vec)
    2. Hex-Rays passes a pointer/cast-pointer to a reference param → add *:
       obj->GetAABBox(pBox)   → obj->GetAABBox(*pBox)
       obj->Translate((T*)&x) → obj->Translate(*(T*)&x)

    `ctx` is threaded in only to supply local-declaration evidence for the
    Case 3 gate in `_fix_single_ref_arg`; omitting it degrades to the legacy
    (evidence-free) behaviour.
    """
    vt = _build_var_types(code, ctx) if ctx is not None else {}
    for func_name, ref_indices in _GB_REF_PARAM_FUNCS.items():
        # A bare gbengine name must not rewrite a same-named game method whose
        # annotation does not have a reference at the same slot (e.g.
        # RoleSystem::GetPosition(float*, int) was having `&` stripped by the
        # gbSound3DNode::GetPosition(gbVec3D&) bare key).
        if '::' not in func_name and _bare_ref_name_shadowed_by_game(func_name, ref_indices):
            continue
        # B 修：限定键（`Cls::fn`）与裸名双形——限定形按全名匹配（类消歧），
        # 元数感知值（dict{arity:set}）按实参数选位（gbMatrixStack::Rotate 双载）
        if '::' in func_name:
            pattern = re.escape(func_name) + r'\s*\('
        else:
            pattern = r'(?:->|::|\.)' + re.escape(func_name) + r'\s*\('
        pos = 0
        result = []
        while True:
            m = re.search(pattern, code[pos:])
            if not m:
                result.append(code[pos:])
                break
            call_start = pos + m.end()
            result.append(code[pos:call_start])
            depth = 1
            arg_start = call_start
            arg_idx = 0
            i = call_start
            # B 修：元数预数（dict 形 ref_indices 需 arity 定位）
            if isinstance(ref_indices, dict):
                _d, _j, _na = 1, call_start, 1
                while _j < len(code) and _d > 0:
                    _c = code[_j]
                    if _c == '(':
                        _d += 1
                    elif _c == ')':
                        _d -= 1
                    elif _c == ',' and _d == 1:
                        _na += 1
                    _j += 1
                ref_positions = ref_indices.get(_na, set())
            else:
                ref_positions = ref_indices
            while i < len(code) and depth > 0:
                ch = code[i]
                if ch == '(':
                    depth += 1
                elif ch == ')':
                    depth -= 1
                    if depth == 0:
                        arg = code[arg_start:i]
                        if arg_idx in ref_positions:
                            # [L-VAR 2026-11-11] ref_type 查表加裸名回退——
                            # _GB_REF_PARAM_TYPES 键为裸名 ('Rotate',1)（AAU/ABU 证据
                            # 记录在方法本体，与调用点限定与否无关）；限定名
                            # 'gbMatrixStack::Rotate' 直接 get 落空 ⇒ ref_type=None
                            # ⇒ F81b 全局对象分支被跳过 ⇒ 保守加 * ⇒ stru_ 结构对象
                            # 解引用 C2100（CEffCylinder/CEffGrid/CEffect Rotate 族实证）。
                            _rt = (_GB_REF_PARAM_TYPES.get((func_name, arg_idx))
                                   or _GB_REF_PARAM_TYPES.get((func_name.split('::')[-1], arg_idx)))
                            arg = _fix_single_ref_arg(arg, vt, ref_type=_rt)
                        result.append(arg)
                        result.append(')')
                        break
                elif ch == ',' and depth == 1:
                    arg = code[arg_start:i]
                    if arg_idx in ref_positions:
                        arg = _fix_single_ref_arg(arg, vt, ref_type=_GB_REF_PARAM_TYPES.get((func_name, arg_idx)))
                    result.append(arg)
                    result.append(', ')
                    arg_idx += 1
                    arg_start = i + 1
                i += 1
            pos = i + 1
        code = ''.join(result)
    # [退役 2026-11-11] _tail_000 兼容折叠（stage3:2248 原件随迁）已删除。
    #   垫片生命周期考证: 2026-10-28 落地时 blob 头尚未声明 _tail_000 成员 ⇒
    #   `X->_tail_000` 是 C2039，折叠成 `*(void**)(X)` 裸解引用救编译。
    #   如今 ida_structs 的 blob 结构(RT 4292/CEffMgr 43312 等唯一成员
    #   `_BYTE _tail_000[N]@+0`)已由 emit_headers 原生发射进头文件，
    #   `X->_tail_000` 数组衰减原生可编译且忠实 Hex-Rays 本意；
    #   折叠反而 ①制造 C2440 void*（strcpy ×15 实证）②把"传缓冲地址(衰减)"
    #   腐蚀成"传偏移0处指针值(解引用)"——语义级破坏。97 站点全部有原生等价
    #   (`*(_DWORD *)X->_tail_000` 衰减+显式cast 同语义原生合法)，
    #   故按"annotation 标对了就不需要变换"原则消灭本垫片。
    #
    # [L-TAILADDR 2026-11-11] _tail_000 无名区取址律（替代已退役的 *(void**) 解引用折叠）。
    #   _tail_000 是 Hex-Rays 对"偏移 0 无名字节区"的 token，两种存在形态：
    #   ① blob 结构(RT 4292/CEffMgr 43312)：ida_structs 已声明 `_BYTE _tail_000[N]@+0`，
    #     `X->_tail_000` 无下标=数组衰减=对象地址；头文件已原生发射，编译自洽。
    #   ② vptr 类(gbGfxManager ×42 实证)：偏移 0 是编译器隐式 vptr 槽，C++ 对象模型
    #     无成员名可声明（声明偏移 0 成员会推移全布局，annotation 不可修——与
    #     P-A21 `__vftable` 同族的已证不可约性）。
    #   两形态下 `X->_tail_000`（无下标取址形态）的值恒等 `(char *)X`：
    #   ①=缓冲首址(=对象首址)，②=vptr 槽地址(=对象首址)。
    #   修: 渲染为 `((char *)X)`——①与原生衰减逐位等价，②取 vptr 槽地址。
    #   旧折叠 `*(void**)(X)` 是解引用（读偏移 0 的值），与 Hex-Rays 取址本意相反，
    #   且制造 C2440 void* ×15（strcpy 族实证）——2026-11-11 退役。
    #   边界安全普查(asm/pal3/decomp 3675 文件全量): 无 `&X->_tail_000` 无下标
    #   取址上下文(0 站)、无 sizeof 上下文(0 站)；带下标形态(1090+252 站)不触发
    #   本律、走头文件原生成员访问；dot 无下标 5 站由 L-TAILADDR-DOT 兄弟律覆盖。
    code = re.sub(r'\b((?:this->)?[A-Za-z_]\w*(?:\.\w+)*)->_tail_000\b(?!\[)', r'((char *)\1)', code)
    # [L-TAILADDR-DOT] 值对象形态 `obj._tail_000`(无下标)——成员地址=对象地址。
    code = re.sub(r'\b([A-Za-z_]\w*(?:\.\w+)*)\._tail_000\b(?!\[)', r'((char *)&\1)', code)
    return code
