# C11a 正名准备包：MainPropUI 宿主 6 条

生成器：`docs/ui-inventory/2026-11-27-rename-batch-c11a-prep-gen.py`（自写本文件；数字全部现算，断言不过即退出）。
依据：#139（`docs/ui-inventory/2026-11-27-rename-execution-plan.md`）C11a 卡定义 `:159`、主表 `:50`、分组表 `:101`；#51/#[落位 spec]（`docs/specs/2026-11-27-r7-t2-mainpropui-placement.md`）`§2`。

## §0 范围锁定与口径

- 范围＝#139 **C11a** 六条（宿主 `MainPropUI`、类型族「数据/标量区」）：`0x0060`、`0x25B00`、`0x32180`、`0x341D4`、`0x348A0`、`0x35600`。卡面「MainPropUI 6 条」与 #139 表**一致**，无编号差异。
- 对象文件：`data/annotations/structs/MainPropUI.json`（`binary_size` 219984、`base_size` 72、bases `UIListBox@0`、成员 36、方法 18）。
- 证据口径：**本类方法体**＝注解 `methods` 的 18 个地址各自 `proc near…endp` 区间；命中形 `[<reg>+<off>h]`（任意基址寄存器，含索引项由调用点上下文人工判读）；全库命中另列，用来区分「本类无访问」与「全库无访问」。
- 等级：`code`（asm 写/读点直证）/`string`（资产串）/`name`（仅名字层）/`inferred`（推断）；留白形 `m_unk_0x…` 是 #97 R-C 认可的合法占位，不等于违规。

## §1 逐条四列（现名 / 拟定语义名 / 证据指针 / 证据等级）

| # | 偏移 | 现名 | 现类型 | 拟定语义名 | 证据指针（asm 行号原文） | 证据等级 | 判断依据 |
|---|---|---|---|---|---|---|---|
| 1 | `0x0060` | `m_unk_0x60` | `unsigned char[264]` | `m_unk_0x60` | `sub_4971E0` L221412 `mov     dword ptr [esi+60h], 0`<br>`sub_4971E0` L221415 `mov     eax, [esi+60h]`<br>`sub_4971E0` L221433 `mov     eax, [esi+60h]`<br>`sub_4971E0` L221444 `mov     eax, [esi+60h]`<br>…共 21 处<br>全库另有 684 处同偏移命中（几乎全为别类同名偏移，未逐列；判据以本类方法体为准） | code | 仅 `+0x60` 起 4B 是 0..4 槽位下标（`cmp eax,5` 上界 + 以它索引 5 组记录）；`0x64–0x168` 的 260B 无访问证据 ⇒ 整块不改名，拆分方案见 §1.1 |
| 2 | `0x25B00` | `m_unk_0x25B00` | `unsigned char[140]` | `m_unk_0x25B00` | **本类方法体 0 命中、全库 3 命中**（均属别类，按别类登记，不作本类证据）<br>L213414 `mov     [esi+25B00h], edx`<br>L238050 `mov     [esi+25B00h], eax`<br>L262564 `mov     [esi+25B00h], edx` | code | 140B 块：本类仅有块尾 12B（0x25B80–0x25B8C）读写证据；主体 128B 无访问 ⇒ 保留留白并加 note |
| 3 | `0x32180` | `m_unk_0x32180` | `unsigned char[16]` | `m_unk_0x32180` | **本类方法体 0 命中、全库 0 命中**（均属别类，按别类登记，不作本类证据） | none | 16B：全库括号访问 0 次 ⇒ 保留留白 |
| 4 | `0x341D4` | `m_unk_0x341D4` | `unsigned char[16]` | `m_unk_0x341D4` | **本类方法体 0 命中、全库 0 命中**（均属别类，按别类登记，不作本类证据） | none | 16B：全库括号访问 0 次 ⇒ 保留留白 |
| 5 | `0x348A0` | `m_unk_0x348A0` | `unsigned char[84]` | `m_unk_0x348A0` | `sub_4909F0` L212776 `lea     ecx, [esi+348A0h]`<br>`sub_4912D0` L213175 `lea     ecx, [esi+348A0h]`<br>全库另有 2 处（不属本类方法体，按 helper/别类登记）：<br>L220747 `mov     edx, [edi+348A0h]`<br>L220755 `lea     esi, [edi+348A0h]` | code | 84B 控件（ctor `sub_43D830` 写表 `0x56ACFC`），被当横向 Bar 铺设；类名 UI3DCtrl/UIFlexBar 交叉线未裁 ⇒ 保留留白 + note（候选 `m_pFlexBar` 交 #97 K1 同批） |
| 6 | `0x35600` | `m_unk_0x35600` | `unsigned char[16]` | `m_unk_0x35600` | **本类方法体 0 命中、全库 0 命中**（均属别类，按别类登记，不作本类证据） | none | 16B：全库括号访问 0 次 ⇒ 保留留白 |

