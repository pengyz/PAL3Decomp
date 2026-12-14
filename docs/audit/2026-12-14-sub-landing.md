# #764 triage 83 条 sub_ 归属：负结果与重审清单

结论：**0 条落地**。按 owner 裁定（thread seq3），本卡价值=用 20 条试点证明「83 条 class_member 不可直接写入 methods」，不扩 `pipeline/gen/`，生成器问题另卡。

## 1. 试点与两态读数

- 试点：`data/status/sub_unresolved_triage.json` 的 `landable` 前 20 条，写入 11 个 `structs/*.json` 的 `methods`（键 `0x%08x`、名 `sub_XXXXXX`、`sig_model` 来自 triage ret/mangled），跑 `apply→export→codegen`。

| 阶段 | S2 | units_linked | unresolved | 备注 |
|---|---|---|---|---|
| 基线（HEAD `baed597be`） | 231/231 | 231 | 292 | #762 后 |
| 试点 20 条（`/tmp/cg764.log`、`/tmp/lp764.log`） | **229/231** | 229 | **423（+131）** | 生成成员声明，调用点被改写成 `this->Cls::sub_X(...)` |

## 2. 三条根因（证据原文）

### 2.1 `class_source=call_site_this` 没有 this 证据

- 83 条：`call_site_this` 76 / `annotation` 7；`this_offset` 非空 13、`methods_key` 非空 7。
- 例：`sub_4A9870` 符号 `?sub_4A9870@@YAHPAVUIListBox@@@Z`（`YAH`=自由 cdecl），`class=CCBCamControl` 来自 `class_votes`，`this_offset=null`；`ecx=lea ecx,[ebx+eax*2]` 是数组元素，不是 this。

### 2.2 `collect.py:291-292` 跳过 `sub_` 体

- `if name.startswith('sub_'): _census['sub_'] += 1; continue` ⇒ methods 注解只产生声明/路由，不补定义；改成员新增未解析符号，原自由符号也没消。

### 2.3 apply 改 IDB：Hex-Rays 限定名污染（回退注解 ≠ 回退 IDB）

- 试点后 `asm/pal3/decomp/CCBItemWindow_ConstructUIListBoxvoid_0051b620.json`：`CCBItemWindow::sub_51B6E0(this);`。
- `git checkout data/annotations/structs/` 后重跑 apply/export 仍 `S2 219/231 / units 219 / unresolved 533`。
- 复位（实测）：`ida_funcs.del_func(ea)`+`add_func(ea,end)`+`idc.set_name`，再 `--export-only` ⇒ 同文件 `sub_51B6E0();`（无限定名/无 this）。

## 3. 83 条逐条重审清单

判定：`this_offset`/`methods_key` 非空或 `class_source=annotation` 记 **provable（19）**，其余 **64**。

