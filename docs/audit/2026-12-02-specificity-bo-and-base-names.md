# 管线特化第二轮：`_bo` 前缀判定与 `base_names` 映射的通用化（#300）

> 范围：`pipeline/gen/annotation_view.py`、`pipeline/gen/stages/stage4_substitution.py`、新增 `tests/test_base_derivation.py`；未改 `data/annotations/**`，未跑 `match`，未写 `s4_baseline.json`。
> 依据：`docs/audit/2026-12-02-hardcode-name-address-scan.md` §「需 Human/架构拍板 3 处」中的 #2、#3。

## 0. 结论

两项都已换成**从注解 `bases` 派生**的通用机制（不认类名/函数名）：

| 项 | 旧实现 | 新实现 | 当前树影响 |
|---|---|---|---|
| `_bo` 基类偏移 | `stage4_substitution.py` 两处写死 `{('CCBRoleState','TaskMgr_SceneObjParam_SceneObj'): 40}` | `annotation_view.base_offset_map(cls_name)`：读该类 `bases` 里 `offset>0` 的条目，按 `{基类名: offset}` 生成 | 0 文件变（`diff -rq` 仅 `_manifest.json`） |
| `base_names` 基类白名单 | 两处写死 `{'UIWnd','gbRefObject','ObjectInfoBase'}` | `annotation_view.ancestor_names(cls_name)`：沿 `bases` 取传递闭包（防环） | 0 文件变（同上） |

**命中的真实站点**：两项在**当前生成树**都无 live 站点——旧映射里的 `CCBRoleState` 在注解 `bases` 中只有 `UIListBox@0`，`TaskMgr_SceneObjParam_SceneObj` 不是它的基类（`grep -rln TaskMgr_SceneObjParam_SceneObj pal3/src` 仅命中 `_manifest.json`）；`->UIWnd(` / `->gbRefObject(` / `->ObjectInfoBase(` 与 `((UIWnd &)` 等改写形在全树 0 命中。故它们是**失效的历史特化**，删除/派生后树不变；行为由单测锁定（合成样张）。

## 1. 现状证据（改前）

```bash
# 1) _bo 两处写死
$ grep -n "_bo = {" pipeline/gen/stages/stage4_substitution.py
2318:        _bo = {('CCBRoleState', 'TaskMgr_SceneObjParam_SceneObj'): 40}
2549:        _bo = {('CCBRoleState', 'TaskMgr_SceneObjParam_SceneObj'): 40}

# 2) base_names 两处写死
$ grep -n "fix_fnptr_qualified_call(result, base_names" pipeline/gen/stages/stage4_substitution.py
2253:        result = fix_fnptr_qualified_call(result, base_names={'UIWnd', 'gbRefObject', 'ObjectInfoBase'})
2484:        result = fix_fnptr_qualified_call(result, base_names={'UIWnd', 'gbRefObject', 'ObjectInfoBase'})

# 3) 当前树里两项的实际命中面
$ grep -rln "TaskMgr_SceneObjParam_SceneObj" pal3/src
pal3/src/_manifest.json
$ grep -rn -- "->UIWnd(\|->gbRefObject(\|->ObjectInfoBase(\|((UIWnd &)\|((gbRefObject &)\|((ObjectInfoBase &)" pal3/src | wc -l
0

# 4) CCBRoleState 的注解 bases（旧表里的"基类"不在其中）
$ python3 -c "import json;print(json.load(open('data/annotations/structs/CCBRoleState.json'))['bases'])"
[{'name': 'UIListBox', 'offset': 0}]
```

**行为证据（合成样张，改前函数语义不变）**：
- `pipeline/gen/test_base_offset_form.py::test_nonzero_base_read`：显式表 `{('CCBRoleState','TaskMgr_SceneObjParam_SceneObj'): 40}` 下 `this->TaskMgr_SceneObjParam_SceneObj` → `*(...)((char*)this + 40)`（测试自带表，不依赖生产默认值）。
- `fix_fnptr_qualified_call` 的合成样张见 `pipeline/gen/test_fnptr_extend.py`（8 处调用，显式传 base_names）。

## 2. 改法（通用机制）

`pipeline/gen/annotation_view.py` 新增两个唯一读点函数：

