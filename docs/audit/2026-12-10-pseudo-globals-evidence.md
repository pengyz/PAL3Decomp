# #664 A-3 前置：1,453 条 IDA 形伪名全局逐条证据分级

> 只读审计。本文把 `pal3/src/globals.cpp` 中 IDA 自动命名（`dword_/off_/byte_/flt_/asc_/word_/unk_/qword_/stru_`）的全局定义逐条分到五类，附二进制字节、反编译引用和 A-3 处置建议，并给出分批工单。**没有修改任何源码、注解或管线文件。**

## 0. 结论

- 当前树实测 **1,907** 个 IDA 形定义（卡面快照 1,453；对账见 §1）。
- 五类：`variable` 1,192、`table_base_ref` 144、`struct_member_view` 22、`string_or_blob_slice` 435、`unverifiable` 114。
- `unverifiable` 占 **6.0%**（门槛 ≤20%）。
- 本文抽 **50 条卷宗**（每类 10 条，§3），并给 5 张分批工单（§4）。逐条全量在 `data/status/pseudo_globals_evidence.json`。
- 结论不是“这些名字都能删”。能删/能折的只有有宿主/表/串证据的子集；`variable` 仍需语义名，`unverifiable` 只能待证。

## 1. 口径与人口对账

### 1.1 卡面数 vs 当前树

| 口径 | 数值 | 说明 |
|---|---:|---|
| 卡面 `globals.cpp` 定义 | 2,086 | 任务卡快照 |
| 卡面 IDA 形定义 | 1,453 | 任务卡快照 |
| 当前 `globals.cpp` 定义 | 3,081 | 文件末尾注释；本轮实测 |
| 当前 IDA 形定义 | 1,907 | 按声明行 `type name[] =` 解析、按名字去重 |
| 当前有注解的 IDA 形 | 1,502 | `globals.json` 中同名条目 |
| 当前无注解的 IDA 形 | 405 | 卡面“156 条无注解”已随生成面增长 |

**为什么不是 1,453：** `globals.cpp` 是并发 `codegen` 的生成物，本轮开工时文件在 22:01 被重生成；卡面 2,086/1,453 是更早快照。仓库里找不到带时间戳的 1,453 行清单，无法可靠指出“哪 454 行是后来新增”，因此本表**按当前全量 1,907 行分级**，并在 JSON 的 `meta.population_task_snapshot`/`population_current` 保留对账。任何 1,453 行子集都已被这 1,907 行覆盖；不伪造 1,453 行截断。

### 1.2 判据（逐条可回指）

- **variable**：有直接写/状态语义（`name =`、`name++`、地址作参数），或注解/现实报告把它标为可变/常量数据；保留为独立全局，下一步是语义名。
- **table_base_ref**：该全局被当作表/数组基址访问（`&name`、`name[i]`、`name + i`）；**不等于**“已知步长与索引上限的表元素”。本卡不证 stride/limit，每行 `table_note` 标 `ptr_table_annotated`（注解 category=ptr_table）或 `stride_unproven`，表结构另卡取证。
- **struct_member_view**：`ghost_globals.json` 明确给出宿主 `host_global+host_offset`；同一地址被当成全局名和宿主成员两种视图。
- **string_or_blob_slice**：类型是 `char[]` 且二进制字节可打印，或名字 `asc_`/注解为串；它是字符串池/二进制片段，不是标量全局。
- **unverifiable**：零反编译引用 + 无注解 + 无现实分类/宿主证据；只能待证，不能据此删。

### 1.3 证据采样

- 反编译：`asm/pal3/decomp/*.json` 的 `decompiled_c`，按 `\b<name>\b` 取行号与上下文，最多存 3 条/行。
- 二进制：`original/PAL3.exe` 的 PE 段映射，按 VA 读前 `max(size,4)` 字节，存 `bytes_hex`、可打印比例与 `file_backed`。**前 4 字节为空 = 该 VA 落在 BSS/零填充区（段在文件里但偏移超出 raw data），不是未读取；这类行不能用字节否定存在。**
- 注解：`data/annotations/globals.json` 按名字关联；`global_reality_report.json`/`ghost_globals.json` 只作辅助分类，不覆盖二进制。

## 2. 总表

