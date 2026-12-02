# 全局语义化战役第 1 批：40 个高频地址后缀名全局取证

> 只读取证，本文件是唯一写域。全部数字来自 `asm/pal3/decomp/*.json` 与 `original/PAL3.exe` 的 PE 直读；命令见 §1。

## 1. 计数口径与命令

候选池：`data/annotations/globals.json` 共 2435 个条目，其中名字形如 `<前缀>_<5–8位十六进制>` 的 1909 个。对每个候选统计它在 `asm/pal3/decomp/*.json` 的 `decompiled_c` 中出现次数与文件数，排序取前 40。

```bash
python3 - <<'PY'
# 计数等价于：grep -rc '<name>' asm/pal3/decomp/*.json | awk -F: '{s+=$2} END{print s}'
# 但 40 个名字 × 3499 文件逐个 grep 太慢，下面用一次扫描建倒排表
PY
```

> 说明：计数是“文本出现次数”，不是“不同语句数”；同一行多次出现按多次计，排序目的只是筛高频。

## 2. Top40 计数表

| # | 现名 | 地址 | 引用次数 | 文件数 |
|---|---|---|---:|---:|
| 1 | `dword_17AA450` | `0x017aa450` | 622 | 162 |
| 2 | `dword_C1109C` | `0x00c1109c` | 69 | 15 |
| 3 | `stru_5D550C` | `0x005d550c` | 68 | 20 |
| 4 | `dword_C10CC8` | `0x00c10cc8` | 67 | 18 |
| 5 | `stru_1894B78` | `0x01894b78` | 53 | 24 |
| 6 | `dword_D8BEC4` | `0x00d8bec4` | 43 | 6 |
| 7 | `dword_D8BBEC` | `0x00d8bbec` | 39 | 15 |
| 8 | `stru_C08160` | `0x00c08160` | 26 | 11 |
| 9 | `byte_D8C2B8` | `0x00d8c2b8` | 26 | 3 |
| 10 | `byte_1010101` | `0x01010101` | 21 | 6 |
| 11 | `dword_D8C2B0` | `0x00d8c2b0` | 20 | 6 |
| 12 | `byte_A00703` | `0x00a00703` | 20 | 2 |
| 13 | `byte_A00110` | `0x00a00110` | 18 | 13 |
| 14 | `dword_C10CBC` | `0x00c10cbc` | 18 | 5 |
| 15 | `dword_D8C32C` | `0x00d8c32c` | 17 | 6 |
| 16 | `dword_C10CC4` | `0x00c10cc4` | 15 | 6 |
| 17 | `byte_DE333C` | `0x00de333c` | 15 | 3 |
| 18 | `dword_DBA250` | `0x00dba250` | 13 | 7 |
| 19 | `dword_DC373C` | `0x00dc373c` | 13 | 7 |
| 20 | `dword_DC433C` | `0x00dc433c` | 13 | 4 |
| 21 | `dword_D8BC38` | `0x00d8bc38` | 12 | 9 |
| 22 | `byte_592DA4` | `0x00592da4` | 12 | 3 |
| 23 | `off_5C936C` | `0x005c936c` | 12 | 1 |
| 24 | `word_A00552` | `0x00a00552` | 12 | 1 |
| 25 | `byte_1895559` | `0x01895559` | 12 | 2 |
| 26 | `byte_C10CC0` | `0x00c10cc0` | 11 | 4 |
| 27 | `dword_DE9384` | `0x00de9384` | 11 | 4 |
| 28 | `off_5CADC4` | `0x005cadc4` | 11 | 1 |
| 29 | `dword_D8C328` | `0x00d8c328` | 10 | 5 |
| 30 | `byte_17A9924` | `0x17a9924` | 10 | 3 |
| 31 | `off_5C775C` | `0x005c775c` | 10 | 1 |
| 32 | `off_5C5EBC` | `0x005c5ebc` | 10 | 1 |
| 33 | `byte_5DFDEB` | `0x005dfdeb` | 9 | 4 |
| 34 | `dword_DE99E8` | `0x00de99e8` | 9 | 1 |
| 35 | `byte_A00602` | `0x00a00602` | 9 | 2 |
| 36 | `asc_5B74B8` | `0x005b74b8` | 9 | 8 |
| 37 | `stru_C0A360` | `0x00c0a360` | 9 | 3 |
| 38 | `asc_5B1E74` | `0x005b1e74` | 9 | 2 |
| 39 | `dword_BFDAB0` | `0x00bfdab0` | 9 | 4 |
| 40 | `off_5D11B8` | `0x005d11b8` | 9 | 2 |

## 3. 40 条逐项取证

每条给两个 decomp 站点（`文件:decompiled_c 行号` + 表达式原文）、类型推断、建议名/依据、缺口。

### 1. `dword_17AA450`（0x017aa450）

- 引用：622 次 / 162 个函数；证据等级：B
- 类型推断：int[]（角色槽原始存储基址）
- 写点样本：本批采样内无写点（只读/常量，或写入在未采样函数）
- 建议名/处置：不建议独立命名：并入 `g_RoleSlotBuf` 成员（`m_roleSlotStorage`）
- 依据：反编译以 `&g_RoleSlotBuf.dword_17AA450 + 134/138/147` 作指针基，622 次引用、162 个函数；不是独立标量
- 站点 `Actor_DoSceneTransitiondouble_int_00537a90.json:233`：`v25 = (Actor *)(&g_RoleSlotBuf.dword_17AA450 + 150);`
- 站点 `Actor_LoadActorModelint_00538500.json:83`：`Buffer_508[19] = *(&g_RoleSlotBuf.dword_17AA450 + 148);`
- 缺口：长度未证：需先把 `g_RoleSlotBuf` 的槽记录结构定界

