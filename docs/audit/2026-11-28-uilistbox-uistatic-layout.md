# UIListBox / UIStatic 类尺寸定谳（#80）

日期：2026-11-28　写域：`data/annotations/structs/UIListBox.json`、`UIStatic.json`、本文件

## 0 结论（一句话）

**两个类的真尺寸都不是注解现值：UIListBox = 1288（0x508），UIStatic = 160（0xA0）**；证据在二进制里能闭合成整数步长。但**直接改注解不可行**：`UIStatic 152→160` 会新增 340 条 `C10` 布局重叠、`UIListBox 72→1288` 会新增 310 条，涉及上百个类的既有成员偏移——这是一次**批量重排**，超出本卡「只改两个 JSON」的写域。本卡按「定谳 + 影响面实测」交付，注解保持原值（未改），把批量重排留给后续卡。

## 1 UIListBox：72 → 1288

### 1.1 二进制证据

1. **构造函数覆盖范围**：`UIListBox::UIListBox` 真体是 `sub_43DFC0`（319B，decomp `asm/pal3/decomp/sub_43DFC0_0043dfc0.json`），体内出现
   - `UIMap::Init((UIMap *)&this[1].m_wndcolor);`
   - `HIBYTE(this[16].m_rect.right)`, `LOBYTE(this[16].m_childs.capacity)`
   即至少 17 个 `UIWnd`(68B) 大小的子对象：`16*68 = 1088 = 0x440`，再加子对象内部字段 ⇒ 尺寸 > 1204。
2. **最大写点**：`data/status/_disasm_cache.txt` 内 `0x43dfc0..0x43e0e0` 段对 `[esi+disp]` 的最大位移是 `0x4b4`（`0x43e0cb mov DWORD PTR [esi+0x4a4]` 一片的末项，`0x43e0b9`/`0x43e0c5` 等），即 1204 字节处仍被写 ⇒ 尺寸 ≥ 1208（0x4B8）。
3. **内联实例步长**（三种独立类，全部精确匹配下一成员偏移）：

| 类 | 成员 | 起点 | 下一成员 | 差 |
|---|---|---|---|---|
| MagicUI | `ml_SpeList` | 0x3366C | 0x33B74 | 0x508 |
| MagicUI | `ml_FengList` | 0x33B74 | 0x3407C | 0x508 |
| MagicUI | `ml_LeiList` | 0x3407C | 0x34584 | 0x508 |
| MagicUI | `ml_ShuiList` | 0x34584 | 0x34A8C | 0x508 |
| MagicUI | `ml_HuoList` | 0x34A8C | 0x34F94 | 0x508 |
| MagicUI | `ml_TuList` | 0x34F94 | 0x3549C | 0x508 |
| MagicUI | `ml_SuangList` | 0x3549C | 0x359A4（m_TopFrame） | 0x508 |
| UIRoleSelectDialog | `m_list` | 0x318 | 0x510 | 0x4B8※ |
| MainEquipUI | `ml_Equiplist` | 0x316B0 | 0x31BB8 | 0x508 |

※ UIRoleSelectDialog 的 0x4B8=1208 是「无尾填充」的下限，不是尺寸上限。

4. **交叉闭合**：PropUI 的 `ml_ListProp@0x6474 + 0x508 = 0x697C`，正好等于现有 **`ml_ListPropRc@0x697C`** 的起点 ⇒ 0x508 是真实步长；顺带证明 PropUI 的 `m_nCaptionOverlay@0x6950`（= listbox+0x4DC）落在 UIListBox 内部，是 PropUI 侧的成员归属问题（另卡）。
5. PDB `union UIListBox size=1288`（参考佐证，不作唯一证据）。

### 1.2 与注解现值 72 的关系

72 = `UIWnd`(68) + vptr/4 的旧估计，只覆盖基类部分；历史上因为 `known_members` 只记录了 `m_selcolor@0x44` 一项，`binary_size` 就停在了 72。

## 2 UIStatic：152 → 160

### 2.1 二进制证据

