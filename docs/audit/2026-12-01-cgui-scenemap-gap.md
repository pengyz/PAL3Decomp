# CG_UI.m_SceneMap 槽差额归属：1208 vs 1012 的 196B 定界（#139，零落地）

日期：2026-12-01　任务：`tsk_01M8M508WDJH28FH6D2HKR`
写域：本文件 + `data/status/cgui_scenemap_gap_20261201.json`
边界：只读；不改 `data/annotations/structs/`，不跑 apply/export/codegen/probe/match

## §1 现状：差额是 196，不是 96（先纠自己的错）

| 量 | 值 | 出处 |
|---|---|---|
| 槽起点 | `0x4EB0`（decimal 20144） | `CG_UI.json`：`"0x4eb0": {"name": "m_SceneMap", "type": "UISceneMap"}` |
| 下一成员 | `0x5368`（decimal 21352） | `CG_UI.json`：`"0x5368": {"name": "m_Exit", "type": "UIButton"}` |
| **槽宽** | `0x5368 − 0x4EB0 = 0x4B8 = 1208` | 同上（算式当场算） |
| 注解 `UISceneMap.binary_size` | `1012` | `UISceneMap.json` 第 2–3 行 |
| **差额** | `1208 − 1012 = 196` | 算式 |

**纠正**：`96` 来自我 #133 文档 §3 的一句话（“槽内还有 96B 未被类型覆盖”），是**算术错误**，正确差额是 **196B**。
#133 同一句还把下一成员写成 `m_pBGM@0x5368`；`CG_UI.json` 实为 `m_Exit@0x5368`——两处都按本文件更正。

## §2 差额归属：三组判别证据

### §2.1 PDB 参照：`UISceneMap` 在 PAL3A 里是 1208，成员表与槽宽完全吻合（B 级，非同源）

`data/pdb/pdb_export.json` 的 `classes[]` 中：

| 类 | size | 成员（offset, name, type） |
|---|---|---|
| `CG_UI` | 39504 | `m_SceneMap` **20144** UISceneMap、`m_Exit` **21352** UIButton（间距 **1208**） |
| `UISceneMap` | **1208** | 68 `m_bLeft` uchar、69 `m_bPlayer` uchar、72 `m_lastZ` float、76 `m_lastLookAt` gbVec3D、88 `m_probe` UIButton、432 `m_base` UIStatic、592 `m_addin` UIStatic、752 `m_compass` UIStaticEX、944 `m_mapbk` UIStaticFlex、1136 `m_icons` UITextureArray、1204 `m_state` int |
| `UIListBox` | 1288 | （与本题无关；1208≠1288，二者差 80） |

注解 `UISceneMap.json` 现有 6 成员：`0x44 m_probe`(68)、`0x19C m_base`(412)、`0x234 m_compass`(564)、
`0x2EC m_mapbk`(748)、`0x3AC m_icons`(940)、`0x3F0 m_state`(1008)，最后成员 `int` 结束于 **1012**。

**逐项比对**（PDB → 注解）：

| PDB 成员 | PDB off | 注解 off | 差 | 说明 |
|---|---|---|---|---|
| `m_bLeft`/`m_bPlayer`/`m_lastZ`/`m_lastLookAt` | 68/69/72/76 | **缺** | — | 头部 20B 未标注（68..87） |
| `m_probe` | 88 | 68 | −20 | 注解把它放在 UIWnd 尾（68） |
| `m_base` | 432 | 412 | −20 | 同上整体前移 20 |
| `m_addin` | 592 | **缺** | — | 160B 成员未标注 |
| `m_compass` | 752 | 564 | −188 | 20 + 160（m_addin）+ 8（UIStatic 尺寸差） |
| `m_mapbk` | 944 | 748 | −196 | 与上一行同步再 −8 |
| `m_icons` | 1136 | 940 | −196 | 差距稳定在 196 |
| `m_state` | 1204 | 1008 | −196 | 末尾 1012 = 1208 − 196 |

