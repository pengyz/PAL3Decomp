# 尺寸候选决策总表（六条线，零落地）

> 本卡只做汇总与裁决建议：不跑管线、不改注解。每条都回读了源产物，sha256 与行号见 §1。
> 计数法：六个候选各一行，互斥归类；三表条数之和 = 6（可落地 0 + 需补证据 5 + 应放弃 1）。

## 0. 总表

| # | 候选（类 + 偏移/成员） | 当前值 | 候选修正值 | 直证等级 | 证据出处（文件:行 / VA:指令） | 落地所需动作 | 归类 |
|---|---|---|---|---|---|---|---|
| 1 | UIStatic 尺寸（尾 8B +0x98/+0x9C） | 152 | 160 | **无**（前提被反证） | `2026-11-30-uistatic-tail8-type.md:119` 定谳、`:124` 地址闭合、`:151-165` 两条写入实为下一成员、`:179` PDB 不作数 | 无（前提不成立，禁止落地） | 应放弃 |
| 2 | UIListBox `binary_size` | 72（实际身份是 UIFrameWnd） | **1208 = 0x4B8** | **A**（分配点 + 尾写） | `2026-12-01-uimap-size-adjudication.md:11,:24`；`0x519d05 push 0x4b8; call operator new; 0x519d27 call 0x43dfc0`（另 0x51a558/0x51aeaa）；ctor 尾写 `[esi+0x4b4]` | 先做名称-身份互换（UIListBox↔UIFrameWnd）+ 6 类偏移重推，再改尺寸（`:20,:77`） | 需补证据 |
| 3 | UISceneMap `binary_size` | 1012 | 1208 | **A+B 混合**（自身写点 0x448/0x44C/0x450 ⇒ ≥0x454；PDB 1208 吻合槽宽） | `2026-12-01-cgui-scenemap-gap.md:89,:92,:114,:130,:134`；`0x450E6D mov [esi+0x448],0`、`0x45122B/0x451235/0x45123F/0x451255` | 先裁 identity 归属（vtable 0x56B0B4 的类=232 与 1208 互斥），再重排内联类 | 需补证据 |
| 4 | CG_UI `0x218c m_pHP` | `UIStatic *`（4B） | 156B 值槽（UIStatic152+对齐） | **B**（4B 指针唯一 A 依据已归 CCBResultWindow；CG_UI 实例读写取址全库 0） | `2026-12-01-cgui-muidialog-evidence.md:19,:28,:55,:69` | 先取得 CG_UI 实例访问探针（类内 methods 为空，需先补 identity） | 需补证据 |
| 5 | MUIDialog `binary_size` | 1288 | **1368（已见下界）或 1384（PDB 尾段）** | **A 下界**：`0x4A1623 mov al,[esi+0x554]` ⇒ ≥1368；1368/1384 机器码不可区分 | `2026-12-01-cgui-muidialog-evidence.md:79,:93`；`2026-11-30-muidialog-1384-verify.md:9,:101,:114` | 先裁 96B 尾区归属；PropsUI/UIChatRest 相邻间距 0x514/0x52c 与 1384 冲突 | 需补证据 |
| 6 | CG_UI `0x4eb0 m_SceneMap`（槽宽） | `UISceneMap`（1012） | 1208（或槽内对象 232） | **B**（PDB 成员表与槽宽吻合；CG_UI 类内访问 0；232 与 1012 端点互斥） | `2026-12-01-cgui-scenemap-gap.md:7,:18,:89,:130,:134`；`2026-11-30-uiscenemap-verify.md:72,:103,:107` | 与 #3 同源：UISceneMap 尺寸裁定前不能动槽宽；232 路线需先找 P-139-1/2 | 需补证据 |

## 1. 回读清单（sha256 与关键行）

| 文件 | 行数 | sha256（前 16） | 本卡引用行 |
|---|---|---|---|
| `docs/audit/2026-11-30-uistatic-tail8-type.md` | 198 | `d6bc39c2bd4602f1` | :119, :124, :151-165, :179, :189 |
| `docs/audit/2026-12-01-uilistbox-1288-evidence.md` | 90 | `49a0532cfa17cc49` | :15, :17, :59, :90 |
| `docs/audit/2026-12-01-uimap-size-adjudication.md` | 91 | `00e3cb713bf02b3f` | :11, :20, :24, :43, :73, :77, :88-90 |
| `docs/audit/2026-11-30-uiscenemap-verify.md` | 156 | `047f05094675140b` | :3, :14, :72, :103, :107 |
| `docs/audit/2026-12-01-cgui-muidialog-evidence.md` | 164 | `727e7c361f3cce9e` | :13, :19, :28, :55, :69, :79, :93, :96, :117 |
| `docs/audit/2026-12-01-cgui-scenemap-gap.md` | 178 | `b6b5c023ac0883b0` | :7, :18, :89, :92, :114, :130, :134, :142 |
| `docs/audit/2026-11-30-muidialog-1384-verify.md` | 156 | `05bac0d125033bbe` | :9, :101, :110, :114 |
| **#130** `docs/audit/2026-12-01-size-fix-roadmap.md` | 78 | `48d350927010deaf` | :5-16（三态摘要）、:39-46（三态判定）、:48-56（P-ULB/P-MD/P-CG/P-USM 探针）、:57-64（优先级） |
| **#130** `data/status/size_fix_roadmap_20261201.json` | 254 | `efae36e389ede194` | 同上机器可读版 |
| `data/annotations/structs/UIStatic.json` | — | 现读 `binary_size=152` | 无 0x98/0x9c 成员（152 下不存在） |
| `data/annotations/structs/UIListBox.json` | — | 现读 `binary_size=72` | 0x44=`gbColorQuad` |
| `data/annotations/structs/UISceneMap.json` | — | 现读 `binary_size=1012` | 0x3f0=`int` |
| `data/annotations/structs/CG_UI.json` | — | 现读 `binary_size=39240` | 0x218c=`UIStatic *`、0x4eb0=`UISceneMap` |
| `data/annotations/structs/MUIDialog.json` | — | 现读 `binary_size=1288` | 0x508 无成员 |

