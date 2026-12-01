# SoT 切换前差异预演：13 控制点决策 vs SoT 决策逐实体对账（只读）

> 作者：承宇（mem_architect）｜2026-11-30｜任务 #196｜只读预演，零落地。

## §0 现场与口径

- 基线：`data/status/probe_census.json` mtime `2026-11-30T12:29:28`，229 单元 / 166 ok / 63 fail / 511 errors；`data/status/s4_baseline.json` L1 **207**、matched 1273、symbols 1389、`rebaseline=null`。
- SoT 生成器 `tools/sot/generate.py`（#183/#184 产物）输出 2014 行；本轮不跑管线、不改注解、不接线（`grep -rln "tools/sot" pipeline/` = 0）。
- 判定只回答一个问题：这个实体是否发射定义（decompile）或不发射（exclude）；`na` 不是第三种 decision，只表示现侧没有可比较的发射动作。

## §1 实体数（先定并集，再谈比例）

| 来源 | 条目数 | 说明 |
|---|---|---|
| `skip_functions.json` | 1,909 | 自由函数 skip 表 |
| methods `declaration_only` | 123 | 递归 928 个 struct JSON |
| functions `declaration_only` | 5 | `functions.json` |
| methods `type=skip` | 44 | 与 decl 重叠 10 |
| functions `type=skip` | 21 | — |
| **条目合计** | **2,102** | 1909+123+5+44+21 |
| 去重 | 88 | skip∩methods 57、skip∩functions 21、decl∩type_skip 10 |
| **实体并集** | **2,014** | 与生成器 `universe.entities` 一致 |

> 卡面的「1909+128」=1,909 条 skip + 128 条 declaration_only（123 methods+5 functions）；**2,037 是这两个口径的条目和，不是实体数**。实体数是 2,014（2,102 − 88）。

## §2 现侧判定码位（13 控制点里与本预演相关的 5 处）

| # | 控制点 | 文件:行号 | 本预演里的现侧语义 |
|---|---|---|---|
| 1 | `skip_functions.json` | `pipeline/gen/stages/emit_cpp.py:1108-1139` | skip 条目抑制自由函数**定义体**（唯一开关） |
| 1b | 合成物名址 | `pipeline/gen/stages/emit_headers.py:1390` | `_skip_addr_set` 只收 `is_synthesized_member` 命中的名字（`_adjthunk/_scalar_dtor_/compiler_init_`），`thunk_*` 不在内 |
| 11 | `skip type=skip` | `pipeline/gen/stages/emit_cpp.py:1126-1136` | 显式抑制体，与 #1 同源 |
| 4 | 类级域排除 | `pipeline/gen/stages/emit_headers.py:1141-1170`、`data.py:192-220` | 整类不发射 |
| 7 | CRT 边界 | `skip reason=crt_runtime` + `should_skip_class` | CRT/初始化族不反编译 |

> 关键事实：**自由函数是否发射定义，取决于有没有 decomp 语料，而不是 skip 条目本身**——`emit_cpp` 从 decomp JSON 取体；本预演的 77 条全部 `decomp:none`，所以现侧「未发射」是**无输入**，不是被 skip 抑制。`emit_headers:1390` 的 `_skip_addr_set` 只覆盖合成物名址，`thunk_*` 名根本进不去。

## §3 分桶（相加 = 2,014）

| 桶 | 数 | 判据 |
|---|---|---|
| `same` | 1,937 | 两侧都 `exclude` 或都 `decompile`（含 no_corpus 的 exclude 侧一致） |
| `to_decompile` | **77** | SoT 判 `decompile`，现侧未发射（无语料） |
| `to_exclude` | 0 | SoT 判 `exclude` 而现侧已发射——**现场为空**，不是「不存在，故编 0」 |
| `new_from_relation` | 0 | 关系展开没有引入并集外的新 VA |
| `conflict_unresolved` | 0 | 23 条同 VA 双登记已按「实体一次」归并 |
| **合计** | **2,014** | 1,937+77 |

## §4 VA 级差异清单（77 条，SoT 判 decompile / 现侧未发射）

