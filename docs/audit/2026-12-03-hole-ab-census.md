# 结构体洞 A/B 分类普查（887 处）
> 卡 #319（只读）。全集：`data/status/struct_holes_20261125.json`（195 类 / 887 处 / 868,896 B）。写域：本文件。
## 1. 判据与方法
- **A 类**：该类方法（`asm/pal3/function_identity.json` 的 `ann_class/owners` + `size` 划范围）的 objdump 指令里出现 `[ecx|esi|edi + 0xNN]` 且 `0xNN ∈ [start,end)`，记一条命中；站点给地址+指令，函数列给 `name@VA`（名字取 `asm/pal3/decomp/*.json` 的 `name`，按命中地址落到所属函数范围）。另单列 **decomp-only**：类 `decompiled_c` 文本含该偏移常量、但无指令站点，证据最弱，`证据等级` 列标 `weak`。
- **B 类**：该类全部已识别方法的 disasm 无 `[this+区间偏移]`，且该类所有方法 decomp 文本无该偏移常量。另给 **全库 decomp 文本命中数**（`asm/pal3/decomp/*.json` 全部 3589 个文件的 `0xNN`/十进制 token 计数，命令见 §5）：该数包含其他类/非 this 接收者的同偏移文本，不构成本类访问证据；B 仍按“类内无访问”判，`证据等级` 列标 `weak` 表示全库有文本命中、需人工回看。
## 2. 三张表
### 2.1 总量
| 项 | 数量 | 字节 |
|---|---|---|
| A 类 | 218 | 774102 |
| B 类 | 669 | 94794 |
| 合计 | 887 | 868896 |
对账：`774102 + 94794 = 868896`（= `_meta.total_hole_bytes`）。
A 类型：decomp-only=68, subobject/address=51, int=48, byte/bool=41, float=10；其中弱证据（decomp-only）68 处，其余 150 处为指令直接命中。
### 2.2 A 类清单（218 处，按字节降序）
| # | 类 | 洞偏移 | 长度 | 命中数 | 类型推断 | 所属函数（名@VA） | 首站点 | 证据等级 |
|---|---|---|---|---|---|---|---|---|
| 1 | CCBStage | `0xa8`–`0xa4128` | 671872 | 2631 | byte/bool | CCBStage::CheckValid(int)@0x0040d010 | `0x40d069 cmp    BYTE PTR [ecx+0x264],0x1` | no |
| 2 | MagicUI | `0x25d8`–`0xa544` | 32620 | 2 | int | MagicUI::UpdateViewListItems(void)@0x0048b8f0 | `0x48c259 mov    edx,DWORD PTR [ecx+0x2908]` | no |
| 3 | DealData | `0xc73d0`–`0xcb73c` | 17260 | 12 | subobject/address | DealData::DealData(void)@0x00457260 | `0x4572a8 lea    ecx,[esi+0xc837c]` | no |
| 4 | ScriptSystem | `0x5cc`–`0x21f0` | 7204 | 2 | subobject/address | ScriptSystem::ProcessScriptEvent(int,int,int)@0x004890a0 | `0x4890fc mov    edx,DWORD PTR [ecx+ebp*1+0xd24]` | no |
| 5 | MainEquipUI | `0x31d24`–`0x33070` | 4940 | 68 | subobject/address | MainEquipUI::InitMainEquipUI(int)@0x00479890 | `0x4798e6 mov    DWORD PTR [esi+0x3306c],eax` | no |
| 6 | CCBRoleState | `0x1dfd`–`0x2870` | 2675 | 8 | byte/bool | CCBRoleState::CalSneakAttack(int,uint)@0x004f0210 | `0x4f031d mov    al,BYTE PTR [edi+0x2519]` | no |
| 7 | CEffMgr | `0x0`–`0x91c` | 2332 | 620 | byte/bool | CEffMgr::UpdateTimedTrigger(float)@0x004b7340 | `0x4b7347 fadd   DWORD PTR [esi+0x70]` | no |
| 8 | RoleSystem | `0x196c`–`0x21f4` | 2184 | 134 | byte/bool | RoleSystem::UpdatePosition(void)@0x004122c0 | `0x4123a5 fst    DWORD PTR [edi+0x21f0]` | no |
| 9 | ComposeUI | `0x77c`–`0xf38` | 1980 | 14 | byte/bool | ComposeUI::RefreshRecipeList(int)@0x0047e030 | `0x47e0ed lea    ebx,[esi+0xef0]` | no |
| 10 | UIBigMap | `0x2080`–`0x2808` | 1928 | 30 | byte/bool | UIBigMap::UIBigMap(void)@0x00490e90 | `0x49105b lea    ecx,[esi+0x219c]` | no |
| 11 | MainEquipUI | `0x2d854`–`0x2debc` | 1640 | 28 | subobject/address | MainEquipUI::ShowWithCursor(int)@0x0049aea0 | `0x49af35 mov    edx,DWORD PTR [esi+0x2db10]` | no |
| 12 | RoleSystem | `0x1304`–`0x1968` | 1636 | 10 | subobject/address | RoleSystem::SetData(void)@0x00531d20 | `0x531de1 lea    ecx,[esi+0x1714]` | no |
| 13 | ChoseCompose | `0x9a0`–`0xeba` | 1306 | 33 | byte/bool | ChoseCompose::DestroyScene(void)@0x004549a0 | `0x454a58 lea    edx,[esi+0x9c0]` | no |
| 14 | RoleSystem | `0x694`–`0xb90` | 1276 | 24 | int | RoleSystem::InitDefaultPositions(void)@0x0044cec0 | `0x44cf20 mov    DWORD PTR [ecx+0x78c],esi` | no |
| 15 | PAL3 | `0x1c8`–`0x6a0` | 1240 | 12 | int | PAL3::Update(float)@0x004055d0 | `0x405746 mov    eax,DWORD PTR [esi+0x26c]` | no |
| 16 | MagicUI | `0x33bbc`–`0x3407c` | 1216 | 14 | subobject/address | MagicUI::InitUILayout(int)@0x0048a390 | `0x48b2f4 mov    edx,DWORD PTR [esi+0x33d48]` | no |
| 17 | MagicUI | `0x345cc`–`0x34a8c` | 1216 | 8 | int | MagicUI::ProcessInput(void)@0x00494660 | `0x49478a mov    DWORD PTR [esi+0x3489c],eax` | no |
| 18 | MagicUI | `0x34fdc`–`0x3549c` | 1216 | 2 | subobject/address | MagicUI::InitUILayout(int)@0x0048a390 | `0x48a3a4 lea    edi,[esi+0x350ec]` | no |
| 19 | UIRoleSelectDialog | `0x360`–`0x820` | 1216 | 372 | byte/bool | UIRoleSelectDialog::CreateDialog(int,void *,int,char *)@0x00451980 | `0x4519a3 lea    ebx,[esi+0x510]` | no |
| 20 | PropUI | `0x64bc`–`0x6950` | 1172 | 209 | byte/bool | PropUI::ShowCategory0(uchar)@0x0045b200 | `0x45b214 mov    BYTE PTR [esi+0x66ec],al` | no |
| 21 | UIRoleSelect | `0xa0`–`0x510` | 1136 | 34 | byte/bool | UIRoleSelect::SetByte(char)@0x004a1530 | `0x4a1565 mov    eax,DWORD PTR [esi+0x130]` | no |
| 22 | UICoverFrm | `0x48`–`0x46c` | 1060 | 34 | byte/bool | UICoverFrm::Destroy(void)@0x005279f0 | `0x527a51 lea    ecx,[esi+0x164]` | no |
| 23 | PAL3 | `0xfa0`–`0x1348` | 936 | 1 | decomp-only | decomp-only（类文本命中，无指令站点） | `eight);   GRPinput::SetMode(&g_Input, 0x40000000);   gbBinkVideo::InitCPK(&g_Scr` | yes |
| 24 | CameraCtrl | `0x4f4`–`0x7fc` | 776 | 13 | subobject/address | CameraCtrl::UpdateInternal(float)@0x0041d9a0 | `0x41e085 mov    DWORD PTR [ecx+0x5b4],0x0` | no |
| 25 | CUtil | `0x258`–`0x540` | 744 | 1 | decomp-only | decomp-only（类文本命中，无指令站点） | `;   *(_DWORD *)&this->m_szLogPath[72] = 600;   this->m_nListIndex = 0;   this->m` | yes |
| 26 | CameraCtrl | `0xd1c`–`0xff8` | 732 | 5 | subobject/address | CameraCtrl::BuildRenderLists(void)@0x0048b370 | `0x48b414 lea    ebx,[ecx+esi*1+0xd1c]` | no |
| 27 | CCBRoleState | `0x4ab4`–`0x4cd0` | 540 | 12 | subobject/address | CCBRoleState::LayoutSlotPanelB(uchar)@0x0046d890 | `0x46d898 mov    edx,DWORD PTR [esi+0x4b08]` | no |
| 28 | ScriptVM | `0x104`–`0x31c` | 536 | 54 | float | ScriptVM::ExecuteBlock(void)@0x00424c20 | `0x424c7c mov    ecx,DWORD PTR [esi+0x12c]` | no |
| 29 | UISceneFrm | `0xb30`–`0xcd8` | 424 | 82 | byte/bool | sub_004590D0@0x004590d0 | `0x4591b4 lea    ecx,[esi+0xb88]` | no |
| 30 | Scene | `0x784e4`–`0x78650` | 364 | 17 | subobject/address | Scene::Reset(void)@0x0041f6f0 | `0x41f7a1 lea    ecx,[esi+0x784e4]` | no |
| 31 | PalScriptMgr | `0xe78`–`0xfc0` | 328 | 6 | subobject/address | PalScriptMgr::ExecuteOpcode(void)@0x0042ebe0 | `0x42ee14 lea    edx,[ecx+0xfbc]` | no |
| 32 | MagicUI | `0x3b614`–`0x3b754` | 320 | 32 | subobject/address | MagicUI::InitUILayout(int)@0x0048a390 | `0x48a450 mov    eax,DWORD PTR [esi+0x3b6ec]` | no |
| 33 | CCBUIPanel | `0x58`–`0x168` | 272 | 96 | subobject/address | CCBUIPanel::InitPanel(void)@0x004462c0 | `0x446418 lea    edi,[esi+0x68]` | no |
| 34 | CameraCtrl | `0x3a4`–`0x4a4` | 256 | 33 | subobject/address | CameraCtrl::BuildRenderLists(void)@0x0048b370 | `0x48b67b lea    ecx,[ecx+ecx*2+0x471]` | no |
| 35 | UIScenePanel | `0x58`–`0x158` | 256 | 117 | byte/bool | UIScenePanel::Render(void)@0x0043ad40 | `0x43aded mov    eax,DWORD PTR [esi+0x60]` | no |
| 36 | RoleStatePanel | `0x6c`–`0x168` | 252 | 1 | decomp-only | decomp-only（类文本命中，无指令站点） | `= 1;           break;         case 0xA00108u:           v23 = (const void *)off_` | yes |
| 37 | SwordUI | `0x5d628`–`0x5d718` | 240 | 1 | decomp-only | decomp-only（类文本命中，无指令站点） | `84);     else       v20 = (int *)(v19 + 382504);     return (gbTexture *)Texture` | yes |
| 38 | PalScriptMgr | `0x2114`–`0x21f8` | 228 | 12 | float | PalScriptMgr::ExecuteFrame(float)@0x0042f460 | `0x42f609 mov    DWORD PTR [esi+0x21f4],eax` | no |
| 39 | NPC | `0x3a0`–`0x478` | 216 | 8 | subobject/address | NPC::DestroyAndRecreateUI(void)@0x00517a50 | `0x517a57 lea    esi,[edi+0x45c]` | no |
| 40 | RoleAtt | `0x130`–`0x206` | 214 | 6 | subobject/address | RoleAtt::~RoleAtt(void)@0x00450eb0 | `0x450f1a lea    ecx,[esi+0x1b4]` | no |
| 41 | UIRoleSelectDialog | `0x830`–`0x8f4` | 196 | 12 | byte/bool | UIRoleSelectDialog::UIRoleSelectDialog(void)@0x005295f0 | `0x52974f mov    DWORD PTR [esi+0x88c],ebx` | no |
| 42 | ScriptSystem | `0x2ac`–`0x36d` | 193 | 6 | int | ScriptSystem::ProcessScriptEvent(int,int,int)@0x004890a0 | `0x48967d mov    edx,DWORD PTR [ecx+0x2b4]` | no |
| 43 | SwordUI | `0xa8`–`0x168` | 192 | 1 | decomp-only | decomp-only（类文本命中，无指令站点） | `1] )     {       top = this->m_parSword[168].m_viewRect.top;       v2 = this->m_` | yes |
| 44 | ScriptSystem | `0x1c4`–`0x274` | 176 | 6 | byte/bool | ScriptSystem::ProcessScriptEvent(int,int,int)@0x004890a0 | `0x489134 cmp    BYTE PTR [ecx+0x241],0x1` | no |
| 45 | CameraCtrl | `0x2c0`–`0x36d` | 173 | 1 | decomp-only | decomp-only（类文本命中，无指令站点） | `22;         }         p_m_nAnimFrame += 704;         ++v19;       }       while ` | yes |
| 46 | CCBRoleState | `0x4cd4`–`0x4d74` | 160 | 5 | int | CCBRoleState::LayoutSlotPanelA(uchar)@0x0046d770 | `0x46d7dc mov    DWORD PTR [edi+esi*1+0x4d6c],eax` | no |
| 47 | PalScriptMgr | `0x52c`–`0x5cc` | 160 | 2 | subobject/address | PalScriptMgr::ExecuteFrame(float)@0x0042f460 | `0x42f88f lea    ecx,[esi+0x5c8]` | no |
| 48 | ArcSceneMonster | `0x8`–`0xa4` | 156 | 12 | subobject/address | ArcSceneMonster::HitTest(uint *)@0x00441e30 | `0x441e49 lea    ebx,[edi+0x10]` | no |
| 49 | RoleSystem | `0xf20`–`0xfbc` | 156 | 4 | int | RoleSystem::InitDefaultPositions(void)@0x0044cec0 | `0x44cfce mov    DWORD PTR [ecx+0xfac],0x200` | no |
| 50 | CCBRoleState | `0x4dc9`–`0x4e60` | 151 | 8 | byte/bool | CCBRoleState::LayoutSlotPanelB(uchar)@0x0046d890 | `0x46d8a4 mov    BYTE PTR [esi+0x4dc9],al` | no |
| 51 | UIGameFrm | `0x4c`–`0xdc` | 144 | 1 | decomp-only | decomp-only（类文本命中，无指令站点） | `UIWnd)(m_aDialogItems, 0);     v15 += 2176;     m_aDialogItems = (UIDialog *)((c` | yes |
| 52 | Camera | `0x198`–`0x220` | 136 | 58 | subobject/address | Camera::Camera(gbGfxManager *)@0x0041be80 | `0x41bed5 mov    DWORD PTR [esi+0x1a4],edi` | no |
| 53 | UIScene | `0xd4`–`0x158` | 132 | 586 | byte/bool | sub_0043BCE0@0x0043bce0 | `0x43bcf7 mov    DWORD PTR [esi+0xec],0x40000000` | no |
| 54 | LineupUI | `0x25a58`–`0x25ad8` | 128 | 70 | subobject/address | LineupUI::RebuildSystemPage(void)@0x004826a0 | `0x4827d2 mov    DWORD PTR [esi+0x25a5c],ecx` | no |
| 55 | StateUI | `0x25b88`–`0x25c08` | 128 | 64 | int | StateUI::RebuildNavPage(void)@0x00484810 | `0x484942 mov    DWORD PTR [esi+0x25b8c],ecx` | no |
| 56 | ScriptVM | `0x24`–`0xa0` | 124 | 408 | byte/bool | ScriptVM::ExecuteBlock(void)@0x00424c20 | `0x424ccd mov    al,BYTE PTR [esi+0x50]` | no |
| 57 | PalScriptMgr | `0x480`–`0x4f8` | 120 | 4 | int | PalScriptMgr::ExecuteFrame(float)@0x0042f460 | `0x42f5c7 cmp    DWORD PTR [esi+0x4f4],0x4` | no |
| 58 | PropUI | `0x194`–`0x1f4` | 96 | 1 | decomp-only | decomp-only（类文本命中，无指令站点） | `m_rect.left;   v73[1] = 158;   v73[0] = 404;   v73[2] = 420;   v73[3] = 190;   (` | yes |
| 59 | UISceneMap | `0x3f4`–`0x454` | 96 | 10 | int | UISceneMap::Init(void)@0x00450dc0 | `0x450e6d mov    DWORD PTR [esi+0x448],0x0` | no |
| 60 | PAL3 | `0xe8`–`0x140` | 88 | 2 | byte/bool | PAL3::CreateRenderEffects(void)@0x004c58c0 | `0x4c58f9 mov    BYTE PTR [esi+0x110],al` | no |
| 61 | StateUI | `0x2699c`–`0x269f0` | 84 | 90 | subobject/address | StateUI::StateUI(void)@0x00482ed0 | `0x48312a mov    DWORD PTR [esi+0x269ec],ebx` | no |
| 62 | CCBAIWindow | `0x80`–`0xd0` | 80 | 1 | decomp-only | decomp-only（类文本命中，无指令站点） | `p-4h]    v2 = (CCBUICtrl *)operator new(0x80u);   v6 = 0;   if ( v2 )     result` | yes |
| 63 | CCBItemWindow | `0x6c`–`0xbc` | 80 | 18 | subobject/address | CCBItemWindow::Reset(void)@0x0051b1d0 | `0x51b1f2 mov    DWORD PTR [ecx+0x6c],eax` | no |
| 64 | PropUI | `0x440`–`0x48c` | 76 | 1 | decomp-only | decomp-only（类文本命中，无指令站点） | `        *((_BYTE *)&this->ml_ListProp + 1088) = 1;         UICursor::Update_1CC0` | yes |
| 65 | ArraySlots | `0x0`–`0x48` | 72 | 4 | int | ArraySlots::ArraySlots(void)@0x0044a790 | `0x44a79a mov    DWORD PTR [esi+0x44],0x56a9c0` | no |
| 66 | CCBControlWindow | `0x7c`–`0xc4` | 72 | 4 | int | CCBControlWindow::HandleInput(uint)@0x0051ab60 | `0x51ac02 mov    DWORD PTR [esi+0x7c],edi` | no |
| 67 | ScreenEffectNode | `0x5c`–`0xa4` | 72 | 26 | float | ScreenEffectNode::ScreenEffectNode(void)@0x004b7c30 | `0x4b7c60 mov    DWORD PTR [edi+0xa0],eax` | no |
| 68 | UIRoleSelect | `0x0`–`0x48` | 72 | 2 | int | UIRoleSelect::SetByte(char)@0x004a1530 | `0x4a15fa mov    DWORD PTR [esi+0x44],0x1` | no |
| 69 | GeomNode | `0x18`–`0x5c` | 68 | 6 | int | GeomNode::LoadFromNode(gbGeomNode const *)@0x004d0950 | `0x4d09c3 mov    DWORD PTR [edi+0x30],ecx` | no |
| 70 | ArcSceneMonster | `0xf0`–`0x130` | 64 | 1 | decomp-only | decomp-only（类文本命中，无指令站点） | `rcSceneMonsterTable + nVal);     v38 += 240;     v11 = (*(int (__thiscall **)(ch` | yes |
| 71 | LineupUI | `0x26764`–`0x267a4` | 64 | 2 | subobject/address | LineupUI::RenderEquipDetails(int)@0x00482140 | `0x482529 lea    ecx,[edi+0x26764]` | no |
| 72 | UI3DModelNode | `0xa8`–`0xe8` | 64 | 6 | subobject/address | UI3DModelNode::RenderActorTransform2(void)@0x004b7590 | `0x4b75a6 lea    ebx,[esi+0xa8]` | no |
| 73 | CameraCtrl | `0x274`–`0x2b0` | 60 | 18 | int | CameraCtrl::UpdateInternal(float)@0x0041d9a0 | `0x41de8b cmp    edx,DWORD PTR [ecx+0x274]` | no |
| 74 | CameraCtrl | `0x4b4`–`0x4f0` | 60 | 2 | int | CameraCtrl::UpdateInternal(float)@0x0041d9a0 | `0x41dc1c cmp    DWORD PTR [esi+0x4cc],0x2c` | no |
| 75 | PAL3 | `0x160`–`0x19c` | 60 | 1 | decomp-only | decomp-only（类文本命中，无指令站点） | `     *((_DWORD *)&g_RoleSlotBuf.UIWnd + 352 * i11) = 101;         break;       c` | yes |
| 76 | PalScriptMgr | `0x380`–`0x3bc` | 60 | 1 | decomp-only | decomp-only（类文本命中，无指令站点） | ` {         LODWORD(v4) = (char *)this + 896 * Tile;         if ( *(_BYTE *)(v4 +` | yes |
| 77 | RoleSystem | `0x5e0`–`0x61c` | 60 | 4 | int | RoleSystem::InitDefaultPositions(void)@0x0044cec0 | `0x44cf4a mov    DWORD PTR [ecx+0x5ec],eax` | no |
| 78 | ScriptSystem | `0x2c`–`0x68` | 60 | 4 | subobject/address | ScriptSystem::UpdateTimers(float)@0x00411f60 | `0x4121dd mov    eax,DWORD PTR [esi+0x38]` | no |
| 79 | UICamera | `0x44`–`0x80` | 60 | 8 | byte/bool | UICamera::FindNearest(int)@0x00420cd0 | `0x420d18 mov    al,BYTE PTR [esi+0x7d]` | no |
| 80 | CCBMagicWindow | `0x80`–`0xb8` | 56 | 1 | decomp-only | decomp-only（类文本命中，无指令站点） | `7, 100.0);     (*v7)->m_nRectY = 1077936128;     (**(void (__thiscall ***)(UISce` | yes |
| 81 | CCBUI | `0xa10`–`0xa48` | 56 | 14 | subobject/address | CCBUI::CreateParaWindow(void)@0x005181e0 | `0x518382 lea    ebx,[esi+0xa30]` | no |
| 82 | SwordUI | `0x2bcfc`–`0x2bd34` | 56 | 52 | subobject/address | SwordUI::Update(int,int)@0x004ad540 | `0x4adb29 cmp    DWORD PTR [esi+0x2bd30],ebp` | no |
| 83 | Camera | `0xac`–`0xdc` | 48 | 8 | byte/bool | Camera::InitUIElements(void)@0x0052beb0 | `0x52c070 lea    eax,[ecx+0xb0]` | no |
| 84 | ScreenEffectNode | `0xac`–`0xdc` | 48 | 28 | subobject/address | ScreenEffectNode::ScreenEffectNode(void)@0x004b7c30 | `0x4b7c56 lea    esi,[edi+0xac]` | no |
| 85 | ScriptVM | `0xac`–`0xdc` | 48 | 82 | byte/bool | ScriptVM::ExecuteBlock(void)@0x00424c20 | `0x424c2c mov    al,BYTE PTR [esi+0xae]` | no |
| 86 | UICamera | `0xac`–`0xdc` | 48 | 2 | byte/bool | UICamera::FindNearest(int)@0x00420cd0 | `0x420d43 mov    al,BYTE PTR [esi+0xc6]` | no |
| 87 | Actor | `0x2d8`–`0x305` | 45 | 12 | byte/bool | ResetTransformState@0x005309a0 | `0x530b09 mov    BYTE PTR [esi+0x302],bl` | no |
| 88 | PalScriptMgr | `0x24c`–`0x278` | 44 | 8 | int | PalScriptMgr::SaveExecutionState(void)@0x0042afa0 | `0x42afbc mov    eax,DWORD PTR [edi+0x274]` | no |
| 89 | Actor | `0x2b0`–`0x2d4` | 36 | 16 | byte/bool | ResetTransformState@0x005309a0 | `0x530aeb mov    BYTE PTR [esi+0x2c1],bl` | no |
| 90 | GeomNode | `0xdc`–`0x100` | 36 | 1 | decomp-only | decomp-only（类文本命中，无指令站点） | `       v11 = atoi(String);       sub_4B7220();       sub_4B70C0(v11);       this` | yes |
| 91 | PalScriptMgr | `0x1470`–`0x1494` | 36 | 2 | int | PalScriptMgr::GetData(void)@0x00525080 | `0x525080 mov    eax,DWORD PTR [ecx+0x1490]` | no |
| 92 | Actor | `0x254`–`0x274` | 32 | 36 | subobject/address | ResetTransformState@0x005309a0 | `0x5309cc mov    DWORD PTR [esi+0x254],edx` | no |
| 93 | Actor | `0x314`–`0x334` | 32 | 40 | byte/bool | Update@0x0051dfd0 | `0x51e0f1 mov    edx,DWORD PTR [esi+0x330]` | no |
| 94 | ArcSceneObject | `0x26c`–`0x28c` | 32 | 17 | byte/bool | ArcSceneObject::ResetEquipControls(void)@0x0049aaf0 | `0x49ab7c mov    cl,BYTE PTR [esi+eax*1+0x26d]` | no |
| 95 | StateUI | `0x27340`–`0x27360` | 32 | 32 | byte/bool | StateUI::Update(int,int)@0x00485230 | `0x48573e lea    ebp,[esi+0x27348]` | no |
| 96 | TextureLib | `0x1ec`–`0x20c` | 32 | 2 | subobject/address | TextureLib::AddEntryFromConfig(char *,char)@0x0053f680 | `0x53f70d lea    eax,[ecx+edx*1+0x200]` | no |
| 97 | CCBRoleState | `0x68`–`0x84` | 28 | 118 | subobject/address | sub_00457070@0x00457070 | `0x457107 lea    esi,[edi+0x68]` | no |
| 98 | Config | `0x8`–`0x24` | 28 | 16 | int | Config::ReadFloatArray(int,int,int *,int *)@0x0042ff40 | `0x430053 mov    eax,DWORD PTR [ecx+0xc]` | no |
| 99 | PalScriptMgr | `0x150`–`0x16c` | 28 | 2 | byte/bool | PalScriptMgr::UpdateScriptRoles(double,int,int)@0x0042b5b0 | `0x42b88b mov    BYTE PTR [edi+0x16a],al` | no |
| 100 | ScriptVM | `0x320`–`0x33c` | 28 | 12 | int | ScriptVM::ExecuteBlock(void)@0x00424c20 | `0x425040 mov    DWORD PTR [esi+0x324],ebx` | no |
| 101 | UIFrameContainer | `0x7c`–`0x98` | 28 | 42 | byte/bool | sub_004422E0@0x004422e0 | `0x442306 mov    DWORD PTR [esi+0x80],eax` | no |
| 102 | CCBRoleState | `0x48a0`–`0x48b8` | 24 | 8 | subobject/address | CCBRoleState::UpdateSpringAnim(float)@0x00449fe0 | `0x44a11e lea    ecx,[esi+0x48a8]` | no |
| 103 | Camera | `0x50`–`0x68` | 24 | 24 | subobject/address | Camera::InitUIElements(void)@0x0052beb0 | `0x52bebc mov    eax,DWORD PTR [esi+0x58]` | no |
| 104 | ComposeUI | `0x358`–`0x370` | 24 | 1 | decomp-only | decomp-only（类文本命中，无指令站点） | `       v2 = 6;       break;     case 0x1856:       v2 = 5;       break;     defa` | yes |
| 105 | EffTargetPool | `0x0`–`0x18` | 24 | 1 | decomp-only | decomp-only（类文本命中，无指令站点） | `fBink((CEffBink *)((char *)&this[-1] + 20)); } ` | yes |
| 106 | PalScriptMgr | `0x1ac`–`0x1c4` | 24 | 2 | int | PalScriptMgr::ExecuteOpcode(void)@0x0042ebe0 | `0x42ed5d mov    eax,DWORD PTR [ecx+0x1c0]` | no |
| 107 | UIFrameContainer | `0x48`–`0x60` | 24 | 32 | int | sub_004422E0@0x004422e0 | `0x442312 mov    DWORD PTR [esi+0x54],eax` | no |
| 108 | Actor | `0x204`–`0x218` | 20 | 1 | decomp-only | decomp-only（类文本命中，无指令站点） | ` 1;   *(&this->m_nUpdateMode + 2) = 1039516303;   *((_BYTE *)&this->m_nUpdateMod` | yes |
| 109 | NPC | `0x10`–`0x24` | 20 | 1 | decomp-only | decomp-only（类文本命中，无指令站点） | `result; // eax   int v15; // edx   int v16; // ecx   int v17; // [esp+10h] [ebp-` | yes |
| 110 | PalScriptMgr | `0x1dc`–`0x1f0` | 20 | 4 | subobject/address | PalScriptMgr::ExecuteOpcode(void)@0x0042ebe0 | `0x42f129 mov    DWORD PTR [ecx+0x1ec],edx` | no |
| 111 | RenderTarget | `0x68`–`0x7c` | 20 | 6 | subobject/address | RenderTarget::ValidateDevice(int,int)@0x0048ef80 | `0x48efce lea    edi,[esi+0x68]` | no |
| 112 | StateUI | `0x26398`–`0x263ac` | 20 | 8 | subobject/address | StateUI::GetSlotRect(int,uint)@0x00484360 | `0x48439d mov    eax,DWORD PTR [esi+edi*4+0x26398]` | no |
| 113 | UIProgressBar | `0xe0`–`0xf4` | 20 | 12 | byte/bool | sub_00439030@0x00439030 | `0x4390ac mov    DWORD PTR [esi+0xec],ebx` | no |
| 114 | CCBStage | `0x48`–`0x58` | 16 | 166 | float | CCBStage::GetActiveTaskCount(void)@0x004d1ef0 | `0x4d1f1b mov    DWORD PTR [ecx+0x48],0xffffffff` | no |
| 115 | CEffMgr | `0xa91c`–`0xa92c` | 16 | 34 | float | CEffMgr::Create(int,int,int)@0x004cda10 | `0x4cda52 mov    DWORD PTR [esi+0xa91c],ebx` | no |
| 116 | CUtil | `0x6dc`–`0x6ec` | 16 | 20 | byte/bool | CUtil::CUtil(void)@0x00523130 | `0x5231b3 mov    DWORD PTR [esi+0x6dc],edi` | no |
| 117 | LineupUI | `0x1118`–`0x1128` | 16 | 92 | subobject/address | LineupUI::RebuildSystemPage(void)@0x004826a0 | `0x48277a lea    edi,[esi+0x1118]` | no |
| 118 | PAL3 | `0x10`–`0x20` | 16 | 4 | subobject/address | PAL3::InitGame(int)@0x00404800 | `0x404bdb call   DWORD PTR [ecx+0x1c]` | no |
| 119 | RenderTarget3 | `0x8`–`0x18` | 16 | 26 | int | RenderTarget3::Begin(void)@0x004b6630 | `0x4b6646 mov    eax,DWORD PTR [esi+0x10]` | no |
| 120 | RoleStatePanel | `0x48`–`0x58` | 16 | 1 | decomp-only | decomp-only（类文本命中，无指令站点） | `d (__thiscall ***)(int, _DWORD))v4 + 39272))((int)(v4 + 157088), (unsigned __int` | yes |
| 121 | RoleSystem | `0xb9c`–`0xbac` | 16 | 4 | int | RoleSystem::InitDefaultPositions(void)@0x0044cec0 | `0x44cfa4 mov    DWORD PTR [ecx+0xb9c],eax` | no |
| 122 | ScriptVM | `0xe4`–`0xf4` | 16 | 8 | int | ScriptVM::ExecuteBlock(void)@0x00424c20 | `0x426881 mov    ecx,DWORD PTR [esi+0xe4]` | no |
| 123 | StateUI | `0x11b0`–`0x11c0` | 16 | 86 | subobject/address | StateUI::RebuildNavPage(void)@0x00484810 | `0x4848ea lea    edi,[esi+0x11b0]` | no |
| 124 | StateUI | `0x25c38`–`0x25c48` | 16 | 8 | subobject/address | StateUI::CreatePreviewScene(RoleStatePanel *)@0x00483650 | `0x4838b8 lea    eax,[esi+0x25c38]` | no |
| 125 | SwordUI | `0x45428`–`0x45438` | 16 | 10 | int | SwordUI::Render(void)@0x004ad140 | `0x4ad176 mov    eax,DWORD PTR [esi+0x4542c]` | no |
| 126 | TextureLib | `0x10`–`0x20` | 16 | 1 | decomp-only | decomp-only（类文本命中，无指令站点） | `nt v14; // edi   int v15; // ecx   int v16; // edi   int v17; // ecx   int v18; ` | yes |
| 127 | UICursor | `0x30`–`0x40` | 16 | 8 | byte/bool | UICursor::Update(double)@0x00535120 | `0x5352f3 mov    DWORD PTR [esi+0x34],ebx` | no |
| 128 | Actor | `0x1d8`–`0x1e4` | 12 | 1 | decomp-only | decomp-only（类文本命中，无指令站点） | `nelId + 3716);   *(_DWORD *)(nPanelId + 4724) = v49;   v50 = *(_DWORD *)(nPanelI` | yes |
| 129 | Actor | `0x298`–`0x2a4` | 12 | 14 | subobject/address | Update@0x0051dfd0 | `0x51e4d6 mov    edx,DWORD PTR [esi+0x298]` | no |
| 130 | CCBPanelSlot | `0x50`–`0x5c` | 12 | 1 | decomp-only | decomp-only（类文本命中，无指令站点） | ` nVal2);     }     if ( !this->m_Widget[80] )     {       v9 = *(float *)&this->` | yes |
| 131 | CEffModel | `0x34`–`0x40` | 12 | 12 | float | CEffModel::ResetState(int,int,int,int)@0x004cfe20 | `0x4cfe37 fstp   DWORD PTR [ecx+0x34]` | no |
| 132 | EffObjectPool | `0x0`–`0xc` | 12 | 1 | decomp-only | decomp-only（类文本命中，无指令站点） | `Count || this->m_nCount2 )   {     v3 = 0;     if ( m_nCount > 0 )     {       v` | yes |
| 133 | GeomNode | `0x104`–`0x110` | 12 | 1 | decomp-only | decomp-only（类文本命中，无指令站点） | `1; // [esp-4h] [ebp-124h]   char String[260]; // [esp+10h] [ebp-110h] BYREF   in` | yes |
| 134 | PalScript | `0xe0`–`0xec` | 12 | 1 | decomp-only | decomp-only（类文本命中，无指令站点） | ` 3) = 2;   v7 = (Actor *)operator new(0x224u);   LOBYTE(v12) = 3;   if ( v7 )   ` | yes |
| 135 | RoleSystem | `0x184`–`0x190` | 12 | 1 | decomp-only | decomp-only（类文本命中，无指令站点） | ` = 0.0;     *(_DWORD *)(m_nRoleCount + 1388) = 4;     if ( *((_BYTE *)pfVal + 17` | yes |
| 136 | ScriptVM | `0x36c`–`0x378` | 12 | 20 | float | ScriptVM::ExecuteBlock(void)@0x00424c20 | `0x424c65 mov    eax,DWORD PTR [esi+0x374]` | no |
| 137 | SwordUI | `0x4c`–`0x58` | 12 | 1 | decomp-only | decomp-only（类文本命中，无指令站点） | `mset(desc + 532, 0, 0x18u);     desc += 760;     v4 = v6 == 1;     ++v5;     --v` | yes |
| 138 | SwordUI | `0x555c`–`0x5568` | 12 | 22 | float | SwordUI::SwordUI(void)@0x004a6f10 | `0x4a6feb mov    DWORD PTR [esi+0x555c],0x43340000` | no |
| 139 | UICursor | `0x20`–`0x2c` | 12 | 8 | byte/bool | UICursor::Update(double)@0x00535120 | `0x5352b2 mov    DWORD PTR [esi+0x28],0x24` | no |
| 140 | UIScenePanel | `0x361c`–`0x3628` | 12 | 22 | byte/bool | UIScenePanel::UIScenePanel(void)@0x0044ba60 | `0x44bd29 mov    BYTE PTR [esi+0x361c],bl` | no |
| 141 | Actor | `0x68`–`0x70` | 8 | 36 | byte/bool | Actor::ProcessActorFrame(void)@0x00536560 | `0x536798 mov    DWORD PTR [edi+0x6c],ecx` | no |
| 142 | Actor | `0x78`–`0x80` | 8 | 1 | decomp-only | decomp-only（类文本命中，无指令站点） | `nt v119; // [esp+2D4h] [ebp-34h]   int v120; // [esp+2D8h] [ebp-30h] BYREF   int` | yes |
| 143 | Actor | `0x1f8`–`0x200` | 8 | 1 | decomp-only | decomp-only（类文本命中，无指令站点） | `CE13C);   v86 = *(_DWORD *)(nPanelId + 6504);   v87 = *(_DWORD *)(nPanelId + 625` | yes |
| 144 | ArcSceneMonster | `0xac`–`0xb4` | 8 | 1 | decomp-only | decomp-only（类文本命中，无指令站点） | `= *((_DWORD *)v8 + 54293);     v8 += 217172;     v44 = *(_DWORD *)(nVal2 + 4) + ` | yes |
| 145 | CCBRoleState | `0x58`–`0x60` | 8 | 10 | int | CCBRoleState::UpdatePanel(int)@0x004dc250 | `0x4dc30d mov    ecx,DWORD PTR [ecx+0x58]` | no |
| 146 | CCBRoleState | `0x110`–`0x118` | 8 | 1 | decomp-only | decomp-only（类文本命中，无指令站点） | ` GetDlgItem(hDlg, 1206);   if ( uMsg <= 0x110 )   {     if ( uMsg == 272 )     {` | yes |
| 147 | CCBUI | `0x60`–`0x68` | 8 | 2 | int | CCBUI::InitRoleDisplay(int)@0x005184e0 | `0x51870c mov    ecx,DWORD PTR [ecx+0x60]` | no |
| 148 | Camera | `0x6c`–`0x74` | 8 | 2 | int | Camera::InitUIElements(void)@0x0052beb0 | `0x52c3ff mov    DWORD PTR [edi+0x6c],ecx` | no |
| 149 | ComposeUI | `0x188`–`0x190` | 8 | 6 | subobject/address | ComposeUI::RefreshRecipeList(int)@0x0047e030 | `0x47e049 mov    edx,DWORD PTR [esi+0x188]` | no |
| 150 | JusticeBookUI | `0x5dc`–`0x5e4` | 8 | 1 | decomp-only | decomp-only（类文本命中，无指令站点） | `g[1].m_mouseoff;       *(_DWORD *)(v7 + 15008) = v15;       CCBAttackSequen::Fin` | yes |
| 151 | JusticeBookUI | `0x8e4`–`0x8ec` | 8 | 4 | subobject/address | sub_005282E0@0x005282e0 | `0x5283d2 lea    ecx,[esi+0x8e8]` | no |
| 152 | MUIDialog | `0x1c8`–`0x1d0` | 8 | 4 | subobject/address | MUIDialog::InvokeCallback(void)@0x004a1620 | `0x4a1631 mov    eax,DWORD PTR [esi+0x1c8]` | no |
| 153 | MainEquipUI | `0x218`–`0x220` | 8 | 1 | decomp-only | decomp-only（类文本命中，无指令站点） | `= 504;   v33 = 22;   v35 = 234;   v36 = 536;   (*(void (__thiscall **)(LONG *, c` | yes |
| 154 | MainEquipUI | `0x7b8`–`0x7c0` | 8 | 2 | subobject/address | MainEquipUI::ShowPage(void)@0x004a4ed0 | `0x4a4f74 lea    ecx,[esi+0x7b8]` | no |
| 155 | NPC | `0x28`–`0x30` | 8 | 1 | decomp-only | decomp-only（类文本命中，无指令站点） | `t(&g_RoleSlotBuf.m_partyActor.m_curact[1408 * index + 23], 0, 0x18u);   *v3 = 0.` | yes |
| 156 | PalScript | `0xcc`–`0xd4` | 8 | 1 | decomp-only | decomp-only（类文本命中，无指令站点） | `DWORD *)(v9[0] + 4);   dword_D8E4A4 = 1120403456; }  void __thiscall PalScript::` | yes |
| 157 | PalScriptAnimTimer | `0x0`–`0x8` | 8 | 1 | decomp-only | decomp-only（类文本命中，无指令站点） | `imer *this) {   return this->m_bDone == 0; }  CCBAIWindow *__thiscall PalScriptA` | yes |
| 158 | PalScriptBlendTimer | `0x0`–`0x8` | 8 | 1 | decomp-only | decomp-only（类文本命中，无指令站点） | `iptBlendTimer(this);   if ( (a2 & 1) != 0 )     operator delete(this);   return ` | yes |
| 159 | PalScriptFadeInTimer | `0x0`–`0x8` | 8 | 1 | decomp-only | decomp-only（类文本命中，无指令站点） | `imer *this) {   return this->m_bDone == 0; } ` | yes |
| 160 | PalScriptMgr | `0x90`–`0x98` | 8 | 2 | int | PalScriptMgr::ExecuteFrame(float)@0x0042f460 | `0x42f75a mov    DWORD PTR [esi+0x94],ecx` | no |
| 161 | PalScriptMgr | `0x174`–`0x17c` | 8 | 2 | subobject/address | PalScriptMgr::UpdateScriptRoles(double,int,int)@0x0042b5b0 | `0x42b8a5 lea    ecx,[edi+0x178]` | no |
| 162 | PalScriptMgr | `0x180`–`0x188` | 8 | 2 | int | PalScriptMgr::UpdateScriptRoles(double,int,int)@0x0042b5b0 | `0x42b8bc mov    DWORD PTR [edi+0x184],edx` | no |
| 163 | PalScriptMgr | `0x50c`–`0x514` | 8 | 6 | int | PalScriptMgr::ExecuteFrame(float)@0x0042f460 | `0x42f5da mov    DWORD PTR [esi+0x510],eax` | no |
| 164 | PalScriptProgressTimer | `0x0`–`0x8` | 8 | 1 | decomp-only | decomp-only（类文本命中，无指令站点） | `  this->m_fElapsed = v1;   if ( v1 >= 5.0 )   {     this->m_bDone = 1;     this-` | yes |
| 165 | PalScriptWaitTimer | `0x0`–`0x8` | 8 | 1 | decomp-only | decomp-only（类文本命中，无指令站点） | `  this->m_fElapsed = v1;   if ( v1 >= 5.0 )   {     this->m_bDone = 1;     this-` | yes |
| 166 | RoleSystem | `0x118`–`0x120` | 8 | 1 | decomp-only | decomp-only（类文本命中，无指令站点） | `);     v10 = (gbGeomNode *)operator new(0x118u);     v11 = v10;     v15 = 0;    ` | yes |
| 167 | RoleSystem | `0x124`–`0x12c` | 8 | 1 | decomp-only | decomp-only（类文本命中，无指令站点） | `*)&this->dword_17AA450 + 546) * 0.017453292;   this->m_nMoveSubMode = 8;   this-` | yes |
| 168 | ScriptVM | `0x18`–`0x20` | 8 | 10 | int | ScriptVM::GetObjectByID(int)@0x004366c0 | `0x4366dc mov    eax,DWORD PTR [ecx+0x18]` | no |
| 169 | ScriptVM | `0xf8`–`0x100` | 8 | 42 | int | ScriptVM::ExecuteBlock(void)@0x00424c20 | `0x424f3d mov    eax,DWORD PTR [esi+0xf8]` | no |
| 170 | TaskBookUI | `0x100`–`0x108` | 8 | 8 | int | TaskBookUI::CreateEntry(int,int,int,int)@0x00454ca0 | `0x454f47 fsub   DWORD PTR [edi+0x104]` | no |
| 171 | TaskBookUI | `0x380`–`0x388` | 8 | 6 | subobject/address | TaskBookUI::ScrollUp(char)@0x00455a20 | `0x455ac0 lea    esi,[edi+0x380]` | no |
| 172 | TextureLib | `0x4`–`0xc` | 8 | 2 | subobject/address | TextureLib::CreateFromMemory(uint,int,char)@0x004a6ca0 | `0x4a6edc lea    ecx,[edi+0x4]` | no |
| 173 | TextureLib | `0x28`–`0x30` | 8 | 1 | decomp-only | decomp-only（类文本命中，无指令站点） | `   int m_nDataOffset; // [esp+14h] [ebp-40h]   int v32; // [esp+14h] [ebp-40h]  ` | yes |
| 174 | UIBigMap | `0x200`–`0x208` | 8 | 1 | decomp-only | decomp-only（类文本命中，无指令站点） | `.height;       top = g_DrvInfo.height - 512;       UIWnd::SetRect((UIBigMap *)&t` | yes |
| 175 | UITitle | `0x44`–`0x4c` | 8 | 1 | decomp-only | decomp-only（类文本命中，无指令站点） | `s->m_rcWidgetRect.right = m_nTodo_06C + 68;   this->m_rcWidgetRect.bottom = m_nT` | yes |
| 176 | UITitle_JDHY | `0x160`–`0x168` | 8 | 430 | int | UITitle_JDHY::LayoutCalcRects(void)@0x0045e9f0 | `0x45e9f9 mov    DWORD PTR [esi+0x164],ebx` | no |
| 177 | UITitle_XJTM | `0x238`–`0x240` | 8 | 1 | decomp-only | decomp-only（类文本命中，无指令站点） | ` = -30;     v6[213569] = -51;     v6[213568] = 58;     v6[213571] = -1;     UISc` | yes |
| 178 | SwordUI | `0x5554`–`0x5559` | 5 | 24 | int | SwordUI::SwordUI(void)@0x004a6f10 | `0x4a6fdf mov    DWORD PTR [esi+0x5554],ebx` | no |
| 179 | Actor | `0x104`–`0x108` | 4 | 1 | decomp-only | decomp-only（类文本命中，无指令站点） | `atMsg[1] = 0;   memset(this->m_name, 0, 0x104u);   memset(this->m_szTexture, 0, ` | yes |
| 180 | Actor | `0x10c`–`0x110` | 4 | 1 | decomp-only | decomp-only（类文本命中，无指令站点） | `*, _DWORD, int))(*(_DWORD *)(nPanelId + 2680) + 28))(     nPanelId + 2680,     (` | yes |
| 181 | Actor | `0x114`–`0x118` | 4 | 2 | int | _todo_004C5B50@0x004c5b50 | `0x4c5b50 mov    edx,DWORD PTR [ecx+0x114]` | no |
| 182 | Actor | `0x1a0`–`0x1a4` | 4 | 1 | decomp-only | decomp-only（类文本命中，无指令站点） | `(_DWORD *)&this->m_bDirFlag + 6) = 1145241600;   *((_DWORD *)&this->m_bDirFlag +` | yes |
| 183 | Actor | `0x1a8`–`0x1ac` | 4 | 1 | decomp-only | decomp-only（类文本命中，无指令站点） | `7 + 86;   v28 = *(_DWORD *)(nPanelId + 1424);   v119 = v26 - 1;   v29 = (*(int (` | yes |
| 184 | Actor | `0x1ec`–`0x1f0` | 4 | 1 | decomp-only | decomp-only（类文本命中，无指令站点） | ` 5484) = v54;   *(_DWORD *)(nPanelId + 5492) = v54 + 26;   v56 = *(_DWORD *)(nPa` | yes |
| 185 | CCBRoleState | `0x98`–`0x9c` | 4 | 3 | int | CCBRoleState::HandleItemMenu(int)@0x004dcd00 | `0x4dcf3a mov    esi,DWORD PTR [esi+ebp*1+0x98]` | no |
| 186 | CCBRoleState | `0x11c`–`0x120` | 4 | 1 | decomp-only | decomp-only（类文本命中，无指令站点） | `      {         v15 = *((_DWORD *)v12 + 284);         if ( v15 != 3 && v15 != 2 ` | yes |
| 187 | Config | `0x0`–`0x4` | 4 | 2 | byte/bool | Config::ReadSectionAsInt(void)@0x0042fde0 | `0x42fe22 mov    bl,BYTE PTR [esi+0x1]` | no |
| 188 | JusticeBookUI | `0x1910`–`0x1914` | 4 | 2 | subobject/address | JusticeBookUI::Update(int,int)@0x00528f50 | `0x529046 lea    eax,[esi+0x1910]` | no |
| 189 | NPC | `0x0`–`0x4` | 4 | 1 | decomp-only | decomp-only（类文本命中，无指令站点） | `t indexa; // [esp+14h] [ebp+4h]    v2 = 0;   v3 = &g_RoleSlotBuf.m_partyActor.m_` | yes |
| 190 | NPC | `0x34`–`0x38` | 4 | 1 | decomp-only | decomp-only（类文本命中，无指令站点） | ` &g_RoleSlotBuf.m_partyActor.m_fDirX + 352 * index;   memset(&g_RoleSlotBuf.m_pa` | yes |
| 191 | NPC | `0x40`–`0x44` | 4 | 1 | decomp-only | decomp-only（类文本命中，无指令站点） | ` v8 = v6;     v9 = (int)((unsigned __int64)(715827883LL * (m_nBufEnd - (int)v6))` | yes |
| 192 | PAL3 | `0x6cc`–`0x6d0` | 4 | 1 | decomp-only | decomp-only（类文本命中，无指令站点） | `                   v18) )       dword_C11740 = atoi(Buffer);     else       dwor` | yes |
| 193 | PalScript | `0xac`–`0xb0` | 4 | 6 | byte/bool | PalScript::Op_RoleEmote(void)@0x004377f0 | `0x43783a mov    BYTE PTR [esi+0xad],cl` | no |
| 194 | PalScriptMgr | `0x190`–`0x194` | 4 | 2 | int | PalScriptMgr::UpdateScriptRoles(double,int,int)@0x0042b5b0 | `0x42b8de mov    DWORD PTR [edi+0x190],eax` | no |
| 195 | PalScriptMgr | `0x368`–`0x36c` | 4 | 42 | int | PalScriptMgr::CmdRoleMoveDirect(uchar)@0x0042e6c0 | `0x42e6d1 mov    eax,DWORD PTR [esi+0x368]` | no |
| 196 | ParticleEffect | `0x58950`–`0x58954` | 4 | 4 | int | ParticleEffect::SetTimeParam(int)@0x004bd7c0 | `0x4bd7cb fdiv   DWORD PTR [esi+0x58950]` | no |
| 197 | RenderTarget | `0x60`–`0x64` | 4 | 36 | int | RenderTarget::ValidateDevice(int,int)@0x0048ef80 | `0x48f042 mov    DWORD PTR [esi+0x60],0x0` | no |
| 198 | RenderTarget | `0xb4`–`0xb8` | 4 | 1 | decomp-only | decomp-only（类文本命中，无指令站点） | `p+178h] [ebp-174h]   float v66; // [esp+180h] [ebp-16Ch]   float v67; // [esp+18` | yes |
| 199 | RenderTarget | `0xc0`–`0xc4` | 4 | 1 | decomp-only | decomp-only（类文本命中，无指令站点） | `is + 12 * v38;         v40 = (int)&v39[1192 * ((int)this[4].m_ScreenPlane + 8 * ` | yes |
| 200 | RoleShadow | `0x0`–`0x4` | 4 | 2 | subobject/address | RoleShadow::InitFromTemplate(int)@0x00453fa0 | `0x4542ba lea    eax,[ecx+0x1]` | no |
| 201 | RoleSystem | `0x144`–`0x148` | 4 | 1 | decomp-only | decomp-only（类文本命中，无指令站点） | `>m_nAnimCopy2 = v17[321];           v17[324] = this->m_fontcolor.Color;         ` | yes |
| 202 | Scene | `0x0`–`0x4` | 4 | 1 | decomp-only | decomp-only（类文本命中，无指令站点） | `[esp+Ch] [ebp-B8h]   float v8; // [esp+30h] [ebp-94h] BYREF   int v9; // [esp+34` | yes |
| 203 | SceneObj | `0x48`–`0x4c` | 4 | 8 | int | sub_00452FD0@0x00452fd0 | `0x452fe6 mov    DWORD PTR [esi+0x48],eax` | no |
| 204 | ScreenEffectMgr | `0x90`–`0x94` | 4 | 2 | int | ScreenEffectMgr::ScreenEffectMgr(void)@0x004bdfb0 | `0x4be032 mov    DWORD PTR [esi+0x90],edi` | no |
| 205 | ScriptSystem | `0x10`–`0x14` | 4 | 1 | decomp-only | decomp-only（类文本命中，无指令站点） | `            COERCE_DOUBLE(LODWORD(dt) | 0x100000000LL),               v3,       ` | yes |
| 206 | ScriptVM | `0x0`–`0x4` | 4 | 1 | decomp-only | decomp-only（类文本命中，无指令站点） | `// eax   gbVec3D *v29; // ecx   float v30; // edx   char v32; // dl   int v36; /` | yes |
| 207 | UICamera | `0x9c`–`0xa0` | 4 | 1 | decomp-only | decomp-only（类文本命中，无指令站点） | `v14 = 3.4028235e38;   v2 = 0;   v3 = 493156 * (dword_D8BBEC == 1) + 12722152;   ` | yes |
| 208 | UICoverFrm | `0x5d4`–`0x5d8` | 4 | 2 | float | UICoverFrm::Update(int,int)@0x0052c480 | `0x52c5e4 fstp   DWORD PTR [esi+0x5d4]` | no |
| 209 | UIScenePanel | `0x362c`–`0x3630` | 4 | 2 | int | UIScenePanel::UIScenePanel(void)@0x0044ba60 | `0x44bcbf mov    DWORD PTR [esi+0x362c],ebx` | no |
| 210 | UIScenePanel | `0x3648`–`0x364c` | 4 | 4 | byte/bool | UIScenePanel::CreateSettingsUI(void)@0x0044c120 | `0x44c761 mov    BYTE PTR [esi+0x3648],bl` | no |
| 211 | exception | `0x0`–`0x4` | 4 | 1 | decomp-only | decomp-only（类文本命中，无指令站点） | `(exception *this) {   *(_DWORD *)this = 0xFFFF;   this->_m_what = 0;   this->_m_` | yes |
| 212 | gbLightObj | `0x4`–`0x8` | 4 | 1 | decomp-only | decomp-only（类文本命中，无指令站点） | `int i; // eax   float v3; // edi   int v4; // eax   float attenuation1; // eax  ` | yes |
| 213 | Actor | `0x14a`–`0x14c` | 2 | 4 | byte/bool | Actor::BuildCollisionMesh(int *)@0x00538fa0 | `0x53922a mov    dl,BYTE PTR [esi+0x14b]` | no |
| 214 | Actor | `0x14e`–`0x150` | 2 | 1 | decomp-only | decomp-only（类文本命中，无指令站点） | `);   v5 = this->m_fBlendWeight * 0.33333334;   *(&this->m_bDirFlag + 21) = 0;   ` | yes |
| 215 | CUtil | `0x2`–`0x4` | 2 | 1 | decomp-only | decomp-only（类文本命中，无指令站点） | `: thunk void __thiscall CUtil::CUtil_005230f0(CUtil *this) {   CUtil::Create(thi` | yes |
| 216 | CameraCtrl | `0x26e`–`0x270` | 2 | 2 | int | CameraCtrl::ProcessCameraTask(int,int)@0x0048c9a0 | `0x48cabc cmp    WORD PTR [edi+0x26e],0x0` | no |
| 217 | PalScriptMgr | `0x6e`–`0x70` | 2 | 4 | byte/bool | PalScriptMgr::UpdateScriptRoles(double,int,int)@0x0042b5b0 | `0x42b7e5 mov    BYTE PTR [edi+0x6e],dl` | no |
| 218 | PalScriptMgr | `0x218`–`0x21a` | 2 | 4 | float | PalScriptMgr::BuildCmdTransform(gbMatrix4 *)@0x00429db0 | `0x429e1c fsub   DWORD PTR [ecx+0x218]` | no |