## 2. 三张决策表

### 2.1 现在可以落地（0 条）

无。六条里没有一条同时满足「A 级直证 + 不依赖未裁定的身份/布局」。最接近的是候选 2（UIListBox=1208，A 级分配点已拿到），但落地前必须先做名称-身份互换，否则会把 41 个 UIFrameWnd 子类整体抬 0x458（`2026-12-01-uimap-size-adjudication.md:20`）。

### 2.2 需要补证据（5 条）

| 候选 | 缺哪一类 | 最省力的下一步读取目标 |
|---|---|---|
| 2 UIListBox=1208 | **对象来源 + 跨度**：UIFrameWnd 与 UIListBox 的 identity 互换需要一份「41 个子类 ctor 实际调 0x43dcd0」的完整清单与真 UIListBox 的方法归属 | #130 的 **P-ULB**（`2026-12-01-size-fix-roadmap.md:50`）：搜 `56ad40`/`43dfc0` 写点与 `push 4B8h` 分配点；`asm/pal3/decomp/UIListBox*.json` |
| 3 UISceneMap=1208 | **跨度 + 对象来源**：vtable 0x56B0B4 的类到底是 232 还是 1208 | #130 的 **P-USM**（`:53`）：搜 `56B0B4/56B14C` 写点与 `push 4A0h..4C0h` 分配点；`0x44FFE0` 体与 `0x450090` dtor 销毁边界 |
| 4 CG_UI m_pHP | **访问点**：CG_UI 类内 methods 为空，需先把 CG_UI 的方法/实例归属补上，才能看 +0x218C 的读写 | #130 的 **P-CG**（`:52`）：在 `CG_UI*.json` 找 `lea/mov [reg+218Ch]` 且基址属 CG_UI 方法 |
| 5 MUIDialog | **跨度**：96B 尾区是 MUIDialog 自有还是派生；PropUI/UIChatRest 的 0x514/0x52c 间距冲突 | #130 的 **P-MD**（`:51`）：找 `push 568h` 分配点或 `[obj+0x554]` 写点；核 PropUI 0x5098 / UIChatRest 0x7a8 的下一成员（另见 `muidialog-1384-verify.md:114`） |
| 6 CG_UI m_SceneMap | **跨度**：同候选 3；232 路线需先证明槽内对象是独立对象 | #130 的 **P-USM**（同候选 3）与 `2026-12-01-cgui-scenemap-gap.md:152` 的 P-139-1/2 |

### 2.3 应当放弃（1 条）

- **UIStatic=160**：lead 2026-11-29 22:55 裁定 A 作废（`2026-11-30-uistatic-tail8-type.md:119`）。二进制地址闭合显示 `MainEquipUI+0x28290` 的访问落在 `+0x98` 偏移之外（同文件 :124）；#80 记的两条「+0x98/+0x9C 写入」实为下一成员 `m_nTextW@0x94`/`m_FVF@0x90`（同文件 :151-165）；PDB 160 来自 PAL3A，不能反推 PAL3（同文件 :179）。

### 2.4 与 #130 三态汇总的对接（回读结论，不复制）

#130 的判定（`2026-12-01-size-fix-roadmap.md:5-16`）与本卡一致处：**当前可立即落地清单为空**；UIStatic 160 放弃、UIListBox 1288 放弃、MUIDialog/CG_UI/UISceneMap 缺探针。差异只有表述口径：

- #130 把 UIListBox 一行写成「放弃 1288」，其待办是 **P-ULB 身份**（`0x43dfc0` 是否为 UIListBox）；本卡候选 2 是**「UIListBox=1208」这条尺寸修正**，归为需补证据，因为 1208 的 A 级分配点已拿到、缺的是身份互换后的重排。两者不矛盾：1288 是放弃的旧目标，1208 是仍需身份前置的新目标。
- #130 的 CG_UI 目标写「39240 不变，仅 `m_pHP` 改值成员」，与本卡候选 4 同一件事（size 不变、类型变），本卡标 B 级需补访问证据。

