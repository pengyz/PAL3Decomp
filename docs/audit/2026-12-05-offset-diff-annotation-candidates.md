# 偏移差 → 注解修复清单：Top10 函数三档判定

> 只读取证。数据源：`data/status/asm_truth_all/`（original/PAL3.exe objdump 真值）+ `/tmp/asm454/cod/`（本树 VC6 生成）+ `data/annotations/structs/`。本文件是唯一写入。

## 1. Top10 表

判据：同一函数内，真值/生成两侧指令助记符相同、基址寄存器相同、位移不同，计 1 条偏移差；长度或寄存器不同不计。

排序：偏移差条数降序；并列时按真值指令数降序。第 10 名并列组：`??0SaleUI`（11/337）、`?HandleInput@UITitle_JDHY`（11/273）、`?OnMessage@SkillUI`（11/455）——按本规则取 truth_n 最大的 OnMessage；另两个列 §1.1 附注。

| # | 单元 | 函数（mangled） | 函数 VA | 真值指令数 | diff hunk 数 | 偏移差条数 |
|---:|---|---|---|---:|---:|---:|
| 1 | SaleUI.cpp | `?CreatePanelElements@SaleUI@@QAEHPAVCCBUIPanel@@@Z` | 0x004623A0 | 7639 | 1194 | 280 |
| 2 | RenderTarget2.cpp | `?Resolve@RenderTarget2@@QAEXXZ` | 0x004BFDD0 | 326 | 44 | 29 |
| 3 | SkillUI.cpp | `?Update@SkillUI@@UAEHHH@Z` | 0x00526740 | 161 | 39 | 27 |
| 4 | CCBRoleState.cpp | `?UpdateRolePositions@CCBRoleState@@QAEDXZ` | 0x004EDF10 | 339 | 94 | 21 |
| 5 | CCBRoleState.cpp | `?LoadPartyData@CCBRoleState@@QAEHXZ` | 0x004ED250 | 251 | 57 | 20 |
| 6 | UITitle_JDHY.cpp | `?HandleNavigation@UITitle_JDHY@@QAEHXZ` | 0x004B2D20 | 273 | 73 | 17 |
| 7 | MainEquipUI.cpp | `??1MainEquipUI@@UAE@XZ` | 0x00479680 | 108 | 34 | 17 |
| 8 | JusticeBookUI.cpp | `??1JusticeBookUI@@UAE@XZ` | 0x005284E0 | 77 | 27 | 16 |
| 9 | SkillUI.cpp | `?InitSkillUI@SkillUI@@QAEXH@Z` | 0x005257B0 | 697 | 90 | 13 |
| 10 | SkillUI.cpp | `?OnMessage@SkillUI@@UAEHHIH@Z` | 0x00526A40 | 455 | 51 | 11 |

**口径**：「diff hunk 数」= 该函数内 diff 的 hunk 段数（`diff_hunks`），不是逐条被替换指令数（`diff_n`），也不是 #454 的 diff 函数数 1372；表中数字不能与 1372 相加/比较。

Top10 合计偏移差 451 条；全库 174 函数 / 931 条。

### 1.1 第 10 名并列附注

`/tmp/off456.json` 中 offset_n=11 共 3 个：

| 单元 | 函数 | truth_n | diff_hunks |
|---|---|---:|---:|
| SaleUI.cpp | `??0SaleUI@@QAE@XZ`（0x0045A7B0） | 337 | 77 |
| UITitle_JDHY.cpp | `?HandleInput@UITitle_JDHY@@QAEHXZ`（0x004B20C0） | 273 | 57 |
| SkillUI.cpp | `?OnMessage@SkillUI@@UAEHHIH@Z`（0x00526A40） | 455 | 51 |

按「offset_n 降序、truth_n 降序」取 OnMessage；若改按 diff_hunks 降序，则第 10 名为 `??0SaleUI`。规则已写明，不隐去并列。

## 2. 形态总判

10 个函数里 7 个是**常数位移差**：同一函数内所有偏移整体平移同一值，而不是逐条独立错。

| 函数 | 常数差 | 例（真值 → 生成） |
|---|---:|---|
| SkillUI::Update | +0x1C | `[esi+0x18384]` → `[esi+0x183A0]` |
| UITitle_JDHY::HandleNavigation | +0x8 | `[esi+0x463ED]` → `[esi+0x463F5]` |
| CCBRoleState::UpdateRolePositions | −0xC | `[edi+0x10]` → `[edi+0x4]` |
| CCBRoleState::LoadPartyData | +0x6C | `[ebx+0x29A]` → `[ebx+0x306]` |
| JusticeBookUI::~JusticeBookUI | +0x30 | `[esi+0xB54]` → `[esi+0xB84]` |
| SkillUI::InitSkillUI | +0x1C | `[esi+0x1780]` → `[esi+0x179C]` |
| SkillUI::OnMessage | +0x1C | `[esi+0x3AA0]` → `[esi+0x3ABC]` |