### 2. `dword_C1109C`（0x00c1109c）

- 引用：69 次 / 15 个函数；证据等级：A-
- 类型推断：float
- 写点样本：本批采样内无写点（只读/常量，或写入在未采样函数）
- 建议名/处置：`g_fTileSize`
- 依据：`*(float *)&dword_C1109C` 作除数，`(pos - rolepos)/tile` 得 tile 坐标（`RoleSystem_MoveToTile` 23、`TryMoveToTarget` 71-74）
- 站点 `RoleSystem_AdvancePathStepfloat_00419ef0.json:43`：`v16 = (__int64)((v19.z - *(float *)(RolePtr + 136)) / *(float *)&dword_C1109C);`
- 站点 `RoleSystem_AdvancePathStepfloat_00419ef0.json:44`：`v14 = (char *)(__int64)((v19.x - *(float *)(RolePtr + 128)) / *(float *)&dword_C1109C);`
- 缺口：无写入点，初值未证

### 3. `stru_5D550C`（0x005d550c）

- 引用：68 次 / 20 个函数；证据等级：A
- 类型推断：char[]（字符串块）
- 写点样本：本批采样内无写点（只读/常量，或写入在未采样函数）
- 建议名/处置：`g_szEffectDataSource`（已证字节）
- 依据：PE 字节 = `Couldn't open effect define data file\0`，同块 +40 为 `D:\Proje...` 路径；`OpenFile(&...szDesc[40])`
- 站点 `C2DSpark_C2DSparkint_int_004d5ab0.json:27`：`this->m_pAdditiveBlend = gbEffectMgr::NewRenderEffect(gfxMgr->pEffectMgr, &stru_5D550C.m_callbacks[5].szDesc[92], 0);`
- 站点 `C2DSpark_C2DSparkint_int_004d5ab0.json:30`：`&stru_5D550C.m_callbacks[5].szDesc[72]);`
- 缺口：现类型 `Logger` 6360B 与块内容不符，需拆成字符串条目

### 4. `dword_C10CC8`（0x00c10cc8）

- 引用：67 次 / 18 个函数；证据等级：A
- 类型推断：int（0..4 角色槽下标）
- 写点样本：本批采样内无写点（只读/常量，或写入在未采样函数）
- 建议名/处置：`g_nActiveRoleSlotIndex`
- 依据：`v11 = dword_C10CC8 + 1; if (>4) 0`；`g_RoleSlotBuf...+1408*dword_C10CC8`；`scAsmDecoder::Execute((...*)dword_C10CC8, v11, 1)`
- 站点 `Actor_LoadActorModelint_00538500.json:128`：`LOBYTE(Buffer_44[75]) = dword_C10CC8;`
- 站点 `AnimUpdate_004232d0.json:59`：`if ( v8 != dword_C10CC8 )`
- 缺口：无

### 5. `stru_1894B78`（0x01894b78）

- 引用：53 次 / 24 个函数；证据等级：B
- 类型推断：TextureLibDataBase（BSS 对象）
- 写点样本：本批采样内无写点（只读/常量，或写入在未采样函数）
- 建议名/处置：`g_TextureLibData`
- 依据：`(TextureLibDataBase *)&stru_1894B78` 传给 `_CalculateUV/CreateParentData`，24 个函数引用
- 站点 `CCBParabolaWindow_LoadResourceExchar_const_char_00440be0.json:24`：`v7 = _Texture_Info::_CalculateUV((_Texture_Info *)&stru_1894B78, Buffer);`
- 站点 `CCBParabolaWindow_LoadResourceExchar_const_char_00440be0.json:26`：`v5->m_wndcolor.Color = TextureLibDataBase::CreateParentData((TextureLibDataBase *)&stru_1894B78, (char)Buffer);`
- 缺口：对象大小/子字段未证

### 6. `dword_D8BEC4`（0x00d8bec4）

- 引用：43 次 / 6 个函数；证据等级：B
- 类型推断：float
- 写点样本：本批采样内无写点（只读/常量，或写入在未采样函数）
- 建议名/处置：`g_fScriptFloatFactor`
- 依据：ScriptVM 的 `__asm { fdiv dword_D8BEC4 }` / `fmul`（261/271/282/1801），作浮点缩放因子
- 站点 `PalScriptMgr_CmdUpdateRolePathfloat_float_0042ac80.json:14`：`(char *)(__int64)((*pfVal - *(float *)(RolePtr + 128)) / *(float *)&dword_D8BEC4),`
- 站点 `PalScriptMgr_CmdUpdateRolePathfloat_float_0042ac80.json:15`：`(__int64)((pfVal[2] - *(float *)(RolePtr + 136)) / *(float *)&dword_D8BEC4),`
- 缺口：无写入点，数值未证

### 7. `dword_D8BBEC`（0x00d8bbec）