> 本卡**不直接改任何名字**：六条拟定名全部保留 `m_unk_<offset>`。`0x0060` 虽有 `cmp eax,5` 循环上界这类硬证据，但证据只覆盖**起始 4B**，而注解它是 `unsigned char[264]`（0x60–0x168）——把一个 264B 不透明块整名改成标量下标名会把 260B 未访问区掩盖掉，故只出**拆分方案**（§1.1），类型/布局改动归下一张落位卡；其余 5 条按 #139 验收口径「给不出步长/循环上界/被调参数之一 ⇒ 留白 + note」。

### §1.1 `0x0060` 的拆分方案（只出方案，本卡不改 JSON）

- 现状：`0x60 m_unk_0x60 : unsigned char[264]` 覆盖 `0x60–0x168`（264B）。
- 证据只到起始 4B：`Update sub_4971E0` L221412 `mov dword ptr [esi+60h], 0`、L221415/433/444… 读、L221542 `mov [esi+60h], ecx`、L221543 `cmp eax, 5` 作上界；`OnMessage sub_4974A0` 7 处读写。`0x64–0x168` 的 260B 在本类 18 个方法体内 **0 命中**。
- 建议拆分（下一张落位卡执行，本卡只登记方案）：`m_nSlotLoopIndex : int @0x60`（4B，0..4 槽位下标，`cmp eax,5` 上界）+ `m_unk_0x64 : unsigned char[260]`（0x64–0x168，未访问，待补证）。
- 拆分自检：`4 + 260 = 264` = 原段长；拆分后 `binary_size 219,984` 与后续成员偏移均不变。
- 本卡边界：**不改** `MainPropUI.json`、**不改**类型、**不改**布局；只把方案与证据写进本准备包，供落位卡直接执行。

## §2 影响面（改名会动到哪些文件）

计数口径：**现名精确字符串**（区分大小写）在 `docs/**/*.md`、`data/annotations/structs/*.json`、`data/annotations/functions/*.json`、`data/annotations/globals.json` 的出现次数；另给「同文件同行同时出现 `MainPropUI` 与该偏移」的行数，作为「按偏移被引用」的近似。

| 偏移 | 现名 | docs 命中 | structs 命中 | functions 命中 | globals 命中 | docs 同行(MainPropUI+偏移) | 主要落点 |
|---|---|---|---|---|---|---|---|
| `0x0060` | `m_unk_0x60` | 13 | 1 | 0 | 0 | 2 | `docs/specs/2026-11-27-r7-t1-propui-placement.md`:1, `docs/specs/2026-11-27-r7-t4-equipui-placement.md`:1, `docs/specs/2026-11-27-r7-t2-mainpropui-placement.md`:1, `docs/audit/2026-11-27-mainpropui-placement-third-party.md`:1 |
| `0x25B00` | `m_unk_0x25B00` | 4 | 1 | 0 | 0 | 9 | `docs/specs/2026-11-27-r7-t2-mainpropui-placement.md`:1, `docs/audit/2026-11-27-mainpropui-placement-third-party.md`:1, `docs/ui-inventory/2026-11-27-r7-naming-admission.md`:1, `docs/ui-inventory/2026-11-27-r7-typing-debt-inventory.md`:1 |
| `0x32180` | `m_unk_0x32180` | 3 | 1 | 0 | 0 | 11 | `docs/specs/2026-11-27-r7-t2-mainpropui-placement.md`:1, `docs/audit/2026-11-27-mainpropui-placement-third-party.md`:1, `docs/ui-inventory/2026-11-27-r7-naming-admission.md`:1 |
| `0x341D4` | `m_unk_0x341D4` | 3 | 1 | 0 | 0 | 11 | `docs/specs/2026-11-27-r7-t2-mainpropui-placement.md`:1, `docs/audit/2026-11-27-mainpropui-placement-third-party.md`:1, `docs/ui-inventory/2026-11-27-r7-naming-admission.md`:1 |
| `0x348A0` | `m_unk_0x348A0` | 4 | 1 | 0 | 0 | 12 | `docs/specs/2026-11-27-r7-t2-mainpropui-placement.md`:1, `docs/audit/2026-11-27-mainpropui-placement-third-party.md`:1, `docs/ui-inventory/2026-11-27-r7-naming-admission.md`:1, `docs/ui-inventory/2026-11-27-r7-typing-debt-inventory.md`:1 |
| `0x35600` | `m_unk_0x35600` | 3 | 1 | 0 | 0 | 6 | `docs/specs/2026-11-27-r7-t2-mainpropui-placement.md`:1, `docs/audit/2026-11-27-mainpropui-placement-third-party.md`:1, `docs/ui-inventory/2026-11-27-r7-naming-admission.md`:1 |

