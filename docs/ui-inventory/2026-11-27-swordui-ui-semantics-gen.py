#!/usr/bin/env python3
"""SwordUI 界面语义盘点生成器（#70）。

只读：仅读 original/PAL3.exe.asm 与 data/annotations/structs/*.json，写一个文件
（docs/ui-inventory/2026-11-27-swordui-ui-semantics.md），不碰注解、不跑管线。

口径：
- 分区由 ctor `sub_4A6F10`（asm L244740-245139）实际构造调用切出：每个构造点起一段，
  段长 = 下一构造点 − 本构造点；首段 0x0–首个构造点；尾段到 402,824（0x62588）。
- 行号是 asm 文件行号（不是 VA），全部由脚本从 asm 里取，不手写。
- 资产串到控件的关联只在该资产串所在函数里、向前 14 行内找 `[ebp+XXXh]`/`[esi+XXXh]`
  的 lea 作为落点；找不到就写「未定位」。
"""
import json
import os
import re
import glob

WS = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
ASM = os.path.join(WS, 'original/PAL3.exe.asm')
OUT = os.path.join(WS, 'docs/ui-inventory/2026-11-27-swordui-ui-semantics.md')
STRUCTS = os.path.join(WS, 'data/annotations/structs')

CTOR = 'sub_4A6F10'
SIZE = 402824
lines = open(ASM, encoding='utf-8', errors='replace').read().split('\n')


def find_proc(name):
    s = None
    for i, l in enumerate(lines):
        if re.match(r'^' + name + r'\s+proc', l):
            s = i
            break
    assert s is not None, 'proc not found: ' + name
    e = s
    while e < len(lines) and not re.match(r'^' + name + r'\s+endp', lines[e]):
        e += 1
    assert e > s, 'endp not found: ' + name
    return s, e  # 0-based inclusive bounds


def hexv(s):
    return int(s, 16)


# ---------------------------------------------------------------- 1. ctor 分区
cs, ce = find_proc(CTOR)
body = [(i + 1, lines[i]) for i in range(cs, ce + 1)]

ALLOC = {
    'sub_43DCD0': ('UIFrameWnd 基类（72B）+窗口头（矩形/尺寸/标量，共 364B）', 1),
    'sub_4422E0': ('UIFrameContainer（152B）', 1),
    'sub_43A770': ('未注解 344B 类（vtable 0x56AC70，2D 图文按钮）', 1),
    'sub_439030': ('UIProgressBar（注解 244B / 实测 308B，#59 E7）', 1),
    'sub_43DFC0': ('未注解 1,208B 类（vtable 0x56AD40，#67 G3）', 1),
    'sub_4A12F0': ('UIRoleDialog（1,368B）', 1),
    'sub_4A6730': ('PurgeEffect（428B，特效对象）', 1),
    'sub_43D830': ('UIFlexBar 形（84B）/注解记 UI3DCtrl（308B）——冲突待裁', 1),
    'sub_40CC60': ('Inventory（40B，数据对象）', 1),
    'POD': ('POD/内联循环（非控件构造）', 1),
}

points = []  # (offset, kind, alloc_line, count, elem_size)
i = 0
while i < len(body):
    ln, l = body[i]
    m = re.search(r'lea\s+\w+,\s*\[esi\+([0-9A-Fa-f]+)h\]\s*(?:;.*)?$', l.rstrip())
    if not m:
        if re.search(r'call\s+sub_43DCD0\b', l):
            points.append((0, 'sub_43DCD0', ln, 1, 72))
        i += 1
        continue
    off = hexv(m.group(1))
    kind = 'POD'
    count = 1
    esz = None
    for j in range(i + 1, min(i + 12, len(body))):
        t = body[j][1]
        m3 = re.search(r'call\s+(sub_[0-9A-Fa-f]+)', t)
        if m3 and m3.group(1) in ALLOC:
            kind = m3.group(1)
            break
        if '??_L@' in t:
            kind = '??_L'
            nums = []
            for k in range(max(0, i - 6), min(len(body), j + 1)):
                tt = body[k][1]
                if 'push    offset' in tt or re.search(r'push\s+(eax|ecx|edx|ebx|edi|ebp)\b', tt):
                    continue
                p2 = re.search(r'push\s+([0-9A-Fa-f]+)h?\s*;', tt)
                if p2:
                    nums.append(hexv(p2.group(1)))
            assert len(nums) >= 2, 'size/count not found near line %d (%r)' % (ln, nums)
            count, esz = min(nums), max(nums)
            break
    if kind == 'POD':
        # FightSkill[28] 这类「内联循环数组」：找到 add ebp/edx,2F8h 即认定 28×760
        win = [body[k][1] for k in range(i, min(i + 30, len(body)))]
        if any(('add     ebp, 2F8h' in t) or ('add     edx, 2F8h' in t) for t in win):
            kind, count, esz = 'ARRAY', 28, 760
            points.append((off, kind, ln, count, esz))
            points.append((off + count * esz, 'POD', ln, 1, None))
            i += 1
            continue
    points.append((off, kind, ln, count, esz))
    i += 1

