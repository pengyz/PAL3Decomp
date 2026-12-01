# 命名批次3取证包（第 41–60 名）

> 零落地：只读取证，不改 `data/annotations/`、不跑 apply/export/codegen/probe/match。
> 口径：A 级 = 目标类自有函数、this 基址、`+0xOFF` 同址的机器码指令（或 sizeof/分配点/stride 闭合）；decomp 文本与「字面偏移在其他 owner 命中」都只是 B 级旁证，不升格。

## §0 摘要

| 项 | 值 |
|---|---|
| 批次 | 第 41–60 名（`naming_candidates_20261201.json` members[40:60]） |
| 三档 | **可进 N=0 / 需补探针 M=13 / 剔除 K=7**，N+M+K=20 |
| 与 #134 上限对齐 | 188 上限已落地 0 条（#144 Top5 已整批回退，#151；#147 可进 0），本批可进 0 ⇒ **剩余上限 188** |
| 预检 | `check_conflicts.py all` → **RC=0**，block=0，warn=3（跨类同名类型不一致，占位名 `m_nTodo_*`，非阻断） |
| 结论 | 13 条只有 decomp/字面偏移旁证，给补探针；7 条类语料为零，按 b103 整类无语料桶剔除；无一条 A 级成立，不凑「可进」 |

## §1 判据与字段口径

- **A 级判据**：机器码同时钉住「对象=本类 this」与「偏移=0xOFF」：`mov/lea [reg+0xOFF]` 且函数归属本类；或 `push <本类size>; operator new; 本类::ctor` 分配点；或数组 stride/闭包算式。
- **B 级旁证**（本批 13 条处在此层）：decomp 的 `this->m_nTodo_XX`/`&this->m_nTodo_XX`、其他 owner 的 `[reg+0xOFF]` 字面命中、PDB 同名偏移（PAL3A，仅参考）。
- **字段对齐 #138/#143**：`cls/offset/placeholder_name/candidate_name/candidate_name_status/inferred_type/inferred_width/access_functions[name+VA+file+line]/a_level_check/counterexample_risk/verdict`；另加 `difference_vs_landed`、`difference_vs_top20`、`next_probe`、`missing_reason`。
- **候选名**：本批一律 `null`（`candidate_name_status=未裁决`）——当前证据只能判类型形态，判不出语义名；不造名。

## §2 20 条总表