说明：`structs` 命中恒为 1 是 **MainPropUI.json 自身**（改名只改这一处，不动别的类）；`functions`/`globals` 全 0 说明这两个文件里没有以这 6 个名字为键或字段字符串的引用。docs 里的引用是历史报告与卡面，**改名后不需要回头改文档**（它们是时点记录），但要在这批卡里注明「文档已过期」。

## §3 零命中条的扫描面（可复跑）

对 `0x32180`/`0x341D4`/`0x35600` 三条，报告不做「疑似 UI」式推断，只给扫描面与判据：

| 偏移 | 本类方法体命中 | 全库括号命中 | 扫描面 | 判据 |
|---|---|---|---|---|
| `0x32180` | 0 | 0 | 18 个方法体（§0 口径）＋全库 `original/PAL3.exe.asm` | 两者皆 0 ⇒ 无任何 this 访问，也无被调函数以 this 传参的迹象 |
| `0x341D4` | 0 | 0 | 18 个方法体（§0 口径）＋全库 `original/PAL3.exe.asm` | 两者皆 0 ⇒ 无任何 this 访问，也无被调函数以 this 传参的迹象 |
| `0x35600` | 0 | 0 | 18 个方法体（§0 口径）＋全库 `original/PAL3.exe.asm` | 两者皆 0 ⇒ 无任何 this 访问，也无被调函数以 this 传参的迹象 |

复跑命令：`grep -c "\[.*32180h\]" original/PAL3.exe.asm`（其余两偏移同法），均为 `0`。

## §4 联动判断（能不能独立改）

| 偏移 | 是否影响方法签名/函数名 | 是否影响其他类同偏移成员 | 结论 |
|---|---|---|---|
| `0x0060` | 否（functions/ 与 globals 引用 0，方法名与字段名无绑定） | 否（改名是类内字段，其他类同偏移各有自己的成员名） | 可独立改 |
| `0x25B00` | 否（functions/ 与 globals 引用 0，方法名与字段名无绑定） | 否（改名是类内字段，其他类同偏移各有自己的成员名） | 可独立改 |
| `0x32180` | 否（functions/ 与 globals 引用 0，方法名与字段名无绑定） | 否（改名是类内字段，其他类同偏移各有自己的成员名） | 可独立改 |
| `0x341D4` | 否（functions/ 与 globals 引用 0，方法名与字段名无绑定） | 否（改名是类内字段，其他类同偏移各有自己的成员名） | 可独立改 |
| `0x348A0` | 否（functions/ 与 globals 引用 0，方法名与字段名无绑定） | 否（改名是类内字段，其他类同偏移各有自己的成员名） | 可独立改 |
| `0x35600` | 否（functions/ 与 globals 引用 0，方法名与字段名无绑定） | 否（改名是类内字段，其他类同偏移各有自己的成员名） | 可独立改 |

补充两条同批约束：①`0x348A0` 的类名（`UI3DCtrl` vs `UIFlexBar`，表 `0x56ACFC`）**不在本卡裁决**，它若被 #97 K1 定谳，本条的留白形与 note 要一起重写；②`0x25B00` 的块尾 12B（`0x25B80–0x25B8C`）已是活字段，若将来决定拆分该块，须同批把 note 与类型一起改（本卡只登记，不拆）。

## §5 命名铁律自检

| 偏移 | 拟定名 | 数字后缀 | `slot_N` | `sub_XXXXXX` | 地址伪名 | `_todo_` | 判定 |
|---|---|---|---|---|---|---|---|
| `0x0060` | `m_unk_0x60` | 否 | 否 | 否 | 否 | 否 | 通过 |
| `0x25B00` | `m_unk_0x25B00` | 否 | 否 | 否 | 否 | 否 | 通过 |
| `0x32180` | `m_unk_0x32180` | 否 | 否 | 否 | 否 | 否 | 通过 |
| `0x341D4` | `m_unk_0x341D4` | 否 | 否 | 否 | 否 | 否 | 通过 |
| `0x348A0` | `m_unk_0x348A0` | 否 | 否 | 否 | 否 | 否 | 通过 |
| `0x35600` | `m_unk_0x35600` | 否 | 否 | 否 | 否 | 否 | 通过 |

