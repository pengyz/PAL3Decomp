# 字符串字面量伪影普查（#616）

生成时间：2026-12-09 17:40 +08:00。只读：仅新增本文件与 `data/status/string_literal_artifacts_20261209.json`，未跑 codegen、未改注解/生成树。

## 1. 结论

- 盘上 `globals.h` 的 `extern <type> a*_\d+[]` 声明共 **88 条**，不是全库 6415 条字面量。
- 三分类：**66 条 A（IDA 自动名字面量，已内联、生成 cpp 零使用）**、**7 条 B（识别覆盖不足、生成 cpp 仍在使用）**、**15 条 C（识别覆盖不足、生成 cpp 零使用）**。
- 66 条 A 全部在 `decompiled_c` 中被引用，因此在现有 `literal_globals` 判据里 `referenced=True`，未被跳过；但 `stage4_substitution` 已把使用点替换成字符串字面量，生成 cpp 中只剩 `globals.h/.cpp` 的死声明/死定义。
- 88 条中 **12 条在 `data/annotations/globals.json` 有注解，76 条只在生成树**；A 类 66 条全部不在注解里。
- 不能一刀切删除：B 类 7 条仍在生成 cpp 中使用，删了会缺符号。

## 2. 人口与 Top10

判据：`pal3/src/globals.h` 中 `extern ... a..._\d+[]; // 0x...` 形式；不限制类型，不按 `literal_pool` 反推。

| 项 | 值 |
|---|---:|
| 总人口 | 88 |
| 注解内 | 12 |
| 仅生成树 | 76 |
| decomp 有引用 | 74 |
| 生成 cpp 有引用（排除 globals.*） | 7 |

Top10 前缀（去掉末尾 `_数字`）：

| 前缀 | 条数 |
|---|---:|
| `aUiGamemainuiJu` | 18 |
| `aUiGamemainuiSy` | 11 |
| `aUiGamemainuiCo` | 7 |
| `aUiGamemainuiLi` | 4 |
| `aUiGamemainuiPa` | 3 |
| `a13i2` | 2 |
| `a14i1` | 2 |
| `a15b1` | 2 |
| `a15c1` | 2 |
| `a15h1` | 2 |

可复算：`python3 - <<'PY' ...` 见 §7；JSON 每行含 `name/va/type/value_preview/category/decomp_refs/generated_refs/in_annotations`。

## 3. 三分类判据与样例

| 类 | 判据 | 条数 | 处理含义 |
|---|---|---:|---|
| A `ida_auto_literal_inlined` | `literal_pool[va]._auto=True` + decomp 有引用 + 生成 cpp 零引用 | 66 | 替换后死实体，可进入跳过候选（需实现后置引用核对） |
| B `recognition_gap_still_used` | 名字不在 `ida_astring_names.json` + 生成 cpp 有引用 | 7 | 识别表覆盖不足；当前**不能跳过**，先保符号 |
| C `recognition_gap_unused` | 名字不在 `ida_astring_names.json` + 生成 cpp 零引用 | 15 | 可能是真字面量，也可能是非字符串 char 数组；需按 VA 判字面量后再决定 |

B 类 7 条（全部生成 cpp 仍引用）：

`a4_0`(0x00590538)、`a3_0`(0x00590644)、`aGetitem_0`(0x005db7a4)、`aCouldnTOpenEff_0`(0x005dbc2c)、`aCouldnTOpenCbE_0`(0x005dbc98)、`aGfxscriptAddit_1`(0x005dbfe8)、`aS_2_0`(0x005de9a8)。

C 类 15 条（生成 cpp 零引用）：

`a13i2_0/1`、`a14i1_0/1`、`a15b1_0/1`、`a15c1_0/1`、`a15h1_0/1`、`aSDS_0`、`aSSS_1`、`aGfxscriptGeomD_0`、`aDS_0`、`aUiCombatContro_8`。其中前 10 条的值是 `13I2/14I1/15B1…` 这类短串，后 5 条是格式串/路径串。

A 类样例：`aUiGamemainuiJu_4`(0x005c5a78, `UI\GameMainUI\JusticeBook\Gods`)、`aUiGamemainuiJu_21`(0x005c5b40, `UI\GameMainUI\JusticeBook\Magic1.tga`)。

## 4. 为什么 88 条没被现有判据跳过

现有单一判定 `pipeline/gen/literal_globals.py:37-50`：

```python
if not name or name not in literals:
    return False          # 未识别为字面量的，直接不跳
...
return name not in referenced
```

