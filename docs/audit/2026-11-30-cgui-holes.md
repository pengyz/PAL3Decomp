# CG_UI 18,492B（31 处）洞的逐洞定界

- 卡片：#112（Task `tsk_01M8K8ZV3J7GY3WFWY75R3`），只读审计，零改注解。
- 数据：`data/status/struct_holes_20261125.json` 的 CG_UI 条目；注释 `data/annotations/structs/CG_UI.json`；PDB `data/pdb/pdb_export.json`；反汇编 `data/status/_disasm_cache.txt`；反编译 `asm/pal3/decomp/`。
- 产出：本文件 + `data/status/cg_ui_holes_20261130.json`（31 条逐洞记录）。
- 结论快照：31 处全部是「类型尺寸被低估」型，数组 0 处、结构 31 处、证据不足 0 处；合计 18,492B 与 registry `hole_bytes` 一致。

## 0. 口径与证据边界

- 三态定义同 #110：「可建模为数组」需连续索引指令+元素个数来源；「可建模为结构」指缺口属于某个对象尾部、由类型尺寸低估产生；「证据不足」指无法归入前两态。
- **证据边界（重要）**：CG_UI 在本仓**没有反编译函数、没有注解方法**——`asm/pal3/decomp/*.json` 共 3,584 个文件，签名/函数名含 `CG_UI` 的 0 个；`asm/pal3/function_identity.json` 中 `CG_UI` 0 命中。因此本卡所有洞只能给到 **B 级**（PDB 类布局 + 跨类相邻成员闭合），给不出类内指令级 A 级证据。这是卡面「证据指令 VA+原文」在本类的客观缺口，已在每条 JSON 里写明「无 CG_UI 函数可查」。
- 本报告引用的跨类闭合都可复算：脚本遍历 `data/annotations/structs/*.json` 的 `known_members`，比较相邻偏移差。

## 1. 结论

1. **31 处不是散洞，而是 5 类类型尺寸低估的残差**：
   - UIStatic 152→**160**（0xA0）：20 个独立 8B 尾区 + 1 个 `UIStatic[5]` 的 40B 尾区；
   - MUIDialog 1288→**1384**（0x568）：7 个 96B 尾区；
   - `m_pHP` 由 `UIStatic *` 改为 **UIStatic 值成员**：156B = 160−4；
   - UISceneMap 1012→**1208**（0x4B8）：196B 尾区；
   - 尾部缺成员 **`st_Manager m_PropData`@0x55d4**：17,268B 落在该成员内部。
2. **PDB 与本仓注解的差异正好解释全部残差**：PDB `UIStatic=160`、`MUIDialog=1384`、`UISceneMap=1208`、`st_Manager=17504`；注解分别是 152/1288/1012（st_Manager 注解 244 是另一用法，见 §3 末）。
3. **`binary_size` 当前 39,240 截断在 m_PropData 内部**：PDB 类尾为 `bUseKeyLocked@39476`、`m_nPropNum@39480`、`m_dwCurPropID@39500`，size **39,504**（0x9A50）；差 264B。

## 2. 逐洞表

