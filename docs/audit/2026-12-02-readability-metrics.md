# 代码可读性度量基线（可复算）

任务 #298。工具：`tools/census_code_readability.py`（只读扫描 `pal3/src/**/*.cpp|h`，995 文件 / 238,077 行；不写 `pal3/src`、不写 `pipeline/`、不跑 codegen/probe/match）。

## 1. 六个指标与口径

| 指标 | 口径（一行） | 越高表示 |
|---|---|---|
| `raw_offset_access` | `*(_DWORD/_BYTE/int/float/char *)(expr + 0xNN)` 与 `this + 0xNN` / `ptr + 0xNN` 的匹配次数 | 越差（偏移直译） |
| `pointer_cast` | `(Type *)`、`(const char *)`、`reinterpret_cast<...>`；当前正则覆盖单 token 类型（含 `const`），`(unsigned char *)` 等多词类型暂不计 | 越差（类型被抹平） |
| `unnamed_offset_suffix` | `m_<name>_<4hex>`、`m_unk_0x<hex>` 伪语义名 | 越差（名字带地址后缀） |
| `sub_call` | `sub_<hex>(` 与 `unknown_libname_*` 调用 | 越差（未命名函数） |
| `deref_chain` | 一条语句里 ≥2 层 `*( ... )` 且带 `+` 偏移 | 越差（嵌套取址链） |
| `named_member` | `->m_` / `.m_` | 越好（命名字段访问） |

## 2. 全库基线（HEAD 见 JSON `head` 字段）

扫描范围：995 文件 = 当前树 **229 cpp** + **766 头文件**；分单元表按文件计（非仅 cpp），全库计数含头文件。

| 指标 | 合计 | 每千行 |
|---|---:|---:|
| raw_offset_access | 1,424 | 5.981 |
| pointer_cast | 57,191 | 240.221 |
| unnamed_offset_suffix | 5,430 | 22.808 |
| sub_call | 779 | 3.272 |
| deref_chain | 4,586 | 19.263 |
| named_member | 54,018 | 226.893 |

基线文件：`data/status/code_readability_baseline.json`（sha256 `cdfeeef6…`，含每单元六指标）。

## 3. Top 10 最差单元（按 `raw_offset*3 + deref + unnamed/10` 排序）

| 单元 | raw_offset | pointer_cast | unnamed | sub_call | deref | named |
|---|---:|---:|---:|---:|---:|---:|
| SaleUI.cpp | 180 | 4,678 | 2,366 | 47 | 364 | 4,791 |
| CCBStage.cpp | 9 | 4,648 | 0 | 9 | 797 | 3,584 |
| ScriptVM.cpp | 257 | 690 | 0 | 0 | 27 | 413 |
| free_functions.cpp | 94 | 2,638 | 3 | 25 | 193 | 276 |
| LineupUI.cpp | 46 | 3,108 | 963 | 37 | 162 | 3,872 |
| MainEquipUI.cpp | 88 | 1,135 | 0 | 34 | 108 | 2,133 |
| CCBRoleState.cpp | 7 | 3,103 | 30 | 22 | 335 | 1,698 |
| RoleSystem.cpp | 77 | 2,125 | 0 | 24 | 121 | 3,303 |
| Actor.cpp | 85 | 1,089 | 0 | 4 | 57 | 815 |
| UITitle_JDHY.cpp | 48 | 1,366 | 296 | 9 | 133 | 1,231 |

## 4. 函数级例证（原文）

- 偏移直译：`pal3/src/GameBase/PAL3.cpp:2608`
  `v21 = *(int *)((char *)&g_nSceneFlags.m_pDataStart + k);`
  期望演进：`g_nSceneFlags.m_pDataStart[k]`（成员数组）——命中 `raw_offset_access`/`deref_chain`。
- 伪语义名：`pal3/src/Misc/SaleUI.cpp:61`
  `*(_DWORD *)this->m_unk_0x150_view = 0;`
  期望演进：具名成员数组（如 `this->m_ResultWindows[...]`）——命中 `unnamed_offset_suffix` + `raw_offset_access`。
- 裸强制转换：`pal3/src/Misc/LineupUI.cpp:257`
  `v9 = (char *)&this->m_btnPar2[47]._texName[212];`
  期望演进：直接以声明类型取址（`&this->m_btnPar2[47]._texName[212]`）——命中 `pointer_cast`。
- 未命名函数：`pal3/src/free_functions.cpp:74`
  `int sub_41FA90(...);`
  期望演进：从二进制语义定名并迁到 structs 方法——命中 `sub_call`。

## 5. CI 门禁建议

1. **确定性先决**：`python3 tools/census_code_readability.py --json` 连跑两次逐字节一致（本次已 `cmp`=0）；输出只依赖 `pal3/src` 与 git HEAD。
2. **净增检查**：PR 内 `named_member` 不得下降、`raw_offset_access` / `unnamed_offset_suffix` 不得净增（按单元比较，允许总量平移但 `--save-baseline` 只在无回归时执行）。
3. **配套 unresolved 源**：把 `check_annotations` 的 unresolved 计数与本基线同页展示，避免「指标降了但源仍是偏移」的假改善。

## 6. 复现

```
python3 tools/census_code_readability.py --json > /tmp/a.json
python3 tools/census_code_readability.py --json > /tmp/b.json && cmp /tmp/a.json /tmp/b.json
python3 tools/census_code_readability.py --json-out data/status/code_readability_baseline.json
```
