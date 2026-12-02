# N12 门禁与「对象取整型位截断」：误判还是非法形？

时间：2026-12-03 00:2x ｜ 任务：#325 ｜ 我的角色：承宇（架构）

## 0. 结论（先说答案）

1. **N12 判的是注解层方法名，不是生成文本。** 实现在 `pipeline/check_annotations.py` 的 methods 循环（`is_nonsemantic_name`，原内联规则 2026-11-15 用户裁定「严格禁止无语义函数名变量名」），数据源是 `data/annotations/structs/*.json` 的 `methods[*].name`。
2. 因此 #324 第三条修（把 `(int)this[332]` 改成 `(int)(&this[332])`，只动 `pal3/src/*.cpp`）**不可能产出 N12**。当时那批 `N12 非语义名 Method` 来自并发进程对注解的重写/重导出（#303 拆骨），是**误归因**，不是门禁误判、也不是修产出了非法形。
3. **不改 N12 规则、不改截断形。** 截断形 `(int)(&obj)` 是合法的「取对象地址再按 int 位型解释」表达；N12 对该形无语义判断。附带记录一个已知缺口（不属本卡）：裸 `Method` 这类退化名现在**漏判**（正则只抓 `Method_<hex>`），存量 6 条，需专卡处理。

## 1. N12 现在依据什么判

- 代码：`pipeline/check_annotations.py` 的 `is_nonsemantic_name(name)`（本卡从内联条件抽出，逻辑不变）。
- 命中形：`slot_N`、`sub_<hex>`、`Method_<hex>`、含 `_todo_`、`v1_` 前缀、含 `adjthunk`、以及 `_<4..8 hex>` 后缀且 stem ∈ {空, Method, sub}。
- 不命中：有语义的 stem（`GetCellStateByte`）、消歧后缀（`Update_2ff0`）。
- 运行方式是 ratchet：存量冻结在 `data/status/n12_grandfathered.json`（121 条），**新增 key = 硬错**。

## 2. 三条真实样例（生成文本 + 对应注解）

| # | 注解键 | 名字 | 生成文本（`pal3/src`） | N12 判定 |
|---|--------|------|------------------------|----------|
| 1 | `Actor:0x004b72c0` | `_todo_004B72C0` | 函数体里以该名发射为 `Actor::_todo_004B72C0(...)` | 命中（`_todo_`） |
| 2 | `Actor:0x0053db10` | `Method_DB10` | 生成 `Actor::Method_DB10()` | 命中（`Method_<hex>`） |
| 3 | `CUtil:0x00523b90` | `sub_523B90` | 生成 `CUtil::sub_523B90(...)` | 命中（`sub_<hex>`） |

补充样例：`CEffectSystem:0x004c5d80` = `slot_1`（命中 `slot_N`）。

## 3. #324 那次 N12 的真实来源（判据）

- 时间线：23:37 我的 codegen 检出 `N12 ... Method`；23:39 起 #303 拆骨在跑 apply→export→codegen，重写了注解/树。
- 判别证据：**当前盘上代码仍然包含该截断修（`stage5_fixup._fix_line_obj_to_int_cast` 接线生效）**，`python3 pipeline/check_annotations.py` 末行 `0 new errors + 19 frozen(advisory), 110 warnings — PASS`，N12=0。若截断修真能产出 N12，现在应复现。
- 再看 N12 的数据源：它只读 `data/annotations/structs/*.json`；`stage5_fixup` 只改生成文本，不写注解。两层之间没有通路。

## 4. 取舍

- **规则该放宽吗？不该。** 它没有误判上述样例（`_todo_`/`Method_<hex>`/`sub_<hex>` 都是真无语义名）；放宽只会掩盖真实债。
- **截断形该改形吗？不该。** `(int)(&obj)` 是取址后按 int 位型解释，合法且与 Hex-Rays 原形一致；改成别的形反而丢位型语义。
- **附带缺口（不修）：** 裸 `Method`（6 条）不命中现有正则（`re.match(r'^Method_[0-9a-fA-F]+$')` 要求后缀）。这属「判据漏判」，不是「误判」；修它会产生 6 条新 N12，须配合改名/冻结策略专卡处理，不在本卡夹带。

## 5. 本卡落盘

- `pipeline/check_annotations.py`：抽出 `is_nonsemantic_name(name)`，内联条件逐条搬入；行为不变。
- `pipeline/test_n12_names.py`：2 条 fixture——4 个真实非语义名应命中；`GetCellStateByte`/`Update_2ff0`/`Reset` 不得误报。
- 读数：`check` `0 new errors + 19 frozen(advisory), 110 warnings — PASS`；`census` 未跑（判据改动只影响 check，不影响生成树；上一轮 229/ok174/fail55/sum489 不变）。
- `pytest pipeline/test_n12_names.py -q` = 2 passed；`pytest pipeline/gen -q` = 307 passed + 1 pre-existing failure（`test_real_scenemgr_inline_is_402`：现快照缺 `_inline_SceneMgr_`，与本卡无关，卡在测试注释里已写明「数据缺失必须 fail」）。

## 6. 复现命令

```bash
cd /home/peng/workspace/PAL3Decomp
python3 pipeline/check_annotations.py | tail -1
python3 -m pytest pipeline/test_n12_names.py -q
python3 -m pytest pipeline/gen -q          # 1 条 pre-existing：_inline_SceneMgr_ 缺快照
```
