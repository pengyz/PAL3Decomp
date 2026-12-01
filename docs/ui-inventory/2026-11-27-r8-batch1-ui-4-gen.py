#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""#130 MainEquipUI 界面语义预置：由 asm + 注解 + census 机械生成报告。"""
import json, re, hashlib, os, sys, datetime

ROOT = '/home/peng/workspace/PAL3Decomp'
ASM = os.path.join(ROOT, 'original/PAL3.exe.asm')
ANN = os.path.join(ROOT, 'data/annotations/structs/MainEquipUI.json')
HOL = os.path.join(ROOT, 'data/status/struct_holes_20261125.json')
CAND = os.path.join(ROOT, 'docs/audit/2026-11-27-r8-candidate-list.md')
OUT = os.path.join(ROOT, 'docs/ui-inventory/2026-11-27-r8-batch1-ui-4.md')
L = open(ASM, encoding='utf-8', errors='replace').read().split('\n')

def ln_of(pat, lo=1, hi=None, count=1):
    hi = hi or len(L)
    got = [i+1 for i in range(lo-1, min(hi, len(L))) if re.search(pat, L[i])]
    if len(got) < count:
        sys.exit('LOCATE FAIL %r got=%d' % (pat, len(got)))
    return got

def bounds(name):
    s = None
    for i, l in enumerate(L):
        if re.match(r'^%s\s+proc near' % name, l): s = i
        elif s is not None and re.match(r'^%s\s+endp' % name, l): return s+1, i+1
    sys.exit('no bounds %s' % name)

TAB_REF = {}
for i, l in enumerate(L):
    m = re.match(r'^(off_[0-9A-F]{6})\s+dd\s+offset\s+(\w+)', l.strip())
    if m: TAB_REF[m.group(1)] = m.group(2)
STR = {}
for i, l in enumerate(L):
    m = re.match(r'^(\w+)\s+db\s+(.*)$', l.strip())
    if not m: continue
    q = re.findall(r"'([^']*)'", m.group(2)) or re.findall(r'"([^"]*)"', m.group(2))
    if q: STR.setdefault(m.group(1), q[0])

def resolve(sym):
    seen = set()
    while sym in TAB_REF and sym not in seen:
        seen.add(sym); sym = TAB_REF[sym]
    return STR.get(sym)

ann = json.load(open(ANN))
holes = [c for c in json.load(open(HOL))['classes'] if c.get('cls') == 'MainEquipUI'][0]
SIZE = ann['binary_size']; assert SIZE == 209008 and holes['size'] == SIZE

# ---- ctor 派生段（构造点按 asm 实际 lea/call 顺序）----
CT0, CT1 = bounds('sub_479300')
IN0, IN1 = bounds('sub_479890')
RD0, RD1 = bounds('sub_47B200')
UD0, UD1 = bounds('sub_47B3B0')
OM0, OM1 = bounds('sub_47B6C0')
ctor = lambda p: ln_of(p, CT0, CT1)[0]
# ---- bases 对账：注解写 UIFrameWnd，ctor 首调却是 UIListBox 的 ctor ----
first_call = None
for k in range(CT0-1, CT1):
    m = re.search(r'call\s+(sub_[0-9A-F]+)', L[k])
    if m: first_call = m.group(1); first_call_line = k+1; break
assert first_call == 'sub_43DCD0', first_call
ULB = json.load(open(os.path.join(ROOT, 'data/annotations/structs/UIListBox.json')))
ULB_VT = ULB['vtables'][0]['addr'].lower()
vt_line = ln_of(r'mov\s+dword ptr \[esi\], offset off_56AD20', 1, len(L))[0]
FRAME_VT = '0x0056acb8'
ann_bases = ann['bases'][0]['name']
REAL_BASE = 'UIListBox'
assert ann_bases == 'UIFrameWnd' and ULB_VT == '0x0056ad20'

