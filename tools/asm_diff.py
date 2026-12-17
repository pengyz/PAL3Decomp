"""asm_diff — 单函数三态指令对齐视图（spec v2 §1.3·oot asm-differ 借鉴·自建 PE 版）。

定位：fdiff.py=并排 hex+disasm；byte_diff_explain.py=批量首分歧根因直方图——
本件补中间层：**单函数全序列三态对齐**（= 相等 / < 原独有 / > 我方独有）+
首分歧高亮。复用纪律（TOS 单源·禁复制）：disasm/key/classify 全部
import 自 byte_diff_explain——align 只是编排其 SequenceMatcher 逻辑。
对齐语义与 byte_diff_explain 同（base=0 双侧反汇编防分支目标假阳性）。
"""
import argparse
import difflib
import json
import os
import re
import subprocess
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))  # 包内平导（同 ghidra_track 惯例）
from byte_diff_explain import classify, disasm, key  # noqa: E402,F401 （复用断言钉）


def align_disasm(A, B):
    """指令元组列 A(原)/B(我方) → 三态对齐列 [{tag, orig, ours, cls}]。"""
    sm = difflib.SequenceMatcher(a=[key(x) for x in A], b=[key(x) for x in B],
                                 autojunk=False)
    pairs = []
    for tag, i1, i2, j1, j2 in sm.get_opcodes():
        if tag == 'equal':
            for k in range(i2 - i1):
                pairs.append({'tag': '=', 'orig': A[i1 + k], 'ours': B[j1 + k],
                              'cls': None})
        else:
            n = max(i2 - i1, j2 - j1)
            for k in range(n):
                a = A[i1 + k] if i1 + k < i2 else None
                b = B[j1 + k] if j1 + k < j2 else None
                st = '=' if (a and b and key(a) == key(b)) else ('<' if b is None else ('>' if a is None else '~'))
                pairs.append({'tag': st, 'orig': a, 'ours': b,
                              'cls': (classify(b, a) if a and b and st == '~' else None)})
    return pairs


def first_divergence(pairs):
    """首个非 '=' 对 → {idx, cls, orig, ours}（无→None）。"""
    for i, p in enumerate(pairs):
        if p['tag'] != '=':
            return {'idx': i, 'cls': p['cls'], 'orig': p['orig'], 'ours': p['ours']}
    return None


def render(pairs, va=''):
    """三态列渲染（首分歧 '>>>' 高亮·'=' 行可省略显示但保留计数）。"""
    fd = first_divergence(pairs)
    lines = []
    n_eq = sum(1 for p in pairs if p['tag'] == '=')
    lines.append('== asm_diff %s | instrs: orig=%d ours=%d equal=%d ==' % (
        va, sum(1 for p in pairs if p['orig']), sum(1 for p in pairs if p['ours']), n_eq))
    for i, p in enumerate(pairs):
        mark = '>>>' if (fd and fd['idx'] == i) else '   '
        a = '%s %s' % (p['orig'][1], p['orig'][2]) if p['orig'] else '-'
        b = '%s %s' % (p['ours'][1], p['ours'][2]) if p['ours'] else '-'
        if p['tag'] == '=' and not (fd and fd['idx'] == i):
            lines.append('%s %-44s | %s' % (mark, a, b))
        else:
            cls = ('  [%s]' % p['cls']) if p.get('cls') else ''
            lines.append('%s %s %-44s | %s%s' % (mark, p['tag'], a, b, cls))
    return '\n'.join(lines)


def main(argv):
    import argparse
    import json
    import os
    from first_diff import find_row, norm_va
    ap = argparse.ArgumentParser(description='单函数三态指令对齐（复用 fdiff/byte_diff_explain 数据链）')
    ap.add_argument('va')
    ap.add_argument('--detail', default='data/status/s4_diff_detail.json')
    a = ap.parse_args(argv)
    detail = json.load(open(a.detail))
    row = find_row(detail, a.va)
    if row is None:
        print('MISS: %s 不在 detail（L1/未比对行无此面）' % a.va)
        return 1
    obj = row.get('obj')
    if not obj or not os.path.exists(obj):
        print('obj 已清（probe rmtree）→ 重算须重跑 probe（match hypothesis flags·'
              '禁缺省 PROBE_FLAGS）；存储账见 first_diff.py %s' % a.va)
        return 2
    # 数据链复用 byte_diff_explain 同源（load_text + parse_coff_obj）
    import gbengine_compare as gc
    from byte_diff_explain import load_text
    image_base, text_rva, text, _ = load_text()
    funcs = gc.parse_coff_obj(obj)
    info = funcs.get(row['symbol'])
    if info is None:
        print('symbol %s 不在 obj %s' % (row['symbol'], obj))
        return 1
    size = row['size']
    va = norm_va(row['va'])
    idx0 = va - image_base - text_rva
    orig = text[idx0:idx0 + size]
    comp = info['bytes']
    relocs = set(info.get('relocs') or ())
    A = disasm(orig, 0)
    B = disasm(comp, 0, relocs)
    print(render(align_disasm(A, B), va=row['va']))
    return 0