**算术闭合**：`196 = 20（头部 4 成员）+ 160（m_addin UIStatic）+ 16（两处 UIStatic/UIStaticEX 由 PDB 160 缩到 PAL3 152，各 −8）`。
三项之和正好 196；`m_mapbk`（UIStaticFlex）在 PAL3 侧尺寸未见差（注解 `m_icons−m_mapbk = 940−748 = 192`，与 PDB `1136−944=192` 一致）。

### §2.2 差额区间全库访问扫描：CG_UI 实例访问 = 0

| 扫描 | 形态 | 覆盖 | 命中 |
|---|---|---|---|
| `[CG_UI+0x4EB0+1012, +0x4EB0+1208)` = 位移 `[0x52A4, 0x5368)` | `data/status/_disasm_cache.txt` 全量反汇编，正则 `\+0x([0-9a-f]+)\]` 取位移落区间 | 全库（objdump 全量） | **8 条**，逐条归属见下；**CG_UI 实例 0 条** |
| CG_UI 实例访问（任何位移） | 同上 | 全库 | **0 条**——`CG_UI.json` 的 `methods: []`，类内无实例方法 |

8 条逐条（全部是别的类的 `+0x5328`/`+0x530D`，不是 CG_UI 实例）：

| VA | 原文 | 所属函数 | 归属类 |
|---|---|---|---|
| `0x46D26E` | `lea ecx,[esi+0x5328]` | `0x46D140` | PropUI |
| `0x46D6BA` | `lea ecx,[esi+0x5328]` | `0x46D4E0`（complete dtor） | PropUI |
| `0x46EAAE` | `lea edi,[esi+0x5328]` | `0x46DF40` | PropUI |
| `0x46F3D4` | `mov al,BYTE PTR [esi+0x530d]` | `0x46F3D0` | PropUI |
| `0x4703E1` | `lea edi,[esi+0x5328]` | `0x46F650` | PropUI |
| `0x470408` | `lea edi,[esi+0x5328]` | `0x46F650` | PropUI |
| `0x470436` | `lea edi,[esi+0x5328]` | `0x46F650` | PropUI |
| `0x470454` | `lea edi,[esi+0x5328]` | `0x46F650` | PropUI |

（`0x5328 = 0x4EB0 + 0x478`，在 PDB 坐标里恰是 `m_icons@1136` 之后的 +8；但这些指令的基址是 PropUI 的 `esi`，
不是 CG_UI —— PropUI 自己也有一块 `+0x5328` 的子对象。）

### §2.3 `UISceneMap` 自身 1012 端点的机器码见证：不成立

查 `+0x3F0`（注解 `m_state` 起点，1012 端点前 4B）全库 11 条，逐条看基址函数：

| VA | 原文 | 所属函数（identity） | 能否当 UISceneMap 见证 |
|---|---|---|---|
| `0x44805D` | `mov DWORD PTR [esi+0x3f0],0x4ce` | `0x448xxx`（非 UISceneMap） | 否 |
| `0x45280C` | `mov DWORD PTR [esi+0x3f0],0x0` | `UIAnimateCtrlEX::ctor 0x452790` | 否 |
| `0x452CFA` | `mov DWORD PTR [edi+0x3f0],0x0` | `UIAnimateCtrlEX 0x452AA0` | 否 |
| `0x452DAA` | `mov eax,DWORD PTR [ecx+0x3f0]` | 同上 | 否 |
| `0x452DBA` | `mov DWORD PTR [ecx+0x3f0],0x1` | 同上 | 否 |
| `0x4BF07A` | `mov DWORD PTR [esi+0x3f0],edi` | 非 UISceneMap | 否 |
| `0x4CE983` | `mov esi,DWORD PTR [esp+0x3f0]` | 栈帧，非成员 | 否 |
| `0x52B244` | `mov DWORD PTR [esi+0x3f0],ebp` | 非 UISceneMap | 否 |

