# 293 条未解析符号 VA 级四值溯源（#778，只读）
- 人口：`link_census.json` unresolved **293** 条；四值互斥计数：exported_and_emitted 0, exported_not_emitted 55, not_exported 216, external 22。
- 判据：`va_not_function` 用 PE 直读+capstone（或前一条指令边界）判，不看 `_disasm_cache` 是否收录；`no_body_in_idb` 是 `.text` 有函数起点/序言但 IDB 无函数记录。
- 方法：按 `unresolved_294_orders.json` 的 **symbol 精确键**取 VA；无 VA 不猜；再由 `asm/pal3/decomp/*.json` 的 `address` 和 `function_identity.rows[].va` 判导出/IDB；不使用“名字子串匹配 decomp 文件名”。

## §1 四值与挡点
|四值|条数|挡点分布|
|---|---|---|
|exported_and_emitted|0||
|exported_not_emitted|55|not_in_obj_defs:12; sub_skip:43|
|not_exported|216|data_symbol:31; no_body_in_idb:107; no_exact_va:27; not_in_identity:47; va_not_function:4|
|external|22|import:22|

## §2 not_exported 前 20（下一张导出卡人口）
|#|符号|VA|refs|类/组|
|---|---|---|---|---|
|1|`?DestroyEffect@CEffObj@@UAEXXZ`|0x00401800|12|CEffObj|
|2|`?ctor@UIProgressBar@@QAEPAHXZ`|0x00439030|8|UIProgressBar|
|3|`?GetType@PalScriptWaitObj@@UAEXXZ`|0x0044AB00|5|PalScriptWaitObj|
|4|`?SetTargetRotation@RoleSystem@@QAEXPAUgbVec3D@@@Z`|0x00416490|5|RoleSystem|
|5|`?UpdateFrame@PalScriptWaitObj@@UAEXXZ`|0x004AF760|5|PalScriptWaitObj|
|6|`??0RoleSystem@@QAE@XZ`|0x00420290|2|RoleSystem|
|7|`??0UIPanel@@QAE@XZ`|0x00442E10|2|UIPanel|
|8|`??0UISceneMap@@QAE@XZ`|0x0044FFE0|2|UISceneMap|
|9|`?ctor@UIScene@@QAEPAHXZ`|0x0043BCE0|2|UIScene|
|10|`??0CCBUICtrl@@QAE@XZ`|0x00519310|1|CCBUICtrl|
|11|`??0EquipUI@@QAE@XZ`|0x00498820|1|EquipUI|
|12|`??0JusticeBookUI@@QAE@XZ`|0x005282E0|1|JusticeBookUI|
|13|`??0UICoverFrm@@QAE@XZ`|0x0052BA10|1|UICoverFrm|
|14|`??0UILoadingFrm@@QAE@XZ`|0x00450710|1|UILoadingFrm|
|15|`??0UISceneFrm@@QAE@XZ`|0x004590D0|1|UISceneFrm|
|16|`??0UITitle_ArcSave@@QAE@XZ`|0x0047BBF0|1|UITitle_ArcSave|
|17|`?Attach@WeatherEffectNode@@UAEXXZ`|0x00542090|1|WeatherEffectNode|
|18|`?AttachSelf@WeatherEffectNode@@UAEXXZ`|0x00542096|1|WeatherEffectNode|
|19|`?CloseCommandDialog@CCBUICtrl@@QAEHXZ`|0x004E4D50|1|CCBUICtrl|
|20|`?Compute@WeatherEffectNode@@UAEXXZ`|0x005420A8|1|WeatherEffectNode|

## §2.2 va_not_function 样例（VA 不在指令起点）
|符号|VA|证据|
|---|---|---|
|`??1PalScriptWaitObj@@UAE@XZ`|0x0044DEF0|44deec: ff 15 4c a1 56 00 call: VA is middle byte, not instruction start|
|`??0MUIDialog@@QAE@XZ`|0x00584B74|VA in .data, not .text|
|`??0UIStaticFlip@@QAE@XZ`|0x004CD9AF|PE bytes 04 00 then NOP; cross-entry, not function start|
|`??0ARC_PlayerAtt@@QAE@XZ`|0x006F64A0|VA in .data, not .text|

## §3 汇总
- 可立刻消掉：**0**（43 条开 `PAL3_EMIT_SUB_FUNCS` 只是改导出面/env，不算立刻；其余要补注解/改生成器）。
- `not_exported` 共 47 条有 VA；`no_exact_va` 27 条，均在 §4 全量表标出，未用名字猜 VA。
- `exported_not_emitted` 的 `sub_skip` 是 `collect` 跳过 `sub_` 口径，不是“未导出”。
- 本卡只读，不跑管线、不改注解。

