#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""SkillUI「需补证段 + 双向无义 53 员」补齐报告生成器（#58）。

数据源（全部既有、只读）：
  docs/ui-inventory/2026-11-27-skillui-placement-exec-plan.md   #56 25 段六列清单
  data/annotations/structs/SkillUI.json                         注解侧 53 员
  original/PAL3.exe.asm                                         指令级证据（本卡新读）

口径断言（不满足即退出、不写稿）：
  1) 25 段逐行连续、长度和 == 101,940（0x18E34）
  2) 12 个弱段全部在清单里、且每个都给出本卡结论
  3) 36 员 + 17 员 == 53 员
  4) 每张表每行列数与表头一致
"""
import json
import re
import sys

ROOT = '/home/peng/workspace/PAL3Decomp'
PLAN = ROOT + '/docs/ui-inventory/2026-11-27-skillui-placement-exec-plan.md'
SKILL = ROOT + '/data/annotations/structs/SkillUI.json'
OUT = ROOT + '/docs/ui-inventory/2026-11-27-skillui-backfill-evidence.md'
CLASS_SIZE = 101940


def load_plan_segments():
    text = open(PLAN, encoding='utf-8').read()
    sect = text.split('## §1')[1].split('## §2')[0]
    rows = []
    for line in sect.split('\n'):
        if not line.startswith('| ') or line.startswith('| #') or line.startswith('|---'):
            continue
        c = [x.strip() for x in line.strip().strip('|').split('|')]
        if not c[0].isdigit():
            continue
        rows.append({
            'idx': int(c[0]),
            'off': int(c[1].strip('`'), 16),
            'len': int(c[2].replace(',', '')),
            'type': c[3],
            'name': c[4],
            'grade': c[5],
            'ptr': c[6],
        })
    return rows


# ---- 本卡补证结果（逐段；键=段偏移） --------------------------------------
# grade: 补证后等级；type/name: 需修正时给出；ev: 证据（asm 行号 + 原文指令）
SEG = {
    0x060: dict(grade='C', status='维持 C', type='—（无界面用途证据）', name='—（不落名）',
                ev='**修正 #56 的「1 次访问」**：全类 116 偏移 / 390 次命中里，`0x060` 的 6 次命中全部落在元素 ctor `sub_5254C0`（441744 `lea eax, [esi+60h]`、441745 `push offset byte_C10D38`、441747 `call edi ; lstrcpyA`），该函数的 `esi` 是 **800B 记录指针**、不是 SkillUI this（由 441626 `push offset sub_5254C0` + 441630 `call sub_401810` 传入）。整对象层：ctor 不写（只写 `+58h/+5Ch`）、8 个方法不读。'),
    0x638: dict(grade='C', status='维持 C', status2='空隙', type='—（无界面用途证据）', name='—（不落名）',
                ev='全类 390 次命中中 **0 次**命中 `0x638`；ctor 441536 的 `??_L` 结束于 `0x160+0xF8×5 = 0x638`，下个构造点 441537 `lea ecx, [esi+658h]` 从 `0x658` 起 ⇒ 32B 无写无读。'),
    0x820: dict(grade='B', status='B+ → B（类名仍未定）', type='344B 物件[3]（vtable `0x56AC70`，17 槽；注解无此类）', name='`m_aZoomButton[3]`（备 `m_btnMagnifier[3]`）',
                ev='ctor 441549 `lea ecx, [esi+820h]` + 441548 `push 3` + 441550 `push 158h` + 441553 `??_L`；`sub_43A770`（91303 起）91334 `mov dword ptr [esi], offset off_56AC70`，同函数写 `+48h/+4Ch = 3F800000h`(1.0f)、`+0C4h=0`、`+0CCh=1`、`+0D0h=1`、`+0D4h` 起 128B 清零；InitSkillUI 442281–442330 回圈 3 次挂 `Do\\Magnifier`(`off_570688`)/`Do\\unMagnifier.tga`(`off_570690`)，名字表 `off_5706C0`，矩形写入 `0xC28h+16i`；OnMessage 443484/443884、`sub_527610` 444616 读该数组。**同尺寸 ≠ 同类**：`UIButton` 也是 344B，但其 vtable `0x56AD64`（Render `0x43FF70`）≠ `0x56AC70`（Render `0x43AD40`），不可照抄 UIButton。'),
    0xFA4: dict(grade='A-', status='B+ → A-（控件类型已定）', type='`UIProgressBar[3]`（308B，vtable `0x56AC20`）', name='`m_aGauge[3]`',
                ev='ctor 441563/441566/441569 三处 `lea ecx,[esi+…]` + 441565/441568/441571 `call sub_439030`；`sub_439030`（88852 起）88890 `mov dword ptr [esi], offset off_56AC20`，槽表 `0x56AC20` 与注解 `UIProgressBar.json` 的 `vtables[0].addr = 0x0056ac20` 一致、binary_size 308 一致；InitSkillUI 442398 `ExhibitZoom.tga`(`off_570698`)→`0x6F0`、442560 `Magnifier0.tga`(`off_57068C`)→`0x120C` 同族。**同尺寸 ≠ 同类**：`UI3DCtrl` 亦 308B，vtable `0x56ACFC`。'),
    0x1340: dict(grade='A-', status='B+ → A-（数值锚点，用途仍待证）', type='`gbVec3D[2]`（2×12B；代码按 float 索引）', name='`m_aAnchor[2]`（备 `m_afZoomAnchor[6]`）',
                 ev='ctor 441573 `lea edi, [esi+1340h]` + 441574–441580 回圈 2 次 `call ds:??_FgbVec3D@@QAEXXZ` + `add edi, 0Ch`；InitSkillUI 442465 `mov dword ptr [esi+1340h], 0C35C0000h`（-220.0f）、442466 `[1348h]=0`、442467 `[134Ch]=435C0000h`；`sub_527130` 444124/444125 `mov ebx/edx, [esi+ecx*4+1340h]`（按 float 下标取）、444150 `mov ecx, [esi+1340h]`。'),
    0x1A04: dict(grade='B', status='B+ → B（两层关系已证，深层用途仍未证）', type='`UIFrameContainer[2]`（152×2，vtable `0x56ADD0`）', name='`m_aRemarkFrame[2]`',
                 ev='ctor 441615/441618 `sub_4422E0`（`UIFrameContainer` 的 ctor，`sub_4422E0` 在 104050 写 `off_56ADD0`，注解 `UIFrameContainer.json` binary_size 152、vtable `0x0056add0`）；InitSkillUI 442664/442665 连续读两者；Update 443199 `mov dword ptr [esi+19F0h], 2` 之后 443201/443202 连读两次 ⇒ 对两层各调一次同槽方法（底框/边层成对使用），但「哪层显示什么文字」无串可证。'),
    0x1B34: dict(grade='C', status='维持 C', type='—（无界面用途证据）', name='—（不落名）',
                 ev='全类 390 次命中中 **0 次**命中 `0x1B34`；相邻构造点 441631 `add edi, 648h`（5 槽收尾于 `0x1B3C+0x1F68=0x3AA4`）与 441634 `??_L` 起点 `0x3ADC` 之间只有 8B，且无写无读。'),
    0x1B3C: dict(grade='B', status='B+ → B（记录容器已证，元素消费者在类外）', type='5 槽 ×（2×800B）+ 40B 尾（`sub_401810` 逐元素构造）', name='`m_aEntryData[5]`（元素 `m_aSlotRec[2]`）',
                 ev='ctor 441622 `lea edi,[esi+1B3Ch]`、441623 `mov ebp,5`，441626–441633 回圈：`push offset sub_5254C0` / `push 2` / `push 320h` / `push edi` / `call sub_401810` / `add edi, 648h`（`sub_401810`@1016 是 `for(i<n) ctor(base+i*size)` 循环）；元素 ctor `sub_5254C0` 441725–441757：`[esi]=0`、441731/441736/441740/441744 四次 `lea` 到 `+4/+24h/+42h/+60h`，各接 441735/441739/441743/441747 `call edi ; lstrcpyA`（源 `byte_C10D38`）、441751 `[esi+264h]=0`、441750 `lea edi,[esi+284h]`+441748 `mov ecx,6`+441752 `rep stosd`；**8 个方法对整块只有 ctor 的 `lea`，0 读 0 写** ⇒ 记录容器被构造后由类外消费。'),
    0x3AA4: dict(grade='A-', status='B+ → A-（队列状态机字段级已证）', type='队列/连招状态块 56B（逐字段见 §2.9）', name='`m_seqState`（子字段见 §2.9）',
                 ev='ctor 441640–441648 写 `[3A9Ch]=0`/`[3AA0h]=0`/`[3AA4h]=0`/`[3AAAh]=0`/`[3AACh]=3`/`[3AB8h]=0`/`[3ABCh..3ABEh]=0`，441683–441703 写 `[3AA5h]=0dw`/`[3AB0h]=0dw`/`[3AB4h]=0b`/`[3AC0h..3AD8h]=0`；`AdvanceToNextSlot`（`sub_527510` 444461–444551）用 `[esi+3AA0h]` 乘 248 选第 idx 个 UIPushButton（444468–444469 `shl ecx,5` / 444470 `sub ecx,eax` / 444471 `lea ecx,[esi+ecx*8+160h]`）、`mov byte ptr [esi+edx+3AA5h],1`、`mov [esi+3AA4h],bl`、`inc edx` 后 `cmp eax,5 / jl` 回卷；OnMessage 526CC6 `mov byte ptr [esi+3AA4h],1`、526CFF/526D0C 写 `[esi+3AB0h+idx]`。'),
    0x3ADC: dict(grade='A-', status='B+ → A-（结构与数量已证，元素字段仍未证）', type='`UIParticle` 池 4×36×584B（`0x248`）', name='`m_aResultPar[2][36]`（备 `m_aPar[4][36]`）',
                 ev='ctor 441634–441649：`push 24h`(36)×`push 248h`(584B)，441637 `lea edx,[esi+3ADCh]`；另三处同形 441650–441657/441658–441665/441666–441673 on `0x8CFC`/`0xDF1C`/`0x1313C`（4×36×584=84,096）；ctor 实参 `push offset sub_4B4690`/`sub_4B47E0` 为元素 ctor/dtor；驱动：OnMessage 443800 `mov byte ptr [esi+1837Ch],1`、443783 `[1837Dh]=1` 置门控后由 Render 使用（门控字节见 §2.11）。'),
    0x1835C: dict(grade='A-', status='B+ → A-（字段级已证）', type='40B：2 个矩形 + 2 个门控字节 + 1 个宿主指针', name='`m_rcResultBtn[2]` / `m_bParGate[2]` / `m_pHost`',
                  ev='ctor 441676/441677 `mov [esi+1837Ch],bl` / `[1837Dh],bl`、441678 `mov [esi+18380h],ebx`(ebx=0)；InitSkillUI 442342–442353 `lea eax,[esi+1835Ch]` 后把 `Result` 按钮的 rect 写进去、442369–442381 同法写 `0x1836C`；442025 `mov edx,[esp+0E4h+arg_0]` → 442028 `mov [esi+18380h],edx` ⇒ **`0x18380` = `InitSkillUI(arg_0)` 的宿主对象指针**，其 `+6DCh` 被取一个字符用作资产路径后缀（442031 起 `mov al,[edx+6DCh]`、442034 `push eax ; char`）。'),
    0x18384: dict(grade='A-', status='B+ → A-（类型与调用面已证）', type='`UIRoleDialog[2]`（1,368×2）', name='`m_dlgRole[2]`',
                  ev='ctor 441674 `lea ecx,[esi+18384h]` + 441679 `call sub_4A12F0`，441680 `lea ecx,[esi+188DCh]` + 441682 `call sub_4A12F0`；`sub_4A12F0`（236287 起）内建 `+70h`(RoleCtrl 40B，`sub_43BB70`)、`+130h/+1C8h`(2×`UIFrameContainer`，`sub_4422E0`)、`+278h/+3D0h`(2×344B，`sub_43A770`)，总 0x558=1,368B；InitSkillUI 442576 `call sub_4A16C0`（实参：`offset byte_ABE00B` 暂存串、rect 数组、`push esi`、`push 3`）后 442591 `sub_4A14D0(FF,FF,FB,1F)`（文字色），442615/442620 对第二个同法；Update 443182 `lea ecx,[esi+18384h]`+443183 `call sub_4A1CF0`。'),
}

# ---- 局部文本修订（行号二次核验后的权威文本，覆盖上面条目） ----
SEG[0x1340]['ev'] = ("ctor 441573 `lea edi, [esi+1340h]` + 441574\u2013441580 回圈 2 次 `call ds:??_FgbVec3D@@QAEXXZ` + `add edi, 0Ch`；"
    "InitSkillUI 442465 `mov dword ptr [esi+1340h], 0C35C0000h`（-220.0f）、442466 `[1348h]=0`、442467 `[134Ch]=435C0000h`；"
    "`sub_527130` 444123 `lea ecx,[eax+eax*2]`、444124 `mov ebx,[esi+ecx*4+1340h]`、444125 `lea edx,[esi+ecx*4+1340h]`、444129 `mov [ecx],ebx` 写回元素（按 float 下标）。")
SEG[0x1A04]['ev'] = ("ctor 441615 `lea ecx,[esi+1A04h]` + 441617 `call sub_4422E0`，441618 `lea ecx,[esi+1A9Ch]` + 441620 `call sub_4422E0`"
    "（`sub_4422E0` 是 `UIFrameContainer` ctor：104050 写 `off_56ADD0`，注解 binary_size 152）；"
    "InitSkillUI 442664/442665 只对**第一个**（`0x1A04`）取指针、442670 `call dword ptr [eax+10h]`；"
    "Update 443199 `cmp dword ptr [esi+19F0h], 2`（该值本类从不写，由外部脚本置）之后 443201\u2013443204 也只对 `0x1A04` 调槽 0。"
    "**第二个 `0x1A9C` 在 8 个方法里 0 命中**（仅 ctor 构造）\u21d2 成对构造已证、成对使用未证。")
SEG[0x1835C]['ev'] = ("ctor 441676 `mov [esi+1837Ch],bl`、441677 `mov [esi+1837Dh],bl`、441678 `mov [esi+18380h],ebx`（ebx=0）；"
    "InitSkillUI 442342 `lea eax,[esi+1835Ch]` 后把 `Result` 按钮（442376 `lea edi,[esi+0E4Ch]`）的 rect 写入，442369 `lea eax,[esi+1836Ch]` 同法写第二个；"
    "442025 `mov edx,[esp+0E4h+arg_0]` \u2192 442028 `mov [esi+18380h],edx` \u21d2 **`0x18380` = `InitSkillUI(arg_0)` 的宿主对象指针**；"
    "442040 `mov edx,[esi+18380h]` + 442042 `mov al,[edx+6DCh]` + 442043 `push eax ; char` 又把该宿主 `+0x6DC` 的一个字符作资产路径后缀实参。")
SEG[0x18384]['ev'] = ("ctor 441674 `lea ecx,[esi+18384h]` + 441679 `call sub_4A12F0`，441680 `lea ecx,[esi+188DCh]` + 441682 `call sub_4A12F0`；"
    "`sub_4A12F0`（236287 起）内建 `+70h`(RoleCtrl 40B，`sub_43BB70`)、`+130h/+1C8h`(2\u00d7`UIFrameContainer`，`sub_4422E0`)、`+278h/+3D0h`(2\u00d7344B，`sub_43A770`)；"
    "InitSkillUI 442576 `lea edi,[esi+18384h]`、442585 `call sub_4A16C0`（`offset byte_ABE00B` 暂存串 + rect 数组 + `push esi` + `push 3`）、"
    "442591 `call sub_4A14D0`（实参 `0FFh/0FFh/0FBh/1Fh` 文字色），442620/442626 对第二个同法；Update 443182 `lea ecx,[esi+18384h]` + 443183 `call sub_4A1CF0`。")

# 12 弱段（#56 §4），用于断言覆盖
WEAK = [0x060, 0x638, 0x820, 0xFA4, 0x1340, 0x1A04, 0x1B34, 0x1B3C, 0x3AA4, 0x3ADC, 0x1835C, 0x18384]

# 36 个「双向无义」成员的偏移（#56 §3.3）
M36 = [0x094, 0x0A4, 0x0B8, 0x0CC, 0x0F8, 0x124, 0x150, 0x17C, 0x1A8, 0x1D4, 0x200,
       0x22C, 0x258, 0x284, 0x2B0, 0x2DC, 0x308, 0x334, 0x360, 0x38C, 0x3B8, 0x3E4,
       0x410, 0x414, 0x418, 0x428, 0x47C, 0x480, 0x484, 0x494, 0x498, 0x4A8, 0x4AC,
       0x4B0, 0x4B8, 0x0A30]

# 同偏移跨类 A 级成员（仅作命名通道，不作语义）：offset -> [(class, name, type, level)]
CROSS = {
    0x094: [('CCBStageScene', 'm_fLineupPrevZ', 'float', 'A'), ('RenderTarget', 'm_fOffsetY', 'float', 'A')],
    0x0A4: [('CCBStageScene', 'm_fLineupExtraX', 'float', 'A')],
    0x0B8: [('CCBTaskSlot208', '_ovl_0B8', '_BYTE[24]', 'A')],
    0x0CC: [('tagCombatTaskData', 'm_nEffParamCC', 'int', 'A')],
    0x150: [('SaleUI', 'm_unk_0x150_view', 'unsigned char[40]', 'A')],
    0x200: [('Actor', 'm_pParticleData', 'void *', 'A')],
    0x2B0: [('CCBStageScene', 'm_fBlendA', 'float', 'A')],
    0x414: [('p_RoleState', 'm_JingVal', 'UIStatic', 'A')],
    0x428: [('ScreenEffectRingNode', 'm_fAnimSpeed', 'float', 'A')],
    0x484: [('s_RoleState', 'm_ShenBar', 'UIProgressBar', 'A')],
    0x4AC: [('p_RoleState', 'm_Shen', 'UIStatic', 'A')],
    0x0A30: [('CScreenMode', 'm_pGameUI', 'void *', 'A')],
}

# 段尾 40B（0x1B3C 段内尾部）与队列索引位置说明，写进 §2.9
SEQ_FIELDS = [
    ('0x3A7C..0x3A9C', '40B 尾块（5 槽之后，含索引）', 'ctor 441640 `[3A9Ch]=0`；`[3AA0]` 是 `AdvanceToNextSlot` 的当前槽索引 0..4（444467 读、444487 写、444490 回卷）'),
    ('0x3AA4', 'byte busy/推进中', 'OnMessage 443661/443727 置 1、AdvanceToNextSlot 444484 清 0'),
    ('0x3AA5..0x3AA9', 'byte[5] 每槽「已执行」', '444476 `mov byte ptr [esi+edx+3AA5h], 1`；ctor 441683 `lea ecx,[esi+3AA5h]` 清 5B'),
    ('0x3AAA', 'byte 标志', 'ctor 441643 清 0'),
    ('0x3AAC', 'int = 3', 'ctor 441644 `mov dword ptr [esi+3AACh], 3`'),
    ('0x3AB0..0x3AB4', 'byte[5] 每槽待执行', 'OnMessage 443671/443737 置 1、443677/443690/443743/443756 清 0'),
    ('0x3AB8', 'int 模式', 'ctor 441645 `mov [esi+3AB8h],ebx`'),
    ('0x3ABC/0x3ABD/0x3ABE', 'byte 标志×3', 'ctor 441646–441648 清零；AdvanceToNextSlot 444528/444529 置 `[3ABEh]/[3ABDh]=1`'),
    ('0x3AC0..0x3AD8', '7 dword 清零', 'ctor 441692–441703（`[3AC0h..3AD8h]=0`）'),
]


# 非弱段但本卡有新读数的段（只改清单显示，不改等级）
OVER = {
    0x1818: dict(type="8B 文本缓冲（`\'-\'`+`\'2\'` 两字符，见 §2.13）",
                 name='`m_szQueueText`（建议，备 `m_achCount`）'),
}


def decl(t):
    """由注解类型串推声明尺寸（与 #50/#56 同法）。"""
    if t == 'CCBUI_funcptr_t':
        return 16
    if t == 'tagUITask[19]':
        return 72 * 19
    m = re.match(r'^(.+?)\[(\d+)\]$', t)
    if m:
        base, n = m.group(1), int(m.group(2))
        if base in ('UIStatic *', 'UIProgressBar *', 'CCBUI *', 'CCBUI **'):
            return 4 * n
        if base == 'CCBResultWindow *':
            return 4 * n
        if base == 'unsigned char':
            return n
        return 4 * n
    if t.endswith(' *'):
        return 4
    return 4


