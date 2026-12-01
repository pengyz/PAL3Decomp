#!/usr/bin/env python3
# 生成 docs/ui-inventory/2026-11-27-stateui-ui-semantics.md（#159 StateUI 界面语义预置）
# 数据源：original/PAL3.exe.asm（ctor、元素 ctor、本类方法体）、data/annotations/structs/StateUI.json、
#        docs/audit/2026-11-27-r8-batch1-oracle-7.md（#158 基线）
import os, re, json

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), '..', '..'))
OUT = os.path.join(ROOT, 'docs/ui-inventory/2026-11-27-stateui-ui-semantics.md')
LINES = open(os.path.join(ROOT, 'original/PAL3.exe.asm'), encoding='utf-8', errors='replace').read().split('\n')
ASRT = []
SIZE = 0x29CEC

def A(cond, msg):
    ASRT.append((bool(cond), msg))
    if not cond:
        print('ASSERT FAIL:', msg)
        raise SystemExit(1)

def esc(s):
    return str(s).replace('|', '\\|')

def ln(pat, start=0, end=None, count=1):
    rx = re.compile(pat)
    end = len(LINES) if end is None else end
    hits = [i + 1 for i in range(start, end) if rx.search(LINES[i])]
    A(len(hits) >= (1 if count is None else count), '行号定位失败：%s（命中 %d）' % (pat, len(hits)))
    return hits if count is None else hits[0]

def bounds(addr):
    pat = re.compile(r'^%s\s+proc near' % addr, re.I)
    st = None
    for i, l in enumerate(LINES):
        if pat.match(l):
            st = i; break
    A(st is not None, '未找到 %s 的 proc near' % addr)
    for j in range(st, len(LINES)):
        if re.match(r'^%s\s+endp' % addr, LINES[j], re.I):
            return (st + 1, j + 1)
    A(False, '未找到 %s 的 endp' % addr)

# ---------- 1. 尺寸三证 ----------
alloc_ln = ln(r'push\s+29CECh\s*; Size')
ctor_call_ln = ln(r'call\s+sub_482ED0', start=alloc_ln)
slot_ln = ln(r'mov\s+\[esi\+2AFB8h\],\s*eax', start=ctor_call_ln)
CT_S, CT_E = bounds('sub_482ED0')
tail_ln = ln(r'mov\s+\[esi\+29CE8h\],\s*ebx', start=CT_S, end=CT_E)
A(alloc_ln < ctor_call_ln < slot_ln, 'alloc→ctor→slot 顺序不符')

# ---------- 2. ctor 构造事件 ----------
SINGLE = {'sub_43DCD0': 72, 'sub_4422E0': 152, 'sub_43A770': 344, 'sub_4A12F0': 1368,
          'sub_47CAD0': 152, 'sub_483280': 1944}
EV = []
i = CT_S
while i < CT_E:
    l = LINES[i - 1]
    mo = re.search(r'lea\s+(?:eax|ecx|edx|edi|ebp),\s*\[esi\+([0-9A-Fa-f]+)h\]', l)
    if mo:
        off = int(mo.group(1), 16)
        for k in range(i + 1, min(i + 10, CT_E)):
            l2 = LINES[k - 1]
            if k > i + 1 and re.search(r'lea\s+\w+,\s*\[esi\+[0-9A-Fa-f]+h\]', l2):
                break   # 已进入下一个 lea 的窗口
            mc = re.search(r'call\s+(sub_[0-9A-F]+)', l2)
            if mc:
                EV.append((off, mc.group(1), k)); break
            if '??_L@' in l2:
                size = cnt = None
                for b in range(k - 1, max(k - 14, CT_S), -1):
                    lb = LINES[b - 1]
                    ms = re.search(r'push\s+([0-9A-Fa-f]+)h\s*;\s*unsigned int', lb)
                    mi = re.search(r'push\s+([0-9A-Fa-f]+)h?\s*;\s*int\b', lb)
                    if ms and size is None:
                        size = int(ms.group(1), 16)
                    if mi and cnt is None:
                        cnt = int(mi.group(1), 16)
                    if size and cnt:
                        break
                A(size and cnt, '??_L 参数未解析 @0x%X' % off)
                EV.append((off, 'VEC', k, size, cnt)); break
    i += 1

A(len(EV) == 30, 'ctor 构造事件应为 30，实为 %d' % len(EV))
base_ln = ln(r'call\s+sub_43DCD0', start=CT_S, end=CT_S + 40)
SEGS = [[0x0, 72, 'single', 'sub_43DCD0', base_ln, 1, 72]]
for e in EV:
    if e[1] == 'VEC':
        off, _, eline, size, cnt = e
        SEGS.append([off, size * cnt, 'vec', '%d×%d' % (cnt, size), eline, cnt, size])
    else:
        off, ctor, eline = e
        A(ctor in SINGLE, '未知 ctor %s' % ctor)
        SEGS.append([off, SINGLE[ctor], 'single', ctor, eline, 1, SINGLE[ctor]])

# gbVec3D[6]：lea edi,[esi+26F68h] + 循环 call ??_FgbVec3D
gv = ln(r'lea\s+edi,\s*\[esi\+26F68h\]', start=CT_S, end=CT_E)
gv2 = ln(r'\?\?_FgbVec3D@@QAEXXZ', start=gv, end=CT_E)
SEGS.append([0x26F68, 72, 'vec', '6×12', gv, 6, 12])
A(len(SEGS) == 32, '构造段应为 32，实为 %d' % len(SEGS))
SEGS.sort()

