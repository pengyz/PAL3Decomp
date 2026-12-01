# PropUI 剩余 45 处洞逐洞定界（#131）

日期：2026-12-01　范围：`data/annotations/structs/PropUI.json`（binary_size=29056、95 成员、bases=1）
数据：`data/status/propui_holes_20261201.json`（45 条，见 §5 复现）

## 0 结论

1. **18,652B / 45 处洞全部定界，字节可分四块**：整块 blob 清零/拷贝区 **16,968B（21 处，91.0%）**、UIStatic 152 vs 160 步长差 **280B（18 处，1.5%）**、真 UIListBox 尺寸差 **1,172B（1 处，6.3%）**、其它（对齐/尾/未知）232B（5 处，1.2%）。四块相加=18,652B ✓。
2. **最大根因不是“成员缺失”，而是 PropUI 有一个 0x58..0x44B8 的整块状态区**：`InitUI` 与 `UpdateItemList` 用 `rep stos DWORD`/`rep movs` 按 4,400 个 dword（0x4460B）整块清零与整块拷贝（`0x46dd19`/`0x46dd3a`）。这块内的 19 处洞没有独立成员语义，只能 gap 声明，先裁语义再补成员。
3. **#79 的 16 段只覆盖 [0x6474,0x7180)**：本卡 45 处里 **8 处（1,348B）落在 16 段内、37 处（17,304B）在段外**；段外不是 #79 漏了，而是 #79 卡面范围外（只定 21 个占位的对象边界）。
4. **可建模性：能补成员 2 处（1,592B）/ 只能 gap 声明 42 处（15,888B）/ 需先裁身份 1 处（1,172B）。** 2 处“能补成员”是同一块 0x3650..0x3C90 的 400-dword 数组，可合成 1 个成员；1 处“需先裁身份”是 0x6474 的 `ml_ListProp`（构造点在 0x6104，不在 0x6474）。
5. **不能沿用 1288**：真 UIListBox 的 PAL3 size=0x4B8=1208（`0x519d05 push 0x4b8; 0x519d27 call 0x43dfc0`）；1288 是 PAL3A PDB 版本：类身份裁决见 #129（0x56ad40/0x43dfc0=UIListBox），#127 的贡献是「push 0x508 命中 0 + 0x4B8 步长」的反证。

## 1 45 处逐洞表

起点/终点均相对 PropUI 对象；“前后成员”=注入点前后最近的已注解成员（BOT/EOF=对象头/尾）。

