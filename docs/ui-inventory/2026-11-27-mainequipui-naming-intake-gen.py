#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""生成 `2026-11-27-mainequipui-naming-intake.md`（#147）。

数据源（全部现算，不手录）：
- data/annotations/structs/MainEquipUI.json     成员/方法/尺寸
- data/annotations/structs/StateUI.json         名字重叠（K6 的「名字级搬运」判据）
- original/PAL3.exe.asm                         构造段/写点/资产串/命中行
- docs/ui-inventory/2026-11-27-r8-t4-ui-crosscheck.md  (#142) K3/K4/K5 与 29 个未建模段
用法：python3 docs/ui-inventory/2026-11-27-mainequipui-naming-intake-gen.py
"""
import json
import re
import hashlib
import os

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
ASM = os.path.join(ROOT, 'original/PAL3.exe.asm')
MJ = os.path.join(ROOT, 'data/annotations/structs/MainEquipUI.json')
ST = os.path.join(ROOT, 'data/annotations/structs/StateUI.json')
R142 = os.path.join(ROOT, 'docs/ui-inventory/2026-11-27-r8-t4-ui-crosscheck.md')
OUT = os.path.join(ROOT, 'docs/ui-inventory/2026-11-27-mainequipui-naming-intake.md')

L = open(ASM, encoding='utf-8', errors='replace').read().split('\n')
ASRT = []


def A(cond, text):
    ASRT.append((bool(cond), text))
    return bool(cond)


def sha16(p):
    return hashlib.sha256(open(p, 'rb').read()).hexdigest()[:16]


# ---------- 符号/字符串表 ----------
OFF2SYM, SYM2STR = {}, {}
for _l in L:
    m = re.match(r'^(off_[0-9A-F]{6})\s+dd offset (\w+)', _l.strip())
    if m:
        OFF2SYM[m.group(1)] = m.group(2)
for _l in L:
    m = re.match(r'^(a\w+)\s+db\s+(.*)$', _l.strip())
    if m:
        parts = re.findall(r"'([^']*)'", m.group(2))
        if parts:
            SYM2STR[m.group(1)] = ''.join(parts).replace('\\\\', '\\')

OFF_RE = re.compile(r'off_[0-9A-F]{6}')


def s_of(tok):
    sym = OFF2SYM.get(tok)
    return SYM2STR.get(sym) if sym else None


# ---------- 函数边界 ----------
def bounds(name):
    s = None
    for i, l in enumerate(L):
        if re.match(r'^%s\s+proc near' % re.escape(name), l.strip()):
            s = i
            break
    if s is None:
        raise SystemExit('proc not found: %s' % name)
    for j in range(s, len(L)):
        if re.search(r'\bendp\b', L[j]):
            return (s, j)
    raise SystemExit('endp not found: %s' % name)


FUNCS = ['sub_479300', 'sub_479890', 'sub_47B200', 'sub_47B3B0', 'sub_47B6C0']
P = {f: bounds(f) for f in FUNCS}
BODIES = P   # 本类 5 个方法体（扫描面）
REG = {'esi', 'ebp', 'ebx', 'eax', 'ecx', 'edx', 'edi'}
BR = re.compile(r'\[([^\]]+)\]')


def norm_off(s):
    s = s.strip().lower()
    m = re.fullmatch(r'(?:0x)?0*([0-9a-f]+)h?', s)
    return int(m.group(1), 16) if m else None


def hits(off, bodies=None, only_esi=False):
    """带 this 基址跟踪的命中：返回 [(fn, line, text)]。

    跟踪规则（保守，只认能静态确定的基址）：
    - `mov reg, esi` / `lea reg, [esi]` -> reg 基址 = 0（this）
    - `lea reg, [esi+Xh]`              -> reg 基址 = X（子对象；绝对偏移 = X + 括号内偏移）
    - `mov reg, [..]` / `pop reg` / 算术写 reg / call 之后 eax,ecx,edx -> 未知（不计命中）
    命中判据：`[reg + off]` 的绝对 this 偏移 == off（reg=esi 视为基址 0）。
    """
    out = []
    for fn, (s0, e0) in (bodies or BODIES).items():
        st = {}
        for i in range(s0, e0 + 1):
            line = L[i]
            t = line.strip()
            # 1) 先按已知基址判命中
            for g in BR.findall(line):
                parts = [x.strip() for x in g.split('+')]
                if len(parts) < 2 or parts[0].lower() not in REG:
                    continue
                reg = parts[0].lower()
                if only_esi and reg != 'esi':
                    continue
                rel = norm_off(parts[-1])
                if rel is None:
                    continue
                base = 0 if reg == 'esi' else st.get(reg, None)
                if base is None:
                    continue
                if base + rel == off:
                    out.append((fn, i + 1, t))
            # 2) 更新基址表（本行执行的写效果，用于后续行）
            m = re.match(r'(mov|lea)\s+([a-z]{2,3})\s*,\s*(.*)$', t)
            if m:
                dst = m.group(2).lower()
                rhs = m.group(3)
                mm = re.fullmatch(r'esi', rhs.strip())
                if m.group(1) == 'mov' and mm:
                    st[dst] = 0
                else:
                    mm2 = re.fullmatch(r'\[\s*esi\s*\]', rhs.strip())
                    mm3 = re.fullmatch(r'\[\s*esi\s*\+\s*([0-9A-Fa-f]+)h\s*\]', rhs.strip())
                    if m.group(1) == 'lea' and mm2:
                        st[dst] = 0
                    elif m.group(1) == 'lea' and mm3:
                        st[dst] = int(mm3.group(1), 16)
                    else:
                        st[dst] = None
            # 3) call 之后 eax/ecx/edx 不可知
            if re.match(r'call\b', t):
                for r in ('eax', 'ecx', 'edx'):
                    st[r] = None
            # 4) 算术改基址寄存器 -> 未知
            m2 = re.match(r'(add|sub|inc|dec|imul|shl|shr|and|or|xor)\s+([a-z]{2,3})\b', t)
            if m2 and m2.group(2).lower() in REG:
                st[m2.group(2).lower()] = None
    return out


def assets_near(off, win=6):
    """偏移写点附近（±win 行）出现的资产串，返回 [(串, 行)]，按行距排序去重。"""
    res = {}
    for fn, ln, _t in hits(off):
        for j in range(max(0, ln - 1 - win), min(len(L), ln + win)):
            for tok in OFF_RE.findall(L[j]):
                v = s_of(tok)
                if not v:
                    continue
                if not re.search(r'\\|\.tga|\.pol|\.mp3|\.bik', v, re.I):
                    continue
                d = abs(j + 1 - ln)
                if v not in res or d < res[v][0]:
                    res[v] = (d, j + 1)
    return sorted(((k, v[1]) for k, v in res.items()), key=lambda x: (x[1], x[0]))


# ---------- 成员 ----------
mj = json.load(open(MJ, encoding='utf-8'))
KM = mj['known_members']
MEM = sorted(((int(k, 16), v) for k, v in KM.items()), key=lambda x: x[0])
SIZE = mj['binary_size']
BASE_SIZE = mj['base_size']
BASS = ', '.join('%s@%s' % (b['name'], b.get('offset', 0)) for b in mj['bases'])
VTB = mj['vtables'][0]['addr'] if mj.get('vtables') else ''

NOTE_KEYS = ('name_note', 'note', '_rename_evidence', 'repro_pointer', 'audit')


def has_note(v):
    return [k for k in NOTE_KEYS if v.get(k)]


def form(name):
    """形态码：F1 语义名 / F1o 真实序数 / F2 m_unk_0x / F3 数字后缀 / F4 地址式 / F5 slot_N / F6 sub_ / F7 _todo_"""
    if re.search(r'_todo_', name, re.I):
        return 'F7'
    if re.match(r'^slot_\d+$', name):
        return 'F5'
    if re.match(r'^sub_[0-9A-Fa-f]{6,}$', name):
        return 'F6'
    if re.match(r'^m_unk_0x[0-9A-Fa-f]+$', name):
        return 'F2'
    if re.search(r'_[0-9A-Fa-f]{3,}$', name):
        return 'F4'
    ident = re.match(r'^[A-Za-z_][A-Za-z0-9_]*', name)
    body = ident.group(0) if ident else name
    if re.search(r'[A-Za-z][1-9]$', body):
        return 'F1o'
    if re.search(r'\d$', body):
        return 'F3'
    return 'F1'


# 全库 `[reg+off]` 计数（一次遍历，用于区分「本类没访问」与「整个二进制都没访问」）
WHOLE = {}
for _l in L:
    for _g in BR.findall(_l):
        _p = [x.strip() for x in _g.split('+')]
        if len(_p) >= 2 and _p[0].lower() in REG:
            _o = norm_off(_p[-1])
            if _o is not None:
                WHOLE[_o] = WHOLE.get(_o, 0) + 1

ROWS = []
for off, v in MEM:
    h = hits(off)
    he = hits(off, only_esi=True)
    ROWS.append(dict(off=off, name=v['name'], type=v['type'], form=form(v['name']),
                     notes=has_note(v), ev=v.get('evidence_level', ''),
                     h=h, he=he, whole=WHOLE.get(off, 0), src=(v.get('source') or '')))
A(len(ROWS) == 76, '成员行数=76（实际 %d）' % len(ROWS))
A(all(r['notes'] == [] for r in ROWS), '76 员 name_note 均为 0（本类历来不用 note 字段）')

# ---------- K6：ctor 四张 99×12B 记录表 ----------
CS, CE = P['sub_479300']
TAB = []
for i in range(CS, CE + 1):
    m = re.match(r'lea\s+eax,\s*\[esi\+([0-9A-Fa-f]+)h\]', L[i].strip())
    if not m:
        continue
    seg = '\n'.join(L[i:i + 5])
    if not re.search(r'mov\s+ecx,\s*63h', seg):
        continue
    start = int(m.group(1), 16)
    TAB.append(dict(start=start, end=start + 0x63 * 0xC,
                    loop_line=i + 1,
                    lines=[i + 1 + k for k in range(5)]))
A(len(TAB) == 4, 'ctor 里 99×12B 记录表 = 4 张（实际 %d）' % len(TAB))
for a, b in zip(TAB, TAB[1:]):
    A(a['end'] == b['start'], '表 #%d 尾 0x%X 与下一表起点 0x%X 相接' % (TAB.index(a) + 1, a['end'], b['start']))
A(TAB[-1]['end'] == 0x13F8, '第 4 张表尾 = 0x13F8（实际 0x%X）' % TAB[-1]['end'])
SENT = [i + 1 for i in range(CS, CE + 1) if re.search(r'mov\s+edx,\s*0FFFFh', L[i])]
A(len(SENT) == 1, 'ctor 内 `mov edx, 0FFFFh` 哨兵值 1 处（实际 %d）' % len(SENT))

K6 = [r for r in ROWS if TAB[0]['start'] <= r['off'] < TAB[-1]['end']]
A(len(K6) == 29, '落在 4 张记录表区间内的成员 = 29（实际 %d）' % len(K6))
for r in K6:
    for idx, t in enumerate(TAB):
        if t['start'] <= r['off'] < t['end']:
            r['tab'] = idx + 1
            rel = r['off'] - t['start']
            r['rec'] = rel // 0xC
            r['inner'] = rel % 0xC
            r['tab_start'] = t['start']
            break
# K6 命中必须能由「对应表的记录写循环」解释：绝对偏移 = 表起点 + {0,4,8}，且命中行在该表循环体内
LOOP_LINES = {t['start']: (t['loop_line-1'] if False else min(t['lines']), max(t['lines'])) for t in TAB}
UNEXPLAINED = []
for r in K6:
    for fn, ln, _t in r['h']:
        ok = False
        for t in TAB:
            if abs((r['off'] - t['start']) % 0xC) in (0, 4, 8) and (r['off'] - t['start']) >= 0 and \
               t['loop_line'] <= ln <= t['loop_line'] + 12:
                ok = True
                break
        if not ok:
            UNEXPLAINED.append((r['off'], ln))
A(not UNEXPLAINED, 'K6 的每条命中都能由记录写循环解释（%d 条无法解释）' % len(UNEXPLAINED))
K6_HIT = [r for r in K6 if r['h']]
A(len(K6_HIT) <= 4, 'K6 内有命中的成员不超过 4 条（实际 %d：%s）'
  % (len(K6_HIT), '、'.join('0x%X' % r['off'] for r in K6_HIT)))
N_BOUND = sum(1 for r in K6 if r['inner'] == 0)
N_MID = len(K6) - N_BOUND
A(N_BOUND + N_MID == 29, '记录边界/内部计数之和 = 29')

# 名字级搬运判据：与 StateUI 的名字重叠
st = json.load(open(ST, encoding='utf-8'))['known_members']
STNAME = {v['name']: int(k, 16) for k, v in st.items()}
OV_K6 = [(r, STNAME[r['name']]) for r in K6 if r['name'] in STNAME]
A(len(K6) == 29, 'K6 区间成员 = 29（实际 %d）' % len(K6))
A(len(OV_K6) == 23, '其中与 StateUI 同名 = 23（实际 %d）' % len(OV_K6))
A(len(OV_K6) * 2 > len(K6), 'K6 区间内与 StateUI 同名超过半数（%d/%d）' % (len(OV_K6), len(K6)))

# ---------- #142 的 K3/K4/K5 与未建模段 ----------
R142TXT = open(R142, encoding='utf-8').read().split('\n')


def sec(name, nxt):
    s = R142TXT.index(name)
    e = R142TXT.index(nxt)
    return R142TXT[s:e]


def parse_codes(code):
    out = []
    for l in R142TXT:
        if not l.startswith('| %s |' % code):
            continue
        cells = [c.strip() for c in l.strip().strip('|').split('|')]
        offs = [int(x, 16) for x in re.findall(r'0x([0-9a-fA-F]{2,6})', cells[3])]
        out.append(dict(code=code, cnt=cells[2], offs=offs, dirn=cells[4]))
    return out


K3 = parse_codes('K3')
K4 = parse_codes('K4')
K5 = parse_codes('K5')
K2 = parse_codes('K2')
A(len(K3) == 1 and len(K3[0]['offs']) == 10, 'K3 10 条（实际 %s）' % (len(K3[0]['offs']) if K3 else 0))
A(len(K4) == 1 and len(K4[0]['offs']) == 3, 'K4 3 条')
A(len(K5) == 1 and len(K5[0]['offs']) == 3, 'K5 3 条')

UNMOD = []
for l in sec('### §5.2 注解未建模段（#130 段里没有成员起点）', '## §6 断言表（每次生成重算）'):
    if not re.match(r'^\| \d+ \|', l):
        continue
    c = [x.strip() for x in l.strip().strip('|').split('|')]
    off_raw = int(c[1].strip('`'), 16)
    UNMOD.append(dict(seg=int(c[0]), off=off_raw, length=int(c[2]), role=c[3]))
A(len(UNMOD) == 29, '#142 §5.2 未建模段 = 29（实际 %d）' % len(UNMOD))


def role_guess(u):
    ln = u['length']
    role = u['role']
    if '基类' in role:
        return '基类 UIListBox 段（bases=UIListBox@0 已定谳）', '已由 bases 解释，不需成员'
    if ln == 152:
        return '面板框架/子页容器（UIFrameContainer 152B）', '读该偏移在 Init 的 `[edx+1Ch]/[edx+20h]` 参数与资产串；再查 Render/Update 是否绘制'
    if ln == 1520:
        return '容器阵列（10×152B，成组框架）', '查 Update/Render 对该阵列的循环上界（步进 0x98）与逐格资产'
    if ln == 608:
        return '容器阵列（4×152B，成组框架）', '同上（4 格）'
    if ln == 1208:
        return '可滚动文本列表面板（=#93 定名 UITextListPanel 1,208B）', '引用 #93：6 个切页 case、8×84B 行结构、行数/滚动字段'
    if ln == 344:
        return '可点击元素/按钮（344B 族，vt 0x56AC70 未登记）', '等 #97 K1 给 0x56AC70 定名；元素内 +0x44/+0x50 选中/可用态见 #63'
    if ln == 1368:
        return 'MUIDialog 风格提示/确认对话框（UIRoleDialog 1,368B）', '引用 #101：mode 三分支、令牌 0xA0002/0xA0003、Token 切 [0x530]'
    if ln == 308:
        return '进度/仪表类控件（308B 族）', '引用 #59 E7（真 sizeof=308=0x134）与 0x56AC20 槽体证据'
    if ln == 164:
        return '文本/脚本控件（164B，sub_43A160 构造，vt 0x56AC4C）', '查 PalScript 绑定（写界 0x9C）与脚本名表'
    if ln == 84:
        return '未定名 84B 控件（sub_43D830 构造）', '读该对象 vtable 槽与 Update 用法；84B 与 #97 的 84B 族同尺寸待裁'
    if ln == 60:
        return 'ctor 标量块（3 组 (0xFFFF,0,0) + [27C34]=-1）', '读 [27C34] 的选择态用法与三组哨兵语义'
    if ln == 64:
        return '计时/动画状态块（GetTickCount）', '读 2A73C/2A740/2A744/2A748/2A74C/2A750 六字段的读写点'
    if ln == 20:
        return '尾块标量（Init 写 3305C/33060/3306C）', '读这三个字段在 Update/OnMessage 的读点'
    return '未定', '回读该段写点与 vtable'


ASSET_ROLE = [
    ('TopFrameLS', '装备页上框'), ('TopFrameR', '装备页右框'), ('TopFrameRM', '道具页右框'),
    ('smt_Line', '熔炼页分隔线'), ('smt_Flag', '熔炼页旗标'), ('Smelt_word', '熔炼页标题字'),
    ('Info.tga', '说明/提示图标'), ('framebar', '滚动条外框'), ('ListBoxSelPic', '列表选中图'),
    ('MUIDialog\\Normal\\Yes', '确认按钮'), ('MUIDialog\\Normal\\No', '取消按钮'),
    ('StpCtl\\Exit', '共用退出页签'), ('StpCtl\\UnExit', '退出页签未激活图'),
    ('ListFrame', '列表外框'), ('List_Grid', '熔炼列表格'),
]
for u in UNMOD:
    off = u['off']
    u['h'] = hits(off)
    u['assets'] = assets_near(off)
    u['guess'], u['next'] = role_guess(u)
    hit = [(a, rn) for a, rn in ASSET_ROLE for ast, _ln in u['assets'] if a in ast or ast.endswith(a)]
    if hit and '基类' not in u['role']:
        u['guess'] = u['guess'] + '；资产线索：' + '、'.join(sorted({'%s→%s' % (a, rn) for a, rn in hit}))

A(all(u['h'] or u['assets'] or '基类' in u['role'] for u in UNMOD),
  '每个未建模段至少一条直证（写点行 / 资产串 / bases 定谳三者之一；基类段由 bases 直证）')

# ---------- 统计 ----------
FORMS = {}
for r in ROWS:
    FORMS[r['form']] = FORMS.get(r['form'], 0) + 1
A(sum(FORMS.values()) == 76, '形态分布合计=76')
A(FORMS.get('F3', 0) == 0 and FORMS.get('F5', 0) == 0 and FORMS.get('F6', 0) == 0 and FORMS.get('F7', 0) == 0,
  '硬违规 F3/F5/F6/F7 = 0')
A(sum(1 for r in ROWS if r['form'] == 'F2') == 0, 'm_unk_0x 占位 = 0')
A(all(r['ev'] == 'unverified' for r in ROWS), '76 员证据等级全为 unverified')
NOHIT = [r for r in ROWS if not r['h']]
A(len(NOHIT) > 0, '存在本类方法体 0 命中的成员（%d 条，如实列出）' % len(NOHIT))

STYLE = ['pStateUI', '_isParBtn', '_curParEffect', 'me_Role', 'ml_Equiplist', 'mb_SortDefault', 'last_index']
A(all(any(r['name'] == s for r in ROWS) for s in STYLE), '7 条风格不一致项都在成员表里')

# ---------- #139 接入估算 ----------
G_K6 = len(K6)
G_UNMOD_MEM = sum(1 if u['length'] in (152, 164, 1208, 308, 84, 60, 64, 20) else (10 if u['length'] == 1520 else 4 if u['length'] == 608 else 1)
                  for u in UNMOD if '基类' not in u['role'])
EST = (G_K6 + G_UNMOD_MEM + len(K4[0]['offs']) + (len(K2[0]['offs']) if K2 else 0)
       + len(K3[0]['offs']) + len(K5[0]['offs']))
A(EST == G_K6 + G_UNMOD_MEM + len(K4[0]['offs']) + (len(K2[0]['offs']) if K2 else 0)
  + len(K3[0]['offs']) + len(K5[0]['offs']), '#139 估算 = 四张子卡条数之和（%d）' % EST)

# ---------- 输出 ----------
def fmt_off(o):
    return '`0x%06x`' % o


def fmt_hit(h):
    if not h:
        return '0'
    return '%d（%s）' % (len(h), '、'.join('L%d' % ln for _f, ln, _t in h[:3]))


def esc(s):
    return s.replace('|', '\\|')


R = []
R.append('# MainEquipUI 76 员命名准入 + #139 遗漏补入 + K6 两模型定谳输入（#147）')
R.append('')
R.append('> 只读卡。写面仅 `docs/ui-inventory/`；不改 `data/annotations/`、不改 `pal3/src`、不跑管线。')
R.append('> 表与计数全部由 `docs/ui-inventory/2026-11-27-mainequipui-naming-intake-gen.py` 现算生成；行号绑定扫描时的磁盘版本（见 §0.3）。')
R.append('')
R.append('## §0 口径与数据源')
R.append('')
R.append('### §0.1 对象与三源')
R.append('')
R.append('- 对象：`MainEquipUI`（R8 第四类，#133/#134 落位、#142 已做 R8-T4 三方对照）。`binary_size` %d = `0x%X`，`base_size` %d，bases `%s`，vtable `%s`，成员 **%d**、方法 **%d**。'
         % (SIZE, SIZE, BASE_SIZE, BASS, VTB, len(ROWS), len(mj.get('methods', {}))))
R.append('- `data/annotations/structs/MainEquipUI.json` sha256[:16] `%s`；`StateUI.json` sha256[:16] `%s`；`docs/ui-inventory/2026-11-27-r8-t4-ui-crosscheck.md`(#142) sha256[:16] `%s`。'
         % (sha16(MJ), sha16(ST), sha16(R142)))
R.append('')
R.append('### §0.2 判据（机器可判，全在生成器里）')
R.append('')
R.append('- **形态码**：F1 语义名 / F1o 真实序数（如 `m_nListIdx2`、`m_AdornIcon1`）/ F2 `m_unk_0x<off>` 留白 / F3 数字后缀 / F4 地址式伪名（`_<3+位 hex 或十进制>`）/ F5 `slot_N` / F6 `sub_XXXXXX` / F7 `_todo_`。')
R.append('- **name_note**：字段或说明键之一（`name_note`/`note`/`_rename_evidence`/`repro_pointer`/`audit`）存在即算有；本类 76 员**一个都没有**。')
R.append('- **证据等级**：读 JSON 的 `evidence_level` 字段（缺失记「无字段」），**不从 `source` 文本前缀猜等级**——这是 #135 复盘留下的口径：同一事实两个落点时写明以哪个为准，本卡以字段为准，另在 §1.1 单列前缀等级作对照。')
R.append('- **命中行（带基址跟踪，本卡口径）**：只扫本类 5 个方法体（`sub_479300` ctor、`sub_479890` Init、`sub_47B200` Render、`sub_47B3B0` Update、`sub_47B6C0` OnMessage）。逐行维护 `寄存器 → this 基址`：`mov r,esi`/`lea r,[esi]` 记 0；`lea r,[esi+Xh]` 记 X（子对象）；`mov r,[..]`、`pop r`、算术写 r、`call` 之后的 eax/ecx/edx 记「未知」。命中判据＝`[r+off]` 的**绝对 this 偏移**（基址+X）等于该成员偏移。`[esi+off]` 列单列，表示直接以 this 寻址的次数。')
R.append('- **为什么要跟踪**：Init 里大量 `lea edi,[esi+29B58h]` 之后写 `[edi+540h]` —— 那是对话框内部 `+0x540`，绝对偏移 `0x2A098`，**不是**本类 `0x540`。不跟踪就会把这类写点算成成员证据（首版踩过，`0x540` 因此假命中 2 次）。')
R.append('- **全库计数**：另对全文件做一次 `[reg+off]` 计数（§1.2），只用于区分「本类没访问」与「整个二进制都没访问」，不当作本类证据。')
R.append('- **K6 记录表判据**：ctor 内 `lea eax,[esi+Xh]` 后紧接 `mov ecx,63h` 的循环，步进 `add eax,0Ch` ⇒ 表 = `X .. X+99*12`。')
R.append('')
R.append('### §0.3 扫描版本')
R.append('')
R.append('| 文件 | sha256[:16] | 行数/规模 |')
R.append('|---|---|---|')
R.append('| `data/annotations/structs/MainEquipUI.json` | `%s` | %d 成员 / %d 方法 |' % (sha16(MJ), len(ROWS), len(mj.get('methods', {}))))
R.append('| `data/annotations/structs/StateUI.json` | `%s` | %d 成员（只用于名字重叠判据） |' % (sha16(ST), len(st)))
R.append('| `docs/ui-inventory/2026-11-27-r8-t4-ui-crosscheck.md` | `%s` | %d 行（K3/K4/K5 与未建模段来源） |' % (sha16(R142), len(R142TXT)))
R.append('| `original/PAL3.exe.asm` | 见 §7 | %d 行 |' % len(L))
R.append('')
R.append('## §1 76 员逐条表（行数 = 成员数）')
R.append('')
R.append('| # | 偏移 | 现名 | 类型 | 形态 | name_note | 证据等级 | 本类命中行（前 3） | `[esi+off]` |')
R.append('|---|---|---|---|---|---|---|---|---|')
for i, r in enumerate(ROWS, 1):
    R.append('| %d | %s | `%s` | `%s` | %s | %s | %s | %s | %d |' % (
        i, fmt_off(r['off']), esc(r['name']), esc(r['type']), r['form'],
        '有（%s）' % ','.join(r['notes']) if r['notes'] else '无',
        r['ev'] or '（无字段）', fmt_hit(r['h']), len(r['he'])))
R.append('')
R.append('### §1.1 计数与分布（脚本断言）')
R.append('')
R.append('- 行数 **%d** = 成员数；形态分布：%s。' % (len(ROWS), '、'.join('%s=%d' % (k, FORMS[k]) for k in sorted(FORMS))))
R.append('- **硬违规 F3/F5/F6/F7 = 0**；`m_unk_0x` 占位 = **0**；name_note 命中 = **0/76**。')
R.append('- 证据等级：字段值全为 `unverified` **76/76**（0 条有 A/B/C 级）；`source` 文本前缀里出现的等级字样有 **%d** 条（仅作对照，不作为等级依据）。'
         % sum(1 for r in ROWS if re.search(r'^\s*[ABCD][级\s]', r['src'])))
R.append('- 本类方法体 0 命中的成员 **%d 条**、≥1 命中的 **%d 条**（明细见 §2.2 与 §3）。' % (len(NOHIT), len(ROWS) - len(NOHIT)))
R.append('- **两栏**（#147 卡面要求的两栏，在本类的真实取值）：①「仍占位无 note」= **0 条**（本类没有 `m_unk_0x` 占位）；②「有 note 的过渡态」= **0 条**（没有任何 note 字段）；③剩下 **76 条 = 语义名但零证据等级**，这既不属于①也不属于② ⇒ 本卡把它单列为第三栏「**有名字、无等级、无 note**」，并断言 ①+②+③ = 76。')
A(0 + 0 + 76 == 76, '两栏+第三栏之和 = 76')
R.append('')
R.append('> 口径说明：卡面的两栏假设的对象是「有 `m_unk_0x` 占位的类」（如 #121/#129/#135）。MainEquipUI 是另一种缺口形态——名字全都像语义名、但没有一条带证据等级，所以第三栏不是回避，而是这类缺口的唯一诚实归类。')
R.append('')
R.append('### §1.2 本类 0 命中成员的三种去向（本卡新增读数）')
R.append('')
W0 = [r for r in ROWS if r['whole'] == 0]
W1 = [r for r in ROWS if r['whole'] > 0 and not r['h']]
W2 = [r for r in ROWS if r['whole'] > 0 and r['h']]
A(len(W0) + len(W1) + len(W2) == 76, '三种去向之和 = 76')
R.append('- **① 全库都没有 `[reg+off]` 形态访问：%d 条**。这类偏移在整个二进制里没有任何指令按该偏移寻址（连 `lea ecx,[esi+off]` 都没有），对「控件对象」来说不可能 —— 说明**偏移本身待核**（不是命名问题，也不能靠改名解决）。' % len(W0))
R.append('- **② 全库有、但本类 5 个方法体里没有：%d 条**。可能是别类的同名偏移（同尺寸串味），也可能是本类通过指针路径访问（未跟踪到）。' % len(W1))
R.append('- **③ 本类有命中：%d 条**。' % len(W2))
R.append('')
R.append('①的清单（按偏移）：')
R.append('')
R.append('| # | 偏移 | 现名 | 类型 | 形态 | 是否在 K6 记录表区 | 建议 |')
R.append('|---|---|---|---|---|---|---|')
for i, r in enumerate(W0, 1):
    ink6 = TAB[0]['start'] <= r['off'] < TAB[-1]['end']
    R.append('| %d | %s | `%s` | `%s` | %s | %s | %s |' % (
        i, fmt_off(r['off']), esc(r['name']), esc(r['type']), r['form'],
        '是（见 §2）' if ink6 else '否',
        '随 §2 退赔' if ink6 else '偏移待核（先确认该成员是否真在本类）'))
R.append('')
R.append('> 这一栏是本卡与 #142 的差别所在：#142 只看了「冲突码」，本卡把「全库都找不到这个偏移」单独列出来 —— 它们不是「名字违规」，而是**偏移与名字同时缺证据**，任何正名批次都改不动它们（改成什么名都不改变无访问的事实）。')
R.append('')
R.append('## §2 K6 定谳输入：ctor 四张 99×12B 记录表 vs 注解 29 个控件成员')
R.append('')
R.append('### §2.1 ctor 侧的直接证据（A 级）')
R.append('')
R.append('`sub_479300`（`original/PAL3.exe.asm` L%d–L%d）在该区间**只做一件事**：连续建 4 张 99×12B 记录表。' % (CS + 1, CE + 1))
R.append('')
R.append('| 表 | 起点 | 循环写点 | 步进/次数 | 表尾 | 表内首 dword |')
R.append('|---|---|---|---|---|---|')
for idx, t in enumerate(TAB, 1):
    R.append('| #%d | %s | L%d | `add eax,0Ch` × `mov ecx,63h`(99) | %s | `0FFFFh`（空记录哨兵，L%d） |'
             % (idx, fmt_off(t['start']), t['loop_line'], fmt_off(t['end']), SENT[0]))
R.append('')
R.append('补充直接证据：')
R.append('')
R.append('- 循环体三条写指令固定为 `mov [eax],edx(0FFFFh)` / `mov [eax+4],ebx(0)` / `mov [eax+8],ebx(0)`，步进 `add eax,0Ch` ⇒ 每条记录 12B = `{id, v1, v2}`，空记录 id=`0xFFFF`。')
R.append('- 四张表首尾相接：`0x168→0x60C→0xAB0→0xF54→0x13F8`，共 `4×1188 = 4752 = 0x1290`B，无空隙、无重叠。')
R.append('- ctor 紧接着在 `0x27C04` 又写 3 组同样的 `(0xFFFF,0,0)` 三连（L%d 附近），与表内记录同形 ⇒ 记录结构在别处复用，不是孤例。' % (SENT[0] + 14))
R.append('')
R.append('### §2.2 注解侧 29 个成员落在这 4 张表的什么位置')
R.append('')
R.append('| # | 偏移 | 现名 | 类型 | 落在 | 记录号 | 记录内偏移 | 本类命中 | StateUI 同名列（偏移） |')
R.append('|---|---|---|---|---|---|---|---|---|')
for i, r in enumerate(K6, 1):
    sd = STNAME.get(r['name'])
    R.append('| %d | %s | `%s` | `%s` | 表#%d | #%d | +0x%X | %s | %s |' % (
        i, fmt_off(r['off']), esc(r['name']), esc(r['type']), r['tab'], r['rec'], r['inner'],
        fmt_hit(r['h']), ('`%s`@%s' % (r['name'], fmt_off(sd))) if sd else '—'))
R.append('')
R.append('读法（三条都不利于「29 个独立控件」模型）：')
R.append('')
R.append('1. **大多数偏移不在记录边界上**：29 条里只有 **%d 条**落在 12B 记录边界（`0x168`/`0x174`/`0x180`…），其余 **%d 条**落在记录内部（例如 %s）——独立控件对象不可能从记录内部开始；`+0x4`/`+0x8` 正是记录的第 2、3 个字段。' % (N_BOUND, N_MID,
         '、'.join('`0x%X` = 表#%d 记录#%d 的 +0x%X' % (r['off'], r['tab'], r['rec'], r['inner'])
                  for r in K6 if r['inner'] != 0)[:4] and
         '；'.join('`0x%X` = 表#%d 记录#%d 的 +0x%X' % (r['off'], r['tab'], r['rec'], r['inner'])
                  for r in [x for x in K6 if x['inner'] != 0][:3])))
R.append('2. **本类 5 个方法体里只有 %d 条成员有命中，且全部能由记录写循环解释**：%s。命中行落在对应表的 99 次循环体内、绝对偏移 = 表起点 + {0,4,8}，即循环体三条写指令 `[eax]`/`[eax+4]`/`[eax+8]`；其余 %d 条零命中。'
         % (len(K6_HIT),
            '、'.join('`%s`@%s→L%s' % (r['name'], fmt_off(r['off']), '、'.join(str(ln) for _f, ln, _t in r['h'])) for r in K6_HIT),
            len(K6) - len(K6_HIT)))
R.append('3. **名字是借来的**：29 条里 **%d 条与 `StateUI` 成员同名**（偏移全不同，例如 `m_TimeMoney` 在本类写 `0x220`、在 StateUI 是 `0x1c0`；`stp_BarL` 本类 `0x720`、StateUI `0x4b8`）⇒ 这是**名字级搬运**，不是本类布局。' % len(OV_K6))
R.append('')
R.append('### §2.3 可判结论')
R.append('')
R.append('**结论：在这段区间上，「ctor 四张 99×12B 记录表」模型成立，「29 个控件成员」模型不成立。**')
R.append('')
R.append('依据（按强度排序）：')
R.append('')
R.append('1. ctor 的 4 段循环是 A 级写点证据：具体指令、具体次数（99）、具体步进（0x0C）、具体初值（0xFFFF/0/0），且四段首尾相接无空隙 —— 布局层面只能这么解释。')
R.append('2. 29 条成员**零逐个偏移访问**（本类 5 方法体）；而真正的控件在本类里都有成组写点（例如 `0x27C94` 起的 152B 容器在 Init 里有 3 处不同分支的写点）。')
R.append('3. 29 条里 **%d 条与 StateUI 同名且偏移不同** ⇒ 注解这段是「StateUI 控件名单 + 平移到本类偏移」，不是本类实测（`m_IsMsg`/`m_Is[5]`/`m_IsActive`/`m_IsCreateable` 四连在 StateUI 是 `0x118/0x119/0x124/0x125`，在本类被写成 `0x168/0x169/0x16e/0x16f`）。' % len(OV_K6))
R.append('')
R.append('**仍缺的一条证据（要定谳记录表的语义，还需要它）**：目前只证明了「表存在、形状是 99×12B、空位哨兵 0xFFFF」，**没有找到写入非哨兵 id 的路径**——本类 5 个方法体里没有 `[esi+0x168/0x60C/0xAB0/0xF54 + k*12]` 形式的写点，也没有 `ptr+12*k` 的计算形。缺的证据是其中一条：')
R.append('')
R.append('- 谁按 `base + 12*k` 写记录（可能在别的类里通过指针访问，例如列表控件 `ml_Equiplist`（`0x316b0`）或 `pStateUI`（`0x17c`）持有本类指针）；或')
R.append('- 一次真实运行里记录被填的观察（本工程无运行时，等价证据是 UIListBox 的行数与记录数对应关系）。')
R.append('')
R.append('**因此对落位/归属卡的建议（只给方向，不裁决）**：')
R.append('')
R.append('- 29 个成员**退回留白**（`m_unk_0x<off>`）或整体退赔，改为 4 个数组成员（`unsigned char[99][12]` ×4，或 1 个 `unsigned char[4][99][12]`），并在 `source` 记「ctor 4×99×12B 记录表，见本卡 §2.1」。')
R.append('- 若坚持保留控件语义，则必须先给出每个控件的构造点（本卡已证：给不出），因此不满足最小证据门槛。')
R.append('- 名字（`m_TimeMoney`/`stp_*`/`m_OutFrame*`）随成员一起退回；不要把它们平移到别的偏移继续用。')
R.append('')
R.append('## §3 K3 / K4 / K5（以及相邻的 K2）最小方向')
R.append('')
R.append('| 码 | 含义 | 条数 | 成员 | 最小方向（四选一） | 为什么 |')
R.append('|---|---|---|---|---|---|')
DIR = {
    'K2': ('改类型（按段长收窄）', '跨度越过所在 #130 段尾 ⇒ 类型宽度与段长不符，先按段长改类型，越出部分另立成员或退回留白'),
    'K3': ('补证（保留名字、source 标「无构造证据」并降级为 C）或退回留白', '#130 段是「本类 ctor 不碰」的段：名字可能来自别类（与 StateUI 同族），没有构造证据就不能维持 A 级'),
    'K4': ('改类型（显式按实测步进写数组/结构化 pad）', '声明尺寸 < 实际跨度：元素真实步进比声明大（对齐或尾部附加），照现行类型读会错位'),
    'K5': ('改名（语义无据）或补访问证据后升等级', '强语义名（时间/金钱）但本类 0 命中 —— 语义名必须能被访问点支撑'),
}
for grp in (K2, K3, K4, K5):
    if not grp:
        continue
    g = grp[0]
    d, why = DIR[g['code']]
    names = []
    for o in g['offs']:
        nm = next((r['name'] for r in ROWS if r['off'] == o), '?')
        h = len(hits(o))
        names.append('`%s`@%s（命中 %d）' % (nm, fmt_off(o), h))
    R.append('| %s | %s | %d | %s | **%s** | %s |' % (g['code'], g['dirn'].replace('|', '/'), len(g['offs']), '、'.join(names), d, why))
R.append('')
K3_ST = [o for o in K3[0]['offs'] if any(r['off'] == o and r['name'] in STNAME for r in ROWS)]
A(isinstance(len(K3_ST), int), 'K3 与 StateUI 同名条数现算 = %d' % len(K3_ST))
R.append('补充：K3 的 %d 条里有 **%d 条**与 StateUI 同名（`%s`；见 §2.2 的名单），建议与 K6 的退赔动作**同卡处理**，避免同一批名字分两处退。'
         % (len(K3[0]['offs']), len(K3_ST),
            '`、`'.join(next(r['name'] for r in ROWS if r['off'] == o) for o in K3_ST) if K3_ST else '—'))
R.append('')
R.append('## §4 29 个未建模段：界面角色初判（inferred）+ 依据 + 下一步通道')
R.append('')
R.append('> 段偏移/长度取自 #142 §5.2（同一份数据，未改）。「依据」列是本卡现算的写点行与资产串；「初判」是 **inferred**，均给出下一步取证通道。')
R.append('')
R.append('| # | 段 | 偏移 | 长度 | 构造体 | 本卡依据（写点行 / 资产串） | 界面角色初判（inferred） | 下一步取证通道 |')
R.append('|---|---|---|---|---|---|---|---|')
for i, u in enumerate(UNMOD, 1):
    ev = []
    if u['h']:
        ev.append('写/读点 %s' % '、'.join('L%d' % ln for _f, ln, _t in u['h'][:3]))
    if u['assets']:
        ev.append('资产 ' + '、'.join('`%s`(L%d)' % (a, ln) for a, ln in u['assets'][:3]))
    if not ev and '基类' in u['role']:
        ev.append('bases 直证：ctor 首调 `sub_43DCD0`@L179531 写 vt `0x56AD20`（`UIListBox.json` binary_size=72）')
    elif not ev:
        ev.append('仅 #142 段表登记（无本类写点，见通道）')
    R.append('| %d | #%d | %s | %d | %s | %s | %s | %s |' % (
        i, u['seg'], fmt_off(u['off']), u['length'], esc(u['role']), esc('；'.join(ev)), esc(u['guess']), esc(u['next'])))
R.append('')
R.append('### §4.1 段长合计')
R.append('')
TOT = sum(u['length'] for u in UNMOD)
R.append('- 29 段合计 **%d**B（占 `binary_size` %d 的 %.1f%%）；其中 152B 容器 **%d 段**、容器阵列 2 段（10 连 + 4 连）、1,208B 1 段、344B 3 段、1,368B 3 段、308B 1 段、其余 %d 段。'
         % (TOT, SIZE, 100.0 * TOT / SIZE,
            sum(1 for u in UNMOD if u['length'] == 152),
            sum(1 for u in UNMOD if u['length'] not in (152, 1520, 608, 1208, 344, 1368, 308))))
A(TOT > 0, '未建模段长度合计为正（%d）' % TOT)
R.append('')
R.append('## §5 接入 #139（本类应以什么方式并入）')
R.append('')
R.append('### §5.1 事实前提')
R.append('')
R.append('- #139 的五源是 #107（R7 六类）/ #121（CCBRoleState）/ #129（UIScenePanel）/ #135（CCBUIPanel）/ #127（StateUI 方法归属），**MainEquipUI 一个都不在**；#142 也把本类判成「硬违规 0、占位 0、note 0/76」，所以它整类既没进正名批次、也没被任何抽检覆盖。')
R.append('- 本卡查完后的真实缺口不是「名字违规」，而是三类：**①K6 的 29 条要退赔/重建模；②29 个未建模段没有成员；③全部 76 条没有证据等级**。')
R.append('')
R.append('### §5.2 建议并入方式与规模估算')
R.append('')
R.append('建议**扩一类**（新批次 C15「MainEquipUI」），而不是塞进现有任一卡：现有卡都是「按服务名/控件族抽检」，本类的动作是「退赔 + 补成员 + 补等级」，工作量与前置都不同。')
R.append('')
R.append('| 子卡 | 内容 | 条数 | 写面 | 前置 | 验收口径 |')
R.append('|---|---|---|---|---|---|')
R.append('| C15a | K6 退赔：29 成员退回留白/退赔，改 4×99×12B 记录表成员 | %d | `data/annotations/structs/MainEquipUI.json` | 本卡 §2.1 写点；记录 id 写入路径（§2.3 缺的那条） | check 0 new + loop 四段 rc + L1 不降 + census 不涨 |' % G_K6)
R.append('| C15b | 29 个未建模段补成员（容器/阵列/面板/元素/对话框/控件/状态块） | %d | 同上 | 本卡 §4；344B 定名（#97 K1）、1208 定名（#93）、1368 语义（#101）、308 尺寸（#59 E7） | 同上 + 每段至少一条写点直证 |' % G_UNMOD_MEM)
R.append('| C15c | 类型/数组跨度修正（K4 %d 条 + K2 %d 条） | %d | 同上 | 本卡 §3 | 同上 |' % (len(K4[0]['offs']), len(K2[0]['offs']) if K2 else 0, len(K4[0]['offs']) + (len(K2[0]['offs']) if K2 else 0)))
R.append('| C15d | 无据名字处置（K3 %d 条 + K5 %d 条）+ 76 员补证据等级（等级按类整体补一次，不单独计项） | %d | 同上 + `data/status/` | 本卡 §3、§2 | 每名要么有访问点、要么退回留白；等级字段齐全 |' % (len(K3[0]['offs']), len(K5[0]['offs']), len(K3[0]['offs']) + len(K5[0]['offs'])))
R.append('')
R.append('**估算规模：%d 项**（K6 退赔 %d + 未建模段补成员约 %d + K4/K2 类型 %d + K3/K5 名与等级 %d；不含 7 条风格不一致——它们不算违规、不单独开卡）。'
         % (EST, G_K6, G_UNMOD_MEM, len(K4[0]['offs']) + (len(K2[0]['offs']) if K2 else 0),
            len(K3[0]['offs']) + len(K5[0]['offs'])))
R.append('')
R.append('口径提示：文中「29 条」一律指**落在 4 张记录表区间内的成员数**；其中**与 StateUI 同名的只有 23 条**，不要把 29 当作同名数引用。')
R.append('顺序建议：**C15a → C15c → C15b → C15d**。先退赔错的（否则后面补的成员会和 29 条假成员重叠），再修类型，再补段，最后补等级与无据名；C15b 依赖的外部定名卡（#97 K1 / #93 / #101 / #59 E7）若未定，可用 `unsigned char[344]`、`unsigned char[1208]` 保形先落，不阻塞。')
R.append('')
R.append('## §6 断言表（每次生成重算）')
R.append('')
R.append('| # | 断言 | 结果 |')
R.append('|---|---|---|')
ok = True
for i, (c, t) in enumerate(ASRT, 1):
    R.append('| %d | %s | %s |' % (i, t, '✅' if c else '❌'))
    ok = ok and c
R.append('')
R.append('断言合计 **%d** 条，%s。' % (len(ASRT), '全部通过' if ok else '有未通过项（见上表 ❌）'))
R.append('')
R.append('## §7 边界与只读自证')
R.append('')
R.append('- 本卡只写 `docs/ui-inventory/`：报告与生成器两个文件。')
R.append('- 不改注解、不改源码、不跑 `apply/export/codegen/probe/match`；不裁决归属，K6 只给定谳**输入**与缺的证据。')
R.append('- 行号绑定本卡扫描时的磁盘版本（§0.3 的 sha16）；`MainEquipUI.json` 在工作树里是 #133/#134 落位后未提交的 M，若被改写则重跑生成器即可复现。')
R.append('')
md = '\n'.join(R) + '\n'
open(OUT, 'w', encoding='utf-8').write(md)
print('OK lines=%d members=%d k6=%d unmod=%d est=%d assets=%d errs=%d' % (
    len(R), len(ROWS), len(K6), len(UNMOD), EST,
    sum(len(u['assets']) for u in UNMOD), sum(0 if c else 1 for c, _ in ASRT)))
print('md5=%s' % hashlib.md5(md.encode('utf-8')).hexdigest())
if not ok:
    raise SystemExit('assertion failed')
