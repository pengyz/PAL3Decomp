# 失败单元生成器侧第二批（#571）：lvar 重复声明取末条 + 头占位签回落 decomp

结论：两条通用生成端规则落地，`ok 210→212`、`sum 67→63`，`CEffModel`/`PAL3` 两单元 fail→ok；check PASS、link 无回归。

## 1. 分桶表（19 个 fail_own 单元，摘关键）

| 单元 | 条数 | 首错 | 归因桶 |
|---|---|---|---|
| GameBase/PAL3.cpp | 1 | `*(v3-2)=pNewBuffer` char*→char | **生成器·lvar 取首条声明**（Hex-Rays 同址 pNewBuffer 先 char* 后 int） |
| Effect/CEffModel.cpp | 1 | C2511 `UpdateFrameAdjustor()` | **生成器·头槽占位签**（注解 `sig_inferred`/params=[] 压过 decomp 3 参） |
| Combat/CCBStageCam.cpp | 1 | C2512 RoleCamera 无默认 ctor | 注解（structs 写域外） |
| Misc/MainPropUI.cpp | 1 | C2065 SceneMgr_FormatStatusCaption | plan exclude（已按 lead 摘出） |
| Misc/UIManager.cpp | 1 | C2039 gbFogParam.type | 注解（写域外） |
| 其余 14 单元 | 2–11 | CCBSystem/CCBStage/free_functions 等 | 注解/签名/decomp/plan（详见 #568 doc §3，本卡不碰） |

## 2. 规则（均 env 默认关、默认值与现状一致）

1. `stage3_cleanup.dedupe_lvar_decls`：同名 `[esp..][ebp..]` lvar 声明归并时**保留末条声明类型**（原来保留首条）。开启：`PAL3_ENABLE_571_LVARDEDUPE=1`。修 `PAL3.cpp:2375/2442`（char* 槽存指针 → int 槽位型中转）。
2. `emit_headers` 槽表决：注解条目带 `sig_inferred`（占位签）时不再优先，开启 `PAL3_ENABLE_571_SIGMODEL=1` 则回落到 **decomp JSON 同址 signature**（新增 `_decomp_sig_by_addr()`）。修 `CEffModel.h:49` C2511。

## 3. 两态（同树同窗口，各完整 codegen+probe s2）

| 态 | generated_at | ok | fail_own | sum |
|---|---|---|---|---|
| OFF | 2026-12-08T11:19（/tmp/census571off.json） | 210 | 19 | 67 |
| ON | 2026-12-08T11:26:47（data/status/probe_census.json） | **212** | **17** | **63** |

- `ok→fail=0`（OFF ok 集 ⊂ ON ok 集，仅两单元翻）。
- 单测 `tests/test_571_rules.py` 3 passed（末条类型/默认关不变量/非末条只留一条）。

## 4. 门禁

- `check`: `0 new errors + 17 frozen(advisory), 52 warnings — PASS`
- `link_probe --check`: `unresolved 991→1027`（units 210→212 视野扩大），**无链接层回归**（duplicates 0）。
- 未碰 #568 分账条目（CCBStage/aWd/aWe、CCBSystem/1662、free 6 未声明、UISystem）。
- `git status` 仅写域：`stage3_cleanup.py`、`emit_headers.py`、`tests/test_571_rules.py`、本 doc；`asm/**`、`data/annotations/**` 零改。

## 5. 复现

```bash
# OFF
python3 pipeline/cli.py codegen all --skip-probe
python3 pipeline/probe_compile.py s2 --out /tmp/census571off.json
# ON
PAL3_ENABLE_571_LVARDEDUPE=1 PAL3_ENABLE_571_SIGMODEL=1 python3 pipeline/cli.py codegen all --skip-probe
PAL3_ENABLE_571_LVARDEDUPE=1 PAL3_ENABLE_571_SIGMODEL=1 python3 pipeline/probe_compile.py s2 --out data/status/probe_census.json
```
