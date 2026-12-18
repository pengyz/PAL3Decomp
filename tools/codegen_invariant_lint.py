#!/usr/bin/env python3
"""生成源「跨变换不变量」门禁（codegen invariant lint）。

## 为什么需要这个门禁（2026-10-19 复盘结论）

本仓 codegen 的缺陷不是零散 bug，而是**同构的机制缺陷**：每个变换把构造
"搬进新上下文"，只保局部正确，不保旧上下文的不变量。本次会话亲历 4 例连环：

| 修复 | 搬动 | 丢失的不变量 | 后果 |
|---|---|---|---|
| C2011 hoist | 定义 → 共享头 | 声明依赖（fwd/include）| C2501 430 + C2143 224 + C2146 218 |
| C2273 限定 this | `Cls()` → `this->Cls::Cls()` | C++ 合法性 | C2059 585 |
| C2039 union 包裹 | 数组成员 → union 值成员 | 可索引性 | C2440 + C2228 |
| F83 reg 提升 | 寄存器 → `unsigned long` 变量 | 值的种类（可作指针）| C2227 33 |

共同形式：`变换 T` 在旧上下文 C 中正确，但 T 的产物被放进新上下文 C′，
C′ 缺少 C 提供的性质 P ⇒ 不成立。**管线只校验 T 的局部正确性，从不校验 P 保持。**

本门禁把 P 显式化并自动校验，让新形态在**到达编译器之前**被拦下，
而不是靠 MSVC 报错后逐个形态打补丁。

## 不变量（当前两条，均可加）

I1. `reg_XXX` 若声明为标量（`unsigned long reg_X = 0;`），则不得被当指针使用
    （`reg_X->member` / `*reg_X`）。寄存器伪值可以是整数或地址，声明成标量后
    指针用法必然非法 ⇒ C2227 / C2100。
I2. 类型名不得出现在成员位（`x->ClassName`）。合法例外：`x->Cls::Method()`
    （限定调用）与 `x->~Cls()`（dtor）。

## 制式

- **棘轮**：不追溯存量，只禁止新增（与 compile_regression / link_probe 一致）
- `--baseline` 打印/刷新基线；`--advisory` 恒 exit 0（存量清零前的过渡态）
- 纯函数实现（R15：tests/test_codegen_invariant_lint.py 覆盖各形态）
"""
import argparse
import json
import os
import re
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
PROJECT_ROOT = os.path.dirname(HERE)
SRC_DIR = os.path.join(PROJECT_ROOT, 'pal3', 'src')
BASELINE = os.path.join(PROJECT_ROOT, 'data', 'status',
                        'codegen_invariant_baseline.json')

# ---------------------------------------------------------------- 纯函数部分

# I1: reg_ 变量的标量声明
_RE_REG_SCALAR_DECL = re.compile(
    r'\b(?:unsigned\s+long|int|_DWORD|unsigned\s+int)\s+(reg_[A-Z]\w*)\s*=\s*0\s*;')
# I1: reg_ 变量被当指针用 —— `reg_X->` 或明确解引用 `*reg_X`
_RE_REG_ARROW = re.compile(r'\b(reg_[A-Z]\w*)\s*->')
# 解引用：`*reg_X` —— 是否真为解引用由 prev_nonspace() 判定（排除乘法）
_RE_REG_DEREF = re.compile(r'\*\s*(reg_[A-Z]\w*)\b')

# I2: `->TypeName` 且后面不是 `::` 也不是 `~`（限定调用/dtor 合法）
_RE_ARROW_TYPE = re.compile(r'->\s*([A-Z]\w*)\s*(?!::)')


def mask_strings_comments(src):
    """把字符串/字符字面量与注释替换成等长占位（保持偏移不变）。

    等价变换：只抹内容不改长度 ⇒ 报错行列号仍准确。
    """
    out = list(src)
    n = len(src)
    i = 0
    while i < n:
        c = src[i]
        # 行注释
        if c == '/' and i + 1 < n and src[i + 1] == '/':
            j = src.find('\n', i)
            j = n if j == -1 else j
            for k in range(i, j):
                out[k] = ' '
            i = j
            continue
        # 块注释
        if c == '/' and i + 1 < n and src[i + 1] == '*':
            j = src.find('*/', i + 2)
            j = n if j == -1 else j + 2
            for k in range(i, j):
                if out[k] != '\n':
                    out[k] = ' '
            i = j
            continue
        # 字符串 / 字符字面量
        if c in ('"', "'"):
            q = c
            j = i + 1
            while j < n:
                if src[j] == '\\':
                    j += 2
                    continue
                if src[j] == q:
                    j += 1
                    break
                j += 1
            for k in range(i, min(j, n)):
                if out[k] != '\n':
                    out[k] = ' '
            i = j
            continue
        i += 1
    return ''.join(out)