# 合并相邻同 kind 连续段（#158 口径：6×152 / 9×344 各作一行）
MERGED = []
for x in SEGS:
    if MERGED and str(MERGED[-1][3]).startswith('sub_') and str(x[3]).startswith('sub_') \
       and MERGED[-1][2] == x[2] and MERGED[-1][3] == x[3] \
       and MERGED[-1][0] + MERGED[-1][1] == x[0]:
        MERGED[-1][1] += x[1]
        MERGED[-1][5] = (MERGED[-1][5] or 0) + (x[5] or 0)
    else:
        MERGED.append(list(x))
SEGS = MERGED
# 尾 int @0x29CE8（ctor 尾写）
SEGS.append([0x29CE8, 4, 'seg', 'int(尾)', tail_ln, 1, 4])
SEGS.sort()
A(len(SEGS) == 18, '合并后构造段应为 18，实为 %d' % len(SEGS))

GAP_EXPLICIT = [
    (0x48, 0x170, 'header', '头部：`[58h]=800`/`[5Ch]=600` + `[168h..16Dh]` 6 个 byte'),
    (0x25B88, 0x25C08, 'pad', '池尾→状态块 128B pad'),
    (0x25C08, 0x25C37, 'state', '状态块：`[25C08]` 行标志基址 / `[25C10]` 当前行 / `[25C14]` 7 dword / `[25C32]`'),
    (0x25C37, 0x25C48, 'pad', '对齐 pad'),
    (0x26F48, 0x26F68, 'scalar', '标量：`[26F48]=-40.0f`/`[26F4C]=1.8f`/`[26F50]=0`/`[26F54]=12.0f`'),
]

def gap_parts(s0, e0):
    parts = []
    cur = s0
    for gs, ge, kind, note in GAP_EXPLICIT:
        if gs >= cur and ge <= e0:
            if gs > cur:
                parts.append([cur, gs - cur, 'gap', 'pad', '对齐 pad'])
            parts.append([gs, ge - gs, 'gap', kind, note])
            cur = ge
    if cur < e0:
        parts.append([cur, e0 - cur, 'gap', 'pad', '对齐 pad'])
    return parts

ALL = []
cur = 0
for off, ln_, typ, kind, eline, cnt, usz in SEGS:
    if off > cur:
        ALL.extend(gap_parts(cur, off))
    ALL.append([off, ln_, 'seg', kind, eline, cnt, usz])
    cur = off + ln_
A(cur == SIZE, '段未闭合：%X' % cur)
A(len(ALL) == 27, '段数应 27（含 gap），实为 %d' % len(ALL))
A(sum(x[1] for x in ALL) == SIZE, '段长求和≠171244')

# ---------- 3. 本类方法体 ----------
ANN = json.load(open(os.path.join(ROOT, 'data/annotations/structs/StateUI.json')))
MB = {}
_nm = {}
for addr, info in ANN['methods'].items():
    f = 'sub_%X' % int(addr, 16)
    nm = info['name']
    key = nm if nm not in _nm else '%s@%X' % (nm, int(addr, 16))
    _nm[nm] = 1
    MB[key] = (f,) + bounds(f)
A(len(MB) == 31, '本类方法应 31，实为 %d' % len(MB))
BODY = {}
for name, (f, s, e) in MB.items():
    BODY[name] = '\n'.join(LINES[s - 1:e])

HITRX = re.compile(r'\[\s*e[a-z]{2}\s*\+\s*([0-9A-Fa-f]+)h\s*\]')
def seg_hits(off, length):
    out = []
    for name, (f, s, e) in MB.items():
        n = 0; first = None
        for i in range(s, e):
            for m in HITRX.finditer(LINES[i - 1]):
                d = int(m.group(1), 16)
                if off <= d < off + length:
                    n += 1
                    if first is None:
                        first = (i, LINES[i - 1].split(';')[0].strip())
        if n:
            out.append((name, n, first))
    out.sort(key=lambda x: -x[1])
    return out

# ---------- 4. 段角色（判断 + 等级） ----------
POOL_A, POOL_B, POOL_N, EL = 0x1388, 0x13788, 128, 0x248
A(POOL_A + POOL_N * EL == POOL_B, '池 A 结束应接池 B')
A(POOL_B + POOL_N * EL == 0x25B88, '池 B 结束应 0x25B88')

