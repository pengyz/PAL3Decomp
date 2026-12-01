# 尺寸修正终局路线图（五条线三态汇总 + 缺探针 + 优先级，零落地）

> 任务 #130。五条线：UIStatic / UIListBox+UIMap / MUIDialog / CG_UI / UISceneMap。只汇总与判态，不改注解、不跑管线。

## 0. 摘要

| 线 | 当前注解 | 目标 | 三态 | 一句话 |
|---|---|---|---|---|
| UIStatic | 152 | 152（定谳） | **放弃 160 线** | 152 由 MainEquipUI `+0x28290` 地址闭合定谳；160 作废 |
| UIListBox+UIMap | 72 / 152 | UIListBox 1288（PDB，已排除） | **放弃 1288** | #127：无 sizeof/stride 直证，stride 0x4B8/0x4BC<0x508 ⇒ 1288 被排除；72 有指令支持；0x43dfc0 类身份另列探针 |
| MUIDialog | 1288 | 1384 | **缺探针** | 1288 被读点否证；1384 只有 PDB+16 处闭合，无直接 sizeof |
| CG_UI | 39240 | 39240（`m_pHP` 改值成员） | **缺探针** | 类型改值 size 不变，但只有 B 级，缺类内 A 级指令 |
| UISceneMap | 1012 | 1012 或 1208（待裁） | **缺探针** | 两者都无 PAL3 直证；原两个 ctor 候选均被证伪 |

**当前可立即落地清单：空。** 原因：UIStatic 已定谳；其余四条都缺 PAL3 直接证据（CG_UI 仅 B 级）。下一批应先补探针，不直接改注解。

## 1. 取证状态总表（来源卡 + 路径 + 行号）

| 线 | 来源卡 | 盘上依据 | 行号 | 关键事实 |
|---|---|---|---|---|
| UIStatic | #116/#127/#129 | `docs/audit/2026-11-30-uistatic-tail8-type.md` | 117-119 | 定谳：160 作废，152 唯一成立 |
| 〃 | 〃 | 同上 | 124-138 | MainEquipUI `+0x28290` 按 152 布局精确命中 |
| 〃 | 〃 | `docs/audit/2026-11-30-uistatic-160-migration.md` | 3 | 160 闭包落地不成立（实验记录） |
| UIListBox+UIMap | #127 | `docs/audit/2026-12-01-uilistbox-1288-evidence.md` | 11-19 | 1288 无 sizeof/stride 直证；stride 0x4B8/0x4BC<0x508 ⇒ 排除 |
| 〃 | 〃 | 同上 | 36-42 | E16-E22：连续构造间距 0x4B8/0x4BC；全库 push 0x508=0 |
| 〃 | #117 | `docs/audit/2026-11-30-uilistbox-1288-verify.md` | 11-16,42-53 | 旧结论（缺 stride）；外层间距解释已被 #127 :13 修正为上界排除 |
| 〃 | 〃 | 同上 | 42-53 | 0x4B8/0x4BC/0x4C8 是外层子对象间距（旧解释，已由 #127 上界排除替代） |
| 〃 | 〃 | `docs/audit/munk_census_20261126.json` | 1044 | UIMap=152 有 `??_L` stride 0x98 证据（无待改尺寸） |
| MUIDialog | #118 | `docs/audit/2026-11-30-muidialog-1384-verify.md` | 5-12 | 1288 被否证；1384 由 PDB+16 处闭合支持 |
| 〃 | 〃 | 同上 | 44-55 | `[esi+0x554]` 字节读 ⇒ 下界 0x555，4B 对齐 0x558=1368 |
| 〃 | 〃 | 同上 | 110-114 | PropUI/UIChatRest 间距 0x514/0x52c 与 1384 冲突 |
| CG_UI | #119 | `docs/audit/2026-11-30-cgui-tail-verify.md` | 29-48 | `m_pHP` 值成员 B 级；pointer 证据被证伪 |
| 〃 | 〃 | 同上 | 80-90 | 两项可 B 级先行，但按纪律需 A 级再改 |
| 〃 | #126 | `docs/audit/2026-12-01-cgui-tail-design.md` | 25-40,59 | 选 (a) 改值成员、size 不变；(a) 为 B 级 |
| UISceneMap | #120 | `docs/audit/2026-11-30-uiscenemap-verify.md` | 5-13 | 1012 vs 1208，仅算术闭合、无独立 sizeof |
| 〃 | #128 | `docs/audit/2026-12-01-uiscenemap-design.md` | 20-46 | 1208/1012 都无直证；0x44FFE0=UIGameOver ctor |
| 〃 | 〃 | 同上 | 36 | 结论：不可落地 |

## 2. 三态判定

- **放弃（160 线）**：UIStatic 保持 152。`docs/audit/2026-11-30-uistatic-tail8-type.md:117-119` 是 lead 定谳；`124-138` 的 `0x28290` 地址闭合是独立反证。160 的 A 级读点（`[esi+0x486c/+0x4870]`）只能证明 ≥160，但被地址闭合推翻，按定谳不采纳。
- **放弃 1288（UIListBox）**：#127 已用全库 `push 0x508`=0 与连续构造间距 0x4B8/0x4BC<0x508 把 1288 排除；72 由 `0x43dcd0` 末写 `[esi+0x44]` 支持。残留的是「`0x43dfc0`（vtable 0x56ad40，体内写到 0x4b4）到底是不是 UIListBox」的身份问题，见 P-ULB。
- **缺探针（MUIDialog 1384、CG_UI 值成员、UISceneMap 1012/1208）**：三者都只有 PDB/闭合/B 级证据，没有 PAL3 类的直接 sizeof、分配点或正确身份。
- **可落地**：空。