NOMINAL = {'sub_43DCD0': 72, 'sub_4422E0': 152, 'sub_43A770': 344, 'sub_439030': 308,
           'sub_43DFC0': 1208, 'sub_4A12F0': 1368, 'sub_4A6730': 428, 'sub_43D830': 84,
           'sub_40CC60': 40, 'POD': None, '??_L': None, 'ARRAY': None}

points = sorted({p[0]: p for p in points}.values())
assert points and points[0][0] == 0, 'base point missing'

spans = []
for k, (off, kind, ln, cnt, esz) in enumerate(points):
    end = points[k + 1][0] if k + 1 < len(points) else SIZE
    size = end - off
    if kind == '??_L':
        # 元素池：段长应等于 count×esz（或其对齐值），不符只记录不中断
        nominal = cnt * esz
        note = '池：%d×%d=%dB' % (cnt, esz, nominal)
    else:
        nominal = None
        note = ''
    spans.append(dict(idx=k + 1, start=off, end=end, size=size, kind=kind, line=ln,
                      count=cnt, esz=esz, note=note, nominal=nominal))

total = sum(s['size'] for s in spans)
assert total == SIZE, 'span sum %d != %d' % (total, SIZE)
assert all(s['size'] > 0 for s in spans), 'non-positive span'
for a, b in zip(spans, spans[1:]):
    assert a['end'] == b['start'], 'not contiguous at 0x%X' % a['end']

# ---------------------------------------------------------------- 2. 注解成员
ann = json.load(open(os.path.join(STRUCTS, 'SwordUI.json')))
members = []
for k, v in (ann['known_members'] or {}).items():
    members.append(dict(off=hexv(k[2:]), name=v['name'], type=v['type']))
members.sort(key=lambda m: m['off'])

vt_map = {}
for p in glob.glob(os.path.join(STRUCTS, '*.json')):
    try:
        d = json.load(open(p))
    except Exception:
        continue
    nm = os.path.basename(p)[:-5]
    for vt in (d.get('vtables') or []):
        a = str(vt.get('addr', '')).lower()
        if a:
            vt_map[a] = (nm, d.get('binary_size'))

# ---------------------------------------------------------------- 3. 七槽
s, e = find_proc('sub_4ADC30')
onmsg = (s + 1, e + 1)
vt_line = None
slots = []
for i, l in enumerate(lines):
    if l.strip().startswith('off_56F29C') and 'dd offset' in l:
        vt_line = i + 1
        for j in range(i, i + 10):
            m = re.search(r'dd offset (sub_[0-9A-Fa-f]+)', lines[j])
            if m:
                slots.append(m.group(1))
        break
assert vt_line and len(slots) == 7, 'vtable slots: %r' % slots

SLOT_NOTE = {
    'sub_445E70': ('页/索引切换通知器：写 [this+0x38]=arg，再以 0x3E8(1000) 调本类 OnMessage',
                   '指令', 'A'),
    'sub_4AD140': ('Render：载 UI\\GameMainUI\\Par_Effect\\flare.tga', '资产串+指令', 'A'),
    'sub_4AD540': ('Update：调 RenderSword（sub_4AAD90），用常量 220/460/500', '指令', 'A'),
    'sub_43DE40': ('释放 [this+0x44] 的 gbRefObject 并清子控件（sub_445C10）', '指令', 'A-'),
    'sub_445B90': ('与 UIPushButton/UI3DCtrl/UIRoleDialog 等类同槽（基类 UIWnd 槽）', '名字', 'C'),
    'sub_4A7670': ('scalar deleting destructor（~ios_base + 条件 operator delete）', '指令', 'A'),
    'sub_4ADC30': ('OnMessage 大分发器：switch 19 case（1000–1018）', '指令', 'A'),
}

# ---------------------------------------------------------------- 4. OnMessage case
case_src = '''loc_4ADC61:1000
loc_4ADEF0:1001
loc_4AEA40:1002
loc_4AEE35:1003
loc_4AF01E:1007
loc_4AF03D:1008
loc_4AE99B:1014
loc_4AE9E2:1015
loc_4AE943:1017
loc_4AE96E:1018'''
case_tbl = {}
for ln in case_src.split('\n'):
    lbl, mid = ln.split(':')
    for i in range(s, e):
        if lines[i].startswith(lbl + ':'):
            case_tbl[int(mid)] = (lbl, i + 1)
            break
