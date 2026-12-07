# #538 全局/函数语义化第 4 批
- 数据源：`data/annotations/globals.json`（2440 条）、`asm/pal3/decomp/*.json`、`data/status/_disasm_cache.txt`
- 统计口径：globals 中 name 匹配 `_[0-9A-Fa-f]{3,}$` 共 1832 条，按 decompiled_c 的 token 引用次数取前 40。
- 基线：check `0 new errors + 17 frozen(advisory), 66 warnings — PASS`；N28=169、N27=62。
- 收工：check `0 new errors + 17 frozen(advisory), 86 warnings — PASS`；N28=169（持平）。+20 warnings 全部为 `name_drift: globals[...]`，原因是本卡只改注解、未重跑 codegen，生成树仍旧名（写域不含 `pal3/src`）。

## §1 globals 前 40 逐条表

|#|引用|地址|现名→新名|类型|判定|
|---:|---:|---|---|---|---|
|1|21|`0x017aa450`|`dword_17AA450`→`dword_17AA450`|`int`|待证（缺写点/内容或目标类型）|
|2|10|`0x00dc403c`|`dword_DC403C`→`g_szAttributeNameBuffer`|`int`|落地（2条原文见 §2）|
|3|8|`0x00a00109`|`byte_A00109`→`g_pageTimeMoneyParam`|`char[7]`|落地（2条原文见 §2）|
|4|8|`0x00a00108`|`byte_A00108`→`g_pageBattleArrayParam`|`char`|落地（2条原文见 §2）|
|5|8|`0x00a00107`|`byte_A00107`→`g_pageJusticeParam`|`char`|落地（2条原文见 §2）|
|6|8|`0x00a00106`|`byte_A00106`→`g_pageSwordParam`|`char`|落地（2条原文见 §2）|
|7|8|`0x00a00105`|`byte_A00105`→`g_pagePropParam`|`char`|落地（2条原文见 §2）|
|8|8|`0x00a00104`|`byte_A00104`→`g_pageEquipParam`|`char`|落地（2条原文见 §2）|
|9|8|`0x00a00103`|`byte_A00103`→`g_pageMagicParam`|`char`|落地（2条原文见 §2）|
|10|8|`0x00a00102`|`byte_A00102`→`g_pageStateParam`|`char`|落地（2条原文见 §2）|
|11|8|`0x005b74b8`|`asc_5B74B8`→`g_szMoneyPriceFormat`|`char`|落地（2条原文见 §2）|
|12|6|`0x00de625a`|`g_bUIWnd_DE625A`→`g_bSceneTransitionUIWndFlag`|`unsigned char`|落地（2条原文见 §2）|
|13|6|`0x00ffffff`|`byte_FFFFFF`→`byte_FFFFFF`|`int`|0xFFFFFF 不是有效全局地址（映射外常量），不落地|
|14|6|`0x00c11750`|`byte_C11750`→`g_bDialogFadeActive`|`char`|落地（2条原文见 §2）|
|15|6|`0x00c10cc1`|`byte_C10CC1`→`g_bNpcSceneEventFlag`|`char`|落地（2条原文见 §2）|
|16|6|`0x01010101`|`byte_1010101`→`byte_1010101`|`char[2245734]`|0x01010101 是 i386 常量而非地址，不落地|
|17|6|`0x005d8b80`|`asc_5D8B80`→`asc_5D8B80`|`skip`|INI 空行指针，语义=空字符串，保留待证|
|18|5|`0x00dc9f3c`|`dword_DC9F3C`→`g_szCaptionIndentBuffer`|`int`|落地（2条原文见 §2）|
|19|5|`0x00dc353c`|`dword_DC353C`→`dword_DC353C`|`int`|仅作为 `(const char*)&dword_DC353C` 传入，缺内容/写点，待证|
|20|5|`0x005db9b4`|`dword_5DB9B4`→`g_szIniLineBufferZ`|`unsigned int`|落地（2条原文见 §2）|
|21|4|`0x01895064`|`g_pRenderEffect_1895064`→`g_pUIAddRenderEffect`|`gbRenderEffect *`|落地（2条原文见 §2）|
|22|4|`0x01895054`|`g_pRenderEffect_1895054`→`g_pUITexRenderEffect`|`gbRenderEffect *`|落地（2条原文见 §2）|
|23|4|`0x00d8e47c`|`g_nPalScript_D8E47C`→`g_nScriptFogParamB`|`int`|落地（2条原文见 §2）|
|24|4|`0x00d8e478`|`g_nPalScript_D8E478`→`g_nScriptFogParamA`|`int`|落地（2条原文见 §2）|
|25|4|`0x00dda73c`|`dword_DDA73C`→`dword_DDA73C`|`int`|待证（缺写点/内容或目标类型）|
|26|4|`0x00dda63c`|`dword_DDA63C`→`dword_DDA63C`|`int`|待证（缺写点/内容或目标类型）|
|27|4|`0x00dda53c`|`dword_DDA53C`→`dword_DDA53C`|`int`|待证（缺写点/内容或目标类型）|
|28|4|`0x00dda43c`|`dword_DDA43C`→`dword_DDA43C`|`int`|待证（缺写点/内容或目标类型）|
|29|4|`0x00dda33c`|`dword_DDA33C`→`dword_DDA33C`|`int`|待证（缺写点/内容或目标类型）|
|30|4|`0x00dda23c`|`dword_DDA23C`→`dword_DDA23C`|`int`|待证（缺写点/内容或目标类型）|
|31|4|`0x00dda13c`|`dword_DDA13C`→`dword_DDA13C`|`int`|待证（缺写点/内容或目标类型）|
|32|4|`0x00dda03c`|`dword_DDA03C`→`dword_DDA03C`|`int`|待证（缺写点/内容或目标类型）|
|33|4|`0x00dd9f3c`|`dword_DD9F3C`→`dword_DD9F3C`|`int`|待证（缺写点/内容或目标类型）|
|34|4|`0x00dd9e3c`|`dword_DD9E3C`→`dword_DD9E3C`|`int`|待证（缺写点/内容或目标类型）|
|35|4|`0x00dc6a3c`|`dword_DC6A3C`→`dword_DC6A3C`|`int`|待证（缺写点/内容或目标类型）|
|36|4|`0x00dc363c`|`dword_DC363C`→`dword_DC363C`|`int`|待证（缺写点/内容或目标类型）|
|37|4|`0x00c10cd4`|`dword_C10CD4`→`g_nMagicWaitCounter`|`unsigned int`|落地（2条原文见 §2）|
|38|4|`0x008ac5d8`|`byte_8AC5D8`→`byte_8AC5D8`|`char[1556]`|同一 char[1556] 被 OpenSceneFile 路径与 GRPinput 摇杆浮点混用，属重叠 arena，单名会误导，待证|
|39|4|`0x005d8a3c`|`byte_5D8A3C`→`byte_5D8A3C`|`char[4]`|PE 内容 "Yes\0"，作为 `sprintf("%s", byte_5D8A3C)`，是只读标签文本；本批未改，保留待证|
|40|3|`0x005d11e0`|`off_5D11E0`→`off_5D11E0`|`int`|仅 `(const void*)off_5D11E0` 传址，目标对象/类型未证，待证|