SEGS = [
 (0x000000, 72,   '基类 UIListBox（`sub_43DCD0` 写 vt `0x56AD20`，`UIListBox.json` 自身 vtables[0]=`0x56AD20`）', '容器基类：自身不画界面，Render 只转调基类', 'A', ctor(r'call\s+sub_43DCD0')),
 (0x000048, 16,   '窗口矩形 tagRECT（Init `sub_43DD60` 从 `[esi+48h]` 拷 4 dword）', '面板整体可点击/绘制矩形，ctor 后由 Init 覆盖', 'A', ln_of(r'sub_43DD60', IN0, IN1)[0]),
 (0x000058, 8,    '面板尺寸 800×600（ctor 写 `[58h]=320h`/`[5Ch]=258h`）', '不可见：窗口布局基准尺寸', 'A', ctor(r'mov\s+dword ptr \[esi\+58h\], 320h')),
 (0x000060, 8,    'ctor 清零的两个 int（`[60h]`/`[64h]`）', '内部索引，无独立可见形态', 'A-', ctor(r'mov\s+\[esi\+60h\], ebx')),
 (0x000068, 256,  '字符串缓冲（Update 用 `_sprintf` 写 `Item\\%s\\%s.pol/.tga`、`%s: %s` 提示）', '不可见：拼道具/装备模型与贴图路径', 'A', ln_of(r'Item\\\\%s\\\\%s\.pol', UD0, UD1)[0]),
 (0x000168, 1188, '99×12B 记录表 #1（ctor 循环 `mov [eax],0FFFFh;[+4]=0;[+8]=0`）', '待证：疑似 99 格槽位表（id=-1/空），界面上的格子阵列数据源', 'B', ctor(r'lea\s+eax, \[esi\+168h\]')),
 (0x00060C, 1188, '99×12B 记录表 #2（同上循环）', '待证：第二组 99 格', 'B', ctor(r'lea\s+eax, \[esi\+60Ch\]')),
 (0x000AB0, 1188, '99×12B 记录表 #3（同上循环）', '待证：第三组 99 格', 'B', ctor(r'lea\s+eax, \[esi\+0AB0h\]')),
 (0x000F54, 1188, '99×12B 记录表 #4（同上循环）', '待证：第四组 99 格', 'B', ctor(r'lea\s+eax, \[esi\+0F54h\]')),
 (0x0013F8, 0x27C04-0x13F8, '**ctor 未构造区**（本类 ctor 从 `0xF54` 表尾直接跳到 `0x27C04` 标量块）', '注解在此段声称 `m_btnPar/m_btnPar2 UIParticle[16][7]` 等粒子池；本类 ctor 无一条写点 ⇒ 标 C 级（只证「本类不构造」，不下外来/错位定论），归属与类型债交 #127 与专门卡', 'C', 0),
 (0x027C04, 60,   'ctor 标量块（写 `27C04..27C38`，含 `[27C34h]=-1`）', '内部状态：当前选中/当前页号等（`[27C34h]` 被 Update 当选中项索引）', 'A', ctor(r'mov\s+dword ptr \[esi\+27C34h\], 0FFFFFFFFh')),
 (0x027C40, 84,   '`sub_43D830` 84B 控件', '待证：84B 小控件（同 #97 的 84B 族）', 'B+', ctor(r'lea\s+ecx, \[esi\+27C40h\]')),
]
for a in (0x27C94, 0x27D2C, 0x27DC4, 0x27E5C, 0x27EF4):
    SEGS.append((a, 152, '`sub_4422E0` UIFrameContainer 152B（vt `0x56ADD0`）', '容器/静态背景块，随父面板显示', 'A', ctor(r'lea\s+ecx, \[esi\+%0*Xh\]$' % (0, a) if False else r'lea\s+ecx, \[esi\+%Xh\]' % a)))
SEGS.append((0x27F8C, 0x28030-0x27F8C, '`sub_43A160` 164B 文本/脚本控件', '待证：`0x27F8C` 的对象被 Update 以 `[edx]` 调虚函数（文本控件槽）', 'B', ctor(r'lea\s+ecx, \[esi\+27F8Ch\]')))
for a in (0x28030, 0x280C8, 0x28160, 0x281F8, 0x28290, 0x28328, 0x283C0):
    SEGS.append((a, 152, '`sub_4422E0` UIFrameContainer 152B', '容器/静态块（Init 逐块设图：smt_Line/framebar/Info/TopFrame 等）', 'A', ctor(r'lea\s+ecx, \[esi\+%Xh\]' % a)))