# --- V5 三档比对（并入；原 tools/asm_v5_diff.py，commit 483f5ec88） ---
REPO = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
TRUTH_DIR = os.path.join(REPO, 'data', 'status', 'asm_truth')
LATEST = os.path.join(REPO, 'data', 'status', 'asm_diff_latest.json')
sys.path.insert(0, REPO)
from pipeline import probe_compile as _pc  # noqa: E402
OBJ_DIR = _pc.OBJ_DIR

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
# /FAc 对长编码会把一条指令的字节拆到续行：`\t00\t\t mov ...`（无 5 位偏移）。
# 这些续行也是指令本体，必须计入，否则指令条数差会出现假 DIFF。
_CONT_INSTR_RE = re.compile(r'^\t([0-9a-f ]{2,})\t+\s*([A-Za-z][A-Za-z0-9]*)\s*(.*)$')
_PROC_RE = re.compile(r'^(\S+)\s+PROC\b')
_SYM_RE = re.compile(r'\?[^\s,]+')
_ADDR_TOK_RE = re.compile(r'\bADDR_[0-9A-Fa-f]+\b', re.I)
_HEX_ADDR_RE = re.compile(r'\b0x[0-9A-Fa-f]{6,}\b')
_STACK_RE = re.compile(r'(?:[A-Za-z_]\w*\$)?\[esp(?:[+-]\d+)?\]')
_IMM_RE = re.compile(r'^(0[xX][0-9A-Fa-f]+|-?\d+)$')
# objdump 写成 `rep stosd`，VC6 清单写成 `rep stos dword ptr [edi],eax`
_REP_FIXED = {'rep stos dword ptr [edi],eax': 'rep stosd',
              'rep movs dword ptr [esi],eax': 'rep movsd'}


def norm_operand(text: str, mnem: str) -> str:
    t = (text or '').strip().lower()
    t = t.split(';')[0]
    t = _SYM_RE.sub('@ADDR', t)
    t = _ADDR_TOK_RE.sub('@ADDR', t)
    t = _HEX_ADDR_RE.sub('@ADDR', t)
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
                return str(int(m.group(0).rstrip('lL'), 0))
            except ValueError:
                pass
    else:
        # 统一小立即数的写法（0x10 -> 16），但不把地址当立即数
        out = []
        for tok in re.split(r'(\W)', t):
            if _IMM_RE.match(tok):
                try:
                    out.append(str(int(tok.rstrip('lL'), 0)))
                except ValueError:
                    out.append(tok)
            else:
                out.append(tok)
        t = ''.join(out)
    return t


def parse_cod(path: str) -> dict[str, list[tuple[str, str]]]:
    funcs: dict[str, list[tuple[str, str]]] = {}
    cur = None
    with open(path, encoding='utf-8', errors='ignore') as fh:
        for line in fh:
            m = _PROC_RE.match(line)
            if m:
                cur = m.group(1)
                funcs.setdefault(cur, [])
                continue
            if 'ENDP' in line and cur:
                cur = None
                continue
            if cur is None:
                continue
            m = _INSTR_RE.match(line)
            if not m:
                m = _CONT_INSTR_RE.match(line)
                if m:
                    mnem = m.group(2).lower()
                    funcs[cur].append((mnem, norm_operand(m.group(3), mnem)))
                    continue
            if m:
                mnem = m.group(3).lower()
                funcs[cur].append((mnem, norm_operand(m.group(4), mnem)))
            else:
                # 无操作数指令（ret/nop/pushfd 之类）
                m2 = re.match(r'^\s+[0-9a-f]{5}\t([0-9a-f ]+)\t+\s*([A-Za-z][A-Za-z0-9]*)\s*$', line)
                if m2:
                    mnem = m2.group(2).lower()
                    funcs[cur].append((mnem, norm_operand('', mnem)))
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


def canon(name: str) -> str:
    """可匹配的规范名：修饰名 -> Class::Method；反解名 -> 去参数列表。"""
    if name.startswith('??0') or name.startswith('??1'):
        cls = name[3:].split('@@', 1)[0]
        return '%s::%s' % (cls, cls)
    if name.startswith('?'):
        core = name[1:].split('@@')[0]
        if '@' in core:
            method, cls = core.split('@', 1)
            return '%s::%s' % (cls, method)
        return core
    return name.split('(')[0].strip()


# ---------------------------------------------------------------- 比对


def compare(truth: dict[str, list], cg: dict[str, list], skip_prologue: int = 0) -> dict:
    by_short = {short(k): k for k in cg}
    by_canon = {}
    for k in cg:
        by_canon.setdefault(canon(k), k)
    stats = {'same': 0, 'reloc_only': 0, 'diff': 0, 'missing': 0}
    rows = []
    for key, tins in truth.items():
        ckey = key if key in cg else by_short.get(short(key)) or by_canon.get(canon(key))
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


def _unit_stem(unit: str) -> str:
    return unit.rsplit('/', 1)[-1].rsplit('.', 1)[0]


def run(unit: str, cod: str, skip_prologue: bool = False, obj_path: str | None = None) -> dict:
    stem = _unit_stem(unit)
    truth_path = os.path.join(TRUTH_DIR, stem + '.json')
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


def v5_main(argv=None) -> int:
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
    sys.exit(v5_main())