- `name not in literals`：只认 `store.literals`。它来自 `pipeline/gen/data.py:1002-1009`，只读 `pipeline/ida/_logs/ida_astring_names.json`（4869 条）；`data/annotations/literal_pool.json`（6415 条）没有并入。故 22 条非 astring 名字在第一步就返回 False。
- `referenced`：`literal_globals.py:15-34` 扫 `decompiled_c` 的标识符。A 类 66 条都在 decomp 正文出现（例如 `Object3D_LoadActorModel` 里的 `aUiGamemainuiJu_21`），所以 `referenced=True`，判定返回 False。
- 两处调用：声明面 `pipeline/gen/stages/emit_headers.py:5531-5535`，定义面 `:6207-6210`；两处都读同一个 `is_literal_only_global`，因此声明和定义一起被保留。
- 替换在更晚发生：`pipeline/gen/stages/stage4_substitution.py:70-74` 只按 `store.literals` 建替换表，`:1057/:1066` 在 AST 上把标识符换成字符串字面量。替换后 cpp 不再引用该名字，但跳过判定早已算完。

一句话：**判据用“替换前的 decomp 文本引用”代理“替换后的生成代码引用”，而字面量的本质就是“原文引用、生成后内联”——代理方向正好相反。**

## 5. `aUiGamemainuiJu_21` 的 VA 与引用点

- VA：`0x005c5b40`；`literal_pool` 值 `UI\GameMainUI\JusticeBook\Magic1.tga`，`type=char[37]`，`_auto=true`。
- 反汇编引用：`data/status/_disasm_cache.txt:163303` `48000f: 68 40 5b 5c 00  push 0x5c5b40`，下一条 `480014: e8 c7 0a fc ff  call 0x440ae0`；所在函数 `Object3D::LoadActorModel`（decomp 文件 `asm/pal3/decomp/Object3D_LoadActorModelint_0047fd90.json`）。
- decomp 引用：同文件 `decompiled_c` 中 `UIPushButton::LoadTexture(..., aUiGamemainuiJu_21, g_bDebugMode)`。
- 生成树引用：`grep -R` 仅 `pal3/src/globals.h` / `pal3/src/globals.cpp`，无其他 cpp/h 使用。
- 注解：`data/annotations/globals.json` 无该名字/该 VA 条目。

## 6. 命名规则候选与命名铁律兼容性

前提：**A 类字面量不应被命名，因为根本不该发射**；命名规则只约束“确实需要保留的全局”。

候选：

1. **literal-only 不命名**：A 类从 globals 声明/定义中消失，不需要新名字，直接消解 `aXxx_N` 伪影。
2. **保留实体用语义名**：B/C 类若经 VA 证据确认是“被取址/不能内联”的字面量，用 `g_sz<语义>`（如 `g_szGfxscriptAdditiveBlend`）或 `g_ab<语义>`（字节数组），`name_note` 写 VA + 内容/引用证据。
3. **非字符串 char 数组**：按真实语义命名为 `g_ab...`/`g_an...`，不得用 `a4_0`、`a13i2_0` 这类 IDA 自动名。

兼容性：命名铁律禁止 `slot_N`、`_todo_`、`sub_` 和无语义占位；`a..._N` 是 IDA 自动名，不属于可接受的语义名。因此 A 类“删除”比“改名”更符合铁律；B/C 类若要保留，必须给语义名 + 证据链，不能保留自动名。

## 7. 复算

```bash
python3 - <<'PY'
import re,json,glob,os
rows=[]
for ln in open('pal3/src/globals.h',encoding='utf-8',errors='ignore'):
    m=re.match(r'\s*extern\s+(\w+)\s+(a\w*_\d+)\s*\[\s*\]\s*;\s*//\s*(0x[0-9A-Fa-f]+)',ln)
    if m: rows.append((m.group(2),m.group(3).lower()))
astr=json.load(open('pipeline/ida/_logs/ida_astring_names.json'))
print(len(rows), len([n for n,a in rows if n in astr]))
PY
```

JSON 已含每行 `decomp_refs`/`generated_refs`，可直接核 §3 样例；`jq '.rows[] | select(.name=="aUiGamemainuiJu_21")' data/status/string_literal_artifacts_20261209.json` 可核 §5。

## 8. 边界

- 只读：未跑 apply/export/codegen/probe/match，未改 `data/annotations/**`、`pal3/src/**`、`pipeline/**`。
- “88”只覆盖 `globals.h` 中 `a*_\d+` 形态，不是全部 6415 条 literal_pool 条目；全库识别缺口应另卡按 VA 合并两表后统计。
- B/C 类的“识别覆盖不足”是事实判断，不声称它们都是字面量；C 类需逐 VA 读内容/引用后才能定跳过。