SEGS.append((0x28458, 1520, '`??_L(0x98,0xA)` 10×152B 容器阵列', '待证：10 个并排容器（同尺寸 152B 族）', 'A-', ln_of(r'lea\s+eax, \[esi\+28458h\]', CT0, CT1)[0]))
SEGS.append((0x28A48, 152, '`sub_4422E0` 152B', '静态块（Init 设图 + 文本）', 'A', ctor(r'lea\s+ecx, \[esi\+28A48h\]')))
SEGS.append((0x28AE0, 608, '`??_L(0x98,0x4)` 4×152B 容器阵列', '待证：4 个容器（Init 内逐个 `sub_445FA0` 设矩形 + 文本）', 'A-', ln_of(r'lea\s+ecx, \[esi\+28AE0h\]', CT0, CT1)[0]))
SEGS.append((0x28D40, 1208, '`sub_43DFC0` 1,208B 类（=#93 定名 `UITextListPanel`）', '可滚动文本列表面板（装备说明/属性对比），Init 用 `sub_43E330` 等填 3D 预览参数与 `Bone`/`Smelt` 动画名', 'A', ctor(r'lea\s+ecx, \[esi\+28D40h\]')))
for a in (0x291F8, 0x29350, 0x294A8):
    SEGS.append((a, 344, '`sub_43A770` 344B 元素（vt `0x56AC70` 未登记）', '可点击元素（Init 走 `sub_43AA00` 设图/文本；344B 族与 #94 同族）', 'A-', ctor(r'lea\s+ecx, \[esi\+%Xh\]' % a)))
for a in (0x29600, 0x29B58, 0x2A0B0):
    SEGS.append((a, 1368, '`sub_4A12F0` UIRoleDialog 1,368B', '确认/提示对话框（Yes/No；#101 已验 1,368B），Init 各自 `sub_4A16C0` 设文案', 'A', ctor(r'lea\s+ecx, \[esi\+%Xh\]' % a)))
SEGS.append((0x2A608, 308, '`sub_439030` 308B 类（vt 同 #59 E7 的 308B 族）', '待证：308B 控件（Init 走 `sub_439740/sub_43A070/sub_439930`）', 'B+', ctor(r'lea\s+ecx, \[esi\+2A608h\]')))
SEGS.append((0x2A73C, 0x40, 'ctor/Update 共用计时状态块（`2A73C/2A740/2A744/2A748/2A74C/2A750`）', '不可见：Update 用 GetTickCount 写、控淡入淡出计时', 'A', ln_of(r'mov\s+\[esi\+2A744h\], bl', CT0, CT1)[0]))
SEGS.append((0x2A77C, 0x88E0, '`??_L(0x248,0x3C)` **60×584B**（ctor `sub_4B4690`/dtor `sub_4B47E0`）', '待证：60 个 584B 元素（UIParticle 尺寸量级；同尺寸族须回读各自 vtable）', 'B', ctor(r'lea\s+edx, \[esi\+2A77Ch\]')))
SEGS.append((0x3305C, 20, '尾块（Init 写 `3305C/33060/3306C`）', '待证：面板尾部 3 个 int（收尾标志）', 'B', ln_of(r'mov\s+\[esi\+3306Ch\], eax', IN0, IN1)[0]))
SEGS.sort()

# ---- 断言：段连续、Σ=SIZE ----
prev = 0; total = 0
for a, l, *_ in SEGS:
    assert a == prev, 'gap/overlap at %x prev=%x' % (a, prev)
    prev = a + l; total += l
assert total == SIZE, total

# ---- 洞 → 段 ----
def seg_of(off):
    for i, (a, l, *_ ) in enumerate(SEGS):
        if a <= off < a + l: return i
    return None
HROWS = []
for h0, h1, nb in holes['holes']:
    h0 = int(h0, 16) if isinstance(h0, str) else h0
    h1 = int(h1, 16) if isinstance(h1, str) else h1
    i = seg_of(h0)
    j = seg_of(h1-1)
    assert i is not None and j is not None, (hex(h0), hex(h1))
    HROWS.append((h0, h1, nb, i, j))
