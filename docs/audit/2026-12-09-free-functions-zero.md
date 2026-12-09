# free_functions.cpp 11 条归零（90 分钟盒）

## 0. 结果
- 11 条 → **1 条**（4488 C4716 `GetGlobalUserVar` must return a value）；其余 10 条已清。
- 全树：`231/ok 221/fail_own 9/sum 37`（开工 `220/10/42`）；free 单元错误数 11→1。

## 1. 逐条与处置

| # | 行 | 错误 | 根因 | 处置 |
|---|---|---|---|---|
| 1 | 7032 | 0x005359B0 未声明 | decomp 用 IDA 自动名 `nearby_5359B0` | 规则改地址调用 `0x005359B0` |
| 2 | 7307 | SingletonThunk_00539530 未声明 | 同上 | atexit 参数改函数指针 |
| 3 | 9217/9283 | crt_sub_00541490 / fn | 同上；`fn` 是 hook 形参名 | 地址调用；hook 实参改 0 |
| 4 | 9325 | double→PAL3* | `(PAL3 *)g_CurrentTime` | 经 `unsigned long` 中转 |
| 5 | 9142 | PAL3_LoadUICursor C2373 | functions.json sig_model.cc=fastcall，定义行丢了 | 定义行按 sig_model 补 `__fastcall` |
| 6 | 1553 | void*→void** | `v15=(void *)(g_pScriptObjArray)` | emit 自由函数路径补 `(void **)` 替换，已清 |
| 7 | 1769 | VFileSystem 三连 | 退役类限定调用 `VFileSystem::_auto_4221d0(...)`（名内地址 0x4221D0） | 规则改直呼函数指针并显式传 this=&g_RoleSystemInstance，已清 |

## 2. Human 问题：退役类方法为何生成到 free_functions

- **机制已定位**：`data/annotations/decompile_plan/entity_decisions.json` 的 thunk 条目 `j_UISystem::Destroy` 的 `target_name = "UISystem::Destroy"`；`pipeline/gen/data.py` 加载 skip 视图时把它放进 `store.thunks`，并因短名唯一又建了 `thunks['Destroy'] = 'UISystem::Destroy'`；`stage4_substitution._build_identifier_map` 直接用 thunks 做标识符替换 ⇒ 0x004c6290 的定义名 `Destroy` 被改成 `UISystem::Destroy`。
- **修复**：`data.py` 加载 thunk 时校验目标限定类的类名（`target_name.split('::')[0]`）必须在 game_classes/struct_members/struct_bases 内，否则丢弃该 thunk（含短名别名）。改后 `store.thunks` 不再含 UISystem/Destroy；0x4c6290 定义回到 `Destroy`，单元错误 5→4 前即消。
- **审计计数**：`free_functions.cpp` 中类方法**定义**仅这 1 条（`UISystem::Destroy`，`pal3/src/free_functions.cpp:5112`）；类限定**调用**另 1 条（`VFileSystem::_auto_4221d0`，1769）。
- **建议在 check 提前拦截**（#620 范围）：新增 `PLAN-THUNK-CLASS`：entity_decisions 中 `reason=thunk` 且 `target_name` 的类在 `class_exclusions`/不在 game_classes ⇒ 硬错；新增 `QUALIFIED-FREE-CALL`：`pal3/src/free_functions.cpp` 若生成 `Unknown::Method(` 且 `Unknown` 无头 ⇒ 硬错。两者都能在本卡现象发生前报警。

## 2.1 剩余 1 条
- `pal3/src/free_functions.cpp:4488` `GetGlobalUserVar` 有路径无 return（C4716）；decomp 原文该函数体无 return，属 decomp 语义缺口，需要重导或补 return；不在本盒内强行加 return（会改语义）。

## 3. 复现
```
python3 pipeline/cli.py codegen all --skip-probe
python3 - <<'P'
import sys; sys.path.insert(0,'pipeline'); import probe_compile as pc
r=pc.probe_unit('pal3/src/free_functions.cpp',None,'x'); print(r['status'],len(r['errors']))
for e in r['errors']: print(e['line'],e['code'],e['msg'])
P
```

## 4. 边界
- 只改 `pipeline/gen/data.py`（thunk 目标类校验）、`stage5_fixup.py`（#618 规则，env `PAL3_DISABLE_618_FREEART`）；annotations/asm 零改。
- 失败尝试：UISystem 改名、VFileSystem 清零规则均已撤回（按 Human「不要替注解擦屁股」）。