| # | 类 | 偏移 | 占位名 | 推断类型 | 访问函数数 | 差异/相似点 | 判定 |
|---|---|---|---|---|---|---|---|
| 41 | RenderTarget | 0x2c | m_nTodo_02C | UIListBox（按值内嵌） | 4 | 与前两批无重叠 | 需补探针 |
| 42 | RoleStatePanel | 0x2afd0 | m_unk_0x2afd0 | 指针（vtable 调用/空判） | 4 | 与前两批无重叠 | 需补探针 |
| 43 | RoleSystem | 0x7c | m_nTodo_7C | 指针（vtable 调用/空判） | 4 | 与前两批无重叠 | 需补探针 |
| 44 | UI3DModelNode | 0x5c | m_nTodo_05C | 1B 标志（0/1） | 4 | 同类 0x64 曾改 m_pAdditiveBlend，#144 已回退（#151），不占上限；本条不同偏移 | 需补探针 |
| 45 | UI3DModelNode | 0xf0 | m_nTodo_0F0 | 指针（vtable 调用/空判） | 4 | 同类 0x64 曾改 m_pAdditiveBlend，#144 已回退（#151），不占上限；本条不同偏移 | 需补探针 |
| 46 | RoleStatePanel | 0x174 | m_unk_0x174 | 未定 | 3 | 与前两批无重叠 | 需补探针 |
| 47 | SkillUI | 0x3abd | m_unk_0x3ABD | 索引（下标） | 3 | 与前两批无重叠 | 需补探针 |
| 48 | UI3DModelNode | 0xf4 | m_nTodo_0F4 | 1B 标志（0/1） | 3 | 同类 0x64 曾改 m_pAdditiveBlend，#144 已回退（#151），不占上限；本条不同偏移 | 需补探针 |
| 49 | UITitle | 0x7c | m_nTodo_07C | UIPushButton（按值内嵌） | 3 | 与前两批无重叠 | 需补探针 |
| 50 | ScriptVM | 0xa8 | m_nTodo_0A8 | 未定 | 2 | 与前两批无重叠 | 需补探针 |
| 51 | UIScenePanel | 0x2b60 | m_nTodo_2B60 | 1B 标志（0/1） | 2 | 与前两批无重叠 | 需补探针 |
| 52 | UIScenePanel | 0x2b6c | m_nTodo_11116 | UIPushButton（按值内嵌） | 2 | 与前两批无重叠 | 需补探针 |
| 53 | UIScenePanel | 0x2c2c | m_nTodo_11308 | UIPushButton（按值内嵌） | 2 | 与前两批无重叠 | 需补探针 |
| 54 | CUtil | 0x540 | m_nTodo_540 | 未定 | 0 | 整类无语料（b103） | 剔除 |
| 55 | Camera | 0x28 | m_nTodo_28 | 未定 | 0 | 整类无语料（b103） | 剔除 |
| 56 | Logger | 0x12f8 | m_nTodo_12F8 | 未定 | 0 | 整类无语料（b103） | 剔除 |
| 57 | NPC | 0x30 | m_nTodo_30 | 未定 | 0 | 整类无语料（b103） | 剔除 |
| 58 | PAL3 | 0x864 | m_nTodo_864 | 未定 | 0 | 整类无语料（b103） | 剔除 |
| 59 | PAL3 | 0xf98 | m_nTodo_F98 | 未定 | 0 | 整类无语料（b103） | 剔除 |
| 60 | PalScriptMgr | 0x64 | m_nTodo_060 | 未定 | 0 | 整类无语料（b103） | 剔除 |

## §3 三档统计与上限对齐

- **N=0**：无一条 A 级成立（§4 给共性原因与典型）。
- **M=13**：rank41–53，均有 ≥2 个 decomp 访问函数与明确下一步（§6.1）。
- **K=7**：rank54–60（CUtil/Camera/Logger/NPC/PAL3×2/PalScriptMgr），`access_sites=0`、类在 `asm/pal3/decomp/` 零命中，属 #134 的 b103「整类无语料」桶（103 条）；本批剔除并说明，待整类补语料（§6.2）。
- **上限对齐**：`#134` 的 188 = T1–T3 且 ≥2 函数候选上限；**已落地 0 条**（#144 Top5 已由 #151 验收为整批回退，`UI3DModelNode 0x64` 仍是 `m_nTodo_064/int`），本批 N=0 ⇒ 剩余 **188**；#147 可进 0，落地后如有可进再扣。

## §4 A 级为何全部不成立（共性 + 典型）

共性：候选行的 `sites` 是「字面偏移 + owner 归属」扫描结果，**没有指令→this 绑定**；`lines` 是 decomp 文本。两者都不是「本类函数内 `[reg+0xOFF]`」的机器码证据。

- **内嵌对象/数组（rank41/49/52/53）**：`RenderTarget_InitNPCPanel` 的 `UIFrameContainer::~UIFrameContainer((UIFrameContainer *)&this[275].m_nTodo_02C)`、`UITitle::InitRoles` 的 `UIPushButton::CreateFromTemplate((UIPushButton *)&this->m_nTodo_07C,...)`。类型形态清楚，成员名/数组边界未定。
- **指针+vtable（rank42/43/45）**：`if (m_nTodo_7C) ... (*(...)(*(_DWORD*)m_nTodo_7C+20))(...)`、`m_nTodo_0F0` 的 `+16` 虚调用——只能判 4B 指针，类身份与名字靠 ctor 分配点/vtable 写点。
- **1B 标志（rank46/47/51）**：`this->m_unk_0x174=1/0`、`LOBYTE(this->m_nTodo_2B60)=1`——宽度 1B 可判，语义（哪个状态位）未定。
- **无语料（rank54–60）**：`CUtil/Camera/Logger/NPC/PAL3/PalScriptMgr` 的占位在 `asm/pal3/decomp/` 零命中（`access_sites=0`），连 decomp 旁证都没有。

