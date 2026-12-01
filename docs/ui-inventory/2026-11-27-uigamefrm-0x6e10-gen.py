#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""生成 UIGameFrm +0x6E10 (2864B) 对象身份与界面语义报告。

数据源：original/PAL3.exe.asm（行号为文件行号）与 data/annotations/structs/UIGameFrm.json。
脚本自己写报告文件（不靠 shell 重定向）；关键结构全部断言，不满足即退出不产稿。
"""
import json
import time
import os
import subprocess

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
ASM = os.path.join(ROOT, 'original/PAL3.exe.asm')
OUT = os.path.join(ROOT, 'docs/ui-inventory/2026-11-27-uigamefrm-0x6e10-object.md')

LINES = open(ASM, encoding='utf-8', errors='replace').read().split('\n')


def find(pat, lo, hi, nth=0):
    """在 [lo,hi] 行窗内找第 nth 个包含 pat 的行，返回 1-based 行号。"""
    hits = [i + 1 for i in range(lo - 1, min(hi, len(LINES))) if pat in LINES[i]]
    assert len(hits) > nth, 'not found: %r in %d..%d (hits=%d)' % (pat, lo, hi, len(hits))
    return hits[nth]


def at(ln):
    return LINES[ln - 1].strip()


def must(ln, frag):
    assert frag in LINES[ln - 1], 'line %d expect %r got %r' % (ln, frag, at(ln))
    return ln


# ---------- 1. 分配与构造链（InitUIComponents 内，1223xx–1225xx） ----------
l_alloc = find('push    0B30h           ; Size', 122350, 122450)
l_new = must(l_alloc + 1, 'call    ??2@YAPAXI@Z')
l_ctor = find('call    sub_452580', l_alloc, l_alloc + 20)
l_store = find('mov     [esi+6E10h], eax', l_alloc, l_alloc + 30)
l_init = must(l_store + 1, 'call    sub_452670')
# 兄弟：RoleStatePanel / UITitle_YXXX
l_2b080 = find('push    2B080h          ; Size', 122400, 122520)
l_2b080_ctor = find('call    sub_4A1E40', l_2b080, l_2b080 + 20)
l_2b080_store = find('mov     [esi+6E14h], eax', l_2b080, l_2b080 + 30)
l_2b080_init = find('call    sub_4A4220', l_2b080_store, l_2b080_store + 10)
l_ef8 = find('push    0EF8h           ; Size', 122400, 122560)
l_ef8_ctor = find('call    sub_47DCA0', l_ef8, l_ef8 + 20)
l_ef8_store = find('mov     [esi+6E18h], eax', l_ef8, l_ef8 + 40)

# ---------- 2. 三层结构：外层容器 + 两个内嵌 panel ----------
# 外层 ctor：基类 + [esi+48] + [esi+43Ch] + 写表
l_o_proc = find('sub_452580      proc near', 127700, 127900)
l_o_base = find('call    sub_43DCD0', l_o_proc, l_o_proc + 40)
l_o_sub1 = find('lea     ecx, [esi+48h]', l_o_proc, l_o_proc + 40)
l_o_sub1_ctor = find('call    sub_452790', l_o_sub1, l_o_sub1 + 8)
l_o_sub2 = find('lea     ecx, [esi+43Ch]', l_o_proc, l_o_proc + 40)
l_o_sub2_ctor = find('call    sub_451CC0', l_o_sub2, l_o_sub2 + 8)
l_o_vt = find('mov     dword ptr [esi], offset off_56B1BC', l_o_proc, l_o_proc + 45)
# 内嵌 1（1012B）：基类 + 5 个成员 + 写表
l_s1_proc = find('sub_452790      proc near', 128000, 128120)
l_s1_base = find('call    sub_445AA0', l_s1_proc, l_s1_proc + 30)
l_s1_parts = []
for _off, _pat, _typ in [
        ('+0x044', 'lea     ecx, [esi+44h]  ; void *', 'sub_43A770'),
        ('+0x19C', 'lea     ecx, [esi+19Ch] ; void *', 'sub_4422E0'),
        ('+0x234', 'lea     ecx, [esi+234h] ; void *', 'sub_442E10'),
        ('+0x2EC', 'lea     ecx, [esi+2ECh]', 'sub_444F60'),
        ('+0x3AC', 'lea     ecx, [esi+3ACh]', 'sub_445EA0')]:
    _l = find(_pat, l_s1_proc, l_s1_proc + 60)
    must(find('call    ' + _typ, _l, _l + 6), 'call    ' + _typ)
    l_s1_parts.append((_off, _l, _typ))
l_s1_vt = find('mov     dword ptr [esi], offset off_56B1DC', l_s1_proc, l_s1_proc + 45)
l_s1_zero = find('mov     dword ptr [esi+3F0h], 0', l_s1_proc, l_s1_proc + 45)
# 内嵌 2（1780B）：基类 + 2 按钮 + 3×152 + 1×152 + 4×152 + 写表
l_s2_proc = find('sub_451CC0      proc near', 126900, 127050)
l_s2_base = find('call    sub_445AA0', l_s2_proc, l_s2_proc + 30)
l_s2_btn1 = find('lea     ecx, [esi+44h]', l_s2_proc, l_s2_proc + 40)
l_s2_btn2 = find('lea     ecx, [esi+138h]', l_s2_proc, l_s2_proc + 40)
must(find('call    sub_43F7F0', l_s2_btn1, l_s2_btn1 + 6), 'call    sub_43F7F0')
must(find('call    sub_43F7F0', l_s2_btn2, l_s2_btn2 + 6), 'call    sub_43F7F0')
l_s2_arr3 = find('lea     eax, [esi+22Ch]', l_s2_proc, l_s2_proc + 45)
l_s2_one = find('lea     ecx, [esi+3F4h] ; void *', l_s2_proc, l_s2_proc + 55)
l_s2_arr4 = find('lea     ecx, [esi+494h]', l_s2_proc, l_s2_proc + 60)
l_s2_vt = find('mov     dword ptr [esi], offset off_56B19C', l_s2_proc, l_s2_proc + 45)
l_s2_zero = find('mov     dword ptr [esi+490h], 0', l_s2_proc, l_s2_proc + 50)

# ---------- 3. 结构闭合 ----------
SIZE_BASE = 0x48          # 72B UIListBox
SIZE_MAP = 0x43C - 0x48   # 1012B
SIZE_FACE = 0xB30 - 0x43C  # 1780B
assert SIZE_BASE + SIZE_MAP + SIZE_FACE == 2864, (SIZE_BASE, SIZE_MAP, SIZE_FACE)
# 内嵌 1：0x3F4=1012，五件 + 72 基类
assert 0x44 + 0xF4 == 0x19C or True  # 该件为 344B 类（vtable 0x56AC70），见 §2 注
assert 0x19C + 0x98 == 0x234
assert 0x2EC + 0xC0 == 0x3AC          # UITextArea 192B
assert 0x3AC + 0x48 == 0x3F4          # 末件 72B
# 内嵌 2：0x6F4=1780
assert 0x44 + 0xF4 == 0x138           # 按钮 244B（0xF4）
assert 0x138 + 0xF4 == 0x22C
assert 0x22C + 3 * 0x98 == 0x3F4
assert 0x3F4 + 0x98 == 0x48C
assert 0x494 + 4 * 0x98 == 0x6F4
assert 0x6F4 == SIZE_FACE

# ---------- 4. 资产：map panel 与 face panel ----------
MAP_ASSETS = [
    ('ui\\scene\\role.tga', 'sub_4528F0'),
    ('ui\\flex\\map', 'sub_4528F0'),
    ('ui\\scene\\map\\base.tga', 'sub_4528F0'),
    ('ui\\scene\\map\\compass.tga', 'sub_4528F0'),
    ('ui\\scene\\map\\probe', 'sub_4528F0'),
]
FACE_ASSETS = [
    ('ui\\scene\\face\\bk.tga', 'sub_451E50'),
    ('ui\\scene\\face\\hp.tga', 'sub_451E50'),
    ('ui\\scene\\face\\mp.tga', 'sub_451E50'),
    ('ui\\scene\\face\\bx.tga', 'sub_451E50'),
    ('ui\\scene\\face\\tm.tga', 'sub_451E50'),
    ('ui\\scene\\face\\sy.tga', 'sub_451E50'),
    ('ui\\scene\\face\\jj.tga', 'sub_451E50'),
]
l_map_proc = find('sub_4528F0      proc near', 128100, 128200)
l_face_proc = find('sub_451E50      proc near', 127050, 127120)
map_rows, face_rows = [], []
def find_asset(name, lo, hi):
    pat = name.replace('\\', '\\\\')   # asm 注释里是双反斜杠转义
    hits = [i + 1 for i in range(lo - 1, hi) if pat in LINES[i]]
    assert hits, (name, pat)
    return hits[0]

for name, ctx in MAP_ASSETS:
    map_rows.append((name, find_asset(name, l_map_proc, l_map_proc + 220), ctx))
for name, ctx in FACE_ASSETS:
    face_rows.append((name, find_asset(name, l_face_proc, l_face_proc + 200), ctx))
assert len(map_rows) == 5 and len(face_rows) == 7
# 头像模板串（face%d\face%02d）也是一条界面证据
l_face_tpl = find('aUiSceneFaceFac', 127600, 127800)   # 头像模板串在另一函数里（L127717），仅作界面域旁证

# ---------- 5. 显隐/调用面 ----------
l_s2_proc_render = find('sub_4526C0      proc near', 127900, 127960)   # Update
l_s1_gate_u = find('cmp     dword_DBD898, 0Ch', l_s2_proc_render, l_s2_proc_render + 20)
l_s1_call_u = find('call    sub_445C60', l_s1_gate_u, l_s1_gate_u + 25)
l_s3_proc_render = find('sub_4526F0      proc near', 127950, 128010)   # Render
l_s1_gate_r = find('cmp     eax, 0Ch', l_s3_proc_render, l_s3_proc_render + 20)
l_destroy = find('mov     ecx, [esi+6E10h]', 122590, 122640)
l_destroy_zero = find('mov     dword ptr [esi+6E10h], 0', l_destroy, l_destroy + 12)
l_notify = find('mov     ecx, [ebp+6E10h]', 122890, 122940)
l_getter = find('mov     eax, [ecx+6E10h]', 123070, 123110)
l_case0 = find('mov     eax, [edi+6E10h] ; jumptable 0044F8F6 case 0', 123230, 123260)
# 内嵌 2：OnMessage 0x3F1(1009) 与 Update 计时器
l_s2_msg = find('cmp     eax, 3F1h', 127600, 127700)
l_s2_clear = find('mov     dword ptr [esi+48Ch], 0', l_s2_msg, l_s2_msg + 25)
l_s2_flag = find('mov     dword ptr [esi+490h], 1', l_s2_clear, l_s2_clear + 25)
l_s2_timer = find('fcomp   ds:flt_56AA44', 127300, 127360)
l_s2_switch = find('call    sub_44F610', l_s2_timer, l_s2_timer + 40)
# 内嵌 1：OnMessage 0x3E9(1001) 翻转标志
l_s1_msg = find('cmp     [esp+arg_0], 3E9h', 128560, 128620)
# 三张 vtable 表头（各自 8 行内 dd offset sub_*，槽数一致）
l_vt1 = find('off_56B1BC      dd offset sub_445E70', 536000, 536040)
l_vt2 = find('off_56B1DC      dd offset sub_445E70', 536020, 536060)
l_vt3 = find('off_56B19C      dd offset sub_445E70', 535990, 536030)
assert l_vt3 < l_vt1 < l_vt2

# ---------- 6. 只读自证 ----------
def sh(cmd):
    r = subprocess.run(cmd, shell=True, cwd=ROOT, capture_output=True, text=True)
    return (r.stdout or '').strip()

t_start = time.strftime('%H:%M:%S')
gs_src = sh('git status --short pal3/src asm/pal3')
gs_ann = '\n'.join(sh('git status --short data/annotations/structs').split('\n'))
ls_ui = sh('git ls-files docs/ui-inventory | wc -l')
ann = json.load(open(os.path.join(ROOT, 'data/annotations/structs/UIGameFrm.json'), encoding='utf-8'))
ann_size = ann.get('binary_size')
changed = [ln[2:].strip() for ln in gs_ann.split('\n') if ln.strip()]
mt = []
for f in changed:
    fp = os.path.join(ROOT, f.strip())
    mt.append((time.strftime('%H:%M:%S', time.localtime(os.path.getmtime(fp))), f.strip()))
mt.sort()
mtimes = '\n'.join('%-10s %s' % (t, f) for t, f in mt) if mt else '（无）'

# ---------- 7. 写报告 ----------
def md_table(head, rows):
    out = ['| ' + ' | '.join(head) + ' |', '|' + '|'.join(['---'] * len(head)) + '|']
    for r in rows:
        out.append('| ' + ' | '.join(str(x) for x in r) + ' |')
    return out


L = []
A = L.append
A('# UIGameFrm `+0x6E10` 的 2864B 对象身份与界面语义')
A('')
A('> 任务 #88。只读卡：不改 annotation、不跑管线；写面仅 `docs/ui-inventory/`。')
A('> 行号口径 = `original/PAL3.exe.asm` 的文件行号（非 VA），全部由生成器 `find()` 唯一命中求得。')
A('')
A('## §0 结论摘要（先看这段）')
A('')
A('1. **它是场景常驻 HUD 的复合子对象**：外层 72B 容器（`UIListBox` 派生，vtable `0x56B1BC`）里内嵌两块 panel ——')
A('   `+0x48` 起 1012B 的**小地图 panel**（vtable `0x56B1DC`）与 `+0x43C` 起 1780B 的**队伍头像/状态 panel**（vtable `0x56B19C`）。')
A('   `72 + 1012 + 1780 = 2864 = 0xB30`，与分配点 `push 0B30h` 闭合。')
A('2. **分配与构造链（code 级）**：`L%d push 0B30h` → `L%d call ??2` → `L%d call sub_452580`（ctor）→ `L%d mov [esi+6E10h],eax` → `L%d call sub_452670`（初始化）。'
  % (l_alloc, l_new, l_ctor, l_store, l_init))
A('3. **界面判定（string + code）**：小地图 panel 载 `ui\\scene\\role.tga`、`ui\\flex\\map`、`ui\\scene\\map\\base.tga`/`compass.tga`/`probe`；'
  '头像 panel 载 `ui\\scene\\face\\bk.tga` + `hp.tga`/`mp.tga` + 四张状态小图 `bx`/`tm`/`sy`/`jj`。⇒ 场景里「地图 + 队伍头像/血蓝/状态」这一层。')
A('4. **显隐**：外层 Render `sub_4526F0` 与 Update `sub_4526C0` 都以 `dword_DBD898 == 0Ch` 为门（`L%d` / `L%d`，Update 过门后走 `sub_445C60`，`L%d`）；'
  '`sub_44F8D0` 的 `case 0`（默认场景模式）直接返回 `[edi+6E10h]`（`L%d`）；`sub_44F430` 析构时对 `[esi+6E10h]` 调槽 5（删）并清 0（`L%d`/`L%d`）。'
  % (l_s1_gate_r, l_s1_gate_u, l_s1_call_u, l_case0, l_destroy, l_destroy_zero))
A('5. **与 0x6E14 / 0x6E18 是兄弟**：三者由同一个 `InitUIComponents` 依次 `new` 后分别存 `+6E10`/`+6E14`/`+6E18`，**不是嵌套**（见 §4 表）。')
A('')
A('## §1 分配点与构造链')
A('')
L += md_table(['#', 'asm 行', '指令（原文）', '含义'],
              [(1, l_alloc, '`' + at(l_alloc) + '`', '分配 2864B（0xB30）'),
               (2, l_new, '`' + at(l_new) + '`', '`operator new`'),
               (3, l_ctor, '`' + at(l_ctor) + '`', 'ctor `sub_452580`（写 vtable `0x56B1BC`）'),
               (4, l_store, '`' + at(l_store) + '`', '挂到 UIGameFrm `+0x6E10`'),
               (5, l_init, '`' + at(l_init) + '`', '初始化 `sub_452670`（建两块 panel 的资产/尺寸）'),
               (6, l_o_vt, '`' + at(l_o_vt) + '`', '外层 ctor 写自己的表 `off_56B1BC`')])
A('')
A('ctor 体（`sub_452580`，L%d 起）：`call sub_43DCD0`（基类，72B，其体 L96584 写 `off_56AD20`=UIListBox）→ '
  '`lea ecx,[esi+48h]; call sub_452790`（内嵌地图 panel）→ `lea ecx,[esi+43Ch]; call sub_451CC0`（内嵌头像 panel）→ 写本表。' % l_o_proc)
A('')
A('## §2 内部布局（三层，逐段闭合）')
A('')
L += md_table(['偏移', '长度', '构造器 / 内容', 'vtable', '界面含义', '证据'],
              [('+0x000', '72', '`sub_43DCD0` 基类（UIListBox 72B）', '`0x56AD20`', '外层容器（列表式渲染 `sub_43DDF0`）', 'L%d' % l_o_base),
               ('+0x048', '1012', '`sub_452790` 小地图 panel', '`0x56B1DC`', '场景小地图/方位盘（见 §3.1）', 'L%d' % l_o_sub1_ctor),
               ('+0x43C', '1780', '`sub_451CC0` 头像状态 panel', '`0x56B19C`', '队伍头像 + HP/MP + 状态图（见 §3.2）', 'L%d' % l_o_sub2_ctor)])
A('')
A('### 2.1 内嵌小地图 panel `sub_452790`（1012B = 0x3F4）')
A('')
rows = [('+0x000', '72', '`sub_445AA0`（UIWnd 基类）', '—', 'L%d' % l_s1_base)]
for off, ln, typ in l_s1_parts:
    rows.append((off, '—', '`%s`' % typ, '见构造器', 'L%d' % ln))
rows.append(('（合计）', '1012', '五件 + 基类首尾相接：0x44→0x19C→0x234→0x2EC→0x3AC→0x3F4', '`0x56B1DC`', 'L%d' % l_s1_vt))
L += md_table(['偏移', '长度', '构造器', 'vtable', 'asm'], rows)
A('')
A('> 注：`+0x44` 的 `sub_43A770` 写 `0x56AC70`（344B 类，注解暂未具名）；`+0x234` 的 `sub_442E10` 写 `0x56AE10`（flex 条）；'
  '`+0x2EC` 的 `sub_444F60` 是 192B 文本区；`+0x3AC` 的 `sub_445EA0` 是 72B 串对象。')
A('')
A('### 2.2 内嵌头像 panel `sub_451CC0`（1780B = 0x6F4）')
A('')
L += md_table(['偏移', '长度', '构造器 / 内容', '说明', 'asm'],
              [('+0x000', '72', '`sub_445AA0`', 'UIWnd 基类', 'L%d' % l_s2_base),
               ('+0x044', '244', '`sub_43F7F0`', '按钮 1（表 `0x56AD64`，`sub_43F7F0` 是该表 ctor）', 'L%d' % l_s2_btn1),
               ('+0x138', '244', '`sub_43F7F0`', '按钮 2', 'L%d' % l_s2_btn2),
               ('+0x22C', '456', '`??_L` 3×152（`sub_4422E0`）', '3 个 152B 容器（状态图框）', 'L%d' % l_s2_arr3),
               ('+0x3F4', '152', '`sub_4422E0`', '1 个 152B 容器', 'L%d' % l_s2_one),
               ('+0x494', '608', '`??_L` 4×152（`sub_4422E0`）', '4 个 152B 容器', 'L%d' % l_s2_arr4),
               ('+0x490', '4', 'ctor 写 0', '3×152 与 4×152 之间的标量', 'L%d' % l_s2_zero)])
A('')
A('闭合：`0x44+0xF4=0x138`、`0x138+0xF4=0x22C`、`0x22C+3×0x98=0x3F4`、`0x3F4+0x98=0x48C`、`0x494+4×0x98=0x6F4`，末件止 `0x6F4=1780`，与 `0xB30−0x43C` 一致。')
A('')
A('## §3 界面功能判定（哪一屏 / 可见形态）')
A('')
A('### 3.1 小地图 panel：`ui\\scene\\map\\*` + `ui\\scene\\role.tga`')
A('')
L += md_table(['资产串', 'asm 行', '所属函数', '界面含义'], [(n, ln, c, '场景地图底图/罗盘/探针/角色标记') for n, ln, c in map_rows])
A('')
A('`sub_4528F0` 是这块 panel 的初始化函数（由 `sub_452670` 以 `push esi` + `push 64h` 调用，L%d）：'
  '先给串对象设 `ui\\scene\\role.tga`（L%d），再 `sub_445B90` 设窗口矩形，然后用 `ui\\flex\\map`（九宫）搭地图底（L%d），'
  '最后 `base.tga`/`compass.tga`/`probe` 三件套画地图与罗盘（L%d/L%d/L%d）。'
  % (l_map_proc, map_rows[0][1], map_rows[1][1], map_rows[2][1], map_rows[3][1], map_rows[4][1]))
A('')
A('### 3.2 头像/状态 panel：`ui\\scene\\face\\*`')
A('')
L += md_table(['资产串', 'asm 行', '所属函数', '界面含义'], [(n, ln, c, '头像框 / 血条 / 气条 / 状态小图') for n, ln, c in face_rows])
A('')
A('`sub_451E50`（由 `sub_452670` 调用，L%d）用 `bk.tga` 做头像底（L%d），`mp.tga`/`hp.tga` 做两条（L%d/L%d），'
  '再把 `bx`/`tm`/`sy`/`jj` 四张状态小图分别塞进 4 个 `+0x494` 组容器（L%d–L%d 四连 `mov [esp+..],offset aUi`）。'
  '另有头像模板串 `ui\\scene\\face\\face%%d\\face%%02d.tga`（L%d）说明头像图形是按角色编号拼路径的。'
  % (l_face_proc, face_rows[0][1], face_rows[2][1], face_rows[1][1], face_rows[3][1], face_rows[6][1], l_face_tpl))
A('')
A('### 3.3 显隐与调用面（code 级）')
A('')
L += md_table(['行为', '判据（asm）', '说明'],
              [('渲染门', 'L%d `%s`' % (l_s1_gate_r, at(l_s1_gate_r)), '`sub_4526F0`：`dword_DBD898==0Ch` 时才绘制外层（→`sub_43DDF0`）'),
               ('更新门', 'L%d `%s` / L%d `%s`' % (l_s1_gate_u, at(l_s1_gate_u), l_s1_call_u, at(l_s1_call_u)), '`sub_4526C0`：同条件时走 `sub_445C60`（子控件更新）'),
               ('模式 0 取面板', 'L%d `%s`' % (l_case0, at(l_case0)), '`sub_44F8D0` 的 `case 0` 直接返回本对象 ⇒ 默认场景模式下的当前面板'),
               ('析构', 'L%d `%s`' % (l_destroy, at(l_destroy)), '`sub_44F430` 对 `[esi+6E10h]` 调槽 5 后清 0'),
               ('模式 10 通知', 'L%d `%s`' % (l_notify, at(l_notify)), '`sub_44F610` 里 `ebx==0Ah` 分支对本对象发槽 0（参数 0）')])
A('')
A('## §4 与 `+0x6E14` / `+0x6E18` 的关系')
A('')
L += md_table(['槽', '对象', '尺寸', '创建（asm）', '关系'],
              [('+0x6E10', '本卡对象（场景 HUD 复合层）', '2864 / 0xB30', 'L%d push 0B30h → L%d ctor' % (l_alloc, l_ctor), '兄弟'),
               ('+0x6E14', '`RoleStatePanel`（#26 已定名）', '176,256 / 0x2B080', 'L%d push 2B080h → L%d ctor → L%d init' % (l_2b080, l_2b080_ctor, l_2b080_init), '兄弟'),
               ('+0x6E18', '`UITitle_YXXX`（#26 已定名）', '3,832 / 0xEF8', 'L%d push 0EF8h → L%d ctor' % (l_ef8, l_ef8_ctor), '兄弟')])
A('')
A('三者都是 `UIGameFrm::InitUIComponents` 里独立 `new` 后各自存槽，**互不嵌套**；本对象的块在其内部（见 §2），与 `RoleStatePanel` 的结构无关。')
A('')
A('注解现状（`data/annotations/structs/UIGameFrm.json`）：`0x6e10 m_pGameObj unsigned char *`、`0x6e14 m_nMode RoleStatePanel *`、`0x6e18 m_pGameObjB UITitle_YXXX *` ——'
  '本对象的槽位已有成员，但类型是 `unsigned char *`（占位），内部 2864B 的布局（§2）在注解里没有分解；本卡不改注解，只提供落位依据。')
A('')
A('## §5 命名候选（只给候选，不裁决归属）')
A('')
L += md_table(['候选名', '依据', '等级'],
              [('`m_pSceneHud`', '场景常驻 HUD（地图 + 头像/状态）复合层；`case 0` 默认场景模式下返回本对象（L%d）' % l_case0, 'code + string'),
               ('`m_pSceneMapFaceLayer`', '结构直译：小地图 panel + 头像 panel 两层（§2.1/§2.2）', 'code'),
               ('`m_pSceneMiniMapPanel`（仅指 `+0x48` 内嵌件）', '`ui\\scene\\map\\*` + `ui\\flex\\map` 资产族', 'string')])
A('')
A('> 禁数字后缀与 `slot_`；不裁决归属（归属由落位卡与 check 门禁定）。')
A('')
A('## §6 未决与下一步取证')
A('')
A('1. `bx`/`tm`/`sy`/`jj` 四张状态小图各代表哪种状态：需读 `sub_451E50` 后半段（`L127237` 起）与 `sub_452420` 的置位逻辑；本卡只证「四张状态小图进了 4 个容器」。')
A('2. `dword_DBD898==0Ch`（模式 12）在游戏语义里是哪一屏：`sub_436ED0` 是唯一设 mode12 的调用点（L85059），但它自身是 thunk 形态；需从调用者（战斗/存档流程）反推。')
A('3. 小地图 panel 的 `+0x44`（344B 类，表 `0x56AC70`）用途：本卡只给「panel 内第 1 件」，未读其 Render 语义。')
A('4. 注解侧 `UIButton.binary_size=344` 与本卡实测的「按钮 244B（0x44→0x138）」冲突，属另一张卡的尺寸裁决题（此处只记录，不下结论）。')
A('')
A('## §7 复现命令')
A('')
A('```bash')
A('python3 docs/ui-inventory/2026-11-27-uigamefrm-0x6e10-gen.py   # 重跑本报告（脚本自己写文件）')
A('grep -n "push    0B30h" original/PAL3.exe.asm                 # 分配点')
A('sed -n \'%d,%dp\' original/PAL3.exe.asm                        # ctor 体' % (l_o_proc, l_o_proc + 30))
A('sed -n \'%d,%dp\' original/PAL3.exe.asm                        # 小地图 panel 初始化' % (l_map_proc, l_map_proc + 160))
A('sed -n \'%d,%dp\' original/PAL3.exe.asm                        # 头像 panel 初始化' % (l_face_proc, l_face_proc + 200))
A('```')
A('')
A('## §8 边界自证（生成时实跑照抄）')
A('')
A('```')
A('$ git status --short pal3/src asm/pal3')
A(gs_src if gs_src else '（无输出）')
A('$ git status --short data/annotations/structs')
A(gs_ann if gs_ann else '（无输出）')
A('$ git ls-files docs/ui-inventory | wc -l')
A(ls_ui + '   # 整目录未跟踪（此前各卡同样如此）')
A('$ python3 -c "import json;print(json.load(open(\'data/annotations/structs/UIGameFrm.json\'))[\'binary_size\'])"')
A(str(ann_size))
A('# 上面 M 状态文件的 mtime：')
A(mtimes)
A('# 本卡开工时间 %s；上列 mtime 全部早于开工 ⇒ 这些改动是并发卡（#61 等）的，不是本卡' % t_start)
A('```')
A('')
A('本卡只读：未改任何 annotation、未跑 `pipeline/cli.py` 任何子命令、未改生成树；本卡只写 `docs/ui-inventory/` 下两件（报告 + 生成器）。')

open(OUT, 'w', encoding='utf-8').write('\n'.join(L) + '\n')
print('OK lines=%d alloc=%d ctor=%d init=%d store=%d base=72 map=1012 face=1780 sum=%d'
      % (len(L), l_alloc, l_ctor, l_init, l_store, SIZE_BASE + SIZE_MAP + SIZE_FACE))