| 类别 | 条数 | 占比 | 有注解 | 无注解 | A-3 处置 |
|---|---:|---:|---:|---:|---|
| `variable` | 1,192 | 62.5% | 1,165 | 27 | A-3a 补语义名与读写证据 |
| `table_base_ref` | 144 | 7.6% | 116 | 28 | A-3b 表基址/4字节变量视图 |
| `struct_member_view` | 22 | 1.2% | 21 | 1 | A-3c 折叠到宿主成员 |
| `string_or_blob_slice` | 435 | 22.8% | 196 | 239 | A-3d 改字符串/串池 |
| `unverifiable` | 114 | 6.0% | 4 | 110 | A-3e 待证 |
| **合计** | **1,907** | 100% | 1,502 | 405 | — |

### 2.1 各桶引用单元数（去重下界）

| 类别 | 引用单元数（去重，下界） | 说明 |
|---|---:|---|
| `variable` | 125 | 每行最多存 3 条 refs；`ref_count` 才是全部命中数，故本列是**下界** |
| `table_base_ref` | 67 | 每行最多存 3 条 refs；`ref_count` 才是全部命中数，故本列是**下界** |
| `struct_member_view` | 5 | 每行最多存 3 条 refs；`ref_count` 才是全部命中数，故本列是**下界** |
| `string_or_blob_slice` | 68 | 每行最多存 3 条 refs；`ref_count` 才是全部命中数，故本列是**下界** |
| `unverifiable` | 19 | 每行最多存 3 条 refs；`ref_count` 才是全部命中数，故本列是**下界** |

> 本表按 JSON `refs[].file` 去重；`ref_count` 可能远大于 3（如 `dword_C1109C` 为 69），但样例只留 3 条，所以引用单元数偏低。

## 3. 五类卷宗（每类 10 条）

### 3.1 variable / 真变量或常量（1,192 条，抽 10）

| # | 名字 | VA | 类型/大小 | 前 4 字节 | 反编译引用 | 判据 | A-3 |
|---:|---|---|---|---:|---|---|---|
| 1 | `word_A00552` | `0x00A00552` | `unsigned short` / 2 | `` | `sub_4A8770_004a8770.json:115` `&word_A00552,`<br>`sub_4A8770_004a8770.json:128` `&word_A00552,` | 注解分类=const_data | A-3a 保留变量语义，补名证据 |
| 2 | `byte_A00539` | `0x00A00539` | `char[7]` / 1 | `` | `SwordUI_OnMessageint_uint_int_004adc30.json:804` `if ( (char *)a3 == byte_A00539 )`<br>`SwordUI_OnMessageint_uint_int_004adc30.json:808` `else if ( a3 - (_DWORD)byte_A00539 == 7 )` | 注解分类=const_data | A-3a 保留变量语义，补名证据 |
| 3 | `byte_17A7BBC` | `0x017A7BBC` | `char` / 1 | `` | `CEffQuad_sub_4D1300_004d1300.json:125` `if ( (byte_17A7BBC & 1) == 0 )`<br>`CEffQuad_sub_4D1300_004d1300.json:128` `byte_17A7BBC \|= 1u;` | 注解分类=game_state | A-3a 保留变量语义，补名证据 |
| 4 | `dword_DCF53C` | `0x00DCF53C` | `int` / 4 | `` | `CCBStage_OnMessageint_uint_int_0051f1b0.json:490` `(const char *)&dword_DCF53C,`<br>`CCBStage_OnMessageint_uint_int_0051f1b0.json:499` `(const char *)&dword_DCF53C,` | 注解分类=const_data | A-3a 保留变量语义，补名证据 |
| 5 | `stru_17A7B90` | `0x017A7B90` | `int` / 4 | `` | `CEffQuad_sub_4D1300_004d1300.json:141` `*(_QWORD *)&stru_17A7B90 = 0;`<br>`CEffQuad_sub_4D1300_004d1300.json:143` `*(&stru_17A7B90 + 2) = 1065353216;` | 直接写点（赋值/自增/复合赋值） | A-3a 保留变量语义，补名证据 |
| 6 | `dword_17AA914` | `0x017AA914` | `int` / 4 | `` | `CCBStage_HandleKeyCtrlint_004fece0.json:11` `dword_17AA914 = 0;`<br>`CCBStage_HandleKeyCtrlint_004fece0.json:23` `*(float *)&dword_17AA914 = (float)this->m_aTask[m_nClearRoleAllTask].cmd.nDestRole;` | 直接写点（赋值/自增/复合赋值） | A-3a 保留变量语义，补名证据 |
| 7 | `off_570748` | `0x00570748` | `void *` / 4 | `01ab8000` | `UIEmote_Rendervoid_00529870.json:35` `v17 = &off_570748;` | 注解分类=game_state | A-3a 保留变量语义，补名证据 |
| 8 | `unk_A00320` | `0x00A00320` | `int` / 4 | `` | `CreateSceneEntities_00496190.json:214` `&unk_A00320,` | 注解分类=game_state | A-3a 保留变量语义，补名证据 |
| 9 | `flt_17A8E68` | `0x017A8E68` | `float` / 4 | `` | `CCBAI_HasVeryPunyFiveMagicRolevoid_004db2a0.json:3` `flt_17A8E68 = 12.0 + 12.0;` | 直接写点（赋值/自增/复合赋值） | A-3a 保留变量语义，补名证据 |
| 10 | `flt_5F4B9C` | `0x005F4B9C` | `float` / 4 | `52b83a42` | `MiniGame2Update_0052f350.json:101` `fVala = flt_5F4B9C * v11;`<br>`MiniGame2Update_0052f350.json:105` `v19 = flt_5F4B9C * v11;` | 有 2 处引用，未见表索引/串/宿主形 | A-3a 保留变量语义，补名证据 |