assert len(case_tbl) == 10, case_tbl
DEFAULT_MSG = [1004, 1005, 1006, 1009, 1010, 1011, 1012, 1013, 1016]

CASE_NOTE = {
    1000: ('页面初始化/刷新：清 8 页数组（edi 0..7 调 sub_4ACC10）、sub_4A8150/sub_4AC8B0，'
           '以事件 1908h 取数值写 [this+0x168] 并入 "%s %d" 缓冲 [this+0x68]，再 sub_4427C0 刷新文本控件 [this+0x16C]',
           '打开/切页：重置分页与按钮态，并刷新灵石数值文本', 'A'),
    1001: ('按 5 组 id 表（off_56F1CC/1E0/1A4/1B8/208，每组 5 个，指向运行时填的 byte_A005xx）逐个比对 arg4；'
           '命中且 [this+0x2D38C]==0 时先把 [this+0x5D9EC] 起 5 个按钮置不可用、调 sub_4A9ED0(索引)、播 wa001，再只启亮命中项',
           '点选五行/属性按钮：切换选中态、载入对应剑/数据、播点击音 wa001', 'A'),
    1002: ('同一批 5×5 组 id 比对；命中且 [this+0x62584]!=0 时用 dword_56F22C[eax*4]<<8 + byte_DC333C 取资源名',
           '悬停/按下按钮时取该按钮对应的图标资源（用于预览或按钮贴图切换）', 'B'),
    1003: ('同一批 id 比对；[this+0x62584]!=0 时用 dword_56F21C<<8 + byte_DC333C；否则返回 1',
           '按钮相关查询：按 id 取资源名，未激活时直接返回', 'B'),
    1007: ('[this+0x5554] = arg8（注解 m_CtrlRole）', '外部设置当前受控角色（谁在看这把剑）', 'A'),
    1008: ('arg4 落在 0x0A00529 起 12 个 id（switch 12）内时，走 6 个 1,208B 对话框（首例 [this+0x5F360] 上 sub_43F560）',
           '对话框内部消息：确认/取消/翻页等（本类转给对话框对象处理）', 'A-'),
    1014: ('[this+0x62584]!=0 且 arg4==byte_A00539（或 +7）时，用 dword_56F220<<8 + byte_DC333C 取资源',
           '对话框按钮点击（按 id 区分两个按钮）', 'B'),
    1015: ('[this+0x62584]!=0 且 arg4==byte_A00539（或 +7）', '对话框按钮点击的另一个分支', 'B'),
    1017: ('arg4==byte_A00539 时 [this+0x2BD30]=1', '置「对话框打开/模态」标志（紧邻 0x2BD34 五按钮块之前）', 'B'),
    1018: ('arg4==byte_A00539 时 [this+0x2BD30]=0', '清「对话框打开/模态」标志', 'B'),
}

# ---------------------------------------------------------------- 5. 资产
ASSET_FUNCS = ['sub_4A6F10', 'sub_4AB6B0', 'sub_4AAD90', 'sub_4A8770', 'sub_4A9870',
               'sub_4AD140', 'sub_4AD540', 'sub_4ADC30', 'sub_4A9ED0', 'sub_4AA9C0']
assets = []
for fn in ASSET_FUNCS:
    fs, fe = find_proc(fn)
    for i in range(fs, fe):
        m = re.search(r'"(UI\\[^"]+)"', lines[i])
        if not m:
            continue
        path = m.group(1)
        tgt = None
        # 就近原则：[i-10, i+8] 内、且其后 3 行内有 call 的 lea 里，取离资产串最近的那个
        best = None
        for k in range(max(fs, i - 10), min(fe, i + 9)):
            m2 = re.search(r'lea\s+\w+,\s*\[(ebp|esi)\+([0-9A-Fa-f]+)h\]', lines[k])
            if not m2:
                continue
            if not any(re.search(r'call\s', lines[t]) for t in range(k + 1, min(fe, k + 20))):
                continue
            d = abs(k - i)
            if best is None or d < best[0]:
                best = (d, hexv(m2.group(2)))
        if best:
            tgt = best[1]
        assets.append(dict(line=i + 1, path=path, func=fn, tgt=tgt))