### 2.3 B 类清单（669 处，按字节降序）
| # | 类 | 洞偏移 | 长度 | 全库 decomp 文本命中 | 为何判无访问 |
|---|---|---|---|---|---|
| 1 | CG_UI | `0x55d4`–`0x9948` | 17268 | 0 | 类方法 disasm 无 `[ecx/esi/edi+0x55d4]`，类 decomp 无 `0x55d4`/十进制文本 |
| 2 | PropUI | `0x111c`–`0x3648` | 9516 | 0 | 类方法 disasm 无 `[ecx/esi/edi+0x111c]`，类 decomp 无 `0x111c`/十进制文本 |
| 3 | UITitle_QCYM | `0x3128`–`0x450c` | 5092 | 0 | 类方法 disasm 无 `[ecx/esi/edi+0x3128]`，类 decomp 无 `0x3128`/十进制文本 |
| 4 | PathObj | `0x1020`–`0x1c08` | 3048 | 1 | 类方法 disasm 无 `[ecx/esi/edi+0x1020]`，类 decomp 无 `0x1020`/十进制文本 |
| 5 | PropUI | `0x8a4`–`0x1118` | 2164 | 2 | 类方法 disasm 无 `[ecx/esi/edi+0x8a4]`，类 decomp 无 `0x8a4`/十进制文本 |
| 6 | gbEffectMgr | `0x11c`–`0x81c` | 1792 | 12 | 类方法 disasm 无 `[ecx/esi/edi+0x11c]`，类 decomp 无 `0x11c`/十进制文本 |
| 7 | UITitle_BBTY | `0xe38`–`0x1484` | 1612 | 0 | 类方法 disasm 无 `[ecx/esi/edi+0xe38]`，类 decomp 无 `0xe38`/十进制文本 |
| 8 | PropUI | `0x36a8`–`0x3c90` | 1512 | 0 | 类方法 disasm 无 `[ecx/esi/edi+0x36a8]`，类 decomp 无 `0x36a8`/十进制文本 |
| 9 | Logger | `0x12fc`–`0x18d8` | 1500 | 0 | 类方法 disasm 无 `[ecx/esi/edi+0x12fc]`，类 decomp 无 `0x12fc`/十进制文本 |
| 10 | JusticeBookUI | `0x2c78`–`0x31c8` | 1360 | 0 | 类方法 disasm 无 `[ecx/esi/edi+0x2c78]`，类 decomp 无 `0x2c78`/十进制文本 |
| 11 | CameraCtrl | `0x800`–`0xd08` | 1288 | 13 | 类方法 disasm 无 `[ecx/esi/edi+0x800]`，类 decomp 无 `0x800`/十进制文本 |
| 12 | PalScriptMgr | `0x1630`–`0x1b14` | 1252 | 0 | 类方法 disasm 无 `[ecx/esi/edi+0x1630]`，类 decomp 无 `0x1630`/十进制文本 |
| 13 | MagicUI | `0x336b4`–`0x33b74` | 1216 | 0 | 类方法 disasm 无 `[ecx/esi/edi+0x336b4]`，类 decomp 无 `0x336b4`/十进制文本 |
| 14 | MagicUI | `0x340c4`–`0x34584` | 1216 | 0 | 类方法 disasm 无 `[ecx/esi/edi+0x340c4]`，类 decomp 无 `0x340c4`/十进制文本 |
| 15 | MagicUI | `0x34ad4`–`0x34f94` | 1216 | 0 | 类方法 disasm 无 `[ecx/esi/edi+0x34ad4]`，类 decomp 无 `0x34ad4`/十进制文本 |
| 16 | MagicUI | `0x354e4`–`0x359a4` | 1216 | 0 | 类方法 disasm 无 `[ecx/esi/edi+0x354e4]`，类 decomp 无 `0x354e4`/十进制文本 |
| 17 | MainEquipUI | `0x316f8`–`0x31bb8` | 1216 | 0 | 类方法 disasm 无 `[ecx/esi/edi+0x316f8]`，类 decomp 无 `0x316f8`/十进制文本 |
| 18 | PAL3 | `0x898`–`0xca0` | 1032 | 2 | 类方法 disasm 无 `[ecx/esi/edi+0x898]`，类 decomp 无 `0x898`/十进制文本 |
| 19 | MagicUI | `0x1be4c`–`0x1c1cc` | 896 | 0 | 类方法 disasm 无 `[ecx/esi/edi+0x1be4c]`，类 decomp 无 `0x1be4c`/十进制文本 |
| 20 | MagicUI | `0x2c14c`–`0x2c4cc` | 896 | 0 | 类方法 disasm 无 `[ecx/esi/edi+0x2c14c]`，类 decomp 无 `0x2c14c`/十进制文本 |
| 21 | MainEquipUI | `0x11a4c`–`0x11dcc` | 896 | 0 | 类方法 disasm 无 `[ecx/esi/edi+0x11a4c]`，类 decomp 无 `0x11a4c`/十进制文本 |
| 22 | MainEquipUI | `0x21d4c`–`0x220cc` | 896 | 0 | 类方法 disasm 无 `[ecx/esi/edi+0x21d4c]`，类 decomp 无 `0x21d4c`/十进制文本 |
| 23 | TaskBookUI | `0x114d4`–`0x11854` | 896 | 0 | 类方法 disasm 无 `[ecx/esi/edi+0x114d4]`，类 decomp 无 `0x114d4`/十进制文本 |
| 24 | TaskBookUI | `0x217d4`–`0x21b54` | 896 | 0 | 类方法 disasm 无 `[ecx/esi/edi+0x217d4]`，类 decomp 无 `0x217d4`/十进制文本 |
| 25 | PropUI | `0x3c94`–`0x4008` | 884 | 0 | 类方法 disasm 无 `[ecx/esi/edi+0x3c94]`，类 decomp 无 `0x3c94`/十进制文本 |
| 26 | PalScriptMgr | `0x1d9c`–`0x2108` | 876 | 0 | 类方法 disasm 无 `[ecx/esi/edi+0x1d9c]`，类 decomp 无 `0x1d9c`/十进制文本 |
| 27 | MagicUI | `0x329e4`–`0x32d04` | 800 | 0 | 类方法 disasm 无 `[ecx/esi/edi+0x329e4]`，类 decomp 无 `0x329e4`/十进制文本 |
| 28 | PalScriptMgr | `0x2204`–`0x250c` | 776 | 0 | 类方法 disasm 无 `[ecx/esi/edi+0x2204]`，类 decomp 无 `0x2204`/十进制文本 |
| 29 | tagCombatTimerState | `0x74`–`0x364` | 752 | 59 | 类方法 disasm 无 `[ecx/esi/edi+0x74]`，类 decomp 无 `0x74`/十进制文本 |
| 30 | PropUI | `0x400c`–`0x42d0` | 708 | 0 | 类方法 disasm 无 `[ecx/esi/edi+0x400c]`，类 decomp 无 `0x400c`/十进制文本 |
| 31 | PropUI | `0x5a4`–`0x864` | 704 | 0 | 类方法 disasm 无 `[ecx/esi/edi+0x5a4]`，类 decomp 无 `0x5a4`/十进制文本 |
| 32 | CScreenMode | `0x634`–`0x8d4` | 672 | 0 | 类方法 disasm 无 `[ecx/esi/edi+0x634]`，类 decomp 无 `0x634`/十进制文本 |
| 33 | PAL3 | `0xcd4`–`0xf6c` | 664 | 4 | 类方法 disasm 无 `[ecx/esi/edi+0xcd4]`，类 decomp 无 `0xcd4`/十进制文本 |
| 34 | tagEffSParticleSys | `0x94`–`0x320` | 652 | 103 | 类方法 disasm 无 `[ecx/esi/edi+0x94]`，类 decomp 无 `0x94`/十进制文本 |
| 35 | _Item_List_Info | `0x1448`–`0x1698` | 592 | 0 | 类方法 disasm 无 `[ecx/esi/edi+0x1448]`，类 decomp 无 `0x1448`/十进制文本 |
| 36 | ScriptSystemData | `0x980`–`0xbac` | 556 | 1 | 类方法 disasm 无 `[ecx/esi/edi+0x980]`，类 decomp 无 `0x980`/十进制文本 |
| 37 | CCBRoleState | `0x1bf0`–`0x1dfc` | 524 | 0 | 类方法 disasm 无 `[ecx/esi/edi+0x1bf0]`，类 decomp 无 `0x1bf0`/十进制文本 |
| 38 | PalScriptMgr | `0xfc4`–`0x11cc` | 520 | 0 | 类方法 disasm 无 `[ecx/esi/edi+0xfc4]`，类 decomp 无 `0xfc4`/十进制文本 |
| 39 | CONTEXT | `0xcc`–`0x2cc` | 512 | 35 | 类方法 disasm 无 `[ecx/esi/edi+0xcc]`，类 decomp 无 `0xcc`/十进制文本 |
| 40 | PropUI | `0x42d4`–`0x44b8` | 484 | 0 | 类方法 disasm 无 `[ecx/esi/edi+0x42d4]`，类 decomp 无 `0x42d4`/十进制文本 |
| 41 | ScriptSystemData | `0x6c8`–`0x8a8` | 480 | 1 | 类方法 disasm 无 `[ecx/esi/edi+0x6c8]`，类 decomp 无 `0x6c8`/十进制文本 |
| 42 | PalScriptMgr | `0x11d4`–`0x13b0` | 476 | 0 | 类方法 disasm 无 `[ecx/esi/edi+0x11d4]`，类 decomp 无 `0x11d4`/十进制文本 |
| 43 | ProtectPanel | `0x2dc`–`0x4b8` | 476 | 1 | 类方法 disasm 无 `[ecx/esi/edi+0x2dc]`，类 decomp 无 `0x2dc`/十进制文本 |
| 44 | PalScriptMgr | `0x974`–`0xb40` | 460 | 0 | 类方法 disasm 无 `[ecx/esi/edi+0x974]`，类 decomp 无 `0x974`/十进制文本 |
| 45 | PalScriptSlotStateOverlay | `0x0`–`0x1c8` | 456 | 2664 | 类方法 disasm 无 `[ecx/esi/edi+0x0]`，类 decomp 无 `0x0`/十进制文本 |
| 46 | tagFormationSceneState | `0x0`–`0x1c8` | 456 | 2664 | 类方法 disasm 无 `[ecx/esi/edi+0x0]`，类 decomp 无 `0x0`/十进制文本 |
| 47 | PalScriptMgr | `0x5e4`–`0x778` | 404 | 5 | 类方法 disasm 无 `[ecx/esi/edi+0x5e4]`，类 decomp 无 `0x5e4`/十进制文本 |
| 48 | PAL3 | `0x6dc`–`0x864` | 392 | 3 | 类方法 disasm 无 `[ecx/esi/edi+0x6dc]`，类 decomp 无 `0x6dc`/十进制文本 |
| 49 | PalScriptMgr | `0xcf0`–`0xe74` | 388 | 0 | 类方法 disasm 无 `[ecx/esi/edi+0xcf0]`，类 decomp 无 `0xcf0`/十进制文本 |
| 50 | PalScriptMgr | `0x1c14`–`0x1d98` | 388 | 0 | 类方法 disasm 无 `[ecx/esi/edi+0x1c14]`，类 decomp 无 `0x1c14`/十进制文本 |
| 51 | CUtil | `0x548`–`0x6c8` | 384 | 2 | 类方法 disasm 无 `[ecx/esi/edi+0x548]`，类 decomp 无 `0x548`/十进制文本 |
| 52 | PalScriptMgr | `0x7d8`–`0x940` | 360 | 0 | 类方法 disasm 无 `[ecx/esi/edi+0x7d8]`，类 decomp 无 `0x7d8`/十进制文本 |
| 53 | tagFightScriptData | `0x0`–`0x164` | 356 | 2664 | 类方法 disasm 无 `[ecx/esi/edi+0x0]`，类 decomp 无 `0x0`/十进制文本 |
| 54 | MUIDialog | `0x288`–`0x3d0` | 328 | 17 | 类方法 disasm 无 `[ecx/esi/edi+0x288]`，类 decomp 无 `0x288`/十进制文本 |
| 55 | MagicUI | `0x41294`–`0x413d4` | 320 | 0 | 类方法 disasm 无 `[ecx/esi/edi+0x41294]`，类 decomp 无 `0x41294`/十进制文本 |
| 56 | MUIDialog | `0x3d4`–`0x508` | 308 | 1 | 类方法 disasm 无 `[ecx/esi/edi+0x3d4]`，类 decomp 无 `0x3d4`/十进制文本 |
| 57 | tagSkillCountBlock | `0x0`–`0x122` | 290 | 2664 | 类方法 disasm 无 `[ecx/esi/edi+0x0]`，类 decomp 无 `0x0`/十进制文本 |
| 58 | PropUI | `0x324`–`0x43c` | 280 | 1 | 类方法 disasm 无 `[ecx/esi/edi+0x324]`，类 decomp 无 `0x324`/十进制文本 |
| 59 | CScreenMode | `0x3c8`–`0x4dc` | 276 | 4 | 类方法 disasm 无 `[ecx/esi/edi+0x3c8]`，类 decomp 无 `0x3c8`/十进制文本 |
| 60 | PalScript | `0x76c`–`0x880` | 276 | 0 | 类方法 disasm 无 `[ecx/esi/edi+0x76c]`，类 decomp 无 `0x76c`/十进制文本 |
| 61 | ConfigFile | `0x4`–`0x104` | 256 | 1263 | 类方法 disasm 无 `[ecx/esi/edi+0x4]`，类 decomp 无 `0x4`/十进制文本 |
| 62 | gbRain | `0x58`–`0x158` | 256 | 114 | 类方法 disasm 无 `[ecx/esi/edi+0x58]`，类 decomp 无 `0x58`/十进制文本 |
| 63 | CScreenMode | `0x147c`–`0x1578` | 252 | 0 | 类方法 disasm 无 `[ecx/esi/edi+0x147c]`，类 decomp 无 `0x147c`/十进制文本 |
| 64 | ScriptSystemData | `0xc3c`–`0xd38` | 252 | 0 | 类方法 disasm 无 `[ecx/esi/edi+0xc3c]`，类 decomp 无 `0xc3c`/十进制文本 |
| 65 | st_Manager | `0x2`–`0xf4` | 242 | 1446 | 类方法 disasm 无 `[ecx/esi/edi+0x2]`，类 decomp 无 `0x2`/十进制文本 |
| 66 | TaskBookUI | `0x23048`–`0x23138` | 240 | 0 | 类方法 disasm 无 `[ecx/esi/edi+0x23048]`，类 decomp 无 `0x23048`/十进制文本 |
| 67 | CCBRoleState | `0x4990`–`0x4a70` | 224 | 0 | 类方法 disasm 无 `[ecx/esi/edi+0x4990]`，类 decomp 无 `0x4990`/十进制文本 |
| 68 | Comp_DonateUI | `0xb628`–`0xb6f8` | 208 | 0 | 类方法 disasm 无 `[ecx/esi/edi+0xb628]`，类 decomp 无 `0xb628`/十进制文本 |
| 69 | PalScriptMgr | `0x1498`–`0x1568` | 208 | 0 | 类方法 disasm 无 `[ecx/esi/edi+0x1498]`，类 decomp 无 `0x1498`/十进制文本 |
| 70 | PropUI | `0x494`–`0x564` | 208 | 3 | 类方法 disasm 无 `[ecx/esi/edi+0x494]`，类 decomp 无 `0x494`/十进制文本 |
| 71 | PlayerAtts | `0x0`–`0xc0` | 192 | 2664 | 类方法 disasm 无 `[ecx/esi/edi+0x0]`，类 decomp 无 `0x0`/十进制文本 |
| 72 | PalScriptMgr | `0x13b4`–`0x146c` | 184 | 1 | 类方法 disasm 无 `[ecx/esi/edi+0x13b4]`，类 decomp 无 `0x13b4`/十进制文本 |
| 73 | UICamera | `0x114`–`0x1cc` | 184 | 36 | 类方法 disasm 无 `[ecx/esi/edi+0x114]`，类 decomp 无 `0x114`/十进制文本 |
| 74 | CScreenMode | `0xe6c`–`0xf1c` | 176 | 0 | 类方法 disasm 无 `[ecx/esi/edi+0xe6c]`，类 decomp 无 `0xe6c`/十进制文本 |
| 75 | ScriptSystem | `0x110`–`0x1c0` | 176 | 47 | 类方法 disasm 无 `[ecx/esi/edi+0x110]`，类 decomp 无 `0x110`/十进制文本 |
| 76 | ScriptSystem | `0x440`–`0x4f0` | 176 | 12 | 类方法 disasm 无 `[ecx/esi/edi+0x440]`，类 decomp 无 `0x440`/十进制文本 |
| 77 | ScriptSystem | `0x390`–`0x43c` | 172 | 56 | 类方法 disasm 无 `[ecx/esi/edi+0x390]`，类 decomp 无 `0x390`/十进制文本 |
| 78 | PalScriptMgr | `0x1b68`–`0x1c10` | 168 | 2 | 类方法 disasm 无 `[ecx/esi/edi+0x1b68]`，类 decomp 无 `0x1b68`/十进制文本 |
| 79 | CG_UI | `0x2190`–`0x222c` | 156 | 0 | 类方法 disasm 无 `[ecx/esi/edi+0x2190]`，类 decomp 无 `0x2190`/十进制文本 |
| 80 | NPC | `0x17c`–`0x218` | 156 | 22 | 类方法 disasm 无 `[ecx/esi/edi+0x17c]`，类 decomp 无 `0x17c`/十进制文本 |
| 81 | PalScriptMgr | `0x280`–`0x318` | 152 | 5 | 类方法 disasm 无 `[ecx/esi/edi+0x280]`，类 decomp 无 `0x280`/十进制文本 |
| 82 | PalScriptMgr | `0x156c`–`0x1600` | 148 | 1 | 类方法 disasm 无 `[ecx/esi/edi+0x156c]`，类 decomp 无 `0x156c`/十进制文本 |
| 83 | PalScriptDialogOverlay | `0x0`–`0x8c` | 140 | 2664 | 类方法 disasm 无 `[ecx/esi/edi+0x0]`，类 decomp 无 `0x0`/十进制文本 |
| 84 | PalScriptMgr | `0xb7c`–`0xc08` | 140 | 0 | 类方法 disasm 无 `[ecx/esi/edi+0xb7c]`，类 decomp 无 `0xb7c`/十进制文本 |
| 85 | ScriptSystemData | `0xe68`–`0xef4` | 140 | 0 | 类方法 disasm 无 `[ecx/esi/edi+0xe68]`，类 decomp 无 `0xe68`/十进制文本 |
| 86 | tagRoleActionState | `0x2e0`–`0x36c` | 140 | 12 | 类方法 disasm 无 `[ecx/esi/edi+0x2e0]`，类 decomp 无 `0x2e0`/十进制文本 |
| 87 | tagScriptPtrQuad | `0x0`–`0x8c` | 140 | 2664 | 类方法 disasm 无 `[ecx/esi/edi+0x0]`，类 decomp 无 `0x0`/十进制文本 |
| 88 | UIItem | `0x60`–`0xe8` | 136 | 124 | 类方法 disasm 无 `[ecx/esi/edi+0x60]`，类 decomp 无 `0x60`/十进制文本 |
| 89 | IMAGE_OPTIONAL_HEADER32 | `0x78`–`0xf8` | 128 | 79 | 类方法 disasm 无 `[ecx/esi/edi+0x78]`，类 decomp 无 `0x78`/十进制文本 |
| 90 | RoleStatePanel | `0x25af8`–`0x25b78` | 128 | 1 | 类方法 disasm 无 `[ecx/esi/edi+0x25af8]`，类 decomp 无 `0x25af8`/十进制文本 |
| 91 | UICamera | `0x1f8`–`0x274` | 124 | 6 | 类方法 disasm 无 `[ecx/esi/edi+0x1f8]`，类 decomp 无 `0x1f8`/十进制文本 |
| 92 | CONTEXT | `0x1c`–`0x8c` | 112 | 249 | 类方法 disasm 无 `[ecx/esi/edi+0x1c]`，类 decomp 无 `0x1c`/十进制文本 |
| 93 | MainEquipUI | `0x315a0`–`0x31610` | 112 | 0 | 类方法 disasm 无 `[ecx/esi/edi+0x315a0]`，类 decomp 无 `0x315a0`/十进制文本 |
| 94 | PropUI | `0x6214`–`0x6284` | 112 | 0 | 类方法 disasm 无 `[ecx/esi/edi+0x6214]`，类 decomp 无 `0x6214`/十进制文本 |
| 95 | ScriptSystemData | `0xdf4`–`0xe64` | 112 | 0 | 类方法 disasm 无 `[ecx/esi/edi+0xdf4]`，类 decomp 无 `0xdf4`/十进制文本 |
| 96 | CG_UI | `0x2dd0`–`0x2e30` | 96 | 0 | 类方法 disasm 无 `[ecx/esi/edi+0x2dd0]`，类 decomp 无 `0x2dd0`/十进制文本 |
| 97 | CG_UI | `0x3338`–`0x3398` | 96 | 0 | 类方法 disasm 无 `[ecx/esi/edi+0x3338]`，类 decomp 无 `0x3338`/十进制文本 |
| 98 | CG_UI | `0x38a0`–`0x3900` | 96 | 0 | 类方法 disasm 无 `[ecx/esi/edi+0x38a0]`，类 decomp 无 `0x38a0`/十进制文本 |
| 99 | CG_UI | `0x3e08`–`0x3e68` | 96 | 1 | 类方法 disasm 无 `[ecx/esi/edi+0x3e08]`，类 decomp 无 `0x3e08`/十进制文本 |
| 100 | CG_UI | `0x4370`–`0x43d0` | 96 | 0 | 类方法 disasm 无 `[ecx/esi/edi+0x4370]`，类 decomp 无 `0x4370`/十进制文本 |
| 101 | CG_UI | `0x48d8`–`0x4938` | 96 | 0 | 类方法 disasm 无 `[ecx/esi/edi+0x48d8]`，类 decomp 无 `0x48d8`/十进制文本 |
| 102 | CG_UI | `0x4e40`–`0x4ea0` | 96 | 0 | 类方法 disasm 无 `[ecx/esi/edi+0x4e40]`，类 decomp 无 `0x4e40`/十进制文本 |
| 103 | Comp_DonateUI | `0xa280`–`0xa2e0` | 96 | 0 | 类方法 disasm 无 `[ecx/esi/edi+0xa280]`，类 decomp 无 `0xa280`/十进制文本 |
| 104 | Comp_DonateUI | `0xa7e8`–`0xa848` | 96 | 0 | 类方法 disasm 无 `[ecx/esi/edi+0xa7e8]`，类 decomp 无 `0xa7e8`/十进制文本 |
| 105 | Comp_DonateUI | `0xad50`–`0xadb0` | 96 | 0 | 类方法 disasm 无 `[ecx/esi/edi+0xad50]`，类 decomp 无 `0xad50`/十进制文本 |
| 106 | Logger | `0x1298`–`0x12f8` | 96 | 0 | 类方法 disasm 无 `[ecx/esi/edi+0x1298]`，类 decomp 无 `0x1298`/十进制文本 |
| 107 | MagicUI | `0xbe6c`–`0xbecc` | 96 | 0 | 类方法 disasm 无 `[ecx/esi/edi+0xbe6c]`，类 decomp 无 `0xbe6c`/十进制文本 |
| 108 | MagicUI | `0x2ca58`–`0x2cab8` | 96 | 0 | 类方法 disasm 无 `[ecx/esi/edi+0x2ca58]`，类 decomp 无 `0x2ca58`/十进制文本 |
| 109 | MagicUI | `0x2cfc0`–`0x2d020` | 96 | 0 | 类方法 disasm 无 `[ecx/esi/edi+0x2cfc0]`，类 decomp 无 `0x2cfc0`/十进制文本 |
| 110 | MainEquipUI | `0x1a6c`–`0x1acc` | 96 | 0 | 类方法 disasm 无 `[ecx/esi/edi+0x1a6c]`，类 decomp 无 `0x1a6c`/十进制文本 |
| 111 | MainEquipUI | `0x2fab8`–`0x2fb18` | 96 | 0 | 类方法 disasm 无 `[ecx/esi/edi+0x2fab8]`，类 decomp 无 `0x2fab8`/十进制文本 |
| 112 | PalScriptMgr | `0x3c0`–`0x420` | 96 | 3 | 类方法 disasm 无 `[ecx/esi/edi+0x3c0]`，类 decomp 无 `0x3c0`/十进制文本 |
| 113 | PalScriptSlotStateOverlay | `0x1e4`–`0x244` | 96 | 10 | 类方法 disasm 无 `[ecx/esi/edi+0x1e4]`，类 decomp 无 `0x1e4`/十进制文本 |
| 114 | PropUI | `0x7120`–`0x7180` | 96 | 0 | 类方法 disasm 无 `[ecx/esi/edi+0x7120]`，类 decomp 无 `0x7120`/十进制文本 |
| 115 | TaskBookUI | `0x14f4`–`0x1554` | 96 | 0 | 类方法 disasm 无 `[ecx/esi/edi+0x14f4]`，类 decomp 无 `0x14f4`/十进制文本 |
| 116 | tagFormationSceneState | `0x1e4`–`0x244` | 96 | 10 | 类方法 disasm 无 `[ecx/esi/edi+0x1e4]`，类 decomp 无 `0x1e4`/十进制文本 |
| 117 | PalScript | `0x5b8`–`0x614` | 92 | 1 | 类方法 disasm 无 `[ecx/esi/edi+0x5b8]`，类 decomp 无 `0x5b8`/十进制文本 |
| 118 | PalScriptMgr | `0xc0c`–`0xc68` | 92 | 2 | 类方法 disasm 无 `[ecx/esi/edi+0xc0c]`，类 decomp 无 `0xc0c`/十进制文本 |
| 119 | tagRoleActionState | `0x1e4`–`0x240` | 92 | 10 | 类方法 disasm 无 `[ecx/esi/edi+0x1e4]`，类 decomp 无 `0x1e4`/十进制文本 |
| 120 | NPC | `0x88`–`0xe0` | 88 | 89 | 类方法 disasm 无 `[ecx/esi/edi+0x88]`，类 decomp 无 `0x88`/十进制文本 |
| 121 | PalScriptMgr | `0x424`–`0x47c` | 88 | 7 | 类方法 disasm 无 `[ecx/esi/edi+0x424]`，类 decomp 无 `0x424`/十进制文本 |
| 122 | PalScriptMgr | `0xc78`–`0xcd0` | 88 | 0 | 类方法 disasm 无 `[ecx/esi/edi+0xc78]`，类 decomp 无 `0xc78`/十进制文本 |
| 123 | Comp_DonateUI | `0x696c`–`0x69bc` | 80 | 0 | 类方法 disasm 无 `[ecx/esi/edi+0x696c]`，类 decomp 无 `0x696c`/十进制文本 |
| 124 | Comp_DonateUI | `0x74e8`–`0x7538` | 80 | 0 | 类方法 disasm 无 `[ecx/esi/edi+0x74e8]`，类 decomp 无 `0x74e8`/十进制文本 |
| 125 | FLOATING_SAVE_AREA | `0x1c`–`0x6c` | 80 | 249 | 类方法 disasm 无 `[ecx/esi/edi+0x1c]`，类 decomp 无 `0x1c`/十进制文本 |
| 126 | PalScriptMgr | `0x784`–`0x7d4` | 80 | 1 | 类方法 disasm 无 `[ecx/esi/edi+0x784]`，类 decomp 无 `0x784`/十进制文本 |
| 127 | PropUI | `0x3654`–`0x36a4` | 80 | 0 | 类方法 disasm 无 `[ecx/esi/edi+0x3654]`，类 decomp 无 `0x3654`/十进制文本 |
| 128 | PropUI | `0x55a0`–`0x55f0` | 80 | 0 | 类方法 disasm 无 `[ecx/esi/edi+0x55a0]`，类 decomp 无 `0x55a0`/十进制文本 |
| 129 | RoleStatePanel | `0x2ae00`–`0x2ae50` | 80 | 0 | 类方法 disasm 无 `[ecx/esi/edi+0x2ae00]`，类 decomp 无 `0x2ae00`/十进制文本 |
| 130 | UIGameFrm | `0x6e1c`–`0x6e6c` | 80 | 0 | 类方法 disasm 无 `[ecx/esi/edi+0x6e1c]`，类 decomp 无 `0x6e1c`/十进制文本 |
| 131 | tagRoleActionState | `0x28c`–`0x2dc` | 80 | 21 | 类方法 disasm 无 `[ecx/esi/edi+0x28c]`，类 decomp 无 `0x28c`/十进制文本 |
| 132 | PalScriptMgr | `0x1b18`–`0x1b64` | 76 | 0 | 类方法 disasm 无 `[ecx/esi/edi+0x1b18]`，类 decomp 无 `0x1b18`/十进制文本 |
| 133 | ScriptSystem | `0x570`–`0x5bc` | 76 | 2 | 类方法 disasm 无 `[ecx/esi/edi+0x570]`，类 decomp 无 `0x570`/十进制文本 |
| 134 | tagRoleSystemData | `0x68`–`0xb4` | 76 | 78 | 类方法 disasm 无 `[ecx/esi/edi+0x68]`，类 decomp 无 `0x68`/十进制文本 |
| 135 | UIHeadDialog | `0x0`–`0x48` | 72 | 2664 | 类方法 disasm 无 `[ecx/esi/edi+0x0]`，类 decomp 无 `0x0`/十进制文本 |
| 136 | tagCombatTimerState | `0xc`–`0x54` | 72 | 585 | 类方法 disasm 无 `[ecx/esi/edi+0xc]`，类 decomp 无 `0xc`/十进制文本 |
| 137 | tagRoleActionState | `0x198`–`0x1e0` | 72 | 15 | 类方法 disasm 无 `[ecx/esi/edi+0x198]`，类 decomp 无 `0x198`/十进制文本 |
| 138 | CCBAI | `0xd6c`–`0xdb0` | 68 | 1 | 类方法 disasm 无 `[ecx/esi/edi+0xd6c]`，类 decomp 无 `0xd6c`/十进制文本 |
| 139 | CCBAI | `0xe0c`–`0xe50` | 68 | 0 | 类方法 disasm 无 `[ecx/esi/edi+0xe0c]`，类 decomp 无 `0xe0c`/十进制文本 |
| 140 | CUtil | `0x11c`–`0x160` | 68 | 12 | 类方法 disasm 无 `[ecx/esi/edi+0x11c]`，类 decomp 无 `0x11c`/十进制文本 |
| 141 | CCBRoleState | `0x4d78`–`0x4db8` | 64 | 0 | 类方法 disasm 无 `[ecx/esi/edi+0x4d78]`，类 decomp 无 `0x4d78`/十进制文本 |
| 142 | NPC | `0xe4`–`0x124` | 64 | 25 | 类方法 disasm 无 `[ecx/esi/edi+0xe4]`，类 decomp 无 `0xe4`/十进制文本 |
| 143 | NPC | `0x270`–`0x2b0` | 64 | 18 | 类方法 disasm 无 `[ecx/esi/edi+0x270]`，类 decomp 无 `0x270`/十进制文本 |
| 144 | NPC | `0x308`–`0x348` | 64 | 13 | 类方法 disasm 无 `[ecx/esi/edi+0x308]`，类 decomp 无 `0x308`/十进制文本 |
| 145 | UIScenePanel | `0x2b70`–`0x2bb0` | 64 | 0 | 类方法 disasm 无 `[ecx/esi/edi+0x2b70]`，类 decomp 无 `0x2b70`/十进制文本 |
| 146 | UIScenePanel | `0x2c30`–`0x2c70` | 64 | 0 | 类方法 disasm 无 `[ecx/esi/edi+0x2c30]`，类 decomp 无 `0x2c30`/十进制文本 |
| 147 | tagRoleActionState | `0x244`–`0x284` | 64 | 15 | 类方法 disasm 无 `[ecx/esi/edi+0x244]`，类 decomp 无 `0x244`/十进制文本 |
| 148 | PropUI | `0x2e4`–`0x320` | 60 | 6 | 类方法 disasm 无 `[ecx/esi/edi+0x2e4]`，类 decomp 无 `0x2e4`/十进制文本 |
| 149 | ScreenEffectRingNode | `0x68`–`0xa4` | 60 | 78 | 类方法 disasm 无 `[ecx/esi/edi+0x68]`，类 decomp 无 `0x68`/十进制文本 |
| 150 | ScriptSystem | `0xd4`–`0x10c` | 56 | 27 | 类方法 disasm 无 `[ecx/esi/edi+0xd4]`，类 decomp 无 `0xd4`/十进制文本 |
| 151 | gbActorDef | `0x20`–`0x58` | 56 | 368 | 类方法 disasm 无 `[ecx/esi/edi+0x20]`，类 decomp 无 `0x20`/十进制文本 |
| 152 | tagRoleSystemData | `0x11c`–`0x154` | 56 | 12 | 类方法 disasm 无 `[ecx/esi/edi+0x11c]`，类 decomp 无 `0x11c`/十进制文本 |
| 153 | ArcSceneMonster | `0xb8`–`0xec` | 52 | 34 | 类方法 disasm 无 `[ecx/esi/edi+0xb8]`，类 decomp 无 `0xb8`/十进制文本 |
| 154 | CCBTaskSlot208 | `0x1c`–`0x50` | 52 | 249 | 类方法 disasm 无 `[ecx/esi/edi+0x1c]`，类 decomp 无 `0x1c`/十进制文本 |
| 155 | PalScriptMgr | `0xb44`–`0xb78` | 52 | 0 | 类方法 disasm 无 `[ecx/esi/edi+0xb44]`，类 decomp 无 `0xb44`/十进制文本 |
| 156 | PropUI | `0x1fc`–`0x22c` | 48 | 8 | 类方法 disasm 无 `[ecx/esi/edi+0x1fc]`，类 decomp 无 `0x1fc`/十进制文本 |
| 157 | TextureLib | `0x51`–`0x7f` | 46 | 16 | 类方法 disasm 无 `[ecx/esi/edi+0x51]`，类 decomp 无 `0x51`/十进制文本 |
| 158 | CCBTaskGroup | `0xa18`–`0xa44` | 44 | 1 | 类方法 disasm 无 `[ecx/esi/edi+0xa18]`，类 decomp 无 `0xa18`/十进制文本 |
| 159 | PalScript | `0x738`–`0x764` | 44 | 0 | 类方法 disasm 无 `[ecx/esi/edi+0x738]`，类 decomp 无 `0x738`/十进制文本 |
| 160 | PropUI | `0x2a4`–`0x2d0` | 44 | 10 | 类方法 disasm 无 `[ecx/esi/edi+0x2a4]`，类 decomp 无 `0x2a4`/十进制文本 |
| 161 | ScriptSystemData | `0xc0c`–`0xc38` | 44 | 2 | 类方法 disasm 无 `[ecx/esi/edi+0xc0c]`，类 decomp 无 `0xc0c`/十进制文本 |
| 162 | TextureLib | `0x104`–`0x130` | 44 | 90 | 类方法 disasm 无 `[ecx/esi/edi+0x104]`，类 decomp 无 `0x104`/十进制文本 |
| 163 | TextureLibDataBase | `0x218`–`0x244` | 44 | 17 | 类方法 disasm 无 `[ecx/esi/edi+0x218]`，类 decomp 无 `0x218`/十进制文本 |
| 164 | UICamera | `0xe4`–`0x110` | 44 | 25 | 类方法 disasm 无 `[ecx/esi/edi+0xe4]`，类 decomp 无 `0xe4`/十进制文本 |
| 165 | CG_UI | `0x2164`–`0x218c` | 40 | 0 | 类方法 disasm 无 `[ecx/esi/edi+0x2164]`，类 decomp 无 `0x2164`/十进制文本 |
| 166 | JusticeBookUI | `0xd24`–`0xd4c` | 40 | 1 | 类方法 disasm 无 `[ecx/esi/edi+0xd24]`，类 decomp 无 `0xd24`/十进制文本 |
| 167 | JusticeBookUI | `0x1044`–`0x106c` | 40 | 0 | 类方法 disasm 无 `[ecx/esi/edi+0x1044]`，类 decomp 无 `0x1044`/十进制文本 |
| 168 | PalScriptMgr | `0x1604`–`0x162c` | 40 | 0 | 类方法 disasm 无 `[ecx/esi/edi+0x1604]`，类 decomp 无 `0x1604`/十进制文本 |
| 169 | PropUI | `0x230`–`0x258` | 40 | 7 | 类方法 disasm 无 `[ecx/esi/edi+0x230]`，类 decomp 无 `0x230`/十进制文本 |
| 170 | PropUI | `0x4ff8`–`0x5020` | 40 | 0 | 类方法 disasm 无 `[ecx/esi/edi+0x4ff8]`，类 decomp 无 `0x4ff8`/十进制文本 |
| 171 | PropUI | `0x6954`–`0x697c` | 40 | 0 | 类方法 disasm 无 `[ecx/esi/edi+0x6954]`，类 decomp 无 `0x6954`/十进制文本 |
| 172 | ScriptSystem | `0x280`–`0x2a8` | 40 | 5 | 类方法 disasm 无 `[ecx/esi/edi+0x280]`，类 decomp 无 `0x280`/十进制文本 |
| 173 | ScriptSystemData | `0x8ac`–`0x8d4` | 40 | 0 | 类方法 disasm 无 `[ecx/esi/edi+0x8ac]`，类 decomp 无 `0x8ac`/十进制文本 |
| 174 | ScriptSystemData | `0x924`–`0x94c` | 40 | 1 | 类方法 disasm 无 `[ecx/esi/edi+0x924]`，类 decomp 无 `0x924`/十进制文本 |
| 175 | ScriptSystemData | `0xbdc`–`0xc04` | 40 | 1 | 类方法 disasm 无 `[ecx/esi/edi+0xbdc]`，类 decomp 无 `0xbdc`/十进制文本 |
| 176 | CCBTaskSlot208 | `0x94`–`0xb8` | 36 | 103 | 类方法 disasm 无 `[ecx/esi/edi+0x94]`，类 decomp 无 `0x94`/十进制文本 |
| 177 | PalScriptMgr | `0x94c`–`0x970` | 36 | 0 | 类方法 disasm 无 `[ecx/esi/edi+0x94c]`，类 decomp 无 `0x94c`/十进制文本 |
| 178 | RoleSystem | `0x668`–`0x68c` | 36 | 0 | 类方法 disasm 无 `[ecx/esi/edi+0x668]`，类 decomp 无 `0x668`/十进制文本 |
| 179 | RoleSystem | `0xfc0`–`0xfe4` | 36 | 0 | 类方法 disasm 无 `[ecx/esi/edi+0xfc0]`，类 decomp 无 `0xfc0`/十进制文本 |
| 180 | ScriptSystemData | `0x654`–`0x678` | 36 | 14 | 类方法 disasm 无 `[ecx/esi/edi+0x654]`，类 decomp 无 `0x654`/十进制文本 |
| 181 | ScriptSystemData | `0x954`–`0x978` | 36 | 1 | 类方法 disasm 无 `[ecx/esi/edi+0x954]`，类 decomp 无 `0x954`/十进制文本 |
| 182 | ScriptSystemData | `0xbb0`–`0xbd4` | 36 | 0 | 类方法 disasm 无 `[ecx/esi/edi+0xbb0]`，类 decomp 无 `0xbb0`/十进制文本 |
| 183 | ScriptSystemData | `0xf4c`–`0xf70` | 36 | 0 | 类方法 disasm 无 `[ecx/esi/edi+0xf4c]`，类 decomp 无 `0xf4c`/十进制文本 |
| 184 | TaskMgr_SceneObjParam_SceneObj | `0x4`–`0x28` | 36 | 1263 | 类方法 disasm 无 `[ecx/esi/edi+0x4]`，类 decomp 无 `0x4`/十进制文本 |
| 185 | TextureLib | `0x15c`–`0x180` | 36 | 19 | 类方法 disasm 无 `[ecx/esi/edi+0x15c]`，类 decomp 无 `0x15c`/十进制文本 |
| 186 | UIChatRest | `0xc88`–`0xcac` | 36 | 2 | 类方法 disasm 无 `[ecx/esi/edi+0xc88]`，类 decomp 无 `0xc88`/十进制文本 |
| 187 | UIChatRest | `0x11cc`–`0x11f0` | 36 | 0 | 类方法 disasm 无 `[ecx/esi/edi+0x11cc]`，类 decomp 无 `0x11cc`/十进制文本 |
| 188 | UIChatRest | `0x16f8`–`0x171c` | 36 | 0 | 类方法 disasm 无 `[ecx/esi/edi+0x16f8]`，类 decomp 无 `0x16f8`/十进制文本 |
| 189 | UIChatRest | `0x1c24`–`0x1c48` | 36 | 0 | 类方法 disasm 无 `[ecx/esi/edi+0x1c24]`，类 decomp 无 `0x1c24`/十进制文本 |
| 190 | AudioContext | `0x20`–`0x40` | 32 | 368 | 类方法 disasm 无 `[ecx/esi/edi+0x20]`，类 decomp 无 `0x20`/十进制文本 |
| 191 | CScreenMode | `0x248`–`0x268` | 32 | 32 | 类方法 disasm 无 `[ecx/esi/edi+0x248]`，类 decomp 无 `0x248`/十进制文本 |
| 192 | JusticeBookUI | `0x12cc`–`0x12ec` | 32 | 0 | 类方法 disasm 无 `[ecx/esi/edi+0x12cc]`，类 decomp 无 `0x12cc`/十进制文本 |
| 193 | SceneObj | `0x3b8`–`0x3d8` | 32 | 0 | 类方法 disasm 无 `[ecx/esi/edi+0x3b8]`，类 decomp 无 `0x3b8`/十进制文本 |
| 194 | ScriptSystem | `0x54c`–`0x56c` | 32 | 0 | 类方法 disasm 无 `[ecx/esi/edi+0x54c]`，类 decomp 无 `0x54c`/十进制文本 |
| 195 | TextureLib | `0x1ac`–`0x1cc` | 32 | 12 | 类方法 disasm 无 `[ecx/esi/edi+0x1ac]`，类 decomp 无 `0x1ac`/十进制文本 |
| 196 | tagRoleActionState | `0x4`–`0x24` | 32 | 1263 | 类方法 disasm 无 `[ecx/esi/edi+0x4]`，类 decomp 无 `0x4`/十进制文本 |
| 197 | ArcLocale | `0x154`–`0x170` | 28 | 11 | 类方法 disasm 无 `[ecx/esi/edi+0x154]`，类 decomp 无 `0x154`/十进制文本 |
| 198 | CCBRoleState | `0x4940`–`0x495c` | 28 | 0 | 类方法 disasm 无 `[ecx/esi/edi+0x4940]`，类 decomp 无 `0x4940`/十进制文本 |
| 199 | Camera | `0x160`–`0x17c` | 28 | 85 | 类方法 disasm 无 `[ecx/esi/edi+0x160]`，类 decomp 无 `0x160`/十进制文本 |
| 200 | CameraCtrl | `0x210`–`0x22c` | 28 | 10 | 类方法 disasm 无 `[ecx/esi/edi+0x210]`，类 decomp 无 `0x210`/十进制文本 |
| 201 | PAL3 | `0x870`–`0x88c` | 28 | 0 | 类方法 disasm 无 `[ecx/esi/edi+0x870]`，类 decomp 无 `0x870`/十进制文本 |
| 202 | PAL3 | `0xcac`–`0xcc8` | 28 | 0 | 类方法 disasm 无 `[ecx/esi/edi+0xcac]`，类 decomp 无 `0xcac`/十进制文本 |
| 203 | PAL3 | `0xf78`–`0xf94` | 28 | 0 | 类方法 disasm 无 `[ecx/esi/edi+0xf78]`，类 decomp 无 `0xf78`/十进制文本 |
| 204 | ScriptSystemData | `0x630`–`0x64c` | 28 | 4 | 类方法 disasm 无 `[ecx/esi/edi+0x630]`，类 decomp 无 `0x630`/十进制文本 |
| 205 | tagRoleActionState | `0x164`–`0x180` | 28 | 16 | 类方法 disasm 无 `[ecx/esi/edi+0x164]`，类 decomp 无 `0x164`/十进制文本 |
| 206 | CCBTaskSlot208 | `0x78`–`0x90` | 24 | 79 | 类方法 disasm 无 `[ecx/esi/edi+0x78]`，类 decomp 无 `0x78`/十进制文本 |
| 207 | CScreenMode | `0xe50`–`0xe68` | 24 | 0 | 类方法 disasm 无 `[ecx/esi/edi+0xe50]`，类 decomp 无 `0xe50`/十进制文本 |
| 208 | Camera | `0xf8`–`0x110` | 24 | 29 | 类方法 disasm 无 `[ecx/esi/edi+0xf8]`，类 decomp 无 `0xf8`/十进制文本 |
| 209 | Camera | `0x134`–`0x14c` | 24 | 8 | 类方法 disasm 无 `[ecx/esi/edi+0x134]`，类 decomp 无 `0x134`/十进制文本 |
| 210 | PalScriptMgr | `0x1fa`–`0x212` | 24 | 13 | 类方法 disasm 无 `[ecx/esi/edi+0x1fa]`，类 decomp 无 `0x1fa`/十进制文本 |
| 211 | PalScriptSlotStateOverlay | `0x344`–`0x35c` | 24 | 5 | 类方法 disasm 无 `[ecx/esi/edi+0x344]`，类 decomp 无 `0x344`/十进制文本 |
| 212 | PropUI | `0x14c`–`0x164` | 24 | 8 | 类方法 disasm 无 `[ecx/esi/edi+0x14c]`，类 decomp 无 `0x14c`/十进制文本 |
| 213 | TextureLib | `0xa0`–`0xb8` | 24 | 72 | 类方法 disasm 无 `[ecx/esi/edi+0xa0]`，类 decomp 无 `0xa0`/十进制文本 |
| 214 | TextureLib | `0x134`–`0x14c` | 24 | 8 | 类方法 disasm 无 `[ecx/esi/edi+0x134]`，类 decomp 无 `0x134`/十进制文本 |
| 215 | TextureLib | `0x1d0`–`0x1e8` | 24 | 11 | 类方法 disasm 无 `[ecx/esi/edi+0x1d0]`，类 decomp 无 `0x1d0`/十进制文本 |
| 216 | UICamera | `0x1d4`–`0x1ec` | 24 | 19 | 类方法 disasm 无 `[ecx/esi/edi+0x1d4]`，类 decomp 无 `0x1d4`/十进制文本 |
| 217 | tagFormationSceneState | `0x344`–`0x35c` | 24 | 5 | 类方法 disasm 无 `[ecx/esi/edi+0x344]`，类 decomp 无 `0x344`/十进制文本 |
| 218 | ArcSceneMonster | `0x148`–`0x15c` | 20 | 15 | 类方法 disasm 无 `[ecx/esi/edi+0x148]`，类 decomp 无 `0x148`/十进制文本 |
| 219 | CCBTaskSlot | `0x2c`–`0x40` | 20 | 145 | 类方法 disasm 无 `[ecx/esi/edi+0x2c]`，类 decomp 无 `0x2c`/十进制文本 |
| 220 | CScreenMode | `0x2c4`–`0x2d8` | 20 | 8 | 类方法 disasm 无 `[ecx/esi/edi+0x2c4]`，类 decomp 无 `0x2c4`/十进制文本 |
| 221 | CameraCtrl | `0x254`–`0x268` | 20 | 14 | 类方法 disasm 无 `[ecx/esi/edi+0x254]`，类 decomp 无 `0x254`/十进制文本 |
| 222 | LineupComp | `0x7c8`–`0x7dc` | 20 | 0 | 类方法 disasm 无 `[ecx/esi/edi+0x7c8]`，类 decomp 无 `0x7c8`/十进制文本 |
| 223 | PAL3 | `0x6b4`–`0x6c8` | 20 | 1 | 类方法 disasm 无 `[ecx/esi/edi+0x6b4]`，类 decomp 无 `0x6b4`/十进制文本 |
| 224 | PropUI | `0x17c`–`0x190` | 20 | 22 | 类方法 disasm 无 `[ecx/esi/edi+0x17c]`，类 decomp 无 `0x17c`/十进制文本 |
| 225 | ScriptSystem | `0xb4`–`0xc8` | 20 | 50 | 类方法 disasm 无 `[ecx/esi/edi+0xb4]`，类 decomp 无 `0xb4`/十进制文本 |
| 226 | ScriptSystem | `0x370`–`0x384` | 20 | 11 | 类方法 disasm 无 `[ecx/esi/edi+0x370]`，类 decomp 无 `0x370`/十进制文本 |
| 227 | UIButton | `0x144`–`0x158` | 20 | 13 | 类方法 disasm 无 `[ecx/esi/edi+0x144]`，类 decomp 无 `0x144`/十进制文本 |
| 228 | UICamera | `0x84`–`0x98` | 20 | 72 | 类方法 disasm 无 `[ecx/esi/edi+0x84]`，类 decomp 无 `0x84`/十进制文本 |
| 229 | UIDragBar | `0xfc`–`0x110` | 20 | 27 | 类方法 disasm 无 `[ecx/esi/edi+0xfc]`，类 decomp 无 `0xfc`/十进制文本 |
| 230 | UIGameFrm | `0xe0`–`0xf4` | 20 | 32 | 类方法 disasm 无 `[ecx/esi/edi+0xe0]`，类 decomp 无 `0xe0`/十进制文本 |
| 231 | UIMap | `0x84`–`0x98` | 20 | 72 | 类方法 disasm 无 `[ecx/esi/edi+0x84]`，类 decomp 无 `0x84`/十进制文本 |
| 232 | UIPar_Meteor | `0x100`–`0x114` | 20 | 179 | 类方法 disasm 无 `[ecx/esi/edi+0x100]`，类 decomp 无 `0x100`/十进制文本 |
| 233 | UIPar_Star | `0x68`–`0x7c` | 20 | 78 | 类方法 disasm 无 `[ecx/esi/edi+0x68]`，类 decomp 无 `0x68`/十进制文本 |
| 234 | UIStaticFlex | `0xac`–`0xc0` | 20 | 39 | 类方法 disasm 无 `[ecx/esi/edi+0xac]`，类 decomp 无 `0xac`/十进制文本 |
| 235 | gbVisNode | `0x20`–`0x34` | 20 | 368 | 类方法 disasm 无 `[ecx/esi/edi+0x20]`，类 decomp 无 `0x20`/十进制文本 |
| 236 | tagCombatTaskData | `0x2c`–`0x40` | 20 | 145 | 类方法 disasm 无 `[ecx/esi/edi+0x2c]`，类 decomp 无 `0x2c`/十进制文本 |
| 237 | tagCombatTaskData | `0x70`–`0x84` | 20 | 47 | 类方法 disasm 无 `[ecx/esi/edi+0x70]`，类 decomp 无 `0x70`/十进制文本 |
| 238 | tagCombatTaskData | `0xb4`–`0xc8` | 20 | 50 | 类方法 disasm 无 `[ecx/esi/edi+0xb4]`，类 decomp 无 `0xb4`/十进制文本 |
| 239 | tagCombatTaskData | `0xf8`–`0x10c` | 20 | 29 | 类方法 disasm 无 `[ecx/esi/edi+0xf8]`，类 decomp 无 `0xf8`/十进制文本 |
| 240 | tagCombatTaskData | `0x13c`–`0x150` | 20 | 19 | 类方法 disasm 无 `[ecx/esi/edi+0x13c]`，类 decomp 无 `0x13c`/十进制文本 |
| 241 | tagStageRoleData | `0x8`–`0x1c` | 20 | 747 | 类方法 disasm 无 `[ecx/esi/edi+0x8]`，类 decomp 无 `0x8`/十进制文本 |
| 242 | CCBRoleState | `0x48fc`–`0x490c` | 16 | 0 | 类方法 disasm 无 `[ecx/esi/edi+0x48fc]`，类 decomp 无 `0x48fc`/十进制文本 |
| 243 | CCBStageRole | `0x1c8`–`0x1d8` | 16 | 23 | 类方法 disasm 无 `[ecx/esi/edi+0x1c8]`，类 decomp 无 `0x1c8`/十进制文本 |
| 244 | CCBTaskSlot208 | `0x4`–`0x14` | 16 | 1263 | 类方法 disasm 无 `[ecx/esi/edi+0x4]`，类 decomp 无 `0x4`/十进制文本 |
| 245 | Camera | `0x114`–`0x124` | 16 | 36 | 类方法 disasm 无 `[ecx/esi/edi+0x114]`，类 decomp 无 `0x114`/十进制文本 |
| 246 | JusticeBookUI | `0xdb6c`–`0xdb7c` | 16 | 1 | 类方法 disasm 无 `[ecx/esi/edi+0xdb6c]`，类 decomp 无 `0xdb6c`/十进制文本 |
| 247 | NPC | `0x128`–`0x138` | 16 | 11 | 类方法 disasm 无 `[ecx/esi/edi+0x128]`，类 decomp 无 `0x128`/十进制文本 |
| 248 | NPC | `0x21c`–`0x22c` | 16 | 8 | 类方法 disasm 无 `[ecx/esi/edi+0x21c]`，类 decomp 无 `0x21c`/十进制文本 |
| 249 | NPC | `0x2b4`–`0x2c4` | 16 | 7 | 类方法 disasm 无 `[ecx/esi/edi+0x2b4]`，类 decomp 无 `0x2b4`/十进制文本 |
| 250 | NPC | `0x34c`–`0x35c` | 16 | 4 | 类方法 disasm 无 `[ecx/esi/edi+0x34c]`，类 decomp 无 `0x34c`/十进制文本 |
| 251 | PalScript | `0xb4`–`0xc4` | 16 | 50 | 类方法 disasm 无 `[ecx/esi/edi+0xb4]`，类 decomp 无 `0xb4`/十进制文本 |
| 252 | PalScript | `0x13c`–`0x14c` | 16 | 19 | 类方法 disasm 无 `[ecx/esi/edi+0x13c]`，类 decomp 无 `0x13c`/十进制文本 |
| 253 | PalScript | `0x150`–`0x160` | 16 | 19 | 类方法 disasm 无 `[ecx/esi/edi+0x150]`，类 decomp 无 `0x150`/十进制文本 |
| 254 | PalScript | `0x718`–`0x728` | 16 | 0 | 类方法 disasm 无 `[ecx/esi/edi+0x718]`，类 decomp 无 `0x718`/十进制文本 |
| 255 | PalScriptMgr | `0x1c8`–`0x1d8` | 16 | 23 | 类方法 disasm 无 `[ecx/esi/edi+0x1c8]`，类 decomp 无 `0x1c8`/十进制文本 |
| 256 | RoleStatePanel | `0x11b8`–`0x11c8` | 16 | 0 | 类方法 disasm 无 `[ecx/esi/edi+0x11b8]`，类 decomp 无 `0x11b8`/十进制文本 |
| 257 | RoleStatePanel | `0x25b84`–`0x25b94` | 16 | 1 | 类方法 disasm 无 `[ecx/esi/edi+0x25b84]`，类 decomp 无 `0x25b84`/十进制文本 |
| 258 | RoleStatePanel | `0x25df4`–`0x25e04` | 16 | 0 | 类方法 disasm 无 `[ecx/esi/edi+0x25df4]`，类 decomp 无 `0x25df4`/十进制文本 |
| 259 | RoleStatePanel | `0x2aaf8`–`0x2ab08` | 16 | 0 | 类方法 disasm 无 `[ecx/esi/edi+0x2aaf8]`，类 decomp 无 `0x2aaf8`/十进制文本 |
| 260 | RoleStatePanel | `0x2afa8`–`0x2afb8` | 16 | 0 | 类方法 disasm 无 `[ecx/esi/edi+0x2afa8]`，类 decomp 无 `0x2afa8`/十进制文本 |
| 261 | RoleSystem | `0xbf0`–`0xc00` | 16 | 0 | 类方法 disasm 无 `[ecx/esi/edi+0xbf0]`，类 decomp 无 `0xbf0`/十进制文本 |
| 262 | RoleSystem | `0xfe8`–`0xff8` | 16 | 0 | 类方法 disasm 无 `[ecx/esi/edi+0xfe8]`，类 decomp 无 `0xfe8`/十进制文本 |
| 263 | ScriptSystemData | `0x904`–`0x914` | 16 | 0 | 类方法 disasm 无 `[ecx/esi/edi+0x904]`，类 decomp 无 `0x904`/十进制文本 |
| 264 | TaskBookUI | `0x22bc8`–`0x22bd8` | 16 | 0 | 类方法 disasm 无 `[ecx/esi/edi+0x22bc8]`，类 decomp 无 `0x22bc8`/十进制文本 |
| 265 | TextureLib | `0x188`–`0x198` | 16 | 22 | 类方法 disasm 无 `[ecx/esi/edi+0x188]`，类 decomp 无 `0x188`/十进制文本 |
| 266 | UITitle_XJTM | `0x13ac`–`0x13bc` | 16 | 1 | 类方法 disasm 无 `[ecx/esi/edi+0x13ac]`，类 decomp 无 `0x13ac`/十进制文本 |
| 267 | tagCCBStageData | `0x4`–`0x14` | 16 | 1263 | 类方法 disasm 无 `[ecx/esi/edi+0x4]`，类 decomp 无 `0x4`/十进制文本 |
| 268 | tagRoleActionState | `0x38`–`0x48` | 16 | 119 | 类方法 disasm 无 `[ecx/esi/edi+0x38]`，类 decomp 无 `0x38`/十进制文本 |
| 269 | tagRoleSystemData | `0x4`–`0x14` | 16 | 1263 | 类方法 disasm 无 `[ecx/esi/edi+0x4]`，类 decomp 无 `0x4`/十进制文本 |
| 270 | tagRoleSystemData | `0x18`–`0x28` | 16 | 396 | 类方法 disasm 无 `[ecx/esi/edi+0x18]`，类 decomp 无 `0x18`/十进制文本 |
| 271 | tagRoleSystemData | `0x2c`–`0x3c` | 16 | 145 | 类方法 disasm 无 `[ecx/esi/edi+0x2c]`，类 decomp 无 `0x2c`/十进制文本 |
| 272 | tagRoleSystemData | `0x40`–`0x50` | 16 | 218 | 类方法 disasm 无 `[ecx/esi/edi+0x40]`，类 decomp 无 `0x40`/十进制文本 |
| 273 | tagRoleSystemData | `0x54`–`0x64` | 16 | 102 | 类方法 disasm 无 `[ecx/esi/edi+0x54]`，类 decomp 无 `0x54`/十进制文本 |
| 274 | tagRoleSystemData | `0xb8`–`0xc8` | 16 | 34 | 类方法 disasm 无 `[ecx/esi/edi+0xb8]`，类 decomp 无 `0xb8`/十进制文本 |
| 275 | tagRoleSystemData | `0xcc`–`0xdc` | 16 | 35 | 类方法 disasm 无 `[ecx/esi/edi+0xcc]`，类 decomp 无 `0xcc`/十进制文本 |
| 276 | tagRoleSystemData | `0xe0`–`0xf0` | 16 | 32 | 类方法 disasm 无 `[ecx/esi/edi+0xe0]`，类 decomp 无 `0xe0`/十进制文本 |
| 277 | tagRoleSystemData | `0xf4`–`0x104` | 16 | 21 | 类方法 disasm 无 `[ecx/esi/edi+0xf4]`，类 decomp 无 `0xf4`/十进制文本 |
| 278 | tagRoleSystemData | `0x108`–`0x118` | 16 | 20 | 类方法 disasm 无 `[ecx/esi/edi+0x108]`，类 decomp 无 `0x108`/十进制文本 |
| 279 | tagRoleSystemData | `0x158`–`0x168` | 16 | 25 | 类方法 disasm 无 `[ecx/esi/edi+0x158]`，类 decomp 无 `0x158`/十进制文本 |
| 280 | tagRoleSystemData | `0x16c`–`0x17c` | 16 | 23 | 类方法 disasm 无 `[ecx/esi/edi+0x16c]`，类 decomp 无 `0x16c`/十进制文本 |
| 281 | tagRoleSystemData | `0x180`–`0x190` | 16 | 19 | 类方法 disasm 无 `[ecx/esi/edi+0x180]`，类 decomp 无 `0x180`/十进制文本 |
| 282 | tagStageRoleData | `0x5c`–`0x6c` | 16 | 84 | 类方法 disasm 无 `[ecx/esi/edi+0x5c]`，类 decomp 无 `0x5c`/十进制文本 |
| 283 | CCBCamControl | `0x68fc4`–`0x68fd0` | 12 | 0 | 类方法 disasm 无 `[ecx/esi/edi+0x68fc4]`，类 decomp 无 `0x68fc4`/十进制文本 |
| 284 | CCBStageCam | `0x2cc`–`0x2d8` | 12 | 14 | 类方法 disasm 无 `[ecx/esi/edi+0x2cc]`，类 decomp 无 `0x2cc`/十进制文本 |
| 285 | CCBStageEffect | `0xa80`–`0xa8c` | 12 | 1 | 类方法 disasm 无 `[ecx/esi/edi+0xa80]`，类 decomp 无 `0xa80`/十进制文本 |
| 286 | CCBStageRole | `0x224`–`0x230` | 12 | 16 | 类方法 disasm 无 `[ecx/esi/edi+0x224]`，类 decomp 无 `0x224`/十进制文本 |
| 287 | CCBTaskSlot | `0x44`–`0x50` | 12 | 170 | 类方法 disasm 无 `[ecx/esi/edi+0x44]`，类 decomp 无 `0x44`/十进制文本 |
| 288 | CCBTaskSlot208 | `0x54`–`0x60` | 12 | 102 | 类方法 disasm 无 `[ecx/esi/edi+0x54]`，类 decomp 无 `0x54`/十进制文本 |
| 289 | CCBUIPanel | `0x5654`–`0x5660` | 12 | 0 | 类方法 disasm 无 `[ecx/esi/edi+0x5654]`，类 decomp 无 `0x5654`/十进制文本 |
| 290 | Camera | `0x150`–`0x15c` | 12 | 19 | 类方法 disasm 无 `[ecx/esi/edi+0x150]`，类 decomp 无 `0x150`/十进制文本 |
| 291 | CameraCtrl | `0x170`–`0x17c` | 12 | 24 | 类方法 disasm 无 `[ecx/esi/edi+0x170]`，类 decomp 无 `0x170`/十进制文本 |
| 292 | CameraCtrl | `0x1f8`–`0x204` | 12 | 6 | 类方法 disasm 无 `[ecx/esi/edi+0x1f8]`，类 decomp 无 `0x1f8`/十进制文本 |
| 293 | EffObjectPool | `0x10`–`0x1c` | 12 | 639 | 类方法 disasm 无 `[ecx/esi/edi+0x10]`，类 decomp 无 `0x10`/十进制文本 |
| 294 | GeomNode | `0x114`–`0x120` | 12 | 36 | 类方法 disasm 无 `[ecx/esi/edi+0x114]`，类 decomp 无 `0x114`/十进制文本 |
| 295 | PalScript | `0x12c`–`0x138` | 12 | 42 | 类方法 disasm 无 `[ecx/esi/edi+0x12c]`，类 decomp 无 `0x12c`/十进制文本 |
| 296 | PalScript | `0x164`–`0x170` | 12 | 16 | 类方法 disasm 无 `[ecx/esi/edi+0x164]`，类 decomp 无 `0x164`/十进制文本 |
| 297 | PalScript | `0x180`–`0x18c` | 12 | 19 | 类方法 disasm 无 `[ecx/esi/edi+0x180]`，类 decomp 无 `0x180`/十进制文本 |
| 298 | PalScriptMgr | `0x4fc`–`0x508` | 12 | 3 | 类方法 disasm 无 `[ecx/esi/edi+0x4fc]`，类 decomp 无 `0x4fc`/十进制文本 |
| 299 | PropUI | `0x16c`–`0x178` | 12 | 23 | 类方法 disasm 无 `[ecx/esi/edi+0x16c]`，类 decomp 无 `0x16c`/十进制文本 |
| 300 | PropUI | `0x5590`–`0x559c` | 12 | 0 | 类方法 disasm 无 `[ecx/esi/edi+0x5590]`，类 decomp 无 `0x5590`/十进制文本 |
| 301 | RoleSystem | `0x154`–`0x160` | 12 | 11 | 类方法 disasm 无 `[ecx/esi/edi+0x154]`，类 decomp 无 `0x154`/十进制文本 |
| 302 | SSE4xMatrix | `0x4`–`0x10` | 12 | 1263 | 类方法 disasm 无 `[ecx/esi/edi+0x4]`，类 decomp 无 `0x4`/十进制文本 |
| 303 | SSE4xMatrix | `0x14`–`0x20` | 12 | 478 | 类方法 disasm 无 `[ecx/esi/edi+0x14]`，类 decomp 无 `0x14`/十进制文本 |
| 304 | SSE4xMatrix | `0x24`–`0x30` | 12 | 215 | 类方法 disasm 无 `[ecx/esi/edi+0x24]`，类 decomp 无 `0x24`/十进制文本 |
| 305 | SSE4xMatrix | `0x34`–`0x40` | 12 | 125 | 类方法 disasm 无 `[ecx/esi/edi+0x34]`，类 decomp 无 `0x34`/十进制文本 |
| 306 | SSE4xMatrix | `0x44`–`0x50` | 12 | 170 | 类方法 disasm 无 `[ecx/esi/edi+0x44]`，类 decomp 无 `0x44`/十进制文本 |
| 307 | SSE4xMatrix | `0x54`–`0x60` | 12 | 102 | 类方法 disasm 无 `[ecx/esi/edi+0x54]`，类 decomp 无 `0x54`/十进制文本 |
| 308 | SSE4xMatrix | `0x64`–`0x70` | 12 | 175 | 类方法 disasm 无 `[ecx/esi/edi+0x64]`，类 decomp 无 `0x64`/十进制文本 |
| 309 | SSE4xMatrix | `0x74`–`0x80` | 12 | 59 | 类方法 disasm 无 `[ecx/esi/edi+0x74]`，类 decomp 无 `0x74`/十进制文本 |
| 310 | SSE4xMatrix | `0x84`–`0x90` | 12 | 72 | 类方法 disasm 无 `[ecx/esi/edi+0x84]`，类 decomp 无 `0x84`/十进制文本 |
| 311 | SSE4xMatrix | `0x94`–`0xa0` | 12 | 103 | 类方法 disasm 无 `[ecx/esi/edi+0x94]`，类 decomp 无 `0x94`/十进制文本 |
| 312 | SSE4xMatrix | `0xa4`–`0xb0` | 12 | 98 | 类方法 disasm 无 `[ecx/esi/edi+0xa4]`，类 decomp 无 `0xa4`/十进制文本 |
| 313 | SSE4xMatrix | `0xb4`–`0xc0` | 12 | 50 | 类方法 disasm 无 `[ecx/esi/edi+0xb4]`，类 decomp 无 `0xb4`/十进制文本 |
| 314 | SSE4xMatrix | `0xc4`–`0xd0` | 12 | 35 | 类方法 disasm 无 `[ecx/esi/edi+0xc4]`，类 decomp 无 `0xc4`/十进制文本 |
| 315 | SSE4xMatrix | `0xd4`–`0xe0` | 12 | 27 | 类方法 disasm 无 `[ecx/esi/edi+0xd4]`，类 decomp 无 `0xd4`/十进制文本 |
| 316 | SSE4xMatrix | `0xe4`–`0xf0` | 12 | 25 | 类方法 disasm 无 `[ecx/esi/edi+0xe4]`，类 decomp 无 `0xe4`/十进制文本 |
| 317 | SSE4xMatrix | `0xf4`–`0x100` | 12 | 21 | 类方法 disasm 无 `[ecx/esi/edi+0xf4]`，类 decomp 无 `0xf4`/十进制文本 |
| 318 | ScriptSystem | `0x4f8`–`0x504` | 12 | 3 | 类方法 disasm 无 `[ecx/esi/edi+0x4f8]`，类 decomp 无 `0x4f8`/十进制文本 |
| 319 | ScriptSystem | `0x534`–`0x540` | 12 | 0 | 类方法 disasm 无 `[ecx/esi/edi+0x534]`，类 decomp 无 `0x534`/十进制文本 |
| 320 | ScriptSystemData | `0xef8`–`0xf04` | 12 | 0 | 类方法 disasm 无 `[ecx/esi/edi+0xef8]`，类 decomp 无 `0xef8`/十进制文本 |
| 321 | TextureLib | `0xc0`–`0xcc` | 12 | 40 | 类方法 disasm 无 `[ecx/esi/edi+0xc0]`，类 decomp 无 `0xc0`/十进制文本 |
| 322 | gbFogParam | `0x8`–`0x14` | 12 | 747 | 类方法 disasm 无 `[ecx/esi/edi+0x8]`，类 decomp 无 `0x8`/十进制文本 |
| 323 | tagRoleActionState | `0x28`–`0x34` | 12 | 211 | 类方法 disasm 无 `[ecx/esi/edi+0x28]`，类 decomp 无 `0x28`/十进制文本 |
| 324 | tagRoleActionState | `0x184`–`0x190` | 12 | 21 | 类方法 disasm 无 `[ecx/esi/edi+0x184]`，类 decomp 无 `0x184`/十进制文本 |
| 325 | tagStageRoleData | `0x90`–`0x9c` | 12 | 38 | 类方法 disasm 无 `[ecx/esi/edi+0x90]`，类 decomp 无 `0x90`/十进制文本 |
| 326 | vert | `0x18`–`0x24` | 12 | 396 | 类方法 disasm 无 `[ecx/esi/edi+0x18]`，类 decomp 无 `0x18`/十进制文本 |
| 327 | CCBRoleState | `0x2871`–`0x287c` | 11 | 0 | 类方法 disasm 无 `[ecx/esi/edi+0x2871]`，类 decomp 无 `0x2871`/十进制文本 |
| 328 | CameraCtrl | `0x36e`–`0x378` | 10 | 1 | 类方法 disasm 无 `[ecx/esi/edi+0x36e]`，类 decomp 无 `0x36e`/十进制文本 |
| 329 | RoleSystem | `0xc4`–`0xce` | 10 | 35 | 类方法 disasm 无 `[ecx/esi/edi+0xc4]`，类 decomp 无 `0xc4`/十进制文本 |
| 330 | CCBRoleState | `0x4930`–`0x4939` | 9 | 1 | 类方法 disasm 无 `[ecx/esi/edi+0x4930]`，类 decomp 无 `0x4930`/十进制文本 |
| 331 | CCBStageRole | `0x1fb`–`0x204` | 9 | 6 | 类方法 disasm 无 `[ecx/esi/edi+0x1fb]`，类 decomp 无 `0x1fb`/十进制文本 |
| 332 | Actor | `0x140`–`0x148` | 8 | 8 | 类方法 disasm 无 `[ecx/esi/edi+0x140]`，类 decomp 无 `0x140`/十进制文本 |
| 333 | ArcSceneMonster | `0x134`–`0x13c` | 8 | 8 | 类方法 disasm 无 `[ecx/esi/edi+0x134]`，类 decomp 无 `0x134`/十进制文本 |
| 334 | ArraySlots | `0x58`–`0x60` | 8 | 114 | 类方法 disasm 无 `[ecx/esi/edi+0x58]`，类 decomp 无 `0x58`/十进制文本 |
| 335 | CCBMagicWindow | `0xbc`–`0xc4` | 8 | 33 | 类方法 disasm 无 `[ecx/esi/edi+0xbc]`，类 decomp 无 `0xbc`/十进制文本 |
| 336 | CCBRoleState | `0x4924`–`0x492c` | 8 | 0 | 类方法 disasm 无 `[ecx/esi/edi+0x4924]`，类 decomp 无 `0x4924`/十进制文本 |
| 337 | CCBStageRole | `0x1dc`–`0x1e4` | 8 | 11 | 类方法 disasm 无 `[ecx/esi/edi+0x1dc]`，类 decomp 无 `0x1dc`/十进制文本 |
| 338 | CEffectSystem | `0x160`–`0x168` | 8 | 85 | 类方法 disasm 无 `[ecx/esi/edi+0x160]`，类 decomp 无 `0x160`/十进制文本 |
| 339 | CG_UI | `0x204`–`0x20c` | 8 | 9 | 类方法 disasm 无 `[ecx/esi/edi+0x204]`，类 decomp 无 `0x204`/十进制文本 |
| 340 | CG_UI | `0x2a4`–`0x2ac` | 8 | 10 | 类方法 disasm 无 `[ecx/esi/edi+0x2a4]`，类 decomp 无 `0x2a4`/十进制文本 |
| 341 | CG_UI | `0x344`–`0x34c` | 8 | 5 | 类方法 disasm 无 `[ecx/esi/edi+0x344]`，类 decomp 无 `0x344`/十进制文本 |
| 342 | CG_UI | `0x3e4`–`0x3ec` | 8 | 0 | 类方法 disasm 无 `[ecx/esi/edi+0x3e4]`，类 decomp 无 `0x3e4`/十进制文本 |
| 343 | CG_UI | `0x484`–`0x48c` | 8 | 2 | 类方法 disasm 无 `[ecx/esi/edi+0x484]`，类 decomp 无 `0x484`/十进制文本 |
| 344 | CG_UI | `0x524`–`0x52c` | 8 | 6 | 类方法 disasm 无 `[ecx/esi/edi+0x524]`，类 decomp 无 `0x524`/十进制文本 |
| 345 | CG_UI | `0x5c4`–`0x5cc` | 8 | 2 | 类方法 disasm 无 `[ecx/esi/edi+0x5c4]`，类 decomp 无 `0x5c4`/十进制文本 |
| 346 | CG_UI | `0x127c`–`0x1284` | 8 | 1 | 类方法 disasm 无 `[ecx/esi/edi+0x127c]`，类 decomp 无 `0x127c`/十进制文本 |
| 347 | CG_UI | `0x131c`–`0x1324` | 8 | 27 | 类方法 disasm 无 `[ecx/esi/edi+0x131c]`，类 decomp 无 `0x131c`/十进制文本 |
| 348 | CG_UI | `0x13bc`–`0x13c4` | 8 | 2 | 类方法 disasm 无 `[ecx/esi/edi+0x13bc]`，类 decomp 无 `0x13bc`/十进制文本 |
| 349 | CG_UI | `0x145c`–`0x1464` | 8 | 0 | 类方法 disasm 无 `[ecx/esi/edi+0x145c]`，类 decomp 无 `0x145c`/十进制文本 |
| 350 | CG_UI | `0x17ac`–`0x17b4` | 8 | 0 | 类方法 disasm 无 `[ecx/esi/edi+0x17ac]`，类 decomp 无 `0x17ac`/十进制文本 |
| 351 | CG_UI | `0x24ac`–`0x24b4` | 8 | 0 | 类方法 disasm 无 `[ecx/esi/edi+0x24ac]`，类 decomp 无 `0x24ac`/十进制文本 |
| 352 | CG_UI | `0x254c`–`0x2554` | 8 | 0 | 类方法 disasm 无 `[ecx/esi/edi+0x254c]`，类 decomp 无 `0x254c`/十进制文本 |
| 353 | CG_UI | `0x25ec`–`0x25f4` | 8 | 0 | 类方法 disasm 无 `[ecx/esi/edi+0x25ec]`，类 decomp 无 `0x25ec`/十进制文本 |
| 354 | CG_UI | `0x26a8`–`0x26b0` | 8 | 0 | 类方法 disasm 无 `[ecx/esi/edi+0x26a8]`，类 decomp 无 `0x26a8`/十进制文本 |
| 355 | CG_UI | `0x2764`–`0x276c` | 8 | 0 | 类方法 disasm 无 `[ecx/esi/edi+0x2764]`，类 decomp 无 `0x2764`/十进制文本 |
| 356 | CG_UI | `0x2820`–`0x2828` | 8 | 0 | 类方法 disasm 无 `[ecx/esi/edi+0x2820]`，类 decomp 无 `0x2820`/十进制文本 |
| 357 | CG_UI | `0x28c0`–`0x28c8` | 8 | 0 | 类方法 disasm 无 `[ecx/esi/edi+0x28c0]`，类 decomp 无 `0x28c0`/十进制文本 |
| 358 | CG_UI | `0x55b0`–`0x55b8` | 8 | 0 | 类方法 disasm 无 `[ecx/esi/edi+0x55b0]`，类 decomp 无 `0x55b0`/十进制文本 |
| 359 | CScreenMode | `0x320`–`0x328` | 8 | 63 | 类方法 disasm 无 `[ecx/esi/edi+0x320]`，类 decomp 无 `0x320`/十进制文本 |
| 360 | CScreenMode | `0xa34`–`0xa3c` | 8 | 0 | 类方法 disasm 无 `[ecx/esi/edi+0xa34]`，类 decomp 无 `0xa34`/十进制文本 |
| 361 | CScreenMode | `0xe44`–`0xe4c` | 8 | 0 | 类方法 disasm 无 `[ecx/esi/edi+0xe44]`，类 decomp 无 `0xe44`/十进制文本 |
| 362 | Camera | `0xe0`–`0xe8` | 8 | 32 | 类方法 disasm 无 `[ecx/esi/edi+0xe0]`，类 decomp 无 `0xe0`/十进制文本 |
| 363 | Camera | `0xec`–`0xf4` | 8 | 24 | 类方法 disasm 无 `[ecx/esi/edi+0xec]`，类 decomp 无 `0xec`/十进制文本 |
| 364 | CameraCtrl | `0x1b4`–`0x1bc` | 8 | 9 | 类方法 disasm 无 `[ecx/esi/edi+0x1b4]`，类 decomp 无 `0x1b4`/十进制文本 |
| 365 | CameraCtrl | `0x1e4`–`0x1ec` | 8 | 10 | 类方法 disasm 无 `[ecx/esi/edi+0x1e4]`，类 decomp 无 `0x1e4`/十进制文本 |
| 366 | ChoseCompose | `0x2e0`–`0x2e8` | 8 | 12 | 类方法 disasm 无 `[ecx/esi/edi+0x2e0]`，类 decomp 无 `0x2e0`/十进制文本 |
| 367 | Comp_DonateUI | `0x522c`–`0x5234` | 8 | 0 | 类方法 disasm 无 `[ecx/esi/edi+0x522c]`，类 decomp 无 `0x522c`/十进制文本 |
| 368 | Comp_DonateUI | `0x52cc`–`0x52d4` | 8 | 0 | 类方法 disasm 无 `[ecx/esi/edi+0x52cc]`，类 decomp 无 `0x52cc`/十进制文本 |
| 369 | Comp_DonateUI | `0x536c`–`0x5374` | 8 | 0 | 类方法 disasm 无 `[ecx/esi/edi+0x536c]`，类 decomp 无 `0x536c`/十进制文本 |
| 370 | Comp_DonateUI | `0x540c`–`0x5414` | 8 | 0 | 类方法 disasm 无 `[ecx/esi/edi+0x540c]`，类 decomp 无 `0x540c`/十进制文本 |
| 371 | Comp_DonateUI | `0x54ac`–`0x54b4` | 8 | 0 | 类方法 disasm 无 `[ecx/esi/edi+0x54ac]`，类 decomp 无 `0x54ac`/十进制文本 |
| 372 | ComposeUI | `0xe8`–`0xf0` | 8 | 36 | 类方法 disasm 无 `[ecx/esi/edi+0xe8]`，类 decomp 无 `0xe8`/十进制文本 |
| 373 | JusticeBookUI | `0x204`–`0x20c` | 8 | 9 | 类方法 disasm 无 `[ecx/esi/edi+0x204]`，类 decomp 无 `0x204`/十进制文本 |
| 374 | JusticeBookUI | `0x3fc`–`0x404` | 8 | 11 | 类方法 disasm 无 `[ecx/esi/edi+0x3fc]`，类 decomp 无 `0x3fc`/十进制文本 |
| 375 | JusticeBookUI | `0x49c`–`0x4a4` | 8 | 5 | 类方法 disasm 无 `[ecx/esi/edi+0x49c]`，类 decomp 无 `0x49c`/十进制文本 |
| 376 | JusticeBookUI | `0x53c`–`0x544` | 8 | 0 | 类方法 disasm 无 `[ecx/esi/edi+0x53c]`，类 decomp 无 `0x53c`/十进制文本 |
| 377 | JusticeBookUI | `0x984`–`0x98c` | 8 | 1 | 类方法 disasm 无 `[ecx/esi/edi+0x984]`，类 decomp 无 `0x984`/十进制文本 |
| 378 | JusticeBookUI | `0xa24`–`0xa2c` | 8 | 32 | 类方法 disasm 无 `[ecx/esi/edi+0xa24]`，类 decomp 无 `0xa24`/十进制文本 |
| 379 | JusticeBookUI | `0x13c4`–`0x13cc` | 8 | 1 | 类方法 disasm 无 `[ecx/esi/edi+0x13c4]`，类 decomp 无 `0x13c4`/十进制文本 |
| 380 | JusticeBookUI | `0x1464`–`0x146c` | 8 | 0 | 类方法 disasm 无 `[ecx/esi/edi+0x1464]`，类 decomp 无 `0x1464`/十进制文本 |
| 381 | MUIDialog | `0x268`–`0x270` | 8 | 14 | 类方法 disasm 无 `[ecx/esi/edi+0x268]`，类 decomp 无 `0x268`/十进制文本 |
| 382 | MainEquipUI | `0x2b8`–`0x2c0` | 8 | 6 | 类方法 disasm 无 `[ecx/esi/edi+0x2b8]`，类 decomp 无 `0x2b8`/十进制文本 |
| 383 | MainEquipUI | `0x358`–`0x360` | 8 | 5 | 类方法 disasm 无 `[ecx/esi/edi+0x358]`，类 decomp 无 `0x358`/十进制文本 |
| 384 | MainEquipUI | `0x3f8`–`0x400` | 8 | 6 | 类方法 disasm 无 `[ecx/esi/edi+0x3f8]`，类 decomp 无 `0x3f8`/十进制文本 |
| 385 | MainEquipUI | `0x498`–`0x4a0` | 8 | 3 | 类方法 disasm 无 `[ecx/esi/edi+0x498]`，类 decomp 无 `0x498`/十进制文本 |
| 386 | MainEquipUI | `0x538`–`0x540` | 8 | 1 | 类方法 disasm 无 `[ecx/esi/edi+0x538]`，类 decomp 无 `0x538`/十进制文本 |
| 387 | MainEquipUI | `0x5d8`–`0x5e0` | 8 | 2 | 类方法 disasm 无 `[ecx/esi/edi+0x5d8]`，类 decomp 无 `0x5d8`/十进制文本 |
| 388 | MainEquipUI | `0x678`–`0x680` | 8 | 0 | 类方法 disasm 无 `[ecx/esi/edi+0x678]`，类 decomp 无 `0x678`/十进制文本 |
| 389 | MainEquipUI | `0x718`–`0x720` | 8 | 0 | 类方法 disasm 无 `[ecx/esi/edi+0x718]`，类 decomp 无 `0x718`/十进制文本 |
| 390 | MainEquipUI | `0x8ac`–`0x8b4` | 8 | 0 | 类方法 disasm 无 `[ecx/esi/edi+0x8ac]`，类 decomp 无 `0x8ac`/十进制文本 |
| 391 | MainEquipUI | `0x140c`–`0x1414` | 8 | 0 | 类方法 disasm 无 `[ecx/esi/edi+0x140c]`，类 decomp 无 `0x140c`/十进制文本 |
| 392 | MainEquipUI | `0x14bc`–`0x14c4` | 8 | 0 | 类方法 disasm 无 `[ecx/esi/edi+0x14bc]`，类 decomp 无 `0x14bc`/十进制文本 |
| 393 | MainEquipUI | `0x155c`–`0x1564` | 8 | 0 | 类方法 disasm 无 `[ecx/esi/edi+0x155c]`，类 decomp 无 `0x155c`/十进制文本 |
| 394 | MainEquipUI | `0x2df54`–`0x2df5c` | 8 | 0 | 类方法 disasm 无 `[ecx/esi/edi+0x2df54]`，类 decomp 无 `0x2df54`/十进制文本 |
| 395 | MainEquipUI | `0x2dff4`–`0x2dffc` | 8 | 0 | 类方法 disasm 无 `[ecx/esi/edi+0x2dff4]`，类 decomp 无 `0x2dff4`/十进制文本 |
| 396 | MainEquipUI | `0x2e094`–`0x2e09c` | 8 | 0 | 类方法 disasm 无 `[ecx/esi/edi+0x2e094]`，类 decomp 无 `0x2e094`/十进制文本 |
| 397 | MainEquipUI | `0x2e134`–`0x2e13c` | 8 | 0 | 类方法 disasm 无 `[ecx/esi/edi+0x2e134]`，类 decomp 无 `0x2e134`/十进制文本 |
| 398 | MainEquipUI | `0x2e1d4`–`0x2e1dc` | 8 | 0 | 类方法 disasm 无 `[ecx/esi/edi+0x2e1d4]`，类 decomp 无 `0x2e1d4`/十进制文本 |
| 399 | MainEquipUI | `0x2e274`–`0x2e27c` | 8 | 0 | 类方法 disasm 无 `[ecx/esi/edi+0x2e274]`，类 decomp 无 `0x2e274`/十进制文本 |
| 400 | MainEquipUI | `0x2e314`–`0x2e31c` | 8 | 0 | 类方法 disasm 无 `[ecx/esi/edi+0x2e314]`，类 decomp 无 `0x2e314`/十进制文本 |
| 401 | MainEquipUI | `0x2e3b4`–`0x2e3bc` | 8 | 0 | 类方法 disasm 无 `[ecx/esi/edi+0x2e3b4]`，类 decomp 无 `0x2e3b4`/十进制文本 |
| 402 | MainEquipUI | `0x2e454`–`0x2e45c` | 8 | 0 | 类方法 disasm 无 `[ecx/esi/edi+0x2e454]`，类 decomp 无 `0x2e454`/十进制文本 |
| 403 | MainEquipUI | `0x2e4f4`–`0x2e4fc` | 8 | 0 | 类方法 disasm 无 `[ecx/esi/edi+0x2e4f4]`，类 decomp 无 `0x2e4f4`/十进制文本 |
| 404 | MainEquipUI | `0x30268`–`0x30270` | 8 | 0 | 类方法 disasm 无 `[ecx/esi/edi+0x30268]`，类 decomp 无 `0x30268`/十进制文本 |
| 405 | MainEquipUI | `0x30308`–`0x30310` | 8 | 0 | 类方法 disasm 无 `[ecx/esi/edi+0x30308]`，类 decomp 无 `0x30308`/十进制文本 |
| 406 | MainEquipUI | `0x303a8`–`0x303b0` | 8 | 0 | 类方法 disasm 无 `[ecx/esi/edi+0x303a8]`，类 decomp 无 `0x303a8`/十进制文本 |
| 407 | MainEquipUI | `0x30448`–`0x30450` | 8 | 0 | 类方法 disasm 无 `[ecx/esi/edi+0x30448]`，类 decomp 无 `0x30448`/十进制文本 |
| 408 | MainEquipUI | `0x304e8`–`0x304f0` | 8 | 0 | 类方法 disasm 无 `[ecx/esi/edi+0x304e8]`，类 decomp 无 `0x304e8`/十进制文本 |
| 409 | MainEquipUI | `0x30588`–`0x30590` | 8 | 0 | 类方法 disasm 无 `[ecx/esi/edi+0x30588]`，类 decomp 无 `0x30588`/十进制文本 |
| 410 | MainEquipUI | `0x30d48`–`0x30d50` | 8 | 0 | 类方法 disasm 无 `[ecx/esi/edi+0x30d48]`，类 decomp 无 `0x30d48`/十进制文本 |
| 411 | MainEquipUI | `0x316a8`–`0x316b0` | 8 | 0 | 类方法 disasm 无 `[ecx/esi/edi+0x316a8]`，类 decomp 无 `0x316a8`/十进制文本 |
| 412 | PARTICLEVERTEX | `0x4`–`0xc` | 8 | 1263 | 类方法 disasm 无 `[ecx/esi/edi+0x4]`，类 decomp 无 `0x4`/十进制文本 |
| 413 | PalScript | `0x72c`–`0x734` | 8 | 0 | 类方法 disasm 无 `[ecx/esi/edi+0x72c]`，类 decomp 无 `0x72c`/十进制文本 |
| 414 | PalScriptFadeOutTimer | `0x0`–`0x8` | 8 | 2664 | 类方法 disasm 无 `[ecx/esi/edi+0x0]`，类 decomp 无 `0x0`/十进制文本 |
| 415 | PalScriptMgr | `0x5d8`–`0x5e0` | 8 | 2 | 类方法 disasm 无 `[ecx/esi/edi+0x5d8]`，类 decomp 无 `0x5d8`/十进制文本 |
| 416 | PalScriptMgr | `0xc6c`–`0xc74` | 8 | 0 | 类方法 disasm 无 `[ecx/esi/edi+0xc6c]`，类 decomp 无 `0xc6c`/十进制文本 |
| 417 | PropUI | `0x490c`–`0x4914` | 8 | 0 | 类方法 disasm 无 `[ecx/esi/edi+0x490c]`，类 decomp 无 `0x490c`/十进制文本 |
| 418 | PropUI | `0x49ac`–`0x49b4` | 8 | 0 | 类方法 disasm 无 `[ecx/esi/edi+0x49ac]`，类 decomp 无 `0x49ac`/十进制文本 |
| 419 | PropUI | `0x4a4c`–`0x4a54` | 8 | 0 | 类方法 disasm 无 `[ecx/esi/edi+0x4a4c]`，类 decomp 无 `0x4a4c`/十进制文本 |
| 420 | PropUI | `0x4aec`–`0x4af4` | 8 | 0 | 类方法 disasm 无 `[ecx/esi/edi+0x4aec]`，类 decomp 无 `0x4aec`/十进制文本 |
| 421 | PropUI | `0x57bc`–`0x57c4` | 8 | 0 | 类方法 disasm 无 `[ecx/esi/edi+0x57bc]`，类 decomp 无 `0x57bc`/十进制文本 |
| 422 | PropUI | `0x586c`–`0x5874` | 8 | 0 | 类方法 disasm 无 `[ecx/esi/edi+0x586c]`，类 decomp 无 `0x586c`/十进制文本 |
| 423 | PropUI | `0x590c`–`0x5914` | 8 | 0 | 类方法 disasm 无 `[ecx/esi/edi+0x590c]`，类 decomp 无 `0x590c`/十进制文本 |
| 424 | PropUI | `0x59bc`–`0x59c4` | 8 | 0 | 类方法 disasm 无 `[ecx/esi/edi+0x59bc]`，类 decomp 无 `0x59bc`/十进制文本 |
| 425 | PropUI | `0x631c`–`0x6324` | 8 | 0 | 类方法 disasm 无 `[ecx/esi/edi+0x631c]`，类 decomp 无 `0x631c`/十进制文本 |
| 426 | PropUI | `0x63bc`–`0x63c4` | 8 | 0 | 类方法 disasm 无 `[ecx/esi/edi+0x63bc]`，类 decomp 无 `0x63bc`/十进制文本 |
| 427 | PropUI | `0x645c`–`0x6464` | 8 | 0 | 类方法 disasm 无 `[ecx/esi/edi+0x645c]`，类 decomp 无 `0x645c`/十进制文本 |
| 428 | PropUI | `0x6d10`–`0x6d18` | 8 | 0 | 类方法 disasm 无 `[ecx/esi/edi+0x6d10]`，类 decomp 无 `0x6d10`/十进制文本 |
| 429 | PropUI | `0x6db0`–`0x6db8` | 8 | 0 | 类方法 disasm 无 `[ecx/esi/edi+0x6db0]`，类 decomp 无 `0x6db0`/十进制文本 |
| 430 | PropUI | `0x6e50`–`0x6e58` | 8 | 0 | 类方法 disasm 无 `[ecx/esi/edi+0x6e50]`，类 decomp 无 `0x6e50`/十进制文本 |
| 431 | PropUI | `0x6ef0`–`0x6ef8` | 8 | 0 | 类方法 disasm 无 `[ecx/esi/edi+0x6ef0]`，类 decomp 无 `0x6ef0`/十进制文本 |
| 432 | PropUI | `0x6fa0`–`0x6fa8` | 8 | 0 | 类方法 disasm 无 `[ecx/esi/edi+0x6fa0]`，类 decomp 无 `0x6fa0`/十进制文本 |
| 433 | ProtectPanel | `0xe0`–`0xe8` | 8 | 32 | 类方法 disasm 无 `[ecx/esi/edi+0xe0]`，类 decomp 无 `0xe0`/十进制文本 |
| 434 | RoleCamera | `0x1d8`–`0x1e0` | 8 | 7 | 类方法 disasm 无 `[ecx/esi/edi+0x1d8]`，类 decomp 无 `0x1d8`/十进制文本 |
| 435 | RoleCamera | `0x1ec`–`0x1f4` | 8 | 8 | 类方法 disasm 无 `[ecx/esi/edi+0x1ec]`，类 decomp 无 `0x1ec`/十进制文本 |
| 436 | RoleCamera | `0x1f8`–`0x200` | 8 | 6 | 类方法 disasm 无 `[ecx/esi/edi+0x1f8]`，类 decomp 无 `0x1f8`/十进制文本 |
| 437 | RoleSystem | `0x174`–`0x17c` | 8 | 13 | 类方法 disasm 无 `[ecx/esi/edi+0x174]`，类 decomp 无 `0x174`/十进制文本 |
| 438 | ScriptSystem | `0x508`–`0x510` | 8 | 2 | 类方法 disasm 无 `[ecx/esi/edi+0x508]`，类 decomp 无 `0x508`/十进制文本 |
| 439 | ScriptSystemData | `0xdbc`–`0xdc4` | 8 | 0 | 类方法 disasm 无 `[ecx/esi/edi+0xdbc]`，类 decomp 无 `0xdbc`/十进制文本 |
| 440 | ScriptSystemData | `0xddc`–`0xde4` | 8 | 0 | 类方法 disasm 无 `[ecx/esi/edi+0xddc]`，类 decomp 无 `0xddc`/十进制文本 |
| 441 | ScriptSystemData | `0xf38`–`0xf40` | 8 | 0 | 类方法 disasm 无 `[ecx/esi/edi+0xf38]`，类 decomp 无 `0xf38`/十进制文本 |
| 442 | ScriptSystemData | `0xf9c`–`0xfa4` | 8 | 0 | 类方法 disasm 无 `[ecx/esi/edi+0xf9c]`，类 decomp 无 `0xf9c`/十进制文本 |
| 443 | ScriptSystemData | `0xff8`–`0x1000` | 8 | 5 | 类方法 disasm 无 `[ecx/esi/edi+0xff8]`，类 decomp 无 `0xff8`/十进制文本 |
| 444 | TaskBookUI | `0x1a0`–`0x1a8` | 8 | 7 | 类方法 disasm 无 `[ecx/esi/edi+0x1a0]`，类 decomp 无 `0x1a0`/十进制文本 |
| 445 | TaskBookUI | `0x240`–`0x248` | 8 | 16 | 类方法 disasm 无 `[ecx/esi/edi+0x240]`，类 decomp 无 `0x240`/十进制文本 |
| 446 | TaskBookUI | `0x2e0`–`0x2e8` | 8 | 12 | 类方法 disasm 无 `[ecx/esi/edi+0x2e0]`，类 decomp 无 `0x2e0`/十进制文本 |
| 447 | TaskBookUI | `0x474`–`0x47c` | 8 | 4 | 类方法 disasm 无 `[ecx/esi/edi+0x474]`，类 decomp 无 `0x474`/十进制文本 |
| 448 | TaskBookUI | `0xfd4`–`0xfdc` | 8 | 0 | 类方法 disasm 无 `[ecx/esi/edi+0xfd4]`，类 decomp 无 `0xfd4`/十进制文本 |
| 449 | TaskBookUI | `0x21c68`–`0x21c70` | 8 | 0 | 类方法 disasm 无 `[ecx/esi/edi+0x21c68]`，类 decomp 无 `0x21c68`/十进制文本 |
| 450 | TaskBookUI | `0x21d08`–`0x21d10` | 8 | 0 | 类方法 disasm 无 `[ecx/esi/edi+0x21d08]`，类 decomp 无 `0x21d08`/十进制文本 |
| 451 | TaskBookUI | `0x229c0`–`0x229c8` | 8 | 0 | 类方法 disasm 无 `[ecx/esi/edi+0x229c0]`，类 decomp 无 `0x229c0`/十进制文本 |
| 452 | TaskBookUI | `0x22a60`–`0x22a68` | 8 | 0 | 类方法 disasm 无 `[ecx/esi/edi+0x22a60]`，类 decomp 无 `0x22a60`/十进制文本 |
| 453 | TaskBookUI | `0x22c74`–`0x22c7c` | 8 | 0 | 类方法 disasm 无 `[ecx/esi/edi+0x22c74]`，类 decomp 无 `0x22c74`/十进制文本 |
| 454 | TaskBookUI | `0x22d14`–`0x22d1c` | 8 | 0 | 类方法 disasm 无 `[ecx/esi/edi+0x22d14]`，类 decomp 无 `0x22d14`/十进制文本 |
| 455 | TaskBookUI | `0x22db4`–`0x22dbc` | 8 | 0 | 类方法 disasm 无 `[ecx/esi/edi+0x22db4]`，类 decomp 无 `0x22db4`/十进制文本 |
| 456 | TaskBookUI | `0x22e54`–`0x22e5c` | 8 | 0 | 类方法 disasm 无 `[ecx/esi/edi+0x22e54]`，类 decomp 无 `0x22e54`/十进制文本 |
| 457 | TaskBookUI | `0x22ef4`–`0x22efc` | 8 | 0 | 类方法 disasm 无 `[ecx/esi/edi+0x22ef4]`，类 decomp 无 `0x22ef4`/十进制文本 |
| 458 | TaskBookUI | `0x22f94`–`0x22f9c` | 8 | 0 | 类方法 disasm 无 `[ecx/esi/edi+0x22f94]`，类 decomp 无 `0x22f94`/十进制文本 |
| 459 | TaskBookUI | `0x23034`–`0x2303c` | 8 | 0 | 类方法 disasm 无 `[ecx/esi/edi+0x23034]`，类 decomp 无 `0x23034`/十进制文本 |
| 460 | UIGameFrm | `0xf8`–`0x100` | 8 | 29 | 类方法 disasm 无 `[ecx/esi/edi+0xf8]`，类 decomp 无 `0xf8`/十进制文本 |
| 461 | UIRoleSelectDialog | `0x24c`–`0x254` | 8 | 11 | 类方法 disasm 无 `[ecx/esi/edi+0x24c]`，类 decomp 无 `0x24c`/十进制文本 |
| 462 | UITitle_BBTY | `0x200`–`0x208` | 8 | 70 | 类方法 disasm 无 `[ecx/esi/edi+0x200]`，类 decomp 无 `0x200`/十进制文本 |
| 463 | UITitle_BBTY | `0x2a0`–`0x2a8` | 8 | 4 | 类方法 disasm 无 `[ecx/esi/edi+0x2a0]`，类 decomp 无 `0x2a0`/十进制文本 |
| 464 | UITitle_BBTY | `0x900`–`0x908` | 8 | 2 | 类方法 disasm 无 `[ecx/esi/edi+0x900]`，类 decomp 无 `0x900`/十进制文本 |
| 465 | UITitle_BBTY | `0x9a0`–`0x9a8` | 8 | 1 | 类方法 disasm 无 `[ecx/esi/edi+0x9a0]`，类 decomp 无 `0x9a0`/十进制文本 |
| 466 | UITitle_BBTY | `0xa40`–`0xa48` | 8 | 1 | 类方法 disasm 无 `[ecx/esi/edi+0xa40]`，类 decomp 无 `0xa40`/十进制文本 |
| 467 | UITitle_BBTY | `0xae0`–`0xae8` | 8 | 0 | 类方法 disasm 无 `[ecx/esi/edi+0xae0]`，类 decomp 无 `0xae0`/十进制文本 |
| 468 | UITitle_BBTY | `0xb80`–`0xb88` | 8 | 0 | 类方法 disasm 无 `[ecx/esi/edi+0xb80]`，类 decomp 无 `0xb80`/十进制文本 |
| 469 | UITitle_QCYM | `0x1f0`–`0x1f8` | 8 | 8 | 类方法 disasm 无 `[ecx/esi/edi+0x1f0]`，类 decomp 无 `0x1f0`/十进制文本 |
| 470 | UITitle_QCYM | `0x290`–`0x298` | 8 | 29 | 类方法 disasm 无 `[ecx/esi/edi+0x290]`，类 decomp 无 `0x290`/十进制文本 |
| 471 | UITitle_QCYM | `0x330`–`0x338` | 8 | 4 | 类方法 disasm 无 `[ecx/esi/edi+0x330]`，类 decomp 无 `0x330`/十进制文本 |
| 472 | UITitle_QCYM | `0x3d0`–`0x3d8` | 8 | 0 | 类方法 disasm 无 `[ecx/esi/edi+0x3d0]`，类 decomp 无 `0x3d0`/十进制文本 |
| 473 | UITitle_QCYM | `0x470`–`0x478` | 8 | 9 | 类方法 disasm 无 `[ecx/esi/edi+0x470]`，类 decomp 无 `0x470`/十进制文本 |
| 474 | UITitle_QCYM | `0x510`–`0x518` | 8 | 3 | 类方法 disasm 无 `[ecx/esi/edi+0x510]`，类 decomp 无 `0x510`/十进制文本 |
| 475 | UITitle_XJTM | `0xf8`–`0x100` | 8 | 29 | 类方法 disasm 无 `[ecx/esi/edi+0xf8]`，类 decomp 无 `0xf8`/十进制文本 |
| 476 | UITitle_XJTM | `0x198`–`0x1a0` | 8 | 15 | 类方法 disasm 无 `[ecx/esi/edi+0x198]`，类 decomp 无 `0x198`/十进制文本 |
| 477 | UITitle_XJTM | `0x2d8`–`0x2e0` | 8 | 3 | 类方法 disasm 无 `[ecx/esi/edi+0x2d8]`，类 decomp 无 `0x2d8`/十进制文本 |
| 478 | UITitle_XJTM | `0x378`–`0x380` | 8 | 8 | 类方法 disasm 无 `[ecx/esi/edi+0x378]`，类 decomp 无 `0x378`/十进制文本 |
| 479 | UITitle_XJTM | `0x418`–`0x420` | 8 | 16 | 类方法 disasm 无 `[ecx/esi/edi+0x418]`，类 decomp 无 `0x418`/十进制文本 |
| 480 | UITitle_XJTM | `0x654`–`0x65c` | 8 | 14 | 类方法 disasm 无 `[ecx/esi/edi+0x654]`，类 decomp 无 `0x654`/十进制文本 |
| 481 | UITitle_XJTM | `0x6f4`–`0x6fc` | 8 | 0 | 类方法 disasm 无 `[ecx/esi/edi+0x6f4]`，类 decomp 无 `0x6f4`/十进制文本 |
| 482 | _Item_List_Info | `0xe0`–`0xe8` | 8 | 32 | 类方法 disasm 无 `[ecx/esi/edi+0xe0]`，类 decomp 无 `0xe0`/十进制文本 |
| 483 | _Item_List_Info | `0x11a8`–`0x11b0` | 8 | 0 | 类方法 disasm 无 `[ecx/esi/edi+0x11a8]`，类 decomp 无 `0x11a8`/十进制文本 |
| 484 | _Item_List_Info | `0x1248`–`0x1250` | 8 | 0 | 类方法 disasm 无 `[ecx/esi/edi+0x1248]`，类 decomp 无 `0x1248`/十进制文本 |
| 485 | _Item_List_Info | `0x12e8`–`0x12f0` | 8 | 0 | 类方法 disasm 无 `[ecx/esi/edi+0x12e8]`，类 decomp 无 `0x12e8`/十进制文本 |
| 486 | gbCamControler | `0x0`–`0x8` | 8 | 2664 | 类方法 disasm 无 `[ecx/esi/edi+0x0]`，类 decomp 无 `0x0`/十进制文本 |
| 487 | gbDropGroup | `0x0`–`0x8` | 8 | 2664 | 类方法 disasm 无 `[ecx/esi/edi+0x0]`，类 decomp 无 `0x0`/十进制文本 |
| 488 | subPARAM | `0x4`–`0xc` | 8 | 1263 | 类方法 disasm 无 `[ecx/esi/edi+0x4]`，类 decomp 无 `0x4`/十进制文本 |
| 489 | subPARAM | `0x10`–`0x18` | 8 | 639 | 类方法 disasm 无 `[ecx/esi/edi+0x10]`，类 decomp 无 `0x10`/十进制文本 |
| 490 | subPARAM | `0x1c`–`0x24` | 8 | 249 | 类方法 disasm 无 `[ecx/esi/edi+0x1c]`，类 decomp 无 `0x1c`/十进制文本 |
| 491 | subPARAM | `0x28`–`0x30` | 8 | 211 | 类方法 disasm 无 `[ecx/esi/edi+0x28]`，类 decomp 无 `0x28`/十进制文本 |
| 492 | subPARAM | `0x34`–`0x3c` | 8 | 125 | 类方法 disasm 无 `[ecx/esi/edi+0x34]`，类 decomp 无 `0x34`/十进制文本 |
| 493 | subPARAM | `0x40`–`0x48` | 8 | 218 | 类方法 disasm 无 `[ecx/esi/edi+0x40]`，类 decomp 无 `0x40`/十进制文本 |
| 494 | tagCombatTimerState | `0x60`–`0x68` | 8 | 124 | 类方法 disasm 无 `[ecx/esi/edi+0x60]`，类 decomp 无 `0x60`/十进制文本 |
| 495 | tagRoleState | `0x250`–`0x258` | 8 | 31 | 类方法 disasm 无 `[ecx/esi/edi+0x250]`，类 decomp 无 `0x250`/十进制文本 |
| 496 | tagStageRoleData | `0x7c`–`0x84` | 8 | 32 | 类方法 disasm 无 `[ecx/esi/edi+0x7c]`，类 decomp 无 `0x7c`/十进制文本 |
| 497 | CameraCtrl | `0x388`–`0x38e` | 6 | 11 | 类方法 disasm 无 `[ecx/esi/edi+0x388]`，类 decomp 无 `0x388`/十进制文本 |
| 498 | ScriptSystemData | `0xf72`–`0xf78` | 6 | 0 | 类方法 disasm 无 `[ecx/esi/edi+0xf72]`，类 decomp 无 `0xf72`/十进制文本 |
| 499 | ScriptSystemData | `0xf7a`–`0xf80` | 6 | 0 | 类方法 disasm 无 `[ecx/esi/edi+0xf7a]`，类 decomp 无 `0xf7a`/十进制文本 |
| 500 | ScriptSystemData | `0xf8a`–`0xf90` | 6 | 0 | 类方法 disasm 无 `[ecx/esi/edi+0xf8a]`，类 decomp 无 `0xf8a`/十进制文本 |
| 501 | ScriptSystemData | `0xfda`–`0xfe0` | 6 | 0 | 类方法 disasm 无 `[ecx/esi/edi+0xfda]`，类 decomp 无 `0xfda`/十进制文本 |
| 502 | ARC_PlayerAtt | `0x358`–`0x35c` | 4 | 5 | 类方法 disasm 无 `[ecx/esi/edi+0x358]`，类 decomp 无 `0x358`/十进制文本 |
| 503 | Actor | `0x30c`–`0x310` | 4 | 5 | 类方法 disasm 无 `[ecx/esi/edi+0x30c]`，类 decomp 无 `0x30c`/十进制文本 |
| 504 | CCBAI | `0xd64`–`0xd68` | 4 | 3 | 类方法 disasm 无 `[ecx/esi/edi+0xd64]`，类 decomp 无 `0xd64`/十进制文本 |
| 505 | CCBAI | `0xe04`–`0xe08` | 4 | 2 | 类方法 disasm 无 `[ecx/esi/edi+0xe04]`，类 decomp 无 `0xe04`/十进制文本 |
| 506 | CCBMagicWindow | `0xcc`–`0xd0` | 4 | 35 | 类方法 disasm 无 `[ecx/esi/edi+0xcc]`，类 decomp 无 `0xcc`/十进制文本 |
| 507 | CCBStageCam | `0x2c4`–`0x2c8` | 4 | 8 | 类方法 disasm 无 `[ecx/esi/edi+0x2c4]`，类 decomp 无 `0x2c4`/十进制文本 |
| 508 | CCBStageRole | `0x1ec`–`0x1f0` | 4 | 8 | 类方法 disasm 无 `[ecx/esi/edi+0x1ec]`，类 decomp 无 `0x1ec`/十进制文本 |
| 509 | CCBStageRole | `0x1abc`–`0x1ac0` | 4 | 0 | 类方法 disasm 无 `[ecx/esi/edi+0x1abc]`，类 decomp 无 `0x1abc`/十进制文本 |
| 510 | CCBStageScene | `0x374`–`0x378` | 4 | 13 | 类方法 disasm 无 `[ecx/esi/edi+0x374]`，类 decomp 无 `0x374`/十进制文本 |
| 511 | CCBTaskGroup | `0xc`–`0x10` | 4 | 585 | 类方法 disasm 无 `[ecx/esi/edi+0xc]`，类 decomp 无 `0xc`/十进制文本 |
| 512 | CCBTaskSlot | `0x14`–`0x18` | 4 | 478 | 类方法 disasm 无 `[ecx/esi/edi+0x14]`，类 decomp 无 `0x14`/十进制文本 |
| 513 | CCBUI | `0x4b4`–`0x4b8` | 4 | 0 | 类方法 disasm 无 `[ecx/esi/edi+0x4b4]`，类 decomp 无 `0x4b4`/十进制文本 |
| 514 | CEffBase | `0x0`–`0x4` | 4 | 2664 | 类方法 disasm 无 `[ecx/esi/edi+0x0]`，类 decomp 无 `0x0`/十进制文本 |
| 515 | CPolicy | `0x0`–`0x4` | 4 | 2664 | 类方法 disasm 无 `[ecx/esi/edi+0x0]`，类 decomp 无 `0x0`/十进制文本 |
| 516 | CScreenMode | `0x74`–`0x78` | 4 | 59 | 类方法 disasm 无 `[ecx/esi/edi+0x74]`，类 decomp 无 `0x74`/十进制文本 |
| 517 | CScreenMode | `0x9c`–`0xa0` | 4 | 75 | 类方法 disasm 无 `[ecx/esi/edi+0x9c]`，类 decomp 无 `0x9c`/十进制文本 |
| 518 | CScreenMode | `0xbc`–`0xc0` | 4 | 33 | 类方法 disasm 无 `[ecx/esi/edi+0xbc]`，类 decomp 无 `0xbc`/十进制文本 |
| 519 | CScreenMode | `0xc8`–`0xcc` | 4 | 78 | 类方法 disasm 无 `[ecx/esi/edi+0xc8]`，类 decomp 无 `0xc8`/十进制文本 |
| 520 | CScreenMode | `0xa2c`–`0xa30` | 4 | 2 | 类方法 disasm 无 `[ecx/esi/edi+0xa2c]`，类 decomp 无 `0xa2c`/十进制文本 |
| 521 | CTaskTpl | `0x0`–`0x4` | 4 | 2664 | 类方法 disasm 无 `[ecx/esi/edi+0x0]`，类 decomp 无 `0x0`/十进制文本 |
| 522 | CTaskTpl_tagEffTaskParam_CEffAction | `0x0`–`0x4` | 4 | 2664 | 类方法 disasm 无 `[ecx/esi/edi+0x0]`，类 decomp 无 `0x0`/十进制文本 |
| 523 | CTaskTpl_tagEffTaskParam_CEffAudio | `0x0`–`0x4` | 4 | 2664 | 类方法 disasm 无 `[ecx/esi/edi+0x0]`，类 decomp 无 `0x0`/十进制文本 |
| 524 | CTaskTpl_tagEffTaskParam_CEffBink | `0x0`–`0x4` | 4 | 2664 | 类方法 disasm 无 `[ecx/esi/edi+0x0]`，类 decomp 无 `0x0`/十进制文本 |
| 525 | CTaskTpl_tagEffTaskParam_CEffCallBack | `0x0`–`0x4` | 4 | 2664 | 类方法 disasm 无 `[ecx/esi/edi+0x0]`，类 decomp 无 `0x0`/十进制文本 |
| 526 | CTaskTpl_tagEffTaskParam_CEffCamera | `0x0`–`0x4` | 4 | 2664 | 类方法 disasm 无 `[ecx/esi/edi+0x0]`，类 decomp 无 `0x0`/十进制文本 |
| 527 | CTaskTpl_tagEffTaskParam_CEffCustomShape | `0x0`–`0x4` | 4 | 2664 | 类方法 disasm 无 `[ecx/esi/edi+0x0]`，类 decomp 无 `0x0`/十进制文本 |
| 528 | CTaskTpl_tagEffTaskParam_CEffCylinder | `0x0`–`0x4` | 4 | 2664 | 类方法 disasm 无 `[ecx/esi/edi+0x0]`，类 decomp 无 `0x0`/十进制文本 |
| 529 | CTaskTpl_tagEffTaskParam_CEffExplosive | `0x0`–`0x4` | 4 | 2664 | 类方法 disasm 无 `[ecx/esi/edi+0x0]`，类 decomp 无 `0x0`/十进制文本 |
| 530 | CTaskTpl_tagEffTaskParam_CEffGrid | `0x0`–`0x4` | 4 | 2664 | 类方法 disasm 无 `[ecx/esi/edi+0x0]`，类 decomp 无 `0x0`/十进制文本 |
| 531 | CTaskTpl_tagEffTaskParam_CEffMeteor | `0x0`–`0x4` | 4 | 2664 | 类方法 disasm 无 `[ecx/esi/edi+0x0]`，类 decomp 无 `0x0`/十进制文本 |
| 532 | CTaskTpl_tagEffTaskParam_CEffModel | `0x0`–`0x4` | 4 | 2664 | 类方法 disasm 无 `[ecx/esi/edi+0x0]`，类 decomp 无 `0x0`/十进制文本 |
| 533 | CTaskTpl_tagEffTaskParam_CEffQuad | `0x0`–`0x4` | 4 | 2664 | 类方法 disasm 无 `[ecx/esi/edi+0x0]`，类 decomp 无 `0x0`/十进制文本 |
| 534 | CTaskTpl_tagEffTaskParam_CEffQuake | `0x0`–`0x4` | 4 | 2664 | 类方法 disasm 无 `[ecx/esi/edi+0x0]`，类 decomp 无 `0x0`/十进制文本 |
| 535 | CTaskTpl_tagEffTaskParam_CEffSParticle | `0x0`–`0x4` | 4 | 2664 | 类方法 disasm 无 `[ecx/esi/edi+0x0]`，类 decomp 无 `0x0`/十进制文本 |
| 536 | CTaskTpl_tagEffTaskParam_CEffShock | `0x0`–`0x4` | 4 | 2664 | 类方法 disasm 无 `[ecx/esi/edi+0x0]`，类 decomp 无 `0x0`/十进制文本 |
| 537 | CTaskTpl_tagEffTaskParam_CEffTemplate | `0x0`–`0x4` | 4 | 2664 | 类方法 disasm 无 `[ecx/esi/edi+0x0]`，类 decomp 无 `0x0`/十进制文本 |
| 538 | CTaskTpl_tagEffTaskParam_CEffTime | `0x0`–`0x4` | 4 | 2664 | 类方法 disasm 无 `[ecx/esi/edi+0x0]`，类 decomp 无 `0x0`/十进制文本 |
| 539 | CTaskTpl_tagEffTaskParam_CEffgbParticle | `0x0`–`0x4` | 4 | 2664 | 类方法 disasm 无 `[ecx/esi/edi+0x0]`，类 decomp 无 `0x0`/十进制文本 |
| 540 | Camera | `0x7c`–`0x80` | 4 | 32 | 类方法 disasm 无 `[ecx/esi/edi+0x7c]`，类 decomp 无 `0x7c`/十进制文本 |
| 541 | Camera | `0x94`–`0x98` | 4 | 103 | 类方法 disasm 无 `[ecx/esi/edi+0x94]`，类 decomp 无 `0x94`/十进制文本 |
| 542 | Camera | `0x9c`–`0xa0` | 4 | 75 | 类方法 disasm 无 `[ecx/esi/edi+0x9c]`，类 decomp 无 `0x9c`/十进制文本 |
| 543 | CameraCtrl | `0x1c0`–`0x1c4` | 4 | 8 | 类方法 disasm 无 `[ecx/esi/edi+0x1c0]`，类 decomp 无 `0x1c0`/十进制文本 |
| 544 | CameraCtrl | `0x230`–`0x234` | 4 | 7 | 类方法 disasm 无 `[ecx/esi/edi+0x230]`，类 decomp 无 `0x230`/十进制文本 |
| 545 | CameraCtrl | `0x24c`–`0x250` | 4 | 11 | 类方法 disasm 无 `[ecx/esi/edi+0x24c]`，类 decomp 无 `0x24c`/十进制文本 |
| 546 | CameraCtrl | `0x398`–`0x39c` | 4 | 8 | 类方法 disasm 无 `[ecx/esi/edi+0x398]`，类 decomp 无 `0x398`/十进制文本 |
| 547 | Collide_Ray | `0x0`–`0x4` | 4 | 2664 | 类方法 disasm 无 `[ecx/esi/edi+0x0]`，类 decomp 无 `0x0`/十进制文本 |
| 548 | EffObjectPool | `0x24`–`0x28` | 4 | 215 | 类方法 disasm 无 `[ecx/esi/edi+0x24]`，类 decomp 无 `0x24`/十进制文本 |
| 549 | GlowObj | `0x0`–`0x4` | 4 | 2664 | 类方法 disasm 无 `[ecx/esi/edi+0x0]`，类 decomp 无 `0x0`/十进制文本 |
| 550 | HeadMsg | `0x0`–`0x4` | 4 | 2664 | 类方法 disasm 无 `[ecx/esi/edi+0x0]`，类 decomp 无 `0x0`/十进制文本 |
| 551 | JusticeBookUI | `0x1814`–`0x1818` | 4 | 0 | 类方法 disasm 无 `[ecx/esi/edi+0x1814]`，类 decomp 无 `0x1814`/十进制文本 |
| 552 | JusticeBookUI | `0x1a0c`–`0x1a10` | 4 | 0 | 类方法 disasm 无 `[ecx/esi/edi+0x1a0c]`，类 decomp 无 `0x1a0c`/十进制文本 |
| 553 | JusticeBookUI | `0x1b08`–`0x1b0c` | 4 | 1 | 类方法 disasm 无 `[ecx/esi/edi+0x1b08]`，类 decomp 无 `0x1b08`/十进制文本 |
| 554 | JusticeBookUI | `0x1c04`–`0x1c08` | 4 | 0 | 类方法 disasm 无 `[ecx/esi/edi+0x1c04]`，类 decomp 无 `0x1c04`/十进制文本 |
| 555 | JusticeBookUI | `0x1d00`–`0x1d04` | 4 | 0 | 类方法 disasm 无 `[ecx/esi/edi+0x1d00]`，类 decomp 无 `0x1d00`/十进制文本 |
| 556 | JusticeBookUI | `0x1dfc`–`0x1e00` | 4 | 0 | 类方法 disasm 无 `[ecx/esi/edi+0x1dfc]`，类 decomp 无 `0x1dfc`/十进制文本 |
| 557 | JusticeBookUI | `0x1ef8`–`0x1efc` | 4 | 0 | 类方法 disasm 无 `[ecx/esi/edi+0x1ef8]`，类 decomp 无 `0x1ef8`/十进制文本 |
| 558 | JusticeBookUI | `0x1ff4`–`0x1ff8` | 4 | 0 | 类方法 disasm 无 `[ecx/esi/edi+0x1ff4]`，类 decomp 无 `0x1ff4`/十进制文本 |
| 559 | JusticeBookUI | `0x20f0`–`0x20f4` | 4 | 0 | 类方法 disasm 无 `[ecx/esi/edi+0x20f0]`，类 decomp 无 `0x20f0`/十进制文本 |
| 560 | JusticeBookUI | `0x21ec`–`0x21f0` | 4 | 0 | 类方法 disasm 无 `[ecx/esi/edi+0x21ec]`，类 decomp 无 `0x21ec`/十进制文本 |
| 561 | JusticeBookUI | `0x22e8`–`0x22ec` | 4 | 0 | 类方法 disasm 无 `[ecx/esi/edi+0x22e8]`，类 decomp 无 `0x22e8`/十进制文本 |
| 562 | JusticeBookUI | `0x31cc`–`0x31d0` | 4 | 1 | 类方法 disasm 无 `[ecx/esi/edi+0x31cc]`，类 decomp 无 `0x31cc`/十进制文本 |
| 563 | JusticeBookUI | `0x3728`–`0x372c` | 4 | 0 | 类方法 disasm 无 `[ecx/esi/edi+0x3728]`，类 decomp 无 `0x3728`/十进制文本 |
| 564 | LineupComp | `0x74`–`0x78` | 4 | 59 | 类方法 disasm 无 `[ecx/esi/edi+0x74]`，类 decomp 无 `0x74`/十进制文本 |
| 565 | Object | `0x0`–`0x4` | 4 | 2664 | 类方法 disasm 无 `[ecx/esi/edi+0x0]`，类 decomp 无 `0x0`/十进制文本 |
| 566 | PAL3 | `0x6a4`–`0x6a8` | 4 | 0 | 类方法 disasm 无 `[ecx/esi/edi+0x6a4]`，类 decomp 无 `0x6a4`/十进制文本 |
| 567 | PalScript | `0x120`–`0x124` | 4 | 13 | 类方法 disasm 无 `[ecx/esi/edi+0x120]`，类 decomp 无 `0x120`/十进制文本 |
| 568 | PalScript | `0x50c`–`0x510` | 4 | 1 | 类方法 disasm 无 `[ecx/esi/edi+0x50c]`，类 decomp 无 `0x50c`/十进制文本 |
| 569 | PalScriptFadeInTimer | `0xc`–`0x10` | 4 | 585 | 类方法 disasm 无 `[ecx/esi/edi+0xc]`，类 decomp 无 `0xc`/十进制文本 |
| 570 | PalScriptFadeOutTimer | `0xc`–`0x10` | 4 | 585 | 类方法 disasm 无 `[ecx/esi/edi+0xc]`，类 decomp 无 `0xc`/十进制文本 |
| 571 | PalScriptMgr | `0xb8`–`0xbc` | 4 | 34 | 类方法 disasm 无 `[ecx/esi/edi+0xb8]`，类 decomp 无 `0xb8`/十进制文本 |
| 572 | PalScriptMgr | `0xc8`–`0xcc` | 4 | 78 | 类方法 disasm 无 `[ecx/esi/edi+0xc8]`，类 decomp 无 `0xc8`/十进制文本 |
| 573 | PalScriptMgr | `0x124`–`0x128` | 4 | 11 | 类方法 disasm 无 `[ecx/esi/edi+0x124]`，类 decomp 无 `0x124`/十进制文本 |
| 574 | PalScriptMgr | `0x1a4`–`0x1a8` | 4 | 13 | 类方法 disasm 无 `[ecx/esi/edi+0x1a4]`，类 decomp 无 `0x1a4`/十进制文本 |
| 575 | PalScriptMgr | `0x77c`–`0x780` | 4 | 2 | 类方法 disasm 无 `[ecx/esi/edi+0x77c]`，类 decomp 无 `0x77c`/十进制文本 |
| 576 | PalScriptMgr | `0x944`–`0x948` | 4 | 0 | 类方法 disasm 无 `[ecx/esi/edi+0x944]`，类 decomp 无 `0x944`/十进制文本 |
| 577 | PalScriptMgr | `0x210c`–`0x2110` | 4 | 0 | 类方法 disasm 无 `[ecx/esi/edi+0x210c]`，类 decomp 无 `0x210c`/十进制文本 |
| 578 | PalScriptSlotStateOverlay | `0x1d8`–`0x1dc` | 4 | 7 | 类方法 disasm 无 `[ecx/esi/edi+0x1d8]`，类 decomp 无 `0x1d8`/十进制文本 |
| 579 | PlayerAtts | `0xc8`–`0xcc` | 4 | 78 | 类方法 disasm 无 `[ecx/esi/edi+0xc8]`，类 decomp 无 `0xc8`/十进制文本 |
| 580 | PlayerMgr | `0x0`–`0x4` | 4 | 2664 | 类方法 disasm 无 `[ecx/esi/edi+0x0]`，类 decomp 无 `0x0`/十进制文本 |
| 581 | PropUI | `0x25c`–`0x260` | 4 | 7 | 类方法 disasm 无 `[ecx/esi/edi+0x25c]`，类 decomp 无 `0x25c`/十进制文本 |
| 582 | PropUI | `0x364c`–`0x3650` | 4 | 1 | 类方法 disasm 无 `[ecx/esi/edi+0x364c]`，类 decomp 无 `0x364c`/十进制文本 |
| 583 | PropUI | `0x477c`–`0x4780` | 4 | 0 | 类方法 disasm 无 `[ecx/esi/edi+0x477c]`，类 decomp 无 `0x477c`/十进制文本 |
| 584 | ProtectPanel | `0x1e0`–`0x1e4` | 4 | 12 | 类方法 disasm 无 `[ecx/esi/edi+0x1e0]`，类 decomp 无 `0x1e0`/十进制文本 |
| 585 | RoleCamera | `0x178`–`0x17c` | 4 | 35 | 类方法 disasm 无 `[ecx/esi/edi+0x178]`，类 decomp 无 `0x178`/十进制文本 |
| 586 | RoleCamera | `0x1d0`–`0x1d4` | 4 | 11 | 类方法 disasm 无 `[ecx/esi/edi+0x1d0]`，类 decomp 无 `0x1d0`/十进制文本 |
| 587 | RoleSystem | `0xd4`–`0xd8` | 4 | 27 | 类方法 disasm 无 `[ecx/esi/edi+0xd4]`，类 decomp 无 `0xd4`/十进制文本 |
| 588 | RoleSystem | `0x620`–`0x624` | 4 | 0 | 类方法 disasm 无 `[ecx/esi/edi+0x620]`，类 decomp 无 `0x620`/十进制文本 |
| 589 | RoleSystem | `0xb94`–`0xb98` | 4 | 0 | 类方法 disasm 无 `[ecx/esi/edi+0xb94]`，类 decomp 无 `0xb94`/十进制文本 |
| 590 | RoleSystem | `0xffc`–`0x1000` | 4 | 0 | 类方法 disasm 无 `[ecx/esi/edi+0xffc]`，类 decomp 无 `0xffc`/十进制文本 |
| 591 | RoleSystem | `0x1180`–`0x1184` | 4 | 0 | 类方法 disasm 无 `[ecx/esi/edi+0x1180]`，类 decomp 无 `0x1180`/十进制文本 |
| 592 | RoleSystemTeamSlotOverlay | `0x0`–`0x4` | 4 | 2664 | 类方法 disasm 无 `[ecx/esi/edi+0x0]`，类 decomp 无 `0x0`/十进制文本 |
| 593 | SceneMap | `0x0`–`0x4` | 4 | 2664 | 类方法 disasm 无 `[ecx/esi/edi+0x0]`，类 decomp 无 `0x0`/十进制文本 |
| 594 | ScreenEffectRingNode | `0xac`–`0xb0` | 4 | 39 | 类方法 disasm 无 `[ecx/esi/edi+0xac]`，类 decomp 无 `0xac`/十进制文本 |
| 595 | ScriptSystem | `0xac`–`0xb0` | 4 | 39 | 类方法 disasm 无 `[ecx/esi/edi+0xac]`，类 decomp 无 `0xac`/十进制文本 |
| 596 | ScriptSystem | `0xcc`–`0xd0` | 4 | 35 | 类方法 disasm 无 `[ecx/esi/edi+0xcc]`，类 decomp 无 `0xcc`/十进制文本 |
| 597 | ScriptSystemData | `0xd40`–`0xd44` | 4 | 0 | 类方法 disasm 无 `[ecx/esi/edi+0xd40]`，类 decomp 无 `0xd40`/十进制文本 |
| 598 | ScriptSystemData | `0xd70`–`0xd74` | 4 | 0 | 类方法 disasm 无 `[ecx/esi/edi+0xd70]`，类 decomp 无 `0xd70`/十进制文本 |
| 599 | ScriptSystemData | `0xd90`–`0xd94` | 4 | 0 | 类方法 disasm 无 `[ecx/esi/edi+0xd90]`，类 decomp 无 `0xd90`/十进制文本 |
| 600 | ScriptSystemData | `0xdc8`–`0xdcc` | 4 | 0 | 类方法 disasm 无 `[ecx/esi/edi+0xdc8]`，类 decomp 无 `0xdc8`/十进制文本 |
| 601 | ScriptSystemData | `0xdd0`–`0xdd4` | 4 | 0 | 类方法 disasm 无 `[ecx/esi/edi+0xdd0]`，类 decomp 无 `0xdd0`/十进制文本 |
| 602 | ScriptSystemData | `0xde8`–`0xdec` | 4 | 14 | 类方法 disasm 无 `[ecx/esi/edi+0xde8]`，类 decomp 无 `0xde8`/十进制文本 |
| 603 | ScriptSystemData | `0xf0c`–`0xf10` | 4 | 0 | 类方法 disasm 无 `[ecx/esi/edi+0xf0c]`，类 decomp 无 `0xf0c`/十进制文本 |
| 604 | ScriptSystemData | `0xf1c`–`0xf20` | 4 | 1 | 类方法 disasm 无 `[ecx/esi/edi+0xf1c]`，类 decomp 无 `0xf1c`/十进制文本 |
| 605 | ScriptSystemData | `0xf2c`–`0xf30` | 4 | 0 | 类方法 disasm 无 `[ecx/esi/edi+0xf2c]`，类 decomp 无 `0xf2c`/十进制文本 |
| 606 | ScriptSystemData | `0xfec`–`0xff0` | 4 | 0 | 类方法 disasm 无 `[ecx/esi/edi+0xfec]`，类 decomp 无 `0xfec`/十进制文本 |
| 607 | SkyBox | `0x0`–`0x4` | 4 | 2664 | 类方法 disasm 无 `[ecx/esi/edi+0x0]`，类 decomp 无 `0x0`/十进制文本 |
| 608 | TaskMgr | `0x0`–`0x4` | 4 | 2664 | 类方法 disasm 无 `[ecx/esi/edi+0x0]`，类 decomp 无 `0x0`/十进制文本 |
| 609 | TextureLib | `0x38`–`0x3c` | 4 | 119 | 类方法 disasm 无 `[ecx/esi/edi+0x38]`，类 decomp 无 `0x38`/十进制文本 |
| 610 | TextureLib | `0x154`–`0x158` | 4 | 11 | 类方法 disasm 无 `[ecx/esi/edi+0x154]`，类 decomp 无 `0x154`/十进制文本 |
| 611 | TextureLib | `0x1a4`–`0x1a8` | 4 | 13 | 类方法 disasm 无 `[ecx/esi/edi+0x1a4]`，类 decomp 无 `0x1a4`/十进制文本 |
| 612 | ThrowInfo | `0x8`–`0xc` | 4 | 747 | 类方法 disasm 无 `[ecx/esi/edi+0x8]`，类 decomp 无 `0x8`/十进制文本 |
| 613 | UIAnimateCtrlEX | `0x2e8`–`0x2ec` | 4 | 6 | 类方法 disasm 无 `[ecx/esi/edi+0x2e8]`，类 decomp 无 `0x2e8`/十进制文本 |
| 614 | UIGameFrm | `0x26c`–`0x270` | 4 | 20 | 类方法 disasm 无 `[ecx/esi/edi+0x26c]`，类 decomp 无 `0x26c`/十进制文本 |
| 615 | UIScenePanel | `0x2b68`–`0x2b6c` | 4 | 0 | 类方法 disasm 无 `[ecx/esi/edi+0x2b68]`，类 decomp 无 `0x2b68`/十进制文本 |
| 616 | UIScenePanel | `0x3640`–`0x3644` | 4 | 0 | 类方法 disasm 无 `[ecx/esi/edi+0x3640]`，类 decomp 无 `0x3640`/十进制文本 |
| 617 | UITitle | `0x252c`–`0x2530` | 4 | 0 | 类方法 disasm 无 `[ecx/esi/edi+0x252c]`，类 decomp 无 `0x252c`/十进制文本 |
| 618 | _ThrowInfo | `0x8`–`0xc` | 4 | 747 | 类方法 disasm 无 `[ecx/esi/edi+0x8]`，类 decomp 无 `0x8`/十进制文本 |
| 619 | gbGfxManager | `0x4`–`0x8` | 4 | 1263 | 类方法 disasm 无 `[ecx/esi/edi+0x4]`，类 decomp 无 `0x4`/十进制文本 |
| 620 | gbKeyControler | `0x0`–`0x4` | 4 | 2664 | 类方法 disasm 无 `[ecx/esi/edi+0x0]`，类 decomp 无 `0x0`/十进制文本 |
| 621 | gbMatrix4 | `0x0`–`0x4` | 4 | 2664 | 类方法 disasm 无 `[ecx/esi/edi+0x0]`，类 decomp 无 `0x0`/十进制文本 |
| 622 | gbOctree | `0x0`–`0x4` | 4 | 2664 | 类方法 disasm 无 `[ecx/esi/edi+0x0]`，类 decomp 无 `0x0`/十进制文本 |
| 623 | gbOctreeNode | `0x0`–`0x4` | 4 | 2664 | 类方法 disasm 无 `[ecx/esi/edi+0x0]`，类 decomp 无 `0x0`/十进制文本 |
| 624 | gbRefObject | `0x0`–`0x4` | 4 | 2664 | 类方法 disasm 无 `[ecx/esi/edi+0x0]`，类 decomp 无 `0x0`/十进制文本 |
| 625 | primitive | `0x0`–`0x4` | 4 | 2664 | 类方法 disasm 无 `[ecx/esi/edi+0x0]`，类 decomp 无 `0x0`/十进制文本 |
| 626 | tag17A7BData | `0x10`–`0x14` | 4 | 639 | 类方法 disasm 无 `[ecx/esi/edi+0x10]`，类 decomp 无 `0x10`/十进制文本 |
| 627 | tag17A7BData | `0x20`–`0x24` | 4 | 368 | 类方法 disasm 无 `[ecx/esi/edi+0x20]`，类 decomp 无 `0x20`/十进制文本 |
| 628 | tagActionCommand | `0x10`–`0x14` | 4 | 639 | 类方法 disasm 无 `[ecx/esi/edi+0x10]`，类 decomp 无 `0x10`/十进制文本 |
| 629 | tagC10Data | `0x8`–`0xc` | 4 | 747 | 类方法 disasm 无 `[ecx/esi/edi+0x8]`，类 decomp 无 `0x8`/十进制文本 |
| 630 | tagCCBStageData | `0x18`–`0x1c` | 4 | 396 | 类方法 disasm 无 `[ecx/esi/edi+0x18]`，类 decomp 无 `0x18`/十进制文本 |
| 631 | tagCCBStageData | `0x24`–`0x28` | 4 | 215 | 类方法 disasm 无 `[ecx/esi/edi+0x24]`，类 decomp 无 `0x24`/十进制文本 |
| 632 | tagCombatTaskData | `0x8`–`0xc` | 4 | 747 | 类方法 disasm 无 `[ecx/esi/edi+0x8]`，类 decomp 无 `0x8`/十进制文本 |
| 633 | tagCombatTimerState | `0x0`–`0x4` | 4 | 2664 | 类方法 disasm 无 `[ecx/esi/edi+0x0]`，类 decomp 无 `0x0`/十进制文本 |
| 634 | tagEffSPSlot | `0x8`–`0xc` | 4 | 747 | 类方法 disasm 无 `[ecx/esi/edi+0x8]`，类 decomp 无 `0x8`/十进制文本 |
| 635 | tagEffSParticleSys | `0x4`–`0x8` | 4 | 1263 | 类方法 disasm 无 `[ecx/esi/edi+0x4]`，类 decomp 无 `0x4`/十进制文本 |
| 636 | tagEffSParticleSys | `0x34`–`0x38` | 4 | 125 | 类方法 disasm 无 `[ecx/esi/edi+0x34]`，类 decomp 无 `0x34`/十进制文本 |
| 637 | tagEffSParticleSys | `0x64`–`0x68` | 4 | 175 | 类方法 disasm 无 `[ecx/esi/edi+0x64]`，类 decomp 无 `0x64`/十进制文本 |
| 638 | tagFormationSceneState | `0x1d8`–`0x1dc` | 4 | 7 | 类方法 disasm 无 `[ecx/esi/edi+0x1d8]`，类 decomp 无 `0x1d8`/十进制文本 |
| 639 | tagRoleActionState | `0x50`–`0x54` | 4 | 216 | 类方法 disasm 无 `[ecx/esi/edi+0x50]`，类 decomp 无 `0x50`/十进制文本 |
| 640 | tagRoleActionState | `0x378`–`0x37c` | 4 | 8 | 类方法 disasm 无 `[ecx/esi/edi+0x378]`，类 decomp 无 `0x378`/十进制文本 |
| 641 | tagRoleTask | `0x5c`–`0x60` | 4 | 84 | 类方法 disasm 无 `[ecx/esi/edi+0x5c]`，类 decomp 无 `0x5c`/十进制文本 |
| 642 | tagRoleTaskData | `0x4`–`0x8` | 4 | 1263 | 类方法 disasm 无 `[ecx/esi/edi+0x4]`，类 decomp 无 `0x4`/十进制文本 |
| 643 | tagRoleTaskData | `0xc`–`0x10` | 4 | 585 | 类方法 disasm 无 `[ecx/esi/edi+0xc]`，类 decomp 无 `0xc`/十进制文本 |
| 644 | tagRoleTaskData | `0x14`–`0x18` | 4 | 478 | 类方法 disasm 无 `[ecx/esi/edi+0x14]`，类 decomp 无 `0x14`/十进制文本 |
| 645 | tagScriptPtrQuad | `0x90`–`0x94` | 4 | 38 | 类方法 disasm 无 `[ecx/esi/edi+0x90]`，类 decomp 无 `0x90`/十进制文本 |
| 646 | tagScriptPtrQuad | `0x9c`–`0xa0` | 4 | 75 | 类方法 disasm 无 `[ecx/esi/edi+0x9c]`，类 decomp 无 `0x9c`/十进制文本 |
| 647 | tagThread | `0x54`–`0x58` | 4 | 102 | 类方法 disasm 无 `[ecx/esi/edi+0x54]`，类 decomp 无 `0x54`/十进制文本 |
| 648 | tagUITask | `0x44`–`0x48` | 4 | 170 | 类方法 disasm 无 `[ecx/esi/edi+0x44]`，类 decomp 无 `0x44`/十进制文本 |
| 649 | tagVAF | `0x4`–`0x8` | 4 | 1263 | 类方法 disasm 无 `[ecx/esi/edi+0x4]`，类 decomp 无 `0x4`/十进制文本 |
| 650 | PalScript | `0xf1`–`0xf4` | 3 | 6 | 类方法 disasm 无 `[ecx/esi/edi+0xf1]`，类 decomp 无 `0xf1`/十进制文本 |
| 651 | PalScriptMgr | `0xce9`–`0xcec` | 3 | 0 | 类方法 disasm 无 `[ecx/esi/edi+0xce9]`，类 decomp 无 `0xce9`/十进制文本 |
| 652 | RoleSystem | `0xf1`–`0xf4` | 3 | 6 | 类方法 disasm 无 `[ecx/esi/edi+0xf1]`，类 decomp 无 `0xf1`/十进制文本 |
| 653 | RoleSystem | `0x101`–`0x104` | 3 | 18 | 类方法 disasm 无 `[ecx/esi/edi+0x101]`，类 decomp 无 `0x101`/十进制文本 |
| 654 | SwordUI | `0x2d38d`–`0x2d390` | 3 | 0 | 类方法 disasm 无 `[ecx/esi/edi+0x2d38d]`，类 decomp 无 `0x2d38d`/十进制文本 |
| 655 | UITitle | `0xce5`–`0xce8` | 3 | 0 | 类方法 disasm 无 `[ecx/esi/edi+0xce5]`，类 decomp 无 `0xce5`/十进制文本 |
| 656 | UITitle | `0x1cf9`–`0x1cfc` | 3 | 0 | 类方法 disasm 无 `[ecx/esi/edi+0x1cf9]`，类 decomp 无 `0x1cf9`/十进制文本 |
| 657 | tagFightScriptData | `0x165`–`0x168` | 3 | 3 | 类方法 disasm 无 `[ecx/esi/edi+0x165]`，类 decomp 无 `0x165`/十进制文本 |
| 658 | LineupUI | `0x16e`–`0x170` | 2 | 2 | 类方法 disasm 无 `[ecx/esi/edi+0x16e]`，类 decomp 无 `0x16e`/十进制文本 |
| 659 | NavHeader | `0x8`–`0xa` | 2 | 747 | 类方法 disasm 无 `[ecx/esi/edi+0x8]`，类 decomp 无 `0x8`/十进制文本 |
| 660 | NavHeader | `0xc`–`0xe` | 2 | 585 | 类方法 disasm 无 `[ecx/esi/edi+0xc]`，类 decomp 无 `0xc`/十进制文本 |
| 661 | PalScriptMgr | `0x102`–`0x104` | 2 | 23 | 类方法 disasm 无 `[ecx/esi/edi+0x102]`，类 decomp 无 `0x102`/十进制文本 |
| 662 | UIScene | `0xca`–`0xcc` | 2 | 8 | 类方法 disasm 无 `[ecx/esi/edi+0xca]`，类 decomp 无 `0xca`/十进制文本 |
| 663 | CCBTaskSlot | `0x2a`–`0x2b` | 1 | 58 | 类方法 disasm 无 `[ecx/esi/edi+0x2a]`，类 decomp 无 `0x2a`/十进制文本 |
| 664 | CScreenMode | `0x70`–`0x71` | 1 | 47 | 类方法 disasm 无 `[ecx/esi/edi+0x70]`，类 decomp 无 `0x70`/十进制文本 |
| 665 | RoleSystem | `0xcf`–`0xd0` | 1 | 5 | 类方法 disasm 无 `[ecx/esi/edi+0xcf]`，类 decomp 无 `0xcf`/十进制文本 |
| 666 | RoleSystem | `0xf5`–`0xf6` | 1 | 5 | 类方法 disasm 无 `[ecx/esi/edi+0xf5]`，类 decomp 无 `0xf5`/十进制文本 |
| 667 | ScriptSystem | `0x38c`–`0x38d` | 1 | 12 | 类方法 disasm 无 `[ecx/esi/edi+0x38c]`，类 decomp 无 `0x38c`/十进制文本 |
| 668 | UIScenePanel | `0x487`–`0x488` | 1 | 1 | 类方法 disasm 无 `[ecx/esi/edi+0x487]`，类 decomp 无 `0x487`/十进制文本 |
| 669 | tagRoleActionState | `0x0`–`0x1` | 1 | 2664 | 类方法 disasm 无 `[ecx/esi/edi+0x0]`，类 decomp 无 `0x0`/十进制文本 |