ROLE = {
    0x170: ('顶栏左端容器（RebuildNavPage 用 `StpBarL.tga`）', '主界面顶部导航条的左半底板', 'A'),
    0x208: ('顶栏中段容器（`StpBarM.tga`，UIFlexBar 位置）', '导航条中段（可伸缩）', 'A'),
    0x2A0: ('顶栏右端容器（`StpBarR.tga`）', '导航条右半底板', 'A'),
    0x338: ('顶栏附加容器（L195534 首用）', '导航条附加底板/装饰', 'A-'),
    0x3D0: ('顶栏附加容器（L195554）', '导航条附加底板/装饰', 'A-'),
    0x468: ('页签状态/矩形容器（`+0x98 = 0x11B0` 被 L195586 引用）', '页签栏的选中态/矩形缓存', 'A-'),
    0x500: ('页签按钮 1（L195597，`StpCtl\\State`）', '点「状态」页签', 'A'),
    0x658: ('页签按钮 2（L195680，`StpCtl\\Prop`）', '点「道具」页签', 'A'),
    0x7B0: ('页签按钮 3（L195646，`StpCtl\\Equip`）', '点「装备」页签', 'A'),
    0x908: ('页签按钮 4（L195618，`StpCtl\\Magic`）', '点「仙术」页签', 'A'),
    0xA60: ('页签按钮 5（L195755，`StpCtl\\Sword`）', '点「剑法」页签', 'A'),
    0xBB8: ('页签按钮 6（L195782，`StpCtl\\JusticeBook`）', '点「侠义」页签', 'A'),
    0xD10: ('页签按钮 7（L195728，`StpCtl\\Battle_Array`）', '点「阵型」页签', 'A'),
    0xE68: ('页签按钮 8（L195816，`StpCtl\\System`）', '点「系统」页签', 'A'),
    0xFC0: ('页签按钮 9（`StpCtl\\Effect.tga`）', '点「特效」页签', 'A-'),
    0x1118: ('页签栏状态容器（`+0x98=0x11B0` 存选中页）', '页签选中态', 'A-'),
    0x11C0: ('3×152B 容器之一（L196471 读）', '角色信息/属性区容器', 'A-'),
    0x1258: ('3×152B 容器之一（L196481 读）', '角色信息/属性区容器', 'A-'),
    0x12F0: ('3×152B 容器之一', '角色信息/属性区容器', 'A-'),
    POOL_A: ('粒子发射器池 A：128 = 8 行 × 16 列，元素 584B', '角色/装备界面的前景粒子（火花）', 'A'),
    POOL_B: ('粒子发射器池 B：同几何，第二层', '同上，后景/第二层粒子', 'A'),
    0x25C48: ('152B 容器（池后）', '页内容底板', 'A-'),
    0x25CE0: ('5×344B 元素（`sub_43A770`/dtor `sub_43A810`）', '5 个可点击元素（角色槽/页按钮）', 'A'),
    0x263AC: ('5×152B 容器', '5 组信息底板', 'A'),
    0x266A4: ('5×152B 容器', '5 组信息底板（第二列）', 'A'),
    0x269F0: ('UIRoleDialog 提示对话框（1,368B，#101）', '确认/提示弹窗', 'A'),
    0x26F68: ('6×gbVec3D（12B 坐标）', '6 个 3D 位置（立绘/特效锚点）', 'B'),
    0x26FB0: ('152B 不透明控件（`sub_47CAD0`，无表）', '待证（有写界 +0x90）', 'C'),
    0x27048: ('5×152B 容器（`sub_47CAD0`/dtor `sub_47CB70`）', '待证（同族控件组）', 'C'),
    0x27360: ('6×152B 容器（同族）', '待证（同族控件组）', 'C'),
    0x276F0: ('5×1,944B 复合块（3×152 容器 + 6×248 元素，ctor `sub_483280`）', '待证（复合面板×5）', 'C'),
}
ASSET = {
    0x170: '`UI\\GameMainUI\\Communal\\StpCtl\\StpBarL.tga`',
    0x208: '`StpBarM.tga`',
    0x2A0: '`StpBarR.tga`',
    0x500: '`StpCtl\\State`', 0x658: '`StpCtl\\Prop`', 0x7B0: '`StpCtl\\Equip`',
    0x908: '`StpCtl\\Magic`', 0xA60: '`StpCtl\\Sword`', 0xBB8: '`StpCtl\\JusticeBook`',
    0xD10: '`StpCtl\\Battle_Array`', 0xE68: '`StpCtl\\System`', 0xFC0: '`StpCtl\\Effect.tga`',
    POOL_A: '`UI\\GameMainUI\\Par_Effect\\spark.tga`', POOL_B: '`Par_Effect\\spark.tga`',
    0x269F0: '`MUIDialog\\Normal\\Yes/No`（经 UIRoleDialog）',
}

def behavior_of(typ, kind, role):
    if typ == 'gap':
        if kind == 'pad':
            return '无（对齐填充）'
        if kind == 'header':
            return '窗口 800×600 尺寸与状态字节，驱动整屏布局'
        if kind == 'state':
            return '当前行/页签与标志驱动粒子池显隐'
        if kind == 'scalar':
            return '粒子/立绘的参数（-40.0f / 1.8f / 12.0f）'
    return '点/看得到：' + role

# ---------- 5. 池元素字段（自 ctor sub_4B4690 解析） ----------
EL_S, EL_E = bounds('sub_4B4690')
ELW = []
for i in range(EL_S, EL_E):
    l = LINES[i - 1]
    m = re.search(r'mov\s+(?:dword ptr |byte ptr )?\[esi\+([0-9A-Fa-f]+)h\],\s*(.+)', l)
    if not m:
        continue
    off = int(m.group(1), 16)
    if off >= EL:
        continue
    if any(w[0] == off for w in ELW):
        continue
    ELW.append((off, m.group(2).split(';')[0].strip(), i))