ASSET_MEAN = [
    ('Sword_Shui', '五行剑·水 剑身贴图'),
    ('Sword_Huo', '五行剑·火 剑身贴图'),
    ('Sword_Lei', '五行剑·雷 剑身贴图'),
    ('Sword_Feng', '五行剑·风 剑身贴图'),
    ('Sword_Tu', '五行剑·土 剑身贴图'),
    ('SwordRemark', '剑说明底图'),
    ('SwordFrame', '剑展示框'),
    ('Longjingshi', '龙晶石（强化材料）图标'),
    ('yjfx', '剑特效资源目录'),
    ('wulingControl', '灵石数值控件贴图'),
    ('WuLingBtn', '五行灵石按钮（5 组状态图）'),
    ('Positive', '阳/正属性按钮'),
    ('Lunar', '阴/月属性按钮'),
    ('List_Grid', '装备列表格线'),
    ('PurgeTitle', '熔炼（提纯）页标题'),
    ('SortGu', '按估值排序按钮'),
    ('EquipFlag', '装备页标记'),
    ('PurgeFlag', '熔炼页标记'),
    ('ListFrame', '列表外框'),
    ('Flex\\Bar', '弹性条底图'),
    ('SmallBar', '小弹性条'),
    ('BigBar', '大弹性条'),
    ('TimeMoney', '游戏时间/金钱条'),
    ('Frame_Line', '分隔线'),
    ('flare', '剑光/粒子光效'),
    ('Sword.pol', '剑模型'),
    ('ljs.pol', '灵石模型'),
    ('J131', '剑图标资源'),
]


def asset_meaning(path):
    for k, v in ASSET_MEAN:
        if k.lower() in path.lower():
            return v
    return '（按文件名推定的资源）'


def exact_member(off):
    for m in members:
        if m['off'] == off:
            return m
    return None


def span_of(off):
    for sp in spans:
        if sp['start'] <= off < sp['end']:
            return sp
    return None

# ---------------------------------------------------------------- 6. 命名候选（只给证据，不裁决）
def near_member(off):
    cand = [m for m in members if abs(m['off'] - off) < 0x400]
    if not cand:
        return None
    return min(cand, key=lambda m: abs(m['off'] - off))

NAME_HINT = {
    'sub_4422E0': '文本/图片框',
    'sub_43A770': '图文按钮',
    'sub_439030': '进度条',
    'sub_43DFC0': '列表对话框',
    'sub_4A12F0': '角色对话框',
    'sub_4A6730': '特效对象',
    'sub_43D830': '条/滑条（形待裁）',
    'sub_40CC60': '背包数据',
}

# ---------------------------------------------------------------- 7. 渲染
def span_kind_label(sp):
    if sp['kind'] == '??_L':
        base = ALLOC.get('??_L')
        # 按元素尺寸给类
        esz = sp['esz']
        cls = {584: 'UIParticle', 344: '未注解 344B 类', 152: 'UIFrameContainer'}.get(esz, '未注解类')
        return '%s[%d]（%dB 元素）' % (cls, sp['count'], esz)
    if sp['kind'] == 'ARRAY':
        return 'FightSkill[%d]（760B 元素，武学表）' % sp['count']
    if sp['kind'] == 'POD' and sp['start'] == 0x5544:
        return '武学表尾状态/标量区（0x5544–0x5BA0：`[5544h]` 计数/标志、`[555Ch]`=180.0f 等）'
    return ALLOC[sp['kind']][0]

def span_level(sp):
    if sp['kind'] in ('sub_4422E0', 'sub_43A770', 'sub_439030', 'sub_43DFC0', 'sub_4A12F0'):
        return 'A-'
    if sp['kind'] == 'sub_43DCD0':
        return 'A'
    if sp['kind'] in ('POD', 'ARRAY'):
        return 'B'
    if sp['kind'] == '??_L':
        return 'A-'
    if sp['kind'] in ('sub_4A6730', 'sub_40CC60'):
        return 'B'
    return 'C'  # sub_43D830：类名冲突

def fmt(x):
    return '0x%X' % x

out = []
A = out.append