### 3.2 table_base_ref / 表基址访问（144 条，抽 10）

| # | 名字 | VA | 类型/大小 | 前 4 字节 | 反编译引用 | 判据 | A-3 |
|---:|---|---|---|---:|---|---|---|
| 1 | `off_56ABA4` | `0x0056ABA4` | `const char *` / 4 | `842e5900` | `PalScript_Op_CameraSetvoid_00437550.json:26` `(char *)(&off_56ABA4)[*((_DWORD *)String + 1)]);`<br>`PalScript_Op_RoleActivevoid_004351a0.json:48` `v10 = PalScript::SetAppName((PalScript *)g_PAL3_Instance.m_nTodo_140, (char *)(&off_56ABA4` | 被当作表/数组基址访问（&name / name[i] / name+i）；table_note=ptr_table_annotated；本卡不证步长与索引上限 | A-3b 表基址/4字节变量视图 |
| 2 | `dword_5D8DC0` | `0x005D8DC0` | `int[]` / 4 | `01000000` | `sub_4FA760_004fa760.json:18` `v2 = dword_5D8DC0[0];`<br>`sub_4FA760_004fa760.json:21` `if ( nVal == dword_5D8DC0[0] )` | 被当作表/数组基址访问（&name / name[i] / name+i）；table_note=stride_unproven；本卡不证步长与索引上限 | A-3b 表基址/4字节变量视图 |
| 3 | `byte_A00324` | `0x00A00324` | `char[220]` / 1 | `` | `CreateSceneEntities_00496190.json:187` `(*(void (__thiscall **)(int, char *, int *, int))(v15 + 16))(v14 - 604, &byte_A00324[12], `<br>`CreateSceneEntities_00496190.json:286` `byte_A00324,` | 被当作表/数组基址访问（&name / name[i] / name+i）；table_note=stride_unproven；本卡不证步长与索引上限 | A-3b 表基址/4字节变量视图 |
| 4 | `dword_17AD5C8` | `0x017AD5C8` | `int` / 4 | `` | `CCBStage_OnMessageint_uint_int_0051f1b0.json:295` `if ( (int)v76 < *(int *)((char *)&dword_17AD5C8 + v129) )`<br>`CCBStage_OnMessageint_uint_int_0051f1b0.json:296` `*(int *)((char *)&dword_17AD5C8 + v129) = (int)v76;` | 被当作表/数组基址访问（&name / name[i] / name+i）；table_note=stride_unproven；本卡不证步长与索引上限 | A-3b 表基址/4字节变量视图 |
| 5 | `unk_5D3C6C` | `0x005D3C6C` | `float` / 4 | `00000043` | `RenderTarget_SetAlphauchar_004b48b0.json:4` `HIBYTE(this->m_nColor) = (__int64)*(&unk_5D3C6C + 4 * (rand() % 12));` | 被当作表/数组基址访问（&name / name[i] / name+i）；table_note=stride_unproven；本卡不证步长与索引上限 | A-3b 表基址/4字节变量视图 |
| 6 | `off_56F1CC` | `0x0056F1CC` | `const char *` / 4 | `4205a000` | `SwordUI_OnMessageint_uint_int_004adc30.json:218` `while ( v13 != (&off_56F1CC)[v18] )`<br>`SwordUI_OnMessageint_uint_int_004adc30.json:534` `if ( (const char *)a3 == (&off_56F1CC)[v44] && this->m_bHasWeapon )` | 被当作表/数组基址访问（&name / name[i] / name+i）；table_note=ptr_table_annotated；本卡不证步长与索引上限 | A-3b 表基址/4字节变量视图 |
| 7 | `off_56F1E0` | `0x0056F1E0` | `const char *` / 4 | `4705a000` | `SwordUI_OnMessageint_uint_int_004adc30.json:220` `if ( v13 == (&off_56F1E0)[v18] )`<br>`SwordUI_OnMessageint_uint_int_004adc30.json:542` `if ( (const char *)a3 == (&off_56F1E0)[v44] && this->m_bHasWeapon )` | 被当作表/数组基址访问（&name / name[i] / name+i）；table_note=ptr_table_annotated；本卡不证步长与索引上限 | A-3b 表基址/4字节变量视图 |
| 8 | `off_56F208` | `0x0056F208` | `const char *` / 4 | `6605a000` | `SwordUI_OnMessageint_uint_int_004adc30.json:216` `while ( (int)v14 < (int)&off_56F208 );`<br>`SwordUI_OnMessageint_uint_int_004adc30.json:564` `if ( (const char *)a3 != (&off_56F208)[v44] \|\| !this->m_bHasWeapon )` | 被当作表/数组基址访问（&name / name[i] / name+i）；table_note=ptr_table_annotated；本卡不证步长与索引上限 | A-3b 表基址/4字节变量视图 |
| 9 | `off_56B24C` | `0x0056B24C` | `char **` / 4 | `6c0a5b00` | `TaskBookUI_SaveDatavoid_00455f20.json:65` `UIPushButton::CreateFromTemplate((UIPushButton *)v12, (&off_56B24C)[v11], v13);`<br>`TaskBookUI_SaveDatavoid_00455f20.json:95` `UIPushButton::CreateFromTemplate((UIPushButton *)(v4 + 760), (&off_56B24C)[i], v6);` | 被当作表/数组基址访问（&name / name[i] / name+i）；table_note=ptr_table_annotated；本卡不证步长与索引上限 | A-3b 表基址/4字节变量视图 |
| 10 | `off_56B504` | `0x0056B504` | `const char *` / 4 | `4401a000` | `SaleUI_InitCombatUIint_0045b990.json:603` `(&off_56B504)[this->m_unk_0x150_view.dword[5]],`<br>`SaleUI_sub_46B4B0_0046b4b0.json:820` `else if ( (const char *)a3 == (&off_56B504)[v65] )` | 被当作表/数组基址访问（&name / name[i] / name+i）；table_note=ptr_table_annotated；本卡不证步长与索引上限 | A-3b 表基址/4字节变量视图 |

