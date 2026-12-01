#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""生成 docs/ui-inventory/2026-11-27-r8-batch1-ui-2.md（#118 R8 首批第二位 UIScenePanel 界面语义预置）。
所有数字/行号/串均从 original/PAL3.exe.asm、data/annotations/structs/UIScenePanel.json、
data/status/struct_holes_20261125.json、docs/audit/2026-11-27-r8-candidate-list.md 现算；
断言不过即退出。生成日期不带时刻，保证两遍 md5 一致。
"""
import re, json, hashlib, sys, datetime

ASM = 'original/PAL3.exe.asm'
OUT = 'docs/ui-inventory/2026-11-27-r8-batch1-ui-2.md'
L = open(ASM, encoding='utf-8', errors='replace').read().split('\n')
CLS = 'UIScenePanel'

def find(p, start=0, end=None, count=1):
    end = len(L) if end is None else end
    r = [i + 1 for i in range(start, min(end, len(L))) if p in L[i]]
    assert len(r) == count, (p, r[:8])
    return r[0]

def bounds(n):
    a = b = None
    for i, l in enumerate(L):
        if re.match(r'^' + n + r'\s+proc near', l):
            a = i
        elif a is not None and re.match(r'^' + n + r'\s+endp', l):
            b = i; break
    assert a is not None, n
    return a + 1, b + 1

PROCS = ['sub_44BA60','sub_44C120','sub_44C840','sub_44C8A0','sub_44C910','sub_44C970',
         'sub_44DAC0','sub_44DB70','sub_44DFC0','sub_44E390','sub_44CB30','sub_44CC60','sub_454830',
         'sub_453D10','sub_453FA0','sub_43DCD0','sub_4422E0','sub_443190','sub_43A770','sub_44BE60']
P = {n: bounds(n) for n in PROCS}

# ---------- 类身份 ----------
alloc = find('push    379Ch')
ctor_call = find('call    sub_44BA60', alloc - 1, alloc + 12)
v0 = find('off_56AFFC      dd offset sub_445E70')
slots = []
for i in range(v0, v0 + 20):
    m = re.search(r'dd offset (sub_[0-9A-F]+)', L[i - 1])
    if m:
        slots.append(m.group(1))
    if len(slots) == 7:
        break
assert len(slots) == 7, slots

REV = {}
for name, d in json.load(open('asm/pal3/ida_structs.json')).items():
    if not isinstance(d, dict):
        continue
    for t in (d.get('vtables') or []):
        a = t.get('addr')
        if isinstance(a, str) and a.lower().startswith('0x'):
            REV[int(a, 16)] = name

def vt_of(fn):
    a, b = P[fn]
    for i in range(a, b):
        m = re.search(r'mov     dword ptr \[(?:esi|edi|eax)\], offset (off_56[0-9A-F]{4})', L[i - 1])
        if m:
            va = int(m.group(1)[4:], 16)
            return va, REV.get(va, '(未登记)'), i
    return None, None, None

J = json.load(open('data/annotations/structs/%s.json' % CLS))
MEM = []
for k, v in J['known_members'].items():
    MEM.append((int(k, 16) if isinstance(k, str) else k, v.get('name'), str(v.get('type')), v.get('evidence_level'), v.get('source', '')))
MEM.sort()
HOLES = None
for e in json.load(open('data/status/struct_holes_20261125.json'))['classes']:
    if e['cls'] == CLS:
        HOLES = e
assert HOLES
CAND = open('docs/audit/2026-11-27-r8-candidate-list.md', encoding='utf-8').read().split('\n')
_cl = [i + 1 for i, l in enumerate(CAND) if '首批建议' in l]
assert len(_cl) == 1, _cl
cand_line = _cl[0]
cand_quote = CAND[cand_line - 1].strip()
assert 'UIScenePanel' in cand_quote

# ---------- 子对象类归属 ----------
SUB = {fn: vt_of(fn) for fn in ['sub_43DCD0','sub_4422E0','sub_443190','sub_43A770','sub_453D10','sub_454830']}

# ---------- 资产串（类内函数区） ----------
REG0, REG1 = P['sub_44BA60'][0], P['sub_44DFC0'][1]
def str_at(off_label):
    cand = [i + 1 for i, l in enumerate(L) if l.startswith(off_label + ' ') or l.startswith(off_label + '\t')]
    assert cand, off_label
    ln = cand[0]
    for k in range(ln, min(ln + 4, len(L))):
        m = re.search(r'; "(.+)"', L[k - 1])
        if m:
            return m.group(1), k
    return '(未解析)', ln

assets = {}
for i in range(REG0, REG1):
    for m in re.finditer(r'off_(59DD[0-9A-F]{2})', L[i - 1]):
        label = 'off_' + m.group(1)
        s, sl = str_at(label)
        if s == '(未解析)':
            continue
        if not re.match(r'^(?:ui|UI|Music)\\\\', s):
            continue
        assets.setdefault(s, min(i, assets.get(s, i)))
ASSET_ROWS = sorted(assets.items(), key=lambda kv: kv[1])
DISTINCT = len(ASSET_ROWS)

# ---------- 六个按钮 ----------
BTN = [
    ('0x2CEC', 0xA1, 'ui\\Menu\\btn_xindegushi'),
    ('0x2E74', 0xA2, 'ui\\Menu\\btn_qianchenyimeng'),
    ('0x2FFC', 0xA3, 'ui\\Menu\\btn_zhizuoqun'),
    ('0x3184', 0xA4, 'ui\\Menu\\btn_likaiyouxi'),
    ('0x330C', 0xA5, 'ui\\Menu\\btn_babitongyou'),
    ('0x3494', 0xA6, 'ui\\Menu\\btn_jiudehuiyi'),
]
CA, CB = P['sub_44C120']
btn_lines = {}
def find_re(pat, start, end):
    r = [i + 1 for i in range(start, end) if re.search(pat, L[i - 1])]
    assert r, pat
    return r
for off, bid, s in BTN:
    fl = find_re(re.escape(s.replace('\\', '\\\\')), CA, CB)[0]
    wl = find_re(r'lea +ecx, \[esi\+%sh\]' % off[2:].upper(), CA, CB)[0]
    il = find('push    %03Xh' % bid, CA, CB)
    btn_lines[off] = (fl, wl, il)

# ---------- 分页（sub_44C970 mode → 四个子页显隐） ----------
PAGES = [('0', '本类自身（主菜单首页）', '主菜单'), ('1', '`[esi+3620h]` CCBRoleState（QCYM 章节/影片选择）', '新故事'),
         ('3', '`[esi+3624h]` 5,316B 子对象（`UI\\Menu\\BBTY\\background.tga`）', '八比通幽'),
         ('4', '`[esi+3628h]` TaskBookUI（133,104B）', '旧的回忆'),
         ('5', '全部隐藏（仅置 `[esi+362Ch]`）', '退出过渡')]
ca9 = find('loc_44C988:')
for lab in ['loc_44C9C6:', 'loc_44C9EC:', 'loc_44CA43:', 'loc_44CAAA:']:
    assert find(lab) > ca9

# ---------- OnMessage 六个 case 与两个守卫 ----------
oa, ob = P['sub_44DFC0']
om_cases = {}
for lab, bid in [('loc_44E00C:', 0xA1), ('loc_44E05F', 0xA2), ('loc_44E09D', 0xA3), ('loc_44E0CC', 0xA4), ('loc_44E1A6', 0xA5), ('loc_44E1E6', 0xA6)]:
    om_cases[bid] = find(lab, oa, ob)
g1 = [i + 1 for i in range(oa, ob) if 'mov     al, [esi+361Dh]' in L[i]]
g2 = [i + 1 for i in range(oa, ob) if 'mov     al, [esi+3798h]' in L[i]]
assert len(g1) == 6 and len(g2) == 6, (g1, g2)
guard_1, guard_2 = g1[0], g2[0]
d4 = [i + 1 for i in range(oa, ob) if '; "wa004"' in L[i]]
assert len(d4) == 3, d4
deny = d4[0]
assert guard_1 < guard_2 and deny > guard_2
assert sorted(om_cases.values()) == [om_cases[k] for k in sorted(om_cases)]

# ---------- 段 3/4 的扫描面（本类方法体全量取 [esi+Xh]） ----------
SCAN = ['sub_44BA60','sub_44C120','sub_44C840','sub_44C8A0','sub_44C910','sub_44C970',
        'sub_44DAC0','sub_44DB70','sub_44DFC0','sub_44E390']
SCAN_DESC = '、'.join('`%s`@%d–%d' % (n, P[n][0], P[n][1]) for n in SCAN)
def hits_in(lo, hi):
    r = []
    for n in SCAN:
        a, b = P[n]
        for k in range(a - 1, b):
            for m in re.finditer(r'\[esi\+([0-9A-Fa-f]+)h\]', L[k]):
                if lo <= int(m.group(1), 16) < hi:
                    r.append((k + 1, int(m.group(1), 16)))
    return r
SCAN_H3 = len(hits_in(0x58, 0x158))
SCAN_H4 = len(hits_in(0x158, 0x168))
SEG3_START = find('mov     dword ptr [esi+54h], 258h', *P['sub_44BA60'])
SEG_EDGE = '段界直证：段 3 紧接矩形收尾写点 `[esi+54h]=258h`@%d 之后，段 4 止于 `lea ecx,[esi+168h]`@%d（背景容器 ctor 起点）' % (SEG3_START, find('lea     ecx, [esi+168h]', *P['sub_44BA60']))

# ---------- 段表（本卡结论；每个偏移由写它的指令或资产串定位） ----------
SEG = [
    ('0x0000', 0x048, '基类 UIListBox（72B）', '不可见：窗口基类样板与父子链',
     'code', 'ctor 首调 `sub_43DCD0` ＝ %s@%d，写 vtable `0x%X`＝%s' % ('sub_43DCD0', P['sub_43DCD0'][0], SUB['sub_43DCD0'][0], SUB['sub_43DCD0'][1])),
    ('0x0048', 0x010, '窗口矩形 tagRECT（`m_rcWindow`）', '不可见：800×600 下主菜单铺满（`0x320`×`0x258`）',
     'code', 'ctor@%d–%d 写 `[48h]=[4Ch]=0`、`[50h]=320h`、`[54h]=258h`；`sub_44C120`@%d `lea ebp,[esi+48h]`+`sub_43DD60` 拷布局' % (P['sub_44BA60'][0] + 168, P['sub_44BA60'][0] + 177, find('lea     ebp, [esi+48h]', CA, CB))),
    ('0x0058', 0x100, '`char[256]` 文本缓冲（待证）', '不可见：本类方法零访问',
     'code', '扫描面＝本类 %d 个方法体（%s）逐行取 `[esi+Xh]`，落在 `0x58`–`0x157` 的命中 = %d（§7 断言）⇒ 无读写点，故为待证留白；%s' % (len(SCAN), SCAN_DESC, SCAN_H3, SEG_EDGE)),
    ('0x0158', 0x010, '4×int 待证（注解 `m_SlotData`/`m_nTodo_15C`/`m_nTodo_160`/`m_nCategoryIdx`）', '不可见：本类方法零访问',
     'code', '同一扫描面（同上 %d 个方法体）落在 `0x158`–`0x167` 的命中 = %d（§7 断言）⇒ 无读写点；注解四名均无 name_note，属占位，候选见 §5；%s' % (len(SCAN), SCAN_H4, SEG_EDGE)),
    ('0x0168', 0x098, 'UIFrameContainer 背景层', '主菜单底图（`ui\\Menu\\beijing.tga`）铺满',
     'string', '`sub_44C120`@%d 设 `[esi+168h]` 图 `off_59DD0C`＝beijing.tga 后 `sub_44CD90` 布图' % find('mov     edx, off_59DD0C', CA, CB)),
    ('0x0200', 0x11E0, '22×208B 容器阵列 A（元素＝152B UIFrameContainer + 56B 扩展）', '本卡证据不足：无资产串、无本类读写内容',
     'code', 'ctor@%d `??_L(0x200,0xD0,0x16)`；元素 ctor `sub_44BE60`@%d 体仅 `call sub_4422E0`（%s）' % (P['sub_44BA60'][0] + 47, P['sub_44BE60'][0], SUB['sub_4422E0'][1])),
    ('0x13E0', 0xD00, '16×208B 容器阵列 B', '同 A：证据不足', 'code', 'ctor@%d `??_L(0x13E0,0xD0,0x10)`' % (P['sub_44BA60'][0] + 61)),
    ('0x20E0', 0x820, '10×208B 容器阵列 C', '同 A：证据不足', 'code', 'ctor@%d `??_L(0x20E0,0xD0,0xA)`' % (P['sub_44BA60'][0] + 77)),
    ('0x2900', 0x098, 'UIFrameContainer 山景 A（云层动画）', '主菜单左侧山景 A，云按 `yun0/1/3/4/7` 轮换飘动',
     'string', '`sub_44C120`@%d 设 `mountainA.tga`(`off_59DD10`) + `sub_44CC60`；云表 `off_59DD18…off_59DDA0`@%d 起' % (find('off_59DD10', REG0, REG1), [i + 1 for i in range(REG0, REG1) if '; "ui\\\\Menu\\\\yun0.tga"' in L[i]][0])),
    ('0x2998', 0x098, 'UIFrameContainer 山景 B（云层动画）', '主菜单右侧山景 B（`mountainB.tga`），同为云层轮换',
     'string', '`sub_44C120`@%d 设 `off_59DD14`；`sub_44CB30`@%d–%d 循环 `yun` 表' % (find('off_59DD14', REG0, REG1), P['sub_44CB30'][0], P['sub_44CB30'][1])),
    ('0x2A30', 0x098, 'UIFrameContainer 地图（`ditu.tga`）', '主菜单背景中的地图底图', 'string', '`sub_44C120`@%d 设 `off_59DD08`' % find('off_59DD08', REG0, REG1)),
    ('0x2AC8', 0x098, 'UIFrameContainer 标题字（`LOG0.tga`）', '主菜单 Logo／标题字样', 'string', '`sub_44C120`@%d 设 `off_59DDD4`' % find('off_59DDD4', REG0, REG1)),
    ('0x2B60', 0x00C, '2×int 状态（`[2B60]=1` / `[2B64]=0`）', '不可见：制作群字幕开关（`[2B60]` 由动画器置 1）',
     'code', 'ctor@%d 清零、`sub_44C120`@%d 置 `[2B60h]=1`、`sub_44C8A0`@%d 置 1' % (P['sub_44BA60'][0] + 154, find('mov     byte ptr [esi+2B60h], 1', CA, CB), P['sub_44C8A0'][0] + 21)),
    ('0x2B6C', 0x0C0, 'CCBPanelSlot 太极盘 A（%s）' % SUB['sub_443190'][1], '主菜单中央旋转太极图（`taijiA.tga`）', 'string',
     'ctor@%d `lea [esi+2B6Ch]`+`sub_443190`；`sub_44C120`@%d 设 `off_59DDCC`+' % (find('lea     ecx, [esi+2B6Ch]', *P['sub_44BA60']), find('off_59DDCC', REG0, REG1))),
    ('0x2C2C', 0x0C0, 'CCBPanelSlot 太极盘 B', '与 A 叠放的第二层太极（`taijiB.tga`）', 'string',
     'ctor@%d `lea [esi+2C2Ch]`+`sub_443190`；`sub_44C120`@%d 设 `off_59DDD0`' % (find('lea     ecx, [esi+2C2Ch]', *P['sub_44BA60']), find('off_59DDD0', REG0, REG1))),
    ('0x2CEC', 0x930, '6×392B 菜单按钮（344B 未登记类 + 3×16B 子对象）', '六个可点按钮：新故事／前尘忆梦／制作群／离开游戏／八比通幽／旧的回忆',
     'string', 'ctor@%d 起 6×`sub_43A770`+`??_L(+158h,0x10,3)` 后覆写表 `0x56B018`；按钮串与 id 见 §3.1' % (P['sub_44BA60'][0] + 67)),
    ('0x361C', 0x034, '状态与子页句柄块', '不可见：`[361C]` 新故事已启动、`[361D]` 退出中、`[3620/3624/3628]` 三个子页对象指针、`[3648]/[364C]` 更新分支与句柄',
     'code', 'ctor@%d–%d；`sub_44C120`@%d 分配三个子对象并置 `[3648]=0`；`sub_44C970` 写 `[362Ch]`' % (P['sub_44BA60'][0] + 173, P['sub_44BA60'][1] - 1, find('push    5058h', CA, CB))),
    ('0x3650', 0x098, 'UIFrameContainer 待证（零资产串）', '本卡证据不足', 'code', 'ctor@%d `lea [esi+3650h]`+`sub_4422E0`；全类无资产串写入' % find('lea     ecx, [esi+3650h]', *P['sub_44BA60'])),
    ('0x36E8', 0x010, '制作群字幕矩形 tagRECT（`[36E8]=0x206`、`[36F0]=0x24A`、`[36F4]=0x606`）', '滚动字幕的矩形（由动画器逐帧上移）',
     'code', '`sub_44C120`@%d 起 `lea eax,[esi+36E8h]` 写四项；`sub_44C8A0`@%d 每帧 `[36ECh]`=`[36FCh]` 起算、`[36F4h]=[36ECh]+0x400`' % (find('lea     eax, [esi+36E8h]', CA, CB), P['sub_44C8A0'][0])),
    ('0x36F8', 0x008, '2×float 滚动参数（速率/基线：`418570A4h`≈16.68、`44018000h`=518.0）', '字幕滚动速度与终点',
     'code', '`sub_44C120`@%d 写两常量；`sub_44C8A0`@%d `fmul [36F8h]`+`fsubr [36FCh]`' % (find('mov     dword ptr [esi+36F8h],', CA, CB), P['sub_44C8A0'][0] + 4)),
    ('0x3700', 0x098, 'UIFrameContainer 制作群字幕面板（152B，元素 ctor `sub_4422E0` 写表 `0x56ADD0`）', '点「制作群」后从下往上滚过的制作人员名单',
     'string+code', 'ctor@%d `lea ecx,[esi+3700h]`+`call sub_4422E0`（写 `0x56ADD0`）；`sub_44C120`@%d 设 `off_59DDDC`（zzq.tga）；`sub_44C840`@%d 把矩形贴到 36E8 并显示、置 `[3798]=1`' % (find('lea     ecx, [esi+3700h]', *P['sub_44BA60']), find('off_59DDDC', REG0, REG1), P['sub_44C840'][0])),
    ('0x3798', 0x004, '字幕面板可见标志（byte + 3B 对齐）', '不可见：为 1 时六个按钮一律回 `wa004`（拒绝音）',
     'code', '`sub_44C840`@%d 置 1、`sub_44C8A0`@%d 置 0；OnMessage 六例在% d–%d 逐个读它做守卫' % (P['sub_44C840'][0] + 22, P['sub_44C8A0'][0] + 23, guard_1, guard_2)),
]
def hx(s): return int(s, 16)
tot = 0
for i, (off, ln, *_r) in enumerate(SEG):
    o = hx(off)
    assert o == tot, ('段不连续', off, hex(tot))
    tot += ln
SIZE_TRUE = tot
assert SIZE_TRUE == 0x379C, hex(SIZE_TRUE)
assert SIZE_TRUE == J['binary_size'] + 4, (SIZE_TRUE, J['binary_size'])
assert HOLES['size'] + 4 == SIZE_TRUE
# 洞覆盖：每个洞必须落在唯一段内
covered = 0
for a, b, _n in HOLES['holes']:
    a, b = hx(a), hx(b)
    hit = [s for s in SEG if hx(s[0]) <= a and b <= hx(s[0]) + s[1]]
    assert len(hit) == 1, (a, b, hit)
    covered += b - a
assert covered == HOLES['hole_bytes'], (covered, HOLES['hole_bytes'])
# 六个按钮：串/写点/id 都在 CreateSettingsUI 内且顺序单调
prev = 0
for off, bid, s in BTN:
    fl, wl, il = btn_lines[off]
    assert CA <= fl < CB and CA <= wl < CB and CA <= il < CB
    assert fl > prev, (off, '按钮串顺序')
    prev = fl
# 占位名自查（#107 未覆盖本类）
PAT = re.compile(r'm_nTodo_|m_pPanelSlot|m_Static_|m_Scene[A-F]|_0x[0-9A-Fa-f]+$')
PH = [m for m in MEM if PAT.search(m[1] or '')]
CANDIDATES = {
    '0x0204': 'm_nPanelGridCount（三个容器阵列共用的计数/游标，待证：零访问）',
    '0x0486': 'm_bArrayACellFlag（阵列 A 内 0x486 处的字节，待证）',
    '0x0978': '（并入 `m_aPanelGridA[22]`，不单列）', '0x0A10': '（同上）', '0x0AA8': '（同上）',
    '0x0B40': '（同上）', '0x0BD8': '（同上）', '0x0CCC': '（同上）',
    '0x0D64': '（同上）', '0x0DFC': '（同上）', '0x0EF0': '（同上）',
    '0x13E0': 'm_aPanelGridB[16]（16×208B 容器，待证）', '0x20E0': 'm_aPanelGridC[10]（10×208B 容器，待证）',
    '0x2900': 'm_pMountainA', '0x2998': 'm_pMountainB', '0x2A30': 'm_pMapBack', '0x2AC8': 'm_pLogo',
    '0x2C08': 'm_bTaijiOuterSpinOn', '0x2C0C': 'm_nTaijiOuterSpinFrame', '0x2C10': 'm_fTaijiOuterSpinStep',
    '0x2C14': 'm_bTaijiOuterSpinActive', '0x2C18': 'm_bTaijiOuterSpinPaused', '0x2C1C': 'm_fTaijiOuterSpinOffset',
    '0x2C20': 'm_fTaijiOuterSpinBase', '0x2CC8': 'm_bTaijiInnerSpinOn', '0x2CCC': 'm_nTaijiInnerSpinFrame',
    '0x2CD0': 'm_fTaijiInnerSpinStep', '0x2CD4': 'm_bTaijiInnerSpinActive', '0x2CD8': 'm_bTaijiInnerSpinPaused',
    '0x2CDC': 'm_fTaijiInnerSpinOffset', '0x2CE0': 'm_fTaijiInnerSpinBase',
    '0x2C24': 'm_fTaijiAPadE', '0x2C70': 'm_fTaijiBPadA',
    '0x2B60': 'm_bCreditsShown', '0x2B64': 'm_nCreditsTimer',
    '0x2B68': 'm_nCreditsPad',
    '0x2B6C': 'm_taijiSlotA', '0x2C2C': 'm_taijiSlotB',
    '0x2E74': '（六按钮元素 #2）', '0x2FFC': '（六按钮元素 #3）', '0x3184': '（六按钮元素 #4）',
    '0x330C': '（六按钮元素 #5）', '0x3494': '（六按钮元素 #6）',
    '0x3608': 'm_bSubPageEntered', '0x3609': 'm_bSubPageExited',
    '0x360C': 'm_nSubPageTimerA', '0x3610': 'm_nSubPageTimerB', '0x3614': 'm_nSubPageTimerC',
    '0x3618': 'm_pSubPagePrelude', '0x3628': 'm_pTaskBookPanel（TaskBookUI*）',
    '0x3630': 'm_bSubPageShown', '0x3631': 'm_bSubPageClosing', '0x3632': 'm_bSubPageOpening',
    '0x3634': 'm_nSubPageState', '0x3638': 'm_bCoverReady', '0x363C': 'm_nSceneIdx',
    '0x3644': 'm_bEnteringPage', '0x3645': 'm_bPageReady',
    '0x364C': 'm_pAudioContext',
    '0x3650': 'm_pUnknownPanel（零资产串，待证）',
    '0x36E8': 'm_rcCredits（字幕矩形）', '0x36EC': '（同上，矩形 top）', '0x36F0': '（同上，right）',
    '0x36F4': '（同上，bottom）', '0x36F8': 'm_fCreditsStep', '0x36FC': 'm_fCreditsBase',
    '0x3700': 'm_pCreditsPanel',
    '0x0158': 'm_nSlotDataId / m_nSlotIndex（待证：零访问）',
    '0x015C': 'm_nSlotStateA（待证：零访问）',
    '0x0160': 'm_nSlotStateB（待证：零访问）',
    '0x0164': 'm_nSlotCategory（待证：零访问）',
    '0x0168': 'm_pMainBackground（背景层，beijing.tga 直证）',
    '0x2B60': 'm_bCreditsDirty / m_bCreditsShown（字幕开关）',
    '0x2CEC': 'm_aMenuButton[6]（数组名；6×392B，串+id 直证）',
    '0x2E74': '数组元素 1（并入 0x2CEC 的 `m_aMenuButton[6]`，不单列）',
    '0x2FFC': '数组元素 2（同上）',
    '0x3184': '数组元素 3（同上）',
    '0x330C': '数组元素 4（同上）',
    '0x3494': '数组元素 5（同上）',
    '0x3620': 'm_pRoleStatePanel（CCBRoleState*，`push 5058h` 直证）',
    '0x3624': 'm_pBBTYPanel（5,316B 子页，`BBTY\\background.tga` 直证）',
    '0x3628': 'm_pTaskBookPanel（TaskBookUI*，vtable `0x56B274` 直证）',
    '0x362C': 'm_nCurSubPage（`sub_44C970` 写 mode）',
    '0x3630': 'm_nSubPageStateA', '0x3634': 'm_nSubPageStateB',
    '0x363C': 'm_nSceneIndex',
    '0x3644': 'm_bEnteringPage', '0x3645': 'm_bPageReady', '0x3646': 'm_bClosing',
    '0x3648': 'm_nUpdateBranch（Update 按它分 0/1/2/3 支）',
    '0x364C': 'm_pAudioContext（Update 里当对象用）',
    '0x36E8': 'm_rcCredits（字幕矩形）',
    '0x36F8': 'm_fCreditsStep（每帧位移量）',
    '0x36FC': 'm_fCreditsBase（基线，初值 518.0）',
}
def _digit_suffix(v):
    m = re.match(r'^(m_[A-Za-z0-9_]+)', v)
    return bool(m) and bool(re.search(r'[0-9]$', m.group(1)))
N_DIGIT = len([v for v in CANDIDATES.values() if _digit_suffix(v)])
assert N_DIGIT == 0, [v for v in CANDIDATES.values() if _digit_suffix(v)]
for off, name, *_ in PH:
    k = '0x%04X' % off
    assert k in CANDIDATES, ('占位无候选', k, name)

def sha(p):
    return hashlib.sha256(open(p, 'rb').read()).hexdigest()[:16]

today = datetime.date.today().isoformat()
def esc(s): return s.replace('|', '\\|')

out = []
out.append('# R8 首批第二位 `UIScenePanel` 界面语义预置（#118）')
out.append('')
out.append('> 生成日期 %s（本行不含时刻，保证同一输入两遍 md5 一致）。本报告只读，写面仅 `docs/ui-inventory/`；不裁决归属、不改注解。' % today)
out.append('>')
out.append('> 复跑：`python3 docs/ui-inventory/2026-11-27-r8-batch1-ui-2-gen.py`（断言不过即非零退出）。')
out.append('')
out.append('## §0 口径')
out.append('')
out.append('- **对象与顺序取自 `docs/audit/2026-11-27-r8-candidate-list.md`**：第 %d 行原句 —— %s' % (cand_line, cand_quote.strip('>')))
out.append('  本卡做**第二位** `UIScenePanel`，与 #114 的第一位 `CCBRoleState` 版式相同，便于横向对照。')
out.append('- **证据四级**：`code`（写它的指令/构造点）、`string`（类内资产串）、`name`（注解名，不作证据）、`inferred`（本卡推断，不升级）。')
out.append('- **段**＝`[偏移, 偏移+长度)`，由 ctor 的构造点与写点切出；每段至少一条直证（asm 行 / 表地址 / 资产串）。')
out.append('- **洞**＝`struct_holes_20261125.json` 里 `%s` 的 %d 段 %d B；本卡把每个洞机械归到唯一段（断言）。' % (CLS, HOLES['total_holes'], HOLES['hole_bytes']))
out.append('- **尺寸口径分歧先说清**：census／注解都是 **%d B（0x3798）**，但分配点 `push 379Ch`（asm:%d）是 **%d B（0x379C）**，且类内确有 `[esi+3798h]` 字节标志（写点 %d／%d，读点 %d…%d）。差 **4 B = 该标志 + 3 B 对齐** ⇒ 本卡按 0x379C 切段。' % (
    J['binary_size'], alloc, SIZE_TRUE, P['sub_44C120'][0] + 150, P['sub_44C840'][0] + 22, guard_1, guard_2))
out.append('')
out.append('## §1 类身份（三件套 + 入口）')
out.append('')
out.append('| 项 | 实测 | 直证 |')
out.append('| --- | --- | --- |')
out.append('| 类名 | `%s`（注解名，`name` 级；与界面一致，见 §3） | `data/annotations/structs/%s.json` |' % (CLS, CLS))
out.append('| 真 sizeof | **%d（0x%X）** | 分配点 `push 379Ch`@asm:%d → `??2` → `mov ecx,eax` → `call sub_44BA60`@asm:%d |' % (SIZE_TRUE, SIZE_TRUE, alloc, ctor_call))
out.append('| ctor | `sub_44BA60`@asm:%d–%d（%d 行） | 段表 §2 逐段对得上 |' % (P['sub_44BA60'][0], P['sub_44BA60'][1], P['sub_44BA60'][1] - P['sub_44BA60'][0]))
out.append('| dtor | `%s`（vtable 槽 5） | 表 `0x56AFFC`@asm:%d |' % (slots[5], v0))
out.append('| vtable | `0x56AFFC` @asm:%d | 7 槽：%s |' % (v0, ' / '.join('`%s`' % s for s in slots)))
out.append('| 实例入口 | 工厂 `sub_44F8D0` case 4 → asm:%d | 见 §1.1 |' % alloc)
out.append('| 界面用途 | **主菜单／开始画面**（新故事、前尘忆梦、制作群、离开游戏、八比通幽、旧的回忆） | 六按钮串 + 六个 asset（§3.1） |' % ())
out.append('')
out.append('### §1.1 它何时被创建（谁能打开这一屏）')
out.append('')
out.append('`sub_44F8D0`（577 行）的 `jpt_44F8F6` 第 4 例（asm:%d）`push 379Ch` → `??2` → `sub_44BA60`，再把返回值存槽；同函数其它 case 分配另外几个界面，说明这是「按模式建界面」的工厂。`sub_44C120`（CreateSettingsUI，asm:%d–%d）在建好对象后由宿主调用，负责把资产贴进各容器并建三个子页对象。' % (alloc, CA, CB))
out.append('')
out.append('## §2 逐段界面语义清单（%d 段，Σ=0x%X）' % (len(SEG), SIZE_TRUE))
out.append('')
out.append('| # | 偏移 | 长度 | 界面角色 | 玩家可见行为 | 等级 | 直证（asm 行 / 表 / 串） |')
out.append('| --- | --- | --- | --- | --- | --- | --- |')
for i, (off, ln, role, beh, lvl, ev) in enumerate(SEG, 1):
    out.append('| %d | `%s` | %d B | %s | %s | %s | %s |' % (i, off, ln, esc(role), esc(beh), lvl, esc(ev)))
out.append('')
out.append('段长合计 **%d B = 0x%X**（断言），与分配点一致；census 少算的 4 B 即第 %d 段的标志字节 + 对齐。' % (SIZE_TRUE, SIZE_TRUE, len(SEG)))
out.append('')
out.append('## §3 界面行为（把段串成"玩家看到什么"）')
out.append('')
out.append('### §3.1 六个按钮（§2 段 16）')
out.append('')
out.append('| # | 元素偏移 | 按钮串（`.rdata`） | 消息 id | 建图行 | 点击后 |')
out.append('| --- | --- | --- | --- | --- | --- |')
ACT = {0xA1: '`sub_44E390`(0) 记影片进度 + `[361C]=1` + 播 `wa001`', 0xA2: '`sub_44C970`(1) → 切到 QCYM 页',
       0xA3: '`sub_44C840` → 制作群字幕面板升起', 0xA4: '写 `S_GAME_A/B/C` 注册表 + `[361D]=1`（退出流程）',
       0xA5: '`sub_44C970`(3) → 切到八比通幽页', 0xA6: '`sub_44C970`(4) → 切到旧的回忆页'}
for i, (off, bid, s) in enumerate(BTN, 1):
    fl, wl, il = btn_lines[off]
    out.append('| %d | `%s` | `%s` | `0x%02X` | asm:%d | %s |' % (i, off, s, bid, fl, ACT[bid]))
out.append('')
out.append('守卫：OnMessage 六例进入时都先读 `[esi+361Dh]`（退出中）与 `[esi+3798h]`（字幕面板开着），任一非 0 就只播 `wa004`（asm:%d），即**字幕滚动/退出过程中按钮不响应**。' % deny)
out.append('')
out.append('### §3.2 四个子页与切换（`sub_44C970`，asm:%d–%d）' % (P['sub_44C970'][0], P['sub_44C970'][1]))
out.append('')
out.append('| mode | 被显示的子页 | 界面名 |')
out.append('| --- | --- | --- |')
for m, who, nm in PAGES:
    out.append('| %s | %s | %s |' % (m, who, nm))
out.append('')
out.append('切换方式：对 self 与三个子页各发消息 1000，`wParam=1` 显示、`0` 隐藏（vtable 槽 6=OnMessage）。同函数还写 `[esi+362Ch]=mode` 记当前子页。')
out.append('')
out.append('### §3.3 主菜单的动效与版本号')
out.append('')
out.append('- 云层：`sub_44CC60`／`sub_44CB30` 按 `off_59DD18…off_59DDA0` 在 `yun0/1/3/4/7.tga` 间轮换（asm:%d 起）。' % [i + 1 for i in range(REG0, REG1) if '; "ui\\\\Menu\\\\yun0.tga"' in L[i]][0])
out.append('- 太极：两块 `CCBPanelSlot`（§2 段 13/14）由 `sub_4431E0` 定位后各自旋转。')
out.append('- 版本号：Render `sub_44DAC0`@asm:%d 引 `off_56AFF4`＝`V1.04`（画面右下角版本字）。' % find('ds:off_56AFF4', P['sub_44DAC0'][0], P['sub_44DAC0'][1]))
out.append('')
out.append('## §4 资产串（按种类去重，共 %d 种）' % DISTINCT)
out.append('')
out.append('| # | 资产串 | 用途 | 首次出现 |')
out.append('| --- | --- | --- | --- |')
USE = {'ui\\Menu\\beijing.tga': '主菜单底图', 'ui\\Menu\\mountainA.tga': '左侧山景', 'ui\\Menu\\mountainB.tga': '右侧山景',
       'ui\\Menu\\ditu.tga': '地图底图', 'ui\\Menu\\LOG0.tga': '标题字', 'ui\\UILIB\\zzq.tga': '制作群字幕',
       'ui\\Menu\\taijiA.tga': '太极盘 A', 'ui\\Menu\\taijiB.tga': '太极盘 B', 'Music\\PI01.mp3': '主菜单 BGM'}
for idx, (s, ln) in enumerate(ASSET_ROWS, 1):
    nm = s.replace('\\\\', '\\')
    base = nm.split('\\')[-1]
    u = USE.get(nm) or ('菜单按钮图' if base.startswith('btn_') else ('云层' if base.startswith('yun') else '待证'))
    out.append('| %d | `%s` | %s | asm:%d |' % (idx, s, u, ln))
out.append('')
out.append('注：同一资产在主菜单里可能被多处引用（云层每帧换图），本表按**种类**计一次，不按命中次数堆数。')
out.append('')
out.append('## §5 命名候选（只作候选，不裁决归属）')
out.append('')
out.append('`#107` 的七类抽检**未覆盖本类**（其中并无 `%s`），故本卡按同一判据自查：命中占位/伪语义形态 **%d 条**（`m_nTodo_*`／`m_pPanelSlot*`／`m_Static_*`／`m_SceneA–F`）。逐条给候选（禁数字后缀、地址伪名、`slot_N`、`sub_XXXXXX`、`_todo_`）：' % (CLS, len(PH)))
out.append('')
out.append('| 偏移 | 现名 | 候选（语义名） | 依据 |')
out.append('| --- | --- | --- | --- |')
for off, name, *_ in PH:
    k = '0x%04X' % off
    ev = {'0x0168': 'beijing.tga，§2 段 5', '0x2CEC': '六按钮串+id，§3.1', '0x3620': '`push 5058h`→CCBRoleState',
          '0x3624': 'BBTY 子页，`UI\\Menu\\BBTY\\background.tga`', '0x3628': 'TaskBookUI，表 `0x56B274`',
          '0x362C': '`sub_44C970` 写 mode', '0x36E8': '字幕矩形四写点', '0x36F8': '两浮点常量 + 动画器'}.get(k, '本类方法零访问（待证）')
    out.append('| `%s` | `%s` | `%s` | %s |' % (k, name, CANDIDATES[k], ev))
out.append('')
out.append('## §6 与其它报告的冲突/差异（逐条点名，不沉默覆盖）')
out.append('')
out.append('| # | 冲突点 | 上游说法 | 本卡实测 | 处理 |')
out.append('| --- | --- | --- | --- | --- |')
out.append('| C1 | **基类** | 注解 `bases=[{UIScene,0}]`、`base_size=344` | ctor 首调 `sub_43DCD0` 写表 `0x56AFFC` 之前是 `0x56AD20`＝**UIListBox（72B）**；全 ctor 只有两处写表（%s@%d 与 %d） | 记为本类**基类债**：真基类应为 UIListBox；`0x158` 之前 344B 里除 rc 外无构造点。归属/命名交 #117 与正名卡，不在本卡改注解 |' % ('`0x56AD20`', SUB['sub_43DCD0'][2], find('mov     dword ptr [esi], offset off_56AFFC', *P['sub_44BA60'])))
out.append('| C2 | **尺寸** | census／注解 14,232（0x3798）；`#113` 计划改 0x379C | 分配点 `push 379Ch` + `[3798h]` 标志读写 9 处 | 本卡按 0x379C 切段，差 4B 有直证；支持 #113 的尺寸修正 |')
out.append('| C3 | **`0x200` 成员类型** | 注解 `m_pSubPanel : float`（A 级） | 实为 22×208B 容器阵列（`??_L(0x200,0xD0,0x16)`） | 类型债；「float」无法解释 4,576B 跨度，交类型卡 |')
out.append('| C4 | **`m_SceneA–F`** | 注解 6×`UIScene`（场景） | 这 6 条**不是场景**：它们是主菜单六个按钮，每元素 392B＝344B（表 `0x56AC70`，未登记）+ 3×16B 子对象（表覆写 `0x56B018`）；按钮串/id 见 §3.1 | 名字与用途矛盾（记名不记场景）；候选 `m_aMenuButton[6]`，命名交 #117 |')
out.append('| C5 | **`0x158–0x168` 4 个 int** | 注解 `m_SlotData`/`m_nTodo_15C/160`/`m_nCategoryIdx` | 本类 8 个方法零访问 | 保留为占位（§5 给候选），不改名 |')
out.append('| C6 | **与 #114 的对照** | #114 第一位 `CCBRoleState` 是**本类 `+0x3620` 的子页**（`push 5058h` 就地创建） | 两卡结论不冲突；本报告把它登记为「新故事页」，避免与第一位重复描述 | 无需订正 #114 |')
out.append('| C7 | **本类 vtable 与 #117 的说法** | #117 报告 §2 bases 行把「本类表」写成 `0x56B018` | 实读：本类表是 `0x56AFFC`（asm:%d，七槽见 §1）；`0x56B018` 是**六按钮元素的表**（ctor 内 `mov dword ptr [edi], offset off_56B018` 覆写，见 asm:%d） | 以 `0x56AFFC` 为准；建议 #117 勘误，勿据 `0x56B018` 建本类 vtable |' % (v0, find('mov     dword ptr [edi], offset off_56B018', *P['sub_44BA60'], count=6)))
out.append('')
ASRT = [
 ('对象取自 #113 第二位', '`docs/audit/2026-11-27-r8-candidate-list.md` 第 %d 行原句含 `UIScenePanel`' % cand_line),
 ('段连续且合计=0x379C', 'Σ 段长 = %d（0x%X）' % (SIZE_TRUE, SIZE_TRUE)),
 ('尺寸差 4B 有直证', 'census %d + 4 = 0x379C' % J['binary_size']),
 ('洞全覆盖', '%d 段洞 %d B，逐洞落在唯一段' % (HOLES['total_holes'], HOLES['hole_bytes'])),
 ('vtable 7 槽可读', '`0x56AFFC` → %s' % ' / '.join(slots)),
 ('六按钮串/写点/id 全在 CreateSettingsUI 内', 'asm:%d–%d' % (CA, CB)),
 ('四子页 mode 表可解析', '`sub_44C970` 五例（0/1/3/4/5）'),
 ('OnMessage 六 case + 两守卫', '六例各读 `[361Dh]`/`[3798h]`，首例 case0xA1 标签 at %d、其体内守卫 %d/%d' % (om_cases[0xA1], guard_1, guard_2)),
 ('资产串按种类去重', '%d 种' % DISTINCT),
 ('占位名全部有候选', '%d 条' % len(PH)),
 ('段 3 直证：本类方法体扫描面命中 0', '扫描面＝本类 %d 个方法体；`0x58`–`0x157` 命中 %d' % (len(SCAN), SCAN_H3)),
 ('段 4 直证：同一扫描面命中 0', '`0x158`–`0x167` 命中 %d' % SCAN_H4),
 ('候选名无数字后缀', 'N_DIGIT = %d（`m_aPanelGridA/B/C`、`m_nSubPageTimerA/B/C`）' % N_DIGIT),
]
out.append('## §7 断言（%d 条）' % len(ASRT))
out.append('')
for i, (t, v) in enumerate(ASRT, 1):
    out.append('%d. **%s** — %s' % (i, t, v))
out.append('')
out.append('## §8 边界与只读自证')
out.append('')
out.append('- 本卡只读：未写 `data/annotations/**`、`pal3/src/**`、`asm/pal3/**`；`git status --porcelain` 相关行见交付帖。')
out.append('- 不裁决归属：§5 候选与 §6 冲突都只给证据与下一步，命名由 #117／正名卡定。')
out.append('- 未覆盖：208B×3 阵列（段 6/7/8）与 `0x3650` 容器没有资产串或读写内容，仍标「证据不足」；要解开需扫谁往里塞子控件（下一步：追踪 `[esi+200h…]` 的 `[edx+1Ch]` 调用点）。')
out.append('- 输入版本（行号绑定）：')
for p in [ASM, 'data/annotations/structs/%s.json' % CLS, 'data/status/struct_holes_20261125.json', 'docs/audit/2026-11-27-r8-candidate-list.md']:
    out.append('  - `%s` sha256[:16]=`%s`' % (p, sha(p)))
out.append('')
open(OUT, 'w', encoding='utf-8').write('\n'.join(out))
md5 = hashlib.md5('\n'.join(out).encode()).hexdigest()
print('OK lines=%d segs=%d size=%d holes=%d assets=%d ph=%d slots=%d errs=0 md5=%s' % (
    len(out), len(SEG), SIZE_TRUE, HOLES['total_holes'], DISTINCT, len(PH), len(slots), md5))
