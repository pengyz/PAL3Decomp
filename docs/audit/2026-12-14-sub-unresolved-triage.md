# sub_ 族未解析归属普查（#763，只读）

- 任务：`tsk_01M9TE72WPRPAMXJT2RGAG`
- 数据源：`data/status/link_census.json` generated `2026-12-14T17:56:26`，unresolved **292**；本报告 `?sub_` **140** 条（卡面 148 旧口径）
- 机器清单：`data/status/sub_unresolved_triage.json`（140 行）

## §0 结论

- **140 条 = 类成员 97 + 全局函数 28 + 静态候选 15**；**140 条 PE `.text` 均有入口字节**，其中 7 条不在 `function_identity` 区间（含 2 条 import thunk），见 §6。
- 置信度：**A 6 / B 99 / C 35**；类成员 **84/97 已定类**，13 条多调用方类冲突；**可落地候选 83 条**。
- 7 条不在 identity：`sub_429A90`, `sub_4B7220`, `sub_4C9320`, `sub_4D3010`, `sub_4D36C0`, `sub_5427A5`, `sub_543C42`；body VA 已按 PE 前导确认。
- 签名：直接返回的函数已扫到 `ret`；2 条 import thunk 无本函数 `ret`，`ret_bytes_hex=null`（见 §6.1）；Top20 无「—」。参数由 mangled 类型解，`formal_param_count = mangled 参数个数 + this`。
- §6.1 的 68/79/84 对账已在 QA seq5 撤回；本轮按统一判据 **83**（84 中 1 条 import thunk 剔除，另 1 条此前已 false）。

## §1 人口与字段

`?sub_` 取自 `link_census` unresolved，按 VA 升序；148→140 是 8 条已不在最新 unresolved，不补造。字段：

`symbol / va / refs（obj 列表）/ ref_count / body / in_identity / body_va / body_note / attribution / class / class_source / methods_key / vtable_slot / sig_ret_bytes / ret_bytes_hex / mangled_return / mangled_params / formal_param_count / first_param_this / this_offset / calls[].call+ecx+caller_class / confidence / blocker / landing{target_file,target_section,target_key,action}`。

归属判据：`class_member`=call 前 8 条有 `mov/lea ecx,<对象>` 且 call 前未被覆盖；`global_function`=无 ecx this 源；`static_member_candidate`=无 ecx 但同 caller 类内静态语境（不硬判成员）。`ret` 扫描到「下一 function_identity 起点」的最后一个 `ret/ret N`。

## §2 归属统计

| 归属 | 条数 | A | B | C |
|---|---:|---:|---:|---:|
| class_member | 97 | 6 | 78 | 13 |
| global_function | 28 | 0 | 21 | 7 |
| static_member_candidate | 15 | 0 | 0 | 15 |

| blocker | 条数 |
|---|---:|
| no_this_static_inferred | 15 |
| ecx_from_global_or_arg | 15 |
| multi_class_callsites | 7 |
| no_this_evidence | 7 |
| class_needs_call_site_owner | 6 |
| this_ptr_computed | 1 |

## §3 Top20 可落地清单