def prev_nonspace(masked, pos):
    """返回 pos 之前最近的**非空白**字符（跳过行内空白），行首返回 ''。"""
    i = pos - 1
    while i >= 0 and masked[i] in ' \t':
        i -= 1
    return masked[i] if i >= 0 else ''


def is_deref_context(masked, star_pos):
    """`*` 是否为解引用（而非乘法）。

    判据：前一个非空白字符若为标识符字符 / `)` / `]`，说明左边有操作数
    ⇒ 是二元乘法；否则是前缀解引用。
    """
    ch = prev_nonspace(masked, star_pos)
    if ch == '' :
        return True                 # 行首/块首 ⇒ 解引用
    if ch in ')]':
        return False
    if ch.isalnum() or ch == '_':
        return False
    return True


def find_reg_ptr_use_violations(src):
    """I1：返回 [(line, kind, name)]，kind ∈ {'arrow','deref'}。

    只对**标量声明**的 reg_ 变量报；`Cls *reg_X = this;` 的指针声明不报
    （F83 的类特化路径本就声明成指针）。
    """
    masked = mask_strings_comments(src)
    scalar = set(_RE_REG_SCALAR_DECL.findall(masked))
    if not scalar:
        return []
    hits = []
    for m in _RE_REG_ARROW.finditer(masked):
        nm = m.group(1)
        if nm in scalar:
            hits.append((masked.count('\n', 0, m.start(1)) + 1, 'arrow', nm))
    for m in _RE_REG_DEREF.finditer(masked):
        nm = m.group(1)
        if nm not in scalar:
            continue
        if not is_deref_context(masked, m.start()):
            continue                # 二元乘法，非解引用 ⇒ 不报
        hits.append((masked.count('\n', 0, m.start(1)) + 1, 'deref', nm))
    return hits


def find_type_in_member_position(src, type_names):
    """I2：返回 [(line, type_name)] —— `x->TypeName` 且 TypeName 是已知类型名。

    合法例外：`x->Cls::Method()`（后跟 `::`）与 `x->~Cls()`（前置 `~`）。
    """
    if not type_names:
        return []
    masked = mask_strings_comments(src)
    hits = []
    for m in _RE_ARROW_TYPE.finditer(masked):
        nm = m.group(1)
        end = m.end(1)
        # [误报修 2026-10-19·当场读抓获] 贪婪回溯会产生**前缀匹配**：
        #   `->RenderTarget3::X()` 中 `([A-Z]\w*)` 可回溯成 `RenderTarget`，
        #   于是 `(?!::)` 落在 `3::` 上而“通过”，误判为「型名进成员位」。
        #   实测 37 处全为此类误报（真实行均为合法限定调用
        #   `->RenderTarget2::Update()` 形）。判据：捕获名后必须是词边界。
        if end < len(masked) and (masked[end].isalnum() or masked[end] == '_'):
            continue
        if nm not in type_names:
            continue
        # dtor：`->~Cls`
        if m.start() >= 1 and masked[m.start() - 1] == '~':
            continue
        # 限定调用：`->Cls::Method`
        tail = masked[m.end(1):m.end(1) + 2]
        if tail.startswith('::'):
            continue
        # 模板限定调用：`->CTaskTpl<A, B>::Method`（模板实参可嵌套尖括号）
        # 实测 2026-12-18：`v2->CTaskTpl<tagEffTaskParam, _CEffCylinder_cb>::AddSubTask(...)`
        # 捕获 `CTaskTpl` 后跟 `<`，既非 `::` 也非词内字符 ⇒ 原判据误报 type_in_member。
        if end < len(masked) and masked[end] == '<':
            depth = 0
            k = end
            while k < len(masked):
                if masked[k] == '<':
                    depth += 1
                elif masked[k] == '>':
                    depth -= 1
                    if depth == 0:
                        break
                k += 1
            if depth == 0 and k < len(masked):
                after = masked[k + 1:k + 1 + 2]
                if after.startswith('::'):
                    continue
        hits.append((masked.count('\n', 0, m.start(1)) + 1, nm))
    return hits