| # | start | end | 字节 | 前后成员 | 根因 | 可建模性 |
|---|---|---|---|---|---|---|
| 1 | 0x14c | 0x164 | 24 | m_PropData → m_nListCount | blob-copy | 只能 gap 声明 |
| 2 | 0x16c | 0x178 | 12 | m_nListSub → m_nTodo_178 | blob-copy | 只能 gap 声明 |
| 3 | 0x17c | 0x190 | 20 | m_nTodo_178 → m_nTodo_190 | blob-copy | 只能 gap 声明 |
| 4 | 0x194 | 0x1f4 | 96 | m_nTodo_190 → m_nTodo_1F4 | blob-copy | 只能 gap 声明 |
| 5 | 0x1fc | 0x22c | 48 | m_nTodo_1F8 → m_nTodo_22C | blob-copy | 只能 gap 声明 |
| 6 | 0x230 | 0x258 | 40 | m_nTodo_22C → m_nTodo_258 | blob-copy | 只能 gap 声明 |
| 7 | 0x25c | 0x260 | 4 | m_nTodo_258 → m_nTodo_260 | blob-copy | 只能 gap 声明 |
| 8 | 0x2a4 | 0x2d0 | 44 | m_szItemTextA → m_nTodo_2D0 | blob-copy | 只能 gap 声明 |
| 9 | 0x2e4 | 0x320 | 60 | m_nTodo_2E0 → m_nTodo_320 | blob-copy | 只能 gap 声明 |
| 10 | 0x324 | 0x43c | 280 | m_nTodo_320 → m_SubTitleBBTY | blob-copy | 只能 gap 声明 |
| 11 | 0x440 | 0x48c | 76 | m_SubTitleBBTY → m_nTodo_48C | blob-copy | 只能 gap 声明 |
| 12 | 0x494 | 0x564 | 208 | m_nTodo_490 → m_szItemTextB | blob-copy | 只能 gap 声明 |
| 13 | 0x5a4 | 0x864 | 704 | m_szItemTextB → m_szItemTextC | blob-copy | 只能 gap 声明 |
| 14 | 0x8a4 | 0x1118 | 2164 | m_szItemTextC → m_nTodo_1118 | blob-copy | 只能 gap 声明 |
| 15 | 0x111c | 0x3648 | 9516 | m_nTodo_1118 → m_nTodo_3648 | blob-copy | 只能 gap 声明 |
| 16 | 0x364c | 0x3650 | 4 | m_nTodo_3648 → m_nTodo_3650 | blob-copy | 只能 gap 声明 |
| 17 | 0x3654 | 0x36a4 | 80 | m_nTodo_3650 → m_nBuyListCap | blob-array-0x3650 | 能补成员 |
| 18 | 0x36a8 | 0x3c90 | 1512 | m_nBuyListCap → m_nTodo_3C90 | blob-array-0x3650 | 能补成员 |
| 19 | 0x3c94 | 0x4008 | 884 | m_nTodo_3C90 → m_pBuyListBase | blob-copy | 只能 gap 声明 |
| 20 | 0x400c | 0x42d0 | 708 | m_pBuyListBase → m_bSelFlags | blob-copy | 只能 gap 声明 |
| 21 | 0x42d4 | 0x44b8 | 484 | m_bSelFlags → p_DealData | blob-copy | 只能 gap 声明 |
| 22 | 0x477c | 0x4780 | 4 | m_EmbedUI3DCtrl → m_FrameBar | align-pad | 只能 gap 声明 |
| 23 | 0x490c | 0x4914 | 8 | m_OutFrameT → m_OutFrameR | uistatic-stride | 只能 gap 声明 |
| 24 | 0x49ac | 0x49b4 | 8 | m_OutFrameR → m_OutFrameL | uistatic-stride | 只能 gap 声明 |
| 25 | 0x4a4c | 0x4a54 | 8 | m_OutFrameL → m_OutFrameB | uistatic-stride | 只能 gap 声明 |
| 26 | 0x4aec | 0x4af4 | 8 | m_OutFrameB → mb_ExitRc | uistatic-stride | 只能 gap 声明 |
| 27 | 0x4ff8 | 0x5020 | 40 | m_Role → m_RoleRc | uistatic-array | 只能 gap 声明 |
| 28 | 0x5590 | 0x559c | 12 | m_Msg → m_EmbedSubPanel | muidialog-tail | 只能 gap 声明 |
| 29 | 0x55a0 | 0x55f0 | 80 | m_EmbedSubPanel → m_3DObj | unannotated | 只能 gap 声明 |
| 30 | 0x57bc | 0x57c4 | 8 | m_Dlg → m_DlgRc | uistatic-stride | 只能 gap 声明 |
| 31 | 0x586c | 0x5874 | 8 | m_TalkFrame → m_Ready | uistatic-stride | 只能 gap 声明 |
| 32 | 0x590c | 0x5914 | 8 | m_Ready → m_ReadyRc | uistatic-stride | 只能 gap 声明 |
| 33 | 0x59bc | 0x59c4 | 8 | m_ListFrame → m_ListGrid | uistatic-stride | 只能 gap 声明 |
| 34 | 0x6214 | 0x6284 | 112 | m_ListGrid → m_ScrollHB | uistatic-array | 只能 gap 声明 |
| 35 | 0x631c | 0x6324 | 8 | m_ScrollHB → m_EquipFlag | uistatic-stride | 只能 gap 声明 |
| 36 | 0x63bc | 0x63c4 | 8 | m_EquipFlag → m_ListPropTitle | uistatic-stride | 只能 gap 声明 |
| 37 | 0x645c | 0x6464 | 8 | m_ListPropTitle → m_ListPropTitleRc | uistatic-stride | 只能 gap 声明 |
| 38 | 0x64bc | 0x6950 | 1172 | ml_ListProp → m_nCaptionOverlay | uilistbox-size | 需先裁身份 |
| 39 | 0x6954 | 0x697c | 40 | m_nCaptionOverlay → ml_ListPropRc | unannotated | 只能 gap 声明 |
| 40 | 0x6d10 | 0x6d18 | 8 | m_PropRemarkBk → m_PropRemark | uistatic-stride | 只能 gap 声明 |
| 41 | 0x6db0 | 0x6db8 | 8 | m_PropRemark → m_PropAtt | uistatic-stride | 只能 gap 声明 |
| 42 | 0x6e50 | 0x6e58 | 8 | m_PropAtt → m_MoneyRemark | uistatic-stride | 只能 gap 声明 |
| 43 | 0x6ef0 | 0x6ef8 | 8 | m_MoneyRemark → m_MoneyRc | uistatic-stride | 只能 gap 声明 |
| 44 | 0x6fa0 | 0x6fa8 | 8 | m_SumProp → m_SumRc | uistatic-stride | 只能 gap 声明 |
| 45 | 0x7120 | 0x7180 | 96 | mb_OKRc → EOF | class-tail | 只能 gap 声明 |