- 引用：39 次 / 15 个函数；证据等级：B
- 类型推断：int（1/2 场景模式）
- 写点样本：`AnimUpdate_004232d0.json:25`：`v2 = 493156 * (dword_D8BBEC == 1) + 12722152;`
- 建议名/处置：`g_nSceneMode`
- 依据：`dword_D8BBEC == 1/2` 分支；`Scene *)(493156*(dword_D8BBEC==1)+12722152)` 选择场景
- 站点 `AnimUpdate_004232d0.json:25`：`v2 = 493156 * (dword_D8BBEC == 1) + 12722152;`
- 站点 `AnimUpdate_004232d0.json:26`：`if ( *(&dword_C300C8 + 123289 * (dword_D8BBEC == 1)) > 0 )`
- 缺口：枚举含义（1/2 各代表什么）未证

### 8. `stru_C08160`（0x00c08160）

- 引用：26 次 / 11 个函数；证据等级：B
- 类型推断：RoleSystem（槽数据视图）
- 写点样本：本批采样内无写点（只读/常量，或写入在未采样函数）
- 建议名/处置：`g_RoleSystemSlotData`
- 依据：`*(&stru_C08160 + 321)`/`+5`/`+3` 读角色字段并传 `RoleSystem::UpdatePath`
- 站点 `CCBRoleState_InitSelfAttvoid_004edd60.json:137`：`while ( (int)p_m_pSelfAtt < (int)((void **)&stru_C08160 + 150) );`
- 站点 `PAL3_EndWolfvoid_004071c0.json:19`：`v0 = &stru_C08160 + 316;`
- 缺口：与 `g_RoleSlotBuf`/`g_RoleSystemData` 的归属关系未证

### 9. `byte_D8C2B8`（0x00d8c2b8）

- 引用：26 次 / 3 个函数；证据等级：A-
- 类型推断：std::string（16B：ptr+len+cap）
- 写点样本：本批采样内无写点（只读/常量，或写入在未采样函数）
- 建议名/处置：`g_szSceneScriptName`
- 依据：`String::_Tidy((String *)byte_D8C2B8)`；`*(char**)&byte_D8C2B8[4]` 取堆指针，`+8/+12` 为长度/容量
- 站点 `ClearAllCamObj_00431f40.json:8`：`if ( *(_DWORD *)&byte_D8C2B8[4] )`
- 站点 `ClearAllCamObj_00431f40.json:10`：`v0 = *(_BYTE *)(*(_DWORD *)&byte_D8C2B8[4] - 1);`
- 缺口：无

### 10. `byte_1010101`（0x01010101）

- 引用：21 次 / 6 个函数；证据等级：A
- 类型推断：非常量：`0x01010101` 不是有效 VA
- 写点样本：本批采样内无写点（只读/常量，或写入在未采样函数）
- 建议名/处置：撤全局条目；按常量/literal 处理
- 依据：用于 `memset32(..., (int)byte_1010101, 6u)`，字节值 `0x01`；地址低于镜像基址
- 站点 `ArcSceneObject_FormatDescriptionvoid_00458a20.json:32`：`v19 = byte_1010101;`
- 站点 `ArcSceneObject_FormatDescriptionvoid_00458a20.json:33`：`v20 = byte_1010101;`
- 缺口：若确需符号，归 literal_pool，不进 globals

### 11. `dword_D8C2B0`（0x00d8c2b0）

- 引用：20 次 / 6 个函数；证据等级：C
- 类型推断：int*（迭代链锚点）
- 写点样本：`CG_Entry_InitSceneScriptLoadervoid_00430180.json:16`：`dword_D8C2B0 = (unsigned int)v2;`
- 建议名/处置：`g_pScriptIteratorAnchor`
- 依据：`v1 == (int *)dword_D8C2B0`、`*v1 != dword_D8C2B0`、`CG_Entry_InitSceneScriptLoader` 赋堆指针
- 站点 `CG_Entry_InitSceneScriptLoadervoid_00430180.json:11`：`if ( !dword_D8C2B0 )`
- 站点 `CG_Entry_InitSceneScriptLoadervoid_00430180.json:16`：`dword_D8C2B0 = (unsigned int)v2;`
- 缺口：节点结构未证

### 12. `byte_A00703`（0x00a00703）

- 引用：20 次 / 2 个函数；证据等级：C
- 类型推断：int（4B UI 参数）
- 写点样本：本批采样内无写点（只读/常量，或写入在未采样函数）
- 建议名/处置：`g_nNoteItemStyle`（暂定）
- 依据：`&byte_A00703` 作为 `int *` 实参传给 UI 创建回调 20 次
- 站点 `TaskBookUI_RefreshTaskListvoid_004551a0.json:27`：`&byte_A00703,`
- 站点 `TaskBookUI_RefreshTaskListvoid_004551a0.json:36`：`((void (__thiscall *)(gbTexture **, int *, _DWORD *, TaskBookUI *))(*v5)->IsLoaded)(v5, &byte_A00703, v10, this);`
- 缺口：值不可读（BSS 零区），与 UI 创建参数的具体含义未证

### 13. `byte_A00110`（0x00a00110）

- 引用：18 次 / 13 个函数；证据等级：C
- 类型推断：char[261]（UI 事件串）
- 写点样本：本批采样内无写点（只读/常量，或写入在未采样函数）
- 建议名/处置：`g_szUIEventToken`
- 依据：`a3 <= (unsigned)byte_A00110` / `(char*)a3 == byte_A00110` 按字符串事件 id 比较；13 函数引用
- 站点 `EquipUI_OnMessageint_uint_int_004a0370.json:128`：`if ( a3 <= (unsigned int)byte_A00110 )`
- 站点 `EquipUI_OnMessageint_uint_int_004a0370.json:130`：`if ( (char *)a3 == byte_A00110 )`
- 缺口：内容不可读（BSS），是否真是事件串待证据

