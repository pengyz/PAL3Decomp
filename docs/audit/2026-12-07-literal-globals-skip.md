# 字面量全局统一跳过：单点判定 + 两态（#542）

## 1. 现有三处识别路径与漏因

| 路径 | 位置 | 行为 | 为什么漏 |
|---|---|---|---|
| 数据面 | `pipeline/gen/data.py:353`、`:988-1009` | `store.literals` 收集 `flt_*`（.rdata float）与 `aXxx`（`pipeline/ida/_logs/ida_astring_names.json`） | 只给“可替换”表，不参与 globals 发射决策 |
| 声明面 | `pipeline/gen/stages/emit_headers.py:5146 generate_globals` | 按 `sorted_globs` 全量发 extern | 无 literals 过滤 |
| 定义面 | `pipeline/gen/stages/emit_headers.py:5965 generate_globals_cpp` | `_should_skip_global` 只判 decomposed/imported/注解 skip/forced | 无 literals 过滤 |
| 引用面 | `pipeline/gen/stages/emit_cpp.py:236-248` | 生成标识符声明时排除 `store.literals` | 只影响 cpp 内声明，不回收 globals.h/.cpp 里的实体 |

**漏因**：数据面与发射面各算各的；`literals` 只用于“替换文本/抑制局部声明”，从未参与 globals.h/.cpp 的实体发射。

## 2. 单点判定

新增 `pipeline/gen/literal_globals.py::is_literal_only_global(name, literals, referenced, info)`：

- 判定：`name ∈ store.literals` **且** `name ∉ decomp 正文标识符集`；`info._forced` 一律不跳；unknown/非 literals 不跳。
- `referenced_names()` 扫 `asm/pal3/decomp/*.json` 的 `decompiled_c`（缓存一次）；literals 缺省时自动 `store.load()`（调用方传空表也不会误判）。
- 调用点（`grep -rn --include='*.py' "is_literal_only_global" pipeline/` = **3**，定义1+调用2，无第二份实现）：
  - 声明面：`emit_headers.py:5348-5352`（`sorted_globs` 过滤）
  - 定义面：`emit_headers.py:6017-6021`（`_should_skip_global`）

无引用清单：`data/status/literal_only_globals.json`（**142** 条，判据写在 JSON `criterion`：改前 `globals.h` 的 `extern char a…[]` ∩ `store.literals` ∩ decomp 全文无引用；抽 5 条可复跑）。

## 3. 两态（同一棵树，`pgrep` 无并发后串行）

| 项 | 改前（20:20，`/tmp/gh.bak`） | 改后（20:58 codegen） |
|---|---|---|
| `globals.h` 行数 | 3098 | **2971** |
| `globals.cpp` 行数 | 3007 | **2860** |
| `grep -c 'extern char a.*\[\]' globals.h` | 480 | **338**（−142） |
| `grep -c 'char a.*\[\]' globals.cpp` | 556 | **407** |
| `pal3/src` cpp 数 | 229 | 229 |

读数（`data/status/probe_census.json`，`generated_at 2026-12-07T20:58`）：

- `229 / ok 199 / fail_own 30 / imported-only 0`，总错 **83**（与改前 199/30/83 相同，`ok` 未降；C2440=16、C2660=2、C2059=2）
- `python3 pipeline/check_annotations.py` 尾行：`0 new errors + 17 frozen(advisory), 108 warnings — PASS`

**codegen RC=1 的归因**（非本卡引入）：
1. `[vanished] s1:pal3/src/Misc/CPKTableU.h`——#477（2026-12-06）已裁定「SDK 手写头已定义同名 union，不再发孤立伪类单元」（`emit_headers.py:4571`）；回归基线是 2026-12-03，仍记着该旧单元。
2. `s1:_ns_udts.h: 18→27` 等大额逐码差——同一旧基线（12-03）的历史漂移；与改前同树对比，ok/sum 未变。

## 4. 单测

`tests/test_literal_only_global.py` 5 passed：

```
python3 -m pytest tests/test_literal_only_global.py -q   # 5 passed
```

覆盖：字符串跳过 / flt 跳过 / 被引用不跳 / unknown 不跳 / 空名不跳。

## 5. 边界

- 只改生成器：`pipeline/gen/literal_globals.py`(新)、`pipeline/gen/stages/emit_headers.py`(两处调用)、`tests/test_literal_only_global.py`(新)、本 doc、`data/status/literal_only_globals.json`(新)。
- `asm/**`、`data/annotations/**` 零改动；`git status` 见 `M emit_headers.py` + 三个 `??`（上列新文件）。
- 未清理任何 `globals.cpp` 中的非 `char a` 实体；float 定义面在数据里同样被跳过（定义面与声明面同判据）。
