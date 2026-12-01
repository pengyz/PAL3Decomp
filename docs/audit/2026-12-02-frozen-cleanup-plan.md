# FROZEN 清单作战图（#175）

## 0. 结论

`check_annotations.py` 当前 **31 条 FROZEN**，按六类聚合为 **16 / 1 / 8 / 4 / 2 / 0**。
其中只有 `skip_functions 双注` 16 条属于「可清」（补 `declaration_only`，算术预期 **31→15**）；
C1/C7 同根（表归属可疑）、C9 需语义定谳、C10 需布局裁决，均不宜在本批次盲改。

数据来源：`python3 pipeline/check_annotations.py`（2026-11-30 09:50 现场，`0 new errors + 31 frozen(advisory), 112 warnings — PASS`）。

## 1. 六类聚合

| 类 | 条数 | 首例（带地址） |
|---|---|---|
| skip_functions 双注 | 16 | `skip_functions[0x00411ba0] 'Array::_nearby_411ba0' also exists in struct methods` |
| CANON:C1 槽缺 name | 1 | `CANON:C1:gbBinkVideo:v0 gbBinkVideo v0: 2/7 槽缺name` |
| CANON:C7 定义路由断链 | 8 | `CANON:C7:CCBPanelSlot:0x00445b90:own … 本类 methods 无条目` |
| CANON:C9 折叠载体名 | 4 | `CANON:C9:RoleSystem:0x004209e0:name RoleSystem slot6 本=ResetState 基=OnMessage` |
| CANON:C10 基类子对象区冲突 | 2 | `CANON:C10:RoleCamera:m_nStackIdx@+28 落入基类gbCamera子对象区[0,376)` |
| globals overlap | 0 | —— #173 已清（`g_CCBEditorInst`/`g_UIListBoxDlg` 改数组后该类 0 条） |

## 2. 六类三态判定

| 类 | 三态 | 判据（文件:行） |
|---|---|---|
| skip_functions 16 | **可清** | `pipeline/check_annotations.py:883-903`：`declaration_only` 或变参签名即豁免；16 条均无这两种标记；`pal3/src` grep 无对应定义（skip 已排除发射） |
| C1 1 | **不可清（缺表身份证据）** | `check_annotations.py:1450-1458`。gbBinkVideo v0 槽0=`0x445e70`（UIWnd::ShowClipped）、槽4=`0x445b90`（UIWnd::Create），而 gbBinkVideo `bases=None`；该表含 UIWnd 族函数，补名会制造伪归属 |
| C7 8 | **不可清（与 C1 同根，需表归属裁决）** | `check_annotations.py:1465-1508`。8 条地址：`0x00445b90`/`0x00445d10`/`0x00445e70`（UIWnd::Create/OnMessage/ShowClipped）、`0x0043de40`（UIListBox::HideAll）、`0x00524970`（CCBRoleState::Render）等；均为「别类 methods 有名字、本类无条目」，补条目=伪造归属 |
| C9 4 | **不可清（需语义定谳）** | `check_annotations.py:1612-1692`；折叠载体名≠基类链律名（RoleSystem slot6、UIEmote slot0/1/5），需 vtable/二进制证据定名 |
| C10 2 | **不可清（需布局裁决）** | `check_annotations.py:1888-1900`；RoleCamera `m_nStackIdx@+28`/`m_nStackSize@+32` 落在 gbCamera `[0,376)`，而 gbCamera 0x18=`gbViewPort Viewport`、0x30=`Plane` — 两侧必有一错 |
| globals overlap 0 | **已清** | #173：`overlaps_with` 字符串→`["g_gamefrm"]`；现 0 条 |

## 3. 收益最大可清类：skip_functions 16 条逐条清单

修法统一为「给对应 struct methods 条目补 `declaration_only: true`，保留 skip 侧」；依据等级 B（check 规则注释 + `pal3/src` 无定义）。预期 **31 → 15**（31−16；其余五类不动）。