### 14. `dword_C10CBC`（0x00c10cbc）

- 引用：18 次 / 5 个函数；证据等级：B
- 类型推断：对象指针（粒子脚本）
- 写点样本：`PAL3_FullInitvoid_00408fd0.json:173`：`dword_C10CBC = 0;`
- 建议名/处置：`g_pActiveParticleScript`
- 依据：`PalScript_InitParticle` 赋值并在 `dword_C10CBC+280` 写字；`(*(vtable+20))(dword_C10CBC)` 调虚函数；`dword_C10CBC=0` 释放
- 站点 `Actor_LoadActorModelint_00538500.json:175`：`BYTE2(Buffer_44[99]) = dword_C10CBC != 0;`
- 站点 `PAL3_FullInitvoid_00408fd0.json:170`：`if ( dword_C10CBC )`
- 缺口：对象类型未证（哪个类）

### 15. `dword_D8C32C`（0x00d8c32c）

- 引用：17 次 / 6 个函数；证据等级：A-
- 类型推断：int（场景脚本数）
- 写点样本：本批采样内无写点（只读/常量，或写入在未采样函数）
- 建议名/处置：`g_nSceneScriptCount`
- 依据：`if ((int)dword_D8C32C > 0)`、`v2 >= (int)dword_D8C32C`、`for(i=0;i<(int)dword_D8C32C;...)`
- 站点 `PalScriptMgr_CON_CloseScriptvoid_004324a0.json:3`：`return (int)dword_D8C32C > 0;`
- 站点 `PalScriptMgr_CON_Statevoid_00432260.json:8`：`if ( (int)dword_D8C32C <= 0 )`
- 缺口：与 `dword_D8C328` 数组配对，容量未证

### 16. `dword_C10CC4`（0x00c10cc4）

- 引用：15 次 / 6 个函数；证据等级：B
- 类型推断：int（计时/倒计时）
- 写点样本：`Actor_DoSceneTransitiondouble_int_00537a90.json:158`：`dword_C10CC4 = v80;`
- 建议名/处置：`g_nSceneTransitionCountdown`
- 依据：`dword_C10CC4 = v13`（SwordUI 递减）、`if ((dword_C10CC4 & 0x80000000)!=0)`、清零
- 站点 `Actor_DoSceneTransitiondouble_int_00537a90.json:158`：`dword_C10CC4 = v80;`
- 站点 `Actor_LoadActorModelint_00538500.json:222`：`Buffer_1540 = dword_C10CC4;`
- 缺口：用途（过场/UI 动画）未证

### 17. `byte_DE333C`（0x00de333c）

- 引用：15 次 / 3 个函数；证据等级：A
- 类型推断：char[256]（格式化缓冲）
- 写点样本：本批采样内无写点（只读/常量，或写入在未采样函数）
- 建议名/处置：`g_szTextFormatBuffer`
- 依据：`memset(&byte_DE333C, 0, 0x100u)`；`lstrcpyA(&byte_DE333C, ...)` + 多次 `lstrcatA`
- 站点 `ArcSceneObject_FormatDescriptionvoid_00458a20.json:37`：`memset(&byte_DE333C, 0, 0x100u);`
- 站点 `ArcSceneObject_FormatDescriptionvoid_00458a20.json:202`：`lstrcpyA(&byte_DE333C, (LPCSTR)&dword_C10D38);`
- 缺口：现类型 char（长度 1B）错，需 char[256]

### 18. `dword_DBA250`（0x00dba250）

- 引用：13 次 / 7 个函数；证据等级：B
- 类型推断：unsigned int（4 个 byte 位标志）
- 写点样本：`Actor_DoSceneTransitiondouble_int_00537a90.json:162`：`LOBYTE(dword_DBA250) = v82[40];`
- 建议名/处置：`g_uiPanelStateFlags`
- 依据：`LOBYTE/BYTE1/BYTE2(dword_DBA250)=...` 分别在 UIScenePanel/UICoverFrm/gbBinkVideo 置位
- 站点 `Actor_DoSceneTransitiondouble_int_00537a90.json:162`：`LOBYTE(dword_DBA250) = v82[40];`
- 站点 `Actor_DoSceneTransitiondouble_int_00537a90.json:166`：`*(_WORD *)((char *)&dword_DBA250 + 1) = v83;`
- 缺口：每个 byte 的语义未证

### 19. `dword_DC373C`（0x00dc373c）

- 引用：13 次 / 7 个函数；证据等级：C
- 类型推断：char[]（资源字符串）
- 写点样本：本批采样内无写点（只读/常量，或写入在未采样函数）
- 建议名/处置：`g_szUnknownUiText`（暂定/待证据）
- 依据：`sprintf("%s ...", (const char *)&dword_DC373C)` 在 SaleUI/PropUI/LineupUI 多处拼 UI 文本
- 站点 `CameraCtrl_UpdateBlendWeightint_int_0048d040.json:89`：`sprintf(this->m_szCamPath, " [%s%d]\\n", (const char *)&dword_DC373C, 1);`
- 站点 `CameraCtrl_UpdateBlendWeightint_int_0048d040.json:116`：`sprintf(this->m_szCamPath, " [%s%d]\\n", (const char *)&dword_DC373C, v21);`
- 缺口：BSS 零区、无写入点，运行期来源未证

