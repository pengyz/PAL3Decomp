#!/usr/bin/env python3
"""V5 汇编差分：生成侧 `/FAc` 清单 vs 原二进制指令真值。

真值侧由 `data/status/asm_truth/<Unit>.json` 提供（见 tools/verify_asm_truth.py），
生成侧由 CL `/FAc` 摘要（`/Fa<path>`）解析得到。

比较的是**指令序列**而不是源码，用于查看 `match` 的「重定位 4 字节 don't care」
所掩盖的真实差异。本工具**只报不判红**：退出码恒 0（除非自身用法错误）。
"""
from __future__ import annotations

import argparse
import hashlib
import json
import os
import re
import subprocess
import sys

REPO = '/home/peng/workspace/PAL3Decomp'
TRUTH_DIR = os.path.join(REPO, 'data', 'status', 'asm_truth')
LATEST = os.path.join(REPO, 'data', 'status', 'asm_diff_latest.json')
OBJ_DIR = os.path.join('/tmp', 'pal3_probe')


def obj_for_unit(unit: str) -> str:
    """match 管线的对象文件名：s4_<md5(unit)[:8]>.obj（与 compare_pal3 一致）。"""
    return os.path.join(OBJ_DIR, 's4_%s.obj' % hashlib.md5(unit.encode('utf-8')).hexdigest()[:8])


def parse_obj(path: str) -> dict[str, list[tuple[str, str]]]:
    """用 objdump 解析 COFF 对象（每个函数一个 .text$ 段，段头带修饰名）。"""
    txt = subprocess.run(['objdump', '-d', path], capture_output=True, text=True,
                         check=True).stdout
    funcs: dict[str, list[tuple[str, str]]] = {}
    cur = None
    for line in txt.splitlines():
        m = re.match(r'^[0-9a-f]+ <(.+)>:$', line)
        if m:
            cur = m.group(1)
            funcs.setdefault(cur, [])
            continue
        m = re.match(r'^\s*[0-9a-f]+:\t([0-9a-f ]+)\t(\S+)\s*(.*)$', line)
        if m and cur:
            mnem = m.group(2).lower()
            funcs[cur].append((mnem, norm_operand(m.group(3), mnem)))
    return funcs

# ---------------------------------------------------------------- 归一化

_INSTR_RE = re.compile(r'^\s+([0-9a-f]{5})\t([0-9a-f ]+)\t+\s*([A-Za-z][A-Za-z0-9]*)\s*(.*)$')
_PROC_RE = re.compile(r'^(\S+)\s+PROC\b')
_SYM_RE = re.compile(r'\?[^\s,]+')
_ADDR_TOK_RE = re.compile(r'\bADDR_[0-9A-Fa-f]+\b', re.I)
_HEX_ADDR_RE = re.compile(r'\b0x[0-9A-Fa-f]{6,}\b')
_STACK_RE = re.compile(r'(?:[A-Za-z_]\w*\$)?\[esp(?:[+-](?:0x[0-9a-fA-F]+|\d+))?\]')
_IMM_RE = re.compile(r'^(0[xX][0-9A-Fa-f]+|-?\d+)$')
# objdump 写成 `rep stosd`，VC6 清单写成 `rep stos dword ptr [edi],eax`
_REP_FIXED = {'rep stos dword ptr [edi],eax': 'rep stosd',
              'rep movs dword ptr [esi],eax': 'rep movsd'}