### 2.4 按类聚合（195 类，按 A 字节降序）
| 类 | 总洞数 | A | B | A 字节 | B 字节 | sizeof |
|---|---|---|---|---|---|---|
| CCBStage | 2 | 2 | 0 | 671888 | 0 | 672040 |
| MagicUI | 16 | 5 | 11 | 36588 | 8064 | 267300 |
| DealData | 1 | 1 | 0 | 17260 | 0 | 833340 |
| ScriptSystem | 20 | 5 | 15 | 7637 | 809 | 8704 |
| MainEquipUI | 40 | 4 | 36 | 6596 | 3552 | 209008 |
| RoleSystem | 26 | 10 | 16 | 5360 | 162 | 8704 |
| CCBRoleState | 18 | 10 | 8 | 3602 | 884 | 20568 |
| CEffMgr | 2 | 2 | 0 | 2348 | 0 | 43312 |
| PAL3 | 14 | 6 | 8 | 2344 | 2196 | 4936 |
| CameraCtrl | 20 | 7 | 13 | 2059 | 1408 | 4088 |
| ComposeUI | 4 | 3 | 1 | 2012 | 8 | 3896 |
| UIBigMap | 2 | 2 | 0 | 1936 | 0 | 10248 |
| UIRoleSelectDialog | 3 | 2 | 1 | 1412 | 8 | 2292 |
| PropUI | 45 | 3 | 42 | 1344 | 17308 | 29056 |
| ChoseCompose | 2 | 1 | 1 | 1306 | 8 | 3770 |
| UIRoleSelect | 2 | 2 | 0 | 1208 | 0 | 1488 |
| PalScriptMgr | 57 | 18 | 39 | 1092 | 7649 | 9516 |
| UICoverFrm | 2 | 2 | 0 | 1064 | 0 | 12956 |
| ScriptVM | 9 | 9 | 0 | 784 | 0 | 888 |
| CUtil | 5 | 3 | 2 | 762 | 452 | 1772 |
| SwordUI | 8 | 7 | 1 | 533 | 3 | 402824 |
| UISceneFrm | 1 | 1 | 0 | 424 | 0 | 3288 |
| Scene | 2 | 2 | 0 | 368 | 0 | 493156 |
| StateUI | 6 | 6 | 0 | 296 | 0 | 171244 |
| UIScenePanel | 9 | 4 | 5 | 276 | 137 | 14236 |
| CCBUIPanel | 2 | 1 | 1 | 272 | 12 | 22112 |
| RoleStatePanel | 9 | 2 | 7 | 268 | 288 | 176256 |
| NPC | 15 | 6 | 9 | 256 | 500 | 1152 |
| Actor | 20 | 18 | 2 | 241 | 12 | 820 |
| ArcSceneMonster | 6 | 3 | 3 | 228 | 80 | 352 |
| Camera | 14 | 4 | 10 | 216 | 132 | 544 |
| RoleAtt | 1 | 1 | 0 | 214 | 0 | 852 |
| LineupUI | 4 | 3 | 1 | 208 | 2 | 162772 |
| UIGameFrm | 5 | 1 | 4 | 144 | 112 | 28268 |
| UIScene | 2 | 1 | 1 | 132 | 2 | 344 |
| ScreenEffectNode | 2 | 2 | 0 | 120 | 0 | 220 |
| GeomNode | 4 | 3 | 1 | 116 | 12 | 288 |
| UICamera | 8 | 3 | 5 | 112 | 396 | 636 |
| UISceneMap | 1 | 1 | 0 | 96 | 0 | 1108 |
| CCBAIWindow | 1 | 1 | 0 | 80 | 0 | 208 |
| CCBItemWindow | 1 | 1 | 0 | 80 | 0 | 188 |
| ArraySlots | 2 | 1 | 1 | 72 | 8 | 96 |
| CCBControlWindow | 1 | 1 | 0 | 72 | 0 | 196 |
| TextureLib | 16 | 4 | 12 | 64 | 270 | 532 |
| CCBUI | 3 | 2 | 1 | 64 | 4 | 2632 |
| UI3DModelNode | 1 | 1 | 0 | 64 | 0 | 248 |
| CCBMagicWindow | 3 | 1 | 2 | 56 | 12 | 208 |
| UIFrameContainer | 2 | 2 | 0 | 52 | 0 | 152 |
| ArcSceneObject | 1 | 1 | 0 | 32 | 0 | 652 |
| Config | 2 | 2 | 0 | 32 | 0 | 36 |
| RenderTarget | 4 | 4 | 0 | 32 | 0 | 200 |
| UICursor | 2 | 2 | 0 | 28 | 0 | 64 |
| PalScript | 17 | 3 | 14 | 24 | 531 | 2176 |
| EffTargetPool | 1 | 1 | 0 | 24 | 0 | 32 |
| JusticeBookUI | 29 | 3 | 26 | 20 | 1604 | 56192 |
| UIProgressBar | 1 | 1 | 0 | 20 | 0 | 244 |
| TaskBookUI | 23 | 2 | 21 | 16 | 2272 | 143672 |
| RenderTarget3 | 1 | 1 | 0 | 16 | 0 | 24 |
| EffObjectPool | 3 | 1 | 2 | 12 | 16 | 40 |
| CCBPanelSlot | 1 | 1 | 0 | 12 | 0 | 476 |
| CEffModel | 1 | 1 | 0 | 12 | 0 | 104 |
| MUIDialog | 4 | 1 | 3 | 8 | 644 | 1288 |
| UITitle_XJTM | 9 | 1 | 8 | 8 | 72 | 5052 |
| UITitle | 4 | 1 | 3 | 8 | 10 | 9520 |
| PalScriptFadeInTimer | 2 | 1 | 1 | 8 | 4 | 20 |
| PalScriptAnimTimer | 1 | 1 | 0 | 8 | 0 | 16 |
| PalScriptBlendTimer | 1 | 1 | 0 | 8 | 0 | 16 |
| PalScriptProgressTimer | 1 | 1 | 0 | 8 | 0 | 16 |
| PalScriptWaitTimer | 1 | 1 | 0 | 8 | 0 | 16 |
| UITitle_JDHY | 1 | 1 | 0 | 8 | 0 | 290488 |
| SceneObj | 2 | 1 | 1 | 4 | 32 | 1784 |
| ParticleEffect | 1 | 1 | 0 | 4 | 0 | 362860 |
| RoleShadow | 1 | 1 | 0 | 4 | 0 | 5344 |
| ScreenEffectMgr | 1 | 1 | 0 | 4 | 0 | 152 |
| exception | 1 | 1 | 0 | 4 | 0 | 12 |
| gbLightObj | 1 | 1 | 0 | 4 | 0 | 216 |
| CG_UI | 30 | 0 | 30 | 0 | 18296 | 39240 |
| UITitle_QCYM | 7 | 0 | 7 | 0 | 5140 | 17676 |
| PathObj | 1 | 0 | 1 | 0 | 3048 | 7208 |
| ScriptSystemData | 35 | 0 | 35 | 0 | 2008 | 4128 |
| gbEffectMgr | 1 | 0 | 1 | 0 | 1792 | 2088 |
| UITitle_BBTY | 8 | 0 | 8 | 0 | 1668 | 5252 |
| Logger | 2 | 0 | 2 | 0 | 1596 | 6360 |
| CScreenMode | 16 | 0 | 16 | 0 | 1497 | 5496 |
| tagCombatTimerState | 4 | 0 | 4 | 0 | 836 | 873 |
| Comp_DonateUI | 11 | 0 | 11 | 0 | 696 | 46840 |
| tagEffSParticleSys | 4 | 0 | 4 | 0 | 664 | 808 |
| CONTEXT | 2 | 0 | 2 | 0 | 624 | 716 |
| _Item_List_Info | 5 | 0 | 5 | 0 | 624 | 5784 |
| PalScriptSlotStateOverlay | 4 | 0 | 4 | 0 | 580 | 864 |
| tagFormationSceneState | 4 | 0 | 4 | 0 | 580 | 864 |
| tagRoleActionState | 13 | 0 | 13 | 0 | 557 | 896 |
| ProtectPanel | 3 | 0 | 3 | 0 | 488 | 1208 |
| tagFightScriptData | 2 | 0 | 2 | 0 | 359 | 512 |
| tagRoleSystemData | 15 | 0 | 15 | 0 | 340 | 404 |
| tagSkillCountBlock | 1 | 0 | 1 | 0 | 290 | 298 |
| ConfigFile | 1 | 0 | 1 | 0 | 256 | 260 |
| gbRain | 1 | 0 | 1 | 0 | 256 | 344 |
| st_Manager | 1 | 0 | 1 | 0 | 242 | 244 |
| PlayerAtts | 2 | 0 | 2 | 0 | 196 | 208 |
| SSE4xMatrix | 16 | 0 | 16 | 0 | 192 | 256 |
| tagScriptPtrQuad | 3 | 0 | 3 | 0 | 148 | 164 |
| CCBAI | 4 | 0 | 4 | 0 | 144 | 3664 |
| UIChatRest | 4 | 0 | 4 | 0 | 144 | 9516 |
| CCBTaskSlot208 | 5 | 0 | 5 | 0 | 140 | 208 |
| PalScriptDialogOverlay | 1 | 0 | 1 | 0 | 140 | 164 |
| UIItem | 1 | 0 | 1 | 0 | 136 | 232 |
| IMAGE_OPTIONAL_HEADER32 | 1 | 0 | 1 | 0 | 128 | 248 |
| tagCombatTaskData | 6 | 0 | 6 | 0 | 104 | 384 |
| FLOATING_SAVE_AREA | 1 | 0 | 1 | 0 | 80 | 112 |
| UIHeadDialog | 1 | 0 | 1 | 0 | 72 | 352 |
| ScreenEffectRingNode | 2 | 0 | 2 | 0 | 64 | 363968 |
| gbActorDef | 1 | 0 | 1 | 0 | 56 | 92 |
| tagStageRoleData | 4 | 0 | 4 | 0 | 56 | 160 |
| CCBStageRole | 6 | 0 | 6 | 0 | 53 | 6848 |
| CCBTaskGroup | 2 | 0 | 2 | 0 | 48 | 2632 |
| subPARAM | 6 | 0 | 6 | 0 | 48 | 72 |
| TextureLibDataBase | 1 | 0 | 1 | 0 | 44 | 584 |
| CCBTaskSlot | 4 | 0 | 4 | 0 | 37 | 80 |
| TaskMgr_SceneObjParam_SceneObj | 1 | 0 | 1 | 0 | 36 | 40 |
| AudioContext | 1 | 0 | 1 | 0 | 32 | 64 |
| RoleCamera | 5 | 0 | 5 | 0 | 32 | 692 |
| ArcLocale | 1 | 0 | 1 | 0 | 28 | 484 |
| LineupComp | 2 | 0 | 2 | 0 | 24 | 2012 |
| tagCCBStageData | 3 | 0 | 3 | 0 | 24 | 44 |
| UIButton | 1 | 0 | 1 | 0 | 20 | 344 |
| UIDragBar | 1 | 0 | 1 | 0 | 20 | 272 |
| UIMap | 1 | 0 | 1 | 0 | 20 | 152 |
| UIPar_Meteor | 1 | 0 | 1 | 0 | 20 | 276 |
| UIPar_Star | 1 | 0 | 1 | 0 | 20 | 124 |
| UIStaticFlex | 1 | 0 | 1 | 0 | 20 | 192 |
| gbVisNode | 1 | 0 | 1 | 0 | 20 | 88 |
| CCBStageCam | 2 | 0 | 2 | 0 | 16 | 6272 |
| CCBCamControl | 1 | 0 | 1 | 0 | 12 | 430256 |
| CCBStageEffect | 1 | 0 | 1 | 0 | 12 | 2700 |
| PalScriptFadeOutTimer | 2 | 0 | 2 | 0 | 12 | 20 |
| gbFogParam | 1 | 0 | 1 | 0 | 12 | 52 |
| tagRoleTaskData | 3 | 0 | 3 | 0 | 12 | 72 |
| vert | 1 | 0 | 1 | 0 | 12 | 36 |
| CEffectSystem | 1 | 0 | 1 | 0 | 8 | 360 |
| PARTICLEVERTEX | 1 | 0 | 1 | 0 | 8 | 24 |
| gbCamControler | 1 | 0 | 1 | 0 | 8 | 32 |
| gbDropGroup | 1 | 0 | 1 | 0 | 8 | 80 |
| tag17A7BData | 2 | 0 | 2 | 0 | 8 | 48 |
| tagRoleState | 1 | 0 | 1 | 0 | 8 | 600 |
| ARC_PlayerAtt | 1 | 0 | 1 | 0 | 4 | 1412 |
| CCBStageScene | 1 | 0 | 1 | 0 | 4 | 1012 |
| CEffBase | 1 | 0 | 1 | 0 | 4 | 48 |
| CPolicy | 1 | 0 | 1 | 0 | 4 | 12 |
| CTaskTpl | 1 | 0 | 1 | 0 | 4 | 36 |
| CTaskTpl_tagEffTaskParam_CEffAction | 1 | 0 | 1 | 0 | 4 | 36 |
| CTaskTpl_tagEffTaskParam_CEffAudio | 1 | 0 | 1 | 0 | 4 | 36 |
| CTaskTpl_tagEffTaskParam_CEffBink | 1 | 0 | 1 | 0 | 4 | 36 |
| CTaskTpl_tagEffTaskParam_CEffCallBack | 1 | 0 | 1 | 0 | 4 | 36 |
| CTaskTpl_tagEffTaskParam_CEffCamera | 1 | 0 | 1 | 0 | 4 | 36 |
| CTaskTpl_tagEffTaskParam_CEffCustomShape | 1 | 0 | 1 | 0 | 4 | 36 |
| CTaskTpl_tagEffTaskParam_CEffCylinder | 1 | 0 | 1 | 0 | 4 | 36 |
| CTaskTpl_tagEffTaskParam_CEffExplosive | 1 | 0 | 1 | 0 | 4 | 36 |
| CTaskTpl_tagEffTaskParam_CEffGrid | 1 | 0 | 1 | 0 | 4 | 36 |
| CTaskTpl_tagEffTaskParam_CEffMeteor | 1 | 0 | 1 | 0 | 4 | 36 |
| CTaskTpl_tagEffTaskParam_CEffModel | 1 | 0 | 1 | 0 | 4 | 36 |
| CTaskTpl_tagEffTaskParam_CEffQuad | 1 | 0 | 1 | 0 | 4 | 36 |
| CTaskTpl_tagEffTaskParam_CEffQuake | 1 | 0 | 1 | 0 | 4 | 36 |
| CTaskTpl_tagEffTaskParam_CEffSParticle | 1 | 0 | 1 | 0 | 4 | 36 |
| CTaskTpl_tagEffTaskParam_CEffShock | 1 | 0 | 1 | 0 | 4 | 36 |
| CTaskTpl_tagEffTaskParam_CEffTemplate | 1 | 0 | 1 | 0 | 4 | 36 |
| CTaskTpl_tagEffTaskParam_CEffTime | 1 | 0 | 1 | 0 | 4 | 36 |
| CTaskTpl_tagEffTaskParam_CEffgbParticle | 1 | 0 | 1 | 0 | 4 | 36 |
| Collide_Ray | 1 | 0 | 1 | 0 | 4 | 52 |
| GlowObj | 1 | 0 | 1 | 0 | 4 | 32 |
| HeadMsg | 1 | 0 | 1 | 0 | 4 | 36 |
| NavHeader | 2 | 0 | 2 | 0 | 4 | 14 |
| Object | 1 | 0 | 1 | 0 | 4 | 56 |
| PlayerMgr | 1 | 0 | 1 | 0 | 4 | 4 |
| RoleSystemTeamSlotOverlay | 1 | 0 | 1 | 0 | 4 | 873 |
| SceneMap | 1 | 0 | 1 | 0 | 4 | 16 |
| SkyBox | 1 | 0 | 1 | 0 | 4 | 56 |
| TaskMgr | 1 | 0 | 1 | 0 | 4 | 36 |
| ThrowInfo | 1 | 0 | 1 | 0 | 4 | 16 |
| UIAnimateCtrlEX | 1 | 0 | 1 | 0 | 4 | 1012 |
| _ThrowInfo | 1 | 0 | 1 | 0 | 4 | 16 |
| gbGfxManager | 1 | 0 | 1 | 0 | 4 | 1520 |
| gbKeyControler | 1 | 0 | 1 | 0 | 4 | 20 |
| gbMatrix4 | 1 | 0 | 1 | 0 | 4 | 64 |
| gbOctree | 1 | 0 | 1 | 0 | 4 | 4 |
| gbOctreeNode | 1 | 0 | 1 | 0 | 4 | 4 |
| gbRefObject | 1 | 0 | 1 | 0 | 4 | 8 |
| primitive | 1 | 0 | 1 | 0 | 4 | 76 |
| tagActionCommand | 1 | 0 | 1 | 0 | 4 | 28 |
| tagC10Data | 1 | 0 | 1 | 0 | 4 | 60 |
| tagEffSPSlot | 1 | 0 | 1 | 0 | 4 | 20 |
| tagRoleTask | 1 | 0 | 1 | 0 | 4 | 96 |
| tagThread | 1 | 0 | 1 | 0 | 4 | 88 |
| tagUITask | 1 | 0 | 1 | 0 | 4 | 72 |
| tagVAF | 1 | 0 | 1 | 0 | 4 | 32 |