## 2 分桶

| 桶 | 处数 | 字节 | 占洞字节 |
|---|---|---|---|
| ≤32B | 23 | 208 | 1.1% |
| 33–512B | 15 | 1784 | 9.6% |
| >512B | 7 | 16660 | 89.3% |
| 合计 | 45 | 18,652 | 100% |

>512B 的 7 处：0x111C(9516)、0x8A4(2164)、0x36A8(1512)、0x64BC(1172)、0x3C94(884)、0x400C(708)、0x5A4(704)，合计 16,660B；其中 6 处属 blob 区、1 处属 UIListBox 尺寸差。

## 3 根因归类

| 根因 | 处数 | 字节 | 判据 |
|---|---|---|---|
| blob-copy（整块清零/拷贝） | 19 | 15,376 | 0x58..0x44B8 按 0x1118 dword 整体处理 |
| blob-array-0x3650（400-dword 数组） | 2 | 1,592 | 0x3650..0x3C90 被 0x190 dword 清零覆盖 |
| uistatic-stride（152 vs 160 步长） | 16 | 128 | 每处 8B，紧随 UIStatic |
| uistatic-array（数组元素步长差） | 2 | 152 | UIStatic[5]/[14] 的 5×8 / 14×8 |
| uilistbox-size（真对象 1208B） | 1 | 1,172 | 0x6474 声明 72B，真 UIListBox 在 0x6104；size 直证=#129 |
| unannotated（无独立写点） | 2 | 120 | 0x55A0(80B)、0x6954(40B) |
| align-pad | 1 | 4 | 0x477C，UIFlexBar 前 |
| muidialog-tail | 1 | 12 | MUIDialog 0x5088+0x508=0x5590 |
| class-tail | 1 | 96 | 0x7120..0x7180 对象尾 |

### 3.1 指令级证据（≥10 条，覆盖最大 3 个洞）

| # | VA | 原文 | 说明 |
|---|---|---|---|
| E1 | 0x46DD19 | `b9 18 11 00 00 mov ecx,0x1118` | 0x1118 dword=4,400 个 |
| E2 | 0x46DD25 | `f3 ab rep stos DWORD PTR es:[edi],eax` | edi=[ebp+0x58]（0x46DD1E `lea ebx,[ebp+0x58]`）⇒ 清零 [0x58,0x44B8) |
| E3 | 0x46DD3A | `b9 18 11 00 00 mov ecx,0x1118` | 同尺寸 |
| E4 | 0x46DD41 | `f3 a5 rep movs` | 整块拷贝 4,400 dword ⇒ blob 语义 |
| E5 | 0x46D1A3 | `b9 90 01 00 00 mov ecx,0x190` | 400 dword |
| E6 | 0x46D1A8 | `f3 ab rep stos` | edi=[ebp+0x3650]（0x46D196 `lea edi,[ebp+0x3650]`）⇒ 0x3650..0x3C90 |
| E7 | 0x46D1AF | `8d bd d0 42 00 00 lea edi,[ebp+0x42d0]` | 另一块 0x190 dword ⇒ 0x42D0..0x4460 |
| E8 | 0x46D1B7 | `8d bd 90 3c 00 00 lea edi,[ebp+0x3c90]` | 再一块 0x190 dword ⇒ 0x3C90..0x42D0（与 E5/E6 连成 0x3650..0x42D0） |
| E9 | 0x46D320 | `8d 8e 04 61 00 00 lea ecx,[esi+0x6104]` | UIListBox 实例在 0x6104，不在 0x6474 |
| E10 | 0x46D32B | `e8 90 0c fd ff call 0x43dfc0` | 0x43DFC0=UIListBox ctor |
| E11 | 0x519D05 | `68 b8 04 00 00 push 0x4b8` | 分配 1208B 给 UIListBox |
| E12 | 0x519D27 | `e8 94 42 f2 ff call 0x43dfc0` | 同一对象构造 |
| E13 | 0x46D387 | `8d 8e 50 69 00 00 lea ecx,[esi+0x6950]` | 注解 `m_nCaptionOverlay=int`，实际此处构造对象（`0x46D392 call 0x4422e0`） |
| E14 | 0x46D3C7 | `8d 8e d0 6b 00 00 lea ecx,[esi+0x6bd0]` | 0x6BD0 处构造（0x43A770）——与注解 `m_PropAtt@0x6DB8` 不重合 |
| E15 | 0x46D21C | `8d 8e 74 48 00 00 lea ecx,[esi+0x4874]` | 注解 m_OutFrameT=UIStatic，实际构造用 0x43A770 而非 UIStatic ctor ⇒ 类型待裁 |
| E16 | 0x46D1C7 | `8d 8e e0 46 00 00 lea ecx,[esi+0x46e0]` | m_Frame@0x46E0 用 0x4422E0 构造（与 E13 同 ctor） |