⇒ 这 7 个函数的“偏移差”更可能来自**单一上游成员/子对象尺寸错位**（一个成员大小写错，后面全部平移），不是每条指令都能单独改注解。SaleUI 的 280 条是数组步长/相邻成员命名错位（`0x10474` vs `0x10568`、`0x11558` vs `0x11628`），MainEquipUI 析构是子对象基址大幅错映射（`0x294A8` vs `0x14C4`）。

## 3. A/B/C 三档

- **A 档：0 条**。精确命中已有成员的站点全部是数组/子对象基址（`SaleUI 0x10474 m_aCombatSlotFlags[240]`、`SkillUI 0x18384 m_dlgRole[2]`、`JusticeBookUI 0x894C m_ParticlesB[36]` 等），其类型与指令宽度不矛盾；没有“标量成员类型写错、指令宽度可证伪”的 A 档。不硬凑，按卡面“不足如实写”。
- **B 档：10 条**（真值有读写、当前注解无成员；证据等级 B=二进制读写 + mtime，类型只到宽度，语义未定）。
- **C 档：921 条**（931−10），主因是上述常数平移/数组步长/基类域错映射，单条指令不足以改注解。

### 3.1 B 档候选（六列）

| # | 类 | 偏移 | 现成员 | 建议 | 证据等级 | 代表指令 VA / 原文 |
|---:|---|---:|---|---|---|---|
| 1 | CCBUIPanel | 0x12C0 | 缺失 | `unsigned int`（语义未定） | B | `0x004464C3 c7 86 c0 12 00 00 cc` `mov dword [esi+0x12c0],0xcc`（cache 字节串截断，以文本为准） |
| 2 | CCBUIPanel | 0x3614 | 缺失 | `unsigned int`（语义未定） | B | `0x00446624 c7 86 14 36 00 00 96 01 00 00` `mov dword [esi+0x3614],0x196` |
| 3 | CCBUIPanel | 0x39D0 | 缺失 | `void *`（指针，目标未定） | B | `0x00446784 89 8e d0 39 00 00` `mov [esi+0x39d0],ecx` |
| 4 | SkillUI | 0x1780 | 缺失 | `void *`（指针，目标未定） | B | `0x00525932 8b 96 80 17 00 00` `mov edx,[esi+0x1780]` |
| 5 | SkillUI | 0x1914 | 缺失 | `unsigned int`（初值 1） | B | `0x00525A07 c7 86 14 19 00 00 01 00 00 00` `mov dword [esi+0x1914],1` |
| 6 | SkillUI | 0x1930 | 缺失 | `unsigned int`（初值 0x12C） | B | `0x00525A11 c7 86 30 19 00 00 2c 01 00 00` `mov dword [esi+0x1930],0x12c` |
| 7 | UITitle_JDHY | 0x463ED | 缺失 | `unsigned char` | B | `0x004B2D29 8a 86 ed 63 04 00` `mov al,[esi+0x463ed]` |
| 8 | JusticeBookUI | 0xB54 | 缺失 | `void *` 或子对象起始（`lea` 仅取址，类型不足） | B | `0x00528550 8d 8e 54 0b 00 00` `lea ecx,[esi+0xb54]` |
| 9 | RenderTarget2 | 0x718 | 缺失 | `void *`（指针，目标未定） | B | `0x004BFE4A 8b 86 18 07 00 00` `mov eax,[esi+0x718]` |
| 10 | CCBRoleState | 0x29A | 缺失 | `unsigned char` | B | `0x004ED28B 8a 8b 9a 02 00 00` `mov cl, byte ptr [ebx+0x29a]` |



### 3.2 抽样 3 条独立复核

