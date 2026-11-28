# #188 核对 #184 后的 4 份 L1 回退存证 + 提交门禁产物

只读分析 + 按归属提交；未跑 apply/export/codegen/probe/match，未改注解、未动基线。

## 0. 结论速览

4 份 `s4_diff_detail_regressed_20261128T*.json` **两份一类**，都不是「可忽略噪声」：

| 存证 | 生成时刻 | units / funcs | l1 | partial | 判定 |
|---|---|---|---|---|---|
| `T052606` | 05:26:06 | 150 / 829 | 195 | 832 | **混合**：真退化（C2DSpark 2 条）+ 单元编译 fail 债 |
| `T055107` | 05:51:07 | 149 / 825 | 195 | 828 | **并发污染**（另一会话在 05:4x 重建了 pal3/src 子集） |
| `T055734` | 05:57:34 | 149 / 825 | 195 | 828 | 同上（与 T055107 逐字段相同） |
| `T065314` | 06:53:14 | 150 / 829 | 195 | 832 | **混合**（与 T052606 单元集合、读数全等） |

判定口径（三项都给）：**population 未塌缩**（funcs 825–829、units 149–150，match 覆盖 1165/1279 一族）、**compile-skip 恒 1**（`CCBCamControl.cpp`）、**partial 只差 4 行**（832↔828）。因此既不是「可比域塌缩」，也不能整体判为噪声。

## 1. 开头原文（卡面第一条）

```
$ git status --short | wc -l
23
$ git status --short
 M data/status/adjudication_queue.json
 M data/status/evidence_ledger.json
 M data/status/pal3_registry.jsonl
 M data/status/s4_l1_identity_cur.json
 M data/status/vtable_transform_failures.md
 M docs/audit/2026-11-28-l1-relost-attribution.md
 M pipeline/_logs/loop_apply.log
 M pipeline/_logs/loop_codegen.log
 M pipeline/_logs/loop_probe.log
 m thirdparty/ghidra-mcp
 m thirdparty/pal3-redivivus
?? .zcode/workflow-drafts/
?? data/annotations/archive/gbBinkVideo_retired_20261125.json
?? data/status/archive/s4_diff_detail_regressed_20261128T052606.json
?? data/status/archive/s4_diff_detail_regressed_20261128T055107.json
?? data/status/archive/s4_diff_detail_regressed_20261128T055734.json
?? data/status/archive/s4_diff_detail_regressed_20261128T065314.json
?? docs/audit/2026-11-28-accept-165.md
?? docs/audit/2026-11-28-r8-batch1-oracle-8-gen.py
?? docs/audit/2026-11-28-r8-batch1-oracle-8.md
?? docs/audit/2026-11-28-uistatic-160-migration.md
?? docs/ui-inventory/
?? memory/
```

```
$ ls -la --time-style=+%Y-%m-%dT%H:%M:%S data/status/archive/s4_diff_detail_regressed_20261128T*
-rw-rw-r-- 1 peng peng 681381 2026-11-28T05:26:06 …T052606.json
-rw-rw-r-- 1 peng peng 675989 2026-11-28T05:51:07 …T055107.json
-rw-rw-r-- 1 peng peng 675989 2026-11-28T05:57:34 …T055734.json
-rw-rw-r-- 1 peng peng 681381 2026-11-28T06:53:14 …T065314.json
```

（`T052606` 与 `T065314` 同为 681,381B；`T055107` 与 `T055734` 同为 675,989B —— 与下文「两份一类」一致。）

## 2. 四份存证的「当时谁在跑」

| 时刻 | 当时管线 | 证据 |
|---|---|---|
| 05:12:38 / 05:15:13 / 05:18:34 / 05:20:04 | **#184 的 loop**（apply → export → codegen → probe） | `pipeline/_logs/loop_{apply,export,codegen,probe}.log` mtime；内容为 #184 的 S2 160/229 与 `C2DSpark.cpp` 新失败 |
| 05:26:06 | #184 自己 `match`（loop 之后立即跑） | `/tmp/r184/match.log` mtime 05:26:06，与存证同秒 |
| 05:51:07 / 05:57:34 | **另一会话**（非本卡） | 无任何我方 match 日志；同时段出现 `/tmp/ccct82b/` 与 05:51 的 `fakegreen-after.txt`，`/tmp/ccct82b/{codegen_restore,probe_restore}.log` 于 06:02:57 / 06:04:12 |
| 06:53:14 | 我方 #177 收尾 `match` | `/tmp/r177b/match.log` mtime 06:53:14 |

## 3. 逐份判据（units 明细，可复跑脚本见 §7）