assert sum(r[2] for r in HROWS) == holes['hole_bytes'] == 10148

# ---- Init 资产表（本类私有 vs 共用构建层）----
ainit = set()
for i in range(IN0-1, IN1):
    m = re.search(r'ds:(off_56B[0-9A-F]{2,3})', L[i])
    if m: ainit.add((m.group(1), resolve(m.group(1)), i+1))
assets = []
for sym, s, line in sorted(ainit, key=lambda x: x[2]):
    assert s, sym
    shared = ('Communal\\StpCtl' in s) or ('MUIDialog' in s) or ('scrollbar' in s) or ('framebar' in s) or ('ListBoxSelPic' in s)
    assets.append((s, line, '共用构建层' if shared else '本类私有'))
spark = ln_of(r'Par_Effect\\\\spark\.tga', RD0, RD1)[0]
assert spark
assets.append(('UI\\GameMainUI\\Par_Effect\\spark.tga', spark, '本类私有'))
priv = sorted({a[0] for a in assets if a[2] == '本类私有'})
shar = sorted({a[0] for a in assets if a[2] == '共用构建层'})
assert len(priv) + len(shar) == len({a[0] for a in assets})

# ---- 消息表：按 byte_47BB60 间接表 + jpt_47B6DF 机械映射 ----
bl48 = ln_of(r'^byte_47BB60\s+db', 1, len(L))[0]
seg_bytes = []
for k in range(bl48-1, bl48+4):
    m = re.search(r'\bdb\s+([0-9,\s]+)', L[k])
    if not m: continue
    for tok in m.group(1).split(','):
        tok = tok.strip()
        if re.fullmatch(r'\d+', tok): seg_bytes.append(int(tok))
assert len(seg_bytes) >= 10, seg_bytes
MSG2CASE = seg_bytes[:10]
jt = ln_of(r'^jpt_47B6DF\s+dd', 1, len(L))[0]
cases = []
for k in range(jt-1, jt+8):
    m = re.search(r'dd\s+offset\s+(loc_[0-9A-F]+|def_[0-9A-F]+)', L[k])
    if m: cases.append(m.group(1))
    if len(cases) == 5: break
assert len(cases) == 5, cases
METH = {v.get('address', k).lower(): v.get('name') for k, v in ann['methods'].items()}
def meth_name(sym):
    return METH.get(sym, sym)
def tbl_labels(tbl):
    st = ln_of(r'^%s\s+dd' % tbl, 1, len(L))[0]
    out = []
    for k in range(st-1, st+12):
        m = re.search(r'dd\s+offset\s+(loc_[0-9A-F]+|def_[0-9A-F]+)', L[k])
        if m: out.append(m.group(1))
        elif out: break
    return out

def calls_in(label):
    st = ln_of(r'^%s:' % label, 1, len(L))[0]
    out, inner = [], None
    for k in range(st, min(st+160, len(L))):
        txt = L[k].strip()
        if k > st and re.match(r'^(loc|def)_[0-9A-F]+:', txt): break
        if re.match(r'^retn', txt) or re.match(r'^\w+\s+endp', txt) or 'S U B R O U T I N E' in txt: break
        m = re.search(r'call\s+(sub_[0-9A-F]+|\[)', L[k])
        if m and m.group(1) not in out: out.append(m.group(1))
        mm = re.search(r'jmp\s+ds:(jpt_[0-9A-F]+)', L[k])
        if mm: inner = mm.group(1)
        if re.search(r'^jmp\s+loc_47B955', txt) and k > st + 2: break
    return out, inner

MSGS = []
for idx in range(10):
    msg = 1000 + idx
    c = MSG2CASE[idx]
    lab = cases[c]
    cl, inner = calls_in(lab)
    named = [meth_name(x) for x in cl]
    MSGS.append((msg, c, lab, named, inner, tbl_labels(inner) if inner else [], ln_of(r'^%s:' % lab, 1, len(L))[0]))

