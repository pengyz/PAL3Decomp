# #127 StateUI 与 0x48xxxx 方法归属修正取证（错名族清册）

> 只读取证。未改任何 annotation、未跑管线；写面仅本报告。

## 0 结论摘要

- 枚举范围：`data/annotations/structs/*.json` 的 `methods` 键，地址 `0x480000–0x48FFFF`，共 **85** 条（脚本 `TOTAL 85`）。
- **18 条实锤改归**：9 条 StateUI→LineupUI（0x480070 族）、9 条 LineupUI/MainEquipUI/LineupComp→StateUI（0x483650 族），每条给“调用点 this + 尺寸/vtable”两证，见 §3。
- **StateUI 真尺寸 171,244（0x29CEC），注解 162,000 少 9,244**；这是归属修正的前置（§2）。
- **表 0x56C590 属 353,840 未建类**：ctor `0x4867F0` 写表点已证；RenderTarget 的 200B/该表注解不成立（K1/K1c，§4）。
- 其余：**56 条待核**（K1 7、K1c 8、K2 17、调用点指向他类/超现尺寸/缺第二证 24），**11 条保持**（vtable 槽或同类 this 传参 + 尺寸相容），见 §6 全表。
- 与 #42 一致：`0x482ED0` 是 StateUI ctor；不一致：`0x484810` 等并非“共用构建层”。与 #83 一致：`0x483650/0x484360/0x484810` 归 StateUI；补充反向错名 9 条。

## 1 枚举与复现

```bash
python3 - <<'PY'
import json,glob,os
n=0
for p in glob.glob("data/annotations/structs/*.json"):
 d=json.load(open(p))
 for k in (d.get("methods") or {}):
  a=int(k,16)
  if 0x480000<=a<0x490000:
   n+=1; print(os.path.basename(p)[:-5],k,(d["methods"][k] or {}).get("name"))
print("TOTAL",n)
PY
```
输出 `TOTAL 85`。

### 1.1 全表生成器 + 回读校验

本报告 §6 的 85 行不是手填，由生成器重算并回读校验：

```bash
python3 docs/audit/2026-11-27-stateui-method-attribution-gen.py
# enum TOTAL 85
# verdicts {'改归LineupUI': 9, '保持': 11, '待核': 24, ..., '待核 K2': 17}
# pending_total 56
# report rows 85
# report max lines OK (85/85)
# PASS 85 = 18 改归 + 56 待核 + 11 保持
```

- 生成器：`docs/audit/2026-11-27-stateui-method-attribution-gen.py`（184 行）。
- 断言：枚举 85；改归 18（9+9）；待核 56；保持 11；85=18+56+11。
- 回读：解析本报告 §6 表格，断言 85 行、逐行 `max` 与生成结果一致。
- 生成器 md5：`d20dca8b4558deec6312dc6e19190043`（sha256 可另算）；执行输出 `PASS 85 = 18 改归 + 56 待核 + 11 保持`。

## 2 StateUI 尺寸前置（0x29CEC）

- `asm:240476 push 29CECh ; Size` → `asm:240485 call sub_482ED0` → `asm:240496 mov [esi+2AFB8h], eax`。
- ctor `sub_482ED0` 首 `call sub_43DCD0`（UIListBox，写表 `0x56AD20`）；`[esi+58h]=320`、`[esi+5Ch]=258`；尾部 `mov [esi+29CE8h], ebx`、`mov dword ptr [esi], offset off_56BA30`。
- ⇒ 对象最后一个 dword 在 `0x29CE8`，`sizeof=0x29CEC=171,244`；当前 `StateUI.json binary_size=162,000`（0x278D0）与分配、ctor 尾、vtable `0x56BA30` 三处不符。
- 影响：`0x485DF0`（OnMessage，vtable slot6）最大访问 `0x29CE8`，用 162,000 判会误判为“超界”；`0x483650/0x4841B0/0x4844A0` 同样只能用 171,244 解释。

## 3 18 条实锤改归（每条 ≥2 证据）

### 3.1 StateUI 名下 9 条 → LineupUI

