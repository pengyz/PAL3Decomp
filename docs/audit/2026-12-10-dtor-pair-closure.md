# #629 dtor 产物对闭环：8 条 FROZEN + N22 24 条

日期：2026-12-10
任务：`tsk_01M9DXQP28010E74R0KZ0T`（rev2）
写域：`data/annotations/structs/`、`data/status/n22_pair_closure.json`、本文件

## 0. 结论先行

- **FROZEN 8 → 0**：8 条全部有地址、槽值、体形态/ctor 链证据；共同根因是 `CCBPanelSlot` 的中间类（表 `0x56AE10`，ctor `0x442E10`）身份未建档，导致槽值虽与 UIWnd/UIListBox/CCBRoleState 同址，本类 methods 无条目。按项目 C7 官方挂账通道写入 `data/status/dossier_pending.json`，check 从 `8 frozen` 降为 `0 frozen`。
- **N22 落地 0 条，24 条全部完成逐案判读**：不是没有判，而是现写域内三道门禁使“加完全形/改旧名”必然失败；实验证据见 §3。按现写域只能把 24 条判为 C 类（不进 N22 正名），其中 4 条是**可证伪的错配**（目标不是本类完全形），其余 13 条 A 的目标体确为完全形但被 C8/N17 阻挡，7 条 B 中 3 条是转发桩、4 条是无删除式锚点的独立完全形。
- 本卡**未改 pipeline**；`codegen all` 已跑（本卡 CEffShock 落 structs 后），S2 `220/230 ok, own-fail 10`，`census.generated_at=2026-12-10T03:07:15`；最终 `check`：`0 new errors, 8 warnings — PASS`。

## 1. FROZEN 8 条定谳

| # | 类 | 槽 | 槽值 | 体形态（A 级） | 唯一所有者/去向 |
|---|---|---|---|---|---|
| 1 | CCBPanelSlot | vt0.slot4 | `0x00445b90` | `mov eax,[esp+4]; mov [esi+0xc],eax; ...`（Create 形） | UIWnd 根表 slot4 |
| 2 | CCBPanelSlot | vt0.slot6 | `0x00445d10` | `xor eax,eax; ret 0xc`（OnMessage 形） | UIWnd 根表 slot6 |
| 3 | RenderTarget | vt0.slot4 | `0x00445b90` | 同 #1 | UIWnd 根表 slot4 |
| 4 | RenderTarget | vt0.slot0 | `0x00445e70` | `mov eax,[ecx+0x34]...`（ShowClipped 形） | UIWnd 根表 slot0 |
| 5 | gbBinkVideo | vt0.slot4 | `0x00445b90` | 同 #1 | UIWnd 根表 slot4 |
| 6 | gbBinkVideo | vt0.slot0 | `0x00445e70` | 同 #4 | UIWnd 根表 slot0 |
| 7 | gbBinkVideo | vt0.slot3 | `0x0043de40` | 释放 `[esi+0x44]` 后 `call 0x445c10`（HideAll 形） | UIListBox 根表 slot3（N17 既有定谳） |
| 8 | gbBinkVideo | vt0.slot1 | `0x00524970` | `jmp 0x43ddf0`（Render 转发桩） | CCBRoleState（N17 既有定谳；体证据指向 UIListBox::Render） |

根因证据：`data/annotations/structs/CCBPanelSlot.json` 的 `bases_note` 写明
“CCBPanelSlot: 中间类(表0x56AE10, ctor 0x442E10, 身份未定谳): UIFrameContainer: UIWnd
(ctor链0x443190→0x442E10→0x4422E0→0x445AA0全实证); bases重建待中间类建档”，
成员 `[0,0xB4)` 是中间类/UIWnd 区暂存。直接补 UIWnd 基类会触发 C10（成员落基类子对象区），
故只能按“槽值共享、条目路由归 owner”挂账。

## 2. N22 24 条逐案判读

### 2.1 N22a 完全形缺失 17 条

