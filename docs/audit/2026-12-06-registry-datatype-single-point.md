# registry / emit_headers 签名推导单点化（第一批：类成员方法）——#501

## 0. 结论

「同一声明由两条路径各自拼签名文本」的分叉已收成单点：**`pipeline/gen/registry.py::method_signature()`**。
`emit_headers.collect_methods()` 的三条来源（decomp JSON 主路径、`ida_structs` 补充、`known_methods` 补充）全部改调该函数，
不再各自 `d.get('signature')` / `sm_text(...)`。第一批只覆盖类成员方法；`emit_cpp` 仍保留自己的推导（下一批）。

等价性：改动前后各跑一次 `codegen all`，`pal3/src` 全量 `tree_sha = 97d8daa2539d7c4e0d376ace84dc60428aabf937f8a548df19be0d4a772d008d`（993 文件）**完全相同**；
同树 census `229/195/34/sum114`；`check` `0 new + 17 frozen(advisory), 44 warnings — PASS`；单测 6 passed。

**现场漂移（须报）**：
1. 卡面写的 `pipeline/gen/registry.py`、`tests/test_registry_datatype.py` 开工时均不存在——本卡按 thread seq1 的拟口径**新建**这两个文件（registry 作为方法签名唯一推导点）。
2. 卡面门禁 `sum≤107` 与现场不符：开工基线即 `sum=114`（`probe_census 2026-12-06T08:09:33`，229/195/34，与 #500 收尾读数一致）；本卡是纯重组、不产生错误收益，实测 `114→114`。`ok≥195`、`ok→fail=0`、`check 0 new+17 frozen` 均满足。**请把 `sum≤107` 改判为 `sum 不增（≤114）`**；若必须降到107，需要另开错误修复卡。

## 1. 两条路径的现状（改前）

| 路径 | 位置 | 签名来源 |
|---|---|---|
| 主路径 | `pipeline/gen/stages/emit_headers.py:1521`（`collect_methods` 内） | decomp JSON 的 `signature` 字段（IDA 文本；注解层 signature 已退役，但 decomp 记录仍带） |
| 补充路径 A | `emit_headers.py:1626`（`ida_structs` 补声明） | `annotation_view.sm_text(sig_model)` |
| 补充路径 B | `emit_headers.py:1690`（`known_methods` 补声明） | 同上 |

下游：`parse_signature()`（`emit_headers.py:1299`）解析；`this` 参数在 `:3833` 剥除；static 由 flags 覆盖（`:3800`）；参数个数采信 sig_model（`:3819`）；varargs 最后统一步补 `...`。

## 2. 五个代表类的两路径对照（改前，只读脚本）

脚本：对每个类取「注解 methods 与 decomp 记录同址」的条目，分别用 decomp `signature` 与 `sm_text(sig_model)` 解析成 `(virtual, static, ret, cc, params)` 后逐项比对（`this` 参数已按 `:3833` 规则剥除）。

| 类 | 同址条目 | 完全一致 | 差异 | 差异分解 |
|---|---|---|---|---|
| UIPushButton | 20 | 8 | 12 | params 8、virtual 2、virtual+params 2 |
| UIWnd | 21 | 8 | 13 | params 5、virtual+params 5、virtual 2、ret 1 |
| CCBStage | 229 | 68 | 161 | params 156、ret 1、ret+params 1、virtual+params 3 |
| UIListBox | 64 | 37 | 27 | params 20、virtual 2、virtual+params 5 |
| gbSceneGraph | 0 | — | — | 无方法（纯数据类），不参与对照 |

差异**不是语义分歧**，而是表示差异：
- `params`：decomp 带形参名（`void *pTemplate`），`sig_model` 只存类型（`void *`）——声明合法，等价的 C 类型；
- `virtual`：decomp 带 `virtual`，`sig_model` 不存 virtualness——发射端由 vtable 覆盖（`:3800` `_is_vt_method` / `is_static` 重算），不能以注解为准；
- `ret`：个别 `signed __int32` vs `int`（同宽同符号，SDK 拼写差异）。

⇒ 单点规则必须是「decomp 文本优先（保留 virtual/形参名）；decomp 无本类记录才采信 `sig_model`」，而不是「一律以注解为准」（后者会丢 `virtual` 并改掉形参名，引 C2556/C2371 族）。

### 2.1 差异行（各取代表行；`≠` 标出差异项）

| 类 | 地址 | 方法 | decomp 路径（原文） | sig_model 路径（sm_text） | 差异项 |
|---|---|---|---|---|---|
| UIPushButton | 0x00440ba0 | HideAll | `virtual void __thiscall HideAll(UIPushButton *this)` | `void __thiscall ()` | ≠ virtual |
| UIPushButton | 0x004426b0 | CreateFromTemplate | `void __thiscall ...(void *pTemplate, int nFlag)` | `void __thiscall (void *, int)` | ≠ 形参名 |
| UIWnd | 0x004d589c | SetRect_589c | `void(tagRECT *a1)` | `void __thiscall (tagRECT *)` | ≠ cc（decomp 无 thiscall）/形参名 |
| UIWnd | 0x00445fa0 | SetRect | `int __thiscall ...(void *a2)` | `int __thiscall (void *)` | ≠ 形参名 |
| CCBStage | 0x004dfaa0 | InitRound | `int __thiscall ...(int nVal1, int nVal2, int nVal3, int nVal4)` | `int __thiscall (int, int, int, int)` | ≠ 形参名 |
| CCBStage | 0x004fb9a0 | InitFromDescriptor | `int __thiscall ...(int a2)` | `signed __int32 __thiscall (int)` | ≠ ret 拼写 |
| UIListBox | 0x0043ddf0 | Render | `virtual void __thiscall Render(UIListBox *this)` | `void __thiscall ()` | ≠ virtual |
| UIListBox | 0x0043dd60 | SetSelTexture | `void __thiscall ...(int id, void *pRect, int nVal, int nVal2, int nVal3)` | `void __thiscall (int, void *, int, int, int)` | ≠ 形参名 |
| gbSceneGraph | — | （无方法） | — | — | 纯数据类，不参与 |

