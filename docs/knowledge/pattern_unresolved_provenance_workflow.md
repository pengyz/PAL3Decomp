# 未解析符号溯源工作流（pattern）

## 四值判据

每条未解析符号按「谁提供定义」分四桶：

| 桶 | 含义 | 处置 |
|---|---|---|
| `exported_and_emitted` | 已导出（decomp JSON 存在）且 codegen 已发射定义 | 检查签名是否匹配 |
| `exported_not_emitted` | 已导出但 codegen 未发射（skip_payload 压制） | 移除 skip_payload 或改 decision |
| `not_exported` | 未导出（无 decomp JSON），需人工导出 | 走 #779 判据：IDB 有体、签名一致、非 sub_、调用点无 this 冲突 |
| `external` | CRT/DLL/外部库 | 不修 |

## signature_mismatch 判定序

1. **ABI 对账**：`ret` 字节（c3=caller cleanup=cdecl；c2+imm16=callee cleanup=thiscall/stdcall）vs 符号 mangled cc。
2. **调用点实参形态**：`lea ecx,[esp+N]` = fastcall 传参；无 ecx 设置 = cdecl；`push` 序列 = 栈传。
3. **函数体 this 引用**：体内 `this->X()` / `mov ecx,[...]` 读取 = thiscall。
4. **IDB 原型**：`decomp/*.json` 的 `signature` 字段 vs 符号 mangled。

## 修法优先级

| 症状 | 修法 | 先例 |
|---|---|---|
| 注解名 mangled 导致 free_func_sigs 未命中 | 改纯名 | FileSysInit（ev_0109） |
| sig_model.varargs=true 但二进制无 va | 改 varargs=false | Initialize_8190（ev_0110） |
| 定义 cdecl 但调用点 fastcall（ecx 传参） | 补 sig_model fastcall void(void*) | PopMatrixStacks（ev_0107） |
| 未导出 + 调用点 fastcall | 补 sig_model fastcall + decision decompile | PushMatrixStacks（ev_0108） |

## 回滚必须清 export 残留

`apply→export` 是增量覆写：回滚 plan decision 后旧 `decomp/*.json` 不会自动消失，codegen 仍会吃旧文件。
回滚后必须：
1. 删旧 decomp JSON；
2. `ls asm/pal3/decomp | grep -c <VA> == 0` 确认清残；
3. 再跑 codegen。

（教训来源：#779 试点中途读数 230/231、unresolved 422、L1 483 作废——未清残留的污染读数。）

## skip_payload 双注检测

`check_annotations` 的 dual-definition 门：函数同时在 plan（skip_payload）和 functions.json 时旗「真双注」。
若 functions.json 条目仅为 IDB 原型注解（非 codegen 定义），须**移除 plan 的 skip_payload**（decision=decompile 后不再需要）。
不要删 skip 侧（会意外解禁）——删 skip_payload 仅当 decision 已改 decompile。

## 账本 schema（link_known_blockers.json）

```json
{
  "entries": [
    {"symbol": "?Mangled@@YIXPAX@Z", "definition": "pal3/src/xxx.cpp:123", "reason": "...", "evidence": "..."}
  ]
}
```

⚠️ 代码 `pipeline/link_check.py:77` 读 `d.get('entries')`，不是 `blockers`——schema 键名错误会导致全部豁免静默失效。
- name 全等匹配；evidence 必填；缺 evidence 不生效。
- 已修复条目移除；剩余条目保留 evidence。

## fail-closed 原则

- link 门禁：`sig_new` 非空 ⇒ fail；分类失败 ⇒ fail；产物不可读 ⇒ fail。
- apply 门禁：账本外新失败 ⇒ exit 4；全命中账本 ⇒ exit 0 + advisory。
- 无法判定 ⇒ 失败，不静默放行。