## §2 落地 20 条：逐条证据（均≥2 条 decomp 原文）

### 2. `0x00dc403c` `dword_DC403C` → `g_szAttributeNameBuffer`

注：本条只改 `name`/新增 `name_note`，JSON `type` 仍为 `int`，未改类型；名字表达用途，不代表声明已是 char[]。
RoleAtt::FormatAttributeText: sprintf(&String2[80], "%s ", (const char *)&dword_DC403C); StateUI::DisplayCaption: sprintf(..., "%s %d", (const char *)&dword_DC403C, ...)

### 3. `0x00a00109` `byte_A00109` → `g_pageTimeMoneyParam`

LineupUI::RebuildFontPage: &this->m_TimeMoney[160], byte_A00109, &this->m_exitButton[144]; RebuildExitPage 同序以 m_TimeMoney[168] 传入

### 4. `0x00a00108` `byte_A00108` → `g_pageBattleArrayParam`

LineupUI::RebuildFontPage: &this->stp_BattleArray[160], &byte_A00108; RebuildExitPage: stp_BattleArray[168] 同序

### 5. `0x00a00107` `byte_A00107` → `g_pageJusticeParam`

LineupUI::RebuildFontPage: &this->stp_Justice[160], &byte_A00107; RebuildExitPage: stp_Justice[168] 同序

### 6. `0x00a00106` `byte_A00106` → `g_pageSwordParam`

LineupUI::RebuildFontPage: &this->stp_Sword[160], &byte_A00106; RebuildExitPage: stp_Sword[168] 同序

### 7. `0x00a00105` `byte_A00105` → `g_pagePropParam`

LineupUI::RebuildFontPage: &this->stp_Prop[160], &byte_A00105; RebuildExitPage: stp_Prop[168] 同序

### 8. `0x00a00104` `byte_A00104` → `g_pageEquipParam`

LineupUI::RebuildFontPage: &this->stp_Equip[160], &byte_A00104; RebuildExitPage: stp_Equip[168] 同序

### 9. `0x00a00103` `byte_A00103` → `g_pageMagicParam`