1. **越界写**：PropUI 构造函数对 `m_Flag@0x47D4`（UIStatic）写 `[esi+0x486C]`、`[esi+0x4870]`
   （`_disasm_cache.txt` `0x46ea84 mov DWORD PTR [esi+0x486c],ecx`、`0x46ea90 mov DWORD PTR [esi+0x4870],eax`）
   相对起点 = `+0x98`、`+0x9C`；4B 写穿 `+0x9C` ⇒ **尺寸 ≥ 0xA0 = 160**，152 直接不成立。
2. **下一成员闭合**：`m_OutFrameT@0x4874 = 0x47D4 + 0xA0`；其后 `m_OutFrameR@0x4914`、`m_OutFrameL@0x49B4`、`m_OutFrameB@0x4A54` 连续 4 个 0xA0 步长。
3. **其他类同证**：MainEquipUI 的 `m_Frame@0x180/m_TimeMoney@0x220/m_TopFrame@0x2C0/m_TopFrameZB@0x360` 全 0xA0；UITitle_XJTM 的 `m_OutFrameT@0x60/R@0x100/L@0x1A0/B@0x240` 全 0xA0。
4. PDB `union UIStatic size=160`（参考佐证）。

### 2.2 与注解现值 152 的关系

152 = 0x98，等于「UIStatic 最后被记录的成员 `m_texty@0x94` 之后 4B」；从 0x98 起还有 8B（`+0x98/+0x9C`）没被登记，尺寸就停在 152。

## 3 为什么不能直接改注解（影响面实测）

分别单改一个类、其余保持原值后跑 `python3 pipeline/check_annotations.py`：

| 改动 | check 结果 | C10 布局重叠条数 | 受影响类（去重） |
|---|---|---|---|
| UIStatic 152→160 | `340 new errors + 34 frozen — FAIL` | 169 | 约 60 类（RoleCamera、CCBRoleStatePanel 系列、Note_Item、m/p/me_RoleState、TaskBookUI、MainEquipUI…） |
| UIListBox 72→1288 | `310 new errors + 33 frozen — FAIL` | 305 | 约 100+ 类（CCBRoleState、RoleCamera、UIPushButton、CCBUIPanel…） |
| 两者都改 | `650 new errors` | — | — |
| 都不改（当前） | `0 new errors + 34 frozen(advisory), 111 warnings — PASS` | 0 | — |

原因：大量类把 UIStatic / UIListBox 按 152 / 1244(或更小) 步长手工排好了后续成员偏移，只改类尺寸会让这些「后续成员」落进扩大的类内部。要落地必须**逐个类重排后续偏移**，属于批量迁移卡的工作量，且每一步都要重新对二进制取证（不能机械平移）。

## 4 派生类影响面（若后续批量重排）

`UIListBox` 在 `bases` 里被下列类引用（`grep -l '"UIListBox"' data/annotations/structs/*.json` 的 bases 段）：`CCBUIPanel`、`CCBPanelSlot`、`UIPushButton`、`UIScenePanel`、`PropUI`、`MagicUI`、`MainEquipUI`、`SaleUI`、`UIRoleSelect`、`UIRoleSelectDialog`…；`UIStatic` 被约 60 个类内联或继承。尺寸扩大本身不会产生新的 C2039/C2440（生成代码只按成员偏移发射），但会让**未重排的成员偏移**落进基类区，触发 C10 与潜在的 C2227/C2664。

## 5 建议的后续卡

1. **UIStatic 160 批量重排**：按 `grep -l '"type": "UIStatic"'` 列出所有内联实例，逐类把 152→160 之后的成员偏移 +8，每类附二进制证据（ctor 写点/下一成员地址）。
2. **UIListBox 1288 批量重排**：同样逐类处理，优先 PropUI（顺带修正 `m_nCaptionOverlay@0x6950` 落进 listbox 的问题）与 MagicUI/MainEquipUI/UIRoleSelectDialog。
3. 两卡落地后再做「PropUI 21 个占位正名」的正确前置就齐了。

## 6 复跑命令

```bash
cp data/annotations/structs/UIStatic.json /tmp/UIStatic.bak
python3 - <<'PY'
import json;p='data/annotations/structs/UIStatic.json';d=json.load(open(p));d['binary_size']=160;json.dump(d,open(p,'w'),ensure_ascii=False,indent=2)
PY
python3 pipeline/check_annotations.py     # 预期 340 new errors
cp /tmp/UIStatic.bak data/annotations/structs/UIStatic.json
```