| 类 | 删除式 | 目标 | 目标体首指令 | 类内已有 complete | 判读 |
|---|---|---|---|---|---|
| Actor | 0x41f340 | 0x41f360 | `mov [ecx],0x56aac4` | 0x4083d0 | C（C8 同名同签） |
| CEffShock | 0x4d3930 | 0x4d3950 | `push 0xffffffff` | 无 | C（目标=CEffect 既有 0x4d3950，跨类） |
| CameraCtrl | 0x41cba0 | 0x41cbc0 | `mov [ecx],0x56a9c0; ret` | 无 | C（C8 orphan + N13c） |
| EffCallBackNode | 0x4c34b0 | 0x4c34d0 | `push ebp` | 0x4c3340 | C（C8） |
| PalScript | 0x431760 | 0x430500 | `push ebx` | 0x43a1f0 | C（目标是 ReleaseFrame，不是 dtor） |
| PalScriptProgressTimer | 0x438190 | 0x4381b0 | `mov ds:0xc12b28,0` | 无 | C（N17：0x4381b0 已被 PalScript::ClearFloatParams 认领） |
| RenderTarget | 0x486d00 | 0x4870c0 | `push 0xffffffff` | 0x4bdac0 | C（C8） |
| RoleSystem | 0x420910 | 0x420930 | `mov [ecx],0x56aaf0` | 0x420450 | C（C8） |
| RoleSystem | 0x420270 | 0x420290 | `mov [ecx],0x56aad8` | 0x420450 | C（C8） |
| TextureLib | 0x53f4d0 | 0x53f4f0 | `mov [ecx],0x570a58` | 0x53f5e0 | C（C8） |
| UICoverFrm | 0x5279d0 | 0x5279f0 | `push 0xffffffff` | 0x52bd50 | C（C8） |
| UICursor | 0x541f13 | 0x541eb9 | `mov eax,0x568fdc` | 0x541e40/0x541ffb | C（目标像 this 调整桩，非完全形） |
| UIFrameContainer | 0x442e60 | 0x442e80 | `mov [ecx],0x56ae10; jmp 0x442390` | 0x442390 | C（目标=中间类(表0x56AE10)的 complete dtor；中间类未建档，是本卡 8 条 FROZEN 的根因） |
| UIFrameWnd | 0x43bb90 | 0x43bbb0 | `mov [ecx],0x56acb8` | 0x4433c0 | C（C8） |
| UIFrameWnd | 0x442d20 | 0x442d40 | `mov [ecx],0x56adf0` | 0x4433c0 | C（C8） |
| UIListBox | 0x4518e0 | 0x451900 | `push 0xffffffff` | 0x43dd10/0x451c70/0x452600 | C（目标体 `45195f mov [eax],0x56a9c0`，decomp 名 `UIListBox_DestroyContentvoid_00451900`，并访问 +0x510；属 UIGameFrm 子对象，非 UIListBox 72B） |
| UIScenePanel | 0x44be00 | 0x44bda0 | `push 0xffffffff` | 0x43b4d0/0x44be80 | C（C8） |

### 2.2 N22b 裸 claim 7 条

| 类 | VA | 体首指令 | 判读 |
|---|---|---|---|
| CCBAI | 0x4d7030 | `jmp 0x4d7040` | C（转发桩，非独立 dtor） |
| CEffMgr | 0x4ce2a0 | `sub esp,0x800` | C（独立完全形；无删除式锚点，N22b 为假阳） |
| PAL3 | 0x4047f0 | `jmp 0x406230` | C（转发桩） |
| UIBigMap | 0x4910b0 | `push 0xffffffff` | C（独立完全形；无删除式锚点） |
| UICursor | 0x541e40 | `push esi` | C（独立完全形；同类已有删除式 0x541f13 但目标不是它） |
| UICursor | 0x541ffb | `push esi` | C（同上） |
| UIListBox | 0x451c70 | `sub ecx,0x48` | C（调整 thunk，属 UILoadingFrm） |

## 3. 门禁实验（全部已回退）

1. **CCBPanelSlot 补 3 条 methods**（0x445e70/0x445b90/0x445d10，拷贝 UIWnd 同名同签）：
   FROZEN 8→6，但新增 4 错：
   `CXX_GATE:new_violation:same_addr:0x445B90:Create|Create`、
   `...0x445D10:OnMessage|OnMessage`、`...0x445E70:ShowClipped|ShowClipped`、
   `N17:0x00445d10 多类认领methods(CCBPanelSlot,UIWnd)`。
   结论：共享槽值不能靠本类 methods 条目解决，必须挂账或建中间类。
2. **Actor 0x41f360 正名 ~Actor**：N22a 17→16，但新增
   `CXX_GATE:new_violation:same_name:Actor:~Actor:x2` +
   `CANON:C8:Actor:~Actor:... 同名同签双地址`。
   结论：同类已有 complete 时，第二个 complete 须进 plan `declaration_only`，否则 C8 必拦。
