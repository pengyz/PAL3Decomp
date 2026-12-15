# 97 条「无 decomp」sub_ 的四值定谳与修法建议

> 只读审计。人口按任务卡固定 **97 条**：`data/status/sub_unresolved_triage.json`（#763，population 140，generated 2026-12-14）中 `?sub_` 族 140 条，按 VA/名字到 `asm/pal3/decomp/*.json` 匹配，97 条无对应 JSON。

## §0 结论

| 四值 | 条数 | 含义 |
|---|---:|---|
| `plan_excluded` | 96 | `decompile_plan` 显式 `decision=exclude`，`export_full.py:649` 在枚举 target 时跳过 |
| `export_filtered` | 0 | 在 identity 但被 `export_full.py:646-654` 的名字/`func_t` 过滤挡掉 |
| `not_in_identity` | 1 | `function_identity`/`functions` 无独立函数条目 |
| `no_body` | 0 | IDB 函数是 thunk/空桩，导出无体 |

- 96 条 `plan_excluded` 的原因：**between_std_methods 87 / crt_init 6 / crt_runtime 3**（`entity_decisions.json` 或 `external_exclusions.json`）。
- **0 条 export_filtered、0 条 no_body**：97 条在 PE `.text` 都有非空首指令字节（见 §3 body 列）；导出面缺失全部来自 plan exclude 或“不是独立 func_t”。
- **可立刻消掉 0 条**。理论最大 **87 条**：若 `between_std_methods` 的 87 条确为游戏逻辑，补 identity/functions 并把 plan 决策从 exclude 改 include 后可各消 1 条 unresolved；9 条 CRT 不应导出；1 条边界修正只影响引用本身。
- `current link_census` 对账：**293 unresolved / 140 sub / 100 sub-no-decomp**（03:14:24）；本表固定 97 是 #763 17:56 快照，当前 decomp 目录比该快照少 3 个匹配，故当前 100，不混用。

## §1 人口与匹配规则

- 固定人口：`sub_unresolved_triage.json` 的 140 条 `?sub_` 族（`#763` 已逐条映射 refs/body/归属）。
- 有 decomp 的判定：对每条 `?sub_XXXX@@...` 取 `sub_XXXX` 与 VA，匹配 `asm/pal3/decomp/*.json` 的 `name` 或 `address/va/start_ea`；97 条两者均无。
- 当前树对照：`link_census` generated 2026-12-15T03:14:24，census remaining 293，sub 140；同一匹配得 100，差 3 条来自 12-14 17:56 后 decomp 目录变化，**不额外扩人口**。

## §2 四值判定与导出机制

### 2.1 `plan_excluded`（96）

`export_full.py:509-540` 从 `data/annotations/decompile_plan/*.json` 读取 `decision=exclude` 的 VA 到 `skip_addrs`；`:646-654` 枚举 `idautils.Functions` 时，`:649` 直接 `continue`。所以这些函数即使 IDB 有体、`sub_unresolved_triage` 记为 `body=yes`，也不会生成 decomp JSON、不会进 codegen。

| plan 文件 | reason | 条数 |
|---|---|---:|
| entity_decisions.json | `between_std_methods` | 87 |
| external_exclusions.json | `crt_init` | 6 |
| external_exclusions.json | `crt_runtime` | 3 |

解读：87 条 `between_std_methods` 来自 2026-11 的 `skip_functions.json` 旧清单（`skip_reason=awaiting_signature`），是当前最大的“无 decomp”来源；6+3 条 `crt_init/crt_runtime` 是 CRT/运行时，属外部，不应导出。

### 2.2 `not_in_identity`（1）

- `sub_53F570` `0x53f570`：`function_identity` 无精确行；区间行是 `{'va': '0x0053f560', 'size': 89, 'class': 'TextureLib', 'kind': 'method'}`，即它落在 `TextureLib` 的 method `0x53F560`（size89）体内。
- PE body：`68 80 f5 53 00 e8 c7 3a` = `push   0x53f580; call   0x553041`；是函数内的 handler/跳板，不是独立 func_t。
- 因此 export 的 `idautils.Functions` 不会枚举它，`decomp` 也不会生成；要导出必须先 `add_func(0x53F570,...)` 或在调用方改指到 `0x53F560`，不能只补 identity。

### 2.3 `export_filtered`（0）

`export_full.py:646-654` 只有两类过滤：名字空/`nullsub_`/`j_`、`ea in skip_addrs`、`func_t.size<=1`。97 条里没有“在 identity、无 plan exclude、仍被名字/大小过滤”的样本；故本桶 0。

### 2.4 `no_body`（0）