| # | symbol | VA | 归属/类 | 首参 this | 参数 | ret 字节 | 置信 |
|---:|---|---|---|---:|---:|---|---|
| 1 | `sub_4B6CA0` | `0x4b6ca0` | class_member/RenderTarget3 `0x004b6ca0` | true | 3 | `c3` | A |
| 2 | `sub_4202A0` | `0x4202a0` | class_member/RoleSystem `0x004202a0` | true | 2 | `c20400` | A |
| 3 | `sub_4202F0` | `0x4202f0` | class_member/RoleSystem `0x004202f0` | true | 2 | `c3` | A |
| 4 | `sub_44F4C0` | `0x44f4c0` | class_member/UIGameFrm `0x0044f4c0` | true | 1 | `c20800` | A |
| 5 | `sub_4B7AF0` | `0x4b7af0` | class_member/UI3DModelNode `0x004b7af0` | true | 1 | `c3` | A |
| 6 | `sub_4CE2A0` | `0x4ce2a0` | class_member/CEffMgr `0x004ce2a0` | true | 2 | `c3` | A |
| 7 | `sub_4A9870` | `0x4a9870` | class_member/CCBCamControl | true | 2 | `c20400` | B |
| 8 | `sub_4CE5C0` | `0x4ce5c0` | class_member/CCBStageCam | true | 1 | `c3` | B |
| 9 | `sub_5044C0` | `0x5044c0` | class_member/CCBStageCam | true | 3 | `c20400` | B |
| 10 | `sub_511630` | `0x511630` | class_member/CCBUICtrl | true | 1 | `c3` | B |
| 11 | `sub_519BB0` | `0x519bb0` | class_member/UIListBox | true | 2 | `c3` | B |
| 12 | `sub_51A400` | `0x51a400` | class_member/CCBUICtrl | true | 1 | `c3` | B |
| 13 | `sub_51B6E0` | `0x51b6e0` | class_member/CCBItemWindow | true | 1 | `c3` | B |
| 14 | `sub_401070` | `0x401070` | class_member/RoleSystem | true | 1 | `c21000` | B |
| 15 | `sub_4019F0` | `0x4019f0` | class_member/UIScene | true | 1 | `c3` | B |
| 16 | `sub_404350` | `0x404350` | class_member/GRPinput | true | 1 | `c20c00` | B |
| 17 | `sub_404380` | `0x404380` | class_member/GRPinput | true | 1 | `c3` | B |
| 18 | `sub_408010` | `0x408010` | class_member/RoleSystem | true | 1 | `c20400` | B |
| 19 | `sub_4080F0` | `0x4080f0` | class_member/RoleSystem | true | 1 | `c20800` | B |
| 20 | `sub_420380` | `0x420380` | class_member/RoleSystem | true | 1 | `c20400` | B |

### §3.1 Top20 落点

| # | symbol | target_file | target_section | target_key | action |
|---:|---|---|---|---|---|
| 1 | `sub_4B6CA0` | `data/annotations/structs/RenderTarget3.json` | methods | `0x004b6ca0` | rename/annotate existing method entry |
| 2 | `sub_4202A0` | `data/annotations/structs/RoleSystem.json` | methods | `0x004202a0` | rename/annotate existing method entry |
| 3 | `sub_4202F0` | `data/annotations/structs/RoleSystem.json` | methods | `0x004202f0` | rename/annotate existing method entry |
| 4 | `sub_44F4C0` | `data/annotations/structs/UIGameFrm.json` | methods | `0x0044f4c0` | rename/annotate existing method entry |
| 5 | `sub_4B7AF0` | `data/annotations/structs/UI3DModelNode.json` | methods | `0x004b7af0` | rename/annotate existing method entry |
| 6 | `sub_4CE2A0` | `data/annotations/structs/CEffMgr.json` | methods | `0x004ce2a0` | rename/annotate existing method entry |
| 7 | `sub_4A9870` | `data/annotations/structs/CCBCamControl.json` | methods | `0x004a9870` | add methods entry at VA, confirm class from call-site |
| 8 | `sub_4CE5C0` | `data/annotations/structs/CCBStageCam.json` | methods | `0x004ce5c0` | add methods entry at VA, confirm class from call-site |
| 9 | `sub_5044C0` | `data/annotations/structs/CCBStageCam.json` | methods | `0x005044c0` | add methods entry at VA, confirm class from call-site |
| 10 | `sub_511630` | `data/annotations/structs/CCBUICtrl.json` | methods | `0x00511630` | add methods entry at VA, confirm class from call-site |
| 11 | `sub_519BB0` | `data/annotations/structs/UIListBox.json` | methods | `0x00519bb0` | add methods entry at VA, confirm class from call-site |
| 12 | `sub_51A400` | `data/annotations/structs/CCBUICtrl.json` | methods | `0x0051a400` | add methods entry at VA, confirm class from call-site |
| 13 | `sub_51B6E0` | `data/annotations/structs/CCBItemWindow.json` | methods | `0x0051b6e0` | add methods entry at VA, confirm class from call-site |
| 14 | `sub_401070` | `data/annotations/structs/RoleSystem.json` | methods | `0x00401070` | add methods entry at VA, confirm class from call-site |
| 15 | `sub_4019F0` | `data/annotations/structs/UIScene.json` | methods | `0x004019f0` | add methods entry at VA, confirm class from call-site |
| 16 | `sub_404350` | `data/annotations/structs/GRPinput.json` | methods | `0x00404350` | add methods entry at VA, confirm class from call-site |
| 17 | `sub_404380` | `data/annotations/structs/GRPinput.json` | methods | `0x00404380` | add methods entry at VA, confirm class from call-site |
| 18 | `sub_408010` | `data/annotations/structs/RoleSystem.json` | methods | `0x00408010` | add methods entry at VA, confirm class from call-site |
| 19 | `sub_4080F0` | `data/annotations/structs/RoleSystem.json` | methods | `0x004080f0` | add methods entry at VA, confirm class from call-site |
| 20 | `sub_420380` | `data/annotations/structs/RoleSystem.json` | methods | `0x00420380` | add methods entry at VA, confirm class from call-site |

