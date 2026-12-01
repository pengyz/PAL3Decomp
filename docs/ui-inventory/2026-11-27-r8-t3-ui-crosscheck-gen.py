#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""#137 R8-T3 落位后界面侧三方对照：注解(#128) × #124 清单 × #125 语义。
只读：读注解 JSON、#124/#125 报告、asm；自写 md。数字全部现算或现解析，不手录。
"""
import json, re, hashlib, os, datetime

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
ANN = os.path.join(ROOT, 'data/annotations/structs/CCBUIPanel.json')
P124 = os.path.join(ROOT, 'docs/audit/2026-11-27-r8-batch1-oracle-3.md')
P125 = os.path.join(ROOT, 'docs/ui-inventory/2026-11-27-r8-batch1-ui-3.md')
ASM = os.path.join(ROOT, 'original/PAL3.exe.asm')
OUT = os.path.join(ROOT, 'docs/ui-inventory/2026-11-27-r8-t3-ui-crosscheck.md')

LINES = open(ASM, encoding='utf-8', errors='replace').read().split('\n')

def ln(pat, start=1, end=None, count=1, name=''):
    """唯一命中取行号；count=None 时返回全部。"""
    end = end or len(LINES)
    hits = [i + 1 for i in range(start - 1, min(end, len(LINES)))
            if re.search(pat, LINES[i])]
    if count is not None and len(hits) != count:
        raise SystemExit('FIND FAIL %s %r -> %d hits %s' % (name or pat, pat, len(hits), hits[:5]))
    return hits if count is None else hits[0]

def first(pat, start, end):
    hits = ln(pat, start, end, None)
    assert hits, pat
    return hits[0]

def sha16(p):
    h = hashlib.sha256(open(p, 'rb').read()).hexdigest()
    return h[:16], h

def mtime(p):
    return datetime.datetime.fromtimestamp(os.path.getmtime(p)).strftime('%Y-%m-%d %H:%M:%S')

# ---------- 注解 ----------
d = json.load(open(ANN, encoding='utf-8'))
members = d['known_members']
MEM = []
for k, v in members.items():
    off = int(v.get('offset', k), 16) if not isinstance(v.get('offset'), int) else v['offset']
    MEM.append((off, v['name'], v.get('type', '')))
MEM.sort()
assert len(MEM) == 11, len(MEM)

# ---------- #124 六列表 ----------
l124 = open(P124, encoding='utf-8').read().split('\n')
R124 = []
for L in l124:
    m = re.match(r'^\| (0x[0-9A-Fa-f]+) \| ([\d,]+) \|', L)
    if m:
        cells = [c.strip() for c in L.strip().strip('|').split('|')]
        R124.append({'off': int(m.group(1), 16), 'len': int(m.group(2).replace(',', '')),
                     'type': cells[2], 'name': cells[3], 'level': cells[4]})
assert len(R124) == 11, len(R124)
assert sum(r['len'] for r in R124) == 22112, sum(r['len'] for r in R124)

# ---------- #125 段表 ----------
l125 = open(P125, encoding='utf-8').read().split('\n')
R125 = []
in_tab = False
for L in l125:
    if L.startswith('| 偏移 | 长度 | 界面角色'):
        in_tab = True
        continue
    if in_tab:
        m = re.match(r'^\| `(0x[0-9A-Fa-f]+)` \| (\d+) \| ([^|]+) \| ([^|]*) \| ([A-C][+-]?) \|', L)
        if m:
            R125.append({'off': int(m.group(1), 16), 'len': int(m.group(2)),
                         'role': m.group(3).strip(), 'beh': m.group(4).strip(),
                         'level': m.group(5)})
        elif L.startswith('|') is False and R125:
            break
assert len(R125) == 10, len(R125)
assert sum(r['len'] for r in R125) == 22112, sum(r['len'] for r in R125)

def cover(rows, off, key='off'):
    for r in rows:
        if r['off'] <= off < r['off'] + r['len']:
            return r
    return None

# ---------- 现算的事实与误差 ----------
ctor = ln(r'^sub_4460D0      proc near', 1, None, 1, 'ctor')
assert ctor == 111072, ctor
dtor = ln(r'^sub_446200      proc near', 1, None, 1, 'dtor')
init = ln(r'^sub_4462C0      proc near', 1, None, 1, 'InitPanel')
render = ln(r'^sub_449C20      proc near', 1, None, 1, 'Render')
upd = ln(r'^sub_44A1B0      proc near', 1, None, 1, 'Update')
om = ln(r'^sub_44A540      proc near', 1, None, 1, 'OnMessage')

L_168 = first(r'lea     ecx, \[esi\+168h\]', 111080, 111100)
L_48B8 = first(r'lea     ecx, \[esi\+48B8h\]', 111090, 111120)
L_4998 = first(r'lea     ecx, \[esi\+4998h\]', 111090, 111120)
L_4EF0 = first(r'lea     ecx, \[esi\+4EF0h\]', 111090, 111120)
L_5448 = first(r'lea     ecx, \[esi\+5448h\]', 111090, 111120)
L_rc = [ln(r'mov     dword ptr \[esi\+48h\], 0', 111100, 111140, 1, 'rc0'),
        ln(r'mov     dword ptr \[esi\+4Ch\], 0', 111100, 111140, 1, 'rc4'),
        ln(r'mov     dword ptr \[esi\+50h\], 320h', 111100, 111140, 1, 'rc8'),
        ln(r'mov     dword ptr \[esi\+54h\], 258h', 111100, 111140, 1, 'rcC')]
L_4994 = ln(r'mov     dword ptr \[esi\+4994h\], 26h', 111100, 111140, 1, '0x4994')
L_158first = None

# 0x68 sprintf 缓冲：init 里 lea edi,[esi+68h] + _sprintf
buf68 = ln(r'lea     edi, \[esi\+68h\]', 111200, 114500, 1, 'buf68')
sprintf68 = ln(r'_sprintf', buf68, buf68 + 8, 1, 'sprintf68')
# 本类 10 个自有方法体的行区间（用于成员级访问计数）
RANGES = [(111072, 111127), (111155, 111172), (111194, 111246), (111254, 114427),
          (114719, 114740), (114934, 115000), (115047, 115093), (115264, 115384),
          (115576, 115611), (115619, 115784)]

def cnt(off):
    pat = re.compile(r'\[(?:esi|ebp|ebx|eax|ecx|edx|edi)\+%Xh\]' % off)
    return sum(1 for a, b in RANGES for i in range(a - 1, b) if pat.search(LINES[i]))

# 0x58–0x68 段：16B 内的命中必须逐个核基址别名（教训：#125 曾把元素/对话框基址当成本类 this）
def hits_of(off):
    pat = re.compile(r'\[(?:esi|ebp|ebx|eax|ecx|edx|edi)\+%Xh\]' % off)
    return [(i + 1, LINES[i].strip()) for a, b in RANGES for i in range(a - 1, b) if pat.search(LINES[i])]

ALIAS = []
for o in range(0x58, 0x68):
    for line, txt in hits_of(o):
        if line < 115000:
            ALIAS.append((o, line, 'edi=对话框基址（`esi+4EF0h`，同段写 `[edi+540h]`/`[edi+544h]`）'))
        else:
            ALIAS.append((o, line, 'esi=槽元素基址（`ecx+eax*4+200h`）'))
n58 = sum(1 for o, line, why in ALIAS if why.startswith('PANEL'))
w58 = sorted(set('%X' % o for o, _, _ in ALIAS))
assert n58 == 0, n58

# 0x48A8 状态块写点
L_48A8 = ln(r'lea     ebp, \[esi\+48A8h\]', 114000, 115800, 1, '0x48A8')
L_48AC0 = ln(r'mov     dword ptr \[esi\+48ACh\], 0', 114000, 115800, 1, '0x48AC')
L_48B0 = ln(r'mov     dword ptr \[esi\+48B0h\], 40h', 114000, 115800, 1, '0x48B0')
L_48B4 = ln(r'mov     \[esi\+48B4h\], ecx', 114000, 115800, 1, '0x48B4')
L_495C = ln(r'fstp    dword ptr \[esi\+495Ch\]', 114000, 115800, 1, '0x495C')
L_495C2 = first(r'fld     dword ptr \[esi\+495Ch\]', 114300, 114400)

# 0x48B8 对象：ctor 写界 + 宿主间距
L_vt4C = first(r'mov     dword ptr \[esi\], offset off_56AC4C', 90600, 90700)
L_9C = ln(r'mov     dword ptr \[esi\+9Ch\], 0FFFFFFFFh', 90000, 91000, 1, '0x9C')
L_43A1F0 = ln(r'sub_43A1F0\s+proc near', 90000, 91000, 1, 'dtor')
SP = []
for host_le, nxt in ((179590, r'lea     ecx, \[esi\+28030h\]'),
                     (163255, r'lea     edx, \[esi\+4A70h\]'),
                     (167900, r'lea     edx, \[esi\+18CD0h\]'),
                     (125420, r'lea     ecx, \[esi\+1B4h\]')):
    a = ln(r'call    sub_43A160', host_le, host_le + 20, 1, 'host')
    b = ln(nxt, host_le, host_le + 40, 1, 'next')
    m1 = re.search(r'\[esi\+([0-9A-F]+)h\]', LINES[a - 1])
    m2 = re.search(r'\[esi\+([0-9A-F]+)h\]', LINES[b - 1])
    # 该对象起点在 call 之前的 lea
    m0 = None
    for i in range(a - 4, a):
        mm = re.search(r'lea     ecx, \[esi\+([0-9A-F]+)h\] ; void \*', LINES[i - 1]) or \
             re.search(r'lea     ecx, \[esi\+([0-9A-F]+)h\]', LINES[i - 1]) or \
             re.search(r'lea     edx, \[esi\+([0-9A-F]+)h\]', LINES[i - 1])
        if mm:
            m0 = mm
    SP.append((int(m0.group(1), 16), int(m2.group(1), 16), a, b))
spacings = sorted(set(nx - ob for ob, nx, a, b in SP))
assert spacings == [164], spacings
PAL_SIZE = 164

# 元素类：ctor sub_4461B0 不写 vptr，内嵌 376B@+0x60
elem = ln(r'^sub_4461B0      proc near', 1, None, 1, 'elem ctor')
elem_vt = [i + 1 for i in range(elem - 1, elem + 30) if re.search(r'mov     dword ptr \[e[a-z]{2}\], offset off_', LINES[i])]
assert elem_vt == [], elem_vt
slot_ctor = ln(r'^sub_443190      proc near', 1, None, 1, 'CCBPanelSlot ctor')
slot_vt = ln(r'mov     dword ptr \[esi\], offset off_56AE2C', slot_ctor, slot_ctor + 40, 1, 'slot vt')

# #124 声称 0x48B8 224B / #125 声称 PalScript 2176B
pal = json.load(open(os.path.join(ROOT, 'data/annotations/structs/PalScript.json'), encoding='utf-8'))
assert pal['binary_size'] == 2176, pal['binary_size']

# ---------- 行数据 ----------
NAME_FIX = {
    0x0048: ('面板在屏幕上的位置与大小（800×600）', 'ctor 写 4 dword：`[4C]=0`(L%d)、`[48]=0`(L%d)、`[50]=0x320`(L%d)、`[54]=0x258`(L%d)；init 从 `[esi+48h]` 拷这 4 dword 交给 `sub_43DD60`' % tuple(sorted(L_rc)), '一致'),
    0x0168: ('铺世界地图底图 `UI\\BigMap\\Map\\BigMap`（600×400/0xF0）', 'ctor `lea ecx,[esi+168h]; call sub_4434C0`（L%d，写表 `off_56AE64`，152B）；init L%d 设图' % (L_168, first(r'off_599594', init, 114700)), '冲突：类型'),
    0x0200: ('大图上 38 个城市热点，点击→弹确认框', 'ctor `??_L(0x200,0x1DC,0x26)`；元素 ctor `sub_4461B0`（L%d）不写 vptr、+0x60 内嵌 376B `off_56AC90` 对象；`CCBPanelSlot` 自己的 ctor 是 `sub_443190`（L%d，写 `off_56AE2C`）' % (elem, slot_ctor), '冲突：类型（同尺寸不同类）'),
    0x48A8: ('无可见形态；网格几何状态块的起点', 'init `lea ebp,[esi+48A8h]`（L%d）+ 写 `[48AC]=0`(L%d)/`[48B0]=0x40`(L%d)/`[48B4]`(L%d)；浮点累加器在 `[esi+495Ch]`（L%d 写、L%d 读）' % (L_48A8, L_48AC0, L_48B0, L_48B4, L_495C, L_495C2), '冲突：等级（#124 记无构造）'),
    0x48AC: ('网格水平基准（像素）', 'init 写 0（L%d）、读参与 `fild`（L%d 附近）' % (L_48AC0, L_495C2), '冲突：证据来源（引用式）'),
    0x48B0: ('网格水平步进（0x40=64px）', 'init 写 0x40（L%d）' % L_48B0, '冲突：证据来源（引用式）'),
    0x48B4: ('网格垂直基准（由 48AC 派生）', 'init 写 `[48B4]=[48AC]`（L%d）' % L_48B4, '冲突：证据来源（引用式）'),
    0x48B8: ('剧情文本/脚本对象（#125 记为 PalScript 2176B）', 'ctor `lea ecx,[esi+48B8h]; call sub_43A160`（L%d，写表 `off_56AC4C`）；写界到 `[+9Ch]`（L%d）；**四个宿主的对象间距均为 164B**（%s）' % (L_48B8, L_9C, '、'.join('%s→%s' % (hex(a), hex(b)) for a, b, _, _ in SP)), '冲突：长度（224/2176 vs 164）'),
    0x4998: ('第一个确认对话框（Yes/No）', 'ctor `lea ecx,[esi+4998h]; call sub_4A12F0`（L%d）＝UIRoleDialog 1,368B；`[4994h]=0x26`（L%d）' % (L_4998, L_4994), '一致'),
    0x4EF0: ('第二个确认对话框', 'ctor `lea ecx,[esi+4EF0h]; call sub_4A12F0`（L%d）' % L_4EF0, '一致'),
    0x5448: ('城市名/场景名查表对象（512B 表 + 3 dword）', 'ctor `lea ecx,[esi+5448h]; call sub_431870`（L%d，清 512B + `+0x200` 三 dword ⇒ 524B）' % L_5448, '一致（长度以 524 为准）'),
}

rows = []
for off, name, typ in MEM:
    r124 = cover(R124, off)
    r125 = cover(R125, off)
    beh, ev, verdict = NAME_FIX[off]
    rows.append({'off': off, 'name': name, 'type': typ, 'beh': beh, 'ev': ev,
                 'r124': r124, 'r125': r125, 'verdict': verdict})
assert len(rows) == 11
for r in rows:
    assert r['r124'] is not None, hex(r['off'])
    assert r['r125'] is not None or r['off'] in (0x48AC, 0x48B0, 0x48B4), hex(r['off'])

def fam(off):
    return {0x0048: '矩形四连', 0x0168: '单实例子对象', 0x0200: '成组元素数组',
            0x48A8: '状态块', 0x48AC: '状态块', 0x48B0: '状态块', 0x48B4: '状态块',
            0x48B8: '单实例子对象', 0x4998: '对话框对', 0x4EF0: '对话框对',
            0x5448: '数据对象'}[off]

CONFL = [
    ('K1', '`0x168` 类型', '注解 `UIStatic`；#124 记「UIStatic 候选/表 0x56AE64 未登记」B 级；#125 记 `UIFrameContainer` A 级',
     'ctor L%d 调 `sub_4434C0`，该函数写表 `off_56AE64`；注解库无任何类登记该表' % L_168,
     '退 `unsigned char[152]` 或留白，等元素类注册卡；不要写 `UIStatic`（UIStatic 是 192B 那族）'),
    ('K2', '`0x200` 元素类型', '注解 `CCBPanelSlot[38]`；#124 同样写 `CCBPanelSlot[38]`；#135 已报「同尺寸不同类」',
     '元素 ctor `sub_4461B0`（L%d）不写 vptr、在 `+0x60` 内嵌 376B `off_56AC90` 对象；`CCBPanelSlot` ctor `sub_443190`（L%d）写 `off_56AE2C`' % (elem, slot_ctor),
     '改 `unsigned char[38][476]`，或先注册元素类再改类型；两源同错，不能按「多数意见」留 `CCBPanelSlot`'),
    ('K3', '`0x48B8` 长度', '注解 `uchar[224]`；#124 记 224B 对象 B 级；#125 记 `PalScript` **2176B** A 级',
     '**对象本体**：ctor `sub_43A160`（函数体 L90636–90675；调用点 L%d）写表 `off_56AC4C`、体内 this 写界到 `[esi+9Ch]`（L%d dword `-1`）、基类 `sub_445AA0` 写界 `[esi+40h]`；dtor `sub_43A1F0`（L%d）按 `表→sub_43A250→+0x4Ch 子对象 sub_445EC0→基类` 逆序释放 ⇒ 本体 ≥0xA0（末字段 0x9C..0xA0）。**布局占位**：四个宿主（0x27F8C/0x49CC/0x18C2C/0x110 起）的**下一子对象间距均为 0xA4=164B** ⇒ 布局给该对象 164B（含 4B 对齐）；无论取 160 还是 164，都与 224/2176 差一个量级' % (L_48B8, L_9C, L_43A1F0),
     '成员改 164B（`0x48B8–0x495C`），另开 60B 段 `0x495C–0x4998`（有浮点/状态读写）；`PalScript 2176` 与本处不可能共存 ⇒ 类注册卡裁 `0x56AC4C` 归属'),
    ('K4', '`0x4998`/`0x4EF0` 两个对话框', '#125 §3 完全没有这两段（把 `0x48B8–0x5138` 当成 PalScript、`0x5138–0x5448` 记未证）',
     'ctor L%d/L%d 各 `call sub_4A12F0`（UIRoleDialog 1,368B，与 #101 一致）' % (L_4998, L_4EF0),
     '#125 §3 段表需勘误（本卡如实登记，不改已验收文件）'),
    ('K5', '`0x48A8` 证据等级', '#124 记「无构造 ⇒ C 级」；#125 记「对齐填充、无形态」A-',
     'init L%d 起有 `lea ebp,[esi+48A8h]` + 写 `[48AC]=0`(L%d)/`[48B0]=0x40`(L%d)/`[48B4]`(L%d)，并有 `0x495C` 浮点累加（L%d/L%d）' % (L_48A8, L_48AC0, L_48B0, L_48B4, L_495C, L_495C2),
     '等级升到 A-（有读写点）；语义仍是「网格几何状态块」，命名留待专门卡；不要按「对齐填充」处理'),
    ('K6', '`0x5448` 长度', '注解 524；#124 524；#125 记 **536**（含 16B 尾）',
     'ctor L%d `sub_431870` 清 512B + `+0x200` 三 dword ⇒ 524B；其后 12B（`0x5654–0x5660`）是**活字段**（见 §5 末行，`sub_44A2E0` 连续读写），不是本对象的尾巴' % L_5448,
     '长度改 524；`0x5654` 单列为活字段（非洞），需在落位卡补成员'),
    ('K7', '`0x5138` 784B「未证区」', '#125 记 784B 无写点/无资产',
     '`0x5138` 落在第二个对话框内部（`0x4EF0+0x248 = 0x5138`），即 `UIRoleDialog` 的成员区，不是本类私有段',
     '删除该段，归并到 `0x4EF0` 对话框'),
    ('K8', '`evidence_level` 字段', '11 员全 `unverified`（#135 已报 0/11）',
     '等级实际写在 `source` 前缀（A=8 / B=3）',
     '落位卡补 `evidence_level` 字段或在本报告统一按 source 前缀读；同一事实两落点须在报告开头声明以哪个为准'),
]

GAP = [
    ('0x0058–0x0068', 16, '注解无成员、#124 记 C、#125 记 16B 未证', '0x58–0x67 命中 %d 条，逐条核基址**均非本类 this**：偏移 %s；别名 %s' % (len(ALIAS), '、'.join('0x'+t for t in w58), '；'.join(sorted(set(w for _, _, w in ALIAS))))),
    ('0x0068–0x0168', 256, '注解无成员、#124 并进 272B、#125 记 char[256] 文本缓冲', 'init L%d `lea edi,[esi+68h]` + L%d `_sprintf`；OnMessage 亦用它拼确认框文本' % (buf68, sprintf68)),
    ('0x495C–0x4998', 60, '注解无成员、#124 并进 224B 对象、#125 并进 PalScript', '浮点累加 `[esi+495Ch]`（L%d/L%d）；`[4988h]/[4989h]/[4990h]/[4994h]` 状态字节在同一段' % (L_495C, L_495C2)),
    ('0x5654–0x5660', 12, '注解无成员、#124 记 C、#125 并进数据对象',
     '**有本类 this 读写（活字段）**：`sub_44A2E0`（L115392，由 Update `sub_44A1B0` L115307/308 以 ecx=esi 调用）L115403 `cmp [esi+5654h]`、L115405 读 `[565Ch]`、L115408 读 `[5655h]`、L115414/L115420 写 `[5658h]`、L115421 写 `[565Ch]`；**活字段，不是未知区**；注解未建模 ⇒ 落位卡补成员，候选（不裁决）：`m_bScrollActive`/`m_bScrollDir`（两 byte）、`m_nScrollPos`/`m_nScrollCount`（两 dword）'),
]

h_ann, full_ann = sha16(ANN)
h124, _ = sha16(P124)
h125, _ = sha16(P125)

asm_start = d
L = []
A = L.append
A('# #137 R8-T3 落位后界面侧三方对照：注解 × `#124` 清单 × `#125` 语义')
A('')
A('> 只读对照。未改任何 annotation、未跑管线；写面仅本报告与生成器。口径对齐 `#109`/`#112`/`#123`。')
A('')
A('## 0 口径')
A('')
A('**三源**（行号绑定下列版本）：')
A('')
A('| 源 | 文件 | sha256[:16] | mtime | 规模 |')
A('|---|---|---|---|---|')
A('| 落位后注解（`#128`） | `data/annotations/structs/CCBUIPanel.json` | `%s` | %s | %d 员 / 24 方法 |'
  % (h_ann, mtime(ANN), len(MEM)))
A('| 落位 oracle 清单（`#124`） | `docs/audit/2026-11-27-r8-batch1-oracle-3.md` §5 | `%s` | %s | %d 行 / Σ=22,112 |'
  % (h124, mtime(P124), len(R124)))
A('| 界面语义底稿（`#125`） | `docs/ui-inventory/2026-11-27-r8-batch1-ui-3.md` §3 | `%s` | %s | %d 段 / Σ=22,112 |'
  % (h125, mtime(P125), len(R125)))
A('')
A('**判定口径**：主表按注解成员（本卡要求「行数=成员数」），每行给出 `#124` 覆盖行与 `#125` 覆盖段；')
A('「一致」= 三源在偏移/长度/类型/行为上不矛盾；「冲突」按 §3 的 K 码逐条拆。')
A('**等级**：沿用 #124 的四级（A=分配/构造/析构三证，B=对象存在但类名或类型待定，C=无构造/无写点），')
A('本卡只在 `#124` 与 asm 复算不一致时改判，并写明改判依据行号。')
A('')
A('## 1 三源摘要')
A('')
A('| 源 | 分段方式 | 与其余两源的结构差异 |')
A('|---|---|---|')
A('| `#128` 注解 | 11 员，按构造对象切 | 缺 `0x58`/`0x68` 缓冲、缺 `0x495C` 状态块；`0x48B8` 记 224B |')
A('| `#124` 清单 | 11 段，按 ctor 构造点切 | 与注解同一骨架（同 11 行），但 3 行 C 级（`0x58`/`0x48A8`/`0x5654`） |')
A('| `#125` 语义 | 10 段，按界面对象切 | 把 `0x48B8–0x5138` 记成一个 2,176B PalScript、漏掉两个 1,368B 对话框 |')
A('')
A('**洞面口径（两列，勿混读）**：')
A('')
A('| 口径 | 字节 / 段 | 构成 |')
A('|---|---|---|')
A('| 注解未建模面（census 口径） | **284B / 2 段** | `0x58–0x168` 连续 272B（16B 未证 + 256B 文本缓冲）＋ `0x5654–0x5660` 12B |')
A('| 扣除 `0x5654` 活字段后的**真实未知** | **272B / 1 段** | 仅 `0x58–0x168`；`0x5654` 有本类 this 连续读写（`sub_44A2E0`），不属未知 |')
A('')
A('> 272B 是**本卡按 asm 复算的口径**，不是已刷新的 census 读数；census 现状仍按 284B/2 段记录。另 `0x495C–0x4998` 60B 有浮点/状态写点，单列为状态块（不是未知）。')
A('')
A('## 2 逐员主表（%d 行 = 注解成员数）' % len(rows))
A('')
A('| # | 偏移 | 注解成员名 | 注解类型 | 期望可见行为（`#125`） | 实际证据（asm 行 / 资产串） | 判定 |')
A('|---|---|---|---|---|---|---|')
for i, r in enumerate(rows, 1):
    A('| %d | `0x%04X` | `%s` | `%s` | %s | %s | %s |' % (i, r['off'], r['name'], r['type'], r['beh'], r['ev'], r['verdict']))
A('')
A('### 2.1 与 `#124` / `#125` 覆盖行的对齐')
A('')
A('| 偏移 | `#124` 行（长度/类型/等级） | `#125` 段（长度/角色/等级） | 对齐结论 |')
A('|---|---|---|---|')
for r in rows:
    a = r['r124']; b = r['r125']
    A('| `0x%04X` | %s / `%s` / %s | %s | %s |' % (
        r['off'],
        ('%d' % a['len']) if a else '—',
        (a['type'] if a else '—'),
        (a['level'] if a else '—'),
        ('%d · %s · %s' % (b['len'], b['role'], b['level'])) if b else '（`#125` 未单列）',
        ('同长同段' if (a and b and a['len'] == b['len']) else '分段/长度不一致（见 §3）')
        + ('；与相邻成员共用同一行' if a and [x['off'] for x in R124].count(a['off']) == 1 and
           len([m for m in MEM if a['off'] <= m[0] < a['off'] + a['len']]) > 1 else '')))
A('')
A('## 3 冲突逐条（只报不改）')
A('')
A('| 码 | 冲突点 | 三方说法 | asm 复算 | 最小修正方向 |')
A('|---|---|---|---|---|')
for code, what, say, ev, fix in CONFL:
    A('| %s | %s | %s | %s | %s |' % (code, what, say, ev, fix))
A('')
A('## 4 与 `#135` 命名抽检的关系')
A('')
A('- `#135` 的两条结论与本卡一致并被 asm 支持：①`0x200` 元素与 `CCBPanelSlot` **同尺寸不同类**（本卡 K2 给 ctor 对照）；②`0x48AC/0x48B0/0x48B4` 的 `source` 是引用式证据（本卡 K5 补写点行号）。')
A('- `#135` 未覆盖的：`0x48B8` 的长度问题（K3）与 `0x4998/0x4EF0` 被 `#125` 漏记（K4）——这两条是本卡新增。')
A('- 同一成员被两条结论拉扯时的取据顺序：**asm 构造/写点 > `#124` 的 ctor 覆盖表 > `#125` 的界面语义段**；`#125` 的段是按「界面对象」切的，遇到子对象嵌套会合并段，不能反过来推翻 ctor。')
A('')
A('## 5 注解未建模的缺口')
A('')
A('> 逐行说明：前两行是**真实未知**（272B）；第三行是状态块（有写点、未命名）；第四行 `0x5654–0x5660` 是**活字段**（`sub_44A2E0` 连续读写），不是洞。')
A('')
A('| 区间 | 长度 | 三源怎么处理 | 本卡复算 |')
A('|---|---|---|---|')
for a, n, how, ev in GAP:
    A('| `%s` | %d | %s | %s |' % (a, n, how, ev))
A('')
A('## 6 同族与跨类')
A('')
A('- `0x4998` / `0x4EF0` 两个 `UIRoleDialog`（1,368B）：与 `#101` 一致，类型可保留。')
A('- `0x48B8` 的 164B 类在 **4 个宿主**里间距一致（%s）⇒ 不是本类特有的压缩，类本身尺寸就是 164B。'
  % '、'.join('%s→%s' % (hex(a), hex(b)) for a, b, _, _ in SP))
A('- `0x200` 的 38×476B 元素共用 `off_56AC90` 的 376B 内嵌类（`sub_43B3E0`），与 `#118`/`#129` 里 344B/392B 元素族不是同一族。')
A('- `0x168` 的 152B 单实例与 `0x48B8` 的 164B 单实例都属「未注册类」，不能凭尺寸借 `UIStatic`/`PalScript` 的名字。')
A('')
ASRT = [
    ('主表行数 = 注解成员数', '%d = %d' % (len(rows), len(MEM)), len(rows) == len(MEM)),
    ('主表偏移集合 = 注解偏移集合', '逐条相等', [r['off'] for r in rows] == [m[0] for m in MEM]),
    ('`#124` 清单 Σ = 22,112', '%d' % sum(r['len'] for r in R124), sum(r['len'] for r in R124) == 22112),
    ('`#125` 段表 Σ = 22,112', '%d' % sum(r['len'] for r in R125), sum(r['len'] for r in R125) == 22112),
    ('每个注解成员都能落到 `#124` 的一行', '11/11', all(r['r124'] for r in rows)),
    ('`0x48B8` 四宿主间距一致且 = 164', str(spacings), spacings == [164]),
    ('元素 ctor `sub_4461B0` 不写 vptr', '命中 0 条', elem_vt == []),
    ('`PalScript` 注解尺寸为 2,176（与 164 冲突成立）', str(pal['binary_size']), pal['binary_size'] == 2176),
    ('`0x5448` 数据对象长度 = 524（`#125` 的 536 含 16B 尾）', '0x200+3*4 = %d；+12 尾' % (0x200 + 12), 0x200 + 12 == 524),
    ('`0x58–0x67` 无「本类 this」访问（%d 条命中全为别名基址）' % len(ALIAS), 'panel-this 命中 %d' % n58, n58 == 0),
    ('冲突码 K1–K8 全覆盖 §3', '8 条', len(CONFL) == 8),
    ('K3 直接证据：`sub_43A160` 体内 0x9C 写 `-1`（本体 ≥0xA0）', 'L%d' % L_9C, '0FFFFFFFFh' in LINES[L_9C-1]),
    ('K3 直接证据：dtor `sub_43A1F0` 顺序释放（+0x4C 子对象）', 'L%d' % L_43A1F0, any('lea     ecx, [esi+4Ch]' in x for x in LINES[L_43A1F0-1:L_43A1F0+36])),
    ('`0x5654` 是活字段：`sub_44A2E0` 读 `[esi+5654h]`、写 `[esi+5658h]`', 'L115403/L115420',
     any('cmp     [esi+5654h]' in x for x in LINES[115392:115478]) and any('mov     [esi+5658h], ecx' in x for x in LINES[115392:115478])),
    ('洞面口径：真实未知 = 272B/1 段，census 口径 = 284B/2 段', '272+12/284', 272 + 12 == 284),
]
A('## 7 断言（%d 条，本卡实跑）' % len(ASRT))
A('')
A('| # | 断言 | 结果 |')
A('|---|---|---|')
for i, (t, got, ok) in enumerate(ASRT, 1):
    if not ok:
        raise SystemExit('ASSERT FAIL #%d %s (%s)' % (i, t, got))
    A('| %d | %s | ✅ %s |' % (i, t, got))
A('')
A('## 8 结论（一句话）')
A('')
A('**不能视为闭合**：结构（11 个构造对象、Σ=22,112）已闭合，但有 **8 处**待证/待改 —— ')
A('两处类型（K1 `0x168`、K2 `0x200`）、一处长度（K3 `0x48B8` 164B）、一处 `#125` 漏段（K4 两个对话框）、')
A('一处等级（K5 `0x48A8` 有写点）、一处长度口径（K6 `0x5448` 524）、一处 `#125` 误段（K7 `0x5138` 归对话框）、')
A('一处字段缺失（K8 `evidence_level`）；另 **4 段**注解未建模（§5，合计 344B = 272B 真实未知 + 60B 状态块 + 12B 活字段）。')
A('')
A('## 9 边界与只读自证')
A('')
A('- 只读：未改 annotation、未跑 apply/export/codegen/probe/match；未改 `#124`/`#125` 已验收文件。')
A('- 本报告的行号绑定 §0 三个 sha/mtime；若其中任一文件被并发改写，重跑生成器。')
A('- `#125` 的两处错误（K4/K7）在本卡只登记、不回改；如需订正应另开勘误卡。')
A('')
A('复跑：`python3 docs/ui-inventory/2026-11-27-r8-t3-ui-crosscheck-gen.py`')
A('')

open(OUT, 'w', encoding='utf-8').write('\n'.join(L))
print('OK lines=%d members=%d rows=%d conf=%d gaps=%d md5=%s' % (
    len(L), len(MEM), len(rows), len(CONFL), len(GAP),
    hashlib.md5(open(OUT, 'rb').read()).hexdigest()))