97 条在 PE `.text` 的首 8 字节都非空，且首指令不是 `ret` 空桩；`sub_unresolved_triage` 的 `body` 全为 yes。故本桶 0。

## §3 97 条逐条定谳

列说明：`plan/reason` 为 `-` 表示不在 plan exclude（本表仅 `sub_53F570`）；`body(4B)` 来自 `original/PAL3.exe` PE 段映射；`影响` 是**若按修法执行**的 unresolved 预计变化，`0` 表示不应导出/不消。

| # | 符号 | VA | refs | caller class | plan/reason | body(4B) | 判定 | 修法 | 影响 |
|---:|---|---|---:|---|---|---|---|---|---:|
| 1 | `sub_4CE5C0` | `0x4ce5c0` | 3 | CCBStageCam | entity_decisions.json:between_std_methods | `56 57 8d b1 2c 09 00 00` | plan_excluded | 补 identity/functions，改 plan→include，重跑 export（确认是游戏逻辑才做） | 1 |
| 2 | `sub_4B70B0` | `0x4b70b0` | 2 | gbChain1DNode | entity_decisions.json:between_std_methods | `c7 01 b8 f3 56 00 c3 90` | plan_excluded | 补 identity/functions，改 plan→include，重跑 export（确认是游戏逻辑才做） | 1 |
| 3 | `sub_4D4EA0` | `0x4d4ea0` | 2 | CEffMgr | entity_decisions.json:between_std_methods | `8b c1 83 ca ff 33 c9 89` | plan_excluded | 补 identity/functions，改 plan→include，重跑 export（确认是游戏逻辑才做） | 1 |
| 4 | `sub_511630` | `0x511630` | 2 | CCBUICtrl | entity_decisions.json:between_std_methods | `56 8b f1 8b 8e 5c 02 00` | plan_excluded | 补 identity/functions，改 plan→include，重跑 export（确认是游戏逻辑才做） | 1 |
| 5 | `sub_51A400` | `0x51a400` | 2 | CCBUICtrl | entity_decisions.json:between_std_methods | `8b d1 57 b9 06 00 00 00` | plan_excluded | 补 identity/functions，改 plan→include，重跑 export（确认是游戏逻辑才做） | 1 |
| 6 | `sub_51B6E0` | `0x51b6e0` | 2 | CCBItemWindow | entity_decisions.json:between_std_methods | `8d 51 60 33 c0 83 c1 48` | plan_excluded | 补 identity/functions，改 plan→include，重跑 export（确认是游戏逻辑才做） | 1 |
| 7 | `sub_401070` | `0x401070` | 1 | RoleSystem | external_exclusions.json:crt_init | `83 ec 08 53 55 56 33 ed` | plan_excluded | 保持 CRT/外部引用，不导出；调用方按外部符号处理 | 0 |
| 8 | `sub_4019F0` | `0x4019f0` | 1 | UIScene | external_exclusions.json:crt_init | `83 ec 54 53 56 57 8b f9` | plan_excluded | 保持 CRT/外部引用，不导出；调用方按外部符号处理 | 0 |
| 9 | `sub_404350` | `0x404350` | 1 | GRPinput | external_exclusions.json:crt_init | `8b 44 24 08 85 c0 76 25` | plan_excluded | 保持 CRT/外部引用，不导出；调用方按外部符号处理 | 0 |
| 10 | `sub_404380` | `0x404380` | 1 | GRPinput | external_exclusions.json:crt_init | `8b 44 24 08 57 8b 7c 24` | plan_excluded | 保持 CRT/外部引用，不导出；调用方按外部符号处理 | 0 |
| 11 | `sub_407790` | `0x407790` | 1 | Actor | external_exclusions.json:crt_init | `83 ec 58 53 55 56 57 e8` | plan_excluded | 保持 CRT/外部引用，不导出；调用方按外部符号处理 | 0 |
| 12 | `sub_407EC0` | `0x407ec0` | 1 | RoleSystem | external_exclusions.json:crt_init | `83 ec 1c 53 56 8b f1 bb` | plan_excluded | 保持 CRT/外部引用，不导出；调用方按外部符号处理 | 0 |
| 13 | `sub_408010` | `0x408010` | 1 | RoleSystem | entity_decisions.json:between_std_methods | `83 ec 0c 55 56 8b f1 bd` | plan_excluded | 补 identity/functions，改 plan→include，重跑 export（确认是游戏逻辑才做） | 1 |
| 14 | `sub_4080F0` | `0x4080f0` | 1 | RoleSystem | entity_decisions.json:between_std_methods | `83 ec 0c ba 01 00 00 00` | plan_excluded | 补 identity/functions，改 plan→include，重跑 export（确认是游戏逻辑才做） | 1 |
| 15 | `sub_41F8C0` | `0x41f8c0` | 1 | Scene | entity_decisions.json:between_std_methods | `55 56 8b f1 33 ed 8b 8e` | plan_excluded | 补 identity/functions，改 plan→include，重跑 export（确认是游戏逻辑才做） | 1 |
| 16 | `sub_41FA90` | `0x41fa90` | 1 | - | entity_decisions.json:between_std_methods | `6a ff 68 9b f5 55 00 64` | plan_excluded | 补 identity/functions，改 plan→include，重跑 export（确认是游戏逻辑才做） | 1 |
| 17 | `sub_420200` | `0x420200` | 1 | - | entity_decisions.json:between_std_methods | `53 56 8b b1 e0 e0 00 00` | plan_excluded | 补 identity/functions，改 plan→include，重跑 export（确认是游戏逻辑才做） | 1 |
| 18 | `sub_420250` | `0x420250` | 1 | SceneMapPlayer | entity_decisions.json:between_std_methods | `8b c1 33 c9 c7 00 d8 aa` | plan_excluded | 补 identity/functions，改 plan→include，重跑 export（确认是游戏逻辑才做） | 1 |
| 19 | `sub_420380` | `0x420380` | 1 | RoleSystem | entity_decisions.json:between_std_methods | `8b 44 24 04 83 38 00 7d` | plan_excluded | 补 identity/functions，改 plan→include，重跑 export（确认是游戏逻辑才做） | 1 |
| 20 | `sub_4204B0` | `0x4204b0` | 1 | RoleSystem | entity_decisions.json:between_std_methods | `8a 44 24 14 83 ec 3c 84` | plan_excluded | 补 identity/functions，改 plan→include，重跑 export（确认是游戏逻辑才做） | 1 |
| 21 | `sub_4206F0` | `0x4206f0` | 1 | - | entity_decisions.json:between_std_methods | `53 56 33 d2 57 52 8b f1` | plan_excluded | 补 identity/functions，改 plan→include，重跑 export（确认是游戏逻辑才做） | 1 |
| 22 | `sub_420730` | `0x420730` | 1 | - | entity_decisions.json:between_std_methods | `53 8b 1d ec 16 c1 00 55` | plan_excluded | 补 identity/functions，改 plan→include，重跑 export（确认是游戏逻辑才做） | 1 |
| 23 | `sub_426EB0` | `0x426eb0` | 1 | Scene | entity_decisions.json:between_std_methods | `64 a1 00 00 00 00 6a ff` | plan_excluded | 补 identity/functions，改 plan→include，重跑 export（确认是游戏逻辑才做） | 1 |
| 24 | `sub_429A90` | `0x429a90` | 1 | UICamera | entity_decisions.json:between_std_methods | `83 ec 4c 56 8b f1 8a 86` | plan_excluded | 补 identity/functions，改 plan→include，重跑 export（确认是游戏逻辑才做） | 1 |
| 25 | `sub_434760` | `0x434760` | 1 | PtrArray | entity_decisions.json:between_std_methods | `51 53 56 8b f1 57 8b 4c` | plan_excluded | 补 identity/functions，改 plan→include，重跑 export（确认是游戏逻辑才做） | 1 |
| 26 | `sub_4947E0` | `0x4947e0` | 1 | MainPropUI | entity_decisions.json:between_std_methods | `8b 44 24 04 83 ec 18 56` | plan_excluded | 补 identity/functions，改 plan→include，重跑 export（确认是游戏逻辑才做） | 1 |
| 27 | `sub_494880` | `0x494880` | 1 | MainPropUI | entity_decisions.json:between_std_methods | `83 ec 64 53 55 56 8b 74` | plan_excluded | 补 identity/functions，改 plan→include，重跑 export（确认是游戏逻辑才做） | 1 |
| 28 | `sub_495CA0` | `0x495ca0` | 1 | - | entity_decisions.json:between_std_methods | `83 ec 74 53 55 8b ac 24` | plan_excluded | 补 identity/functions，改 plan→include，重跑 export（确认是游戏逻辑才做） | 1 |
| 29 | `sub_4B7020` | `0x4b7020` | 1 | Object3D | entity_decisions.json:between_std_methods | `8b 41 58 c3 90 90 90 90` | plan_excluded | 补 identity/functions，改 plan→include，重跑 export（确认是游戏逻辑才做） | 1 |
| 30 | `sub_4B70C0` | `0x4b70c0` | 1 | GeomNode | entity_decisions.json:between_std_methods | `64 a1 00 00 00 00 8b 4c` | plan_excluded | 补 identity/functions，改 plan→include，重跑 export（确认是游戏逻辑才做） | 1 |
| 31 | `sub_4B7220` | `0x4b7220` | 1 | GeomNode | entity_decisions.json:between_std_methods | `8a 0d 74 6f de 00 b0 01` | plan_excluded | 补 identity/functions，改 plan→include，重跑 export（确认是游戏逻辑才做） | 1 |
| 32 | `sub_4B8290` | `0x4b8290` | 1 | sg_emission_control | entity_decisions.json:between_std_methods | `e8 63 bf 09 00 25 01 00` | plan_excluded | 补 identity/functions，改 plan→include，重跑 export（确认是游戏逻辑才做） | 1 |
| 33 | `sub_4B8300` | `0x4b8300` | 1 | sg_emitter | entity_decisions.json:between_std_methods | `6a ff 68 48 64 56 00 64` | plan_excluded | 补 identity/functions，改 plan→include，重跑 export（确认是游戏逻辑才做） | 1 |
| 34 | `sub_4B8570` | `0x4b8570` | 1 | sg_emission_control | entity_decisions.json:between_std_methods | `83 ec 10 56 57 8b f9 8b` | plan_excluded | 补 identity/functions，改 plan→include，重跑 export（确认是游戏逻辑才做） | 1 |
| 35 | `sub_4B9E50` | `0x4b9e50` | 1 | - | entity_decisions.json:between_std_methods | `83 ec 0c 8d 54 24 00 33` | plan_excluded | 补 identity/functions，改 plan→include，重跑 export（确认是游戏逻辑才做） | 1 |
| 36 | `sub_4BA150` | `0x4ba150` | 1 | ParticleEffect | entity_decisions.json:between_std_methods | `51 d9 44 24 08 53 55 56` | plan_excluded | 补 identity/functions，改 plan→include，重跑 export（确认是游戏逻辑才做） | 1 |
| 37 | `sub_4BA270` | `0x4ba270` | 1 | ParticleEffect | entity_decisions.json:between_std_methods | `53 56 8b f1 57 bb 04 00` | plan_excluded | 补 identity/functions，改 plan→include，重跑 export（确认是游戏逻辑才做） | 1 |
| 38 | `sub_4BA3D0` | `0x4ba3d0` | 1 | ParticleEffect | entity_decisions.json:between_std_methods | `53 56 8b f1 57 b9 10 00` | plan_excluded | 补 identity/functions，改 plan→include，重跑 export（确认是游戏逻辑才做） | 1 |
| 39 | `sub_4BA770` | `0x4ba770` | 1 | ParticleEffect | entity_decisions.json:between_std_methods | `83 ec 0c 8b 44 24 10 56` | plan_excluded | 补 identity/functions，改 plan→include，重跑 export（确认是游戏逻辑才做） | 1 |
| 40 | `sub_4BACA0` | `0x4baca0` | 1 | ParticleEffect | entity_decisions.json:between_std_methods | `a1 98 a5 56 00 53 8b 1d` | plan_excluded | 补 identity/functions，改 plan→include，重跑 export（确认是游戏逻辑才做） | 1 |
| 41 | `sub_4C55F0` | `0x4c55f0` | 1 | CEffCylinder | entity_decisions.json:between_std_methods | `53 8b d9 55 56 8b 4b 20` | plan_excluded | 补 identity/functions，改 plan→include，重跑 export（确认是游戏逻辑才做） | 1 |
| 42 | `sub_4C5910` | `0x4c5910` | 1 | - | entity_decisions.json:between_std_methods | `56 57 8b f9 33 f6 8b 87` | plan_excluded | 补 identity/functions，改 plan→include，重跑 export（确认是游戏逻辑才做） | 1 |
| 43 | `sub_4C5940` | `0x4c5940` | 1 | CEffectSystem | entity_decisions.json:between_std_methods | `56 57 8b 7c 24 0c 8b f1` | plan_excluded | 补 identity/functions，改 plan→include，重跑 export（确认是游戏逻辑才做） | 1 |
| 44 | `sub_4C5980` | `0x4c5980` | 1 | CCBSystem | entity_decisions.json:between_std_methods | `64 a1 00 00 00 00 6a ff` | plan_excluded | 补 identity/functions，改 plan→include，重跑 export（确认是游戏逻辑才做） | 1 |
| 45 | `sub_4C5CD0` | `0x4c5cd0` | 1 | PAL3 | entity_decisions.json:between_std_methods | `53 8b d9 56 57 33 f6 8d` | plan_excluded | 补 identity/functions，改 plan→include，重跑 export（确认是游戏逻辑才做） | 1 |
| 46 | `sub_4C5D00` | `0x4c5d00` | 1 | CEffectSystem | entity_decisions.json:between_std_methods | `53 8b d9 56 57 8d b3 20` | plan_excluded | 补 identity/functions，改 plan→include，重跑 export（确认是游戏逻辑才做） | 1 |
| 47 | `sub_4C5FA0` | `0x4c5fa0` | 1 | CEffectSystem | entity_decisions.json:between_std_methods | `8b d1 53 81 ba 1c 80 01` | plan_excluded | 补 identity/functions，改 plan→include，重跑 export（确认是游戏逻辑才做） | 1 |
| 48 | `sub_4C60E0` | `0x4c60e0` | 1 | - | entity_decisions.json:between_std_methods | `53 55 8b 6c 24 0c 8b c1` | plan_excluded | 补 identity/functions，改 plan→include，重跑 export（确认是游戏逻辑才做） | 1 |
| 49 | `sub_4C90C0` | `0x4c90c0` | 1 | - | entity_decisions.json:between_std_methods | `83 ec 64 55 56 8b f1 57` | plan_excluded | 补 identity/functions，改 plan→include，重跑 export（确认是游戏逻辑才做） | 1 |
| 50 | `sub_4C9320` | `0x4c9320` | 1 | CEffgbParticle | entity_decisions.json:between_std_methods | `53 8b d9 55 56 8b 4b 20` | plan_excluded | 补 identity/functions，改 plan→include，重跑 export（确认是游戏逻辑才做） | 1 |
| 51 | `sub_4CAB30` | `0x4cab30` | 1 | CEffGrid | entity_decisions.json:between_std_methods | `83 ec 08 53 55 8b 6c 24` | plan_excluded | 补 identity/functions，改 plan→include，重跑 export（确认是游戏逻辑才做） | 1 |
| 52 | `sub_4CABE0` | `0x4cabe0` | 1 | CEffGrid | entity_decisions.json:between_std_methods | `81 ec 00 08 00 00 56 8b` | plan_excluded | 补 identity/functions，改 plan→include，重跑 export（确认是游戏逻辑才做） | 1 |
| 53 | `sub_4CAC70` | `0x4cac70` | 1 | CEffGrid | entity_decisions.json:between_std_methods | `83 ec 08 8b 41 70 8b 51` | plan_excluded | 补 identity/functions，改 plan→include，重跑 export（确认是游戏逻辑才做） | 1 |
| 54 | `sub_4CAD10` | `0x4cad10` | 1 | CEffCylinder | entity_decisions.json:between_std_methods | `83 ec 08 8b 41 74 53 55` | plan_excluded | 补 identity/functions，改 plan→include，重跑 export（确认是游戏逻辑才做） | 1 |
| 55 | `sub_4CB000` | `0x4cb000` | 1 | CEffCylinder | entity_decisions.json:between_std_methods | `83 ec 08 8b 41 74 53 57` | plan_excluded | 补 identity/functions，改 plan→include，重跑 export（确认是游戏逻辑才做） | 1 |
| 56 | `sub_4CB0C0` | `0x4cb0c0` | 1 | CEffCylinder | entity_decisions.json:between_std_methods | `51 8b 41 74 53 57 33 ff` | plan_excluded | 补 identity/functions，改 plan→include，重跑 export（确认是游戏逻辑才做） | 1 |
| 57 | `sub_4CB130` | `0x4cb130` | 1 | CEffGrid | entity_decisions.json:between_std_methods | `53 8b d9 55 56 8b 4b 20` | plan_excluded | 补 identity/functions，改 plan→include，重跑 export（确认是游戏逻辑才做） | 1 |
| 58 | `sub_4CCC60` | `0x4ccc60` | 1 | CEffMeteor | entity_decisions.json:between_std_methods | `83 ec 08 53 55 8b 6c 24` | plan_excluded | 补 identity/functions，改 plan→include，重跑 export（确认是游戏逻辑才做） | 1 |
| 59 | `sub_4CCD10` | `0x4ccd10` | 1 | CEffMeteor | entity_decisions.json:between_std_methods | `81 ec 00 08 00 00 56 8b` | plan_excluded | 补 identity/functions，改 plan→include，重跑 export（确认是游戏逻辑才做） | 1 |
| 60 | `sub_4CCDA0` | `0x4ccda0` | 1 | - | entity_decisions.json:between_std_methods | `83 ec 10 53 56 8b f1 33` | plan_excluded | 补 identity/functions，改 plan→include，重跑 export（确认是游戏逻辑才做） | 1 |
| 61 | `sub_4CD340` | `0x4cd340` | 1 | CEffMgr | entity_decisions.json:between_std_methods | `8b 41 18 56 8b 50 1c 89` | plan_excluded | 补 identity/functions，改 plan→include，重跑 export（确认是游戏逻辑才做） | 1 |
| 62 | `sub_4CD3A0` | `0x4cd3a0` | 1 | - | entity_decisions.json:between_std_methods | `8b 41 14 33 c9 3b c1 74` | plan_excluded | 补 identity/functions，改 plan→include，重跑 export（确认是游戏逻辑才做） | 1 |
| 63 | `sub_4CD3D0` | `0x4cd3d0` | 1 | CEffMeteor | entity_decisions.json:between_std_methods | `83 ec 08 8b 54 24 0c 8b` | plan_excluded | 补 identity/functions，改 plan→include，重跑 export（确认是游戏逻辑才做） | 1 |
| 64 | `sub_4CD500` | `0x4cd500` | 1 | CEffMeteor | entity_decisions.json:between_std_methods | `83 ec 78 55 56 57 8b f9` | plan_excluded | 补 identity/functions，改 plan→include，重跑 export（确认是游戏逻辑才做） | 1 |
| 65 | `sub_4CE030` | `0x4ce030` | 1 | CCBUICtrl | entity_decisions.json:between_std_methods | `56 8b 74 24 08 8b 06 50` | plan_excluded | 补 identity/functions，改 plan→include，重跑 export（确认是游戏逻辑才做） | 1 |
| 66 | `sub_4CE7F0` | `0x4ce7f0` | 1 | CCBStageCam | entity_decisions.json:between_std_methods | `8b 44 24 04 55 8b c8 c1` | plan_excluded | 补 identity/functions，改 plan→include，重跑 export（确认是游戏逻辑才做） | 1 |
| 67 | `sub_4CE8A0` | `0x4ce8a0` | 1 | CCBStageCam | entity_decisions.json:between_std_methods | `8b 44 24 04 57 8b c8 c1` | plan_excluded | 补 identity/functions，改 plan→include，重跑 export（确认是游戏逻辑才做） | 1 |
| 68 | `sub_4CE970` | `0x4ce970` | 1 | CCBStageCam | entity_decisions.json:between_std_methods | `8b 4c 24 04 81 ec e0 03` | plan_excluded | 补 identity/functions，改 plan→include，重跑 export（确认是游戏逻辑才做） | 1 |
| 69 | `sub_4CEA40` | `0x4cea40` | 1 | CCBStageCam | entity_decisions.json:between_std_methods | `8b 54 24 0c 56 8b 74 24` | plan_excluded | 补 identity/functions，改 plan→include，重跑 export（确认是游戏逻辑才做） | 1 |
| 70 | `sub_4D1FD0` | `0x4d1fd0` | 1 | CEffQuad | entity_decisions.json:between_std_methods | `83 ec 08 53 55 8b 6c 24` | plan_excluded | 补 identity/functions，改 plan→include，重跑 export（确认是游戏逻辑才做） | 1 |
| 71 | `sub_4D3010` | `0x4d3010` | 1 | CEffQuad | entity_decisions.json:between_std_methods | `53 8b d9 55 56 8b 4b 20` | plan_excluded | 补 identity/functions，改 plan→include，重跑 export（确认是游戏逻辑才做） | 1 |
| 72 | `sub_4D35E0` | `0x4d35e0` | 1 | - | entity_decisions.json:between_std_methods | `8b 41 1c 56 8d 14 c0 8d` | plan_excluded | 补 identity/functions，改 plan→include，重跑 export（确认是游戏逻辑才做） | 1 |
| 73 | `sub_4D36C0` | `0x4d36c0` | 1 | CEffQuake | entity_decisions.json:between_std_methods | `53 8b d9 55 56 8b 4b 20` | plan_excluded | 补 identity/functions，改 plan→include，重跑 export（确认是游戏逻辑才做） | 1 |
| 74 | `sub_4D48B0` | `0x4d48b0` | 1 | CEffShock | entity_decisions.json:between_std_methods | `83 ec 10 d9 81 a0 10 00` | plan_excluded | 补 identity/functions，改 plan→include，重跑 export（确认是游戏逻辑才做） | 1 |
| 75 | `sub_4D4AB0` | `0x4d4ab0` | 1 | CEffShock | entity_decisions.json:between_std_methods | `81 ec 00 08 00 00 56 8b` | plan_excluded | 补 identity/functions，改 plan→include，重跑 export（确认是游戏逻辑才做） | 1 |
| 76 | `sub_4D5A00` | `0x4d5a00` | 1 | CEffMgr | entity_decisions.json:between_std_methods | `56 33 d2 8b c2 be 08 00` | plan_excluded | 补 identity/functions，改 plan→include，重跑 export（确认是游戏逻辑才做） | 1 |
| 77 | `sub_5057B0` | `0x5057b0` | 1 | CCBStageCam | entity_decisions.json:between_std_methods | `53 56 57 8b 7c 24 10 8b` | plan_excluded | 补 identity/functions，改 plan→include，重跑 export（确认是游戏逻辑才做） | 1 |
| 78 | `sub_508460` | `0x508460` | 1 | CCBStage | entity_decisions.json:between_std_methods | `6a ff 68 fc 6d 56 00 64` | plan_excluded | 补 identity/functions，改 plan→include，重跑 export（确认是游戏逻辑才做） | 1 |
| 79 | `sub_511E20` | `0x511e20` | 1 | CCBStageScene | entity_decisions.json:between_std_methods | `53 8b d9 56 57 8d 73 10` | plan_excluded | 补 identity/functions，改 plan→include，重跑 export（确认是游戏逻辑才做） | 1 |
| 80 | `sub_515C90` | `0x515c90` | 1 | CCBSystem | entity_decisions.json:between_std_methods | `8b 54 24 04 53 8b 5c 24` | plan_excluded | 补 identity/functions，改 plan→include，重跑 export（确认是游戏逻辑才做） | 1 |
| 81 | `sub_516170` | `0x516170` | 1 | CCBUI | entity_decisions.json:between_std_methods | `8b d1 53 56 57 33 f6 b9` | plan_excluded | 补 identity/functions，改 plan→include，重跑 export（确认是游戏逻辑才做） | 1 |
| 82 | `sub_5163D0` | `0x5163d0` | 1 | CCBSystem | entity_decisions.json:between_std_methods | `53 56 8b f1 57 33 c9 33` | plan_excluded | 补 identity/functions，改 plan→include，重跑 export（确认是游戏逻辑才做） | 1 |
| 83 | `sub_519180` | `0x519180` | 1 | CCBUI | entity_decisions.json:between_std_methods | `53 55 56 8b f1 33 c0 33` | plan_excluded | 补 identity/functions，改 plan→include，重跑 export（确认是游戏逻辑才做） | 1 |
| 84 | `sub_51D5C0` | `0x51d5c0` | 1 | CCBSystem | entity_decisions.json:between_std_methods | `a1 ac 05 57 00 56 50 68` | plan_excluded | 补 identity/functions，改 plan→include，重跑 export（确认是游戏逻辑才做） | 1 |
| 85 | `sub_523CD0` | `0x523cd0` | 1 | UIGameFrm | entity_decisions.json:between_std_methods | `56 8b f1 e8 d8 ff ff ff` | plan_excluded | 补 identity/functions，改 plan→include，重跑 export（确认是游戏逻辑才做） | 1 |
| 86 | `sub_523D20` | `0x523d20` | 1 | UIGameFrm | entity_decisions.json:between_std_methods | `56 8b f1 e8 88 ff ff ff` | plan_excluded | 补 identity/functions，改 plan→include，重跑 export（确认是游戏逻辑才做） | 1 |
| 87 | `sub_523D70` | `0x523d70` | 1 | UIGameFrm | entity_decisions.json:between_std_methods | `56 8b f1 e8 38 ff ff ff` | plan_excluded | 补 identity/functions，改 plan→include，重跑 export（确认是游戏逻辑才做） | 1 |
| 88 | `sub_523DC0` | `0x523dc0` | 1 | UIGameFrm | entity_decisions.json:between_std_methods | `56 8b f1 e8 e8 fe ff ff` | plan_excluded | 补 identity/functions，改 plan→include，重跑 export（确认是游戏逻辑才做） | 1 |
| 89 | `sub_523E10` | `0x523e10` | 1 | UIGameFrm | entity_decisions.json:between_std_methods | `56 8b f1 e8 98 fe ff ff` | plan_excluded | 补 identity/functions，改 plan→include，重跑 export（确认是游戏逻辑才做） | 1 |
| 90 | `sub_53D1D0` | `0x53d1d0` | 1 | PAL3 | entity_decisions.json:between_std_methods | `6a ff 6a 00 e8 c7 54 ef` | plan_excluded | 补 identity/functions，改 plan→include，重跑 export（确认是游戏逻辑才做） | 1 |
| 91 | `sub_53D2F0` | `0x53d2f0` | 1 | PalScript | entity_decisions.json:between_std_methods | `56 8b 71 14 33 c0 57 85` | plan_excluded | 补 identity/functions，改 plan→include，重跑 export（确认是游戏逻辑才做） | 1 |
| 92 | `sub_53D460` | `0x53d460` | 1 | - | entity_decisions.json:between_std_methods | `6a ff 68 cb 8d 56 00 64` | plan_excluded | 补 identity/functions，改 plan→include，重跑 export（确认是游戏逻辑才做） | 1 |
| 93 | `sub_53DAD0` | `0x53dad0` | 1 | - | entity_decisions.json:between_std_methods | `8a 0d 58 3f 7b 01 b0 01` | plan_excluded | 补 identity/functions，改 plan→include，重跑 export（确认是游戏逻辑才做） | 1 |
| 94 | `sub_53F570` | `0x53f570` | 1 | - | -:- | `68 80 f5 53 00 e8 c7 3a` | not_in_identity | 改调用方 reloc 指向 0x53F560，或 add_func 后再导出 | 0 |
| 95 | `sub_541470` | `0x541470` | 1 | UIQuadManager | external_exclusions.json:crt_runtime | `8b c1 33 c9 8d 50 10 c7` | plan_excluded | 保持 CRT/外部引用，不导出；调用方按外部符号处理 | 0 |
| 96 | `sub_5427A5` | `0x5427a5` | 1 | RenderTarget | external_exclusions.json:crt_runtime | `ff 25 ac 90 60 00 55 8b` | plan_excluded | 保持 CRT/外部引用，不导出；调用方按外部符号处理 | 0 |
| 97 | `sub_543C42` | `0x543c42` | 1 | RenderTarget | external_exclusions.json:crt_runtime | `ff 25 50 91 60 00 55 8b` | plan_excluded | 保持 CRT/外部引用，不导出；调用方按外部符号处理 | 0 |

