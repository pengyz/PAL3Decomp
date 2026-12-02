# 管线通用化 D1/D5/D6/D7（#292，D2/D4 撤出）

> 卡：#292。口径：本轮只交**零字节影响**的四项；D2（thunk 短名结构化）与 D4（实参 cast 声明驱动）**实测会改生成文本，撤出本卡**（见 §4）。
> 基线：`pipeline/gen` 从 HEAD 起；对照树 = #288 恢复后的 229 单元树（2026-12-02 12:30:26 生成）。

## 1. D1：删除 `PAL3_EMIT_TRACE` 调试块

`pipeline/gen/stages/emit_headers.py`（−9 行）：删掉 `if os.environ.get('PAL3_EMIT_TRACE')...` 的自查打印块。环境变量从未在任何文档/脚本里设置，删除后无行为变化。

## 2. D5：`_PTR_DISGUISE_STRIDE4` 证据表外置

`pipeline/gen/stages/stage4_substitution.py`：

- 原来 27 行的内联字典（唯一站点 `UIPushButton::CreateWithTextures` 的 `p_m_rect`，含 objdump 原文）改为 `_load_ptr_disguise_stride4()` 读取 `data/status/ptr_disguise_stride4.json`；
- 代码只保留通用匹配（`cls/method/var` 三元键），新增站点改数据文件并附 objdump 核证原文；
- 文件缺失时返回空 dict（不静默猜测站点）。

数据文件 `data/status/ptr_disguise_stride4.json` 含同一条目与 4 行 objdump 证据（`0x44086a`/`0x4408bd`/`0x4408ce`/`0x4408f4`）。

## 3. D6/D7：冻结表快照与模块表键校验

- 新增 `tests/test_frozen_tables.py`（2 passed）：
  - 冻结表 `data/status/frozen_tables.json` 记录 `module_map` 与 `is_gui_class → gui` 等集合；测试要求「现表 ⊆ 快照」（只减不增）；
  - `CLASS_DIRS` 的每个键必须存在于 `asm/pal3/ida_structs.json` 或 `data/annotations/structs/*.json`，防止模块表继续引用已不存在的类。
- `pipeline/gen/stages/collect.py`（+4/−3）：删掉三个已不存在的类 `CGameData`/`SceneMgr`/`UISystem` 的目录条目；这三个键在 `ida_structs.json` 与注解里都不存在（测试可复现）。

## 4. 撤出的两项（实测不等价）

- **D2（thunk 短名）**：旧实现按「通用动词表 + 目标唯一」生成别名；改成纯「唯一目标才建别名」后，`CCBAI` 的 thunk 名从 `CCBAI::~CCBAI()` 变成 `CCBAI::~??0CCBAI@@QAE@PAVCCBSystem@@@Z()`，`sizeof` 形也从 `sizeof(CCBAI)` 变成 `sizeof(??0...)` ⇒ 生成文本改变，违反「tree_sha 不变」。
- **D4（声明驱动 cast）**：通用引擎会替换掉 `NewTexture`/`SetLibFolder` 旧正则的输出（cast 文本、位置不同），`UIListBox.cpp` 等 9 个文件 diff ⇒ 不等价。两项均已在工作树还原，不在本卡交付。

## 5. 等价性读数（D1/D5/D6/D7）

- `codegen all --skip-probe`：RC=0（链尾 `compile_regression.py` 仍按其陈旧基线报 exit 1，与本次生成无关）。
- 树：`find pal3/src -name '*.cpp' | wc -l` = **229**。
- 对照：`diff -rq /tmp/t_base292 pal3/src` 只报 `_manifest.json`；其唯一差异键 `generated_at`（12:30:26 vs 12:35:55），`expected_outputs`/`stale_removed` 全同。
- 树内容哈希（排除 `_manifest.json`，按相对路径+内容）：基线 `19fed1b1a960e3ce…`、本次 `19fed1b1a960e3ce…` ⇒ **完全相同**。
- `pytest -q tests/test_frozen_tables.py`：2 passed。

## 6. probe 读数

`probe_compile.py all`：**229 total / 164 ok / 65 own-fail / 0 imported-only**（`generated_at` 见 census）。

**164 < 168 不是本卡造成的**：本次生成树与 #288 基线树内容哈希完全相同（§5），probe 只依赖 `pal3/src` 内容，因此同一棵树的 S2 必然是 164；它反映的是 12:30 那棵树的注解/头文件状态。要抬 S2 必须改注解或头文件，不属于「零字节影响的管线通用化」。

## 7. 复跑

```bash
python3 pipeline/cli.py codegen all --skip-probe
find pal3/src -name '*.cpp' | wc -l          # 229
diff -rq /tmp/t_base292 pal3/src | head      # 只有 _manifest.json
python3 -m pytest -q tests/test_frozen_tables.py
python3 pipeline/probe_compile.py all
python3 -c "import json;d=json.load(open('data/status/probe_census.json'));print(d['s2']['ok'],d['s2']['total'])"
```

## 8. 已知风险

- 本轮期间 `pal3/src` 被并发 codegen 多次清空/重建，`probe_census.json` 一度被写成 30 单元；本文读数以「树 229 + 无进程」窗口为准。
- `_manifest.json` 的 `generated_at` 每次生成都会变，不能作为等价性判据；判据是 `expected_outputs` 与逐文件内容。
