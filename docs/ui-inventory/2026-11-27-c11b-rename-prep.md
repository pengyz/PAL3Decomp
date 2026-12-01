# C11b 正名准备包（EquipUI 数据/标量留白 7 条）

- 卡：#163（只读，写面 `docs/ui-inventory/`）；本卡**不改** `data/annotations/`、不跑管线。
- 条目来源：`docs/ui-inventory/2026-11-27-rename-execution-plan.md:52`（#139 C11b 主表行）与 `:160`（卡定义行）：
  > | 16 | EquipUI | `0x0064`、`0x0171`、`0x026C`、`0x027C`、`0x028C`、`0x2C34C`、`0x2F8B4` | m_unk_0x64 …（共 7） | 保留留白 + note | B/C（留白形） | #107 §3.2：`EquipUI.json:29`、`EquipUI.json:95`、`EquipUI.json:113`…（共 7）；注解 `EquipUI.json` 对应偏移 | 需补证据（见卡） | C11b |
- 宿主类：`EquipUI`（`data/annotations/structs/EquipUI.json`，`binary_size` 266260、`base_size` 72、bases UIListBox、55 员 / 18 方法）。
- 生成器：`docs/ui-inventory/2026-11-27-c11b-rename-prep-gen.py`；断言 19 条，未过即非零退出。

## §0 口径

- **扫描面**：`EquipUI.json` 的 18 个方法条目各自 `proc near…endp`（`0x004a4220 Init` / `sub_498820 构造` / `sub_498C70 ~` / `sub_494040 UpdateSlot` / `sub_494D70 HandleInput` / `sub_49F9B0 SetGroupVisible` / `sub_49FBE0 UpdateDisplay` / `sub_49FA10 InitParticleEffects` / `sub_4A0370 OnMessage` / `sub_49FE00 Render` / `sub_49E840 SetSubTab2` / `sub_49FF90 NavigateSlots` / `sub_4A00B0 Update` / `sub_49FF30 FindNextSlot` / `sub_49FF60 FindPrevSlot` / `sub_494250 ResetProgressList`）；`0x005137ef ControlDealBTWnd` 在 asm 无 `proc near`（外借地址），不参与扫描。
- **命中形**：`[<e??>+<off>h]` 任意基址寄存器；行首 `mov [..],x` 记为写（W），其余记为读（R）。全库同偏移命中**不计本类证据**，只在正文里注明「属别类」。
- **等级**：A＝构造+消费双证；A-＝构造/夹取+多处消费；B+＝单侧多处消费；C＝仅构造清零；`m_unk_<offset>`＝证据不足保留留白。
- **命名铁律**：禁数字后缀、`slot_N`、`sub_XXXXXX`、地址伪名、`_todo_`；同一宿主类内不重名。

## §1 七条六列表

| # | 偏移 | 现长 | 现名 | 写点 asm 原文（函数@行） | 消费点 asm 原文（函数@行） | 证据 |
|---|---|---|---|---|---|---|
| 1 | `0x0064` | 4 B | `m_unk_0x64` | 0 命中（扫描面见 §0） | 0 命中（扫描面见 §0） | C |
| 2 | `0x0171` | 3 B | `m_unk_0x171` | 0 命中（扫描面见 §0） | 0 命中（扫描面见 §0） | C |
| 3 | `0x026C` | 16 B | `m_unk_0x26c` | `EquipUI`@L223670 `mov     [esi+26Ch], bl`<br>`OnMessage`@L235322 `mov     byte ptr [esi+26Ch], 1` | 0 命中（扫描面见 §0） | C |
| 4 | `0x027C` | 16 B | `m_unk_0x27c` | `EquipUI`@L223673 `mov     [esi+27Ch], ebx`<br>`NavigateSlots`@L234422 `mov     [esi+27Ch], eax`<br>`NavigateSlots`@L234424 `mov     dword ptr [esi+27Ch], 0` | `OnMessage`@L234881 `mov     ecx, [esi+27Ch]`<br>`OnMessage`@L235001 `mov     ecx, [esi+27Ch]`<br>`OnMessage`@L235248 `mov     edx, [esi+27Ch]` | A |
| 5 | `0x028C` | 8 B | `m_unk_0x28c` | `OnMessage`@L234788 `mov     [esi+28Ch], dl`<br>`OnMessage`@L234955 `mov     byte ptr [esi+28Ch], 0`<br>`OnMessage`@L234983 `mov     byte ptr [esi+28Ch], 0` | `OnMessage`@L234991 `mov     al, [esi+28Ch]`<br>`OnMessage`@L235303 `mov     al, [esi+28Ch]`<br>`OnMessage`@L235312 `mov     al, [esi+28Ch]` | A |
| 6 | `0x2C34C` | 16 B | `m_unk_0x2c34c` | 0 命中（扫描面见 §0） | 0 命中（扫描面见 §0） | C |
| 7 | `0x2F8B4` | 16 B | `m_unk_0x2f8b4` | 0 命中（扫描面见 §0） | 0 命中（扫描面见 §0） | C |

