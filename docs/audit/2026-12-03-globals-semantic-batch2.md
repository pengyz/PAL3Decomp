# 全局变量语义化第 2 批（2026-12-03）

## 0 读数
- `2026-12-03T10:19:58`：229 / **ok 182** / fail_own 47 / **sum(errors) 431**（目标 182/431 达标）。
- `check_annotations`：`0 new errors + 19 frozen(advisory), 134 warnings — PASS`。
- 24 条新名在生成源码中的引用：100 处。

## 1 第 41–80 名清单
| # | 地址 | 现名 | 新名 | 类型 | 次数 | Top3 引用函数 |
|---|---|---|---|---|---|---|
| 41 | `0x00dce33c` | `dword_DCE33C` | `g_szCCBTooltipBuffer` | `int` | 4 | Update(2), CCBStage::OnMessage(int,uint,int)(2) |
| 42 | `0x00d8c31c` | `dword_D8C31C` | `g_nScriptEventCount` | `unsigned int` | 4 | PtrArray::IsArrayReady(void)(2), FindScriptEventByID(2) |
| 43 | `0x00dca33c` | `dword_DCA33C` | `g_szChineseDigitTable` | `int` | 4 | FormatChineseNumber(3), gbBinkVideo::OnMessage(int,uint,int)(1) |
| 44 | `0x017ad5c8` | `dword_17AD5C8` | — | `int` | 4 | CCBStage::OnMessage(int,uint,int)(4) |
| 45 | `0x017ad5cc` | `dword_17AD5CC` | — | `int` | 4 | CCBStage::OnMessage(int,uint,int)(4) |
| 46 | `0x00dd4e3c` | `dword_DD4E3C` | `g_szUILineBufferA` | `int` | 4 | UITitle_JDHY::HandleInput(void)(1), TaskBookUI::HandleInput(void)(1), TaskBookUI::HandleNavigation(void)(1) |
| 47 | `0x00dd4f3c` | `dword_DD4F3C` | `g_szUILineBufferB` | `int` | 4 | UITitle_JDHY::HandleInput(void)(1), TaskBookUI::HandleInput(void)(1), TaskBookUI::HandleNavigation(void)(1) |
| 48 | `0x017aa550` | `flt_17AA550` | `g_afRoleDebuffTickFactor` | `float` | 4 | CCBRoleState::TickDebuffs(int)(4) |
| 49 | `0x00dd933c` | `dword_DD933C` | `g_szSaveSectionLabelA` | `int` | 3 | StateUI::SaveData(void)(1), TaskBookUI::SaveData(void)(1), UITitle_JDHY::LoadData(int)(1) |
| 50 | `0x00dc633c` | `dword_DC633C` | `g_szSaveSectionLabelB` | `int` | 3 | StateUI::SaveData(void)(1), TaskBookUI::SaveData(void)(1), UITitle_JDHY::LoadData(int)(1) |
| 51 | `0x00c11740` | `dword_C11740` | `g_nCameraPathMode` | `unsigned int` | 3 | PAL3::StartCombat(void)(2), CameraCtrl::InitPathState(void)(1) |
| 52 | `0x00dccc3c` | `dword_DCCC3C` | `g_szUIHintLabel` | `int` | 3 | PropUI::OnMessage(int,uint,int)(1), SaleUI::sub_46B4B0(1), CameraCtrl::InitBlendState(int,int)(1) |
| 53 | `0x005d3c68` | `unk_5D3C68` | `g_afParticleColorTable` | `float` | 3 | UIParticle::AutoScrollParticlesEx(char *,TextureLibDataBase *,int,int)(1), RenderTarget::SetColor(uchar,uchar,uchar)(1), UIParticle::Update3(char *,int,TextureLibDataBase *,int)(1) |
| 54 | `0x00d8bc30` | `dword_D8BC30` | `g_nSceneTransitionParamA` | `unsigned int` | 3 | ResetSceneFlags(1), Actor::DoSceneTransition(double,int)(1), Actor::LoadActorModel(int)(1) |
| 55 | `0x00d8bc34` | `dword_D8BC34` | `g_nSceneTransitionParamB` | `unsigned int` | 3 | ResetSceneFlags(1), Actor::DoSceneTransition(double,int)(1), Actor::LoadActorModel(int)(1) |
| 56 | `0x00dc25f4` | `dword_DC25F4` | `g_bUIAnimateCtrlInitFlag` | `unsigned int` | 3 | UIAnimateCtrlEX::Render(void)(3) |
| 57 | `0x00dba014` | `dword_DBA014` | `g_anScriptHSPeriodTable` | `unsigned int` | 3 | Actor::DoSceneTransition(double,int)(1), PalScript::Op_GetHS_Period_type(void)(1), Actor::LoadActorModel(int)(1) |
| 58 | `0x00abc00b` | `dword_ABC00B` | — | `unsigned int` | 3 | RoleSystem::InitAllSystems(void)(3) |
| 59 | `0x00d92780` | `dword_D92780` | `g_nMiniGameParamBackup` | `unsigned int` | 3 | UIGameFrm::_init_44f8d0(int)(1), gbBinkVideo::LoadScreenScene(double,float)(1), PalScript::Op_GetHS_UnHock_type(void)(1) |
| 60 | `0x00c1096c` | `dword_C1096C` | — | `unsigned int` | 3 | MovePartyFollowers(1), PAL3::Update(float)(1), SetupPartyFormationWide(1) |
| 61 | `0x00d8c320` | `dword_D8C320` | `g_pScriptEventArray` | `unsigned int` | 3 | PtrArray::IsArrayReady(void)(2), FindScriptEventByID(1) |
| 62 | `0x005d8884` | `dword_5D8884` | `g_szCCBEditorStatusText` | `unsigned int` | 3 | CCBUICtrl::DlgProcEditorMain(void)(2), CCBUICtrl::UpdateDisplay(void)(1) |
| 63 | `0x017aa350` | `dword_17AA350` | — | `int` | 3 | CCBRoleState::ProcessMagicResult(int)(3) |
| 64 | `0x00dcce3c` | `dword_DCCE3C` | `g_szBinkPlayerDataLabel` | `int` | 3 | gbBinkVideo::InitPlayerData(void)(3) |
| 65 | `0x00d8bc10` | `dword_D8BC10` | `g_vecBigMapRoleRotation` | `unsigned int` | 3 | UIBigMap::RenderRole(gbMatrixStack *,int)(3) |
| 66 | `0x017a9f50` | `dword_17A9F50` | — | `int` | 3 | CCBRoleState::AISelectMagic(uint,char,int)(3) |
| 67 | `0x017aa050` | `dword_17AA050` | — | `int` | 3 | CCBRoleState::CalcMagicDamage(int)(3) |
| 68 | `0x005d8b0c` | `dword_5D8B0C` | — | `unsigned int` | 3 | CCBStageCam::UpdateStageCamera(float *,int,int,int,int)(3) |
| 69 | `0x00c10d48` | `flt_C10D48` | `g_fRoleMoveSpeedThreshold` | `float` | 3 | RoleSystem::PathFind(float *)(2), RoleSystem::UpdateMoveTimer(void)(1) |
| 70 | `0x017aa150` | `dword_17AA150` | — | `int` | 3 | CCBRoleState::CalcPhysicalDamage(int)(3) |
| 71 | `0x00de6a4c` | `dword_DE6A4C` | `g_bRenderTarget3InitFlag` | `unsigned int` | 3 | RenderTarget3::GetInstance(void)(3) |
| 72 | `0x00d8c368` | `dword_D8C368` | `g_anScriptSlotValues` | `unsigned int` | 3 | PalScript::ProcessGBKString(void)(3) |
| 73 | `0x00de6a40` | `dword_DE6A40` | `g_pRenderTarget3Singleton` | `unsigned int` | 2 | InitRenderTarget3Singleton(2) |
| 74 | `0x00ddad3c` | `dword_DDAD3C` | — | `int` | 2 | Actor::ProcessActorFrame(void)(1), Actor::InitActorComponents(void)(1) |
| 75 | `0x017afae8` | `dword_17AFAE8` | — | `int` | 2 | Actor::UpdateFrame(float)(2) |
| 76 | `0x017afaec` | `dword_17AFAEC` | — | `int` | 2 | Actor::UpdateFrame(float)(2) |
| 77 | `0x017afaf0` | `dword_17AFAF0` | — | `int` | 2 | Actor::UpdateFrame(float)(2) |
| 78 | `0x017afaf8` | `dword_17AFAF8` | — | `int` | 2 | Actor::UpdateFrame(float)(2) |
| 79 | `0x017afafc` | `dword_17AFAFC` | — | `int` | 2 | Actor::UpdateFrame(float)(2) |
| 80 | `0x017afb00` | `dword_17AFB00` | — | `int` | 2 | Actor::UpdateFrame(float)(2) |