**#130 中被后续证据替换的具体两条**（QA 要求明写）：
1. 「UIListBox 放弃 1288」这条**目标**没变，但 #130 只把它记成「放弃 1288、待 P-ULB 身份」，没有给出替代尺寸；#129 的 `operator new(0x4b8)`（`2026-12-01-uimap-size-adjudication.md:11,:24`）把替代尺寸**钉到 1208**，并把待办从「身份未知」收紧为「身份互换 + 6 类重排」。
2. 「UISceneMap 1012 或 1208 待裁」在 #130 里是两值并列；#133 的自身写点（`2026-12-01-cgui-scenemap-gap.md:92`：`+0x448/+0x44C/+0x450` ⇒ ≥1108）把下界收紧到 1108，**1012 已被排除**，剩下的是「1208 与 vtable 0x56B0B4 身份」二选一，不再是 1012 vs 1208。

## 3. 已推翻结论与原因（本卡主要价值）

| 被推翻的结论 | 谁、在哪份产物、用什么证据 |
|---|---|
| **UIStatic = 160** | lead（洞渊）在 `2026-11-30-uistatic-tail8-type.md:119` 裁定 A；反证是该文件 §5：`0x46ea76/[esi+0x4868]` 与 `0x46ea84/[esi+0x486C]` 是 `m_Flag.m_FVF@0x90`/`m_nTextW@0x94`，不是尾 8B；`MainEquipUI+0x28290` 的闭合也要求 152 |
| **UIListBox = 1288** | 我在 `2026-12-01-uilistbox-1288-evidence.md:15,:59` 用 stride 反证：9 组连续构造同一类型的站点间距 0x4B8/0x4BC（`0x4867f0` 八连、`0x498820` 六连、`0x4a6f10` 六连等），步长 ≥ sizeof ⇒ sizeof ≤ 0x4B8 < 0x508；`2026-12-01-uimap-size-adjudication.md:11` 补 `operator new(0x4b8)` 直证。1288 是 PAL3A PDB 值，不是测量错误（同文件 :90） |
| **UISceneMap = 1012** | 我在 `2026-12-01-cgui-scenemap-gap.md:89,:92` 用 A 级写点反证：`0x450E6D mov [esi+0x448],0`、`0x45122B/0x451235/0x45123F`、`0x451255 mov eax,[esi+0x448]` ⇒ 对象 ≥0x454=1108，1012 端点（`m_state@0x3F0`）没有任何 UISceneMap 自身函数见证 |
| **CG_UI m_pHP = 4B 指针** | 我在 `2026-12-01-cgui-muidialog-evidence.md:28` 反证：唯一 A 级依据 `0x442E2A` 已归 CCBResultWindow；`+0x218C` 全库 3 条均属 UIScenePanel 链，CG_UI 实例读写取址 0（同文件 :55,:69）。156B 值槽仍是 B 级，未被推翻 |
| **MUIDialog = 1288** | 我在 `2026-12-01-cgui-muidialog-evidence.md:79,:93` 用 `0x4A1623 mov al,[esi+0x554]` 直接否证：1288 的尾在 0x508，对象却访问到 0x554 ⇒ 1288 不成立；1368 与 1384 机器码不可区分。1384 本身**未被推翻**，只是仍未与 1368 分开（`2026-11-30-muidialog-1384-verify.md:101`：「1288 是缺尾 96B 的历史尺寸」） |
| **CG_UI m_pHP = 156B**（卡面点名的条目） | **未被推翻，仍是 B 级待证**：`2026-12-01-cgui-muidialog-evidence.md:19` 判「156B 值槽（UIStatic 152 + 对齐），B 级」；被推翻的是它的 4B 指针旧形态（同文件 :28）。写在这里是为了不让它被误当成已定论 |
| **MUIDialog = 1384**（卡面点名的条目） | **未被推翻，只是与 1368 不可区分**：`2026-12-01-cgui-muidialog-evidence.md:93` 说目标值取 1368（已见下界）或 1384（PDB 尾段）；`2026-11-30-muidialog-1384-verify.md:101` 只否掉 1288。若有人引用 1384 为定论，需先补 §2.2 缺的 96B 归属 |
| **#133 的「96B 差额」** | 我在 `2026-12-01-cgui-scenemap-gap.md:7` 自查纠正：实际差额 196（0x4EB0 到 m_Exit@0x5368），不是 96；同文件 :18 更正下一成员名 |
| **#133 的「UISceneMap=232」** | `2026-12-01-cgui-scenemap-gap.md:130,:134`：232 与 1208 不能同时成立；若采 PDB/槽宽/§2.4 的 1108 下界，196 属 UISceneMap，232 路线需另开卡找槽内对象 |

## 4. 零落地

- `git status --porcelain data/annotations/` 为既有旁观改动（ScriptSystemData.json / UIButton.json，均非本卡写入）；本卡未改任何 JSON。
- 未跑 apply/export/codegen/probe/match；只新增本文件与 `data/status/size_candidates_20261201.json`。
- 仓内 `pipeline/_logs/` 的 mtime 变化来自他人管线，不是本卡。