| # | VA | 名 | skip reason | skip_reason | 现侧 | SoT | 合成名 | 为何变 |
|---|---|---|---|---|---|---|---|---|
| 1 | `0x00401bb0` | `thunk_00401BB0` | compiler_thunk | compiler_regenerated | 未发射（无语料） | decompile | 否 | SoT 顺序未命中 thunk/product 分支→落 game_logic |
| 2 | `0x00401bf0` | `thunk_00401BF0` | compiler_thunk | compiler_regenerated | 未发射（无语料） | decompile | 否 | SoT 顺序未命中 thunk/product 分支→落 game_logic |
| 3 | `0x004044a0` | `thunk_004044A0` | compiler_thunk | compiler_regenerated | 未发射（无语料） | decompile | 否 | SoT 顺序未命中 thunk/product 分支→落 game_logic |
| 4 | `0x004044e0` | `thunk_004044E0` | compiler_thunk | compiler_regenerated | 未发射（无语料） | decompile | 否 | SoT 顺序未命中 thunk/product 分支→落 game_logic |
| 5 | `0x00404520` | `thunk_00404520` | compiler_thunk | compiler_regenerated | 未发射（无语料） | decompile | 否 | SoT 顺序未命中 thunk/product 分支→落 game_logic |
| 6 | `0x00404560` | `thunk_00404560` | compiler_thunk | compiler_regenerated | 未发射（无语料） | decompile | 否 | SoT 顺序未命中 thunk/product 分支→落 game_logic |
| 7 | `0x004045a0` | `thunk_004045A0` | compiler_thunk | compiler_regenerated | 未发射（无语料） | decompile | 否 | SoT 顺序未命中 thunk/product 分支→落 game_logic |
| 8 | `0x004045e0` | `thunk_004045E0` | compiler_thunk | compiler_regenerated | 未发射（无语料） | decompile | 否 | SoT 顺序未命中 thunk/product 分支→落 game_logic |
| 9 | `0x00404650` | `SingletonThunk_00404650` | stl_internal | compiler_regenerated | 未发射（无语料） | decompile | 否 | SoT 顺序未命中 thunk/product 分支→落 game_logic |
| 10 | `0x004086b0` | `thunk_004086B0` | compiler_thunk | compiler_regenerated | 未发射（无语料） | decompile | 否 | SoT 顺序未命中 thunk/product 分支→落 game_logic |
| 11 | `0x004086f0` | `thunk_004086F0` | compiler_thunk | compiler_regenerated | 未发射（无语料） | decompile | 否 | SoT 顺序未命中 thunk/product 分支→落 game_logic |
| 12 | `0x00408730` | `thunk_00408730` | compiler_thunk | compiler_regenerated | 未发射（无语料） | decompile | 否 | SoT 顺序未命中 thunk/product 分支→落 game_logic |
| 13 | `0x004087a0` | `thunk_004087A0` | compiler_thunk | compiler_regenerated | 未发射（无语料） | decompile | 否 | SoT 顺序未命中 thunk/product 分支→落 game_logic |
| 14 | `0x004087f0` | `thunk_004087F0` | compiler_thunk | compiler_regenerated | 未发射（无语料） | decompile | 否 | SoT 顺序未命中 thunk/product 分支→落 game_logic |
| 15 | `0x00408950` | `thunk_00408950` | compiler_thunk | compiler_regenerated | 未发射（无语料） | decompile | 否 | SoT 顺序未命中 thunk/product 分支→落 game_logic |
| 16 | `0x00408a10` | `thunk_00408A10` | compiler_thunk | compiler_regenerated | 未发射（无语料） | decompile | 否 | SoT 顺序未命中 thunk/product 分支→落 game_logic |
| 17 | `0x00408a60` | `thunk_00408A60` | compiler_thunk | compiler_regenerated | 未发射（无语料） | decompile | 否 | SoT 顺序未命中 thunk/product 分支→落 game_logic |
| 18 | `0x00408ab0` | `thunk_00408AB0` | compiler_thunk | compiler_regenerated | 未发射（无语料） | decompile | 否 | SoT 顺序未命中 thunk/product 分支→落 game_logic |
| 19 | `0x00408b30` | `thunk_00408B30` | compiler_thunk | compiler_regenerated | 未发射（无语料） | decompile | 否 | SoT 顺序未命中 thunk/product 分支→落 game_logic |
| 20 | `0x00408b80` | `thunk_00408B80` | compiler_thunk | compiler_regenerated | 未发射（无语料） | decompile | 否 | SoT 顺序未命中 thunk/product 分支→落 game_logic |
| 21 | `0x00411790` | `thunk_00411790` | compiler_thunk | compiler_regenerated | 未发射（无语料） | decompile | 否 | SoT 顺序未命中 thunk/product 分支→落 game_logic |
| 22 | `0x0041be30` | `Object_adjthunk_1be30` | compiler_thunk | compiler_regenerated | 未发射（无语料） | decompile | 是 | SoT 顺序未命中 thunk/product 分支→落 game_logic |
| 23 | `0x0041d910` | `thunk_0041D910` | compiler_thunk | compiler_regenerated | 未发射（无语料） | decompile | 否 | SoT 顺序未命中 thunk/product 分支→落 game_logic |
| 24 | `0x0041f2c0` | `sub_41F2C0` | between_std_methods | compiler_regenerated | 未发射（无语料） | decompile | 否 | SoT 顺序未命中 thunk/product 分支→落 game_logic |
| 25 | `0x00422550` | `ScriptSystemData_thunk_422550` | non_real_function_auto_gen_name | compiler_regenerated | 未发射（无语料） | decompile | 否 | SoT 顺序未命中 thunk/product 分支→落 game_logic |
| 26 | `0x00432860` | `thunk_00432860` | compiler_thunk | compiler_regenerated | 未发射（无语料） | decompile | 否 | SoT 顺序未命中 thunk/product 分支→落 game_logic |
| 27 | `0x004328a0` | `thunk_004328A0` | compiler_thunk | compiler_regenerated | 未发射（无语料） | decompile | 否 | SoT 顺序未命中 thunk/product 分支→落 game_logic |
| 28 | `0x004328f0` | `thunk_004328F0` | compiler_thunk | compiler_regenerated | 未发射（无语料） | decompile | 否 | SoT 顺序未命中 thunk/product 分支→落 game_logic |
| 29 | `0x00434b90` | `thunk_00434B90` | compiler_thunk | compiler_regenerated | 未发射（无语料） | decompile | 否 | SoT 顺序未命中 thunk/product 分支→落 game_logic |
| 30 | `0x0044ed70` | `UISceneMap_thunk_44ED70` | non_real_function_auto_gen_name | compiler_regenerated | 未发射（无语料） | decompile | 否 | SoT 顺序未命中 thunk/product 分支→落 game_logic |
| 31 | `0x004ce0c0` | `thunk_004CE0C0` | compiler_thunk | compiler_regenerated | 未发射（无语料） | decompile | 否 | SoT 顺序未命中 thunk/product 分支→落 game_logic |
| 32 | `0x004ce0f0` | `sub_4CE0F0` | between_std_methods | compiler_regenerated | 未发射（无语料） | decompile | 否 | SoT 顺序未命中 thunk/product 分支→落 game_logic |
| 33 | `0x004dbfe0` | `compiler_init_004DBFE0` | compiler_generated_init | compiler_regenerated | 未发射（无语料） | decompile | 是 | SoT 顺序未命中 thunk/product 分支→落 game_logic |
| 34 | `0x004dc080` | `compiler_init_004DC080` | compiler_generated_init | compiler_regenerated | 未发射（无语料） | decompile | 是 | SoT 顺序未命中 thunk/product 分支→落 game_logic |
| 35 | `0x004dc0d0` | `compiler_init_004DC0D0` | compiler_generated_init | compiler_regenerated | 未发射（无语料） | decompile | 是 | SoT 顺序未命中 thunk/product 分支→落 game_logic |
| 36 | `0x004dc120` | `compiler_init_004DC120` | compiler_generated_init | compiler_regenerated | 未发射（无语料） | decompile | 是 | SoT 顺序未命中 thunk/product 分支→落 game_logic |
| 37 | `0x004df4e0` | `compiler_init_004DF4E0` | compiler_generated_init | compiler_regenerated | 未发射（无语料） | decompile | 是 | SoT 顺序未命中 thunk/product 分支→落 game_logic |
| 38 | `0x004df530` | `compiler_init_004DF530` | compiler_generated_init | compiler_regenerated | 未发射（无语料） | decompile | 是 | SoT 顺序未命中 thunk/product 分支→落 game_logic |
| 39 | `0x004df5d0` | `compiler_init_004DF5D0` | compiler_generated_init | compiler_regenerated | 未发射（无语料） | decompile | 是 | SoT 顺序未命中 thunk/product 分支→落 game_logic |
| 40 | `0x004df620` | `compiler_init_004DF620` | compiler_generated_init | compiler_regenerated | 未发射（无语料） | decompile | 是 | SoT 顺序未命中 thunk/product 分支→落 game_logic |
| 41 | `0x004df670` | `compiler_init_004DF670` | compiler_generated_init | compiler_regenerated | 未发射（无语料） | decompile | 是 | SoT 顺序未命中 thunk/product 分支→落 game_logic |
| 42 | `0x004e0100` | `compiler_init_004E0100` | compiler_generated_init | compiler_regenerated | 未发射（无语料） | decompile | 是 | SoT 顺序未命中 thunk/product 分支→落 game_logic |
| 43 | `0x004e0150` | `compiler_init_004E0150` | compiler_generated_init | compiler_regenerated | 未发射（无语料） | decompile | 是 | SoT 顺序未命中 thunk/product 分支→落 game_logic |
| 44 | `0x004e01f0` | `compiler_init_004E01F0` | compiler_generated_init | compiler_regenerated | 未发射（无语料） | decompile | 是 | SoT 顺序未命中 thunk/product 分支→落 game_logic |
| 45 | `0x004e0240` | `compiler_init_004E0240` | compiler_generated_init | compiler_regenerated | 未发射（无语料） | decompile | 是 | SoT 顺序未命中 thunk/product 分支→落 game_logic |
| 46 | `0x004e0290` | `compiler_init_004E0290` | compiler_generated_init | compiler_regenerated | 未发射（无语料） | decompile | 是 | SoT 顺序未命中 thunk/product 分支→落 game_logic |
| 47 | `0x004ec4b0` | `compiler_init_004EC4B0` | compiler_generated_init | compiler_regenerated | 未发射（无语料） | decompile | 是 | SoT 顺序未命中 thunk/product 分支→落 game_logic |
| 48 | `0x004ec500` | `compiler_init_004EC500` | compiler_generated_init | compiler_regenerated | 未发射（无语料） | decompile | 是 | SoT 顺序未命中 thunk/product 分支→落 game_logic |
| 49 | `0x004ec5a0` | `compiler_init_004EC5A0` | compiler_generated_init | compiler_regenerated | 未发射（无语料） | decompile | 是 | SoT 顺序未命中 thunk/product 分支→落 game_logic |
| 50 | `0x004ec5f0` | `compiler_init_004EC5F0` | compiler_generated_init | compiler_regenerated | 未发射（无语料） | decompile | 是 | SoT 顺序未命中 thunk/product 分支→落 game_logic |
| 51 | `0x004ec640` | `compiler_init_004EC640` | compiler_generated_init | compiler_regenerated | 未发射（无语料） | decompile | 是 | SoT 顺序未命中 thunk/product 分支→落 game_logic |
| 52 | `0x004fb7d0` | `compiler_init_004FB7D0` | compiler_generated_init | compiler_regenerated | 未发射（无语料） | decompile | 是 | SoT 顺序未命中 thunk/product 分支→落 game_logic |
| 53 | `0x004fb820` | `compiler_init_004FB820` | compiler_generated_init | compiler_regenerated | 未发射（无语料） | decompile | 是 | SoT 顺序未命中 thunk/product 分支→落 game_logic |
| 54 | `0x004fb8c0` | `compiler_init_004FB8C0` | compiler_generated_init | compiler_regenerated | 未发射（无语料） | decompile | 是 | SoT 顺序未命中 thunk/product 分支→落 game_logic |
| 55 | `0x004fb910` | `compiler_init_004FB910` | compiler_generated_init | compiler_regenerated | 未发射（无语料） | decompile | 是 | SoT 顺序未命中 thunk/product 分支→落 game_logic |
| 56 | `0x004fb960` | `compiler_init_004FB960` | compiler_generated_init | compiler_regenerated | 未发射（无语料） | decompile | 是 | SoT 顺序未命中 thunk/product 分支→落 game_logic |
| 57 | `0x00503dd0` | `compiler_init_00503DD0` | compiler_generated_init | compiler_regenerated | 未发射（无语料） | decompile | 是 | SoT 顺序未命中 thunk/product 分支→落 game_logic |
| 58 | `0x00503e20` | `compiler_init_00503E20` | compiler_generated_init | compiler_regenerated | 未发射（无语料） | decompile | 是 | SoT 顺序未命中 thunk/product 分支→落 game_logic |
| 59 | `0x00503ec0` | `compiler_init_00503EC0` | compiler_generated_init | compiler_regenerated | 未发射（无语料） | decompile | 是 | SoT 顺序未命中 thunk/product 分支→落 game_logic |
| 60 | `0x00503f10` | `compiler_init_00503F10` | compiler_generated_init | compiler_regenerated | 未发射（无语料） | decompile | 是 | SoT 顺序未命中 thunk/product 分支→落 game_logic |
| 61 | `0x00503f60` | `compiler_init_00503F60` | compiler_generated_init | compiler_regenerated | 未发射（无语料） | decompile | 是 | SoT 顺序未命中 thunk/product 分支→落 game_logic |
| 62 | `0x0050fb30` | `compiler_init_0050FB30` | compiler_generated_init | compiler_regenerated | 未发射（无语料） | decompile | 是 | SoT 顺序未命中 thunk/product 分支→落 game_logic |
| 63 | `0x0050fb80` | `compiler_init_0050FB80` | compiler_generated_init | compiler_regenerated | 未发射（无语料） | decompile | 是 | SoT 顺序未命中 thunk/product 分支→落 game_logic |
| 64 | `0x0050fc20` | `compiler_init_0050FC20` | compiler_generated_init | compiler_regenerated | 未发射（无语料） | decompile | 是 | SoT 顺序未命中 thunk/product 分支→落 game_logic |
| 65 | `0x0050fc70` | `compiler_init_0050FC70` | compiler_generated_init | compiler_regenerated | 未发射（无语料） | decompile | 是 | SoT 顺序未命中 thunk/product 分支→落 game_logic |
| 66 | `0x0050fcc0` | `compiler_init_0050FCC0` | compiler_generated_init | compiler_regenerated | 未发射（无语料） | decompile | 是 | SoT 顺序未命中 thunk/product 分支→落 game_logic |
| 67 | `0x00511d40` | `compiler_init_00511D40` | compiler_generated_init | compiler_regenerated | 未发射（无语料） | decompile | 是 | SoT 顺序未命中 thunk/product 分支→落 game_logic |
| 68 | `0x00511d90` | `compiler_init_00511D90` | compiler_generated_init | compiler_regenerated | 未发射（无语料） | decompile | 是 | SoT 顺序未命中 thunk/product 分支→落 game_logic |
| 69 | `0x00511de0` | `compiler_init_00511DE0` | compiler_generated_init | compiler_regenerated | 未发射（无语料） | decompile | 是 | SoT 顺序未命中 thunk/product 分支→落 game_logic |
| 70 | `0x00516020` | `compiler_init_00516020` | compiler_generated_init | compiler_regenerated | 未发射（无语料） | decompile | 是 | SoT 顺序未命中 thunk/product 分支→落 game_logic |
| 71 | `0x0053c2d0` | `??1strstreambuf@std@@UAE@XZ` | std_library | S2回滚20261122: IDB名亦错(strstreambuf亦非真身)——真类归属待定谳(同上) | 未发射（无语料） | decompile | 否 | SoT 顺序落 game_logic（该 reason 未映射） |
| 72 | `0x0053c880` | `thunk_0053C880` | compiler_thunk | compiler_regenerated | 未发射（无语料） | decompile | 否 | SoT 顺序未命中 thunk/product 分支→落 game_logic |
| 73 | `0x0053c890` | `thunk_0053C890` | compiler_thunk | compiler_regenerated | 未发射（无语料） | decompile | 否 | SoT 顺序未命中 thunk/product 分支→落 game_logic |
| 74 | `0x0053df30` | `thunk_0053DF30` | compiler_thunk | compiler_regenerated | 未发射（无语料） | decompile | 否 | SoT 顺序未命中 thunk/product 分支→落 game_logic |
| 75 | `0x00542102` | `SceneVisNode_adjthunk_2102` | compiler_thunk | MI adjustor thunk | 未发射（无语料） | decompile | 是 | SoT 顺序落 game_logic（该 reason 未映射） |
| 76 | `0x00542114` | `SceneVisNode_adjthunk_2114` | compiler_thunk | MI adjustor thunk | 未发射（无语料） | decompile | 是 | SoT 顺序落 game_logic（该 reason 未映射） |
| 77 | `0x0055beb5` | `_abort` | crt_builtin | lib_relink_ok | 未发射（无语料） | decompile | 否 | SoT 顺序落 game_logic（该 reason 未映射） |

