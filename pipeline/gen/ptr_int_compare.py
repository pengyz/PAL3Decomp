"""#380 指针↔整数比较归一（唯一读点）。

C2446/C2040 的「pointer vs int」比较：不把指针强转成整数，而是把**整数一侧**
显式转成 `void *` 后再比较（位型等价、C++ 合法：void* 可与任意对象指针比较）。

类型判定只读注解（`data/annotations/globals.json` + `structs/*.json`）：
- `g_Name`：全局条目 type；
- `g_Name.member`：全局 type 是类名时，类成员表的 type；
- `(T *)expr` / `(T *)this->m`：指针；
- 其余（vN、`(unsigned long)…`、字面量、`(bool)…`）视为整数侧。
两侧都解析不出指针、或含 `::*`（成员函数指针）时不动。
"""
import json
import os
import re

_ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
try:
    import annotation_view as _av
except ImportError:  # pragma: no cover - 包/脚本双入口
    from pipeline.gen import annotation_view as _av
_GLOBALS = _av.annotation_json_path('globals.json')
_STRUCTS = _av.structs_dir()

_CACHE = {}


def _load():
    if _CACHE:
        return _CACHE
    globs = {}
    try:
        raw = json.load(open(_GLOBALS, encoding='utf-8'))
        for k, v in raw.items():
            if isinstance(v, dict) and v.get('name'):
                globs[v['name']] = v.get('type')
    except (OSError, json.JSONDecodeError):
        pass
    try:
        _ida = os.path.join(_ROOT, 'asm', 'pal3', 'ida_structs.json')
        _d = json.load(open(_ida, encoding='utf-8'))
        for _v in (_d.get('_globals') or {}).values():
            if isinstance(_v, dict) and _v.get('name'):
                _t = _v.get('type')
                globs.setdefault(_v['name'], 'void *' if _t == 'skip' else _t)
    except (OSError, json.JSONDecodeError):
        pass
    members = {}
    try:
        for fn in os.listdir(_STRUCTS):
            if not fn.endswith('.json'):
                continue
            cls = fn[:-5]
            try:
                d = json.load(open(os.path.join(_STRUCTS, fn), encoding='utf-8'))
            except (OSError, json.JSONDecodeError):
                continue
            table = {}
            src = d.get('known_members')
            if isinstance(src, dict):
                for mv in src.values():
                    if isinstance(mv, dict) and mv.get('name'):
                        table[mv['name']] = mv.get('type')
            for m in d.get('members') or []:
                if isinstance(m, dict) and m.get('name'):
                    table[m['name']] = m.get('type')
            members[cls] = table
    except OSError:
        pass
    _CACHE['globals'] = globs
    _CACHE['members'] = members
    return _CACHE


def _is_ptr_type(t):
    return isinstance(t, str) and t.strip().endswith('*') and '::*' not in t


def _base_type(t):
    t = (t or '').strip()
    while t.endswith('*'):
        t = t[:-1].strip()
    return t


def expr_is_pointer(expr, locals_=()):
    """True/False/None（未知）。只做保守判定。"""
    e = expr.strip()
    if '::*' in e:
        return None
    e0 = e
    while e0.startswith('(') and e0.endswith(')'):
        depth = 0
        ok = True
        for ch in e0:
            depth += (ch == '(') - (ch == ')')
            if depth == 0 and ch != e0[-1]:
                ok = False
                break
        if not ok:
            break
        e0 = e0[1:-1].strip()
    m = re.match(r'^\(([A-Za-z_][\w:]*(?:\s+[A-Za-z_][\w:]*)*)\s*\*+\s*\)', e0)
    if m:
        return True
    d = _load()
    m = re.match(r'^(g_\w+)\.(\w+)$', e)
    if m:
        gt = d['globals'].get(m.group(1))
        base = _base_type(gt)
        table = d['members'].get(base) or {}
        return _is_ptr_type(table.get(m.group(2)))
    if e in locals_:
        return None
    if e in d['globals']:
        return _is_ptr_type(d['globals'][e])
    if re.match(r'^(?:v\d+|i|j)\b', e):
        return False
    if re.match(r'^\((?:\w+\s*\))?\s*(?:unsigned long|bool|char|short|int)\b', e):
        return False
    if re.match(r'^[0-9]+\b', e):
        return False
    return None


def _wrap_int(side):
    s = side.strip()
    if s.startswith('(void *)') or s.startswith('(void*)'):
        return s
    if re.match(r'^\([A-Za-z_][\w:]*\s*\*+\s*\)', s):
        return s
    return '(void *)(%s)' % s