> 说明：E9–E16 只证明“构造点/类型与注解不一致”，不证明正确名字；本卡零落地。

### 3.2 内联类型尺寸的 PAL3 直证状态（checklist3）

| 类型 | 注解尺寸 | 二进制实测/步长 | PAL3 直证状态 | 出处/缺证 |
|---|---|---|---|---|
| UIStatic | 152 (0x98) | 160 (0xA0) 步长（PropUI 5 个 + `m_Role[5]` + `m_ListGrid[14]`） | **有直证**：写点 +0x486C/0x4870（0x46EA84/0x46EA90）+ 160 步长 | #129/#121/#80 |
| UIParticle | 584 (0x248) | 无 PropUI 内联实例 | **无直证**（PropUI 不涉及；不参与本卡字节） | 缺：UIParticle 单独分配点探针 |
| UIListBox | 72 (0x48) | 1208 (0x4B8) | **有直证**：`0x519D05 push 0x4B8` + ctor 0x43DFC0 | #129（身份）/ #127（1288 无直证、步长反证） |
| MUIDialog | 1288 (0x508) | 0x5088..0x559C 跨 1300B，扣 12B 尾得 1288 | **证据不足**：全库无 `push 0x508`，注解 `evidence_level=unverified`，1288 是按下一成员 0x559C 反推 | 缺：MUIDialog `operator new(0x508)` 站点或 ctor 尾写点探针 |

## 4 可建模性判定与 #79 对齐

### 4.1 判定

- **能补成员（2 处，1,592B）**：0x36A8(1512) 与 0x3654(80) 是同一块 0x3650..0x3C90 的 400-dword 数组内部（E5/E6/E8）。可建 `unsigned int[400]`（语义未定，按规则名 `m_unk_0x3650`），一处成员闭合两块洞。但需先确认 `m_nBuyListCap@0x36A4` 落在这块数组内部是否合理（注解把 int 放在数组中间），否则先裁该成员。
- **只能 gap 声明（42 处，15,888B）**：
  - 19 处 blob-copy：整块清零/拷贝区，不拆成员；
  - 16 处 UIStatic 步长差 +2 处数组步长差：不是成员，是两个尺寸口径差（UIStatic 注解 152 vs 二进制步长 160，见 #129/#80）；
  - 2 处 unannotated（0x55A0 80B、0x6954 40B）：无独立写点；
  - align-pad/muidialog-tail/class-tail 各 1。
- **需先裁身份（1 处，1,172B）**：0x64BC 洞来自 `ml_ListProp@0x6474` 声明 UEListBox=72B；但 PropUI 的 UIListBox 构造在 0x6104（E9/E10），0x6474 无构造点。要先把 PropUI 的 inline UIListBox 实例位置裁清，再决定 0x6474 是什么。

### 4.2 与 #79 的 16 段对齐

| 本卡洞 | 落在 #79 段 | 说明 |
|---|---|---|
| #38 0x64BC(1172B) | 段1 ml_ListProp | #79 段1 记 1244B（0x6474..0x6950）；本洞是其内部尺寸缺口；#129 定 UIListBox 真 size=1208 ⇒ 0x6474+1208=0x692C，与 0x6950 差 36B（0x24），需并入身份裁决 |
| #39 0x6954(40B) | 段2 m_nCaptionOverlay | #79 已注“声明4B、与0x697C之间40B未注解”，本卡量化=40B |
| #40/#41/#42/#43/#44 各8B | 段8/9/10/11/13 | UIStatic 160 步长的尾 8B |
| #45 0x7120(96B) | 段16 mb_OKRc | #79 段16 记 112B（含16B声明+96B尾），本卡量化=96B |

段外 37 处（0x14C..0x645C）：**#79 未覆盖的原因是卡面范围 `[0x6474, 0x7180)`**，不是遗漏；其中 21 处在 blob 区（§3.1 E1–E4），13 处是 UIStatic/数组步长差。

## 5 复现

```bash
python3 tools/census_struct_holes.py --class PropUI   # 45 处/18652B
python3 - <<'PY'                                      # 逐洞表/分桶/根因（本卡 JSON）
import json;d=json.load(open('data/status/propui_holes_20261201.json'));print(d['root_cause_counts'])
PY
grep -n "46dd19\|46dd3a\|46d1a3\|46d1b7\|46d320\|519d05" data/status/_disasm_cache.txt
```
