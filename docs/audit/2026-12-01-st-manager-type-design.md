# st_Manager 类型设计：26 成员 PDB↔PAL3 对照、9,640B 偏移矛盾与 PropUI/EquipUI span 冲突方案

- 日期：2026-12-01（设计文档，**零落地**：不改注解、不跑 apply/export/codegen/probe/match）
- 任务：#124 `tsk_01M8KTGRWVF5CPRAW4X0DE`
- 写域：本文件、`data/status/st_manager_design_20261130.json`
- 性质：类型设计方案与阻断清单，不是落地补丁
- 读时：2026-11-30 22:15 (+08:00)
- 源：`data/pdb/pdb_v2_export.json`（PAL3A，sha256 `1a7e3037c829462a…`）、`data/annotations/structs/st_Manager.json`（sha256 `ec20df94ff6f4728…`）

## 0. 结论

1. PDB `st_Manager`：type_index `0x5291`、**17,504B、26 个数据成员**；当前注解 `st_Manager`：**244B、2 个成员**（`m_Type`@0x0、`m_Dicker`@0x1）。注解只是 PDB 前缀的两成员，其余 242B 与后续全部成员未建模。
2. PAL3 侧可证到 **+0x1EB8=7,864B**：`DealData` ctor 清零到该偏移；`LoadStoreConfig` 访问 `+0xA0..+0xFA0` 共 **16 个 char[256] 串槽**（15 个落在 DealData 洞内）；`+0x10A4` 为容量 **200**，`+0x10A8/+0x16E8/+0x1D28` 三块数组 1,600/1,600/400B。
3. **9,640B 矛盾判不了版本差还是多一段前缀**：StoreID/StoreData/IsCtrl 三块尺寸与 PAL3 数组**逐项相等**（1,600/1,600/400）却整体平移 9,640B，说明平移在其前的整段区域；但串槽相位也对不上（PDB `char[256]` 自 +4/+268 起且含 2560B 大块，PAL3 串槽自 +160 起、步长 0x100、16 槽）。单字段解析错无法解释「三块等距、尺寸不变」，整段前缀插入又无法解释「串槽数量/相位不同」⇒ **不采信 PDB 偏移**，PAL3 成员须用 PAL3 机器码另定（§4）。
4. **不能直接扩 `st_Manager`**：PropUI `m_PropData`@0x58 到下一成员 0x164 的 span=**268B**，EquipUI `m_EquipData`@0x178 到 0x26C 的 span=**244B**；扩到 7,864/17,504 会吞掉后续成员。推荐 §5 方案 A（DealData 专用新类型，`st_Manager` 保持 244B 不动）。
5. 本卡不落地类型改动；落地需另开卡，且成员名必须逐条取证后正名（禁止占位名）。

## 1. 口径

- 「已证成员」= PAL3 机器码里有该偏移的读/写/`memset` 覆盖，且能定位到 `DealData` 实例基址 `m_ManagerData`（`[reg+0xC72DC+rel]`）。
- 「无访问证据」= 只存在于 PDB，PAL3 侧未观测到同偏移访问；不等于「不存在」，只能写「未证」。
- PDB 是 PAL3A 的参考，不能直接覆盖 PAL3 注解；地址一律写 VA（image base 0x400000）+ 指令原文。

## 2. 三列对照（PDB 26 成员 / PAL3 判据 / 当前注解）