## §4 集中地址簇 / 调用方类（Top 5）

| 4KB 簇 | 条数 | 代表符号 |
|---|---:|---|
| `0x004c5000` | 7 | `sub_4C55F0`, `sub_4C5910`, `sub_4C5940`, `sub_4C5980`, `sub_4C5CD0` |
| `0x004ce000` | 6 | `sub_4CE5C0`, `sub_4CE030`, `sub_4CE7F0`, `sub_4CE8A0`, `sub_4CE970` |
| `0x00420000` | 6 | `sub_420200`, `sub_420250`, `sub_420380`, `sub_4204B0`, `sub_4206F0` |
| `0x004ba000` | 5 | `sub_4BA150`, `sub_4BA270`, `sub_4BA3D0`, `sub_4BA770`, `sub_4BACA0` |
| `0x00523000` | 5 | `sub_523CD0`, `sub_523D20`, `sub_523D70`, `sub_523DC0`, `sub_523E10` |

| 调用方类 | 引用次数 |
|---|---:|
| RoleSystem | 12 |
| CCBStageCam | 7 |
| ParticleEffect | 5 |
| UIGameFrm | 5 |
| CCBUICtrl | 4 |
| CEffCylinder | 4 |
| CCBSystem | 4 |
| CEffGrid | 4 |

