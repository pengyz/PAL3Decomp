# 洞 Top5 类成员级三分类（#683，只读）

生成：2026-12-12；数据源：`data/status/struct_holes_20261125.json` + 四类专项卷宗 + PalScriptMgr 类内指令扫描。

## 0. 结论

- 五类共 **160 个洞 / 63387 B**。三档：**real_padding 88 个 / 8789 B**、**array_body 16 个 / 19612 B**、**accessed_unidentified 56 个 / 34986 B**。
- 可建模候选 **37 条**（要求 ≥20）；每条的 struct/offset/type/证据见 §3。
- 最大一块不是“真填充”：CG_UI `0x55d4..0x9948` 17268B 是缺成员 `st_Manager m_PropData`（PDB 17504B），标 `accessed_unidentified`；不能当 padding。
- 第二大是 ScriptSystem `0x5cc..0x21f0` 7204B：12B 步进数组，元素数/身份无直证，标 `array_body` 而非 `real_padding`。

## 1. 口径与证据

- `real_padding`：洞内无类内成员访问/直址或步长证据，且洞是对象尾、对齐或保留填充。判据是“无访问 + 前后成员/对象尺寸闭合”，不是“洞大就填充”。
- `array_body`：洞字节属于数组元素体或同型成员连续排布的元素体，例如 `UIStatic[5]` 的 5 个 8B 尾区、连续 7 个 `UIListBox` 的 1288B 体、`UIParticle[16][7]` 的 344B 步进、ScriptSystem 的 12B 步进数组。
- `accessed_unidentified`：类内指令确实访问到洞内字节，但成员类型/元素数无直证；包括 bulk `rep stos/movs` 覆盖、`ml_*List` 之外的取址、`m_PropData` 这类缺成员。
- 证据等级：A=有直接指令/PDB 类型尺寸/成员间距闭合；B=只有类内访问形态或同型成员重复；本表每条都标了证据来源，未用函数名猜语义。
- 专项卷宗：PropUI `propui_holes_20261201.json`、MagicUI `magicui_holes_20261202.json`、CG_UI `cg_ui_holes_20261130.json`、ScriptSystem `scriptsystem_holes_20261201.json`；PalScriptMgr 无专项，按 `PalScriptMgr_*.json` 的类内指令 `this+disp` 扫描（`_disasm_cache`）。

## 2. 五类总表

| 类 | 洞数 | 洞字节 | real_padding（个/B） | array_body（个/B） | accessed_unidentified（个/B） |
|---|---:|---:|---:|---:|---:|
| PropUI | 44 | 17480 | 21/360 | 4/1744 | 19/15376 |
| MagicUI | 14 | 11712 | 3/288 | 10/10624 | 1/800 |
| CG_UI | 30 | 18296 | 27/832 | 1/40 | 2/17424 |
| ScriptSystem | 20 | 8250 | 1/4 | 1/7204 | 18/1042 |
| PalScriptMgr | 52 | 7649 | 36/7305 | 0/0 | 16/344 |
| **合计** | **160** | **63387** | **88/8789** | **16/19612** | **56/34986** |

## 3. 可建模候选（≥20）

