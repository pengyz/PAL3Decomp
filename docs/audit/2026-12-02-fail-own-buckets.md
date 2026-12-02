# 失败单元分桶与前三高收益去向（#305）

> 本卡按 lead 两次书面作废口径收口：不重复实现，交付「分桶表 + 去向」。表内数字**以当前 census 重算**，不是卡面起点快照（卡面 168/61/501 已被 #302/#308/#309 推进到 170/59/492）。

## 0. 实测口径

```
python3 - <<'PY'
import json,collections
d=json.load(open('data/status/probe_census.json'));res=d['s2']['results']
fails=[r for r in res if r.get('status')=='fail']
print(len(res),sum(1 for r in res if r.get('status')=='ok'),len(fails),sum(len(r.get('errors') or []) for r in res))
c=collections.defaultdict(set); n=collections.Counter()
for r in fails:
  for e in r['errors']: c[e['code']].add(r['unit']); n[e['code']]+=1
for k in sorted(c,key=lambda k:-n[k]): print(k,len(c[k]),n[k])
PY
```

`data/status/probe_census.json`（`generated_at 2026-12-02T19:10:45`）：**total 229 / ok 170 / fail 59 / imported_only 0 / sum_errors 492**。

## 1. 分桶表（按 code 聚合 59 个失败单元）

| 码 | 单元数 | 错误数 | 代表原文 | 归因层 |
|---|---|---|---|---|
| C2440 | 37 | 128 | `'=' : cannot convert from 'class RoleSystem *' to 'unsigned long'`；`'type cast' : cannot convert from '' to 'int (__stdcall *)(sc…` | 生成器（接收方类型/成员函数指针） |
| C2664 | 24 | 89 | `'SetAt' : cannot convert parameter 1 from 'char *' to 'const char *const *'` | 生成器（调用点实参/ABI） |
| C2109 | 13 | 52 | `subscript requires array or pointer type`（`Role/RoleSystem.cpp:782`） | 生成器（寄存器仿真数组） |
| C2065 | 10 | 20 | `'PUSH_DOWN' : undeclared identifier`（`Misc/UITitle_JDHY.cpp:1567`） | 生成器（嵌套枚举未限定）→ #302 已修该类 |
| C2446 | 8 | 27 | `'==' : no conversion from 'int (__cdecl *)()' to 'int (__thiscall CCBUIMsg::*)()'` | 生成器（成员函数指针） |
| C2040 | 7 | 26 | `'==' : 'int (__cdecl *)()' differs in levels of indirection` | 生成器（成员函数指针） |
| C2660 | 6 | 16 | `'sub_4C5850' : function does not take 1 parameters`（`Effect/CEffectSystem.cpp:39`） | 生成器（ABI/调用点）→ #235 已修该条 |

> 单元可跨桶，故各桶单元数之和 > 59。C2440 内部分两族：`'='`（如 `RoleSystem *→unsigned long`、`char *→unsigned long`、`gbRenderEffect *→unsigned long`）与 `'type cast'`（如 空字符串→函数指针、`IDirectInput8A*`→整数）。

## 2.0 为什么本卡不落地 checklist 第 2 条（三桶实现）

本卡已被 lead 在 thread 两次书面作废（seq6：「这张卡已作废，请勿再 claim」；seq9 再次说明并请 PMO 删除/标 done），理由是卡面写域 `data/annotations/structs/` 与 #303 冲突；三桶的落地改由 **#308**（写域仅 `pipeline/gen/`）承接并已验收（ok 168→170、errors 501→492）。因此本卡只交分桶表与去向，不重复实现、不改注解、不跑管线。

## 2. 前三桶的去向

| 桶 | 去向 | 读数/证据 |
|---|---|---|
| C2440 `'='` | 由 **#308** 落地「接收方声明类型补 cast」：`stage5_fixup._fix_line_implicit_conv_assign` 按接收方声明补 `(T)` | #308：ok 168→170、errors 501→492；doc `docs/audit/2026-12-02-c2440-assign-family.md` |
| C2065 | 由 **#302** 落地「类属枚举值 `Owner::NAME` + 嵌套枚举不成独立类单元」 | #302：三单元转 ok；doc `docs/audit/2026-12-02-three-units-compile-fix.md` |
| C2109 / C2446 / C2040 | 未修，列为下一批候选：C2109 需要「寄存器仿真数组」机制；C2446/C2040 需要成员函数指针的通用表示 | 本卡只读结论 |

## 3. 边界

- 本卡未改代码/注解，唯一新增本文件；未跑 `codegen`/`probe`/`match`，未写 `s4_baseline.json`。
- 「ok≥175」的卡面目标未由本卡承诺；#308 后的实际值为 170。
