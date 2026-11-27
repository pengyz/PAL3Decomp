# 第 1 批提交独立验收（StateUI 线三笔）+ 第 2 批前置判断

- 验收人：白砚（QA）
- 验收时点：2026-11-28 02:2x（本机时区，`date` 见 §8）
- HEAD：`d3ac389c3`（`annotations(graph)… #72`，在本卡创建后 8 秒落盘）
- 工作树：`git status --short | wc -l` = **396**（44 条已跟踪改动 + 352 条未跟踪）
- 被验对象：`271497295`、`bb90a2e53`、`d0a577e56` 三笔

## 0. 结论

**PASS（提交内容层）**，附三条非阻断记账/口径问题，交 PMO 收口：

1. 三笔提交的文件集合与各自标题一致，无 `asm/pal3/`、`pal3/src/`、无他卡注解夹带；`d0a577e56` 的 4 个 `data/status/` 文件是本卡标题声明的报告/快照，不是生成物混入。
2. 卡面「409 → 现 405」与 `git status` 现状 **396（本卡 02:29 实测）** 对不上；复跑时 02:30 已是 **397**，未跟踪项在变。差值可由本卡创建后 `d3ac389c3` 提交 10 个跟踪文件 + 期间新增未跟踪项解释，**不能用 409/405 去反推本批是否多提交**。本批可闭合的唯一权威数字是 `git show` 的 8 个文件。
3. StateUI 落位 20 员 / 171,244 / 6 段 pad 与 census 296B 全部实测成立；297B 与 296B 的 1B 差为 `0x25C37` 对齐占位（见 §4）。注意：census 洞（6 段 296B）与成员侧 C 级 char[]（5 段 10,247B）是两个口径，不能混写。
4. `271497295` 实际是 **15 个地址移除 / 9 个新增**（含 3 个 LineupUI 副本去重、3 个反向移入），不是简单的「13 条迁移」；StateUI 的 7 条新增在同批 `bb90a2e53`。旧地址在 StateUI 侧 0 残留；卡面第 5 条口径需改（见 §5）。

## 1. 三笔逐笔核（`git show --name-status` 原文）