| PDB 偏移 | 成员 | PDB 类型 | size | PAL3 判据 |
|---|---|---|---|---|
| 0x0 | `m_Type` | unsigned char | 1 | 无访问证据 |
| 0x1 | `m_Dicker` | unsigned char | 1 | 无访问证据 |
| 0x2 | `m_ID` | unsigned short | 2 | 无访问证据 |
| 0x4 | `m_Name` | char[256] | 256 | 无访问证据 |
| 0x104 | `m_C` | unsigned char | 1 | 无访问证据 |
| 0x108 | `m_Patience` | int | 4 | 无访问证据 |
| 0x10c | `m_BeginTalk` | char[256] | 256 | 无访问证据 |
| 0x20c | `m_EntryBuy` | char[256] | 256 | 无访问证据 |
| 0x30c | `m_EntrySale` | char[256] | 256 | 无访问证据 |
| 0x40c | `m_NormalAcptTalk` | char[256] | 256 | 无访问证据 |
| 0x50c | `m_NormalCnslTalk` | char[256] | 256 | 无访问证据 |
| 0x60c | `m_NoEnoughMoney` | char[256] | 256 | 无访问证据 |
| 0x70c | `m_Leave` | char[256] | 256 | 无访问证据 |
| 0x80c | `m_HarshTalkbuy` | char[256] | 256 | 无访问证据 |
| 0x90c | `m_AcptQuantum` | float[20] | 20 | 无同偏移访问；PAL3 串槽段 +0xA0..+0xFA0 与之不同相位 |
| 0x920 | `m_AcptTalk` | char[256][512][2560] | 2560 | 无同偏移访问；PAL3 串槽段 +0xA0..+0xFA0 与之不同相位 |
| 0x1320 | `m_RfusQuantum` | float[20] | 20 | 无同偏移访问；PAL3 串槽段 +0xA0..+0xFA0 与之不同相位 |
| 0x1334 | `m_RfusTalk` | char[256][512][2560] | 2560 | 无同偏移访问；PAL3 串槽段 +0xA0..+0xFA0 与之不同相位 |
| 0x1d34 | `m_HarshQuantum` | float[20] | 20 | 无同偏移访问；PAL3 串槽段 +0xA0..+0xFA0 与之不同相位 |
| 0x1d48 | `m_HarshTalk` | char[256][512][2560] | 2560 | 无同偏移访问；PAL3 串槽段 +0xA0..+0xFA0 与之不同相位 |
| 0x2748 | `m_ForceAcptTalk` | char[256][512][2560] | 2560 | 无同偏移访问；PAL3 串槽段 +0xA0..+0xFA0 与之不同相位 |
| 0x3148 | `m_ForceAcptTalkback` | char[256][1280] | 1280 | 无同偏移访问；PAL3 串槽段 +0xA0..+0xFA0 与之不同相位 |
| 0x3648 | `m_StoreNum` | int[8] | 8 | count int@+0x10A0/+0x10A4（PDB int[8] vs PAL3 计数+容量，形状不同） |
| 0x3650 | `m_StoreID` | unsigned long[800][1600] | 1600 | 200 项数组@+0x10A8(1600B)（size 1600 相等） |
| 0x3c90 | `m_StoreData` | FightItem *[800][1600] | 1600 | 200 项指针数组@+0x16E8(1600B)（size 1600 相等） |
| 0x42d0 | `m_IsCtrl` | unsigned char[200][400] | 400 | 200×2 标志@+0x1D28(400B)（size 400 相等） |

## 3. PAL3 侧已证事实（A/B 级）

- **A 级（ctor 清零，`DealData::DealData` 0x457260）**：
  - `0x4572b7 lea edi,[esi+0xc8384]`（manager+0x10A8）→ `0x4572c4 mov ecx,0x190` + `rep stosd` 清零 1,600B 到 +0x16E8；
  - `0x4572d8 lea edi,[esi+0xc89c4]`（+0x16E8）→ `0x4572de mov ecx,0x190` 清零 1,600B 到 +0x1D28；
  - `0x4572d0 lea edi,[esi+0xc9004]`（+0x1D28）→ `0x4572cb mov ecx,0x64` 清零 400B 到 +0x1EB8。
  - 末访问 +0x1EB8=**7,864B**，是 PAL3 侧可证的最小实例下界。
- **A 级（容量）**：`0x457d3b cmp DWORD PTR [ebp+0xc8380],0xc8` ⇒ manager+0x10A4 容量 **200**。
- **A 级（串槽）**：`DealData::LoadStoreConfig` 0x457490 以 `lea reg,[ebp+0xCXX7C]` 形态访问 +0xA0..+0xFA0，步长 0x100，共 **16** 个 `char[256]` 槽。常量与 VA 以 objdump 原始输出为准（下表按 VA 升序，不人工排序）：