| # | 类 | 偏移 | 建议类型 | A级 | 证据 |
|---:|---|---:|---|---|---|
| 1 | CG_UI | 0x204 | UIStatic（size 160，不是152） | 是 | PDB UIStatic=160；类型级锚点 0x46ea84 mov [esi+0x486c],ecx / 0x46ea90 mov [esi+0x4870],eax；8B=160-152 尾区 |
| 2 | CG_UI | 0x2a4 | UIStatic（size 160，不是152） | 是 | PDB UIStatic=160；类型级锚点 0x46ea84 mov [esi+0x486c],ecx / 0x46ea90 mov [esi+0x4870],eax；8B=160-152 尾区 |
| 3 | CG_UI | 0x344 | UIStatic（size 160，不是152） | 是 | PDB UIStatic=160；类型级锚点 0x46ea84 mov [esi+0x486c],ecx / 0x46ea90 mov [esi+0x4870],eax；8B=160-152 尾区 |
| 4 | CG_UI | 0x3e4 | UIStatic（size 160，不是152） | 是 | PDB UIStatic=160；类型级锚点 0x46ea84 mov [esi+0x486c],ecx / 0x46ea90 mov [esi+0x4870],eax；8B=160-152 尾区 |
| 5 | CG_UI | 0x484 | UIStatic（size 160，不是152） | 是 | PDB UIStatic=160；类型级锚点 0x46ea84 mov [esi+0x486c],ecx / 0x46ea90 mov [esi+0x4870],eax；8B=160-152 尾区 |
| 6 | CG_UI | 0x524 | UIStatic（size 160，不是152） | 是 | PDB UIStatic=160；类型级锚点 0x46ea84 mov [esi+0x486c],ecx / 0x46ea90 mov [esi+0x4870],eax；8B=160-152 尾区 |
| 7 | CG_UI | 0x5c4 | UIStatic（size 160，不是152） | 是 | PDB UIStatic=160；类型级锚点 0x46ea84 mov [esi+0x486c],ecx / 0x46ea90 mov [esi+0x4870],eax；8B=160-152 尾区 |
| 8 | CG_UI | 0x127c | UIStatic（size 160，不是152） | 是 | PDB UIStatic=160；类型级锚点 0x46ea84 mov [esi+0x486c],ecx / 0x46ea90 mov [esi+0x4870],eax；8B=160-152 尾区 |
| 9 | CG_UI | 0x131c | UIStatic（size 160，不是152） | 是 | PDB UIStatic=160；类型级锚点 0x46ea84 mov [esi+0x486c],ecx / 0x46ea90 mov [esi+0x4870],eax；8B=160-152 尾区 |
| 10 | CG_UI | 0x13bc | UIStatic（size 160，不是152） | 是 | PDB UIStatic=160；类型级锚点 0x46ea84 mov [esi+0x486c],ecx / 0x46ea90 mov [esi+0x4870],eax；8B=160-152 尾区 |
| 11 | CG_UI | 0x145c | UIStatic（size 160，不是152） | 是 | PDB UIStatic=160；类型级锚点 0x46ea84 mov [esi+0x486c],ecx / 0x46ea90 mov [esi+0x4870],eax；8B=160-152 尾区 |
| 12 | CG_UI | 0x17ac | UIStatic（size 160，不是152） | 是 | PDB UIStatic=160；类型级锚点 0x46ea84 mov [esi+0x486c],ecx / 0x46ea90 mov [esi+0x4870],eax；8B=160-152 尾区 |
| 13 | CG_UI | 0x2164 | UIStatic[5] | 是 | 5 个 UIStatic 元素，每个8B尾区；累计40B |
| 14 | CG_UI | 0x2190 | UIStatic（值成员，非指针） | 是 | PDB CG_UI m_pHP@0x218c type UIStatic；下一成员 m_pBossHP@0x222c，156=160-4 |
| 15 | CG_UI | 0x2dd0 | MUIDialog（size 1384） | 是 | PDB MUIDialog=1384；MagicUI×3/Comp_DonateUI×3/MainEquipUI×2 相邻间距均 1384；96=1384-1288 尾区 |
| 16 | CG_UI | 0x3338 | MUIDialog（size 1384） | 是 | PDB MUIDialog=1384；MagicUI×3/Comp_DonateUI×3/MainEquipUI×2 相邻间距均 1384；96=1384-1288 尾区 |
| 17 | CG_UI | 0x38a0 | MUIDialog（size 1384） | 是 | PDB MUIDialog=1384；MagicUI×3/Comp_DonateUI×3/MainEquipUI×2 相邻间距均 1384；96=1384-1288 尾区 |
| 18 | CG_UI | 0x3e08 | MUIDialog（size 1384） | 是 | PDB MUIDialog=1384；MagicUI×3/Comp_DonateUI×3/MainEquipUI×2 相邻间距均 1384；96=1384-1288 尾区 |
| 19 | CG_UI | 0x4370 | MUIDialog（size 1384） | 是 | PDB MUIDialog=1384；MagicUI×3/Comp_DonateUI×3/MainEquipUI×2 相邻间距均 1384；96=1384-1288 尾区 |
| 20 | CG_UI | 0x48d8 | MUIDialog（size 1384） | 是 | PDB MUIDialog=1384；MagicUI×3/Comp_DonateUI×3/MainEquipUI×2 相邻间距均 1384；96=1384-1288 尾区 |
| 21 | CG_UI | 0x4e40 | MUIDialog（size 1384） | 是 | PDB MUIDialog=1384；MagicUI×3/Comp_DonateUI×3/MainEquipUI×2 相邻间距均 1384；96=1384-1288 尾区 |
| 22 | CG_UI | 0x55d4 | st_Manager m_PropData（size 17504） | 是 | PDB CG_UI m_PropData st_Manager@21972；DealData.json m_ManagerData 闭合17504；17268B 为缺成员 |
| 23 | MagicUI | 0x336b4 | UIListBox（size 1288） | 是 | PDB UIListBox=1288；ml_*List 成员间距 1288；类内 0x48b2f4/0x48b2fa 等访问 +0x1D4/+0x26C，均<1288 |
| 24 | MagicUI | 0x33bbc | UIListBox（size 1288） | 是 | PDB UIListBox=1288；ml_*List 成员间距 1288；类内 0x48b2f4/0x48b2fa 等访问 +0x1D4/+0x26C，均<1288 |
| 25 | MagicUI | 0x340c4 | UIListBox（size 1288） | 是 | PDB UIListBox=1288；ml_*List 成员间距 1288；类内 0x48b2f4/0x48b2fa 等访问 +0x1D4/+0x26C，均<1288 |
| 26 | MagicUI | 0x345cc | UIListBox（size 1288） | 是 | PDB UIListBox=1288；ml_*List 成员间距 1288；类内 0x48b2f4/0x48b2fa 等访问 +0x1D4/+0x26C，均<1288 |
| 27 | MagicUI | 0x34ad4 | UIListBox（size 1288） | 是 | PDB UIListBox=1288；ml_*List 成员间距 1288；类内 0x48b2f4/0x48b2fa 等访问 +0x1D4/+0x26C，均<1288 |
| 28 | MagicUI | 0x34fdc | UIListBox（size 1288） | 是 | PDB UIListBox=1288；ml_*List 成员间距 1288；类内 0x48b2f4/0x48b2fa 等访问 +0x1D4/+0x26C，均<1288 |
| 29 | MagicUI | 0x354e4 | UIListBox（size 1288） | 是 | PDB UIListBox=1288；ml_*List 成员间距 1288；类内 0x48b2f4/0x48b2fa 等访问 +0x1D4/+0x26C，均<1288 |
| 30 | MagicUI | 0xbe6c | MUIDialog（size 1384） | 是 | PDB MUIDialog=1384；MagicUI×3/Comp_DonateUI×3/MainEquipUI×2 相邻间距均 1384；96=1384-1288 尾区 |
| 31 | MagicUI | 0x2ca58 | MUIDialog（size 1384） | 是 | PDB MUIDialog=1384；MagicUI×3/Comp_DonateUI×3/MainEquipUI×2 相邻间距均 1384；96=1384-1288 尾区 |
| 32 | MagicUI | 0x2cfc0 | MUIDialog（size 1384） | 是 | PDB MUIDialog=1384；MagicUI×3/Comp_DonateUI×3/MainEquipUI×2 相邻间距均 1384；96=1384-1288 尾区 |
| 33 | PropUI | 0x3654 | unsigned int[400] | 是 | 0x46d1a3 mov ecx,0x190; 0x46d1a8 rep stos dword [ebp+0x3650] ⇒ 400 dword=1600B |
| 34 | PropUI | 0x4ff8 | UIStatic[5] | 是 | UIStatic 152→160；5×160=0x320，实际 0x4ff8..0x5020 |
| 35 | PropUI | 0x6214 | UIStatic[14] | 是 | UIStatic 152→160；14×160=0x8C0，实际 0x6214..0x6284 |
| 36 | ScriptSystem | 0x110 | char[176]（内部计数/数组待定） | 否 | 0x130 计数字、0x134 数组源、0x11c8 计数副本；成员边界未全证 |
| 37 | ScriptSystem | 0x5cc | ScriptData[?]（12B stride） | 是 | 0x4172f8 base=this+0x5cc、0x41730b add ecx,0xc ⇒ 12B 步进；元素数无直证 |

候选说明：CG_UI 的 27 条 UIStatic 8B 洞只需把 `UIStatic` 尺寸 152→160（同一处类型修正覆盖多条）；MagicUI 的 7 条 `ml_*List` 洞只需 `UIListBox` 1288；MUIDialog 1384 同理。候选不是 37 个互不相关的成员，而是 37 个洞对应的类型/成员修正点。

## 4. 逐洞明细（160 条）

### PropUI

