# 表 0x56AE10 中间类建档（#632）

日期：2026-12-10
执行：拆骨（agent-9）
任务：`tsk_01M9E4WCKW0CQR2JGAQB1S`（#632）
结论：**已建档 `UIPanel`（结构位名，非 PDB 证名），bases=`UIFrameContainer`，binary_size=180；C7 FROZEN 保持 0，check PASS；codegen/probe 两态已实测。**

> 命名说明：PDB 中没有与 180B 中间类对应的类名（见 §1），`UIPanel` 是按“表中位置 + 继承链 + 结构位”取的结构位名，不是声称 PDB 真名。字段/方法证据均来自 PAL3.exe 反汇编。

## 0. 结论摘要

| 项 | 结果 | 证据 |
|---|---|---|
| 表地址 | `0x56AE10`（7 槽，`0x56AE10..0x56AE2B`） | ctor 0x442E48 写 `mov DWORD PTR [esi],0x56AE10`；下一张表 0x56AE2C 属 CCBPanelSlot |
| ctor | `0x442E10`，0 参 thiscall | 首调 0x4422E0（UIFrameContainer ctor），尾 `ret` 无栈参清 |
| complete dtor | `0x442E80` | `mov DWORD PTR [ecx],0x56AE10; jmp 0x442390`（UIFrameContainer complete dtor） |
| deleting dtor | `0x442E60` | `call 0x442E80; test BYTE PTR [esp+8],1; call 0x541D10; ret 4` |
| 基类 | `UIFrameContainer`@0，base_size=0x98=152 | 0x442E13 call 0x4422E0；0x442390 链；成员从 +0x98 起 |
| binary_size | `0xB4`=180 | 基 152 + 新增 28；ctor 最大 dword 写 +0xB0，末端 +0xB4 |
| check | `0 new errors, 8 warnings — PASS` | 开工基线同为 0 new / 8 frozen；FROZEN 未增加（保持 0） |

## 1. 定名证据与不可命名分支

### 1.1 PDB/结构名核对

- `data/pdb/pdb_export.json` 中 180B 的类只有 `CCBResultWindow`（表 0x56AE84），与 0x56AE10 不是同一张表；没有第二个 180B 同名者。
- `CCBResultWindow` 自己的 ctor 是 `0x444A20`（`CCBResultWindow::CCBResultWindow`），不是 0x442E10；0x442E10 的表是 0x56AE10，0x444A20 的表是 0x56AE84，两者不同。
- 因此不能把 0x442E10 命名为 `CCBResultWindow`；历史注解把它挂在 `CCBResultWindow::ctor` 属误归属（本次已从 `CCBResultWindow.json` 删除该条目）。
- 结论：**该类不可用 PDB 名证名**，按项目规则取结构位名 `UIPanel`，并在 `bases_note` / `name_note` 中保留“结构位名、非 PDB 证名”的限定。

### 1.2 ctor 体语义

`_disasm_cache` 0x442E10 段（节选）：

```
0x00442E13  call 0x4422E0          ; UIFrameContainer ctor
0x00442E1A  mov dword ptr [esi+0xA4],0x3F000000
0x00442E24  mov [esi+0x98],eax     ; 0
0x00442E2A  mov [esi+0x9C],eax     ; 0
0x00442E30  mov [esi+0xA0],eax     ; 0
0x00442E36  mov [esi+0xA8],eax     ; 0
0x00442E3C  mov [esi+0xAC],al      ; 0
0x00442E42  mov [esi+0xB0],eax     ; 0
0x00442E48  mov dword ptr [esi],0x56AE10
0x00442E4E  mov dword ptr [esi+0x90],0x15
0x00442E55  ret
```

- 首调 0x4422E0 是 `UIFrameContainer` ctor（0x4422E0 写表 0x56ADD0），直接证明基类子对象在 +0。
- 0x442E48 写本类表 0x56AE10，证明 0x442E10 不是 UIFrameContainer 的 ctor 片段，而是本类 ctor。
- 尾 `ret`（不是 `ret N`）证明无栈参数，`__thiscall` 0 参。

### 1.3 调用点

| 调用点 | 上下文 | 说明 |
|---|---|---|
| `0x443193` | `CCBPanelSlot` ctor（0x443190）内 | `lea ecx,[esi]` + `call 0x442E10`，随后 0x443198 写 0x56AE2C ⇒ 中间类是 CCBPanelSlot 的基类子对象 |
| `0x4527DD` | `UIAnimateCtrlEX` ctor（0x452790）内 | 对 `this->m_ResultWnd` 子对象调用，证明可独立构造 |
| `0x52BAB5` | `UICoverFrm` ctor（0x52BA10）内 | 对 `this->m_Star[6]` 内嵌子对象调用 |

三处均为“对已分配子对象调用”，不是工厂/自由函数；支持“独立可构造类”。