## §5 修法建议与优先级

1. **P1（87 条，潜在 -87）**：`between_std_methods` 组全部是旧 `skip_functions.json` 的 `awaiting_signature`，并非“无体”。先按 `sub_unresolved_triage` 的 class_votes 逐类定归属；能补 `functions.json`/类方法/`identity` 的，再把 plan 决策从 `exclude` 改 `include`，重跑 export。不要一次把 87 条全改 include——先做 Top5 簇（`0x4c5000`/`0x4ce000`/`0x420000`/`0x4ba000`/`0x523000`）。
2. **P2（9 条，0）**：`crt_init 6 + crt_runtime 3` 保持排除；它们是 CRT/运行时，导出只会把运行时符号塞进 codegen，不解决游戏侧。
3. **P3（1 条，0）**：`sub_53F570` 是 `TextureLib` method 0x53F560 内偏移 0x10 的 handler/跳板，不是独立函数；核对唯一调用方（`86149811.obj`）的 reloc，能改指到 `0x53F560` 就不必新增函数；否则新开“func_t 边界修复”卡。
4. **不要直接删 unresolved**：本卡是导出面审计，不是链接裁决；87 条需先有源码级归属/名字，无法由本卡直接改。

## §6 复现

```bash
# 人口
python3 - <<'PY'
import json,glob,re
rows=json.load(open("data/status/sub_unresolved_triage.json"))["rows"]
decs=[]
for p in glob.glob("asm/pal3/decomp/*.json"):
 d=json.load(open(p)); decs.append((d.get("name",""), str(d.get("address") or d.get("va") or "").lower()))
def hit(r):
 va=r["va"].lower().replace("0x","")
 return any(x[0]==r["name"] or va in x[1] for x in decs)
print(len(rows), sum(not hit(r) for r in rows))  # 140 97
PY
```

JSON 逐条数据在 `data/status/sub_no_decomp_triage.json`；`body_bytes` 由 PE `original/PAL3.exe` 的节映射读取，非反汇编缓存。
