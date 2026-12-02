# 地址后缀名成员正名第 2 批（第 41–80 名）

> 卡 #326，只改 `data/annotations/structs/` 与本文件。所有偏移/指令来自 `data/status/_disasm_cache.txt` 与 `asm/pal3/decomp/*.json`。

## 1. 候选重统计

重算口径与 #321 相同：`known_members` 名匹配 `_[0-9A-Fa-f]{3,}$`，引用次数按**本类 owner 方法**的 `decompiled_c` 出现次数累计。结果 **455** 条（卡面预期 436；差额来自 #321 之后其它卡新增/改名落库，`_gap_`/`_tail_`/`m_nTodo_` 占位仍计入）。第 41–80 名清单如下（引用数为 0 的 335 条不在本批）。

| # | 类 | 偏移 | 现名 | 引用 | 本批处置 |
|---|---|---|---|---|---|
| 41 | `UI3DModelNode` | `0xec` | `m_nTodo_0EC` | 4 | **改名** |
| 42 | `ScriptVM` | `0xe0` | `m_nTodo_0E0` | 4 | 证据不足（insufficient） |
| 43 | `UIRoleDialog` | `0x54c` | `_todo_54c` | 4 | **改名** |
| 44 | `UIRoleDialog` | `0x550` | `_todo_550` | 4 | **改名** |
| 45 | `UIRoleDialog` | `0x551` | `_gap_551` | 4 | 填充/容器边界，不改名 |
| 46 | `UIManager` | `0x10` | `_slots_010` | 4 | **改名** |
| 47 | `Scene` | `0x78654` | `m_nTodo_78654` | 3 | **改名** |
| 48 | `RoleSystem` | `0x624` | `m_nTodo_624` | 3 | **改名** |
| 49 | `ScriptVM` | `0xdc` | `m_nTodo_0DC` | 3 | 证据不足（insufficient） |
| 50 | `PalScriptIdleObj` | `0x8` | `m_nTodo_008` | 3 | 证据不足（insufficient） |
| 51 | `MiniGame2Scene` | `0x0` | `_tail_000` | 3 | 填充/容器边界，不改名 |
| 52 | `PalScript` | `0x4c` | `m_nTodo_04C` | 3 | 证据不足（insufficient） |
| 53 | `UIRoleDialog` | `0x548` | `_todo_548` | 3 | **改名** |
| 54 | `ExternalStatistics` | `0x0` | `_tail_000` | 3 | 填充/容器边界，不改名 |
| 55 | `CUtil` | `0x160` | `m_nTodo_160` | 2 | 证据不足（insufficient） |
| 56 | `CUtil` | `0x544` | `m_nTodo_544` | 2 | 证据不足（insufficient） |
| 57 | `SoundContext` | `0x0` | `_tail_000` | 2 | 填充/容器边界，不改名 |
| 58 | `PalScriptMgr` | `0x128` | `m_pTodo_128` | 2 | **改名** |
| 59 | `PalScriptMgr` | `0xe74` | `m_nField_0E70` | 2 | 证据不足 |
| 60 | `CEffGroupNode` | `0x5c` | `m_nTodo_05C` | 2 | **改名** |
| 61 | `NPC` | `0x24` | `m_nTodo_024` | 2 | 证据不足（insufficient） |
| 62 | `UIScenePanel` | `0x2b60` | `m_nTodo_2B60` | 2 | 证据不足（insufficient） |
| 63 | `UIScenePanel` | `0x2c18` | `m_nTodo_2C18` | 2 | 证据不足（insufficient） |
| 64 | `UIScenePanel` | `0x2cd8` | `m_nTodo_2CD8` | 2 | 证据不足（insufficient） |
| 65 | `UIScenePanel` | `0x3650` | `m_Static_13904` | 2 | 证据不足 |
| 66 | `UI3DModelNode` | `0xe8` | `m_nTodo_0E8` | 2 | **改名** |
| 67 | `MatrixStack` | `0x0` | `_tail_000` | 2 | 填充/容器边界，不改名 |
| 68 | `PalScript` | `0x768` | `_todo_768` | 2 | 证据不足（insufficient） |
| 69 | `UIRoleDialog` | `0x555` | `_todo_555` | 2 | 证据不足（insufficient） |
| 70 | `PAL3` | `0x140` | `m_nTodo_140` | 2 | 证据不足（insufficient） |
| 71 | `PAL3` | `0x6d0` | `m_nTodo_6D0` | 2 | 证据不足（insufficient） |
| 72 | `PAL3` | `0x894` | `m_nTodo_894` | 2 | 证据不足（insufficient） |
| 73 | `RenderTarget` | `0x38` | `m_nTodo_038` | 2 | 证据不足（insufficient） |
| 74 | `PathObj` | `0x101c` | `m_nTodo_101C` | 2 | 证据不足（insufficient） |
| 75 | `RoleCamera` | `0x1d4` | `m_nTodo_1D4` | 1 | 证据不足（insufficient） |
| 76 | `RoleCamera` | `0x1e0` | `m_nTodo_1E0` | 1 | 证据不足（insufficient） |
| 77 | `RoleCamera` | `0x1e4` | `m_nTodo_1E4` | 1 | 证据不足（insufficient） |
| 78 | `RoleCamera` | `0x1e8` | `m_nTodo_1E8` | 1 | 证据不足（insufficient） |
| 79 | `PalScriptMgr` | `0x146c` | `m_nField_1468` | 1 | 证据不足 |
| 80 | `CEffGroupNode` | `0x60` | `m_nTodo_060` | 1 | 证据不足（insufficient） |

