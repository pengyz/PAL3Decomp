# 批次3 只读试跑：apply_batch --dry-run + check_conflicts 预检（13 条 M 档）

> 卡 #160，零落地。产物：本文件 + `data/status/naming_batch3_dryrun_20261201.json`。

## §0 结论

1. **两个工具都跑起来了，但都不能直接吃 #152 取证包**：
   - `apply_batch.py --dry-run <#152 packet>` → RC=2：`第 1 条缺字段: name, source, name_note；已派生 type<-inferred_type；candidate_name 为空，无法派生 name`。
   - `check_conflicts.py all --packet <#152 packet>` → RC=3：`取证包缺 entries/batch_members 字段`。
   - 根因是 schema 差异：#152 用 `packets[]` + `placeholder_name`/`candidate_name=null`；两个工具要 `entries[]`/`batch_members[]` + `name`/`candidate_name`/`type`。
2. 用 /tmp 适配器（13 条 M 档映射成 entries）后：`apply_batch --dry-run` RC=0、13 条 plan、8 个文件 `will-write`、结尾 `[dry-run] 未写入任何文件`；但它会把类型写成 `inferred_type` 的语义串（`float -> "UIListBox（按值内嵌）"`、`int -> "指针（vtable 调用/空判）"`），**不是可编译 C 类型**，只能证明工具链能跑，不能当落地规格。
3. 冲突预检（适配器）：batch 内 0 条；对库 **block=13 / warn=5**。13 条阻断全是「同偏移同名但类型不同（对库）」，直接原因是适配器把语义串当 type 送入；这恰好说明 **13 条现在都没有可用的类型证据**。
4. 三态：可落地 **0** / 缺探针 **13** / 应剔除 **0**（和=13），与 #152 的 N0/M13 一致；K7 是 #152 已剔除条目，本次不在试跑范围。
5. 13 条共同的缺口：①A 级访问点（owner+this 偏移的同址机器码）②可编译 C 类型与宽度（`inferred_type` 是语义描述）③对象来源（构造/分配点）。逐条见 §4。
6. 最省力 3 条（§6）：`UI3DModelNode 0x5c`、`RoleSystem 0x7c`、`UIScenePanel 0x2b60`，都只需在现有 `_disasm_cache.txt` 上一条 grep，不必开管线。

## §1 工具现状（原文）

`python3 tools/naming/apply_batch.py --help`：

```
usage: apply_batch.py [-h]
                      (--dry-run SPEC | --apply SPEC | --rollback BATCH_ID_OR_SHA | --rollback-sha SHA256)
                      [--structs-dir STRUCTS_DIR] [--backup-root BACKUP_ROOT]
```

`python3 tools/naming/check_conflicts.py --help`：

```
usage: check_conflicts.py [-h] --packet PACKET [--structs-dir STRUCTS_DIR]
                          [--batch-name BATCH_NAME]
                          {batch,against-repo,all}
```

#152 取证包：`data/status/naming_batch3_packet_20261201.json`，39,132B，sha256 `9d4510528a4ad851730b78569b21819859b4dd5ba7b2aa915031409e9245ee14`；`packets=20`、`stats{N:0,M:13,K:7}`。

## §2 apply_batch --dry-run

### 2.1 直接跑 #152 包（原样）

```
[error] 第 1 条缺字段: name, source, name_note；已派生 type<-inferred_type；candidate_name 为空，无法派生 name
RC=2
```

### 2.2 /tmp 适配器（13 条 M，name=占位名、type=inferred_type）

```
[plan] RenderTarget 0x2c  ->  data/annotations/structs/RenderTarget.json
  type: 'float' -> 'UIListBox（按值内嵌）'
  source: '...' -> 'dryrun-adapter:#152 M档'
  name_note: None -> '未裁决，仅用于dry-run可行性'
...
[file] data/annotations/structs/RenderTarget.json  before=6fd119205d8c after=9ca8bf11f5b8 (will-write)
[file] data/annotations/structs/RoleStatePanel.json  before=6d60f0cf7739 after=d030ffc67b18 (will-write)
[file] data/annotations/structs/RoleSystem.json  before=c9e05b67a838 after=afd95a23c38d (will-write)
[file] data/annotations/structs/UI3DModelNode.json  before=813a4d53fa4a after=e89b1b5eca7e (will-write)
[file] data/annotations/structs/SkillUI.json  before=e56ce994ff68 after=9dc523b18c31 (will-write)
[file] data/annotations/structs/UITitle.json  before=62cedf55275e after=9580227a7a7c (will-write)
[file] data/annotations/structs/ScriptVM.json  before=4bb6ffe4578a after=651bf03262e3 (will-write)
[file] data/annotations/structs/UIScenePanel.json  before=63ac8d8cc295 after=db5a5fdf3888 (will-write)
[dry-run] 未写入任何文件
RC=0
```