## 2. dtor 对偶

### 2.1 complete `0x442E80`

```
0x00442E80  mov dword ptr [ecx],0x56AE10
0x00442E86  jmp 0x442390              ; UIFrameContainer complete dtor
```

- 先重置本类 vptr，再尾调基类 complete dtor ⇒ 标准 complete dtor 形态。
- 旧注解把 0x442E80 解释成 `sub ecx,0x48; jmp 0x442390` 调整 thunk，但原始字节是 `mov [ecx],0x56AE10`（写 vptr），不是 `sub ecx,0x48`；旧说法与字节矛盾，本次纠正。

### 2.2 deleting `0x442E60`

```
0x00442E63  call 0x442E80             ; complete
0x00442E68  test byte ptr [esp+8],1
0x00442E70  call 0x541D10             ; operator delete
0x00442E78  mov eax,esi
0x00442E7B  ret 4
```

- `ret 4` 的 1 个栈参数是删除式标志，符合 MSVC ??_G 形；与 complete 0x442E80 构成编译器产物对。
- 本类 complete 名 `~UIPanel`，deleting 名 `~UIPanel` + flags `dtor/deleting`，Role `scalar_deleting_dtor`。

## 3. 布局

| 偏移 | 名称 | 类型 | 证据 |
|---|---|---|---|
| +0x00 | vptr（基类子对象） | — | 0x442E48 写 0x56AE10 |
| +0x98 | `m_fRotAngle` | float | Render 0x442E90 读 `[esi+0x98]` 作为 `gbMatrixStack::Rotate` 实参；ctor 0x442E24 清零 |
| +0x9C | `m_nRotMode` | int | Render `cmp dword ptr [esi+0x9C],2; ja`（无符号 <=2 才旋转）；ctor 清零 |
| +0xA0 | `m_unk_A0` | int | ctor 0x442E30 清零，当前可见方法无消费 |
| +0xA4 | `m_unk_A4` | float | ctor 0x442E1A 写 `0x3F000000`=0.5f，当前无消费 |
| +0xA8 | `m_unk_A8` | int | ctor 0x442E36 清零，当前无消费 |
| +0xAC | `m_unk_AC` | unsigned char | ctor 0x442E3C 字节清零；+0xAD..+0xAF 对齐填充 |
| +0xB0 | `m_unk_B0` | int | ctor 0x442E42 dword 清零，最后一个成员写 |

`binary_size` 推导：

- `UIFrameContainer.binary_size = 152 (0x98)` 是基类末端（0x4422E0 链，见 `UIFrameContainer.json`）。
- 本类成员从 +0x98 起，最后一个 dword 成员 +0xB0 占 4B，末端 0xB4。
- ctor 的首个成员写 +0x98、最后 dword 写 +0xB0，中间没有空洞；0xB4 与基类 0x98 之差正好 28B，无重叠加成。
- 故 `binary_size = 180`。

方法：

| 地址 | 名称 | 属性 | 证据 |
|---|---|---|---|
| 0x442E10 | `UIPanel` | ctor | 见 §1.2 |
| 0x442E60 | `~UIPanel` | dtor+deleting | 见 §2.2 |
| 0x442E80 | `~UIPanel` | dtor/complete | 见 §2.1 |
| 0x442E90 | `Render` | vtable slot1 | 表 0x56AE10 slot1；体读 +0x98/+0x9C 并调 Rotate |
| 0x442FF0 | `Update` | vtable slot2/override | 表 0x56AE10 slot2；与基表 0x442AD0 不同，覆写 |

槽0/3/4/6 与 UIWnd/UIFrameContainer 根表同值，属继承槽，不重复认领（见 §4）。

## 4. bases 判定与 C10 说明

### 4.1 中间类 UIPanel 可加 bases

`UIPanel` 新增 `bases=[{"name":"UIFrameContainer","offset":0}]`、`base_size=152`，理由三条：

1. ctor 0x442E13 直接 `call 0x4422E0`（UIFrameContainer ctor）；
2. 0x442E48 写本类表之后，0x442390 是 UIFrameContainer complete dtor，dtor 链与 ctor 链闭合；
3. 本类成员从 +0x98 起，正好是 UIFrameContainer 的 binary_size 末端；+0x98..+0xB4 无与基类字段重叠。

`data/status/bases_adjudications.json` 已登记 `UIPanel` 条目（bases/ctor_evidence/dtor_evidence/verdict_by），check 的 C11 不再报错。

### 4.2 CCBPanelSlot 仍不建 bases（C10 边界）

`CCBPanelSlot` 表 0x56AE2C，ctor 0x443190；其成员当前从 +0x4 起（[0,0xB4) 是中间类/UIWnd 区暂存），若现在给它加 `bases=[UIPanel]`，基类 180B 会与既有 +0x4..+0xB3 字段大面积 C10 重叠。正确修法是后续把 [0,0xB4) 的暂存成员迁回中间类/UIWnd，再重排 CCBPanelSlot；本卡不越界做这个批量重排。

