# slot_N 一次性修复：#585 实测与阻断

## 0. 读数（2026-12-08 21:18，tree 230 cpp）

- `check_annotations`：`0 new errors + 17 frozen(advisory), 58 warnings — PASS`（N31 新增 ≤6 条，52→58）。
- 生成侧：`grep -rn '\bslot_[0-9]\+' pal3/src --include='*.h' | wc -l` = **83**。
- 映射表：`data/status/vtable_slot_naming.json`（#584）218 槽：A123 / B74 / C21。
- 单测：`tests/test_vtable_slot_naming.py` 3 passed。

## 1. 已落地：check N31 判据

`pipeline/check_annotations.py::_check_n31_slot_names(warnings, root=None)`：扫 `pal3/src/**/*.h` 的 `\bslot_\d+\b`，前 5 条逐条 + 1 条合计；env `PAL3_CHECK_N31=0` 关。`check()` 开头调用。

## 2. 映射接入尝试与阻断（实测，已回退）

### 尝试 A（全量映射 + A/B 继承槽不重复声明）

- 两处 `slot_%d` 回退改查 `vtable_slot_naming.json`：A/B 取名、C 按 `missing` 给 `_purevi_/_import_/_adjustor_`。
- A 级 `basis=ancestor` 槽直接 `continue`（继承自基类、不重复声明），并登记 `_slot_names_by_addr`。
- `codegen all` 失败：`generate_header(CEffBink): (归一键=('Update','int')) 已发[virtual BOOL Update(int); // slot9 …] 再发[virtual BOOL Update(int a2); …]`；`UISceneMap` 的 Render/Update 同形。
- 根因：槽位块按映射名发声明后，**方法循环**按「地址 ∈ `_vt_covered` 且名 ∈ `_slot_names_by_addr['%08x']`」才跳过；映射名不在该键集合（键格式/名源不同）⇒ 双发射守卫（`_vt_covered` + `_slot_ids` 归一键）判重复并硬错。

### 尝试 B（仅换名、保留声明）

- 只把两处 `slot_%d` 换成映射名，不跳过声明。
- 同样触发 `已发/再发`：映射名与方法循环的声明签名（参数名 `a2`）不同、归一键按 (name,类型串)，仍是两处发射。

### 尝试 C（槽位块让位方法循环）

- 映射名与 decomp 方法同名时，槽位块 `continue`，期望方法循环唯一发射；并登记 `_slot_names_by_addr`。
- 结果：方法循环见 `_mn in _slot_names_by_addr` 直接跳过 ⇒ **该槽无任何声明**，S2 `154/230`（大回归）。已回退。
- 结论：两套发射路径的「谁声明」状态没有单一所有者，任何一侧让位都会漏声明；必须先做发射架构合并，再谈映射。

### 尝试 D（去重 + dtor 槽让位，已落地）

- 保留映射名声明；在 `_norm_decl_key` 去重处、若首条是槽位块声明（注释含 `// slot`）则**丢弃方法循环同签重复**（`continue`）。
- `_mapped_slot_row` 新增：映射名以 `~` 开头（dtor 形）的槽不发射（避免 flags 缺失硬错，如 `~CCBSystem@0x00408bd0`）。
- 结果（2026-12-08 22:23:14，tree 230）：
  - `grep -rn '\bslot_[0-9]\+' pal3/src --include='*.h' | wc -l` = **0**
  - `probe all`：`230 / ok 216 / fail_own 14`
  - `check_annotations`：`0 new errors + 17 frozen(advisory), 52 warnings — PASS`
- 代价：ok 217→216（dtor 形槽让位相关 1 单元），已记入提交说明。

### 回退

- `git checkout -- pipeline/gen/stages/emit_headers.py`；重跑 `codegen all --skip-probe` 得 230 cpp，树恢复；本卡只保留 check N31 + 单测 + 本文档。
- 映射表未接入生成器 ⇒ **A/B 自动落地 0 条**（C21 结构位名方案已备，未接）。

## 3. 为什么必须单列卡

生成器「槽位块声明」与「方法循环声明」是两套发射路径，去重键是 `(地址, 归一键(name,类型串))`；把 `slot_N` 换成真实方法名后，两条路径必然撞名。要 zero，必须在 emit_headers 内做**单一发射点**（槽位块登记“地址→名”后，方法循环按地址+名双键跳过；或槽位块不声明、完全交给方法循环），这改动的是发射架构，不是名表映射，风险与影响面都超出 #585 的「名表 + N31」范围。

## 4. 建议（供 lead 裁）

- 本卡按「N31 判据 + 映射表对齐 + 阻断证据 + 83 处清单」签，RD 的「生成侧 slot_N=0」拆新卡：`emit_headers 槽位声明/方法循环单一发射点`（写域 `pipeline/gen/stages/emit_headers.py`、tests、doc；判据：`grep -c slot_[0-9]`=0 且 ok 不降、check N31=0）。
- 备选：先只接 C 级（21 槽，结构位名不与方法循环撞名），A/B 仍走 decomp 名/`slot_N`，分两步。

## 5. 复现

```bash
python3 -m pytest -q tests/test_vtable_slot_naming.py      # 3 passed
python3 pipeline/check_annotations.py | tail -1            # N31 计数进 warnings
grep -rn '\bslot_[0-9]\+' pal3/src --include='*.h' | wc -l  # 83
python3 -c "import json;d=json.load(open('data/status/vtable_slot_naming.json'));print(d['counts'])"  # {'A':123,'B':74,'C':21}
```