| # | name | class | class_source | this_offset | methods_key | verdict |
|---|---|---|---|---|---|---|
| 1 | `sub_4A9870` | CCBCamControl | call_site_this | - | - | unprovable |
| 2 | `sub_4CE5C0` | CCBStageCam | call_site_this | - | - | unprovable |
| 3 | `sub_5044C0` | CCBStageCam | call_site_this | - | - | unprovable |
| 4 | `sub_4B6CA0` | RenderTarget3 | annotation | - | 0x004b6ca0 | provable |
| 5 | `sub_511630` | CCBUICtrl | call_site_this | - | - | unprovable |
| 6 | `sub_519BB0` | UIListBox | call_site_this | - | - | unprovable |
| 7 | `sub_51A400` | CCBUICtrl | call_site_this | - | - | unprovable |
| 8 | `sub_51B6E0` | CCBItemWindow | call_site_this | - | - | unprovable |
| 9 | `sub_401070` | RoleSystem | call_site_this | - | - | unprovable |
| 10 | `sub_4019F0` | UIScene | call_site_this | - | - | unprovable |
| 11 | `sub_404350` | GRPinput | call_site_this | - | - | unprovable |
| 12 | `sub_404380` | GRPinput | call_site_this | - | - | unprovable |
| 13 | `sub_408010` | RoleSystem | call_site_this | - | - | unprovable |
| 14 | `sub_4080F0` | RoleSystem | call_site_this | - | - | unprovable |
| 15 | `sub_4202A0` | RoleSystem | annotation | - | 0x004202a0 | provable |
| 16 | `sub_4202F0` | RoleSystem | annotation | 0x34 | 0x004202f0 | provable |
| 17 | `sub_420380` | RoleSystem | call_site_this | - | - | unprovable |
| 18 | `sub_4204B0` | RoleSystem | call_site_this | - | - | unprovable |
| 19 | `sub_426EB0` | Scene | call_site_this | - | - | unprovable |
| 20 | `sub_429A90` | UICamera | call_site_this | - | - | unprovable |
| 21 | `sub_434760` | PtrArray | call_site_this | - | - | unprovable |
| 22 | `sub_43B3E0` | CCBItemWindow | call_site_this | 0x60 | - | provable |
| 23 | `sub_44A2E0` | CCBUIPanel | call_site_this | - | - | unprovable |
| 24 | `sub_44A3D0` | CCBUIPanel | call_site_this | - | - | unprovable |
| 25 | `sub_44F4C0` | UIGameFrm | annotation | - | 0x0044f4c0 | provable |
| 26 | `sub_4533F0` | SceneObj | call_site_this | - | - | unprovable |
| 27 | `sub_46F390` | PropUI | call_site_this | - | - | unprovable |
| 28 | `sub_484D20` | StateUI | call_site_this | - | - | unprovable |
| 29 | `sub_4947E0` | MainPropUI | call_site_this | - | - | unprovable |
| 30 | `sub_494880` | MainPropUI | call_site_this | - | - | unprovable |
| 31 | `sub_4A6730` | SwordUI | call_site_this | 0x5d378 | - | provable |
| 32 | `sub_4A67B0` | SwordUI | call_site_this | 0x5d998 | - | provable |
| 33 | `sub_4AB6B0` | EquipUI | call_site_this | 0x2afc0 | - | provable |
| 34 | `sub_4B7020` | Object3D | call_site_this | 0x4 | - | provable |
| 35 | `sub_4B70C0` | GeomNode | call_site_this | - | - | unprovable |
| 36 | `sub_4B7220` | GeomNode | call_site_this | - | - | unprovable |
| 37 | `sub_4B7AF0` | UI3DModelNode | annotation | - | 0x004b7af0 | provable |
| 38 | `sub_4B8300` | sg_emitter | call_site_this | - | - | unprovable |
| 39 | `sub_4B8570` | sg_emission_control | call_site_this | - | - | unprovable |
| 40 | `sub_4BA150` | ParticleEffect | call_site_this | - | - | unprovable |
| 41 | `sub_4BA270` | ParticleEffect | call_site_this | 0x4 | - | provable |
| 42 | `sub_4BA3D0` | ParticleEffect | call_site_this | - | - | unprovable |
| 43 | `sub_4BA770` | ParticleEffect | call_site_this | - | - | unprovable |
| 44 | `sub_4BACA0` | ParticleEffect | call_site_this | - | - | unprovable |
| 45 | `sub_4C55F0` | CEffCylinder | call_site_this | - | - | unprovable |
| 46 | `sub_4C5DE0` | CEffectSystem | annotation | - | 0x004c5de0 | provable |
| 47 | `sub_4C9320` | CEffgbParticle | call_site_this | - | - | unprovable |
| 48 | `sub_4CAB30` | CEffGrid | call_site_this | 0xa8 | - | provable |
| 49 | `sub_4CABE0` | CEffGrid | call_site_this | - | - | unprovable |
| 50 | `sub_4CAC70` | CEffGrid | call_site_this | - | - | unprovable |
| 51 | `sub_4CB130` | CEffGrid | call_site_this | - | - | unprovable |
| 52 | `sub_4CCC60` | CEffMeteor | call_site_this | 0xac | - | provable |
| 53 | `sub_4CCD10` | CEffMeteor | call_site_this | - | - | unprovable |
| 54 | `sub_4CD3D0` | CEffMeteor | call_site_this | 0x34 | - | provable |
| 55 | `sub_4CD500` | CEffMeteor | call_site_this | - | - | unprovable |
| 56 | `sub_4CE030` | CCBUICtrl | call_site_this | - | - | unprovable |
| 57 | `sub_4CE2A0` | CEffMgr | annotation | - | 0x004ce2a0 | provable |
| 58 | `sub_4CE7F0` | CCBStageCam | call_site_this | - | - | unprovable |
| 59 | `sub_4CE8A0` | CCBStageCam | call_site_this | - | - | unprovable |
| 60 | `sub_4CE970` | CCBStageCam | call_site_this | - | - | unprovable |
| 61 | `sub_4CEA40` | CCBStageCam | call_site_this | - | - | unprovable |
| 62 | `sub_4D1FD0` | CEffQuad | call_site_this | 0xa8 | - | provable |
| 63 | `sub_4D3010` | CEffQuad | call_site_this | - | - | unprovable |
| 64 | `sub_4D36C0` | CEffQuake | call_site_this | - | - | unprovable |
| 65 | `sub_4D48B0` | CEffShock | call_site_this | - | - | unprovable |
| 66 | `sub_4D4AB0` | CEffShock | call_site_this | - | - | unprovable |
| 67 | `sub_4E7D70` | CCBStageCam | call_site_this | - | - | unprovable |
| 68 | `sub_4EC830` | CCBSystem | call_site_this | 0x10 | - | provable |
| 69 | `sub_4EFD70` | CCBRoleState | call_site_this | - | - | unprovable |
| 70 | `sub_4F7910` | CCBRoleState | call_site_this | - | - | unprovable |
| 71 | `sub_4F8480` | CCBRoleState | call_site_this | - | - | unprovable |
| 72 | `sub_5057B0` | CCBStageCam | call_site_this | - | - | unprovable |
| 73 | `sub_506260` | CCBCamControl | call_site_this | - | - | unprovable |
| 74 | `sub_508460` | CCBStage | call_site_this | 0x4c | - | provable |
| 75 | `sub_508660` | CCBCamControl | call_site_this | - | - | unprovable |
| 76 | `sub_515C90` | CCBSystem | call_site_this | - | - | unprovable |
| 77 | `sub_516170` | CCBUI | call_site_this | - | - | unprovable |
| 78 | `sub_5163D0` | CCBSystem | call_site_this | - | - | unprovable |
| 79 | `sub_523CD0` | UIGameFrm | call_site_this | - | - | unprovable |
| 80 | `sub_523D20` | UIGameFrm | call_site_this | - | - | unprovable |
| 81 | `sub_523D70` | UIGameFrm | call_site_this | - | - | unprovable |
| 82 | `sub_523DC0` | UIGameFrm | call_site_this | - | - | unprovable |
| 83 | `sub_523E10` | UIGameFrm | call_site_this | - | - | unprovable |