```
+--------+-----+-----+---+-----+------+------+--------+--------+-------+--------+
| 存证   |units|funcs|l1 |part |UIPush|UIScene|TitleJDHY|TaskBook|AnimEX |C2DSpark|
+--------+-----+-----+---+-----+------+------+--------+--------+-------+--------+
| 052606 | 150 | 829 |195| 832 |  0   |  0   |   20   |  13    |  10   |   0    |
| 055107 | 149 | 825 |195| 828 |  18  |  14  |   0    |   0    |   0   |   0    |
| 055734 | 149 | 825 |195| 828 |  18  |  14  |   0    |   0    |   0   |   0    |
| 065314 | 150 | 829 |195| 832 |  0   |  0   |   20   |  13    |  10   |   0    |
+--------+-----+-----+---+-----+------+------+--------+--------+-------+--------+
```

- **X 态（052606 / 065314）**：`UIPushButton.cpp`、`UIScenePanel.cpp` 无 partial 行（该时刻两单元编译 fail，见 `probe_census` 06:45:37: `UIPushButton fail 4`、`UIScenePanel fail 4`）。
- **Y 态（055107 / 055734）**：两单元各有 18 / 14 行 partial —— **它们在 05:5x 那一刻是编译通过的**；同时 X 态里有的 `UITitle_JDHY`(20)、`TaskBookUI`(13)、`UIAnimateCtrlEX`(10) 归零。
- 该翻转与我方任何提交无时间关系（05:43/05:44 只改 `C2DSpark*.json`、`CCBStage.json`），且 `/tmp/ccct82b/*restore.log` 显示同期有另一会话在做 codegen/probe 恢复 ⇒ **判「并发污染」：两轮 match 拿到的 pal3/src 子集不同**。

## 4. 真退化项（判据 + 是否修回 + 最小修复动作）

L1 身份对比（HEAD 版 `data/status/s4_l1_identity_cur.json` = 199 项 → 工作树 195 项）实跑：

```
LOST 8 / ADDED 4  （net −4，与 match ratchet 202→195 的语义一致：202 那版基线含 2 个已下线符号）
LOST:
  C2DSpark::CreateStars(void)            0x4D6040? 5071264  28
  C2DSpark::~C2DSpark(void)              5070272           250
  UIPushButton::IsHidden(void)           4536528            11
  UIPushButton::`scalar deleting destructor'(uint) 4458400  30
  UIScenePanel::SetCoverTexture(int)     4512592            20
  UIScenePanel::`scalar deleting destructor'(uint) 4505088  30
  UITitle_BBTY::SetRemarkTextures(int)   4531376            82
  UITitle_BBTY::`scalar deleting destructor'(uint) 4529536  30
ADDED:
  UIAnimateCtrlEX::SetTextBottom(int)    5441936  13
  UIAnimateCtrlEX::`scalar deleting destructor'(uint) 4532272  30
  UITitle_JDHY::Render(void)             4926576 173
  UITitle_JDHY::`scalar deleting destructor'(uint) 4916512 30
