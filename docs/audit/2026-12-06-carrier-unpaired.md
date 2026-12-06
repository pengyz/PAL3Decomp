# carrier 60 条 unpaired + rsite 6 条误配：逐条归因

生成数据：`data/status/carrier_unpaired_analysis.json`（60+6+3 行；`generated_by` = manual analysis #512）。
复跑命令（只读，不改基线）：
```bash
python3 -c "import json;exp=json.load(open('data/status/expected_symbols.json'))['rows'];b=json.load(open('data/status/s4_baseline.json'));paired={r['symbol'] for r in b['rows']};print(len([(e['cls'],s) for e in exp for s in e['expected'] if s not in paired]))"
```

## §0 口径与总体

- 载体期望来自 `expected_symbols.json`（102 类/204 个 virtual-dtor 符号）。
- 配对快照用 **`s4_baseline.json.rows`（1763 行符号）**，不是当前树；60 是基线时点 unpaired。
- 四桶：`unit_compile_fail` 28、`unit_ok_no_virtual_dtor` 20、`counterpart_paired_missing_side` 4、`unit_missing` 8。
- 28 条先归编译修复线、8 条归类头不存在；真正可直接补注解/头的是 20+4 条（见 §4）。

## §1 60 条 unpaired 全表

|#|类|符号|VA|单元|期望对端|桶|证据|
|---:|---|---|---|---|---|---|---|
|1|Actor|`??1Actor@@UAE@XZ`|0x004083d0|ok|`??_GActor@@UAEPAXI@Z`|unit_ok_no_virtual_dtor|生成侧无此符号；注解 dtor: ~Actor@0x004083d0, ~Actor@0x0041f340|
|2|Actor|`??_GActor@@UAEPAXI@Z`|0x0041f340|ok|`??1Actor@@UAE@XZ`|unit_ok_no_virtual_dtor|生成侧无此符号；注解 dtor: ~Actor@0x004083d0, ~Actor@0x0041f340|
|3|CCBStage|`??1CCBStage@@UAE@XZ`|0x0051dda0|fail|`??_GCCBStage@@UAEPAXI@Z`|unit_compile_fail|单元 fail: C2100|
|4|CCBStage|`??_GCCBStage@@UAEPAXI@Z`|0x0051dd80|fail|`??1CCBStage@@UAE@XZ`|unit_compile_fail|单元 fail: C2100|
|5|CCBStageCam|`??1CCBStageCam@@UAE@XZ`|0x00695181|fail|`??_GCCBStageCam@@UAEPAXI@Z`|unit_compile_fail|单元 fail: C2512|
|6|CCBStageCam|`??_GCCBStageCam@@UAEPAXI@Z`|0x0069D0A0|fail|`??1CCBStageCam@@UAE@XZ`|unit_compile_fail|单元 fail: C2512|
|7|CCBUICtrl|`??1CCBUICtrl@@UAE@XZ`|0x00519380|fail|`??_GCCBUICtrl@@UAEPAXI@Z`|unit_compile_fail|单元 fail: C2065|
|8|CCBUICtrl|`??_GCCBUICtrl@@UAEPAXI@Z`|0x00519360|fail|`??1CCBUICtrl@@UAE@XZ`|unit_compile_fail|单元 fail: C2065|
|9|CEffModel|`??1CEffModel@@UAE@XZ`|0x005F839C|fail|`??_GCEffModel@@UAEPAXI@Z`|unit_compile_fail|单元 fail: C2440|
|10|CEffModel|`??_GCEffModel@@UAEPAXI@Z`|0x005F93D0|fail|`??1CEffModel@@UAE@XZ`|unit_compile_fail|单元 fail: C2440|
|11|CEffQuake|`??1CEffQuake@@UAE@XZ`|0x00600295|ok|`??_GCEffQuake@@UAEPAXI@Z`|unit_ok_no_virtual_dtor|生成侧无此符号；注解 dtor: ~CEffQuake@0x004d3300, ~CEffQuake@0x004d3860|
|12|CEffQuake|`??_GCEffQuake@@UAEPAXI@Z`|0x004d3860|ok|`??1CEffQuake@@UAE@XZ`|unit_ok_no_virtual_dtor|生成侧无此符号；注解 dtor: ~CEffQuake@0x004d3300, ~CEffQuake@0x004d3860|
|13|CEffShock|`??1CEffShock@@UAE@XZ`|0x0060223E|ok|`??_GCEffShock@@UAEPAXI@Z`|counterpart_paired_missing_side|对端 ??_GCEffShock@@UAEPAXI@Z @0x004d3930 已配对|
|14|CEffectSystem|`??1CEffectSystem@@UAE@XZ`|0x004c5d70|ok|`??_GCEffectSystem@@UAEPAXI@Z`|counterpart_paired_missing_side|对端 ??_GCEffectSystem@@UAEPAXI@Z @0x004c5d50 已配对|
|15|CScreenMode|`??1CScreenMode@@UAE@XZ`|—|missing|`??_GCScreenMode@@UAEPAXI@Z`|unit_missing|单元无 census 行|
|16|CScreenMode|`??_GCScreenMode@@UAEPAXI@Z`|—|missing|`??1CScreenMode@@UAE@XZ`|unit_missing|单元无 census 行|
|17|CScreenModeNode|`??1CScreenModeNode@@UAE@XZ`|0x0053d3f0|ok|`??_GCScreenModeNode@@UAEPAXI@Z`|counterpart_paired_missing_side|对端 ??_GCScreenModeNode@@UAEPAXI@Z @0x0053d3d0 已配对|
|18|CameraCtrl|`??1CameraCtrl@@UAE@XZ`|0x0041cba0|fail|`??_GCameraCtrl@@UAEPAXI@Z`|unit_compile_fail|单元 fail: C2440|
|19|EffAudioNode|`??1EffAudioNode@@UAE@XZ`|0x004c1640|missing|`??_GEffAudioNode@@UAEPAXI@Z`|unit_missing|单元无 census 行|
|20|EffAudioNode|`??_GEffAudioNode@@UAEPAXI@Z`|0x004c1640|missing|`??1EffAudioNode@@UAE@XZ`|unit_missing|单元无 census 行|
|21|GRPinput|`??1GRPinput@@UAE@XZ`|0x00402bf0|fail|`??_GGRPinput@@UAEPAXI@Z`|unit_compile_fail|单元 fail: C2259|
|22|GRPinput|`??_GGRPinput@@UAEPAXI@Z`|0x00402bd0|fail|`??1GRPinput@@UAE@XZ`|unit_compile_fail|单元 fail: C2259|
|23|LineupUI|`??1LineupUI@@UAE@XZ`|0x00548ED9|fail|`??_GLineupUI@@UAEPAXI@Z`|unit_compile_fail|单元 fail: C2065|
|24|LineupUI|`??_GLineupUI@@UAEPAXI@Z`|0x0047e8f0|fail|`??1LineupUI@@UAE@XZ`|unit_compile_fail|单元 fail: C2065|
|25|MainPropUI|`??1MainPropUI@@UAE@XZ`|0x00572FA5|fail|`??_GMainPropUI@@UAEPAXI@Z`|unit_compile_fail|单元 fail: C2065|
|26|MainPropUI|`??_GMainPropUI@@UAEPAXI@Z`|0x00584590|fail|`??1MainPropUI@@UAE@XZ`|unit_compile_fail|单元 fail: C2065|
|27|PalScript|`??1PalScript@@UAE@XZ`|0x0043a1f0|fail|`??_GPalScript@@UAEPAXI@Z`|unit_compile_fail|单元 fail: C2446|
|28|PalScript|`??_GPalScript@@UAEPAXI@Z`|0x00431760|fail|`??1PalScript@@UAE@XZ`|unit_compile_fail|单元 fail: C2446|
|29|PalScriptBlendTimer|`??1PalScriptBlendTimer@@UAE@XZ`|0x00411ba0|ok|`??_GPalScriptBlendTimer@@UAEPAXI@Z`|unit_ok_no_virtual_dtor|生成侧无此符号；注解 dtor: ~PalScriptBlendTimer@0x00434d50, ~PalScriptBlendTimer@0x00411ba0|
|30|PalScriptBlendTimer|`??_GPalScriptBlendTimer@@UAEPAXI@Z`|0x00434d50|ok|`??1PalScriptBlendTimer@@UAE@XZ`|unit_ok_no_virtual_dtor|生成侧无此符号；注解 dtor: ~PalScriptBlendTimer@0x00434d50, ~PalScriptBlendTimer@0x00411ba0|
|31|PalScriptFadeInTimer|`??1PalScriptFadeInTimer@@UAE@XZ`|0x00434d50|ok|`??_GPalScriptFadeInTimer@@UAEPAXI@Z`|unit_ok_no_virtual_dtor|生成侧无此符号；注解 dtor: ~PalScriptFadeInTimer@0x00434d50|
|32|PalScriptFadeInTimer|`??_GPalScriptFadeInTimer@@UAEPAXI@Z`|0x00434d50|ok|`??1PalScriptFadeInTimer@@UAE@XZ`|unit_ok_no_virtual_dtor|生成侧无此符号；注解 dtor: ~PalScriptFadeInTimer@0x00434d50|
|33|PalScriptFadeOutTimer|`??1PalScriptFadeOutTimer@@UAE@XZ`|0x00434d50|ok|`??_GPalScriptFadeOutTimer@@UAEPAXI@Z`|unit_ok_no_virtual_dtor|生成侧无此符号；注解 dtor: ~PalScriptFadeOutTimer@0x00434d50, ~PalScriptFadeOutTimer@0x00434d50|
|34|PalScriptFadeOutTimer|`??_GPalScriptFadeOutTimer@@UAEPAXI@Z`|0x00434d50|ok|`??1PalScriptFadeOutTimer@@UAE@XZ`|unit_ok_no_virtual_dtor|生成侧无此符号；注解 dtor: ~PalScriptFadeOutTimer@0x00434d50, ~PalScriptFadeOutTimer@0x00434d50|
|35|PalScriptWaitTimer|`??1PalScriptWaitTimer@@UAE@XZ`|—|ok|`??_GPalScriptWaitTimer@@UAEPAXI@Z`|unit_ok_no_virtual_dtor|生成侧无此符号；注解 dtor: 无|
|36|PalScriptWaitTimer|`??_GPalScriptWaitTimer@@UAEPAXI@Z`|—|ok|`??1PalScriptWaitTimer@@UAE@XZ`|unit_ok_no_virtual_dtor|生成侧无此符号；注解 dtor: 无|
|37|PropUI|`??1PropUI@@UAE@XZ`|0x005240D6|fail|`??_GPropUI@@UAEPAXI@Z`|unit_compile_fail|单元 fail: C2440|
|38|PropUI|`??_GPropUI@@UAEPAXI@Z`|0x0052B6A0|fail|`??1PropUI@@UAE@XZ`|unit_compile_fail|单元 fail: C2440|
|39|RenderTarget3|`??1RenderTarget3@@UAE@XZ`|0x004b6ca0|ok|`??_GRenderTarget3@@UAEPAXI@Z`|counterpart_paired_missing_side|对端 ??_GRenderTarget3@@UAEPAXI@Z @0x004b6c80 已配对|
|40|RenderTargetNode|`??1RenderTargetNode@@UAE@XZ`|—|ok|`??_GRenderTargetNode@@UAEPAXI@Z`|unit_ok_no_virtual_dtor|生成侧无此符号；注解 dtor: 无|
|41|RenderTargetNode|`??_GRenderTargetNode@@UAEPAXI@Z`|—|ok|`??1RenderTargetNode@@UAE@XZ`|unit_ok_no_virtual_dtor|生成侧无此符号；注解 dtor: 无|
|42|RoleAtt|`??1RoleAtt@@UAE@XZ`|0x00450eb0|fail|`??_GRoleAtt@@UAEPAXI@Z`|unit_compile_fail|单元 fail: C2440|
|43|RoleSystem|`??1RoleSystem@@UAE@XZ`|0x00420450|fail|`??_GRoleSystem@@UAEPAXI@Z`|unit_compile_fail|单元 fail: C2679|
|44|RoleSystem|`??_GRoleSystem@@UAEPAXI@Z`|0x00420910|fail|`??1RoleSystem@@UAE@XZ`|unit_compile_fail|单元 fail: C2679|
|45|SceneObj|`??1SceneObj@@UAE@XZ`|0x004674B3|fail|`??_GSceneObj@@UAEPAXI@Z`|unit_compile_fail|单元 fail: C2446|
|46|SceneObj|`??_GSceneObj@@UAEPAXI@Z`|0x00484910|fail|`??1SceneObj@@UAE@XZ`|unit_compile_fail|单元 fail: C2446|
|47|ScreenEffect|`??1ScreenEffect@@UAE@XZ`|0x005C4244|ok|`??_GScreenEffect@@UAEPAXI@Z`|unit_ok_no_virtual_dtor|生成侧无此符号；注解 dtor: 无|
|48|ScreenEffect|`??_GScreenEffect@@UAEPAXI@Z`|0x005C4340|ok|`??1ScreenEffect@@UAE@XZ`|unit_ok_no_virtual_dtor|生成侧无此符号；注解 dtor: 无|
|49|StateUI|`??1StateUI@@UAE@XZ`|0x00586919|fail|`??_GStateUI@@UAEPAXI@Z`|unit_compile_fail|单元 fail: C2660|
|50|StateUI|`??_GStateUI@@UAEPAXI@Z`|0x0058F660|fail|`??1StateUI@@UAE@XZ`|unit_compile_fail|单元 fail: C2660|
|51|SystemUI|`??1SystemUI@@UAE@XZ`|0x005A24D9|missing|`??_GSystemUI@@UAEPAXI@Z`|unit_missing|单元无 census 行|
|52|SystemUI|`??_GSystemUI@@UAEPAXI@Z`|0x005ABAE0|missing|`??1SystemUI@@UAE@XZ`|unit_missing|单元无 census 行|
|53|UIGameFrm|`??1UIGameFrm@@UAE@XZ`|0x004E6C92|fail|`??_GUIGameFrm@@UAEPAXI@Z`|unit_compile_fail|单元 fail: C2065|
|54|UIScene|`??1UIScene@@UAE@XZ`|0x0043be30|fail|`??_GUIScene@@UAEPAXI@Z`|unit_compile_fail|单元 fail: C2660|
|55|UITextArea|`??1UITextArea@@UAE@XZ`|0x004EF38B|ok|`??_GUITextArea@@UAEPAXI@Z`|unit_ok_no_virtual_dtor|生成侧无此符号；注解 dtor: ~UITextArea@0x00444ff0|
|56|UITextArea|`??_GUITextArea@@UAEPAXI@Z`|0x004F0220|ok|`??1UITextArea@@UAE@XZ`|unit_ok_no_virtual_dtor|生成侧无此符号；注解 dtor: ~UITextArea@0x00444ff0|
|57|UITitle_ArcSave|`??1UITitle_ArcSave@@UAE@XZ`|0x004F06CC|ok|`??_GUITitle_ArcSave@@UAEPAXI@Z`|unit_ok_no_virtual_dtor|生成侧无此符号；注解 dtor: ~UITitle_ArcSave@0x0047bd00, ~UITitle_ArcSave@0x0047bd20|
|58|UITitle_ArcSave|`??_GUITitle_ArcSave@@UAEPAXI@Z`|0x004F13C0|ok|`??1UITitle_ArcSave@@UAE@XZ`|unit_ok_no_virtual_dtor|生成侧无此符号；注解 dtor: ~UITitle_ArcSave@0x0047bd00, ~UITitle_ArcSave@0x0047bd20|
|59|scScriptInstance|`??1scScriptInstance@@UAE@XZ`|—|missing|`??_GscScriptInstance@@UAEPAXI@Z`|unit_missing|单元无 census 行|
|60|scScriptInstance|`??_GscScriptInstance@@UAEPAXI@Z`|—|missing|`??1scScriptInstance@@UAE@XZ`|unit_missing|单元无 census 行|

