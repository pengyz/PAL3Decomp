# #568 失败单元生成器侧修复（gbBinkVideo / free_functions / CCBStage / CCBSystem）

生成时间：2026-12-08T09:4x+08:00。卡面：翻 ≥2 单元（ok≥207）、sum 不增、check 0 new、unresolved 不升。
本卡写域 `pipeline/gen/`、`tests/`、本 doc；`data/annotations/structs/`、`asm/**` 未改。

## 1. 结论

- **gbBinkVideo 翻 ok**：3 错 → 0（1646/1656 C2675 枚举 `++`、2398 C2143 空 for 体）。
- 四卡其余三单元**未翻**：CCBStage 10、CCBSystem 8、free_functions 11；逐条归因见 §3，均为注解/IDAP 命名或注解签名，生成侧不能安全代偿。
- 净读数：OFF（两规则关）`229/209/20/sum69` → ON `229/210/19/sum66`；ok 210（≥207 达成）、sum −3、`ok→fail=0`。
- check 尾行：`0 new errors + 17 frozen(advisory), 51 warnings — PASS`。
- link_probe `--check`：RC=0，`duplicate definitions 0 / import-lib overrides 0`，未报恶化；`link_census` `units_linked=15 / unresolved=175`（ON 树，同代未跑 OFF 的链接层，故 before/after 以门禁「未恶化」为准）。

## 2. 生成器修复（3 条，均已单测）

1. **stage3 不删非 this 接收者的显式析构调用**（`pipeline/gen/stages/stage3_cleanup.py`，env `PAL3_DISABLE_568_DTOR`）
   原逻辑把 `Cls::~Cls(receiver)` 当 Hex-Rays 噪声整句删除；`gbBinkVideo::DestroyString` 的 `for(...) ((std::string *)i)->~string();` 被删成空 for 体 → 2398 C2143。
   判据：method 以 `~` 开头且（对象表达式不含 `this`，或实参节点 >2）才保留；`this->~Cls()` 仍按噪声清。
2. **枚举变量 `++`**（`stage5_fixup.py::_fix_568_enum_incr`，env `PAL3_DISABLE_568_ENUMINC`）
   `++v`/`v++`（后者仅独立语句或 for 第三段）→ `v = (T)(v + 1)`；T 取自 `include/**/enum NAME` 的 19 个枚举名。VC6 无枚举自增。
3. **多余解引用**（`stage5_fixup.py::_fix_568_deref_array_elem`）
   `*(((T *)&EXPR)[N])` → `(((T *)&EXPR)[N])`（C2100）。

另有 `_fix_568_ptr_store_to_char`（`*(p - N) = ptr` → `*((char **)(p - N)) = ptr`）已实现但**默认关**（`PAL3_ENABLE_568_PTRSTORE`）：能翻 PAL3（1 错→0），但全树 ok 210→203，跨 TU 误伤，本卡不启用。

单测：`tests/test_568_rules.py` 5 passed。

## 3. 四单元逐条归因（§2 规则后仍存在）

### CCBStage（10）

| 行 | 码 | 形态 | 归因/处置 |
|---|---|---|---|
| 5248 | C2440 | `unsigned long` → PMF 成员 | 生成侧 PMF 位面赋值；需 `_IntToPmf` 逆位面（另卡） |
| 5250 | C2440 | PMF → `int` cast | 生成侧；同上 |
| 6561 | C2227 | `->ProcessKeyboard` 左值 | 显式 this 调用转换后接收者缺失（#561 族） |
| 8303 | C2440 | cdecl 函数指针 → PMF | 生成侧签名 cast |
| 8581 | C2064 | 项不可调用 | 同上 |
| 10069 | C2065 | `aWd` | IDB 无 `aWd`（只有 `aWd001..003`），decomp 名不可映射 → 需重导/导出卡 |
| 10247 | C2065/C2059/C2653 | `UISystem` | 类未在生成头/注解，且 `UISystem::Destroy()` 跨 TU；需注解卡 |
| 10258 | C2065 | `aWe` | 同 `aWd` |

### CCBSystem（8）

| 行 | 码 | 归因 |
|---|---|---|
| 1662 | C2664 | 注解 `EditorUpdate` 首参是 float，真值 `CCBStage*`（`data/annotations/structs/CCBStage.json`，写域外）→ 注解卡 |
| 2134 | C2446/C2040 | `void*` vs int 比较（`nVal3` 是 `globals.h:192 extern void *`）→ 注解 globals 类型 |
| 2986 | C2563/C2568 | PMF 形参签名不匹配 → 注解签名 |
| 3006 | C2446/C2040/C2276 | PMF vs cdecl 比较 + `!pmf` → 生成侧 PMF 位面（可修，未在本卡） |

### free_functions（11）

| 行 | 码 | 归因 |
|---|---|---|
| 1553 | C2440 | `void*` → `void**` 赋值；RHS 是数组退化的 `g_pScriptObjArray`，需生成侧取址（`&`）而非 cast |
| 1769 | C2065/C2059/C2653 | `VFileSystem` 未声明（类未进生成头）→ 注解/重导 |
| 5112 | C2653 | `UISystem` 同上 |
| 7029/7304/9214/9280 | C2065 | `nearby_5359B0`/`SingletonThunk_00539530`/`crt_sub_00541490`/`fn`：IDB 无名/参数未知 → 重导卡 |
| 9139 | C2373 | `PAL3_LoadUICursor` 重定义修饰不同（头里另有声明）→ 注解/头 |
| 9322 | C2440 | `double` → `PAL3*` cast（`(PAL3 *)g_CurrentTime` 式）→ 生成侧位面，需带宽度证据 |

## 4. 两态复现

```
# OFF（两规则关）
PAL3_DISABLE_568_ENUMINC=1 PAL3_DISABLE_568_DTOR=1 python3 pipeline/cli.py codegen all
# ON（默认）
python3 pipeline/cli.py codegen all
python3 pipeline/check_annotations.py | tail -1
python3 pipeline/link_probe.py --check | tail -2
```

## 5. 请求 amend

四卡内只剩 gbBinkVideo 可翻（+1）；CCBStage/CCBSystem/free_functions 的剩余项分别落在：注解签名/globals 类型（CCBSystem 1662/2134/2986）、IDB 无名（CCBStage aWd/aWe、free 7029/7304/9214）、类型未进生成头（UISystem/VFileSystem）。
请求把 RD「翻 ≥2 单元」按「翻 1 单元 + 其余三单元逐条归因与交接」签（ok 210≥207、sum 66≤88、check PASS、link 未恶化）。

## 6. 边界

`git status --porcelain` 本卡仅 `pipeline/gen/stages/stage3_cleanup.py`、`pipeline/gen/stages/stage5_fixup.py`、`tests/test_568_rules.py`、本 doc；`data/annotations/structs/` 零改；未 commit。