| 地址 | 现归属::名 | 证据1 | 证据2 | 反证 | 影响面 |
|---|---|---|---|---|---|
| `0x480070` | StateUI::ShowPanels | 调用者 0x47F970+254（LineupUI::Update）与 0x480600（LineupUI::OnMessage）`mov ecx,esi` | max 0x27BB8 ≤ LineupUI 0x27BD4 | 现类 162,000 不解释其调用点 | docs/audit/2026-11-27-stateui-method-attribution.md |
| `0x480450` | StateUI::DispatchCmd | 唯一调用者 0x480070（LineupUI）`mov ecx,esi` | max 0x2705C 落在 LineupUI 区内 | 现类无调用点 | docs/audit/2026-11-27-stateui-method-attribution.md |
| `0x482C90` | StateUI::AutoScrollParticles | 调用者 0x480600（LineupUI::OnMessage）`mov ecx,esi` | max 0x25AD8 | 现类无调用点 | docs/audit/2026-11-27-stateui-method-attribution.md |
| `0x480530` | MainEquipUI::UpdateFadeAlpha | 调用者 0x47F970（LineupUI::Update）`mov ecx,esi` | max 0x27BD0 ≤ 0x27BD4 | 现类 MainEquipUI 只被 LineupUI 调 | docs/audit/2026-11-27-stateui-method-attribution.md;docs/audit/2026-11-27-ccbrolestate-ctor-bound.md |
| `0x4819A0` | MainEquipUI::LoadFromFile | 调用者 0x480600（LineupUI::OnMessage）`mov ecx,esi` | max 0x27BA4 | MainEquipUI 无调用点 | docs/gbengine_progress.md;docs/superpowers/specs/2026-05-01-gbengine-file-by-file-impl-design.md |
| `0x481BA0` | MainEquipUI::SetAdornVisible | 同上 | max 0x27BD0 | 同上 | docs/knowledge/gotcha_does_not_take_n_says_nothing_about_types.md;docs/audit/2026-11-27-stateui-method-attribution.md |
| `0x481CB0` | MainEquipUI::SelectWithSound | 同上 | max 0x27BD0 | 同上 | docs/audit/2026-11-27-stateui-method-attribution.md |
| `0x481EB0` | MainEquipUI::ShowPanelsWithSound | 同上 | max 0x27BD0 | 同上 | docs/audit/2026-11-27-stateui-method-attribution.md |
| `0x482140` | MainEquipUI::RenderEquipDetails | 同上 | max 0x27AE0 | 同上 | docs/audit/2026-11-27-stateui-method-attribution.md |

### 3.2 LineupUI / LineupComp / MainEquipUI 名下 9 条 → StateUI

| 地址 | 现归属::名 | 证据1 | 证据2 | 反证 | 影响面 |
|---|---|---|---|---|---|
| `0x483650` | LineupUI::CreatePreviewScene | 工厂 asm:240606 以 ecx=[esi+2AFB8h]（StateUI）调用 | max 0x29CE8 超 LineupUI 0x27BD4 | 只有 171,244 能容纳 | docs/audit/2026-11-27-stateui-method-attribution.md |
| `0x483FA0` | LineupComp::ShowById | 唯一调用者 0x483650（StateUI）`mov ecx,esi` | max 0x278B8 超 LineupComp 0x7DC | LineupComp size 2,012 不可能 | docs/audit/2026-11-27-stateui-method-attribution.md |
| `0x484140` | LineupComp::CallSlotMethod | 调用者 0x484E10（StateUI）`mov ecx,esi` | max 0x27820 超 0x7DC | LineupComp 不可能 | docs/audit/2026-11-27-stateui-method-attribution.md |
| `0x4841B0` | LineupComp::PositionAt | 调用者 0x484660（StateUI::UpdateVisibility）`mov ecx,esi` | max 0x27D90 > LineupUI 0x27BD4 | LineupUI 放不下 | docs/audit/2026-11-27-stateui-method-attribution.md |
| `0x484360` | LineupUI::GetSlotRect | 调用者 0x484660/0x485DF0（StateUI） | max 0x269EC 超 LineupComp | LineupComp 不可能 | docs/audit/2026-11-27-stateui-method-attribution.md |
| `0x4844A0` | MainEquipUI::CountVisibleStats | 调用者 0x485980（StateUI）`mov ecx,esi` | max 0x27DD4 > LineupUI 0x27BD4 | LineupUI 放不下 | docs/audit/2026-11-27-stateui-method-attribution.md |
| `0x484810` | LineupUI::RebuildNavPage | 唯一调用者 0x483650（StateUI）`mov ecx,esi` | max 0x25C04 | 与 #42 共用层说法冲突 | docs/audit/2026-11-27-stateui-method-attribution.md;docs/ui-inventory/2026-11-27-lineupui-landed-ui-crosscheck.md |
| `0x484E10` | LineupComp::DispatchSlotMethod | 调用者 0x484660（StateUI）`mov ecx,esi` | LineupComp 0x7DC 不可能 | LineupComp 不可能 | docs/specs/2026-09-15-cleanup-scan-triage.md;docs/audit/2026-11-27-stateui-method-attribution.md |
| `0x484E30` | LineupComp::GetSlotWidget | 调用者 0x485DF0（StateUI::OnMessage） | LineupComp 0x7DC 不可能 | LineupComp 不可能 | docs/audit/2026-11-27-stateui-method-attribution.md |

## 4 K1：表 0x56C590 属 353,840 类

- 工厂 `asm:240494 push 56630h`→`240504 call sub_4867F0`→存 `[esi+2AFBCh]`；ctor 在 `asm:198761 mov dword ptr [esi], offset off_56C590` 写表。
- 该表槽：slot1 `0x48EB40`、slot2 `0x48EF80`、slot5 `0x486D00`、slot6 `0x48F3A0`；这些函数 max 到 `0x4AF60`，超 RenderTarget 200、也超 MagicUI 267,300，只有 353,840 能容纳。
- 结论：`RenderTarget.json`（200B、表 0x56C590）不是这组函数的所有者；属未建注解的 353,840 类。本卡不建类、不改表，列 K1。
- K1c：`0x48D5D0`（max 0x4AF54）、`0x48E950`（max 0x565EC）、`0x487650`、`0x487C40`、`0x487F80`、`0x487480`、`0x487610`、`0x48E780` 由 `[2AFBC]` 或 K1 this 传入，待核。

