"""[#228] 回收 declaration_only 删除后的裸函数声明。

#212 删掉 functions.json 的 26 条 declaration_only 后，这些被调用但无体的函数
在任何头里都没有声明 ⇒ C2065。判据不是「名字像内部符号」，而是：
  1) 该名字在 `data/annotations/functions.json` 里有 sig_model（地址级登记）；
  2) 生成代码里存在**裸调用**（不是 `Class::Method(` 形态，不是成员调用）；
  3) 现有头里没有该声明。
满足三条才在 `free_functions.h` 末尾补 `extern` 声明。
"""
import json, os, re

try:
    import annotation_view as _av
except ImportError:  # pragma: no cover - 脚本/包双入口
    from pipeline.gen import annotation_view as _av
ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))))
FUNCS = _av.annotation_json_path('functions.json')
SRC = os.path.join(ROOT, 'pal3', 'src')
HDR = os.path.join(SRC, 'free_functions.h')

_CALL = re.compile(r'(?<![:\w])([A-Za-z_][A-Za-z_0-9]*)\s*\(')
_KW = {'if','for','while','switch','return','sizeof','catch','throw','new','delete','defined',
       'void','int','char','float','double','long','short','unsigned','signed','const','static',
       '__int64','__int32','__int16','__int8','bool','true','false','NULL','case','do','else'}

def _fmt_params(params):
    out = []
    for p in params or []:
        t = str(p.get('type') or 'int').strip()
        n = str(p.get('name') or '').strip()
        # C++ keyword: a parameter named 'this' cannot be emitted in a header;
        # match emit_headers' sanitisation ('this' -> '_this').
        if n == 'this':
            n = '_this'
        out.append((t + (' ' + n if n else '')).strip())
    return ', '.join(out) if out else 'void'

def _decl(name, sm):
    ret = str(sm.get('return') or 'void').strip()
    cc = str(sm.get('cc') or 'cdecl').strip()
    return 'extern %s __%s %s(%s);' % (ret, cc, name, _fmt_params(sm.get('params')))

def _with_varargs(decl, name, va_names):
    """[#280] 裸声明按 varargs 表补 `...`（纯函数，单测入口）。

    声明形如 `extern ... name(params);`，尾分号保留；`(void)`/`()` 统一成 `(...)`。
    """
    if name not in (va_names or set()):
        return decl
    t = decl.rstrip()
    semi = ';' if t.endswith(';') else ''
    core = t[:-1] if semi else t
    if not core.endswith(')'):
        return decl
    if core.endswith('(void)'):
        core = core[:-6] + '(...)'
    elif core.endswith('()'):
        core = core[:-2] + '(...)'
    else:
        core = core[:-1] + ', ...)'
    return core + semi + decl[len(t):]


def run_recover_extern_decls(va_names=None):
    funcs = json.load(open(FUNCS, encoding='utf-8'))
    by_name = {}
    for va, v in funcs.items():
        if not isinstance(v, dict) or not v.get('sig_model'):
            continue
        n = str(v.get('name') or '').strip()
        if not n or '::' in n or n.startswith('_'):
            continue
        by_name[n] = v['sig_model']
    used = set()
    for dp, _, fs in os.walk(SRC):
        for f in fs:
            if not f.endswith(('.cpp', '.h')):
                continue
            try:
                txt = open(os.path.join(dp, f), encoding='utf-8', errors='ignore').read()
            except Exception:
                continue
            for m in _CALL.finditer(txt):
                n = m.group(1)
                if n not in _KW:
                    used.add(n)
    existing = ''
    if os.path.exists(HDR):
        existing = open(HDR, encoding='utf-8', errors='ignore').read()
    add = []
    _va_names = set()
    if va_names is not None:
        _va_names = set(va_names)
    else:
        try:
            import sys as _sys
            _sys.path.insert(0, os.path.join(ROOT, 'pipeline', 'gen'))
            import annotation_view as _av
            from data import store as _st
            _va_names = set(_av.varargs_index(store=_st)[0])
        except Exception:
            pass
    for n in sorted(used):
        if n not in by_name:
            continue
        pat = re.compile(r'\b' + re.escape(n) + r'\s*\(')
        if pat.search(existing):
            continue
        _d = _with_varargs(_decl(n, by_name[n]), n, _va_names)
        add.append(_d)
    if add:
        with open(HDR, 'a', encoding='utf-8') as fh:
            fh.write('\n// [#228] bare function decls recovered (evidence: functions.json sig_model + bare call sites)\n')
            fh.write('\n'.join(add) + '\n')
    print('[recover_extern_decls] 回收 %d 条裸函数声明' % len(add))