> VA 优先取 PDB `functions.mangled_name`；PDB 无条目时取注解同 dtor 形态地址；两者都无写 `—`。

## §2 rsite 6 条误配

|VA|语料 orig|我们的名字|判定|证据|
|---|---|---|---|---|
|0x004c34b0|`EffCallBackNode::DestroyEffCallBack(void)`|`EffCallBackNode::~EffCallBackNode`|corpus_legacy|标准删除式 `push esi;mov esi,ecx;call 0x4c34d0;test [esp+8],1;call 0x541d10;ret 4`；我们的 ~EffCallBackNode 正确，语料 orig DestroyEffCallBack 是旧 IDB 名；但 vtable 0x56F758 slot2 指 complete 0x4c3340，另列 suspect|
|0x005279d0|`UICoverFrm::Destroy(void)`|`UICoverFrm::~UICoverFrm`|corpus_legacy|标准删除式，call complete 0x5279f0；我们的 ~UICoverFrm 正确，语料 Destroy 是旧名|
|0x0043bb90|`UIFrameWnd::BBB0(void)`|`UIFrameWnd::~UIFrameWnd`|corpus_legacy|标准删除式，call 0x43bbb0，vtable 0x56ACB8 slot5 正是本地址；ours 正确，语料 BBB0 旧名|
|0x00442d20|`UIFrameWnd::_UIFrameWnd_ovl_00442d40(int)`|`UIFrameWnd::~UIFrameWnd`|ours_wrong_class|标准删除式，call 0x442d40；但 0x442d20 属 vtable 0x56ADF0 的156B未命名类，不是 UIFrameWnd：形式对、类归属错；语料 `_UIFrameWnd_ovl` 也旧|
|0x0044be00|`UIScenePanel::DestroyAll(void)`|`UIScenePanel::~UIScenePanel`|corpus_legacy|标准删除式，call complete 0x44bda0，vtable 0x56B018 slot5 正是本地址；ours 正确，语料 DestroyAll 旧名|
|0x004b6c80|`sub_4B6CA0`|`RenderTarget3::~RenderTarget3`|corpus_legacy|标准删除式，call 0x4b6ca0，vtable 0x56F36C slot2 正是本地址；ours 正确，语料 sub_4B6CA0 是旧名|