| # | addr | skip 名 | methods 所属类 | methods 名 | 族 | 改什么 | 依据等级 | 新告警风险 |
|---|---|---|---|---|---|---|---|---|
| 1 | `0x00411ba0` | Array::_nearby_411ba0 | `PalScriptBlendTimer` | `~PalScriptBlendTimer` | dtor | 补 `declaration_only: true` | B | C8 族检查需落地卡复跑 |
| 2 | `0x004b7ba0` | sub_4B7BA0 | `UI3DModelNode` | `_todo_7BA0` | body | 补 `declaration_only: true` | B | C8 族检查需落地卡复跑 |
| 3 | `0x004b7f70` | nullsub_11 | `CEffGroupNode` | `nullsub` | dtor | 补 `declaration_only: true` | B | C8 族检查需落地卡复跑 |
| 4 | `0x004c5d70` | sub_4C5D70 | `CEffectSystem` | `~CEffectSystem` | dtor | 补 `declaration_only: true` | B | C8 族检查需落地卡复跑 |
| 5 | `0x0053d3f0` | sub_53D3F0 | `CScreenModeNode` | `~CScreenModeNode` | dtor | 补 `declaration_only: true` | B | C8 族检查需落地卡复跑 |
| 6 | `0x00541dd9` | std_logic_error_vf1_logic_error | `UICursor` | `_todo_1DD9` | body | 补 `declaration_only: true` | B | C8 族检查需落地卡复跑 |
| 7 | `0x00541e40` | std_logic_error_vf0_logic_error | `UICursor` | `~UICursor` | dtor | 补 `declaration_only: true` | B | C8 族检查需落地卡复跑 |
| 8 | `0x005420fc` | SceneVisNode_adjthunk_20FC | `ParticleVisNode` | `ParticleVisNode_adjthunk_20FC` | body | 补 `declaration_only: true` | B | C8 族检查需落地卡复跑 |
| 9 | `0x004c0620` | RenderTarget2::scalar_deleting_dtor | `CEffObj` | `~CEffObj` | dtor | 补 `declaration_only: true` | B | C8 族检查需落地卡复跑 |
| 10 | `0x0054211a` | ?Update@gbVisNode@@UAEXXZ | `RenderTargetNode` | `VisUpdate` | body | 补 `declaration_only: true` | B | C8 族检查需落地卡复跑 |
| 11 | `0x004c27c0` | sub_4C27C0 | `EffBinkNode` | `slot_5` | body | 补 `declaration_only: true` | B | C8 族检查需落地卡复跑 |
| 12 | `0x004506c0` | sub_4506C0 | `UICaption` | `~UICaption_adjthunk` | dtor | 补 `declaration_only: true` | B | C8 族检查需落地卡复跑 |
| 13 | `0x004431b0` | _sdtor_call_dtor | `CCBPanelSlot` | `~CCBPanelSlot` | dtor | 补 `declaration_only: true` | B | C8 族检查需落地卡复跑 |
| 14 | `0x00551c66` | MagicUI::InitComItem | `MagicUI` | `InitComItem` | body | 补 `declaration_only: true` | B | C8 族检查需落地卡复跑 |
| 15 | `0x0054210e` | SceneVisNode_adjthunk_210E | `RenderTargetNode` | `SceneVisNode_adjthunk_210E` | body | 补 `declaration_only: true` | B | C8 族检查需落地卡复跑 |
| 16 | `0x0053c2b0` | _sdtor_call_dtor | `CPK` | `~CPK` | dtor | 补 `declaration_only: true` | B | C8 族检查需落地卡复跑 |

算术：`31 − 16 = 15`。本卡零落地，15 只是按当前输出逐条相减的预期；落地卡须重跑 `check_annotations.py` 证明，并用 `card_gate check/probe/match` 确认 probe 166/229、L1 207、population 不缩、`rebaseline=None`。

已知风险：`declaration_only` 可能影响 C8「产物族/定义源」判定（`check_annotations.py` C8 段），落地卡要盯是否新增 C8 类 FROZEN；不改基线文件。

## 4. 清理后风险表

| 动作 | 判定 |
|---|---|
| 改 `data/status/check_baseline_errors.json` | **禁止**（冻结基线，任何“清 FROZEN”都不得动它） |
| 给 16 条 structs methods 补 `declaration_only` | **只改注解（允许）**；落地卡做，本卡不落地 |
| C1/C7 补槽名或 methods | **需先做 IDA/表归属裁决**（另开卡），不可凭“别类有同名”直接抄 |
| C9 改折叠载体名 | **需语义定谳**（另开卡） |
| C10 改 RoleCamera/gbCamera 成员 | **需布局机器码证据**（另开卡） |

## 5. 零落地声明

本卡只新增 `docs/audit/2026-12-02-frozen-cleanup-plan.md` 与 `data/status/frozen_cleanup_plan_20261202.json`；未改 `data/annotations/`、未改基线、未跑 apply/export/codegen/probe/match。

现场 `git status --porcelain data/annotations/` 仍有 `M data/annotations/globals.json` 与 `?? data/annotations/archive/gbBinkVideo_retired_20261125.json`：前者是 #173 已验收但尚未由 PMO 提交的落地改动（`overlaps_with` 两处），后者是既存件；两者都不是本卡产生，本卡未写入这两个文件。
