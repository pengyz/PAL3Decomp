# MagicUI 44,652B（16 处）洞的逐洞定界与可建模性判定

- 卡片：#110（Task `tsk_01M8K8WTGVHXFSGF4S737P`），只读审计，零改注解。
- 数据：`data/status/struct_holes_20261125.json` 的 MagicUI 条目；注解 `data/annotations/structs/MagicUI.json`；反汇编 `data/status/_disasm_cache.txt`；反编译 `asm/pal3/decomp/MagicUI_*.json`。
- 产出：本文件 + `data/status/magicui_holes_20261130.json`（16 条逐洞记录，机器可读）。
- 结论快照：数组 0 处、结构 10 处、证据不足 6 处；`hole_bytes` 44,652B 与逐洞合计一致。

## 0. 口径

- 「洞」= 注解成员之间的未建模区间，`start`/`end` 为半开区间，`bytes = end - start`。
- 三态定义：
  - **可建模为数组**：能给出连续访问/连续排布证据 + 元素个数来源，缺口正好等于「数组元素尺寸被低估」的部分。
  - **可建模为标量/结构**：缺口属于某个具体类型对象的尾部（该类型尺寸被低估），有跨类旁证或访问证据。
  - **证据不足**：拿不出上述任一形态的充分证据，保持洞不建模。
- 证据等级沿用项目规则：A = 指令中的直接证据；B = 跨类连续排布/PDB 闭合/反编译常量；C = 仅算术或推断。

## 1. 结论

1. **是真洞，但不是 arena。** 16 处没有统一的「基址 + 固定步长」连续访问形态；把 671,888B 那种 arena 模型套到 MagicUI 上不成立。
2. **也不能整块按「缺口 ÷ 元素个数」闭合。** 机器码直接否证了三处摊法：
   - `m_Role`（`m_RoleState[5]`）：`0x48a141 mov DWORD PTR [esi+0x323d8],edi` 写的是 `m_Role[4].m_F.m_mouseoff`，对应 `0x2d930 + 4×4132 + 0x98c + 0x8c` ⇒ 元素尺寸就是注解的 4132，不是 4292。800B 缺口不是元素补齐。
   - `m_RoleSkill`（`SkillData[7][5]`）：`MagicUI_UpdateViewListItems` 里 `v67 += 75`（dword）⇒ 技能记录步长 300B，不是 260，也不是 932B。
   - `m_parRainbow`（`UIParticle[8][5]`）：`MagicUI_InitUILayout` 里 `v5 += 344` 循环 8 次 ⇒ 二进制按 344B 步进，与 592B/元素的摊法冲突。
3. **可建模的只有「类型尺寸被低估」两族**：UIListBox 的 7 个 1,216B 尾区（72→1288，单对象尺寸，不是下标数组）与 MUIDialog 的 3 个 96B 尾区（1288→1384）。其余 6 处维持真洞。

## 2. 逐洞表

