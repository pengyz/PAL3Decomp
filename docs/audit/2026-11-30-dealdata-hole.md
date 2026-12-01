# DealData 17,260B（1 处）洞：逐洞定界与可建模性判定（零落地）

> 任务 #122（`tsk_01M8KKN0XJ7MVQ1YVTQXV4`）。只读审计：不改注解、不跑管线。
> 数据读取时点 2026-11-30 20:15（+08:00）；输入 sha256：`struct_holes_20261125.json`=`aefdd087…`、`DealData.json`=`d98b2972…`、`st_Manager.json`=`ec20df94…`；其余见 JSON `meta.sources`。

## §0 结论

- 洞 `0xc73d0..0xcb73c` = **17,260B / 1 处**，与 `struct_holes_20261125.json` 原文一致。
- 它**不是** DealData 自己的内联数组，也**不是** arena/不写表区：洞起点正好是最后成员 `m_ManagerData` 的声明末尾（`0xc72dc+0xF4`），洞终点正好是 `m_ManagerData` 按 PDB `st_Manager` 真实尺寸的末尾（`0xc72dc+0x4460 = 0xcb73c = binary_size`）。
- 根因是**成员类型 `st_Manager` 欠声明**：注解只有 244B（2 个成员），PDB(PAL3A) 同名类型 17,504B（26 个成员），差额 `0x4460−0xF4 = 0x436c = 17,260B`。
- PAL3 机器码证明 `st_Manager` 真实尺寸至少 **7,864B**：ctor `0x457260` 在 `+0x10A8/+0x16E8/+0x1D28` 三段 `rep stosd` 清零（末段到 `+0x1EB8`）；`LoadStoreConfig` `0x457490` 以 0x100 步长访问 `+0xA0..+0xFA0` 的 16 个 `char[256]` 串槽；`0x457d3b` 的 `cmp [manager+0x10A4],0xC8` 给出 200 项容量。
- 剩余 `+0x1EB8..+0x4460`（**9,640B**）没有逐字段证据；且 PDB 的 `m_StoreID/m_StoreData/m_IsCtrl` 偏移比 PAL3 运行时观察统一大 **9,640B**，不能按 PDB 补位。
- 判定：**类尾未建模区（成员类型欠声明）**，处置 **证据不足·暂不改**；本卡不改注解。建议另开 `st_Manager` 逐字段取证卡。

## §1 洞数据复算

```bash
python3 -c "import json;h=json.load(open('data/status/struct_holes_20261125.json'));print([(c['cls'],c['size'],c['holes']) for c in h['classes'] if c['cls']=='DealData'])"
# [('DealData', 833340, [['0xc73d0', '0xcb73c', 17260]])]
```

- `binary_size = 0xcb73c = 833,340`
- `hole = [0xc73d0, 0xcb73c) = 17,260B`
- 校验：`0xc73d0+17260=0xcb73c`；`0xcb73c=833340`。

## §2 前后成员坐标与闭合

| 项 | 值 |
|---|---|
| 前成员 | `m_ManagerData` @ `0xc72dc`，类型 `st_Manager`，注解声明 244B |
| 前成员声明末尾 | `0xc72dc + 0xF4 = 0xc73d0` = 洞 start |
| 后成员 | 无（`m_ManagerData` 是最后一个成员） |
| 洞 end | `0xcb73c` = 类尾 = `binary_size` |
| 类尾算式 | `0xc72dc + 0x4460(17504) = 0xcb73c` |

> 几何上本洞落在 `m_ManagerData` 的**类型真实范围之内**——是内联成员类型的尾部，不是 DealData 在 owner 里漏写的一段；在普查里表现为「类尾未建模区」。

### §2.1 洞内子段（恢复 #113 已验收证据链）

`data/status/dealdata_holes_20261130.json` 的 `subsegments` 键按 #113 三段口径保留，字节数不变、合计闭合：

| 子段 | 相对 `m_ManagerData` | 字节 | 三态 | 依据 |
|---|---|---:|---|---|
| `0xc73d0-0xc837c` | `+244..+4256` | 4,012 | modelable_struct | 16 个 256B 串槽（`+0xA0..+0xFA0`）+ 计数/数组前缀；首串 `0x457c74 lea edx,[ebp+0xc737c]` |
| `0xc837c-0xc9194` | `+4256..+7864` | 3,608 | modelable_struct | 计数 int@`+0x10A0/+0x10A4`（`cmp [ebp+0xc8380],0xC8` 容量 200）+ 200 项 ID@`+0x10A8`(1600B) + 200 项指针@`+0x16E8`(0x640) + 200×2 标志@`+0x1D28`(0x190)，闭合到 `+0x1EB8` |
| `0xc9194-0xcb73c` | `+7864..+17504` | 9,640 | insufficient | 无类内静态访问；PDB StoreID/StoreData/IsCtrl 比运行时观察统一大 9,640B |