| 洞 | start | end | bytes | 前一成员 | 后一成员 | 三态 | 建模 |
|---|---|---|---:|---|---|---|---|
| H01 | 0x204 | 0x20c | 8 | m_OutFrameT@0x16c `UIStatic` | m_OutFrameR@0x20c | 可建模为结构 | UIStatic 152→160（每个对象的 8B 尾区） |
| H02 | 0x2a4 | 0x2ac | 8 | m_OutFrameR@0x20c `UIStatic` | m_OutFrameL@0x2ac | 可建模为结构 | UIStatic 152→160（每个对象的 8B 尾区） |
| H03 | 0x344 | 0x34c | 8 | m_OutFrameL@0x2ac `UIStatic` | m_OutFrameB@0x34c | 可建模为结构 | UIStatic 152→160（每个对象的 8B 尾区） |
| H04 | 0x3e4 | 0x3ec | 8 | m_OutFrameB@0x34c `UIStatic` | m_pTime@0x3ec | 可建模为结构 | UIStatic 152→160（每个对象的 8B 尾区） |
| H05 | 0x484 | 0x48c | 8 | m_pTime@0x3ec `UIStatic` | m_pMoney@0x48c | 可建模为结构 | UIStatic 152→160（每个对象的 8B 尾区） |
| H06 | 0x524 | 0x52c | 8 | m_pMoney@0x48c `UIStatic` | m_pTools@0x52c | 可建模为结构 | UIStatic 152→160（每个对象的 8B 尾区） |
| H07 | 0x5c4 | 0x5cc | 8 | m_pTools@0x52c `UIStatic` | m_pItems@0x5cc | 可建模为结构 | UIStatic 152→160（每个对象的 8B 尾区） |
| H08 | 0x127c | 0x1284 | 8 | m_pName@0x11e4 `UIStatic` | m_pPrice@0x1284 | 可建模为结构 | UIStatic 152→160（每个对象的 8B 尾区） |
| H09 | 0x131c | 0x1324 | 8 | m_pPrice@0x1284 `UIStatic` | m_pHurt@0x1324 | 可建模为结构 | UIStatic 152→160（每个对象的 8B 尾区） |
| H10 | 0x13bc | 0x13c4 | 8 | m_pHurt@0x1324 `UIStatic` | m_pInfo@0x13c4 | 可建模为结构 | UIStatic 152→160（每个对象的 8B 尾区） |
| H11 | 0x145c | 0x1464 | 8 | m_pInfo@0x13c4 `UIStatic` | m_pBuy@0x1464 | 可建模为结构 | UIStatic 152→160（每个对象的 8B 尾区） |
| H12 | 0x17ac | 0x17b4 | 8 | m_pProp@0x1714 `UIStatic` | m_pProps@0x17b4 | 可建模为结构 | UIStatic 152→160（每个对象的 8B 尾区） |
| H13 | 0x2164 | 0x218c | 40 | m_pPropsNum@0x1e6c `UIStatic[5]` | m_pHP@0x218c | 可建模为结构 | UIStatic[5] 5×8B 尾区（1e6c..218c 内 5 个元素各差 8） |
| H14 | 0x2190 | 0x222c | 156 | m_pHP@0x218c `UIStatic *` | m_pBossHP@0x222c | 可建模为结构 | m_pHP 由 UIStatic* 改为 UIStatic 值成员（4→160，156=160−4） |
| H15 | 0x24ac | 0x24b4 | 8 | m_pRoleFace@0x2414 `UIStatic` | m_pBossFace@0x24b4 | 可建模为结构 | UIStatic 152→160（每个对象的 8B 尾区） |
| H16 | 0x254c | 0x2554 | 8 | m_pBossFace@0x24b4 `UIStatic` | m_pTimeBackground@0x2554 | 可建模为结构 | UIStatic 152→160（每个对象的 8B 尾区） |
| H17 | 0x25ec | 0x25f4 | 8 | m_pTimeBackground@0x2554 `UIStatic` | m_pTimeHunDigit@0x25f4 | 可建模为结构 | UIStatic 152→160（每个对象的 8B 尾区） |
| H18 | 0x26a8 | 0x26b0 | 8 | m_pTimeHunDigit@0x25f4 `UIStaticRM` | m_pTimeTenDigit@0x26b0 | 可建模为结构 | UIStatic 152→160（每个对象的 8B 尾区） |
| H19 | 0x2764 | 0x276c | 8 | m_pTimeTenDigit@0x26b0 `UIStaticRM` | m_pTimeSinDigit@0x276c | 可建模为结构 | UIStatic 152→160（每个对象的 8B 尾区） |
| H20 | 0x2820 | 0x2828 | 8 | m_pTimeSinDigit@0x276c `UIStaticRM` | m_pResult@0x2828 | 可建模为结构 | UIStatic 152→160（每个对象的 8B 尾区） |
| H21 | 0x28c0 | 0x28c8 | 8 | m_pResult@0x2828 `UIStatic` | m_pWinAnswer@0x28c8 | 可建模为结构 | UIStatic 152→160（每个对象的 8B 尾区） |
| H22 | 0x2dd0 | 0x2e30 | 96 | m_pWinAnswer@0x28c8 `MUIDialog` | m_pLoseAnswer@0x2e30 | 可建模为结构 | MUIDialog 1288→1384（96B 尾区） |
| H23 | 0x3338 | 0x3398 | 96 | m_pLoseAnswer@0x2e30 `MUIDialog` | m_pNoMoneyMsg@0x3398 | 可建模为结构 | MUIDialog 1288→1384（96B 尾区） |
| H24 | 0x38a0 | 0x3900 | 96 | m_pNoMoneyMsg@0x3398 `MUIDialog` | m_pSurpassMsg@0x3900 | 可建模为结构 | MUIDialog 1288→1384（96B 尾区） |
| H25 | 0x3e08 | 0x3e68 | 96 | m_pSurpassMsg@0x3900 `MUIDialog` | m_pAccountMsg@0x3e68 | 可建模为结构 | MUIDialog 1288→1384（96B 尾区） |
| H26 | 0x4370 | 0x43d0 | 96 | m_pAccountMsg@0x3e68 `MUIDialog` | m_pOverGameMsg@0x43d0 | 可建模为结构 | MUIDialog 1288→1384（96B 尾区） |
| H27 | 0x48d8 | 0x4938 | 96 | m_pOverGameMsg@0x43d0 `MUIDialog` | m_pExitDlg@0x4938 | 可建模为结构 | MUIDialog 1288→1384（96B 尾区） |
| H28 | 0x4e40 | 0x4ea0 | 96 | m_pExitDlg@0x4938 `MUIDialog` | m_ComboBuffer@0x4ea0 | 可建模为结构 | MUIDialog 1288→1384（96B 尾区） |
| H29 | 0x52a4 | 0x5368 | 196 | m_SceneMap@0x4eb0 `UISceneMap` | m_Exit@0x5368 | 可建模为结构 | UISceneMap 1012→1208（196B 尾区） |
| H30 | 0x55b0 | 0x55b8 | 8 | m_pCombo@0x5518 `UIStatic` | m_mouseon@0x55b8 | 可建模为结构 | UIStatic 152→160（每个对象的 8B 尾区） |
| H31 | 0x55d4 | 0x9948 | 17,268 | m_bRenderBuyUI@0x55d0 `unsigned char` | EndOfClass | 可建模为结构 | 缺成员 st_Manager m_PropData@0x55d4（PDB 17504B），当前 binary_size 39240 落在该成员内部 |