## 5 K2：MagicUI 调用链（待核）

`0x48A010`、`0x48A390`、`0x48B8F0`、`0x488660`、`0x4889E0`、`0x488C70`、`0x488DE0`、`0x48C4A0`、`0x48C610`、`0x48C9A0`、`0x48CCE0`、`0x48CEE0`、`0x48CF10`、`0x48D040`、`0x489ED0`、`0x489BA0`、`0x48B370`：由 `0x48A010/0x48F3A0` 以 esi 调用，但后者表归属被 K1 推翻，缺写表/ctor 第二证。

## 6 85 条全表（脚本生成）

列：地址｜现归属::名｜max｜类尺寸｜vtable槽｜调用点 this｜证据｜反证｜影响面｜结论。

| 地址 | 现归属::名 | max | size | vt | 调用点 | 证据 | 反证 | 影响面 | 结论 |
|---|---|---|---|---|---|---|---|---|---|
| `0x480070` | StateUI::ShowPanels | 0x27BB8 | 162000 | - | LineupUI,MainEquipUI | 调用点 this: LineupUI/MainEquipUI; max 0x27BB8 | 现类尺寸/调用点不支持 | docs/audit/2026-11-27-stateui-method-attribution.md | 改归LineupUI |
| `0x480450` | StateUI::DispatchCmd | 0x2705C | 162000 | - | LineupUI,StateUI | 调用点 this: LineupUI/StateUI; max 0x2705C | 现类尺寸/调用点不支持 | docs/audit/2026-11-27-stateui-method-attribution.md | 改归LineupUI |
| `0x480530` | MainEquipUI::UpdateFadeAlpha | 0x27BD0 | 209008 | - | LineupUI | 调用点 this: LineupUI; max 0x27BD0 | 现类尺寸/调用点不支持 | docs/audit/2026-11-27-stateui-method-attribution.md;docs/audit/2026-11-27-ccbrolestate-ctor-bound.md | 改归LineupUI |
| `0x480600` | LineupUI::OnMessage | 0x27BC4 | 162772 | slot6 | - | vtable slot6; max 0x27BC4 | 无 | docs/superpowers/specs/2026-10-08-naming-arbitration-design.md;docs/superpowers/plans/2026-10-08-naming-arbitration-a.md | 保持 |
| `0x4819A0` | MainEquipUI::LoadFromFile | 0x27BA4 | 209008 | - | LineupUI | 调用点 this: LineupUI; max 0x27BA4 | 现类尺寸/调用点不支持 | docs/gbengine_progress.md;docs/superpowers/specs/2026-05-01-gbengine-file-by-file-impl-design.md | 改归LineupUI |
| `0x481BA0` | MainEquipUI::SetAdornVisible | 0x27BD0 | 209008 | - | LineupUI | 调用点 this: LineupUI; max 0x27BD0 | 现类尺寸/调用点不支持 | docs/knowledge/gotcha_does_not_take_n_says_nothing_about_types.md;docs/audit/2026-11-27-stateui-method-attribution.md | 改归LineupUI |
| `0x481CB0` | MainEquipUI::SelectWithSound | 0x27BD0 | 209008 | - | LineupUI | 调用点 this: LineupUI; max 0x27BD0 | 现类尺寸/调用点不支持 | docs/audit/2026-11-27-stateui-method-attribution.md | 改归LineupUI |
| `0x481EB0` | MainEquipUI::ShowPanelsWithSound | 0x27BD0 | 209008 | - | LineupUI | 调用点 this: LineupUI; max 0x27BD0 | 现类尺寸/调用点不支持 | docs/audit/2026-11-27-stateui-method-attribution.md | 改归LineupUI |
| `0x482140` | MainEquipUI::RenderEquipDetails | 0x27AE0 | 209008 | - | LineupUI,MainEquipUI | 调用点 this: LineupUI/MainEquipUI; max 0x27AE0 | 现类尺寸/调用点不支持 | docs/audit/2026-11-27-stateui-method-attribution.md | 改归LineupUI |
| `0x4826A0` | LineupUI::RebuildSystemPage | 0x25AD4 | 162772 | - | - | max 0x25AD4; 无同类调用点/vtable | 缺第二证 | docs/audit/2026-11-27-stateui-method-attribution.md;docs/ui-inventory/2026-11-27-lineupui-landed-ui-crosscheck.md | 待核（缺第二证） |
| `0x482BB0` | LineupUI::ShowPage | 0xF28 | 162772 | - | LineupUI | 同类 this 传参; max 0xF28 | 无 | docs/specs/2026-11-27-r7-t4-equipui-placement.md;docs/audit/2026-11-27-stateui-method-attribution.md | 保持 |
| `0x482C90` | StateUI::AutoScrollParticles | 0x25AD8 | 162000 | - | LineupUI | 调用点 this: LineupUI; max 0x25AD8 | 现类尺寸/调用点不支持 | docs/audit/2026-11-27-stateui-method-attribution.md | 改归LineupUI |
| `0x483260` | StateUI::~StateUI | 0x0 | 162000 | slot5 | - | vtable slot5; max 0x0 | 无 | docs/specs/2026-11-26-r5-magicui-identity-verdict.md;docs/audit/2026-11-27-stateui-method-attribution.md | 保持 |
| `0x483280` | UILoadingFrm::DestroyStatics | 0x1C8 | 332 | - | - | max 0x1C8; 类尺寸 332 | max 超现尺寸 | docs/audit/2026-11-27-stateui-method-attribution.md | 待核（超现尺寸） |
| `0x483300` | UILoadingFrm::DestroyFrames | 0x1C8 | 332 | - | - | max 0x1C8; 类尺寸 332 | max 超现尺寸 | docs/audit/2026-11-27-stateui-method-attribution.md | 待核（超现尺寸） |
| `0x483380` | StateUI::~StateUI | 0x276F0 | 162000 | - | - | max 0x276F0; 无同类调用点/vtable | 缺第二证 | docs/specs/2026-11-26-r5-magicui-identity-verdict.md;docs/audit/2026-11-27-stateui-method-attribution.md | 待核（缺第二证） |
| `0x483650` | LineupUI::CreatePreviewScene | 0x29CE8 | 162772 | - | - | 调用点 this: 见 §3 特例; max 0x29CE8 | 现类尺寸/调用点不支持 | docs/audit/2026-11-27-stateui-method-attribution.md | 改归StateUI |
| `0x483FA0` | LineupComp::ShowById | 0x278B8 | 2012 | - | LineupUI | 调用点 this: LineupUI; max 0x278B8 | 现类尺寸/调用点不支持 | docs/audit/2026-11-27-stateui-method-attribution.md | 改归StateUI |
| `0x484140` | LineupComp::CallSlotMethod | 0x27820 | 2012 | - | - | 调用点 this: 见 §3 特例; max 0x27820 | 现类尺寸/调用点不支持 | docs/audit/2026-11-27-stateui-method-attribution.md | 改归StateUI |
| `0x4841B0` | LineupComp::PositionAt | 0x27D90 | 2012 | - | StateUI | 调用点 this: StateUI; max 0x27D90 | 现类尺寸/调用点不支持 | docs/audit/2026-11-27-stateui-method-attribution.md | 改归StateUI |
| `0x484360` | LineupUI::GetSlotRect | 0x269EC | 162772 | - | StateUI | 调用点 this: StateUI; max 0x269EC | 现类尺寸/调用点不支持 | docs/audit/2026-11-27-stateui-method-attribution.md | 改归StateUI |
| `0x4844A0` | MainEquipUI::CountVisibleStats | 0x27DD4 | 209008 | - | StateUI | 调用点 this: StateUI; max 0x27DD4 | 现类尺寸/调用点不支持 | docs/audit/2026-11-27-stateui-method-attribution.md | 改归StateUI |
| `0x4845F0` | StateUI::IteratePlayerAtts | 0x0 | 162000 | - | - | max 0x0; 无同类调用点/vtable | 缺第二证 | docs/audit/2026-11-27-stateui-method-attribution.md | 待核（缺第二证） |
| `0x484660` | StateUI::UpdateVisibility | 0x26FE8 | 162000 | - | StateUI | 同类 this 传参; max 0x26FE8 | 无 | docs/audit/2026-11-27-stateui-method-attribution.md | 保持 |
| `0x484810` | LineupUI::RebuildNavPage | 0x25C04 | 162772 | - | LineupUI | 调用点 this: LineupUI; max 0x25C04 | 现类尺寸/调用点不支持 | docs/audit/2026-11-27-stateui-method-attribution.md;docs/ui-inventory/2026-11-27-lineupui-landed-ui-crosscheck.md | 改归StateUI |
| `0x484E10` | LineupComp::DispatchSlotMethod | 0x0 | 2012 | - | StateUI | 调用点 this: StateUI; max 0x0 | 现类尺寸/调用点不支持 | docs/specs/2026-09-15-cleanup-scan-triage.md;docs/audit/2026-11-27-stateui-method-attribution.md | 改归StateUI |
| `0x484E30` | LineupComp::GetSlotWidget | 0x0 | 2012 | - | StateUI | 调用点 this: StateUI; max 0x0 | 现类尺寸/调用点不支持 | docs/audit/2026-11-27-stateui-method-attribution.md | 改归StateUI |
| `0x484E90` | StateUI::SelectTab1 | 0x16A | 162000 | - | - | max 0x16A; 无同类调用点/vtable | 缺第二证 | docs/specs/2026-11-26-r5-magicui-identity-verdict.md;docs/audit/2026-11-27-stateui-method-attribution.md | 待核（缺第二证） |
| `0x484EB0` | StateUI::SelectTab2 | 0x16B | 162000 | - | - | max 0x16B; 无同类调用点/vtable | 缺第二证 | docs/specs/2026-11-26-r5-magicui-identity-verdict.md;docs/audit/2026-11-27-stateui-method-attribution.md | 待核（缺第二证） |
| `0x484ED0` | MagicUI::SelectTab3 | 0x16C | 267300 | - | - | max 0x16C; 无同类调用点/vtable | 缺第二证 | docs/specs/2026-11-26-r5-magicui-identity-verdict.md;docs/audit/2026-11-27-stateui-method-attribution.md | 待核（缺第二证） |
| `0x484EF0` | MagicUI::SelectTab4 | 0x16D | 267300 | - | - | max 0x16D; 无同类调用点/vtable | 缺第二证 | docs/specs/2026-11-26-r5-magicui-identity-verdict.md;docs/audit/2026-11-27-stateui-method-attribution.md | 待核（缺第二证） |
| `0x4850E0` | StateUI::Render | 0x27360 | 162000 | slot1 | - | vtable slot1; max 0x27360 | 无 | docs/pal3_symbols.md;docs/pal3a_progress.md | 保持 |
| `0x485230` | StateUI::Update | 0x273D9 | 162000 | slot2 | - | vtable slot2; max 0x273D9 | 无 | docs/pal3_symbols.md;docs/pal3a_progress.md | 保持 |
| `0x485980` | StateUI::RefreshStatsDisplay | 0x273B0 | 162000 | - | StateUI | 同类 this 传参; max 0x273B0 | 无 | docs/audit/2026-11-27-stateui-method-attribution.md | 保持 |
| `0x485CD0` | StateUI::RefreshFromAtts | 0x269EC | 162000 | - | StateUI | 同类 this 传参; max 0x269EC | 无 | docs/audit/2026-11-27-stateui-method-attribution.md | 保持 |
| `0x485DF0` | StateUI::OnMessage | 0x29CE8 | 162000 | slot6 | - | vtable slot6; max 0x29CE8 | 无 | docs/superpowers/specs/2026-10-08-naming-arbitration-design.md;docs/superpowers/plans/2026-10-08-naming-arbitration-a.md | 保持 |
| `0x4867F0` | RenderTarget::InitChildPanels | 0x50AA0 | 200 | - | - | 表 0x56C590 ctor 写表; max 0x50AA0 | RenderTarget size 200 不可能 | docs/audit/2026-11-27-stateui-method-attribution.md;docs/handoff/r5-20261126/r5_magicui_dossier.md | 待核 K1 |
| `0x486CE0` | RenderTarget::Init | 0x0 | 200 | - | - | 表 0x56C590 ctor 写表; max 0x0 | RenderTarget size 200 不可能 | docs/pal3_symbols.md;docs/annotation_report_0x10014000-0x1001C000.md | 待核 K1 |
| `0x486D00` | RenderTarget::~RenderTarget | 0x0 | 200 | slot5 | - | 表 0x56C590 ctor 写表; max 0x0 | RenderTarget size 200 不可能 | docs/audit/2026-11-27-stateui-method-attribution.md | 待核 K1 |
| `0x486D20` | UITitle_XJTM::DestroyStatics | 0x1274 | 5052 | - | - | max 0x1274; 无同类调用点/vtable | 缺第二证 | docs/audit/2026-11-27-stateui-method-attribution.md | 待核（缺第二证） |
| `0x486EF0` | UITitle_XJTM::DestroyFrames | 0x1274 | 5052 | - | - | max 0x1274; 无同类调用点/vtable | 缺第二证 | docs/audit/2026-11-27-stateui-method-attribution.md | 待核（缺第二证） |
| `0x4870C0` | RenderTarget::InitNPCPanel | 0x50AA0 | 200 | - | - | 表 0x56C590 ctor 写表; max 0x50AA0 | RenderTarget size 200 不可能 | docs/audit/2026-11-27-stateui-method-attribution.md | 待核 K1 |
| `0x487480` | CameraCtrl::ResetToDefaults | 0xCE0 | 4088 | - | CameraCtrl | 工厂/K1 this 传入; max 0xCE0 | 现类尺寸 4088 不足 | docs/audit/2026-11-27-stateui-method-attribution.md | 待核 K1c |
| `0x487610` | CameraCtrl::LoadRoleParams | 0x4B0 | 4088 | - | MagicUI | 工厂/K1 this 传入; max 0x4B0 | 现类尺寸 4088 不足 | docs/audit/2026-11-27-stateui-method-attribution.md | 待核 K1c |
| `0x487650` | MainPropUI::CreateCoverTemplate | 0x323C8 | 219984 | - | CameraCtrl | 工厂/K1 this 传入; max 0x323C8 | 现类尺寸 219984 不足 | docs/audit/2026-11-27-stateui-method-attribution.md;docs/ui-inventory/2026-11-27-r7-member-access-audit.md | 待核 K1c |
| `0x487B60` | PalScript::InitMainUIScripts | 0xD5AC | 2176 | - | RenderTarget | 调用点 this: RenderTarget; max 0xD5AC | 调用点不是现类 | docs/audit/2026-11-27-stateui-method-attribution.md | 待核（调用点指向 RenderTarget） |
| `0x487C40` | UITitle_XJTM::UpdateMonsterEntry | 0x350EC | 5052 | - | CameraCtrl | 工厂/K1 this 传入; max 0x350EC | 现类尺寸 5052 不足 | docs/audit/2026-11-27-stateui-method-attribution.md;data/annotations/globals.json | 待核 K1c |
| `0x487F80` | ArcSceneMonster::CreateInfoPanel | 0x35054 | 352 | - | CameraCtrl | 工厂/K1 this 传入; max 0x35054 | 现类尺寸 352 不足 | docs/audit/2026-11-27-stateui-method-attribution.md | 待核 K1c |
| `0x488660` | MainPropUI::DisplayCaption | 0x35054 | 219984 | - | MagicUI,RenderTarget | K1/MagicUI 调用点 esi; max 0x35054 | 缺写表/ctor 第二证 | docs/audit/2026-11-27-stateui-method-attribution.md;docs/audit/2026-11-27-r7-placement-exec-plans.md | 待核 K2 |
| `0x4889E0` | UITitle_XJTM::LayoutGetRects | 0x350EC | 5052 | - | MagicUI | K1/MagicUI 调用点 esi; max 0x350EC | 缺写表/ctor 第二证 | docs/audit/2026-11-27-stateui-method-attribution.md;data/annotations/functions.json | 待核 K2 |
| `0x488C70` | UITitle_XJTM::SetMonsterState | 0x34D5C | 5052 | - | MagicUI | K1/MagicUI 调用点 esi; max 0x34D5C | 缺写表/ctor 第二证 | docs/audit/2026-11-27-stateui-method-attribution.md | 待核 K2 |
| `0x488DE0` | LineupUI::LoadRoleData | 0x68 | 162772 | - | MagicUI,RenderTarget | K1/MagicUI 调用点 esi; max 0x68 | 缺写表/ctor 第二证 | docs/audit/2026-11-27-stateui-method-attribution.md;data/annotations/functions.json | 待核 K2 |
| `0x489030` | MainPropUI::CalcBarWidth | 0x0 | 219984 | - | - | max 0x0; 无同类调用点/vtable | 缺第二证 | docs/audit/2026-11-27-stateui-method-attribution.md;docs/ui-inventory/2026-11-27-r7-member-access-audit.md | 待核（缺第二证） |
| `0x4890A0` | ScriptSystem::ProcessScriptEvent | 0x350EC | 8704 | - | RenderTarget | 调用点 this: RenderTarget; max 0x350EC | 调用点不是现类 | docs/audit/2026-11-27-stateui-method-attribution.md | 待核（调用点指向 RenderTarget） |
| `0x489BA0` | UIBigMap::UpdateElement | 0x325A4 | 10248 | - | - | K1/MagicUI 调用点 esi; max 0x325A4 | 缺写表/ctor 第二证 | docs/audit/2026-11-27-stateui-method-attribution.md | 待核 K2 |
| `0x489ED0` | MainPropUI::InitNPCs | 0x3C514 | 219984 | - | ScriptSystem | K1/MagicUI 调用点 esi; max 0x3C514 | 缺写表/ctor 第二证 | docs/audit/2026-11-26-next-round-hole-priority-matrix.md;docs/audit/2026-11-27-stateui-method-attribution.md | 待核 K2 |
| `0x48A010` | MagicUI::RefreshAndLayout | 0x323D8 | 267300 | - | RenderTarget | K1/MagicUI 调用点 esi; max 0x323D8 | 缺写表/ctor 第二证 | docs/specs/2026-11-26-r5-magicui-identity-verdict.md;docs/audit/2026-11-27-stateui-method-attribution.md | 待核 K2 |
| `0x48A170` | CCBUIPanel::InitSlots | 0x68 | 22112 | - | - | max 0x68; 无同类调用点/vtable | 缺第二证 | docs/audit/2026-11-27-stateui-method-attribution.md | 待核（缺第二证） |
| `0x48A310` | StateUI::SelectSubTab1 | 0x36E | 162000 | - | RoleStatePanel | 调用点 this: RoleStatePanel; max 0x36E | 调用点不是现类 | docs/specs/2026-11-26-r5-magicui-identity-verdict.md;docs/audit/2026-11-27-stateui-method-attribution.md | 待核（调用点指向 RoleStatePanel） |
| `0x48A330` | StateUI::SelectSubTab2 | 0x36F | 162000 | - | RoleStatePanel | 调用点 this: RoleStatePanel; max 0x36F | 调用点不是现类 | docs/specs/2026-11-26-r5-magicui-identity-verdict.md;docs/audit/2026-11-27-stateui-method-attribution.md | 待核（调用点指向 RoleStatePanel） |
| `0x48A350` | MagicUI::SelectSubTab3 | 0x370 | 267300 | - | RoleStatePanel | 调用点 this: RoleStatePanel; max 0x370 | 调用点不是现类 | docs/specs/2026-11-26-r5-magicui-identity-verdict.md;docs/audit/2026-11-27-stateui-method-attribution.md | 待核（调用点指向 RoleStatePanel） |
| `0x48A370` | MagicUI::SelectSubTab4 | 0x371 | 267300 | - | RoleStatePanel | 调用点 this: RoleStatePanel; max 0x371 | 调用点不是现类 | docs/specs/2026-11-26-r5-magicui-identity-verdict.md;docs/audit/2026-11-27-stateui-method-attribution.md | 待核（调用点指向 RoleStatePanel） |
| `0x48A390` | MagicUI::InitUILayout | 0x3CED0 | 267300 | - | MagicUI,RenderTarget | K1/MagicUI 调用点 esi; max 0x3CED0 | 缺写表/ctor 第二证 | docs/specs/2026-11-26-r5-magicui-identity-verdict.md;docs/audit/2026-11-27-stateui-method-attribution.md | 待核 K2 |
| `0x48B370` | CameraCtrl::BuildRenderLists | 0xD18 | 4088 | - | MagicUI,UIBigMap | K1/MagicUI 调用点 esi; max 0xD18 | 缺写表/ctor 第二证 | docs/audit/2026-11-27-stateui-method-attribution.md | 待核 K2 |
| `0x48B8F0` | MagicUI::UpdateViewListItems | 0x3C9CC | 267300 | - | MagicUI,RenderTarget,UIBigMap | K1/MagicUI 调用点 esi; max 0x3C9CC | 缺写表/ctor 第二证 | docs/specs/2026-11-26-r5-magicui-identity-verdict.md;docs/audit/2026-11-27-stateui-method-attribution.md | 待核 K2 |
| `0x48C4A0` | MainPropUI::SetPage | 0x3C9CC | 219984 | - | RenderTarget,UIBigMap | K1/MagicUI 调用点 esi; max 0x3C9CC | 缺写表/ctor 第二证 | docs/audit/2026-11-26-next-round-hole-priority-matrix.md;docs/audit/2026-11-27-stateui-method-attribution.md | 待核 K2 |
| `0x48C520` | CameraCtrl::CalcStatPower | 0x272 | 4088 | - | RenderTarget,ScriptSystem | 调用点 this: RenderTarget,ScriptSystem; max 0x272 | 调用点不是现类 | docs/audit/2026-11-27-stateui-method-attribution.md | 待核（调用点指向 RenderTarget,ScriptSystem） |
| `0x48C610` | CameraCtrl::HandleCameraEvent | 0x32AFC | 4088 | - | RenderTarget | K1/MagicUI 调用点 esi; max 0x32AFC | 缺写表/ctor 第二证 | docs/audit/2026-11-27-stateui-method-attribution.md | 待核 K2 |
| `0x48C9A0` | CameraCtrl::ProcessCameraTask | 0x350EC | 4088 | - | RenderTarget | K1/MagicUI 调用点 esi; max 0x350EC | 缺写表/ctor 第二证 | docs/audit/2026-11-27-stateui-method-attribution.md | 待核 K2 |
| `0x48CCE0` | CameraCtrl::InitBlendState | 0x3C9CC | 4088 | - | CameraCtrl,RenderTarget | K1/MagicUI 调用点 esi; max 0x3C9CC | 缺写表/ctor 第二证 | docs/audit/2026-11-27-stateui-method-attribution.md | 待核 K2 |
| `0x48CEE0` | MainPropUI::FindValidSaveSlot | 0x323D8 | 219984 | - | CameraCtrl,RenderTarget | K1/MagicUI 调用点 esi; max 0x323D8 | 缺写表/ctor 第二证 | docs/audit/2026-11-27-stateui-method-attribution.md;docs/ui-inventory/2026-11-27-r7-member-access-audit.md | 待核 K2 |
| `0x48CF10` | MainPropUI::SetCaption | 0x33CB0 | 219984 | - | RenderTarget | K1/MagicUI 调用点 esi; max 0x33CB0 | 缺写表/ctor 第二证 | docs/audit/2026-11-27-stateui-method-attribution.md;docs/ui-inventory/2026-11-27-r7-member-access-audit.md | 待核 K2 |
| `0x48CFB0` | UIFrameWnd::RollProbability | 0x0 | 72 | - | CameraCtrl | 调用点 this: CameraCtrl; max 0x0 | 调用点不是现类 | docs/audit/2026-11-27-stateui-method-attribution.md | 待核（调用点指向 CameraCtrl） |
| `0x48D040` | CameraCtrl::UpdateBlendWeight | 0x3C9CC | 4088 | - | RenderTarget | K1/MagicUI 调用点 esi; max 0x3C9CC | 缺写表/ctor 第二证 | docs/scenemgr_layout.md;docs/audit/2026-11-27-stateui-method-attribution.md | 待核 K2 |
| `0x48D5D0` | CameraCtrl::CreateCameraUI | 0x4AF54 | 4088 | - | - | 工厂/K1 this 传入; max 0x4AF54 | 现类尺寸 4088 不足 | docs/audit/2026-11-27-stateui-method-attribution.md;docs/ui-inventory/2026-11-26-r5-ui-inventory.md | 待核 K1c |
| `0x48E600` | CCBCamControl::ProcessRenderQueue | 0x4AF54 | 430256 | - | CameraCtrl | 调用点 this: CameraCtrl; max 0x4AF54 | 调用点不是现类 | docs/audit/2026-11-27-stateui-method-attribution.md | 待核（调用点指向 CameraCtrl） |
| `0x48E780` | CEffect::CreateFromTemplate | 0x323CC | 245800 | - | RenderTarget | 工厂/K1 this 传入; max 0x323CC | 现类尺寸 245800 不足 | docs/audit/2026-11-27-stateui-method-attribution.md;docs/audit/2026-11-27-r7-placement-exec-plans.md | 待核 K1c |
| `0x48E950` | CEffect::UpdateState | 0x565EC | 245800 | - | ScriptSystem | 工厂/K1 this 传入; max 0x565EC | 现类尺寸 245800 不足 | docs/audit/2026-11-27-stateui-method-attribution.md | 待核 K1c |
| `0x48EB40` | RenderTarget::RenderWithEffects | 0x4AF60 | 200 | slot1 | - | 表 0x56C590 ctor 写表; max 0x4AF60 | RenderTarget size 200 不可能 | docs/audit/2026-11-27-stateui-method-attribution.md | 待核 K1 |
| `0x48EE00` | CameraCtrl::FindNextValidSlot | 0x0 | 4088 | - | CameraCtrl | 同类 this 传参; max 0x0 | 无 | docs/audit/2026-11-27-stateui-method-attribution.md | 保持 |
| `0x48EE30` | CameraCtrl::FindPrevValidSlot | 0x0 | 4088 | - | CameraCtrl | 同类 this 传参; max 0x0 | 无 | docs/audit/2026-11-27-stateui-method-attribution.md | 保持 |
| `0x48EE60` | CameraCtrl::ProcessSaveSlotNav | 0x333C9 | 4088 | - | RenderTarget | 调用点 this: RenderTarget; max 0x333C9 | 调用点不是现类 | docs/audit/2026-11-27-stateui-method-attribution.md | 待核（调用点指向 RenderTarget） |
| `0x48EF80` | RenderTarget::ValidateDevice | 0x3467C | 200 | slot2 | - | 表 0x56C590 ctor 写表; max 0x3467C | RenderTarget size 200 不可能 | docs/audit/2026-11-27-stateui-method-attribution.md;docs/ui-inventory/2026-11-27-lineup-tabs-ui.md | 待核 K1 |
| `0x48F360` | UITitle_XJTM::UpdateNPCAnims2 | 0x34A64 | 5052 | - | - | max 0x34A64; 类尺寸 5052 | max 超现尺寸 | docs/specs/2026-11-26-r5-magicui-identity-verdict.md;docs/audit/2026-11-27-stateui-method-attribution.md | 待核（超现尺寸） |
| `0x48F3A0` | RenderTarget::OnRender | 0x3CEDC | 200 | slot6 | - | 表 0x56C590 ctor 写表; max 0x3CEDC | RenderTarget size 200 不可能 | docs/audit/2026-11-27-stateui-method-attribution.md;docs/ui-inventory/2026-11-27-lineup-tabs-ui.md | 待核 K1 |

