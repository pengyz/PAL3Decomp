# 池残余：`literal_pool` 仍被 decomp 引用的 274 条——四形分类与地址改写可行性
> 只读任务 #678。写域仅本文件与 `data/status/litpool_symbol_triage.json`；未改注解/管线/生成树。
## §0 结论
- 卡面标题的 **259** 来自 #676 在“无条件 create_strlit”那一版的 353→94 条引用=0 的中间数；承宇随后把非文本条目撤销 `FF_STRLIT`（否则 `*(0xVA)` 会打崩 S2），当前树复算为 **274 条仍被引用 / 79 条无引用**（候选 353）。lead thread seq3 已明确：按 274 交付，259 只作卡面历史口径，不硬凑。- 四形计数：**string_arg 183 / addr_arith 48 / cmp_or_cast 39 / other 4**（合计 274）。- 地址改写判定：**能 239 / 不能 16 / 需实验 19**。- 结论一：**真正是字符串、但被用于地址算术的 = 21 条**（`char[N]` 且 form=addr_arith）；它们可用 `(char*)0xVA + 偏移`，但必须保留索引/边界。- 结论二：**可确证根本不是字符串（表/数组）的 = 16 条**（DWORD 14 + float 2）；另有 **18 条 IDB 类型是 `skip`**（池类型未写入/失败），既不能算字符串也不能算表，必须先补 IDB 类型再判，不混入结论。- 结论三：string_arg 183 条可直接换 `(char*)0xVA`；cmp/cast 39 条也可换地址常量但需保留比较/转换；addr_arith 48 条需保留偏移；non-char 16 条不能直接 char* 改写，应按 DWORD/float 数组或标量注解；skip 18 条需实验/补类型。
### 0.1 人口与差异（必须与卡面 259 对账）
| 口径 | 数 | 说明 |
|---|---:|---|
| 卡面标题 | 259 | #676 无条件 strlit 中间态：353 中 94 条引用=0 |
| 当前候选 | 353 | `forced-pool-residual.md` 附录 A：pool∩export_globals 且 decomp 仍引用 |
| 当前仍引用 | **274** | 本卡交付口径；lead seq3 裁定 |
| 当前无引用 | 79 | 已内联/已消失，不进入 274 行表 |

复算命令（在当前树执行，排除 `_stale_purged`）：
```bash
python3 /tmp/build678.py   # 见 §6 全文；输出 total 353 ref 274 forms ...
```
实际输出：
```text
total 353 ref 274 forms Counter({'string_arg': 183, 'addr_arith': 48, 'cmp_or_cast': 39, 'other': 4})
rewrite Counter({'能': 239, '需实验': 19, '不能': 16})
```
## §1 判据
1. **候选**：`literal_pool.entries` 的 VA 与 `ida_structs._globals` 交集，名字在 `asm/pal3/decomp/*.json` 仍以整词出现；353 条来自 #676 的附录 A。
2. **当前引用**：逐名在 `decompiled_c` 做 word-boundary 扫描；排除 `_stale_purged_20261121/`；每个 VA 取前 4 条原文（JSON 全量 `ref_count` 为总命中行数）。
3. **四形**（优先级从高到低，JSON 同时保留 `forms` 多形集合）：
   - `addr_arith`：`&name[...]`、`name[...]`、`name + off`、`for (i = name; ...)`、`= name;` 等地址/表基址使用；
   - `cmp_or_cast`：`(T)name`、`name ==/!=/<...`、`strcmp(..., name)` 等比较/强制转型；
   - `string_arg`：仅作为函数实参出现，且该行没有 `&`/`[]`/算术/比较/强转；
   - `other`：剩余（赋值目标、单独常量、跨行实参残片等）。
4. **地址改写判定**：若 IDB 类型是 `char[N]`，string_arg/addr_arith/cmp_or_cast 判“能”，other 判“需实验”；若类型是 DWORD/float 等非 char，判“不能”；类型 `skip`/缺失判“需实验”。`不能` 不是“地址写不出来”，而是“直接 char* 写会丢元素类型/步长，必须按真实表/数组注解”。
5. **IDB 类型**逐 VA 取 `asm/pal3/ida_structs.json._globals[VA].type`；`skip` 是导出层的跳过占位，不是 C 类型。
## §2 四形计数与地址改写交叉表
| 形 | 计数 | 能 | 不能 | 需实验 | 含义 |
|---|---:|---:|---:|---:|---|
| `string_arg` | 183 | 181 | 2 | 0 | 纯字符串实参 |
| `addr_arith` | 48 | 21 | 9 | 18 | 地址算术/表基址 |
| `cmp_or_cast` | 39 | 37 | 2 | 0 | 比较/强制转型 |
| `other` | 4 | 0 | 3 | 1 | 其它 |
| **合计** | **274** | **239** | **16** | **19** | — |

## §3 每形三个代表例
### `string_arg`
| VA | 名 | IDB 类型 | 引用原文 | 改写 |
|---|---|---|---|---|
| `0x005861c0` | `aLossallmoney` | `char[13]` | `AddMoney_0040fc90.json:36` strcpy(Buffer, PalScript::SetAppName((PalScript *)g_PAL3_Instance.m_nTodo_140, aLossallmoney)); | 能 |
| `0x00592df8` | `aInitSce` | `char[9]` | `PalScript_ReLoadScriptvoid_00431fb0.json:14` PtrArray::InsertAt((PtrArray *)&g_nConditionalCleanupState, aInitSce); | 能 |
| `0x005b7468` | `aNone` | `char[5]` | `CameraCtrl_CreateCameraUIint_0048d5d0.json:632` sprintf(this->m_szCamPath, "%s", aNone); | 能 |
### `addr_arith`
| VA | 名 | IDB 类型 | 引用原文 | 改写 |
|---|---|---|---|---|
| `0x005955dc` | `aPal3op` | `char[7]` | `FindOpcodeByName_00437d90.json:7` for ( i = aPal3op; ; i += 30 ) | 能 |
| `0x005d87f8` | `dword_5D87F8` | `DWORD` | `CCBUICtrl_InitUIvoid_004e3a20.json:27` dword_5D87FC = dword_5D87F8; | 不能 |
| `0x005d8dc0` | `dword_5D8DC0` | `DWORD` | `sub_4FA760_004fa760.json:18` v2 = dword_5D8DC0; | 不能 |
### `cmp_or_cast`
| VA | 名 | IDB 类型 | 引用原文 | 改写 |
|---|---|---|---|---|
| `0x005b7484` | `aName` | `char[5]` | `CCBControlWindow_CreateControlsint_int_0051ad10.json:108` UIListBox::SetColumnHead((UIListBox *)*p_m_pButtonSkill, (int)aName, 150); | 能 |
| `0x005bc720` | `aUiAssistantCom_11` | `char[40]` | `CameraCtrl_CreateCameraUIint_0048d5d0.json:234` UIListBox::GetSel((UIListBox *)&this[58].m_aCameraRuntimeState[660], (int)aUiAssistantCom_11, v20); | 能 |
| `0x005b747c` | `aPrice` | `char[6]` | `LineupUI_InitListViewvoid_00471590.json:344` UIListBox::SetColumnHead((UIListBox *)&this->m_btnPar2[58]._element.m_text[8], (int)aPrice, 52); | 能 |
### `other`
| VA | 名 | IDB 类型 | 引用原文 | 改写 |
|---|---|---|---|---|
| `0x005f4b9c` | `flt_5F4B9C` | `float` | `MiniGame2Update_0052f350.json:101` fVala = flt_5F4B9C * v11; | 不能 |
| `0x005d0fa8` | `aUiGamemainuiPa_0` | `char[34]` | `SwordUI_Rendervoid_004ad140.json:53` aUiGamemainuiPa_0); | 需实验 |
| `0x005d8800` | `dword_5D8800` | `DWORD` | `CCBUICtrl_CommandEditDialogProcint_int_int_int_int_004e24c0.json:46` dword_5D8800 = *(_DWORD *)(nVal3 + 12); | 不能 |