完整 `call`/`ecx` 原文在 JSON `rows[].calls`；B 级类名来自 call-site 单类 ≥80%，落地前必须复核。

## §4 A 级：methods/vtable owner 精确归属

- `sub_4B6CA0` `0x4b6ca0` → `RenderTarget3`，`methods_key=0x004b6ca0`，this=`411dbb:	8b ce                	mov    ecx,esi`，call=`0x411dcb`，params=3，ret=`c3`。
- `sub_4202A0` `0x4202a0` → `RoleSystem`，`methods_key=0x004202a0`，this=`4207de:	8b ce                	mov    ecx,esi`，call=`0x4207e1`，params=2，ret=`c20400`。
- `sub_4202F0` `0x4202f0` → `RoleSystem`，`methods_key=0x004202f0`，this=`4208a4:	8b 4e 34             	mov    ecx,DWORD PTR [esi+0x34]`，call=`0x4208c3`，params=2，ret=`c3`。
- `sub_44F4C0` `0x44f4c0` → `UIGameFrm`，`methods_key=0x0044f4c0`，this=`405649:	b9 d0 9f db 00       	mov    ecx,0xdb9fd0`，call=`0x40564e`，params=1，ret=`c20800`。
- `sub_4B7AF0` `0x4b7af0` → `UI3DModelNode`，`methods_key=0x004b7af0`，this=`None`，call=`—`，params=1，ret=`c3`。
- `sub_4CE2A0` `0x4ce2a0` → `CEffMgr`，`methods_key=0x004ce2a0`，this=`4e8d45:	8b 4c 24 68          	mov    ecx,DWORD PTR [esp+0x68]`，call=`0x4e8d4e`，params=2，ret=`c3`。

## §5 全局函数与静态候选

### §5.1 静态候选 15 条

| symbol | VA | caller 类 | 置信 |
|---|---|---|---|
| `sub_4B70B0` | `0x4b70b0` | gbChain1DNode | C |
| `sub_407790` | `0x407790` | Actor | C |
| `sub_407EC0` | `0x407ec0` | RoleSystem | C |
| `sub_420250` | `0x420250` | SceneMapPlayer | C |
| `sub_4341E0` | `0x4341e0` | PalScriptMgr | C |
| `sub_4A4820` | `0x4a4820` | RoleStatePanel | C |
| `sub_4C5940` | `0x4c5940` | CEffectSystem | C |
| `sub_4C5CD0` | `0x4c5cd0` | PAL3 | C |
| `sub_4C5D00` | `0x4c5d00` | CEffectSystem | C |
| `sub_4C5FA0` | `0x4c5fa0` | CEffectSystem | C |
| `sub_4CD340` | `0x4cd340` | CEffMgr | C |
| `sub_4D5A00` | `0x4d5a00` | CEffMgr | C |
| `sub_5061A0` | `0x5061a0` | CCBCamControl | C |
| `sub_519180` | `0x519180` | CCBUI | C |
| `sub_543C42` | `0x543c42` | RenderTarget | C |

### §5.2 全局函数 28 条