## §5 check_conflicts 预检（原文）

```
python3 tools/naming/check_conflicts.py all --packet /tmp/pkt152.json --batch-name batch3
```

```
=== conflicts (all) ===
packet=/tmp/pkt152.json entries=20 structs=/home/peng/workspace/PAL3Decomp/data/annotations/structs
[告警] 跨类同名类型不一致（需人工确认） | batch=batch3 cls=RenderTarget offset=0x2c name=m_nTodo_02C 对象=m_nTodo_02C (Camera) (data/annotations/structs/Camera.json)
[告警] 跨类同名类型不一致（需人工确认） | batch=batch3 cls=UI3DModelNode offset=0xf4 name=m_nTodo_0F4 对象=m_nTodo_0F4 (ScriptVM) (data/annotations/structs/ScriptVM.json)
[告警] 跨类同名类型不一致（需人工确认） | batch=batch3 cls=UITitle offset=0x7c name=m_nTodo_07C 对象=m_nTodo_07C (PalScriptMgr) (data/annotations/structs/PalScriptMgr.json)
summary: block=0 warn=3
```

> 预检 entries 用「占位名 + 库内当前类型」构造，目的是验证批内无同址/同名冲突、对库无阻断；候选名一律 null，故不构成命名替换。

## §6 逐条补探针 / 剔除理由

### §6.1 需补探针（M=13）

| # | 类/偏移 | 当前形态 | 下一步探针（要找的机器码/证据） |
|---|---|---|---|
| 41 | RenderTarget 0x2c | UIListBox（按值内嵌） | 在 RenderTarget ctor/Init 中找 `push <该类size>; call operator new; call UIListBox::ctor` 后 `mov [reg+0x2c],eax` 或 `lea reg,[reg+0x2c]`（对象内嵌/数组定界） |
| 42 | RoleStatePanel 0x2afd0 | 指针（vtable 调用/空判） | 在 RoleStatePanel ctor 中找 `mov [reg+0x2afd0], eax`（eax=new 返回值）或 vtable 写点，再用 vtable 地址定类 |
| 43 | RoleSystem 0x7c | 指针（vtable 调用/空判） | 在 RoleSystem ctor 中找 `mov [reg+0x7c], eax`（eax=new 返回值）或 vtable 写点，再用 vtable 地址定类 |
| 44 | UI3DModelNode 0x5c | 1B 标志（0/1） | 在 UI3DModelNode 类内函数找 `cmp byte ptr [reg+0x5c],0` / `mov byte ptr [reg+0x5c],1`（reg 为 this） |
| 45 | UI3DModelNode 0xf0 | 指针（vtable 调用/空判） | 在 UI3DModelNode ctor 中找 `mov [reg+0xf0], eax`（eax=new 返回值）或 vtable 写点，再用 vtable 地址定类 |
| 46 | RoleStatePanel 0x174 | 未定 | 在 RoleStatePanel 类内函数找 `[reg+0x174]`（reg 为 this）机器码；若类无 decomp 语料，用 IDA xref 全库扫该偏移形态 |
| 47 | SkillUI 0x3abd | 索引（下标） | 在 SkillUI 类内函数找 `cmp dword ptr [reg+0x3abd], imm` / `mov eax,[reg+0x3abd]`（reg 为 this），并取 switch 分支常量 |
| 48 | UI3DModelNode 0xf4 | 1B 标志（0/1） | 在 UI3DModelNode 类内函数找 `cmp byte ptr [reg+0xf4],0` / `mov byte ptr [reg+0xf4],1`（reg 为 this） |
| 49 | UITitle 0x7c | UIPushButton（按值内嵌） | 在 UITitle ctor/Init 中找 `push <该类size>; call operator new; call UIPushButton::ctor` 后 `mov [reg+0x7c],eax` 或 `lea reg,[reg+0x7c]`（对象内嵌/数组定界） |
| 50 | ScriptVM 0xa8 | 未定 | 在 ScriptVM 类内函数找 `[reg+0xa8]`（reg 为 this）机器码；若类无 decomp 语料，用 IDA xref 全库扫该偏移形态 |
| 51 | UIScenePanel 0x2b60 | 1B 标志（0/1） | 在 UIScenePanel 类内函数找 `cmp byte ptr [reg+0x2b60],0` / `mov byte ptr [reg+0x2b60],1`（reg 为 this） |
| 52 | UIScenePanel 0x2b6c | UIPushButton（按值内嵌） | 在 UIScenePanel ctor/Init 中找 `push <该类size>; call operator new; call UIPushButton::ctor` 后 `mov [reg+0x2b6c],eax` 或 `lea reg,[reg+0x2b6c]`（对象内嵌/数组定界） |
| 53 | UIScenePanel 0x2c2c | UIPushButton（按值内嵌） | 在 UIScenePanel ctor/Init 中找 `push <该类size>; call operator new; call UIPushButton::ctor` 后 `mov [reg+0x2c2c],eax` 或 `lea reg,[reg+0x2c2c]`（对象内嵌/数组定界） |

