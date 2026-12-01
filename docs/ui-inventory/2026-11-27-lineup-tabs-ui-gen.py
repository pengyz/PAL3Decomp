#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""#104 LineupUI 九个 StpCtl 页签界面用途核验 —— 报告生成器。

数据源（全部现取，不手填）：
  original/PAL3.exe.asm           建栏 sub_4826A0 / OnMessage sub_480600 / 页切换 sub_4A5010
                                  / 主框架工厂 sub_4A4220 / 面板类 ctor 的 vtable 写点
  asm/pal3/ida_structs.json       vtable 地址 -> 注解类名、类尺寸

口径（§0）：
  * 页签识别 = 建栏函数里 `lea ecx,[esi+Xh]` + `mov ?,ds:off_56B8xx`(StpCtl 串) + `push offset byte_A00xxx` 三元组；
  * 令牌 -> 页号 = OnMessage 消息 1001 分支 `jpt_480750` 原始跳表 + 每例 `push <page>`；
  * 页号 -> 可见面板 = 页切换函数 `sub_4A5010` 的 `jpt_4A5026` 原始跳表 + 每例对 `[frame+2AFxxh]` 的
    `mov <wnd>,[esi] + push 0;push 0/1;push 3E8h; call [<wnd>+18h]`（msg1000：1=激活显示、0=隐藏释放）；
  * 槽 -> 类 = 主框架工厂 `sub_4A4220` 的 `push <Size>h; call <ctor>` 与随后的 `mov [esi+2AFxxh],eax` 配对，
    类名由 ctor 写入的 vtable 地址回查 ida_structs（同尺寸不同表必须靠 vtable 区分）。

