# probe 回归基线清账：CCCTData.cpp 陈旧条目（#206）

## 0. 结论

- 旧基线 `data/status/baselines/latest.json`（2026-11-26T19:16:35）与 2026-11-30T14:19:51 census 的全量差异：**消失 1、新增 1、错误数变化 18（15 纯改善 + 3 净减但含新增错误）；按 (code,msg) 多重集有真回归 3 条，不是 0**。
- 消失单元只有 `pal3/src/Combat/CCCTData.cpp`，是 #58 把它重铸为 method-less 后的预期结果；已按**方案 A**只删这一条，其余条目一字未动。
- 刷新后 `probe all` 不再出现 `[vanished] ... CCCTData.cpp`；但回归门仍 rc=1，原因是 3 个单元在“当前基线 vs 当前代码”比较里出现**真新增错误**（RoleSystem 4×C2094、SaleUI 4×C2107+2×C2102、UIGameFrm 1×C2440）。这些不是本卡能洗的，保留红色，另案归因。
- `s4_baseline.json` 未由本卡改动；它在 14:28:28 已被 lead 的单独 match 改过（L1 204→207），早于本卡 14:35 的编辑，`git status` 非空是既存状态，不是本卡写入。

## 1. 差异分类（旧基线 vs 14:19:51 census）

| 类别 | 数量 | 明细 | 判定 |
|---|---|---|---|
| 消失单元 | 1 | `pal3/src/Combat/CCCTData.cpp` | 预期变更（#58） |
| 新增单元 | 1 | `pal3/src/Misc/ScreenEffectRingNode.cpp`（status=ok，0 错） | 预期变更（codegen 新增 ok 单元） |
| 纯改善单元 | 15 | CCBCamControl 1→0、CCBStage 26→21、CCBStageCam 5→1、LineupUI 23→11、MainEquipUI 2→1、MainPropUI 5→4、RoleStatePanel 1→0、UISceneFrm 10→0、UIScenePanel 4→2、UITitle_JDHY 6→0、Scene 24→22、PalScript 33→28、EquipUI 9→6、StateUI 6→4、free_functions 85→76 | 纯改善 |
| 净减但含新增错误 | 3 | RoleSystem 45→31（+4 C2094）、SaleUI 35→33（+4 C2107 +2 C2102）、UIGameFrm 12→10（+1 C2440） | 真回归（按 code,msg 多重集） |
| 真回归（旧→新新增失败/新增错误） | 3（即上行的 3 个单元，按 code,msg 多重集计） | RoleSystem：C2094 旧0→新4；SaleUI：C2107 旧 msg 计数 3→7（+4）、C2102 旧0→新2；UIGameFrm：新增 1 条 C2440 | 真回归，不刷 |
| 无法判定 | 0 | — | — |

> 说明：`data/status/baselines/latest.json` 是 11-26 旧基线，所以 18 个“错误数下降”里含 11-26 之后累积的修复；其中 15 个纯改善、3 个净减但同时含新增错误（按 (code,msg) 多重集仍算真回归）。本卡只对“单元集合”变化负责，不据此重锚错误数。

## 2. 消失单元证据链

1. `ls pal3/src/Combat/CCCTData.cpp` → `没有那个文件或目录`（源单元已不存在）。
2. `data/annotations/structs/CCCTData.json`：`methods` 长度 0、`binary_size` 430000（method-less 实体，不再产出 .cpp 定义体）。
3. 对应卡：#58「CCCTData 池 union / tagCCT[2000]」把该类重铸为 method-less；单元 230→229 是预期。

## 3. 刷新动作（方案 A）

```bash
# 仅删 s2 中 "pal3/src/Combat/CCCTData.cpp" 一条，并更新 timestamp
python3 - <<'PY'
# 手删该 key 的 JSON 块 + timestamp 更新（见本次执行记录）
PY
```

| 项 | 前 | 后 |
|---|---|---|
| timestamp | 2026-11-26T19:16:35.168886 | 2026-11-30T14:35:17 |
| 总条目 | 995 | 994 |
| s2 条目 | 229 | 228 |
| s2 ok | 157 | 157 |
| s2 fail | 72 | 71 |
| sha256 | `30148c8028fde204abcf4174e90fcd6ee018441598c6d599a2e6e72ebdc9d581` | `afed6e1eb034337a5c0e2a015efc11acfabd5a4d8d8178937186d79908ac1c9b` |

diff 片段：

```
-    "pal3/src/Combat/CCCTData.cpp": {
-      "status": "fail",
-      "error_count": 15,
...
-    },
```

## 4. 复跑验证

```bash
python3 pipeline/cli.py probe all > /tmp/c206_probe.log 2>&1; echo RC=$?
```

末段原文（关键三行）：

```
S2 cpp: 162/229 ok | own-fail 67 | imported-only 0  (38s)
[Baseline] NOT refreshing: regressions detected (exit 1).
```

`grep -n vanished /tmp/c206_probe.log` → 无命中（`NO_VANISHED`）。

但同一份日志仍判红，真新增错误（保留、不洗）：

```
pal3/src/Role/RoleSystem.cpp 45->31 真新增 4 {'C2094':4}
  L809 var_18/var_4/var_8/var_C undefined
pal3/src/Misc/SaleUI.cpp 35->33 真新增 6 {'C2107':4,'C2102':2}
  L756/L757/L9276
pal3/src/Misc/UIGameFrm.cpp 12->10 真新增 1 {'C2440':1}
  L737 char* -> unsigned long*
```

这三处属于当前代码/基线的真实变化（#205 正在归因 L1 198 的邻域），本卡不 `--save-baseline`、不删除、不白名单。

## 5. s4_baseline 未被本卡改动的证明

```bash
stat -c '%y' data/status/s4_baseline.json
# 2026-11-30 14:28:28.794519090 +0800   （早于本卡 14:35 的 latest.json 编辑）
sha256sum data/status/s4_baseline.json
# 999e8547904b59bbc5c9f362ca419dd7cb458a4a1af2eb1bbda04510802636b8
git diff --stat -- data/status/s4_baseline.json
# 文件是 M，但 diff 为 lead 14:21 单独 match 的 204→207；不是本卡写入
```

本卡写域只有 `data/status/baselines/latest.json` 与本 doc；未跑 apply/export/codegen/match，未动 `s4_baseline.json` 与 `--rebaseline`。

## 6. 残留风险

- latest.json 的 error_count 仍停在 11-26（改善未同步），后续若要“错误数也收敛”需另开卡全量重锚；本卡按最小动作只处理蒸发。
- probe 仍 rc=1 是三处真新增错误，需 #205 归因后单独清；本卡只保证 `[vanished]` 不再误报。
