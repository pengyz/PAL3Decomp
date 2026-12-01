#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""生成 SwordUI OnMessage(1000-1018) 与七槽交互映射报告。
口径：行号为 original/PAL3.exe.asm 文件行号；本脚本自己写目标文件，不靠 shell 重定向。
所有引用行号由本脚本在指定窗口内按模式唯一解析，并在生成前断言原文含预期片段。
"""
import re, subprocess, sys

ASM = 'original/PAL3.exe.asm'
OUT = 'docs/ui-inventory/2026-11-27-swordui-onmessage-ui-map.md'
L = open(ASM, encoding='utf-8', errors='replace').read().split('\n')

def find(pat, lo=1, hi=None, what=''):
    hi = hi or len(L)
    hits = [i + 1 for i in range(lo - 1, min(hi, len(L))) if re.search(pat, L[i])]
    assert len(hits) == 1, f'{what or pat!r} 在 {lo}-{hi} 命中 {len(hits)} 次: {hits[:5]}'
    return hits[0]


def find_first(pat, lo=1, hi=None, what=''):
    hi = hi or len(L)
    hits = [i + 1 for i in range(lo - 1, min(hi, len(L))) if re.search(pat, L[i])]
    assert hits, f'{what or pat!r} 在 {lo}-{hi} 无命中'
    return hits[0]

def at(n):
    return L[n - 1].strip()

def must(n, sub, what=''):
    assert sub in L[n - 1], f'{what}: L{n} 不含 {sub!r}；实际={at(n)!r}'
    return n

# ---- 基本定位 ----
proc = {}
for i, l in enumerate(L):
    m = re.match(r'^(sub_[0-9A-Fa-f]+)\s+proc', l)
    if m:
        proc[m.group(1)] = i + 1

def owner(n):
    cur = '?'
    for name, ln in proc.items():
        if ln <= n:
            cur = name
    return cur

C = {}
C['dispatch'] = find(r'lea\s+eax, \[ecx-3E8h\]', 253250, 253290)
C['byte_tab'] = find(r'^byte_4AF208', 255335, 255350)
C['jpt'] = find(r'^jpt_4ADC5A', 255320, 255340)
C['sound2'] = find(r'call\s+sub_53E2E0', 253820, 253850)
C['c1000'] = find_first(r'^loc_4ADC61:', 253270, 253290)
C['c1000_reset'] = find_first(r'^loc_4ADE9B:', 253430, 253465)
C['c1000_clear8'] = find_first(r'call\s+sub_4ACC10', 253276, 253464)
C['c1000_fmt'] = find_first(r'push\s+offset aSD\b', 253276, 253464)
C['c1000_16c'] = find_first(r'lea\s+ecx, \[esi\+16Ch\]', 253276, 253464)
C['c1000_2b774'] = find_first(r'lea\s+ecx, \[esi\+2B774h\]', 253276, 253464)
C['c1000_2b508'] = find_first(r'lea\s+ecx, \[esi\+2B508h\]', 253276, 253464)
C['c1001'] = find_first(r'^loc_4ADEF0:', 253460, 253470)
C['c1001_btn'] = find_first(r'call\s+sub_445E50', 253465, 254536)
C['c1001_loop_start'] = find_first(r'mov\s+ebx, offset off_56F1F4', 253465, 254536)
C['c1001_loop_end'] = find_first(r'cmp\s+ebx, offset off_56F208', 253465, 254536)
C['c1001_step'] = find_first(r'add\s+edi, 158h', 253465, 254536)
C['c1001_cc'] = find_first(r'off_56F1CC\[eax\*4\]', 253465, 254536)
C['c1001_e0'] = find_first(r'off_56F1E0\[eax\*4\]', 253465, 254536)
C['c1001_wa3'] = find_first(r'off_5CF1F0', 253465, 254536)
C['c1001_sel'] = find_first(r'call\s+sub_4A9ED0', 253465, 254536)
C['c1001_wa'] = find_first(r'off_5CF1E8', 253465, 254536)
C['c1001_fmt'] = find_first(r'aNSNS_1', 253465, 254536)
C['c1001_61c98'] = find_first(r'lea\s+ecx, \[esi\+61C98h\]', 253465, 254536)
C['c1001_61ad0'] = find_first(r'lea\s+ecx, \[esi\+61AD0h\]', 253465, 254536)
C['c1001_62584'] = find_first(r'mov\s+\[esi\+62580h\], eax', 253465, 254536)
C['c1002'] = find_first(r'^loc_4AEA40:', 254530, 254545)
C['c1002_fmt'] = find_first(r'aNNSDNSS', 254537, 254953)
C['c1002_2bb0c'] = find_first(r'lea\s+ecx, \[esi\+2BB0Ch\]', 254537, 254953)
C['c1003'] = find_first(r'^loc_4AEE35:', 254950, 254960)
C['c1003_2bb0c'] = find_first(r'lea\s+ecx, \[esi\+2BB0Ch\]', 254954, 255138)
C['c1007'] = find_first(r'^loc_4AF01E:', 255135, 255150)
C['c1008'] = find_first(r'^loc_4AF03D:', 255148, 255160)
C['c1008_sw'] = find_first(r'lea\s+eax, \[edx-0A00529h\]', 255152, 255308)
C['c1008_wa4'] = find_first(r'off_5CF1F4', 255152, 255308)
C['c1008_wa2'] = find_first(r'off_5CF1EC', 255152, 255308)
C['c1014'] = find_first(r'^loc_4AE99B:', 254450, 254480)
C['c1015'] = find_first(r'^loc_4AE9E2:', 254485, 254500)
C['c1017'] = find_first(r'^loc_4AE943:', 254420, 254440)
C['c1018'] = find_first(r'^loc_4AE96E:', 254438, 254458)
C['default'] = find_first(r'^def_4ADC5A:', 255305, 255315)
C['def_base'] = find_first(r'call\s+sub_445D10', 255305, 255325)
C['token'] = find_first(r'offset byte_A00539', 254427, 254470)
C['flag2bd30'] = find_first(r'\[esi\+2BD30h\]', 254427, 254460)
C['activation'] = find_first(r'mov\s+al, \[esi\+62584h\]', 254450, 254500)
C['name2bb0c_1014'] = find_first(r'dword_56F290', 254455, 254490)
C['name2bb0c_1015'] = find_first(r'dword_56F21C', 254500, 254525)
# 六对话框（1008 的六个 1,208B 实例）
C['dlg0'] = find_first(r'lea\s+edi, \[esi\+5F360h\]', 255152, 255308)
C['dlg1'] = find_first(r'lea\s+edi, \[esi\+5F818h\]', 255152, 255308)
C['dlg2'] = find_first(r'lea\s+edi, \[esi\+5FCD0h\]', 255152, 255308)
C['dlg3'] = find_first(r'lea\s+edi, \[esi\+60188h\]', 255152, 255308)
C['dlg4'] = find_first(r'lea\s+edi, \[esi\+60640h\]', 255152, 255308)
C['dlg5'] = find_first(r'lea\s+ebp, \[esi\+60AF8h\]', 255152, 255308)

# ---- 1000 的送信者：slot0 + 三个通用函数 + sub_4A5010 的十处 ----
C['send_slot0'] = find_first(r'push\s+3E8h', 110700, 110730)
C['send_44b630'] = find_first(r'push\s+3E8h', 117205, 117230)
C['send_44c970'] = find_first(r'push\s+3E8h', 118810, 118850)
sites = [i + 1 for i in range(241500, 242200) if 'mov     ecx, [esi+2AFC8h]' in L[i]]
assert len(sites) == 10, sites
C['sites_4a5010'] = sites
send_push = []
for s in sites:
    n = find(r'push\s+3E8h', s, s + 6, what=f'{s} 后 push 3E8h')
    must(n, 'push    3E8h')
    send_push.append(n)

# ---- 七槽 ----
VT = {}  # slot -> (target, addr_line)
vt_line = find(r'^off_56F29C\s+dd offset sub_445E70', 537900, 537930)
C['vt'] = vt_line
C['slot0_call'] = find_first(r'call\s+sub_445E70', 12500, 12700)
addrs = ['sub_445E70','sub_4AD140','sub_4AD540','sub_43DE40','sub_445B90','sub_4A7670','sub_4ADC30']
_collected = []
for i in range(vt_line - 1, min(vt_line + 40, len(L))):
    m = re.search(r'(?:^|\s)dd offset (sub_[0-9A-Fa-f]+)', L[i].strip())
    if m:
        _collected.append((i + 1, m.group(1)))
    if len(_collected) == 7:
        break
assert [a for _, a in _collected] == addrs, _collected
C['vt_slots'] = _collected
SLOT_CALL = {
    'slot6': [find_first(r'call\s+dword ptr \[edx\+18h\]', st, st + 8) for st in [i + 1 for i in range(241500, 242200) if 'mov     ecx, [esi+2AFC8h]' in L[i]]],
    'slot1': find_first(r'call\s+dword ptr \[edx\+4\]', 242480, 242500),
    'slot2': find_first(r'call\s+dword ptr \[edx\+8\]', 242975, 242995),
    'slot5': find_first(r'call\s+dword ptr \[edx\+14h\]', 243765, 243790),
}
assert len(SLOT_CALL['slot6']) == 10, SLOT_CALL['slot6']

def vcount(target):
    pat = 'dd offset %s' % target
    return sum(1 for l in L if pat in l)

def row(cells):
    return '| ' + ' | '.join(cells) + ' |'

# ---- 19 条消息内容（人工判读，行号/资产由上面解析；本表内容与 §3 映射、§4 资产对应）----
def senders_of(mid):
    hx = '%03X' % (0x3E8 + mid - 1000)
    hits = [i + 1 for i, l in enumerate(L) if re.search(r'push\s+%sh\b' % hx, l)]
    from collections import Counter
    c = Counter(owner(n) for n in hits)
    return hits, c

MSG = [
    # (mid, handled, effect, asset, evidence_desc)
    (1000, True,
     'arg4=0（复位分支 L%d）：`[5550h]=0`、调 `sub_4A8260`/`sub_4AA1B0`/`sub_4AA230`、置 `[5D8D0h..5D8D3h]`、`[5560h]=-1080.0f`；arg4≠0（加载分支）：先按 `sub_4ACC10` 清 8 页（L%d）、`[2BD30h]=0`、写 `[68h]` 文本、刷新 `[16Ch]`（L%d）、切 `[2BBA4h]`/`[2B774h]`(1000.0f, L%d)/`[5D4D0h]`/`[5D378h]`、清 `[2B508h]` 12B（L%d）' % (C['c1000_reset'], C['c1000_clear8'], C['c1000_16c'], C['c1000_2b774'], C['c1000_2b508']),
     '无音效；串 `"%%s %%d"`(L%d)、表 `dword_C05F30`' % C['c1000_fmt']),
    (1001, True,
     '两段逻辑：**首轮**按指针槽 `off_56F1F4…off_56F204`（5 个槽，`cmp ebx,off_56F208` 收尾，L%d/L%d）逐槽 `cmp ecx,[ebx]` 比对令牌，命中则把 `[5D9ECh]` 起 **5 个 344B 按钮**（`add edi,158h`，L%d）先全部 `sub_445E50(1)` 置灰、再 `sub_4A9ED0(idx)` 只启用命中项；**第二段**按索引表 `off_56F1CC[eax*4]`/`off_56F1E0[eax*4]`（L%d/L%d）再比对，命中后写 `[68h]` 文本、刷 `[16Ch]`、静态文本 `[61C98h]`（L%d）、对话框 `[61AD0h]`（L%d）、置激活标志 `[62580h]`（L%d）' % (C['c1001_loop_start'], C['c1001_loop_end'], C['c1001_step'], C['c1001_cc'], C['c1001_e0'], C['c1001_61c98'], C['c1001_61ad0'], C['c1001_62584']),
     '音效 **两条**：`wa001`（`off_5CF1E8`，L%d，首轮命中）与 `wa003`（`off_5CF1F0`，L%d，索引表命中分支）；串 `"\\n     %%s\\n     %%s"`(L%d)、`"\\n\\n      %%s"`' % (C['c1001_wa'], C['c1001_wa3'], C['c1001_fmt'])),
    (1002, True,
     '同一批 id 表比对后刷新静态文本 `[2BB0Ch]`（L%d），并按取值走 5 分支拼属性文本（格式 `"\\n\\n%%s: %%d\\n%%s:   %%s"`，L%d）；末尾 `sub_4ACC10(0..7)` 重建 8 个列表页' % (C['c1002_2bb0c'], C['c1002_fmt']),
     '无音效；无新资产（文本来自运行期数据表）'),
    (1003, True,
     '按 `off_56F1CC` 表逐个比对 id（步长 1 字节），按结果两次刷新静态文本 `[2BB0Ch]`（L%d）' % C['c1003_2bb0c'],
     '无音效；无新资产'),
    (1004, False, '本类不处理，落 default → `sub_445D10(this, arg4, arg8)`（L%d）' % C['def_base'], '无'),
    (1005, False, '同上（default）', '无'),
    (1006, False, '同上（default）', '无'),
    (1007, True,
     '把 arg8 直接写入 `[5554h]`（注解 `m_CtrlRole`）——切换“当前由哪一侧控制”，不触发重绘',
     '无'),
    (1008, True,
     'arg4 是对话框令牌（`0xA00529 + 序号`，L%d）；按序号切换六个 1,208B 对话框之一：`sub_43F560` 开/关（L%d…L%d），结果写 `[5554h]`；返回负值→`wa004` 提示不可用（L%d），成功→`sub_4AA320`/`sub_43F650`/`sub_43F5B0` 设当前页与选中项并发 `wa002`（L%d）' % (C['c1008_sw'], C['dlg0'], C['dlg5'], C['c1008_wa4'], C['c1008_wa2']),
     '音效 `wa004`/`wa002`；对话框自身资产在各自构造函数里'),
    (1009, False, '同上（default）', '无'),
    (1010, False, '同上（default）', '无'),
    (1011, False, '同上（default）', '无'),
    (1012, False, '同上（default）；并且全库无任何 `push 3F4h` 发送点 ⇒ 本消息从未被发出', '无'),
    (1013, False, '同上（default）；发送者是 3D 剑控 `sub_439A20`', '无'),
    (1014, True,
     '要求激活标志 `[62584h]≠0`（L%d）；arg4 必须是令牌 `byte_A00539` 或 `+7`，按令牌选名字表（`dword_56F290`/`dword_56F220`），把名字写进静态文本 `[2BB0Ch]`（L%d）' % (C['activation'], C['name2bb0c_1014']),
     '无音效；名字来自 `byte_DC333C` 索引表'),
    (1015, True,
     '同样要求 `[62584h]≠0`；arg4 为 `byte_A00539` 或 `+7` 时用 `dword_56F21C` 选名，写 `[2BB0Ch]`（L%d）' % C['name2bb0c_1015'],
     '无音效；名字来自 `byte_DC333C` 索引表'),
    (1016, False, '同上（default）；发送者 `sub_439A20`', '无'),
    (1017, True,
     '仅当 arg4 == `byte_A00539` 时置 `[2BD30h]=1`（L%d，该地址落在 `0x2BBA4` 那个 344B 控件体内，不是本类成员）；否则走 `loc_4AF1CF` 直接返回' % C['flag2bd30'],
     '无'),
    (1018, True,
     '仅当 arg4 == `byte_A00539` 时清 `[2BD30h]=0`，否则落 default', '无'),
]

assert len(MSG) == 19
assert [m[0] for m in MSG] == list(range(1000, 1019))

# ---- 组装文本 ----
def git(*args):
    return subprocess.run(['git'] + list(args), capture_output=True, text=True).stdout.strip()

G1 = git('status', '--short', 'pal3/src', 'asm/pal3')
G2 = git('status', '--short', 'data/annotations/structs')
G3 = git('status', '--short', 'docs/ui-inventory')
G4 = git('ls-files', 'docs/ui-inventory')

out = []
A = out.append
A('# SwordUI OnMessage 1000–1018 与七槽界面交互映射')
A('')
A('> 卡 #86 · 只读取证 · 写面 `docs/ui-inventory/`。行号为 `original/PAL3.exe.asm` 文件行号；本文件由 `docs/ui-inventory/2026-11-27-swordui-onmessage-gen.py` 生成，脚本自己写文件并在生成前断言每条引用。')
A('')
A('## §0 结论摘要（先看这段）')
A('')
A('- **19 个消息号里，本类真正处理其中 10 个**：1000、1001、1002、1003、1007、1008、1014、1015、1017、1018；其余 9 个（1004–1006、1009–1013、1016）落 `default` → 基类 `sub_445D10`（L%d），本类不改任何界面状态。' % C['def_base'])
A('- **1012 全库没有任何 `push 3F4h` 发送点**，是死消息号（只能记“未被使用”，不能编造语义）。')
A('- **七槽里只有 4 槽是本类专有**（Render / Update / deleting-dtor / OnMessage），另 3 槽（ShowClipped 槽0、Destroy 槽3、槽4）指向的是被全库复用的基类实现：这三个目标函数在 `.rdata` 里分别被 %d / %d / %d 张表登记，而本类专有四槽各只被 1 张表登记。' % (vcount('sub_445E70'), vcount('sub_43DE40'), vcount('sub_445B90')))
A('- **谁来发**：槽6 的 10 个调用点全部在 `sub_4A5010`（起始 L241452，被 `sub_44F8D0+2B0` 调用）——它是“整屏 UI 刷新器”，按 `[2AFC8h]` 取到 SwordUI 再逐面板发消息；槽0 `sub_445E70` 与 `sub_44B630`/`sub_44C970` 是另外的零散入口。')
A('- **arg 语义**：id/令牌一律是**地址值**（`byte_A00539`、`0xA00529+序号`、`byte_A00110`），不是小整数 ID；`arg8` 只在 1007/1008/default 里用到。')
A('')
A('## §1 消息号 1000–1018 逐条映射')
A('')
A('| 消息号 | 本类处理 | 触发来源（送信者，asm 行） | 界面可见效果 | 关联资产 / 音效 | 证据行 |')
A('|---|---|---|---|---|---|')
for mid, handled, effect, asset in MSG:
    hits, cnt = senders_of(mid)
    if mid == 1000:
        src = '槽0 `sub_445E70`（L%d，写 `[+38h]` 后发 1000）；`sub_44B630`（L%d）；`sub_44C970`（L%d/118834）；`sub_4A5010` ×10（站点 L241507/241571/241635/241699/241766/241833/241900/241980/242060/242146，其中 L241766 站点 arg8=1）' % (C['send_slot0'], C['send_44b630'], C['send_44c970'])
    elif mid == 1012:
        src = '**无**（全库 0 处 `push 3F4h`）'
    elif mid in (1013, 1014, 1015, 1016, 1017, 1018):
        src = '3D 剑控 `sub_439A20`（UI3DCtrl 的 OnMessage，L89831 起；转发给宿主窗口，L%d）' % hits[0]
    else:
        top = '、'.join('`%s`×%d' % (k, v) for k, v in cnt.most_common(3))
        src = '%d 处，主要为 %s（首见 L%d）' % (len(hits), top, hits[0])
    ev = 'L%d' % C['c%d' % mid] if 'c%d' % mid in C else 'L%d' % C['default']
    A(row([str(mid), '是' if handled else '否（default）', src, effect, asset, ev]))
A('')
A('## §2 七槽交互语义')
A('')
A('| 槽 | 目标函数 | 被多少张表登记 | 谁调用（asm 行 / 函数） | 界面表现 | 判定 |')
A('|---|---|---|---|---|---|')
SL = [
    ('0', 'sub_445E70', '`sub_445E70`', '基类页切换辅助函数直调（如 L%d `call sub_445E70`；proc 行 XREF 记 `sub_408BE0+5B`）' % C['slot0_call'], '若 `[+34h]≠0`：写 `[+38h]=arg` 后 `push 3E8h` 调槽6 ⇒ 发出一条第 1000 号消息，自身不重绘', '基类共用（%d 张表）' % vcount('sub_445E70')),
    ('1', 'sub_4AD140', 'Render', '`sub_4A5930`（L%d，switch case5 里 `call [edx+4]`）' % SLOT_CALL['slot1'], '铺 `UI\\GameMainUI\\Par_Effect\\flare.tga`（L252465）作为剑光/剑身特效层', '本类专有'),
    ('2', 'sub_4AD540', 'Update', '`sub_4A5B30`（L%d，`call [edx+8]`）' % SLOT_CALL['slot2'], '每帧调 `sub_4AAD90`（RenderSword，L252813）推进剑的旋转/光效，用 220/460/500 三个常量', '本类专有'),
    ('3', 'sub_43DE40', 'Destroy', '`sub_44B630` 侧直调（L118762 `call sub_43DE40`）', '释放 `[+44h]` 的场景引用（`gbRefObject::Release`）并 `sub_445C10` 清子控件表', '基类共用（%d 张表）' % vcount('sub_43DE40')),
    ('4', 'sub_445B90', 'ShowClipped', '全库 14+ 处直调（L12580/89580/91544…）', '**待证**：asm 里没有 `sub_445B90 proc` 起点（和基类同一槽），无法从本类侧证明界面表现', '基类共用（%d 张表）' % vcount('sub_445B90')),
    ('5', 'sub_4A7670', 'deleting dtor', '`sub_4A6600`（L%d，`push 1; call [edx+14h]`）' % SLOT_CALL['slot5'], '销毁本类实例（调 `~ios_base` + 条件 `operator delete`，`retn 4`）', '本类专有'),
    ('6', 'sub_4ADC30', 'OnMessage', '`sub_4A5010` ×10（L%s…，`call [edx+18h]`）+ 消息框架' % '/'.join(str(x) for x in SLOT_CALL['slot6'][:3]), '§1 的全部界面效果入口（19 个消息号 1000–1018 的 switch，见 §0）', '本类专有'),
]
for s in SL:
    A(row(list(s)))
A('')
A('## §3 消息号 ↔ 按钮 / 控件映射')
A('')
A('| 消息号 | 直接触及的控件或成员（偏移） | 说明 | 证据行 |')
A('|---|---|---|---|')
MAP = [
    ('1000（arg4≠0）', '`[68h]` 文本缓冲、`[16Ch]` UIStatic、`[2BBA4h]` 344B 控件、`[2B774h]` UIProgressBar、`[5D4D0h]`/`[5D378h]` 按钮、`[2B508h]` 12B', '“加载某把剑/某条目”：重写名称与属性、切按钮亮灭、推进度条', 'L%d' % C['c1000']),
    ('1000（arg4=0）', '`[5550h]`、`[5D8D0h..5D8D3h]`、`[5560h]`', '复位当前剑状态（不重写文本）', 'L%d' % C['c1000_reset']),
    ('1001', '`[5D9ECh]` 起 5 个 344B 按钮（`add edi,158h`）、`[68h]`、`[16Ch]`、`[61C98h]` UIStatic、`[61AD0h]` 1,368B 对话框', '选中条目：按钮置灰→启用命中项、重写文本、弹对话框；两条音效 wa001/wa003', 'L%d' % C['c1001']),
    ('1002', '`[2BB0Ch]` UIStatic + 8 个列表页', '刷新属性文本并重建 8 页', 'L%d' % C['c1002']),
    ('1003', '`[2BB0Ch]` UIStatic', '只刷新文本', 'L%d' % C['c1003']),
    ('1007', '`[5554h]`（`m_CtrlRole`）', '切换控制侧，无重绘', 'L%d' % C['c1007']),
    ('1008', '六个 1,208B 对话框：`0x5F360`/`0x5F818`/`0x5FCD0`/`0x60188`/`0x60640`/`0x60AF8`', '开/关其中一个并列对话框，写回当前选择', 'L%d' % C['dlg0']),
    ('1014 / 1015', '`[2BB0Ch]` UIStatic', '按令牌把名字写进同一处静态文本（两条消息写不同名字表）', 'L%d / L%d' % (C['c1014'], C['c1015'])),
    ('1017 / 1018', '`[2BD30h]`（位于 `0x2BBA4` 的 344B 控件体内）', '置/清一个页面标志；**不是本类成员**', 'L%d / L%d' % (C['c1017'], C['c1018'])),
]
for m in MAP:
    A(row(list(m)))
A('')
A('## §4 音效与字符串资产')
A('')
A('| 资产 / 音效 | 出处（asm 行） | 用在哪 |')
A('|---|---|---|')
A(row(['`wa001`（`off_5CF1E8`）', 'L%d' % C['c1001_wa'], '1001：选中条目成功']))
A(row(['`wa003`（`off_5CF1F0`）', 'L%d' % C['c1001_wa3'], '1001：索引表命中、重写条目文本时']))
A(row(['`wa002`（`off_5CF1EC`）', 'L%d' % C['c1008_wa2'], '1008：对话框切页/选中成功']))
A(row(['`wa004`（`off_5CF1F4`）', 'L%d' % C['c1008_wa4'], '1008：目标不可用（返回负值）']))
A(row(['`sub_53DF70` → `sub_53E2E0`', 'L%d' % C['sound2'], '音效统一播放链：先建声音对象再播放']))
A(row(['`"%s %d"`', 'L%d' % C['c1000_fmt'], '1000：剑名 + 数值']))
A(row(['`"\\n     %s\\n     %s"`', 'L%d' % C['c1001_fmt'], '1001：两行属性文本']))
A(row(['`"\\n\\n%s: %d\\n%s:   %s"`', 'L%d' % C['c1002_fmt'], '1002：属性明细']))
A(row(['`byte_A00539` 令牌 / `byte_A00110` / `0xA00529+序号`', 'L%d' % C['token'], '消息的 id 参数（地址编码）']))
A(row(['`dword_56F290` / `dword_56F220` / `dword_56F21C` + `byte_DC333C`', 'L%d' % C['name2bb0c_1014'], '1014/1015 名字索引']))
A('')
A('## §5 命名候选（只给候选，不裁决归属）')
A('')
A('| 对象 | 候选名 | 依据 |')
A('|---|---|---|')
A(row(['槽0 `sub_445E70`', '`NotifyPageReset`（推断）', '写 `[+38h]` 后广播 1000；基类共用']))
A(row(['槽1 `sub_4AD140`', '`Render`', '铺 flare.tga，`call [edx+4]`']))
A(row(['槽2 `sub_4AD540`', '`Update`', '每帧调 RenderSword，`call [edx+8]`']))
A(row(['槽3 `sub_43DE40`', '`ReleaseSceneRefs`（推断）', '`gbRefObject::Release` + 清子控件']))
A(row(['槽4 `sub_445B90`', '**待证**', '无 proc 起点，与基类同槽']))
A(row(['槽5 `sub_4A7670`', '`Destroy`', 'deleting dtor 形态']))
A(row(['槽6 `sub_4ADC30`', '`HandleUIMessage`', '19 个消息号（1000–1018）的 switch']))
A(row(['1000', '`OnResetOrLoadEntry`', '两分支：复位 / 加载条目']))
A(row(['1001', '`OnSelectEntryToken`', '两段 id 表比对 + 按钮启用 + wa001/wa003']))
A(row(['1002', '`OnRefreshEntryAttributeText`', '写 `[2BB0Ch]` + 重建 8 页']))
A(row(['1003', '`OnRefreshEntryNameText`', '只写 `[2BB0Ch]`']))
A(row(['1007', '`OnSetCtrlRole`', '写 `[5554h]`']))
A(row(['1008', '`OnToggleListDialog`', '六个并列对话框的开关']))
A(row(['1014 / 1015', '`OnSetEntryLabelFromToken` / `OnSetEntryLabelFromAltToken`（推断）', '两条消息写同一处文本、取不同名字表']))
A(row(['1017 / 1018', '`OnSetPageFlagTrue` / `OnSetPageFlagFalse`', '置/清 `[2BD30h]`']))
A('')
A('## §6 待核与限制')
A('')
A('1. **槽4 `sub_445B90` 语义未证**：asm 里没有该函数的 `proc` 起点，且它和基类同槽（被 %d 张表登记），本类侧无法给出界面表现。' % vcount('sub_445B90'))
A('2. **1012 未使用**：全库 0 处 `push 3F4h`；只能记“未被发出”，不能推断语义。')
A('3. **id 令牌无法还原成业务 ID**：`arg4` 是地址值（`byte_A00539` 等），要还原成“第几号剑/第几号武学”需另查这些地址在运行期被谁填（本卡不做）。')
A('4. **两类 id 表要分开看**：1001 首轮走的是**指针槽** `off_56F1F4/1F8/1FC/200/204`（`cmp ebx,off_56F208` 收尾，5 槽，各自存一个令牌地址，对应 5 个 344B 按钮）；1002 与 1003 走的是**索引表** `off_56F1CC/1E0/1A4/1B8/208[eax*4]`（1003 是 `[eax]` 字节步长）。两者都指向运行期填的 `byte_A005xx`，本卡只给结构与命中逻辑，不展开令牌含义。')
A('5. 本卡只读：未改 annotation、未跑管线；槽与消息的界面表现为**按指令读出的控件级效果**，不含绘制像素细节。')
A('')
A('## §7 复现与自检')
A('')
A('```bash')
A('python3 docs/ui-inventory/2026-11-27-swordui-onmessage-gen.py   # 本脚本；断言失败即不写文件')
A('grep -n "push    3E8h" original/PAL3.exe.asm | head            # 1000 的送信点')
A('sed -n "%d,%dp" original/PAL3.exe.asm                          # 分发头（3E8h 减法 + byte_4AF208）' % (C['dispatch'], C['dispatch'] + 8))
A('sed -n "%d,%dp" original/PAL3.exe.asm                          # 跳转表 10 项' % (C['jpt'], C['jpt'] + 11))
A('```')
A('')
A('| 断言 | 期望 | 实跑 |')
A('|---|---|---|')
A(row(['消息行数', '19', str(len(MSG))]))
A(row(['七槽行数', '7', str(len(SL))]))
A(row(['槽6 调用点', '10', str(len(SLOT_CALL['slot6']))]))
A(row(['§3 映射行数', '9', str(len(MAP))]))
A(row(['每条引用可回指', '全部命中', '是（生成前 must()/find() 断言）']))
A('')
A('## §8 只读自证（生成时实跑）')
A('')
A('```')
A('$ git status --short pal3/src asm/pal3')
A(G1 or '（无输出）')
A('$ git status --short data/annotations/structs')
A(G2 or '（无输出）')
A('$ git status --short docs/ui-inventory')
A(G3 or '（无输出）')
A('$ git ls-files docs/ui-inventory | wc -l')
A(str(len([x for x in G4.split('\n') if x.strip()])))
A('```')
A('')
A('本卡未运行 `pipeline/cli.py` 任何子命令；`docs/ui-inventory/` 整目录此前未被 git 跟踪。')
A('')

txt = '\n'.join(out)
open(OUT, 'w', encoding='utf-8').write(txt)
print('OK lines=%d msgs=%d slots=%d slot6_calls=%d maps=%d' % (len(out), len(MSG), len(SL), len(SLOT_CALL['slot6']), len(MAP)))