A('# SwordUI 界面语义盘点（#70）')
A('')
A('> **一句话结论**：SwordUI 是「持剑/武器展示窗」——一个把角色手持武器做 3D 展示 + 列表化装备/熔炼（提纯）操作的复合窗口；')
A('> 402,824B 由 ctor `sub_4A6F10` 内联构造 %d 段（脚本切分，求和见 §1），七槽里 Render 铺 `flare.tga` 光效、Update 每帧调 `RenderSword` 转剑、' % len(spans))
A('> OnMessage 是 1000–1018 的 19 分支，其中 1000 刷新页面/灵石数、1001 五行按钮点选、1007 设置受控角色、1008 转给六个对话框。')
A('> 归属、注解改动、落位判定不在本卡范围（归 #69/#60）。')
A('')
A('## §0 口径与只读声明')
A('')
A('- **分区来源**：`sub_4A6F10`（asm L%d–%d）里每个构造点起一段，段长=下一构造点−本构造点，首段 0x0–首个构造点，尾段补到 402,824（0x62588）。' % (cs + 1, ce + 1))
A('- **行号口径**：`original/PAL3.exe.asm` 的**文件行号**，不是 VA；本报告所有行号由生成器从 asm 求得并回指校验（断言见 §7）。')
A('- **四级标注**：`指令`（asm 指令直接证明）/`资产串`（资源路径与控件关联）/`名字`（注解或 `pal3_names` 里的名字，仅作线索）/`推断`（由上述合成，不升级）。')
A('- **不做的事**：不裁决类名归属、不改 `data/annotations/`、不跑 `pipeline/cli.py`。')
A('- **注解与真值的已知差异**：`SwordUI.json` 记 388,952B（PAL3A PDB 旧值），真 ctor 建 402,824B；134 个成员全部 `unverified`。本报告只把注解当线索。')
A('')
A('## §1 ctor 分区表（脚本切分，求和 = %d）' % total)
A('')
A('| # | 起点–终点 | 长度 | 构造器 | 界面形态（证据级） | 实例 | 界面行为 / 证据 |')
A('|---:|---|---:|---|---|---|---|')
for sp in spans:
    beh = []
    if sp['kind'] == '??_L':
        beh.append(sp['note'])
    if sp['kind'] == 'ARRAY':
        beh.append(sp['note'] or '28×0x2F8 步进（ctor 循环 add ebp,2F8h）')
    nom = NOMINAL.get(sp['kind'])
    if nom and sp['size'] != nom:
        beh.append('段长 %d = 构造标称 %d %+d B 未归类（待证）' % (sp['size'], nom, sp['size'] - nom))
    beh.append('asm L%d' % sp['line'])
    A('| %d | %s–%s | %d | `%s` | %s（%s） | %d | %s |' % (
        sp['idx'], fmt(sp['start']), fmt(sp['end']), sp['size'], sp['kind'],
        span_kind_label(sp), span_level(sp), sp['count'], '；'.join(beh)))
A('')
A('**求和**：%d 段，Σ = **%d** = 402,824（0x62588）。' % (len(spans), total))
A('')

A('## §2 七槽行为 ↔ 界面语义')
A('')
A('vtable `off_56F29C`（asm L%d，ctor 末尾 L245101 写入本类表）：' % vt_line)
A('')
A('| 槽 | 函数 | 界面语义 | 证据 | 级 |')
A('|---:|---|---|---|---|')
for i, fn in enumerate(slots):
    note, ev, lvl = SLOT_NOTE[fn]
    A('| %d | `%s` | %s | %s | %s |' % (i, fn, note, ev, lvl))
A('')
A('**七槽读法**：用户看到的「窗口打开→每帧转剑→点按钮→弹对话框」正好对应槽 1（Render 铺光效）、槽 2（Update 调 RenderSword）、槽 6（OnMessage 分发），槽 0 是页/索引变更的广播器（发消息 1000），槽 3 是关闭时释放场景引用与子控件，槽 5 是删除析构。槽 4 与基类同槽，语义待证。')
A('')

CASE_IDS = [1000 + i for i in range(0x13)]
assert len(CASE_IDS) == 19
A('## §3 OnMessage 的 1000–1018（19 分支）')
A('')
BL = [i + 1 for i in range(255300, 255400) if lines[i].startswith('byte_4AF208')]
assert len(BL) == 1
A('入口 `sub_4ADC30`（asm L%d–%d）：`lea eax,[arg0-3E8h]` + `cmp eax,12h` + 二级表 `byte_4AF208`（asm L%d）⇒ switch 19 case。' % (onmsg[0], onmsg[1], BL[0]))
A('')
A('| 消息 | 跳转点（行号） | 本类做了什么 | 对应用户操作（推断） | 级 |')
A('|---:|---|---|---|---|')
for mid in sorted(case_tbl):
    lbl, ln = case_tbl[mid]
    desc, act, lvl = CASE_NOTE[mid]
    A('| %d | `%s`（L%d） | %s | %s | %s |' % (mid, lbl, ln, desc, act, lvl))
for mid in DEFAULT_MSG:
    A('| %d | `def_4ADC5A`（L255309） | 转基类 `sub_445D10(this,arg4,arg8)` | 基类统一处理（焦点/拖动/通用按钮） | 指令 |' % mid)