- 合计 `4,012+3,608+9,640=17,260`（`assert sum(x['bytes'] for x in h['subsegments'])==17260` 通过）。
- **说明**：#113 文档子段表的段终点标签 `0xc927c` 有算术误差（`0xc837c+3608=0xc9194`，不是 `0xc927c`）；本卡按地址算术修正终点标签，**字节数与三态不变**，因此 #113 文档的求和断言仍成立。

## §3 `st_Manager` 对账

| 来源 | size | 成员数 | 关键偏移 |
|---|---|---|---|
| 注解 `data/annotations/structs/st_Manager.json` | 244 (`0xF4`) | 2 | `0x0 m_Type`、`0x1 m_Dicker` |
| PDB `data/pdb/pdb_v2_export.json` | 17,504 (`0x4460`) | 26 | `0x4 m_Name`、`0x108 m_Patience`、`0x90C m_AcptQuantum`、`0x920 m_AcptTalk`、`0x3648 m_StoreNum`、`0x3650 m_StoreID`、`0x3C90 m_StoreData`、`0x42D0 m_IsCtrl` |

**PDB 前缀与 PAL3 运行时不是同一形状**：PDB 的 `m_StoreID/m_StoreData/m_IsCtrl` 在 `+13904/+15504/+17104`，而 PAL3 三组对应数组在 `+4264/+5864/+7464`，**统一差 9,640B**。因此 PDB 只能作尺寸/成员线索，不能作为 PAL3 注解证据。

## §4 机器码证据（PAL3 侧）

### 4.1 ctor 清零（`DealData::DealData` @ `0x457260`）

| VA | 指令 | 相对 `m_ManagerData` | 覆盖 |
|---|---|---|---|
| `0x4572b7` | `lea edi,[esi+0xc8384]` | `+0x10A8` (4264) | 起点 |
| `0x4572c4` | `mov ecx,0x190` + `0x4572c9 rep stosd` | — | `+0x10A8..+0x16E8`（1600B） |
| `0x4572d8` | `lea edi,[esi+0xc89c4]` | `+0x16E8` (5864) | 起点 |
| `0x4572de` | `mov ecx,0x190` + `rep stosd` | — | `+0x16E8..+0x1D28`（1600B） |
| `0x4572d0` | `lea edi,[esi+0xc9004]` | `+0x1D28` (7464) | 起点 |
| `0x4572cb` | `mov ecx,0x64` + `rep stosd` | — | `+0x1D28..+0x1EB8`（400B） |
| `0x4572f6` | `lea edi,[esi+0xc8384]` | `+0x10A8` | 再次清零 |
| `0x4572f1` | `mov ecx,0xc8` + `rep stosd` | — | `+0x10A8..+0x13D8`（800B） |

最大触及偏移 = `+0x1EB8 = 7,864B`，远大于注解 244B ⇒ 真实尺寸至少 7,864B；写点落在洞内（`+0x10A8 > +0xF4`）⇒ **不是 arena**。

### 4.2 串槽与容量（`DealData::LoadStoreConfig` @ `0x457490`）

- 以 `ebp=DealData*`，`lea reg,[ebp+0xCXX7C]` 覆盖 `0xC737C..0xC827C`，步长 `0x100`，共 **16 个 `char[256]` 串槽**，相对 `m_ManagerData` = `+0xA0..+0xFA0`，其中 **15 个落在洞内**（`+0x1A0` 起）。
- 样本：

| manager 相对 | VA | 指令 |
|---|---|---|
| `+0xA0` | `0x457c74` | `lea edx,[ebp+0xc737c]` |
| `+0xCA0` | `0x45790a` | `lea edx,[ebp+0xc7f7c]` |
| `+0xFA0` | `0x457ca6` | `lea edx,[ebp+0xc827c]` |

- 容量 200：`0x457d3b cmp DWORD PTR [ebp+0xc8380],0xc8`（`0xC8380−0xC72DC=0x10A4`）；对应 `+0x10A8` 的 200 项 ID 数组（1600B）、`+0x16E8` 的 200 项指针数组（0x640）、`+0x1D28` 的 200×2 标志（0x190）。
- 常量扫描：`grep -in '4460h\|436ch' original/PAL3.exe.asm` = 0 命中。

## §5 三选一判定