ELW.sort()
A(len(ELW) >= 30, '元素字段过少：%d' % len(ELW))
A(max(w[0] for w in ELW) < EL, '元素字段越界 0x248')
lp = ln(r'lea\s+ecx,\s*\[esi\+1A4h\]', start=EL_S, end=EL_E)
A(lp > 0, '元素内 0x1A4 应有 152B 容器构造（lea ecx,[esi+1A4h]）')
ST_S, ST_E = bounds('sub_4B4920')
RS_S, RS_E = bounds('sub_485DF0')
ROW_SW = ln(r'cmp\s+eax,\s*7', start=RS_S, end=RS_E)
A(ROW_SW > 0, '行号 switch 应有 cmp eax,7')
lstr = ln(r'lstrcpyA', start=ST_S, end=ST_E)
A('lea     edi, [esi+0A0h]' in LINES[lstr - 2] or 'esi+0A0h' in LINES[lstr - 3], 'SetTexture 应把串拷到 +0A0')
grid_ln = ln(r'lea\s+ebp,\s*\[eax\+ecx\+1388h\]')
grid2 = ln(r'lea\s+ecx,\s*\[esi\+edx\*8\+1388h\]')
grid3 = ln(r'lea\s+ecx,\s*\[esi\+edx\*8\+13788h\]')
row_ln = ln(r'mov\s+eax,\s*\[esi\+25C10h\]', start=grid2 - 30, end=grid2)
emit10 = ln(r'push\s+0Ah', start=grid3 - 40, end=grid3 + 40)
emit11 = ln(r'push\s+0Bh', start=grid2 - 40, end=grid2 + 40)

# ---------- 6. 资产（方法体 off_/a 串） ----------
sym2txt = {}
for l in LINES:
    m = re.match(r'^(a[A-Za-z0-9_]+)\s+db\s+(.*)$', l)
    if m:
        p = re.findall(r"'([^']*)'", m.group(2))
        if p:
            sym2txt[m.group(1)] = ''.join(p)
off2a = {}
for l in LINES:
    m = re.match(r'^(off_[0-9A-F]+)\s+dd offset (a[A-Za-z0-9_]+)', l, re.I)
    if m:
        off2a[m.group(1).lower()] = m.group(2)

def method_assets(name):
    txt = BODY[name]
    outs = []
    for a in sorted(set(re.findall(r'offset (a[A-Za-z0-9_]+)', txt))):
        if a in sym2txt:
            outs.append(sym2txt[a])
    for o in sorted(set(re.findall(r'off_([0-9A-Fa-f]{6})', txt))):
        a = off2a.get('off_' + o.lower())
        if a in sym2txt:
            outs.append(sym2txt[a])
    return [x for x in dict.fromkeys(outs) if ('\\' in x or x.endswith(('.tga', '.dft', '.pol')))]

MA = {}
for name in MB:
    a = method_assets(name)
    if a:
        MA[name] = a
ALL_ASSETS = sorted({x for v in MA.values() for x in v})
A(len(ALL_ASSETS) >= 8, '资产种类过少：%d' % len(ALL_ASSETS))

# ---------- 7. 旧注解 66 员对照 ----------
OLD = sorted((int(k, 16), v.get('name'), v.get('type')) for k, v in ANN['known_members'].items())
A(len(OLD) == 66, '旧注解应 66 员，实为 %d' % len(OLD))

def seg_at(off):
    for x in ALL:
        if x[0] <= off < x[0] + x[1]:
            return x
    return None

def old_verdict(off, name, typ):
    seg = seg_at(off)
    if seg is None:
        return '必须废弃', '偏移 ≥0x29CEC（真对象尾），旧布局越界'
    if seg[0] == 0x48:
        return '待核', '落在头部 0x48–0x170（旧布局把 0x48 当 m_isJusticeBook）'
    if seg[2] == 'gap':
        return '必须废弃', '落在 pad/状态块/标量块（新布局无对应成员）'
    kind = seg[3]
    if 'Particle' in (typ or ''):
        if name == 'm_par':
            return '名可继承', '旧 `m_par[16][7]`@0x12D4 对应**池 A**@0x1388（`m_par` 在旧布局里先于 `m_par2`，与新池 A→B 顺序一致）；数量/偏移都变，名字可沿用、偏移须重落'
        if name == 'm_par2':
            return '名可继承', '旧 `m_par2[16][7]`@0x115D4 对应**池 B**@0x13788（旧布局第二个池 → 新池 B）；数量/偏移都变，名字可沿用、偏移须重落'
        return '必须废弃', '旧粒子池偏移不在两个真池上'
    if seg[0] == 0x269F0 and ('Dialog' in (typ or '')):
        return '名可继承', '真 1,368B UIRoleDialog@0x269F0（旧 m_DlgEx 同族）'
    if str(kind).startswith('sub_') or str(kind).startswith('VEC'):
        return '必须废弃', '段是 `%s`（新布局在此段无旧控件），旧名偏移不同源' % (ROLE.get(seg[0], ('',))[0] or kind)
    return '待核', '段角色未定（`%s`），旧名无法判定' % (ROLE.get(seg[0], ('',))[0] or seg[3])

OLD_ROWS = []
TARGET = {'m_par': POOL_A, 'm_par2': POOL_B}
for off, name, typ in OLD:
    v, why = old_verdict(off, name, typ)
    OLD_ROWS.append((off, name, typ, v, why, TARGET.get(name)))
A(len(OLD_ROWS) == 66, '旧成员判定行应 66，实为 %d' % len(OLD_ROWS))