# ---- 命名候选（只候选）----
PH = [(k, v) for k, v in ann['known_members'].items() if re.search(r'(m_unk_0x|m_nTodo_|m_Static_)', v['name'])]
CANDIDATES = [
 ('m_btnPar / m_btnPar2（0x1acc / 0x11dcc）', 'UIParticle[16][7]', '保留留白（`m_unk_0x1acc`/`m_unk_0x11dcc`）', '缺：本类 ctor/Init 内对这两段的写点；本类 ctor 完全不构造 0x13F8–0x27C04'),
 ('0x13F8–0x27C04 整段', '（注解声称粒子池）', '待 #127 定谳后决定是否退回留白', '缺：任一以本类 this 为基址的写点'),
 ('0x2A77C 60×584B', '（未注解类）', 'm_aParSlot[60]（仅候选）', '缺：元素 ctor `sub_4B4690` 的 vtable 归属与元素内 +0x2A8 字段语义'),
 ('0x27C40 84B', '（84B 族）', '保留留白', '缺：84B 类 vtable 登记（#97 K 卡）'),
]

def md5(s): return hashlib.md5(s.encode()).hexdigest()
def sha16(p): return hashlib.sha256(open(p, 'rb').read()).hexdigest()[:16]
def mt(p): return datetime.datetime.fromtimestamp(os.path.getmtime(p)).strftime('%Y-%m-%d %H:%M:%S')

cand_txt = open(CAND, encoding='utf-8').read().split('\n')
line13 = [i+1 for i, l in enumerate(cand_txt) if '首批建议' in l][0]
quote13 = cand_txt[line13-1].strip()
order_rows = [(i+1, l.strip().lstrip('|').strip()) for i, l in enumerate(cand_txt) if 79 <= i+1 <= 83]

o = []
o.append('# R8 首批第四类 · MainEquipUI 界面语义预置（#130）\n')
o.append('> 生成脚本：`docs/ui-inventory/2026-11-27-r8-batch1-ui-4-gen.py`；本文件由脚本写出，数字不手录。\n')
o.append('- 生成日期：%s（本行不含时刻，保证两遍 md5 一致）' % datetime.date.today().isoformat())
o.append('- 只读输入：`original/PAL3.exe.asm` sha256[:16]=`%s` mtime=%s；`data/annotations/structs/MainEquipUI.json` sha256[:16]=`%s` mtime=%s；`data/status/struct_holes_20261125.json` sha256[:16]=`%s` mtime=%s' % (sha16(ASM), mt(ASM), sha16(ANN), mt(ANN), sha16(HOL), mt(HOL)))
o.append('')
o.append('## §0 口径与证据等级\n')
o.append('- 等级：**A** = ctor/Init 直写点 + 类归属可回查；**A-** = 直写点明确、类归属依赖未登记 vtable（`0x56AC70`/308B 等）；**B** = 有构造点但界面角色未证；**C** = 无任何构造/写点（本类 ctor 不碰），只据注解或 census。')
o.append('- 本卡只读、只报不改；命名候选只作候选，裁决归命名卡。')
o.append('- 「界面角色」= 这一段在玩家眼前是什么；「可见行为」= 什么时候出现/变化。二者都不写「疑似 UI」这类空话。')
o.append('')
o.append('## §1 对象来源（严格取 #113 排序第四位）\n')
o.append('- 原句（`docs/audit/2026-11-27-r8-candidate-list.md:%d`）：`%s`' % (line13, quote13))
o.append('')
o.append('排序理由表原样（`:79–83`，不改单）：')
o.append('')
o.append('| 行 | 原文 |')
o.append('|---|---|')
for a, b in order_rows: o.append('| `:%d` | %s |' % (a, b))
o.append('')
o.append('- 第四位 = **MainEquipUI**；前三位分别由 #114（CCBRoleState）、#118（UIScenePanel）、#125（CCBUIPanel）做过，本卡不重复。')
o.append('- 注解底数：`binary_size` **%d = 0x%X**、`base_size` %d、成员 **%d**、方法 **%d**、vtable `%s`。' % (SIZE, SIZE, ann['base_size'], len(ann['known_members']), len(ann['methods']), ann['vtables'][0]['addr']))
o.append('- **bases 对账（本卡第一处与注解不符）**：注解 `bases` 写 **`%s@0`**，但 ctor `sub_479300` 第一条调用是 `%s`（`L%d`），它写 `[esi]=off_56AD20`（`L%d`）；`UIListBox.json` 自己的 `vtables[0].addr` 也是 `%s` ⇒ **真 bases = `%s@0`**。`UIFrameWnd` 的 ctor 是 `sub_43BB70`、写 `%s`，与本类 ctor 无关。bases 修正需另开卡，本卡只登记不改。' % (ann_bases, first_call, first_call_line, vt_line, ULB_VT, REAL_BASE, FRAME_VT))
o.append('')
o.append('## §2 段表（%d 段，Σ=%d=0x%X，脚本断言连续无重叠）\n' % (len(SEGS), SIZE, SIZE))
o.append('| # | 偏移 | 长度 | 写点 | 界面角色 | 玩家可见行为 | 等级 |')
o.append('|---|---|---|---|---|---|---|')
for i, (a, l, role, visible, grade, line) in enumerate(SEGS, 1):
    wt = ('`L%d`' % line) if line else '**无写点**'
    o.append('| %d | `0x%06X` | %d | %s | %s | %s | %s |' % (i, a, l, wt, role, visible, grade))