分布（按 skip `reason` 字段）：compiler_generated_init 38、compiler_thunk 32、between_std_methods 2、non_real_function_auto_gen_name 2、stl_internal 1、std_library 1、crt_builtin 1。

> 77 条里有 **41 条名字命中 `is_synthesized_member`**（compiler_init_/adjthunk 等），另有 29 条 `thunk_*`、2 条 `sub_*` 等未被名形判据覆盖。SoT 的 `decide` 只把 `reason ∈ {thunk, adjthunk}` 当编译器 thunk，**不认 `compiler_thunk` / `compiler_generated_init`**，因此这 70 条被顺序落到 `game_logic`。

## §5 切换后最先出现的可观测后果

**今天没有门禁/读数会动。** 三组证据：
- `check_annotations.py`：77 条不改变 22 条 FROZEN（7 条无 decl 的地址是 0x411ba0/0x4c5d70/0x53d3f0/0x541e40/0x4506c0/0x4431b0/0x53c2b0，不在 77 内）；check 报错集合不变。
- `probe_census`：77 条均无 decomp 语料，不产生编译单元，511 条错误不变。
- `match`：无函数体可发射，L1 207 与 population 1273/1389 不变。

**最先变化的是 SoT 自身 `--check` 读数**：`na_by_reason.no_corpus` 77→0、`same` 1,937→2,014（若把这 77 条决策直接改成 exclude）。若切换同时**删除**这 77 条 skip 条目：skip 1,909→1,832，但 check/census/match 仍不动（无体可发射）。