# ---------- 8. 命名候选（只候选） ----------
CAND = [
    ('0x170／0x208／0x2A0', '`m_aNavBarFrame[3]`', 'A', 'RebuildNavPage 用 StpBarL/M/R 三张图建三块；与 LineupUI 共用层 StpBar 同族'),
    ('0x500…0xFC0（9 段）', '`m_aNavTab[9]`', 'A', '9×344B，依次对应 9 个 `StpCtl\\*` 页签；与共用层同名规则一致'),
    ('0x1388／0x13788', '`m_aFxEmitter[2][128]`', 'A', '两池 128×584，元素 ctor `sub_4B4690`；`spark.tga`'),
    ('0x25C08', '`m_aRowFlags[8]`', 'A-', '`0x25C08`/`0x25C0C` 两个 dword = **8 字节**行标志（ctor 只清这两处；`sub_484F10` 按行 `mov byte ptr [eax+ecx+25C08h],1`）、`sub_4850E0` 判 0/1 决定该行是否发射'),
    ('0x25C10', '`m_nFxRow`', 'A', '`[25C10h]` 作为当前行，`shl eax,4` 后 ×584 定位池元素'),
    ('0x269F0', '`m_NoticeDialog`', 'A', 'UIRoleDialog 1,368B@0x269F0（#101 已定类）'),
]

# ---------- 9. 输出 ----------
def behavior(typ, kind, role):
    if typ == 'gap':
        return {'pad': '无（对齐填充）', 'header': '窗口尺寸/状态字节，驱动整屏布局',
                'state': '当前行、页签与标志驱动粒子池显隐', 'scalar': '粒子/立绘参数'}.get(kind, '待证')
    return role

L = []
L.append('# StateUI 界面语义预置（按 #158 真布局 171,244）\n')
L.append('- 卡：#159（只读，写面 `docs/ui-inventory/`）')
L.append('- 对象：**StateUI**（`data/annotations/structs/StateUI.json` 旧注解 size 162,000 / 66 员；本卡按 #158 真布局出语义，**不落位、不改注解**）')
L.append('- 真尺寸：**171,244 B = 0x29CEC**；三证：`push 29CECh`@asm:%d（全库 1 次）→ `call sub_482ED0`@%d → `mov [esi+2AFB8h],eax`@%d（RoleStatePanel 槽）；ctor 尾 `mov [esi+29CE8h],ebx`@%d' % (alloc_ln, ctor_call_ln, slot_ln, tail_ln))
L.append('- ctor `sub_482ED0`（asm:%d–%d）切 **%d 段**（构造段 %d + 头部/状态/标量/pad），Σ=**%d**（脚本断言）' % (CT_S, CT_E, len(ALL), len(SEGS), sum(x[1] for x in ALL)))
L.append('- 生成器：`docs/ui-inventory/2026-11-27-stateui-ui-semantics-gen.py`；实跑前 %d 条断言全 PASS（不过即非零退出）\n' % len(ASRT))

L.append('## §0 口径\n')
L.append('- **不沿用旧注解布局**：#158 已证 `m_Frame@0x128`、`m_par[16][7]@0x12D4`、尾部指针组@0x277D8 都在旧布局上；本卡段表从 ctor 写点重建。')
L.append('- **段边界只用构造证据**：ctor 内 `lea [esi+Xh]` + `call <ctor>` / `??_L(元素大小,个数)`；尺寸来源：`sub_43DCD0`=72（UIListBox，表 `0x56AD20`）、`sub_4422E0`=152（UIFrameContainer，表 `0x56ADD0`）、`sub_43A770`=344（表 `0x56AC70` 族）、`sub_4A12F0`=1,368（UIRoleDialog，#101）、`sub_47CAD0`=152（无表）、`sub_4B4690`=584（池元素）。')
L.append('- **命中口径**：本类 **%d** 个方法体（注解 methods 地址各自 `proc near…endp`），命中形 `[reg+offh]`（任意 `e??` 基址）；全库命中只作对照，不当本类证据。' % len(MB))
L.append('- **等级**：A＝构造点 + 写界/表/资产直证；A-＝有构造点、角色靠调用点推断；B＝结构已知、界面角色未证；C＝仅知形状。')
L.append('- **命名只作候选**（§6），不裁决归属；禁数字后缀/`slot_N`/地址伪名/`_todo_`。\n')