def norm_operand(text: str, mnem: str) -> str:
    t = (text or '').strip().lower()
    t = t.split(';')[0]
    t = _SYM_RE.sub('@ADDR', t)
    t = _ADDR_TOK_RE.sub('@ADDR', t)
    def _hexrepl(m):
        v=int(m.group(0),16)
        return '@ADDR' if 0x400000<=v<0x2000000 else m.group(0)
    t = _HEX_ADDR_RE.sub(_hexrepl, t)
    t = re.sub(r'\$l\d+', '@ADDR', t)
    t = re.sub(r'\b(short|near)\s+', '', t)
    t = t.replace('dword ptr ','').replace('word ptr ','').replace('byte ptr ','')
    t = _STACK_RE.sub('[esp+@ADDR]', t)
    t = re.sub(r'\s+', ' ', t).strip()
    t = t.replace(', ', ',')      # /FAc 输出 `mov edx, ecx`；真值 `mov edx,ecx`
    if t in _REP_FIXED:
        t = _REP_FIXED[t]
    if mnem in ('ret', 'retn'):
        if t == '':
            return '0'            # 真值 `ret` vs 清单 `ret 0`
        m = _IMM_RE.match(t)
        if m:
            try:
                v=int(m.group(0).rstrip('lL'), 0); return str(v-2**32 if v>=2**31 else v)
            except ValueError:
                pass
    else:
        # 统一小立即数的写法（0x10 -> 16），但不把地址当立即数
        out = []
        for tok in re.split(r'(\W)', t):
            if _IMM_RE.match(tok):
                try:
                    v=int(tok.rstrip('lL'), 0); out.append(str(v-2**32 if v>=2**31 else v))
                except ValueError:
                    out.append(tok)
            else:
                out.append(tok)
        t = ''.join(out)
    return t


def parse_cod(path: str) -> dict[str, list[tuple[str, str]]]:
    import re as _re
    funcs: dict[str, list[tuple[str, str]]] = {}
    cur = None
    lines = open(path, encoding='utf-8', errors='ignore').read().splitlines()
    i = 0
    instr_re = _re.compile(r'^\s+([0-9a-f]{5})\t([0-9a-f ]+)\t+\s*([A-Za-z][A-Za-z0-9]*)\s*(.*)$')
    cont_re = _re.compile(r'^\t([0-9a-f ]+)\t+\s*([A-Za-z][A-Za-z0-9]*)\s*(.*)$')
    while i < len(lines):
        line = lines[i]
        m = _PROC_RE.match(line)
        if m:
            cur = m.group(1); funcs.setdefault(cur, []); i += 1; continue
        if 'ENDP' in line:
            cur = None; i += 1; continue
        if cur is None:
            i += 1; continue
        m = instr_re.match(line)
        if not m:
            # wrapped instruction: address line has bytes only, mnemonic on next line
            head = _re.match(r'^\s+([0-9a-f]{5})\t([0-9a-f ]+)$', line)
            if head and i + 1 < len(lines):
                c = cont_re.match(lines[i+1])
                if c:
                    mnem = c.group(2).lower()
                    funcs[cur].append((mnem, norm_operand(c.group(3), mnem)))
                    i += 2; continue
            i += 1; continue
        mnem = m.group(3).lower()
        funcs[cur].append((mnem, norm_operand(m.group(4), mnem)))
        i += 1
    return funcs


def parse_truth(path: str) -> tuple[dict[str, list[tuple[str, str]]], dict]:
    data = json.load(open(path, encoding='utf-8'))
    out = {}
    for fn in data.get('functions', []):
        key = fn.get('symbol') or fn.get('demangled')
        ins = []
        for item in fn.get('instructions', []):
            mnem = (item.get('mnemonic') or '').lower()
            ins.append((mnem, norm_operand(item.get('operands', ''), mnem)))
        out[key] = ins
    return out, data


def short(name: str) -> str:
    """用于报错展示的人类可读名。"""
    return name.split('@@')[0].lstrip('?')


# ---------------------------------------------------------------- 比对