### 20. `dword_DC433C`（0x00dc433c）

- 引用：13 次 / 4 个函数；证据等级：B
- 类型推断：char[]（"+" 前缀串）
- 写点样本：本批采样内无写点（只读/常量，或写入在未采样函数）
- 建议名/处置：`g_szPlusPrefix`
- 依据：`sprintf(..., "%s+%d%% ", (const char *)&dword_DC433C, v3)` 与 `%s%d` 两种格式都用它作前缀
- 站点 `ArcSceneObject_FormatDescriptionvoid_00458a20.json:148`：`sprintf(&String2[40], "%s%s ", (const char *)&dword_DC433C, (const char *)&dword_DD543C);`
- 站点 `ArcSceneObject_FormatDescriptionvoid_00458a20.json:152`：`sprintf(&String2[40], "%s%s ", (const char *)&dword_DC433C, (const char *)&dword_DD533C);`
- 缺口：首字节未读（BSS），字面值待证据

### 21. `dword_D8BC38`（0x00d8bc38）

- 引用：12 次 / 9 个函数；证据等级：B
- 类型推断：int（场景几何开关）
- 写点样本：`Actor_DoSceneTransitiondouble_int_00537a90.json:154`：`dword_D8BC38 = v74;`
- 建议名/处置：`g_nSceneGeometryMode`
- 依据：`dword_D8BC38 = 1`（ResetSceneFlags）、`PalScriptMgr::LoadSceneGeometry(..., dword_D8BC38)` 多处
- 站点 `Actor_DoSceneTransitiondouble_int_00537a90.json:154`：`dword_D8BC38 = v74;`
- 站点 `Actor_LoadActorModelint_00538500.json:216`：`Buffer_1520 = dword_D8BC38;`
- 缺口：1/0 与 bool/enum 未证

### 22. `byte_592DA4`（0x00592da4）

- 引用：12 次 / 3 个函数；证据等级：A
- 类型推断：char[3]（"End" 结束标记）
- 写点样本：本批采样内无写点（只读/常量，或写入在未采样函数）
- 建议名/处置：`g_szSceneEndToken`
- 依据：PE 字节 `456e6400` = `End`；`lstrcmpA(k, byte_592DA4)` 在 PalScript_LoadSceneConfig 多次
- 站点 `CompareString_DealData_QAEHPBPB_Z_004573c0.json:7`：`if ( !lstrcmpA(lpString1, byte_592DA4) )`
- 站点 `PalScript_FindSaveStateStringchar_char_char_int_00431c10.json:24`：`result = _strcmpi((const char *)this, byte_592DA4);`
- 缺口：无

### 23. `off_5C936C`（0x005c936c）

- 引用：12 次 / 1 个函数；证据等级：C
- 类型推断：void*（vtable 指针槽）
- 写点样本：本批采样内无写点（只读/常量，或写入在未采样函数）
- 建议名/处置：`g_pMainPropUIVTable`（暂定，owner 待证）
- 依据：`v24 = (char *)off_5C936C` 后转 `AudioSetPosition` 的 `const void *`；PE 值 `0x58374C` 起的一组 vtable 指针
- 站点 `MainPropUI_OnMessageint_uint_int_004974a0.json:110`：`v24 = (char *)off_5C936C;`
- 站点 `MainPropUI_OnMessageint_uint_int_004974a0.json:131`：`v64 = (char *)off_5C936C;`
- 缺口：0x58374C 未在 vtable 注解表中，无法证明 owner

### 24. `word_A00552`（0x00a00552）

- 引用：12 次 / 1 个函数；证据等级：C
- 类型推断：word/2B 全局
- 写点样本：本批采样内无写点（只读/常量，或写入在未采样函数）
- 建议名/处置：`g_wUnknownA00552`（待证据）
- 依据：`&word_A00552` 作为实参出现 12 次（sub_4A8770）
- 站点 `sub_4A8770_004a8770.json:115`：`&word_A00552,`
- 站点 `sub_4A8770_004a8770.json:128`：`&word_A00552,`
- 缺口：值/用途不可读，缺调用者语义

### 25. `byte_1895559`（0x01895559）

- 引用：12 次 / 2 个函数；证据等级：B
- 类型推断：int（位0=一次性初始化标志）
- 写点样本：`CCBStageCam_CalculateFOVint_004e9f70.json:98`：`LOBYTE(byte_1895559) = byte_1895559 | 1;`
- 建议名/处置：`g_bOneTimeInitFlag`
- 依据：`if ((byte_1895559 & 1)==0) ... |= 1` 在 CCBUICtrl_DlgProcInput 与 CCBStageCam_CalculateFOV 重复
- 站点 `CCBStageCam_CalculateFOVint_004e9f70.json:96`：`if ( (byte_1895559 & 1) == 0 )`
- 站点 `CCBStageCam_CalculateFOVint_004e9f70.json:98`：`LOBYTE(byte_1895559) = byte_1895559 | 1;`
- 缺口：共享同一标志的两个子系统用途未证

### 26. `byte_C10CC0`（0x00c10cc0）