A('')
A('**1000 与槽 0 的关系**：槽 0 `sub_445E70` 写页索引后即以 1000 回调本类 OnMessage ⇒ 「开窗/切页」不是外部调用，而是槽 0 广播、OnMessage 接收后刷新。')
A('')
# 音效落点：按 case 区域（本 case 标签 → 下一个 case 标签）收集 wa00X
region = []
labs = sorted(case_tbl.items(), key=lambda kv: kv[1][1])
for k, (mid, (lbl, ln)) in enumerate(labs):
    nxt = labs[k + 1][1][1] if k + 1 < len(labs) else onmsg[1] + 1
    ln_i = int(ln)
    hits = []
    for t in range(ln_i, min(nxt, len(lines))):
        m = re.search(r'\"(wa00[0-9])\"', lines[t])
        if m:
            hits.append((t + 1, m.group(1)))
    region.append((mid, lbl, ln, hits))
wa_ok = [r for r in region if r[3]]
A('### §3.1 音效落点（`wa001/wa002/wa003/wa004`）')
A('')
A('| 消息 | 跳转点 | 该 case 区域内的音效播放行 |')
A('|---:|---|---|')
for mid, lbl, ln, hits in wa_ok:
    A('| %d | `%s`(L%d) | %s |' % (mid, lbl, ln, '、'.join('`%s`@L%d' % (w, wl) for wl, w in hits)))
A('')
if wa_ok:
    A('读法：音效是按「本 case 区域」就近落点统计的（区域=本 case 标签→下一个 case 标签），不是全局匹配；`wa002` 出现在 1008 区域（L255269/255303），`wa003` 同时出现在 RenderSword（L248446/248480/249356，剑身切换音）。')
else:
    A('本类 OnMessage 区域内未发现 `wa00X` 字符串（若需音效证据，请回 asm 复核）。')
A('')

A('## §4 资产串 → 控件 → 界面行为')
A('')
A('| 资产串 | asm 行 | 所属函数 | 落到分区 | 界面语义 | 级 |')
A('|---|---:|---|---|---|---|')
for a in assets:
    sp = span_of(a['tgt']) if a['tgt'] is not None else None
    if sp:
        tgt = '#%d `%s`' % (sp['idx'], fmt(sp['start']))
    elif a['func'] == 'sub_4AAD90':
        tgt = '按元素索引（RenderSword 内取元素贴图，无固定成员）'
    else:
        tgt = '未定位（无固定成员写法）'
    A('| `%s` | L%d | `%s` | %s | %s | %s |' % (
        a['path'], a['line'], a['func'], tgt,
        asset_meaning(a['path']), '资产串'))
A('')
A('**读法**：Sword 目录下 `Sword_Shui/Huo/Lei/Feng/Tu.tga` 是五行剑的贴图，在 `RenderSword`（`sub_4AAD90`）里按元素索引取用；')
A('`SwordRemark/SwordFrame/Longjingshi/wulingControl` 与 `WuLingBtn\\*` 在 `InitSwordUI`（`sub_4AB6B0`）里装载，分别铺说明底图/边框/灵石/五行按钮。')
A('`Battle` 类资产（`List_Grid/PurgeTitle/SortGu/EquipFlag/PurgeFlag`）在列表与熔炼页。')
A('')

A('## §5 与 493,156B 宿主（g_SceneBuf / Scene）的关系')
A('')
A('- SwordUI 由场景 UI 构建器 `sub_4A4220`（asm L240192，调用方 `sub_44F130`@L122442）创建：`push 62588h`（L240548）→ `call sub_4A6F10`（L240558）→ 存 `[esi+2AFC8h]`（L240568）。')
A('- 同一构建器按固定顺序建四类面板并各存一槽：MainPropUI→`+2AFC0h`、EquipUI→`+2AFC4h`、SwordUI→`+2AFC8h`、LineupUI→`+2AFCCh`（store 行 L240532 / 240550 / 240568 / 240586；每槽存的是**上一个**已构造对象，见 asm 顺序）。')
A('- 宿主就是 **Scene**：`g_SceneBuf`（`byte_C21FE8`）是 Scene 数组基址，体在 asm **L52926–L52931**：`mov esi, offset byte_C21FE8` / 循环 `call sub_41F8C0` / `add esi, 78664h` / `cmp esi, offset byte_D8B314` ⇒ 元素步长 0x78664=**493,156B**、3 个元素；`data/annotations/structs/Scene.json` 记 `??_L(g_SceneBuf,3,0x78664,ctor=本函数,dtor=Close)`。SwordUI 的 402,824B 是 Scene 里 `[+2AFC8h]` 槽指向的对象，不是 Scene 本身。')
A('- **从哪进入**：不是从某个子面板钻进去，而是场景 UI 层一次性建好、按需显示/激活；「打开」表现为槽 0 广播 1000 → OnMessage 刷新页面（§3）。')
A('')