**结论：注解 `m_state@0x3F0`（1012 端点）没有一条 UISceneMap 自身函数的机器码见证**——它是按前成员宽度推出来的，
不是从 `[reg+0x3F0]` 读出来的。⇒ 1012 这个端点在 PAL3 二进制里**不可证**。

### §2.4 按 UISceneMap 自身坐标重扫差额区间：命中 5 条，全部在 UISceneMap 自己的函数里（A 级）

上节 §2.2 按 CG_UI 坐标扫的是 `[0x52A4,0x5368)`；把坐标换成 **UISceneMap 自身**的差额区间 `[0x3F4,0x4B8)`
（1012 端点 → 1208 端点），全库命中 **1502 条**，其中落在 `0x450000..0x4512FF`（UISceneMap 的 `Init`/`LoadCompass` 所在段）的有 **5 条**：

| VA | 原文 | 所属函数（identity） | 落点 |
|---|---|---|---|
| `0x450E6D` | `c7 86 48 04 00 00 00 mov DWORD PTR [esi+0x448],0x0` | `0x450DC0 UISceneMap::Init` | `+0x448`（1096，**在 1012 之后**） |
| `0x45122B` | `89 8e 48 04 00 00 mov DWORD PTR [esi+0x448],ecx` | `0x451200 UISceneMap::LoadCompass` | `+0x448` |
| `0x451235` | `c7 86 4c 04 00 00 00 mov DWORD PTR [esi+0x44c],0x0` | 同上 | `+0x44C` |
| `0x45123F` | `c7 86 50 04 00 00 00 mov DWORD PTR [esi+0x450],0x0` | 同上 | `+0x450` |
| `0x451255` | `8b 86 48 04 00 00 mov eax,DWORD PTR [esi+0x448]` | 同上 | `+0x448` |

**这 5 条是「注解 1012 过小」的 A 级直证**：UISceneMap 自己的 `Init` 往 `+0x448`（1096）写 0、
`LoadCompass` 读写 `+0x448/+0x44C/+0x450`（1096/1100/1104）⇒ 对象至少到 **0x454 = 1108**，
1012 这个端点必然错；而 1108 仍在 1208 之内，与 PDB 的 1208 不冲突。

**与 #133 的关系**：#133 的 232 来自 `0x44FFE0` 这一个 ctor 的分配尺寸 + 该 vtable 方法访问上界 `+0xE4`。
但 `Init(0x450DC0)` 与 `LoadCompass(0x451200)` 访问到 `+0x450`，**不可能属于 232B 的对象**。
⇒ 两者必有一个归属错：要么 `0x44FFE0`/vtable `0x56B0B4` 不是 UISceneMap 的（同 #129 的换位错误），
要么 `Init`/`LoadCompass` 不是 UISceneMap 的。本卡只登记矛盾，不裁。

## §3 结论

**差额 196B 判为「属 `UISceneMap` 自身布局」而不是 CG_UI 独立成员、也不是对齐填充（B 级）。**

依据与反证：

1. **正面（B）**：槽宽 1208（`m_Exit@0x5368` 紧邻）与 PDB `UISceneMap.size=1208` **完全相等**；
   差额 196 恰好能被 PDB 成员表分解为 `20 + 160 + 16`（§2.1 逐项差列），没有剩余、没有巧合缺口。
2. **反面排除**：
   - **不是 CG_UI 独立成员**：`CG_UI.json` 与 PDB 的 `CG_UI` 成员表在 `m_SceneMap` 与下一成员之间都**没有**任何成员。
   - **不是对齐填充**：196 远大于 16B 对齐单位，且 PDB 在该区间内有 5 个具名成员；纯填充解释不了 20/160/16 的三段结构。
3. **A 级补强（§2.4）**：`0x450E6D` 与 `0x45122B/0x451235/0x45123F/0x451255` 证明 `Init`/`LoadCompass`
   访问 `+0x448/+0x44C/+0x450`（1096/1100/1104），对象 ≥1108 ⇒ 1012 端点必错，差额区间里有活数据。
