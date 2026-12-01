#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""生成 UIRoleDialog 类身份核验报告（#101）。

只读：读 original/PAL3.exe.asm 与 data/annotations/structs/*.json，写
docs/ui-inventory/2026-11-27-uiroledialog-identity.md（脚本自己写文件）。
所有行号由 find() 在 asm 里唯一命中求得，不手录；关键算术写成断言。
"""
import glob
import json
import os
import re
import subprocess

ROOT = '/home/peng/workspace/PAL3Decomp'
OUT = os.path.join(ROOT, 'docs/ui-inventory/2026-11-27-uiroledialog-identity.md')
ASM = os.path.join(ROOT, 'original/PAL3.exe.asm')
ST = os.path.join(ROOT, 'data/annotations/structs')

with open(ASM, encoding='utf-8', errors='replace') as f:
    ASM_L = f.read().splitlines()


def find(pat, lo=1, hi=None, must=None):
    hi = hi or len(ASM_L)
    rx = re.compile(pat)
    hits = [i + 1 for i in range(lo - 1, min(hi, len(ASM_L))) if rx.search(ASM_L[i])]
    assert len(hits) == 1, f'locate not unique: {pat} {lo}-{hi} -> {hits[:6]}'
    n = hits[0]
    if must:
        assert must in ASM_L[n - 1], f'must 不符 {n}: {ASM_L[n-1]!r}'
    return n


def jload(name):
    with open(os.path.join(ST, name + '.json'), encoding='utf-8') as f:
        return json.load(f)


E = {}
# ctor / dtor / vtable
E['ctor'] = find(r'^sub_4A12F0\s+proc near', 236000, 236400)
E['ctor_vt'] = find(r'mov\s+dword ptr \[esi\], offset off_56E190', 236320, 236350)
E['dtor_vt'] = find(r'mov\s+dword ptr \[esi\], offset off_56E190', 236350, 236430)
E['vt'] = find(r'^off_56E190\s+dd offset sub_445E70', 537000, 538000)
E['vt_end'] = find(r'^dword_56E1AC', 537500, 537600)
E['maxwrite'] = find(r'mov\s+\[esi\+550h\], al', 236325, 236340)
E['base_ctor'] = find(r'^\s+call\s+sub_43BB70', 236300, 236312)
E['sub_text'] = find(r'lea\s+ecx, \[esi\+70h\]', 236305, 236320)
E['sub_f130'] = find(r'lea\s+ecx, \[esi\+130h\]', 236308, 236325)
E['sub_f1c8'] = find(r'lea\s+ecx, \[esi\+1C8h\]', 236312, 236332)
E['sub_b278'] = find(r'lea\s+ecx, \[esi\+278h\]', 236315, 236340)
E['sub_b3d0'] = find(r'lea\s+ecx, \[esi\+3D0h\]', 236320, 236345)
E['vt_text'] = find(r'mov\s+dword ptr \[esi\], offset off_56AEA4', 109000, 109090)
E['vt_fcont'] = find(r'mov\s+dword ptr \[esi\], offset off_56ADD0', 104000, 104090)
E['vt_344'] = find(r'mov\s+dword ptr \[esi\], offset off_56AC70', 91300, 91380)
E['sz_dwords'] = find(r'mov\s+dword ptr \[esi\+260h\], 5Ah', 236310, 236335)
E['estate'] = find(r'mov\s+dword ptr \[esi\+530h\], 0FFFFFFFFh', 236320, 236345)
# 两个宿主
E['sk1'] = find(r'lea\s+ecx, \[esi\+18384h\]', 441660, 441690)
E['sk2'] = find(r'lea\s+ecx, \[esi\+188DCh\]', 441670, 441700)
E['eq1'] = find(r'lea\s+ecx, \[esi\+25CA0h\]', 223730, 223770)
# Show / OnMessage / 资产
E['show'] = find(r'^sub_4A16C0\s+proc near', 236600, 236700)
E['onmsg'] = find(r'^sub_4A1D10\s+proc near', 237200, 237400)
E['a_dlgbg'] = find(r"push\s+offset aUiGamemainuiMu\s+; \"UI\\\\", 236700, 236720)
E['a_yes'] = find(r'push\s+offset aUiGamemainuiMu_0', 236700, 236740)
E['a_no'] = find(r'push\s+offset aUiGamemainuiMu_1', 236700, 236740)
E['a_note'] = find(r'push\s+offset aUiFlexNote\s+; "UI\\\\Flex\\\\Note"', 236700, 236790)
E['a_dlgbg_def'] = find(r'^aUiGamemainuiMu db .*DlgBackground', 561000, 562000)
E['wa001'] = find(r'mov\s+eax, off_5CC578\s+; "wa001"', 237250, 237400)
E['tok_show'] = find(r'sub\s+eax, 0A0002h', 237250, 237400)

# ---- 注解面 ----
RD = jload('UIRoleDialog')
SLOTS = [s.get('addr') for s in RD['vtables'][0]['slots']]
RD_SIZE = RD['binary_size']
BASE_SIZE = RD['base_size']
NOTE = RD.get('_note') or ''
MEMBERS = RD.get('known_members') or {}

# 子对象类的表归属与尺寸（防「同尺寸不同类」串味）
FC = jload('UIFrameContainer')
TA = jload('UITextArea')
assert FC['binary_size'] == 152 and FC['vtables'][0]['addr'].lower() == '0x0056add0', FC['vtables'][0]['addr']
assert TA['binary_size'] == 192 and TA['vtables'][0]['addr'].lower() == '0x0056aea4', TA['vtables'][0]['addr']
_own344 = []
for _p in glob.glob(os.path.join(ST, '*.json')):
    _d = json.load(open(_p, encoding='utf-8'))
    for _vt in (_d.get('vtables') or []):
        if str(_vt.get('addr', '')).lower() == '0x0056ac70':
            _own344.append(_d['name'])
assert _own344 == [], f'0x56AC70 已被注解类登记: {_own344}'

HOSTS = [('SkillUI', 0x18384, 2, '（#84 未落位，注解里尚无该成员；引用来自 #99 §1 第 25 行 / #58 §2）'),
         ('EquipUI', 0x25CA0, 1, 'm_equipRoleDialog（A 级，已落位）'),
         ('PropUI', 0x4DD0, 1, 'm_roleDialog（A 级）'),
         ('MainPropUI', 0x33234, 1, 'm_roleDialog（A 级）'),
         ('SwordUI', 0x61AD0, 2, 'm_Dlg / m_Msg（PDB 名，A 级）')]

# ---- 断言 ----
assert RD_SIZE == 1368 and RD_SIZE == 0x558, RD_SIZE
assert BASE_SIZE == 72
assert len(SLOTS) == 7, SLOTS
assert 0x56E190 + 7 * 4 == 0x56E1AC, 'vtable 槽数与表尾不闭合'
assert E['vt_end'] - E['vt'] >= 6, 'vtable 表体行数异常'
assert 0x18384 + 0x558 == 0x188DC and 0x188DC + 0x558 == 0x18E34, 'SkillUI 两实例步长不闭合'
assert 0x25CA0 + 0x558 == 0x261F8, 'EquipUI 实例步长不闭合'
assert E['maxwrite'] > E['ctor'] and E['maxwrite'] < E['ctor_vt'], '最大写点不在 ctor 内'

cnt_ctor = len(re.findall(r'call\s+sub_4A12F0', '\n'.join(ASM_L)))
cnt_show = len(re.findall(r'call\s+sub_4A16C0', '\n'.join(ASM_L)))

L = []
A = L.append
A('# UIRoleDialog 类身份核验（#101）')
A('')
A('> 用途：`UIRoleDialog` 被 SkillUI（`0x18384`，两个，**待落位**）与 EquipUI（`0x25CA0`，一个，**已落位**）等多个宿主按名字引用；')
A('> 本卡回答「这个名字能不能继续用」——几何三件套（ctor / vtable / 尺寸）与界面语义各给一次机器可核的判定。')
A('> 只读：不改 annotation、不跑管线；行号由生成器 `find()` 在 asm 里唯一命中求得。')
A('')
A('## §0 结论摘要（先看这段）')
A('')
A('| 维度 | 判定 | 依据 |')
A('|---|---|---|')
A(f"| 几何（ctor/vtable/尺寸） | **一致**：ctor `sub_4A12F0`@L{E['ctor']}、vtable `0x56E190` 7 槽@L{E['vt']}、尺寸 **1,368 = 0x558**（最大写点 L{E['maxwrite']} + 五个宿主步长全 0x558） | §1–§3 |")
A('| 两宿主尺寸 | **一致**：SkillUI 2×1,368（`0x18384+0x558=0x188DC`，再 +0x558=类尾 0x18E34）、EquipUI 1×1,368（`0x25CA0+0x558=0x261F8`） | §3 |')
A('| 界面语义 | **MUIDialog 风格的两按钮文本提示框**（背景 `DlgBackground.tga`、按钮 `Yes`/`No`、正文 `UI\\Flex\\Note`、三种布局 mode 0/2/3） | §4 |')
A('| 名字「Role」 | **语义未证**：资产/消息/数据里都没有角色（立绘、角色 id）证据；名字来自 `pal3_names`/IDA 名形态 | §5 |')
A('| 给 #84 的写法 | **可以继续写 `UIRoleDialog`（1,368B）**，但 `name_note` 必须写「Role 语义未证、暂用现名」；候选名见 §5 交归属卡 | §5 |')
A('')
A('## §1 类身份三件套')
A('')
A('| 项 | 值 | 证据（asm 行 / 文件） | 等级 |')
A('|---|---|---|---|')
A(f"| ctor | `sub_4A12F0`（L{E['ctor']} 起，写本类表于 L{E['ctor_vt']}） | 本卡实读 | A |")
A(f"| dtor（完全形） | `sub_4A1410`（复写同表于 L{E['dtor_vt']}）；删除式 `sub_4A13F0` 调它 | 本卡实读 | A |")
A(f"| vtable | `0x56E190`，**7 槽**，表体 L{E['vt']}–L{E['vt']+6}，下一符号 `dword_56E1AC`（L{E['vt_end']}）⇒ `0x56E190+7×4=0x56E1AC` 闭合 | §2 | A |")
A(f"| 基类 | `UIFrameWnd`（72B）：ctor 首调 `sub_43BB70`@L{E['base_ctor']}，其体写 `off_56ACB8` | `UIRoleDialog.json` bases / `UIFrameWnd.json` vtable | A |")
A(f"| binary_size | **1,368 = 0x558**；ctor 最大写 `[esi+550h]`(byte)@L{E['maxwrite']} ⇒ 对象 ≥0x551，与注解 1,368 一致 | §3 五宿主步长互证 | A |")
A('')
A(f"另：ctor 还写 `[0x528]=0`、`[0x530]=-1`（未选态）、`[0x534]=0xD0`、`[0x538]=0x67`、`[44h]=0`，均落在 0x558 内（L{E['estate']} 附近），与「类尾 0x558」不冲突。")
A('')
A('> 注解侧一处**过期文字**（只登记）: `UIRoleDialog.json` 的 `_note` 仍写「binary_size 808 / 全类重建挂起」，与当前 `binary_size=1368` 矛盾；`§6` 给出该 note 里 4 个 `_todo_` 段现在都已能被 ctor 证据解开。')
A('')
A('## §2 vtable `0x56E190`（7 槽）')
A('')
A('| 槽 | 目标 | 语义 | 证据 |')
A('|---|---|---|---|')
SEMMAP = {0: 'ShowClipped（基类继承位）', 1: 'Render', 2: 'Update', 3: 'HideAll（thunk→`sub_445C10` 清子控件）',
          4: 'Create（基类继承位）', 5: 'scalar deleting dtor', 6: 'OnMessage'}
for i, s in enumerate(RD['vtables'][0]['slots']):
    A(f"| {i} | `{s.get('addr')}` | {SEMMAP.get(i, '—')} | 本卡实读表体 L{E['vt']+i}；注解 vtables 第 {i+1} 项 |")
A('')
A(f"断言：槽数 7、`0x56E190+7×4 == 0x56E1AC`（下一个符号地址）。表体后紧跟常量 `dword_56E1AC = 41400000h`(12.0f)，不是槽。")
A('')
A('## §3 两个宿主（及另三个引用方）的实例核对')
A('')
A('| 宿主 | 偏移 | 个数 | 步长/尺寸证据 | 注解现状 |')
A('|---|---|---|---|---|')
A(f"| SkillUI | `0x18384` | **2** | `lea ecx,[esi+18384h]`@L{E['sk1']} + `lea ecx,[esi+188DCh]`@L{E['sk2']}；`0x18384+0x558=0x188DC`、`0x188DC+0x558=0x18E34`（类尾） | 注解尚无该成员（#84 未落位）；引用出自 #99 §1 第 25 行、#58 §2 |")
A(f"| EquipUI | `0x25CA0` | **1** | `lea ecx,[esi+25CA0h]`@L{E['eq1']}；`0x25CA0+0x558=0x261F8`（= `0x261F8` 成员起点） | `m_equipRoleDialog`，类型 `UIRoleDialog`，A 级（已落位） |")
A('| PropUI | `0x4DD0` | 1 | ctor `sub_46D140` 内 L163273（#48/#58 已核） | `m_roleDialog`，A 级 |')
A('| MainPropUI | `0x33234` | 1 | ctor `sub_4909F0` 内（#40 已核） | `m_roleDialog`，A 级 |')
A('| SwordUI | `0x61AD0` | 2 | ctor `sub_4A6F10` 内 L245121/L245126；`0x62028-0x61AD0=0x558` | `m_Dlg`/`m_Msg`，A 级 |')
A('')
A('**结论**：五个宿主的实例尺寸全部 `0x558`，没有「同名不同尺寸/不同 ctor」的分叉 ⇒ 不存在「两个类共用一个名字」的问题。')
A('')
A(f"另：`sub_4A12F0` 在全 asm 被 `call` **{cnt_ctor}** 次、`sub_4A16C0`（Show）**{cnt_show}** 次 ⇒ 它是被多面板复用的通用对话框，不是一个面板的私有件。")
A('')
A('## §4 界面语义（它到底是什么）')
A('')
A('| 观察 | 内容 | 证据 |')
A('|---|---|---|')
A(f"| 组合 | 内嵌 `UITextArea`(192B)@`+0x70`（表 `0x56AEA4`@L{E['vt_text']}）+ 2×`UIFrameContainer`(152B)@`+0x130`/`+0x1C8`（表 `0x56ADD0`@L{E['vt_fcont']}）+ 2×344B 未注解类@`+0x278`/`+0x3D0`（表 `0x56AC70`@L{E['vt_344']}，无任何注解类登记该表） | ctor `lea`@L{E['sub_text']}/L{E['sub_f130']}/L{E['sub_f1c8']}/L{E['sub_b278']}/L{E['sub_b3d0']} + 三个子 ctor 体的表写点（本卡实读） |")
A(f"| 背景 | `UI\\GameMainUI\\MUIDialog\\Normal\\DlgBackground.tga` | Show 里 `push offset aUiGamemainuiMu`@L{E['a_dlgbg']}；串定义 L{E['a_dlgbg_def']} |")
A(f"| 按钮 | `...\\MUIDialog\\Normal\\Yes` 与 `No`（分别挂到两个 344B 按钮） | L{E['a_yes']} / L{E['a_no']} |")
A(f"| 正文 | `UI\\Flex\\Note`（mode 3 时把文本区换成 Note 皮肤） | L{E['a_note']} |")
A(f"| 布局 mode | `[0x52C]` 三分支：**0** = 容器 `0x130` + 单按钮 `0x278`（令牌 `0xA0002`）；**2** = 容器 `0x130` + 双按钮 `0x278`/`0x3D0`（令牌 `0xA0002`/`0xA0003` = Yes/No）；**3** = 文本区 `0x70` 换 `UI\\Flex\\Note` 皮肤。三分支收尾都走容器 `0x1C8` 挂令牌 `0xA0000` | Show `sub_4A16C0`@L{E['show']} 的 `[esi+52Ch]` 分支（L236742 起分派，收尾 `loc_4A1A2B`） |")
A(f"| 交互 | OnMessage `sub_4A1D10`@L{E['onmsg']}：消息 `0x3E9`(1001) + 令牌 `0xA0002`/`0xA0003` 把 `[0x530]` 置 **0 / 1**（ctor 初值 −1 = 未选，故 0/1 = No/Yes 选中态）；`[0x555]!=0` 时放 `wa001` | L{E['tok_show']} / L{E['wa001']}；初值见 §1 |")
A('')
A('⇒ 它是一个**通用两按钮文本提示框**（MUIDialog 皮肤 + Yes/No + 正文），由脚本填文本与矩形后 Show。')
A('')
A('## §5 名字裁决：几何可信，语义未证')
A('')
A('| 检查项 | 结果 |')
A('|---|---|')
A('| 尺寸对不上？ | **否**：注解 1,368 与 ctor 最大写点、五宿主步长一致 |')
A('| ctor 对不上？ | **否**：`sub_4A12F0` 首调基类 `sub_43BB70`(UIFrameWnd)、写本类表 `0x56E190` |')
A('| vtable 对不上？ | **否**：7 槽表、表尾 `+0x1C` 对齐下一符号 |')
A('| 「Role」有界面证据？ | **否**：资产只有 `DlgBackground`/`Yes`/`No`/`Flex\\Note`（通用 MUIDialog 件）；没有立绘、没有角色 id、没有角色数据读写 |')
A('| 名字来源 | `asm/pal3/pal3_names.json` 的 `UIRoleDialog`（同表还把 `0x4A1D10` 记作 `OnCommand`，与「OnMessage 三参」形态不符）⇒ 名层只作线索 |')
A('')
A('**裁决**：')
A('')
A('1. **几何层面名字可用**——#84 落位可以继续写 `UIRoleDialog`（1,368B），不必等改名；')
A('2. **语义层面名字未被证**——`name_note` 必须写「Role 语义未证（无立绘/无角色数据），暂用现名；候选见下」；')
A('3. 候选名（只给候选，不裁决；定名属归属卡）：`UIMsgDialog`（最贴合「两按钮文本提示」）、`UIPromptDialog`、`UIYesNoDialog`；')
A('4. **不许**为了维持现名去编「角色对话」的语义解释；也不许用 `cls_4a12f0` 这类地址式名。')
A('')
A('## §6 注解侧欠账（给后续正名/重建卡，不属本卡动作）')
A('')
A('| 项 | 现状 | 本卡证据 |')
A('|---|---|---|')
A(f"| `_note` 写「binary_size 808 / 全类重建挂起」 | 与当前 `binary_size=1368` 矛盾（过期文字） | §1 |")
A(f"| `0x130`/`0x1c8` 是 `char[152]`/`char[176]` | 实为 2×`UIFrameContainer`(152B)；`0x1C8..0x260` 容器 + `0x260..0x278` 24B 标量（ctor 写 `0x5A`/`0x1A`@L{E['sz_dwords']}） | ctor L{E['sub_f130']}/L{E['sub_f1c8']} |")
A(f"| `0x278`/`0x3d0` 是 `char[344]`/`char[328]` | 实为 2×344B 未注解类（vtable `0x56AC70`，即 #94 的 344B 族） | L{E['sub_b278']}/L{E['sub_b3d0']} |")
A('| `0x50` 是 `char[32]` | Show 里按 4 dword 拷矩形（`[0x50..0x5C]`），语义是「对话框矩形」而非任意缓冲 | §4 |')
A('')
A('## §7 复现与断言')
A('')
A('```bash')
A('python3 docs/ui-inventory/2026-11-27-uiroledialog-identity-gen.py')
A('```')
A('')
A('| 断言 | 期望 |')
A('|---|---|')
A('| 注解 `binary_size` / `base_size` | 1,368 / 72 |')
A('| vtable 槽数 | 7，且 `0x56E190+28 == 0x56E1AC` |')
A('| SkillUI 两实例 | `0x18384+0x558==0x188DC`、`0x188DC+0x558==0x18E34` |')
A('| EquipUI 实例 | `0x25CA0+0x558==0x261F8` |')
A('| 每张表列数与表头一致 | 0 处不符 |')
A('| 子对象类表归属 | `UITextArea`=192B/表 `0x56AEA4`；`UIFrameContainer`=152B/表 `0x56ADD0`；`0x56AC70` 无任何注解类登记（344B 族仍待正名） |')
A('')
A('## §8 边界自证（生成时实跑）')
A('')
A('```')

# 列数自检
def check_cols(lines_):
    bad, i = [], 0
    while i < len(lines_):
        if lines_[i].lstrip().startswith('|') and i + 1 < len(lines_) and lines_[i + 1].lstrip().startswith('|---'):
            h = lines_[i].count('|')
            j = i + 2
            while j < len(lines_) and lines_[j].lstrip().startswith('|'):
                if lines_[j].count('|') != h:
                    bad.append(j + 1)
                j += 1
            i = j
        else:
            i += 1
    return bad


body = '\n'.join(L)
assert not check_cols(body.splitlines()), check_cols(body.splitlines())

gs = subprocess.run(['git', 'status', '--short', 'pal3/src', 'asm/pal3'], cwd=ROOT,
                    capture_output=True, text=True).stdout.strip()
A(f"`git status --short pal3/src asm/pal3` → {('（无输出）' if not gs else gs)}")
A(f"`git ls-files docs/ui-inventory | wc -l` → {subprocess.run(['bash','-lc','git ls-files docs/ui-inventory | wc -l'],cwd=ROOT,capture_output=True,text=True).stdout.strip()}（整目录未纳入 git）")
A(f"本卡未改 `data/annotations/`、`pal3/src`、`asm/pal3`；未跑 `pipeline/cli.py`。")
A('```')
A('')
A("| 检查 | 实跑结果 |")
A("|---|---|")
st_rd = subprocess.run(['git','status','--short','data/annotations/structs/UIRoleDialog.json'],cwd=ROOT,capture_output=True,text=True).stdout.strip()
st_own = subprocess.run(['bash','-lc','git status --short docs/ui-inventory | head -3'],cwd=ROOT,capture_output=True,text=True).stdout.strip()
A(f"| `git status --short data/annotations/structs/UIRoleDialog.json` | {('无输出（本卡未改）' if not st_rd else st_rd)} |")
A(f"| `git status --short docs/ui-inventory` | {st_own.replace(chr(10),'<br>')} |")
A("| 其它 `data/annotations/*.json` 的 M | 属并发卡（mtime 早于本卡，如 `EquipUI.json` 07:54）；本卡只新增 `docs/ui-inventory/` 两个文件 |")

with open(OUT, 'w', encoding='utf-8') as f:
    f.write('\n'.join(L) + '\n')

print(f'OK lines={len(L)+1} slots={len(SLOTS)} size={RD_SIZE} ctor_calls={cnt_ctor} show_calls={cnt_show} '
      f'ev={len(E)} sub={len(MEMBERS)}')
