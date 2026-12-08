# emit_headers 虚槽单一发射点（#589）

## 0. 结论与读数（2026-12-08 23:44，tree 231）

- 生成侧 `grep -rn '\bslot_[0-9]\+' pal3/src --include='*.h' | wc -l` = **0**。
- `probe all`：`231 / ok 217 / fail_own 14`（≥213）。
- `check_annotations`：`0 new errors + 17 frozen(advisory), 52 warnings — PASS`（N31 0）。
- 设计实现随 #585 落地（同一文件 `pipeline/gen/stages/emit_headers.py`）；本卡只补设计说明、单测与失败尝试记录。

## 1. 单一发射点设计

### 1.1 两个候选发射路径

1. **槽位块**（按 vtable 表逐槽）：`generate_header()` 里按 `vtable` 顺序遍历，产出 `virtual RET name(params); // slotK 0xADDR`。
2. **方法循环**（按注解/decomp 方法）：`for method in methods:` 按地址产出 `virtual RET name(params);` 或别名直调声明。

两条都对同一地址发声明，去重键是 `(地址, _norm_decl_key(name, params))`。

### 1.2 合并规则（单一所有者=槽位块）

- **槽位块赢**：当同一 `(地址, 归一键)` 第二次出现、且**首条来自槽位块**（注释含 `// slot`），方法循环直接 `continue`（不重复发射）。实现点在 `_norm_decl_key` 去重分支。
- **继承不重复**：映射行 `grade=A basis=ancestor/base` 的槽（基类已声明）不发派生声明；`~` 开头（dtor 形）映射槽不发（flags 缺失时不硬造 dtor 声明，避免 `~CCBSystem@0x00408bd0` 类错误）。
- **命名来源**：`vtable_slot_naming.json`（#584）218 槽：A/B 用映射名，C 用 `_purevi_/_import_/_adjustor_` 结构位名（不冒充语义）。

### 1.3 为什么不能反向（方法循环赢）

尝试 C：映射名等于方法名时槽位块 `continue`、让方法循环发——方法循环见 `_slot_names_by_addr` 已登记即跳过 ⇒ 整类无声明，`probe ok 154/230`。故单一所有者必须是槽位块。

## 2. 失败尝试记录（每次都有读数）

| 尝试 | 改动 | 结果 | 处置 |
|---|---|---|---|
| A | 全量映射 + 继承槽跳过 | `已发/再发` 双发射硬错（CEffBink Update、UISceneMap Render/Update） | 回退 |
| B | 仅换名、保留声明 | 同样双发射 | 回退 |
| C | 反向（槽位块让位方法循环） | `probe 154/230` 大回归 | 回退 |
| D | 槽位块赢（去重让位）+ dtor 形槽不发 + `=0` 纯虚化 | 纯虚化 `ok 216→0`（C2259） | 回退纯虚化，保留 D 其余 |

## 3. 单测

`tests/test_vtable_single_emit.py`：
1. A 级映射取名（`_mapped_slot_name`）；
2. C 级结构位名（`_purevi_/_import_`）；
3. `_mapped_slot_row` 的 ancestor 行为（存在且 basis 可读）；
4. `_norm_decl_key` 同名同参归一（去重键来源）。

## 4. 复现

```bash
grep -rn '\bslot_[0-9]\+' pal3/src --include='*.h' | wc -l   # 0
python3 pipeline/check_annotations.py | tail -1             # N31 0，PASS
python3 -m pytest -q tests/test_vtable_single_emit.py        # 4 passed
```
