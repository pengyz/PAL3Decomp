# rsite 类不符 14 条 + 尾跳降级 5 条：定谳与落地

复跑命令（只读，不写基线；`MATCH_SCOPED` 使用 scoped 输出）：
```bash
MATCH_SCOPED=513 python3 /tmp/run513.py   # 包一层 class_agree_bucket 采样，输出 scoped_513
```
当前基线：census `2026-12-06T10:29:34` 229/196/33、sum108；`check` `0 new + 17 frozen(advisory), 44 warnings — PASS`。

## §1 rsite_class_mismatch 14 条

|va|off|tgt|期望名|实际符号|判定|说明|
|---|---:|---|---|---|---|---|
|`0x51bc00`|9|`0x0`|`sub_0`|`__except_list`|检查器误报（pipeline 排除）|SEH 帧链 FS:0 绝对0重定位，非符号引用|
|`0x51bc00`|17|`0x0`|`sub_0`|`__except_list`|检查器误报（pipeline 排除）|SEH 帧链 FS:0 绝对0重定位，非符号引用|
|`0x51bc00`|71|`0x0`|`sub_0`|`__except_list`|检查器误报（pipeline 排除）|SEH 帧链 FS:0 绝对0重定位，非符号引用|
|`0x43a740`|1|`0x56ac6c`|`sub_56AC6C`|`_?g_rdata_56ac6c@?1??Reset@Comp_Donate@@QAEXXZ@4NA`|检查器误报（数据目标）|函数局部静态数据（.rdata），非函数载体|
|`0x4b7ce0`|9|`0x0`|`sub_0`|`__except_list`|检查器误报（pipeline 排除）|SEH 帧链 FS:0 绝对0重定位，非符号引用|
|`0x4b7ce0`|17|`0x0`|`sub_0`|`__except_list`|检查器误报（pipeline 排除）|SEH 帧链 FS:0 绝对0重定位，非符号引用|
|`0x4b7ce0`|71|`0x0`|`sub_0`|`__except_list`|检查器误报（pipeline 排除）|SEH 帧链 FS:0 绝对0重定位，非符号引用|
|`0x450790`|9|`0x0`|`sub_0`|`__except_list`|检查器误报（pipeline 排除）|SEH 帧链 FS:0 绝对0重定位，非符号引用|
|`0x450790`|17|`0x0`|`sub_0`|`__except_list`|检查器误报（pipeline 排除）|SEH 帧链 FS:0 绝对0重定位，非符号引用|
|`0x450790`|74|`0x0`|`sub_0`|`__except_list`|检查器误报（pipeline 排除）|SEH 帧链 FS:0 绝对0重定位，非符号引用|
|`0x43dd10`|9|`0x0`|`sub_0`|`__except_list`|检查器误报（pipeline 排除）|SEH 帧链 FS:0 绝对0重定位，非符号引用|
|`0x43dd10`|17|`0x0`|`sub_0`|`__except_list`|检查器误报（pipeline 排除）|SEH 帧链 FS:0 绝对0重定位，非符号引用|
|`0x43dd10`|71|`0x0`|`sub_0`|`__except_list`|检查器误报（pipeline 排除）|SEH 帧链 FS:0 绝对0重定位，非符号引用|
|`0x43dea0`|1|`0x56ad3c`|`sub_56AD3C`|`_?g_rdata_56ad3c@?1??AddColumn@UIListBox@@QAEXXZ@4NA`|检查器误报（数据目标）|函数局部静态数据（.rdata），非函数载体|

- **12 条 `__except_list`**：`tgt=0`，来自 4 个函数的 SEH 帧链（`0x51BC00`×3、`0x4B7CE0`×3、`0x450790`×3、`0x43DD10`×3）。FS:0 是线程环境块绝对0重定位，不是任何类/函数符号；应归入“自局部/异常帧”排除，不是注解能修。
- **2 条局部静态数据**：`0x56AC6C`（Comp_Donate::Reset 的 `g_rdata`）、`0x56AD3C`（UIListBox::AddColumn 的 `g_rdata`），`off=1` 是函数首字节处的重定位，目标是 `.rdata` 局部静态变量，不是函数载体。
- 结论：14 条**没有一条能在 `data/annotations/structs/` 内落地**；要下降必须在 `pipeline/compare_pal3.py` 的 rsite 判定中排除 FS:0 与数据目标。

