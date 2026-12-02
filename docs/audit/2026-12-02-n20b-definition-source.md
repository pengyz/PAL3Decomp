# N20b 定义源打通：`0x00516120` / `0x004c0620`（#285）

日期：2026-12-02（Asia/Shanghai）　　写域：`data/annotations/decompile_plan/entity_decisions.json`、本文件。

## 0. 结论

| # | 读数 | 结果 |
|---|---|---|
| ① | plan 两行 `decision/exclude→decompile`、`reason→compiler_product`（并删两行的 `skip_payload/skip_reason`） | 已改，diff `4 insertions(+), 11 deletions(-)`，只这两个 VA |
| ② | `apply→export` 后 decomp 文件 | **出现**：`asm/pal3/decomp/CCBUI_~CCBUIvoid_00516120.json`、`CEffObj_~CEffObjvoid_004c0620.json`（RC=0） |
| ③ | `codegen all` 后 dtor 定义 | `CEffObj::~CEffObj()` 已出（`pal3/src/Misc/CEffObj.cpp:31-32`）；`CCBUI::~CCBUI()` 已出（`pal3/src/Combat/CCBUI.cpp:69`）——PMO 裁定扩写域后，删了 `structs/CCBUI.json#0x00516120.type="exclude"` 这一个字段（1 insertion / 2 deletions） |
| ④ | `probe s2` / `check_annotations` | `229 / ok 168 / own-fail 61 / imported-only 0 / 500 errors`（ok 不低于 168）；`[N20 selftest] 现役 N20a=0 **N20b=0** N20c=0`（原 2→0）；尾行 `0 new errors + 20 frozen(advisory), 110 warnings — PASS` |

`annotation_view.skip_functions()` 是 **payload 驱动**（不是 decision 驱动），所以只改 decision 不删 `skip_payload` 时，这两个 VA 仍留在 skip 视图里、定义照样被压制；两行 payload 删除后 skip 视图 `1909→1907`。这是 checklist「只改 decision/reason」之外的必要一步。

## 1. 两行 diff

```text
 decision: exclude → decompile          (0x00516120 / 0x004c0620)
 reason:   COMPILER_PRODUCT → compiler_product
                                   declaration_only → compiler_product (0x004c0620)
 删除:     0x004c0620 的 skip_payload / skip_reason
```

复现：

```bash
cd /home/peng/workspace/PAL3Decomp
git diff data/annotations/decompile_plan/entity_decisions.json
```

## 2. 定义源读数

```bash
python3 tools/run_apply_export_idalib.py          # RC=0；exported 3585 / 907 structs
ls asm/pal3/decomp/ | grep -iE '516120|4c0620'
#   CCBUI_~CCBUIvoid_00516120.json
#   CEffObj_~CEffObjvoid_004c0620.json
python3 pipeline/gen/codegen.py all               # RC=0
grep -n 'CEffObj::~CEffObj' pal3/src/Misc/CEffObj.cpp
#   32:CEffObj::~CEffObj()
grep -n 'CCBUI::~CCBUI' pal3/src/Combat/CCBUI.cpp
#   （空）
```

## 3. 第三项闸门（已落地）

`pal3/src/Combat/CCBUI.h:101` 已有 `virtual ~CCBUI();` 声明，`CCBUI.cpp` 无定义；原因是注解条目：

```json
"0x00516120": { "type": "exclude", "flags": ["dtor"], ... }
```

`emit_headers`/`emit_cpp` 对 `type:"exclude"` 的条目按「最小路由条目」处理，只保留声明路由、不发定义（#212 迁移时为避免 C7 硬错留下的形态）。

受控试验（已完整回退，`git diff --stat data/annotations/structs/CCBUI.json` 空）：仅 `m.pop('type')` → `codegen all` RC=0 → `pal3/src/Combat/CCBUI.cpp:69 CCBUI::~CCBUI()` 出现，其余不变。

PMO 按建议裁定「扩写域」后，已删该字段（`structs/CCBUI.json` diff：`1 insertion(+), 2 deletions(-)`），重跑 `codegen all` RC=0 → `CCBUI.cpp:69` 出现定义；`check_annotations` 同步 `N20b 1→0`、尾行仍 PASS。

## 4. 门禁原文

```text
$ python3 pipeline/cli.py probe s2
S2 cpp: 168/229 ok | own-fail 61 | imported-only 0  (20s)
[Baseline] NOT refreshing: regressions detected (exit 1).

$ python3 pipeline/check_annotations.py
[N20 selftest] 现役 N20a=0 N20b=0 N20c=0 (活性单测见 test_n20)
（N20b 警告随定义源打通一并消失）
0 new errors + 20 frozen(advisory), 110 warnings — PASS
```

`probe` 的 RC=1 来自 `regression_detector` 对旧基线（`data/status/baselines/latest.json`）的对照，不是本次新增错误；`s2` 计数与尾行 PASS 是判据。

## 5. 边界

- 未改 `structs/**`、未改 `pipeline/gen/**`、未 rebaseline。
- `apply→export`、`codegen` 均持锁（`data/status/PIPELINE.lock`，owner=承宇 card=#285）单跑，跑完删锁；跑前 `ps` 无其它 codegen/probe 进程。
- `check_annotations` 由后台任务跑完后读尾行（`0 new + 20 frozen PASS`）。
- 负结果分支（若写域不扩）：plan 层已打通、CEffObj 定义已出，CCBUI 卡在 struct 层；本文件 §3 即「闸门在哪一层」的结论。
