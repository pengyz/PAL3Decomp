# A 类洞第 2 批（#331）：再落 14 处语义成员

日期：2026-12-03
写域：`data/annotations/structs/LineupUI.json`、`StateUI.json`、`ScriptVM.json` + 本文
基线：`data/status/probe_census.json`（本批开工时）ok=171 / fail_own=58 / sum(errors)=571
结论：落 14 个成员，`check` 0 new + 19 frozen，`binary_size` 全部未改；gap 字节 −69B，条目数 +1（切分裂，见 §5）。

## 1 候选表（#319 A 表剔 #323 已落后按命中数取前 20；长度/证据函数取自 `docs/audit/2026-12-03-hole-ab-census.md`）

| # | 类 | 洞 | 长度(B) | 命中 | 证据函数（A 表定位站点） | 本批 |
|---|----|----|------|------|--------------------------|------|
| 1 | CCBStage | 0xa8-0xa4128 | 671872 | 2631 | `CCBStage::CheckValid(int)@0x0040d010` | 未落：写点跨多子对象/数组，语义未证 |
| 2 | CEffMgr | 0x0-0x91c | 2332 | 620 | `CEffMgr::UpdateTimedTrigger(float)@0x004b7340` | 未落：vptr/子对象混排 |
| 3 | UIScene | 0xd4-0x158 | 132 | 586 | `sub_0043BCE0@0x0043bce0` | 未落：数组 + 字符串混排，未证 |
| 4 | ScriptVM | 0x24-0xa0 | 124 | 408 | `ScriptVM::ExecuteBlock(void)@0x00424c20` | **落 6 个**（0x38 撤，见 §4） |
| 5 | UIRoleSelectDialog | 0x360-0x820 | 1216 | 372 | `UIRoleSelectDialog::CreateDialog(int,void *,int,char *)@0x00451980` | 未落：多子对象，类型未证 |
| 6 | PropUI | 0x64bc-0x6950 | 1172 | 209 | `PropUI::ShowCategory0(uchar)@0x0045b200` | 未落：元素布局未证 |
| 7 | CCBStage | 0x48-0x58 | 16 | 166 | `CCBStage::GetActiveTaskCount(void)@0x004d1ef0` | 未落：写点未定位到本类 |
| 8 | RoleSystem | 0x196c-0x21f4 | 2184 | 134 | `RoleSystem::UpdatePosition(void)@0x004122c0` | 未落：大数组，边界未证 |
| 9 | CCBRoleState | 0x68-0x84 | 28 | 118 | `sub_00457070@0x00457070` | 未落：成员语义不足 |
| 10 | UIScenePanel | 0x58-0x158 | 256 | 117 | `UIScenePanel::Render(void)@0x0043ad40` | 未落：结构未证 |
| 11 | CCBUIPanel | 0x58-0x168 | 272 | 96 | `CCBUIPanel::InitPanel(void)@0x004462c0` | 未落：结构未证 |
| 12 | LineupUI | 0x1118-0x1128 | 16 | 92 | `LineupUI::RebuildSystemPage(void)@0x004826a0` | **落 4 个**（RECT） |
| 13 | StateUI | 0x11b0-0x11c0 | 16 | 86 | `StateUI::RebuildNavPage(void)@0x00484810` | **落 4 个**（RECT） |
| 14 | UISceneFrm | 0xb30-0xcd8 | 424 | 82 | `sub_004590D0@0x004590d0` | 未落：16B 语义未证 |
| 15 | ScriptVM | 0xac-0xdc | 48 | 82 | `ScriptVM::ExecuteBlock(void)@0x00424c20` | 未落：48B 无写点证据 |
| 16 | MainEquipUI | 0x31d24-0x33070 | 4940 | 68 | `MainEquipUI::InitMainEquipUI(int)@0x00479890` | 未落：邻类边界未证 |
| 17 | Camera | 0x198-0x220 | 136 | 58 | `Camera::Camera(gbGfxManager *)@0x0041be80` | 未落：矩阵/结构未证 |
| 18 | ScriptVM | 0x104-0x31c | 536 | 54 | `ScriptVM::ExecuteBlock(void)@0x00424c20` | 未落：大缓冲，未证 |
| 19 | SwordUI | 0x2bcfc-0x2bd34 | 56 | 52 | `SwordUI::Update(int,int)@0x004ad540` | 未落：邻类边界未证 |
| 20 | UIFrameContainer | 0x7c-0x98 | 28 | 42 | `sub_004422E0@0x004422e0`（ctor） | 未落：值全 0/常量，语义未证（见 §6） |

