# N29 注解冲突硬错规则（Human 要求 2026-12-07）+ 存量清理

结论先行：注解 JSON 的**重复键**现在是硬错（`check` 退出非 0，`.git/hooks/pre-commit` 经 `pipeline/cli.py check` 自动执行）；仓库存量 10 处已清零，现网 check 仍 `0 new errors + 17 frozen(advisory)`。

## §0 交付物与 sha
- `pipeline/check_annotations.py`（+87 行，sha256 `1f25b7dc9368f434ce431e16ec263e35bb70a970786012f94f6b620a03dd30d3`）
- `tests/test_n29_annotation_conflict.py`（新建，sha256 `df8c978aadc54926e79af408846371a6243557bf36239db1433939417d8cf7cb`）
- 存量清理：`data/annotations/structs/` 下 **9 个文件**（8 插入 / 18 删除，全是重复键合并/删除，无类型/偏移/binary_size 变更）

## §1 规则本体
```python
def n29_dup_key_checks(root, known=None):      # :529
    """注解 JSON 重复键=硬错。json.load 对重复键静默保留最后一个——前者被覆盖且无告警。"""
    ...  # json.loads(text, object_pairs_hook=_ObjectPairs) → 递归找同对象重复键

def _run_n29_dup_key_gate(errors, warnings):    # :565，check() :1311 尾部调用
    errors.extend(n29_dup_key_checks(_PROJECT_ROOT))
```
- 错误文案含：文件、条目路径（`methods/0x…` 或 `0x…`）、冲突键；形如
  `ERROR: N29注解冲突：data/annotations/structs/CCBStage.json 条目‘methods/0x004feef0’中键 'name_note' 重复出现（…；硬错不可豁免）`
- 进 `errors` ⇒ 计数>0 时 `check` 打印 `FAIL` 并 `sys.exit(1)`；`.git/hooks/pre-commit`（`pipeline/hooks/pre-commit` 软链）只调 `pipeline/cli.py check`、`cli.py:515 sys.exit(result.returncode or …)` ⇒ **hook 自动强制，无需另装钩子**。
- 开关：`PAL3_CHECK_N29=0` 可临时关（与 N26/N27/N28 同形）。
- 覆盖范围：`data/annotations/**/*.json`（含 `archive/`；现 archive 无重复键）。

## §2 存量 10 处（cleanup）
| 文件 | 条目 | 键 | 处理 |
|---|---|---|---|
| AStarPathFinder.json | methods/0x00401030 | role | 同值 `scalar_deleting_dtor` → 删重复行 |
| AStarPathFinder.json | methods/0x00401050 | role | 同值 `complete_dtor` → 删重复行 |
| CCBPanelSlot.json | methods/0x00442ff0 | name_note | 保留现值 +` | 原注：<被丢旧值>` |
| CCBStage.json | methods/0x004feef0 | name_note | 同上 |
| CEffShock.json | methods/0x004d4de0 | name_note | 同上 |
| CEffgbParticle.json | methods/0x004c88b0 | name_note | 同上 |
| CameraCtrl.json | methods/0x0041cbc0 | name_note | 同上 |
| PAL3VisNode.json | methods/0x004b7030 | name_note | 同上 |
| ScreenEffectNode.json | methods/0x004b7f60 | name_note | 同上 |
| UI3DModelNode.json | methods/0x004b7b60 | name_note | 同上 |
合并策略：`json.load` 原本保留的是**最后**一个值（即真正被消费的语义），故以它为现值，把被静默丢弃的旧段以 ` | 原注：…` 保留可读性 ⇒ **运行期语义 0 变化**（无类型/偏移/binary_size 变动，逐文件 diff 仅 name_note 文本）。

## §3 单测
`tests/test_n29_annotation_conflict.py` 6 条：
1. 同条目两个 `name_note` → 检出，文案含文件名/VA/键
2. 同 `methods` 内同 VA 两次 → 检出
3. 嵌套对象 + `functions.json`（`sig_model.return` 重复） → 检出
4. 干净样本零误报（不同对象同文本不算重复）
5. `known` 只放过登记项，未登记照报
6. 环境变量开关测试