## 2 落地 24 条（只改 name + name_note，地址键不动）
| 地址 | 原名 → 新名 | name_note 全文 |
|---|---|---|
| `0x00dce33c` | `dword_DCE33C` → `g_szCCBTooltipBuffer` | CCB Stage 工具提示文本缓冲：Update@0x0051dfd0 第576行与 CCBStage::OnMessage@0x0051f1b0 第1203行均以 (const char*)&0x00dce33c 传给 CCBUICtrl::SetTooltip。 |
| `0x00d8c31c` | `dword_D8C31C` → `g_nScriptEventCount` | 脚本事件数组计数（低16位有效）：PtrArray::IsArrayReady@0x004325a0 第8/12行用 (_WORD)0x00d8c31c 做 0 判断与自增上界，FindScriptEventByID@0x00432600 同用。 |
| `0x00dca33c` | `dword_DCA33C` → `g_szChineseDigitTable` | 中文数字字符串表，步长256字节：FormatChineseNumber@0x004a36b0 第6/7/10行以 (char*)&0x00dca33c + 256*n 取个位/十位字符串；gbBinkVideo 第85行直接当首串。 |
| `0x00dd4e3c` | `dword_DD4E3C` → `g_szUILineBufferA` | UI 文本行缓冲 A：UITitle_JDHY::HandleInput@0x004b20c0 第138行与 TaskBookUI::HandleInput@0x00455c40 第101行、HandleNavigation@0x004562c0 第72行用 sprintf("\n      %s", (char*)&0x00dd4e3c)。 |
| `0x00dd4f3c` | `dword_DD4F3C` → `g_szUILineBufferB` | UI 文本行缓冲 B：UITitle_JDHY::HandleInput@0x004b20c0 第148行、TaskBookUI::HandleInput@0x00455c40 第110行与 HandleNavigation@0x004562c0 第78行用 "\n %s" 读取本地址。 |
| `0x017aa550` | `flt_17AA550` → `g_afRoleDebuffTickFactor` | 按角色索引的 Debuff 每跳系数：CCBRoleState::TickDebuffs@0x004f48c0 第47-49行写 *(&0x017aa550+roleIdx)=值*-0.02，再乘1.5 并传给 AddCommand。 |
| `0x00dd933c` | `dword_DD933C` → `g_szSaveSectionLabelA` | 存档区段标签 A：StateUI::SaveData@0x004b2470 第51行、TaskBookUI::SaveData@0x00455f20 第51行与 UITitle_JDHY::LoadData@0x004b2920 第58行以 "%s %s" 读取本地址。 |
| `0x00dc633c` | `dword_DC633C` → `g_szSaveSectionLabelB` | 存档区段标签 B：StateUI::SaveData@0x004b2470 第49行、TaskBookUI::SaveData@0x00455f20 第49行与 UITitle_JDHY::LoadData@0x004b2920 第56行以 "%s %d" 读取本地址。 |
| `0x00c11740` | `dword_C11740` → `g_nCameraPathMode` | 相机路径/战斗模式标志：PAL3::StartCombat@0x00407320 第69行由 atoi 写入、第71行置1；CameraCtrl::InitPathState@0x0041ef30 第9行置1。 |
| `0x00dccc3c` | `dword_DCCC3C` → `g_szUIHintLabel` | UI 提示文本标签：PropUI::OnMessage@0x0046f650 第370行、SaleUI::sub_46B4B0@0x0046b4b0 第359行、CameraCtrl::InitBlendState@0x0048cce0 第87行用 "\n %s" 读取本地址。 |
| `0x005d3c68` | `unk_5D3C68` → `g_afParticleColorTable` | 粒子颜色浮点表：UIParticle::AutoScrollParticlesEx@0x004b51a0 第52行与 Update3@0x004b59b0 第63行取 *(float*)((char*)&0x005d3c68+idx) 作颜色分量，RenderTarget::SetColor@0x004b4850 同用。 |
| `0x00d8bc30` | `dword_D8BC30` → `g_nSceneTransitionParamA` | 场景切换参数 A：ResetSceneFlags@0x004236b0 第6行清零；Actor::DoSceneTransition@0x00537a90 第159行写入；Actor::LoadActorModel@0x00538500 第214行读入 Buffer_1512。 |
| `0x00d8bc34` | `dword_D8BC34` → `g_nSceneTransitionParamB` | 场景切换参数 B：ResetSceneFlags@0x004236b0 第7行清零；Actor::DoSceneTransition@0x00537a90 第155行写入；Actor::LoadActorModel@0x00538500 第215行读入 Buffer_1516。 |
| `0x00dc25f4` | `dword_DC25F4` → `g_bUIAnimateCtrlInitFlag` | UIAnimateCtrlEX 延迟初始化标志：Render@0x00452aa0 第67-70行检查 (0x00dc25f4 & 1) 并置位低字节，属一次性初始化守卫。 |
| `0x00dba014` | `dword_DBA014` → `g_anScriptHSPeriodTable` | 按索引的 HS 周期表：PalScript::Op_GetHS_Period_type@0x00436bd0 第17行写 *(&0x00dba014+idx)=v4；Actor::DoSceneTransition 第171行与 LoadActorModel 第231行取本地址作数组基。 |
| `0x00d92780` | `dword_D92780` → `g_nMiniGameParamBackup` | 小游戏参数备份：UIGameFrm::_init_44f8d0@0x0044f8d0 第180行与 g_nMiniGameParam 比较；gbBinkVideo::LoadScreenScene@0x00533250 第94行用它恢复 g_nMiniGameParam；PalScript::Op_GetHS_UnHock_type 第25行写回。 |
| `0x00d8c320` | `dword_D8C320` → `g_pScriptEventArray` | 脚本事件数组基址：PtrArray::IsArrayReady@0x004325a0 第10/15行以 0x00d8c320 为基址按72字节步进取字符串/指针，FindScriptEventByID@0x00432600 第9行按18 DWORD步进查事件ID。 |
| `0x005d8884` | `dword_5D8884` → `g_szCCBEditorStatusText` | CCB 编辑器状态文本：CCBUICtrl::UpdateDisplay@0x004e0740 第50行与 DlgProcEditorMain@0x004e0a60 第122/221行用 "%s" 读取 (char*)&0x005d8884 写入 g_CCBStageCamBuffer。 |
| `0x00dcce3c` | `dword_DCCE3C` → `g_szBinkPlayerDataLabel` | Bink 播放器数据标签：gbBinkVideo::InitPlayerData@0x0052d230 第73/92/109行均以其地址作为格式参数读取，用于初始化播放器数据串。 |
| `0x00d8bc10` | `dword_D8BC10` → `g_vecBigMapRoleRotation` | 大地图角色旋转向量：UIBigMap::RenderRole@0x00424570 第43行写 1065353216(1.0f)，第144/228行把 &0x00d8bc10 强转为 gbVec3D* 传给 gbMatrixStack::Rotate。 |
| `0x00c10d48` | `flt_C10D48` → `g_fRoleMoveSpeedThreshold` | 寻路移动速度阈值：RoleSystem::UpdateMoveTimer@0x00414a10 第3行写 12.0*14.0；PathFind@0x00414a30 第73行比较、第82行用本值除以速度，属路径步长阈值。 |
| `0x00de6a4c` | `dword_DE6A4C` → `g_bRenderTarget3InitFlag` | RenderTarget3 单例延迟初始化标志：RenderTarget3::GetInstance@0x004b65a0 第3-5行检查并置位 (0x00de6a4c & 1) 低字节。 |
| `0x00de6a40` | `dword_DE6A40` → `g_pRenderTarget3Singleton` | RenderTarget3 单例指针：InitRenderTarget3Singleton@0x004b65e0 第4行 operator delete((void*)0x00de6a40)，第5行置0，是单例销毁/复位的持有地址。 |
| `0x00d8c368` | `dword_D8C368` → `g_anScriptSlotValues` | 按脚本槽索引的临时值表：PalScript::ProcessGBKString@0x00433f90 第61/80/93行写 *(&0x00d8c368 + 2*g_ScriptSlotIdx)，步长2 DWORD。 |