## 2 落地证据（14 条，全部 A 级、`name_note` 已写入 JSON）

### 2.1 LineupUI：`m_rc` 后 16B RECT（0x1118-0x1128）

反编译 `LineupUI::RebuildSystemPage` 用 `*((_DWORD *)&stp_Effect + 38..41)` 填四值，并
`UIWnd::SetRect(..., (tagRECT *)&stp_Effect + 1)`，即 stp_Effect+0x1118 起是 tagRECT。
写点：
- `0x48276a` 起填矩形，`0x482780  mov DWORD PTR [esi+0x111c], ebx`
- `0x48278c  mov DWORD PTR [esi+0x1120], 0x94`
- `0x48279f  mov DWORD PTR [esi+0x1124], ecx`

| 偏移 | 名字 | 类型 | 证据 |
|------|------|------|------|
| 0x1118 | m_nEffectRectLeft | int | 上述 +38 dword / SetRect 基址 |
| 0x111c | m_nEffectRectTop | int | 0x482780 |
| 0x1120 | m_nEffectRectRight | int | 0x48278c（0x94=148 宽） |
| 0x1124 | m_nEffectRectBottom | int | 0x48279f |

### 2.2 StateUI：`m_unk_0x1118` 后 16B RECT（0x11b0-0x11c0）

反编译 `StateUI::RebuildNavPage` 用 `*((_DWORD *)&m_unk_0x1118 + 38..41)` 填四值，并
`UIWnd::SetRect(..., (tagRECT *)&m_unk_0x1118 + 1)`。
写点：`0x4848f0 [esi+0x11b4]`、`0x4848fc [esi+0x11b8]=0x94`、`0x48490f [esi+0x11bc]`。

| 偏移 | 名字 | 类型 |
|------|------|------|
| 0x11b0 | m_nNavRectLeft | int |
| 0x11b4 | m_nNavRectTop | int |
| 0x11b8 | m_nNavRectRight | int |
| 0x11bc | m_nNavRectBottom | int |

### 2.3 ScriptVM 命令参数块（0x24-0xa0，落 6 个）

| 偏移 | 名字 | 类型 | 证据 |
|------|------|------|------|
| 0x28 | m_vCmdMovePos | gbVec3D | `0x424ef0/0x424ef9/0x424f02` 连写 0x28/0x2c/0x30；decomp `(&m_nTodo_20+2..4)` 传 SetMoveTarget/GetRolePtr |
| 0x44 | m_vCmdPathEnd | gbVec3D | `0x424da2 fstp [esi+0x44]`、`0x424daa/0x424db3`；decomp `(&m_nTodo_20+9)` 作路径终点 Normalize |
| 0x50 | m_bCmdExecState | unsigned char | `0x424ccd mov al,[esi+0x50]`；`0x424cf0 mov BYTE [esi+0x50],4`，取 0..4 |
| 0x54 | m_nCmdTargetIndex | int | `0x424dce mov [esi+0x54],eax`；与 GetRolePtr/SetMoveTarget 角色下标同用 |
| 0x58 | m_nCmdScriptId | int | `0x425809 cmp DWORD [esi+0x58],3`；decomp 作命令分支键 |
| 0x5c | m_pCmdVisNode | gbVisNode * | `0x424cd8/0x424ce6/0x424d13 mov ecx,[esi+0x5c]`；decomp 调 gbVisNode::SetTimeScale 与虚槽24 |

## 3 落地前后（编译/注解）