_R_OP = r'(==|!=|<=|>=|<|>)|>'
_RE_DOTTED = re.compile(r'(?P<l>\b\w+(?:\[[^\]]+\])?|\([^()]*\)\s*\w+)\s*(?P<op>==|!=|<=|>=|<|>)\s*(?P<r>g_\w+(?:\.\w+)+)')
_RE_GLOBAL = re.compile(r'(?P<l>\([^()]*\)\s*\w+|\b\w+)\s*(?P<op>==|!=|<=|>=|<|>)\s*(?P<r>g_\w+|[A-Za-z_]\w*)\b')
_RE_PTRCAST = re.compile(r'(?P<l>\([A-Za-z_][\w:]*\s*\*\)[^;()]+|\(\s*\([A-Za-z_][\w:]*\s*\*\)[^;]+?\))\s*(?P<op>==|!=|<=|>=|<|>)\s*(?P<r>\d+|v\d+|i)(?![\d.A-Za-z])')
_RE_CASTPTR_RHS = re.compile(r'(?P<l>\([^()]*\)\s*\w+|\b\w+)\s*(?P<op>==|!=)\s*(?P<r>\([A-Za-z_][\w:]*(?:\s+[A-Za-z_][\w:]*)*\s*\*+\)\s*\w+)\b')
_RE_OFFARRAY = re.compile(r'(?P<l>\([A-Za-z_][\w:]*(?:\s+[A-Za-z_][\w:]*)*\s*\*+\)\s*\w+)\s*(?P<op>==|!=)\s*(?P<r>\(&off_\w+\)\[[^\]]+\])')
_RE_PTRCAST_PAREN = re.compile(r'(?P<l>\(\s*\([A-Za-z_][\w:]*\s*\*\)\s*\w+\s*\))\s*(?P<op>==|!=|<=|>=|<|>)\s*(?P<r>\d+|v\d+|i)(?![\d.A-Za-z])')
_RE_DEREF_CASTPTR = re.compile(r'(?P<l>\*\([A-Za-z_][\w:]*(?:\s+[A-Za-z_][\w:]*)*\s*\*+\)\s*\([^;]+?\))\s*(?P<op>==|!=)\s*(?P<r>\(unsigned long\)\s*\w+|\(unsigned int\)\s*\w+)\b')
_RE_CASTPTR_LHS = re.compile(r'(?P<l>\([A-Za-z_][\w:]*\s*\*\*?\)\s*\w+(?:\[[^\]]+\])*)\s*(?P<op>==|!=)\s*(?P<r>\(unsigned long\)\s*\w+|\b\w+)\b')


def normalize_compare_line(line, locals_=()):
    """对一行里的二元比较做指针↔整数归一；无法判定时原样返回。

    只处理三类保守形态：整数侧 vs `g_….member`、整数侧 vs 指针全局、
    `(T *)expr` vs 整数字面量/变量。整数侧统一包 `(void *)`，不改指针侧。
    """
    if '::*' in line or '?' in line or '->' in line:
        return line
    out = line
    for rx in (_RE_DOTTED, _RE_GLOBAL, _RE_DEREF_CASTPTR, _RE_CASTPTR_RHS, _RE_CASTPTR_LHS, _RE_PTRCAST, _RE_PTRCAST_PAREN, _RE_OFFARRAY):
        changed = False
        for m in list(rx.finditer(out)):
            if m.start() > 0 and out[m.start()-1] in '*&':
                continue
            l, op, r = m.group('l'), m.group('op'), m.group('r')
            if l.lstrip().startswith(('*', '&')):
                continue
            if rx in (_RE_PTRCAST, _RE_PTRCAST_PAREN):
                if not expr_is_pointer(l) or '->' in l or '.' in l:
                    continue
                rep = '%s %s (void *)(%s)' % (l, op, r)
            elif rx is _RE_DEREF_CASTPTR:
                if '->' in l:
                    continue
                rep = '%s %s (void *)(%s)' % (l, op, r)
            elif rx is _RE_CASTPTR_LHS:
                if not expr_is_pointer(l, locals_):
                    continue
                if expr_is_pointer(r, locals_) is True:
                    continue
                rep = '%s %s (void *)(%s)' % (l, op, r)
            elif rx is _RE_CASTPTR_RHS:
                if expr_is_pointer(l, locals_) is True:
                    continue
                rep = '(void *)(%s) %s %s' % (l, op, r)
            elif rx is _RE_OFFARRAY:
                if expr_is_pointer(l, locals_) is not True:
                    continue
                rep = '%s %s (void *)(%s)' % (l, op, r)
            else:
                if not expr_is_pointer(r, locals_):
                    continue
                if expr_is_pointer(l, locals_) is True:
                    continue
                rep = '(void *)(%s) %s %s' % (l, op, r)
            new = out[:m.start()] + rep + out[m.end():]
            if new != out:
                out = new
                changed = True
                break
        if changed:
            break
    return out


_RE_LOCAL_DECL = re.compile(r'^\s*(?:const\s+)?(?:unsigned\s+|signed\s+|struct\s+|class\s+)?[A-Za-z_]\w*(?:\s*\*+)?\s+([A-Za-z_]\w*)\s*(?:[;=,\[)]|$)')


def collect_local_names(code):
    """文件内声明过的局部/参数名（过近似）；同名全局不做名字推断，避免局部遮蔽误判。"""
    names = set()
    for line in code.split('\n'):
        for m in _RE_LOCAL_DECL.finditer(line):
            names.add(m.group(1))
        for m in re.finditer(r'\(([^()]*)\)', line):
            for part in m.group(1).split(','):
                toks = re.findall(r'[A-Za-z_]\w*', part)
                if len(toks) >= 2:
                    names.add(toks[-1])
    return names


def normalize_ptr_int_compares(code):
    """[#380] 行级归一指针↔整数比较；含字符串字面量的行跳过（保守）。"""
    if not code:
        return code
    out = []
    for line in code.split('\n'):
        if '"' in line:
            out.append(line)
            continue
        out.append(normalize_compare_line(line))
    return '\n'.join(out)