```
$ python3 -m pytest -q tests/test_n29_annotation_conflict.py
6 passed in 0.05s
$ python3 -m pytest -q -k n29 --ignore=<8 个本仓预存在的收集失败模块>
6 passed, 2280 deselected in 5.52s
```
说明：仓库根直接 `pytest -k n29` 会被 **8 个与本卡无关的预存在收集失败模块**中断（`tools/test_t1b.py`、`tools/test_scan_misattribution.py`、`tests/test_crt_sub_unskip.py`、`tests/test_skip_reason_schema.py`、`tests/codegen/test_stage5.py`、`pipeline/gen/test_rdata_skip_override.py`、`pipeline/ida/test_settype_thiscall.py`、`pipeline/ida/test_lvar_apply.py`，均因缺 IDA/运行时文件），本卡未引入任何新失败。

## §4 git hook 实证
探针文件 `data/annotations/_n29_probe.json`（`0x00abcdef` 两个 `name_note`）→ `git add` → `git commit`：
```
ERROR: N29注解冲突：data/annotations/_n29_probe.json 条目‘0x00abcdef’中键 'name_note' 重复出现（…；硬错不可豁免）
1 new errors + 17 frozen (advisory), 108 warnings — FAIL (新增违规阻断; 存量冻结请修后从基线移除)
GIT_COMMIT_EXIT=1
```
- commit 被拦，`git log --oneline -1` 仍为 `48fbe6d9c`（无新提交）；
- 探针已 `git rm --cached` + 删除，`git status` 无残留。

## §5 门禁对照（我的增量 0 影响）
| 运行（同一实现、同一时刻附近） | N29 错误 | 退出码 | 尾部 |
|---|---|---|---|
| 现存 HEAD 版 9 个 structs（未清理） | **10** | 1 | `10 new errors + 17 frozen (advisory), 108 warnings — FAIL` |
| 本卡清理后（工作树） | **0** | 0 | `0 new errors + 17 frozen(advisory), 108 warnings — PASS` |

两次运行除 N29 错误与 REF 时间戳外**警告集合逐行相同**（108 = 60 name_drift + 33 OVERLAP-VIEW + …），17 frozen 恒定 ⇒ 清理未改变任何 advisory 计数。

**官方 CLI（`python3 pipeline/cli.py check`，21:28）**：`EXIT=0`，尾部
`0 new errors + 17 frozen(advisory), 156 warnings — PASS`，N29 计数 0。
156 vs 108 的 +48×? 来自**他人并发 codegen**：21:12 之后 `pal3/src` 有 3604 个文件被重写（不在本卡写域），
N13b「发射路由=注解methods直通」按 `pal3/src` 语料重新判定、新增 108 条 WARN；本卡未动 `pal3/src`，
判定 17 frozen 不变、退出码 0。

- 附：`#541` 验收时（20:43）是 106 warnings；此后其他成员在途改动使计数到 108，与本卡无关（上表两行同刻同为 108）。

## §6 边界
1. **写域**：卡面 writeScopes 为 `pipeline/check_annotations.py` / `pipeline/cli.py` / `tools/` / `tests/` / 本 doc；存量清理实际写了 `data/annotations/structs/` 9 个文件。依据=**Human 2026-12-07 主对话裁定 A 方案「零豁免 + 清存量」**（Human 原话口径：做法硬报错、清掉存量，并把 #543 取消要求 lead 重开本卡）；不清理则规则一上线即 `10 new errors` red、任何人 commit 被 hook 拦。若需卡面留痕，请 lead 把 `data/annotations/structs/` 补进本卡写域（或追认本行）。`pipeline/cli.py`、`tools/` 未改动。
2. 未跑 codegen/probe/match；本轮只做注解层 + 检查器。
3. `pipeline/cli.py check` 依赖 `check_annotations.py` 的退出码，hook 无需额外配置；若将来有人改 hook 请保持「只调 cli.py check」。