**读法**：plan 条目=13、涉及 8 个注解文件；没有任何一条填上了 `candidate_name`，所以 name 都是占位名→占位名。type 全部来自 `inferred_type` 语义串，`will-write` 只是工具按计划算出的 after sha，**不是可落地补丁**。

## §3 check_conflicts 预检

### 3.1 直接跑 #152 包（原样）

```
[ERROR] 取证包缺 entries/batch_members 字段：data/status/naming_batch3_packet_20261201.json
RC=3
```

### 3.2 适配器 all（batch + 对库）

```
packet=/tmp/batch3_m_entries.json entries=13 structs=/home/peng/workspace/PAL3Decomp/data/annotations/structs
[阻断] 同偏移同名但类型不同（对库） | batch=batch3M cls=RenderTarget offset=0x2c name=m_nTodo_02C ...
[告警] 跨类同名类型不一致（需人工确认） | batch=batch3M cls=RenderTarget offset=0x2c name=m_nTodo_02C 对象=m_nTodo_02C (Camera) ...
...（13 条阻断 + 5 条告警，全文见 JSON `conflicts.adapter_all`）
summary: block=13 warn=5
RC=0
```

**范围**：batch 内 13 条两两同偏移/同名互查（0 条）；对库扫描 `data/annotations/structs` 全量（13 条阻断、5 条告警）。13 条阻断的机制是适配器把 `inferred_type` 语义串当 `type`，与库内现有类型必然不同——**它测的是「类型证据缺失」，不是「真冲突」**。

## §4 13 条逐条三态与缺什么

| # | 类 | 偏移 | 占位名 | fn | 推类型（语义） | 三态 | 缺什么（具体） |
|---|---|---|---|---|---|---|---|
| 41 | RenderTarget | 0x2c | m_nTodo_02C | 4 | UIListBox 值内嵌 | 缺探针 | 对象来源：ctor/Init 里 `new UIListBox(size)` + `mov [reg+0x2c],eax`；类型宽度：按值内嵌需类尺寸 |
| 42 | RoleStatePanel | 0x2afd0 | m_unk_0x2afd0 | 4 | 指针（vtable/空判） | 缺探针 | 对象来源与 pointee 身份（source 已注「290488 与 JDHY 不合，待 Note_Item 仲裁」） |
| 43 | RoleSystem | 0x7c | m_nTodo_7C | 4 | 指针 | 缺探针 | A 级写点 `mov [reg+0x7c],eax`；类型宽度 |
| 44 | UI3DModelNode | 0x5c | m_nTodo_05C | 4 | 1B 标志 | 缺探针 | byte 读写机器码（ctor 清零只是 4B int 写法） |
| 45 | UI3DModelNode | 0xf0 | m_nTodo_0F0 | 4 | 指针 | 缺探针 | 对象来源（ctor 清零 + 使用点已有，缺 new/写点） |
| 46 | RoleStatePanel | 0x174 | m_unk_0x174 | 3 | 未定 | 缺探针 | 类型跨度（1B/4B/数组）与访问宽度 |
| 47 | SkillUI | 0x3abd | m_unk_0x3ABD | 3 | 索引 | 缺探针 | 访问宽度 + 用法（下标来源） |
| 48 | UI3DModelNode | 0xf4 | m_nTodo_0F4 | 3 | 1B 标志 | 缺探针 | 同 0x5c：byte 读写机器码 |
| 49 | UITitle | 0x7c | m_nTodo_07C | 3 | UIPushButton 值内嵌 | 缺探针 | 当前是 UIFrameContainer，需 ctor 写表 0x56ADD0 的归属裁决 + 类型改判证据 |
| 50 | ScriptVM | 0xa8 | m_nTodo_0A8 | 2 | 未定 | 缺探针 | 唯一 1 条 refs 的访问宽度/基址归属 |
| 51 | UIScenePanel | 0x2b60 | m_nTodo_2B60 | 2 | 1B 标志 | 缺探针 | byte 读写机器码（ida_gap 2 refs 已锁定） |
| 52 | UIScenePanel | 0x2b6c | m_nTodo_11116 | 2 | UIPushButton 值内嵌 | 缺探针 | ctor 侧 vptr 写点（`sub_4431D0` 已注）+ 子对象尺寸 |
| 53 | UIScenePanel | 0x2c2c | m_nTodo_11308 | 2 | UIPushButton 值内嵌 | 缺探针 | 同 0x2b6c |

