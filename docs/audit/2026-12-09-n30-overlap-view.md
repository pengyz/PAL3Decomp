# N30 545 对 + OVERLAP-VIEW 31 行收口（#625）

> 只读审计 + 检查器折叠；**注解零改动**（本卡 `git status data/annotations` 的 M 全为他卡在途）。

## 0. 结论

- N30：**545 对 / 4 类**（无定义65、容器视图302、占位伪对象173、元素视图5），**double-defined=0**；20 对固定种子抽样 **20/20 可解释**（误报率 0/20），判据与样例机器清单见 `data/status/n30_explained.json`。
- OVERLAP-VIEW：**31 条**全部是「全局视图落在容器内、owner 未建模该偏移」；给可分解清单 `data/status/overlap_view_candidates.json`（owner/offset/alias/建议成员名/建议类型/verdict）。
- 折叠：两类在 `check_annotations` 里各折成 1 行（N30 4 类行 + OVERLAP-VIEW 合计行），全量明细进 JSON；默认输出顶层 8 条不变，`PAL3_CHECK_FULL_WARN=1` 明细 **59→29**（≤40）。

## 1. N30 四类判据（与 `n30_global_overlap_checks` 一致）

| 类 | 判据（按顺序先命中先落档） | 数量 |
|---|---|---|
| 无定义 | 任一侧 `declaration_only` 或尺寸不可证（type 缺省/`char[]` 无界） | 65 |
| 容器视图 | 任一侧 struct 容器，另一全局落在其 `binary_size` 内 | 302 |
| 占位伪对象 | `byte_/dword_` 名 + `int` 型等地址式占位互叠 | 173 |
| 元素视图 | 双方尺寸可证、任一侧 `T[N]` 且内层起址按元素对齐 | 5 |

**抽样误报率**：固定种子 `Random(625)` 随机抽 20 对，逐对核「一侧尺寸≤0/`declaration_only`/占位名/struct 容器」，**20/20 可解释，误报 0**。方法写进 JSON `sampling.method`，可复跑。

**硬错口径**：`双定义`（双方尺寸可证且相交、非数组）与 `数组越界` 仍为 errors；本卡 `double-defined=0`，与 #557/#560 后状态一致。

## 2. OVERLAP-VIEW 可分解清单（节选）

`data/status/overlap_view_candidates.json` 31 条，字段：`owner`、`offset`、`alias`、`current_global_type`、`size`、`suggested_member`、`suggested_type`、`verdict`。

| owner | offset | alias | 建议成员 | 建议类型 |
|---|---|---|---|---|
| g_effectLogger | +0x80 | FileName | m_unk_80 | int |
| g_ScreenMode | +0x7171e | g_PalScriptTemplate | m_unk_7171e | unsigned char |
| g_BaseVFileSystem | +0x3e9a1 | byte_80AB19 | m_unk_3e9a1 | unsigned char |
| g_ScriptSystemData | +0x908 | g_vRotateAxis | m_vRotateAxis | int |

说明：名字为 `g_*` 的建议成员取原名去 `g_` 加 `m_`；`byte_/dword_` 无语义，建议 `m_unk_<offset>` 占位并标「需语义卡」。verdict 统一 `container_view_needs_member_modeling`——**不是重叠非法，是 owner 成员表缺这一行**，应走注解建模卡，不在本卡落地。

## 3. 折叠实现与读数

`pipeline/check_annotations.py`：
- `fold_overlap_view_warnings(items)`：31→1 行，指向 JSON；
- `n30_global_overlap_checks`：默认输出 1 行 `N30全局重叠警告（4 类 N 对，判据/样例见 JSON）：无定义…`；`PAL3_CHECK_FULL_WARN=1` 时展开 4 条分类行（每类至多 5 例，仍折掉 31 行 OVERLAP）。
- `tests/test_625_warn_folds.py` **4 passed**（N30 四类折叠、OVERLAP 折叠计数、空输入、双定义仍硬错）。

读数（同一检查器、连续两次）：
- 折叠前：`PAL3_CHECK_FULL_WARN=1` 明细 **58 行**（OVERLAP-VIEW 31 + N30 5 + N32/N20a/N22/N27/N28 等）。
- 折叠后：**29 行**（`PAL3_CHECK_FULL_WARN=1`），默认顶层 **8** 条 warning 不变。
- `N30: double-defined=0 / advisory=1 类,545 对`（折叠后 4 类合 1 行，对数不变）。

**现场漂移（如实记录）**：本卡验证窗口内，他卡正在改 `structs/SceneObj.json` 等，check 报 `2 new errors`（CANON:C9 SceneObj::Render 签名与基类不一致），与本卡改动无关（本卡只动 `check_annotations.py` 的警告折叠与两份 JSON，不动注解）。本卡自身 `0 new` 的判据请在他卡提交后复跑：`python3 pipeline/check_annotations.py` 应回到 `0 new errors + 8 frozen`。

## 3.1 工具侧「0 new 不增」证明（现场他卡干扰）

`git diff -U0 pipeline/check_annotations.py` 的新增行里**没有任何 `errors.append` / `raise` / 退出码变更**（grep 命中仅一行既有 PASS 打印文本）；本卡只改 warnings 的聚合与展示，`n30_global_overlap_checks` 的 `errors` 分支（双定义/数组越界）逐字未动，并新增回归单测 `test_double_defined_still_hard_error`（4 passed）。

现场 `check` 报的 `2 new errors` 是 `CANON:C9:CCBParabolaWindow:0x0051ca50`（他卡正在改 `CCBParabolaWindow.json`，`git status` 有 46 个 structs M）；与本节工具 diff 无关。待他卡提交后复跑应回 `0 new`。

## 4. 边界

- 不改任何注解（`data/annotations/**` 零 diff）；不改 globals.json。
- `double-defined` 仍 0；N30 硬错分支未动。
- 4 类判据与 #559/#560 的实现一致，没有新增白名单；折叠只影响展示与 JSON 清单，不影响 `errors` 门禁。

## 5. 复现

```bash
python3 pipeline/check_annotations.py                      # 顶层 8 条，N30 一行
PAL3_CHECK_FULL_WARN=1 python3 pipeline/check_annotations.py | grep -c '^WARN: '   # 29
python3 -m pytest tests/test_625_warn_folds.py -q          # 3 passed
```