| 提交 | 标题 | 文件数 | 文件全名单 |
|---|---|---|---|
| `271497295` | annotations(#151): 13 条 0x48xxxx 方法归属迁移 | 3 | `data/annotations/structs/LineupComp.json`、`LineupUI.json`、`MainEquipUI.json` |
| `bb90a2e53` | annotations(#161): StateUI 整表替换 | 1 | `data/annotations/structs/StateUI.json` |
| `d0a577e56` | docs(status): #151/#161 报告与旧名快照 | 4 | `data/status/archive/r151_stateui_size_attr_20261127.py`、`data/status/archive/r161_stateui_legacy_names_20261128.json`、`data/status/r151_stateui_size_attribution_20261127.md`、`data/status/r161_stateui_table_replace_20261128.md` |

`git show --stat` 合计行数：3 + 177/−285；1 + 288/−455；4 + 865。**三笔合计 8 个文件**。

检查结果：
- `271497295` / `bb90a2e53` 只含 `data/annotations/structs/*.json`，没有 `asm/pal3/`、`pal3/src/`、`data/status/`、`pipeline/`、`docs/`。
- `d0a577e56` 只含 `data/status/` 下 4 个文件，这是该笔标题「报告与旧名快照」的载体；不含 `asm/pal3/`、`pal3/src/`。
- 三笔均无多卡聚合的 `status` 文件、无 `data/status/struct_holes*` 的生成物混入。

## 2. 数量闭合（为什么 409/405 与 396 对不上）

本卡创建时卡面写「409 → 现 405」，#169 验收记录写「410 → 403」。本卡实测：

- HEAD `d3ac389c3`，`git status --short | wc -l` = **396（本卡 02:29 实测）**（44 已跟踪 + 352 未跟踪）。青岚 02:30 在同一工作树实测 **397**，多出的 1 条来自期间新增未跟踪项，不属三笔提交；这说明该数只能连时点引用。
- 三笔提交文件数 = **8**（§1）。
- `405 − 8 = 397`，`409 − 8 = 401`，都与 396 差 1–5 行；差值的可解释部分：
  - `d3ac389c3` 在 02:21:36 提交了 **10 个** `data/annotations/structs/*_graph.json`，均从工作树移出（本卡创建于 02:21:28，晚 8 秒）；
  - 期间有新未跟踪项出现（如 `docs/ui-inventory/`、`memory/` 目录），至少 +1 行；
  - 因此 **405 − 10 + 1 = 396** 与实测吻合，但这只能解释总账，不能精确归到三笔。
- 结论：卡面 409/405 是不同时点的快照，已随 #169 提交、#72 提交与在飞管线写入漂移；**本批自身用 8 个文件闭合，不拿 409/405 当判据**。需要 PMO 后续把卡面的起始数字改为「验收时实跑值+时点」，否则每张提交卡都会重复这条账差。

## 3. 独立复跑 check

命令：`python3 pipeline/cli.py check`（本卡验收时实跑，非引用 #161 结果）

- RC = **0**
- 原文行：`0 new errors + 34 frozen(advisory), 110 warnings — PASS`
- 与 #161 验收时「0 new + 34 frozen, 110 warnings」**逐项一致**；advisory 段（[D]/[A]/[B]）不计入门禁，`[D] FAIL 3`（CPK/gbChain1DNode/gbLightObj 未找到生成头）与 `[MemberExtent] scVARIANT_data 4B/5B` 均为既存 advisory。

## 4. StateUI 落位抽查

`data/annotations/structs/StateUI.json`：

- `binary_size` = **171,244**；`known_members` = **20**；`base_size` = 72；`bases` = `UIListBox@0`。
- **两个口径必须分开写**：
  - census 洞：6 段 / **296B**（见下）；
  - 成员侧 C 级 `char[]` 5 段 / **10,247B**：`0x48` 296、`0x25c08` 47、`0x26f48` 32、`0x26fb0` 152、`0x276f0` 9,720。
- `0x25c38`、`0x2699c`、`0x27340` 是 **census 的洞起点，不是 `known_members` 键**，不能写成成员 pad 段。

`data/status/struct_holes_20261125.json` 的 StateUI 条目：

```
size=171244 members=20 total_holes=6 hole_bytes=296
holes: 0x11b0–0x11c0 16, 0x25b88–0x25c08 128, 0x25c38–0x25c48 16,
       0x26398–0x263ac 20, 0x2699c–0x269f0 84, 0x27340–0x27360 32
```

- 逐段和 = 16+128+16+20+84+32 = **296**，与 `hole_bytes` 一致。
- 297B 与 296B 的 1B 差：`0x25c08 + 47 = 0x25C37`，census 下一洞从 `0x25C38` 起，`0x25C37` 是 align4 上取整的 1B 占位；census 只报 ≥4B 的洞，因此 297B=296B+该 1B。**不是漏落成员，也不是 census 错。**

## 5. 271497295 的地址变动抽查（15 个移除 / 9 个新增）

`git show 271497295` 的三个文件是「源文件」。用 `271497295^:` 与提交后逐地址比对，实际是 **15 个方法地址被移除、9 个新增**，不能只写「13 条迁移」：

**移除 15 个**
- MainEquipUI 7 个：`0x480530/0x4819a0/0x481ba0/0x481cb0/0x481eb0/0x482140`（→LineupUI 6 条）＋`0x4844a0`（→StateUI 1 条）。
- LineupComp 5 个：`0x483fa0/0x484140/0x4841b0/0x484e10/0x484e30`（→StateUI 5 条）。
- LineupUI 3 个去重删除：`0x483650 CreatePreviewScene`、`0x484360 GetSlotRect`、`0x484810 RebuildNavPage`——三个地址在 StateUI 现文件里都还在，属副本清理。

**新增 9 个（本笔只动 LineupUI）**
- 6 个迁移：`0x480530 UpdateFadeAlpha`、`0x4819a0 LoadFromFile`、`0x481ba0 SetAdornVisible`、`0x481cb0 SelectWithSound`、`0x481eb0 ShowPanelsWithSound`、`0x482140 RenderEquipDetails`。
- 3 个反向移入：`0x480070 ShowPanels`、`0x480450 DispatchCmd`、`0x482c90 AutoScrollParticles`；这三个键现已不在 StateUI（StateUI 侧的移除发生在同批 `bb90a2e53` 的整表替换，不是 `271497295` 本身）。

**净账**
- 本笔的 15 移除 + 9 新增 = 24 个地址变动；其中「6→LineupUI、7→StateUI」是跨两笔的迁移，StateUI 的 7 条新增在 `bb90a2e53`。
- StateUI 现 `methods` 共 **38** 个，与 #161 的 −3+9 净变化一致；旧地址在 StateUI **0 残留**。
- 卡面第 5 条「只出现在 LineupUI/MainEquipUI/LineupComp」应改为「源三文件共移除 15 个地址；6→LineupUI、7→StateUI、3 个 LineupUI 副本去重；另有 3 个反向移入 LineupUI」，否则 PMO 拿 13 条去核 #151 会对不上。

## 6. 剩余 396 项（02:29 时点；02:30 已 397）：生成物 vs 待提交产物

按路径模式 + 扩展名 + mtime 分类（完整逐文件表见 `docs/handoff/commit-backlog-map.md` 的 403 行快照）：

| 类别 | 数量 | 判据 | 处置 |
|---|---:|---|---|
| `pipeline/_logs/*` + `data/status/*.log` | 154 | loop/match 直写日志，mtime 与最近管线运行同步 | **可丢弃**（随管线覆盖） |
| `data/status/*.json|jsonl` | 70 | census/s4_baseline/registry 等，写入方为 match/apply/export | **随管线再生**；是否版本化由 PMO 定（B4） |
| `data/status/archive/*` 非日志/非 JSON | 22 | 历史归档正文/快照 | **PMO 定**是否保留；默认不作为本批提交 |
| `data/annotations/structs|globals|literal_pool` | 18 | 注解改动，属在飞/未提交卡产物 | **待提交产物**，按卡逐文件 |
| `docs/**` | 105 | audit/specs/handoff/knowledge/ui-inventory 报告 | **待提交产物**，按卡/按批 |
| `data/status/*.md` 报告 | 15 | r<N>/诊断报告 | **待提交产物**（可归 B3 文档批） |
| `tests/*` | 3 | 新增用例 | **待提交产物** |
| `tools/*` | 2 | r7_check/ida 脚本 | **待提交产物**（工具批） |
| `README.md`、`include/gbengine/*.h` | 2 | 手工改动 | **待提交产物** |
| `.zcode/`、`memory/`、`original/*.i64.bak` | 3 | 非产出物/备份 | **不入库**（建议 gitignore） |
| `thirdparty/ghidra-mcp`、`thirdparty/pal3-redivivus` | 2 | 子模块指针 | 单独裁决，不随本批 |

合计 154+70+22+18+105+15+3+2+2+3+2 = **396**。其中 `asm/pal3/`、`pal3/src/` 在当前 `git status` 中为 **0 条**（生成树不在工作树状态里），已符合「不夹带生成物」的要求。

## 7. 第 2 批前置判断

- **可开**：按 #170 的 B1（24 项，全部有主注解文件），但必须逐文件 `git add`、禁 `-A`；先跑 `apply→export→check` 再提交，不能只拿本审计当门禁。
- **不可开/需 PMO**：
  - B7 的 9 项（无卡号/待认领）不得随任何批提交；需 PMO 指认承接卡。
  - B2（2 项跨卡共改）须先按成员拆分；B4/B5（253 项 status/archive）是否版本化由 PMO 定；B3 文档批按卡再拆，不能整目录 `git add`。
- **本批遗留**：`d0a577e56` 把 4 个 `data/status/` 文件提交在 `docs(status)` 标题下，超出该卡 writeScopes（若严格按 `docs/`）——需 PMO 追认或改提交说明；不影响文件内容。

## 8. 复现命令（全部本卡实跑）

```
date -Is
git rev-parse --short HEAD
git status --short | wc -l
for c in 271497295 bb90a2e53 d0a577e56; do git show --stat --name-status $c; done
python3 pipeline/cli.py check
python3 - <<'EOF'  # StateUI 成员/尺寸
import json; d=json.load(open('data/annotations/structs/StateUI.json'))
print(d['binary_size'], len(d['known_members']))
EOF
python3 - <<'EOF'  # census StateUI 洞
import json; d=json.load(open('data/status/struct_holes_20261125.json'))
print([c for c in d['classes'] if c['cls']=='StateUI'])
EOF
```

## 9. 需要 PMO 收口的三条

1. 卡面「409→405」与实跑 396 的时点差：请把提交卡起始数改为「开卡时实跑值+时点」，并承认 #169 的 410→403 是另一时点；本批以 8 个文件闭合。
2. `d0a577e56` 的 4 个 `data/status/` 文件在 `docs(status)` 标题下，writeScope 需追认或补说明。
3. 卡面第 5 条「迁移只出现在 LineupUI/MainEquipUI/LineupComp」应改为「6→LineupUI、7→StateUI；源三文件只删」。