# I3: 成员函数被「无限定名」调用，且实参 = 声明实参 + 1 ⇒ receiver 未解析
# 病灶（2026-10-20 定层实证）：
#   `MoveToAbsolute(this->m_pCBSystem->m_pUI->m_pRoleStateMP[0], LODWORD(v11)-168, v19-128);`
#   —— 第一个实参是**收件人**（UIScene*），但调用名无限定 ⇒ MSVC 把它绑到当前类的
#   2 参同名成员 `CCBStage::MoveToAbsolute(int,int)` ⇒ C2660 "does not take 3 parameters"。
#   实测该族 87 条（C2660 全部）。decomp 原文是 `Name(recv, a, b)`（自由函数形），
#   codegen 的 oop 变换**未解析出 receiver**。
# 判据：调用名 = 某类成员名，且实参个数 = 该成员声明实参个数 + 1。
# 保守面：只报「实参恰好多 1」这一形态（若多 2/3 则可能是真实歧义，不判）。
# 允许行尾 `// ...` 注释（生成头常带 `// 0xADDR`）——否则 MoveToAbsolute 等全漏
_RE_MEMBER_DECL = re.compile(
    r'^\s*(?:[A-Za-z_][\w:<>,\s\*&]*?)\s+([A-Za-z_]\w*)\s*\(([^)]*)\)\s*;'
    r'(?:\s*//[^\n]*)?\s*$',
    re.M)
_CLASS_OPEN = re.compile(r'^\s*(?:class|struct|union)\s+([A-Za-z_]\w*)[^;{]*\{\s*$', re.M)


def _match_paren(src, i):
    """src[i] == '(' ⇒ 返回配对 ')' 之后的位置；失败返回 -1。"""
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


def _count_top_level_commas(text):
    """顶层逗号计数（跳过 ()/<>/[] 内部）。空串返回 0 个实参。"""
    if not text.strip():
        return 0
    d_p = d_a = d_t = 0
    commas = 0
    for ch in text:
        if ch == '(':
            d_p += 1
        elif ch == ')':
            d_p -= 1
        elif ch == '[':
            d_a += 1
        elif ch == ']':
            d_a -= 1
        elif ch == '<':
            d_t += 1
        elif ch == '>':
            # [bug修 2026-10-20] `->` 里的 `>` 会使 d_t 下穿负数 ⇒ 之后顶层逗号全被吞
            # （实测 `a->b[0], c, d` 只数出 1 个实参）。模板深度不得为负。
            d_t = d_t - 1 if d_t > 0 else 0
        elif ch == ',' and d_p == 0 and d_a == 0 and d_t == 0:
            commas += 1
    return commas + 1


def collect_member_arities(hdr_dirs):
    """从生成头收集成员函数：返回 {类名: {函数名: set(实参个数)}}。"""
    arities = {}
    for d in hdr_dirs:
        for root, _dirs, files in os.walk(d):
            for f in files:
                if not f.endswith('.h'):
                    continue
                try:
                    with open(os.path.join(root, f), encoding='utf-8',
                              errors='replace') as fh:
                        txt = fh.read()
                except OSError:
                    continue
                masked = mask_strings_comments(txt)
                # 类作用域：`class X {` / `struct X {` 起，到 `};` 止
                cur_cls = None
                depth = 0
                for ln in masked.split('\n'):
                    om = _CLASS_OPEN.match(ln)
                    if om and depth == 0:
                        cur_cls = om.group(1); depth = 1
                        continue
                    if cur_cls is not None:
                        depth += ln.count('{') - ln.count('}')
                        if depth <= 0:
                            cur_cls = None; depth = 0
                            continue
                    dm = _RE_MEMBER_DECL.match(ln)
                    if not (cur_cls and dm):
                        continue
                    nm, params = dm.group(1), dm.group(2)
                    if nm in ('if', 'for', 'while', 'switch', 'return',
                              'sizeof', 'catch'):
                        continue
                    if '(' in params:      # 函数指针型声明
                        continue
                    n = _count_top_level_commas(params)
                    if re.search(r'\bthis\b', params):
                        n -= 1
                    arities.setdefault(cur_cls, {}).setdefault(
                        nm, set()).add(max(n, 0))
    return arities


# 调用站：行首/`=`/`;`/`{`/`}`/`return` 之后的**无限定**名字 + `(`
# 行首也要命中：原 `(?:...|(?<=[;{}=]))` 里的 `^` 无 re.M ⇒ 跨行语句全漏。
# 用 `\n` 加入 lookbehind 字符类，语句起点即可命中。
_RE_UNQUAL_CALL = re.compile(
    r'(?:(?<=^)|(?<=[;{}\n=]))[ \t]*([A-Za-z_]\w*)[ \t]*\(')