## 3 未落地 16 条与原因
| 现名 | 原因 |
|---|---|
| `dword_17AD5C8` | 按角色索引的极值表，业务含义未证，insufficient |
| `dword_17AD5CC` | 按角色索引的极值表，业务含义未证，insufficient |
| `dword_ABC00B` | 以未对齐字节基址传参（+1/+2），实际是 3 字节标志块；类型/边界未证，insufficient |
| `dword_C1096C` | 仅作循环上界哨兵（(int)&0x00c1096c），不是数据对象，保留原名 |
| `dword_17AA350` | 按 roleIdx 索引的伤害/结果表，元素用途未证，insufficient |
| `dword_17A9F50` | 按 roleIdx 索引的伤害/结果表，元素用途未证，insufficient |
| `dword_17AA050` | 按 roleIdx 索引的伤害/结果表，元素用途未证，insufficient |
| `dword_5D8B0C` | 仅作为 LPARAM 传给窗口消息，用途未证，insufficient |
| `dword_17AA150` | 按 roleIdx 索引的伤害/结果表，元素用途未证，insufficient |
| `dword_DDAD3C` | 仅作为 UICaption::SetEnable 参数地址，语义不足，insufficient |
| `dword_17AFAE8` | UpdateFrame 内基向量分量（0/1），是否合成 gbVec3D 未证，insufficient |
| `dword_17AFAEC` | UpdateFrame 内基向量分量（0/1），是否合成 gbVec3D 未证，insufficient |
| `dword_17AFAF0` | UpdateFrame 内基向量分量（0/1），是否合成 gbVec3D 未证，insufficient |
| `dword_17AFAF8` | UpdateFrame 内基向量分量（0/1），是否合成 gbVec3D 未证，insufficient |
| `dword_17AFAFC` | UpdateFrame 内基向量分量（0/1），是否合成 gbVec3D 未证，insufficient |
| `dword_17AFB00` | insufficient：只有读写点，缺调用方业务上下文 |

## 4 复跑命令
```
python3 pipeline/cli.py check
python3 pipeline/cli.py codegen all --skip-probe
python3 pipeline/probe_compile.py all
```

## 5 说明
- `asm/pal3/decomp` 语料未重生成，旧名仍在旧 JSON；本批仅注解层改名，生成源码已切新名。
- `codegen all` 链尾 `compile_regression` 因陈旧基线 rc=1，生成本身成功（229 cpp）；读数以 `probe_compile.py all` 为准。

## 6 返工修订（source 保全）
- 按 QA 意见，把 24 条落地项的 `source` 恢复为 `git show HEAD` 原值（含既有 A 级证据链），并删除新增的 `evidence_level`；`name`/`name_note`/地址键未再改动。
- 复查：`check` = `0 new errors + 19 frozen(advisory), 135 warnings — PASS`（135 中的 24 条是本批改名产生的 `name_drift` 提示，属预期；此前 134 是当时少一条 drift 提示，最终以本次实读为准）。
- `globals.json` sha256 `6500cecac88a14f5e9839c68496b5a62c3b40b6baa99d4948c2f90a3c78e849d`；字段级差异现在只有 24×(`name`,`name_note`)。