| 选项 | 结论 | 依据 |
|---|---|---|
| ① 内联数组/结构 | 否（DealData 自身） | 无 DealData 级数组步长；`st_Manager` 内确有 16×char[256] 与 200 项数组，但那是**成员类型内部结构** |
| ② arena/不写表区 | 否 | ctor 与 LoadStoreConfig 均在洞内有写/取址 |
| ③ 证据不足/类尾未建模区 | **是** | 洞=成员类型 `st_Manager` 的未声明尾部；PAL3 只证到 +7,864B，剩余 9,640B 无逐字段证据，且 PDB 偏移整体偏 9,640B |

**处置：证据不足·暂不改。本卡不改注解。**

缺的探针（建议下一张 `st_Manager` 卡）：
1. `+0x1EB8..+0x4460`（9,640B）是否存在类内静态访问（全库 asm 按 `[reg+abs]`、`[reg+idx*4+abs]`、`[reg+idx*8+abs]` 全形态扫）；
2. `st_Manager` 自身 ctor / `operator new` / sizeof 见证；
3. `+0x1EB8..+0x4460` 的元素类型与步长（至少一条 `lea/add stride` 指令）；
4. 16 个串槽与 200 项数组的语义名（逐字段 PAL3 证据，不能用 PDB 名直接套）。

## §6 影响面与零落地

- `st_Manager` 按值内联方（全库注解 grep）：`DealData.m_ManagerData@0xc72dc`、`EquipUI.m_EquipData@0x178`、`PropUI.m_PropData@0x58`。
- **不能直接把 `st_Manager` 改成 17,504**：PropUI 下一个成员在 `0x164`（span 268）、EquipUI 下一个成员在 `0x26C`（span 244）；直接扩到 17,504 会让这两个成员吞掉各自后续 17KB，必须先拆类型或另立 DealData 专用类型名。
- `PropUI` 的首洞 `0x14c` 正好是 `m_PropData+0xF4`——同源欠声明；修 `st_Manager` 会同时改变 DealData/EquipUI/PropUI 的洞普查口径。
- 零落地：

```bash
git status --porcelain -- data/annotations pal3/src
# ?? data/annotations/archive/gbBinkVideo_retired_20261125.json（非本卡，并发在途）
```

本卡只写 `docs/audit/2026-11-30-dealdata-hole.md` 与 `data/status/dealdata_holes_20261130.json`；未跑 `apply/export/codegen/probe/match`。

## §7 复现命令

```bash
# 1) 洞原文
python3 -c "import json;h=json.load(open('data/status/struct_holes_20261125.json'));print([(c['cls'],c['size'],c['holes']) for c in h['classes'] if c['cls']=='DealData'])"
# 2) 闭合
python3 -c "print(hex(0xc72dc+0xF4),hex(0xc72dc+0x4460),hex(0xc73d0+17260))"
# 3) ctor 清零段
sed -n '116230,116252p' data/status/_disasm_cache.txt
# 4) 串槽 16 个（0x100 步长）
grep -io 'ebp+0xc[0-9a-f]\{4\}' data/status/_disasm_cache.txt | sort -u | sed -n '60,90p'
# 5) 容量 200
grep -in 'c8380' data/status/_disasm_cache.txt
# 6) 常数
grep -in '4460h\|436ch' original/PAL3.exe.asm
```

## §8 checklist 回执

1. 洞数据复算：已贴原文，与普查一致，无漂移。
2. 单洞定界：前成员/偏移/类型/占位、`前末=洞start`、`洞end=类尾` 算式齐备。
3. 三选一：落到「类尾未建模区」；内联数组/arena 均有否证（含 16 串槽与 200 项容量证据）。
4. 建模建议：不建模（证据不足），本卡不改注解；并给出「不能直接按 PDB 改 st_Manager」的连带影响说明。
5. 零落地：`data/annotations`/`pal3/src` 仅有一条非本卡并发 untracked；未跑管线。

## §9 边界与并行件

- 本卡只回答「这 17,260B 是什么、能不能建模」；不给 `st_Manager` 字段命名，不写 `data/annotations/`。
- PDB 是 PAL3A 参考，不作为 PAL3 注解证据；所有布局结论以 PAL3 指令/偏移为准。
- 并行存在 `docs/audit/2026-11-30-dealdata-holes.md`（另一卡 #113，已验收，17:33 落盘，结论方向一致：洞属 `m_ManagerData` 尾部、+7,864 之后缺探针）。本卡写入同一 JSON 路径时覆盖了 #113 版本（原 sha `20673ca0…`）；rev4 已**恢复 `subsegments` 键**并在 `meta.supersedes` 写明来源，其 `assert sum(...bytes)==17260` 复现命令重新可过。本文是该任务卡指认的单数文件名交付路径。