1. **CCBUIPanel 0x12C0**：`data/status/_disasm_cache.txt` 行 `4464c3: c7 86 c0 12 00 00 cc mov DWORD PTR [esi+0x12c0],0xcc`；`asm/pal3/decomp/CCBUIPanel_InitPanel*.json` 的同一函数体内只出现 `m_aSlots`/`m_aPanelSlotRecords` 语义名，无 0x12C0 成员 ⇒ 当前注解缺该成员。
2. **SkillUI 0x1780**：缓存 `525932: 8b 96 80 17 00 00 mov edx,DWORD PTR [esi+0x1780]`；SkillUI 成员表无 0x1780 键（`0x1780` 位于 `m_aRemarkFrame@0x1A04` 之前、`m_dlgRole@0x18384` 之后，未被任何数组覆盖）⇒ 缺失。
3. **UITitle_JDHY 0x463ED**：缓存 `4b2d29: 8a 86 ed 63 04 00 mov al,BYTE PTR [esi+0x463ed]`；UITitle_JDHY 成员表在 0x463ED 无键（最近 `m_unk_0x46408` 从 0x46408 起）⇒ 缺失。

**IDB UDT 复核**（`/tmp/idb456f.py`，idalib `tinfo_t.get_named_type` + `get_udt_details`）：

```text
## CCBUIPanel True 22112          # 0x12A0..0x12E0 无成员
## SkillUI True 101940            # 0x1760..0x17A0 无成员
## UITitle_JDHY True 290488
0x46408 m_unk_0x46408 UIRoleDialog   # 0x463C0..0x46420 仅此成员
```

⇒ 三条抽样在 IDB 结构体里确实没有对应偏移成员，而原二进制指令确实读写该偏移，B 档“缺失成员”成立。

## 4. C 档样本（10 条）

| # | 类/函数 | 真值偏移 | 生成偏移 | 不判 A/B 的原因 |
|---:|---|---:|---:|---|
| 1 | SaleUI::CreatePanelElements | 0x10474 | 0x10568 | 两侧 0x10474/0x10568 都有数组成员；是源码选了相邻数组，不是类型错 |
| 2 | SaleUI::CreatePanelElements | 0x11558 | 0x11628 | 同上，数组步进/相邻成员命名错位 |
| 3 | SkillUI::Update | 0x18384 | 0x183A0 | `m_dlgRole UIRoleDialog[2]` 子对象内偏移，常数 +0x1C，单站点不能改数组类型 |
| 4 | CCBRoleState::UpdateRolePositions | 0x10 | 0x4 | 0x10/0x4 都在基类 UIListBox（0..0x48）范围，不是 CCBRoleState 成员 |
| 5 | CCBRoleState::LoadPartyData | 0x29A | 0x306 | 常数 +0x6C，源头是更早一个成员尺寸，单站点不定 |
| 6 | UITitle_JDHY::HandleNavigation | 0x463ED | 0x463F5 | 常数 +0x8，且落在 16 字节对齐边界内，非独立成员 |
| 7 | MainEquipUI::~MainEquipUI | 0x294A8 | 0x14C4 | 大幅负差，是析构遍历子对象/基址选择不同，不是成员偏移 |
| 8 | JusticeBookUI::~JusticeBookUI | 0xB54 | 0xB84 | 常数 +0x30，`lea` 只取址，类型/边界均不足 |
| 9 | SkillUI::InitSkillUI | 0x1780 | 0x179C | 与第3条同源 +0x1C 平移；生成侧值 0x6236 对应注释数组后的偏移 |
| 10 | SkillUI::OnMessage | 0x3AA4 | 0x3AC0 | +0x1C 平移；0x3AA4 已有 `unsigned char[1]` 成员，宽度一致，不是类型错 |

## 5. 建议的后续落点

1. 先查 7 个常数平移函数的**共同上游成员**：SkillUI 的 +0x1C 平移对应 `m_dlgRole` 前后某成员尺寸；CCBRoleState 的 −0xC/+0x6C 对应基类/前驱成员；UITitle_JDHY 的 +0x8 对应 0x463E5 附近成员。
2. 10 条 B 档可先补“宽度型成员”（unsigned int/void*/unsigned char），名字暂用类型/用途，不做语义断言；落地卡需再给至少 1 条读点/写点上下文。
3. SaleUI 的 280 条先按“数组基址 vs 相邻成员”归类，不改注解，等源级命名卡。

## 6. 复跑

```bash
python3 - <<'PY'
# 见 /tmp/off456.json 生成逻辑：truth_all + /tmp/asm454/cod
# 判据：同 mnemonic、同基址寄存器、位移不同
PY
grep -n '4464c3:\|525932:\|4b2d29:' data/status/_disasm_cache.txt
```

## 7. 只读声明

`git status --porcelain` 中本卡仅新增本文件；`data/annotations/` 零改动，未跑 codegen/probe。