- 5 条判 **语料遗留**：函数体都是标准删除式（push esi;mov esi,ecx;call complete;test [esp+8],1;call operator delete;ret 4），`~Cls` 正确，orig 的 Destroy/BBB0/sub_ 是旧 IDB 名。
- 1 条判 **我们错类归属**：`0x00442d20` 形式是删除式，但属表 `0x56ADF0` 的 156B 未命名类，不是 `UIFrameWnd`。

## §3 carrier_suspect_l1 3 条

|VA|符号|判定|疑点说明|
|---|---|---|---|
|0x004c34b0|`??_GEffCallBackNode@@UAEPAXI@Z`|valid_suspect|表 0x56F758 slot2 = 0x4C3340（complete），删除式 0x4C34B0 不在表中；要么表该指删除式，要么该类 dtor 非虚，需处理|
|0x00442d20|`??_GUIFrameWnd@@UAEPAXI@Z`|valid_suspect|0x442D20 在自由表 0x56ADF0 slot5（156B未命名类），却被登记为 ~UIFrameWnd；类归属错|
|0x0043b4b0|`??_GUIScenePanel@@UAEPAXI@Z`|valid_suspect|0x43B4B0 属表 0x56AC90 的类；UIScenePanel 表 0x56B018 slot5 是 0x44BE00；符号误归 UIScenePanel|