```

| 组 | 判定 | 依据 | 是否被后续提交修回 | 最小修复动作 |
|---|---|---|---|---|
| **C2DSpark ×2** | **真退化（本仓 #184 引起，未修回）** | `pipeline/_logs/loop_probe.log:56` 明确列为「❌ 新失败（之前成功，现在失败）… C2DSpark.cpp L421/L422 C2440 'class gbTexture *' → 'unsigned long'」；`probe_census` 06:45:37 仍 `fail 2`；7a2ff8dda 之后的两笔提交 `1ed5219a9`(CCBStage)、`bc8363a32`(docs) 均未触碰 C2DSpark | **否** | 改**发射侧**：`LODWORD(this->m_Quad.sx) = *(p_pTexture5 - 8);` 的右值是 `gbTexture*`，需在赋值处补 `(unsigned long)`（`pipeline/gen/stages/*` 的 LODWORD 规则），或在注解侧把 `0x5848` 从 `gbUIQuad` 换为 4 个 `int` 让 Hex-Rays 不再发 LODWORD。**不在本卡修**（写面不含 generator/注解） |
| **UIPushButton ×2** | 类型债（单元编译 fail） | `probe_census` `UIPushButton fail 4` = 4×`C2660 UIInitSystem does not take 5 parameters`（L654/662/675/683）；符号定义存在（`.h:69`、`.cpp:737`） | 否 | 修 `UIInitSystem` 调用链签名（属 #81 `ev_0090/0091` 已登记项） |
| **UIScenePanel ×2** | 类型债 + #177 改名连带 | `probe_census` `UIScenePanel fail 4`（C2440 UIWnd→int ×2、double→TaskBookUI*、C2227 `_todo_456200`）；`SetCoverTexture` 已按 #166 迁至 UIScenePanel（旧名身份消失属预期） | 否 | 修 UIScenePanel.cpp 4 条编译错后 `0x44db50` 以新名回到比对（#81 `ev_0089`） |
| **UITitle_BBTY ×2** | 类型债（单元编译 fail） | `probe_census` `UITitle_BBTY fail 1`（函数指针形参报错） | 否 | 先修该单元 1 条编译错；`??_G` 自然回来 |
| **UIAnimateCtrlEX / UITitle_JDHY 各 2 条 ADDED** | **并发污染**（不是改进也不是退化） | 与 Y 态的 `UIPushButton/UIScenePanel` 复合同批出现/消失，均在另一会话 codegen 前后 | — | 无需动作；跨轮比较须带总体说明 |

## 5. 提交处置（逐笔显式路径）

| 笔 | 内容 | 归属 |
|---|---|---|
| A | `data/status/archive/s4_diff_detail_regressed_20261128T{052606,055107,055734,065314}.json` + 本报告 | #188 存证 |
| B | `data/status/{s4_l1_identity_cur.json,adjudication_queue.json,evidence_ledger.json,pal3_registry.jsonl,vtable_transform_failures.md}` | 门禁运行刷新的指标锚点（含本卡 `ev_0095`） |
| C | `pipeline/_logs/loop_{apply,codegen,probe}.log` | 已跟踪的 loop 基线刷新（#184 05:12–05:20 那次运行） |

**不执行「窄模式忽略 loop_*.log」的理由（卡面第 3 条与 #174 策略冲突，按证据取安全侧）**：

```
$ git ls-files pipeline/_logs | grep loop_
pipeline/_logs/loop_apply.log
pipeline/_logs/loop_check.log
pipeline/_logs/loop_codegen.log
pipeline/_logs/loop_export.log
pipeline/_logs/loop_match.log
pipeline/_logs/loop_probe.log
```

这 6 个文件**已被跟踪**；`docs/specs/2026-11-28-artifact-versioning-policy.md` §2 明写「同目录 `loop_*.log` 是已跟踪基线」，#174 只忽略了 `*_basefix_*.log` 形。若新增 `pipeline/_logs/loop_*.log` 忽略规则，`git ls-files` 交集是 **6 ≠ 0**，直接违反卡面自己给的证明条件（会把 6 个已跟踪文件从跟踪中藏掉）。故改为「按 C 笔刷新基线提交」，`.gitignore` 本次**不动**。

存证本身不受忽略规则影响（实测 `git check-ignore` 不命中）：`not-ignored data/status/archive/s4_diff_detail_regressed_20261128T052606.json`。

不在本卡写面、未提交：`docs/audit/2026-11-28-l1-relost-attribution.md`（M，属 #81 的文档，写面外）、`docs/**` 其余未跟踪件、`memory/`、`.zcode/`、`thirdparty/*`。

## 6. 收尾读数（实跑）

```
$ git status --short | wc -l      # 提交前 23 → 提交后 11
11
 M docs/audit/2026-11-28-l1-relost-attribution.md        ← 写面外（#81 文档）
 m thirdparty/ghidra-mcp
 m thirdparty/pal3-redivivus
?? .zcode/workflow-drafts/
?? data/annotations/archive/gbBinkVideo_retired_20261125.json
?? docs/audit/2026-11-28-accept-165.md
?? docs/audit/2026-11-28-r8-batch1-oracle-8-gen.py
?? docs/audit/2026-11-28-r8-batch1-oracle-8.md
?? docs/audit/2026-11-28-uistatic-160-migration.md
?? docs/ui-inventory/
?? memory/
```

三笔（逐笔 `git show --stat` 原文首行）：

```
1b6432397 evidence(#188): L1 回退存证 4 份 + 逐份归因报告
  5 files changed, 214488 insertions(+)
b83e9fbce status(#188): 指标锚点刷新（L1 身份 / 账本 / registry / 裁决队列）
  5 files changed, 143 insertions(+), 122 deletions(-)
68f26490a chore(#188): loop 基线日志刷新（#184 05:12–05:20 运行）
  3 files changed, 145 insertions(+), 90 deletions(-)
```

减少的 12 项全部在本卡写面内（`data/status` 5 + `archive` 4 + 报告 1 + `pipeline/_logs` 3，其中报告与存证同一笔）。剩余 11 项均写面外或未定归属（`docs/**`、`memory/`、`.zcode/`、`thirdparty/`、`data/annotations/archive/`），按卡面不夹带。

## 7. 复现命令

```
python3 - <<'PY'
import json
for f in ['052606','055107','055734','065314']:
    d=json.load(open(f'data/status/archive/s4_diff_detail_regressed_20261128T{f}.json'))
    u=d['units']
    print(f, len(u), sum(len(v) for v in u.values()), d['l1'], d['partial'])
PY

git show HEAD:data/status/s4_l1_identity_cur.json > /tmp/l1_head.json
python3 - <<'PY'
import json
h={(n,v) for n,v,_ in json.load(open('/tmp/l1_head.json'))}
c={(n,v) for n,v,_ in json.load(open('data/status/s4_l1_identity_cur.json'))}
print('LOST',sorted(h-c)); print('ADDED',sorted(c-h))
PY
```

## 8. 边界

- 本卡未重跑管线；C2DSpark 当前仍 `fail 2`（06:45:37 快照），若后续会话修好该单元，L1 应自动回来 2 条，无需重锚。
- 四份存证只证明「当时比对面」，不能外推为「当前质量」；`l1=195` 与 `204` 的差必须带「单元编译 fail / 并发污染 / 改名」三类归因才可引用。
