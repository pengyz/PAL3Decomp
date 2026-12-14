# blocked 25 条前置测量（layout / globals / sig）

生成：2026-12-14，只读。人口=`data/status/partial_batch5_orders.json` 的 `annotation_merge` blocked **25**（layout 9 / globals 9 / sig 7）；与 `s4_diff_detail` 2026-12-14T13:17:28（2712 条）同源。未修改注解，未跑 codegen。

## §0 结论

- **22 条可直接转落地卡**：globals 9 + layout 8 + sig 5（`SetItemParam`/`ShowEffect`/`DlgProcCamera`/`HandleMagicCommand`/`IsAlwaysVisible`）。
- **2 条需 IDB UDT 读回**：`Actor::GetInnerAnimDuration` 的 `0x2b8` 洞、`AccumulateTime` 的返回型。
- **1 条需 Human 裁决**：`gbBinkVideo::Method` 的 cdecl/thiscall。
- globals 9 条不是“缺名字的全局”：9 个地址首4字节均为 `00 00 40 41`（12.0f），是 `.rdata` 常量池，**不应补 globals 实体**；应归 source/generator 用 `12.0f` 字面量。
- layout 8 条可直接定界：6 条目标落在已知数组/union 体内（不能另立成员），2 条目标超出 `binary_size`（`CCBStageCam 0x1f74>6272`、`UIListBox 0x4a4>72`）。
- sig 7 条：3 条需补/删参数（`AccumulateTime` 删1、`SetItemParam` 补1、`ShowEffect` 补1）；3 条 sig 已正确（`DlgProcCamera`/`HandleMagicCommand`/`IsAlwaysVisible`），应从 blocked_sig 移出；1 条需 Human（`gbBinkVideo`）。

## §1 测量口径

- layout 的 `binary_size`/`known_members` 来自 `data/annotations/structs/<类>.json`；目标偏移按 blocked 行的 field/suggested 取；`this` 是运行期基址，表中给 `binary_size` 与目标相对偏移，不伪造静态 VA。
- globals 的4字节用 PE 节表把 VA 映射到 `original/PAL3.exe` 后读；访问指令来自 `partial_batch4_orders.json` 的 `diff_items.orig_ins`（与 s4 同一批）。
- sig 的 RET 用 capstone 对原函数 `[VA, VA+size)` 全解，取最后一条 `ret`；栈参读取用 `esp+N` 原文（不是靠函数名猜）。

## §2 25 条逐条测量