`m_unk_0x<offset>` 是 #97 R-C 明列的合法留白形（地址即身份、无伪语义），不算地址伪名；判据上限：只要不以尺寸/序号编码成「像语义」的名字即可。

## §6 执行顺序与回滚

1. **本卡不改任何名字**：六条拟定名全部保留 `m_unk_<offset>`，本准备包只提供「改名/拆分/补 note」的执行依据。
2. **下一张落位卡第一步只拆 `0x0060`**：按 §1.1 拆成 `m_nSlotLoopIndex : int @0x60` + `m_unk_0x64 : unsigned char[260]`，`evidence_level` 升 `B`，`source` 追加证据行（`Update sub_4971E0` L221412/L221542/L221543、`OnMessage sub_4974A0` L221684…）。拆分前先确认 `4+260=264` 与原段长一致、后续成员偏移不变。
3. **第二步给 5 条补 note**（不改名、不改类型）：给 `m_unk_0x25B00` 补「块尾 12B 活字段（0x25B80 ctor 清 / OnMessage 读→写 / `sub_496DD0` 复清）」；给 `m_unk_0x348A0` 补「84B 控件 ctor `sub_43D830`/表 `0x56ACFC`，被 `sub_496190` 当横向 Bar 铺设（`UI\Flex\Bar.tga`、宽 0x140）」。
4. **每步验证**：`apply` → `export` → `check`（期望 0 new）→ 读 `asm/pal3/ida_structs.json` 确认 `MainPropUI.binary_size` 仍 219984、成员仍 36、这 6 条偏移未变；`python pipeline/cli.py loop` 四段 rc 与 L1 不降。
5. **回滚**：`git checkout -- data/annotations/structs/MainPropUI.json` 后重跑 `apply→export`（只回退注解不回退 IDB 会留下旧字段名）；若已 apply 过，回滚后必须再 apply 一次把旧名字写回。

## §7 断言表（生成器实算）

| # | 断言 | 结果 |
|---|---|---|
| 1 | 条数 = 6（实际 6） | PASS |
| 2 | 偏移集合 == #139 C11a 六条 | PASS |
| 3 | 每条偏移在 MainPropUI.json 中至少出现 1 次 | PASS |
| 4 | functions/ 引用计数全为 0（改名不影响函数名） | PASS |
| 5 | globals.json 引用计数全为 0 | PASS |
| 6 | 0x60 本类方法体命中 >= 20（实际 21） | PASS |
| 7 | 0x60 存在循环上界 cmp eax,5（Update 体内） | PASS |
| 8 | 0x348A0 全库括号访问 = 4（实际 4） | PASS |
| 9 | 0x32180 全库括号访问 = 0（实际 0） | PASS |
| 10 | 0x341D4 全库括号访问 = 0（实际 0） | PASS |
| 11 | 0x35600 全库括号访问 = 0（实际 0） | PASS |
| 12 | 0x25B00 全库括号访问 = 3（实际 3） | PASS |
| 13 | 0x0060 拟定名过铁律（m_unk_0x60） | PASS |
| 14 | 0x25B00 拟定名过铁律（m_unk_0x25B00） | PASS |
| 15 | 0x32180 拟定名过铁律（m_unk_0x32180） | PASS |
| 16 | 0x341D4 拟定名过铁律（m_unk_0x341D4） | PASS |
| 17 | 0x348A0 拟定名过铁律（m_unk_0x348A0） | PASS |
| 18 | 0x35600 拟定名过铁律（m_unk_0x35600） | PASS |
| 19 | 每条现名在 docs/ 至少 1 处引用（实际最小 3） | PASS |
| 20 | 拟定名六条全部保留留白形（不直接改名） | PASS |
| 21 | 0x60 起始 4B 有 dword 级硬证据 | PASS |
| 22 | 0x348A0：本类 2 处 + helper sub_496190 2 处（共 4） | PASS |
| 23 | §1 拟定名保留留白形（不直接改名 264B 块） | PASS |
| 24 | §1.1 拆分方案自检：4B 下标 + 260B 未访问 = 原段长 264B | PASS |
| 25 | 本卡不改名：六条拟定名均为 m_unk_<offset> | PASS |

## §8 边界与只读自证

- 本卡**只读**：写面仅 `docs/ui-inventory/`；未改 `pal3/src`、`asm/pal3`、`data/annotations`。
- 不裁决归属、不改类型与尺寸；`0x348A0` 的类名、`0x25B00` 的块内拆分都留给后续卡。
- 六条拟定名全部保留 `m_unk_0x…` 留白；`0x0060` 的语义名只作为 §1.1 拆分方案登记（本卡不改 JSON），其余 5 条写明缺什么证据（见 §1 判断依据）。
