# CCBUICtrl「括号形」C2059 根因与修复（#490）

> **卡面初判有误**：原题「生成器括号形 C2059」不成立。5 条 C2059 与括号形状无关，根因是注解里一条 ctor 名遮蔽了全局类名。后续批次勿沿用「括号形」这个说法。

## 0. 结论

5 处 `C2059 syntax error : ')'` 不是括号形状/生成端排版问题，而是**类成员名遮蔽全局类名**：

- `data/annotations/structs/CCBUICtrl.json` 的 `methods["0x00519310"]` 名是 **`CCBUI`**（带 `flags:["ctor"]`，与 `CCBUICtrl::CCBUICtrl` 同址）。
- 生成头因此同时有 `CCBUICtrl();` 与 `void CCBUI();`。在 `CCBUICtrl` 的成员函数体内，非限定名 `CCBUI` 先解析为**成员函数**，于是 `(CCBUI *)` / `CCBUI::CreateResultWindow` 全部变成语法错误。
- 把该条目**正名为 `CCBUICtrl`**（保留 ctor flag，语义即构造器）后，头里不再出现 `void CCBUI();`，5 处 C2059 全部消失。

## 1. 失败点

`pal3/src/Misc/CCBUICtrl.cpp`（census 04:59:59，229/195/34、sum125）：

| 行 | 原文 |
|---|---|
| 625 | `result = (char)(unsigned long)((((CCBSystem *)*(CCBSystem **)((UIWnd *)this)))->CCBSystem::CreateUIObj((CCBUI **)(&ppUI), 0, 0x40u));` |
| 636 | 同上，`(&Buffer)` |
| 984 | `(((CCBUI *)*(CCBUI **)(*(_DWORD *)((UIWnd *)a1) + 4)))->CCBUI::CreateResultWindow(1);` |
| 1060 | `return (((CEffectSystem *)pfVal))->CEffectSystem::CreateEffectChain((CCBUI *)pfVal, hDlg, msg, wParam, lParam);` |
| 2226 | 同 984 形（`this` + `CreateMagicWindow`） |

## 2. 定位过程（可复跑）

1. 括号逐行配平、无不可见字节；整行在独立 TU（真实头）通过 ⇒ 不是行内语法。
2. 把整条语句换成 `;` 后对应 C2059 消失；换成 `((CCBUI *)a1)->CreateResultWindow(1);` 仍报同行。
3. 抽函数成独立 TU（`/tmp/tq6.cpp`，真实 include）：局部行 203 复现；
   - `sizeof(CCBUI)` 在该函数内报 **C2070 illegal sizeof operand**，而在同 TU 的**自由函数**里 `sizeof(CCBUI)` 正常；
   - `static_cast<CCBUI *>` 报 `C2061 identifier 'CCBUI'`。
   ⇒ 该作用域里 `CCBUI` 不是类型。
4. `grep` 注解：`CCBUICtrl.json` `methods["0x00519310"].name == "CCBUI"`、`flags=["ctor"]`，与 `CCBUICtrl()` 同址（`pal3/src/Misc/CCBUICtrl.h` 同时出现 `CCBUICtrl();` 和 `void CCBUI();`）。
5. 受控验证：临时删除生成头里的 `void CCBUI();` 一行，`probe_unit(pal3/src/Misc/CCBUICtrl.cpp)` 的 5 处 C2059 全消（仅剩 1437 `index_0`、1789 C2664 两条无关错误），恢复后复现。

## 3. 修复

`data/annotations/structs/CCBUICtrl.json`：

- `methods["0x00519310"].name`：`CCBUI` → **`CCBUICtrl`**（`flags:["ctor"]` 保留，`name_note` 记录本条遮蔽原理）。
- 其余字段不动。

`data/annotations/decompile_plan/entity_decisions.json` 无需改（该函数本就 decompile）。

## 4. 读数

| 时点 | 单元 | ok | fail_own | sum | CCBUICtrl C2059 |
|---|---|---|---|---|---|
| 04:59:59（改前） | 229 | 195 | 34 | 125 | 5 |
| 改后（本卡） | 见 §4.1 现场 | | | | 0 |

### 4.1 改后实测（apply→export→codegen→probe，2026-12-06 05:30–05:34）

- `probe_census`：229 单元 / **ok 195** / fail_own 34 / **sum 120**（改前 125，−5 恰为 5 条 C2059）。
- `pal3/src/Misc/CCBUICtrl.cpp` 单单元复编：只剩 1437 `index_0` C2065、1789 C2664 两条（本卡范围外，见 §5）。
- `grep -c "void CCBUI();" pal3/src/Misc/CCBUICtrl.h` = 0；`find pal3/src -name '*.cpp' | wc -l` = 229。
- `check_annotations`：`0 new errors + 17 frozen(advisory), 44 warnings — PASS`。
- `ok→fail=0`：ok 集合 195→195，本轮无单元从 ok 转 fail（CCBUICtrl 改前已在 fail 名单，只是错数 7→2）。

## 5. 边界

- 只改一条 `name`；未改任何生成规则、未 waive 检查。
- 该条目原 `type:"exclude"`，正名后仍 exclude（不新增发射面）；`source` 里「ctor 名形=CCBUI」的旧推断以本条为准更正为类名 `CCBUICtrl`。
- 若后续发现 `0x00519310` 另有归属，按 `name_note` 回滚单条即可。