## §4 结论与建议
- **真字符串但用于地址算术**：21 条。代表：`aPal3op`（`for (i = aPal3op; ; i += 30)`）、`aUI...` 的 `&name[...]` 形。改写公式是 `(char*)0xVA + 原偏移`，但索引/步长和边界必须原样保留；这一步只消除符号名，不消除表语义。- **根本不是字符串（表/数组）**：16 条（DWORD 14 + float 2）。例：`dword_5D8800 = *(_DWORD *)(nVal3 + 12)`、`flt_5F4B9C * v11`。这类应改成对应 `DWORD[]`/`float[]`/标量，**不能**用 `(char*)0xVA` 消名。- **类型未知**：18 条 `skip`。这些是池 apply 被跳过/类型未写入的条目；判决列只能“需实验”，下一步是补 IDB 类型后再分类，不能混入“非字符串”或“字符串”。- **能直接消除符号的**：239 条（183 string_arg + 48 addr_arith + 8 cmp_or_cast 中 char 型等）。做法是生成侧把 `name` 换成 `(char*)0xVA`；addr_arith 保留偏移，cmp/cast 保留转换/比较；不改二进制。- **不能直接改的**：16 条（DWORD/float 表/数据）。地址常量会丢元素宽度/步长，必须走注解（数组/表类型）而不是地址改写。- **需实验的**：19 条（18 skip + 1 char 型 `other`）。先补类型/最小样本实验，不在本卡做。
## §5 274 条逐条明细
总计 **274** 行 = 183 string_arg + 48 addr_arith + 39 cmp_or_cast + 4 other；每行至少 1 条 `file:line` 原文，完整 refs 在 JSON。
| # | VA | 名 | IDB 类型 | 形 | refs | decomp 原文（file:line） | 改写 | 判定说明 |
|---:|---|---|---|---:|---|---|---|---|
| 1 | `0x005861c0` | `aLossallmoney` | `char[13]` | `string_arg` | 1 | `AddMoney_0040fc90.json:36` strcpy(Buffer, PalScript::SetAppName((PalScript *)g_PAL3_Instance.m_nTodo_140, aLossallmoney)); | 能 | 纯字符串实参，可写 (char*)0xVA |
| 2 | `0x00592df8` | `aInitSce` | `char[9]` | `string_arg` | 1 | `PalScript_ReLoadScriptvoid_00431fb0.json:14` PtrArray::InsertAt((PtrArray *)&g_nConditionalCleanupState, aInitSce); | 能 | 纯字符串实参，可写 (char*)0xVA |
| 3 | `0x005955dc` | `aPal3op` | `char[7]` | `addr_arith` | 1 | `FindOpcodeByName_00437d90.json:7` for ( i = aPal3op; ; i += 30 ) | 能 | 地址算术/表基址；可写 (char*)0xVA + 偏移，但必须保留索引/边界 |
| 4 | `0x005b7468` | `aNone` | `char[5]` | `string_arg` | 49 | `CameraCtrl_CreateCameraUIint_0048d5d0.json:632` sprintf(this->m_szCamPath, "%s", aNone); | 能 | 纯字符串实参，可写 (char*)0xVA |
| 5 | `0x0058b454` | `aDatascriptScen_0` | `char[21]` | `string_arg` | 1 | `ScriptSystem_Initvoid_0041efa0.json:12` PalScript::LoadFromFile((PalScript *)&String, aDatascriptScen_0); | 能 | 纯字符串实参，可写 (char*)0xVA |
| 6 | `0x005d0f80` | `aUiGamemainuiSw` | `char[37]` | `string_arg` | 2 | `Scene_ReplaceTexturesvoid_004ac8b0.json:136` PalScriptWaitObj::ReleaseObject((PalScriptWaitObj *)&this->m_roles[37].m_path_region[1508], aUiGamemainuiSw); | 能 | 纯字符串实参，可写 (char*)0xVA |
| 7 | `0x005837b4` | `aCouldNotAlloca` | `char[45]` | `string_arg` | 1 | `PAL3_InitGameint_00404800.json:141` qmemcpy(pExceptionObject, Logger::FormatException((Logger *)ArgList, aCouldNotAlloca), sizeof(pExceptionObject)); | 能 | 纯字符串实参，可写 (char*)0xVA |
| 8 | `0x005b7484` | `aName` | `char[5]` | `cmp_or_cast` | 34 | `CCBControlWindow_CreateControlsint_int_0051ad10.json:108` UIListBox::SetColumnHead((UIListBox *)*p_m_pButtonSkill, (int)aName, 150); | 能 | 比较/强制转型；可写 (char*)0xVA，但需保留比较/类型转换语义 |
| 9 | `0x005bc720` | `aUiAssistantCom_11` | `char[40]` | `cmp_or_cast` | 21 | `CameraCtrl_CreateCameraUIint_0048d5d0.json:234` UIListBox::GetSel((UIListBox *)&this[58].m_aCameraRuntimeState[660], (int)aUiAssistantCom_11, v20); | 能 | 比较/强制转型；可写 (char*)0xVA，但需保留比较/类型转换语义 |
| 10 | `0x005839a0` | `aConfigIni` | `char[11]` | `string_arg` | 3 | `PAL3_CheckSystemRequireint_00406310.json:43` Config::FormatSectionPath(&v13, aConfigIni, v8); | 能 | 纯字符串实参，可写 (char*)0xVA |
| 11 | `0x00586160` | `aUiFlexNote_0` | `char[13]` | `string_arg` | 3 | `PAL3_InitSubsystemsvoid_00408be0.json:14` UINote::Create((UINote *)&g_pUITextArea, 1, (int)&v3, 0, aUiFlexNote_0); | 能 | 纯字符串实参，可写 (char*)0xVA |
| 12 | `0x005b0b2c` | `aUiGamemainuiSy` | `char[32]` | `string_arg` | 2 | `TaskBookUI_CreateEntryint_int_int_int_00454ca0.json:75` UIPushButton::CreateFromTemplate((UIPushButton *)&this->m_btnPar2[14][0].m_helix_rx, aUiGamemainuiSy, v10); | 能 | 纯字符串实参，可写 (char*)0xVA |
| 13 | `0x005b747c` | `aPrice` | `char[6]` | `cmp_or_cast` | 14 | `LineupUI_InitListViewvoid_00471590.json:344` UIListBox::SetColumnHead((UIListBox *)&this->m_btnPar2[58]._element.m_text[8], (int)aPrice, 52); | 能 | 比较/强制转型；可写 (char*)0xVA，但需保留比较/类型转换语义 |
| 14 | `0x005d87f8` | `dword_5D87F8` | `DWORD` | `addr_arith` | 12 | `CCBUICtrl_InitUIvoid_004e3a20.json:27` dword_5D87FC = dword_5D87F8; | 不能 | IDB 类型 DWORD 非 char[]，直接 (char*)0xVA 会丢元素类型；应按该类型的数组/标量注解 |
| 15 | `0x005c5414` | `aUiGamemainuiJu` | `char[40]` | `string_arg` | 2 | `LineupUI_OnMessageint_uint_int_00480600.json:115` PalScript::LoadModel((PalScript *)&this->m_exitPageRect[72], aUiGamemainuiJu, 0); | 能 | 纯字符串实参，可写 (char*)0xVA |
| 16 | `0x005efbd0` | `aEncampScene` | `char[13]` | `string_arg` | 1 | `CCBStageScene_CreateCameravoid_0052b3b0.json:127` UI3DCtrl::LoadModel((UI3DCtrl *)v7, aEncampScene); | 能 | 纯字符串实参，可写 (char*)0xVA |
| 17 | `0x00590634` | `aM15` | `char[4]` | `cmp_or_cast` | 9 | `PalScript_Op_HaveItemvoid_004378e0.json:52` if ( !UIScene::ProcessInput(v8, (char)aM15, aA) | 能 | 比较/强制转型；可写 (char*)0xVA，但需保留比较/类型转换语义 |
| 18 | `0x005d87fc` | `dword_5D87FC` | `DWORD` | `string_arg` | 9 | `CCBUICtrl_InitUI_4E3D90void_004e3d90.json:25` nVal = *(_DWORD *)(CCBRoleState::InitUI((CCBRoleState *)v1->m_fontcolor.Color, dword_5D87FC) | 不能 | IDB 类型 DWORD 非 char[]，直接 (char*)0xVA 会丢元素类型；应按该类型的数组/标量注解 |
| 19 | `0x005889bc` | `aOver` | `char[5]` | `string_arg` | 9 | `CCBStage_GetOBBoxint_005092b0.json:40` LODWORD(this->m_aTask[2].SubTask[14].fTemp4) = gbCrc32Compute(aOver); | 能 | 纯字符串实参，可写 (char*)0xVA |
| 20 | `0x00583a28` | `aSoftwareSoftst` | `char[30]` | `string_arg` | 9 | `MiniGame2Update_0052f350.json:31` PAL3::WriteRegistryDwordEx(aSoftwareSoftst, (DWORD)aSGameC, 1); | 能 | 纯字符串实参，可写 (char*)0xVA |
| 21 | `0x00a01b00` | `byte_A01B00` | `char[4]` | `string_arg` | 9 | `Update_0051dfd0.json:148` byte_A01B00, | 能 | 纯字符串实参，可写 (char*)0xVA |
| 22 | `0x00588994` | `aHold` | `char[5]` | `string_arg` | 5 | `RoleSystem_StopAndResetPathvoid_00417bc0.json:13` SetActionByName((const char *)&this->m_partyActor.m_Actor, 0, aHold); | 能 | 纯字符串实参，可写 (char*)0xVA |
| 23 | `0x00592e74` | `aLongkui` | `char[8]` | `string_arg` | 8 | `CCBRoleState_FormatItemResultTextint_00502950.json:88` v12 = PalScript::SetAppName((PalScript *)g_PAL3_Instance.m_nTodo_140, aLongkui); | 能 | 纯字符串实参，可写 (char*)0xVA |
| 24 | `0x0059628c` | `aEffectscn104sT` | `char[19]` | `string_arg` | 1 | `PalScript_Op_WaterMagicvoid_00438d20.json:40` UIPushButton::CreateFromTemplate((UIPushButton *)LODWORD(g_fGameSpeed), aEffectscn104sT, 0); | 能 | 纯字符串实参，可写 (char*)0xVA |
| 25 | `0x00592e60` | `aChangqing` | `char[10]` | `string_arg` | 8 | `CCBRoleState_FormatItemResultTextint_00502950.json:99` v8 = PalScript::SetAppName((PalScript *)g_PAL3_Instance.m_nTodo_140, aChangqing); | 能 | 纯字符串实参，可写 (char*)0xVA |
| 26 | `0x005ecf20` | `aSubgameApprais` | `char[38]` | `string_arg` | 1 | `PAL_GDB_InitSkillDisplayvoid_00528650.json:54` PalScript::LoadResource((PalScript *)this, aSubgameApprais); | 能 | 纯字符串实参，可写 (char*)0xVA |
| 27 | `0x005d8dc0` | `dword_5D8DC0` | `DWORD` | `addr_arith` | 8 | `sub_4FA760_004fa760.json:18` v2 = dword_5D8DC0; | 不能 | IDB 类型 DWORD 非 char[]，直接 (char*)0xVA 会丢元素类型；应按该类型的数组/标量注解 |
| 28 | `0x00592e6c` | `aZixuan` | `char[7]` | `string_arg` | 8 | `CCBRoleState_FormatItemResultTextint_00502950.json:94` v8 = PalScript::SetAppName((PalScript *)g_PAL3_Instance.m_nTodo_140, aZixuan); | 能 | 纯字符串实参，可写 (char*)0xVA |
| 29 | `0x00588968` | `aC08` | `char[4]` | `string_arg` | 1 | `RoleSystem_GetCountvoid_0041bbe0.json:13` SetActionByName((const char *)&this->m_partyActor.m_Actor, aC08, 0); | 能 | 纯字符串实参，可写 (char*)0xVA |
| 30 | `0x00592e7c` | `aXuejian` | `char[8]` | `string_arg` | 8 | `CCBRoleState_FormatItemResultTextint_00502950.json:83` v8 = PalScript::SetAppName((PalScript *)g_PAL3_Instance.m_nTodo_140, aXuejian); | 能 | 纯字符串实参，可写 (char*)0xVA |
| 31 | `0x00583a54` | `aWriteRegError` | `char[16]` | `string_arg` | 7 | `Initialize_8190_00528190.json:29` result = ShowMessageBox(v7, aWriteRegError); | 能 | 纯字符串实参，可写 (char*)0xVA |
| 32 | `0x005d8b80` | `asc_5D8B80` | `char[2]` | `string_arg` | 7 | `CCBStageCam_UpdateFollowTargetint_004e9a70.json:32` sprintf((char *const)&g_CCBStageCamBuffer, asc_5D8B80); | 能 | 纯字符串实参，可写 (char*)0xVA |
| 33 | `0x005d4144` | `aGfxscriptAddit` | `char[28]` | `string_arg` | 6 | `C3DSpark_C3DSparkvoid_004d6670.json:34` this->m_pAdditiveBlend = gbEffectMgr::NewRenderEffect(gfxMgr->pEffectMgr, aGfxscriptAddit, 0); | 能 | 纯字符串实参，可写 (char*)0xVA |
| 34 | `0x00592e84` | `aJingtian` | `char[9]` | `string_arg` | 7 | `CCBRoleState_FormatItemResultTextint_00502950.json:78` v8 = PalScript::SetAppName((PalScript *)g_PAL3_Instance.m_nTodo_140, aJingtian); | 能 | 纯字符串实参，可写 (char*)0xVA |
| 35 | `0x005c91c4` | `aLv` | `char[3]` | `cmp_or_cast` | 6 | `CameraCtrl_CreateCameraUIint_0048d5d0.json:268` UIListBox::SetColumnHead((UIListBox *)(&this[58].m_CamBlocks + 141), (int)aLv, 38); | 能 | 比较/强制转型；可写 (char*)0xVA，但需保留比较/类型转换语义 |
| 36 | `0x005c5614` | `aUiGamemainuiJu_22` | `char[39]` | `string_arg` | 6 | `LineupUI_OnMessageint_uint_int_00480600.json:129` PalScript::LoadModel((PalScript *)&this->m_exitPageRect[72], aUiGamemainuiJu_22, 0); | 能 | 纯字符串实参，可写 (char*)0xVA |
| 37 | `0x005e9068` | `aSubgameApprais_18` | `char[25]` | `string_arg` | 1 | `SkillUI_Updateint_int_00526740.json:68` aSubgameApprais_18, | 能 | 纯字符串实参，可写 (char*)0xVA |
| 38 | `0x005c91b8` | `aUsetimes` | `char[9]` | `cmp_or_cast` | 6 | `CameraCtrl_CreateCameraUIint_0048d5d0.json:269` UIListBox::SetColumnHead((UIListBox *)(&this[58].m_CamBlocks + 141), (int)aUsetimes, 72); | 能 | 比较/强制转型；可写 (char*)0xVA，但需保留比较/类型转换语义 |
| 39 | `0x005c9190` | `asc_5C9190` | `char[5]` | `string_arg` | 6 | `CameraCtrl_UpdateBlendWeightint_int_0048d040.json:86` lstrcatA((LPSTR)p_m_szText, asc_5C9190); | 能 | 纯字符串实参，可写 (char*)0xVA |
| 40 | `0x0056b6f0` | `dword_56B6F0` | `skip` | `addr_arith` | 6 | `LineupUI_InitListViewvoid_00471590.json:189` v14 = *(DWORD *)((char *)&dword_56B6F0 + v2); | 需实验 | IDB 类型 skip；需先在 IDB 确认类型/实测，不能直接判 char* 地址 |
| 41 | `0x0056e148` | `dword_56E148` | `skip` | `addr_arith` | 6 | `EquipUI_NavigateSlotsvoid_0049ff90.json:26` *(&dword_56E148 + PrevSlot), | 需实验 | IDB 类型 skip；需先在 IDB 确认类型/实测，不能直接判 char* 地址 |
| 42 | `0x00583990` | `aDisplay` | `char[8]` | `string_arg` | 6 | `PAL3_CheckSystemRequireint_00406310.json:46` Config::ReadSectionAsInt(&v13, aDisplay, param_2, (unsigned int *)&g_DrvInfo.width, 0x320u); | 能 | 纯字符串实参，可写 (char*)0xVA |
| 43 | `0x00608ca8` | `aEndfile` | `char[9]` | `string_arg` | 6 | `ParticleEffect_LoadFromFilechar_0053f960.json:98` if ( lstrcmpA(v13, aEndfile) ) | 能 | 纯字符串实参，可写 (char*)0xVA |
| 44 | `0x005c3cf0` | `aSubgameHocksho_1` | `char[38]` | `string_arg` | 6 | `UITitle_YXXX_Initvoid_0047de40.json:50` PalScript::OpenScript(m_unk_0x2e0, aSubgameHocksho_1, 1); | 能 | 纯字符串实参，可写 (char*)0xVA |
| 45 | `0x0059db00` | `aSec1` | `char[5]` | `string_arg` | 6 | `DealData_LoadStoreConfigchar_00457490.json:30` PalScript::SetDirectory((PalScript *)&this->m_LoadTxt, aSec1); | 能 | 纯字符串实参，可写 (char*)0xVA |
| 46 | `0x005d0ee8` | `aGu` | `char[3]` | `cmp_or_cast` | 6 | `sub_4A8770_004a8770.json:189` UIListBox::SetColumnHead((UIListBox *)&this->m_Pool[1911].fCircleCentreX, (int)aGu, 38); | 能 | 比较/强制转型；可写 (char*)0xVA，但需保留比较/类型转换语义 |
| 47 | `0x005889cc` | `aOutdist` | `char[8]` | `string_arg` | 5 | `PalScriptMgr_ExecuteOpcodevoid_0042ebe0.json:355` v47 = PalScript::SetAppName((PalScript *)g_PAL3_Instance.m_nTodo_140, aOutdist); | 能 | 纯字符串实参，可写 (char*)0xVA |
| 48 | `0x00596254` | `aEnd` | `char[5]` | `string_arg` | 3 | `FindOpcodeByName_00437d90.json:9` if ( !_strcmpi(i, aEnd) ) | 能 | 纯字符串实参，可写 (char*)0xVA |
| 49 | `0x005b0c04` | `aSoftwareSoftst_0` | `char[28]` | `string_arg` | 5 | `TaskBookUI_ValidateEntriesvoid_004566c0.json:20` ReadRegistryString(aSoftwareSoftst_0, aSeek, (char *)Data); | 能 | 纯字符串实参，可写 (char*)0xVA |
| 50 | `0x005d3850` | `aM05` | `char[4]` | `cmp_or_cast` | 5 | `UISceneFrm_InitTemplateStringsvoid_00535650.json:12` lstrcpyA((LPSTR)&this->m_face.m_mp.m_pbk, aM05); | 能 | 比较/强制转型；可写 (char*)0xVA，但需保留比较/类型转换语义 |
| 51 | `0x005b0c20` | `aSeek` | `char[5]` | `cmp_or_cast` | 5 | `TaskBookUI_ValidateEntriesvoid_004566c0.json:20` ReadRegistryString(aSoftwareSoftst_0, aSeek, (char *)Data); | 能 | 比较/强制转型；可写 (char*)0xVA，但需保留比较/类型转换语义 |
| 52 | `0x0059625c` | `aMovieB` | `char[8]` | `cmp_or_cast` | 5 | `Actor_SaveStatevoid_00456f10.json:18` result = (char *)ReadRegistryString(szSubKey, aMovieB, (char *)v8); | 能 | 比较/强制转型；可写 (char*)0xVA，但需保留比较/类型转换语义 |
| 53 | `0x005b1ce4` | `aAcptquantum` | `char[12]` | `string_arg` | 5 | `DealData_LoadStoreConfigchar_00457490.json:100` switch ( DealData::CompareString(this, aAcptquantum, this->m_LoadTxt.m_token) ) | 能 | 纯字符串实参，可写 (char*)0xVA |
| 54 | `0x0058b44c` | `aRole` | `char[5]` | `string_arg` | 1 | `ScriptSystem_Initvoid_0041efa0.json:13` PalScript::SetDirectory((PalScript *)&String, aRole); | 能 | 纯字符串实参，可写 (char*)0xVA |
| 55 | `0x005d3854` | `aM04` | `char[4]` | `cmp_or_cast` | 4 | `UISceneFrm_InitTemplateStringsvoid_00535650.json:8` lstrcpyA(&this->m_map[452], aM04); | 能 | 比较/强制转型；可写 (char*)0xVA，但需保留比较/类型转换语义 |
| 56 | `0x005e2a38` | `asc_5E2A38` | `char[2]` | `string_arg` | 4 | `PalScript_LoadSceneConfigchar_00522130.json:310` while ( lstrcmpA((LPCSTR)this + 4, asc_5E2A38) ) | 能 | 纯字符串实参，可写 (char*)0xVA |
| 57 | `0x005c5514` | `aUiGamemainuiJu_23` | `char[39]` | `string_arg` | 4 | `LineupUI_OnMessageint_uint_int_00480600.json:197` PalScript::LoadModel((PalScript *)&this->m_exitPageRect[72], aUiGamemainuiJu_23, 0); | 能 | 纯字符串实参，可写 (char*)0xVA |
| 58 | `0x005e28e4` | `aLoPeriodplus` | `char[14]` | `addr_arith` | 4 | `PalScript_LoadSceneConfigchar_00522130.json:314` for ( jj = aLoPeriodplus; lstrcmpA(jj, g_szSaveStateEndMarker); jj += 30 ) | 能 | 地址算术/表基址；可写 (char*)0xVA + 偏移，但必须保留索引/边界 |
| 59 | `0x005c3d18` | `aUiFlexNote` | `char[13]` | `string_arg` | 4 | `ARC_PlayerAtt_Createvoid_004a16c0.json:170` UINote::Create((UINote *)&this->m_noteStorage, 655360, (int)this->m_nMainRectLeft, (int)this, aUiFlexNote); | 能 | 纯字符串实参，可写 (char*)0xVA |
| 60 | `0x0056cb24` | `aUiGamemainuiCo_4` | `char[41]` | `addr_arith` | 1 | `ArcSceneMonster_CreateMonsterUIint_int_int_int_int_00491f20.json:119` UIPushButton::CreateFromTemplate((UIPushButton *)(v8 + 157560), &aUiGamemainuiCo_4[256 * nVal], v20); | 能 | 地址算术/表基址；可写 (char*)0xVA + 偏移，但必须保留索引/边界 |
| 61 | `0x005e286c` | `aResume` | `char[7]` | `addr_arith` | 4 | `PalScript_LoadSceneConfigchar_00522130.json:137` for ( k = aResume; ; k += 30 ) | 能 | 地址算术/表基址；可写 (char*)0xVA + 偏移，但必须保留索引/边界 |
| 62 | `0x005e2a3c` | `asc_5E2A3C` | `char[2]` | `string_arg` | 4 | `PalScript_LoadSceneConfigchar_00522130.json:133` while ( lstrcmpA((LPCSTR)this + 4, asc_5E2A3C) ) | 能 | 纯字符串实参，可写 (char*)0xVA |
| 63 | `0x0056d5f0` | `dword_56D5F0` | `skip` | `addr_arith` | 4 | `MainPropUI_HandleKeyInputvoid_004970b0.json:23` *(&dword_56D5F0 + NextValid), | 需实验 | IDB 类型 skip；需先在 IDB 确认类型/实测，不能直接判 char* 地址 |
| 64 | `0x005e6d84` | `aSubgameHocksho` | `char[40]` | `string_arg` | 1 | `UIScene_InitScriptSceneint_00524230.json:261` return PalScript::LoadSceneConfig((PalScript *)&this[6].m_fCameraOffset, aSubgameHocksho); | 能 | 纯字符串实参，可写 (char*)0xVA |
| 65 | `0x005861a8` | `aGetmoney` | `char[9]` | `string_arg` | 3 | `AddMoney_0040fc90.json:21` v4 = PalScript::SetAppName((PalScript *)g_PAL3_Instance.m_nTodo_140, aGetmoney); | 能 | 纯字符串实参，可写 (char*)0xVA |
| 66 | `0x005889ec` | `aGetitem` | `char[8]` | `string_arg` | 3 | `PalScriptMgr_HandleGetItemint_0042bef0.json:19` v1 = PalScript::SetAppName((PalScript *)g_PAL3_Instance.m_nTodo_140, aGetitem); | 能 | 纯字符串实参，可写 (char*)0xVA |
| 67 | `0x0059058c` | `aM09` | `char[4]` | `string_arg` | 3 | `PalScriptMgr_UpdateScriptRolesdouble_int_int_0042b5b0.json:333` && !_strcmpi(*(const char **)(this->m_nBlockHandle + 16), aM09) ) | 能 | 纯字符串实参，可写 (char*)0xVA |
| 68 | `0x00583a48` | `aSGameA` | `char[9]` | `cmp_or_cast` | 3 | `PAL3_SnapScreenvoid_00406ff0.json:16` PAL3::ReadRegistryValue(aSoftwareSoftst, (DWORD)aSGameA, 1); | 能 | 比较/强制转型；可写 (char*)0xVA，但需保留比较/类型转换语义 |
| 69 | `0x005889a8` | `aTagWeapon1` | `char[12]` | `string_arg` | 3 | `CCBStage_RunActiveTaskgbMatrixStack_00509b90.json:188` gbActor::GetTagNodeTM(*(gbActor **)(LODWORD(this->m_aTask[0].SubTask[1].fWaitTime) + 16), &v25, aTagWeapon1); | 能 | 纯字符串实参，可写 (char*)0xVA |
| 70 | `0x0058b4a4` | `aGfxscriptShado` | `char[21]` | `string_arg` | 2 | `CCBStageShadow_CCBStageShadowvoid_00511ee0.json:14` this->m_pEffect = gbEffectMgr::NewRenderEffect(gfxMgr->pEffectMgr, aGfxscriptShado, 0); | 能 | 纯字符串实参，可写 (char*)0xVA |
| 71 | `0x0056b77c` | `dword_56B77C` | `skip` | `addr_arith` | 3 | `LineupUI_GetUpdateFlagvoid_00474990.json:32` *(&dword_56B77C + this->m_btnPar2[76]._element.m_wndcolor.Color), | 需实验 | IDB 类型 skip；需先在 IDB 确认类型/实测，不能直接判 char* 地址 |
| 72 | `0x005c5a78` | `aUiGamemainuiJu_4` | `char[31]` | `string_arg` | 3 | `LoadFromFile_LineupUI_QAEPAVOpenNULLFile_PAV3_H_Z_004819a0.json:36` CCBParabolaWindow::LoadResourceEx((CCBParabolaWindow *)&this->m_unk_0x26b84, aUiGamemainuiJu_4, g_bDebugMode); | 能 | 纯字符串实参，可写 (char*)0xVA |
| 73 | `0x0056a898` | `dword_56A898` | `skip` | `addr_arith` | 3 | `RoleSystem_LoadWeaponModelchar_0041b420.json:24` if ( (int)v5 >= (int)&dword_56A898 ) | 需实验 | IDB 类型 skip；需先在 IDB 确认类型/实测，不能直接判 char* 地址 |
| 74 | `0x0059062c` | `aM22` | `char[4]` | `cmp_or_cast` | 3 | `PAL_GDB_IsValidItemint_int_0049ca70.json:40` result = UIScene::ProcessInput(*(UIScene **)nItemID, (char)aM22, 0); | 能 | 比较/强制转型；可写 (char*)0xVA，但需保留比较/类型转换语义 |
| 75 | `0x005a0d74` | `aSGameB` | `char[9]` | `cmp_or_cast` | 3 | `UIScenePanel_CreateSettingsUIvoid_0044c120.json:300` ReadRegistryString(aSoftwareSoftst, aSGameB, (char *)v47); | 能 | 比较/强制转型；可写 (char*)0xVA，但需保留比较/类型转换语义 |
| 76 | `0x0059b08c` | `aDatascriptScen` | `char[25]` | `string_arg` | 3 | `Actor_LoadActorModelint_00538500.json:88` PalScript::LoadFromFile((PalScript *)&Buffer_728, aDatascriptScen); | 能 | 纯字符串实参，可写 (char*)0xVA |
| 77 | `0x005d41ec` | `asc_5D41EC` | `char[2]` | `string_arg` | 3 | `TextureLib_SetPathchar_0053f920.json:11` return lstrcatA((LPSTR)&this->m_szPathBuf, asc_5D41EC); | 能 | 纯字符串实参，可写 (char*)0xVA |
| 78 | `0x005861f0` | `aWe015` | `char[6]` | `addr_arith` | 3 | `CCBStage_ProcessSlotActionint_0050eb00.json:46` v9 = aWe015; | 能 | 地址算术/表基址；可写 (char*)0xVA + 偏移，但必须保留索引/边界 |
| 79 | `0x005a0d68` | `aSGameC` | `char[9]` | `cmp_or_cast` | 3 | `MiniGame2Update_0052f350.json:31` PAL3::WriteRegistryDwordEx(aSoftwareSoftst, (DWORD)aSGameC, 1); | 能 | 比较/强制转型；可写 (char*)0xVA，但需保留比较/类型转换语义 |
| 80 | `0x005b0b88` | `aUiGamemainuiSy_16` | `char[28]` | `string_arg` | 2 | `LineupUI_UpdateProtectPanelint_004b1920.json:25` UIPushButton::CreateFromTemplate(v6, aUiGamemainuiSy_16, v8); | 能 | 纯字符串实参，可写 (char*)0xVA |
| 81 | `0x0060bdc8` | `stru_60BDC8` | `DWORD` | `addr_arith` | 2 | `FileSysInitvoid_00401c70.json:30` return v0((gbVFileSystem *)&stru_60BDC8, 0); | 不能 | IDB 类型 DWORD 非 char[]，直接 (char*)0xVA 会丢元素类型；应按该类型的数组/标量注解 |
| 82 | `0x005d8e20` | `asc_5D8E20` | `char[14]` | `addr_arith` | 2 | `CCBRoleState_InitSlotint_int_004f8bb0.json:75` *((_DWORD *)v4 + 360) = asc_5D8E20; | 能 | 地址算术/表基址；可写 (char*)0xVA + 偏移，但必须保留索引/边界 |
| 83 | `0x005c5d08` | `aUiGamemainuiJu_10` | `char[40]` | `cmp_or_cast` | 2 | `LoadFromFile_LineupUI_QAEPAVOpenNULLFile_PAV3_H_Z_004819a0.json:41` UIPushButton::LoadResource(&this->m_unk_0x26b84, (signed __int16)aUiGamemainuiJu_10, g_bDebugMode); | 能 | 比较/强制转型；可写 (char*)0xVA，但需保留比较/类型转换语义 |
| 84 | `0x005962a0` | `aM16` | `char[4]` | `cmp_or_cast` | 2 | `PalScript_Op_CameraYawvoid_00438f50.json:10` if ( UIScene::ProcessInput((UIScene *)this, (char)aM16, pszName2) ) | 能 | 比较/强制转型；可写 (char*)0xVA，但需保留比较/类型转换语义 |
| 85 | `0x005b0b4c` | `aUiGamemainuiSy_5` | `char[31]` | `string_arg` | 2 | `TaskBookUI_RefreshTaskListvoid_004551a0.json:33` PalScript::OpenScript((PalScript *)(v5 - 86), aUiGamemainuiSy_5, g_bEffectEnabled); | 能 | 纯字符串实参，可写 (char*)0xVA |
| 86 | `0x0056c624` | `aUiGamemainuiCo_3` | `char[33]` | `addr_arith` | 1 | `UIBigMap_GetChildCountint_int_00491c30.json:99` &aUiGamemainuiCo_3[256 * nVal], | 能 | 地址算术/表基址；可写 (char*)0xVA + 偏移，但必须保留索引/边界 |
| 87 | `0x005d5468` | `aGfxscriptAlpha` | `char[25]` | `string_arg` | 1 | `CEffMgr_Createint_int_int_004cda10.json:25` v8 = gbEffectMgr::NewRenderEffect(*(gbEffectMgr **)(v7 + 200), aGfxscriptAlpha, 0); | 能 | 纯字符串实参，可写 (char*)0xVA |
| 88 | `0x005b1e6c` | `aItemId` | `char[8]` | `string_arg` | 2 | `DealData_LoadStoreConfigchar_00457490.json:422` if ( !lstrcmpA(this->m_LoadTxt.m_token, aItemId) ) | 能 | 纯字符串实参，可写 (char*)0xVA |
| 89 | `0x0056b568` | `dword_56B568` | `skip` | `addr_arith` | 2 | `SaleUI_InitCombatUIint_0045b990.json:588` *(&dword_56B568 + this->m_unk_0x150_view.dword[5]), | 需实验 | IDB 类型 skip；需先在 IDB 确认类型/实测，不能直接判 char* 地址 |
| 90 | `0x0058899c` | `aTagWeapon2` | `char[12]` | `string_arg` | 2 | `CCBStage_RunActiveTaskgbMatrixStack_00509b90.json:144` gbActor::GetTagNodeTM(*(gbActor **)(LODWORD(this->m_aTask[0].SubTask[1].fWaitTime) + 16), &v25, aTagWeapon2); | 能 | 纯字符串实参，可写 (char*)0xVA |
| 91 | `0x005c5ce4` | `aUiGamemainuiJu_11` | `char[36]` | `string_arg` | 2 | `LoadFromFile_LineupUI_QAEPAVOpenNULLFile_PAV3_H_Z_004819a0.json:42` UIPushButton::LoadTexture(&this->m_unk_0x26b84, aUiGamemainuiJu_11, g_bDebugMode); | 能 | 纯字符串实参，可写 (char*)0xVA |
| 92 | `0x005d8dc4` | `dword_5D8DC4` | `DWORD` | `addr_arith` | 2 | `sub_4FA760_004fa760.json:47` this[1].m_rect.bottom = *(&dword_5D8DC4 + v8); | 不能 | IDB 类型 DWORD 非 char[]，直接 (char*)0xVA 会丢元素类型；应按该类型的数组/标量注解 |
| 93 | `0x005b0bd4` | `aSD` | `char[6]` | `string_arg` | 2 | `StateUI_UpdateAttributeDisplayint_char_float_00493420.json:243` sprintf(&Buffer[180], aSD, &g_bSlotFlag[256], v19); | 能 | 纯字符串实参，可写 (char*)0xVA |
| 94 | `0x0056b540` | `dword_56B540` | `skip` | `addr_arith` | 2 | `SaleUI_InitCombatUIint_0045b990.json:508` *(&dword_56B540 + this->m_unk_0x150_view.dword[5]), | 需实验 | IDB 类型 skip；需先在 IDB 确认类型/实测，不能直接判 char* 地址 |
| 95 | `0x005c59d4` | `aUiGamemainuiJu_9` | `char[32]` | `string_arg` | 2 | `MainEquipUI_CreateUIvoid_0047ecb0.json:279` aUiGamemainuiJu_9, | 能 | 纯字符串实参，可写 (char*)0xVA |
| 96 | `0x0056b57c` | `dword_56B57C` | `skip` | `addr_arith` | 2 | `SaleUI_InitCombatUIint_0045b990.json:620` *(&dword_56B57C + this->m_unk_0x150_view.dword[5]), | 需实验 | IDB 类型 skip；需先在 IDB 确认类型/实测，不能直接判 char* 地址 |
| 97 | `0x005d8e3c` | `asc_5D8E3C` | `char[10]` | `addr_arith` | 2 | `CCBRoleState_InitSlotint_int_004f8bb0.json:81` *((_DWORD *)v4 + 360) = asc_5D8E3C; | 能 | 地址算术/表基址；可写 (char*)0xVA + 偏移，但必须保留索引/边界 |
| 98 | `0x005b0a88` | `aUiGamemainuiSy_3` | `char[29]` | `string_arg` | 2 | `TaskBookUI_CreateEntryint_int_int_int_00454ca0.json:144` UIScene::SetTexture((UIScene *)&this->m_btnPar2[14][1]._element.m_benable, aUiGamemainuiSy_3, 0); | 能 | 纯字符串实参，可写 (char*)0xVA |
| 99 | `0x005c749c` | `aUiGamemainuiLi_2` | `char[33]` | `string_arg` | 2 | `StateUI_CreatePreviewSceneRoleStatePanel_00483650.json:273` Object3D::LoadObject((Object3D *)(v35 - 21), aUiGamemainuiLi_2, 0); | 能 | 纯字符串实参，可写 (char*)0xVA |
| 100 | `0x00596204` | `aAddskill` | `char[9]` | `string_arg` | 2 | `ComposeUI_ProcessFrameint_0047e190.json:114` v11 = PalScript::SetAppName((PalScript *)g_PAL3_Instance.m_nTodo_140, aAddskill); | 能 | 纯字符串实参，可写 (char*)0xVA |
| 101 | `0x005d53e8` | `aCouldNotMalloc` | `char[37]` | `string_arg` | 1 | `LogCreateFailureReport_004cd0d0.json:60` qmemcpy(pExceptionObject, Logger::FormatException((Logger *)v24, aCouldNotMalloc), sizeof(pExceptionObject)); | 能 | 纯字符串实参，可写 (char*)0xVA |
| 102 | `0x0056b5b8` | `dword_56B5B8` | `skip` | `addr_arith` | 2 | `SaleUI_InitCombatUIint_0045b990.json:524` *(&dword_56B5B8 + this->m_unk_0x150_view.dword[5]), | 需实验 | IDB 类型 skip；需先在 IDB 确认类型/实测，不能直接判 char* 地址 |
| 103 | `0x0056b4dc` | `dword_56B4DC` | `skip` | `addr_arith` | 2 | `SaleUI_InitCombatUIint_0045b990.json:477` *(&dword_56B4DC + this->m_unk_0x150_view.dword[5]), | 需实验 | IDB 类型 skip；需先在 IDB 确认类型/实测，不能直接判 char* 地址 |
| 104 | `0x005889fc` | `aGetexp` | `char[7]` | `string_arg` | 2 | `RoleSystem_UpdateFollowerMovementfloat_0041a450.json:216` v29 = PalScript::SetAppName((PalScript *)g_PAL3_Instance.m_nTodo_140, aGetexp); | 能 | 纯字符串实参，可写 (char*)0xVA |
| 105 | `0x0056b4f0` | `dword_56B4F0` | `skip` | `addr_arith` | 2 | `SaleUI_InitCombatUIint_0045b990.json:572` *(&dword_56B4F0 + this->m_unk_0x150_view.dword[5]), | 需实验 | IDB 类型 skip；需先在 IDB 确认类型/实测，不能直接判 char* 地址 |
| 106 | `0x005f4b9c` | `flt_5F4B9C` | `float` | `other` | 2 | `MiniGame2Update_0052f350.json:101` fVala = flt_5F4B9C * v11; | 不能 | IDB 类型 float 非 char[]，直接 (char*)0xVA 会丢元素类型；应按该类型的数组/标量注解 |
| 107 | `0x005d8e30` | `asc_5D8E30` | `char[12]` | `addr_arith` | 2 | `CCBRoleState_InitSlotint_int_004f8bb0.json:77` *((_DWORD *)v4 + 360) = asc_5D8E30; | 能 | 地址算术/表基址；可写 (char*)0xVA + 偏移，但必须保留索引/边界 |
| 108 | `0x005d8db8` | `dword_5D8DB8` | `DWORD` | `addr_arith` | 2 | `sub_4FA760_004fa760.json:49` v10 = *(&dword_5D8DB8 + v6++); | 不能 | IDB 类型 DWORD 非 char[]，直接 (char*)0xVA 会丢元素类型；应按该类型的数组/标量注解 |
| 109 | `0x005961f4` | `aLoseitem` | `char[9]` | `string_arg` | 2 | `PalScript_Op_AverageLvvoid_00438a30.json:35` v6 = PalScript::SetAppName((PalScript *)g_PAL3_Instance.m_nTodo_140, aLoseitem); | 能 | 纯字符串实参，可写 (char*)0xVA |
| 110 | `0x0056b554` | `dword_56B554` | `skip` | `addr_arith` | 2 | `SaleUI_InitCombatUIint_0045b990.json:493` *(&dword_56B554 + this->m_unk_0x150_view.dword[5]), | 需实验 | IDB 类型 skip；需先在 IDB 确认类型/实测，不能直接判 char* 地址 |
| 111 | `0x00608f3c` | `aGfxscriptUiNot` | `char[26]` | `string_arg` | 1 | `Parent_Data_NewEffectvoid_0053fec0.json:11` g_pUINotRenderEffect = gbEffectMgr::NewRenderEffect(pEffectMgr, aGfxscriptUiNot, 0); | 能 | 纯字符串实参，可写 (char*)0xVA |
| 112 | `0x00608f08` | `aGfxscriptUiTex` | `char[28]` | `string_arg` | 1 | `Parent_Data_NewEffectvoid_0053fec0.json:13` g_pUITexRenderEffect = gbEffectMgr::NewRenderEffect(pEffectMgr, aGfxscriptUiTex, 0); | 能 | 纯字符串实参，可写 (char*)0xVA |
| 113 | `0x0058de68` | `aM02` | `char[4]` | `cmp_or_cast` | 2 | `LoadScene_00422950.json:162` if ( UIScene::ProcessInput(v24, (char)aM02, 0) ) | 能 | 比较/强制转型；可写 (char*)0xVA，但需保留比较/类型转换语义 |
| 114 | `0x0060895c` | `aExceptionS` | `char[17]` | `string_arg` | 2 | `Logger_FormatExceptionchar_0053cef0.json:8` LogMessage(aExceptionS); | 能 | 纯字符串实参，可写 (char*)0xVA |
| 115 | `0x0056b5a4` | `dword_56B5A4` | `skip` | `addr_arith` | 2 | `SaleUI_InitCombatUIint_0045b990.json:652` *(&dword_56B5A4 + this->m_unk_0x150_view.dword[5]), | 需实验 | IDB 类型 skip；需先在 IDB 确认类型/实测，不能直接判 char* 地址 |
| 116 | `0x0056b590` | `dword_56B590` | `skip` | `addr_arith` | 2 | `SaleUI_InitCombatUIint_0045b990.json:556` *(&dword_56B590 + this->m_unk_0x150_view.dword[5]), | 需实验 | IDB 类型 skip；需先在 IDB 确认类型/实测，不能直接判 char* 地址 |
| 117 | `0x00598c14` | `aQ07` | `char[4]` | `addr_arith` | 2 | `CCBUIPanel_FocusCurrentRolevoid_00449b90.json:8` v3 = aQ07; | 能 | 地址算术/表基址；可写 (char*)0xVA + 偏移，但必须保留索引/边界 |
| 118 | `0x005b0b08` | `aUiGamemainuiSy_0` | `char[35]` | `string_arg` | 2 | `TaskBookUI_CreateEntryint_int_int_int_00454ca0.json:87` UIPushButton::CreateFromTemplate((UIPushButton *)&this->m_btnPar2[14][0]._texName[48], aUiGamemainuiSy_0, v12); | 能 | 纯字符串实参，可写 (char*)0xVA |
| 119 | `0x005d8e48` | `asc_5D8E48` | `char[8]` | `addr_arith` | 2 | `CCBRoleState_InitSlotint_int_004f8bb0.json:86` *((_DWORD *)v4 + 360) = asc_5D8E48; | 能 | 地址算术/表基址；可写 (char*)0xVA + 偏移，但必须保留索引/边界 |
| 120 | `0x005b7474` | `aNum1` | `char[5]` | `cmp_or_cast` | 2 | `PropUI_InitPlayerListint_0046df40.json:192` UIListBox::SetColumnHead((UIListBox *)&this->m_ListGrid[12].m_pfather, (int)aNum1, 38); | 能 | 比较/强制转型；可写 (char*)0xVA，但需保留比较/类型转换语义 |
| 121 | `0x005c5be8` | `aUiGamemainuiJu_17` | `char[37]` | `string_arg` | 1 | `Object3D_LoadActorModelint_0047fd90.json:79` UIPushButton::LoadTexture((UIPushButton *)&this[1048].RelativePos, aUiGamemainuiJu_17, g_bDebugMode); | 能 | 纯字符串实参，可写 (char*)0xVA |
| 122 | `0x005c5adc` | `aUiGamemainuiJu_1` | `char[35]` | `string_arg` | 1 | `MainEquipUI_CreateUIvoid_0047ecb0.json:100` PalScript::OpenScript((PalScript *)&this->me_Role[1].m_EquipAdorn1.m_caption[68], aUiGamemainuiJu_1, g_bDebugMode); | 能 | 纯字符串实参，可写 (char*)0xVA |
| 123 | `0x005f4d80` | `aObstruct` | `char[9]` | `string_arg` | 1 | `SceneObj_LoadObstructionvoid_0052fb70.json:3` SceneObj::LoadGeomFromFile(this, aObstruct); | 能 | 纯字符串实参，可写 (char*)0xVA |
| 124 | `0x0056bab0` | `aUiGamemainuiCo_1` | `char[33]` | `addr_arith` | 1 | `UITitle_XJTM_UpdateMonsterEntryint_int_00487c40.json:100` &aUiGamemainuiCo_1[256 * nVal], | 能 | 地址算术/表基址；可写 (char*)0xVA + 偏移，但必须保留索引/边界 |
| 125 | `0x00596228` | `aC_0` | `char[2]` | `string_arg` | 1 | `PalScript_Op_HaveItemvoid_004378e0.json:54` && !UIScene::ProcessInput(v10, (char)aM15, aC_0) | 能 | 纯字符串实参，可写 (char*)0xVA |
| 126 | `0x00592da8` | `aBigmapScriptLo` | `char[27]` | `string_arg` | 1 | `PalScript_ReLoadScriptvoid_00431fb0.json:23` qmemcpy(pExceptionObject, Logger::FormatException((Logger *)ArgList, aBigmapScriptLo), sizeof(pExceptionObject)); | 能 | 纯字符串实参，可写 (char*)0xVA |
| 127 | `0x00608ecc` | `aGfxscriptUiPar` | `char[31]` | `string_arg` | 1 | `Parent_Data_NewEffectvoid_0053fec0.json:15` g_pUIParticleRenderEffect = gbEffectMgr::NewRenderEffect(pEffectMgr, aGfxscriptUiPar, 0); | 能 | 纯字符串实参，可写 (char*)0xVA |
| 128 | `0x005bc940` | `off_5BC940` | `DWORD` | `cmp_or_cast` | 1 | `MainEquipUI_OnMessageint_uint_int_0047b6c0.json:164` v15 = (const void *)off_5BC940; | 不能 | IDB 类型 DWORD 非 char[]，直接 (char*)0xVA 会丢元素类型；应按该类型的数组/标量注解 |
| 129 | `0x005d3e9c` | `aGfxscriptGeomG` | `char[24]` | `string_arg` | 1 | `RenderTarget3_Initvoid_004b65f0.json:7` this->m_ptr_4 = gbEffectMgr::NewRenderEffect(pEffectMgr, aGfxscriptGeomG, 1u); | 能 | 纯字符串实参，可写 (char*)0xVA |
| 130 | `0x005e25f4` | `aSale` | `char[5]` | `addr_arith` | 1 | `PalScript_LoadSceneConfigchar_00522130.json:65` for ( j = aSale; v4(j, g_szSaveStateEndMarker); j += 30 ) | 能 | 地址算术/表基址；可写 (char*)0xVA + 偏移，但必须保留索引/边界 |
| 131 | `0x00583988` | `aHeight` | `char[7]` | `string_arg` | 1 | `PAL3_CheckSystemRequireint_00406310.json:47` Config::ReadSectionAsInt(&v13, aDisplay, aHeight, (unsigned int *)&g_DrvInfo.height, 0x258u); | 能 | 纯字符串实参，可写 (char*)0xVA |
| 132 | `0x005a374c` | `aUiDlgSelbkTga` | `char[17]` | `string_arg` | 1 | `UIGameFrm_InitUIComponentsvoid_0044f130.json:101` UIRoleSelectDialog::CreateDialog((UIRoleSelectDialog *)&this->m_bAnimLoop, 1011, &pRect, (int)this, aUiDlgSelbkTga); | 能 | 纯字符串实参，可写 (char*)0xVA |
| 133 | `0x005c5c90` | `aUiGamemainuiJu_13` | `char[40]` | `string_arg` | 1 | `Object3D_LoadActorModelint_0047fd90.json:50` UIPushButton::LoadTexture((UIPushButton *)&this[1045].m_type, aUiGamemainuiJu_13, g_bDebugMode); | 能 | 纯字符串实参，可写 (char*)0xVA |
| 134 | `0x005d37bc` | `aUiGamemainuiSy_9` | `char[32]` | `string_arg` | 1 | `UITitle_JDHY_PopulateContentvoid_004b0820.json:246` UIPushButton::FormatText(&this->m_unk_0x25DA4, aUiGamemainuiSy_9, g_bDebugMode); | 能 | 纯字符串实参，可写 (char*)0xVA |
| 135 | `0x00583a04` | `aSoftcursor` | `char[11]` | `string_arg` | 1 | `PAL3_CreateGfxWindowvoid_004065f0.json:26` if ( v3 \|\| (PAL3::ParseCmdLine(this, aSoftcursor), v4) ) | 能 | 纯字符串实参，可写 (char*)0xVA |
| 136 | `0x00608b1c` | `aScene` | `char[6]` | `string_arg` | 1 | `gbBinkVideo_PlaySceneMusicchar_char_const_int_0053e510.json:12` PalScript::SetDirectory((PalScript *)&this->m_Cpk.m_tableU.m_audioOvl._pad_tableprefix[132], aScene); | 能 | 纯字符串实参，可写 (char*)0xVA |
| 137 | `0x00608e78` | `aGfxscriptGeomN` | `char[30]` | `string_arg` | 1 | `Parent_Data_NewEffectvoid_0053fec0.json:18` result = gbEffectMgr::NewRenderEffect(pEffectMgr, aGfxscriptGeomN, 0); | 能 | 纯字符串实参，可写 (char*)0xVA |
| 138 | `0x005f75e4` | `aSubgameSkeeWea` | `char[28]` | `string_arg` | 1 | `Initialize_06A0_005306a0.json:53` gbGeomNode::LoadFromFile(v6, aSubgameSkeeWea, 0, 0); | 能 | 纯字符串实参，可写 (char*)0xVA |
| 139 | `0x005d4214` | `aNotSupportedFi` | `char[27]` | `string_arg` | 1 | `ParticleEffect_LoadSceneFilechar_const_char_const_004ba510.json:75` result = MessageBoxA(0, aNotSupportedFi, aInfo, 0); | 能 | 纯字符串实参，可写 (char*)0xVA |
| 140 | `0x00609010` | `aSoftwareSoftst_1` | `char[23]` | `string_arg` | 1 | `WinMain_00541900.json:41` if ( !(unsigned __int8)PAL3_ReadRegistryStr(aSoftwareSoftst_1, aCdriver, (char *)&Data) ) | 能 | 纯字符串实参，可写 (char*)0xVA |
| 141 | `0x005c7500` | `aUiGamemainuiLi_3` | `char[33]` | `string_arg` | 1 | `StateUI_ShowByIdint_00483fa0.json:25` UIPushButton::CreateFromTemplate((UIPushButton *)(v4 + 161520), aUiGamemainuiLi_3, v6); | 能 | 纯字符串实参，可写 (char*)0xVA |
| 142 | `0x005d4230` | `aInfo` | `char[5]` | `string_arg` | 1 | `ParticleEffect_LoadSceneFilechar_const_char_const_004ba510.json:75` result = MessageBoxA(0, aNotSupportedFi, aInfo, 0); | 能 | 纯字符串实参，可写 (char*)0xVA |
| 143 | `0x005d0fa8` | `aUiGamemainuiPa_0` | `char[34]` | `other` | 1 | `SwordUI_Rendervoid_004ad140.json:53` aUiGamemainuiPa_0); | 需实验 | IDB 类型 char[34]；需先在 IDB 确认类型/实测，不能直接判 char* 地址 |
| 144 | `0x005a68b8` | `aSeldlg` | `char[8]` | `cmp_or_cast` | 1 | `UIRoleSelectDialog_CreateDialogint_void_int_char_00451980.json:27` UIListBox::SetColumnHead((UIListBox *)&this->m_bk.m_id, (int)aSeldlg, v10 - v9[0]); | 能 | 比较/强制转型；可写 (char*)0xVA，但需保留比较/类型转换语义 |
| 145 | `0x00583968` | `aRate` | `char[5]` | `string_arg` | 1 | `PAL3_CheckSystemRequireint_00406310.json:50` Config::ReadSectionAsInt(&v13, aDisplay, aRate, (unsigned int *)&g_DrvInfo.refreshrate, 0x3Cu); | 能 | 纯字符串实参，可写 (char*)0xVA |
| 146 | `0x005b1a50` | `aSt_0` | `char[3]` | `string_arg` | 1 | `DealData_LoadStoreConfigchar_00457490.json:35` switch ( DealData::CompareString(this, aSt_0, this->m_LoadTxt.m_token) ) | 能 | 纯字符串实参，可写 (char*)0xVA |
| 147 | `0x005ef66c` | `aSD_7` | `char[6]` | `string_arg` | 1 | `UIEmote_Rendervoid_00529870.json:85` sprintf((char *const)&this->m_ani[0].m_rect, aSD_7, &g_nUIEmoteRenderFormat, this->m_ani[7].m_rect.top); | 能 | 纯字符串实参，可写 (char*)0xVA |
| 148 | `0x005efb20` | `aSubgameEncampm_3` | `char[44]` | `addr_arith` | 1 | `CCBStageScene_CreateCameravoid_0052b3b0.json:140` v18 = aSubgameEncampm_3; | 能 | 地址算术/表基址；可写 (char*)0xVA + 偏移，但必须保留索引/边界 |
| 149 | `0x005c5b68` | `aUiGamemainuiJu_20` | `char[41]` | `cmp_or_cast` | 1 | `Object3D_LoadActorModelint_0047fd90.json:109` (signed __int16)aUiGamemainuiJu_20, | 能 | 比较/强制转型；可写 (char*)0xVA，但需保留比较/类型转换语义 |
| 150 | `0x00590574` | `aLessweight` | `char[11]` | `string_arg` | 1 | `ScriptVM_ExecuteBlockvoid_00424c20.json:1578` v84 = PalScript::SetAppName((PalScript *)g_PAL3_Instance.m_nTodo_140, aLessweight); | 能 | 纯字符串实参，可写 (char*)0xVA |
| 151 | `0x005861b4` | `aLossmoney` | `char[10]` | `string_arg` | 1 | `AddMoney_0040fc90.json:29` v2 = PalScript::SetAppName((PalScript *)g_PAL3_Instance.m_nTodo_140, aLossmoney); | 能 | 纯字符串实参，可写 (char*)0xVA |
| 152 | `0x005c5c10` | `aUiGamemainuiJu_16` | `char[41]` | `cmp_or_cast` | 1 | `Object3D_LoadActorModelint_0047fd90.json:77` (signed __int16)aUiGamemainuiJu_16, | 能 | 比较/强制转型；可写 (char*)0xVA，但需保留比较/类型转换语义 |
| 153 | `0x00583970` | `aDepthbits` | `char[10]` | `string_arg` | 1 | `PAL3_CheckSystemRequireint_00406310.json:49` Config::ReadSectionAsInt(&v13, aDisplay, aDepthbits, (unsigned int *)&g_DrvInfo.depthbits, 0x10u); | 能 | 纯字符串实参，可写 (char*)0xVA |
| 154 | `0x005f9d04` | `asc_5F9D04` | `char[8]` | `string_arg` | 1 | `RoleSystem_ShowHideUIchar_00532410.json:73` lstrcatA((LPSTR)&this->m_fDirZ, asc_5F9D04); | 能 | 纯字符串实参，可写 (char*)0xVA |
| 155 | `0x0059061c` | `aPol` | `char[5]` | `string_arg` | 1 | `GeomNode_InitFromFilegbGeomNode_const_int_00429af0.json:25` if ( !_strcmpi(v5, aPol) ) | 能 | 纯字符串实参，可写 (char*)0xVA |
| 156 | `0x005db6c4` | `dword_5DB6C4` | `DWORD` | `addr_arith` | 1 | `CCBStage_GetRoleIndexint_void_const_char_004fc700.json:8` CCBSystem::CreateUIObj(*(CCBSystem **)&this->UIWnd, (CCBUI **)&dword_5DB6C4, 0, 0x30u); | 不能 | IDB 类型 DWORD 非 char[]，直接 (char*)0xVA 会丢元素类型；应按该类型的数组/标量注解 |
| 157 | `0x00590624` | `aCvd` | `char[5]` | `string_arg` | 1 | `GeomNode_InitFromFilegbGeomNode_const_int_00429af0.json:23` if ( _strcmpi(v5, aCvd) ) | 能 | 纯字符串实参，可写 (char*)0xVA |
| 158 | `0x00608af4` | `aDatascriptMusi` | `char[21]` | `string_arg` | 1 | `gbBinkVideo_SetModeint_0053dd70.json:52` PalScript::LoadFromFile((PalScript *)&this->m_Cpk.m_tableU.m_audioOvl._pad_tableprefix[132], aDatascriptMusi); | 能 | 纯字符串实参，可写 (char*)0xVA |
| 159 | `0x0058378c` | `aCouldNotAlloca_0` | `char[38]` | `string_arg` | 1 | `PAL3_InitGameint_00404800.json:119` qmemcpy(pExceptionObject, Logger::FormatException((Logger *)ArgList, aCouldNotAlloca_0), sizeof(pExceptionObject)); | 能 | 纯字符串实参，可写 (char*)0xVA |
| 160 | `0x00596220` | `aA1` | `char[3]` | `string_arg` | 1 | `PalScript_Op_HaveItemvoid_004378e0.json:56` && !UIScene::ProcessInput(v12, (char)aM15, aA1) | 能 | 纯字符串实参，可写 (char*)0xVA |
| 161 | `0x00590650` | `aM22_0` | `char[4]` | `cmp_or_cast` | 1 | `PalScriptMgr_IsInputBlockedvoid_0042c3a0.json:10` result = UIScene::ProcessInput((UIScene *)this, (char)aM22_0, pszName2); | 能 | 比较/强制转型；可写 (char*)0xVA，但需保留比较/类型转换语义 |
| 162 | `0x00609028` | `aCdriver` | `char[8]` | `string_arg` | 1 | `WinMain_00541900.json:41` if ( !(unsigned __int8)PAL3_ReadRegistryStr(aSoftwareSoftst_1, aCdriver, (char *)&Data) ) | 能 | 纯字符串实参，可写 (char*)0xVA |
| 163 | `0x00608b24` | `aCombat` | `char[7]` | `string_arg` | 1 | `gbBinkVideo_PlayCombatMusicchar_0053e680.json:9` PalScript::SetDirectory((PalScript *)&this->m_Cpk.m_tableU.m_audioOvl._pad_tableprefix[132], aCombat); | 能 | 纯字符串实参，可写 (char*)0xVA |
| 164 | `0x0058de90` | `aM19_0` | `char[4]` | `cmp_or_cast` | 1 | `CombatEnter_00423540.json:10` \|\| (result = (gbGfxManager *)UIScene::ProcessInput(v1, (char)aM19_0, 0), (_BYTE)result) | 能 | 比较/强制转型；可写 (char*)0xVA，但需保留比较/类型转换语义 |
| 165 | `0x005ab8c4` | `aUiFlexMap` | `char[12]` | `string_arg` | 1 | `UIBigMap_InitUIint_int_004528f0.json:17` UINote::Create((UINote *)&this->m_Element[0].m_btn.m_caption[24], 10, (int)&a2, 0, aUiFlexMap); | 能 | 纯字符串实参，可写 (char*)0xVA |
| 166 | `0x005c5cb8` | `aUiGamemainuiJu_12` | `char[44]` | `cmp_or_cast` | 1 | `Object3D_LoadActorModelint_0047fd90.json:49` UIPushButton::LoadResource((UIPushButton *)&this[1045].m_type, (signed __int16)aUiGamemainuiJu_12, g_bDebugMode); | 能 | 比较/强制转型；可写 (char*)0xVA，但需保留比较/类型转换语义 |
| 167 | `0x005a5e20` | `aUiGameoverDiTg` | `char[19]` | `string_arg` | 1 | `UIGameOver_Createvoid_004500f0.json:20` UIPushButton::CreateFromTemplate((UIPushButton *)&this->m_Blood, aUiGameoverDiTg, 0); | 能 | 纯字符串实参，可写 (char*)0xVA |
| 168 | `0x005c5b94` | `aUiGamemainuiJu_19` | `char[37]` | `string_arg` | 1 | `Object3D_LoadActorModelint_0047fd90.json:95` UIPushButton::LoadTexture((UIPushButton *)&this[1049].m_rotDstDir, aUiGamemainuiJu_19, g_bDebugMode); | 能 | 纯字符串实参，可写 (char*)0xVA |
| 169 | `0x005c91a8` | `aCom2` | `char[5]` | `cmp_or_cast` | 1 | `CameraCtrl_CreateCameraUIint_0048d5d0.json:412` UIListBox::SetColumnHead((UIListBox *)&this[60].m_aCameraRuntimeState[940], (int)aCom2, 98); | 能 | 比较/强制转型；可写 (char*)0xVA，但需保留比较/类型转换语义 |
| 170 | `0x005d5448` | `aGfxscriptAddit_0` | `char[31]` | `string_arg` | 1 | `CEffMgr_Createint_int_int_004cda10.json:28` *((_DWORD *)this + 2) = gbEffectMgr::NewRenderEffect(*(gbEffectMgr **)(v9 + 200), aGfxscriptAddit_0, 0); | 能 | 纯字符串实参，可写 (char*)0xVA |
| 171 | `0x0059dae4` | `aGStory` | `char[8]` | `string_arg` | 1 | `UITitle_Updateint_int_0044b0f0.json:109` PtrArray::FindByName(*((PtrArray **)&g_RoleSlotBuf.dword_17AA450 + 147), aGStory); | 能 | 纯字符串实参，可写 (char*)0xVA |
| 172 | `0x00608f24` | `aGfxscriptUiNot_0` | `char[23]` | `string_arg` | 1 | `Parent_Data_NewEffectvoid_0053fec0.json:12` g_pRenderEffect_1895068 = gbEffectMgr::NewRenderEffect(pEffectMgr, aGfxscriptUiNot_0, 0); | 能 | 纯字符串实参，可写 (char*)0xVA |
| 173 | `0x005d53c0` | `aCouldNotMalloc_0` | `char[37]` | `string_arg` | 1 | `LogCreateFailureReport_004cd0d0.json:85` qmemcpy(pExceptionObject, Logger::FormatException((Logger *)v24, aCouldNotMalloc_0), sizeof(pExceptionObject)); | 能 | 纯字符串实参，可写 (char*)0xVA |
| 174 | `0x005d409c` | `aEffectscnLampL` | `char[24]` | `string_arg` | 1 | `UI3DModelNode_LoadActorVisualint_004b7980.json:60` gbGeomNode::LoadFromFile(v10, aEffectscnLampL, 0, 0); | 能 | 纯字符串实参，可写 (char*)0xVA |
| 175 | `0x0058b440` | `dword_58B440` | `DWORD` | `addr_arith` | 1 | `ScriptSystem_Initvoid_0041efa0.json:32` PalScript::SetDirectory((PalScript *)&String, (char *)&dword_58B440); | 不能 | IDB 类型 DWORD 非 char[]，直接 (char*)0xVA 会丢元素类型；应按该类型的数组/标量注解 |
| 176 | `0x005f4d4c` | `aSubgameSkeeSke` | `char[37]` | `string_arg` | 1 | `s_RoleState_LoadSkeletonModelvoid_0052fa50.json:9` gbGeomNode::LoadFromFile((gbGeomNode *)&this->m_WuLing[3].m_rect.top, aSubgameSkeeSke, 0, 0); | 能 | 纯字符串实参，可写 (char*)0xVA |
| 177 | `0x00592e04` | `aScriptSysInitF` | `char[24]` | `string_arg` | 1 | `PalScript_ReLoadScriptvoid_00431fb0.json:11` qmemcpy(pExceptionObject, Logger::FormatException((Logger *)ArgList, aScriptSysInitF), sizeof(pExceptionObject)); | 能 | 纯字符串实参，可写 (char*)0xVA |
| 178 | `0x00583938` | `aEffectSnowTga` | `char[16]` | `string_arg` | 1 | `PAL3_CreateEffectSystemvoid_00405330.json:41` gbSnow::gbSnow(v1, 500, &v10, aEffectSnowTga, 2.0); | 能 | 纯字符串实参，可写 (char*)0xVA |
| 179 | `0x005a6698` | `aUiFlexDlg` | `char[12]` | `string_arg` | 1 | `CJ_FindFile_Createint_void_int_char_00450f90.json:21` UINote::Create((UINote *)&this->m_strRoot[80], 0, (int)pRect, 0, aUiFlexDlg); | 能 | 纯字符串实参，可写 (char*)0xVA |
| 180 | `0x00592dc4` | `aUiBigmapBigmap` | `char[21]` | `string_arg` | 1 | `PalScript_ReLoadScriptvoid_00431fb0.json:20` PtrArray::InsertAt((PtrArray *)&g_nFindScriptState, aUiBigmapBigmap); | 能 | 纯字符串实参，可写 (char*)0xVA |
| 181 | `0x0056e1fc` | `aUiGamemainuiCo_0` | `char[38]` | `addr_arith` | 1 | `StateUI_GetChildPtrint_004a2bd0.json:103` UIPushButton::CreateFromTemplate((UIPushButton *)(v5 + 155292), &aUiGamemainuiCo_0[256 * index], v7); | 能 | 地址算术/表基址；可写 (char*)0xVA + 偏移，但必须保留索引/边界 |
| 182 | `0x005d3700` | `aUiGamemainuiSy_14` | `char[37]` | `string_arg` | 1 | `UITitle_JDHY_PopulateContentvoid_004b0820.json:498` UIScene::SetTexture((UIScene *)this->m_unk_0x45C50, aUiGamemainuiSy_14, g_bDebugMode); | 能 | 纯字符串实参，可写 (char*)0xVA |
| 183 | `0x0056b608` | `dword_56B608` | `skip` | `addr_arith` | 1 | `PropUI_InitPlayerListint_0046df40.json:344` *(&dword_56B608 + this->i), | 需实验 | IDB 类型 skip；需先在 IDB 确认类型/实测，不能直接判 char* 地址 |
| 184 | `0x005d8800` | `dword_5D8800` | `DWORD` | `other` | 1 | `CCBUICtrl_CommandEditDialogProcint_int_int_int_int_004e24c0.json:46` dword_5D8800 = *(_DWORD *)(nVal3 + 12); | 不能 | IDB 类型 DWORD 非 char[]，直接 (char*)0xVA 会丢元素类型；应按该类型的数组/标量注解 |
| 185 | `0x0056d6a8` | `aUiGamemainuiCo_5` | `char[33]` | `addr_arith` | 1 | `UITitle_XJTM_UpdateMonsterEntry2int_int_004999d0.json:99` &aUiGamemainuiCo_5[256 * nVal], | 能 | 地址算术/表基址；可写 (char*)0xVA + 偏移，但必须保留索引/边界 |
| 186 | `0x005d4530` | `aLockBackBuffer` | `char[25]` | `string_arg` | 1 | `RenderTarget_Createvoid_004bdb60.json:10` qmemcpy(pExceptionObject, Logger::FormatException((Logger *)&ArgList, aLockBackBuffer), sizeof(pExceptionObject)); | 能 | 纯字符串实参，可写 (char*)0xVA |
| 187 | `0x005d1008` | `aQ14` | `char[4]` | `cmp_or_cast` | 1 | `SwordUI_OnMessageint_uint_int_004adc30.json:346` if ( UIScene::ProcessInput((UIScene *)v13, (char)aQ14, 0) ) | 能 | 比较/强制转型；可写 (char*)0xVA，但需保留比较/类型转换语义 |
| 188 | `0x005a3760` | `aUiDlgHeadbkTga` | `char[18]` | `string_arg` | 1 | `UIGameFrm_InitUIComponentsvoid_0044f130.json:90` UIDialog::Create(m_aDialogItems, 1002, 180, 50, (int)this, aUiDlgHeadbkTga); | 能 | 纯字符串实参，可写 (char*)0xVA |
| 189 | `0x0056b294` | `dword_56B294` | `skip` | `addr_arith` | 1 | `sub_456C20_00456c20.json:49` *(DWORD *)((char *)&dword_56B294 + i * 4), | 需实验 | IDB 类型 skip；需先在 IDB 确认类型/实测，不能直接判 char* 地址 |
| 190 | `0x005d3834` | `aUiGamemainuiSy_19` | `char[28]` | `string_arg` | 1 | `LineupUI_UpdateProtectPanelint_004b1920.json:31` UIPushButton::CreateFromTemplate(v6, aUiGamemainuiSy_19, v7); | 能 | 纯字符串实参，可写 (char*)0xVA |
| 191 | `0x005d3eb4` | `aGfxscriptGlowG` | `char[19]` | `string_arg` | 1 | `RenderTarget3_Initvoid_004b65f0.json:6` *(_DWORD *)this = gbEffectMgr::NewRenderEffect(pEffectMgr, aGfxscriptGlowG, 0); | 能 | 纯字符串实参，可写 (char*)0xVA |
| 192 | `0x005839fc` | `aXsnd` | `char[5]` | `string_arg` | 1 | `PAL3_CreateGfxWindowvoid_004065f0.json:28` PAL3::ParseCmdLine(this, aXsnd); | 能 | 纯字符串实参，可写 (char*)0xVA |
| 193 | `0x005839f4` | `aXmusic` | `char[7]` | `string_arg` | 1 | `PAL3_CreateGfxWindowvoid_004065f0.json:35` PAL3::ParseCmdLine(this, aXmusic); | 能 | 纯字符串实参，可写 (char*)0xVA |
| 194 | `0x005d41ac` | `dword_5D41AC` | `DWORD` | `string_arg` | 1 | `ParticleEffect_LoadSceneFilechar_const_char_const_004ba510.json:22` if ( g_nFileVersion == dword_5D41AC ) | 不能 | IDB 类型 DWORD 非 char[]，直接 (char*)0xVA 会丢元素类型；应按该类型的数组/标量注解 |
| 195 | `0x0056fe98` | `dword_56FE98` | `skip` | `addr_arith` | 1 | `CCBStage_RunActiveTaskgbMatrixStack_00509b90.json:105` switch ( *(&dword_56FE98 + v11) ) | 需实验 | IDB 类型 skip；需先在 IDB 确认类型/实测，不能直接判 char* 地址 |
| 196 | `0x005e50c0` | `aHockshopGut` | `char[13]` | `string_arg` | 1 | `sub_523B90_00523b90.json:14` PtrArray::FindByName((PtrArray *)this, aHockshopGut); | 能 | 纯字符串实参，可写 (char*)0xVA |
| 197 | `0x005c91b0` | `aCom1` | `char[5]` | `cmp_or_cast` | 1 | `CameraCtrl_CreateCameraUIint_0048d5d0.json:411` UIListBox::SetColumnHead((UIListBox *)&this[60].m_aCameraRuntimeState[940], (int)aCom1, 98); | 能 | 比较/强制转型；可写 (char*)0xVA，但需保留比较/类型转换语义 |
| 198 | `0x00596214` | `aD1` | `char[3]` | `string_arg` | 1 | `PalScript_Op_HaveItemvoid_004378e0.json:59` && !UIScene::ProcessInput(v15, (char)aM15, aD1) | 能 | 纯字符串实参，可写 (char*)0xVA |
| 199 | `0x005d542c` | `aGfxscriptAlpha_0` | `char[28]` | `string_arg` | 1 | `CEffMgr_Createint_int_int_004cda10.json:29` *((_DWORD *)this + 3) = gbEffectMgr::NewRenderEffect(*(gbEffectMgr **)(*(_DWORD *)this + 200), aGfxscriptAlpha_0, 0); | 能 | 纯字符串实参，可写 (char*)0xVA |
| 200 | `0x005839d8` | `aScursor` | `char[8]` | `string_arg` | 1 | `PAL3_CreateGfxWindowvoid_004065f0.json:57` PAL3::ParseCmdLine(this, aScursor); | 能 | 纯字符串实参，可写 (char*)0xVA |
| 201 | `0x0056bfb0` | `aUiGamemainuiCo_2` | `char[41]` | `addr_arith` | 1 | `ArcSceneMonster_CreateInfoPanelint_int_int_int_int_00487f80.json:118` UIPushButton::CreateFromTemplate((UIPushButton *)(v8 + 215652), &aUiGamemainuiCo_2[256 * nVal], v19); | 能 | 地址算术/表基址；可写 (char*)0xVA + 偏移，但必须保留索引/边界 |
| 202 | `0x00608f58` | `aGfxscriptUiTlG` | `char[20]` | `string_arg` | 1 | `Parent_Data_NewEffectvoid_0053fec0.json:10` g_pUITileRenderEffect = gbEffectMgr::NewRenderEffect(pEffectMgr, aGfxscriptUiTlG, 0); | 能 | 纯字符串实参，可写 (char*)0xVA |
| 203 | `0x005f9cd4` | `aN_0` | `char[10]` | `string_arg` | 1 | `RoleSystem_ShowHideUIchar_00532410.json:88` lstrcatA((LPSTR)&this->m_fDirZ, aN_0); | 能 | 纯字符串实参，可写 (char*)0xVA |
| 204 | `0x005839ac` | `aRegisterclassF` | `char[22]` | `string_arg` | 1 | `PAL3_CheckSystemRequireint_00406310.json:38` qmemcpy(pExceptionObject, Logger::FormatException((Logger *)&v16, aRegisterclassF), sizeof(pExceptionObject)); | 能 | 纯字符串实参，可写 (char*)0xVA |
| 205 | `0x005bee2c` | `aSmelt` | `char[6]` | `cmp_or_cast` | 1 | `MainEquipUI_InitMainEquipUIint_00479890.json:364` UIListBox::SetColumnHead((UIListBox *)&this->me_Role[2].m_EquipAdorn1.m_caption[20], (int)aSmelt, 111); | 能 | 比较/强制转型；可写 (char*)0xVA，但需保留比较/类型转换语义 |
| 206 | `0x0059ba98` | `aMId` | `char[5]` | `string_arg` | 1 | `PalScript_SetDialogTemplatechar_char_0044b8a0.json:23` switch ( DealData::CompareString((DealData *)this, aMId, (LPCSTR)this) ) | 能 | 纯字符串实参，可写 (char*)0xVA |
| 207 | `0x005e2540` | `aHlE` | `char[5]` | `addr_arith` | 1 | `PalScript_LoadSceneConfigchar_00522130.json:44` for ( i = aHlE; ; i += 30 ) | 能 | 地址算术/表基址；可写 (char*)0xVA + 偏移，但必须保留索引/边界 |
| 208 | `0x005d5410` | `aFewOfNodeInMet` | `char[28]` | `string_arg` | 1 | `LogCreateFailureReport_004cd0d0.json:41` qmemcpy(pExceptionObject, Logger::FormatException((Logger *)v24, aFewOfNodeInMet), sizeof(pExceptionObject)); | 能 | 纯字符串实参，可写 (char*)0xVA |
| 209 | `0x00596218` | `aC1` | `char[3]` | `string_arg` | 1 | `PalScript_Op_HaveItemvoid_004378e0.json:58` && !UIScene::ProcessInput(v14, (char)aM15, aC1) | 能 | 纯字符串实参，可写 (char*)0xVA |
| 210 | `0x005fc3a8` | `flt_5FC3A8` | `float` | `other` | 1 | `gbBinkVideo_LoadScreenScenedouble_float_00533250.json:62` resulta = flt_5FC3A8 * *(float *)&result; | 不能 | IDB 类型 float 非 char[]，直接 (char*)0xVA 会丢元素类型；应按该类型的数组/标量注解 |
| 211 | `0x005c91a0` | `aCom3` | `char[5]` | `cmp_or_cast` | 1 | `CameraCtrl_CreateCameraUIint_0048d5d0.json:413` UIListBox::SetColumnHead((UIListBox *)&this[60].m_aCameraRuntimeState[940], (int)aCom3, 98); | 能 | 比较/强制转型；可写 (char*)0xVA，但需保留比较/类型转换语义 |
| 212 | `0x005961e0` | `aRemoveteam` | `char[11]` | `string_arg` | 1 | `PalScript_Op_RoleActivevoid_004351a0.json:54` v9 = PalScript::SetAppName((PalScript *)g_PAL3_Instance.m_nTodo_140, aRemoveteam); | 能 | 纯字符串实参，可写 (char*)0xVA |
| 213 | `0x0058b7d8` | `aXmouse` | `char[7]` | `string_arg` | 1 | `Scene_ResetTransitionvoid_00421ea0.json:14` v4 = PalScript::SetAppName((PalScript *)g_PAL3_Instance.m_nTodo_140, aXmouse); | 能 | 纯字符串实参，可写 (char*)0xVA |
| 214 | `0x0056b3c8` | `dword_56B3C8` | `skip` | `addr_arith` | 1 | `SaleUI_InitCombatUIint_0045b990.json:456` *(&dword_56B3C8 + v36), | 需实验 | IDB 类型 skip；需先在 IDB 确认类型/实测，不能直接判 char* 地址 |
| 215 | `0x0056eb18` | `aUiGamemainuiSt_0` | `char[34]` | `addr_arith` | 1 | `StateUI_FindChildint_004a2f90.json:30` UIPushButton::CreateFromTemplate((UIPushButton *)(v4 + 157392), &aUiGamemainuiSt_0[256 * id], v6); | 能 | 地址算术/表基址；可写 (char*)0xVA + 偏移，但必须保留索引/边界 |
| 216 | `0x005d0fcc` | `aUiGamemainuiPa_1` | `char[35]` | `string_arg` | 3 | `LoadMainUITexture_00528d50.json:27` RenderTarget::LoadTexture((RenderTarget *)v4, aUiGamemainuiPa_1); | 能 | 纯字符串实参，可写 (char*)0xVA |
| 217 | `0x005f2424` | `aSubgameEncampm_5` | `char[30]` | `string_arg` | 1 | `PalScript_LoadEncampConfigvoid_0052be40.json:7` PalScript::LoadFromFile((PalScript *)&this->m_EncampConfig, aSubgameEncampm_5); | 能 | 纯字符串实参，可写 (char*)0xVA |
| 218 | `0x005c9198` | `aPercent` | `char[8]` | `cmp_or_cast` | 1 | `CameraCtrl_CreateCameraUIint_0048d5d0.json:414` UIListBox::SetColumnHead((UIListBox *)&this[60].m_aCameraRuntimeState[940], (int)aPercent, 36); | 能 | 比较/强制转型；可写 (char*)0xVA，但需保留比较/类型转换语义 |
| 219 | `0x00583a14` | `aMisc` | `char[5]` | `string_arg` | 1 | `PAL3_ParseCmdLinechar_const_004066f0.json:30` Config::ReadSectionAsInt(FileName, aMisc, (char *)lpCmdLine, &param_3, 0); | 能 | 纯字符串实参，可写 (char*)0xVA |
| 220 | `0x00608eec` | `aGfxscriptUiTex_0` | `char[27]` | `string_arg` | 1 | `Parent_Data_NewEffectvoid_0053fec0.json:14` g_pTexColorEffect = (int)gbEffectMgr::NewRenderEffect(pEffectMgr, aGfxscriptUiTex_0, 0); | 能 | 纯字符串实参，可写 (char*)0xVA |
| 221 | `0x005bee34` | `aBone` | `char[5]` | `cmp_or_cast` | 1 | `MainEquipUI_InitMainEquipUIint_00479890.json:362` UIListBox::SetColumnHead((UIListBox *)&this->me_Role[2].m_EquipAdorn1.m_caption[20], (int)aBone, 111); | 能 | 比较/强制转型；可写 (char*)0xVA，但需保留比较/类型转换语义 |
| 222 | `0x005e9090` | `asc_5E9090` | `char[9]` | `string_arg` | 1 | `CCBUICtrl_UpdateCaptionsvoid_00527610.json:117` lstrcatA((LPSTR)&this->m_aGravityParams[5], asc_5E9090); | 能 | 纯字符串实参，可写 (char*)0xVA |
| 223 | `0x0058397c` | `aColorbits` | `char[10]` | `string_arg` | 1 | `PAL3_CheckSystemRequireint_00406310.json:48` Config::ReadSectionAsInt(&v13, aDisplay, aColorbits, (unsigned int *)&g_DrvInfo.colorbits, 0x10u); | 能 | 纯字符串实参，可写 (char*)0xVA |
| 224 | `0x005d374c` | `aUiGamemainuiSy_12` | `char[41]` | `string_arg` | 1 | `UITitle_JDHY_PopulateContentvoid_004b0820.json:399` UIPushButton::CreateFromTemplate((UIPushButton *)&this->m_unk_0x45DF8, aUiGamemainuiSy_12, v54); | 能 | 纯字符串实参，可写 (char*)0xVA |
| 225 | `0x005ab890` | `aUiSceneMapComp` | `char[25]` | `string_arg` | 1 | `UIBigMap_InitUIint_int_004528f0.json:43` UIPushButton::CreateFromTemplate((UIPushButton *)&this->m_Element[0].m_btn.m_pfather, aUiSceneMapComp, 0); | 能 | 纯字符串实参，可写 (char*)0xVA |
| 226 | `0x005d5394` | `aCouldNotMalloc_1` | `char[42]` | `string_arg` | 1 | `LogCreateFailureReport_004cd0d0.json:127` qmemcpy(v25, Logger::FormatException((Logger *)&v26, aCouldNotMalloc_1), sizeof(v25)); | 能 | 纯字符串实参，可写 (char*)0xVA |
| 227 | `0x0060892c` | `aFv` | `char[3]` | `string_arg` | 1 | `Logger_RegisterCallbacksvoid_0053ce90.json:7` aFv, | 能 | 纯字符串实参，可写 (char*)0xVA |
| 228 | `0x005961ec` | `aAddteam` | `char[8]` | `string_arg` | 1 | `PalScript_Op_RoleActivevoid_004351a0.json:49` v9 = PalScript::SetAppName((PalScript *)g_PAL3_Instance.m_nTodo_140, aAddteam); | 能 | 纯字符串实参，可写 (char*)0xVA |
| 229 | `0x0058de7c` | `aQ08f` | `char[5]` | `string_arg` | 1 | `LoadScene_00422950.json:71` \|\| UIScene::ProcessInput(v11, (char)pszBuf, aQ08f) | 能 | 纯字符串实参，可写 (char*)0xVA |
| 230 | `0x00592d84` | `aPal3lang` | `char[9]` | `string_arg` | 1 | `PalScript_LoadScriptint_00430290.json:24` PalScript::SetDirectory((PalScript *)(&v16.m_ptr_4 + 5), aPal3lang); | 能 | 纯字符串实参，可写 (char*)0xVA |
| 231 | `0x0059063c` | `aG01Cvd` | `char[8]` | `string_arg` | 1 | `RoleSystem_ProcessActionvoid_0042a010.json:122` if ( _strcmpi((const char *)&this->m_szModelName, aG01Cvd) | 能 | 纯字符串实参，可写 (char*)0xVA |
| 232 | `0x005c5a98` | `aUiGamemainuiJu_3` | `char[35]` | `string_arg` | 1 | `MainEquipUI_CreateUIvoid_0047ecb0.json:117` PalScript::OpenScript((PalScript *)&this->me_Role[1].m_EquipAdorn2.m_caption[68], aUiGamemainuiJu_3, g_bDebugMode); | 能 | 纯字符串实参，可写 (char*)0xVA |
| 233 | `0x005c74dc` | `aUiGamemainuiLi_4` | `char[33]` | `string_arg` | 1 | `StateUI_ShowByIdint_00483fa0.json:32` UIPushButton::CreateFromTemplate((UIPushButton *)(v4 + 161824), aUiGamemainuiLi_4, v7); | 能 | 纯字符串实参，可写 (char*)0xVA |
| 234 | `0x00608b40` | `aTName` | `char[7]` | `string_arg` | 1 | `TextureLib_AddEntryFromConfigchar_char_0053f680.json:17` v5 = TextureLib::CheckEndKey(this, aTName, lpString2); | 能 | 纯字符串实参，可写 (char*)0xVA |
| 235 | `0x00608ca0` | `aEndKey` | `char[8]` | `string_arg` | 1 | `CheckEndKey_TextureLib_QAEHPBPB_Z_0053f500.json:7` if ( !lstrcmpA(lpString1, aEndKey) ) | 能 | 纯字符串实参，可写 (char*)0xVA |
| 236 | `0x0058b484` | `aViewm` | `char[6]` | `string_arg` | 1 | `UIManager_Rendervoid_0041f370.json:108` gbRenderEffect::SetVariant(*(gbRenderEffect **)&this->_gap_004[8], aViewm, &v21); | 能 | 纯字符串实参，可写 (char*)0xVA |
| 237 | `0x005d8dbc` | `dword_5D8DBC` | `DWORD` | `addr_arith` | 1 | `sub_4FA760_004fa760.json:52` this[1].m_selcolor = (gbTexture_D3D *)*(&dword_5D8DBC + v6); | 不能 | IDB 类型 DWORD 非 char[]，直接 (char*)0xVA 会丢元素类型；应按该类型的数组/标量注解 |
| 238 | `0x0058b48c` | `aGfxscriptShado_0` | `char[24]` | `string_arg` | 1 | `UIManager_LoadShadowTexturevoid_0041f5e0.json:16` *(_DWORD *)&this->_gap_004[8] = gbEffectMgr::NewRenderEffect(gfxMgr->pEffectMgr, aGfxscriptShado_0, 0); | 能 | 纯字符串实参，可写 (char*)0xVA |
| 239 | `0x0058377c` | `aObjectG02Cvd` | `char[15]` | `string_arg` | 1 | `PAL3_InitGameint_00404800.json:197` gbGeomNode::LoadFromFile(v41, aObjectG02Cvd, 0, 0); | 能 | 纯字符串实参，可写 (char*)0xVA |
| 240 | `0x0058de88` | `aM25` | `char[4]` | `cmp_or_cast` | 1 | `CombatEnter_00423540.json:12` \|\| (result = (gbGfxManager *)UIScene::ProcessInput(v3, (char)aM25, 0), (_BYTE)result) ) | 能 | 比较/强制转型；可写 (char*)0xVA，但需保留比较/类型转换语义 |
| 241 | `0x005d3728` | `aUiGamemainuiSy_13` | `char[34]` | `string_arg` | 1 | `UITitle_JDHY_PopulateContentvoid_004b0820.json:412` UIScene::SetTexture((UIScene *)this->m_unk_0x45B40, aUiGamemainuiSy_13, g_bDebugMode); | 能 | 纯字符串实参，可写 (char*)0xVA |
| 242 | `0x005c74c0` | `aUiGamemainuiLi_1` | `char[28]` | `string_arg` | 1 | `StateUI_CreatePreviewSceneRoleStatePanel_00483650.json:247` Object3D::Load((Object3D *)this->m_unk_0x26fb0, aUiGamemainuiLi_1, 0); | 能 | 纯字符串实参，可写 (char*)0xVA |
| 243 | `0x005ab8ac` | `aUiSceneMapBase` | `char[22]` | `string_arg` | 1 | `UIBigMap_InitUIint_int_004528f0.json:32` UIPushButton::CreateFromTemplate((UIPushButton *)&this->ms_BigMap.m_bcreateok, aUiSceneMapBase, 0); | 能 | 纯字符串实参，可写 (char*)0xVA |
| 244 | `0x005d4394` | `aEffectGbpartic_0` | `char[32]` | `string_arg` | 1 | `RenderTargetNode_CreateParticleEffectint_004bd880.json:17` gbParticleEffect::LoadFromFile(v5, aEffectGbpartic_0); | 能 | 纯字符串实参，可写 (char*)0xVA |
| 245 | `0x005861fc` | `aEffectGbpartic` | `char[27]` | `string_arg` | 1 | `PalScript_InitParticleSlhtPalScript_00410840.json:23` gbParticleEffect::LoadFromFile(v5, aEffectGbpartic); | 能 | 纯字符串实参，可写 (char*)0xVA |
| 246 | `0x005c5bbc` | `aUiGamemainuiJu_18` | `char[41]` | `cmp_or_cast` | 1 | `Object3D_LoadActorModelint_0047fd90.json:93` (signed __int16)aUiGamemainuiJu_18, | 能 | 比较/强制转型；可写 (char*)0xVA，但需保留比较/类型转换语义 |
| 247 | `0x005bc914` | `off_5BC914` | `DWORD` | `cmp_or_cast` | 1 | `MainEquipUI_OnMessageint_uint_int_0047b6c0.json:105` v14 = (const void *)off_5BC914; | 不能 | IDB 类型 DWORD 非 char[]，直接 (char*)0xVA 会丢元素类型；应按该类型的数组/标量注解 |
| 248 | `0x00608e98` | `aGfxscriptUiAdd` | `char[26]` | `string_arg` | 1 | `Parent_Data_NewEffectvoid_0053fec0.json:17` g_pUIAddRenderEffect = gbEffectMgr::NewRenderEffect(pEffectMgr, aGfxscriptUiAdd, 0); | 能 | 纯字符串实参，可写 (char*)0xVA |
| 249 | `0x0058de74` | `aQ08p` | `char[5]` | `string_arg` | 1 | `LoadScene_00422950.json:72` \|\| UIScene::ProcessInput(v12, (char)pszBuf, aQ08p) ) | 能 | 纯字符串实参，可写 (char*)0xVA |
| 250 | `0x0058376c` | `aObjectG03Cvd` | `char[15]` | `string_arg` | 1 | `PAL3_InitGameint_00404800.json:213` gbGeomNode::LoadFromFile(v44, aObjectG03Cvd, 0, 0); | 能 | 纯字符串实参，可写 (char*)0xVA |
| 251 | `0x005bc6e0` | `aCombatDataCoul` | `char[27]` | `string_arg` | 1 | `PAL_GDB_PAL_GDBvoid_00478e00.json:16` qmemcpy(pExceptionObject, Logger::FormatException((Logger *)&ArgList, aCombatDataCoul), sizeof(pExceptionObject)); | 能 | 纯字符串实参，可写 (char*)0xVA |
| 252 | `0x00608940` | `dword_608940` | `DWORD` | `addr_arith` | 1 | `Logger_RegisterCallbacksvoid_0053ce90.json:3` Logger::RegisterCallback(this, (int *)ClearInactiveRoles, (char *)&dword_608940, desc); | 不能 | IDB 类型 DWORD 非 char[]，直接 (char*)0xVA 会丢元素类型；应按该类型的数组/标量注解 |
| 253 | `0x00608fdc` | `aPal3` | `char[5]` | `string_arg` | 1 | `WinMain_00541900.json:49` if ( MessageBoxA(0, Text, aPal3, 0x41u) == 2 ) | 能 | 纯字符串实参，可写 (char*)0xVA |
| 254 | `0x005c5c64` | `aUiGamemainuiJu_14` | `char[41]` | `cmp_or_cast` | 1 | `Object3D_LoadActorModelint_0047fd90.json:62` UIPushButton::LoadResource((UIPushButton *)&this[1046].m_dist, (signed __int16)aUiGamemainuiJu_14, g_bDebugMode); | 能 | 比较/强制转型；可写 (char*)0xVA，但需保留比较/类型转换语义 |
| 255 | `0x005a8fc8` | `aUiSceneFaceBkT` | `char[21]` | `string_arg` | 1 | `UITitle_BBTY_CreateFromScriptvoid_00451e50.json:32` UIPushButton::CreateFromTemplate((UIPushButton *)(&this->m_btn[0].m_benable_snd + 12), aUiSceneFaceBkT, 0); | 能 | 纯字符串实参，可写 (char*)0xVA |
| 256 | `0x00608eb4` | `aGfxscriptUiAlp` | `char[23]` | `string_arg` | 1 | `Parent_Data_NewEffectvoid_0053fec0.json:16` g_pUIAlphaRenderEffect = gbEffectMgr::NewRenderEffect(pEffectMgr, aGfxscriptUiAlp, 0); | 能 | 纯字符串实参，可写 (char*)0xVA |
| 257 | `0x005d37f8` | `aUiGamemainuiSy_7` | `char[32]` | `string_arg` | 1 | `UITitle_JDHY_PopulateContentvoid_004b0820.json:233` UIPushButton::FormatText(&this->m_unk_0x25CAC, aUiGamemainuiSy_7, g_bDebugMode); | 能 | 纯字符串实参，可写 (char*)0xVA |
| 258 | `0x005c5c3c` | `aUiGamemainuiJu_15` | `char[37]` | `string_arg` | 1 | `Object3D_LoadActorModelint_0047fd90.json:63` UIPushButton::LoadTexture((UIPushButton *)&this[1046].m_dist, aUiGamemainuiJu_15, g_bDebugMode); | 能 | 纯字符串实参，可写 (char*)0xVA |
| 259 | `0x006089c0` | `aAt` | `char[3]` | `string_arg` | 1 | `LogMessage_0053d030.json:8` result = fopen("Pal3Log.txt", aAt); | 能 | 纯字符串实参，可写 (char*)0xVA |
| 260 | `0x00596210` | `aM08` | `char[4]` | `cmp_or_cast` | 1 | `PalScript_Op_HaveItemvoid_004378e0.json:60` && !UIScene::ProcessInput(v16, (char)aM08, a3) ) | 能 | 比较/强制转型；可写 (char*)0xVA，但需保留比较/类型转换语义 |
| 261 | `0x005a6670` | `aUiSceneTimeclo` | `char[23]` | `string_arg` | 1 | `CJ_FindFile_Createint_void_int_char_00450f90.json:56` UIPushButton::CreateFromTemplate((UIPushButton *)&this->m_strbuf[36], aUiSceneTimeclo, 0); | 能 | 纯字符串实参，可写 (char*)0xVA |
| 262 | `0x00583950` | `aWindowCreateFa` | `char[21]` | `string_arg` | 1 | `PAL3_CheckSystemRequireint_00406310.json:76` qmemcpy(v14, Logger::FormatException((Logger *)&v17, aWindowCreateFa), sizeof(v14)); | 能 | 纯字符串实参，可写 (char*)0xVA |
| 263 | `0x0059621c` | `aB1` | `char[3]` | `string_arg` | 1 | `PalScript_Op_HaveItemvoid_004378e0.json:57` && !UIScene::ProcessInput(v13, (char)aM15, aB1) | 能 | 纯字符串实参，可写 (char*)0xVA |
| 264 | `0x005d3778` | `aUiGamemainuiSy_11` | `char[35]` | `string_arg` | 1 | `UITitle_JDHY_PopulateContentvoid_004b0820.json:387` UIPushButton::CreateFromTemplate((UIPushButton *)&this->m_unk_0x45D60, aUiGamemainuiSy_11, v52); | 能 | 纯字符串实参，可写 (char*)0xVA |
| 265 | `0x00592d9c` | `aBegin` | `char[6]` | `string_arg` | 1 | `PalScript_SetDirectorychar_004319f0.json:22` v3 = _strcmpi((const char *)this, aBegin) == 0; | 能 | 纯字符串实参，可写 (char*)0xVA |
| 266 | `0x00592ddc` | `aSystemScriptLo` | `char[27]` | `string_arg` | 1 | `PalScript_ReLoadScriptvoid_00431fb0.json:17` qmemcpy(pExceptionObject, Logger::FormatException((Logger *)ArgList, aSystemScriptLo), sizeof(pExceptionObject)); | 能 | 纯字符串实参，可写 (char*)0xVA |
| 267 | `0x005d4178` | `aEffectStonePol` | `char[17]` | `string_arg` | 1 | `ScreenEffectNode_LoadTextureint_004b7d30.json:61` gbGeomNode::LoadFromFile(v7, aEffectStonePol, 0, 0); | 能 | 纯字符串实参，可写 (char*)0xVA |
| 268 | `0x005839e0` | `aMotionblur` | `char[11]` | `string_arg` | 1 | `PAL3_CreateGfxWindowvoid_004065f0.json:49` PAL3::ParseCmdLine(this, aMotionblur); | 能 | 纯字符串实参，可写 (char*)0xVA |
| 269 | `0x005d4b90` | `aGfxscriptGeomF` | `char[22]` | `string_arg` | 1 | `ScreenEffectRingNode_LoadResourcesint_004befb0.json:46` this->m_pGeomRenderEffect = gbEffectMgr::NewRenderEffect(gfxMgr->pEffectMgr, aGfxscriptGeomF, 0); | 能 | 纯字符串实参，可写 (char*)0xVA |
| 270 | `0x006089b0` | `aEnginelogTxt` | `char[14]` | `string_arg` | 1 | `InitLogFiles_0053cf80.json:9` result = fopen(aEnginelogTxt, aWt); | 能 | 纯字符串实参，可写 (char*)0xVA |
| 271 | `0x0056dba8` | `aUiGamemainuiCo_6` | `char[41]` | `addr_arith` | 1 | `ArcSceneMonster_CreateStatusPanelint_int_int_int_int_00499cc0.json:118` UIPushButton::CreateFromTemplate((UIPushButton *)(v8 + 159204), &aUiGamemainuiCo_6[256 * nVal], v19); | 能 | 地址算术/表基址；可写 (char*)0xVA + 偏移，但必须保留索引/边界 |
| 272 | `0x005c5b40` | `aUiGamemainuiJu_21` | `char[37]` | `string_arg` | 1 | `Object3D_LoadActorModelint_0047fd90.json:111` UIPushButton::LoadTexture((UIPushButton *)&this[1051].m_pCamera, aUiGamemainuiJu_21, g_bDebugMode); | 能 | 纯字符串实参，可写 (char*)0xVA |
| 273 | `0x0058de8c` | `aM20_0` | `char[4]` | `cmp_or_cast` | 1 | `CombatEnter_00423540.json:11` \|\| (result = (gbGfxManager *)UIScene::ProcessInput(v2, (char)aM20_0, 0), (_BYTE)result) | 能 | 比较/强制转型；可写 (char*)0xVA，但需保留比较/类型转换语义 |
| 274 | `0x0058366c` | `aWd003` | `char[6]` | `addr_arith` | 1 | `CCBRoleState_CalcCombatDamagevoid_const_uint_004eef20.json:247` v18 = aWd003; | 能 | 地址算术/表基址；可写 (char*)0xVA + 偏移，但必须保留索引/边界 |