| 项 | 前 | 后 |
|----|----|----|
| check | 0 new + 19 frozen | `0 new errors + 19 frozen(advisory), 110 warnings — PASS` |
| binary_size | LineupUI 162772 / StateUI 171244 / ScriptVM 888 | 同左（未改） |
| apply/export | — | `tools/run_apply_export_idalib.py` RC=0（907 structs/67 enums） |
| codegen | — | `codegen all --skip-probe` 生成完成；`codegen_invariant_lint.py` OK |
| probe all | ok171/fail58/sum571 | `2026-12-03T02:25:47` ok178/fail51/imported0/sum480（并发任务也在改树，非本卡单独归因） |

## 4 已知边界：ScriptVM 0x38 会触发不变量

原计划 15 条含 `0x38 m_vCmdPathStart(gbVec3D)`。落地后 `codegen_invariant_lint` 报：

```
[I1] reg_ 标量声明被当指针用: 1
     pal3/src/Misc/ScriptVM.cpp:718  reg_EDI (deref)
reg_ptr_use: 0 -> 1 (+1)
```

生成代码在该成员处形成 `v72 = *(reg_EDI - 1)`（Hex-Rays 寄存器伪变量被解引用）。
删除该条后 lint `OK（无新增不变量破坏）`。结论：**该区间补成员会改寄存器分配，属“补了会破坏字节级”的洞；同类先跑 `python3 tools/codegen_invariant_lint.py` 预检**。

## 5 gap 两口径（lead 2026-12-03 裁 A：字节为主判据，条目数只报）

### 5.1 条目数（副判据，不设门槛）

```
$ grep -rh '_gap_' pal3/src --include=*.h | wc -l
1165
```
基线为 1164 → **+1**。原因：ScriptVM 原 `0x24-0xA0` 一个 124B 洞，被 6 个成员切成
`0x24[4] + 0x34[16] + 0x51[3] + 0x60[64]` 四个空隙（另含 0x51 的 3B 对齐残），条目由 1 变 4；
LineupUI/StateUI 两个 16B 洞清零（各 −1）。净 +1 是**成员切分造成的条目分裂**，不是空洞增加。

### 5.2 声明字节（主判据）

```
$ python3 - <<'PY'
import re,glob
tot=cnt=0
for f in glob.glob('pal3/src/**/*.h',recursive=True):
    for line in open(f,errors='ignore'):
        m=re.search(r'char (_gap_[0-9A-Fa-f]+)\[(\d+)\]',line)
        if m: cnt+=1; tot+=int(m.group(2))
print(cnt,tot)
PY
1155 139448
```
本批前 = 139517B（= 当前 139448 + LineupUI/StateUI 各16 + ScriptVM 124−87=37），
**−69B**；三个目标洞均已由成员覆盖或剩余间隙缩小：
- ScriptVM 0x24-0xA0：124B → 87B（−37B）
- LineupUI 0x1118-0x1128：16B → 0
- StateUI 0x11b0-0x11c0：16B → 0

## 6 未落地原因（摘）

- **UIFrameContainer 0x7c-0x98**：ctor `0x4422e0` 写 `[esi+0x7c/0x80/0x84/0x88]=0`、`[0x8c]=1`、`[0x90]=0x114`、`[0x94]=-1`，值语义（宽度？样式？）无消费点，硬命名会伪造语义；暂不落。
- **CCBStage 0x48-0x58（166 命中）**：写点未定位到 `ann_class=CCBStage` 的函数（同偏移在 ScriptVM/其它类出现），需按 ctor 归属先证再落。
- 其余大洞同 §1“未落”列，均为“多子对象/数组边界/类型未证”，不硬填。

## 7 复跑命令

```
python3 pipeline/cli.py check
python3 tools/run_apply_export_idalib.py
python3 pipeline/cli.py codegen all --skip-probe
python3 tools/codegen_invariant_lint.py
python3 pipeline/probe_compile.py all
python3 - <<'PY'   # gap 字节
import re,glob
tot=cnt=0
for f in glob.glob('pal3/src/**/*.h',recursive=True):
    for line in open(f,errors='ignore'):
        m=re.search(r'char (_gap_[0-9A-Fa-f]+)\[(\d+)\]',line)
        if m: cnt+=1; tot+=int(m.group(2))
print(cnt,tot)
PY
```

tree_sha（当前生成树，排除 `_manifest.json`）：`b24721ff42c74a4713eb71f7618efd9cd17d626313406189b5482b5a177a0f73`。