## §2 tail_jump_downgrade 5 条

|va|函数名|判定|说明|
|---|---|---|---|
|`0x0051d6d0`|`CCBLineupWindow::RefreshFacePos(void)`|不可补名|tail jmp sub_51D6E0（体仅写 12.0f 到 dword_17AD59C），目标无可辨识语义；wrapper 名可保留|
|`0x00509090`|`CCBStageEffect::PreLoadEffGroup(void)`|不可补名|tail jmp 0x5090A0（未反编译，体=读三个全局+加常数写 0x17ABC6C），目标无名；wrapper 可保留|
|`0x00449990`|`CCBUIPanel::HideAll(void)`|可保留名|tail jmp 0x43DE40=UIListBox::HideAll，目标已有身份；wrapper 的 override 名有效|
|`0x00452540`|`NavFaceLayer::GetVertexNum(void)`|不可补名|tail jmp 0x452550（dword_56B1B8→0xDC25BC），目标无名|
|`0x00532a20`|`Actor::_todo_00532A20(void)`|不可补名|tail jmp 0x532A30（2*0x5708AC 写 0x17B02E8），目标无名|

- 5 条都是 5 字节 `jmp <target>` 的尾调 thunk（目标均为 `va+0x10`），不是缺失函数。
- 只有 `0x00449990` 的目标 `0x43DE40=UIListBox::HideAll` 已有身份；其余 4 个目标没有可辨识语义/反编译，不能为了“补名”造名字。

## §3 落地结论与责任线（B 裁决后）

1. 本卡注解落地仍为 **0**：14 条都不是“我们名字错”。
2. 判据修正已落 `pipeline/compare_pal3.py:764-777`：在 `class_agree_bucket` 前排除
   - `tgt is None`；
   - `tgt == 0` / `sym_name == '__except_list'`（SEH FS:0 链）；
   - `sym_name.startswith('_?g_rdata_')` 且目标不在 `.text` 范围（函数内部静态数据）。
   排除项计 `rsite_ok_except_or_data` 并保留样本（`rsite_ok_except_or_data_samples`），不改二进制、不改注解。
3. 尾跳 5 条保持现状；`0x449990` 的 target 可另卡标 `UIListBox::HideAll`。

### §3.1 双报（同一棵树）

| 判据 | `rsite_class_mismatch` | `rsite_ok_except_or_data` | `match_L1` | rsite_total |
|---|---:|---:|---:|---:|
| 旧（HEAD `pipeline/compare_pal3.py`） | 14 | — | 321 | 18778 |
| 新（本卡补丁） | 0 | 14 | 321 | 18778 |

复跑：`MATCH_SCOPED=513old2`（HEAD 副本）与 `MATCH_SCOPED=513new2`（本卡补丁），O2 flags 同上。差值 14→0 全部来自以下被排除目标（逐条）：

- `__except_list` / tgt=0（12 条）：`0x51BC00+9/17/71`、`0x4B7CE0+9/17/71`、`0x450790+9/17/74`、`0x43DD10+9/17/71`；
- 函数内部静态数据（2 条）：`0x56AC6C`、`0x56AD3C`，符号 `_?g_rdata_...@?1??Reset@Comp_Donate...`。

排除后 `check` 仍为 `0 new errors + 17 frozen(advisory), 44 warnings — PASS`；`structs/*.json` 本卡零改动。

## §4 只读证据

本卡未改任何注解/导出产物；`git status --porcelain data/annotations` 仅 `ARC_RoleAtt.json` 为 #510 外部改动。本卡新增改动为 `pipeline/compare_pal3.py` 判据补丁与本文档。`binary_size`/offset 本卡零变化。