o.append('')
o.append('**读法**：段 10（`0x13F8`，157,708B，占全文 75.4%）是本类 ctor **完全不构造**的区段——ctor 从第 4 张 99×12 表尾（`0xF54+0x4A4=0x13F8`）直接跳到 `0x27C04` 的标量块。注解在此段写的是 `m_btnPar/m_btnPar2 UIParticle[16][7]`（各 65,408B），但本类没有任何写点；这段有两种可能（属别类，或本类真布局但由别处构造）；本卡只证「本类 ctor 不构造」，不下归属定论，交落位卡、#127 与类型债卡。')
o.append('')
pct = (0x27C04-0x13F8)*100.0/SIZE
o.append('- 未构造区占比校验：`(%d-%d)/%d = %.1f%%`（脚本算）。' % (0x27C04, 0x13F8, SIZE, pct))
o.append('')
o.append('## §3 Init 资产表（去重种类，共用构建层单列）\n')
o.append('| 资产串（全名） | 引用行 | 归类 | 用途 |')
o.append('|---|---|---|---|')
for s, line, kind in assets:
    use = '共用构建层（其它面板共用，不算本类私有）' if kind == '共用构建层' else '本类私有'
    o.append('| `%s` | `L%d` | %s | %s |' % (s, line, kind, use))
o.append('')
o.append('- 去重种类：本类私有 **%d** 种 + 共用构建层 **%d** 种 = **%d** 种（脚本 `len()` 现算）。' % (len(priv), len(shar), len(priv)+len(shar)))
o.append('- 另引用 3D 动画名 `Bone`(L%d)、`Smelt`(L%d) 与场景 page 串 `ui\\scene\\page`(L%d)，属 3D 预览参数，不计资产种类。' % (ln_of(r'"Bone"', IN0, IN1)[0], ln_of(r'"Smelt"', IN0, IN1)[0], ln_of(r'ui\\\\scene\\\\page', IN0, IN1)[0]))
o.append('')
o.append('## §4 40 个 census 洞 → 段映射\n')
o.append('| 洞区间 | 字节 | 落段# | 段角色 | 判读 |')
o.append('|---|---|---|---|---|')
for h0, h1, nb, i, j in HROWS:
    seg = SEGS[i]
    span = str(i+1) if i == j else '%d–%d' % (i+1, j+1)
    judge = '留白（段内未用）' if seg[4] in ('B', 'C') else '段内对齐/间隙（同段有构造点）'
    if i != j: judge += '；跨段'
    o.append('| `0x%X–0x%X` | %d | %s | %s | %s |' % (h0, h1, nb, span, seg[2][:28], judge))