## 3. `_gap_` 生成头 → 类/洞 → A/B 对账
命令与口径：
```bash
grep -rh '_gap_' pal3/src --include=*.h | wc -l          # 1175
grep -rh '_tail_' pal3/src --include=*.h | wc -l         # 242
```
解析每个头文件的 `_gap_<HEX>`（含 `m_gap_<HEX>` 形），用文件名 stem 当类名落到 `struct_holes_20261125.json` 的洞区间：命中区间的按该洞 A/B 归类；不命中任何本类洞的进 `U`（未匹配）。总计 **1175 = A 177 + B 585 + U 413**。

`U` 的构成（逐类见下表）：①该头是派生类，`_gap_` 来自基类洞/未在 195 类里单列（如 `_ns_udts` 41、`ScriptSystemData` 18、`PalScriptMgr` 14、`Actor` 12、`RoleSystem` 10、`RoleAtt` 8、`UIParticle` 6、`UIChatRest` 6）；②同偏移在本类多洞中不落在首个匹配区间；③`struct_holes` 之后新增的类/洞。**这 413 就是卡面 1175−887=288 差额的来源主体**（另外 887 是洞数，不是 `_gap_` 行数，两个口径不能直接相减）。
| 类 | `_gap_` 行 | 归 A | 归 B | U（未匹配） | U 偏移样例 |
|---|---|---|---|---|---|
| PalScriptMgr | 69 | 17 | 38 | 14 | 0x0,0x5,0x55,0x72,0xd6,0x106 … |
| ScriptSystemData | 48 | 0 | 30 | 18 | 0x915,0xd6a,0xd8a,0xdaa,0xdc5,0xf12 … |
| _ns_udts | 47 | 0 | 0 | 47 | 0x90,0x9c,0x0,0x2,0x28,0x38 … |
| PropUI | 47 | 3 | 41 | 3 | 0x46dd,0x5085,0x6c76 |
| MainEquipUI | 40 | 3 | 36 | 1 | 0x22143 |
| RoleSystem | 35 | 10 | 15 | 10 | 0x51,0xd2,0xf7,0x105,0x12e,0x169 … |
| CG_UI | 31 | 0 | 29 | 2 | 0x54c1,0x55c1 |
| JusticeBookUI | 29 | 3 | 26 | 0 |  |
| Actor | 27 | 13 | 2 | 12 | 0x1,0x51,0x5e,0x65,0xda,0xe1 … |
| CameraCtrl | 24 | 5 | 13 | 6 | 0x272,0x37a,0x381,0x391,0xd0a,0xd15 |
| CCBRoleState | 24 | 10 | 8 | 6 | 0x205,0x21a,0x227,0x493a,0x498a,0x5051 |
| TaskBookUI | 24 | 2 | 20 | 2 | 0x62,0x21bcb |
| ScriptSystem | 20 | 5 | 14 | 1 | 0x36e |
| MagicUI | 20 | 5 | 11 | 4 | 0x222,0x22a,0x241,0x2c543 |
| TextureLib | 18 | 4 | 11 | 3 | 0x41,0x81,0x1a9 |
| PalScript | 18 | 3 | 12 | 3 | 0x4,0xf5,0x715 |
| CScreenMode | 16 | 0 | 14 | 2 | 0x72,0xf1d |
| NPC | 15 | 6 | 9 | 0 |  |
| tagRoleSystemData | 15 | 0 | 15 | 0 |  |
| SSE4xMatrix | 15 | 0 | 15 | 0 |  |
| Camera | 14 | 3 | 9 | 2 | 0x79,0x191 |
| tagRoleActionState | 14 | 0 | 10 | 4 | 0x2,0x49,0x182,0x289 |
| PAL3 | 13 | 5 | 8 | 0 |  |
| UIScenePanel | 12 | 3 | 5 | 4 | 0x360a,0x3633,0x3646,0x0 |
| Comp_DonateUI | 12 | 0 | 10 | 2 | 0x753a,0xadb2 |
| RoleStatePanel | 12 | 2 | 7 | 3 | 0x16e,0x176,0x2afda |
| CCBStageRole | 10 | 0 | 5 | 5 | 0x119,0x121,0x177,0x17d,0x20d |
| UIChatRest | 10 | 0 | 4 | 6 | 0xcad,0xcc2,0x1c4d,0x247d,0x2485,0x2521 |
| UITitle_XJTM | 10 | 1 | 7 | 2 | 0x579,0x5bb |
| RoleAtt | 9 | 1 | 0 | 8 | 0x242,0x2cb,0x2d1,0x2e2,0x2ea,0x2f5 … |
| UICamera | 8 | 2 | 5 | 1 | 0x0 |
| ScriptVM | 8 | 7 | 0 | 1 | 0xf5 |
| SwordUI | 8 | 7 | 1 | 0 |  |
| UIGameFrm | 8 | 1 | 3 | 4 | 0x4,0x102,0x283,0x28e |
| ArcSceneMonster | 7 | 3 | 3 | 1 | 0x2 |
| UITitle_BBTY | 7 | 0 | 7 | 0 |  |
| RoleCamera | 7 | 0 | 5 | 2 | 0x24a,0x2a1 |
| SceneObj | 6 | 1 | 1 | 4 | 0x6d,0xc1,0x159,0x691 |
| RenderTarget | 6 | 4 | 0 | 2 | 0x15,0x29 |
| StateUI | 6 | 5 | 0 | 1 | 0x25c37 |
| Role | 6 | 0 | 0 | 6 | 0x27d,0x28a,0x295,0x29e,0x2a6,0x60a |
| ARC_FightSkill | 6 | 0 | 0 | 6 | 0x5,0x24f,0x269,0x2bd,0x2cb,0x2d1 |
| UIParticle | 6 | 0 | 0 | 6 | 0x2a,0x41,0x51,0x59,0x69,0x81 |
| FightSkill | 6 | 0 | 0 | 6 | 0x5,0x24f,0x269,0x2bd,0x2cb,0x2d1 |
| ObjectInfo | 6 | 0 | 0 | 6 | 0x26,0x65,0x7f,0x85,0x173,0x1a9 |
| UITitle_QCYM | 6 | 0 | 6 | 0 |  |
| tagCombatTaskData | 6 | 0 | 6 | 0 |  |
| CUtil | 5 | 1 | 2 | 2 | 0x1,0x6 |
| tagFormationSceneState | 5 | 0 | 4 | 1 | 0x1ce |
| UITitle | 5 | 1 | 2 | 2 | 0xcd5,0xcea |
| subPARAM | 5 | 0 | 5 | 0 |  |
| _Item_List_Info | 5 | 0 | 4 | 1 | 0xe9 |
| PalScriptSlotStateOverlay | 5 | 0 | 4 | 1 | 0x1ce |
| CCBTaskSlot208 | 5 | 0 | 5 | 0 |  |
| CCBSystem | 4 | 0 | 0 | 4 | 0x3c,0x54,0x76,0x82 |
| CCBAI | 4 | 0 | 2 | 2 | 0xb,0xd69 |
| CCBStageScene | 4 | 0 | 1 | 3 | 0x259,0x2b5,0x3e5 |
| Object3D | 4 | 0 | 0 | 4 | 0x1,0x16,0x51,0x7a |
| tagRoleTaskData | 4 | 0 | 3 | 1 | 0x18 |
| tagEffSParticleSys | 4 | 0 | 1 | 3 | 0x31,0x61,0x91 |
| UIButton | 4 | 0 | 0 | 4 | 0x45,0x52,0x5d,0xba |
| SceneProp | 4 | 0 | 0 | 4 | 0x1e,0x45,0x4d,0x55 |
| NPCInfo | 4 | 0 | 0 | 4 | 0x42,0x49,0x55,0x82 |
| LineupComp | 4 | 0 | 1 | 3 | 0x40d,0x7a6,0x7b9 |
| tagCombatTimerState | 4 | 0 | 4 | 0 |  |
| tagTeamSlotsBOverlay | 4 | 0 | 0 | 4 | 0x0,0x23c,0x23f,0x25c |
| ArcLocale | 4 | 0 | 1 | 3 | 0x14d,0x171,0x18f |
| tagStageRoleData | 4 | 0 | 4 | 0 |  |
| LineupUI | 4 | 3 | 1 | 0 |  |
| ComposeUI | 4 | 2 | 1 | 1 | 0x4d |
| CG_Scene | 4 | 0 | 0 | 4 | 0x9,0x73939,0x73951,0x73c35 |
| Scene | 3 | 2 | 0 | 1 | 0x7865d |
| UIScene | 3 | 0 | 1 | 2 | 0x51,0xcd |
| CCBControl | 3 | 0 | 0 | 3 | 0x14,0x26,0x65 |
| tagCCBStageData | 3 | 0 | 3 | 0 |  |
| MUIDialog | 3 | 1 | 2 | 0 |  |
| CCBTaskSlot | 3 | 0 | 3 | 0 |  |
| UIPushButton | 3 | 0 | 0 | 3 | 0x47,0x51,0x65 |
| tagScriptPtrQuad | 3 | 0 | 3 | 0 |  |
| ARC_FightItem | 3 | 0 | 0 | 3 | 0x283,0x2bb,0x2fa |
| FightItem | 3 | 0 | 0 | 3 | 0x283,0x2bb,0x2fa |
| tagRoleState | 3 | 0 | 0 | 3 | 0x65,0x9a,0xd1 |
| ComboAttack | 3 | 0 | 0 | 3 | 0x41,0x25d,0x276 |
| GeomNode | 3 | 3 | 0 | 0 |  |
| GRPinput | 2 | 0 | 0 | 2 | 0x176,0x102e |
| UIManager | 2 | 0 | 0 | 2 | 0x0,0x4 |
| CEffShock | 2 | 0 | 0 | 2 | 0x1047,0x104d |
| CEffModel | 2 | 1 | 0 | 1 | 0x5b |
| CEffMgr | 2 | 2 | 0 | 0 |  |
| CCBCamControl | 2 | 0 | 1 | 1 | 0x68fbd |
| CCBUI | 2 | 1 | 1 | 0 |  |
| CCBStageCam | 2 | 0 | 2 | 0 |  |
| CCBMagicWindow | 2 | 1 | 1 | 0 |  |
| UICoverFrm | 2 | 2 | 0 | 0 |  |
| HeadMsg | 2 | 0 | 1 | 1 | 0x5 |
| CTrail | 2 | 0 | 0 | 2 | 0x6,0x3d |
| ChoseCompose | 2 | 0 | 1 | 1 | 0x185 |
| ARC_PlayerAtt | 2 | 0 | 1 | 1 | 0x42a |
| CCBTaskGroup | 2 | 0 | 2 | 0 |  |
| ArcLocaleRole | 2 | 0 | 0 | 2 | 0x1,0x11 |
| localVar1 | 2 | 0 | 0 | 2 | 0x4,0xc |
| ARC_ComboAttack | 2 | 0 | 0 | 2 | 0x41,0x25d |
| UIRoleDialog | 2 | 0 | 0 | 2 | 0x48,0x551 |
| FightItemScriptBlock | 2 | 0 | 0 | 2 | 0x0,0x165 |
| Comp_Donate_Detail | 2 | 0 | 0 | 2 | 0x6,0xd |
| DealData | 2 | 0 | 0 | 2 | 0x1,0xc6fcd |
| UIBigMap | 2 | 1 | 0 | 1 | 0x1b6a |
| tagVAF | 2 | 0 | 1 | 1 | 0x1b |
| UIFrameContainer | 2 | 1 | 0 | 1 | 0x61 |
| PlayerAtts | 2 | 0 | 2 | 0 |  |
| UIGroupCtrl | 2 | 0 | 0 | 2 | 0x11,0x41 |
| tag17A7BData | 2 | 0 | 2 | 0 |  |
| PalScriptFadeOutTimer | 2 | 0 | 2 | 0 |  |
| tagFightScriptData | 2 | 0 | 2 | 0 |  |
| ProtectPanel | 2 | 0 | 2 | 0 |  |
| GlowObj | 2 | 0 | 1 | 1 | 0x5 |
| _Item | 2 | 0 | 0 | 2 | 0x21,0x29 |
| UIRoleSelect | 2 | 2 | 0 | 0 |  |
| UIMap | 2 | 0 | 0 | 2 | 0x65,0x79 |
| UIProgressBar | 2 | 0 | 0 | 2 | 0x8d,0xdb |
| ArtistPlugIn | 2 | 0 | 0 | 2 | 0x20d,0x221 |
| DealUI | 2 | 0 | 0 | 2 | 0x52,0x9dd |
| tagEffSPSlot | 2 | 0 | 1 | 1 | 0xe |
| PalScriptFadeInTimer | 2 | 1 | 1 | 0 |  |
| UIRoleSelectDialog | 2 | 1 | 1 | 0 |  |
| ScreenEffectRingNode | 2 | 0 | 2 | 0 |  |
| UITitle_JDHY | 2 | 1 | 0 | 1 | 0x45ead |
| EffObjectPool | 2 | 1 | 1 | 0 |  |
| tagActionCommand | 2 | 0 | 1 | 1 | 0x1 |
| FightInfo | 2 | 0 | 0 | 2 | 0x4d,0x59 |
| Logger | 1 | 0 | 1 | 0 |  |
| Config | 1 | 1 | 0 | 0 |  |
| UICursor | 1 | 0 | 0 | 1 | 0x1e |
| CEffectSystem | 1 | 0 | 0 | 1 | 0x115 |
| CEffect | 1 | 0 | 0 | 1 | 0xe |
| C2DSpark | 1 | 0 | 0 | 1 | 0x5819 |
| CMeteorChain | 1 | 0 | 0 | 1 | 0x9 |
| CEffMeteor | 1 | 0 | 0 | 1 | 0x49 |
| CEffQuad | 1 | 0 | 0 | 1 | 0x37 |
| ScreenEffectMgr | 1 | 1 | 0 | 0 |  |
| CCBStage | 1 | 1 | 0 | 0 |  |
| ObjectCamera | 1 | 0 | 0 | 1 | 0x76 |
| ScreenEffectNode | 1 | 1 | 0 | 0 |  |
| scVARIANT | 1 | 0 | 0 | 1 | 0x1 |
| CEffCustomShape | 1 | 0 | 0 | 1 | 0x31 |
| PARTICLEVERTEX | 1 | 0 | 1 | 0 |  |
| RoleShadow | 1 | 1 | 0 | 0 |  |
| CTaskTpl_tagEffTaskParam_CEffCylinder | 1 | 0 | 1 | 0 |  |
| WishPool | 1 | 0 | 0 | 1 | 0x1 |
| UI3DObj | 1 | 0 | 0 | 1 | 0x1 |
| BOSSHURT | 1 | 0 | 0 | 1 | 0x6 |
| PalScriptProgressTimer | 1 | 1 | 0 | 0 |  |
| KeyFrame | 1 | 0 | 0 | 1 | 0x4 |
| NGHHURT | 1 | 0 | 0 | 1 | 0x6 |
| tagCamTask | 1 | 0 | 0 | 1 | 0x17 |
| Collide_Ray | 1 | 0 | 1 | 0 |  |
| CTaskTpl_tagEffTaskParam_CEffExplosive | 1 | 0 | 1 | 0 |  |
| CTaskTpl_tagEffTaskParam_CEffCallBack | 1 | 0 | 1 | 0 |  |
| tChunk | 1 | 0 | 0 | 1 | 0x2 |
| CTaskTpl_tagEffTaskParam_CEffShock | 1 | 0 | 1 | 0 |  |
| OpenFNWindow | 1 | 0 | 0 | 1 | 0x5 |
| tagScriptCmd | 1 | 0 | 0 | 1 | 0x2 |
| PalScriptWaitTimer | 1 | 1 | 0 | 0 |  |
| RotateInvObj | 1 | 0 | 0 | 1 | 0xd |
| scScriptBlock | 1 | 0 | 0 | 1 | 0x4e |
| tagMeteorNode | 1 | 0 | 0 | 1 | 0x19 |
| UIStatic | 1 | 0 | 0 | 1 | 0x8d |
| CCBUIPanel | 1 | 1 | 0 | 0 |  |
| CTaskTpl_tagEffTaskParam_CEffgbParticle | 1 | 0 | 1 | 0 |  |
| GrayScale | 1 | 0 | 0 | 1 | 0x1 |
| CG_Edit | 1 | 0 | 0 | 1 | 0x49 |
| tagC10Data | 1 | 0 | 1 | 0 |  |
| CEffTrackQuad | 1 | 0 | 0 | 1 | 0x10b0 |
| UIStaticEX | 1 | 0 | 0 | 1 | 0xad |
| CEffTrackGrid | 1 | 0 | 0 | 1 | 0x10b8 |
| ARC_ArcBrief | 1 | 0 | 0 | 1 | 0x49 |
| OBJHELPER | 1 | 0 | 0 | 1 | 0x1 |
| CEffTrackCustomShape | 1 | 0 | 0 | 1 | 0xac |
| tagEffObj | 1 | 0 | 0 | 1 | 0xf |
| CTaskTpl_tagEffTaskParam_CEffGrid | 1 | 0 | 1 | 0 |  |
| EffTargetPool | 1 | 1 | 0 | 0 |  |
| SceneInfo | 1 | 0 | 0 | 1 | 0x79 |
| UIPosMaker | 1 | 0 | 0 | 1 | 0x1 |
| CTaskTpl_tagEffTaskParam_CEffBink | 1 | 0 | 1 | 0 |  |
| RotateObj | 1 | 0 | 0 | 1 | 0xd |
| ARC_ArcMsic | 1 | 0 | 0 | 1 | 0x1b |
| CEffTrackModel | 1 | 0 | 0 | 1 | 0x68 |
| PtrVec | 1 | 0 | 0 | 1 | 0x1 |
| TextureLibDataBase | 1 | 0 | 0 | 1 | 0x215 |
| PalScriptAnimTimer | 1 | 1 | 0 | 0 |  |
| Note_Item | 1 | 0 | 0 | 1 | 0x88d |
| String | 1 | 0 | 0 | 1 | 0x0 |
| ARC_PlayerMgrInfo | 1 | 0 | 0 | 1 | 0x1bb9 |
| CTaskTpl_tagEffTaskParam_CEffAudio | 1 | 0 | 1 | 0 |  |
| CTaskTpl_tagEffTaskParam_CEffCustomShape | 1 | 0 | 1 | 0 |  |
| CTaskTpl_tagEffTaskParam_CEffModel | 1 | 0 | 1 | 0 |  |
| PalScriptBlendTimer | 1 | 1 | 0 | 0 |  |
| ArcBrief | 1 | 0 | 0 | 1 | 0x4d |
| tagUITask | 1 | 0 | 0 | 1 | 0x13 |
| _MapElement | 1 | 0 | 0 | 1 | 0x2 |
| UIHeadDialog | 1 | 0 | 1 | 0 |  |
| CTaskTpl_tagEffTaskParam_CEffMeteor | 1 | 0 | 1 | 0 |  |
| UIAnimateCtrlEX | 1 | 0 | 1 | 0 |  |
| CEffTrackSParticle | 1 | 0 | 0 | 1 | 0x64 |
| CPolicy | 1 | 0 | 1 | 0 |  |
| CTaskTpl_tagEffTaskParam_CEffCamera | 1 | 0 | 1 | 0 |  |
| scUserVarInfo | 1 | 0 | 0 | 1 | 0x1 |
| SceneMgrCamBlock | 1 | 0 | 0 | 1 | 0x0 |
| CTaskTpl_tagEffTaskParam_CEffTemplate | 1 | 0 | 1 | 0 |  |
| TaskMgr | 1 | 0 | 1 | 0 |  |
| RoleAttRemarkSkills | 1 | 0 | 0 | 1 | 0x0 |
| UI3DModelNode | 1 | 1 | 0 | 0 |  |
| ArraySlots | 1 | 1 | 0 | 0 |  |
| tagPartyInitView | 1 | 0 | 0 | 1 | 0x50814 |
| UnderWater | 1 | 0 | 0 | 1 | 0x1 |
| PlayerAtt | 1 | 0 | 0 | 1 | 0x439 |
| tagCCT | 1 | 0 | 0 | 1 | 0x67 |
| tagEffObjType | 1 | 0 | 0 | 1 | 0x22 |
| gbKeyControler | 1 | 0 | 1 | 0 |  |
| ARC_ArcHeader | 1 | 0 | 0 | 1 | 0x5 |
| ThrowInfo | 1 | 0 | 1 | 0 |  |
| CCBFiveNimbusWindow | 1 | 0 | 0 | 1 | 0x9a |
| _CLOUD | 1 | 0 | 0 | 1 | 0xbd |
| SkyBox | 1 | 0 | 1 | 0 |  |
| RoleSystemTeamSlotOverlay | 1 | 0 | 1 | 0 |  |
| ParticleEffect | 1 | 1 | 0 | 0 |  |
| tMaterialInfo | 1 | 0 | 0 | 1 | 0x201 |
| tagThread | 1 | 0 | 0 | 1 | 0x26 |
| CTaskTpl_tagEffTaskParam_CEffQuad | 1 | 0 | 1 | 0 |  |
| CTaskTpl_tagEffTaskParam_CEffSParticle | 1 | 0 | 1 | 0 |  |
| UIStaticRM | 1 | 0 | 0 | 1 | 0xaf |
| tagStageSubTask | 1 | 0 | 0 | 1 | 0x3f |
| tagEffTaskParam | 1 | 0 | 0 | 1 | 0x5b |
| CEmitter | 1 | 0 | 0 | 1 | 0x4 |
| NavHeader | 1 | 0 | 1 | 0 |  |
| ArcHeader | 1 | 0 | 0 | 1 | 0x5 |
| SceneMap | 1 | 0 | 1 | 0 |  |
| CG_Entry | 1 | 0 | 0 | 1 | 0x2 |
| ColRet | 1 | 0 | 0 | 1 | 0x11 |
| CEffBase | 1 | 0 | 1 | 0 |  |
| _SUBMAP | 1 | 0 | 0 | 1 | 0x1 |
| Object | 1 | 0 | 1 | 0 |  |
| SceneObjScript | 1 | 0 | 0 | 1 | 0x1 |
| CEffTrackCylinder | 1 | 0 | 0 | 1 | 0x10c4 |
| UIDragBar | 1 | 0 | 0 | 1 | 0x56 |
| tagDemand | 1 | 0 | 0 | 1 | 0x9 |
| ArcMsic | 1 | 0 | 0 | 1 | 0x2e |
| CTaskTpl_tagEffTaskParam_CEffQuake | 1 | 0 | 1 | 0 |  |
| UI3DCtrl | 1 | 0 | 0 | 1 | 0xf1 |
| ScriptData | 1 | 0 | 0 | 1 | 0x102 |
| tagImbibeNimbus | 1 | 0 | 0 | 1 | 0x1d |
| EffectItem | 1 | 0 | 0 | 1 | 0x5 |
| PalScriptDialogOverlay | 1 | 0 | 1 | 0 |  |
| PathObj | 1 | 0 | 1 | 0 |  |
| UIScrollBar | 1 | 0 | 0 | 1 | 0x46 |
| CCBPanelSlot | 1 | 1 | 0 | 0 |  |
| CTaskTpl_tagEffTaskParam_CEffTime | 1 | 0 | 1 | 0 |  |
| CTaskTpl | 1 | 0 | 1 | 0 |  |
| CTaskTpl_tagEffTaskParam_CEffAction | 1 | 0 | 1 | 0 |  |
| tagSkillCountBlock | 1 | 0 | 1 | 0 |  |

