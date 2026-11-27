# 生成物版本化策略（2026-11-28，#174）

- 依据：`docs/handoff/commit-backlog-map.md` §3/§6 的「生成物 vs 待提交产物」两栏判断（#170）
- 落地改动：`.gitignore` 只新增 2 条规则；本文是策略与例外清单
- 本卡**不提交**任何文件（未执行 `git add` / `git commit`）

## 0. 一句话结论

**生成树（`asm/pal3/`、`pal3/src/`、`include/pal3/gen/`）早已被忽略，工作树噪声的大头不是"生成物"，而是 `data/status/archive/` 里 227 个未跟踪的卡证据文件与 `docs/` 下 100+ 份报告——这些不能忽略，必须随卡提交或由 PMO 裁决。** 本次只把两个"确定无人引用、可再生成"的个体加进忽略，其余进例外清单。

## 1. 现状核对（不是猜的）

已有规则已覆盖生成树，实测命中：

```
$ git check-ignore -v asm/pal3/decomp/AStarPathFinder_AStarPathFindervoid_00401000.json
.gitignore:128:asm/   asm/pal3/decomp/...
$ git check-ignore -v pal3/src/Misc/UIGameFrm.cpp
.gitignore:134:pal3/src/   pal3/src/Misc/UIGameFrm.cpp
$ git check-ignore -v include/pal3/gen/scalar_typedefs.h
.gitignore:135:include/pal3/gen/   include/pal3/gen/scalar_typedefs.h
```

⇒ `asm/pal3`、`pal3/src` 在 `git status` 中为 0 条，且 `git ls-files asm/pal3`=0、`git ls-files pal3/src`=0（没有任何生成物被跟踪）。**生成树问题已在 2026-09 及之前解决，本次无需新增规则。**

## 2. 三类处置

| 类别 | 路径 / 规模（本卡时点） | 处置 | 判据 |
|---|---|---|---|
| 纯再生 · 可忽略 | `pipeline/_logs/*_basefix_*.log`（3 条，一次性运行日志，无卡引用） | **忽略**（本次新增） | 每次运行覆盖；同目录 `loop_*.log` 是已跟踪基线，故只忽略该形 |
| 纯再生 · 可忽略 | `original/PAL3.exe.i64.bak-20261125-retire`（85MB） | **忽略**（本次新增） | 已被现库取代的退役备份，任何工具不读；`#170 §3` 亦建议忽略 |
| 再生但被引用 · 不忽略 | `data/status/archive/**`（227 条未跟踪：146 log / 59 json / 21 py / 1 txt） | **不忽略** | 见 §4：卡证据直接引用这些日志/脚本（例：`#169` 证据引用 `archive/r161_apply2_20261128.log`） |
| 再生但须版本化 | `data/status/*.json`（census / s4_baseline / struct_holes / registry）、`data/status/baselines/latest.json` | **保留跟踪，禁止忽略** | 指标锚点，`status`/`match`/`verify` 直接读 |
| 待提交产物 | `docs/**`（audit 78 / specs 18 / handoff 6 / knowledge 3 / ui-inventory 1）、`data/annotations/**`、`tests/**`、`tools/**`、`README.md`、`include/gbengine/*.h` | **保留跟踪** | 这些是卡的交付物，不是生成物 |
| 例外 · 问 PMO 再定 | `memory/`、`.zcode/workflow-drafts/`、`thirdparty/ghidra-mcp`、`thirdparty/pal3-redivivus`、`data/status/pending/` | **不动** | 归属或去留未定，见 §5 |

## 3. 本次 .gitignore 改动与验证

新增（`.gitignore` 末尾，共 7 行含注释）：

```gitignore
original/PAL3.exe.i64.bak-20261125-retire
pipeline/_logs/*_basefix_*.log
```

逐条证明「没有藏掉任何已跟踪文件」：

```
$ git ls-files | grep -E 'PAL3\.exe\.i64\.bak-20261125-retire|_basefix_.*\.log' | wc -l
0
# 全局「已跟踪却被忽略」计数：改动前 240 → 改动后 240（delta=0；240 条是既存债务，见 §5）
```

命中样例（`git check-ignore -v` 原文）：

```
.gitignore:211:original/PAL3.exe.i64.bak-20261125-retire   original/PAL3.exe.i64.bak-20261125-retire
.gitignore:213:pipeline/_logs/*_basefix_*.log   pipeline/_logs/apply_export_basefix_20261126.log
.gitignore:213:pipeline/_logs/*_basefix_*.log   pipeline/_logs/codegen_basefix_20261126.log
```