def compare(truth: dict[str, list], cg: dict[str, list], skip_prologue: int = 0) -> dict:
    by_short = {short(k): k for k in cg}
    stats = {'same': 0, 'reloc_only': 0, 'diff': 0, 'missing': 0}
    rows = []
    for key, tins in truth.items():
        ckey = key if key in cg else by_short.get(short(key))
        if ckey is None:
            stats['missing'] += 1
            rows.append({'function': key, 'status': 'MISSING'})
            continue
        cins = cg[ckey]
        body_t = tins[skip_prologue: len(tins) - 2 if skip_prologue else None]
        body_c = cins[skip_prologue: len(cins) - 2 if skip_prologue else None]
        if body_t == body_c:
            same_tail = (tins[-2:] == cins[-2:]) if skip_prologue else True
            stats['same' if same_tail else 'reloc_only'] += 1
            rows.append({'function': key, 'status': 'SAME', 'n': len(tins)})
        elif len(body_t) == len(body_c) and all(a[0] == b[0] for a, b in zip(body_t, body_c)):
            stats['reloc_only'] += 1
            rows.append({'function': key, 'status': 'RELOC', 'n': len(tins)})
        else:
            stats['diff'] += 1
            rows.append({
                'function': key, 'status': 'DIFF',
                'truth': [f'{m} {o}'.strip() for m, o in tins[:3]],
                'cg': [f'{m} {o}'.strip() for m, o in cins[:3]],
                'n_truth': len(tins), 'n_cg': len(cins),
            })
    return {'stats': stats, 'rows': rows}


def run(unit: str, cod: str, skip_prologue: bool = False, obj_path: str | None = None) -> dict:
    truth_path = os.path.join(TRUTH_DIR, unit + '.json')
    if not os.path.exists(truth_path):
        # 支持传单元路径（UI/UIListBox.cpp）或短名（UIListBox）
        for fn in os.listdir(TRUTH_DIR) if os.path.isdir(TRUTH_DIR) else []:
            if not fn.endswith('.json'):
                continue
            if os.path.splitext(fn)[0] == unit:
                truth_path = os.path.join(TRUTH_DIR, fn)
                break
        else:
            raise SystemExit(f'truth not found: {truth_path}')
    truth, meta = parse_truth(truth_path)
    cg = parse_obj(obj_path) if obj_path else parse_cod(cod)
    res = compare(truth, cg, 3 if skip_prologue else 0)
    res['unit'] = meta.get('unit', unit)
    res['cod'] = obj_path or cod
    res['truth_functions'] = len(truth)
    res['generated_functions'] = len(cg)
    res['skip_prologue'] = skip_prologue
    return res


def main(argv=None) -> int:
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument('--unit', required=True, help='例：UIListBox / PtrArray')
    ap.add_argument('--cod', help='CL /FAc 摘要文件路径（与 --obj 二选一）')
    ap.add_argument('--obj', help='match 管线对象文件路径（与 --cod 二选一）')
    ap.add_argument('--skip-prologue', action='store_true')
    ap.add_argument('--json', action='store_true')
    ap.add_argument('--write-latest', action='store_true',
                    help='把结果写到 data/status/asm_diff_latest.json（供 match 尾部展示）')
    args = ap.parse_args(argv)
    if not args.cod and not args.obj:
        args.obj = obj_for_unit(args.unit)
    if args.obj and not args.cod:
        if not os.path.exists(args.obj):
            print(f'[AsmDiff] NOT_AVAILABLE obj={args.obj}（未编译；先跑 probe/match 或用 --cod）')
            return 0
    res = run(args.unit, args.cod, args.skip_prologue,
              obj_path=args.obj if not args.cod else None)
    s = res['stats']
    if args.json:
        print(json.dumps(res, ensure_ascii=False, indent=2))
    else:
        print(f"[AsmDiff] unit={res['unit']} truth={res['truth_functions']} "
              f"generated={res['generated_functions']}")
        print(f"[AsmDiff] same={s['same']} reloc_only={s['reloc_only']} "
              f"diff={s['diff']} missing={s['missing']}")
        for row in res['rows']:
            if row['status'] == 'DIFF':
                print(f"  DIFF {row['function']}")
                print(f"    truth({row['n_truth']}): {' | '.join(row['truth'])}")
                print(f"    cg({row['n_cg']}):       {' | '.join(row['cg'])}")
    if args.write_latest:
        os.makedirs(os.path.dirname(LATEST), exist_ok=True)
        with open(LATEST, 'w', encoding='utf-8') as fh:
            json.dump({k: res[k] for k in ('unit', 'stats', 'truth_functions',
                                           'generated_functions', 'cod', 'skip_prologue')},
                      fh, ensure_ascii=False, indent=2)
    return 0


if __name__ == '__main__':
    sys.exit(main())