### 3.3 struct_member_view / 宿主成员视图（22 条，抽 10）

| # | 名字 | VA | 类型/大小 | 前 4 字节 | 反编译引用 | 判据 | A-3 |
|---:|---|---|---|---:|---|---|---|
| 1 | `dword_C10A18` | `0x00C10A18` | `unsigned int` / 4 | `` | `PAL3_FullInitvoid_00408fd0.json:1184` `dword_C10A18 = 45;` | 宿主对象内部偏移（ghost_globals）；宿主 g_palScript+0xb0 = m_RoleEmoteData | A-3c 折叠为宿主成员 |
| 2 | `dword_C10A3C` | `0x00C10A3C` | `unsigned int` / 4 | `` | `PAL3_FullInitvoid_00408fd0.json:1189` `dword_C10A3C = 5;` | 宿主对象内部偏移（ghost_globals）；宿主 g_palScript+0xd4 = m_RoleEmoteSub | A-3c 折叠为宿主成员 |
| 3 | `dword_C10A40` | `0x00C10A40` | `unsigned int` / 4 | `` | `PAL3_FullInitvoid_00408fd0.json:1191` `dword_C10A40 = 304;` | 宿主对象内部偏移（ghost_globals）；宿主 g_palScript+0xd8 = m_nTodo_0D8 | A-3c 折叠为宿主成员 |
| 4 | `dword_C10A60` | `0x00C10A60` | `unsigned int` / 4 | `` | `PAL3_FullInitvoid_00408fd0.json:1197` `dword_C10A60 = 321;` | 宿主对象内部偏移（ghost_globals）；宿主 g_palScript+0xf8 = m_fCamScale | A-3c 折叠为宿主成员 |
| 5 | `dword_C10A68` | `0x00C10A68` | `unsigned int` / 4 | `` | `PAL3_FullInitvoid_00408fd0.json:1199` `dword_C10A68 = 45;` | 宿主对象内部偏移（ghost_globals）；宿主 g_palScript+0x100 = m_nUpdateState | A-3c 折叠为宿主成员 |
| 6 | `dword_C10A7C` | `0x00C10A7C` | `unsigned int` / 4 | `` | `PAL3_FullInitvoid_00408fd0.json:1201` `dword_C10A7C = 5;` | 宿主对象内部偏移（ghost_globals）；宿主 g_palScript+0x114 = m_fRenderScaleX | A-3c 折叠为宿主成员 |
| 7 | `dword_C10A80` | `0x00C10A80` | `unsigned int` / 4 | `` | `PAL3_FullInitvoid_00408fd0.json:1203` `dword_C10A80 = 323;` | 宿主对象内部偏移（ghost_globals）；宿主 g_palScript+0x118 = m_fScaleY | A-3c 折叠为宿主成员 |
| 8 | `dword_C10A8C` | `0x00C10A8C` | `unsigned int` / 4 | `` | `PAL3_FullInitvoid_00408fd0.json:1204` `dword_C10A8C = 14;` | 宿主对象内部偏移（ghost_globals）；宿主 g_palScript+0x124 = m_fInterval | A-3c 折叠为宿主成员 |
| 9 | `dword_C10A90` | `0x00C10A90` | `unsigned int` / 4 | `` | `PAL3_FullInitvoid_00408fd0.json:1206` `dword_C10A90 = 324;` | 宿主对象内部偏移（ghost_globals）；宿主 g_palScript+0x128 = m_fElapsed | A-3c 折叠为宿主成员 |
| 10 | `dword_C10AA0` | `0x00C10AA0` | `unsigned int` / 4 | `` | `PAL3_FullInitvoid_00408fd0.json:1209` `dword_C10AA0 = 325;` | 宿主对象内部偏移（ghost_globals）；宿主 g_palScript+0x138 = m_nTodo_138 | A-3c 折叠为宿主成员 |