三条都不是误报：删除式存在，但 vtable 槽指了 complete、或地址属别的类/自由表。

## §4 落地建议清单

1. **可直接补条目（24 条）**：`unit_ok_no_virtual_dtor` 20 类：Actor, CEffQuake, PalScriptBlendTimer, PalScriptFadeInTimer, PalScriptFadeOutTimer, PalScriptWaitTimer, RenderTargetNode, ScreenEffect, UITextArea, UITitle_ArcSave；`counterpart_paired_missing_side` 4 条：CEffShock ??1CEffShock@@UAE@XZ, CEffectSystem ??1CEffectSystem@@UAE@XZ, CScreenModeNode ??1CScreenModeNode@@UAE@XZ, RenderTarget3 ??1RenderTarget3@@UAE@XZ。做法：补 `virtual ~Cls` complete+deleting 对，deleting 设 `flags=["dtor","deleting"]`、`role=scalar_deleting_dtor`，vtable slot 用删除式地址。
2. **先修单元编译（28 条）**：CCBStage, CCBStageCam, CCBUICtrl, CEffModel, CameraCtrl, GRPinput, LineupUI, MainPropUI, PalScript, PropUI, RoleAtt, RoleSystem, SceneObj, StateUI, UIGameFrm, UIScene。
3. **先定位类头（8 条）**：CScreenMode, EffAudioNode, SystemUI, scScriptInstance；当前树无对应 `.cpp`。
4. **rsite 修 1 条**：`0x00442d20` 改归 156B 未命名类（表 `0x56ADF0` slot5）。
5. **suspect 3 条**：`0x4c34b0` 修 vtable slot（应指删除式而非 complete）；`0x442d20`、`0x43b4b0` 改类/表归属。

## §5 只读证据

本卡未改任何注解/导出产物；`git status --porcelain data/annotations` 仅 `ARC_RoleAtt.json` 为 #510 的外部改动，本卡只新增 doc/JSON。JSON 与 doc 行数一致（60+6+3）。