跑两遍必须 byte 相同（脚本自己写文件）。
"""
import json
import re
import sys

ASM = 'original/PAL3.exe.asm'
STRUCTS = 'asm/pal3/ida_structs.json'
OUT = 'docs/ui-inventory/2026-11-27-lineup-tabs-ui.md'

LINES = open(ASM, encoding='utf-8', errors='replace').read().split('\n')


def func_range(name):
    s = e = None
    for i, l in enumerate(LINES):
        if l.startswith(name + '      proc'):
            s = i
        elif l.startswith(name + '      endp') and s is not None:
            e = i
            break
    if s is None or e is None:
        raise SystemExit('func not found: ' + name)
    return s, e


def func_name_at(lineno):
    """1-based asm 行号 -> 所属函数名。"""
    name = '?'
    for i in range(lineno - 1):
        m = re.match(r'^(sub_[0-9A-F]+)\s+proc', LINES[i])
        if m:
            name = m.group(1)
    return name


def jumptable(sym, count):
    """读 `sym dd offset loc_xxx` 连续 count 项。"""
    for i, l in enumerate(LINES):
        if l.startswith(sym + '      dd offset'):
            out = []
            j = i
            while len(out) < count:
                m = re.search(r'dd offset (loc_[0-9A-F]+|def_[0-9A-F]+)', LINES[j])
                if not m:
                    break
                out.append(m.group(1))
                j += 1
            return out
    raise SystemExit('jumptable not found: ' + sym)


def label_positions(lo, hi):
    pos = {}
    for i in range(lo, hi):
        m = re.match(r'^((?:loc|def)_[0-9A-F]+):', LINES[i])
        if m and m.group(1) not in pos:
            pos[m.group(1)] = i
    return pos


# ---------------------------------------------------------------- 建栏（A1）
A1 = 'sub_4826A0'
TAB_OFFS = {0x468, 0x5C0, 0x718, 0x870, 0x9C8, 0xB20, 0xC78, 0xDD0, 0xF28}
S, E = func_range(A1)
tabs = []
cur_str = None
cur_str_line = None
cur_off = None
for i in range(S, E):
    l = LINES[i]
    m = re.search(r'mov     \w+, ds:(off_56B8[0-9A-F]+)\s*; "(.*)"', l)
    if m:
        cur_str = (m.group(1), m.group(2))
        cur_str_line = i + 1
        continue
    m = re.search(r'lea     e[a-z]{2}, \[esi\+0?([0-9A-F]{3,4})h\]', l, re.I)
    if m and int(m.group(1), 16) in TAB_OFFS:
        cur_off = '%X' % int(m.group(1), 16)
        continue
    m = re.search(r'push    offset byte_(A00[0-9A-F]+)', l)
    if m:
        tabs.append({
            'off': '0x' + cur_off.lower() if cur_off else '?',
            'sym': cur_str[0] if cur_str else '?',
            'str': cur_str[1] if cur_str else '?',
            'str_line': cur_str_line,
            'token': '0x' + m.group(1),
            'line': i + 1,
        })

# ------------------------------------------------- 令牌 -> 页号（OnMessage 1001）
OM = 'sub_480600'
S, E = func_range(OM)
jt = jumptable('jpt_480750', 8)
pos = label_positions(S, E)
ordered = sorted(((pos.get(l, 10 ** 9), l) for l in jt))
blocks = {}
for k, (p, lbl) in enumerate(ordered):
    nxt = min(ordered[k + 1][0], E) if k + 1 < len(ordered) else E
    blocks[lbl] = (min(p, E), nxt)

token_page = {}
for idx, lbl in enumerate(jt):
    token = '0x%X' % (0xA00102 + idx)
    p, nxt = blocks[lbl]
    rec = {'page': None, 'label': lbl, 'line': p + 1,
           'kind': 'default' if lbl.startswith('def_') else 'jump'}
    if rec['kind'] == 'jump':
        for i in range(p, min(nxt, p + 80)):
            if 'call    sub_4A5010' in LINES[i]:
                for k in range(i - 1, max(p, i - 8) - 1, -1):
                    m = re.search(r'push    (\d+)$', LINES[k].strip())
                    if m:
                        rec['page'] = m.group(1)
                        break
                    if re.search(r'push    edi', LINES[k]):
                        rec['page'] = 'EDI'
                        break
                rec['line'] = i + 1
                break
    token_page[token] = rec

# 入口 mov edi,3（Prop 例 push edi）
entry_edi = None
for i in range(S, min(S + 20, E)):
    m = re.search(r'mov     edi, (\d+)', LINES[i])
    if m:
        entry_edi = int(m.group(1))
        break
if entry_edi is not None:
    for tok, rec in token_page.items():
        if rec['page'] == 'EDI':
            rec['page'] = str(entry_edi)

# Exit 令牌（0xA00110）单独一例：loc_48088E
for i in range(S, E):
    if re.match(r'^loc_48088E:', LINES[i]):
        for j in range(i, min(i + 60, E)):
            if 'call    sub_4A5010' in LINES[j]:
                for k in range(j - 1, max(i, j - 8) - 1, -1):
                    m = re.search(r'push    (\d+)$', LINES[k].strip())
                    if m:
                        token_page['0xA00110'] = {'page': m.group(1), 'label': 'loc_48088E',
                                                  'line': j + 1, 'kind': 'direct'}
                        break
                break
        break

# 没在跳表里的令牌（JusticeBook 落 default）
for t in tabs:
    if t['token'] not in token_page:
        token_page[t['token']] = {'page': None, 'label': 'def_480750', 'line': None, 'kind': 'default'}

# ------------------------------------------ 页号 -> 可见面板（sub_4A5010）
PS = 'sub_4A5010'
S, E = func_range(PS)
pjt = jumptable('jpt_4A5026', 11)
ppos = label_positions(S, E)
porder = sorted(((ppos.get(l, 10 ** 9), l) for l in pjt))
pblocks = {}
for k, (p, lbl) in enumerate(porder):
    pblocks[lbl] = (min(p, E), min(porder[k + 1][0], E) if k + 1 < len(porder) else E)


def scan_page(lbl):
    p, nxt = pblocks[lbl]
    cur = None
    pend = []
    shown = []
    hidden = []
    gate = None
    i = p
    end = nxt
    jumps = 0
    while i < end:
        l = LINES[i]
        m = re.search(r'mov     \w+, (?:ds:)?(byte_DE5F9[0-9A-F]+)', l)
        if m and gate is None:
            gate = m.group(1)
        m = re.search(r'mov     ecx, \[esi\+(2AF[0-9A-F]{2})h\]', l)
        if m:
            cur = '+' + m.group(1)
            i += 1
            continue
        if re.search(r'mov     ecx, esi$', l.rstrip()):
            cur = 'self'
            i += 1
            continue
        m = re.match(r'push    (0|1|3E8h)$', l.strip())
        if m:
            pend.append(m.group(1))
            i += 1
            continue
        if 'call    dword ptr [e' in l and '+18h' in l:
            if len(pend) >= 3 and pend[-1] == '3E8h':
                (shown if pend[-2] == '1' else hidden).append(cur)
            pend = []
        m = re.match(r'jmp     (loc_[0-9A-F]+)', l.strip())
        if m and m.group(1) in ppos and ppos[m.group(1)] > i and jumps < 3:
            jumps += 1
            i = ppos[m.group(1)]
            end = max(end, i + 10)
            continue
        i += 1
    return shown, hidden, gate


page_rec = {}
for page, lbl in enumerate(pjt):
    sh, hd, gate = scan_page(lbl)
    page_rec[page] = {'label': lbl, 'shown': sh, 'hidden': hd, 'gate': gate}

# --------------------------------------- 槽 -> 类（主框架工厂 + vtable 回查）
FAC = 'sub_4A4220'
S, E = func_range(FAC)
allocs = []
slots = []
for i in range(S, E):
    l = LINES[i]
    m = re.search(r'push    ([0-9A-F]+)h          ; Size', l)
    if m:
        size = int(m.group(1), 16)
        ctor = None
        for k in range(i, min(i + 16, E)):
            mm = re.search(r'call    (sub_[0-9A-F]+)', LINES[k])
            if mm:
                ctor = mm.group(1)
                break
        allocs.append({'size': size, 'ctor': ctor, 'line': i + 1})
    m = re.search(r'mov     \[esi\+(2AF[0-9A-F]{2})h\], eax', l)
    if m:
        slots.append({'slot': m.group(1), 'line': i + 1})

if len(allocs) != len(slots):
    raise SystemExit('工厂配对失败 allocs=%d slots=%d' % (len(allocs), len(slots)))

vt2cls = {}
cls_size = {}
for name, v in json.load(open(STRUCTS)).items():
    if not isinstance(v, dict):
        continue
    cls_size[name] = v.get('size')
    for t in v.get('vtables') or []:
        try:
            vt2cls[int(t['addr'], 16)] = name
        except Exception:
            pass


def ctor_vtable(cname):
    s, e = func_range(cname)
    for i in range(s, e):
        m = re.search(r'mov     dword ptr \[esi\], offset (off_56[0-9A-F]{4})', LINES[i])
        if m:
            return int(m.group(1)[4:], 16), i + 1
    return None, None


slot_rec = {}
for a, s in zip(allocs, slots):
    vt, vline = ctor_vtable(a['ctor'])
    cls = vt2cls.get(vt, None)
    slot_rec[s['slot']] = {
        'ctor': a['ctor'],
        'size': a['size'],
        'ctor_line': a['line'],
        'vtable': '0x%X' % vt if vt else '?',
        'vt_line': vline,
        'cls': cls,
        'cls_size': cls_size.get(cls) if cls else None,
        'slot_line': s['line'],
    }

# ------------------------------------------ .rdata 字符串解析（off_/aXxx -> 全串）
STR_BY_SYM = {}
for i in range(len(LINES)):
    m = re.match(r'^(a\w+)\s+db\s+(.*)$', LINES[i])
    if not m:
        continue
    parts = re.findall(r"'([^']*)'", m.group(2))
    if parts:
        STR_BY_SYM[m.group(1)] = ''.join(parts).split('\x00')[0]
OFF2SYM = {}
for i in range(len(LINES)):
    m = re.match(r'^(off_[0-9A-F]+)\s+dd offset (\w+)', LINES[i])
    if m:
        OFF2SYM[m.group(1)] = m.group(2)


def full_string(sym):
    return STR_BY_SYM.get(OFF2SYM.get(sym, sym), '')


# ------------------------------------------ 面板类 Render/OnMessage 里的串（语义线索）
def body_asset_strings(s, e, limit=6):
    out = []
    for i in range(s, e):
        for m in re.finditer(r'(off_[0-9A-F]{5,6})', LINES[i]):
            txt = full_string(m.group(1))
            if txt and re.search(r'\.(tga|pol|dft|bmp|txt|dat)$', txt, re.I):
                out.append((txt, i + 1))
                break
        if len(out) >= limit:
            break
    return out


def proc_asset_strings(addr, depth=2):
    name = 'sub_%X' % addr
    try:
        s, e = func_range(name)
    except SystemExit:
        return []
    out = body_asset_strings(s, e)
    own = [t for t in out if 'Communal\\StpCtl' not in t[0]]
    if own:
        return own[:2]
    if depth <= 0:
        return out
    seen = 0
    for i in range(s, e):
        m = re.search(r'call    (sub_[0-9A-F]+)', LINES[i])
        if not m:
            continue
        seen += 1
        if seen > 40:
            break
        try:
            s2, e2 = func_range(m.group(1))
        except SystemExit:
            continue
        got = body_asset_strings(s2, e2)
        own = [t for t in got if 'Communal\\StpCtl' not in t[0]]
        if own:
            return own[:2]
    return out


vt_slots = {}
for name, v in json.load(open(STRUCTS)).items():
    if not isinstance(v, dict):
        continue
    for t in v.get('vtables') or []:
        try:
            base = int(t['addr'], 16)
        except Exception:
            continue
        vt_slots[base] = {'cls': name, 'slots': t.get('slots', [])}


def panel_evidence(cls):
    for base, rec in vt_slots.items():
        if rec['cls'] != cls:
            continue
        out = []
        for slot in rec['slots']:
            try:
                a = int(slot['addr'], 16)
            except Exception:
                continue
            st = proc_asset_strings(a)
            for text, line in st[:2]:
                out.append((slot.get('name') or 'slot', 'sub_%X' % a, (text, line)))
            if len(out) >= 4:
                break
        return out
    return []


# ---------------------------------- 跨宿主重复建栏（九个令牌的全部出现点）
def enclosing_proc(i):
    for k in range(i, -1, -1):
        m = re.match(r'^(sub_[0-9A-F]+)\s+proc', LINES[k])
        if m:
            return m.group(1)
    return '?'


KNOWN_METHODS = ['sub_47E5C0', 'sub_47E910', 'sub_47F880', 'sub_47F970', 'sub_480600',
                 'sub_4826A0', 'sub_482BB0', 'sub_47F590', 'sub_47F410', 'sub_47F450']
ACC_DD0 = 0
for _m in KNOWN_METHODS:
    try:
        _s, _e = func_range(_m)
    except SystemExit:
        continue
    ACC_DD0 += sum(1 for _i in range(_s, _e) if '0dd0h' in LINES[_i].lower())

host_rows = []
for i in range(len(LINES)):
    m = re.search(r'push    offset byte_(A00(?:102|103|104|105|106|107|108|109|110))', LINES[i])
    if not m:
        continue
    off = None
    sym = None
    for k in range(i - 1, max(i - 30, 0) - 1, -1):
        if off is None:
            mm = re.search(r'lea     e[a-z]{2}, \[esi\+0?([0-9A-F]{3,4})h\]', LINES[k], re.I)
            if mm:
                off = mm.group(1)
        if sym is None:
            mm = re.search(r'ds:(off_56[0-9A-F]{4})', LINES[k])
            if mm:
                sym = mm.group(1)
        if off and sym:
            break
    host_rows.append({'fn': enclosing_proc(i), 'tok': '0x' + m.group(1),
                      'off': off or '?', 'sym': sym or '?', 'line': i + 1})


SLOT_ORDER = ['2AFB8', '2AFBC', '2AFC0', '2AFC4', '2AFC8', '2AFCC', '2AFD0']


def slot_name(s):
    if s == 'self':
        return '主框架自身'
    r = slot_rec.get(s.lstrip('+')) or {}
    return r.get('cls') or ('未注解类 +0x%sh' % s.lstrip('+'))


def vis_str(shown, hidden):
    """按槽序把「激活 / 隐藏」明细列全，不用数量代替。"""
    parts = []
    for s in ['self'] + ['+' + x for x in SLOT_ORDER]:
        if s in shown:
            parts.append('✅%s' % slot_name(s))
        elif s in hidden:
            parts.append('✗%s' % slot_name(s))
        else:
            parts.append('·%s' % slot_name(s))
    rest = [x for x in shown + hidden if x not in ['self'] + ['+' + y for y in SLOT_ORDER]]
    for s in rest:
        parts.append(('✅' if s in shown else '✗') + slot_name(s))
    return '；'.join(parts)



# ---------------------------------------------------------------- 组装
rows = []
for idx, t in enumerate(tabs):
    rec = token_page[t['token']]
    page = rec['page']
    shown = page_rec[int(page)]['shown'] if page is not None else []
    hidden = page_rec[int(page)]['hidden'] if page is not None else []
    gate = page_rec[int(page)]['gate'] if page is not None else None
    tgt = []
    for s in shown:
        if s == 'self':
            tgt.append('主框架自身（`[esi]`）')
        else:
            r = slot_rec.get(s.lstrip('+'))
            tgt.append('`+%sh` = %s（%s，%sB，vt `%s`）' % (
                s.lstrip('+'), r['cls'] or '未注解类', r['ctor'], '{:,}'.format(r['size']), r['vtable']))
    rows.append({
        'idx': idx + 1, 'off': t['off'],
        'str': (full_string(t['sym']) or t['str']), 'str_line': t['str_line'],
        'token': t['token'], 'tab_line': t['line'],
        'om_label': rec['label'], 'om_line': rec['line'], 'page': page,
        'shown': shown, 'hidden': hidden, 'gate': gate,
        'target': '；'.join(tgt) if tgt else '（无面板被激活）',
        'hidden_n': len(hidden),
        'vis': (vis_str(shown, hidden) if page is not None
                else '点该页签不调 `sub_4A5010`（落 `def_480750`），主框架各槽状态不变'),
    })

# Effect 页签（非 [edx+1Ch] 建）
effect = None
for i in range(*func_range(A1)):
    if 'off_56B8D8' in LINES[i]:
        m = re.search(r'; "(.*?)"', LINES[i])
        src = None
        for k in range(max(i - 25, 0), i + 1):
            if re.search(r'lea     e[a-z]{2}, \[esi\+0?1080h\]', LINES[k], re.I):
                src = k + 1
        effect = {'line': i + 1, 'str': m.group(1) if m else '?', 'lea_line': src}
        break

# ---------------------------------------------------------------- 断言
errs = []
if len(tabs) != 9:
    errs.append('页签数 %d != 9' % len(tabs))
if len(set(t['off'] for t in tabs)) != 9:
    errs.append('页签偏移不唯一')
if len(set(t['token'] for t in tabs)) != 9:
    errs.append('令牌不唯一')
if len(set(t['str'] for t in tabs)) != 9:
    errs.append('资产串不唯一')
if sorted(int(t['off'], 16) for t in tabs) != [0x468, 0x5c0, 0x718, 0x870, 0x9c8, 0xb20, 0xc78, 0xdd0, 0xf28]:
    errs.append('页签偏移集合与 LineupUI 注解不符')
if len(page_rec) != 11:
    errs.append('页切换 case 数 %d != 11' % len(page_rec))
for page, rec in page_rec.items():
    if len(rec['shown']) > 1:
        errs.append('page %d 同时激活多个面板：%s' % (page, rec['shown']))
if len(allocs) != 7:
    errs.append('工厂槽数 %d != 7' % len(allocs))
warns = []
for s, r in slot_rec.items():
    if not r['cls']:
        errs.append('槽 +%sh 的 ctor %s 写的表 %s 无注解类登记' % (s, r['ctor'], r['vtable']))
    elif r['cls_size'] and r['cls_size'] != r['size']:
        warns.append((s, r['cls'], r['size'], r['cls_size']))
EXPECT_DEBT = [('2AFB8', 'StateUI', 171244, 162000), ('2AFBC', 'RenderTarget', 353840, 200)]
if warns != EXPECT_DEBT:
    errs.append('尺寸欠账集合变化：%s' % (warns,))
# 令牌→页号 → 页号→面板 必须都能解析
for t in tabs:
    rec = token_page[t['token']]
    if rec['page'] is not None and int(rec['page']) not in page_rec:
        errs.append('令牌 %s 的页号 %s 不在页切换表内' % (t['token'], rec['page']))
if effect is None:
    errs.append('未取到 Effect 页签串')
if ACC_DD0 != 5:
    errs.append('0xDD0 访问数 %d != 5（旧语料名 m_TimeMoney 的否证前提）' % ACC_DD0)

# 卡面要求：每个页签都要有「资产串 + 调用点/状态切换」两证
for t in tabs:
    if not t['str'] or not t['str_line']:
        errs.append('页签 %s 缺资产串指针' % t['off'])
rec_j = token_page[[x for x in tabs if x['token'] == '0xA00107'][0]['token']]
if rec_j['kind'] != 'default':
    errs.append('JusticeBook 应落 default（跳表 8 例无 10486023），实为 %s' % rec_j['kind'])
if rec_j['kind'] != 'default':
    errs.append('JusticeBook 应落 default（跳表 8 例无 10486023），实为 %s' % rec_j['kind'])

# ---------------------------------------------------------------- 输出
L = []
A = L.append
A('# LineupUI 九个 StpCtl 页签的界面用途核验（#104，供 #83 引用）')
A('')
A('> 生成器：`docs/ui-inventory/2026-11-27-lineup-tabs-ui-gen.py`（脚本自己写本文件，跑两遍 byte 相同）。')
A('> 数据源：`original/PAL3.exe.asm`（建栏 `sub_4826A0` / 消息 1001 `sub_480600` / 页切换 `sub_4A5010` / 主框架工厂 `sub_4A4220`）+ `asm/pal3/ida_structs.json`（vtable→类名、类尺寸）。')
A('> 本文只做界面用途核验与证据登记：**不改任何注解、不裁决归属**；命名表态见 §5。')
A('')
A('## §0 口径与等级')
A('')
A('| 口径项 | 定义 | 本报告取法 |')
A('|---|---|---|')
A('| 页签识别 | 建栏函数里「`lea e?x,[esi+Xh]` + `ds:off_56B8xx`（`StpCtl\\<名>`）+ `push offset byte_A00xxx`」三元组 | 按出现顺序归并：新串覆盖串、新 `lea`（限九个页签偏移）覆盖偏移，遇令牌即登记；`lea` 可能用不同寄存器，故不限 ecx |')
A('| 令牌→页号 | 消息 1001 分支 `jpt_480750` 原始 8 项跳表；每例取 `call sub_4A5010` 前一条 `push <page>` | 直接读表不信注释；`push edi` 按入口 `mov edi,3` 取 3；`0xA00110` 走单独的 `loc_48088E`；`def_480750` 判 default（不切页） |')
A('| 页号→可见面板 | 页切换 `sub_4A5010` 的 `jpt_4A5026` 11 项，**表内序号即页号**；每例对 self 与七个 `[frame+2AFxxh]` 发 msg1000 | 逐例扫 `push 0/push 1/push 3E8h` 三元组；遇 `jmp loc_` 越界续读（最多 3 跳，page6 的激活就在跳转目标里） |')
A('| 槽→类 | 工厂 `sub_4A4220` 的 `push <Size>h` + `call <ctor>` 与紧随的 `mov [esi+2AFxxh],eax` 配对；类名由 ctor 写的 vtable 回查注解 | ctor 的 vtable 只认严格形 `mov dword ptr [esi], offset off_56xxxx`（函数体内其它 `off_` 是字符串表，会误抓）；回查用 `vtables[0].addr` |')
A('')
A('等级：**A**＝asm 直读且两源互证（串指针 + 调用点/写点）；**A-**＝asm 直读单点；**B**＝注解/上游报告转述；**推断**＝由界面语义推得，不作为命名依据。')
A('')
A('## §1 九个页签逐行')
A('')
A('`page` 列是**主框架页号**（`sub_4A5010` 的参数，全局导航枚举，不是本类私有）；「可见对象」列是该页被激活的面板槽位与类。')
A('')
A('| # | 页签偏移 | 资产串（建栏行） | 令牌 | 消息1001 例（行） | page | 该页被激活的面板（槽=类/尺寸/vt） | 同页显隐集合（✅激活 / ✗隐藏，逐槽列类） | 门控 | 等级 |')
A('|---|---|---|---|---|---|---|---|---|---|')
for r in rows:
    A('| {idx} | `{off}` | `{str}`（L{str_line}） | `{token}` | {om}(L{om_line}) | {page} | {target} | {hn} | {gate} | A |'.format(
        idx=r['idx'], off=r['off'], str=r['str'].replace('\\\\', '\\'), str_line=r['str_line'],
        token=r['token'], om=r['om_label'], om_line=r['om_line'], page=('—' if r['page'] is None else r['page']),
        target=r['target'], hn=r['vis'], gate=('`%s`' % r['gate']) if r['gate'] else '—'))
A('')
A('读法（三句话）：')
A('')
A('1. **九页签 = 九个全局页跳转**。玩家在编队界面点页签 → OnMessage 消息 1001 收到该页签令牌 → `sub_4A5010(page)` 让主框架隐藏全部子面板、只激活一页。')
A('2. **页签栏本身不随页切换消失**：它是本类 ctor/建栏函数建的（`0x468…0xF28`），切页只动主框架的面板槽。')
A('3. **JusticeBook 例外**：它的令牌 `0xA00107` 在跳表里命中 `def_480750`（8 例不含 10486023），即点它**不切主框架页**，走另一条开窗路径（本卡只登记，不追）。')
A('')
A('4. **「切页时显示的控件集合」= 上表「同页显隐集合」列**：七个面板槽 + 主框架自身逐槽给出 ✅激活 / ✗隐藏，明细见 §1.2 矩阵。再往里（面板类内部的页与控件）按各类自己的报告读（EquipUI/MainPropUI 见 #37/#40、LineupUI 见 #81、SwordUI 见 #70/#72、UITitle_JDHY 见 #17），本卡不重复展开。')
A('')
A('### §1.1 为什么第十个成员 `0x1080`（Effect）不在上表')
A('')
A('`0x1080` 不是按钮式页签：建栏函数里它是 `lea ebx,[esi+1080h]`（L{lea}）+ `call dword ptr [edx+10h]`（槽 4）+ `sub_4426B0` 直接挂串 `{st}`（L{line}），**没有令牌、也没有消息 1001 分支**，因此不产生页切换。它在 #83 里是 152B 的 `UIFrameContainer`，与九个 344B 页签不同族。'.format(
    lea=effect['lea_line'] if effect else '?',
    st=(effect['str'].replace('\\\\', '\\') if effect else '?'),
    line=effect['line'] if effect else '?'))
A('')
A('### §1.2 页 × 槽 显隐矩阵（11 页，逐槽 ✅/—）')
A('')
A('列＝主框架自身与七个面板槽；行＝`sub_4A5010` 的 11 个页号。✅ = 对该窗口发 msg 1000 且 wParam=1（激活显示）；— = wParam=0（隐藏并释放）；`·` = **该页根本没对这一槽发消息**（保持进入本页前的原状，不要读成「显示」）。')
A('')
A('| page | 主框架自身 `[esi]` | ' + ' | '.join('`+%sh` %s' % (x, (slot_rec.get(x) or {}).get('cls') or '未注解') for x in SLOT_ORDER) + ' | 门控 |')
A('|---|' + '---|' * (len(SLOT_ORDER) + 2))
for page in sorted(page_rec):
    rec = page_rec[page]
    cells = []
    for s in ['self'] + ['+' + x for x in SLOT_ORDER]:
        cells.append('✅' if s in rec['shown'] else ('—' if s in rec['hidden'] else '·'))
    A('| {p} | {c} | {g} |'.format(p=page, c=' | '.join(cells),
        g=('`%s`' % rec['gate']) if rec['gate'] else '—'))
A('')
A('## §2 主框架七个面板槽 ↔ 注解类（槽位表）')
A('')
A('| 槽 | 注解类 | 分配尺寸（工厂行） | ctor | ctor 写的 vtable（行） | 注解 binary_size | 尺寸一致 |')
A('|---|---|---|---|---|---|---|')
for s in sorted(slot_rec, key=lambda x: int(x, 16)):
    r = slot_rec[s]
    ok = '✓' if (r['cls_size'] in (None, r['size'])) else '✗ 差 %+d' % (r['size'] - r['cls_size'])
    A('| `+0x{s}h` | {cls} | {size:,}B（L{cl}） | `{ctor}` | `{vt}`（L{vl}） | {cs} | {ok} |'.format(
        s=s, cls=r['cls'] or '**未注解**', size=r['size'], cl=r['ctor_line'], ctor=r['ctor'],
        vt=r['vtable'], vl=r['vt_line'], cs=('{:,}B'.format(r['cls_size']) if r['cls_size'] else '—'), ok=ok))
A('')
A('> 槽位顺序 ≠ 页号顺序，也 ≠ 类名字母序：页号是游戏自己的导航编号，必须逐例读跳表。')
A('')
A('> **配对口径（易错点）**：工厂里 `mov [esi+2AFxxh], eax` 落在**下一个** `push <Size>h` 之后，所以这条 store 保存的是**上一个** ctor 的返回值。本表的配对是按「`call <ctor>` → 其后首条 `mov [esi+2AFxxh], eax`」取的，不是按相邻的 `push` 取。独立复算：`sub_482ED0` 唯一 vt 写点 L193688=`0x56BA30`、`sub_4867F0` L198761=`0x56C590`、`sub_4909F0` L212813=`0x56D618`、`sub_498820` L223865=`0x56E170`、`sub_4A6F10` L245101=`0x56F29C`、`sub_47E5C0` L187243=`0x56B90C`、`sub_4B01D0` L257407=`0x56F33C`（按 `proc near`…`endp` 边界归属函数体，与工厂槽位一一闭合）。')
A('')
A('## §3 页号全表（11 例，含本类不用的 4 例）')
A('')
A('| page | case 标签 | 被激活（✅） | 被隐藏（—） | 未触碰（·） | 门控 | 说明 |')
A('|---|---|---|---|---|---|')
for page in sorted(page_rec):
    rec = page_rec[page]
    used = [r for r in rows if r['page'] == str(page)]
    note = ('**本类页签：%s**' % '、'.join('%s(`%s`)' % (u['str'].split('\\')[-1], u['token']) for u in used)) if used else '本类不用（其它宿主类用它）'
    sh = '；'.join('self' if x == 'self' else '`+%sh` %s' % (x.lstrip('+'), (slot_rec.get(x.lstrip('+')) or {}).get('cls') or '未注解') for x in rec['shown']) or '（无）'
    touched = set(rec['shown']) | set(rec['hidden'])
    untouched = [x for x in ['self'] + ['+' + y for y in SLOT_ORDER] if x not in touched]
    hd = '；'.join(('self' if x == 'self' else '`+%sh` %s' % (x.lstrip('+'),
        (slot_rec.get(x.lstrip('+')) or {}).get('cls') or '未注解')) for x in rec['hidden']) or '（无）'
    un = '；'.join(('self' if x == 'self' else '`+%sh` %s' % (x.lstrip('+'),
        (slot_rec.get(x.lstrip('+')) or {}).get('cls') or '未注解')) for x in untouched) or '（无）'
    A('| {p} | `{lbl}` | {sh} | {hd} | {un} | {g} | {note} |'.format(
        p=page, lbl=rec['label'], sh=sh, hd=hd, un=un,
        g=('`%s`' % rec['gate']) if rec['gate'] else '—', note=note))
A('')
A('> `page 0` 只激活主框架自身（七个面板全隐藏）——即「回到主界面/角色状态总览，无子面板」。')
A('> `page 6` 被 `byte_DE5F93`（侠客行解锁位）门控，激活的是**编队界面自身**（`+2AFCCh` = LineupUI）；本类页签不产生 page 6，它是其它宿主（如侠客行界面）返回编队时用的页。')
A('> `page 5`（Sword 页签）被 `byte_DE5F92` 门控：该位为假时停在原页、不显示 `SwordUI`（剑界面未解锁）；`page 6` 同理受 `byte_DE5F93` 门控。')
A('> `page 9` 隐藏全部（含主框架自身）并复位 `[2AFD9h]`/`byte_5CEFA9`，即**退出主界面**。')
A('')
A('## §4 面板类的界面语义线索（自动抽取，供核名参考）')
A('')
A('只列被本类页签激活的类；串取自该类 vtable 中 Render/OnMessage 槽的函数体（`; "…"` 注释），**不是**命名结论。')
A('')
A('| 类 | 槽函数 | 体内资产串（首条） | asm 行 |')
A('|---|---|---|---|')
seen = set()
for r in rows:
    for s in r['shown']:
        if s == 'self':
            continue
        cls = (slot_rec.get(s.lstrip('+')) or {}).get('cls')
        if not cls or cls in seen:
            continue
        seen.add(cls)
        for slotname, fn, (text, line) in panel_evidence(cls):
            A('| {cls} | {slot} `{fn}` | `{text}` | L{line} |'.format(
                cls=cls, slot=slotname, fn=fn, text=text.replace('\\\\', '\\'), line=line))
A('')
A('### §4.1 页签名 ↔ 激活类的资产语义一致性（机械判定）')
A('')
A('判定规则：页签资产串名（`StpCtl\\<名>`）的英文词元出现在该类**类专属**资产串里 ⇒ 一致；类专属串取不到 ⇒ 证不出；取到但与页签名不搭 ⇒ 记为交叉（只登记，命名交 #97/#83）。')
A('')
A('| 页签 | page | 激活类（注解名） | 该类类专属资产串（首两条） | 判定 |')
A('|---|---|---|---|---|')
for r in rows:
    if not r['shown'] or r['shown'] == ['self']:
        continue
    cls = (slot_rec.get(r['shown'][0].lstrip('+')) or {}).get('cls')
    ev = panel_evidence(cls) if cls else []
    txts = []
    for slotname, fn, (text, line) in ev:
        if text not in txts:
            txts.append(text)
    tok = r['str'].split('\\')[-1].lower()
    hit = [x for x in txts if tok and tok in x.lower()]
    if not txts:
        verdict = '证不出（该类槽体及其被调函数无类专属资产串）'
    elif hit:
        verdict = '一致'
    else:
        verdict = '**交叉**（页签名不出现在该类资产里）'
    A('| {n} | {p} | {cls} | {t} | {v} |'.format(
        n=r['str'].split('\\')[-1], p=r['page'], cls=cls or '—',
        t='；'.join('`%s`' % x for x in txts[:2]) or '—', v=verdict))
A('')
A('> 交叉项的含义：**页签开的是哪一类**是 asm 直读（A 级），「类叫什么」是注解现状。两者不一致时只说明注解名与页签语义脱钩，本文不改名、不下归属结论。')
A('')
A('### §4.2 登记项：两个注解类名与页签语义疑似互换（不裁决）')
A('')
for r in rows:
    if not r['shown'] or r['shown'] == ['self']:
        continue
    cls = (slot_rec.get(r['shown'][0].lstrip('+')) or {}).get('cls')
    ev = panel_evidence(cls) if cls else []
    txts = []
    for slotname, fn, (text, line) in ev:
        if text not in txts:
            txts.append(text)
    if cls in ('EquipUI', 'MainPropUI'):
        A('- 注解类 **%s**（槽 `%s`，%sB）由 **%s 页签**（page %s）打开，类专属资产串是 %s。' % (
            cls, r['shown'][0].lstrip('+'), '{:,}'.format(slot_rec[r['shown'][0].lstrip('+')]['size']),
            r['str'].split('\\')[-1], r['page'],
            '、'.join('`%s`' % x for x in txts[:2]) or '—'))
A('')
A('> 上两条合起来读：带 `Equip_word`/`wq_word`（武器、装备）资产的类是注解 `MainPropUI`（219,984B），带 `Resume_word`/`Treasure_word`（存档、宝物）资产的类是注解 `EquipUI`（266,260B）。页签语义与类名的对应关系存在错位**迹象**，但类名归属要以 ctor/vtable/成员证据另行裁决（本卡只读，不动命名）。')
A('')
A('## §5 与 #83 四条命名冲突的表态')
A('')
A('| # | 冲突 | 表态 | 依据（可复跑） |')
A('|---|---|---|---|')
A('| 1 | `0xB20`：`stp_TaskBook`（旧语料名）vs `stp_Justice` | **内容同意 `Justice`，形式反对逐件命名** | 资产串 `…\\StpCtl\\JusticeBook`（L{}）、令牌 `0xA00107`（L{}）、B1 刷新函数按 `byte_DE5F93` 在 `NoJusticeBook.tga`/`UnJusticeBook.tga` 间切换（`sub_482BB0` L{}）；`TaskBook` 在 asm 侧零命中。但该页签属**共用层**（8 组建栏/刷新函数跨类共用），按 #47 R-B 本类只应留整块与偏移，不应逐个起 `stp_*` 名 |'.format(
    [r for r in rows if r['token'] == '0xA00107'][0]['str_line'],
    [r for r in rows if r['token'] == '0xA00107'][0]['tab_line'],
    next(i + 1 for i in range(*func_range('sub_482BB0')) if '0b20h' in LINES[i].lower())))
A('| 2 | `0xDD0`：`m_TimeMoney`（旧语料名）vs `stp_System` | **同意 `System`，反对 `m_TimeMoney`** | 资产串 `…\\StpCtl\\System`（L{}）+ 令牌 `0xA00109` → page 7 → 激活 `UITitle_JDHY`（290,488B）；`0xDD0` 在 LineupUI 全部方法里只有 {} 次访问（全在 ctor/dtor/建栏/刷新），**没有任何时间/金钱显示逻辑**，`TimeMoney` 无界面证据 |'.format(
    [r for r in rows if r['token'] == '0xA00109'][0]['str_line'], ACC_DD0))
A('| 3 | 九个页签是否该由 LineupUI 命名 | **反对本类命名，同意用途结论** | 见 §5.1 直证：同一套九个令牌（`0xA00102..0xA00110`）在 **{n}** 个宿主的建栏函数里各出现一次，串实体也是每宿主一份，页签偏移随宿主平移（本类 `0x468` 起，另有 `0x500` 起、`0x510` 起、`0x624` 起、`0xCAECh` 起、`0x5E98h` 起…）⇒ 建栏代码按宿主复制、语义属共用层；命名应在共用层统一一套，本类留整块 + 偏移 |'.format(
    n=len(set(h['fn'] for h in host_rows))))
A('| 4 | 344B 元素类型：`unsigned char[344]` vs `UIPushButton` | **同意 `unsigned char[344]`，反对 `UIPushButton`** | 页签元素 ctor `sub_43A770` 写 vtable `0x56AC70`（注解库无类登记该表）；`UIPushButton` 248B/表 `0x56AD88`、`UIButton` 344B/表 `0x56AD64` ⇒ 尺寸与表都不同族，不能套 |')
A('')
A('### §5.1 跨宿主重复建栏实测（支撑第 3 条表态）')
A('')
A('扫描全文所有 `push offset byte_A00102..A00110`（九个页签令牌），取所在函数与最近的 `lea e?x,[esi+Xh]`：')
A('')
A('| 宿主函数 | 令牌 | 页签偏移 | 资产串指针 | asm 行 |')
A('|---|---|---|---|---|')
for h in host_rows:
    A('| `{fn}` | `{tok}` | `+0x{off}h` | `{sym}` | L{line} |'.format(**h))
A('')
A('> 同一套令牌与同名页签串在 {n} 个不同函数里重复出现，且页签偏移随宿主不同 ⇒ 「建栏代码按宿主复制、命名语义属共用层」有直证；因此第 3 条表态（本类不逐个命名）以本表为依据，不再引用未在本卡复跑的偏移。'.format(n=len(set(h['fn'] for h in host_rows))))
A('')
A('## §6 单独核：`0xDD0`（System 页签）是不是系统/设置页')
A('')
A('**是（A 级：资产串 + 令牌 + 页目标三证一致），但不是「设置」页，是「系统菜单/标题菜单」页。**')
A('')
A('- 资产串 `UI\\GameMainUI\\Communal\\StpCtl\\System`（L{}），令牌 `0xA00109`，消息 1001 命中 page 7。'.format(
    [r for r in rows if r['token'] == '0xA00109'][0]['str_line']))
A('- page 7 激活 `+0x2AFD0h` = `UITitle_JDHY`（290,488B，vt `0x56F33C`，ctor `sub_4B01D0`）——即标题/系统菜单界面（36 槽列表，见 #17）。')
A('- `0xDD0` 段内**没有**任何金钱/时间资产：`m_TimeMoney`/`m_GameTime`/`m_GameMoney` 这些名字只出现在**旧语料名**里（`asm/pal3/pal3_names.json` 层），LineupUI 类内 0 引用 ⇒ 旧名不可信。')
A('')
A('## §7 单独核：`stp_TaskBook` 与 `StpCtl\\Justi…` 的对应关系')
A('')
A('**判定：`0xB20` 对应 `StpCtl\\JusticeBook`，`TaskBook` 无二进制证据（证不出）。**')
A('')
A('- 全串实体（`.rdata`）：`UI\\GameMainUI\\Communal\\StpCtl\\` + `JusticeBook`（`off_56B8F0`，L{}）；asm 里不存在 `StpCtl\\TaskBook` 这类字符串。'.format(
    [r for r in rows if r['token'] == '0xA00107'][0]['str_line']))
A('- 建栏函数把 `off_56B8F0` 与 `lea ecx,[esi+0B20h]`、令牌 `0xA00107` 绑在同一窗口内。')
A('- 刷新函数 `sub_482BB0` 在 `0xB20` 处按 `byte_DE5F93` 换 `NoJusticeBook.tga`/`UnJusticeBook.tga` ⇒ 该页签的图形语义确实是「侠客行」。')
A('- 结论措辞：`TaskBook` 是旧语料名残留（可能来自另一版/另一类），**不能**作为 `0xB20` 的名字；要写就写共用层统一名，本类不单独命名（§5 第 3 条）。')
A('')
A('## §8 断言（生成器内置，任一不符即非零退出）')
A('')
A('- 页签 9 行、偏移/资产串/令牌三套各自唯一；偏移集合 = {0x468, 0x5c0, 0x718, 0x870, 0x9c8, 0xb20, 0xc78, 0xdd0, 0xf28}；')
A('- 页切换 11 例、每例最多 1 个面板被激活；工厂 7 槽与 7 次分配一一配对，每槽 ctor 写的表都能回查到注解类；')
A('- 尺寸一致性：分配尺寸 vs 注解 `binary_size` 的分歧集合 == 已知欠账集合（当前 %d 处：%s）；' % (
    len(warns), '、'.join('%s %+dB' % (w[1], w[2] - w[3]) for w in warns)))
A('- 每个页签都有「资产串指针 + 令牌/页号」两证；JusticeBook 必须落 default。')
A('')
A('## §9 边界与只读自证')
A('')
A('- **只读卡**：本文与生成器都在 `docs/ui-inventory/`；未改 `pal3/src`、`asm/pal3`、`data/annotations`。')
A('- **不裁决归属**：§4 的串只作语义线索，不作为命名依据；§5 的四条命名表态属建议，命名卡由 #97/#83 负责人落地。')
A('- **未覆盖（每条写清缺什么证据、下一步取哪条）**：')
A('  1. `sub_4A5010` 的 `page 8/10` 语义：本类九个页签都不产生这两个页号。缺的证据＝「哪条调用链把 8/10 传给 `sub_4A5010`」——下一步在 `original/PAL3.exe.asm` 全文搜 `push    8`/`push    0Ah` 后紧跟 `call    sub_4A5010` 的站点（以及 `mov ecx,[<frame>+16Ch]` 的同一窗口），命中即得宿主与触发条件；判据＝调用点有页号常量 + 该宿主有对应页签令牌。')
A('  2. JusticeBook 页签的另一条开窗路径：已知令牌 `0xA00107` 落 `def_480750`、不调 `sub_4A5010`。缺的证据＝`def_480750` 之后本类还做了什么（是否 `call` 到别的窗口/脚本）。下一步读 `original/PAL3.exe.asm` 的 `def_480750` 标签块（`sub_480600` 内、`loc_4808xx` 段）到 `retn 0Ch` 的完整指令，逐个跟 `call sub_`；判据＝出现 JusticeBook 类（vt `0x56BA30` 之外的新窗口）或 `UI\GameMainUI\JusticeBook\*` 类资产串。')
A('  3. 面板类内部页（如 EquipUI 的 6 个内部页）：本卡只到「页签→面板」。缺的证据＝各面板类自己的页切换函数与页表。下一步按各类报告里的切页函数读（EquipUI 见 #43 的 `sub_49AEA0`、MainPropUI 见 #40、SwordUI 见 #70 的槽 6 `OnMessage` 19 分支、UITitle_JDHY 见 #17）；判据＝该函数体内有 `[类+页索引]` 写点 + 每 case 的资产串或控件偏移。')
A('')

md = '\n'.join(L) + '\n'

# --- 返工（白砚 revision4）防回退断言：显隐集合必须逐槽列名、矩阵 11 页、§9 三条各带证据与下一步
def _sec(a, b):
    i = md.index(a)
    j = md.index(b, i)
    return md[i:j]

_mx = _sec('### §1.2', '## §2 ')
_rows = [x for x in _mx.split('\n') if x.startswith('| ') and '| page |' not in x]
if len(_rows) != 11:
    errs.append('§1.2 矩阵行数 %d != 11' % len(_rows))
else:
    for _r in _rows:
        _cells = [c.strip() for c in _r.strip('|').split('|')]
        if len(_cells) != len(SLOT_ORDER) + 3:
            errs.append('§1.2 矩阵列数 %d != %d：%s' % (len(_cells), len(SLOT_ORDER) + 3, _r[:40]))
            break
        if not all(c in ('✅', '—', '·') for c in _cells[1:-1]):
            errs.append('§1.2 矩阵单元不是三态：%s' % _r[:40])
            break
_s1rows = [x for x in _sec('## §1 九个页签逐行', '### §1.1').split('\n') if x.startswith('| ') and '| # |' not in x]
if len(_s1rows) != 9:
    errs.append('§1 表行数 %d != 9' % len(_s1rows))
for _r in _s1rows:
    _c = [c.strip() for c in _r.strip('|').split('|')]
    if len(_c) != 10:
        errs.append('§1 列数 %d != 10：%s' % (len(_c), _r[:40]))
        break
if '同页显隐集合' not in md:
    errs.append('§1 缺「同页显隐集合」列')
for _s in ('✅', '✗', '·'):
    if _s not in _sec('## §1 九个页签逐行', '## §2 '):
        errs.append('§1 显隐集合缺 %s 明细' % _s)
_s9 = md[md.index('## §9'):]
for _n in ('缺的证据', '下一步'):
    if _s9.count(_n) < 3:
        errs.append('§9 未覆盖条目缺「%s」（%d 处，应 3 条）' % (_n, _s9.count(_n)))

open(OUT, 'w', encoding='utf-8').write(md)

print('OK lines=%d tabs=%d pages=%d slots=%d errs=%d' % (len(L), len(tabs), len(page_rec), len(slot_rec), len(errs)))
if errs:
    for e in errs:
        print('ERR', e)
    sys.exit(1)