| 常量 | = manager 相对 | 槽 VA |
|---|---|---|
| 0xc737c | +0xA0 | 0x457c74 |
| 0xc747c | +0x1A0 | 0x4577b3 |
| 0xc757c | +0x2A0 | 0x4577c4 |
| 0xc767c | +0x3A0 | 0x4578e7 |
| 0xc777c | +0x4A0 | 0x4578f8 |
| 0xc787c | +0x5A0 | 0x457a1b |
| 0xc797c | +0x6A0 | 0x457a2c |
| 0xc7a7c | +0x7A0 | 0x457b4f |
| 0xc7b7c | +0x8A0 | 0x457b60 |
| 0xc7c7c | +0x9A0 | 0x457c83 |
| 0xc7d7c | +0xAA0 | 0x457c94 |
| 0xc7e7c | +0xBA0 | 0x4577d6 |
| 0xc7f7c | +0xCA0 | 0x45790a |
| 0xc807c | +0xDA0 | 0x457a3e |
| 0xc817c | +0xEA0 | 0x457b72 |
| 0xc827c | +0xFA0 | 0x457ca6 |

  复现：`objdump -d --start-address=0x457490 --stop-address=0x457d50 original/PAL3.exe | grep -E '0xc(7[3-9a-f]|8[0-2])7c\(%ebp\)'`（16 行）。
- **A 级（ID 写入形态）**：decomp `*((_DWORD *)&m_ManagerData + (count + 1066))` ⇒ manager+0x10A8 起、stride 4、下标上限容量 200（1,600B 清零区大于 200×4，提示该区可能是 200×8B 记录，形状待证）。

## 4. 9,640B 矛盾：判断与判别证据

### 4.1 观测

- StoreID/StoreData/IsCtrl 与 PAL3 数组的**尺寸逐项相等**：PDB 0x3650(1,600)/0x3C90(1,600)/0x42D0(400) vs PAL3 +0x10A8/+0x16E8/+0x1D28；
- 三个差值**全等于 9,640**；StoreNum(13,896) 与 PAL3 count(+0x10A0/+0x10A4=4,256/4,260) 差 9,636~9,640；
- 串槽相位不同：PDB 首个 char[256] 在 +4，PAL3 首个在 +0xA0；PDB 有 2,560B 的 `m_AcptTalk/m_RfusTalk/m_HarshTalk/m_ForceAcptTalk` 与 1,280B `m_ForceAcptTalkback`，PAL3 观测到的是 16×256B。
- 结论：**不是单字段解析错**（那只会错一个成员，不会三块等距平移）；也**不是简单整段前缀插入**（那样串槽应同相）。最可能是 PAL3A 版本/内容差异（新增 force/harsh 对话块），但 PAL3 侧证据无法证明。

### 4.2 判别探针（后续另开卡，不在本卡跑管线）

1. 在 PAL3A 侧定位 `DealData::GetManagerData`（PDB 0x100eeb）并反编译，核对其访问 StoreID/StoreData 用的是 +13904 还是 +4264；若 +13904 ⇒ 支持「PAL3A 自己的布局」。
2. 全库扫 PAL3 与 PAL3A 的 `cmp [reg+?],0xC8`（容量 200）出现点，比较两侧数组基址。
3. 用 PAL3A 的 'St'/'Force' 字符串交叉引用定位其 LoadStoreConfig 等价函数，比较串槽数量与步长。
4. 对 `+0x1EB8..+0x4460`（9,640B）做全形态访问扫描（`[reg+disp]`/`lea`/`memset`），确认 PAL3 是否根本不用这段。

## 5. PropUI/EquipUI span 冲突与方案

| 类 | 成员 | 偏移 | 下一成员 | span |
|---|---|---|---|---|
| PropUI | m_PropData | 0x58 | m_nListCount@0x164 | 268B |
| EquipUI | m_EquipData | 0x178 | m_unk_0x26c@0x26c | 244B |
| DealData | m_ManagerData | 0xc72dc | 类尾 833,340 | 17,260B（洞） |

| 方案 | 做法 | 复杂度 | 影响类 | 位面复用 | 取舍 |
|---|---|---|---|---|---|
| **A（推荐）** | 新建 `DealDataManager`（暂定名）仅用于 `DealData.m_ManagerData`；`st_Manager` 保持 244B | 低-中 | 1 | 否 | 不动 PropUI/EquipUI；但 DealData 与另两类类型不统一，新类型成员名需另证 |
| B | `st_Manager` 扩到 7,864/17,504，PropUI/EquipUI 重排 | 高 | 3 | 否 | 布局统一，但要改两类的后续成员偏移，C10 风险高 |
| C | `st_Manager` 保留 244B 前缀，DealData 侧追加后缀成员 | 低 | 1 | 否 | 改动面小，但后缀字段名/类型仍须证据，且同一实例被两类型解释 |
| D | inline union：`st_Manager` + `DealDataManager` 位面复用 | 高 | 1 | 是 | 不动 span，但 union 跨继承/成员边界需谨慎，读者难懂 |