风险不是今天的字节，而是**语义**：38 条编译器初始化 + 41 条合成名在 SoT 里被记成「待反编译」，一旦将来补了 decomp 语料，这 77 条会按 `decompile` 误发射——最先会在 `probe_census` 新增单元/错误，然后才轮到 `match`。

## §6 最小可验证实验（一行命令）

```bash
python3 tools/sot/generate.py --explain 0x00401bb0
# 实测输出：rule_fired=["game_logic"]、agree="n/a"、evidence="decomp:none"
# → 证明 SoT 把 compiler_thunk 当 game_logic，而语料不存在
```

对照：`python3 tools/sot/generate.py --explain 0x00411ba0` 同样落 `game_logic`——但它是 #180 设计文档 §2 明确写的「skip 侧降为旧登记」最小反例；本卡的 77 条与之同形，区别是它们**本来就被标记为编译器产物**。

## §7 复现与边界

- 全量：`python3 tools/sot/generate.py --out /tmp/sot195.json`（2014 行；summary `一致1937 + na77`）。
- 实体/去重：`data/status/sot_cutover_preview_20261202.json` 的 `universe` 节；脚本化计数见本卡 thread seq1。
- 零落地：未改 `pipeline/`（`grep -rln "tools/sot" pipeline/`=0）、未跑 apply/export/codegen/probe/match、未 commit；`git status` 的 M 项均为他卡（`stage5_fixup.py`/tests 属 #185、data/status 多份属并发、thirdparty 属既有）。
- 边界：77 条只按生成器 decision 与 skip 表原值列，**未逐条人工复核语义**；`reason` 字段与 `skip_reason` 字段同时存在时以 `reason` 为 SoT 输入、`skip_reason` 仅作人工线索。
