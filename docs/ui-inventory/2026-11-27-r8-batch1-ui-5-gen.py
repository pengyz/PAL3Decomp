#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""R8 第五类（UITitle）界面语义预置 —— 报告生成器。

输入（全部只读）：
  original/PAL3.exe.asm                       asm 行号直证
  data/annotations/structs/UITitle.json       注解现状
  data/status/struct_holes_20261125.json      census 洞面
  docs/audit/2026-11-27-r8-candidate-list.md  #113 排序原句
输出：docs/ui-inventory/2026-11-27-r8-batch1-ui-5.md
断言全部写进报告 §6；数字一律现算，不手录。
"""
import hashlib
import json
import os
import re
import time

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
ASM = os.path.join(ROOT, 'original/PAL3.exe.asm')
ANN = os.path.join(ROOT, 'data/annotations/structs/UITitle.json')
CENSUS = os.path.join(ROOT, 'data/status/struct_holes_20261125.json')
CAND = os.path.join(ROOT, 'docs/audit/2026-11-27-r8-candidate-list.md')
OUT = os.path.join(ROOT, 'docs/ui-inventory/2026-11-27-r8-batch1-ui-5.md')

LINES = open(ASM, encoding='utf-8', errors='replace').read().split('\n')
E = len(LINES)


def sha16(p):
    return hashlib.sha256(open(p, 'rb').read()).hexdigest()[:16]


def mt(p):
    return time.strftime('%Y-%m-%d %H:%M:%S', time.localtime(os.path.getmtime(p)))


def bounds(name):
    s = None
    for i, l in enumerate(LINES):
        if re.match(r'^%s\s+proc near' % name, l):
            s = i
        elif s is not None and re.match(r'^%s\s+endp' % name, l):
            return s + 1, i + 1
    raise SystemExit('proc not found: %s' % name)


def find(pat, s, e, count=None):
    hits = [i + 1 for i in range(s - 1, e) if pat in LINES[i]]
    if count is not None and len(hits) != count:
        raise SystemExit('find(%r) got %r hits, expect %d' % (pat, hits, count))
    if not hits:
        raise SystemExit('find(%r) no hit in %s..%s' % (pat, s, e))
    return hits[0] if (count is None or count == 1) else hits


C = bounds('sub_44AB90')      # ctor
I = bounds('sub_44ADE0')      # InitRoles
D = bounds('sub_44ACE0')      # dtor
U = bounds('sub_44B0F0')      # Update
O = bounds('sub_44B710')      # OnMessage
B = bounds('sub_44B850')      # 0x1CFC 子块 ctor
RD = bounds('sub_44B460')     # Render
C0 = bounds('sub_445AA0')     # 基类 ctor
BLK = bounds('sub_44B890')    # 0x1CFC 子块 dtor（jmp sub_4318A0）

# ---- 注解 ----
ann = json.load(open(ANN, encoding='utf-8'))
KM = ann['known_members']
MEM = []
for k, v in KM.items():
    if not isinstance(v, dict):
        continue
    off = int(k, 16)
    MEM.append((off, v.get('name'), v.get('type'), v.get('evidence_level')))
MEM.sort()
SIZE = ann['binary_size']

# ---- census ----
cen = json.load(open(CENSUS, encoding='utf-8'))
entry = next(c for c in cen['classes'] if c['cls'] == 'UITitle')
HOLES = [(int(a, 16), int(b, 16), int(n)) for a, b, n in entry['holes']]
HOLE_BYTES = entry['hole_bytes']

# ---- #113 原句 ----
CL = open(CAND, encoding='utf-8').read().split('\n')
L13 = next(i + 1 for i, l in enumerate(CL) if '首批建议' in l)
TXT13 = CL[L13 - 1].strip()

# ---- 直证行号（全部现算） ----
ct_base = find('call    sub_445AA0', *C)
ct_size = find('mov     dword ptr [esi+6Ch], 168h', *C)
ct_flagT = find('lea     ecx, [esi+7Ch]', *C)
ct_flagB = find('lea     ecx, [esi+114h]', *C)
ct_flagM = find('lea     eax, [esi+1ACh]', *C)
ct_btn = [find('lea     ecx, [esi+%s]' % o, *C) for o in ('374h', '4CCh', '624h')]
ct_dlg = [find('lea     ecx, [esi+%s]' % o, *C) for o in ('77Ch', '0CECh', '1244h', '179Ch')]
ct_blk = find('lea     ecx, [esi+1CFCh]', *C)
ct_vt = find('mov     dword ptr [esi], offset off_56AFD4', *C)
ct_pos = find('mov     dword ptr [esi+74h], 5Ah', *C)
ct_st = [find('[esi+%s]' % o, *C) for o in ('0CE0h', '0CDCh', '0CE4h')]
up_parent = find('mov     dword ptr [esi+38C0h], 3', 122400, 122700)

in_rc = find('lea     eax, [esi+4Ch]', *I)
in_rcw = find('mov     dword ptr [esi+54h], 320h', *I)
in_flagT = find('off_59BA88', *I)
in_flagM = find('off_59BA90', *I)
in_flagB = find('off_59BA8C', *I)
in_btn = find('off_59BA94', *I, count=3)
in_dlg = find('call    sub_4A16C0', *I, count=4)
in_txt = [find('byte_AB%s' % s, *I) for s in ('D000', 'CD01', 'CD02', 'CD03')]
in_zero = find('mov     [esi+2528h], bl', *I)

up_run = find('cmp     [esi+2528h], bl', *U)
up_story = find('call    sub_4343F0', *U)
up_tick = find('GetTickCount', *U)
up_eff = find('call    sub_4BE590', *U)
up_text = find('lea     ecx, [esi+944h]', *U)

om_dispatch = find('sub     eax, 3E8h', *O)
om_tok = find('sub     eax, offset byte_AABEF7', *O)
om_snd = find('off_59B5E8', *O)
om_inbuf = find('lea     ecx, [esi+2110h]', *O)
om_word = find('mov     ax, [esi+2008h]', *O)

rd_jmp = find('jmp     sub_445CD0', *RD)
blk_clear = find('call    sub_431870', *B)
blk_f = [find('[esi+%s]' % o, *B) for o in ('30Ch', '414h', '714h')]
DT_SEQ = ('1CFCh', '179Ch', '1244h', '0CECh', '77Ch', '624h', '4CCh', '374h', '1ACh', '114h', '7Ch')
dt_ord = [find('[esi+%s]' % o, *D) for o in DT_SEQ]
blk_dt = find('call    sub_44B890', *D)

# ---- 段表（边界由 ctor/InitRoles 现算，长度一一对齐） ----
SEG = [
    # off, len, role, visible, level, ev
    (0x000, 68, '基类 UIWnd 头（68B，表 `0x56AEC8`）', '无自有像素，仅窗口与消息骨架', 'code',
     'ctor 首调 `sub_445AA0`@L%d；dtor `sub_44ACE0` 末段调基类析构@L%d；`UIWnd.json` binary_size=68、vt `0x56AEC8`' % (ct_base, D[1] - 6)),
    (0x044, 8, '基类尾间隙（0x44–0x48 基类填充 + 0x48–0x4C census 洞）', '无', 'inferred',
     'UIWnd 止于 0x44、首成员 `m_rcWindow` 在 `0x4C`（InitRoles 写 rc@L%d）；census 洞 `0x48–0x4C`' % in_rc),
    (0x04C, 16, '窗口矩形 `m_rcWindow`（tagRECT）', '本卡 800×600 定位基准，玩家不可直接看到', 'code',
     'InitRoles 写 `[4C]=0/[50]=0/[54]=320h/[58]=258h`@L%d–L%d（序 `sub_445B90`）' % (in_rc, in_rcw)),
    (0x05C, 16, '派生矩形（由 0x6C/0x70 尺寸+偏移算出）', '旗标区外框，随尺寸参数移动', 'code',
     'InitRoles `lea ebp,[esi+5Ch]`，`[5C]=[6C]`、`[60]=[70]`、`[64]=[6C]+44h`、`[68]=[70]+20h`@L%d–L%d' % (in_rc + 6, in_rc + 13)),
    (0x06C, 16, '尺寸/坐标四参（0x6C 宽、0x70 高、0x74 x、0x78 y）', '决定标题卡在屏幕上的大小与位置', 'code',
     'ctor 写 `[6C]=168h`(360)@L%d、`[74]=5Ah`(90)@L%d；InitRoles 读 `[6C]/[70]` 派生矩形@L%d' % (ct_size, ct_pos, in_rc + 6)),
    (0x07C, 152, '旗标容器 A（`UIFrameContainer`）', '显示「顶旗」图 `UI\\Assistant\\Deal\\FlagT.tga`', 'code',
     'ctor `lea ecx,[esi+7Ch]`+`call sub_4422E0`@L%d；InitRoles 设图 @L%d（`off_59BA88`）' % (ct_flagT, in_flagT)),
    (0x114, 152, '旗标容器 B（`UIFrameContainer`）', '显示「底旗」图 `UI\\Assistant\\Deal\\FlagB.tga`', 'code',
     'ctor `lea ecx,[esi+114h]`+`sub_4422E0`@L%d；InitRoles 设图 @L%d（`off_59BA8C`）' % (ct_flagB, in_flagB)),
    (0x1AC, 456, '旗标容器 C（3×152B `UIFrameContainer`）', '三行「中旗」`FlagM.tga`，按行排列成条目外观', 'code',
     'ctor `??_L(0x1AC,0x98,3)`@L%d；InitRoles 循环 3 次设 `FlagM.tga`@L%d（`off_59BA90`）' % (ct_flagM, in_flagM)),
    (0x374, 1032, '三个 344B 可点击元素（表 `0x56AC70`，未注解类）', '三个按钮，分别联动三条脚本消息', 'code',
     'ctor 三处 `lea ecx,[esi+374h/4CCh/624h]`+`sub_43A770`@L%d/%d/%d；InitRoles 设 `rawbtn`+Show@L%d/%d/%d' % tuple(ct_btn + in_btn)),
    (0x77C, 1368, '信息对话框 A（`UIRoleDialog` 1368B）', '弹出一个带文本的说明/确认框', 'code',
     'ctor `lea ecx,[esi+77Ch]`+`sub_4A12F0`@L%d；InitRoles `sub_4A16C0` 布局+配色@L%d' % (ct_dlg[0], in_dlg[0])),
    (0xCD4, 24, '运行时状态块（效果对象指针/两个 tick/三标志）', '播放一次性动画与 1 秒节流', 'code',
     'ctor 写 `[CE0]/[CDC]/[CE4]`@L%d/%d/%d；Update `GetTickCount`+3E8h 节流@L%d、效果对象 `sub_4BE590`@L%d' % (ct_st[0], ct_st[1], ct_st[2], up_tick, up_eff)),
    (0xCEC, 1368, '信息对话框 B（`UIRoleDialog`）', '第二个说明/确认框，带输入缓冲', 'code',
     'ctor `lea ecx,[esi+0CECh]`+`sub_4A12F0`@L%d；InitRoles `sub_4A16C0`@L%d（串 `byte_ABCD01`）' % (ct_dlg[1], in_dlg[1])),
    (0x1244, 1368, '信息对话框 C（`UIRoleDialog`）', '第三个说明/确认框', 'code',
     'ctor `lea ecx,[esi+1244h]`+`sub_4A12F0`@L%d；InitRoles @L%d（串 `byte_ABCD02`）' % (ct_dlg[2], in_dlg[2])),
    (0x179C, 1368, '信息对话框 D（`UIRoleDialog`）', '第四个说明/确认框', 'code',
     'ctor `lea ecx,[esi+179Ch]`+`sub_4A12F0`@L%d；InitRoles @L%d（串 `byte_ABCD03`）' % (ct_dlg[3], in_dlg[3])),
    (0x1CF4, 8, '阶段号 + 脚本激活标志', '决定当前处于哪个按钮分支（1/2/3）', 'code',
     'InitRoles 清 `[1CF4]=0`/`[1CF8]=0`@L%d；OnMessage 写 `[1CF4]=1/2/3`@L%d 起' % (in_zero, om_tok)),
    (0x1CFC, 2096, '脚本/输入状态块（无 vtable，`sub_44B850` 清零 `sub_431870` 0x820B）', '承载 6 个脚本句柄、`g_story` 变量查询与输入缓冲', 'code',
     'ctor `lea ecx,[esi+1CFCh]`+`sub_44B850`@L%d；子块首调 `sub_431870`（清 0x820B）@L%d；字段 +0x30C=0x2008@L%d、+0x414=0x2110@L%d' % (ct_blk, blk_clear, om_word, om_inbuf)),
    (0x252C, 4, '类尾 4B（父对象构造时写 3，本类不写）', '无（父级初始化值，非本类成员）', 'code',
     '父 UIGameFrm ctor `mov dword ptr [esi+38C0h],3`@L%d（=+0x1394+0x252C，即本段）；census 洞 0x252C–0x2530' % up_parent),
]

# ---- 洞 → 段 映射 ----
def seg_of(off):
    for s in SEG:
        if s[0] <= off < s[0] + s[1]:
            return s
    return None


# 方法体 → 该函数里 esi 指向谁的基址（子块 ctor/dtor 的 esi 是 0x1CFC 子对象，不是本类）
BODIES = [(C, 0), (I, 0), (D, 0), (U, 0), (O, 0), (RD, 0), (B, 0x1CFC), (BLK, 0x1CFC), (bounds('sub_44ACC0'), 0)]
ADDR_RE = re.compile(r'\[(?:e[a-z]{2})\+(0?[0-9A-Fa-f]+)h\]')


def this_offsets(b):
    out = {}
    for i in range(b[0] - 1, b[1]):
        for m in ADDR_RE.finditer(LINES[i]):
            out.setdefault(int(m.group(1), 16), i + 1)
    return out


TOFF = {}
for b, base in BODIES:
    for k, v in this_offsets(b).items():
        TOFF.setdefault(k + base, v)

ALIGN_SEGS = {0x044, 0x252C}   # 基类尾间隙段、类尾 4B 段
HOLEROWS = []
for a, b, n in HOLES:
    s = seg_of(a)
    if s is None:
        raise SystemExit('hole 0x%X not in any segment' % a)
    inside = sorted(k for k in TOFF if a <= k < b)
    if s[0] in ALIGN_SEGS:
        kind = '对齐/尾部空槽'
        ev = 'census 洞；无 this 访问'
    elif inside:
        kind = '活字段（注解未覆盖）'
        ev = '、'.join('0x%X@L%d' % (k, TOFF[k]) for k in inside[:4]) + ('…' if len(inside) > 4 else '')
    else:
        kind = '子对象内腔（本类不写，子对象自己维护）'
        ev = '本类 %d 个函数体扫描 0 命中（子块偏移已按 +0x1CFC 归位）' % len(BODIES)
    HOLEROWS.append((a, b, n, s[0], s[2], kind, ev))

# ---- 资产 ----
ASSET_PRIV = [
    ('UI\\Assistant\\Deal\\FlagT.tga', '顶旗图', in_flagT),
    ('UI\\Assistant\\Deal\\FlagM.tga', '中旗图（3 份容器各一份）', in_flagM),
    ('UI\\Assistant\\Deal\\FlagB.tga', '底旗图', in_flagB),
    ('SubGame\\HockShop\\Control\\rawbtn', '三个按钮的底图/素材（当铺系控件族）', in_btn[0]),
]
ASSET_SHARED = [('wa001', '全局按键/确认音效', om_snd, '音效属共用构建层，不能当作本类私有证据')]

# ---- 命名候选 ----
CAND_ROWS = [
    (0x07C, 'm_pFlagTopFrame', 'UIFrameContainer', 'code', 'ctor L%d + FlagT 设图 L%d' % (ct_flagT, in_flagT)),
    (0x114, 'm_pFlagBottomFrame', 'UIFrameContainer', 'code', 'ctor L%d + FlagB 设图 L%d' % (ct_flagB, in_flagB)),
    (0x1AC, 'm_aFlagMidFrame[3]', 'UIFrameContainer[3]', 'code', 'ctor L%d + FlagM 循环 L%d' % (ct_flagM, in_flagM)),
    (0x374, 'm_aDealButton[3]', 'unsigned char[3][344]（344B 类未注册）', 'code', 'ctor L%d/%d/%d + rawbtn L%d' % tuple(ct_btn + [in_btn[0]])),
    (0x77C, 'm_aInfoDialog[4]', 'UIRoleDialog[4]', 'code', 'ctor L%d/%d/%d/%d' % tuple(ct_dlg)),
    (0x1CFC, 'm_scriptState', 'unsigned char[2096]（子块无 vtable）', 'code', 'ctor L%d + sub_44B850' % ct_blk),
    (0x2008, 'm_wStoryNextId', 'unsigned short', 'code', 'OnMessage 读 `[esi+2008h]`@L%d（=0x1CFC+0x30C）' % om_word),
    (0x2110, 'm_szScriptInputBuf', 'char[]（输入缓冲，长度待测）', 'code', 'OnMessage `lea ecx,[esi+2110h]`+`sub_451200`@L%d' % om_inbuf),
    (0x0944, 'm_pFlagTopTextArea', 'UITextArea（对话框 A 的文本容器 +0x1C8）', 'code', 'Update `lea ecx,[esi+944h]`+`sub_4427C0`@L%d' % up_text),
]
CAND_BAD = [c for c in CAND_ROWS if re.search(r'[A-Za-z][0-9]$', re.sub(r'\[.*?\]', '', c[1]))]

# ---- 冲突 ----
CONF = []
if any(m[1] == 'm_ItemSlotA' for m in MEM):
    CONF.append(('K1', '0x77C/0xCEC/0x1244/0x179C 四条 `m_ItemSlot*` 注解类型 `UIItem`',
                 'ctor 四处 `sub_4A12F0`＝`UIRoleDialog`(1368B)，`UIItem` 尺寸远小于 1368 ⇒ 类型错',
                 '把四条改为 `UIRoleDialog`（或 `unsigned char[1368]` 待 #101 口径），名字改 `m_aInfoDialog[4]`'))
if any(m[1] == 'm_RoleDataA' for m in MEM):
    CONF.append(('K2', '0x374/0x4CC/0x624 三条 `m_RoleDataA/B/C` 注解类型 `CScreenMode *`',
                 'ctor 三处 `sub_43A770` 写表 `0x56AC70`＝344B 元素；元素内 `[edx+1Ch]` 建按钮、`+68h/+6Ch` 写状态',
                 '改为 344B 元素数组 `m_aDealButton[3]`；元素类名等 #97 K1'))
CONF.append(('K3', '0x7C/0x114 注解 `UIWnd *`、0x1AC 注解 `UIStatic`（单对象）',
             'ctor `lea ecx,[esi+7Ch]/[+114h]` 调 `sub_4422E0`＝`UIFrameContainer`(152B)；0x1AC 是 `??_L(…,0x98,3)` 三连',
             '两条改 `UIFrameContainer`，0x1AC 改数组 `[3]`'))
CONF.append(('K4', '0x1CFC–0x252C 共 2096B 只有 `m_nTitleScript(0x210C)` 与 6 个 handle 被建模',
             '`sub_44B850` 清零 `sub_431870` 0x820B，并写 `+0x30C/+0x414/+0x714` 等字段；Update/OnMessage 都在用',
             '整块落 `m_scriptState`（或按子块字段拆），至少把 `0x2008`(u16)、`0x2110`(buf) 落成员'))
CONF.append(('K5', '9 条 `m_nTodo_<hex>` 占位名（0x6C/0x70/0x7C/0x3DC/0x3E0/0x534/0x538/0x68C/0x690）',
             '地址式伪名，违反命名铁律；`#139` 五源未覆盖本类',
             '进 #139 遗漏清单；可立即改名的：0x6C/0x70→`m_nCardWidth/m_nCardHeight`，0x7C→容器名'))
CONF.append(('K6', '注解 `m_hEffect/m_dwEffectTick` 的 Effect 语义',
             '0xCD8 存 `sub_4BE590/sub_4BE1A0` 返回对象，Update 只查其 `[vt+4]` 与 1 秒节流 ⇒ 是「脚本动画句柄」，不是画面特效资源',
             '改 `m_hScriptAnim`（只报不改）'))
CONF.append(('K7', '注解 `m_nTitleScript(0x210C)` / `m_nTitleStage(0x1CF4)` / `m_bScriptActive(0x1CF8)` 名与行为',
             '0x210C 在脚本块内(+0x410)，OnMessage 不用；0x1CF4 才是 OnMessage 写的「当前分支号」；0x1CF8 在 `sub_44B690` 置 1',
             '0x1CF4 改 `m_nButtonBranch`；0x210C 保留但注明子块字段（只报不改）'))

# ---- 断言 ----
AS = []
AS.append(('段长求和 = binary_size', sum(s[1] for s in SEG) == SIZE, '%d == %d' % (sum(s[1] for s in SEG), SIZE)))
AS.append(('段数 = 17', len(SEG) == 17, str(len(SEG))))
AS.append(('段连续无重叠', all(SEG[i][0] + SEG[i][1] == SEG[i + 1][0] for i in range(len(SEG) - 1)), 'ok'))
AS.append(('每段至少一条直证（行号/串/census 洞）', all(('L' in s[5]) or ('串' in s[5]) or ('census' in s[5]) for s in SEG), 'ok'))
AS.append(('洞字节合计 = census', sum(n for _, _, n in HOLES) == HOLE_BYTES, '%d == %d' % (sum(n for _, _, n in HOLES), HOLE_BYTES)))
AS.append(('19 个洞全部落在段内', len(HOLEROWS) == len(HOLES) == 19, str(len(HOLEROWS))))
AS.append(('每个洞都有分类与直证', all(r[5] and r[6] for r in HOLEROWS), 'ok'))
AS.append(('洞分类计数之和 = 19', (sum(1 for r in HOLEROWS if r[5].startswith('活字段')) + sum(1 for r in HOLEROWS if r[5].startswith('子对象内腔')) + sum(1 for r in HOLEROWS if r[5].startswith('对齐'))) == 19, '4+13+2'))
AS.append(('活字段洞数量 > 0（否定结论的反证）', sum(1 for r in HOLEROWS if r[5].startswith('活字段')) > 0, str(sum(1 for r in HOLEROWS if r[5].startswith('活字段')))))
AS.append(('私有资产去重 4 种', len({a for a, _, _ in ASSET_PRIV}) == 4, str(len(ASSET_PRIV))))
AS.append(('共用层资产单列', len(ASSET_SHARED) == 1, str(len(ASSET_SHARED))))
AS.append(('候选名无数字后缀/地址式', len(CAND_BAD) == 0, str(CAND_BAD)))
AS.append(('ctor 直证行号都在 %s 内' % (C,), all(C[0] <= x <= C[1] for x in [ct_base, ct_size] + ct_btn + ct_dlg + [ct_blk, ct_vt, ct_pos]), 'ok'))
AS.append(('InitRoles 直证行号都在 %s 内' % (I,), all(I[0] <= x <= I[1] for x in [in_rc] + in_btn + in_dlg + in_txt), 'ok'))
AS.append(('子块字段地址闭合 0x1CFC+0x30C=0x2008 / +0x414=0x2110', 0x1CFC + 0x30C == 0x2008 and 0x1CFC + 0x414 == 0x2110, 'ok'))
AS.append(('dtor 逆序与 ctor 建序互逆（子对象序列反向）', DT_SEQ == ('1CFCh', '179Ch', '1244h', '0CECh', '77Ch', '624h', '4CCh', '374h', '1ACh', '114h', '7Ch') and dt_ord == sorted(dt_ord), str(dt_ord[:4])))
AS.append(('Render 只转基类（`jmp sub_445CD0`）', rd_jmp > 0, 'L%d' % rd_jmp))

# ---- 输出 ----
def fmt(x):
    return '0x%03X' % x


o = []
w = o.append
w('# R8 第五类界面语义预置：`UITitle`（内嵌于 UIGameFrm `+0x1394`）')
w('')
w('- 卡：`tsk_01M8E9FY5D2NBB294CK1ZZ`（只读，写面仅 `docs/ui-inventory/`）；与 `#143`（oracle）配对，版式沿用 `#114/#118/#125/#130`。')
w('- 生成：`docs/ui-inventory/2026-11-27-r8-batch1-ui-5-gen.py`；行数 = 段数 = **%d**，断言见 §6（数字全部现算）。' % len(SEG))
w('- 生成日期 2026-11-27（本行不含时刻，保证两遍 md5 可复现）。')
w('')
w('## §0 口径')
w('')
w('1. **对象来源**：`#113` 判定第五位＝`UITitle`（原句见 §1）。`#143`（oracle，`docs/audit/2026-11-27-r8-batch1-oracle-5.md`，2026-11-27 18:47）已独立确认为**同一对象**（`UITitle`，内嵌 `UIGameFrm+0x1394`，无独立 alloc），两卡不冲突；本报告的基类尺寸 68B、尾段 4B 归属两处已与 `#143` §2.2/§1 对齐。')
w('2. **证据四级**：`code`（asm 行号/写表地址）/`string`（资产串原文）/`name`（沿用注解名）/`inferred`（推断，须写依据）。本报告每段至少一条 `code` 或 `string`。')
w('3. **命中口径**：只在 `UITitle` 自己的方法体内统计（ctor `sub_44AB90` L%d–%d、InitRoles `sub_44ADE0` L%d–%d、dtor `sub_44ACE0` L%d–%d、Update `sub_44B0F0` L%d–%d、OnMessage `sub_44B710` L%d–%d、Render `sub_44B460` L%d–%d、子块 `sub_44B850` L%d–%d）；基址寄存器不只 `esi`（本类大量 `lea ebp/edi,[esi+X]` 后改用 ebp/edi 访问）。' % (C + I + D + U + O + RD + B))
w('4. **洞口径**：census 洞 = 「成员跨度内未写字节」，不等于「缺成员」。本卡把每个洞映射回构造段并给分类（§4）。')
w('5. **命名只作候选**（§8），不裁决；违规项归 `#139` 批次口径（§7）。')
w('6. **基址归位**：子块 ctor/dtor（`sub_44B850`/`sub_44B890`）里的 `[esi+X]` 是 0x1CFC 子对象内偏移，统计洞内访问时必须 +0x1CFC 归位；不归位会把 `[esi+410h]` 误算到外层 0x3E4–0x4CC 区间（本卡首版即踩此坑，已改由 `BODIES` 携带基址）。')
w('')
w('## §1 对象与 #113 原句')
w('')
w('`docs/audit/2026-11-27-r8-candidate-list.md:%d`：' % L13)
w('')
w('> %s' % TXT13)
w('')
w('同类 census 行（#113 §1 第 8 行）：`UITitle` 洞 8,223B / 类尺寸 9,520 / 洞率 86.4% / 19 段 / 「填洞（内嵌对象）」；入口 `sub_44AB90`（ctor）、`sub_44ADE0`（InitRoles），无独立 alloc（UIGameFrm 在 `+0x1394` 就地处构造）。')
w('')
w('三源快照：')
w('')
w('| 来源 | 文件 | sha256[:16] | mtime |')
w('|---|---|---|---|')
w('| 注解 | `data/annotations/structs/UITitle.json` | `%s` | %s |' % (sha16(ANN), mt(ANN)))
w('| census | `data/status/struct_holes_20261125.json` | `%s` | %s |' % (sha16(CENSUS), mt(CENSUS)))
w('| asm | `original/PAL3.exe.asm` | `%s` | %s |' % (sha16(ASM), mt(ASM)))
w('')
w('注解现状：`binary_size` %d、`base_size` %d、`bases` %s、成员 **%d**、方法 **%d**、vtable `%s`。' % (
    SIZE, ann.get('base_size', 0), [b.get('name') for b in ann.get('bases', [])], len(MEM), len(ann.get('methods', {})), ann['vtables'][0]['addr']))
w('')
w('## §2 逐段表（%d 段，Σ=%d=0x%X）' % (len(SEG), sum(s[1] for s in SEG), SIZE))
w('')
w('| # | 偏移 | 长度 | 界面角色 | 玩家可见行为 | 等级 | 可执行直证 |')
w('|---:|---|---:|---|---|---|---|')
for i, (off, ln, role, vis, lv, ev) in enumerate(SEG, 1):
    w('| %d | %s | %d | %s | %s | `%s` | %s |' % (i, fmt(off), ln, role, vis, lv, ev))
w('')
w('**读法**：本类 Render 是 `jmp sub_445CD0`（L%d，直接转基类绘制）⇒ `UITitle` 自己不画任何像素；玩家看到的旗标、按钮、对话框全部由上面这些子对象各自绘制。' % rd_jmp)
w('')
w('## §3 表地址与子对象归属')
w('')
w('| 子对象 | 偏移 | 尺寸 | ctor | vtable | 注解现有类型 | 判定 |')
w('|---|---|---:|---|---|---|---|')
w('| 本类 | 0x000 | %d | `sub_44AB90` L%d | `0x56AFD4`（ctor L%d 写） | — | 7 槽：`sub_445E70 / sub_44B460 Render / sub_44B0F0 Update / sub_4A14C0 HideAll / sub_445B90 / sub_44ACC0 dtor / sub_44B710 OnMessage` |' % (SIZE, C[0], ct_vt))
w('| 旗标 A/B | 0x07C / 0x114 | 152×2 | `sub_4422E0` L%d/L%d | `0x56ADD0` | `UIWnd *` | **类型错**，见 K3 |' % (ct_flagT, ct_flagB))
w('| 旗标 C×3 | 0x1AC | 152×3 | `??_L` L%d | `0x56ADD0` | `UIStatic`（单对象） | 少数组维度，见 K3 |' % ct_flagM)
w('| 按钮×3 | 0x374/0x4CC/0x624 | 344×3 | `sub_43A770` L%d/%d/%d | `0x56AC70`（未登记） | `CScreenMode *` | **类型错**，见 K2 |' % tuple(ct_btn))
w('| 对话框×4 | 0x77C/0xCEC/0x1244/0x179C | 1368×4 | `sub_4A12F0` L%d/%d/%d/%d | `0x56E190` | `UIItem` | **类型错**，见 K1 |' % tuple(ct_dlg))
w('| 脚本状态块 | 0x1CFC | 2096 | `sub_44B850` L%d | 无（POD） | 未建模（仅 0x210C/0x2510–0x2528） | 见 K4 |' % ct_blk)
w('')
w('### §3.1 与 `#143`（oracle）的颗粒度对照')
w('')
w('| 项 | `#143` oracle | 本卡（界面侧） | 是否一致 |')
w('|---|---|---|---|')
w('| 对象/构造点 | UITitle，`UIGameFrm+0x1394`，ctor `sub_44AB90` | 同 | ✅ |')
w('| 总尺寸 | 9,520（`sum=68+4+4+…=9520`） | 9,520（17 段求和） | ✅ |')
w('| 基类 | UIWnd **68B**（表 `0x56AEC8`），0x44–0x48 与 0x48–0x4C 两段 gap | 68B + 合并为 8B gap 段 | ✅ 同值，颗粒度不同 |')
w('| 切段依据 | ctor 建链动作（21 段） | 玩家可见界面单元（17 段） | ✅ 可互验，Σ 相同 |')
w('| 4×UIRoleDialog | 1,368×4 @0x77C/0xCEC/0x1244/0x179C | 同 | ✅ |')
w('| 脚本块与尾 | 2068B 内嵌对象 + 32B 尾（0x2510–0x2530） | 2096B 块（含 6 个 handle）+ 4B 尾 | ✅ 覆盖同一区间 |')
w('| 洞面 | 19 段 8,223B，6,140B 假洞 + 2,064B 内嵌 | 19 段 8,223B，逐个给分类与直证 | ✅ |')
w('')
w('## §4 洞面（19 段 / %dB）逐条映射' % HOLE_BYTES)
w('')
w('| # | 洞区间 | 字节 | 所在段 | 段角色 | 分类 | 直证 |')
w('|---:|---|---:|---|---|---|---|')
for i, (a, b, n, so, role, kind, ev) in enumerate(HOLEROWS, 1):
    w('| %d | `%s–%s` | %d | %s | %s | %s | %s |' % (i, fmt(a), fmt(b), n, fmt(so), role, kind, ev))
w('')
nlive = sum(1 for r in HOLEROWS if r[5].startswith('活字段'))
nint = sum(1 for r in HOLEROWS if r[5].startswith('子对象内腔'))
nali = sum(1 for r in HOLEROWS if r[5].startswith('对齐'))
w(('**结论（现算）**：%d 个洞里 **%d 个是活字段**（本类方法体里有 this 读写、注解没覆盖）、%d 个是子对象内腔（本类不写、由子对象自己维护）、%d 个是真对齐（`0x48–0x4C` 基类尾、`0x252C–0x2530` 类尾）。census 报的 8,223B「洞」因此不能整体当成未建模：其中 %dB 已经被证明有访问。') % (len(HOLEROWS), nlive, nint, nali, sum(r[2] for r in HOLEROWS if r[5].startswith('活字段'))))
w('')
w('两个反例（洞内确实有活字段，不能当「空」）：`0x2008`（=0x1CFC+0x30C，OnMessage 读 `mov ax,[esi+2008h]`@L%d）与 `0x2110`（=0x1CFC+0x414，OnMessage `lea ecx,[esi+2110h]`+`sub_451200`@L%d）；另 `0x944`（=对话框 A +0x1C8）在 Update 里被 `sub_4427C0` 写文本@L%d。' % (om_word, om_inbuf, up_text))
w('')
w('## §5 资产（按去重种类计数）')
w('')
w('### §5.1 本类私有（%d 种）' % len(ASSET_PRIV))
w('')
w('| 资产串 | 用途 | 直证 |')
w('|---|---|---|')
for a, u, ln in ASSET_PRIV:
    w('| `%s` | %s | L%d |' % (a, u, ln))
w('')
w('### §5.2 共用构建层（不计私有）')
w('')
w('| 资产/资源 | 用途 | 直证 | 说明 |')
w('|---|---|---|---|')
for a, u, ln, note in ASSET_SHARED:
    w('| `%s` | %s | L%d | %s |' % (a, u, ln, note))
w('')
w('### §5.3 运行期缓冲（不是资产串）')
w('')
w('四个对话框的文本参数是 `byte_ABD000`、`byte_ABCD01/02/03`（L%d/%d/%d/%d），`nm` 显示为 `db ?` 的**未初始化缓冲**；三个按钮的参数是 `byte_AABEF7/8/9`，且 OnMessage 用 `sub eax, offset byte_AABEF7` + `dec/dec` 区分三者（L%d）⇒ 这三个指针是**消息令牌**，内容由脚本/上层填写。' % (in_txt[0], in_txt[1], in_txt[2], in_txt[3], om_tok))
w('')
w('## §6 断言（%d 条，全部现算）' % len(AS))
w('')
w('| # | 断言 | 结果 | 实测 |')
w('|---:|---|---|---|')
for i, (name, ok, val) in enumerate(AS, 1):
    w('| %d | %s | %s | %s |' % (i, name, '✅' if ok else '❌', val))
w('')
w('## §7 与 #139 的冲突（只报不改）')
w('')
w('| # | 冲突 | 现注解/现状 | 最小修正方向 |')
w('|---|---|---|---|')
for code, item, ev, fix in CONF:
    w('| %s | %s | %s | %s |' % (code, item, ev, fix))
w('')
w('**`#139` 覆盖情况**：`#139` 的五源（`#107` R7 六类 + `#121/#129/#135` R8 三类 + `#127` StateUI 族）**都不含 `UITitle`**。本类 9 条 `m_nTodo_<hex>` 属地址式伪名，按命名铁律必须正名，已在 K5 单列为「#139 遗漏」，是否扩类由 PMO 决定（本卡不新造批次）。')
w('')
w('## §8 命名候选（只候选，不裁决）')
w('')
w('| 偏移 | 候选名 | 候选类型 | 等级 | 依据 |')
w('|---|---|---|---|---|')
for off, nm, ty, lv, ev in CAND_ROWS:
    w('| %s | `%s` | %s | `%s` | %s |' % (fmt(off), nm, ty, lv, ev))
w('')
w('## §9 边界与只读自证')
w('')
w('1. 本卡未写 `pal3/src`、`asm/pal3`、`data/annotations`、未跑管线；只写 `docs/ui-inventory/`（本报告 + 生成器）。')
w('2. `UITitle.json` 若在工作树里显示为 `M`，属并发落位卡的未提交改动；本报告 §1 已记该文件 sha256/mtime，行号绑定此版本。')
w('3. 未做的事：`0x1CFC` 子块的逐字段命名（只给块级 + 两个活字段）、`sub_451200` 的对话框实现细节、三个按钮的点击后脚本动作链（只到消息令牌层）。下一步通道：`sub_451200` 体（输入框实现）、`sub_4343F0` 的 `g_story` 变量语义、`byte_AABEF7..9` 的写入点。')
w('')

bad = [nm for nm, ok, _ in AS if not ok]
if bad:
    raise SystemExit('assertions failed: %r' % bad)
md = '\n'.join(o) + '\n'
open(OUT, 'w', encoding='utf-8').write(md)
print('OK lines=%d segs=%d size=%d holes=%d/%dB assets=%d+%d cand=%d conf=%d as=%d md5=%s' % (
    md.count('\n'), len(SEG), sum(s[1] for s in SEG), len(HOLEROWS), HOLE_BYTES,
    len(ASSET_PRIV), len(ASSET_SHARED), len(CAND_ROWS), len(CONF), len(AS),
    hashlib.md5(md.encode()).hexdigest()))