计数：可落地 0 + 缺探针 13 + 应剔除 0 = 13。

## §5 与 #152 的 N0/M13/K7 对账

- 本次只对 **M13** 试跑，结果仍是 13 条全部缺探针，没有一条因工具链而变成可落地。
- `N0` 不变（没有新候选名）；`K7` 不在本次范围（#152 已剔除，理由是证据不足/类型未定/对象来源不明），所以 0+13+0 与 N0/M13 口径一致，差的 7 条就是 K7。
- 与 #134 的 188 上限：本批 0 条可落地，剩余上限仍 188；不因本次试跑产生消耗。

## §6 最省力 3 条（按补证据成本排序）

1. **UI3DModelNode 0x5c（+0xf4 同批）**：`grep -nE "cmp byte ptr \[e[a-z]+\+0x5c\],0|mov byte ptr \[e[a-z]+\+0x5c\]" data/status/_disasm_cache.txt`；读 `asm/pal3/decomp/UI3DModelNode_*.json`。命中 byte 读写即可把 `int` 改为 1B 标志，0xf4 用同一命令换偏移。判据成立后可直接进下一批（宽度从 4→1 需确认布局不变，属类型收窄类改动）。
2. **RoleSystem 0x7c**：`grep -nE "mov \[e[a-z]+\+0x7c\], ?e?ax|lea e[a-z]+, \[e[a-z]+\+0x7c\]" data/status/_disasm_cache.txt`；读 `data/status/_disasm_cache.txt` + `asm/pal3/decomp/RoleSystem_*.json`。source 已给 45 站调用与三槽写，只差一条 this+0x7c 写点；命中即补指针类型与对象来源。
3. **UIScenePanel 0x2b60**：`grep -nE "cmp byte ptr \[e[a-z]+\+0x2b60\],0|mov byte ptr \[e[a-z]+\+0x2b60\]" data/status/_disasm_cache.txt`；读 `data/status/_disasm_cache.txt` + `asm/pal3/decomp/UIScenePanel_*.json`。ida_gap 2 refs 已锁定引用，只差访问宽度；命中即补 1B 标志。

三条都只读现有产物，不需要 apply/export/codegen/probe/match。

## §7 复现命令

```
python3 tools/naming/apply_batch.py --help
python3 tools/naming/check_conflicts.py --help
sha256sum data/status/naming_batch3_packet_20261201.json
python3 tools/naming/apply_batch.py --dry-run data/status/naming_batch3_packet_20261201.json ; echo RC=$?
python3 tools/naming/check_conflicts.py all --packet data/status/naming_batch3_packet_20261201.json --batch-name batch3 ; echo RC=$?
# 适配器（只写 /tmp）
python3 tools/naming/apply_batch.py --dry-run /tmp/batch3_m_entries.json ; echo RC=$?
python3 tools/naming/check_conflicts.py all --packet /tmp/batch3_m_entries.json --batch-name batch3M ; echo RC=$?
git status --porcelain data/annotations/
```

## §8 边界

- **零落地**：未跑 `--apply`；`git status --porcelain data/annotations/` 输出仅他卡遗留——`M ScriptSystemData.json`（#156 已验收）、`M UIButton.json`（#123/#157）、`?? archive/gbBinkVideo_retired_20261125.json`；本卡未写任何注解。
- 未跑 apply/export/codegen/probe/match；未新建/修改 `tools/` 下任何代码。
- 只新增本文件与 `data/status/naming_batch3_dryrun_20261201.json`。