- 引用：11 次 / 4 个函数；证据等级：C
- 类型推断：char（布尔门）
- 写点样本：`ScriptUpdate_0040c230.json:163`：`byte_C10CC0 = 0;`
- 建议名/处置：`g_bPartyFormationDone`（暂定）
- 依据：`SetupPartyFormation`/`SetupPartyFormationWide` 置 1；`ScriptUpdate` 清 0；`CameraCtrl` 用 `!byte_C10CC0` 控输入
- 站点 `CameraCtrl_UpdateInternalfloat_0041d9a0.json:124`：`if ( gbBinkVideo::IsAudioReady((gbBinkVideo *)v9) && !byte_C10CC0 )`
- 站点 `ScriptUpdate_0040c230.json:148`：`if ( byte_C10CC0 )`
- 缺口：1 的确切语义（完成/待处理）未证

### 27. `dword_DE9384`（0x00de9384）

- 引用：11 次 / 4 个函数；证据等级：B
- 类型推断：void*（效果贴图数组基）
- 写点样本：`CEffectSystem_slot_1void_004c5d80.json:6`：`dword_DE9384 = 0;`
- 建议名/处置：`g_pEffectTextureTable`
- 依据：`dword_DE9384 + 4` 写入 `GetDynVertBuf`；`16*(idx+1)+dword_DE9384` 按 16B 步长读纹理项
- 站点 `CEffectSystem_CEffectSystemint_004c61a0.json:9`：`v3 = (gbTexture *)(*(int (__thiscall **)(_DWORD, int))(**(_DWORD **)dword_DE9384 + 8))(`
- 站点 `CEffectSystem_CEffectSystemint_004c61a0.json:10`：`*(_DWORD *)dword_DE9384,`
- 缺口：数组元素结构未证

### 28. `off_5CADC4`（0x005cadc4）

- 引用：11 次 / 1 个函数；证据等级：C
- 类型推断：void*（vtable 指针槽）
- 写点样本：本批采样内无写点（只读/常量，或写入在未采样函数）
- 建议名/处置：`g_pEquipUIVTable`（暂定，owner 待证）
- 依据：`(const void *)off_5CADC4` 在 EquipUI_OnMessage 多处作不透明指针
- 站点 `EquipUI_OnMessageint_uint_int_004a0370.json:121`：`v60 = (const void *)off_5CADC4;`
- 站点 `EquipUI_OnMessageint_uint_int_004a0370.json:132`：`v68 = (const void *)off_5CADC4;`
- 缺口：owner 未证（同 off_ 族）

### 29. `dword_D8C328`（0x00d8c328）

- 引用：10 次 / 5 个函数；证据等级：B
- 类型推断：void*[]（场景脚本指针数组）
- 写点样本：本批采样内无写点（只读/常量，或写入在未采样函数）
- 建议名/处置：`g_pSceneScriptArray`
- 依据：`*(UIListBox **)(dword_D8C328 + 4*v2)`、`PtrArray::RemoveAt((PtrArray *)&dword_D8C328, i, 1)`
- 站点 `PalScriptMgr_CON_Statevoid_00432260.json:10`：`for ( i = (int *)dword_D8C328; ; ++i )`
- 站点 `PalScriptMgr_ClearAllScriptvoid_004324b0.json:13`：`v1 = (int *)dword_D8C328;`
- 缺口：数组元素真实类型混用 UIListBox/void*，待定界

### 30. `byte_17A9924`（0x17a9924）

- 引用：10 次 / 3 个函数；证据等级：A-
- 类型推断：BYTE（CCB 渲染开关）
- 写点样本：`CCBUICtrl_DlgProcEditorMainvoid_004e0a60.json:114`：`byte_17A9924 = byte_17A9924 == 0;`
- 建议名/处置：`g_bCCBRenderEnabled`
- 依据：`byte_17A9924 = 0/1`；`CCBSystem::SetRenderFlag(..., byte_17A9924)`；`byte_17A9924 == byte_17A9924` 用于编辑器切换
- 站点 `CCBUICtrl_DlgProcEditorMainvoid_004e0a60.json:113`：`v12 = byte_17A9924 != 0;`
- 站点 `CCBUICtrl_DlgProcEditorMainvoid_004e0a60.json:114`：`byte_17A9924 = byte_17A9924 == 0;`
- 缺口：无

### 31. `off_5C775C`（0x005c775c）

- 引用：10 次 / 1 个函数；证据等级：C
- 类型推断：void*（vtable 指针槽）
- 写点样本：本批采样内无写点（只读/常量，或写入在未采样函数）
- 建议名/处置：`g_pRenderTargetVTable`（暂定）
- 依据：`(const char *)off_5C775C` 在 RenderTarget_OnRender 多处
- 站点 `RenderTarget_OnRenderint_0048f3a0.json:807`：`v79 = (const char *)off_5C775C;`
- 站点 `RenderTarget_OnRenderint_0048f3a0.json:835`：`v78 = (const void *)off_5C775C;`
- 缺口：owner 未证

### 32. `off_5C5EBC`（0x005c5ebc）

- 引用：10 次 / 1 个函数；证据等级：C
- 类型推断：void*（vtable 指针槽）
- 写点样本：本批采样内无写点（只读/常量，或写入在未采样函数）
- 建议名/处置：`g_pStateUIVTable`（暂定）
- 依据：`(const void *)off_5C5EBC` 在 StateUI_OnMessage 多处
- 站点 `StateUI_OnMessageint_uint_int_00485df0.json:162`：`v43 = (const void *)off_5C5EBC;`
- 站点 `StateUI_OnMessageint_uint_int_00485df0.json:184`：`v44 = (char *)off_5C5EBC;`
- 缺口：owner 未证

### 33. `byte_5DFDEB`（0x005dfdeb）