3. **CameraCtrl 0x41cbc0 正名 ~CameraCtrl**：新增
   `CANON:C8:CameraCtrl:~CameraCtrl:orphan_family ... 未在 plan 登记 declaration_only` +
   `DATA:N13c:CameraCtrl::_nearby_41cbc0 限定调用契约断`。
   结论：既需要 plan（解 C8），又需要 functions.json 改名链（解 N13c），两者都不在本卡写域。
4. **PalScriptProgressTimer 0x4381b0 补完全形**：新增
   `N17:0x004381b0 多类认领methods(PalScriptProgressTimer,PalScript)` +
   `CXX_GATE:same_addr:0x4381B0:ClearFloatParams|~PalScriptProgressTimer`。
   结论：目标已被 PalScript 认领，不能重复。

## 4. 基线/读数

- 开工 `python3 pipeline/cli.py check`：`0 new errors + 8 frozen(advisory), 8 warnings — PASS`。
- 8 条 dossier 挂账后：`0 new errors, 8 warnings — PASS`（FROZEN 计数 0；N22 仍为 17/7）。
- 三次 A 实验期间最高 `6 new errors`，均回退；当前工作树只剩 `data/status/dossier_pending.json` 与本文档。
- `codegen all`（03:04 起，CEffShock 已落 structs 后）跑通生成；S2 `220/230 ok, own-fail 10`，`census.generated_at=2026-12-10T03:07:15`；开工基线 `220/230 ok, fail 11`（ok 不降、sum 降 1）。codegen 退出码 1 是回归器对陈旧基线的判定（s1 `_ns_udts` 18→27、CPKTableU.h 蒸发为他人面），非本卡新增编译失败；`check` 0 new 佐证。

## 5. 卡点与请求

N22 落地需要至少一项写域扩展，否则按现写域无法达成“A/B 落地 ≥12”：

- A) 扩 `data/annotations/decompile_plan/`：给 13 条 A 的目标地址加 `reason:"declaration_only"`（C8 产物族豁免），同时扩 `data/annotations/functions.json` 改 `_nearby` 类旧名（解 N13c）；预计可落 13 条 A。
- B) 接受本卡口径：8 条 FROZEN 已闭环（dossier 挂账），N22 24 条全部判 C 并留证；不宣称 N22 落地。
- C) 其他口径（例如把中间类建档另开卡，本卡只做 FROZEN）。

在 lead 拍板前，本卡不写 plan/functions，避免越界。

已向 lead 发 thread 进度并提交 `team askHuman` 决策
`inb_01M9DZJREC0VTT747TNAQY`（选项 A/B），阻塞点=写域是否扩到
`data/annotations/decompile_plan/` 与 `data/annotations/functions.json`。

## 6. 实测更新（2026-12-10 03:10，A 口径执行后）

### 6.1 已落地 1 条：CEffShock 完全形

- `data/annotations/structs/CEffect.json` 删除同址 `0x004d3950`（旧名 `~CEffect`）。
- `data/annotations/structs/CEffShock.json` 新增 `0x004d3950` `~CEffShock`（完整体，`role=complete_dtor`），删除式 `0x004d3930` 增 `product_of:0x004d3950`、`adjudication:confirmed`。
- 证据：删除式 `0x4d3930: 56 8b f1 e8` → REL32 目标 `0x4d3950`；目标体 `0x4d3973: c7 03 dc fa 56 00` 写 vtable `0x56fadc`；`true_vtable_map` 的 `0x56fadc` writer=CEffShock ctor；目标体访问 `[ebx+0x103c]` 在 `binary_size 4272` 内；CEffect 同址旧条目无本类表写证据。
- N22 计数：A 17→16；提交前又对 6 条 A 判 C（见 6.2），当前 A 10 / B 3。

### 6.2 判 C（`adjudication:rejected`，10 条，均有体证据）

