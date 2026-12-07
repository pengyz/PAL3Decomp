"""#542 字面量全局跳过：单点判定。

判据：名字在 store.literals（可被替换成字面量）且 decomp 正文无引用。
decomp 里仍引用的名字**不跳**（C2065 风险）；unknown/非 literals 名字不跳。
声明面（globals.h）与定义面（globals.cpp）都只经此函数判定。
"""
import glob
import json
import os
import re

_REF_CACHE = None


def referenced_names(decomp_dir=None):
    """扫描 decomp 正文，返回出现过的标识符集合（缓存一次）。"""
    global _REF_CACHE
    if _REF_CACHE is not None:
        return _REF_CACHE
    if decomp_dir is None:
        from pipeline.config import cfg
        decomp_dir = str(cfg.decomp_dir)
    names = set()
    pat = re.compile(r'\b[A-Za-z_]\w*\b')
    for f in glob.glob(os.path.join(decomp_dir, '*.json')):
        try:
            d = json.loads(open(f, encoding='utf-8').read())
        except Exception:
            continue
        txt = d.get('decompiled_c') or ''
        if txt:
            names.update(pat.findall(txt))
    _REF_CACHE = names
    return names


def is_literal_only_global(name, literals, referenced=None, info=None):
    """len 的名字只用于字面量替换、且无代码引用 ⇒ True（可跳过声明与定义）。"""
    if not literals:
        from pipeline.gen.data import store as _store
        if not getattr(_store, 'loaded', False):
            _store.load()
        literals = _store.literals
    if not name or name not in literals:
        return False
    if info and info.get('_forced'):
        return False
    if referenced is None:
        referenced = referenced_names()
    return name not in referenced
