# B 桶 9 条 need_more_evidence 的 arity 定谳（#267，只读）

## 0. 口径与结论先行

- 卡面 9 条 = 8 条 `known_methods` operator 形（无 address）+ `AStarPathFinder 0x0056a600`（vtable 数据）。
- **ret 字节 census 对 9 条全部不适用**：`data/status/_ret_n_census.json` 共 385 行、按 `callee` 名收录，其中 operator 名 **0 行**；`data/status/ret_param_census_20261116.json` 共 494 个 slot 行，`0x0056a600` 不在 items（不是代码入口）。
- **现场漂移**：现盘 operator 只有 **7 条**（§3.1），卡面第 9 条在盘上无对应条目（见 §1 第 9 行）。
- 结论：census 可证 **0 条**；7 条 operator 的 arity 由「合成它们的编译错误修复目的」定义、不是二进制 ABI；AStarPathFinder 仍缺证据。
- 本卡零落地：未改 `data/annotations/**`、未跑 pipeline。

## 1. 逐条表（卡面 9 行；第 9 行占位待 lead/#261 确认）

| # | VA | 现写法 | census RET 值 | 参数字节 | 实参个数 | 判定 | 可机检命令（把 CLASS/KEY 换成该行值） |
|---|---|---|---|---|---|---|---|
| 1 | `0x0056a600` | `void __thiscall ()`（AStarPathFinder.json） | 无此行 | 不可推 | 不可推 | 仍缺证据：VA 是 vtable 数据，非函数入口 | `python3 -c "import json;d=json.load(open('data/status/ret_param_census_20261116.json'));print([r for r in d['items'] if r['addr'].lower()=='0x0056a600'])"` → `[]` |
| 2 | 无 | `int __thiscall operator int(Combat *this)` | 无此行 | 不可推 | 0 | 不可用 census：合成声明、无二进制实体 | `python3 -c "import json;d=json.load(open('data/annotations/structs/CLASS.json'));e=d['known_methods']['operator_int'];print(e['source'],'|',e['signature'])"`（CLASS=Combat） |
| 3 | 无 | `int __thiscall operator int(GRP_KEYREG *this)` | 无此行 | 不可推 | 0 | 不可用 census：合成声明、无二进制实体 | 同上（CLASS=GRP_KEYREG） |
| 4 | 无 | `int __thiscall operator int(SaleUI_SortData *this)` | 无此行 | 不可推 | 0 | 不可用 census：合成声明、无二进制实体 | 同上（CLASS=SaleUI_SortData） |
| 5 | 无 | `void __thiscall operator=(SaleUI_SortData *this, int v)` | 无此行 | 不可推 | 1 | 不可用 census：合成声明、无二进制实体 | `python3 -c "...d['known_methods']['operator_assign_int']..."`（CLASS=SaleUI_SortData） |
| 6 | 无 | `int __thiscall operator int(tagEffClass *this)` | 无此行 | 不可推 | 0 | 不可用 census：合成声明、无二进制实体 | 同上（CLASS=tagEffClass，KEY=operator_int） |
| 7 | 无 | `void __thiscall operator=(tagEffClass *this, int v)` | 无此行 | 不可推 | 1 | 不可用 census：合成声明、无二进制实体 | 同上（CLASS=tagEffClass，KEY=operator_assign_int） |
| 8 | 无 | `int& __thiscall operator[](tagLoggerCallback *this, int i)` | 无此行 | 不可推 | 1 | 不可用 census：合成声明、无二进制实体 | 同上（CLASS=tagLoggerCallback，KEY=operator_subscript） |
| 9 | 无（盘上无此条） | 待确认 | 无此行 | 不可推 | 不可推 | **仍缺证据**：现盘无对应条目；#261 记 8 operator，待 lead/#261 补名或确认「8 即全集、卡面 9 应改 8」 | `python3 -c "import json,glob;print(sum(1 for f in glob.glob('data/annotations/structs/*.json') for k in (json.load(open(f)).get('known_methods') or {}) if 'operator' in str((json.load(open(f))['known_methods'][k] or {}).get('name',''))))"` → `7` |

> 第 9 行占位：不伪造 VA/签名；判定按「仍缺证据」计。若 lead 书面确认卡面 9→8，本行删除只影响行数、不影响任何结论。

## 2. 为什么 8 条 operator 不能由 ret census 定谳

这 7 条现盘 operator（卡面第 9 条缺）`source` 全部是 `fix:C2440/C2679/C2676` —— 为了让生成码通过编译而在 `known_methods` 里合成的转换/赋值/下标声明，二进制里没有对应被调函数，既无调用点也无入口字节，`ret N` 无从谈起。arity 由使用点 C++ 语义定义：`(int)obj`⇒thiscall/0 参/int；`obj=0`⇒1 参；`obj[i]`⇒1 参/`int&`。与现写法一致，但性质是「源码语义已知、ABI 不可测」。

## 3. census 可用性证据（复跑）

```bash
python3 - <<'PY'
import json
rows=json.load(open('data/status/_ret_n_census.json'))['rows']
print(len(rows), [r['callee'] for r in rows if 'operator' in str(r['callee'])])
items=json.load(open('data/status/ret_param_census_20261116.json'))['items']
print(len(items), [r for r in items if r['addr'].lower()=='0x0056a600'])
PY
```
实测：`385 []`、`494 []`。

## 3.1 operator 现盘 7 条（复跑，命令见 §1 第 9 行）

输出 7 行：SaleUI_SortData.operator_int / SaleUI_SortData.operator_assign_int / tagLoggerCallback.operator_subscript / Combat.operator_int / tagEffClass.operator_int / tagEffClass.operator_assign_int / GRP_KEYREG.operator_int。

## 4. 可落清单

- **census 可证**：0 条。
- **按源码语义可转但非 ABI 取证**：7 条（需 lead 裁定；转则 `sig_note` 记「合成声明、源码语义定义、无 ABI 现场」）。
- **仍缺证据**：AStarPathFinder（`0x0056a600` 是 vtable 数据）+ 卡面第 9 条（盘上无条目）。

## 5. 边界

只读本卡：仅新增本 doc；未改 `data/annotations/**`、未跑 apply/export/codegen/probe/match、未 rebaseline。