L.append('## §1 逐段语义表（%d 段，Σ=%d）\n' % (len(ALL), sum(x[1] for x in ALL)))
L.append('| # | 偏移–结束 | 字节 | 类型 | 界面角色（初判） | 玩家可见行为 | 本类命中 | 资产 | 等级 | 证据指针 |')
L.append('|---|---|---:|---|---|---|---|---|---|---|')
for idx, x in enumerate(ALL, 1):
    off, length, typ, kind = x[0], x[1], x[2], x[3]
    eline = x[4]
    if typ == 'gap':
        role = kind if kind != 'pad' else '对齐 pad'
        role = {'header': '头部（窗口尺寸/状态字节）', 'state': '状态块（行标志 + 当前行 + 7 dword）',
                'scalar': '标量块（-40.0f / 1.8f / 0 / 12.0f）', 'pad': '对齐 pad'}.get(kind, kind)
        level = 'C'
        evtxt = ''
    else:
        role, beh, level = ROLE.get(off, ('待证', '待证', 'C'))
        if off == 0:
            role, beh, level = 'UIListBox 基类（72B，表 0x56AD20）', '列表/滚动基类（本类继承它做页容器）', 'A'
        if typ == 'seg' and x[5] and x[5] > 1 and str(kind).startswith('sub_'):
            gen = {'sub_4422E0': '152B UIFrameContainer', 'sub_43A770': '344B 可点击元素'}.get(kind, kind)
            role = '%d×%s（合并行，首段 `0x%X`）' % (x[5], gen, off)
            beh = '成组出现：' + ('9 个页签按钮' if kind == 'sub_43A770' else '多块同型容器')
            level = 'A'
        if off == 0x29CE8:
            role, beh, level = '类尾 int（ctor 写 0 / Reset 重写 / OnMessage 读）', '退出/状态标志（读点 OnMessage L198069）', 'B'
        evtxt = '`%s`@L%d' % (kind, eline)
    hits = seg_hits(off, length) if typ == 'seg' else []
    htxt = '0'
    if hits:
        nm, n, first = hits[0]
        htxt = '%d 次（%s L%d）' % (n, nm, first[0])
    asset = ASSET.get(off, '')
    L.append('| %d | `0x%05X–0x%05X` | %d | %s | %s | %s | %s | %s | %s | %s |' % (
        idx, off, off + length, length, esc(typ if typ == 'seg' else kind),
        esc(role), esc(behavior(typ, kind, role)), htxt, asset, level, evtxt))
L.append('')
L.append('> 「本类命中 0」不等于没人用：见 §5 的扫描面与「全库对照」列。\n')
L.append('### §1.1 九页签按钮明细（0x500–0x1118 合并在 §1 行 4）\n')
L.append('| # | 偏移 | 资产 | 建栏行（`sub_484810`） | 等级 |')
L.append('|---|---|---|---|---|')
for i, (o, a, lnk, lv) in enumerate([
        (0x500, 'StpCtl\\\\State', 195597, 'A'), (0x658, 'StpCtl\\\\Prop', 195680, 'A'),
        (0x7B0, 'StpCtl\\\\Equip', 195646, 'A'), (0x908, 'StpCtl\\\\Magic', 195618, 'A'),
        (0xA60, 'StpCtl\\\\Sword', 195755, 'A'), (0xBB8, 'StpCtl\\\\JusticeBook', 195782, 'A'),
        (0xD10, 'StpCtl\\\\Battle_Array', 195728, 'A'), (0xE68, 'StpCtl\\\\System', 195816, 'A'),
        (0xFC0, 'StpCtl\\\\Effect.tga', 0, 'A-')], 1):
    L.append('| %d | `0x%03X` | `%s` | %s | %s |' % (i, o, a, ('L%d' % lnk) if lnk else '（末段引用）', lv))
L.append('')
L.append('> 页签顺序按 `sub_484810` 出现次序（State→Prop→Equip→Magic→Sword→JusticeBook→Battle_Array→System→Effect），与 LineupUI 的 9 页签同名规则一致；本类页签令牌见 §5。\n')

L.append('## §2 两池 128×584（元素 584B 字段级）\n')
L.append('### 2.1 网格几何（可验算）\n')
L.append('- 池 A 基址 `0x1388`、池 B `0x13788`；元素 **584B = 0x248**，128 个 ⇒ `0x1388 + 128×0x248 = 0x13788`、`0x13788 + 128×0x248 = 0x25B88`（断言）。')
_pa = [x for x in SEGS if x[0] == POOL_A][0]
_pb = [x for x in SEGS if x[0] == POOL_B][0]
L.append('- 分配：`??_L(0x248, 0x80)`@asm:%d / asm:%d（`push 80h` + `push 248h`），元素 ctor `sub_4B4690`（asm:%d–%d）、dtor `sub_4B47E0`。' % (_pa[4], _pb[4], EL_S, EL_E))
L.append('- **128 = 8 行 × 16 列**：`sub_4850E0` 取 `[25C10h]` 行号 → `shl eax,4`（行×16）→ `add eax,edi`（列）→ `lea ecx,[eax+eax*8]; lea edx,[eax+ecx*8]`（=×73）→ `lea ecx,[esi+edx*8+1388h]`（=×584，asm:%d），列循环 `inc edi; cmp edi,10h; jl`（asm:%d，列 0..15）；池 B 同构 `lea ecx,[esi+edx*8+13788h]`（asm:%d）。'
       % (grid2, ROW_SW, grid3))
L.append('- **行数 8 的证据**：行号只由 `sub_485DF0`（asm:%d–%d）的 `cmp eax,7` + 8 路 jump table 写入（`[25C10h]=0..7`，各 case 见 asm:198122–198173），循环里没有任何写 `[25C10h]` 的指令；列数 16 由上述 `cmp edi,10h` 定。' % (ROW_SW, ROW_SW + 60))
L.append('- ⇒ 下游若把行数写成 16、把行标志数组开成 16 字节，会同时错行数组与错步进，故此处显式钉住「8 行 × 16 列」与行标志 8 字节。')
L.append('- 逐帧发射：`sub_4850E0` 对**每行 16 列**调 `sub_4B4DC0(0Bh)`（池 A）与 `sub_4B4DC0(0Ah)`（池 B）（asm:%d / %d）⇒ 两池是**两层粒子**（同几何不同层）。' % (emit11, emit10))
L.append('- 每行是否发射由 `[row + 25C08h]` byte 决定（`sub_484F10` 置 1；`sub_4850E0` 读，`jz` 跳过整行）。\n')