| # | 类/函数 | VA | 桶 | 前置测量（二进制证据） | 结论 | 可转卡动作 |
|---|---|---|---|---|---|---|
| 1 | `UIGameFrm`<br>`?GetMode@UIGameFrm@@QAEHXZ` | `0x0044ff60` | layout | size=28268；`0x44ff60 mov eax,[ecx+0x38cc]`；`0x38cc=m_nSceneTransition(int)`，编译目标 `0x390c` 落在 `m_aEmotesBytes`@0x38d4..0x6e10（+0x38） | **本卡可给出定谳** | 目标不是独立成员；开「拆 m_aEmotesBytes / 核 0x38cc 前0x40」卡，不直接改 0x38cc |
| 2 | `PalScript`<br>`?GetScriptBufferAddr@PalScript@@QAEHXZ` | `0x00523e70` | layout | size=2176；`0x523e70 mov eax,[ecx+0x6cc]`；0x6cc/0x70c 均在 `m_szDialog2 char[256]`@0x614..0x714（+0xb8/+0xf8），无0x706键 | **本卡可给出定谳** | 开「拆 m_szDialog2 或改 owner」卡；不建0x706/0x70c |
| 3 | `PalScript`<br>`?SaveLoadState@PalScript@@QAEHXZ` | `0x00431c00` | layout | size=2176；`0x431c00 mov eax,[ecx+0x204]`；0x204/0x208 落在 `m_RoleSlotArray`@0x18c..0x510（union，+0x78/+0x7c） | **本卡可给出定谳** | 归 #698 role-slot 元素视图卡；不另建0x204/0x208 |
| 4 | `RoleStatePanel`<br>`?SetEquipSlotData@RoleStatePanel@@QAEHXZ` | `0x004a4fc0` | layout | size=176256；`0x4a4fda mov byte [ecx+0x4b2c],0`；0x4b2c/0x4df9 均落在 `m_par UIParticle[128]`@0x12f8..0x136f8 数组体内 | **本卡可给出定谳** | 开「拆 m_par / 改 owner」卡；不直接改0x4b2c |
| 5 | `PalScript`<br>`?StopSound3D@PalScript@@QAEXXZ` | `0x0042c700` | layout | size=2176；`0x42c700 cmp byte [ecx+0xf4],0x2b`；0xf4=m_bSoundType(uchar)，0x36c 落在 m_RoleSlotArray@0x18c..0x510 | **本卡可给出定谳** | 0xf4保留；0x36c归 role-slot 元素视图卡 |
| 6 | `CCBStageCam`<br>`?LerpToTarget@CCBStageCam@@QAEDXZ` | `0x004e7b50` | layout | size=6272；`0x4e7b50 mov edx,[ecx+0x1f74]`；0x1f74=8052，超出6272（+1780），最后成员0x1280 m_EditorCam[64] | **本卡可给出定谳** | 开「base/尺寸或0x1f74 owner」卡；当前size挡不住目标 |
| 7 | `UIListBox`<br>`?SetItemData@UIListBox@@QAEHH@Z` | `0x0043f690` | layout | size=72；`0x43f694 mov [ecx+0x4a4],eax`；0x4a4=1188，超出72（+1116），最后成员0x44 m_selcolor | **本卡可给出定谳** | 按#685 W2开 UIListBoxBase+派生1288卡；不在72B类上加0x4a4 |
| 8 | `CEffectSystem`<br>`?ResetEffectPool@CEffectSystem@@UAEHXZ` | `0x004c5d80` | layout | size=360；`0x4c5d8f lea edi,[edx+0x1c]`；0x1c/0x20 落在 `m_DefaultUVSet tagUVSet[16]`@0x14..0x114 内 | **本卡可给出定谳** | 开「拆 m_DefaultUVSet/元素步长」卡；不直接加0x1c/0x20 |
| 9 | `Actor`<br>`?GetInnerAnimDuration@Actor@@QAEIH@Z` | `0x0041b9f0` | layout | size=820；`0x41b9f4 add ecx,0x2a8`；0x2a8=m_InnerActor(void*)，0x2b8 在0x2b0..0x2d4洞内（gap 0x24），无键 | **需 IDB UDT 读回** | 读Actor UDT 0x2a8..0x2d4成员；确认m_InnerActor布局后再开卡 |
| 10 | `Actor`<br>`?SetDefaultFOV2@Actor@@QAEHXZ` | `0x00536a50` | globals | 0x5709f0：`00 00 40 41`=12.0f；`mov eax,[0x5709f0]`；精确globals表无此VA，对象=无（.rdata常量池） | **本卡可给出定谳** | 开「源码/生成器用12.0f字面量」卡；不补globals实体 |
| 11 | `Actor`<br>`?SetDefaultFOV@Actor@@QAEHXZ` | `0x00536230` | globals | 0x5708e4：`00 00 40 41`=12.0f；`mov eax,[0x5708e4]`；对象=无（.rdata常量池） | **本卡可给出定谳** | 同一张12.0f常量卡 |
| 12 | `CCBLineupWindow`<br>`?Update_51d590@CCBLineupWindow@@QAEHXZ` | `0x0051d590` | globals | 0x5705a8：`00 00 40 41`=12.0f；`mov eax,[0x5705a8]`；对象=无（.rdata常量池） | **本卡可给出定谳** | 同一张12.0f常量卡 |
| 13 | `Parent_Data`<br>`?_CheckStr@Parent_Data@@QAEHXZ` | `0x0053fe90` | globals | 0x570a68：`00 00 40 41`=12.0f；`mov eax,[0x570a68]`；对象=无（.rdata常量池） | **本卡可给出定谳** | 同一张12.0f常量卡 |
| 14 | `CCBStageShadow`<br>`?Render@CCBStageShadow@@QAEXXZ` | `0x005122f0` | globals | 0x57004c：`00 00 40 41`=12.0f；`mov eax,[0x57004c]`；对象=无（.rdata常量池） | **本卡可给出定谳** | 同一张12.0f常量卡 |
| 15 | `CCBAI`<br>`?CastCureSpecStateSkill@CCBAI@@QAE_NXZ` | `0x004db280` | globals | 0x56fbb0：`00 00 40 41`=12.0f；`mov eax,[0x56fbb0]`；对象=无（.rdata常量池） | **本卡可给出定谳** | 同一张12.0f常量卡 |
| 16 | `Object3D`<br>`?CheckMousePressed@Object3D@@QAE_NXZ` | `0x0047dc70` | globals | 0x56b880：`00 00 40 41`=12.0f；`mov eax,[0x56b880]`；对象=无（.rdata常量池） | **本卡可给出定谳** | 同一张12.0f常量卡 |
| 17 | `CUtil`<br>`?Create@CUtil@@QAE_NXZ` | `0x00523100` | globals | 0x5705f0：`00 00 40 41`=12.0f；`mov eax,[0x5705f0]`；对象=无（.rdata常量池） | **本卡可给出定谳** | 同一张12.0f常量卡 |
| 18 | `CCBStageScene`<br>`?IsFiveLineupUnderMouse@CCBStageScene@@QAE_NXZ` | `0x00511c10` | globals | 0x570028：`00 00 40 41`=12.0f；`mov eax,[0x570028]`；对象=无（.rdata常量池） | **本卡可给出定谳** | 同一张12.0f常量卡 |
| 19 | `PalScriptBlendTimer`<br>`?AccumulateTime@PalScriptBlendTimer@@UAEHHH@Z` | `0x00434d40` | sig | size=13；`fld [esp+4]; fadd [ecx+0xc]; fstp [ecx+0xc]; ret 4`；栈只读1参，函数体无eax返回写；当前sig 2参/BOOL | **需 IDB UDT 读回** | 先读PDB/UDT确认返回型；参数按ret4/1栈参开卡（删1参） |
| 20 | `UITabCtrl`<br>`?SetItemParam@UITabCtrl@@QAEHH@Z` | `0x0046d0a0` | sig | size=47；`mov edx,[esp+8]` + `ret 8`；栈参=2；当前sig 1参 | **本卡可给出定谳** | 开「补第2参」卡；无需IDB |
| 21 | `CCBUICtrl`<br>`?ShowEffect@CCBUICtrl@@QAEHHHH@Z` | `0x00441380` | sig | size=54；`mov edx,[esp+0x18]` + `ret 0x10`；栈参=4；当前sig 3参 | **本卡可给出定谳** | 开「补1参」卡；mangle HHHH=4参数 |
| 22 | `PAL_GDB`<br>`?DlgProcCamera@PAL_GDB@@QAEHPAUHWND__@@IIJ@Z` | `0x004e5ff0` | sig | size=35；`[esp+0x10]/[esp+0xc]/[esp+8]` + `ret 0x10`；栈参=4；当前sig 4参(hDlg/msg/wParam/lParam) | **本卡可给出定谳** | sig无缺；移出blocked_sig，转body/调用形检查 |
| 23 | `CCBSystem`<br>`?HandleMagicCommand@CCBSystem@@QAEDH@Z` | `0x004f70a0` | sig | size=127；`ret 4`；栈参=1；当前sig 1参/char | **本卡可给出定谳** | sig无缺；差异是signedness/体，转generator/类型复核 |
| 24 | `Actor`<br>`?IsAlwaysVisible@Actor@@QAEXH@Z` | `0x004b73e0` | sig | size=8；`mov eax,1; ret 4`；栈参=1；当前sig void(int) | **本卡可给出定谳** | sig参数正确；补mov eax,1体/返回语义，移出blocked_sig |
| 25 | `gbBinkVideo`<br>`?Method@gbBinkVideo@@QAEPAV1@PAK@Z` | `0x0053f4c0` | sig | size=9；`mov eax,ecx; mov [eax],0x570a58; ret`（c3无立即数）；当前sig thiscall/1参；无栈参读取 | **需 Human 裁决** | 确认cdecl vs thiscall与PAK未用参数；不按ret立即数补参 |

