# 管线硬编码清理第二批（#248）：退役残留 + 名字常量表

- 卡：`tsk_01M8RHV3D4ZB52HEYSWAYR`；写域：`pipeline/gen/**`、`pipeline/ida/export_full.py`、`tests/**`、本文。
- 日期：2026-12-04（上下文：2026-12-01 夜间）。
- 基线纪律：`data/annotations/**` 未改动；未跑 `match`；改动前后各跑一次 `codegen all` 取 `cpp` 数与整树 sha256。

## 0. 结论速览

| 项 | 处置 | 依据 |
|---|---|---|
| A1 `PAL3_PLAN=0` 旧分支 | **删除**（含环境变量分支） | #212 后 `skip_functions.json` 已删，该分支只能读到空集合；`grep -rn PAL3_PLAN pipeline tests` 归零 |
| A2 `1908` 魔数断言 | **删除断言**，保留日志 | 该数随 plan 解排变化（#235 后应为 1908），无外部真值可比 |
| A3 退役 reason 元组 | **删除**，改单一判据 `decision=="exclude"` | 三份真源里元组内 reason 全部 457 行都是 `decision=exclude`；集合并集等价：旧 2013 = 新 2013，`old-new=0, new-old=0` |
| B4 短名白名单 | **保留 + 写理由** | 白名单只影响 3 个提交名（`Destroy/MoveWindow/CCBAI`）；删掉改「唯一性规则」后整树 sha 变（`f71571d8…` vs `46de4650…`），行为敏感，不能拍脑袋换 |
| C1 `0x00445D10` | 放行依据**已无对象**，建议删 | 当前 structs/ida/decomp 三源一致 `UIWnd::OnMessage`，不存在跨类名冲突；保留则仅是 no-op 标签 |
| C2 `0x00440810` | 放行依据**仍成立**，保留 | 注解 `UIPushButton::CreateWithTextures` 在，decomp 文件在；内联 objdump 证据逐行复核仍匹配 |

## 1. A1 退役 `PAL3_PLAN` 分支

修改前（`pipeline/gen/annotation_view.py`）：

```python
_plan_default = os.environ.get('PAL3_PLAN', '1') == '1'
load_annotation_json('skip_functions.json', store=store)  # #212 后文件已不存在
if _plan_default:
    ... 读 store.plan.all_va 并入 ...
else:
    ... 只读 skip_functions.json（文件中已删） ...
```

`grep -rn 'PAL3_PLAN' pipeline tests` 改动前输出（原文）：

```
pipeline/gen/annotation_view.py:172:_plan_default = os.environ.get('PAL3_PLAN', '1') == '1'
pipeline/gen/annotation_view.py:174:if _plan_default:
pipeline/gen/annotation_view.py:196:      assert len(_added) == 105, ...
```

改动后：

```
$ grep -rn 'PAL3_PLAN' pipeline tests
（无输出）
```

新实现只从 `store.plan` 的 `skip_payload` 出视图（见函数 docstring），删掉 `os.environ`/`SystemExit` 分支与旧 JSON 读取。

**为什么这是安全删除（消费点审计）**：`skip_functions()` 的消费者共 4 处，全部按 `reason` 过滤：

- `pipeline/gen/data.py:540`：`if _tinfo.get('reason') != 'thunk': continue`
- `pipeline/gen/stages/collect.py:107`：`if info.get('reason') == 'thunk'` 才读 `name`
- `pipeline/gen/stages/emit_cpp.py:1120`：`_is_skipped` 只认 `type in ('skip','exclude')`（旧分支补的 `sot_exclude` 行 `type=None` 不命中）
- `pipeline/gen/stages/emit_cpp.py:1306`：同上按 reason 取名字集

旧分支补的 105 条 `{name:'', reason:'sot_exclude', sot:True}` 在这些消费点全部惰性。

## 2. A2 `1908` 魔数

修改前：`assert len(d) == 1908`（原为 `1908`，来自 #212 解排后旧 skip 条数），并在 `PAL3_PLAN` 分支里 `assert len(_added) == 105`。两者都是「某个时刻的差集/总数」，随 plan 增删必然漂移。

处置：删两条断言，保留 `print('[PLAN] skip 视图=plan payload %d 条…')`。实测当前输出：

```
[PLAN] skip 视图=plan payload 1908 条（唯一源=decompile_plan；不再读 skip_functions.json）
```

## 3. A3 退役 reason 元组（`pipeline/ida/export_full.py`）