基线文件未被忽略（逐条 `git check-ignore` 不命中）：

```
OK-not-ignored data/status/s4_baseline.json
OK-not-ignored data/status/baselines/latest.json
OK-not-ignored data/status/struct_holes_20261125.json
# data/status/probe_census.json 命中 .gitignore:183 —— 该规则 2026-09 起就存在（probe 每次重写的快照），非本次新增
```

落地前后工作树（`git status --short | wc -l`）：**387 → 384**（减少 4 项：3 条 basefix 日志 + 1 个 85MB 退役备份；同期新增 1 个未跟踪文件，故净 −3）。
减少项中没有「本该提交的卡产物」：3 条 basefix 日志内容与 `loop_*.log` 同批运行、无卡引用；退役备份无任何引用。

## 4. 关键发现：#170 的「154 条日志可丢弃」不能一刀切

#170 §6 把 `pipeline/_logs/*` 与 `data/status/*.log` 共 154 条标「可丢弃（随管线覆盖）」。核对发现两类不同：

1. **确实可弃**：`pipeline/_logs/` 下当次运行的 `loop_*.log` 覆盖写，值不跨轮次。
2. **不可弃**：`data/status/archive/*.log` 是**卡的验收证据**，被提交说明与报告直接引用（`#169` 证据行引用 `archive/r161_apply2_20261128.log`、`archive/r161_export_20261128.log`；`#156` 引用 `/tmp/t6*.log` 之外的归档行）。忽略它们会让证据链断掉。

⇒ 策略：**日志分两处**。`pipeline/_logs/` 当次日志可不入库；`data/status/archive/` 里被卡引用的日志，**随卡提交**（或由卡把关键行摘进报告，再允许丢弃）。这条写进新卡写面要求（§6）。

## 5. 例外清单（需 PMO 裁决，本卡不动）

| 项 | 规模 | 为什么要 PMO |
|---|---|---|
| `data/status/archive/**` 未跟踪 | 227 | 混合了卡证据（应提交）与纯产物（可弃），需按卡分批 |
| `data/status/*.json` 未跟踪 | 70 | #170 B4：census/baseline 是否版本化需裁决 |
| `memory/` | 1 条目录 | 非本仓产物，是否 gitignore 未定 |
| `.zcode/workflow-drafts/`、`thirdparty/*` | 4 | 工具/子模块指针，去留未定 |
| `.superpowers/sdd/**` 等 | 240 条**已跟踪却被忽略** | 既存债务：`.gitignore` 早先规则覆盖了已跟踪文件；清理需单独卡，**不属本卡范围**（本卡只保证新增规则 delta=0） |

## 6. 新卡应如何声明写面

- 写注解 / 报告 / 状态快照：`writeScopes` 写具体文件或目录（例：`data/annotations/structs/X.json`、`docs/handoff/r<N>-<date>/`）。
- 写生成树（`asm/pal3/`、`pal3/src/`、`include/pal3/gen/`）：**不需要声明**，已忽略、不产生 diff。
- 写 `data/status/`：默认**不声明**（随管线再生）；若要交付基线快照，明确写 `data/status/<file>.json` 并在提交说明里给"为什么这份要版本化"。
- 引用日志当证据：在提交前把该日志加进该卡的提交范围（或摘录关键行进报告），不要指望它在工作树里永远存在。
- 提交前自检：`git status --short | wc -l`、`git ls-files -ci --exclude-standard | wc -l`（应保持 240，非本卡新增）、`git check-ignore -v <新增忽略路径>`。

## 7. 复现命令

```bash
cd /home/peng/workspace/PAL3Decomp
git check-ignore -v asm/pal3/decomp/*.json | head -1
git check-ignore -v pal3/src/Misc/UIGameFrm.cpp include/pal3/gen/scalar_typedefs.h
git ls-files asm/pal3 | wc -l; git ls-files pal3/src | wc -l
git ls-files | grep -E 'PAL3\.exe\.i64\.bak-20261125-retire|_basefix_.*\.log' | wc -l   # 期望 0
git ls-files -ci --exclude-standard | wc -l                                             # 期望 240
git check-ignore -q data/status/s4_baseline.json || echo "OK baselines tracked"
git status --short | wc -l
```