## §6 复现
```bash
python3 -m json.tool data/status/litpool_symbol_triage.json >/dev/null
python3 - <<'PY'
import json,collections
d=json.load(open("data/status/litpool_symbol_triage.json"))
print("rows",len(d["rows"])); print(collections.Counter(r["form"] for r in d["rows"])); print(collections.Counter(r["addr_rewrite"] for r in d["rows"]))
PY
```
完整分类脚本（本卡执行时放在 `/tmp/build678.py`，不写仓库；粘贴即可复跑；它只写 JSON，不写注解）：
```python
import re,os,json,collections,sys
DOC='docs/audit/2026-12-11-forced-pool-residual.md'
OUT='data/status/litpool_symbol_triage.json'
JOUT='docs/audit/2026-12-11-litpool-symbol-triage.md'
text=open(DOC).read()
rows=[]
for line in text.splitlines():
    m=re.match(r'\|\s*`(0x[0-9a-fA-F]+)`\s*\|\s*`([^`]*)`\s*\|\s*`([^`]*)`\s*\|\s*(\d+)\s*\|\s*(\d+)\s*\|',line)
    if m:
        rows.append({'va':int(m.group(1),16),'decomp_name':m.group(2),'pool_name':m.group(3),'old_refs':int(m.group(4)),'old_files':int(m.group(5))})
ida={int(k,16):v for k,v in json.load(open('asm/pal3/ida_structs.json'))['_globals'].items()}
files=[p for p in sorted(os.listdir('asm/pal3/decomp')) if p.endswith('.json') and not p.startswith('_')]
decomp=[]
for p in files:
    try: d=json.load(open('asm/pal3/decomp/'+p,errors='ignore'))
    except Exception: continue
    c=d.get('decompiled_c') or ''
    decomp.append((p,c.splitlines()))
def symof(r):
    n=r['pool_name'] if r['pool_name']!='None' else r['decomp_name']
    return n if re.match(r'^[A-Za-z_]\w*$',n) else None
def is_decl_line(ln,n):
    # crude: line starts with type and name, no call
    return bool(re.match(r'^\s*(?:const\s+)?(?:unsigned\s+|signed\s+|struct\s+|class\s+)*[A-Za-z_]\w*(?:\s*\*+)?\s+'+re.escape(n)+r'\b',ln)) and '(' not in ln
for r in rows:
    n=symof(r); r['name']=n; r['refs']=[]; r['ref_count']=0
    if not n: continue
    pat=re.compile(r'(?<![A-Za-z0-9_])'+re.escape(n)+r'(?![A-Za-z0-9_])')
    seen=set()
    for p,lines in decomp:
        for i,ln in enumerate(lines,1):
            if pat.search(ln):
                key=(p,i)
                if key in seen: continue
                seen.add(key); r['ref_count']+=1
                if len(r['refs'])<4:
                    r['refs'].append({'file':p,'line':i,'text':ln.strip()[:300]})
def classify(refs,n):
    forms=set()
    for x in refs:
        ln=x['text']
        # remove comments? keep
        if re.search(r'&\s*'+re.escape(n)+r'\s*\[',ln) or re.search(r'(?<![\w])'+re.escape(n)+r'\s*\[',ln) or re.search(r'(?<![\w])'+re.escape(n)+r'\s*[+\-]\s*(?:0x[0-9A-Fa-f]+|\d+|[A-Za-z_]\w*)',ln) or re.search(r'&\s*'+re.escape(n)+r'\b',ln) or (re.search(r'\bfor\s*\(',ln) and re.search(r'(?<![\w])'+re.escape(n)+r'(?![\w])',ln)) or re.search(r'=\s*'+re.escape(n)+r'\s*;',ln):
            forms.add('addr_arith'); continue
        if re.search(r'\(\s*(?:const\s+|signed\s+|unsigned\s+)*(?:__int16|__int32|__int64|char|unsigned char|signed char|int|unsigned int|void|DWORD|LPSTR|LPCSTR|BYTE|WORD|short|long|float|double)\s*\*?\s*\)\s*'+re.escape(n),ln) or re.search(r'(?<![\w])'+re.escape(n)+r'\s*(?:==|!=|<=|>=|<|>)\s*',ln) or re.search(r'\bstrcmp\w*\s*\([^;)]*'+re.escape(n),ln):
            forms.add('cmp_or_cast'); continue
        if ('(' in ln and ')' in ln and re.search(r'\w[\w:]*\s*\([^;]*'+re.escape(n)+r'[^;]*\)',ln)) or re.search(r'(?<![\w])'+re.escape(n)+r'\s*[,)]\s*$',ln):
            forms.add('string_arg'); continue
        forms.add('other')
    return forms
cnt=collections.Counter(); out=[]
for r in rows:
    if r['ref_count']==0: continue
    n=r['name']; forms=classify(r['refs'],n) or {'other'}
    # primary priority
    form=next((f for f in ('addr_arith','cmp_or_cast','string_arg','other') if f in forms))
    # forms list stable
    r['forms']=sorted(forms)
    r['form']=form
    r['idb_type']=ida.get(r['va'],{}).get('type','')
    t=r['idb_type']
    if r['va'] not in ida or not t or t=='skip':
        rewrite='需实验'
    elif not (t.startswith('char') or t.startswith('unsigned char')):
        rewrite='不能'
    elif form in ('string_arg','addr_arith','cmp_or_cast'):
        rewrite='能'
    else:
        rewrite='需实验'
    r['addr_rewrite']=rewrite
    if t.startswith('char'): r['is_string']=True
    elif not t or t=='skip': r['is_string']=None
    else: r['is_string']=False
    if rewrite=='不能':
        r['reason']='IDB 类型 %s 非 char[]，直接 (char*)0xVA 会丢元素类型；应按该类型的数组/标量注解' % t
    elif rewrite=='需实验':
        r['reason']='IDB 类型 %s；需先在 IDB 确认类型/实测，不能直接判 char* 地址' % (t or 'missing')
    elif form=='string_arg':
        r['reason']='纯字符串实参，可写 (char*)0xVA'
    elif form=='addr_arith':
        r['reason']='地址算术/表基址；可写 (char*)0xVA + 偏移，但必须保留索引/边界'
    elif form=='cmp_or_cast':
        r['reason']='比较/强制转型；可写 (char*)0xVA，但需保留比较/类型转换语义'
    else:
        r['reason']='其它上下文；需实验'
    cnt[form]+=1
    out.append(r)
print('total',len(rows),'ref',len(out),'forms',cnt)
print('types',collections.Counter(r['idb_type'] for r in out).most_common(15))
print('rewrite',collections.Counter(r['addr_rewrite'] for r in out))
print('samples')
for r in out[:12]: print(r['va'],r['name'],r['idb_type'],r['form'],r['addr_rewrite'],r['refs'][:1])
meta={
 'population':len(out),'candidate_353':len(rows),'current_ref_79':len(rows)-len(out),
 'task_card_259':259,
 'population_note':'353 candidates from forced-pool-residual.md; current decomp (excluding _stale_purged) leaves 274 with >=1 identifier occurrence and 79 with none. The card 259 came from #676 un-conditional strlit intermediate state; after non-text strlit rollback the current true value is 274. Lead thread seq3 approved using 274 with this note.',
 'source':'docs/audit/2026-12-11-forced-pool-residual.md + asm/pal3/decomp/*.json (current, _stale_purged excluded) + asm/pal3/ida_structs.json._globals',
 'form_counts':dict(collections.Counter(r['form'] for r in out)),
 'addr_rewrite_counts':dict(collections.Counter(r['addr_rewrite'] for r in out)),
 'true_string_addr_arith':sum(1 for r in out if r['is_string'] and r['form']=='addr_arith'),
 'known_non_string':sum(1 for r in out if r['is_string'] is False),
 'skip_unknown':sum(1 for r in out if r['is_string'] is None),
 'method':'word-boundary identifier scan; per-row up to 4 refs; form priority addr_arith > cmp_or_cast > string_arg > other'
}
json.dump({'meta':meta,'rows':out},open(OUT,'w'),ensure_ascii=False,indent=1)
print(json.dumps(meta,ensure_ascii=False,indent=1))
```

生成时间：2026-12-11 19:32:05（Asia/Shanghai）。JSON sha256 见提交 evidence。