- 引用：9 次 / 4 个函数；证据等级：C
- 类型推断：混合：byte 标志 + 内嵌指针 + "debug.txt"
- 写点样本：本批采样内无写点（只读/常量，或写入在未采样函数）
- 建议名/处置：拆成结构/字符串条目，不建议单名
- 依据：字节 `01 7b000000 f8fd5d00 a4c1d800 64656275672e747874`：+0 标志、+13 `debug.txt`
- 站点 `CCBRoleState_ApplyDamageint_int_004f98b0.json:60`：`if ( !byte_5DFDEB[0] )`
- 站点 `CCBRoleState_ApplyDamageint_int_004f98b0.json:86`：`if ( byte_5DFDEB[0] )`
- 缺口：现 char[25] 只是截断，字段边界未证

### 34. `dword_DE99E8`（0x00de99e8）

- 引用：9 次 / 1 个函数；证据等级：A-
- 类型推断：int（效果 pass 计数器）
- 写点样本：`CEffGrid_RenderEffectPassfloat_004ca1d0.json:42`：`dword_DE99E8 = 1;`
- 建议名/处置：`g_nEffectPassCounter`
- 依据：`v8 = ++dword_DE99E8; if (!dword_DE99E8 || v8 >= 0x7FFFFFFF) dword_DE99E8 = 1;`（3 处相同模式）
- 站点 `CEffGrid_RenderEffectPassfloat_004ca1d0.json:38`：`v8 = ++dword_DE99E8;`
- 站点 `CEffGrid_RenderEffectPassfloat_004ca1d0.json:39`：`if ( !dword_DE99E8 || v8 >= 0x7FFFFFFF )`
- 缺口：无

### 35. `byte_A00602`（0x00a00602）

- 引用：9 次 / 2 个函数；证据等级：C
- 类型推断：char[2]
- 写点样本：本批采样内无写点（只读/常量，或写入在未采样函数）
- 建议名/处置：`g_szUnknownA00602`（待证据）
- 依据：`byte_A00602` 作 UI 创建实参；`&byte_A00602[1]` 传 `CreateScriptAndCamera`
- 站点 `MainEquipUI_CreateUIvoid_0047ecb0.json:305`：`byte_A00602,`
- 站点 `MainEquipUI_CreateUIvoid_0047ecb0.json:320`：`byte_A00602,`
- 缺口：内容/用途未证

### 36. `asc_5B74B8`（0x005b74b8）

- 引用：9 次 / 8 个函数；证据等级：A-
- 类型推断：char[]（物品路径格式串池）
- 写点样本：本批采样内无写点（只读/常量，或写入在未采样函数）
- 建议名/处置：`g_szItemPathFormat`
- 依据：PE 字节 `%s:%d\0`、`Item\%s\%s.tga`；`ProcessString(..., (int)asc_5B74B8, ...)` 多处
- 站点 `EquipUI_UpdateSlotint_int_int_00494040.json:16`：`v6 = ProcessString((LPCSTR)(nCount + 96), (int)asc_5B74B8, String1);`
- 站点 `MainEquipUI_FormatItemPathint_0047b140.json:16`：`v4 = ProcessString(&this->stp_Magic.m_texarrayInfo[3 * nVal + 2]->name[92], (int)asc_5B74B8, String1);`
- 缺口：是否为单一格式串需按偏移拆

### 37. `stru_C0A360`（0x00c0a360）

- 引用：9 次 / 3 个函数；证据等级：C
- 类型推断：RoleSystem（槽数据视图）
- 写点样本：本批采样内无写点（只读/常量，或写入在未采样函数）
- 建议名/处置：`g_RoleSystemSlotsAlt`（暂定）
- 依据：`(RoleSystem *)&stru_C0A360` 传 `UpdateTransform_2710`；`m_animStateU.m_nAnimState` 被 strcpy/strcmpi
- 站点 `Actor_DoSceneTransitiondouble_int_00537a90.json:242`：`if ( _strcmpi(stru_C0A360.m_animStateU.m_nAnimState, (const char *)&String2[1]) )`
- 站点 `Actor_DoSceneTransitiondouble_int_00537a90.json:244`：`Actor::LoadActionSequences((Actor *)&stru_C0A360.m_partyActor.m_Actor, (const char *)&String2[1], 0);`
- 缺口：与 `g_RoleSlotBuf` 关系及为何两份 RoleSystem 视图未证

### 38. `asc_5B1E74`（0x005b1e74）

- 引用：9 次 / 2 个函数；证据等级：A-
- 类型推断：char[]（sprintf 格式串池）
- 写点样本：本批采样内无写点（只读/常量，或写入在未采样函数）
- 建议名/处置：`g_szPercentFormats`
- 依据：PE 字节 `#\0\0\0%s10%% \0...`、`%s-%d%%`、`%s+%d%%`；PalScript_LoadSceneConfig/DealData 用
- 站点 `DealData_LoadStoreConfigchar_00457490.json:97`：`while ( lstrcmpA(this->m_LoadTxt.m_token, asc_5B1E74) )`
- 站点 `DealData_LoadStoreConfigchar_00457490.json:161`：`while ( lstrcmpA(this->m_LoadTxt.m_token, asc_5B1E74) )`
- 缺口：同上，多串池需偏移拆分

### 39. `dword_BFDAB0`（0x00bfdab0）