## §2 逐条判定（拟名 / 保留留白）

| # | 偏移 | 判定 | 等级 | 拟名 | 依据 |
|---|---|---|---|---|---|
| 1 | `0x0064` | 保留留白 | C | `m_unk_0x64`（保留） | 0x60 m_nCurPage(int) 与 0x68 item 路径缓冲(char[232]) 之间的 4B 余量；本类方法体 0 命中，全库同偏移命中均属别类 ⇒ 按对齐/未用余量保留留白。 |
| 2 | `0x0171` | 保留留白 | C | `m_unk_0x171`（保留） | 0x170 _isCreatable(uchar) 与 0x174 _flashSpeed(float) 之间的 3B 对齐 pad（float 需 4B 对齐）；本类方法体 0 命中 ⇒ 保留留白。 |
| 3 | `0x026C` | 保留留白 | C | `m_unk_0x26C`（保留） | ctor 写 [26Ch]=bl(0)、[270h]=bl(0)、[274h]=0、[279h]=bl(0)；OnMessage L235322 写 [26Ch]=1，但类内无读点 ⇒ 只能证「写入的标志位」，语义不足，保留留白。子字段 0x274 有独立证据（见 §2.1），本卡不单独改名。 |
| 4 | `0x027C` | 拆分方案 | A | —（拆分见 §2.1） | 该 16B 内四个 dword 证据强度不同：0x27C 被 NavigateSlots 夹在 0..5、OnMessage 5 处读；0x284 被 OnMessage 15 处当索引读；0x280/0x288 仅 ctor 清 0、无读点 ⇒ 出拆分方案（§2.1），本卡不改 JSON。 |
| 5 | `0x028C` | 保留留白 | A | `m_unk_0x28C`（保留） | ctor 清 [28Dh/28Eh/28Fh] 与 [290h]；OnMessage 写 [28Ch]=0/1/dl 并 3 处读，值非 0 时跳过 sub_49A360/SetGroupVisible 调用 ⇒ 可判「抑制同步的标志」，但只在一处分支成立，语义仍弱，保留留白 + note。 |
| 6 | `0x2C34C` | 保留留白 | C | `m_unk_0x2C34C`（保留） | 0x2C2B4 容器(152B) 结束到 0x2C35C 容器起点之间的 16B 对齐间隙；本类 0 命中、无构造 ⇒ 保留留白。 |
| 7 | `0x2F8B4` | 保留留白 | C | `m_unk_0x2F8B4`（保留） | 0x2F864 tagRECT[5] 之后、0x2F8C4 三按钮数组之前的 16B 尾部余量；本类 0 命中、无构造 ⇒ 保留留白。 |

> 只有 `0x27C` 出拆分方案，其余 6 条一律「证据不足，保留留白形」。拆分子字段里 0x280/0x288 也保留留白——证据只到「ctor 清 0」的字段不硬起名。

### §2.1 `0x27C`（16B）拆分方案

| 偏移 | 长度 | 拟名 | 类型 | 等级 | 依据 |
|---|---:|---|---|---|---|
| `0x27C` | 4 B | `m_nCursorSlot` | `int` | A- | NavigateSlots L234420–234441：读 [27Ch] → 与 5 比较/夹取（`mov dword ptr [esi+27Ch],5` L234437）→ 回写；OnMessage L234881/235001/235248/235391/236011 读作实参、L236090 `cmp [27Ch],1`。⇒ 0..4 的槽位游标。 |
| `0x280` | 4 B | `m_unk_0x280` | `int` | C | 仅 ctor L223674 清 0，本类无读点 ⇒ 保留留白。 |
| `0x284` | 4 B | `m_nPageRecordIndex` | `int` | B+ | OnMessage L234840/234865/234907/235286 等 15 处读 [284h] 后作索引（`imul ecx,131Ch` 记录步长、`sub_40D640` 查表）⇒ 页内记录下标；写点未在本类找到 ⇒ B+。 |
| `0x288` | 4 B | `m_unk_0x288` | `int` | C | 仅 ctor L223676 清 0，无读点 ⇒ 保留留白。 |

- 自检：4+4+4+4=16=原段长；`binary_size` 266260 与后续偏移不变；本卡不改 JSON/类型/布局，拆分执行归落位卡。

### §2.2 `0x26C` / `0x28C` 的子字段形态（只记录，不拟名）

- 注：`EquipUI.json` 里 `0x26C` 现有 `evidence_level: "A"` 是旧标注（落位前遗留），与本卡评估无关；落位卡请以本节等级 C 为准。
- `0x26C`（16B）：`26C` byte 标志（OnMessage L235322 写 1）、`270` byte（ctor 清 0）、`274` int（OnMessage L234992/L235289 写、L235315 读；NavigateSlots L234358 `lea edi,[esi+274h]`；作 `imul 131Ch` 记录下标）、`279` byte（ctor 清 0）。子字段 `0x274` 的语义（当前记录下标）有 A 级证据，但整段仍按留白处理，避免以偏概全。
- `0x28C`（8B）：`28C` byte 抑制标志（写 0/1/dl，读 3 处，非 0 时跳过 `sub_49A360`/`SetGroupVisible`）、`28D/28E/28F` 三个 byte（ctor 清 0）、`290` int（9 处读）。