```python
def base_offset_map(cls_name, store=None):
    """当前类的非零基类偏移 {基类名: offset}，由 bases 派生。零偏移不入表。"""

def ancestor_names(cls_name, store=None, _seen=None):
    """当前类全部祖先名（传递闭包，防环），供 fn-ptr 限定形判定。"""
```

`stage4_substitution.py` 两处接线改为：

```python
_cls = getattr(ctx, 'cls_name', None)
_bo = {(str(_cls), k): v for k, v in _base_offset_map(_cls).items()} if _cls else {}
result = rewrite_base_offset_read(result, base_offsets=_bo)

result = fix_fnptr_qualified_call(result, base_names=_ancestor_names(getattr(ctx, 'cls_name', None)))
```

**为什么这是通用机制**：判定输入全部来自注解 `bases`（`{name, offset}`）与 `store` 当前单元名，代码里没有新增任何类名/函数名常量；旧的两张写死表被删除，不再随数据变化分叉。

单测（新增 `tests/test_base_derivation.py`，4 条）：

```bash
$ python3 -m pytest tests/test_base_derivation.py -q
....                                                                     [100%]
4 passed
```

- `UICaption` 派生 `{'PalScriptWaitObj': 68}`；`CCBRoleState` 派生 `{}`（零偏移不入表）；
- `ancestor_names('UICaption')` 含 `PalScriptWaitObj`、`UIWnd`（传递闭包）；不存在类返回空集。

## 3. 前后读数

改前树快照 `/tmp/t300_before`（`cp -a pal3/src`），改后同一命令重新生成：

```bash
$ python3 pipeline/cli.py codegen all      # 生成完成后 probe 段见下
$ diff -rq /tmp/t300_before pal3/src
文件 /tmp/t300_before/_manifest.json 和 pal3/src/_manifest.json 不同
# 仅 manifest（含 generated_at/产物 sha），生成文本逐字节同

$ python3 - <<'PY'   # 两树逐文件 sha
...  # 排除 _manifest.json
PY
tree_sha_before f76dd7851525a5cfde751dc59b53627ac3dd017b75c598d4296798b857af8d80
tree_sha_after  f76dd7851525a5cfde751dc59b53627ac3dd017b75c598d4296798b857af8d80
```

`check_annotations` 尾行（改后）：

```
0 new errors + 20 frozen(advisory), 110 warnings — PASS
```

`probe_census.json`（改后，`generated_at 2026-12-02T16:12:35`）：

| 指标 | 改前（14:31 基线） | 改后 | 判 |
|---|---|---|---|
| cpp 单元 | 229 | 229 | 不变 |
| ok | 165 | 165 | 不变 |
| fail_own | 64 | 64 | 不变 |
| sum(errors) | 687 | 687 | 不变 |

> `cli.py codegen all` 本次退出码为 1，但**不是生成失败**：生成完成后 `regression_detector` 拿当前树和 **2026-11-27 旧 baseline** 比对，报出 13 个既有单元的漂移（如 `LineupUI.cpp 23→101`、`CCBUICtrl.cpp 10→18`）——这些都出现在改前快照同一棵树上（`diff -rq` 除 manifest 外为 0），且 `probe` 四项与 lead 14:31 基线完全一致；baseline 未刷新（`[Baseline] NOT refreshing`）。本次改动只删了两张失效表，不触碰编译文本。

## 4. 回退条件

- 若未来生成树与 `/tmp/t300_before` 出现**非 manifest** 差异，或 `ok` 下降 / `sum(errors)` 上升：回退为「保留旧表」并把两张表集中到 `pipeline/gen/hardcode_policies.json`（同 #292 的 S10 样板：代码只做通用匹配、名字/偏移在 JSON 且每条带 reason/evidence）。
- 若 `ancestor_names` 因注解散环异常（如 cycle）导致重名改写：回退到「只取直接父类」并记录原因。

## 5. 边界

- 未改 `data/annotations/**`；未跑 `match`；未写 `data/status/s4_baseline.json`。
- `git status` 本卡：`M pipeline/gen/annotation_view.py`、`M pipeline/gen/stages/stage4_substitution.py`、`?? tests/test_base_derivation.py`；另有 `?? tests/test_frozen_tables.py` 为他人卡新增，未触碰。
- 复现命令均在上文 `$` 行，原样可跑。