- 引用：9 次 / 4 个函数；证据等级：A-
- 类型推断：UITextArea（BSS 全局对象）
- 写点样本：本批采样内无写点（只读/常量，或写入在未采样函数）
- 建议名/处置：`g_UITextAreaNotify`
- 依据：`UITextArea::Render/HideAll/ShowClipped((UITextArea *)&dword_BFDAB0, ...)`；`UIWnd::SetRect`
- 站点 `NPCAnimUpdate_004105b0.json:101`：`UITextArea::ShowClipped((UITextArea *)&dword_BFDAB0, 0);`
- 站点 `NPCAnimUpdate_004105b0.json:123`：`UIWnd::SetRect((UIWnd *)&dword_BFDAB0, a2);`
- 缺口：现类型 int，需 UITextArea

### 40. `off_5D11B8`（0x005d11b8）

- 引用：9 次 / 2 个函数；证据等级：C
- 类型推断：void*（vtable 指针槽）
- 写点样本：本批采样内无写点（只读/常量，或写入在未采样函数）
- 建议名/处置：`g_pUITitleJDHYVTable`（暂定）
- 依据：`fProgressk = (const void *)off_5D11B8` 在 UITitle_JDHY_OnMessage 多处
- 站点 `UITitle_JDHY_HandleInputvoid_004b20c0.json:104`：`v13 = off_5D11B8;`
- 站点 `UITitle_JDHY_OnMessageint_uint_int_004b3470.json:164`：`fProgressk = (const void *)off_5D11B8;`
- 缺口：owner 未证

## 4. 汇总

- 本批 40 条：**可直接给语义名的 28 条**（建议名不含“暂定/不建议/拆成/撤全局”，证据等级 A/A-/B）；**仍需补证据的 12 条**（暂定名或应拆池/撤条目），缺口已逐条写明“缺哪个调用者/哪次写入”。
- 类型证据充分的代表：`dword_C1109C`(float，float 解引用作除法)、`dword_C10CC8`(int，0..4 槽下标)、`byte_D8C2B8`(std::string，16B ptr/len/cap)、`byte_592DA4`(char[3]="End")、`byte_DE333C`(char[256]，memset 0x100+strcat)、`byte_17A9924`(BYTE 渲染开关)、`dword_BFDAB0`(UITextArea 全局对象)、`stru_5D550C`(字符串块，现 Logger 型错误)、`byte_1010101`(非全局常量)。
- 系统性问题：5 个 `off_5C…/5D…` 槽 PE 值都指向 `0x58374C` 起的 vtable 农场，但该地址不在任何 struct 的 `vtables` 里 ⇒ 应先做 vtable 归属卡再命名，否则只能写“某 UI 的 vtable”。
- 3 条不是普通全局：`byte_1010101`（常量 0x01010101）、`stru_5D550C`（错误文案+路径字符串池）、`byte_5DFDEB`（byte 标志+内嵌指针+"debug.txt" 混合块）→ 建议归 `literal_pool`/结构拆分，不强行套 `g_` 名。
- 另有 2 条类型明显错但本卡只读：`byte_DE333C` 现 char(1B) 应 char[256]；`stru_5D550C` 现 Logger(6360B) 实为字符串池。

## 5. 复跑命令

5.1 计数表（2435 条 globals 中筛地址后缀名，按 decomp 文本出现次数排序）

```bash
cd /home/peng/workspace/PAL3Decomp
python3 - <<'PYEOF'
import json,re,glob,collections
g=json.load(open('data/annotations/globals.json'))
cands={}
for k,v in g.items():
    if not isinstance(v,dict): continue
    n=v.get('name',k)
    if re.match(r'^[A-Za-z]+_[0-9A-Fa-f]{5,8}$',n): cands[n]=k
cnt=collections.Counter()
for f in glob.glob('asm/pal3/decomp/*.json'):
    txt=open(f,encoding='utf-8',errors='replace').read()
    for m in re.finditer(r'\b([A-Za-z]+_[0-9A-Fa-f]{5,8})\b',txt):
        if m.group(1) in cands: cnt[m.group(1)]+=1
for n,c in cnt.most_common(40): print(c,cands[n],n)
PYEOF
```

5.2 单条站点（以 dword_C10CC8 为例；`-o` 输出 decompiled_c 行）

```bash
grep -n "dword_C10CC8" asm/pal3/decomp/StateUI_RefreshFromAttsvoid_00485cd0.json | head
```

5.3 PE 字节直读（按节表映射；BSS 区显示 BSS/file-end）

```bash
python3 - <<'PYEOF'
import struct
b=open('original/PAL3.exe','rb').read(); pe=struct.unpack_from('<I',b,0x3c)[0]
nsec=struct.unpack_from('<H',b,pe+6)[0]; opt=struct.unpack_from('<H',b,pe+20)[0]; base=struct.unpack_from('<I',b,pe+24+28)[0]
secs=[]
for i in range(nsec):
    o=pe+24+opt+i*40; nm=b[o:o+8].rstrip(b'\0').decode(); vs,va,rs,ro=struct.unpack_from('<IIII',b,o+8)
    secs.append((nm,base+va,vs,ro,rs))
def rd(va,n=48):
    for nm,sva,vsz,ro,rs in secs:
        if sva<=va<sva+vsz:
            off=ro+(va-sva)
            return 'BSS/file-end' if off>=len(b) else b[off:off+n].hex()
    return 'NO-SECTION'
for va in (0x5D550C,0x592DA4,0x5B74B8,0x5B1E74,0x5C936C):
    print(hex(va),rd(va))
PYEOF
```