LineupUI::RebuildFontPage: &this->stp_Magic[160], &byte_A00103; RebuildExitPage: stp_Magic[168] 同序

### 10. `0x00a00102` `byte_A00102` → `g_pageStateParam`

LineupUI::RebuildFontPage: &this->stp_State[160], &byte_A00102; RebuildExitPage: stp_State[168] 同序

### 11. `0x005b74b8` `asc_5B74B8` → `g_szMoneyPriceFormat`

SaleUI: ProcessString(..., (int)asc_5B74B8, this->remarkbuf) 作为价格格式; 同址池含 "%s:%d" 与 "Item\%s\%s.tga"

### 12. `0x00de625a` `g_bUIWnd_DE625A` → `g_bSceneTransitionUIWndFlag`

Actor::DoSceneTransition: g_bUIWnd_DE625A = v81; SetUIWndFlag: g_bUIWnd_DE625A = a1

### 14. `0x00c11750` `byte_C11750` → `g_bDialogFadeActive`

PalScript::Op_DlgFace/Op_DlgPos: byte_C11750 = 1; PAL3::CheckViewCollision/PAL3::Update: g_bViewFadeActive=0; byte_C11750=0

### 15. `0x00c10cc1` `byte_C10CC1` → `g_bNpcSceneEventFlag`

NPC::SetSceneFlag: if(v1==31) byte_C10CC1[0]=1; PAL3::StartCombatFromNPC: if(byte_C10CC1[0]) LOBYTE(v14[32])=6

### 18. `0x00dc9f3c` `dword_DC9F3C` → `g_szCaptionIndentBuffer`

sprintf(v4 + 108, "\n      %s", (const char *)&dword_DC9F3C); sprintf(&this->m_head.str[108], "\n      %s", &dword_DC9F3C)

### 20. `0x005db9b4` `dword_5DB9B4` → `g_szIniLineBufferZ`

注：本条只改 `name`/新增 `name_note`，JSON `type` 仍为 `unsigned int`，未改类型；名字表达用途，不代表声明已是 char[]。
CIniFile::ReadLine(&v4, (const char *)&dword_5DB9B4, p_m_bRead + 1); CCBStageScene::ShowAxis: ReadLine(..., &this->m_fCurAxisZ)

### 21. `0x01895064` `g_pRenderEffect_1895064` → `g_pUIAddRenderEffect`

Parent_Data::NewEffect: g_pRenderEffect_1895064 = NewRenderEffect(pEffectMgr, aGfxscriptUiAdd, 0); ScreenEffectMgr::RenderFadeWhiteOut: RenderUIQuad(..., g_pRenderEffect_1895064, 0)

### 22. `0x01895054` `g_pRenderEffect_1895054` → `g_pUITexRenderEffect`

Parent_Data::NewEffect: g_pRenderEffect_1895054 = NewRenderEffect(pEffectMgr, aGfxscriptUiTex, 0); TextureLibDataBase::GetTextureInfo: RenderUIQuad(..., g_pRenderEffect_1895054, v15)

### 23. `0x00d8e47c` `g_nPalScript_D8E47C` → `g_nScriptFogParamB`

PalScript::Op_Enable_SwordSkill: g_nPalScript_D8E47C = *(_DWORD *)(v3[1] + 4); Op_FogH: CEffMgr::Init(..., g_nPalScript_D8E478, g_nPalScript_D8E47C, ...)

### 24. `0x00d8e478` `g_nPalScript_D8E478` → `g_nScriptFogParamA`

PalScript::Op_Snow: g_nPalScript_D8E478 = SceneObject[40]; Op_FogH: CEffMgr::Init(..., g_nPalScript_D8E478, g_nPalScript_D8E47C, ...)

### 37. `0x00c10cd4` `dword_C10CD4` → `g_nMagicWaitCounter`

CCBSystem::ProcMagicWait: ++dword_C10CD4; Actor::DoSceneTransition: dword_C10CD4 = v93 并拷入保存区


## §3 functions 前 20 判定