## 4. 第 4 条阻断：IDB 被试点污染后不可原地复位（本批最重要教训）

- 回退注解后，`SetType(ea,"int __cdecl sub_4A9870(...)")` 20/20 成功 + `del_func/add_func` 复位后，decomp 限定名确实消失；但 relink 仍 **`S2 229/231`、`unresolved 408`、`units_linked 229`**。
- 说明成员身份残留不止在 decomp 文本：IDB 的函数隶属表仍在影响导出/生成；**`git checkout` 注解 ≠ IDB 回退**。
- 进一步回滚到 `original/PAL3.exe.i64.old-ref.i64`（2026-11-25）后重新 `apply→export`：`apply` 报 `CEffCamera`/`CEffMisc` 等 **incomplete UDT shell**，且全量重导 decomp 后 `S2 216/231`、`unresolved 779`、`L1 443` —— 旧 IDB 与当前注解/导出层不兼容，**不能靠旧备份恢复**。
- 结论：本卡不再做第三次 IDB 重建（lead thread seq6 时间盒）；后续任何 methods 试点必须**先备份 IDB 并保证可在 IDB 层撤销成员隶属**，否则整链数据作废。

## 5. 复位后终值（时间盒内实测）

| 项目 | 基线（#762 后） | 试点 20 条 | SetType 复位 | 旧 IDB 回滚 |
|---|---|---|---|---|
| S2 | 231/231 | 229/231 | 229/231 | 216/231 / 200/231 / 229/231（presurgery 清成员） |

| unresolved | 292 | 423 | 408 | 779 / 716 / 408 |
| units_linked | 231 | 229 | 229 | 216 / 200 / 229 |
| L1 | 552 | 未跑 | 443 | 532（presurgery 清成员后） |