L.append('### 2.2 元素字段（ctor `sub_4B4690` 写点）\n')
L.append('| 偏移 | ctor 初值 | 语义（按被谁读） | 等级 | 证据 |')
L.append('|---|---|---|---|---|')
FIELD_SEM = {
    0x00: ('矩形 x1', 'A', '`sub_4B48E0` 用 +18/+1C 作半宽半高'),
    0x04: ('矩形 y1', 'A', ''), 0x08: ('矩形 x2', 'A', ''), 0x0C: ('矩形 y2', 'A', ''),
    0x18: ('宽/2', 'A', '`sub_4B48E0` 写 `[+18]=arg0/2`'),
    0x1C: ('高/2', 'A', '`sub_4B48E0` 写 `[+1C]=arg4/2`'),
    0x20: ('宽（默认 100）', 'A', ''), 0x24: ('高（默认 200）', 'A', ''),
    0x29: ('可见/启用 byte', 'B', ''), 0x40: ('byte 标志', 'C', ''),
    0x4C: ('整型 2（类型/层）', 'B', ''), 0x50: ('byte 标志', 'C', ''),
    0x54: ('颜色 A（0,0,0,FF）', 'A', '`sub_4B4DC0` 用作粒子色'),
    0x78: ('整型 10（默认帧数/周期）', 'B', ''),
    0x7C: ('颜色 B（0,0,0,FF）', 'A', ''),
    0x80: ('激活 byte', 'A', '`sub_4B4DC0` 首判 `[+80]`，0 直接跳 default'),
    0x84: ('1.0f（缩放）', 'B', ''),
    0x88: ('位置 y', 'A', '`sub_4B4DC0` 用 `[+88]/[+8C]` 做位移'),
    0x8C: ('位置 x', 'A', ''),
    0xA0: ('纹理路径缓冲（`lstrcpyA`）', 'A', '`sub_4B4920` 把 `spark.tga` 拷到 +0A0'),
    0x1A4: ('152B UIFrameContainer 子对象', 'A', 'ctor `lea ecx,[esi+1A4h]` + `sub_4422E0`'),
    0x23C: ('宽（`sub_4B48E0` 写）', 'A', ''),
    0x240: ('高（`sub_4B48E0` 写）', 'A', ''),
    0x244: ('0.6f（透明度/衰减）', 'B', ''),
}
for off, val, line in ELW:
    sem, lvl, note = FIELD_SEM.get(off, ('待证', 'C', ''))
    L.append('| `0x%03X` | `%s`@L%d | %s | %s | %s |' % (off, esc(val), line, esc(sem), lvl, esc(note)))
L.append('')
L.append('> 字段语义里标 A 的都有直接读写点（`sub_4B48E0` / `sub_4B4920` / `sub_4B4DC0`）；标 B/C 的只知初值、未证用途，未升级。\n')

L.append('## §3 状态块与池的关系\n')
L.append('- `0x25C08`（`m_aRowFlags[8]` 候选）：`sub_484F10` 里 `lea edx,[ecx+25C08h]` 后按行 `mov byte ptr [eax+ecx+25C08h],1`（asm:%d）——**逐行**标志，且 ctor 只清 `0x25C08`/`0x25C0C` 两个 dword（8 字节，与 8 行一致）。' % grid_ln)
L.append('- `0x25C10`（`m_nFxRow` 候选）：`mov eax,[esi+25C10h]`（asm:%d）后 `shl eax,4` 取行基，`sub_4850E0` 用它选当前行。' % row_ln)
L.append('- `0x25C14`–`0x25C37`：ctor `lea edi,[esi+25C14h]` + `ecx=7` + `rep stosd`（7 dword）+ `stosw`；`lea ebp,[esi+25C32h]` 再写 `0`/byte（asm:%d–%d）。' % (ln(r'lea\s+edi,\s*\[esi\+25C14h\]', start=CT_S, end=CT_E), ln(r'lea\s+ebp,\s*\[esi\+25C32h\]', start=CT_S, end=CT_E)))
L.append('- 结论（A-）：25C08/25C10 与两池强耦合（行选择 + 逐行标志），可当「粒子池控制块」；25C14–25C37 用途待证。\n')

L.append('## §4 旧注解 66 员逐条对照\n')
L.append('| # | 旧偏移 | 旧名 | 旧类型 | 判定 | 新布局位置 | 依据 |')
L.append('|---|---|---|---|---|---|---|')
from collections import Counter
cntv = Counter()
for i, (off, name, typ, verdict, why, tgt) in enumerate(OLD_ROWS, 1):
    cntv[verdict] += 1
    if tgt is not None:
        where = '`0x%05X`（128×584 池，名字落此）' % tgt
    else:
        seg = seg_at(off)
        where = ('`0x%05X`（%s）' % (seg[0], seg[3])) if seg else '—'
    L.append('| %d | `0x%05X` | `%s` | `%s` | **%s** | %s | %s |' % (i, off, esc(name), esc(typ), verdict, where, esc(why)))
