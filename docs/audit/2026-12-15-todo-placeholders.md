# `todo_` 占位名普查（#780，只读）

- 生成时间：2026-12-15T07:30:00+08:00；只读，未改 annotations/IDB/decomp。

## §0 结论

当前树实测 **decomp 只有 2 个 `todo_` 文件名**，`function_identity.json` 的 `todo_` 行数为 **0**；annotations 的 raw 文本有 408 行/192 个唯一 token，但其中绝大部分是历史 source/name_note/archive 引用，真正活跃的占位**名字段** 30 个。按“活名字”口径，人口为 **32**：2 个 decomp 函数占位 + 30 个 annotation 成员占位。

分类：**rename_now 2 / keep_placeholder 30 / delete 0**。2 个可立即正名：`_todo_004BA230 → Actor::CheckState`、`_todo_004C5B50 → FindByKey`（类归属待定，不写前缀）；annotation `Actor.methods` 已给出这两个名字，decomp/identity 未同步。其余 30 个 annotation 字段没有语义证据，只能按命名铁律标“待证据，禁新增”，不能编名。卡面“decomp 里成片出现”与当前树不符；本卡按当前树实况报告，不按旧叙事补数。

## §1 人口三条命令（原样）

```text
$ ls asm/pal3/decomp | grep -c '^todo_'
2
$ grep -c 'todo_' asm/pal3/function_identity.json
0
$ grep -rc 'todo_' data/annotations/ | sort -t: -k2 -nr | head
data/annotations/CHANGE_LOG.md:167
data/annotations/structs/Actor.json:32
```

以上 top 只是 raw 命中文件；全量 raw 408 行/59 文件，唯一 token 192；排除 archive 后唯一 97，真正的活跃名字段 30。

命名形：`todo_004C5B50_004c5b50` = `todo_<下一函数 VA>_<本体 VA>`；`下一函数` 是导出器排序中的后继函数，`本体` 是函数自身。出现这种文件名说明 **IDB 里该函数没有名字**（decomp 导出器只能用相邻函数 VA 造占位）。

快照：07:23 提交时 `^todo_` 文件名=2；07:27 QA 复核时=0；07:28:23 当前=2；`asm/pal3/decomp` 目录 mtime=2026-12-15 07:27:49。并发 codegen 会重写目录，故 §3 的首 16B/调用点均按 PE/capstone 直读，不依赖 decomp 文件是否还在。

## §2 三分类与判据

| 分类 | 条数 | 判据 |
|---|---|---|
| rename_now | 2 | annotation 已有合法语义名+函数体/调用点证据，可同步到 decomp/functions |
| keep_placeholder | 30 | 只有布局/偏移/raw 写点，无类/字段语义；命名铁律禁未证据命名，标“待证据，禁新增” |
| delete | 0 | 2 个 decomp 均有非空体、无 thunk/重复；30 个成员是布局占位，不能删 |

口径：本卡只算**函数名/字段名**。另有 4 个 vtable 槽名（`Actor._retired_vtables_20261122` slot `_todo_8410`、CEffGrid/CEffMeteor/CEffShock 的 `_todo_4CB350/4CDA00/4D4DF0`）不计入 32 人口，vtable 槽名另卡处理；若并入则人口为 36。

## §3 decomp 2 条（rename_now；首16B/调用点=PE 直读）

| 当前名 | VA | size | 首16B | direct callers | 提案 | 依据 |
|---|---|---|---|---|---|---|
| `_todo_004C5B50` | 0x004c5b50 | 57 | `8b 91 14 01 00 00 56 57 85 d2 74 1f 33 c0 85 d2` | 1 | `FindByKey` | annotation Actor.methods[0x004c5b50].name=FindByKey (IDA语义分析 2026-11-01); body bool loop over [this+0x114] count and [this+0x118] pointer array compares *(ptr+8)==nKey; caller call 0x4C5B50@0x4C5949; source_note 明言类归属存疑(Actor/CEffectSystem), 故只提议函数名，不写 Actor:: 前缀 |
| `_todo_004BA230` | 0x004ba230 | 57 | `8b 91 50 90 00 00 d9 82 9c 00 00 00 d8 a2 a0 00` | 1 | `Actor::CheckState` | annotation Actor.methods[0x004ba230].name=CheckState (IDA语义分析 2026-11-01); body reads m_fTransitionPos/writes m_nRoleState0/compares m_nCachedA; caller call 0x4BA230@0x4BA168 |