### §6.2 剔除（K=7）

| # | 类/偏移 | 理由 |
|---|---|---|
| 54 | CUtil 0x540 | 访问点0、类在 asm/pal3/decomp 零命中（属 #134 b103 整类无语料桶），本批无法给 A/B 级判据 |
| 55 | Camera 0x28 | 访问点0、类在 asm/pal3/decomp 零命中（属 #134 b103 整类无语料桶），本批无法给 A/B 级判据 |
| 56 | Logger 0x12f8 | 访问点0、类在 asm/pal3/decomp 零命中（属 #134 b103 整类无语料桶），本批无法给 A/B 级判据 |
| 57 | NPC 0x30 | 访问点0、类在 asm/pal3/decomp 零命中（属 #134 b103 整类无语料桶），本批无法给 A/B 级判据 |
| 58 | PAL3 0x864 | 访问点0、类在 asm/pal3/decomp 零命中（属 #134 b103 整类无语料桶），本批无法给 A/B 级判据 |
| 59 | PAL3 0xf98 | 访问点0、类在 asm/pal3/decomp 零命中（属 #134 b103 整类无语料桶），本批无法给 A/B 级判据 |
| 60 | PalScriptMgr 0x64 | 访问点0、类在 asm/pal3/decomp 零命中（属 #134 b103 整类无语料桶），本批无法给 A/B 级判据 |

## §7 复现命令

```
python3 - <<'EOF'
import json; c=json.load(open("data/status/naming_candidates_20261201.json"))
print(len(c["members"]), len(c["members"][40:60]))
EOF

python3 tools/naming/check_conflicts.py all --packet /tmp/pkt152.json --batch-name batch3; echo RC=$?
```

## §8 边界

- 只写两个产物：本 doc 与 `data/status/naming_batch3_packet_20261201.json`；`data/annotations/structs` 未改（仅 `M UIButton.json` 属 #123 遗留）。
- 未跑 apply/export/codegen/probe/match；未 commit。
- 与已落地批次：#144 Top5 已整批回退（#151），188 上限内**已落地 0 条**；#105 SaleUI 三条是另一批 B 级落地，不在 188 上限内；#147 可进 0。