## §4 全量 293 条
|符号|VA|四值|挡点|refs|挡点依据|
|---|---|---|---|---|---|
|`?ResetContainerState@@YAXPAVUIWnd@@@Z`|0x004422E0|exported_not_emitted|not_in_obj_defs|37|symbol absent from 231-unit obj defined symbols|
|`?_TI1_AV_Exception__@@3U_s__ThrowInfo@@A`|-|not_exported|data_symbol|32|symbol mangled @@3 (data symbol)|
|`?sub_445E50@@YAHH@Z`|0x00445E50|exported_not_emitted|sub_skip|26|collect.py:291-299/:616 sub_ env|
|`??0UIWnd@@QAE@XZ`|0x00445AA0|exported_not_emitted|not_in_obj_defs|25|symbol absent from 231-unit obj defined symbols|
|`?HideAll_3DE40@@YIXH@Z`|0x0043DE40|exported_not_emitted|not_in_obj_defs|16|symbol absent from 231-unit obj defined symbols|
|`?sub_445FE0@@YAPAXPAX@Z`|0x00445FE0|exported_not_emitted|sub_skip|12|collect.py:291-299/:616 sub_ env|
|`?DestroyEffect@CEffObj@@UAEXXZ`|0x00401800|not_exported|not_in_identity|12|decomp address absent; IDB function exists|
|`?PopMatrixStacks@@YIXPAX@Z`|-|not_exported|no_exact_va|9|unresolved_294_orders.json va=null|
|`?PushMatrixStacks@@YIXPAX@Z`|-|not_exported|no_exact_va|9|unresolved_294_orders.json va=null|
|`?NullCallback@@YAXPAX@Z`|-|not_exported|no_exact_va|9|unresolved_294_orders.json va=null|
|`?sub_43DFC0@@YAPAVUIListBox@@PAV1@@Z`|0x0043DFC0|exported_not_emitted|sub_skip|8|collect.py:291-299/:616 sub_ env|
|`?sub_43FEC0@@YAHPAX@Z`|0x0043FEC0|exported_not_emitted|sub_skip|8|collect.py:291-299/:616 sub_ env|
|`??0UIFrameContainer@@QAE@XZ`|-|not_exported|no_exact_va|8|unresolved_294_orders.json va=null|
|`?ctor@UIProgressBar@@QAEPAHXZ`|0x00439030|not_exported|not_in_identity|8|decomp address absent; IDB function exists|
|`unresolved external symbol _NtCurrentTeb`|-|external|import|6|symbol prefix|
|`?UpdateFrame@PalScriptWaitObj@@UAEXXZ`|0x004AF760|not_exported|not_in_identity|5|decomp address absent; IDB function exists|
|`?GetType@PalScriptWaitObj@@UAEXXZ`|0x0044AB00|not_exported|not_in_identity|5|decomp address absent; IDB function exists|
|`??1PalScriptWaitObj@@UAE@XZ`|0x0044DEF0|not_exported|va_not_function|5|44deec: ff 15 4c a1 56 00 call: VA is middle byte, not instruction start|
|`?sub_43E120@@YAXPAVUIListBox@@@Z`|0x0043E120|exported_not_emitted|sub_skip|5|collect.py:291-299/:616 sub_ env|
|`??0UIButton@@QAE@XZ`|0x0043F7F0|exported_not_emitted|not_in_obj_defs|5|symbol absent from 231-unit obj defined symbols|
|`?SetTargetRotation@RoleSystem@@QAEXPAUgbVec3D@@@Z`|0x00416490|not_exported|not_in_identity|5|decomp address absent; IDB function exists|
|`(__imp_?Init@gbLightObj@@QAEXW4LIGHT_TYPE@@@Z)`|-|external|import|4|symbol prefix|
|`?sub_445DB0@@YAHPAX@Z`|0x00445DB0|exported_not_emitted|sub_skip|4|collect.py:291-299/:616 sub_ env|
|`?sub_4A9870@@YAHPAVUIListBox@@@Z`|0x004A9870|exported_not_emitted|sub_skip|3|collect.py:291-299/:616 sub_ env|
|`?sub_5044C0@@YAHPAVCCCTData@@H@Z`|0x005044C0|exported_not_emitted|sub_skip|3|collect.py:291-299/:616 sub_ env|
|`?sub_4CE5C0@@YAHZZ`|0x004CE5C0|not_exported|no_body_in_idb|3|function_identity.rows[].va absent|
|`?aUiCombatPointe@@3PADA`|0x005E62C0|not_exported|data_symbol|2|symbol mangled @@3 (data symbol)|
|`?sub_51A400@@YAHZZ`|0x0051A400|not_exported|no_body_in_idb|2|function_identity.rows[].va absent|
|`?sub_51B6E0@@YAHZZ`|0x0051B6E0|not_exported|no_body_in_idb|2|function_identity.rows[].va absent|
|`?sub_51D4A0@@YADPAPAH@Z`|0x0051D4A0|exported_not_emitted|sub_skip|2|collect.py:291-299/:616 sub_ env|
|`?sub_511630@@YAHZZ`|0x00511630|not_exported|no_body_in_idb|2|function_identity.rows[].va absent|
|`?gbLoadLightFile@@YAPAXPBD@Z`|-|not_exported|no_exact_va|2|unresolved_294_orders.json va=null|
|`?sub_4D4EA0@@YAHZZ`|0x004D4EA0|not_exported|no_body_in_idb|2|function_identity.rows[].va absent|
|`?LogMessage@@YAPAU_iobuf@@PADZZ`|0x004DFD20|exported_not_emitted|not_in_obj_defs|2|symbol absent from 231-unit obj defined symbols|
|`unresolved external symbol __imp__RegSetValueExA@24`|-|external|import|2|symbol prefix|
|`unresolved external symbol __imp__RegOpenKeyExA@20`|-|external|import|2|symbol prefix|
|`unresolved external symbol __imp__RegCloseKey@4`|-|external|import|2|symbol prefix|
|`unresolved external symbol __imp__RegCreateKeyExA@36`|-|external|import|2|symbol prefix|
|`?sub_519BB0@@YAXPAX@Z`|0x00519BB0|exported_not_emitted|sub_skip|2|collect.py:291-299/:616 sub_ env|
|`??0UIPanel@@QAE@XZ`|0x00442E10|not_exported|not_in_identity|2|decomp address absent; IDB function exists|
|`??0MUIDialog@@QAE@XZ`|0x00584B74|not_exported|va_not_function|2|VA in .data, not .text|
|`?UIPushButton_SetParam@@YAHH@Z`|-|not_exported|no_exact_va|2|unresolved_294_orders.json va=null|
|`??0UISceneMap@@QAE@XZ`|0x0044FFE0|not_exported|not_in_identity|2|decomp address absent; IDB function exists|
|`?PalScript_Cleanup@@YAHZZ`|-|not_exported|no_exact_va|2|unresolved_294_orders.json va=null|
|`?ctor@UIScene@@QAEPAHXZ`|0x0043BCE0|not_exported|not_in_identity|2|decomp address absent; IDB function exists|
|`?sub_4B70B0@@YAHZZ`|0x004B70B0|not_exported|no_body_in_idb|2|function_identity.rows[].va absent|
|`?sub_4B6CA0@@YAXPAVRenderTarget3@@PAPAX@Z`|0x004B6CA0|exported_not_emitted|sub_skip|2|collect.py:291-299/:616 sub_ env|
|`??0RoleSystem@@QAE@XZ`|0x00420290|not_exported|not_in_identity|2|decomp address absent; IDB function exists|
|`??1PalScript@@UAE@XZ`|0x00431760|exported_not_emitted|not_in_obj_defs|2|symbol absent from 231-unit obj defined symbols|
|`??0CCBUICtrl@@QAE@XZ`|0x00519310|not_exported|not_in_identity|1|decomp address absent; IDB function exists|
|`?dword_5D8C3C@@3HA`|0x005D8C3C|not_exported|data_symbol|1|symbol mangled @@3 (data symbol)|
|`?sub_5061A0@@YAXPAVCCCTData@@@Z`|0x005061A0|exported_not_emitted|sub_skip|1|collect.py:291-299/:616 sub_ env|
|`?sub_506260@@YAPADPAVCCCTData@@H@Z`|0x00506260|exported_not_emitted|sub_skip|1|collect.py:291-299/:616 sub_ env|
|`?sub_508370@@YAXPAVCCBCamControl@@@Z`|0x00508370|exported_not_emitted|sub_skip|1|collect.py:291-299/:616 sub_ env|
|`?sub_508660@@YAPAHPAVCCBCamControl@@@Z`|0x00508660|exported_not_emitted|sub_skip|1|collect.py:291-299/:616 sub_ env|
|`?sub_43B3E0@@YAXPAVUIScenePanel@@@Z`|0x0043B3E0|exported_not_emitted|sub_skip|1|collect.py:291-299/:616 sub_ env|
|`?sub_51D6E0@@YAHXZ`|0x0051D6E0|exported_not_emitted|sub_skip|1|collect.py:291-299/:616 sub_ env|
|`?OnMessage@CCBRoleState@@UAEHHIH@Z`|0x00457070|not_exported|not_in_identity|1|decomp address absent; IDB function exists|
|`?Render@CCBRoleState@@UAEXXZ`|0x00524970|not_exported|no_body_in_idb|1|function_identity.rows[].va absent|
|`?PauseAllStreams@@YAXPAXE@Z`|-|not_exported|no_exact_va|1|unresolved_294_orders.json va=null|
|`?sub_4F8480@@YAHPAVCCBRoleState@@@Z`|0x004F8480|exported_not_emitted|sub_skip|1|collect.py:291-299/:616 sub_ env|
|`?sub_4F7910@@YAPAXPAVCCBRoleState@@@Z`|0x004F7910|exported_not_emitted|sub_skip|1|collect.py:291-299/:616 sub_ env|
|`?sub_4EFD70@@YA_NPAVCCBRoleState@@HH@Z`|0x004EFD70|exported_not_emitted|sub_skip|1|collect.py:291-299/:616 sub_ env|
|`?aWa014@@3PADA`|0x005E5C10|not_exported|data_symbol|1|symbol mangled @@3 (data symbol)|
|`?aWa015@@3PADA`|0x005E5C4C|not_exported|data_symbol|1|symbol mangled @@3 (data symbol)|
|`?aUiCombatResult@@3PADA`|0x005EC584|not_exported|data_symbol|1|symbol mangled @@3 (data symbol)|
|`?sub_508460@@YAHZZ`|0x00508460|not_exported|no_body_in_idb|1|function_identity.rows[].va absent|
|`?j_Method_4D70B0@@YA_NPAX@Z`|0x004D70B0|exported_not_emitted|not_in_obj_defs|1|symbol absent from 231-unit obj defined symbols|
|`?aWa012@@3PADA`|0x005E5BE8|not_exported|data_symbol|1|symbol mangled @@3 (data symbol)|
|`?aWa013@@3PADA`|0x005E5BF0|not_exported|data_symbol|1|symbol mangled @@3 (data symbol)|
|`?ProcessKeyboard@@YAXH@Z`|0x0041C710|exported_not_emitted|not_in_obj_defs|1|symbol absent from 231-unit obj defined symbols|
|`?compiler_init_00509230@@YAXXZ`|0x00509230|not_exported|no_body_in_idb|1|function_identity.rows[].va absent|
|`?aWd026@@3PADA`|0x005E7690|not_exported|data_symbol|1|symbol mangled @@3 (data symbol)|
|`?aWd027@@3PADA`|0x005E7680|not_exported|data_symbol|1|symbol mangled @@3 (data symbol)|
|`?aWd024@@3PADA`|0x005E7674|not_exported|data_symbol|1|symbol mangled @@3 (data symbol)|
|`?aWd030@@3PADA`|0x005E7698|not_exported|data_symbol|1|symbol mangled @@3 (data symbol)|
|`?aWd028@@3PADA`|0x005E76A8|not_exported|data_symbol|1|symbol mangled @@3 (data symbol)|
|`?aWd023@@3PADA`|0x005E7688|not_exported|data_symbol|1|symbol mangled @@3 (data symbol)|
|`?aWe020@@3PADA`|0x005E76B8|not_exported|data_symbol|1|symbol mangled @@3 (data symbol)|
|`?aWe033@@3PADA`|0x005E76D0|not_exported|data_symbol|1|symbol mangled @@3 (data symbol)|
|`?sub_5057B0@@YAHZZ`|0x005057B0|not_exported|no_body_in_idb|1|function_identity.rows[].va absent|
|`?sub_4E7D70@@YAJPAVCCCTData@@@Z`|0x004E7D70|exported_not_emitted|sub_skip|1|collect.py:291-299/:616 sub_ env|
|`?UpdateCamera@CCBStage@@QAEXH@Z`|-|not_exported|no_exact_va|1|unresolved_294_orders.json va=null|
|`?sub_4CEA40@@YAHZZ`|0x004CEA40|not_exported|no_body_in_idb|1|function_identity.rows[].va absent|
|`?sub_4CE2A0@@YAXPAVCEffMgr@@@Z`|0x004CE2A0|exported_not_emitted|sub_skip|1|collect.py:291-299/:616 sub_ env|
|`?sub_4CE970@@YAHZZ`|0x004CE970|not_exported|no_body_in_idb|1|function_identity.rows[].va absent|
|`?sub_4CE8A0@@YAHZZ`|0x004CE8A0|not_exported|no_body_in_idb|1|function_identity.rows[].va absent|
|`?sub_4CE7F0@@YAHZZ`|0x004CE7F0|not_exported|no_body_in_idb|1|function_identity.rows[].va absent|
|`?aCbdataFlexcamD_0@@3PADA`|-|not_exported|data_symbol|1|symbol mangled @@3 (data symbol)|
|`??0RoleCamera@@QAE@XZ`|-|not_exported|no_exact_va|1|unresolved_294_orders.json va=null|
|`?compiler_init_005090A0@@YAXXZ`|0x005090A0|not_exported|no_body_in_idb|1|function_identity.rows[].va absent|
|`?sub_5084C0@@YA_NPAVCCBCamControl@@@Z`|0x005084C0|exported_not_emitted|sub_skip|1|collect.py:291-299/:616 sub_ env|
|`?sub_5083B0@@YAHPAVCCBCamControl@@H@Z`|0x005083B0|exported_not_emitted|sub_skip|1|collect.py:291-299/:616 sub_ env|
|`?sub_511E20@@YAHZZ`|0x00511E20|not_exported|no_body_in_idb|1|function_identity.rows[].va absent|
|`?compiler_init_00511CA0@@YAHXZ`|0x00511CA0|not_exported|no_body_in_idb|1|function_identity.rows[].va absent|
|`??0UICoverFrm@@QAE@XZ`|0x0052BA10|not_exported|not_in_identity|1|decomp address absent; IDB function exists|
|`?compiler_init_00512420@@YAHXZ`|0x00512420|not_exported|no_body_in_idb|1|function_identity.rows[].va absent|
|`?sub_4C5980@@YAHZZ`|0x004C5980|not_exported|no_body_in_idb|1|function_identity.rows[].va absent|
|`?sub_5163D0@@YAHZZ`|0x005163D0|not_exported|no_body_in_idb|1|function_identity.rows[].va absent|
|`?sub_51D5C0@@YAHZZ`|0x0051D5C0|not_exported|no_body_in_idb|1|function_identity.rows[].va absent|
|`?sub_4EC830@@YADPAVCCBRoleState@@@Z`|0x004EC830|exported_not_emitted|sub_skip|1|collect.py:291-299/:616 sub_ env|
|`?sub_4FD290@@YAHPAPAVCEffectSystem@@H@Z`|0x004FD290|exported_not_emitted|sub_skip|1|collect.py:291-299/:616 sub_ env|
|`?sub_515C90@@YAHZZ`|0x00515C90|not_exported|no_body_in_idb|1|function_identity.rows[].va absent|
|`?sub_516170@@YAHZZ`|0x00516170|not_exported|no_body_in_idb|1|function_identity.rows[].va absent|
|`?aUiCombatResult_15@@3PADA`|0x005EAF08|not_exported|data_symbol|1|symbol mangled @@3 (data symbol)|
|`?aUiCombatResult_14@@3PADA`|0x005EAF28|not_exported|data_symbol|1|symbol mangled @@3 (data symbol)|
|`?aUiCombatStateS@@3PADA`|0x005EB894|not_exported|data_symbol|1|symbol mangled @@3 (data symbol)|
|`?aUiCombatStateS_0@@3PADA`|0x005EB204|not_exported|data_symbol|1|symbol mangled @@3 (data symbol)|
|`?aUiCombatDialog@@3PADA`|0x00571FE4|not_exported|data_symbol|1|symbol mangled @@3 (data symbol)|
|`?aUiCombatTrickn_0@@3PADA`|0x005EB430|not_exported|data_symbol|1|symbol mangled @@3 (data symbol)|
|`?aUiCombatTrickn@@3PADA`|0x005EB450|not_exported|data_symbol|1|symbol mangled @@3 (data symbol)|
|`?sub_519180@@YAHZZ`|0x00519180|not_exported|no_body_in_idb|1|function_identity.rows[].va absent|
|`?accessor_004792D0@@YAHXZ`|0x004792D0|not_exported|no_body_in_idb|1|function_identity.rows[].va absent|
|`?sub_4C55F0@@YAHZZ`|0x004C55F0|not_exported|no_body_in_idb|1|function_identity.rows[].va absent|
|`?sub_4CAD10@@YAHZZ`|0x004CAD10|not_exported|no_body_in_idb|1|function_identity.rows[].va absent|
|`?sub_4CB0C0@@YAHZZ`|0x004CB0C0|not_exported|no_body_in_idb|1|function_identity.rows[].va absent|
|`?sub_4CB000@@YAHZZ`|0x004CB000|not_exported|no_body_in_idb|1|function_identity.rows[].va absent|
|`?sub_4CAC70@@YAHZZ`|0x004CAC70|not_exported|no_body_in_idb|1|function_identity.rows[].va absent|
|`?sub_4CABE0@@YAHZZ`|0x004CABE0|not_exported|no_body_in_idb|1|function_identity.rows[].va absent|
|`?sub_4CAB30@@YAHZZ`|0x004CAB30|not_exported|no_body_in_idb|1|function_identity.rows[].va absent|
|`?sub_4CB130@@YAHZZ`|0x004CB130|not_exported|no_body_in_idb|1|function_identity.rows[].va absent|
|`?sub_4CCD10@@YAHZZ`|0x004CCD10|not_exported|no_body_in_idb|1|function_identity.rows[].va absent|
|`?sub_4CCC60@@YAHZZ`|0x004CCC60|not_exported|no_body_in_idb|1|function_identity.rows[].va absent|
|`?sub_4CD500@@YAHZZ`|0x004CD500|not_exported|no_body_in_idb|1|function_identity.rows[].va absent|
|`?sub_4CD3D0@@YAHZZ`|0x004CD3D0|not_exported|no_body_in_idb|1|function_identity.rows[].va absent|
|`?sub_4CD340@@YAHZZ`|0x004CD340|not_exported|no_body_in_idb|1|function_identity.rows[].va absent|
|`?InitEffClass@CEffMgr@@QAEHXZ`|0x004CDED0|not_exported|not_in_identity|1|decomp address absent; IDB function exists|
|`?sub_4D5A00@@YAHZZ`|0x004D5A00|not_exported|no_body_in_idb|1|function_identity.rows[].va absent|
|`?sub_4D1FD0@@YAHZZ`|0x004D1FD0|not_exported|no_body_in_idb|1|function_identity.rows[].va absent|
|`?sub_4D3010@@YAHZZ`|0x004D3010|not_exported|no_body_in_idb|1|PE bytes 53 8b d9 55 56 8b 4b 20: push ebx;mov ebx,ecx;push ebp;push esi;mov ecx,[ebx+0x20]|
|`?sub_4D36C0@@YAHZZ`|0x004D36C0|not_exported|no_body_in_idb|1|PE bytes 53 8b d9 55 56 8b 4b 20: ICF prologue|
|`?sub_4D35E0@@YAHZZ`|0x004D35E0|not_exported|no_body_in_idb|1|function_identity.rows[].va absent|
|`?CreateTask@CEffSParticle@@UAEPADD@Z`|0x004D5860|not_exported|not_in_identity|1|decomp address absent; IDB function exists|
|`?UpdateFrame_4d4fc0@CEffSParticle@@UAEXXZ`|0x004D4FC0|exported_not_emitted|not_in_obj_defs|1|symbol absent from 231-unit obj defined symbols|
|`?UpdateTasks@CEffShock@@UAEXXZ`|0x004D4DE0|not_exported|not_in_identity|1|decomp address absent; IDB function exists|
|`?sub_4D48B0@@YAHZZ`|0x004D48B0|not_exported|no_body_in_idb|1|function_identity.rows[].va absent|
|`?sub_4D4AB0@@YAHZZ`|0x004D4AB0|not_exported|no_body_in_idb|1|function_identity.rows[].va absent|
|`?sub_4C5910@@YAHZZ`|0x004C5910|not_exported|no_body_in_idb|1|function_identity.rows[].va absent|
|`?sub_4C5940@@YAHZZ`|0x004C5940|not_exported|no_body_in_idb|1|function_identity.rows[].va absent|
|`?sub_4C5DE0@@YAHZZ`|0x004C5DE0|exported_not_emitted|sub_skip|1|collect.py:291-299/:616 sub_ env|
|`?sub_4C60E0@@YAHZZ`|0x004C60E0|not_exported|no_body_in_idb|1|function_identity.rows[].va absent|
|`?sub_4C5D00@@YAHZZ`|0x004C5D00|not_exported|no_body_in_idb|1|function_identity.rows[].va absent|
|`?UpdateFrame_4c8bf0@CEffgbParticle@@UAEXXZ`|0x004C8BF0|exported_not_emitted|not_in_obj_defs|1|symbol absent from 231-unit obj defined symbols|
|`?sub_4C9320@@YAHZZ`|0x004C9320|not_exported|no_body_in_idb|1|PE bytes 53 8b d9 55 56 8b 4b 20: ICF prologue|
|`?sub_4C90C0@@YAHZZ`|0x004C90C0|not_exported|no_body_in_idb|1|function_identity.rows[].va absent|
|`?DirectInput8Create@@YAHZZ`|-|not_exported|no_exact_va|1|unresolved_294_orders.json va=null|
|`?sub_404380@@YAHZZ`|0x00404380|not_exported|no_body_in_idb|1|function_identity.rows[].va absent|
|`?sub_404350@@YAHZZ`|0x00404350|not_exported|no_body_in_idb|1|function_identity.rows[].va absent|
|`?FileSysInit@@YAHZZ`|-|not_exported|no_exact_va|1|unresolved_294_orders.json va=null|
|`?sub_44F4C0@@YAHZZ`|0x0044F4C0|exported_not_emitted|sub_skip|1|collect.py:291-299/:616 sub_ env|
|`?sub_4C5CD0@@YAHZZ`|0x004C5CD0|not_exported|no_body_in_idb|1|function_identity.rows[].va absent|
|`?sub_53D1D0@@YAHZZ`|0x0053D1D0|not_exported|no_body_in_idb|1|function_identity.rows[].va absent|
|`??0JusticeBookUI@@QAE@XZ`|0x005282E0|not_exported|not_in_identity|1|decomp address absent; IDB function exists|
|`?CloseCommandDialog@CCBUICtrl@@QAEHXZ`|0x004E4D50|not_exported|not_in_identity|1|decomp address absent; IDB function exists|
|`?sub_4CE030@@YAHZZ`|0x004CE030|not_exported|no_body_in_idb|1|function_identity.rows[].va absent|
|`?GetEditBoxText@@YAPADPAUHWND__@@@Z`|-|not_exported|no_exact_va|1|unresolved_294_orders.json va=null|
|`?aUiCombatContro_33@@3PADA`|0x005EC5E4|not_exported|data_symbol|1|symbol mangled @@3 (data symbol)|
|`?aUiCombatContro@@3PADA`|0x005ECC40|not_exported|data_symbol|1|symbol mangled @@3 (data symbol)|
|`?sub_44A2E0@@YAXPAVCCBRoleState@@@Z`|0x0044A2E0|exported_not_emitted|sub_skip|1|collect.py:291-299/:616 sub_ env|
|`?sub_44A3D0@@YAHPAVCCBRoleState@@@Z`|0x0044A3D0|exported_not_emitted|sub_skip|1|collect.py:291-299/:616 sub_ env|
|`?nullsub@CEffGroupNode@@UAEHXZ`|0x004B7F70|not_exported|not_in_identity|1|decomp address absent; IDB function exists|
|`?sub_4B70C0@@YAHZZ`|0x004B70C0|not_exported|no_body_in_idb|1|function_identity.rows[].va absent|
|`?sub_4B7220@@YAHZZ`|0x004B7220|not_exported|no_body_in_idb|1|PE bytes 8a 0d 74 6f de 00: full instruction stream|
|`?HideAll@JusticeBookUI@@UAEXXZ`|-|not_exported|no_exact_va|1|unresolved_294_orders.json va=null|
|`?sub_494880@@YAHZZ`|0x00494880|not_exported|no_body_in_idb|1|function_identity.rows[].va absent|
|`?sub_4947E0@@YAHZZ`|0x004947E0|not_exported|no_body_in_idb|1|function_identity.rows[].va absent|
|`?accessor_00452550@@YAHXZ`|0x00452550|not_exported|no_body_in_idb|1|function_identity.rows[].va absent|
|`?_nearby_452570@UITitle_BBTY@@QAEXXZ`|0x00452570|not_exported|not_in_identity|1|decomp address absent; IDB function exists|
|`?sub_4BACA0@@YAHZZ`|0x004BACA0|not_exported|no_body_in_idb|1|function_identity.rows[].va absent|
|`?sub_4BA3D0@@YAHZZ`|0x004BA3D0|not_exported|no_body_in_idb|1|function_identity.rows[].va absent|
|`?sub_4BA270@@YAHZZ`|0x004BA270|not_exported|no_body_in_idb|1|function_identity.rows[].va absent|
|`?sub_4BA150@@YAHZZ`|0x004BA150|not_exported|no_body_in_idb|1|function_identity.rows[].va absent|
|`?sub_4BA770@@YAHZZ`|0x004BA770|not_exported|no_body_in_idb|1|function_identity.rows[].va absent|
|`?sub_434760@@YAHZZ`|0x00434760|not_exported|no_body_in_idb|1|function_identity.rows[].va absent|
|`?VisUpdate@RenderTargetNode@@UAEXXZ`|0x0054211A|not_exported|not_in_identity|1|decomp address absent; IDB function exists|
|`??1RenderTargetNode@@UAE@XZ`|-|not_exported|no_exact_va|1|unresolved_294_orders.json va=null|
|`?sub_4A4820@@YAXPAX@Z`|0x004A4820|exported_not_emitted|sub_skip|1|collect.py:291-299/:616 sub_ env|
|`?sub_420250@@YAHZZ`|0x00420250|not_exported|no_body_in_idb|1|function_identity.rows[].va absent|
|`?sub_4A6730@@YAPAVCCCTData@@PAV1@@Z`|0x004A6730|exported_not_emitted|sub_skip|1|collect.py:291-299/:616 sub_ env|
|`?sub_4A67B0@@YAXPAVCCCTData@@@Z`|0x004A67B0|exported_not_emitted|sub_skip|1|collect.py:291-299/:616 sub_ env|
|`?sub_4B7AF0@@YAHZZ`|0x004B7AF0|exported_not_emitted|sub_skip|1|collect.py:291-299/:616 sub_ env|
|`?OnMessage@scScriptInstance@@UAEHHIH@Z`|-|not_exported|no_exact_va|1|unresolved_294_orders.json va=null|
|`?Create@scScriptInstance@@UAEHHPAUtagRECT@@PAVUIWnd@@@Z`|-|not_exported|no_exact_va|1|unresolved_294_orders.json va=null|
|`?HideAll@scScriptInstance@@UAEXXZ`|-|not_exported|no_exact_va|1|unresolved_294_orders.json va=null|
|`?Update@UIEmote@@UAEHHH@Z`|-|not_exported|no_exact_va|1|unresolved_294_orders.json va=null|
|`?ShowClipped@scScriptInstance@@UAEXH@Z`|-|not_exported|no_exact_va|1|unresolved_294_orders.json va=null|
|`?Update@scScriptInstance@@UAEHHH@Z`|0x0044E980|exported_not_emitted|not_in_obj_defs|1|symbol absent from 231-unit obj defined symbols|
|`?Render@scScriptInstance@@UAEXXZ`|-|not_exported|no_exact_va|1|unresolved_294_orders.json va=null|
|`??1scScriptInstance@@UAE@XZ`|-|not_exported|no_exact_va|1|unresolved_294_orders.json va=null|
|`(__imp_??0gbColorQuad@@QAE@K@Z)`|-|external|import|1|symbol prefix|
|`??0UILoadingFrm@@QAE@XZ`|0x00450710|not_exported|not_in_identity|1|decomp address absent; IDB function exists|
|`?ctor@UIListBox@@QAEHXZ`|0x00527950|not_exported|not_in_identity|1|decomp address absent; IDB function exists|
|`?sub_523DC0@@YAHZZ`|0x00523DC0|not_exported|no_body_in_idb|1|function_identity.rows[].va absent|
|`?sub_523E10@@YAHZZ`|0x00523E10|not_exported|no_body_in_idb|1|function_identity.rows[].va absent|
|`?sub_523D70@@YAHZZ`|0x00523D70|not_exported|no_body_in_idb|1|function_identity.rows[].va absent|
|`?sub_523D20@@YAHZZ`|0x00523D20|not_exported|no_body_in_idb|1|function_identity.rows[].va absent|
|`?sub_523CD0@@YAHZZ`|0x00523CD0|not_exported|no_body_in_idb|1|function_identity.rows[].va absent|
|`??0UITitle_ArcSave@@QAE@XZ`|0x0047BBF0|not_exported|not_in_identity|1|decomp address absent; IDB function exists|
|`??0UISceneFrm@@QAE@XZ`|0x004590D0|not_exported|not_in_identity|1|decomp address absent; IDB function exists|
|`??0UIStaticFlip@@QAE@XZ`|0x004CD9AF|not_exported|va_not_function|1|PE bytes 04 00 then NOP; cross-entry, not function start|
|`?ctor@SceneObj@@QAEHXZ`|0x00452FD0|not_exported|not_in_identity|1|decomp address absent; IDB function exists|
|`?_init_4530c0@SceneObj@@QAEXPBD@Z`|0x004530C0|not_exported|not_in_identity|1|decomp address absent; IDB function exists|
|`?sub_454830@@YAHH@Z`|0x00454830|exported_not_emitted|sub_skip|1|collect.py:291-299/:616 sub_ env|
|`?sub_456C20@@YAHPAVUIListBox@@H@Z`|0x00456C20|exported_not_emitted|sub_skip|1|collect.py:291-299/:616 sub_ env|
|`?HandleDllEntryUITitle@@YGHHHH@Z`|-|not_exported|no_exact_va|1|unresolved_294_orders.json va=null|
|`?SnowDraw@WeatherEffectNode@@UAEXXZ`|0x005420C0|not_exported|not_in_identity|1|decomp address absent; IDB function exists|
|`?Update_5420c6@WeatherEffectNode@@UAEXXZ`|0x005420C6|not_exported|not_in_identity|1|decomp address absent; IDB function exists|
|`?Draw@WeatherEffectNode@@UAEXXZ`|0x005420CC|not_exported|not_in_identity|1|decomp address absent; IDB function exists|
|`?RainUpdate@WeatherEffectNode@@UAEXM@Z`|0x005420D2|not_exported|not_in_identity|1|decomp address absent; IDB function exists|
|`?Compute@WeatherEffectNode@@UAEXXZ`|0x005420A8|not_exported|not_in_identity|1|decomp address absent; IDB function exists|
|`?GetEffectOnPoint@WeatherEffectNode@@UAEXXZ`|0x005420AE|not_exported|not_in_identity|1|decomp address absent; IDB function exists|
|`?GetBoundSphere_5420b4@WeatherEffectNode@@UAEXXZ`|0x005420B4|not_exported|not_in_identity|1|decomp address absent; IDB function exists|
|`?GetType@WeatherEffectNode@@UAEXXZ`|0x005420BA|not_exported|not_in_identity|1|decomp address absent; IDB function exists|
|`?EnableShadow@WeatherEffectNode@@UAEXXZ`|0x00542072|not_exported|not_in_identity|1|decomp address absent; IDB function exists|
|`?GetAABBox@WeatherEffectNode@@UAEXXZ`|0x00542078|not_exported|not_in_identity|1|decomp address absent; IDB function exists|
|`?GetBoundSphere@WeatherEffectNode@@UAEXXZ`|0x0054207E|not_exported|not_in_identity|1|decomp address absent; IDB function exists|
|`?Reset@WeatherEffectNode@@UAEXXZ`|0x00542084|not_exported|not_in_identity|1|decomp address absent; IDB function exists|
|`?Update@WeatherEffectNode@@UAEXXZ`|0x0054208A|not_exported|not_in_identity|1|decomp address absent; IDB function exists|
|`?Attach@WeatherEffectNode@@UAEXXZ`|0x00542090|not_exported|not_in_identity|1|decomp address absent; IDB function exists|
|`?AttachSelf@WeatherEffectNode@@UAEXXZ`|0x00542096|not_exported|not_in_identity|1|decomp address absent; IDB function exists|
|`?RenderShadowVolume@WeatherEffectNode@@UAEXXZ`|0x0054209C|not_exported|not_in_identity|1|decomp address absent; IDB function exists|
|`?Render@WeatherEffectNode@@UAEXXZ`|0x005420A2|not_exported|not_in_identity|1|decomp address absent; IDB function exists|
|`?Initialize_8190@@YA_NPADKZZ`|-|not_exported|no_exact_va|1|unresolved_294_orders.json va=null|
|`unresolved external symbol _BinkOpenMiles`|-|external|import|1|symbol prefix|
|`unresolved external symbol _BinkSetSoundSystem`|-|external|import|1|symbol prefix|
|`unresolved external symbol _BinkOpenDirectSound`|-|external|import|1|symbol prefix|
|`unresolved external symbol _BinkClose`|-|external|import|1|symbol prefix|
|`unresolved external symbol _BinkWait`|-|external|import|1|symbol prefix|
|`unresolved external symbol _BinkNextFrame`|-|external|import|1|symbol prefix|
|`unresolved external symbol _BinkCopyToBuffer`|-|external|import|1|symbol prefix|
|`unresolved external symbol _BinkDoFrame`|-|external|import|1|symbol prefix|
|`?CheckUIVisible@@YA_NH@Z`|-|not_exported|no_exact_va|1|unresolved_294_orders.json va=null|
|`unresolved external symbol _BinkSetVolume`|-|external|import|1|symbol prefix|
|`unresolved external symbol _BinkOpen`|-|external|import|1|symbol prefix|
|`?sub_4B8570@@YAHZZ`|0x004B8570|not_exported|no_body_in_idb|1|function_identity.rows[].va absent|
|`?sub_4B8290@@YAHZZ`|0x004B8290|not_exported|no_body_in_idb|1|function_identity.rows[].va absent|
|`unresolved external symbol _D3DXVec3Normalize@8`|-|external|import|1|symbol prefix|
|`?sub_4B8300@@YAHZZ`|0x004B8300|not_exported|no_body_in_idb|1|function_identity.rows[].va absent|
|`?unk_5D3C6C@@3MA`|0x005D3C6C|not_exported|data_symbol|1|symbol mangled @@3 (data symbol)|
|`?sub_5427A5@@YAHZZ`|0x005427A5|not_exported|no_body_in_idb|1|function_identity.rows[].va absent|
|`?sub_543C42@@YAHZZ`|0x00543C42|not_exported|no_body_in_idb|1|function_identity.rows[].va absent|
|`(__imp_?GetViewMatrix@gbGfxManager@@QAEPBUgbMatrix4@@XZ)`|-|external|import|1|symbol prefix|
|`(__imp_?GetWorldMatrix@gbGfxManager@@QAEPBUgbMatrix4@@XZ)`|-|external|import|1|symbol prefix|
|`?sub_53F570@@YAHZZ`|0x0053F570|not_exported|no_body_in_idb|1|function_identity.rows[].va absent|
|`?ProcessNearby@SceneObj@@QAEXPAK@Z`|0x0053F4F0|not_exported|not_in_identity|1|decomp address absent; IDB function exists|
|`?sub_407790@@YAHZZ`|0x00407790|not_exported|no_body_in_idb|1|function_identity.rows[].va absent|
|`?sub_4B7020@@YAHZZ`|0x004B7020|not_exported|no_body_in_idb|1|function_identity.rows[].va absent|
|`?sub_401070@@YAHZZ`|0x00401070|not_exported|no_body_in_idb|1|function_identity.rows[].va absent|
|`?sub_4080F0@@YAHZZ`|0x004080F0|not_exported|no_body_in_idb|1|function_identity.rows[].va absent|
|`?sub_408010@@YAHZZ`|0x00408010|not_exported|no_body_in_idb|1|function_identity.rows[].va absent|
|`?sub_407EC0@@YAHZZ`|0x00407EC0|not_exported|no_body_in_idb|1|function_identity.rows[].va absent|
|`?sub_420380@@YAHZZ`|0x00420380|not_exported|no_body_in_idb|1|function_identity.rows[].va absent|
|`?sub_4202A0@@YAHPAVRoleSystem@@@Z`|0x004202A0|exported_not_emitted|sub_skip|1|collect.py:291-299/:616 sub_ env|
|`?sub_4202F0@@YAHPAVRoleSystem@@@Z`|0x004202F0|exported_not_emitted|sub_skip|1|collect.py:291-299/:616 sub_ env|
|`?sub_4204B0@@YAHZZ`|0x004204B0|not_exported|no_body_in_idb|1|function_identity.rows[].va absent|
|`?HandleDllEntryRoleSystem@@YGHHHH@Z`|-|not_exported|no_exact_va|1|unresolved_294_orders.json va=null|
|`?_nearby_41cbc0@CameraCtrl@@QAEXXZ`|0x0041CBC0|not_exported|not_in_identity|1|decomp address absent; IDB function exists|
|`?sub_41F8C0@@YAHZZ`|0x0041F8C0|not_exported|no_body_in_idb|1|function_identity.rows[].va absent|
|`?sub_426EB0@@YAHZZ`|0x00426EB0|not_exported|no_body_in_idb|1|function_identity.rows[].va absent|
|`?sub_4533F0@@YAHPAVCCCTData@@H@Z`|0x004533F0|exported_not_emitted|sub_skip|1|collect.py:291-299/:616 sub_ env|
|`?sub_53D2F0@@YAHZZ`|0x0053D2F0|not_exported|no_body_in_idb|1|function_identity.rows[].va absent|
|`?SingletonThunk_00431E70@@YAPAVPtrArray@@XZ`|0x00431E70|not_exported|no_body_in_idb|1|function_identity.rows[].va absent|
|`?SingletonThunk_00431EC0@@YAPAVPtrArray@@XZ`|0x00431EC0|not_exported|no_body_in_idb|1|function_identity.rows[].va absent|
|`?sub_4341E0@@YAXPAVPtrArray@@@Z`|0x004341E0|exported_not_emitted|sub_skip|1|collect.py:291-299/:616 sub_ env|
|`?sub_4AB6B0@@YAHPAVEquipUI@@H@Z`|0x004AB6B0|exported_not_emitted|sub_skip|1|collect.py:291-299/:616 sub_ env|
|`??0EquipUI@@QAE@XZ`|0x00498820|not_exported|not_in_identity|1|decomp address absent; IDB function exists|
|`?InitChildPanels@RenderTarget@@QAEHXZ`|0x004867F0|not_exported|not_in_identity|1|decomp address absent; IDB function exists|
|`?unk_DE54EC@@3HA`|0x00DE54EC|not_exported|data_symbol|1|symbol mangled @@3 (data symbol)|
|`?sub_46F390@@YAHPAVCCBRoleState@@E@Z`|0x0046F390|exported_not_emitted|sub_skip|1|collect.py:291-299/:616 sub_ env|
|`?sub_484D20@@YAHPAVEquipUI@@@Z`|0x00484D20|exported_not_emitted|sub_skip|1|collect.py:291-299/:616 sub_ env|
|`?sub_429A90@@YAHZZ`|0x00429A90|not_exported|no_body_in_idb|1|PE bytes 83 ec 4c 56 8b f1: sub esp,0x4c;push esi;mov esi,ecx|
|`unresolved external symbol _unknown_libname_525`|-|external|import|1|symbol prefix|
|`?UIDestorySystem@@YAXZZ`|-|not_exported|no_exact_va|1|unresolved_294_orders.json va=null|
|`?sub_541470@@YAHZZ`|0x00541470|not_exported|no_body_in_idb|1|function_identity.rows[].va absent|
|`?sub_4019F0@@YAHZZ`|0x004019F0|not_exported|no_body_in_idb|1|function_identity.rows[].va absent|
|`?sub_53D460@@YAHZZ`|0x0053D460|not_exported|no_body_in_idb|1|function_identity.rows[].va absent|
|`?sub_53DAD0@@YAHZZ`|0x0053DAD0|not_exported|no_body_in_idb|1|function_identity.rows[].va absent|
|`?sub_4206F0@@YAHZZ`|0x004206F0|not_exported|no_body_in_idb|1|function_identity.rows[].va absent|
|`?sub_41FA90@@YAHZZ`|0x0041FA90|not_exported|no_body_in_idb|1|function_identity.rows[].va absent|
|`?sub_420730@@YAHZZ`|0x00420730|not_exported|no_body_in_idb|1|function_identity.rows[].va absent|
|`?sub_420200@@YAHZZ`|0x00420200|not_exported|no_body_in_idb|1|function_identity.rows[].va absent|
|`unresolved external symbol __imp__RegQueryValueExA@24`|-|external|import|1|symbol prefix|
|`?sub_495CA0@@YAHZZ`|0x00495CA0|not_exported|no_body_in_idb|1|function_identity.rows[].va absent|
|`?unk_A00320@@3HA`|0x00A00320|not_exported|data_symbol|1|symbol mangled @@3 (data symbol)|
|`?sub_4B9E50@@YAHZZ`|0x004B9E50|not_exported|no_body_in_idb|1|function_identity.rows[].va absent|
|`?sub_4C5FA0@@YAHZZ`|0x004C5FA0|not_exported|no_body_in_idb|1|function_identity.rows[].va absent|
|`?sub_4CD3A0@@YAHZZ`|0x004CD3A0|not_exported|no_body_in_idb|1|function_identity.rows[].va absent|
|`?sub_4CCDA0@@YAHZZ`|0x004CCDA0|not_exported|no_body_in_idb|1|function_identity.rows[].va absent|
|`?dword_A01B08@@3HA`|0x00A01B08|not_exported|data_symbol|1|symbol mangled @@3 (data symbol)|
|`?dword_A01B04@@3HA`|0x00A01B04|not_exported|data_symbol|1|symbol mangled @@3 (data symbol)|
|`??1PAL3@@QAE@XZ`|0x004047F0|not_exported|no_body_in_idb|1|function_identity.rows[].va absent|
|`??0ARC_PlayerAtt@@QAE@XZ`|0x006F64A0|not_exported|va_not_function|1|VA in .data, not .text|
|`??1RenderTarget3@@UAE@XZ`|0x004B6C80|exported_not_emitted|not_in_obj_defs|1|symbol absent from 231-unit obj defined symbols|