## §4 annotation 30 个占位字段（keep_placeholder）

| 类 | offset | 当前名 | 证据等级 | 为什么保留 / 缺口 |
|---|---|---|---|---|
| PalScriptSlotStateOverlay | 0x35c | `_todo_4e8` | unverified | [annotation 去 inline 化 2026-10-17] 布局从 _inline_ 合成型搬移（ida_structs _inline_PalScript_m_RoleSlotArray::$C73B size=864）；位面/嵌入复用语义见名 |
| ARC_RoleAtt | 0x6 | `_todo_006` | unverified | binary:Create@0x4A16C0 写集不含 0x06..0x48 ⇒ 未访问区（原 Remark[512]@6 起点无证据支撑此长度 ✗） |
| ARC_RoleAtt | 0x74 | `_todo_074` | unverified | binary:0x74..0x130 无访问区（Create 写集间隔） |
| tagFormationSceneState | 0x35c | `_todo_4e8` | unverified | 无 source |
| tagStageRoleData | 0x6c | `_todo_06C` | unverified | cluster: tagStageRoleData \| 伪语义命名批5 2026-10-16（verifier·零证据机械改·CLAUDE.md 禁伪语义命名合规底线）：原名 m_nTodo_06C（地址后缀伪语义禁族）⇒ _todo_ 形（诚实占位） |
| tagStageRoleData | 0x74 | `_todo_074` | unverified | cluster: tagStageRoleData \| 伪语义命名批5 2026-10-16（verifier·零证据机械改·CLAUDE.md 禁伪语义命名合规底线）：原名 m_nTodo_074（地址后缀伪语义禁族）⇒ _todo_ 形（诚实占位） |
| PalScript | 0x728 | `_todo_730` | unverified | binary: fstp flt_C11098 in Array::_nearby_411780 — float store |
| PalScript | 0x764 | `_todo_764` | unverified | binary: mov dword_C110CC in Role_Role ctor |
| UIRoleDialog | 0x50 | `_todo_050` | unverified | binary:ctor 0x4A12F0 无此区构造，0x50..0x70 未建模区（PalScriptWaitObj 之后、UITextArea 之前） |
| tagRoleSystemData | 0x64 | `_todo_064` | unverified | cluster: tagRoleSystemData \| 伪语义命名批5 2026-10-16（verifier·零证据机械改·CLAUDE.md 禁伪语义命名合规底线）：原名 m_nTodo_064（地址后缀伪语义禁族）⇒ _todo_ 形（诚实占位） |
| tagRoleSystemData | 0x104 | `_todo_104` | unverified | cluster: tagRoleSystemData \| [伪语义批 2 overlap 标注 2026-10-16] 名字保持+overlap 标注（新经验，优先于 union 包裹）：参数区与型字段交插（P/T 交错族=共享 effect 参数布局）⇒ 散名保真、零表达式改动；访问证据=全图 disp 谱 本偏移命中 ✓ \| 伪语义命名批5 2026-10-16（verifier·零证据机械改·CLAUDE.md 禁伪语义命名合 |
| tagRoleSystemData | 0x118 | `_todo_118` | unverified | cluster: tagRoleSystemData \| 伪语义命名批5 2026-10-16（verifier·零证据机械改·CLAUDE.md 禁伪语义命名合规底线）：原名 m_nTodo_118（地址后缀伪语义禁族）⇒ _todo_ 形（诚实占位） |
| tagRoleSystemData | 0x154 | `_todo_154` | unverified | cluster: tagRoleSystemData \| [伪语义批 2 overlap 标注 2026-10-16] 名字保持+overlap 标注（新经验，优先于 union 包裹）：参数区与型字段交插（P/T 交错族=共享 effect 参数布局）⇒ 散名保真、零表达式改动；访问证据=全图 disp 谱 本偏移命中 ✓ \| 伪语义命名批5 2026-10-16（verifier·零证据机械改·CLAUDE.md 禁伪语义命名合 |
| tagRoleSystemData | 0x168 | `_todo_168` | unverified | cluster: tagRoleSystemData \| 伪语义命名批5 2026-10-16（verifier·零证据机械改·CLAUDE.md 禁伪语义命名合规底线）：原名 m_nTodo_168（地址后缀伪语义禁族）⇒ _todo_ 形（诚实占位） |
| tagRoleSystemData | 0x17c | `_todo_17C` | unverified | cluster: tagRoleSystemData \| [伪语义批 2 overlap 标注 2026-10-16] 名字保持+overlap 标注（新经验，优先于 union 包裹）：参数区与型字段交插（P/T 交错族=共享 effect 参数布局）⇒ 散名保真、零表达式改动；访问证据=全图 disp 谱 本偏移命中 ✓ \| 伪语义命名批5 2026-10-16（verifier·零证据机械改·CLAUDE.md 禁伪语义命名合 |
| tagRoleSystemData | 0x190 | `_todo_190` | unverified | cluster: tagRoleSystemData \| 伪语义命名批5 2026-10-16（verifier·零证据机械改·CLAUDE.md 禁伪语义命名合规底线）：原名 m_nTodo_190（地址后缀伪语义禁族）⇒ _todo_ 形（诚实占位） |
| tagRoleActionState | 0x1 | `_todo_18D` | unverified | 无 source |
| tagRoleActionState | 0x24 | `_todo_1B0` | unverified | 无 source |
| tagRoleActionState | 0x4c | `_todo_1B8` | unverified | 无 source |
| tagRoleActionState | 0x54 | `_todo_01E0` | unverified | 无 source |
| tagRoleActionState | 0x58 | `_todo_1C4` | unverified | 无 source |
| tagRoleActionState | 0x5c | `_todo_1C8` | unverified | 无 source |
| tagRoleActionState | 0x60 | `_todo_1CC` | unverified | 无 source |
| tagRoleActionState | 0x64 | `_todo_1D0` | unverified | 无 source |
| tagRoleActionState | 0x68 | `_todo_1F4` | unverified | 无 source |
| tagRoleActionState | 0x6c | `_todo_1F8` | unverified | 无 source |
| tagRoleActionState | 0x70 | `_todo_1FC` | unverified | 无 source |
| tagRoleActionState | 0x2dc | `_todo_468` | unverified | 无 source |
| tagRoleActionState | 0x374 | `_todo_500` | unverified | 无 source |
| tagRoleActionState | 0x37c | `_todo_508` | unverified | 无 source |