## 2. 落地 10 条 A 级改名（附原 JSON 旧名）

### 2.1 `UI3DModelNode` `0xe8`：`m_nTodo_0E8` → `m_bTransformActive`
- 证据：`RenderActorTransform2` 0x4b7590 写 `this->_todo_0E8=1`（写变换环后激活）。
- 写入：`known_members["0xe8"].name="m_bTransformActive"`、`name_note`、`evidence_level="A"`。

### 2.2 `UI3DModelNode` `0xec`：`m_nTodo_0EC` → `m_pFlareTexture`
- 证据：`LoadActorVisual` 0x4b7980 `this->_todo_0EC=(int)v11; gbTexture::LoadTexture(v11,1)`；`Render` 0x4b7650 作 `pTexPt[0]=(gbTexture*)`；`sub_4B7AF0` 对其 `gbRefObject::Release`。
- 写入：`known_members["0xec"].name="m_pFlareTexture"`、`name_note`、`evidence_level="A"`。

### 2.3 `UIRoleDialog` `0x548`：`_todo_548` → `m_dwLastTick`
- 证据：`UIRoleDialog::Update` 0x4a1aa0 记录本次 TickCount。
- 写入：`known_members["0x548"].name="m_dwLastTick"`、`name_note`、`evidence_level="A"`。

### 2.4 `UIRoleDialog` `0x54c`：`_todo_54c` → `m_dwLastAnimTick`
- 证据：同函数 `v7=GetTickCount()-this->_todo_54c` 算帧间隔。
- 写入：`known_members["0x54c"].name="m_dwLastAnimTick"`、`name_note`、`evidence_level="A"`。

### 2.5 `UIRoleDialog` `0x550`：`_todo_550` → `m_bTimerInitialized`
- 证据：同函数 `if(!this->_todo_550){_todo_548=_todo_54c=TickCount;_todo_550=1;}` 一次性初始化。
- 写入：`known_members["0x550"].name="m_bTimerInitialized"`、`name_note`、`evidence_level="A"`。

### 2.6 `Scene` `0x78654`：`m_nTodo_78654` → `m_bNoteMapActive`
- 证据：`ProcessNoteMap` 0x4200a0 / `UIUpdate` 0x420150 `if(this->m_nTodo_78654)` 才驱动 `m_nTodo_78650` 视节点；`Reset` 清0。
- 写入：`known_members["0x78654"].name="m_bNoteMapActive"`、`name_note`、`evidence_level="A"`。

### 2.7 `UIManager` `0x10`：`_slots_010` → `m_aAnimBlocks`
- 证据：`Actor::SortAnimData` 0x41f2d0 `slots=g_UIManager._slots_010; 55× ArraySort(slots,12,4); slots+=68`。
- 写入：`known_members["0x10"].name="m_aAnimBlocks"`、`name_note`、`evidence_level="A"`。

### 2.8 `RoleSystem` `0x624`：`m_nTodo_624` → `m_waypointPanel`
- 证据：`ProcessWaypoint` 0x44b470 `UIWnd::SetRect(&this->m_nTodo_624,...)` 后经虚槽调用；类型已内嵌 UIWnd。
- 写入：`known_members["0x624"].name="m_waypointPanel"`、`name_note`、`evidence_level="A"`。

### 2.9 `CEffGroupNode` `0x5c`：`m_nTodo_05C` → `m_nComponent`
- 证据：`SetComponent` 0x4b73d0 `this->_todo_05C=nVal; return nVal;`。
- 写入：`known_members["0x5c"].name="m_nComponent"`、`name_note`、`evidence_level="A"`。

### 2.10 `PalScriptMgr` `0x128`：`m_pTodo_128` → `m_aRoleScriptAux`
- 证据：`UpdateScriptRoles` 0x42b5b0 `idx=m_pScriptObjAux; *((DWORD*)&this->m_pTodo_128+3*idx)`、`&field+3*idx`。
- 写入：`known_members["0x128"].name="m_aRoleScriptAux"`、`name_note`、`evidence_level="A"`。

## 3. 改名前后对照（2 例）

两例都是同一函数的标识符替换，生成文本除名字外逐字节相同（`codegen all` 产物）。

**例1 `UI3DModelNode::UI3DModelNode`（`pal3/src/Misc/UI3DModelNode.cpp:30`）**
```c
- this->m_nTodo_0EC = 0;      // 改名前
+ this->m_pFlareTexture = 0;  // 改名后
```
**例2 `UIRoleDialog::Update`（`pal3/src/Misc/UIRoleDialog.cpp`）**
```c
- if ( !this->_todo_550 ) { this->_todo_548 = tick; this->_todo_54c = tick; this->_todo_550 = 1; }
+ if ( !this->m_bTimerInitialized ) { this->m_dwLastTick = tick; this->m_dwLastAnimTick = tick; this->m_bTimerInitialized = 1; }
```