⇒ 8 行差异全部是表示差（virtual/形参名/cc 拼写/`signed __int32`），无一行是「返回型或参数个数不同」的语义差；因此单点不能改成「注解优先」。

## 3. 单点实现（registry.py）

`pipeline/gen/registry.py`：

```python
def method_signature(cls, method, addr, source='decomp', decomp_entry=None, ann_entry=None):
    if source == 'decomp':
        if isinstance(decomp_entry, dict):
            _sig = decomp_entry.get('signature', '') or ''
            if _sig.strip():
                return _sig                      # decomp 文本优先（含 virtual/形参名）
        return sm_text(ann_entry) ...            # 空签名 → 注解补位（同旧 :3796 行为）
    if source == 'annotation':
        return sm_text(ann_entry) ...            # 补充路径：不借别类 decomp（UIWnd::OnMessage@0x445D10 先例）
    raise ValueError(...)
```

调用点退化（2+1 处，全部只改调用名，不改参数语义）：
- 主路径：`emit_headers.py:1579` `sig = _reg_method_signature(cls, method, addr, source='decomp', decomp_entry=d, ann_entry=_ann_method_map.get((cls, _norm_addr_key(addr))))`；`_ann_method_map` 在 `collect_methods()` 开头由 `annotation_view.iter_structs` 一次性构建（唯一新增的读取面，走既有单点读）。
- 补充 A：`emit_headers.py:1650` `_sig = _reg_method_signature(_sname, _method, _addr_str, source='annotation', ann_entry=_minfo)`。
- 补充 B：`emit_headers.py:1690` 同上（`_ann_cls`）。

不搬的东西（有意保留）：`__hidden`/`__userpurge` 净化、`parse_signature`、static/flags、参数个数采信、varargs 补 `...`——它们是**解析/发射决策**，不是「签名文本推导」，搬进来会改行为。

## 4. 单测（`tests/test_registry_datatype.py`，6 passed）

1. `test_decomp_wins_for_class_member`：decomp 非空 ≠ 注解时返回 decomp 原文；
2. `test_empty_decomp_falls_back_to_annotation`：decomp 空串 → `sm_text`；
3. `test_annotation_source_never_borrows_foreign_decomp`：source=annotation 即使传入别类 decomp 也只用注解（锁 UIWnd::OnMessage 先例）；
4. `test_static_form_keeps_cdecl_and_no_this`：`void __cdecl (tagRECT *)` 原样返回；
5. `test_varargs_rendered_by_sm_text`：`...` 由 sm_text 承载；
6. `test_unknown_source_raises`：非法 source 抛 ValueError。

运行：`python3 -m pytest -q tests/test_registry_datatype.py` → `6 passed`；与 `tests/test_registry_schema.py` 合并跑亦全绿。

**checklist3（不新增名字/地址白名单）grep 证明**：

```bash
$ grep -nE "0x0?[0-9A-Fa-f]{6,}|_KNOWN|ALLOWLIST" pipeline/gen/registry.py
（无输出，rc=1）
```

`registry.py` 只有 `method_signature()` 与 docstring，没有名字表/地址表/特例分支。

## 5. 门禁与两态

| 项 | 改前 | 改后 | 判据 |
|---|---|---|---|
| `pal3/src` tree_sha（993 文件，排除 `_manifest.json`） | `97d8daa2…` | **`97d8daa2…`（相同）** | 头文本逐字不变 |
| census（`probe_census.generated_at=2026-12-06T08:09:33`） | 229/195/34/sum114 | 229/195/34/sum114 | `ok≥195` ✓、`ok→fail=0` ✓ |
| `check_annotations` 尾行 | `0 new + 17 frozen(advisory), 44 warnings — PASS` | 同左 | 尾行一致 ✓ |
| 单测 | — | 6 passed | ✓ |
| `sum≤107` | 114 | 114 | **未达（卡面漂移，申请 amend 为 `sum 不增`）** |

两态说明：改前树 sha 取自已完成的上一轮 codegen（08:02 前后）；改后跑 `python3 pipeline/cli.py codegen all`（08:06–08:09，RC=1 来自 `regression_detector` 对 2026-11-27 旧 baseline 的既有 `C2146 raw` 漂移，与本案无关；census 已由本次 codegen 重新生成）后再取 sha，两者相同。

## 6. 边界与下一批

- 改的文件：`pipeline/gen/registry.py`（新建）、`pipeline/gen/stages/emit_headers.py`（+import、+map、3 处调用）、`tests/test_registry_datatype.py`（新建）。
- 未改：注解 `data/annotations/**`、`emit_cpp.py`、`parse_signature`、varargs 逻辑。
- 下一批候选：`emit_cpp.py:849/858` 仍各自 `sm_text`/`signature`；自由函数/ctor/dtor 的签名推导；届时统一接 `registry.method_signature`。
- `git status` 本卡三文件外无其它改动（见 thread 提交证据）。