## §5 前 20 条 rename_now 提案

实际 `rename_now` 只有 **2 条**，不足 20；不填充。

| # | 当前名 | 提案 | 动作/影响面 |
|---|---|---|---|
| 1 | `_todo_004C5B50` | `FindByKey` | 重命名 `asm/pal3/decomp/todo_*.json` 的 filename/name 与 `data/annotations/functions.json` 的 name；本卡不写类前缀，归属另证 |
| 2 | `_todo_004BA230` | `Actor::CheckState` | 重命名 `asm/pal3/decomp/todo_*.json` 的 filename/name 与 `data/annotations/functions.json` 的 name；本卡不写类前缀，归属另证 |

## §6 影响面与执行顺序

1. 先改 `data/annotations/functions.json` 的两个 `name`（`_todo_004BA230→CheckState`、`_todo_004C5B50→FindByKey`），补 source 指向 `Actor.json` 的 `name_source`。
2. 再改 decomp 文件名/JSON `name`：`todo_004BA230_004ba230.json → Actor_CheckState_004ba230.json`；`todo_004C5B50_004c5b50.json → FindByKey_004c5b50.json`（归属待定，不加 Actor_）。
3. `function_identity.json` 无 todo 行，无需改；`ida_structs`/`vtable` 无这两个名字，无需改。
4. 30 个 annotation 字段 **本卡不落**：每条须补类/字段语义或调用点证据后才可正名；当前保留 `_todo_` 是技术债，不是新增占位。

文件规模：doc 105 行；JSON 521 行（`rows` 32 条，其余为元数据）。

## §7 复跑

```bash
python3 - <<'PY'
# 读取 data/status/todo_placeholder_triage.json；见 /tmp/gen780.py
PY
```