| 洞 | start | end | bytes | 前一成员 | 后一成员 | 三态 | 建模 |
|---|---|---|---:|---|---|---|---|
| H00 | 0x25d8 | 0xa544 | 32,620 | m_RoleSkill `SkillData[7][5]`@0x24c | pStateUI `StateUI*`@0xa544 | 证据不足 | — |
| H01 | 0xbe6c | 0xbecc | 96 | m_DlgEx `MUIDialog`@0xb964 | m_btnPar `UIParticle[16][7]`@0xbecc | 可建模为结构 | MUIDialog 1288→1384 |
| H02 | 0x1be4c | 0x1c1cc | 896 | m_btnPar `UIParticle[16][7]`@0xbecc | m_btnPar2 `UIParticle[16][7]`@0x1c1cc | 证据不足 | — |
| H03 | 0x2c14c | 0x2c4cc | 896 | m_btnPar2 `UIParticle[16][7]`@0x1c1cc | m_btnParRc `tagRECT[7]`@0x2c4cc | 证据不足 | — |
| H04 | 0x2ca58 | 0x2cab8 | 96 | m_Dlg `MUIDialog`@0x2c550 | m_Msg `MUIDialog`@0x2cab8 | 可建模为结构 | MUIDialog 1288→1384 |
| H05 | 0x2cfc0 | 0x2d020 | 96 | m_Msg `MUIDialog`@0x2cab8 | m_DlgMsg `DLG_MSG`@0x2d020 | 可建模为结构 | MUIDialog 1288→1384 |
| H06 | 0x329e4 | 0x32d04 | 800 | m_Role `m_RoleState[5]`@0x2d930 | m_Ctrlbtn `UIButton[7]`@0x32d04 | 证据不足 | — |
| H07 | 0x336b4 | 0x33b74 | 1,216 | ml_SpeList `UIListBox`@0x3366c | ml_FengList `UIListBox`@0x33b74 | 可建模为结构 | UIListBox 72→1288 |
| H08 | 0x33bbc | 0x3407c | 1,216 | ml_FengList@0x33b74 | ml_LeiList@0x3407c | 可建模为结构 | 同上 |
| H09 | 0x340c4 | 0x34584 | 1,216 | ml_LeiList@0x3407c | ml_ShuiList@0x34584 | 可建模为结构 | 同上 |
| H10 | 0x345cc | 0x34a8c | 1,216 | ml_ShuiList@0x34584 | ml_HuoList@0x34a8c | 可建模为结构 | 同上 |
| H11 | 0x34ad4 | 0x34f94 | 1,216 | ml_HuoList@0x34a8c | ml_TuList@0x34f94 | 可建模为结构 | 同上 |
| H12 | 0x34fdc | 0x3549c | 1,216 | ml_TuList@0x34f94 | ml_SuangList@0x3549c | 可建模为结构 | 同上 |
| H13 | 0x354e4 | 0x359a4 | 1,216 | ml_SuangList@0x3549c | m_TopFrame `UIStatic`@0x359a4 | 可建模为结构 | 同上 |
| H14 | 0x3b614 | 0x3b754 | 320 | m_parRainbow `UIParticle[8][5]`@0x35ad4 | m_parRise `UIParticle[8][5]`@0x3b754 | 证据不足 | — |
| H15 | 0x41294 | 0x413d4 | 320 | m_parRise `UIParticle[8][5]`@0x3b754 | m_parRc `tagRECT[5]`@0x413d4 | 证据不足 | — |

合计：32,620 + 96×3 + 896×2 + 800 + 1,216×7 + 320×2 = **44,652**，与 registry `hole_bytes` 一致。

## 3. 两族可建模证据

### 3.1 UIListBox 7×1,216B（H07–H13）

- 7 个列表成员基址严格按 0x508 递增：`0x3366c, 0x33b74, 0x3407c, 0x34584, 0x34a8c, 0x34f94, 0x3549c`（后一成员 `m_TopFrame`@0x359a4 = 0x3549c+0x508）。注解 UIListBox 尺寸为 72（base UIWnd@0），尾区 1,216B = 1288−72。
- 二进制确实把这些对象当 1288B 的 UIListBox 使用：`MagicUI::InitUILayout` 默认分支里
  `0x486af5 lea ecx,[esi+0x33c18]`（= ml_FengList 0x33b74 + 0xA4）、
  `0x486b05 lea ecx,[esi+0x33cb0]`（+316 = 0x13C），位移 164/316 都落在 1288B 之内、72B 之外。
- 元素个数来源：7 个相邻 `UIListBox` 成员各占 1 个对象、类内**没有下标访问**，因此不按数组建模；落地形态是「UIListBox 类型尺寸改 1288」，7 个成员的偏移顺延。故三态归「可建模为结构」，不归「可建模为数组」。

### 3.2 MUIDialog 3×96B（H01/H04/H05）

- 三处相邻成员间距都是 1384：`m_DlgEx→m_btnPar`、`m_Dlg→m_Msg`、`m_Msg→m_DlgMsg`。
- 跨类旁证（同一 96B 尾区在别的类重复出现）：`Comp_DonateUI.json` 3 对、`MainEquipUI.json` 2 处、`CG_UI.json` 6 对，相邻 MUIDialog 成员间距均为 1384，而注解 MUIDialog=1288。
- 缺 A 级：这 96B 内部没有找到类内直接位移访问；因此判 B 级，落地前应补一次 IDA xref/运行期确认。