合计：18,492B，与 registry `hole_bytes` 一致。

## 3. 为什么判「结构」而不是「数组」

- 20 个 8B 洞：每个都紧跟一个 UIStatic 成员，下一个成员在 +0xA0 处；差额恒 8 = 160−152。这是**单对象尺寸**问题，不是数组。类型级 A 级锚点：`0x46ea84 mov DWORD PTR [esi+0x486c],ecx`、`0x46ea90 mov DWORD PTR [esi+0x4870],eax`（相对 `m_Flag@0x47D4` 为 +0x98/+0x9C，4B 写穿 +0x9C ⇒ 尺寸 ≥0xA0，152 不成立；见 `docs/audit/2026-11-28-uilistbox-uistatic-layout.md:45-49`）。
- 0x2164–0x218c（40B）：`m_pPropsNum UIStatic[5]` 从 0x1e6c 起，5×152=760 结束于 0x2164，而下一成员在 0x218c；差 40=5×8，是**数组元素尺寸**被低估，不是新增数组。
- 7 个 96B 洞：`m_pWinAnswer` … `m_pExitDlg` 七个 MUIDialog 连续排布，间距恒 0x568=1384；差额 96=1384−1288。
- 156B 洞：`m_pHP` 注为 `UIStatic *`（4B），下一成员 `m_pBossHP` 在 +0xA0；若 `m_pHP` 是 UIStatic 值成员则间距恰为 160，PDB 也记 `UIStatic`（非指针）。
- 196B 洞：`m_SceneMap UISceneMap` 注 1012，`0x4eb0+1208=0x5368=m_Exit` 恰闭合。
- 17,268B 尾区：PDB `m_PropData st_Manager@0x55d4`；`DealData.json` 的 `m_ManagerData st_Manager@0xc72dc` 间距恰 17,504，证明 st_Manager 真尺寸 17,504（不是注解的 244——那是 PropUI 的 `m_PropData` 间距 268 的另一种用法，不能拿来反推 CG_UI）。