### 3.4 string_or_blob_slice / 字符串或二进制片段（435 条，抽 10）

| # | 名字 | VA | 类型/大小 | 前 4 字节 | 反编译引用 | 判据 | A-3 |
|---:|---|---|---|---:|---|---|---|
| 1 | `asc_5C9190` | `0x005C9190` | `char[]` / 1 | `20202020` | `CameraCtrl_UpdateBlendWeightint_int_0048d040.json:86` `lstrcatA((LPSTR)p_m_szText, asc_5C9190);`<br>`CameraCtrl_UpdateBlendWeightint_int_0048d040.json:102` `lstrcatA((LPSTR)p_m_szText, asc_5C9190);` | char[]/串名/串指针用法 | A-3d 改字符串/串池 |
| 2 | `stru_5706CC` | `0x005706CC` | `char[]` / 1 | `705e4400` | `SkillUI_InitSkillUIint_005257b0.json:260` `while ( (int)v20 < (int)&stru_5706CC );`<br>`SkillUI_OnMessageint_uint_int_00526a40.json:80` `while ( (int)v10 < (int)&stru_5706CC );` | char[]/串名/串指针用法 | A-3d 改字符串/串池 |
| 3 | `off_56B794` | `0x0056B794` | `char[]` / 1 | `705e4400` | `LineupUI_OnMessageint_int_int_00477bb0.json:149` `if ( (int)v15 >= (int)&off_56B794 )` | char[]/串名/串指针用法 | A-3d 改字符串/串池 |
| 4 | `dword_58B440` | `0x0058B440` | `char[]` / 1 | `6d6f6e73` | `ScriptSystem_Initvoid_0041efa0.json:32` `PalScript::SetDirectory((PalScript *)&String, dword_58B440);` | char[]/串名/串指针用法 | A-3d 改字符串/串池 |
| 5 | `byte_59050C` | `0x0059050C` | `char[]` / 1 | `32323250` | — | char[]/串名/串指针用法 | A-3d 改字符串/串池 |
| 6 | `unk_DE54EC` | `0x00DE54EC` | `int` / 4 | `` | `MagicUI_RefreshAndLayoutvoid_0048a010.json:16` `lstrcpyA((LPSTR)&unk_DE54EC, (LPCSTR)&dword_DDA63C);` | char[]/串名/串指针用法 | A-3d 改字符串/串池 |
| 7 | `asc_5D8EB0` | `0x005D8EB0` | `char[]` / 1 | `77643031` | `CCBRoleState_IsBossint_uint_004ef4a0.json:109` `gbBinkVideo::AudioSetPosition((gbBinkVideo *)v14, asc_5D8EB0, 1);`<br>`CCBRoleState_IsBossint_uint_004ef4a0.json:114` `gbBinkVideo::AudioSetPosition((gbBinkVideo *)v15, asc_5D8EB0, 1);` | char[]/串名/串指针用法 | A-3d 改字符串/串池 |
| 8 | `asc_5D8EB8` | `0x005D8EB8` | `char[]` / 1 | `77643031` | `CCBRoleState_IsBossint_uint_004ef4a0.json:94` `gbBinkVideo::AudioSetPosition((gbBinkVideo *)v11, asc_5D8EB8, 1);`<br>`CCBRoleState_IsBossint_uint_004ef4a0.json:99` `gbBinkVideo::AudioSetPosition((gbBinkVideo *)v12, asc_5D8EB8, 1);` | char[]/串名/串指针用法 | A-3d 改字符串/串池 |
| 9 | `asc_5D89F8` | `0x005D89F8` | `char[]` / 1 | `426f7373` | `PartySetupDialogProc_004e5800.json:102` `lParam[3] = (LPARAM)asc_5D89F8;`<br>`PartySetupDialogProc_004e5800.json:116` `lParam[3] = (LPARAM)asc_5D89F8;` | char[]/串名/串指针用法 | A-3d 改字符串/串池 |
| 10 | `asc_5D8E20` | `0x005D8E20` | `char[]` / 1 | `3f3f3f3f` | `CCBRoleState_InitSlotint_int_004f8bb0.json:75` `*((_DWORD *)v4 + 360) = asc_5D8E20;`<br>`CCBRoleState_LoadPartyDatavoid_004ed250.json:128` `*((_DWORD *)p_fMPIncPerRound + 189) = asc_5D8E20;` | char[]/串名/串指针用法 | A-3d 改字符串/串池 |