## 4. 为什么其余 6 处不建模

- **H00（32,620B）**：`SkillData` 二进制步长 300B（`UpdateViewListItems` 里 `v67 += 75` dword 循环 8 次），35 个元素也只补 35×40=1,400B；其余 31,220B 没有任何类内访问。真洞，且不是单一数组尾部。
- **H02/H03（各896B）**：`InitUILayout` 的粒子循环 `v5 += 344`（8 次）与 `[16][7]` 共 112 元素、间距 (0x1c1cc−0xbecc)/112=592 冲突；无法确定元素真尺寸，不摊。
- **H06（800B）**：机器码 `0x48a141 mov [esi+0x323d8],edi` 证明 `m_Role[4]` 按 4132 步长访问（若 4292 应为 0x32658），所以 800B 不是 m_RoleState 的尾部。
- **H14/H15（各320B）**：同 H02/H03 的 344 vs 592 冲突。

## 5. 先动哪 3 个洞

1. **H07（ml_SpeList 尾区）**：7 个同族里最靠前，落地后 H08–H13 是同一改动的复制，单位收益最高；证据 = 0x508 连续排布 + `0x486af5/0x486b05` 的列表内部位移。
2. **H04（m_Dlg 尾区）**：MUIDialog 1288→1384 一次性解决 3 处 96B（H01/H04/H05 同族），且有 6 类跨类间距旁证。
3. **H14（m_parRainbow 尾区）**：先做一次专门的步长取证（344 vs 592），定谳后同时解决 H02/H03/H14/H15 四处；在步长定谳前**不要**动。

排序理由：先动「一族一次改、证据已够」的，再动「一次取证解决四洞」的；H00/H06 各自独立且无访问证据，留到最后单独立项。

## 6. binary_size 与 240B 残差

- `data/annotations/structs/MagicUI.json`：`binary_size=267300=0x41424`；末成员 `m_parRc tagRECT[5]@0x413d4`，5×16=80，结束正好 0x41424 ⇒ 注解自身闭合，无残差。
- `data/status/struct_holes_20261125.json` 的 MagicUI `size` 也是 267300。
- 此前卡面提到的「现有 267540、差 240B」来自过期 IDB 读数；当前两处真值都是 267300，240B 差不存在，不需要在本次审计里解释成员。

## 7. 复算命令

```bash
cd /home/peng/workspace/PAL3Decomp
python3 - <<'PY'
import json
reg=json.load(open('data/status/struct_holes_20261125.json'))['classes']
e=[x for x in reg if x['cls']=='MagicUI'][0]
out=json.load(open('data/status/magicui_holes_20261130.json'))
assert sum(h['bytes'] for h in out['holes'])==e['hole_bytes']==44652
assert len(out['holes'])==16
assert out['summary']=={'modelable_array':0,'modelable_struct':10,'insufficient':6}
print('ok', out['summary'], e['hole_bytes'])
PY
```

关键机器码复核：

```bash
cd /home/peng/workspace/PAL3Decomp
grep -n "48a141" data/status/_disasm_cache.txt    # m_Role[4] 写 0x323d8（步长 4132）
grep -n "486af5\|486b05" data/status/_disasm_cache.txt  # ml_FengList +0xA4 / +0x13C
python3 -c "import json;d=json.load(open('asm/pal3/decomp/MagicUI_UpdateViewListItemsvoid_0048b8f0.json'))['decompiled_c'];print([l for l in d.splitlines() if 'v67 += 75' in l])"
```

## 8. 没覆盖的

- H00 的 31,220B 未定位内容：需要 IDA xref 或运行期断点；本卡只读，没有做。
- H02/H03/H14/H15 的 344 vs 592 冲突未定谳：需要单独一张卡做粒子步长取证（建议先看 `m_parRainbow[5][4]` 的循环边界与 `sub_445E50` 的参数语义）。
- MUIDialog 的 96B 尾区缺 A 级访问，落地前建议补一次 IDB 结构体回读。
