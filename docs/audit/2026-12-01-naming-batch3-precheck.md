# 命名批次3 前置探针：读数、阻断与 Top10 优先级（零落地）

- 卡：#149 批次3 前探针（只读取数）
- 结论时点：2026-11-30 02:5x（全部读数为当时盘面）
- 交付性质：只读取证。未跑 apply/export/codegen/probe/match，未改任何注解、未改 `pal3/src`。

## 1. 三道前置门槛的实测读数

| 门槛（来自 #151 §4） | 要求 | 实测 | 判定 |
|---|---|---|---|
| probe 编译成功单元 | ok ≥ 165 | **229 单元 / ok 159 / fail_own 70 / 错误 761**，`generated_at=2026-11-30T01:50:13` | **不满足**（差 6） |
| 枚举 include 缺陷 | 已修复 | `pal3/src/UI/UIButton.h:27`、`pal3/src/UI/UIStaticFlex.h:19` 仍以扁平枚举名作成员类型（`UIButton_UIBUTTON_STATE`、`UIStaticFlex_State` 未声明） | **未修复** |
| population | 回到 1232/1348 | `/tmp/c144_match2.log:198` 为 `population 1232/1348 -> 1158/1271`；`:216` `低于基线 204 ⇒ REGRESSION 须显式 --rebaseline` | **未回** |

复跑命令（只读）：

```bash
python3 -c "import json;d=json.load(open('data/status/probe_census.json'));s=d['s2'];print(s['total'],s['ok'],s['fail_own'],sum(len(r.get('errors',[])) for r in s['results']),d['generated_at'])"
sed -n '195,218p' /tmp/c144_match2.log
python3 -c "import json;print(len(json.load(open('data/status/s4_baseline.json'))['l1_identity']),len(json.load(open('data/status/s4_l1_identity_cur.json'))))"
```

结论：**批次3 的扩批条件一条都没满足**，现在扩批只会把 #144 那次 19 条 LOST 的归因噪音再放大一层。

## 2. 阻断的源头：枚举 include 缺陷没有注解落点

- 该缺陷不在 `structs/*.json` 里：`data/annotations/structs/` 下**没有** `UIButton*.json`、也没有 `UIStaticFlex*.json`（只有 `UIButtonPanel.json`、`UIButtonText.json`）。
- 头文件里的类型名由 codegen 从既有注解/模板拼出，扁平枚举名 `UIButton_UIBUTTON_STATE` / `UIStaticFlex_State` 没有对应的 `enum` 定义头 ⇒ 属于 **codegen 头文件发射层**的 include/定义问题，不是删一条注解就能修。
- 这一条不修，任何 `codegen all` 都会把 229 个单元里的 6 个打回 fail，并把 population 拉低；批次3 的 match 读数会与本次一样不可比。

## 3. Top10 候选（按「函数数 × 命名风险 × 探针成本」排序）

风险分级沿用 #143 口径：**A**=反编译原文直证字段用途；**B**=机器码直接证据但语义为推导；**缺证**=只剩引用、没有用途证据。

| # | 类 | 成员/偏移 | 函数数 | 现字节用途（证据） | 命名风险 | 结论 |
|---|---|---|---|---|---|---|
| 1 | UI3DModelNode | `0x68` | 5 | `UI3DModelNode_Unk0x68 = 0`（ctor 清 dword） | 低（但 0x64 已判 `m_pAdditiveBlend`，0x68 无用途证据） | 缺证 |
| 2 | CEffMgr | `0x43c`/`0x468` | 17 | 0x43c 调色板（B）；0x468 20 字节数组（memset 清） | 中 | 0x43c 可 B，0x468 缺证 |
| 3 | SoundMgrInterface | `0x254`/`0x259` | 19 | 0x254 6 个字节串；0x259 5 个字节串 | 中（需函数清单） | 缺证（未看用途） |
| 4 | ScriptVPBase | `0x12e0`/`0x12e4` | 45 | 0x12e0 4 个串；0x12e4 仅 aVP 串 | 中 | 缺证 |
| 5 | SCE_Sound | `0x25c`/`0x260` | 32 | `SCE_Sound_GetSpeedToVolume` 同时读 0x25c/0x260 传参 | 中（成对读，可能是区间端点） | 缺证 |
| 6 | CActor | `0x36`/`0xa0`/`0xa4`/`0x430`/`0x18c`/`0x190`/`0x198`/`0x1a8` | 30 | 0x430 调色板；0x198 8 串；0x18c/0x190/0x1a8 各 8 串 | **高**（对象指针长生命周期；0xa0 名为 `m_pOwner` 但语义不是 ARM 所有权） | 缺证 |
| 7 | CCBCamControl | `0x3f0`/`0x3f4` | 8 | 0x3f0 含 8 串；0x3f4 仅 `aUiSceneMap`（含 `CCTData` 串） | 中高（0x3f4 与 CCTData 交叉） | 缺证 |
| 8 | CCBItemWindow | `0x250`/`0x258` | 30 | 0x250 20 个串；0x258 11 串（含 `aUiDeal`） | 中 | 缺证 |
| 9 | TaskBookUI | `0x2518`/`0x251c` | 19 | 0x2518 仅 2 串（`aUiRoleInfoDlg`、`aUiSkillDlg`）；0x251c 全库 5 条指令：写 `0x44b09e`/`0x44b397`/`0x44b39d`、读 `0x44b1ea`/`0x44b212`，无模板串 | 低 | 两者均缺用途证据 |
| 10 | CEffObj | `0x1e4`/`0x1e8`/`0x1c4` | 9 | 0x1c4 写计数字节并 `+0x28`；0x1e4/0x1e8 引用混在各偏移 | 中 | 缺证 |

补充候选（未进 Top10）：

- `UIMap 0x48/0x4c`、`UISceneMap 0x7c/0x80`：前者需先确认 `UIMap` 142 个函数里哪些真正 `mov [reg+0x48]`；后者两个成员分别 ~4 条指令，但 `UISceneMap` 已有 19 条 P32 名字，扩批会产生同卷内冲突。
- `UIAnimateCtrlEX 0x2a0/0x2a4`：仅 1 个函数（`UIAnimateCtrlEX_Unk0180` 同时读两者），单点证据，**不宜**进批次。

## 4. 探针成本核算

- 本仓 `run_apply_export_idalib.py` 一次 apply+export 约 **167s**（3584 函数）；每批落地若要跑 apply+export+codegen+probe+match，单批净耗时 **≥ 8–10 分钟**，失败还要回退再跑一次。
- 单条改名对生成码的替换量：`0x64→m_pAdditiveBlend` 只换 2 行标识符（`UI3DModelNode.h:15`、`UI3DModelNode.cpp:25`），零字节变化（#151 已对账）。
- 因此**扩批的收益不在字节，而在生成码可读性**；在没有 A 级证据的 10 条上扩批，收益接近 0、风险是 19 条 LOST 级别。

## 5. 对批次3 规模的建议

1. **先阻断**：修枚举 include 缺陷（codegen 层）→ probe ok 回到 ≥165、population 回 1232/1348，才具备可比读数。
2. **再小批**：批次3 只取 **≤5 条**，且必须同时满足「A 级证据 + 类内函数 ≥10 + 该单元当前 ok」。按本表，目前**零条**同时满足。
3. **可立即做的替代**：先按类补「函数清单 + 用途行」（每类一次，约 10–20 分钟），把本表 10 条从缺证推到 A/B；这一步不改仓库，也不受探针门槛影响。