### 3.5 unverifiable / 待证（114 条，抽 10）

| # | 名字 | VA | 类型/大小 | 前 4 字节 | 反编译引用 | 判据 | A-3 |
|---:|---|---|---|---:|---|---|---|
| 1 | `byte_1896AC1` | `0x01896AC1` | `char[]` / 1 | `` | — | 零引用且无注解/宿主/表/串证据 | A-3e 待证 |
| 2 | `dword_18953E0` | `0x018953E0` | `int[]` / 4 | `` | — | 零引用且无注解/宿主/表/串证据 | A-3e 待证 |
| 3 | `dword_EC9EB0` | `0x00EC9EB0` | `int[]` / 4 | `` | — | 零引用且无注解/宿主/表/串证据 | A-3e 待证 |
| 4 | `byte_DD8C3C` | `0x00DD8C3C` | `char[256]` / 1 | `` | — | 零引用且无注解/宿主/表/串证据 | A-3e 待证 |
| 5 | `unk_D92894` | `0x00D92894` | `CHAR[765]` / 1 | `` | — | 零引用且无注解/宿主/表/串证据 | A-3e 待证 |
| 6 | `flt_C08204` | `0x00C08204` | `float` / 4 | `` | — | 零引用且无注解/宿主/表/串证据 | A-3e 待证 |
| 7 | `word_C062C4` | `0x00C062C4` | `unsigned short` / 2 | `` | — | 零引用且无注解/宿主/表/串证据 | A-3e 待证 |
| 8 | `off_60ACD0` | `0x0060ACD0` | `char *` / 4 | `04335700` | — | 零引用且无注解/宿主/表/串证据 | A-3e 待证 |
| 9 | `byte_18969C0` | `0x018969C0` | `char[]` / 1 | `` | — | 零引用且无注解/宿主/表/串证据 | A-3e 待证 |
| 10 | `byte_18953F0` | `0x018953F0` | `CHAR[260]` / 1 | `` | — | 零引用且无注解/宿主/表/串证据 | A-3e 待证 |