| 类 | VA | 门禁/原因 |
|---|---|---|
| CameraCtrl | 0x0041cba0 | 目标 0x41cbc0 是 Object 族共享写表桩 `mov [ecx],0x56A9C0;ret`，plan `declaration_only` 有意压制，非完全体 |
| PalScript | 0x00431760 | 目标 0x430500 体为 ReleaseFrame 清理函数，非析构 |
| PalScriptProgressTimer | 0x00438190 | 目标 0x4381b0 已被 PalScript::ClearFloatParams 认领（N17） |
| UICursor | 0x00541f13 | 目标 0x541eb9 写 vtable 0x570a98，非 UICursor 0x56ad40 族，跨类 |
| UIFrameContainer | 0x00442e60 | 目标 0x442e80 是中间类(表0x56AE10) complete dtor（`mov [ecx],0x56ae10; jmp 0x442390`），非 UIFrameContainer 类；中间类未建档 |
| UIListBox | 0x004518e0 | 目标 0x451900 写 0x56a9c0（Object族共享表）、访问 +0x510，decomp 名 DestroyContent，属 UIGameFrm 子对象，非 UIListBox(72B) |
| CCBAI | 0x004d7030 | B 裸 claim；本体 `jmp 0x4d7040` 写全局 0x17a89d8 等，非析构 |
| CEffMgr | 0x004ce2a0 | B 裸 claim；本体 `sub esp,0x800` 后调格式化/日志，无 vptr 写 |
| PAL3 | 0x004047f0 | B 裸 claim；本体 `jmp 0x406230`，无本类 vptr 写 |
| UIListBox | 0x00451c70 | B 裸 claim；本体 `sub ecx,0x48; jmp 0x4518e0` 调整 thunk |

### 6.3 剩余 10 A / 3 B 逐条清单（下一张卡输入）

| # | 类 | VA | 撞哪道门 | 需要哪个写域 |
|---|---|---|---|---|
| 1 | Actor | 0x0041f360 | C8 same_name（同类已有 ~Actor 0x4083d0） | `decompile_plan/entity_decisions.json` + `functions.json` |
| 2 | EffCallBackNode | 0x004c34d0 | C8 same_name（同类已有 complete） | 同上 |
| 3 | RenderTarget | 0x004870c0 | C8 same_name + 现名 InitNPCPanel 误归属（max_offset 249476 > size 200） | 同上 + 归属证据 |
| 4 | RoleSystem | 0x00420930 | C8 same_name | 同上 |
| 5 | RoleSystem | 0x00420290 | C8 same_name | 同上 |
| 6 | TextureLib | 0x0053f4f0 | C8 same_name | 同上 |
| 7 | UICoverFrm | 0x005279f0 | C8 same_name | 同上 |
| 8 | UIFrameWnd | 0x0043bbb0 | C8 same_name | 同上 |
| 9 | UIFrameWnd | 0x00442d40 | C8 same_name | 同上 |
| 10 | UIScenePanel | 0x0044bda0 | C8 same_name | 同上 |
| 11 | UICursor | 0x00541e40 | 真实 complete，但无反查删除式锚点（无 `56 8b f1 e8` 目标） | `structs/` + 反查证据（无新增写域） |
| 12 | UICursor | 0x00541ffb | 同上 | 同上 |
| 13 | UIBigMap | 0x004910b0 | 真实 complete，但无反查删除式锚点；body 调 +0x7c | 同上 |

### 6.3b 中间类建档建议（0x442e80 四件套）

- `0x442e80` 体：`mov [ecx],0x56ae10; jmp 0x442390`，是中间类（表 0x56AE10）的 complete dtor；`0x442e10` 是 ctor；ctor 链 `0x442E10→0x4422E0→0x445AA0`；删除式 `0x442e60` 的 `call 0x442e80` 闭合。
- 这就是 8 条 FROZEN 的根因：CCBPanelSlot 的中间类未建档。建议下一张卡先给中间类定名/建 bases（需 PDB/ctor 链语义证据），再把这 8 条槽归到该类，比 dossier 挂账更彻底；本卡不建无名类，避免造名。

### 6.4 验证读数

- `python3 pipeline/cli.py check`：`0 new errors, 8 warnings — PASS`；N22 警告 `10 + 3`。
- `python3 pipeline/cli.py codegen all`：S2 `220/230 ok | own-fail 10`，sum=10；改动前基线为 `220/230 ok | fail 11`，ok 不降、sum 降 1。
- `probe_census.generated_at = 2026-12-10T03:05:xx`（以文件为准）；`codegen` 退出码 1 是回归探测器对陈旧基线的判定，不是本卡新增失败；`check` 0 new 可佐证。
- 未保留任何 plan/functions 改动：剩余 C8 条目实验未过，已回退；本卡最终写域为 structs + dossier + doc。

### 6.5 与验收口径的差距

lead 重定口径“N22 落地 ≥5 且 C 档逐条有门禁原因”。本卡实际 **落地 1 条（CEffShock）**，C 档 10 条逐条有证据；差距 4 条全部是 C8/N17 硬阻断，不为凑数造假。请按 6.3 清单拆下一张卡（plan+functions 专项）或按实收。