_NON_CALL_KEYWORDS = {
    'if', 'for', 'while', 'switch', 'return', 'sizeof', 'catch', 'else',
    'do', 'new', 'delete', 'goto', 'case', 'typeof', '__asm', 'defined',
}


def _split_top_level_args(text):
    """按顶层逗号切分实参（用于计数与首参提取）。"""
    args, cur, d_p, d_a, d_t = [], [], 0, 0, 0
    for ch in text:
        if ch == '(':
            d_p += 1
        elif ch == ')':
            d_p -= 1
        elif ch == '[':
            d_a += 1
        elif ch == ']':
            d_a -= 1
        elif ch == '<':
            d_t += 1
        elif ch == '>':
            d_t = d_t - 1 if d_t > 0 else 0   # 同上：`->` 不得让深度下穿
        if ch == ',' and d_p == 0 and d_a == 0 and d_t == 0:
            args.append(''.join(cur)); cur = []
            continue
        cur.append(ch)
    if cur:
        args.append(''.join(cur))
    return args


# I4: 占位型 token 进入指针/字符串消费位（DATA 主族的直接检测）
# 病灶（2026-10-20 归因实证，DATA 类）：
#   `strcpy(dst, &g_PlayerAttBuffer._todo_074[140]);`  —— `_todo_074` 是未知区占位成员
#   （型 `_BYTE[]`），却被当 `char*` 消费 ⇒ C2664 uchar*->char* ×65
#   `UIStatic.m_textx/m_texty` 声明 `void*` 而实为 `char*` ⇒ C2664 void*->const char* ×33
# 判据：已知字符串/缓冲区消费函数的实参里出现占位名 token ⇒ 违反。
# 占位名（codegen/annotation 的"不知道"标记）：
#   `_todo_*` `m_nTodo_*` `_tail_*` `_gap_*` `_unk_*` `_field_*` `reg_*`
#   及 IDA 地址名 `byte_/dword_/word_/unk_/flt_/dbl_/asc_/off_ + 十六进制`
#   及「误挂/待终审」假类型（gbVolumeModifier 等，见 attribution_clusters.json）
# [信噪比收窄 2026-10-20] 只报**字符串消费者**（要求 char* 形参）：
# memset/memcpy/memmove 接受 void* ⇒ 任何指针型都能过 ⇒ 不构成类型不匹配，
# 计入只会污染度量（实测 576 处里大部分是这类）。
_STR_CONSUMER = re.compile(
    r'\b(strcpy|strcat|strcmp|strncmp|stricmp|strlen|sprintf|snprintf|'
    r'wsprintf|_stricmp|_strnicmp|strncpy|_strdup)\s*\(')
_RE_PLACEHOLDER = re.compile(
    r'\b(?:_todo_[A-Za-z0-9_]*|m_nTodo_[A-Za-z0-9_]*|_tail_[A-Za-z0-9_]*|'
    r'_gap_[A-Za-z0-9_]*|_unk_[A-Za-z0-9_]*|_field_[A-Fa-f0-9]+|reg_[A-Z]\w*|'
    r'(?:byte|dword|word|unk|flt|dbl|asc|off|str|a)_[0-9A-Fa-f]{5,})\b')
# 已知「误挂/待终审」假类型（size≤4 空壳，_verdicts 自证）
_FAKE_TYPES = {
    'gbVolumeModifier', 'gbMeshData', 'gbSingleton_gbGfxManager_', 'gbSceneNode',
    'collision', 'gbFileStream', 'tagEffClass', 'gbRenderEffect_D3D',
    'SaleUI_SortData', 'MvcController', 'CEffTime', 'CFadeOutAlphaPolicy',
    'UIButton_UIBUTTON_STATE', 'CSimplePosPolicy',
}


def find_placeholder_in_str_pos(src):
    """I4：返回 [(line, consumer, placeholder)]。"""
    masked = mask_strings_comments(src)
    out = []
    for m in _STR_CONSUMER.finditer(masked):
        start = m.end() - 1
        end = _match_paren(masked, start)
        if end == -1:
            continue
        args_text = masked[m.end():end - 1]
        line_no = masked.count('\n', 0, m.start()) + 1
        for ph in _RE_PLACEHOLDER.findall(args_text):
            out.append((line_no, m.group(1), ph))
        for ft in _FAKE_TYPES:
            if re.search(r'\b' + re.escape(ft) + r'\b', args_text):
                out.append((line_no, m.group(1), ft))
    return out