|#|地址|现名|判定|
|---:|---|---|---|
|1|`0x00509230`|`compiler_init_00509230`|保留：编译器静态初始化入口；体 mov eax,ds:0x56ff98 / ret，仅返回全局地址，目标类未证。|
|2|`0x00452550`|`accessor_00452550`|保留：单例访问器；体 mov eax,ds:0x56b1b8 / ret；0x56b1b8 在 globals 无类型名，类未证。|
|3|`0x00512420`|`compiler_init_00512420`|保留：编译器静态初始化入口；体 mov eax,ds:0x570068 / ret，目标对象未证。|
|4|`0x00528190`|`Initialize_8190`|保留：Initialize_8190 有1调用点；体 push ebx 起步，非 thunk，具体初始化对象未证。 原注：从 decomp 推断|
|5|`0x00530200`|`Initialize_0200`|保留：静态注册桩；体 mov cl,ds:0x189598e; ... push 0x401800; call 0x553041(atexit)，无 this。 原注：从 decomp 推断|
|6|`0x004ec480`|`_nearby_4ec480`|保留：jmp 0x4ec490 的纯别名桩，无独立体。|
|7|`0x004ec490`|`Method_C490`|保留：体 fld ds:0x56fcbc; fadd st,st; fstp ds:0x17b02e8; ret，写全局，无 this。 原注：从 decomp 推断|
|8|`0x0043de40`|`HideAll_3DE40`|保留原语义名：UIFrameContainer::HideAll 候选（17 调用点）；因 functions.json 名参与全局发射，不在本卡改发射面。 原注：[撞名改名 20261123] Destroy→HideAll_3DE40: R93时代__ovl_03戳被20261104剥除退役后真撞名显形——UIFrameWnd::Destroy(CCBFiveNimbusWindow*)成员名(CCBUI继承链内)遮蔽自由名⇒17站Destroy((int)this)中8站C2664/C2660。语义定谳再实锤: 17个调用站全为*_HideAll覆写体首行调基类共享体=slot3 HideAll链基体(T1定谳不变); 成员名HideAll同撞(覆写体内裸名递归)⇒自由载体名=链语义+地址消歧HideAll_3DE40(_sdtor_NN先例形); __fastcall(int self)载体不变(ecx=this ABI等价)|
|9|`0x005090a0`|`compiler_init_005090A0`|保留：编译器静态初始化入口；体 mov eax,ds:0x56ff88 / ret。|
|10|`0x00431d90`|`SingletonThunk_00431D90`|保留：单例 thunk；体 mov ecx,0xd8c338 后转目标，目标类未证。|
|11|`0x00431db0`|`SingletonThunk_00431DB0`|保留：单例 thunk；体 mov ecx,0xd8c338，目标类未证。|
|12|`0x00431e70`|`SingletonThunk_00431E70`|保留：单例 thunk；体 mov ecx,0xd8c2e8，目标类未证。|
|13|`0x00431ec0`|`SingletonThunk_00431EC0`|保留：单例 thunk；体 mov ecx,0xd8c2c8，目标类未证。|
|14|`0x004b6d70`|`SingletonThunk_004B6D70`|保留：单例 thunk；体 mov ecx,0xde6cd8，目标类未证。|
|15|`0x004bfd60`|`SingletonThunk_004BFD60`|保留：单例 thunk；体 mov ecx,0xde8b40，目标类未证。|
|16|`0x00450a30`|`accessor_00450A30`|保留：单例访问器；体 mov eax,ds:0x56b11c / ret，目标类未证。|
|17|`0x004792d0`|`accessor_004792D0`|保留：单例访问器；体 mov eax,ds:0x56b7d4 / ret，目标类未证。|
|18|`0x00511ca0`|`compiler_init_00511CA0`|保留：编译器静态初始化入口；体 mov eax,ds:0x57003c / ret。|
|19|`0x005415c0`|`crt_sub_005415C0`|保留：CRT 辅助；体 push ebx 起步，1 调用点，语义未证。|
|20|`0x004ba230`|`_todo_004BA230`|保留：体 mov edx,[ecx+0x9050] 起步，1 调用点；疑似 UIScenePanel 成员，归属未证。|

## §4 门禁与边界

- check：`0 new errors + 17 frozen(advisory), 86 warnings — PASS`（开工 66，+20 全是未重生成引起的 name_drift，非语义错误）。
- N28：169→169 持平；N27：62→62。
- `git status --porcelain data/annotations/structs | wc -l` = 2：`CCBLineupWindow.json`、`UIListBox.json` 是他人并发写入（mtime 17:31:17，晚于本卡 claim 17:26:29；各 +2/+1 行），非本卡写域；本卡只改 `globals.json`、`functions.json`、本 doc。
- 旧名残留：本 doc/name_note 引文保留旧名作为证据，代码名不含地址后缀；`grep -n` 旧名还会命中未重跑 codegen 的 `pal3/src` 生成树（line 5 已解释），注解侧只命中 name_note 引文。
- census：由 lead 窗口复跑，本卡不写 s4_baseline。

## §5 复跑命令

```bash
python3 pipeline/cli.py check 2>&1 | grep -E "N28|new errors"
git diff --stat -- data/annotations/globals.json data/annotations/functions.json
git status --porcelain data/annotations/structs | wc -l
```