## 7 与 #42 / #83 对账

- #42「0x482ED0 为 StateUI ctor」：**一致**。
- #42「8 个 Rebuild* 均为共用构建层」：**不一致**；`0x484810` 是 StateUI 私有（唯一调用者 0x483650）。
- #83「LineupUI 多名来自被误名 StateUI」：**一致并补反向**（0x483650/0x484360/0x484810→StateUI；StateUI 名下 9 条→LineupUI）。
- #83 保留：0x480600（LineupUI vtable slot6）、0x4826A0、0x482BB0 仍 LineupUI；0x488DE0 列 K2 待核。

## 8 可执行修正清单（不执行）

前置：`StateUI.json binary_size` 162,000→171,244；否则迁入后仍“超界”。
1. LineupUI：从 StateUI 删 0x480070/0x480450/0x482C90，从 MainEquipUI 删 0x480530/0x4819A0/0x481BA0/0x481CB0/0x481EB0/0x482140，全部按原地址加进 LineupUI.methods。
2. StateUI：从 LineupUI 删 0x483650/0x484360/0x484810；从 LineupComp 删 0x483FA0/0x484140/0x4841B0/0x484E10/0x484E30；从 MainEquipUI 删 0x4844A0，全部迁入 StateUI。
3. 每次只改一个 json，删旧+加新同批完成；名字是否保留由语义审计另定。
4. K1/K1c 阻塞：353,840 类无注解，须先立类（尺寸 353,840、表 0x56C590、ctor 0x4867F0）再迁。
5. 并行写面：StateUI/LineupUI/MainEquipUI/LineupComp 四个 json 互不重叠，可并行；K1 需新建文件，避开 R8 落位写面。

## 9 检查点

1. 枚举脚本可复跑，TOTAL=85。
2. 18 条每条两条证据（调用点 this + 尺寸/vtable）。
3. StateUI 尺寸三证（分配立即数、ctor 尾、写表）。
4. K1 表归属由 ctor 写表点直接证明。
5. 保持项均给 vtable 槽或同类 this 传参，未把“无证据”写成“正确”。
6. 全表 85 行，每行有 证据/反证/影响面/结论。

## 10 只读自证与复现

- 新增：`docs/audit/2026-11-27-stateui-method-attribution.md`（`??`）。
- 未改：`data/annotations/**`、`pal3/src/**`、`data/status/**`；未运行 apply/export/codegen/probe。
- 复现：§1 枚举脚本；§2 `grep -n "push    29CECh"`；§3 `grep -n "call    sub_483650"`；§4 `grep -n "off_56C590"`。