因此本卡对 CCBPanelSlot 只做**所有权纠正**：

- 删除重复认领的 `0x442FF0 Update` 与 `0x442420 HideAll`（均为 UIPanel/基类体，不是 CCBPanelSlot 自有）；
- 新增 `0x443190 CCBPanelSlot` ctor（0x443193 call 0x442E10，0x443198 写 0x56AE2C）；
- C7 对“槽值继承、本类 methods 无条目”的两个槽（0x442420、0x442FF0）走 `data/status/dossier_pending.json` 的 `shared_slot_entry_deleted` 官方挂账通道，注明 owner（0x442420 = **UIFrameContainer**，表 0x56ADD0 slot3、体 0x442420；0x442FF0 = UIPanel），不扩白名单、不伪造 methods。0x442420 的 owner 依据是“表槽+体”，不是 methods 已登记（UIFrameContainer.json 只有表槽、无 methods 条目），避免下一卡误当已发射。

## 5. 所有权纠正清单

| 文件 | 改动 | 理由 |
|---|---|---|
| `UIFrameContainer.json` | 删 `0x442E60/0x442E80` | 原注解把中间类 dtor 挂到 UIFrameContainer；字节显示 0x442E80 写 0x56AE10，不是 UIFrameContainer 表 |
| `CCBResultWindow.json` | 删 `0x442E10/0x443190` | 0x442E10 写 0x56AE10、0x443190 写 0x56AE2C，均非 CCBResultWindow 表 0x56AE84 |
| `CCBPanelSlot.json` | 删 `0x442FF0/0x442420`；加 `0x443190` | 0x442FF0 是 UIPanel Update；0x442420 是 UIFrameContainer 表 0x56ADD0 slot3 的 HideAll 体（释放 +0x70/+0x80/+0x88；UIFrameContainer.json 只有表槽、methods 未登记），0x443190 才是 CCBPanelSlot ctor |
| `UIPanel.json` | 新建 | 表 0x56AE10、ctor/dtor、bases、布局、方法 |

## 6. 检查与验证

### 6.1 基线（改前）

```
python3 pipeline/cli.py check
...
0 new errors, 8 frozen(advisory), 8 warnings — PASS
```

### 6.2 改后

```
python3 pipeline/cli.py check
...
0 new errors, 8 warnings — PASS
```

- FROZEN 数量：**0**（未新增；原有 8 条由 #629 的 dossier 挂账保持清零）。
- N23 新类 UIPanel：`uncovered=155B` 是 WARN，不是 error；#632 卡不要求消灭该 WARN，已如实列出。
- N27/N28 变化：本卡未新增占位名/地址后缀名；`UIPanel` 的未知字段用 `m_unk_A0/A4/A8/AC/B0`，方法是语义名。

### 6.3 codegen / probe 两态

| 时点 | S2 total/ok | own-fail | s2 错误合计 | 备注 |
|---|---|---|---|---|
| #629 收尾（03:07 census） | 230/220 | 10 | — | 本卡改前 |
| 本卡 codegen 后（04:20:50 census） | **231/221** | **10** | **25** | 新增 UIPanel.cpp 编译成功，故 total/ok 各 +1；own-fail/错误合计不增 |

`python3 pipeline/cli.py codegen all` 实测 **RC=1**，原因不是 UIPanel 单元：回归报告显示 `s1:_ns_udts.h 18→27`、`free_functions.cpp 51→1`、`UIBigMap.cpp 16→6`、`CPKTableU.h` 蒸发；`UIPanel.cpp` 在 s2 为 ok。该轮同时观察到共享工作树上其他会话对 `link_emit_pending.json`、`adjudication_queue.json` 的并发写入（mtime 04:11–04:17，早于/交叠本次 codegen 04:18），无法把上述全局回归归因给 #632。

链接层：`link_probe --check` 报 unresolved 694→871、units 225→221（基线 2026-12-09T15:11:44），属于全局链接回归；本卡未新增 UIPanel 相关 unresolved（链接日志 top 无 UIPanel/CCBResultWindow 新符号），需另卡排查，本卡不重锚基线。

结论：**注解层 check 绿、UIPanel 单元编译 ok；全局 codegen/link 仍有并发回归，已在提交中如实标注，不冒充全绿。**

## 7. 未覆盖

- CCBPanelSlot [0,0xB4) 暂存成员迁回中间类/UIWnd（需要单独重排卡，C10 边界见 §4.2）。
- UIPanel 的 +0xA0/+0xA4/+0xA8/+0xB0 语义未定（当前无消费点，保留 `m_unk_*`）。
- 全局 `_ns_udts.h` / link unresolved 回归不由本卡引入，未在本卡修复。