def detect_enclosing_classes(src):
    """逐行推断当前函数所属类（形如 `Type Class::Name(...)` 的定义行）。"""
    masked = mask_strings_comments(src)
    out = []
    pat = re.compile(r'^\s*[\w:<>,\s\*&]*?\b([A-Za-z_]\w*)::[A-Za-z_]\w*\s*\(')
    for k, ln in enumerate(masked.split('\n')):
        m = pat.match(ln)
        out.append((k + 1, m.group(1) if m else None))
    return out


def find_receiver_unresolved_calls(src, member_arities):
    """I3（class-aware）：返回 [(line, name, call_arity, enclosing_decl)]。

    判据（三层，逐层排除误报）：
      (1) 调用名是**当前类**的成员；
      (2) 实参个数**不匹配**当前类任何声明（否则是合法无限定调用，如
          `Create__ovl_1(x)` 匹配 1 参重载 ⇒ 不报）；
      (3) 实参 - 1 **匹配**当前类某声明 ⇒ receiver 被当首实参传入，未被解析。
    病灶实证：`MoveToAbsolute(recv, a, b)` 在 CCBStage 内，CCBStage::MoveToAbsolute
    是 2 参 ⇒ 3 参绑不上 ⇒ C2660 "does not take 3 parameters"（实测 87 条）。
    """
    if not member_arities:
        return []
    masked = mask_strings_comments(src)
    # 逐行类作用域
    line_cls = detect_enclosing_classes(src)
    cls_at = {}
    cur = None
    for ln, c in line_cls:
        if c:
            cur = c
        cls_at[ln] = cur
    out = []
    for m in _RE_UNQUAL_CALL.finditer(masked):
        nm = m.group(1)
        if nm in _NON_CALL_KEYWORDS:
            continue
        line_no = masked.count('\n', 0, m.start(1)) + 1
        cls = cls_at.get(line_no)
        if not cls:
            continue
        decl = (member_arities.get(cls) or {}).get(nm)
        if not decl:
            continue
        start = m.end() - 1
        end = _match_paren(masked, start)
        if end == -1:
            continue
        args_text = masked[m.end():end - 1]
        n_args = _count_top_level_commas(args_text)
        if n_args in decl:
            continue                      # (2) 合法：匹配当前类某声明
        if (n_args - 1) not in decl:
            continue                      # (3) 也不是 receiver 形
        out.append((line_no, nm, n_args, sorted(decl)))
    return out


def collect_type_names(hdr_dirs):
    """从生成头收集类/结构/联合/typedef 名（供 I2 判定）。"""
    names = set()
    pat_def = re.compile(r'^\s*(?:class|struct|union)\s+([A-Za-z_]\w*)\s*(?::|\{)', re.M)
    pat_td = re.compile(r'^\s*typedef\s+[^;]*?\b([A-Za-z_]\w*)\s*;', re.M)
    for d in hdr_dirs:
        for root, _dirs, files in os.walk(d):
            for f in files:
                if not f.endswith('.h'):
                    continue
                try:
                    with open(os.path.join(root, f), encoding='utf-8',
                              errors='replace') as fh:
                        txt = fh.read()
                except OSError:
                    continue
                names.update(pat_def.findall(txt))
                names.update(pat_td.findall(txt))
    return names