修改前：`skip_addrs` 由三部分并：`reason=='declaration_only'` ∪ 固定元组（`compiler_generated_init/compiler_thunk/between_std_methods/non_real_function_auto_gen_name/stl_internal/std_library/crt_builtin`，且无 `skip_payload`）∪ `decision=='exclude'`。

对账（脚本读三份真源）：

- 元组内 reason 命中 **457 行，全部 `decision=exclude`**（`non_exclude=0`）；
- `reason=='declaration_only'` 命中 **149 行，也全部 `decision=exclude`**。

⇒ 两个附加集合都是 `exclude` 的子集，旧并集 = `exclude` 本身。等价性脚本输出：

```
old 2013 new 2013 old-new 0 new-old 0
```

修改后代码只留：

```python
if _r.get('decision') == 'exclude':
    _excl.add(_n)
skip_addrs |= _excl
log("[skip-derive] plan exclude: %d addrs（含 declaration_only 与类型跳过产物；唯一判据=decision）")
```

**reason 词表对账**（三份真源当前全部取值）：`crt_runtime 884 / compiler_thunk 223 / between_std_methods 161 / declaration_only 149 / thunk 132 / trivial_accessor 121 / compiler_generated_nop 89 / compiler_generated_init 62 / compiler_global_init_stub 51 / compiler_float_init_stub 51 / crt_init 39 / COMPILER_PRODUCT 34 / non_real_function_auto_gen_name 4 / std_library 4 / stl_internal 2 / empty_stub 2 / phantom_instruction_boundary 1 / trivial_global_stub 1 / gbVFileSystem_external_class 1 / misattributed in struct, removed 1 / thiscall_abi_verified 1 / crt_builtin 1`。
元组里 7 个 reason **全部仍被使用**（是 `exclude` 行的子集），退役的是「按 reason 过滤」这个口径，不是 reason 本身；未发现「已不再产生」的 reason。

## 4. B4 短名守卫（`pipeline/gen/data.py:554`）

它挡的是什么：thunk 名 `j_Class::method` 会在 `self.thunks` 里同时注册长名与**短名**；短名是全局键，若 `method` 是多类通用名（如 `Destroy`），任何 `Destroy()` 调用都可能被改写成某个特定类的实现。白名单把这类通用短名排除在全局注册之外。

真实命中样本（3 条，全部来自 thunk payload）：

```
j_UISystem::Destroy    -> UISystem::Destroy
j_UIWnd::MoveWindow    -> UIWnd::MoveWindow
j_CCBAI::CCBAI         -> ??0CCBAI@@QAE@PAVCCBSystem@@@Z
```

现状统计：thunk payload 里带 `::` 的方法 **129 条，短名 129 个互不相同、0 个同名多目标**；白名单实际只压制上面 3 个；其余 126 个唯一短名照常注册。

**是否能改成「按类+地址唯一性」规则？实测不能直接换**：改为「短名在 thunk 集合中全局唯一才注册」后，`codegen all` 整树 sha256 = `f71571d8fe37e2b02cbe2d8d7b07ef9f36df321c1c03c6e310c7506701cfb22b`；恢复白名单后 = `46de4650db1f466da03484a60e9c14ee61f19e06146d46b7660dd202a04f33e4`（同注解、同代码其余部分）。差在 3 个短名被注册后改写了调用点 ⇒ 行为敏感。**保留白名单**，但不把它当证据：每个名字要移除，必须逐名证明「全库无其他类用该短名」，属于另卡。

## 5. C1 `0x00445D10`（只判断不改）

- `data/annotations/structs/UIWnd.json` methods：`0x00445d10 -> OnMessage`
- `asm/pal3/ida_structs.json`：`UIWnd.methods[0x00445d10].name == OnMessage`
- `asm/pal3/decomp/UIWnd_OnMessageint_uint_int_00445d10.json`：`name="UIWnd::OnMessage(int,uint,int)"`，体只有 `return 0;`

`ast_transform.py:1370-1371` 的 allowlist 语义是「structs 命中时跳过 `_bad` 跨类名检查，直接按 structs 记 `allowlist_cross_class`」。当前三源同名同类、体为空，**不存在跨类名冲突**，该放行已无对象；保留只是给决定打一个标签，删掉也不会改代码。建议：删除条目（由 lead 裁，落地可另卡）。

## 6. C2 `0x00440810`（只判断不改）

- `data/annotations/structs/UIPushButton.json`：`0x00440810 -> CreateWithTextures`，`sig_model.params` 含 `pRect: void*`；decomp 文件 `UIPushButton_CreateWithTexturesint_void_UIWnd_char_const_char_00440810.json` 在。
- 内联 objdump 证据（本次现场复核原文）：