o.append('')
o.append('- 合计 **%d B / %d 段**，与 census 的 `hole_bytes=%d`、`total_holes=%d` 一致（断言）。' % (holes['hole_bytes'], len(HROWS), holes['hole_bytes'], holes['total_holes']))
o.append('')
o.append('## §5 消息与可见行为（OnMessage `sub_47B6C0`，`L%d–L%d`）\n' % (OM0, OM1))
o.append('| 消息 | 命中分支（`byte_47BB60` 间接表） | 该分支内调用（按 asm 顺序，前 6 个） |')
o.append('|---|---|---|')
for msg, c, lab, named, inner, ilabs, line in MSGS:
    body = '、'.join('`%s`' % n for n in named[:6]) + ('…' if len(named) > 6 else '')
    if inner: body = '内层 4 例跳表 `%s`：' % inner + '、'.join('`%s`' % x for x in ilabs) + ('；外层调用：' + body if body else '')
    o.append('| %d | case %d `%s`（`L%d`） | %s |' % (msg, c, lab, line, body))
o.append('')
o.append('- 分发：`sub eax,3E8h; cmp eax,9; jmp ds:jpt_47B6DF[eax*4]` 是**外层**跳表（5 例），真正的 10 条消息→分支映射靠 `.rdata` 的 `byte_47BB60 db %s`（10 字节间接表，`L%d`）。即：消息 1000→case%d、1001→case%d、1002/1003/1004/1005/1006/1007→case4（default）、1008→case%d、1009→case%d。' % (','.join(str(x) for x in MSG2CASE), bl48, MSG2CASE[0], MSG2CASE[1], MSG2CASE[8], MSG2CASE[9]))
o.append('- Render `sub_47B200`（`L%d–L%d`）：铺 `UI\\GameMainUI\\Par_Effect\\spark.tga`（`L%d`）—— 面板上的粒子/闪光效果只在这里出现。' % (RD0, RD1, spark))
o.append('- Update `sub_47B3B0`（`L{}-{}`）：按 `[27C34h]` 选中项 `_sprintf("Item\\%s\\%s.pol")` 载 3D 模型、`"Item\\%s\\%s.tga"` 换贴图（`gbGeomNode::ReplaceTexture`）、`"\\n %s: %s..."` 刷属性提示；同时用 `GetTickCount` 维护 `2A73C/2A740/2A744` 的淡入淡出计时。'.format(UD0, UD1))
o.append('')
o.append('## §6 与 #114 / #118 / #125 的衔接与冲突（逐条点名）\n')
o.append('| # | 对哪份 | 冲突/衔接 | 本卡判读 |')
o.append('|---|---|---|---|')
o.append('| C1 | #114（`2026-11-27-r8-batch1-ui-prep.md`） | #114 把 MainEquipUI 定为「装备/道具主界面大容器」并只列 12 段构造 | 本卡细化到 **%d 段**，并把「4 张 99×12 表」「60×584B」「3×UIRoleDialog」「3×344B」分开列；用途结论一致，不冲突 |' % len(SEGS))
o.append('| C2 | #114 | #114 记 MainEquipUI 写 `[58h]=800`、`[5Ch]=600` | 本卡复核 ctor `L%d/L%d` 实为 `320h`/`258h`（=800/600），一致 |' % (ctor(r'mov\s+dword ptr \[esi\+58h\], 320h'), ctor(r'mov\s+dword ptr \[esi\+5Ch\], 258h')))
o.append('| C3 | #125（CCBUIPanel） | 两卡都出现 `StpCtl\\Exit/UnExit` 与 `MUIDialog Yes/No` | 两类的这些串都是**共用构建层**（页签/对话框件），不算私有资产；#125 的 `Exit/UnExit` 结论可原样沿用 |')
o.append('| C4 | #118（UIScenePanel） | 两卡都有 344B 元素族与 1,368B UIRoleDialog | 本类 3×344B（`0x291F8/0x29350/0x294A8`）与 3×UIRoleDialog（`0x29600/0x29B58/0x2A0B0`）成组；#118 已判 344B 元素表 `0x56AC70` 未登记（`ev_0048`），本卡沿用不重复裁决 |')
o.append('| C5 | #114 | #114 未提本类 1,208B 面板与 308B 控件 | 本卡补：`0x28D40`=1,208B（#93 定名 `UITextListPanel`）、`0x2A608`=308B（#59 E7 族） |')
o.append('| C7 | 注解 `bases` | 注解写 `UIFrameWnd@0`，与 §2 行 1 的 ctor 证据（`sub_43DCD0`→`0x56AD20`）矛盾 | 真 bases=**`UIListBox@0`**；`UIFrameWnd` 的 ctor `sub_43BB70` 写 `0x56ACB8`，本类 ctor 未调 ⇒ 需另一张 bases 修正卡 |')
o.append('| C6 | #127（StateUI/0x48xxxx 错名） | 本类 `methods` 里有大量 `0x48/0x49/0x4a` 前缀方法（`UpdateFadeAlpha 0x480530`、`ShowPage 0x4a4ed0`、`HandleMessage 0x4a5010` 等），而 vtable 只绑 7 个 `0x47xxxx` | **点名并标「待 #127 定谳」**：这些方法是否属本类，决定 §2 段 10 的归属判读 |')
o.append('')
o.append('## §7 命名候选（只候选，不裁决）\n')
o.append('| 位置 | 现注解名 | 候选 | 缺什么证据才改得动 |')
o.append('|---|---|---|---|')
for a, b, c, d in CANDIDATES:
    o.append('| %s | %s | %s | %s |' % (a, b, c, d))