def scan_files(src_dir, type_names, member_arities=None):
    """返回 {'reg_ptr_use': [...], 'type_in_member': [...], 'receiver_unresolved': [...]}"""
    out = {'reg_ptr_use': [], 'type_in_member': [], 'receiver_unresolved': [], 'placeholder_in_str_pos': []}
    for root, _dirs, files in os.walk(src_dir):
        for f in files:
            if not f.endswith('.cpp'):
                continue
            path = os.path.join(root, f)
            try:
                with open(path, encoding='utf-8', errors='replace') as fh:
                    src = fh.read()
            except OSError:
                continue
            rel = os.path.relpath(path, PROJECT_ROOT)
            for line, kind, nm in find_reg_ptr_use_violations(src):
                out['reg_ptr_use'].append(
                    {'file': rel, 'line': line, 'kind': kind, 'name': nm})
            for line, nm in find_type_in_member_position(src, type_names):
                out['type_in_member'].append(
                    {'file': rel, 'line': line, 'type': nm})
            if member_arities:
                for line, nm, ar, decl in find_receiver_unresolved_calls(
                        src, member_arities):
                    out['receiver_unresolved'].append(
                        {'file': rel, 'line': line, 'name': nm,
                         'call_arity': ar, 'decl_arities': decl})
            for line, consumer, ph in find_placeholder_in_str_pos(src):
                out['placeholder_in_str_pos'].append(
                    {'file': rel, 'line': line, 'consumer': consumer,
                     'placeholder': ph})
    return out


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--quiet', action='store_true')
    ap.add_argument('--advisory', action='store_true',
                    help='恒 exit 0（存量清零前的过渡态）')
    ap.add_argument('--baseline', action='store_true',
                    help='刷新棘轮基线（只在确认不是退化后手工执行）')
    ap.add_argument('--json', action='store_true')
    args = ap.parse_args()

    hdr_dirs = [
        os.path.join(PROJECT_ROOT, 'pal3', 'src'),
        os.path.join(PROJECT_ROOT, 'include', 'pal3'),
    ]
    type_names = collect_type_names(hdr_dirs)
    member_arities = collect_member_arities(hdr_dirs)
    res = scan_files(SRC_DIR, type_names, member_arities)

    cur = {
        'reg_ptr_use': len(res['reg_ptr_use']),
        'type_in_member': len(res['type_in_member']),
        'receiver_unresolved': len(res['receiver_unresolved']),
        'placeholder_in_str_pos': len(res['placeholder_in_str_pos']),
    }
    cur['total'] = sum(cur.values())

    base = {}
    if os.path.exists(BASELINE):
        try:
            with open(BASELINE, encoding='utf-8') as fh:
                base = json.load(fh).get('counts') or {}
        except (OSError, ValueError):
            base = {}

    if args.baseline:
        os.makedirs(os.path.dirname(BASELINE), exist_ok=True)
        with open(BASELINE, 'w', encoding='utf-8') as fh:
            json.dump({'counts': cur,
                       'note': 'codegen invariant lint ratchet baseline; '
                               'refresh only after confirming no real regression'},
                      fh, ensure_ascii=False, indent=2)
        print('baseline written: %s' % json.dumps(cur, ensure_ascii=False))
        return 0

    if args.json:
        print(json.dumps({'current': cur, 'baseline': base, 'detail': res},
                         ensure_ascii=False, indent=2))
    else:
        if not args.quiet:
            print('[I1] reg_ 标量声明被当指针用: %d' % cur['reg_ptr_use'])
            for it in res['reg_ptr_use'][:10]:
                print('     %s:%d  %s (%s)' % (it['file'], it['line'],
                                               it['name'], it['kind']))
            print('[I2] 类型名出现在成员位: %d' % cur['type_in_member'])
            for it in res['type_in_member'][:10]:
                print('     %s:%d  ->%s' % (it['file'], it['line'], it['type']))
            print('[I3] 成员名无限定调用（实参=声明+1，receiver 疑未解析）: %d'
                  % cur['receiver_unresolved'])
            print('[I4] 占位型进入字符串/缓冲区消费位: %d'
                  % cur['placeholder_in_str_pos'])
            for it in res['placeholder_in_str_pos'][:10]:
                print('     %s:%d  %s(%s)'
                      % (it['file'], it['line'], it['consumer'], it['placeholder']))
            for it in res['receiver_unresolved'][:10]:
                print('     %s:%d  %s(call=%d decl=%s)'
                      % (it['file'], it['line'], it['name'],
                         it['call_arity'], it['decl_arities']))

    # 棘轮判定：任一不变量计数超过基线 ⇒ 新增（fail）
    regressed = []
    for k in ('reg_ptr_use', 'type_in_member', 'receiver_unresolved', 'placeholder_in_str_pos', 'total'):
        old = base.get(k)
        if old is None:
            continue
        if cur[k] > old:
            regressed.append((k, old, cur[k]))

    if regressed and not args.advisory:
        print('\n[codegen-invariant] FAIL: 新增不变量破坏（棘轮基线被突破）')
        for k, old, new in regressed:
            print('  %s: %s -> %s (+%d)' % (k, old, new, new - old))
        print('  修好再跑；确属视野扩大（如新增编译单元）请显式 --baseline 重锚并写明理由。')
        return 1

    if regressed:
        print('\n[codegen-invariant] ADVISORY：棘轮被突破但不阻断（--advisory 模式）')
    else:
        print('\n[codegen-invariant] OK（无新增不变量破坏）')
    return 0


if __name__ == '__main__':
    sys.exit(main())