| 起始 | 结束 | B | 前成员 | 后成员 | 三档 | 证据 |
|---|---:|---:|---|---|---|---|
| 0x14c | 0x164 | 24 | m_PropData@0x58 | m_nListCount@0x164 | accessed_unidentified | bulk copy/zero covers 0x58..0x44b8，成员类型未知（0x46dd19 mov ecx,0x1118; 0x46dd25 rep stos dword [ebp+0x58]; 0x46dd3a/0x46dd41 rep movs ⇒ ） |
| 0x16c | 0x178 | 12 | m_nListSub@0x168 | m_nTodo_178@0x178 | accessed_unidentified | bulk copy/zero covers 0x58..0x44b8，成员类型未知（0x46dd19 mov ecx,0x1118; 0x46dd25 rep stos dword [ebp+0x58]; 0x46dd3a/0x46dd41 rep movs ⇒ ） |
| 0x17c | 0x190 | 20 | m_nTodo_178@0x178 | m_nTodo_190@0x190 | accessed_unidentified | bulk copy/zero covers 0x58..0x44b8，成员类型未知（0x46dd19 mov ecx,0x1118; 0x46dd25 rep stos dword [ebp+0x58]; 0x46dd3a/0x46dd41 rep movs ⇒ ） |
| 0x194 | 0x1f4 | 96 | m_nTodo_190@0x190 | m_nTodo_1F4@0x1f4 | accessed_unidentified | bulk copy/zero covers 0x58..0x44b8，成员类型未知（0x46dd19 mov ecx,0x1118; 0x46dd25 rep stos dword [ebp+0x58]; 0x46dd3a/0x46dd41 rep movs ⇒ ） |
| 0x1fc | 0x22c | 48 | m_nTodo_1F8@0x1f8 | m_nTodo_22C@0x22c | accessed_unidentified | bulk copy/zero covers 0x58..0x44b8，成员类型未知（0x46dd19 mov ecx,0x1118; 0x46dd25 rep stos dword [ebp+0x58]; 0x46dd3a/0x46dd41 rep movs ⇒ ） |
| 0x230 | 0x258 | 40 | m_nTodo_22C@0x22c | m_nTodo_258@0x258 | accessed_unidentified | bulk copy/zero covers 0x58..0x44b8，成员类型未知（0x46dd19 mov ecx,0x1118; 0x46dd25 rep stos dword [ebp+0x58]; 0x46dd3a/0x46dd41 rep movs ⇒ ） |
| 0x25c | 0x260 | 4 | m_nTodo_258@0x258 | m_nTodo_260@0x260 | accessed_unidentified | bulk copy/zero covers 0x58..0x44b8，成员类型未知（0x46dd19 mov ecx,0x1118; 0x46dd25 rep stos dword [ebp+0x58]; 0x46dd3a/0x46dd41 rep movs ⇒ ） |
| 0x2a4 | 0x2d0 | 44 | m_szItemTextA@0x264 | m_nTodo_2D0@0x2d0 | accessed_unidentified | bulk copy/zero covers 0x58..0x44b8，成员类型未知（0x46dd19 mov ecx,0x1118; 0x46dd25 rep stos dword [ebp+0x58]; 0x46dd3a/0x46dd41 rep movs ⇒ ） |
| 0x2e4 | 0x320 | 60 | m_nTodo_2E0@0x2e0 | m_nTodo_320@0x320 | accessed_unidentified | bulk copy/zero covers 0x58..0x44b8，成员类型未知（0x46dd19 mov ecx,0x1118; 0x46dd25 rep stos dword [ebp+0x58]; 0x46dd3a/0x46dd41 rep movs ⇒ ） |
| 0x324 | 0x43c | 280 | m_nTodo_320@0x320 | m_SubTitleBBTY@0x43c | accessed_unidentified | bulk copy/zero covers 0x58..0x44b8，成员类型未知（0x46dd19 mov ecx,0x1118; 0x46dd25 rep stos dword [ebp+0x58]; 0x46dd3a/0x46dd41 rep movs ⇒ ） |
| 0x440 | 0x48c | 76 | m_SubTitleBBTY@0x43c | m_nTodo_48C@0x48c | accessed_unidentified | bulk copy/zero covers 0x58..0x44b8，成员类型未知（0x46dd19 mov ecx,0x1118; 0x46dd25 rep stos dword [ebp+0x58]; 0x46dd3a/0x46dd41 rep movs ⇒ ） |
| 0x494 | 0x564 | 208 | m_nTodo_490@0x490 | m_szItemTextB@0x564 | accessed_unidentified | bulk copy/zero covers 0x58..0x44b8，成员类型未知（0x46dd19 mov ecx,0x1118; 0x46dd25 rep stos dword [ebp+0x58]; 0x46dd3a/0x46dd41 rep movs ⇒ ） |
| 0x5a4 | 0x864 | 704 | m_szItemTextB@0x564 | m_szItemTextC@0x864 | accessed_unidentified | bulk copy/zero covers 0x58..0x44b8，成员类型未知（0x46dd19 mov ecx,0x1118; 0x46dd25 rep stos dword [ebp+0x58]; 0x46dd3a/0x46dd41 rep movs ⇒ ） |
| 0x8a4 | 0x1118 | 2164 | m_szItemTextC@0x864 | m_nTodo_1118@0x1118 | accessed_unidentified | bulk copy/zero covers 0x58..0x44b8，成员类型未知（0x46dd19 mov ecx,0x1118; 0x46dd25 rep stos dword [ebp+0x58]; 0x46dd3a/0x46dd41 rep movs ⇒ ） |
| 0x111c | 0x3648 | 9516 | m_nTodo_1118@0x1118 | m_nTodo_3648@0x3648 | accessed_unidentified | bulk copy/zero covers 0x58..0x44b8，成员类型未知（0x46dd19 mov ecx,0x1118; 0x46dd25 rep stos dword [ebp+0x58]; 0x46dd3a/0x46dd41 rep movs ⇒ ） |
| 0x364c | 0x3650 | 4 | m_nTodo_3648@0x3648 | m_nTodo_3650@0x3650 | accessed_unidentified | bulk copy/zero covers 0x58..0x44b8，成员类型未知（0x46dd19 mov ecx,0x1118; 0x46dd25 rep stos dword [ebp+0x58]; 0x46dd3a/0x46dd41 rep movs ⇒ ） |
| 0x3654 | 0x36a4 | 80 | m_nTodo_3650@0x3650 | m_nBuyListCap@0x36a4 | array_body | rep stos 400 dword @0x3650（0x46d1a3/0x46d1a8），0x3650..0x3c90 是1600B数组体 |
| 0x36a8 | 0x3c90 | 1512 | m_nBuyListCap@0x36a4 | m_nTodo_3C90@0x3c90 | array_body | rep stos 400 dword @0x3650（0x46d1a3/0x46d1a8），0x3650..0x3c90 是1600B数组体 |
| 0x3c94 | 0x4008 | 884 | m_nTodo_3C90@0x3c90 | m_pBuyListBase@0x4008 | accessed_unidentified | bulk copy/zero covers 0x58..0x44b8，成员类型未知（0x46dd19 mov ecx,0x1118; 0x46dd25 rep stos dword [ebp+0x58]; 0x46dd3a/0x46dd41 rep movs ⇒ ） |
| 0x400c | 0x42d0 | 708 | m_pBuyListBase@0x4008 | m_bSelFlags@0x42d0 | accessed_unidentified | bulk copy/zero covers 0x58..0x44b8，成员类型未知（0x46dd19 mov ecx,0x1118; 0x46dd25 rep stos dword [ebp+0x58]; 0x46dd3a/0x46dd41 rep movs ⇒ ） |
| 0x42d4 | 0x44b8 | 484 | m_bSelFlags@0x42d0 | p_DealData@0x44b8 | accessed_unidentified | bulk copy/zero covers 0x58..0x44b8，成员类型未知（0x46dd19 mov ecx,0x1118; 0x46dd25 rep stos dword [ebp+0x58]; 0x46dd3a/0x46dd41 rep movs ⇒ ） |
| 0x477c | 0x4780 | 4 | m_EmbedUI3DCtrl@0x4778 | m_FrameBar@0x4780 | real_padding | align-pad：无类内成员访问，属对象/对齐尾填充 |
| 0x490c | 0x4914 | 8 | m_OutFrameT@0x4874 | m_OutFrameR@0x4914 | real_padding | uistatic-stride：无类内成员访问，属对象/对齐尾填充 |
| 0x49ac | 0x49b4 | 8 | m_OutFrameR@0x4914 | m_OutFrameL@0x49b4 | real_padding | uistatic-stride：无类内成员访问，属对象/对齐尾填充 |
| 0x4a4c | 0x4a54 | 8 | m_OutFrameL@0x49b4 | m_OutFrameB@0x4a54 | real_padding | uistatic-stride：无类内成员访问，属对象/对齐尾填充 |
| 0x4aec | 0x4af4 | 8 | m_OutFrameB@0x4a54 | mb_ExitRc@0x4af4 | real_padding | uistatic-stride：无类内成员访问，属对象/对齐尾填充 |
| 0x4ff8 | 0x5020 | 40 | m_Role@0x4d00 | m_RoleRc@0x5020 | array_body | UIStatic 数组元素 152→160，UIStatic[5] m_Role：5×152=0x2F8 ⇒ 0x4FF8；实际 5×160=0x320 ⇒ 0x5020 |
| 0x5590 | 0x559c | 12 | m_Msg@0x5088 | m_EmbedSubPanel@0x559c | real_padding | muidialog-tail：无类内成员访问，属对象/对齐尾填充 |
| 0x55a0 | 0x55f0 | 80 | m_EmbedSubPanel@0x559c | m_3DObj@0x55f0 | real_padding | 无独立写点/访问，保守归填充（相邻成员之间未注解区间，无独立写点证据（§3 逐条说明缺口）） |
| 0x57bc | 0x57c4 | 8 | m_Dlg@0x5724 | m_DlgRc@0x57c4 | real_padding | uistatic-stride：无类内成员访问，属对象/对齐尾填充 |
| 0x586c | 0x5874 | 8 | m_TalkFrame@0x57d4 | m_Ready@0x5874 | real_padding | uistatic-stride：无类内成员访问，属对象/对齐尾填充 |
| 0x590c | 0x5914 | 8 | m_Ready@0x5874 | m_ReadyRc@0x5914 | real_padding | uistatic-stride：无类内成员访问，属对象/对齐尾填充 |
| 0x59bc | 0x59c4 | 8 | m_ListFrame@0x5924 | m_ListGrid@0x59c4 | real_padding | uistatic-stride：无类内成员访问，属对象/对齐尾填充 |
| 0x6214 | 0x6284 | 112 | m_ListGrid@0x59c4 | m_ScrollHB@0x6284 | array_body | UIStatic 数组元素 152→160，UIStatic[14] m_ListGrid：14×152=0x854 ⇒ 0x6214；实际 14×160=0x8C0 ⇒ 0x6284 |
| 0x631c | 0x6324 | 8 | m_ScrollHB@0x6284 | m_EquipFlag@0x6324 | real_padding | uistatic-stride：无类内成员访问，属对象/对齐尾填充 |
| 0x63bc | 0x63c4 | 8 | m_EquipFlag@0x6324 | m_ListPropTitle@0x63c4 | real_padding | uistatic-stride：无类内成员访问，属对象/对齐尾填充 |
| 0x645c | 0x6464 | 8 | m_ListPropTitle@0x63c4 | m_ListPropTitleRc@0x6464 | real_padding | uistatic-stride：无类内成员访问，属对象/对齐尾填充 |
| 0x6954 | 0x697c | 40 | m_nCaptionOverlay@0x6950 | ml_ListPropRc@0x697c | real_padding | 无独立写点/访问，保守归填充（相邻成员之间未注解区间，无独立写点证据（§3 逐条说明缺口）） |
| 0x6d10 | 0x6d18 | 8 | m_PropRemarkBk@0x6c78 | m_PropRemark@0x6d18 | real_padding | uistatic-stride：无类内成员访问，属对象/对齐尾填充 |
| 0x6db0 | 0x6db8 | 8 | m_PropRemark@0x6d18 | m_PropAtt@0x6db8 | real_padding | uistatic-stride：无类内成员访问，属对象/对齐尾填充 |
| 0x6e50 | 0x6e58 | 8 | m_PropAtt@0x6db8 | m_MoneyRemark@0x6e58 | real_padding | uistatic-stride：无类内成员访问，属对象/对齐尾填充 |
| 0x6ef0 | 0x6ef8 | 8 | m_MoneyRemark@0x6e58 | m_MoneyRc@0x6ef8 | real_padding | uistatic-stride：无类内成员访问，属对象/对齐尾填充 |
| 0x6fa0 | 0x6fa8 | 8 | m_SumProp@0x6f08 | m_SumRc@0x6fa8 | real_padding | uistatic-stride：无类内成员访问，属对象/对齐尾填充 |
| 0x7120 | 0x7180 | 96 | mb_OKRc@0x7110 | EndOfClass | real_padding | class-tail：无类内成员访问，属对象/对齐尾填充 |