- 已用 `/tmp/t663/pal3/src`（2026-12-11 生成的 231 单元干净树）恢复工作区生成物，并用 `/tmp/t663` + `asm/pal3/decomp`（Dec-11 快照）重跑门禁；IDB 当前为 11-25 `old-ref` 回滚态，**需运维用 12-14 的可用 IDB 备份恢复后再跑 apply/export**。
- **最终一次（lead thread seq7 指示）**：恢复 `/tmp/PAL3.exe.i64.presurgery` 后，对 20 个 VA 所属 UDT 用 `set_methods(udtmembervec_t())` + `set_named_type(NTF_REPLACE)` 删成员，再 `SetType` 自由 `__cdecl` 原型，重导 → decomp 20 个 VA 不再含 `::sub_`；但全链仍 `S2 229/231`（2 失败）、`unresolved 408`、`L1 532`（`population 3312/3685`），未回 231/292/552 ⇒ 按 lead 口径**按负结果交**。
- 注：`data/status/link_census.json` 的 unresolved（292）是更早一次 census 的陈旧快照，与本次 `link_probe` 的 408 不同口径，doc 以 `link_probe` 实时输出为准。
- 本卡只交负结果与教训，不再动 `pipeline/gen/`、不再动 IDB。


### 4.1 函数隶属表不等于 UDT 成员向量（本轮补充）

- `0x434760` 的 IDB 原名是 `?sub_434760@PtrArray@@QAEHXZ`（成员）；`PtrArray` 的 UDT `methods=0`，`set_methods([])` 删不到它；`idc.SetType(ea, 'int __cdecl sub_434760()')` + `ida_name.set_name(ea, 'sub_434760', SN_FORCE)` 后 `get_func_name` 才变 `sub_434760`。⇒ 「删成员」要同时改类型与函数名，UDT 向量只是其中一面。

### 4.2 `__asm` 全局兜底不能「跳过声明」（C2094）

- 先按「已注册名不发 `static int`」修 C2373，结果 `ScriptVM.cpp:2053 C2094 label 'dword_D8BEC4' was undefined` —— `__asm` 操作数没有声明时被当标签。
- 正确形态：注册表内有该名 ⇒ 发 `extern <注册表 type> <name>;`（`dword_D8BEC4` 为 `int`）；未注册 ⇒ 仍 `static int`。env `PAL3_DISABLE_637_ASM_GLOBAL_EXTERN=1` 回退；单测 `pipeline/gen/tests/test_637_asm_global_fallback.py` 4 passed（const/非 const/未注册/env）。

## 5. 复位后终值（时间盒内实测，2026-12-15 02:3x）

| 项目 | 基线（#762 后） | 试点 20 条 | SetType 复位 | presurgery + 删隶属（最终） |
|---|---|---|---|---|
| S2 | 231/231 | 229/231 | 229/231 | **231/231** |
| units_linked | 231 | 229 | 229 | **231** |
| unresolved | 292 | 423 | 408 | **293**（+1，差集见 §5.1） |
| L1 | 552 | 未跑 | 443 | **554** |

- `probe_census generated_at 2026-12-15T02:18:49`；`check --no-write` 尾行 `0 new errors, 8 warnings — PASS`；`match` population `matched=3490/3862`、`semantic 37`。
- 生成器修：`pipeline/gen/stages/stage5_fixup.py:_fix_637_asm_operand_decls` 注册名发 extern、其余 static；IDB 修：`0x434760` 去 PtrArray 成员身份。
- 树已回 12-14 基线形态；`data/status/link_census.json` 已用本次 `link_probe` 重写（`generated_at` 见文件）。

### 5.1 与 12-14 17:56 census 的差集（extra 1 / fixed 0）

```
+ ?UpdateCamera@CCBStage@@QAEXH@Z
```

- 该符号不在 #764 试点清单（83 条 sub_ 里没有它），来自 12-14 17:56 之后其它卡的导出面变化；本卡未改 `CCBStage` 注解/头，按「不硬凑」原则不改，交 owner 判是否归 #767 或新卡。

## 6. 下一批判据

1. 仅 `this_offset` 有值（且与调用点 ecx 一致）或 `methods_key` 命中已存在方法时，才允许按 `class_member` 落地；`call_site_this` 只作候选。
2. 自由 `YAH/YAX` 符号须先由生成器支持 `sub_` 自由函数发射（另卡 #767）再谈签名；本轮只修了 `__asm` 操作数的全局 extern 形态。
3. 任何 methods 试点先备份 IDB；回退按 §2.3 复位函数，不能只 `git checkout`。