## 4. 与 binary_size、跨类内联步长的关系

- **会影响类尺寸**：CG_UI 当前 39,240 若按 PDB 修到 39,504（+264），类内偏移不变（成员仍在原位），但类尾 3 个成员可见。
- **有跨类内联步长依赖吗**：注解里没有 `CG_UI` 值成员（只有 `CG_Entry.json` 的 `CG_UI *`），所以当前无内联步长依赖；落地前若 `CG_Entry` 数组按 39,240 计算步长，要复算。
- **不影响**其他类：本卡零改注解，以上只是落地影响评估。

## 5. 先动哪 3 个洞、为什么

1. **第一优先不是单个洞，而是一次性把 UIStatic 152→160**：它同时消掉 20 个 8B 洞与 40B 的数组尾区，共 200B；CG_UI 的 22 个 UIStatic 成员全部顺延，是「一族一次改」。
2. **MUIDialog 1288→1384**：一次消掉 7×96=672B，且 MagicUI/Comp_DonateUI/MainEquipUI/TaskBookUI 都有同型需求，属于可合并的全局类型修正。
3. **尾部 m_PropData + binary_size 39,240→39,504**：先补成员再改类尺寸，否则尾部 3 个成员仍无处安放；这一步依赖前两步先落（偏移会变），所以排第三。

不建议先动 `m_pHP`（156B）与 `UISceneMap`（196B）：它们各自独立、面小，等前三步落地后一起复核偏移即可。

## 6. 复算命令

```bash
cd /home/peng/workspace/PAL3Decomp
python3 - <<'PY'
import json
reg=[x for x in json.load(open('data/status/struct_holes_20261125.json'))['classes'] if x['cls']=='CG_UI'][0]
out=json.load(open('data/status/cg_ui_holes_20261130.json'))
assert sum(h['bytes'] for h in out['holes'])==reg['hole_bytes']==18492
assert len(out['holes'])==31
assert out['summary']=={'modelable_array':0,'modelable_struct':31,'insufficient':0}
print('ok', out['total_bytes'], reg['hole_bytes'])
PY
```

PDB 尺寸复核：

```bash
python3 - <<'PY'
import json
d=json.load(open('data/pdb/pdb_export.json'))
def walk(o,out):
    if isinstance(o,dict):
        if o.get('name') in ('UIStatic','MUIDialog','UISceneMap','st_Manager') and o.get('kind') in ('union','struct'):
            out.append((o['name'],o.get('size')))
        for v in o.values(): walk(v,out)
    elif isinstance(o,list):
        for v in o: walk(v,out)
out=[];walk(d,out);print(out)
PY
```

## 7. 没覆盖的

- CG_UI 类内指令级证据：本仓无 CG_UI 反编译函数（0/3584），需要单独一张卡把 CG_UI.cpp 单元补进反编译语料，才能给 A 级。
- `st_Manager` 在 CG_UI 与 PropUI 的两种用法（17504 vs 268）未定谳：本卡只按 CG_UI 的 PDB 布局与 DealData 跨类闭合判 17504，PropUI 侧是另一个问题。
- `m_pHP` 的指针/值判定目前靠 PDB 类型与 0xA0 间距，落地前建议补一次 IDA xref。