> 口径更正：初版按 #117 旧结论把 UIListBox 记「缺探针」，与 checklist2 的「1288 已被步长反证」不一致；现按 #127 `:11-19`/`:36-42` 修正为「放弃 1288」。0x4B8 与 UISceneMap 的 1208 同值只是巧合，UIListBox 的反证来自 stride 上界（0x4B8/0x4BC<0x508），不是 UISceneMap 的尺寸。

## 3. 缺探针清单（可执行形态）

| ID | 目标 | 具体形态 | 在哪找 | 判成功 |
|---|---|---|---|---|
| P-ULB | `0x43dfc0` 的类身份（1288 已排除） | ①找写 `mov dword ptr [reg],56AD40h` 的函数；②找 `push 4B8h; call ??2@YAPAXI@Z` 后接 `call 0x43dfc0` 的分配点；③核 `0x43dfc0` 体内最大写点（#127 已给 `[esi+0x4b4]`）并回读类名归属 | `original/PAL3.exe.asm` 的 `0x43dfc0` 及调用点；`_disasm_cache.txt` 搜 `56ad40`/`43dfc0`；`asm/pal3/decomp/UIListBox*.json` | 命中即裁类名（是否 UIListBox）；不改变 1288 已排除与 72/1208 尺寸 |
| P-MD | MUIDialog 直接 sizeof/ctor | 找写 `[obj+0x554]`/`[obj+0x53c]` 的 ctor，或 `push 568h; call ??2@YAPAXI@Z; call <ctor>`；并核 PropUI 0x5098 / UIChatRest 0x7a8 的下一成员 | `original/PAL3.exe.asm`、`asm/pal3/decomp/MUIDialog*.json`、`_disasm_cache.txt` | 拿到 0x568 分配点或冲突解释 |
| P-CG | CG_UI 类内 `m_pHP@0x218c` 的 A 级值访问 | `lea reg,[reg+218Ch]` / `mov reg,[reg+218Ch]` / `mov [reg+218Ch],reg`，且基址来自 CG_UI 方法 | `asm/pal3/decomp/CG_UI*.json`、`original/PAL3.exe.asm` 的 CG_UI 方法体 | 命中即 A 级，可改 `UIStatic *`→`UIStatic`（size 不变） |
| P-USM | UISceneMap 真 ctor/dtor 与 sizeof | ①找 `mov dword ptr [reg],56B0B4h/56B14Ch` 写点；②找 `push imm(4A0h..4C0h); call ??2@YAPAXI@Z` 后紧跟写 `[obj+0x3F0]`；③核 UIGameFrm +0xF40 的 1108B | `original/PAL3.exe.asm` 123xxx/1254xx、`asm/pal3/decomp/UISceneMap*.json`、`_disasm_cache.txt` 搜 56B0B4/56B14C | 锁定真 ctor 且 sizeof∈{1012,1208} |

## 4. 优先级与理由

| 序 | 探针 | 理由 |
|---|---|---|
| 1 | P-CG | 收益=修正 `m_pHP` 语义、size 不变、影响面 0；成本=一条类内 A 级指令 |
| 2 | P-MD | 16 成员/1,536B 闭合已是 B 级，缺的只是直接 sizeof；冲突类可同批核 |
| 3 | P-ULB | 1288 已被 #127 排除；剩余是 `0x43dfc0` 类身份，影响 6 类 12 成员命名，不改尺寸 |
| 4 | P-USM | 身份链最长（两候选已证伪、真 ctor 未知），影响仅 2 处内联，放最后 |

## 5. 风险

1. 任一条落地都会触发类型尺寸传递闭包（C10）；`docs/knowledge/struct_hole_fill_campaign_20261126.md:143` 记 UIListBox 1208 已触发 280 项 C10，1288/1384 未实测。
2. UISceneMap 若裁 1208，`UISceneFrm.m_face` 需 +196（3288→3484）；`UIGameFrm` 1108B 字节占位需另裁。
3. MUIDialog 1384 与 PropUI/UIChatRest 的 0x514/0x52c 间距冲突未解，整批改会重叠。
4. CG_UI 若坚持 A 级，B 级证据不足以上线；改类型 size 不变，但表达式类型变化可能引入 C10。
5. PDB 仅 PAL3A 参考，不得单独作落地依据。

## 6. 复现与边界

- 当前尺寸：`python3 -c "import json;[print(c,json.load(open(f'data/annotations/structs/{c}.json'))['binary_size']) for c in ['UIStatic','UIListBox','UIMap','MUIDialog','CG_UI','UISceneMap']]"`
- 三态与探针：`python3 -c "import json;d=json.load(open('data/status/size_fix_roadmap_20261201.json'));print([(x['id'],x['state']) for x in d['lines']])"`
- 零落地：本卡只新增 `docs/audit/2026-12-01-size-fix-roadmap.md`、`data/status/size_fix_roadmap_20261201.json`；未改 `data/annotations/structs/*`、未跑 apply/export/codegen/probe/match。`git status` 的 `UIButton.json` M 属并发卡（mtime 23:51，早于 claim），与本卡无关。