| symbol | VA | refs | 参数 | ret | 置信 |
|---|---:|---:|---:|---|---|
| `sub_4D4EA0` | `0x4d4ea0` | 2 | 0 | `c3` | B |
| `sub_41F8C0` | `0x41f8c0` | 1 | 0 | `c3` | B |
| `sub_41FA90` | `0x41fa90` | 1 | 0 | `c20800` | B |
| `sub_420200` | `0x420200` | 1 | 0 | `c20400` | B |
| `sub_4206F0` | `0x4206f0` | 1 | 0 | `c3` | B |
| `sub_420730` | `0x420730` | 1 | 0 | `c20400` | B |
| `sub_454830` | `0x454830` | 1 | 1 | `c3` | B |
| `sub_456C20` | `0x456c20` | 1 | 2 | `c20400` | B |
| `sub_4B9E50` | `0x4b9e50` | 1 | 0 | `c3` | B |
| `sub_4C5910` | `0x4c5910` | 1 | 0 | `c3` | C |
| `sub_4C5980` | `0x4c5980` | 1 | 0 | `c20400` | B |
| `sub_4C90C0` | `0x4c90c0` | 1 | 0 | `c20400` | C |
| `sub_4CAD10` | `0x4cad10` | 1 | 0 | `c3` | B |
| `sub_4CB000` | `0x4cb000` | 1 | 0 | `c3` | B |
| `sub_4CB0C0` | `0x4cb0c0` | 1 | 0 | `c3` | B |
| `sub_4D35E0` | `0x4d35e0` | 1 | 0 | `c20400` | C |
| `sub_4FD290` | `0x4fd290` | 1 | 2 | `c20400` | C |
| `sub_508370` | `0x508370` | 1 | 1 | `c3` | C |
| `sub_5083B0` | `0x5083b0` | 1 | 2 | `c20400` | B |
| `sub_5084C0` | `0x5084c0` | 1 | 1 | `c3` | B |
| `sub_511E20` | `0x511e20` | 1 | 0 | `c20400` | B |
| `sub_51D5C0` | `0x51d5c0` | 1 | 0 | `c20400` | B |
| `sub_51D6E0` | `0x51d6e0` | 1 | 2 | `c3` | C |
| `sub_53D1D0` | `0x53d1d0` | 1 | 0 | `c3` | B |
| `sub_53D2F0` | `0x53d2f0` | 1 | 0 | `c20400` | B |
| `sub_53D460` | `0x53d460` | 1 | 0 | `c21000` | B |
| `sub_53F570` | `0x53f570` | 1 | 0 | `c3` | C |
| `sub_541470` | `0x541470` | 1 | 0 | `c3` | B |

## §6 缺口与对账

- **不在 identity 区间 7 条**：`sub_429A90`, `sub_4B7220`, `sub_4C9320`, `sub_4D3010`, `sub_4D36C0`, `sub_5427A5`, `sub_543C42`。它们在 PE `.text` 有函数前导，因此 `body=yes`、`in_identity=false`；`body_va` 仍给 VA。
- **多调用方类冲突 13 条**：`blocker=multi_class_callsites`；JSON 保留 `class_votes`，未硬归单类。
- **类名来源**：A 7 条（6 条有 methods_key；`sub_44F4C0` 的类来自 methods 表），B 级 73 条来自 call-site this 单类 ≥80%；B 类落点仍需在目标 JSON 里确认，不能仅凭 caller 类名。
- **`sub_4A9870`** this 源是 `lea ecx,[ebx+eax*2]`（计算指针），标 B；blocker 注明 `this_ptr_computed`。
- **import thunk 2 条**：`sub_5427A5`→`ds:0x6090ac`、`sub_543C42`→`ds:0x609150`；`ret=null`、`in_identity=false`、`root_cause=not_in_identity`。

### §6.1 ret/thunk 与可落地数

- 可落地 **83**：上一版 84，剔除 `sub_5427A5` 的 import thunk（`sub_543C42` 此前已 false）后 83。
- `sub_5427A5`/`sub_543C42` 首指令为 `jmp DWORD PTR ds:...`，无本函数 ret，`ret_bytes_hex=null`、`landable=false`、`root_cause=import_thunk`。
- 4 条无本地体但 PE 有函数前导：`body=yes/in_identity=false/root_cause=not_in_identity`。
- QA 已撤回 68 对账（卡面 5 条 checklist 无 68 清单）；不再硬凑。

## §7 复现

```bash
# 140 条：link_census.unresolved 中 ?sub_ 前缀，按 VA 排序；
# PE 前导/体；_disasm_cache 扫 call+ecx；ret 扫到下一 function_identity 起点；
# mangled 参数解析；生成 data/status/sub_unresolved_triage.json
```