4. **反证（必须记）**：#133 的 ctor 直证给出另一套事实——`0x44F96D push 0xE8` → `0x44F98C call 0x44FFE0`
   → `0x450012 mov [esi],0x56B0B4`（UISceneMap vtable），且该 vtable 的 Render/Update 访问上界 `+0xE4`；
   全库 `push 0x4B8` 9 条**全部** `call 0x43DFC0`（UIListBox），没有一条接到 UISceneMap 的 ctor。
   ⇒ 「UISceneMap = 1208」与「vtable 0x56B0B4 的类是 232」**不能同时成立**，二者必有一错：
   要么 `0x56B0B4` 不是 UISceneMap 的表（身份错挂，同 #129 的 UIFrameWnd/UIListBox 换位），
   要么 `Init`/`LoadCompass` 不是 UISceneMap 的方法。
   本卡不裁这个身份冲突（不属 #139 写域），只把两种世界下的归属写明：
   - 若采纳 PDB/槽宽/§2.4 的 1108 下界：196 属 UISceneMap（本卡主结论，A+B 混合证据）。
   - 若采纳 #133：196 属槽内未定对象 ⇒ 退化为「无证据」，缺下列探针。
4. **缺探针**：
   - **P-139-1**：向 `[CG_UI+0x4EB0]` 写 vptr 的函数（`mov DWORD PTR [reg+0x4EB0],0x56xxxx` 形态，全库扫描命中 0），
     或 `lea ecx,[reg+0x4EB0]; call <ctor>` 的内嵌构造点；
   - **P-139-2**：`[CG_UI+0x4EB0+1136]`（PDB `m_icons`）或 `+1204`（`m_state`）的实例读/写，用来钉住 1208 坐标；
   - **P-139-3**：`mov DWORD PTR [reg],0x56B0B4` 的**所有**写点（不止 ctor/dtor），用于判 `0x56B0B4` 到底绑在哪个尺寸的类上。

## §4 若改需同步的类（不在本卡执行）

假如裁定采纳「UISceneMap=1208」：

| 文件 | 改动 | 连带 |
|---|---|---|
| `data/annotations/structs/UISceneMap.json` | `binary_size` 1012→1208；补 4 个头部成员（68/69/72/76）与 `m_addin@592`；现有 6 成员按 +20/+196 校正 | `CG_UI.m_SceneMap` 之后成员偏移不变（槽宽不变），但 `m_Exit` 起若按 1012 排布需复核 |
| `data/annotations/structs/CG_UI.json` | 不改尺寸（槽宽已 1208）；只补 `m_SceneMap` 的成员可见性 | 依赖 `CG_UI` 布局的类：`CG_UI` 为静态对象，无内嵌宿主 |
| codegen | 重新生成 `CG_UI` 与 `UISceneMap` 相关 cpp | 四道门：check / probe / match / census |

假如裁定采纳「UISceneMap=232」（#133）：则 1208 槽内需另开「槽内对象定界」卡，先找 P-139-1/P-139-2 探针。

## §5 零落地与复现

- 未改任何注解；未跑 apply/export/codegen/probe/match。
- 复现：

```bash
# ① 槽宽
python3 -c "print(hex(0x5368-0x4eb0), 0x5368-0x4eb0, 1208-1012)"
# ② 差额区间访问
python3 - <<'EOF'
import re
for l in open('data/status/_disasm_cache.txt',encoding='utf-8',errors='replace'):
    if not re.match(r'\s*[0-9a-fA-F]{6,8}:',l): continue
    for x in re.findall(r'\+0x([0-9a-f]+)\]',l):
        if 0x52a4<=int(x,16)<0x5368: print(l.rstrip()[:110])
EOF
# ③ PDB 成员表
python3 - <<'EOF'
import json
p=json.load(open('data/pdb/pdb_export.json'))
for x in p['classes']:
    if x['name'] in ('UISceneMap','CG_UI'):
        print(x['name'], x['size'])
EOF
```