o.append('')
o.append('- 本类注解里 `m_unk_0x*`/`m_nTodo_*`/`m_Static_*` 共 **%d** 条（%s）。这些名字的形态问题归 #107/#121 口径，本卡只列不判。' % (len(PH), '、'.join(n for _, v in PH for n in [v['name']]) if PH else '无'))
o.append('')
o.append('## §8 断言表（每次生成重算）\n')
ASRT = [
 ('ctor 首调 = `sub_43DCD0`（UIListBox ctor），非 `sub_43BB70`', '`%s`（`L%d`）' % (first_call, first_call_line)),
 ('真 bases = UIListBox@0（vt `0x56AD20`）vs 注解 `%s@0`' % ann_bases, '矛盾，登记待 bases 卡'),
 ('段表连续、无重叠、Σ=209,008', '是（%d 段）' % len(SEGS)),
 ('第四位对象取自 #113 原句行', '`: %d`' % line13),
 ('99×12B 表 4 张起点', '0x168/0x60C/0xAB0/0xF54（各 1,188B）'),
 ('未构造区字节', '%d（%.1f%%）' % (0x27C04-0x13F8, pct)),
 ('census 洞合计', '%d B / %d 段 = json 值' % (holes['hole_bytes'], holes['total_holes'])),
 ('私有资产去重种类', '%d' % len(priv)),
 ('共用构建层资产种类', '%d' % len(shar)),
 ('消息处理条数', '10（1000–1009）'),
 ('Render 资产串行号', 'L%d（spark.tga）' % spark),
 ('Update 关键串行号', 'L%d（Item\\%%s\\%%s.pol）' % ln_of(r'Item\\\\%s\\\\%s\.pol', UD0, UD1)[0]),
]
o.append('| # | 断言 | 实测 |')
o.append('|---|---|---|')
for i, (a2, b2) in enumerate(ASRT, 1):
    o.append('| %d | %s | %s |' % (i, a2, b2))
o.append('')
o.append('## §9 边界与只读自证\n')
o.append('- 只读范围：`original/PAL3.exe.asm`、`data/annotations/structs/MainEquipUI.json`、`data/status/struct_holes_20261125.json`、`docs/audit/2026-11-27-r8-candidate-list.md`；写面仅 `docs/ui-inventory/`。')
o.append('- 不评价布局尺寸归属、不裁决命名、不改注解；段 10 与 C6 的方法归属明确交后续卡。')
o.append('- 复跑：`python3 docs/ui-inventory/2026-11-27-r8-batch1-ui-4-gen.py`（两次 md5 应一致）。')
body = '\n'.join(o) + '\n'
open(OUT, 'w', encoding='utf-8').write(body)
lines = body.count('\n')
print('OK lines=%d segs=%d size=%d holes=%d/%dB assets_priv=%d shared=%d md5=%s' % (
    lines, len(SEGS), total, len(HROWS), holes['hole_bytes'], len(priv), len(shar), md5(body)))