## 4. 结论
1. A 类先攻小洞（≤32B 607 处、5,853 B）：有直接 `[this+off]` 指令，补成员后 Hex-Rays 立即改善；大洞多是 arena/池（CCBStage 671,872 B、MagicUI 32,620 B、CG_UI 17,268 B、DealData 17,260 B），按数组成员/专用结构补。
2. A 表 `weak=yes`（decomp-only 68 处）落地前必须回 objdump 复核站点；B 表 `全库文本命中>0` 的也要人工回看是否他类同偏移。
3. B 类先不补：类内无访问，补成员只扩大 `sizeof`；要补先找跨类接收者新证据。
4. §3 的 `U=413` 逐类已列，后续应另开“派生类重复发射/基类洞”对账卡，不在本卡扩写。
## 5. 复跑
- 分类：class 范围 ← `asm/pal3/function_identity.json` rows(`ann_class/owners`,`size`)；指令 ← `data/status/_disasm_cache.txt`；函数名 ← `asm/pal3/decomp/*.json` 的 `name`/`address`。
- 全库 decomp 偏移计数：单遍读 3589 个 `decomp/*.json` 的 `decompiled_c`，用 `Counter` 统计 token（`0x[0-9a-fA-F]+|\b\d+\b`）中等于洞偏移十六进制/十进制的出现次数；B 表 `全库文本命中` 列即此值。
- gap：`glob pal3/src/**/*.h` 后正则 `_gap_([0-9A-Fa-f]+)`，按文件名 stem 映射到类；总数 1175。
- 本卡只读：未改注解/源码，只新增本 doc。