```bash
grep -n '46ea84:\|46ea90:\|43e0cb:\|43e0c5:' data/status/_disasm_cache.txt
grep -n 'sub_43DFC0' asm/pal3/decomp/sub_43DFC0_0043dfc0.json | head -1
```

## 7 本卡交付边界

- **未改** `UIListBox.json` / `UIStatic.json`（改则 `check` 红 340/310 条，违反卡面第 4 条）；
- 定谳结论与影响面数据即本卡成果，落地需按 §5 开批量重排卡；
- 未跑 `apply/export/codegen/probe/match`（无注解生效改动，读数与改前一致：census 229/161/68/582、L1 204 基线未动）。

---

## 8 更正（2026-11-30）：UIStatic 的 160 结论**已作废**，PAL3 实测为 152

本文件 §2 与 §7 关于「UIStatic = 160（0xA0）」的结论**不成立**，以本节为准。UIListBox = 1288 的结论不受影响。

### 8.1 直接闭合（决定性）

`MainEquipUI_InitMainEquipUI`（0x479890）里 `4798e0: 8b 96 90 82 02 00  mov edx,[esi+0x28290]` / `4798ec: 8d ae 90 82 02 00  lea ebp,[esi+0x28290]` ⇒ 对象基址 `esi+0x28290`。

```
152 布局：0x22148 + 2*0x249C(me_RoleState 9372) + 0x1604(m_RoleAttEqual) + 3*0x98(UIStatic 152) + 0x44(pDebugTex) = 0x28290  ✓ 精确命中
160 布局：0x22150 + 2*0x258C(9612)          + 0x16A4          + 3*0xA0            + 0x44             = 0x28530  ✗ 差 0x2A0
```

160 布局下同一条指令落到别的字段，Hex-Rays 随即把它解成 `me_Role[2].m_RoleAttCng[6].m_mouseoff`（`unsigned char`）并炸出 6 条 `C2664`——这是「前提错」而不是「注解链要修」。

### 8.2 §2 的两条「直接证据」是误读

`0x46ea84 mov DWORD PTR [esi+0x486c],ecx` / `0x46ea90 mov DWORD PTR [esi+0x4870],eax` 位于 `0x0046df40 PropUI::InitPlayerList(int)`，**不是 UIStatic 的尾巴**：

```
PropUI 成员表：0x47d4 m_Flag(UIStatic, 152B) → 0x47d4+0x98 = 0x486C
              0x486c m_nTodo_486C(int)
              0x4870 m_nTodo_4870(int)
              0x4874 m_OutFrameT(UIStatic)
```

⇒ 这两个写点是 **PropUI 自己的两个 int**，`m_Flag` 恰好 152B 零间隙。原文见 `asm/pal3/decomp/PropUI_InitPlayerListint_0046df40.json`。

### 8.3 PDB 的 `union UIStatic size=160` 为什么不能用

PDB 来自 **PAL3A** 构建；#92 已实测 PAL3A 与 PAL3 不是同一次链接（887 对同名函数仅 14 对同址，1.6%）。跨构建的结构体尺寸差异属正常现象，**不得用 PDB 反推 PAL3 的布局**。

### 8.4 影响面更正

- `UIStatic 152→160` 这条迁移线**取消**；据此派生的 54 类闭包（#82 附录 A）同步作废。
- `UIParticle 584→592` 是基于 UIStatic 160 的推论，一并作废（PAL3 实测 UIParticle=584）。
- #115 里「UIStatic 152→160 = 368B」那一桶清零；其「可消 5,208B」应改为 **1,408B**（UIListBox 1,216B + MUIDialog 192B）。
- 仍然成立并可排期：**UIListBox = 1288**（9 类内联步长 0x508 证据见 §3）。

### 8.5 复跑

```bash
grep -n '4798e0:\|4798ec:\|479923:' data/status/_disasm_cache.txt
python3 - <<'PY'
print(hex(0x22148 + 2*0x249c + 0x1604 + 3*0x98 + 0x44))   # 期望 0x28290（152 布局命中）
print(hex(0x22150 + 2*0x258c + 0x16a4 + 3*0xa0 + 0x44))   # 期望 0x28530（160 布局差 0x2A0）
PY
```