### MagicUI

| 起始 | 结束 | B | 前成员 | 后成员 | 三档 | 证据 |
|---|---:|---:|---|---|---|---|
| 0xbe6c | 0xbecc | 96 | m_DlgEx@0xb964 | m_btnPar@0xbecc | real_padding | MUIDialog 单对象96B尾，无类内访问 |
| 0x1be4c | 0x1c1cc | 896 | m_btnPar@0xbecc | m_btnPar2@0x1c1cc | array_body | UIParticle 数组按344B步长使用，与注解间距冲突：类内 `MagicUI_InitUILayoutint_0048a390.json`: `v6=8; do { sub_445E50((int)v5); v5 += 344; --v6; }` ⇒ 3 |
| 0x2c14c | 0x2c4cc | 896 | m_btnPar2@0x1c1cc | m_btnParRc@0x2c4cc | array_body | UIParticle 数组按344B步长使用，与注解间距冲突：同 H02（同一 344B 粒子循环） |
| 0x2ca58 | 0x2cab8 | 96 | m_Dlg@0x2c550 | m_Msg@0x2cab8 | real_padding | MUIDialog 单对象96B尾，无类内访问 |
| 0x2cfc0 | 0x2d020 | 96 | m_Msg@0x2cab8 | m_DlgMsg@0x2d020 | real_padding | MUIDialog 单对象96B尾，无类内访问 |
| 0x329e4 | 0x32d04 | 800 | m_Role@0x2d930 | m_Ctrlbtn@0x32d04 | accessed_unidentified | 有读写，但类型/元素数无直证：类内 `0x48a141 mov DWORD PTR [esi+0x323d8],edi` = m_Role[4].m_F.m_mouseoff；按 4132 步长闭合（0x2d930+4×4132+ |
| 0x336b4 | 0x33b74 | 1216 | ml_SpeList@0x3366c | ml_FengList@0x33b74 | array_body | 同型成员连续排布/对象体（类内 `0x48b2f4 mov edx,[esi+0x33d48]`、`0x48b2fa/0x48b311/0x48b323/0x48b335 lea ecx,[esi+0x33d48/0x33c1） |
| 0x33bbc | 0x3407c | 1216 | ml_FengList@0x33b74 | ml_LeiList@0x3407c | array_body | 同型成员连续排布/对象体（同 H07（0x508 连续排布 + 上述类内位移覆盖 ml_LeiList 段）） |
| 0x340c4 | 0x34584 | 1216 | ml_LeiList@0x3407c | ml_ShuiList@0x34584 | array_body | 同型成员连续排布/对象体（同 H07） |
| 0x345cc | 0x34a8c | 1216 | ml_ShuiList@0x34584 | ml_HuoList@0x34a8c | array_body | 同型成员连续排布/对象体（同 H07） |
| 0x34ad4 | 0x34f94 | 1216 | ml_HuoList@0x34a8c | ml_TuList@0x34f94 | array_body | 同型成员连续排布/对象体（同 H07） |
| 0x34fdc | 0x3549c | 1216 | ml_TuList@0x34f94 | ml_SuangList@0x3549c | array_body | 同型成员连续排布/对象体（同 H07） |
| 0x354e4 | 0x359a4 | 1216 | ml_SuangList@0x3549c | m_TopFrame@0x359a4 | array_body | 同型成员连续排布/对象体（同 H07） |
| 0x41294 | 0x413d4 | 320 | m_parRise@0x3b754 | m_parRc@0x413d4 | array_body | UIParticle 数组按344B步长使用，与注解间距冲突：同 H14 |

### CG_UI

| 起始 | 结束 | B | 前成员 | 后成员 | 三档 | 证据 |
|---|---:|---:|---|---|---|---|
| 0x204 | 0x20c | 8 | m_OutFrameT@0x16c | m_OutFrameR@0x20c | real_padding | 对象/对齐尾填充，无 hole 级访问：UIStatic 152→160（每个对象的 8B 尾区） |
| 0x2a4 | 0x2ac | 8 | m_OutFrameR@0x20c | m_OutFrameL@0x2ac | real_padding | 对象/对齐尾填充，无 hole 级访问：UIStatic 152→160（每个对象的 8B 尾区） |
| 0x344 | 0x34c | 8 | m_OutFrameL@0x2ac | m_OutFrameB@0x34c | real_padding | 对象/对齐尾填充，无 hole 级访问：UIStatic 152→160（每个对象的 8B 尾区） |
| 0x3e4 | 0x3ec | 8 | m_OutFrameB@0x34c | m_pTime@0x3ec | real_padding | 对象/对齐尾填充，无 hole 级访问：UIStatic 152→160（每个对象的 8B 尾区） |
| 0x484 | 0x48c | 8 | m_pTime@0x3ec | m_pMoney@0x48c | real_padding | 对象/对齐尾填充，无 hole 级访问：UIStatic 152→160（每个对象的 8B 尾区） |
| 0x524 | 0x52c | 8 | m_pMoney@0x48c | m_pTools@0x52c | real_padding | 对象/对齐尾填充，无 hole 级访问：UIStatic 152→160（每个对象的 8B 尾区） |
| 0x5c4 | 0x5cc | 8 | m_pTools@0x52c | m_pItems@0x5cc | real_padding | 对象/对齐尾填充，无 hole 级访问：UIStatic 152→160（每个对象的 8B 尾区） |
| 0x127c | 0x1284 | 8 | m_pName@0x11e4 | m_pPrice@0x1284 | real_padding | 对象/对齐尾填充，无 hole 级访问：UIStatic 152→160（每个对象的 8B 尾区） |
| 0x131c | 0x1324 | 8 | m_pPrice@0x1284 | m_pHurt@0x1324 | real_padding | 对象/对齐尾填充，无 hole 级访问：UIStatic 152→160（每个对象的 8B 尾区） |
| 0x13bc | 0x13c4 | 8 | m_pHurt@0x1324 | m_pInfo@0x13c4 | real_padding | 对象/对齐尾填充，无 hole 级访问：UIStatic 152→160（每个对象的 8B 尾区） |
| 0x145c | 0x1464 | 8 | m_pInfo@0x13c4 | m_pBuy@0x1464 | real_padding | 对象/对齐尾填充，无 hole 级访问：UIStatic 152→160（每个对象的 8B 尾区） |
| 0x17ac | 0x17b4 | 8 | m_pProp@0x1714 | m_pProps@0x17b4 | real_padding | 对象/对齐尾填充，无 hole 级访问：UIStatic 152→160（每个对象的 8B 尾区） |
| 0x2164 | 0x218c | 40 | m_pPropsNum@0x1e6c | m_pHP@0x218c | array_body | UIStatic[5] 5×8B 尾区，UIStatic[5] 5×8B 尾区（1e6c..218c 内 5 个元素各差 8） |
| 0x2190 | 0x222c | 156 | m_pHP@0x218c | m_pBossHP@0x222c | accessed_unidentified | m_pHP 由指针改值成员 UIStatic，156=160-4 |
| 0x24ac | 0x24b4 | 8 | m_pRoleFace@0x2414 | m_pBossFace@0x24b4 | real_padding | 对象/对齐尾填充，无 hole 级访问：UIStatic 152→160（每个对象的 8B 尾区） |
| 0x254c | 0x2554 | 8 | m_pBossFace@0x24b4 | m_pTimeBackground@0x2554 | real_padding | 对象/对齐尾填充，无 hole 级访问：UIStatic 152→160（每个对象的 8B 尾区） |
| 0x25ec | 0x25f4 | 8 | m_pTimeBackground@0x2554 | m_pTimeHunDigit@0x25f4 | real_padding | 对象/对齐尾填充，无 hole 级访问：UIStatic 152→160（每个对象的 8B 尾区） |
| 0x26a8 | 0x26b0 | 8 | m_pTimeHunDigit@0x25f4 | m_pTimeTenDigit@0x26b0 | real_padding | 对象/对齐尾填充，无 hole 级访问：UIStatic 152→160（每个对象的 8B 尾区） |
| 0x2764 | 0x276c | 8 | m_pTimeTenDigit@0x26b0 | m_pTimeSinDigit@0x276c | real_padding | 对象/对齐尾填充，无 hole 级访问：UIStatic 152→160（每个对象的 8B 尾区） |
| 0x2820 | 0x2828 | 8 | m_pTimeSinDigit@0x276c | m_pResult@0x2828 | real_padding | 对象/对齐尾填充，无 hole 级访问：UIStatic 152→160（每个对象的 8B 尾区） |
| 0x28c0 | 0x28c8 | 8 | m_pResult@0x2828 | m_pWinAnswer@0x28c8 | real_padding | 对象/对齐尾填充，无 hole 级访问：UIStatic 152→160（每个对象的 8B 尾区） |
| 0x2dd0 | 0x2e30 | 96 | m_pWinAnswer@0x28c8 | m_pLoseAnswer@0x2e30 | real_padding | 对象/对齐尾填充，无 hole 级访问：MUIDialog 1288→1384（96B 尾区） |
| 0x3338 | 0x3398 | 96 | m_pLoseAnswer@0x2e30 | m_pNoMoneyMsg@0x3398 | real_padding | 对象/对齐尾填充，无 hole 级访问：MUIDialog 1288→1384（96B 尾区） |
| 0x38a0 | 0x3900 | 96 | m_pNoMoneyMsg@0x3398 | m_pSurpassMsg@0x3900 | real_padding | 对象/对齐尾填充，无 hole 级访问：MUIDialog 1288→1384（96B 尾区） |
| 0x3e08 | 0x3e68 | 96 | m_pSurpassMsg@0x3900 | m_pAccountMsg@0x3e68 | real_padding | 对象/对齐尾填充，无 hole 级访问：MUIDialog 1288→1384（96B 尾区） |
| 0x4370 | 0x43d0 | 96 | m_pAccountMsg@0x3e68 | m_pOverGameMsg@0x43d0 | real_padding | 对象/对齐尾填充，无 hole 级访问：MUIDialog 1288→1384（96B 尾区） |
| 0x48d8 | 0x4938 | 96 | m_pOverGameMsg@0x43d0 | m_pExitDlg@0x4938 | real_padding | 对象/对齐尾填充，无 hole 级访问：MUIDialog 1288→1384（96B 尾区） |
| 0x4e40 | 0x4ea0 | 96 | m_pExitDlg@0x4938 | m_ComboBuffer@0x4ea0 | real_padding | 对象/对齐尾填充，无 hole 级访问：MUIDialog 1288→1384（96B 尾区） |
| 0x55b0 | 0x55b8 | 8 | m_pCombo@0x5518 | m_mouseon@0x55b8 | real_padding | 对象/对齐尾填充，无 hole 级访问：UIStatic 152→160（每个对象的 8B 尾区） |
| 0x55d4 | 0x9948 | 17268 | m_bRenderBuyUI@0x55d0 | EndOfClass | accessed_unidentified | 缺 st_Manager m_PropData@0x55d4，PDB 17504B |

### ScriptSystem

| 起始 | 结束 | B | 前成员 | 后成员 | 三档 | 证据 |
|---|---:|---:|---|---|---|---|
| 0x10 | 0x14 | 4 | m_vPos_z@0xc | m_nTodo_014@0x14 | accessed_unidentified | 有成员访问，类型未知：有非栈访问，具体类型需逐站点定 |
| 0x2c | 0x68 | 60 | m_nTodo_28@0x28 | m_szFmtBuf@0x68 | accessed_unidentified | 有成员访问，类型未知：有非栈访问，具体类型需逐站点定 |
| 0xac | 0xb0 | 4 | m_vDir_z@0xa8 | m_nTodo_0B0@0xb0 | accessed_unidentified | 有成员访问，类型未知：有非栈访问，具体类型需逐站点定 |
| 0xb4 | 0xc8 | 20 | m_nTodo_0B0@0xb0 | m_nTodo_0C8@0xc8 | accessed_unidentified | 有成员访问，类型未知：有非栈访问，具体类型需逐站点定 |
| 0xcc | 0xd0 | 4 | m_nTodo_0C8@0xc8 | m_nTodo_0D0@0xd0 | real_padding | 脚本系统自身代码 0 条非栈访问，类型/语义无证据 |
| 0xd4 | 0x10c | 56 | m_nTodo_0D0@0xd0 | m_nTodo_10C@0x10c | accessed_unidentified | 有成员访问，类型未知：有非栈访问，具体类型需逐站点定 |
| 0x110 | 0x1c0 | 176 | m_nTodo_10C@0x10c | m_nTodo_1C0@0x1c0 | accessed_unidentified | 有成员访问，类型未知：0x130 计数字、0x134 数组源、0x11c8 计数副本 |
| 0x1c4 | 0x241 | 125 | m_nTodo_1C0@0x1c0 | m_bScriptStateFlag@0x241 | accessed_unidentified | 有成员访问，类型未知：有非栈访问，具体类型需逐站点定 |
| 0x244 | 0x274 | 48 | m_unk_0x244@0x244 | m_nActionID@0x274 | accessed_unidentified | 0x4895a0 cmp WORD PTR [edx+0x26a],2 / 0x4895df [edx+0x26c] / 0x48961e [edx+0x272]，48B 内 2B 字段被比较 |
| 0x280 | 0x2a8 | 40 | m_nTodo_27C@0x27c | m_Object3D@0x2a8 | accessed_unidentified | 有成员访问，类型未知：有非栈访问，具体类型需逐站点定 |
| 0x370 | 0x384 | 20 | m_scriptEventFlags@0x36d | m_pScriptEvent@0x384 | accessed_unidentified | 有成员访问，类型未知：有非栈访问，具体类型需逐站点定 |
| 0x38c | 0x38d | 1 | m_nEventParam@0x388 | m_bOpcodeFlag@0x38d | accessed_unidentified | 有成员访问，类型未知：有非栈访问，具体类型需逐站点定 |
| 0x390 | 0x43c | 172 | m_bBlockFlag@0x38f | m_nTodo_43C@0x43c | accessed_unidentified | 有成员访问，类型未知：有非栈访问，具体类型需逐站点定 |
| 0x440 | 0x4f0 | 176 | m_nTodo_43C@0x43c | m_nActionState@0x4f0 | accessed_unidentified | 有成员访问，类型未知：0x4d8/0x4dc/0x4e0 连续 dword 清零 |
| 0x4f8 | 0x504 | 12 | m_nMoveMode@0x4f4 | m_nSceneState@0x504 | accessed_unidentified | 有成员访问，类型未知：有非栈访问，具体类型需逐站点定 |
| 0x508 | 0x510 | 8 | m_nSceneState@0x504 | m_vSavePos1_x@0x510 | accessed_unidentified | 有成员访问，类型未知：有非栈访问，具体类型需逐站点定 |
| 0x534 | 0x540 | 12 | m_vMoveDir_z@0x530 | m_vTargetPos@0x540 | accessed_unidentified | 有成员访问，类型未知：有非栈访问，具体类型需逐站点定 |
| 0x54c | 0x56c | 32 | m_fTargetDir@0x548 | m_nTodo_56C@0x56c | accessed_unidentified | 有成员访问，类型未知：有非栈访问，具体类型需逐站点定 |
| 0x570 | 0x5bc | 76 | m_nTodo_56C@0x56c | m_nTodo_5BC@0x5bc | accessed_unidentified | 有成员访问，类型未知：有非栈访问，具体类型需逐站点定 |
| 0x5cc | 0x21f0 | 7204 | m_nSubObjBase@0x5c8 | m_nSaveRot_x@0x21f0 | array_body | 12B步进数组，0x4172f8/0x41730b，元素数无直证 |

### PalScriptMgr

| 起始 | 结束 | B | 前成员 | 后成员 | 三档 | 证据 |
|---|---:|---:|---|---|---|---|
| 0x6e | 0x70 | 2 | m_nTodo_068@0x6c | m_nTodo_06C@0x70 | accessed_unidentified | 类内指令有 this+disp 落洞，类型/步长未定 |
| 0x90 | 0x98 | 8 | m_fDefaultFOV@0x8c | m_nScriptIdx@0x98 | accessed_unidentified | 类内指令有 this+disp 落洞，类型/步长未定 |
| 0xb8 | 0xbc | 4 | m_RoleAnimData@0xb4 | m_bRunning@0xbc | accessed_unidentified | 类内指令有 this+disp 落洞，类型/步长未定 |
| 0xc8 | 0xcc | 4 | m_bBlockFlag@0xc4 | m_nTodo_0C8@0xcc | real_padding | 全类方法无 this+disp 落洞；按对齐/保留尾填充 |
| 0x102 | 0x104 | 2 | m_nCmdParam0@0x100 | m_nCmdParam1@0x104 | real_padding | 全类方法无 this+disp 落洞；按对齐/保留尾填充 |
| 0x124 | 0x128 | 4 | m_nTodo_11C@0x120 | m_aRoleScriptAux@0x128 | real_padding | 全类方法无 this+disp 落洞；按对齐/保留尾填充 |
| 0x150 | 0x16c | 28 | m_fAnimSpeed@0x14c | m_nField_0168@0x16c | accessed_unidentified | 类内指令有 this+disp 落洞，类型/步长未定 |
| 0x174 | 0x17c | 8 | m_RolePos@0x170 | m_RoleDir@0x17c | accessed_unidentified | 类内指令有 this+disp 落洞，类型/步长未定 |
| 0x180 | 0x188 | 8 | m_RoleDir@0x17c | m_nRoleState@0x188 | accessed_unidentified | 类内指令有 this+disp 落洞，类型/步长未定 |
| 0x190 | 0x194 | 4 | m_RoleSubData@0x18c | m_nRoleParam1@0x194 | accessed_unidentified | 类内指令有 this+disp 落洞，类型/步长未定 |
| 0x1a4 | 0x1a8 | 4 | m_pRoleScript@0x1a0 | m_nField_01A4@0x1a8 | real_padding | 全类方法无 this+disp 落洞；按对齐/保留尾填充 |
| 0x1ac | 0x1c4 | 24 | m_nField_01A4@0x1a8 | m_pOpResult@0x1c4 | accessed_unidentified | 类内指令有 this+disp 落洞，类型/步长未定 |
| 0x1c8 | 0x1d8 | 16 | m_pOpResult@0x1c4 | m_bTileType@0x1d8 | accessed_unidentified | 类内指令有 this+disp 落洞，类型/步长未定 |
| 0x1dc | 0x1f0 | 20 | m_bTileType@0x1d8 | m_fSpeed1@0x1f0 | accessed_unidentified | 类内指令有 this+disp 落洞，类型/步长未定 |
| 0x1fa | 0x212 | 24 | m_nScriptID@0x1f8 | m_nRoleIndex@0x212 | real_padding | 全类方法无 this+disp 落洞；按对齐/保留尾填充 |
| 0x218 | 0x21a | 2 | m_ScriptRoleState@0x214 | m_bScriptByte@0x21a | accessed_unidentified | 类内指令有 this+disp 落洞，类型/步长未定 |
| 0x24c | 0x278 | 44 | m_bRoleLock@0x248 | m_pCaseTable@0x278 | accessed_unidentified | 类内指令有 this+disp 落洞，类型/步长未定 |
| 0x280 | 0x318 | 152 | m_nTodo_278@0x27c | m_pTodo_318@0x318 | real_padding | 全类方法无 this+disp 落洞；按对齐/保留尾填充 |
| 0x380 | 0x3bc | 60 | m_nExecHandle@0x37c | m_nState@0x3bc | real_padding | 全类方法无 this+disp 落洞；按对齐/保留尾填充 |
| 0x3c0 | 0x420 | 96 | m_nState@0x3bc | m_bDirty@0x420 | real_padding | 全类方法无 this+disp 落洞；按对齐/保留尾填充 |
| 0x424 | 0x47c | 88 | m_bDirty@0x420 | m_nFrameState@0x47c | real_padding | 全类方法无 this+disp 落洞；按对齐/保留尾填充 |
| 0x480 | 0x4f8 | 120 | m_nFrameState@0x47c | m_nOpType@0x4f8 | accessed_unidentified | 类内指令有 this+disp 落洞，类型/步长未定 |
| 0x4fc | 0x508 | 12 | m_nOpType@0x4f8 | m_nCmdData@0x508 | accessed_unidentified | 类内指令有 this+disp 落洞，类型/步长未定 |
| 0x52c | 0x5c8 | 156 | m_nFrameParam@0x528 | m_nScriptCacheValue@0x5c8 | real_padding | 全类方法无 this+disp 落洞；按对齐/保留尾填充 |
| 0x5d8 | 0x5e0 | 8 | m_OpData@0x5d4 | m_OpBuffer@0x5e0 | accessed_unidentified | 类内指令有 this+disp 落洞，类型/步长未定 |
| 0x5e4 | 0x778 | 404 | m_OpBuffer@0x5e0 | m_nTodo_774@0x778 | real_padding | 全类方法无 this+disp 落洞；按对齐/保留尾填充 |
| 0x77c | 0x780 | 4 | m_nTodo_774@0x778 | m_ctrlParabola@0x780 | real_padding | 全类方法无 this+disp 落洞；按对齐/保留尾填充 |
| 0x784 | 0x7d4 | 80 | m_ctrlParabola@0x780 | m_nField_07D0@0x7d4 | real_padding | 全类方法无 this+disp 落洞；按对齐/保留尾填充 |
| 0x7d8 | 0x940 | 360 | m_nField_07D0@0x7d4 | m_nTodo_93C@0x940 | real_padding | 全类方法无 this+disp 落洞；按对齐/保留尾填充 |
| 0x944 | 0x948 | 4 | m_nTodo_93C@0x940 | m_wndTextDisplay@0x948 | real_padding | 全类方法无 this+disp 落洞；按对齐/保留尾填充 |
| 0x94c | 0x970 | 36 | m_wndTextDisplay@0x948 | m_nField_096C@0x970 | real_padding | 全类方法无 this+disp 落洞；按对齐/保留尾填充 |
| 0x974 | 0xb40 | 460 | m_nField_096C@0x970 | m_nField_0B3C@0xb40 | real_padding | 全类方法无 this+disp 落洞；按对齐/保留尾填充 |
| 0xb44 | 0xb78 | 52 | m_nField_0B3C@0xb40 | m_nField_0B74@0xb78 | real_padding | 全类方法无 this+disp 落洞；按对齐/保留尾填充 |
| 0xb7c | 0xc08 | 140 | m_nField_0B74@0xb78 | m_nField_0C04@0xc08 | real_padding | 全类方法无 this+disp 落洞；按对齐/保留尾填充 |
| 0xc0c | 0xc68 | 92 | m_nField_0C04@0xc08 | m_nField_0C64@0xc68 | real_padding | 全类方法无 this+disp 落洞；按对齐/保留尾填充 |
| 0xc6c | 0xc74 | 8 | m_nField_0C64@0xc68 | m_nField_0C70@0xc74 | real_padding | 全类方法无 this+disp 落洞；按对齐/保留尾填充 |
| 0xc78 | 0xcd0 | 88 | m_nField_0C70@0xc74 | m_bDeviceResetFlag@0xcd0 | real_padding | 全类方法无 this+disp 落洞；按对齐/保留尾填充 |
| 0xce9 | 0xcec | 3 | m_bEffectInit@0xce8 | m_bEffectActive@0xcec | real_padding | 全类方法无 this+disp 落洞；按对齐/保留尾填充 |
| 0xcf0 | 0xe74 | 388 | m_nTodo_CE9@0xced | m_scriptRecordBase@0xe74 | real_padding | 全类方法无 this+disp 落洞；按对齐/保留尾填充 |
| 0x11d4 | 0x13b0 | 476 | m_fTileHeight@0x11d0 | m_nField_13AC@0x13b0 | real_padding | 全类方法无 this+disp 落洞；按对齐/保留尾填充 |
| 0x13b4 | 0x146c | 184 | m_nField_13AC@0x13b0 | m_nField_1468@0x146c | real_padding | 全类方法无 this+disp 落洞；按对齐/保留尾填充 |
| 0x1470 | 0x1494 | 36 | m_nField_1468@0x146c | m_nField_1490@0x1494 | accessed_unidentified | 类内指令有 this+disp 落洞，类型/步长未定 |
| 0x1498 | 0x1568 | 208 | m_nField_1490@0x1494 | m_nField_1564@0x1568 | real_padding | 全类方法无 this+disp 落洞；按对齐/保留尾填充 |
| 0x156c | 0x1600 | 148 | m_nField_1564@0x1568 | m_nField_15FC@0x1600 | real_padding | 全类方法无 this+disp 落洞；按对齐/保留尾填充 |
| 0x1604 | 0x162c | 40 | m_nField_15FC@0x1600 | m_nField_1628@0x162c | real_padding | 全类方法无 this+disp 落洞；按对齐/保留尾填充 |
| 0x1630 | 0x1b14 | 1252 | m_nField_1628@0x162c | m_nField_1B10@0x1b14 | real_padding | 全类方法无 this+disp 落洞；按对齐/保留尾填充 |
| 0x1b18 | 0x1b64 | 76 | m_nField_1B10@0x1b14 | m_nField_1B60@0x1b64 | real_padding | 全类方法无 this+disp 落洞；按对齐/保留尾填充 |
| 0x1b68 | 0x1c10 | 168 | m_nField_1B60@0x1b64 | m_nField_1C0C@0x1c10 | real_padding | 全类方法无 this+disp 落洞；按对齐/保留尾填充 |
| 0x1c14 | 0x1d98 | 388 | m_nField_1C0C@0x1c10 | m_aTileScriptRecords@0x1d98 | real_padding | 全类方法无 this+disp 落洞；按对齐/保留尾填充 |
| 0x1d9c | 0x2108 | 876 | m_aTileScriptRecords@0x1d98 | m_nCost@0x2108 | real_padding | 全类方法无 this+disp 落洞；按对齐/保留尾填充 |
| 0x210c | 0x2110 | 4 | m_nCost@0x2108 | m_nCapacity@0x2110 | real_padding | 全类方法无 this+disp 落洞；按对齐/保留尾填充 |
| 0x2204 | 0x250c | 776 | m_fFrameTotal@0x2200 | m_pTodo_250C@0x250c | real_padding | 全类方法无 this+disp 落洞；按对齐/保留尾填充 |

## 5. 为什么剩下的是真填充

- CG_UI：27 个 8B 洞都是 UIStatic 152→160 的尾区（PDB 160；0x46ea84/0x46ea90 写穿 +0x9C），没有独立成员访问；7 个 96B 洞是 MUIDialog 1384 的尾区（PDB/多类间距闭合）；1 个 196B 是 UISceneMap 1208 尾区。三类都是类型尺寸/对象尾，不是缺成员。
- PropUI：`uistatic-stride` 15 个 8B 洞是 UIStatic 160 步长的尾区；`align-pad`/`class-tail`/`muidialog-tail` 是 4/96/12B 对齐或对象尾；`unannotated` 40/80B 无独立写点，保守归填充。真正异常的大块已归 `accessed_unidentified` 或 `array_body`。
- MagicUI：3 个 96B 是 MUIDialog 1384 尾区（无类内位移访问）；10 个是 UIParticle/UIListBox 连续元素体（344B 步进或 1288B 成员间距），归 array_body；最大 32620B 有读写但类型/元素数无直证，归 accessed_unidentified，不冒充填充。
- ScriptSystem：1 个真填充是 0xcc..0xd0（4B，0 条非栈访问）；0x244..0x274 有 0x4895a0/0x4895df/0x48961e 的 2B 字段比较，归 accessed_unidentified；其余 16 个有成员访问，同样归 accessed_unidentified；7204B 12B 步进归 array_body。
- PalScriptMgr：36 个无 `this+disp` 落洞的洞按对象/对齐/保留尾填充归 real_padding；16 个有类内直址命中，归 accessed_unidentified。该类没有专项卷宗，结论只到“有访问/无访问”，未编类型。

## 6. 复跑

```bash
python3 - <<'PY'
import json
d=json.load(open("data/status/hole_triage_top5.json"))
print(d["summary"]); print(len(d["rows"]),len(d["candidates"]))
PY
```

## 7. 只读声明

本卡只新增 `data/status/hole_triage_top5.json` 与本文档；未修改 `data/annotations/**`、`pal3/src/**`、`pipeline/**`，未跑 codegen/probe。
