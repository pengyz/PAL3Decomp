# #689 退役 globals 合成机制：globals.h 只允许来自注解

生成时间：2026-12-12T18:10（Asia/Shanghai）
ON 树 census `generated_at`：**2026-12-12T18:06:35**

## 1. 目标与实际改动

目标：`globals.h` / `globals.cpp` 的全局条目只允许来自 `data/annotations/globals.json`；删除
「decomp 引用名 ⇒ 生成器按前缀合成 int/void* 伪全局」的兜底路径。

改动（`pipeline/gen/stages/emit_headers.py`）：

- 删除 `_forced_global_entries()`（旧 :5349）及其在 header 段的调用；`_forced_names` 恒为空集，
  `extra` 不再产生。
- 新增 `_annotation_global_map()`：读 `globals.json`，`type` 非 `skip/exclude` 的条目 →
  `{addr: {name,type,orig_type}}`；**注解决定「哪些全局存在」**，类型优先沿用导出层
  （`asm/pal3/ida_structs.json._globals`，与本卡前文本同型），导出层缺型/为 skip 时回落到注解型
  （`orig_type` 优先）。
- header 段 `_export_globs` 与 `globals.cpp` 的 `_glbs` 都改走该映射；字面量池门 / 字面量过滤
  对「注解显式非 skip」条目前置放行（避免注解条目被静默）。
- 回退开关：沿用 `PAL3_DISABLE_LITERAL_POOL_GATE`（只影响池门，不影响注解源）；数据侧回退
  `git checkout data/annotations/globals.json data/annotations/literal_pool.json`。

单测：`tests/test_globals_no_synthesis.py` 3 passed（无合成定义、两来源都走注解映射、过滤契约）。

## 2. 注解迁移

- 首次补 152 条「decomp 引用名缺注解」（按导出类型/PE 前缀型），后续按 probe 缺失名逐轮补到
  **2,562 条**（含 skip）。
- 名字冲突修正：`0xd8c338 unk_→stru_D8C338`、`0xc10ccc dword_→nVal`、`0x5d558c FileName→skip`
  （真 `FileName` 在 0x5dba58，char[]）。
- **池冲突 120 条**：这 120 个 VA 同时被 `literal_pool.json` 与注解引用。按 lead thread seq5 决定
  「被引用的不是内联字面量」：核实 120/120 在 decomp 里有整词引用（0 例外），从
  `literal_pool.json` 删除这些 VA（entries 6491→6372），保留 `globals.json` 条目。

## 3. 计数与差集审计（口径）

- `globals.h` 条目数（生成器自报）：**2,512**；`globals.json` 非 skip/exclude 条目：**2,512**
  ⇒ **相等**（`grep "Globals:" /tmp/cg689h.log`）。
- `globals.cpp` 条目：2,510（两条 `const` 聚合变量不进 .cpp，生成器口径）。
- 差集：header 里每个 extern 都能在注解里找到同名条目（脚本比对 `extern-not-in-ann = 0`）。

## 4. 三个样例（合成名前 vs 注解后）

| VA | decomp 引用名 | 旧合成型 | 现在 |
|---|---|---|---|
| 0x0056a5e0 | `g_fHeuristicScale` | 无定义（缺外部符号） | `float g_fHeuristicScale[8]`（注解+导出一致） |
| 0x005d8938 | `aMp` | forced 合成 `int`（前缀 dword/unk 误配） | `char aMp[3]`（导出 `char[3]`） |
| 0x005b9df0 | `off_5B9DF0` | `void *`（导致 `off_5B9DF0[0]` C2036） | 注解 `orig_type` = `char *[]` |

## 5. 门禁读数

- `python3 pipeline/cli.py codegen all`（`/tmp/cg689h.log`）：`S2 cpp: 231/231 ok | own-fail 0`；
  census `2026-12-12T18:06:35`。
- `python3 pipeline/cli.py check --no-write`（`/tmp/check689b.log:89`）：**1 new errors** —
  `REF:globals:0x00573860:type 'const IID' 未resolve`。这是**已知假阳性**（lead thread seq5）：
  `IID` 是 VC6 SDK `<unknwn.h>` 的 typedef，`pipeline/type_resolver.py` 只解析
  `ida_types/ida_defs/gbengine/gen`，不解析 SDK 头；`riidltf` 本身是 DirectInput 的
  `const IID` 常量，编译通过。MUTEX=0（池冲突已清零）。
- 池互斥两态实测：保留双份 → 编译 231/231、check 120 MUTEX；删 globals 侧 121 条 → 编译
  **215/231（16 单元 C2065）**；按 lead 决定移池侧后 → 231/231、MUTEX 0。

## 6. 回滚

- 代码回退：`git checkout pipeline/gen/stages/emit_headers.py`
- 数据回退：`git checkout data/annotations/globals.json data/annotations/literal_pool.json`
- 934 条池删除为**不可逆操作**的边界：本卡只删 120 条被引用 VA；恢复方式 = 从 git 取旧文件。