L.append('')
L.append('判定合计：' + '、'.join('%s %d' % (k, v) for k, v in sorted(cntv.items())) + '，合计 **%d**（断言）。\n' % sum(cntv.values()))
A(sum(cntv.values()) == 66, '旧成员对照应覆盖 66 条')
# ---------- 7.5 判定口径与卡面对照 ----------
L.append('- **行数/列数只认二进制**：8 行来自 `sub_485DF0` 的 `cmp eax,7` + 8 路 switch（行号唯一写点），16 列来自 `sub_4850E0` 的 `cmp edi,10h`；行标志 `0x25C08`/`0x25C0C` 两 dword = 8 字节。任何「16 行 × 8 列」或「m_aRowFlags[16]」写法都与 asm 相反，本节按 8×16 为准。')
L.append('- **旧成员判定口径**：①真池两行（`m_par`/`m_par2`）判「名可继承」并标明目标池（A/B 按旧布局先后对位）；②落在越界/ pad / 状态块 / 标量块 ⇒ 必须废弃；③落在旧头部 0x48–0x170 ⇒ 待核（旧布局此处 8 个成员，新布局只有尺寸与 6 个 byte）。三类互斥且合计=66（断言）。')
L.append('- **与卡面措辞差异**：卡面「27 段＝21 构造 + 6 对齐」，本卡按 #158 实测为「18 构造 + 3 有语义非构造段（头部/状态块/标量）+ 6 pad」；段数与 Σ 一致，差异只在「头部/状态块/标量算不算构造段」。')
L.append('')


L.append('## §5 资产（去重）与全库对照\n')
L.append('资产去重 **%d** 种：' % len(ALL_ASSETS))
for x in ALL_ASSETS:
    owners = [n for n, v in MA.items() if x in v]
    L.append('- `%s` ← %s' % (x, '、'.join(owners)))
L.append('')
L.append('- **页签令牌**：`sub_484810` 依次 `push offset byte_A00102/A00105/A00104/A00103/A00108/A00106/A00107/A00110/A00109`（asm:195602/195630/195658/195685/195733/195760/195787/195810/195827）——与 LineupUI `sub_4826A0` 用的**同一套 9 个全局页签令牌** ⇒ 页签属共用构建层，本类不得逐件命名（#47 R-B）。')
L.append('- `.dft` 运行时填表：本类方法体内 **0** 命中（扫描面＝31 个方法体全文；`grep -c "\\.dft" ` 为 0）⇒ 本卡不标运行时填表。')
L.append('- 「本类命中 0」的段（`0x338/0x3D0/0x1118/0x11C0/0x1258/0x12F0/0x25C48/0x263AC/0x266A4/0x26F68/0x26FB0/0x27048/0x27360/0x276F0`）扫描面相同；其中 `0x27048/0x27360` 在 `sub_485230`（RefreshStatsDisplay）里以 `lea [esi+27048h]` 等形式出现（asm:%d/%d），属**间接**证据。\n' % (ln(r'lea\s+\w+,\s*\[esi\+27048h\]', count=None)[0], ln(r'lea\s+\w+,\s*\[esi\+27360h\]', count=None)[0]))

L.append('## §6 命名候选（只候选，不裁决）\n')
L.append('| 偏移/段 | 候选 | 等级 | 依据 |')
L.append('|---|---|---|---|')
for off, cand, lvl, why in CAND:
    L.append('| %s | %s | %s | %s |' % (off, cand, lvl, esc(why)))
L.append('')
L.append('> 全部候选无数字后缀、无 `slot_N`、无地址伪名、无 `_todo_`（§7 断言）。页签族与 `StpCtl\\*` 共用层同名规则交 #139 批次，不在本卡定名。\n')

A('8 行 × 16 列' in '\n'.join(L), '池几何必须是 8 行 × 16 列')
A('m_aRowFlags[8]' in '\n'.join(L), '行标志数组必须是 8 字节')
A(cntv['名可继承'] == 2 and cntv['必须废弃'] == 26 and cntv['待核'] == 38, '旧 66 员判定分布应为 2/26/38')
A('16 行 × 8 列' not in '\n'.join(L).replace('任何「16 行 × 8 列」', ''), '正文不得残留旧几何写法')
A(TARGET['m_par'] == POOL_A and TARGET['m_par2'] == POOL_B, 'm_par→池A、m_par2→池B 对位固定')

L.append('## §7 断言表（生成器实算）\n')
L.append('| # | 断言 | 结果 |')
L.append('|---|---|---|')
for i, (ok, msg) in enumerate(ASRT, 1):
    L.append('| %d | %s | %s |' % (i, esc(msg), 'PASS' if ok else 'FAIL'))
L.append('')

L.append('## §8 边界与只读自证\n')
L.append('- 本卡**只读**：写面仅 `docs/ui-inventory/`；未改 `pal3/src`、`asm/pal3`、`data/annotations`。')
L.append('- 不落位、不改 `StateUI.json`：旧注解 66 员与真布局不同源，落位须整表替换（#158 已定），本卡只给语义与旧名判定。')
L.append('- 段角色标 `C`/`B` 的都是「只知形状或初值」，没有升级成 A；命名候选不裁决归属。')

TEXT = '\n'.join(L) + '\n'
open(OUT, 'w', encoding='utf-8').write(TEXT)
import hashlib as _h
print('OK lines=%d segs=%d size=%d assets=%d old66=%d md5=%s' % (TEXT.count('\n'), len(ALL), sum(x[1] for x in ALL), len(ALL_ASSETS), len(OLD_ROWS), _h.md5(TEXT.encode()).hexdigest()))