**推荐 A**，理由：只影响 DealData 一个类，PropUI/EquipUI 零改动；B/D 都要动已在库类型的布局，收益（类型统一/少一个类型名）不足以覆盖风险。A 的代价是 DealData 与另两类不再共用同一类型名，需在文档与本卡元数据里写清「st_Manager 是 244B 前缀视图，DealDataManager 是 PAL3 专用全视图」。

## 6. 推荐落地路径（另开卡，不在本卡执行）

1. 先做 §4.2 探针 1–4，确定 9,640B 是版本差还是未用尾部；
2. 新建 `DealDataManager`，第一批只声明**已证布局**：0x0/0x1 两成员、0xA0..0xFA0 十六个 `char[256]` 槽（语义名待证）、0x10A0/0x10A4 计数/容量、0x10A8/0x16E8/0x1D28 三块数组（元素类型/个数按 §3 形态待证）；
3. 未证的 0x2..0xA0 与 0x1EB8..0x4460 先留空（不造占位名），等证据；
4. 把 `DealData.m_ManagerData` 类型改为 `DealDataManager`，跑 `check_annotations`/`audit_type_layout`/C10 预检；
5. 若探针证明 PDB 全布局适用，再把 `DealDataManager` 补到 17,504，并同步 §4.1 的差值说明。

## 7. 影响面与风险

- 影响类：1（DealData）；PropUI/EquipUI 零改动（方案 A）。
- 洞变化：`DealData` 洞 17,260B →（若新类型 7,864B）9,640B；若最终补到 17,504B → 0。
- 风险：新类型成员名证据不足会引入伪语义；0x10A8 区是 200×4 还是 200×8 未证；`st_Manager` 仍是 PDB 前缀视图，读者可能误以为它是全布局（需在类型注释/文档标注）。
- 与 #121 重叠：本卡只写两个写域文件，未触碰 #121 的任何路径；`git status --porcelain` 若出现并发 M 另行点名。

## 8. 复现命令

以下命令均已在本机实跑（asm 是 IDA 反汇编文本，指令行不含 VA，故用指令字面量定位；VA 用于交叉核对）：

```bash
# PDB 的 st_Manager：size 17504 / 26 成员
python3 -c "import json;d=json.load(open('data/pdb/pdb_v2_export.json'));cs=[x for x in d['classes'] if x['name']=='st_Manager'];print([(c['size'],len(c['data_members'])) for c in cs])"

# ctor 三段清零（+0x10A8/+0x16E8/+0x1D28）
grep -n 'lea     edi, \[esi+0C8384h\]\|lea     edi, \[esi+0C89C4h\]\|lea     edi, \[esi+0C9004h\]' original/PAL3.exe.asm

# 容量 200（manager+0x10A4）
grep -n 'cmp     dword ptr \[ebp+0C8380h\], 0C8h' original/PAL3.exe.asm

# LoadStoreConfig（sub_457490，asm 行 135654–136754）里的 16 个串槽 +0xA0..+0xFA0
awk 'NR>=135654 && NR<=136754' original/PAL3.exe.asm | grep -oE '0C(7[3-9A-F]|8[0-2])7Ch' | sort -u | wc -l
# 实测输出 16
```

## 9. checklist 回执

1. 26 成员逐条 + PAL3 判据 + 当前注解 244B/2 成员：§2 表、§0 第 1 条。
2. 已证成员给机器码：§3（ctor 三段、容量 200、16 串槽）。
3. 9,640B 判断与判别证据：§4（不采信 PDB 偏移，4 条探针）。
4. span 冲突 ≥2 方案与推荐：§5（A–D，推荐 A）。
5. 零落地：本卡未改注解、未跑 apply/export/codegen/probe/match；写域外文件未触碰。

## 10. 边界

- 本文所有 PDB 偏移只作参考，不作为 PAL3 证据；PAL3 结论以 §3 的 VA+指令原文为准。
- 「无访问证据」只表示未观测，不表示成员不存在；成员名一律待取证后正名，禁止占位名。
