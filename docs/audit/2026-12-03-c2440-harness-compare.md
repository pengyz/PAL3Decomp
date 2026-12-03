# C2440 族：按生成码形态的归类（不逐行改）

- 日期：2026-12-03　任务：#355（C2440 族 142 条形态分类）
- 结论：本卡只做**归类 + 生成器形态判据**，不改生成器、不改注解。当前 census 实测 C2440=**113** 条/31 单元（卡面 142 是更早一代读数，差异见 §4）。
- 说明：本文件交付后曾从盘上消失（疑似并发清理），现按当前 census 重建；数值以盘上 `probe_census.json` 为准。

## 1. 读数口径

- 源：`data/status/probe_census.json`，`generated_at=2026-12-03T12:31:55`；`s2.results[].errors[]` 中 `code=='C2440'`。
- 计数脚本（可复现）：
  `python3 -c "import json,collections;d=json.load(open('data/status/probe_census.json'));print(sum(1 for u in d['s2']['results'] for e in u['errors'] if e['code']=='C2440'))"` → 113。

## 2. 按形态分桶（合计 113，和 = 113）

| 桶 | 条数 | 形态（VC6 原文） | 代表站点 | 生成期可归一？ |
|---|---|---|---|---|
| A void*→int | 4 | `cannot convert from 'void *' to 'int'` | InputSystem:35 | 可（`(int)(size_t)` 语义待核，暂不） |
| B 整数/数组→指针 | 17 | `unsigned long`/`unsigned long[3]` → `int *` | CCBStage:8027 | 部分可（数组元素取址 vs 强转需分） |
| C 指针→unsigned long | 20 | `class X *`/`int (__cdecl *)(...)` → `unsigned long` | CCBStage:2248 | 可（`(unsigned long)(void*)`，但 fp 需先定签名） |
| D 有/无符号 char* | 4 | `unsigned char *` ↔ `char *` | CCBRoleState:3183 | 不可（符号性错，注解层） |
| E type-cast 形 | 35 | `'type cast': cannot convert from 'class UIWnd' to 'void (__cdecl **)(...)'` | CCBRoleState:259 | 部分可（取址 vs 强转需分） |
| F 整数→枚举 | 5 | `long` → `enum UIButton::UIBUTTON_STATE` | UIButton:99 | 可（`(enum X)n`） |
| G 其它 | 28 | `unsigned short *` ↔ `unsigned __int16 *` 等宽度别名 | CCBRoleState:4854 | 不可（类型别名/注解层） |

## 3. 单元分布（前 12，合计 71/113）

| 单元 | 条数 |
|---|---|
| Role/RoleSystem.cpp | 12 |
| GameBase/PAL3.cpp | 11 |
| Combat/CCBRoleState.cpp | 9 |
| Combat/CCBStage.cpp | 7 |
| Misc/ScriptVM.cpp | 7 |
| GameBase/GRPinput.cpp | 6 |
| Misc/SaleUI.cpp | 6 |
| Misc/CCBUICtrl.cpp | 5 |
| Misc/UIButton.cpp | 5 |
| Misc/UIGameFrm.cpp | 4 |
| free_functions.cpp | 4 |
| Combat/CCBStageScene.cpp | 3 |

其余 19 单元各 1–3 条（完整清单可从同脚本按 `unit` 聚合得到）。

## 4. 与卡面 142 的差异

卡面写 142；当前 census 113，差 29 分布在：
- 上一代读数含已被 #340/#344/#347/#349/#352 修掉的站点（缓存 `m_pData`/`pSceneGraph`、C2094 连带、C2446 族等）；
- 本卡开工后又有他卡 codegen 重生成（树 229 单元），部分行号/条数随之变化。
- 归属：**113 是本卡可复核的当前值**，142 只作历史口径；不硬把 113 凑成 142。

## 5. 边界

- 纯只读：未改 `pipeline/gen/`、未改注解、未跑 codegen/apply/export/match。
- 复现：§1 脚本 + 按 `e['msg']` 分桶（脚本见 thread seq1 附件路径 `/tmp/c2440_stats.txt`、`/tmp/c2440_buckets.txt`）。
- 限制：分桶基于 VC6 报错原文，不含逐站 decomp 三层取证；需要落地的桶（B/C/E/F）应在下一张卡逐站核 decomp 后再改生成器。