## §3 可直接转卡清单（22 条）

1. **12.0f 常量池（9 条）**：`Actor::SetDefaultFOV2`/`SetDefaultFOV`、`CCBLineupWindow::Update_51d590`、`Parent_Data::_CheckStr`、`CCBStageShadow::Render`、`CCBAI::CastCureSpecStateSkill`、`Object3D::CheckMousePressed`、`CUtil::Create`、`CCBStageScene::IsFiveLineupUnderMouse`。动作：源码/生成器按 `12.0f` 字面量发射；不建 globals。
2. **layout 数组/union 体（6 条）**：`UIGameFrm::GetMode`（`m_aEmotesBytes`）、`PalScript::GetScriptBufferAddr`（`m_szDialog2`）、`PalScript::SaveLoadState`（`m_RoleSlotArray`）、`RoleStatePanel::SetEquipSlotData`（`m_par`）、`PalScript::StopSound3D`（0x36c 在 role array）、`CEffectSystem::ResetEffectPool`（`m_DefaultUVSet`）。动作：拆数组/改 owner/用元素视图，不直接加目标偏移。
3. **layout 越界（2 条）**：`CCBStageCam::LerpToTarget`（0x1f74>6272）、`UIListBox::SetItemData`（0x4a4>72）。动作：先查 base/尺寸或派生类；按 #685 W2 的 Base+派生方案。
4. **sig 参数/移出（5 条）**：`UITabCtrl::SetItemParam` 补1参、`CCBUICtrl::ShowEffect` 补1参；`PAL_GDB::DlgProcCamera`、`CCBSystem::HandleMagicCommand`、`Actor::IsAlwaysVisible` 的 sig 参数已正确，移出 blocked_sig（分别转 body/signedness/return 体）。

## §4 需 IDB / Human 的 3 条

- `Actor::GetInnerAnimDuration`：0x2a8 是 `m_InnerActor(void*)`，0x2b8 落在 0x2b0..0x2d4 的洞；需 IDB UDT 读回后再定成员/尺寸。
- `PalScriptBlendTimer::AccumulateTime`：`ret 4`+只读 `[esp+4]` 证明 1 栈参、当前 2 参多 1；但函数体无 eax 返回写，返回型需 PDB/UDT 确认。
- `gbBinkVideo::Method`：`ret` 无立即数、无栈参读取，当前 thiscall/1 参；需确认 cdecl/thiscall 与 `PAK` 参数是否真用。

## §5 复跑命令

```bash
python3 - <<'PY'
import json
from collections import Counter
d=json.load(open('data/status/partial_batch5_orders.json'))
b=[x for x in d['annotation_merge'] if not x['ready']]
print(len(b), Counter(x['status'] for x in b))
PY
```