## §3 影响面与改名风险

| 偏移 | 现名 | docs 文件 | 其它 structs | functions | globals |
|---|---|---:|---:|---:|---:|
| `0x0064` | `m_unk_0x64` | 9 | 2 | 0 | 0 |
| `0x0171` | `m_unk_0x171` | 3 | 1 | 0 | 0 |
| `0x026C` | `m_unk_0x26c` | 5 | 2 | 0 | 0 |
| `0x027C` | `m_unk_0x27c` | 4 | 1 | 0 | 0 |
| `0x028C` | `m_unk_0x28c` | 4 | 1 | 0 | 0 |
| `0x2C34C` | `m_unk_0x2c34c` | 4 | 1 | 0 | 0 |
| `0x2F8B4` | `m_unk_0x2f8b4` | 5 | 1 | 0 | 0 |

- `functions` 与 `globals` 引用全为 0 ⇒ 改名**不动**方法签名与全局，不会触发签名类问题。
- 其它 structs 出现的同名条目是**别类自己的** `m_unk_0x…`（`RoleStatePanel.json` 的 `0x64`、`LineupUI.json` 的 `0x26C` 等），同名字符串不共享语义；改名按宿主类作用域进行，不需要跨类同步。
- N13a（命名漂移）风险：本批 6 条若只补 note 不改名，`check` 的 name_drift 不增；若落位卡按 §2.1 拆 `0x27C`，需在同一次 apply 里同时改成员与 note，避免半改。

## §4 asm 原文回读抽样（≥5 条）

| # | 偏移 | 函数 | 行号 | 该行原文（回读一致） |
|---|---|---|---|---|---|
| 1 | `0x026C` | EquipUI | L223670 | `mov     [esi+26Ch], bl` |
| 2 | `0x026C` | OnMessage | L235322 | `mov     byte ptr [esi+26Ch], 1` |
| 3 | `0x027C` | EquipUI | L223673 | `mov     [esi+27Ch], ebx` |
| 4 | `0x027C` | OnMessage | L234881 | `mov     ecx, [esi+27Ch]` |
| 5 | `0x028C` | OnMessage | L234788 | `mov     [esi+28Ch], dl` |
| 6 | `0x028C` | OnMessage | L234955 | `mov     byte ptr [esi+28Ch], 0` |

## §5 断言表（生成器实算）

| # | 断言 | 结果 |
|---|---|---|
| 1 | #139 C11b 行偏移集合与脚本 OFFS 一致（实测 64,171,26C,27C,28C,2C34C,2F8B4） | PASS |
| 2 | method 条目 18（含 1 条外借地址），实测 18 | PASS |
| 3 | asm 原文抽样 ≥5 条（实测 6） | PASS |
| 4 | C11b 条目数 7 | PASS |
| 5 | 7 条偏移都能在 EquipUI.json 找到成员 | PASS |
| 6 | 7 条现名均为 m_unk_ 留白形 | PASS |
| 7 | 7 条都有类型 | PASS |
| 8 | 本类方法体 0 命中的条目应为 4 条（0x64/0x171/0x2C34C/0x2F8B4），实测 4 | PASS |
| 9 | 有命中的条目 3 条（0x26C/0x27C/0x28C） | PASS |
| 10 | 0x27C 拆分 4 个子字段 | PASS |
| 11 | 0x27C 拆分 4+4+4+4=16 | PASS |
| 12 | 拆分子字段名合规（m_nXxx 或 m_unk_0x） | PASS |
| 13 | 拆分子字段无禁用形态 | PASS |
| 14 | 7 条都有判定（keep/split） | PASS |
| 15 | functions/globals 引用全 0（不改方法签名） | PASS |
| 16 | §4 抽样行回读与 asm 当前内容一致 | PASS |
| 17 | 0x26C 证据等级 = C（只有写点、无消费点） | PASS |
| 18 | 已注明 EquipUI.json 里 0x26C 的旧 evidence_level=A 与本卡评估无关 | PASS |
| 19 | §1 表格数据行数 = 清单条数 7（实测 7） | PASS |

## §6 边界与只读自证

- 本卡只读：写面仅 `docs/ui-inventory/`；未改 `data/annotations/`、未跑管线、未改 `pal3/src` / `asm/pal3`。
- 本卡**不裁决**归属与最终命名：拟名只是候选，采用与否由落位/正名卡决定。
- 行号绑定本次扫描的 asm 版本；若 `original/PAL3.exe.asm` 更新，重跑生成器即可。