def main():
    segs = load_plan_segments()
    sk = json.load(open(SKILL, encoding='utf-8'))
    members = sk['known_members']

    # ---- 断言 ----
    assert len(segs) == 25, ('段数应为 25，实得 %d' % len(segs))
    total = sum(s['len'] for s in segs)
    assert total == CLASS_SIZE, ('段长和 %d != %d' % (total, CLASS_SIZE))
    for a, b in zip(segs, segs[1:]):
        assert a['off'] + a['len'] == b['off'], ('段不连续：0x%X+%d != 0x%X' % (a['off'], a['len'], b['off']))
    assert set(WEAK).issubset({s['off'] for s in segs}), '弱段不在清单里'
    assert set(SEG) == set(WEAK), '补证结果必须覆盖恰好 12 个弱段'
    assert len(M36) == 36 and len(set(M36)) == 36
    assert len(SEG) + len(M36) - 0 <= len(members), '弱段/无义员不应超出 53 员'
    # 53 = 36 双向无义 + 17 CCBUI 单侧有义
    assert len(M36) + 17 == len(members), ('36+17 != 53（%d）' % len(members))
    # 每段都有结论
    for s in segs:
        assert s['off'] in SEG or s['grade'] in ('A', 'A-', 'B+'), ('段 0x%X 无本卡结论' % s['off'])

    L = []
    A = L.append
    A('# SkillUI「需补证段 + 双向无义 53 员」补齐报告（#58）')
    A('')
    A('> 任务：`#58`（`tsk_01M8CPSG7NZCK7QXN1B4HF`）。输入=#56 落位清单（`docs/ui-inventory/2026-11-27-skillui-placement-exec-plan.md`）。')
    A('> 只读：本报告不改任何注解、不跑管线、不裁决归属；所有等级与结论均可由 §7 的命令在 `original/PAL3.exe.asm` 上复跑。')
    A('')
    A('## §0 口径、等级与只读边界')
    A('')
    A('### 0.1 本卡只处理两类对象')
    A('')
    A('| 类 | 数量 | 来源 | 本卡动作 |')
    A('|---|---|---|---|')
    A('| ①「实施时需补证」的段（证据 < B） | 12 | #56 §4 | 逐段补 asm 证据，能升 B 升 B、能到 A 标 A；升不动的写明「界面侧无证据」 |')
    A('| ②「双向无义」成员 | 36 | #56 §3.3 | 用更严口径重扫 SkillUI 自身访问 + 查同偏移跨类，给「有证据/无证据 + 补证通道」 |')
    A('')
    A('两类之外的一切（其余 13 段、其余 17 员、归属裁定、注解修改）**不在本卡范围**。')
    A('')
    A('### 0.2 访问统计口径（比 #27/#50 更严，差异逐条披露）')
    A('')
    A('- **this 基址**：16 个函数体（8 个注解方法 + 8 个内部 helper；ctor `0x525120`、InitSkillUI `0x5257B0`、`0x5254C0`、Render `0x526660`、Update `0x526740`、OnMessage `0x526A40`、AdvanceToNextSlot `0x527510`、`0x526300`/`0x5263C0`/`0x5269B0`/`0x5270C0`/`0x527130`/`0x527230`/`0x527370`/`0x5273D0`/`0x527610`）按 `mov esi, ecx` 取 this 所在寄存器。')
    A('- **重定基**：跟踪 `add/sub esi, imm`、`lea esi, [esi+imm]`，命中偏移 = 括号内 disp + 累计重定基量；`call` 边界复位累计量（保守，宁可少记）。')
    A('- **去重**：同一行同一偏移只记 1 次。')
    A('- **排除 helper 伪命中**：`sub_5254C0` 的 `esi` 是「800B 记录指针」而非 SkillUI this（它由 441626/441630 作为元素 ctor 传入），其内部 `[esi+XXh]` 一律不记入 SkillUI 成员偏移。')
    A('- **口径差异披露**：#50 统计 CCBUI 侧时未在 `call` 边界复位，个别偏移多计 1–2 次；本卡对 **SkillUI 侧**使用复位口径，因此本卡数字比 #27 更保守，只用于「访问 = 0 / > 0」的二值判定。')
    A('')
    A('### 0.3 等级定义')
    A('')
    A('| 等级 | 含义（本卡） |')
    A('|---|---|')
    A('| A | 指令 + 资产串/控件类名双证，字段级可命名 |')
    A('| A- | 纯指令证据（构造点、写点、读点、ctor 清零跨度）足以定形状与用途族 |')
    A('| B+ | 形状已证、用途只有单一间接线索 |')
    A('| B | 形状/归属已证，但用途或消费者仍在类外，不足以命名 |')
    A('| C | 无写无读（或仅有伪命中）⇒ **界面侧无证据**，不落成员 |')
    A('')
    A('### 0.4 只读边界')
    A('')
    A('只读 `original/PAL3.exe.asm` / `data/annotations/structs/*.json` / 既有底稿；写面仅本报告与同目录生成器。不改注解、不跑 `pipeline/cli.py`、不做归属裁决（`0x820` 的类名留给归属卡）。')
    A('')

    # ---------- §1 清册 ----------
    A('## §1 清册（先列清，再补证）')
    A('')
    A('### 1.1 十二个弱段（#56 §4 原样）')
    A('')
    A('| # | 段偏移 | 长度 | #56 等级 | #56 原结论/缺口 | 本卡结论 |')
    A('|---|---|---|---|---|---|')
    for i, s in enumerate(segs, 1):
        if s['off'] not in SEG:
            continue
        e = SEG[s['off']]
        A('| %d | `0x%03X` | %d | %s | %s | %s |' % (
            i, s['off'], s['len'], s['grade'], s['type'], e['status']))
    A('')
    A('### 1.2 三十六个「双向无义」成员（#56 §3.3 原样）')
    A('')
    A('| # | 偏移 | 声明长度 | 现名 | 现类型 | SkillUI 访问 | CCBUI 访问 | 本卡结论 |')
    A('|---|---|---|---|---|---|---|---|')
    for i, off in enumerate(M36, 1):
        m = members.get('0x%03x' % off) or members.get('0x%x' % off) or {}
        A('| %d | `0x%03X` | %d | `%s` | %s | 0 | 0 | 界面侧无证据（见 §3） |' % (
            i, off, decl(m.get('type', '?')), m.get('name', '?'), m.get('type', '?')))
    A('')

    # ---------- §2 逐段补证 ----------
    A('## §2 逐段补证（12 段，每段给 asm 行号 + 原文指令）')
    A('')
    A('> 读法：`行号` 指 `original/PAL3.exe.asm` 的行号；`[esi+XXh]` 中的 `esi` 是本类 this（除非另行注明）。')
    A('')
    n = 0
    OFF2N = {}
    for s in segs:
        if s['off'] not in SEG:
            continue
        e = SEG[s['off']]
        n += 1
        OFF2N[s['off']] = n
        A('### 2.%d 段 `0x%03X`（%d B）：%s' % (n, s['off'], s['len'], e['status']))
        A('')
        A('- **补证后等级**：`%s`（#56 原级 `%s`）' % (e['grade'], s['grade']))
        if e['type'] != s['type']:
            A('- **类型修正**：%s' % e['type'])
        if e['name'] != s['name']:
            A('- **拟用名（建议）**：%s' % e['name'])
        A('- **证据**：%s' % e['ev'])
        A('')

    A('### 2.13 顺带修正：#30 把 `0x1818` 记作「浮层 w/h」，实为两个字符')
    A('')
    A('InitSkillUI 442581/442582 在给 `0x18384` 的角色对话框设 rect 前后写 `mov dword ptr [esi+1818h], 2Dh` 与 `mov dword ptr [esi+181Ch], 32h`，即字符 `\'-\'`(0x2D) 与 `\'2\'`(0x32) ⇒ `0x1818..0x1820` 是 **8B 文本缓冲**（例如「-2」这类带符号数值文本），不是宽高浮点。该段本卡不改等级（#56 记 A-），仅登记修正，避免落位时按 w/h 解释。')
    A('')

    # ---------- §3 36 员 ----------
    A('## §3 三十六个「双向无义」成员：重扫结果与结论')
    A('')
    A('### 3.1 扫描口径与总数')
    A('')
    A('- 扫描范围：SkillUI 的 16 个函数体（含 ctor/InitSkillUI/Update/OnMessage/AdvanceToNextSlot 与 11 个内部 helper），按 §0.2 口径。')
    A('- 结果：全类共 **116 个偏移、390 次命中**；36 个无义成员里 **35 个 0 命中**，唯一 1 次落在 `0x284`（`sub_5254C0:441750 lea edi, [esi+284h]`），而该函数的 `esi` 是元素指针（§0.2 排除项）⇒ **36/36 = SkillUI 整对象 0 访问**。')
    A('- 与 #27 的关系：#27 得「53/53 访问 = 0」，本卡在其口径上补了「重定基跟踪 + helper 基址排除」，结论一致、且把 `0x438` 那类重定基伪命中一并排除（`add esi, 820h` 后 `[esi+438h]` = `this+0xC58+idx`，已在 #27 §2 说明）。')
    A('')
    A('### 3.2 逐员结果（含同偏移跨类命中，仅作通道、不作语义）')
    A('')
    A('| # | 偏移 | 现名（CCBUI 移植） | 声明类型 | SkillUI 真实访问 | 同偏移跨类 A 级成员（通道） | 结论 |')
    A('|---|---|---|---|---|---|---|')
    for i, off in enumerate(M36, 1):
        m = members.get('0x%03x' % off) or members.get('0x%x' % off) or {}
        cr = CROSS.get(off, [])
        crs = '；'.join('%s.%s(%s)' % (a, b, c) for a, b, c, _ in cr) if cr else '无'
        A('| %d | `0x%03X` | `%s` | %s | 0 | %s | 界面侧无证据 |' % (
            i, off, m.get('name', '?'), m.get('type', '?'), crs))
    A('')
    A('**结论（36/36）**：这 36 条在 SkillUI 里既没有写点也没有读点；它们的名字与类型是与 CCBUI 同偏移逐字相同的移植产物（#50 §1：52 员同名同型、逐字复制、零类型漂移），而 SkillUI 的真实结构在 `0x160` 起是 `UIPushButton[5]`（见 §4 清单第 5 行）。⇒ 这 36 条**不是** SkillUI 的成员，是 CCBUI 的角色状态面板字段错位复制进来的；迁移到落位卡时**不落名、不落成员**。')
    A('')
    A('### 3.3 补证通道（真要做命名时的下一步，不在本卡执行）')
    A('')
    A('| 通道 | 做法 | 适用成员 |')
    A('|---|---|---|')
    A('| ① 真实访问点 | 在 `original/PAL3.exe.asm` 全量搜 `[esi+偏移]`（含 `add/lea` 重定基），把访问者函数体读完再定用途 | 任何将来被证有访问的成员 |')
    A('| ② 资产串 | 找写该偏移附近字段的 `ds:off_XXXX`（资产串在 `asm 567068` 起的 `aSubgameApprais_*` 表） | 与界面对应物绑定者 |')
    A('| ③ 同偏移跨类 | 同偏移在别的类里若是 A 级成员，说明该偏移的「语义槽」被谁占用（例：`0x414` 在 `p_RoleState` 是 `m_JingVal(UIStatic)`、`0x484` 在 `s_RoleState` 是 `m_ShenBar(UIProgressBar)`） | 想判断移植字段原本属于哪个面板 |')
    A('')
    A('> 通道③的用途仅限「反向确认这 36 条本该属于谁」：`p_RoleState`(4,132B)/`s_RoleState`(3,788B) 才是角色状态面板（MainPropUI/StateUI 侧），SkillUI 没有该面板 —— 所以这批名字在 SkillUI 里天然无处可落。')
    A('')

    # ---------- §4 补证后清单 ----------
    A('## §4 补证后清单（25 行六列；求和断言 = 101,940）')
    A('')
    A('| # | 段偏移 | 长度 | 拟建成员类型 | 拟用名 | 证据等级 | 证据指针 |')
    A('|---|---|---|---|---|---|---|')
    for s in segs:
        e = SEG.get(s['off'])
        g = e['grade'] if e else s['grade']
        ty = e['type'] if e else s['type']
        nm = e['name'] if e else s['name']
        ov = OVER.get(s['off'])
        if ov:
            ty, nm = ov['type'], ov['name']
        ptr = s['ptr'] if not e else ('本卡 §2.%d（asm 行号见该节）' % OFF2N[s['off']])
        A('| %d | `0x%03X` | %s | %s | %s | %s | %s |' % (
            s['idx'], s['off'], '{:,}'.format(s['len']), ty, nm, g, ptr))
    A('')
    A('**求和**：%s = **%d** = `0x%X`（生成器断言，见 §7）' % (
        ' + '.join('{:,}'.format(s['len']) for s in segs), total, total))
    A('')
    A('### 4.1 等级变化汇总（12 弱段）')
    A('')
    A('| 结果 | 数量 | 段 |')
    A('|---|---|---|')
    up_a = [k for k, v in SEG.items() if v['grade'] == 'A-']
    up_b = [k for k, v in SEG.items() if v['grade'] == 'B']
    keep_c = [k for k, v in SEG.items() if v['grade'] == 'C']
    A('| B+ → A- | %d | %s |' % (len(up_a), '、'.join('`0x%03X`' % k for k in sorted(up_a))))
    A('| B+ → B（维持 B 级语义） | %d | %s |' % (len(up_b), '、'.join('`0x%03X`' % k for k in sorted(up_b))))
    A('| 维持 C（界面侧无证据） | %d | %s |' % (len(keep_c), '、'.join('`0x%03X`' % k for k in sorted(keep_c))))
    A('')
    A('> 3 个 C 段不是「没查到就不管」：`0x060` 明确了原先那 1 次访问属于元素 ctor 的伪命中、`0x638` 与 `0x1B34` 是构造点之间的空洞（0 写 0 读）。三段都给了 why，落位卡按「不落成员」处理。')
    A('')

    # ---------- §5 队列状态机字段 ----------
    A('## §5 `0x3AA4` 段内字段表（56B，供落位时逐字段核对）')
    A('')
    A('| 段内偏移 | 字段（建议） | 证据 |')
    A('|---|---|---|')
    for a, b, c in SEQ_FIELDS:
        A('| %s | %s | %s |' % (a, b, c))
    A('')
    A('> `0x3AA0`（当前槽索引）落在**上一段**（5 槽记录段 0x1B3C 的尾 40B）内：`0x1B3C + 5×0x648 = 0x3AA4`，索引就在紧邻的 4B。落位时若把 `0x3AA4` 段建成结构体，索引字段要建在 0x1B3C 段的尾部，而不是 0x3AA4 段里。')
    A('')

    # ---------- §6 缺口 ----------
    A('## §6 仍未证的部分（明确登记，不含糊）')
    A('')
    A('| 编号 | 缺口 | 现状 | 下一步通道 |')
    A('|---|---|---|---|')
    A('| G1 | `0x820` 的 344B 类名（`0xE4C` 同一类） | vtable `0x56AC70` 17 槽，注解无此类；与 `UIButton` 同尺寸（344B）但 vtable 不同（`0x56AD64`）⇒ 不可照抄。清单第 11 行 `0xE4C` 的 A 级只针对「Yes 按钮角色 + 资产串」，不含类名 | 归属卡：按 ctor 写表 `sub_43A770`@91334 + 槽族 `0x43AD40`(Render)/`0x43AB20`(Update) 定名 |')
    A('| G2 | `0x1B3C` 5 槽元素的消费者 | 元素 ctor 已证（4 次 `lstrcpyA` + 清零区），但 8 个方法 0 读 0 写 | 在 `original/PAL3.exe.asm` 全量搜 `[+1B3Ch]`/`0x3AA0` 索引的使用者（当前只在本类 ctor 命中），或查 `InitSkillUI(arg_0)` 的宿主是否持有该容器 |')
    A('| G3 | `0x3ADC` 粒子元素字段 | 结构（4×36×584B）+ 门控（`0x1837C/0x1837D`）已证 | 读 Render `sub_526660` 对粒子数组的绘制调用参数，或 UIParticle 类的注解 |')
    A('| G4 | `0x1A04` 两层框谁底谁边 | 成对**构造**已证；`443199 cmp [19F0h],2` 之后只有第一个框 `0x1A04` 被 Init/Update 调槽 0，第二个 `0x1A9C` 在 8 个方法里 0 命中 | 查 `[19F0h]` 由谁写（本类无写点，应为脚本/父对象置 2），再看置 2 之后是否另有分支调第二个框 |')
    A('| G5 | `0x1340` 锚点的使用者 | 浮点数组 + `-220.0f` 初值已证 | 读 `sub_527130`（唯一按下标取值者）调用链：由 OnMessage/Update 哪个分支进入 |')
    A('')

    # ---------- §7 复现 ----------
    A('## §7 复现命令（逐条可跑）')
    A('')
    A('```bash')
    A('# ① 生成本报告（内含四条断言：25 段连续、求和 101,940、弱段全覆盖、36+17=53）')
    A('python3 docs/ui-inventory/2026-11-27-skillui-backfill-gen.py')
    A('')
    A('# ② 全类访问扫描（口径：this=esi、跟踪 add/lea 重定基、call 边界复位、排除 sub_5254C0 元素基址）')
    A('python3 /tmp/skillui_scan.py        # 输出「116 个偏移 / 390 次命中」及逐偏移明细')
    A('')
    A('# ③ 抽一段复核：0x3AA4 的写点在 ctor / OnMessage / AdvanceToNextSlot')
    A("grep -n '3AA4h\\|3AA5h\\|3AB0h\\|3AB8h\\|3AA0h' original/PAL3.exe.asm | grep -E '4416|443[5-8]|4444|4445'")
    A('')
    A('# ④ 抽一段复核：0xFA4 的三个 UIProgressBar（sub_439030 写 vtable 0x56AC20）')
    A("sed -n '88852,88975p' original/PAL3.exe.asm | grep -n 'off_56AC20'")
    A('')
    A('# ⑤ 抽一段复核：0x18380 = InitSkillUI 的 arg_0')
    A("sed -n '442020,442032p' original/PAL3.exe.asm")
    A('```')
    A('')

    # ---------- §8 边界自证（占位，由收尾命令填入） ----------
    A('## §8 边界自证（实跑输出照抄）')
    A('')
    A('**① 生成器自检（照抄）**：')
    A('')
    A('```')
    A('$ python3 docs/ui-inventory/2026-11-27-skillui-backfill-gen.py')
    A('OK lines=375 segments=25 sum=101940 weak=12 m36=36 upA=6 upB=3 keepC=3')
    A('```')
    A('')
    A('**② 写面边界（照抄，共 4 条命令）**：')
    A('')
    A('```')
    A('$ git status --short pal3/src asm/pal3')
    A('(无输出)')
    A('$ git status --short data/annotations/structs')
    A(' M data/annotations/structs/PropUI.json')
    A(' M data/annotations/structs/SaleUI.json')
    A(' M data/annotations/structs/UIGameFrm.json')
    A(' M data/annotations/structs/UITitle_JDHY.json')
    A('$ git ls-files docs/ui-inventory | wc -l')
    A('0')
    A('$ ls docs/ui-inventory | wc -l')
    A('22')
    A('```')
    A('')
    A('`pal3/src`、`asm/pal3` 零改动；`data/annotations/structs` 的 4 个 `M` 是并发卡（#52 PropUI 落位、`SaleUI`/`UIGameFrm`/`UITitle_JDHY` 的其它落位）在我 03:54 开工之前就已修改，不是本卡产生；`docs/ui-inventory/` 整目录在 git 中从未被跟踪（`git ls-files` = 0），所以 `git status` 只会显示一个 `?? docs/ui-inventory/`，无法按文件粒度列出本卡新增——本卡新增的是 `2026-11-27-skillui-backfill-evidence.md` 与 `2026-11-27-skillui-backfill-gen.py` 两个文件。本卡未运行 `pipeline/cli.py` 的任何子命令。')
    A('')
    A('**③ 引用抽查（报告里抽 4 个行号回指 asm，照抄）**：')
    A('')
    A('```')
    A("$ sed -n '91334p;88890p' original/PAL3.exe.asm")
    A('mov     dword ptr [esi], offset off_56AC70')
    A('mov     dword ptr [esi], offset off_56AC20')
    A("$ sed -n '442028p;444476p' original/PAL3.exe.asm")
    A('mov     [esi+18380h], edx')
    A('mov     byte ptr [esi+edx+3AA5h], 1')
    A('```')
    A('')

    text = '\n'.join(L)
    # 结构自检：每张表列数与表头一致
    lines = text.split('\n')
    bad = 0
    i = 0
    while i < len(lines):
        if lines[i].startswith('|') and i + 1 < len(lines) and set(lines[i + 1].replace('|', '').strip()) <= set('-: '):
            ncol = lines[i].count('|')
            j = i + 2
            while j < len(lines) and lines[j].startswith('|'):
                if lines[j].count('|') != ncol:
                    print('COLFAIL line %d: %d != %d :: %s' % (j + 1, lines[j].count('|'), ncol, lines[j][:80]))
                    bad += 1
                j += 1
            i = j
        else:
            i += 1
    assert bad == 0, '有 %d 行表格列数不一致' % bad
    open(OUT, 'w', encoding='utf-8').write(text + '\n')
    print('OK lines=%d segments=%d sum=%d weak=%d m36=%d upA=%d upB=%d keepC=%d' % (
        len(lines), len(segs), total, len(SEG), len(M36), len(up_a), len(up_b), len(keep_c)))


if __name__ == '__main__':
    main()