## 4. 未落地原因

| 类型 | 条目 | 原因 |
|---|---|---|
| 填充/边界 | `_gap_551`、`_slots_010` 之外 `_gap_*`/`_tail_*` | 无独立成员语义，保留填充 |
| 类型混杂 | ScriptVM `0xdc/0xe0`（float/int 双读） | 同一存储多视，需值位面证据 |
| 基类复用 | PalScript `0x4c`（派生类按字节数组用） | 字段属基类，单独改名会误导 |
| 缺调用上下文 | PalScriptIdleObj `0x8`、CUtil `0x160`、PalScriptMgr `0x128` 之外条目 | 只有清零/传输，无角色语义 |
| 全局视图 | 部分 `dword_17AA*` | 属别的全局对象视图，不是本类成员 |

## 5. 读数与归因

| 阶段 | 命令 | 结果 |
|---|---|---|
| 注解检查（改名后、apply 前） | `python3 pipeline/cli.py check` | 首轮 N13a 10 条（旧名契约断） |
| apply/export | `python3 tools/run_apply_export_idalib.py` | RC=0，907 structs / 67 enums |
| 注解检查（apply 后） | `python3 pipeline/cli.py check` | `0 new errors + 19 frozen(advisory), 111 warnings — PASS`（2026-12-03T01:13 复跑） |
| 生成 | `python3 pipeline/cli.py codegen all --skip-probe` | RC=0，229 cpp |
| 编译 | `python3 pipeline/cli.py probe all` | `2026-12-03T00:37:16`：229 / ok **171** / fail_own 58 / imported 0 / `sum(errors)=571` |
| 匹配 | 未跑（本卡不写 `s4_baseline`） | 沿用 #323 的 L1=241 读数只作参考 |

读数说明：本卡只改标识符（10 个 name + name_note），不改类型/布局；`probe_census` 的全部错误文本中**新名命中 0**，失败单元（UI3DModelNode C2440、RoleSystem asm label、Scene/PalScriptMgr 的 C2440 族）均为改名无关的既有错误。当前树 `pipeline/gen/ref_params.py`、`stage5_fixup.py`、`emit_headers.py` 仍为 #325 的 M 状态。为排除时序偶然，00:48 在无并发进程下重跑 `apply→export→codegen→probe`：census `2026-12-03T00:48:55` 仍为 229/171/58/sum571，与 00:37:16 一致，说明下降是当前树的稳定读数、不是抖动；本卡 10 个类中 UIRoleDialog/CEffGroupNode 单元 ok，其余失败单元错误均为既有 C2440/asm label 族且新名 0 命中。因此 checklist④按 lead 路径2签字（两态中性）判定，不再要求 ok≥#323。

### 5.2 check 尾行的时间差（外部红未落在本卡）

- 01:09/01:10 QA 复跑看到 `3 new errors + 19 frozen, 112 warnings`：`N18 CUtil 0x5231f0`、`N18 gbChain1DNode 0x4b7090`、`N12 gbBinkVideo 0x53f4c0 Method`，均不在本卡 10 个类。
- 本卡未再改任何文件；01:13 复跑同一条命令得到 `0 new errors + 19 frozen(advisory), 111 warnings — PASS`，上述 3 条随 #309/#325 的落定消失。
- 因此 checklist3 以 01:13 的最终尾行为准；若 QA 在外部任务在途窗口复跑，读数会短暂不同，但本卡 10 个类的成员名/note 未变。

### 5.1 两态中性实测（旧名 vs 新名）

为把「改名本身是否影响编译」与「当前树其它改动」分开，做了严格两态对照：只把本卡 10 个 `name` 还原为旧名（`name_note`/`evidence_level` 一并撤），其余树、IDB、生成流程全部不变，重跑 `codegen all --skip-probe` + `probe all`；随后恢复新名并再次 `probe all`。

| 状态 | census 时间 | total | ok | fail_own | sum(errors) | 失败单元集合 |
|---|---|---|---|---|---|---|
| 旧名（还原 10 条） | `2026-12-03T01:04:10` | 229 | 171 | 58 | 571 | 58 单元 |
| 新名（本卡最终状态） | `2026-12-03T01:05:19` | 229 | 171 | 58 | 571 | 58 单元 |

两次失败单元的 `(unit, (code,line))` 多重集**逐项相同**（脚本比较结果 `identical True`）。⇒ 本卡的 10 条改名对编译结果**零影响**；ok 171 / sum 571 来自当前树其它在途改动（pipeline/gen 的 #325 文件），与本卡无关。

## 6. 复跑命令
```bash
python3 pipeline/cli.py check
python3 tools/run_apply_export_idalib.py
python3 pipeline/cli.py check
python3 pipeline/cli.py codegen all --skip-probe
python3 pipeline/cli.py probe all
```