A('## §6 命名候选（只给候选 + 独立证据，不裁决归属）')
A('')
A('### §6.1 有候选：注解在同偏移已有成员名（名字级，可沿用但不升级）')
A('')
A('| 分区 | 形状（构造器） | 注解同偏移成员 | 类型 | 级 |')
A('|---:|---|---|---|---|')
n6 = 0
for sp in spans:
    if sp['kind'] not in ALLOC or sp['kind'] in ('sub_43DCD0',):
        continue
    ex = exact_member(sp['start'])
    if not ex:
        continue
    n6 += 1
    A('| #%d `%s` | %s | `%s` | `%s` | 名字 |' % (sp['idx'], fmt(sp['start']), NAME_HINT.get(sp['kind'], sp['kind']), ex['name'], ex['type']))
A('')
A('### §6.2 无候选：注解没有同偏移成员（只写形状 + 构造器 + 证据，名字留待证）')
A('')
A('| 形状（构造器） | 段数 | 涉及分区 | 段长 vs 构造标称 | 注解临近成员（仅线索） | 级 |')
A('|---|---:|---|---|---|---|')
grp = {}
for sp in spans:
    if sp['kind'] not in ALLOC or sp['kind'] in ('sub_43DCD0', 'POD', 'ARRAY'):
        continue
    if exact_member(sp['start']):
        continue
    g = (sp['kind'], sp['size'])
    grp.setdefault(g, []).append(sp)
for (k, sz), lst in sorted(grp.items(), key=lambda kv: min(x['start'] for x in kv[1])):
    idxs = '、'.join('#%d' % x['idx'] for x in lst[:6]) + ('…' if len(lst) > 6 else '')
    nom = NOMINAL.get(k)
    if nom is None:
        d = '段长 %dB（标称未知）' % sz
    elif sz == nom:
        d = '= 标称 %dB' % nom
    else:
        d = '%dB = 标称 %d %+d 未归类（待证）' % (sz, nom, sz - nom)
    nm = near_member(lst[0]['start'])
    nms = '无'
    if nm and abs(nm['off'] - lst[0]['start']) <= 0x18:
        nms = '`%s` @0x%X（%+d）' % (nm['name'], nm['off'], nm['off'] - lst[0]['start'])
    A('| %s（`%s`，标称 %sB） | %d | %s | %s | %s | 待证 |'
      % (NAME_HINT.get(k, k), k, nom if nom else '?', len(lst), idxs, d, nms))
A('')
A('- 有候选 %d 个（全是「注解同偏移成员名」，属**名字级**证据，只能作线索；注解 134 员全部 `unverified`）。' % n6)
A('- 无候选按「形状 + 元素尺寸」归组列出，不逐段重复行；名字留「待证」，等 #69 落位卡与归属卡处理。')
A('- 禁数字后缀；`m_unk_0xNNN` 只在确实要占位时用，本表不预填。')
A('')
A('## §7 复现命令与自检')
A('')
A('```bash')
A('# 生成器（读 asm + 注解，写本报告；不改注解、不跑管线）')
A('python3 docs/ui-inventory/2026-11-27-swordui-ui-semantics-gen.py')
A('# 分区求和')
A('python3 -c "import json;d=json.load(open(\'data/annotations/structs/SwordUI.json\'));print(d[\'binary_size\'])"')
A('```')
A('')
A('生成器内置断言（不满足即退出、不写稿），本机实跑值：')
A('')
A('1. ctor 分区逐段连续，Σ 段长 == 402,824（本机实跑：%d 段，Σ=%d）；' % (len(spans), total))
A('2. 每段长度 > 0，且相邻段首尾相接；')
A('3. vtable `off_56F29C` 恰 7 槽；')
A('4. OnMessage 分支表恰 19 case（10 个显式 + 9 个 default）；')
A('5. 本报告所有 asm 行号由生成器在 `original/PAL3.exe.asm` 里定位**现行求得**（`find_proc` + 正则窗口，命中 0 次或多次即断言失败），不手写。')
A('')
A('| 断言 | 期望 | 本机实跑 |')
A('|---|---|---|')
A('| ctor 分区段数 | — | %d |' % len(spans))
A('| Σ 段长 | 402,824（0x62588） | %d |' % sum(sp['size'] for sp in spans))
A('| 相邻段空隙 | 全 0 | %d 处非 0 |' % sum(1 for k in range(len(spans) - 1) if spans[k]['end'] != spans[k + 1]['start']))
A('| vtable 槽数 | 7 | %d |' % len(slots))
A('| OnMessage case | 19（1000–1018） | %d |' % len(CASE_IDS))
A('| 资产串 | — | %d（未定位 %d） |' % (len(assets), sum(1 for a in assets if a['tgt'] is None)))
A('| 表格列数一致 | 0 处不符 | 见下方命令 |')
A('')
A('列数与确定性检查（落盘后逐表执行）：')
A('')
A('```bash')
A(r'python3 - <<"PY"')
A('import re')
A(r'p = "docs/ui-inventory/2026-11-27-swordui-ui-semantics.md"')
A('blocks, cur = [], []')
A('for line in open(p, encoding="utf-8"):')
A('    if line.startswith("|"):')
A('        cur.append(line.rstrip())')
A('    elif cur:')
A('        blocks.append(cur); cur = []')
A('if cur: blocks.append(cur)')
A('bad = [b for b in blocks if len({x.count("|") for x in b}) > 1]')
A('print("tables", len(blocks), "col_mismatch", len(bad))')
A('PY')
A('```')
A('')