> 卷宗只列前 2 条引用；每行 JSON 里保留 3 条，且 `ref_count` 是全部命中数。`bytes_hex` 只读 `max(size,4)` 字节，不是完整对象；`char[]` 的 `size` 按元素类型记为 1，实际字符串长度看字节到 NUL。

**struct_member_view 宿主补证（QA 第 3 项）**：`dword_C10D50`=`g_palScript+0x3E8`、`dword_C10D88`=`g_palScript+0x420`、`dword_C1109C`=`g_palScript+0x734`。`PalScript` 的 `binary_size=0x880`（2176），`g_palScript` 在 `0x00C10968`，区间到 `0x00C111E8`，三地址都在内；`ghost_globals.json` 无条目，故 JSON 标 `inferred=true`，不是已证宿主。

## 4. 分批工单

| 批次 | 类别/动作 | 条数 | 选样规则 | 产出 | 验收 |
|---|---|---:|---|---|---|
| W1 | `struct_member_view` / A-3c | 22 | `ghost_globals` 有宿主+偏移 | 折叠为宿主成员视图，删独立全局名 | 每个宿主字段引用数与原全局一致 |
| W2 | `string_or_blob_slice` / A-3d | 435 | 可打印 `char[]`/`asc_` | 改字符串/串池视图，不建标量名 | 字节不变、引用点全改 |
| W3 | `table_base_ref` / A-3b | 144 | `name[i]`/`(&name)[i]`/ptr_table；`ptr_table_annotated` 70 条、`stride_unproven` 74 条 | `ptr_table_annotated` 按 4 字节基址变量补注；`stride_unproven` 只按基址变量，不建表结构 | 不声称表长/步长已证；表结构另卡 |
| W4 | `variable` / A-3a | 1192 | 有写点或状态语义 | 保留，补语义名/证据 | 每名有 name_note + 至少 1 写点 |
| W5 | `unverifiable` / A-3e | 114 | 零引用、无注解/宿主 | 待证清单，不删 | 复跑 ref_count=0 且无双证据 |

**建议顺序：W1 → W3 → W2 → W4 → W5。** 理由：W1/W3 能直接减少“伪独立全局”且宿主/表证据最强；W2 是字符串池去重；W4 需要语义命名，不能批量；W5 保持待证，避免把“没查到”当“不存在”。

## 5. 边界与不能下的结论

- `unverifiable` ≠ 可删：零引用可能来自当前 decomp 语料不全，必须再看二进制 xref/初始化表。本轮只给“待证”。
- `table_base_ref` 不自动等于“整张表都该删”，也不等于“表元素已证”：本卡只证“被当表基址访问”，`stride_unproven` 74 条的表长/步长/上限均未证，A-3 先按 4 字节基址变量处理。
- `string_or_blob_slice` 的 `char[]` 里有非串二进制片段（如 4 字节 `"@M@"` 实际是浮点/结构初值），W2 必须先按使用形复核，不能仅凭可打印比例。
- 本轮未做语义命名，不把 `dword_*` 直接改成猜测业务名；命名需另卡证据链。
- 卡面 1,453 与当前 1,907 的差异未逐行对号（生成物无快照）；这是本报告最大口径限制，已在 §1.1 明示。

## 6. 复现

```bash
# 生成算法全文内嵌在 JSON meta.repro_scripts（classify_664.py / gen_664_doc.py），不依赖 /tmp 文件
python3 - <<PY
import json; d=json.load(open("data/status/pseudo_globals_evidence.json"))
open("/tmp/classify_664.py","w").write(d["meta"]["repro_scripts"]["classify_664.py"])
open("/tmp/gen_664_doc.py","w").write(d["meta"]["repro_scripts"]["gen_664_doc.py"])
PY
# 说明：classify 生成 raw JSON；gen_doc 再叠加 table_base_ref/table_note/宿主推断并写 doc。原始快照 globals.cpp 会随 codegen 漂移，复跑数字以当前树为准。
```

JSON：`data/status/pseudo_globals_evidence.json`（1,907 行，五类计数见 `meta.classification`）。