```
4408ca: 8b 6c 24 14   mov 0x14(%esp),%ebp
4408ce: 89 46 08      mov %eax,0x8(%esi)     ; 每轮第 2 写 m_texarrayInfo[i]
```

与代码注释里「`0x4408bd mov [esi],eax` / `add esi,0x4`」的 stride-4 双数组证据一致。放行依据（`UIPushButton::CreateWithTextures` 的 `p_m_rect` 指针伪装成 `int` 的槽）**仍成立**，保留。

## 7. 读数与门禁

- 改动前（#246 收口树）：`cpp=234 / files=1000 / tree_sha=12b3888a…`
- 改动后（B 回退到白名单、A 生效，收敛轮）：`cpp=234 / files=1000 / tree_sha=46de4650db1f466da03484a60e9c14ee61f19e06146d46b7660dd202a04f33e4`
- 两次之间的整树差异**不是 A 改动造成的**：`data/annotations/structs/` 在 17:51–18:11 被并发卡改动（`CEffectSystem.json` mtime 15:53 之外的 `WeatherEffectNode 17:51 / ParticleVisNode 17:53 / RenderTargetNode 17:54 / ScreenEffectRingNode 17:55 / CEffGrid、CEffect、UICaption 18:11 等`）；A1 的消费点审计与 A3 的 2013=2013 集合等价分别在 §1/§3。
- `python3 pipeline/check_annotations.py` 末行：`0 new errors + 22 frozen(advisory), 112 warnings — PASS`

## 8. 复现命令

```
grep -rn 'PAL3_PLAN' pipeline tests
grep -rn '1908' pipeline/gen/annotation_view.py
python3 - <<'EOF'  # A3 集合等价
import json,glob
rows=[]
for p in glob.glob('data/annotations/decompile_plan/*.json'):
    d=json.load(open(p,encoding='utf-8')); rows += d if isinstance(d,list) else (d.get('decisions') or [])
new={int(r['va'],16) for r in rows if isinstance(r,dict) and r.get('decision')=='exclude'}
old=set(new)
for r in rows:
    if not isinstance(r,dict): continue
    if r.get('reason')=='declaration_only': old.add(int(r['va'],16))
    if r.get('reason') in ('compiler_generated_init','compiler_thunk','between_std_methods','non_real_function_auto_gen_name','stl_internal','std_library','crt_builtin') and not r.get('skip_payload'):
        old.add(int(r['va'],16))
print('old',len(old),'new',len(new),'old-new',len(old-new),'new-old',len(new-old))
EOF
python3 pipeline/gen/codegen.py all    # 取整树 sha（排除 _manifest.json）
python3 pipeline/check_annotations.py  # 末行 PASS
```

## 9. 边界

- 未改 `data/annotations/**`；未 rebaseline；未跑 `match`。
- 白名单未换规则（行为敏感，见 §4）；C1/C2 只判断未落地。
- `tests/` 里仍有 4 个历史测试直读已删的 `skip_functions.json`（`test_thunk_scan.py:80`、`test_skip_reason_schema.py:11`、`test_crt_sub_unskip.py:13`、`test_synthesized_no_emit.py:55`），属 #212 退役遗留，本卡未改（不影响 codegen/check；建议另卡）。

## 10. 补证（验收后回帖，2026-12-04）

**确定性两跑**：同一工作树连续两次 `python3 pipeline/gen/codegen.py all`：

```
run1 rc=0  files 1000 tree_sha 46de4650db1f466da03484a60e9c14ee61f19e06146d46b7660dd202a04f33e4
run2 rc=0  files 1000 tree_sha 46de4650db1f466da03484a60e9c14ee61f19e06146d46b7660dd202a04f33e4
```

两次 `tree_sha` 相同 ⇒ 同码同数据两跑确定。需要如实记录：跑前/跑后 `git status --porcelain data/annotations | sha256sum` 分别为 `a03c19d1…` / `0a304917…`，即并行卡在两次跑之间改过注解；在「输入有并发变化」的条件下两跑仍同 sha，说明确定性更强，但也意味着这不是严格同一输入快照的对照。`46de4650…` 与 #246 的 `12b3888a…` 差异仍按 §7 归因到注解漂移。

**原文可核性说明**：A1 删除的 `PAL3_PLAN` 分支在交付时已不在 git HEAD（`git log --all -S PAL3_PLAN -- pipeline/gen/annotation_view.py` 为空），它是当时工作树里的未提交改动；因此 doc 只能保留 `grep` 命中行与消费点审计，无法从历史恢复整段原文。教训：删除前应先把被删段贴进 doc 再改代码。