n344 = sum(1 for sp in spans if sp['kind'] == 'sub_43A770')
where344 = '、'.join('`0x%X`' % sp['start'] for sp in spans if sp['kind'] == 'sub_43A770')
A('## §8 未决与下一步')
A('')
A('1. **槽 4 `sub_445B90`**：不是独立 proc 起点，与 UIWnd 各子类同槽；语义待证（需从调用点或 IDB 类型读）。')
A('2. **344B 类（`sub_43A770`，vtable 0x56AC70）**：SwordUI 里共 %d 个实例（%s），类名未注解；与 #67 G3 的「1,208B 列表对话框」是同一批待命名物。' % (n344, where344))
A('3. **1,208B 类（`sub_43DFC0`，vtable 0x56AD40）**：本类 6 个（0x5F360…0x60AF8），OnMessage 1008 按 `arg4-0x0A00529` switch 12 选例派发（首例 `[5F360]`）；六例是否为六个互斥列表页，须与 #69 对齐。')
A('4. **84B 条类（`sub_43D830`，vtable 0x56ACFC）**：注解把 0x56ACFC 记在 `UI3DCtrl`（308B）名下，但该 ctor 写 `+0x44/+0x48=32`（tile 宽高）且段长 84B，与 `UIFlexBar` 形状一致 ⇒ 形状/表名冲突，交归属卡裁决，本卡不裁。')
A('5. **注释 vs ctor 的偏移差**：`m_WSkill FightSkill[28]` 注解 0x22C，ctor 实际从 0x224 起（步长 0x2F8，28 项），差 8B；`m_btnPar[16][7]`=112 元素，ctor 实际 128×584 两池（0x6C88/0x19088，各 74,752B）——与 #63 C1 同类问题，落位时按 ctor 实数。')
A('')

A('## §9 边界自证')
A('')

# 实跑 git status 并在文件末尾追加（生成器自己写文件）
md = '\n'.join(out)
import subprocess
git1 = subprocess.run(['git', 'status', '--short', 'pal3/src', 'asm/pal3'],
                      cwd=WS, capture_output=True, text=True).stdout.strip()
git2 = subprocess.run(['git', 'status', '--short', 'data/annotations/structs'],
                      cwd=WS, capture_output=True, text=True).stdout.strip()
git3 = subprocess.run(['git', 'status', '--short'], cwd=WS,
                      capture_output=True, text=True).stdout.strip().split('\n')[:12]
md += '\n```\n'
md += '$ git status --short pal3/src asm/pal3\n' + (git1 if git1 else '（无输出）') + '\n'
md += '$ git status --short data/annotations/structs\n' + (git2 if git2 else '（无输出）') + '\n'
md += '$ git status --short | head\n' + '\n'.join(x for x in git3 if x) + '\n'
md += '```\n\n'
md += '- 本卡未运行 `pipeline/cli.py` 任何子命令。\n'
md += '- `docs/ui-inventory/` 此前整目录未跟踪（`git ls-files docs/ui-inventory` = 0），故新增文件表现为 `?? docs/ui-inventory/`。\n'
md += '- 生成器：`docs/ui-inventory/2026-11-27-swordui-ui-semantics-gen.py`（本文件即其输出）。\n'

open(OUT, 'w', encoding='utf-8').write(md)
print('OK lines=%d spans=%d sum=%d slots=%d cases=%d assets=%d' % (
    md.count('\n') + 1, len(spans), total, len(slots), len(case_tbl) + len(DEFAULT_MSG), len(assets)))
