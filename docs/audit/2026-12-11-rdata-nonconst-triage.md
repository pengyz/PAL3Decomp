# `.rdata` 非 const 全局 55 条：三档定谳与 const 落地清单

> 只读审计。生成时间 2026-12-11T08:35+08:00；数据源 `data/annotations/globals.json`、`data/status/_disasm_cache.txt`、`original/PAL3.exe`。

## 0. 结论

- 人口：`globals.json` 中 VA 落 `.rdata` 且 `type` 不以 `const` 开头的条目 **55 条**（与卡面 55 一致）。
- 三档：`should_const` **31** / `is_pointer_var` **1** / `pseudo` **23**。
- 55 条均未发现“对槽本身”的直接或间接 store；`.rdata` 只读与“注解没写 const”是两件事。
- 可进 const 清单 **31 条**；指针变量 **1 条**（`g_pVFileSys`，不前置 const）；伪名 **23 条**（先走父表/父串/vtable/IAT，不直接加 const）。
- 与 #665 的口径差：`off_56D5A0/56D5C4/57042C/570440` 等 #665 记 `should_const` 的条目，本卡按“被当父表/串指针表访问”归 `pseudo`；下游以本卡 §4 为准。

## 1. 人口与判定口径

1. 用 PE 节表把 `globals.json` 的键 VA 映射到段名；取 `.rdata` 且类型字符串不以 `const` 开头者，得 55 条。
2. 每条取 `original/PAL3.exe` 对应文件偏移的首 8 字节。
3. 在 `_disasm_cache.txt` 全库扫该 VA：分“内存读/地址取用/直接 store/经寄存器 store”四类；55 条均无对槽 store。
4. 三档：`should_const`=槽值只读、按数组/标量补 const；`is_pointer_var`=槽里是指针且源语义允许重定位/重赋，不能前置 const；`pseudo`=当前类型把串/表/vtable/IAT 当标量，先改父对象，不直接加 const。
5. 零引用 3 条（`ValueName_0`、`gbVec3D_ctor`、`gbVec3D_Normalize`）无读指令，证据为定义行/IAT 归属；均判 `pseudo`，不进 const 清单。

## 2. 55 条总表

| # | name | VA | 当前类型 | 首 8 字节 | 三档 | 证据（地址: 原文） | 处置 |
|---:|---|---|---|---|---|---|---|
| 1 | `g_pVFileSys` | `0x0056A598` | `gbVFileSystem *` | `b4ee1700daee1700` | **is_pointer_var** | `0x401dcd/0x401ddb` FileSysDestory: g_pVFileSys = 0; OpenSceneFile: g_pVFileSys = &g_VFileSystem; 机器码 401dc7 mov eax,ds:0x56a598 / 401dcd mov DWORD PTR [eax],0 | 不列入 const 迁移；保留 gbVFileSystem*，若证槽只读再评估 *const |
| 2 | `g_fHeuristicScale` | `0x0056A5E0` | `float[8]` | `0000803f0000803f` | **should_const** | `0x40110f` fmul   DWORD PTR [ecx*4+0x56a5e0] | 加入 const 迁移清单（见 §3） |
| 3 | `g_bActorFlag` | `0x0056A634` | `unsigned char` | `0000000000007f43` | **pseudo** | `0x402e11` mov esi,0x56a634；Config_ParseSection 把 &g_bActorFlag 作为 qmemcpy 源（非标量读写） | 不列入 const；按 blob/数组复核，保留 pseudo |
| 4 | `g_vtbl_UITitle_YXXX` | `0x0056A9C0` | `skip` | `b01b41004f435500` | **pseudo** | `0x411ba0` mov DWORD PTR [ecx],0x56a9c0（ctor 把 0x56A9C0 写入对象槽，证明它是 vtable 表起点） | 不列入 const；归 vtable/类结构，移除全局伪名 |
| 5 | `g_CBUICommandIdTable` | `0x0056B220` | `int[3]` | `c2000000c3000000` | **should_const** | `0x45408a` mov    ecx,DWORD PTR [ebx+0x56b220] | 加入 const 迁移清单（见 §3） |
| 6 | `off_56B22C` | `0x0056B22C` | `skip` | `705e440050454500` | **pseudo** | `0x453e26` mov    DWORD PTR [esi],0x56b22c | 不列入 const；并入父指针表 |
| 7 | `off_56B24C` | `0x0056B24C` | `char **` | `6c0a5b00500a5b00` | **pseudo** | `0x455fd7` mov    ecx,DWORD PTR [ebp+0x56b24c] | 不列入 const；并入父串表 |
| 8 | `g_pszTaskBookUISaveDataHandle` | `0x0056B260` | `char **` | `dc095b00bc095b00` | **pseudo** | `0x455ff3` mov    ecx,DWORD PTR [ebp+0x56b260] | 不列入 const；按 const char*[] 建模 |
| 9 | `g_nSaleUIInitCombatUITable` | `0x0056B43C` | `unsigned int` | `f46f5b00c86f5b00` | **pseudo** | `0x45c20b` mov    ecx,DWORD PTR [eax*4+0x56b43c] | 不列入 const；改指针表/父表 |
| 10 | `g_nPropUIInitPlayerListTable` | `0x0056B674` | `unsigned int` | `f46f5b00c86f5b00` | **pseudo** | `0x46e75a` mov    edx,DWORD PTR [eax*4+0x56b674] | 不列入 const；改指针表/父表 |
| 11 | `g_pszLineupUIInitListViewAcbdataPal3SoftstarGdb` | `0x0056B754` | `char **` | `f46f5b00c86f5b00` | **pseudo** | `0x471768` mov    eax,DWORD PTR [ebp+0x56b754] | 不列入 const；并入父串表 |
| 12 | `g_pMonsterEntryTemplates` | `0x0056C534` | `void *[]` | `bc755c0098755c00` | **should_const** | `0x487f4e` mov    eax,DWORD PTR [edi*4+0x56c534] | 加入 const 迁移清单（见 §3） |
| 13 | `g_MonsterEntryTable` | `0x0056C568` | `int[]` | `00ab0cac01ab0cac` | **should_const** | `0x487edf` mov    edx,DWORD PTR [edi*4+0x56c568] | 加入 const 迁移清单（见 §3） |
| 14 | `g_ArcSceneMonsterTable` | `0x0056C57C` | `void *` | `1201a0001301a000` | **pseudo** | `0x487c72` mov    edx,DWORD PTR [edx*4+0x56c57c] | 不列入 const；改 T[]/父表 |
| 15 | `off_56D5A0` | `0x0056D5A0` | `unsigned int` | `40a95c001ca95c00` | **pseudo** | `0x4965a4` mov    edx,DWORD PTR ds:0x56d5a0 | 不列入 const；并入父指针表 |
| 16 | `g_nUIBigMapGetChildCountHandle` | `0x0056D5B0` | `unsigned int` | `bc755c0098755c00` | **pseudo** | `0x491efd` mov    eax,DWORD PTR [ebx*4+0x56d5b0] | 不列入 const；改 fn-ptr/父表 |
| 17 | `off_56D5C4` | `0x0056D5C4` | `unsigned int` | `0903a0001003a000` | **pseudo** | `0x496424` mov    DWORD PTR [esp+0x10],0x56d5c4 | 不列入 const；并入父指针表 |
| 18 | `g_pfnCallback` | `0x0056D604` | `void *` | `1201a0001301a000` | **pseudo** | `0x491c7f` mov    edx,DWORD PTR [ebx*4+0x56d604] | 不列入 const；改 fn-ptr[]/父表 |
| 19 | `g_pMonsterEntry2Templates` | `0x0056E11C` | `void *[]` | `bc755c0098755c00` | **should_const** | `0x499c9d` mov    eax,DWORD PTR [edi*4+0x56e11c] | 加入 const 迁移清单（见 §3） |
| 20 | `g_ArcSceneMonsterTable2` | `0x0056E15C` | `void *` | `1201a0001301a000` | **pseudo** | `0x499a02` mov    edx,DWORD PTR [edx*4+0x56e15c] | 不列入 const；改 T[]/父表 |
| 21 | `g_nStateUIGetChildPtrHandle` | `0x0056F018` | `unsigned int` | `bc755c0098755c00` | **pseudo** | `0x4a2f68` mov    edx,DWORD PTR [ebx*4+0x56f018] | 不列入 const；改 fn-ptr/父表 |
| 22 | `g_ComposeUIChildIDs` | `0x0056F02C` | `int[]` | `1201a0001301a000` | **should_const** | `0x4a2c21` mov    edx,DWORD PTR [ebx*4+0x56f02c] | 加入 const 迁移清单（见 §3） |
| 23 | `g_HelpNoteIdxCol0` | `0x0056F224` | `int` | `d0000000d1000000` | **should_const** | `0x4aeacd` mov    eax,DWORD PTR [edx*4+0x56f224] | 加入 const 迁移清单（见 §3） |
| 24 | `g_HelpNoteIdxCol1` | `0x0056F228` | `int` | `d1000000d2000000` | **should_const** | `0x4aeaf3` mov    ecx,DWORD PTR [eax*4+0x56f228] | 加入 const 迁移清单（见 §3） |
| 25 | `g_HelpNoteIdxCol2` | `0x0056F22C` | `int` | `d2000000d3000000` | **should_const** | `0x4aeab5` mov    ecx,DWORD PTR [eax*4+0x56f22c] | 加入 const 迁移清单（见 §3） |
| 26 | `g_HelpNoteIdxCol3` | `0x0056F230` | `int` | `d3000000d4000000` | **should_const** | `0x4aeadb` mov    edx,DWORD PTR [ecx*4+0x56f230] | 加入 const 迁移清单（见 §3） |
| 27 | `g_HelpNoteIdxCol4` | `0x0056F234` | `int` | `d4000000d5000000` | **should_const** | `0x4aeb0b` mov    eax,DWORD PTR [edx*4+0x56f234] | 加入 const 迁移清单（见 §3） |
| 28 | `g_nStatePanelL` | `0x0056FCC8` | `int[4]` | `00000000cf000000` | **should_const** | `0x4ec4b0` mov    eax,ds:0x56fcc8 | 加入 const 迁移清单（见 §3） |
| 29 | `g_nStatePanelT` | `0x0056FCD8` | `int[4]` | `eb010000eb010000` | **should_const** | `0x4ec500` mov    eax,ds:0x56fcd8 | 加入 const 迁移清单（见 §3） |
| 30 | `g_fEffectLinkerScale` | `0x0056FF84` | `float` | `0000404100000000` | **should_const** | `0x509060` mov    eax,ds:0x56ff84 | 加入 const 迁移清单（见 §3） |
| 31 | `g_nItemTypeBase` | `0x00570080` | `int[4]` | `1000000011000000` | **should_const** | `0x516a95` mov    eax,DWORD PTR [edi*4+0x570080] | 加入 const 迁移清单（见 §3） |
| 32 | `g_nSkillTabIDs` | `0x00570090` | `int[4]` | `2000000021000000` | **should_const** | `0x516d1d` mov    eax,DWORD PTR [edi*4+0x570090] | 加入 const 迁移清单（见 §3） |
| 33 | `g_nMagicTabIDs` | `0x005700A0` | `int[4]` | `3000000031000000` | **should_const** | `0x516dd4` mov    eax,DWORD PTR [edi*4+0x5700a0] | 加入 const 迁移清单（见 §3） |
| 34 | `g_nItemTabIDs` | `0x005700B0` | `int[4]` | `4000000041000000` | **should_const** | `0x516e6b` mov    eax,DWORD PTR [edi*4+0x5700b0] | 加入 const 迁移清单（见 §3） |
| 35 | `g_nItemIDs_69` | `0x005700C0` | `int[5]` | `4500000046000000` | **should_const** | `0x516b30` mov    edx,DWORD PTR [edi+0x5700c0] | 加入 const 迁移清单（见 §3） |
| 36 | `g_nSkillItemIDTable` | `0x005700D4` | `int[25]` | `4a0000004b000000` | **should_const** | `0x516b8e` mov    edx,DWORD PTR [edi+0x5700d4] | 加入 const 迁移清单（见 §3） |
| 37 | `g_nPropIDs_208` | `0x00570138` | `int[5]` | `d0000000d1000000` | **should_const** | `0x51af71` cmp    ebp,0x570138 | 加入 const 迁移清单（见 §3） |
| 38 | `g_nWindowPropIDs` | `0x0057014C` | `int[11]` | `f1000000f2000000` | **should_const** | `0x51b8ed` mov    edx,DWORD PTR ds:0x57014c | 加入 const 迁移清单（见 §3） |
| 39 | `g_nStatePanelL_dup` | `0x00570178` | `int[4]` | `00000000cf000000` | **should_const** | `0x515e90` mov    eax,ds:0x570178 | 加入 const 迁移清单（见 §3） |
| 40 | `g_nStatePanelT_dup` | `0x00570188` | `int[4]` | `eb010000eb010000` | **should_const** | `0x515ee0` mov    eax,ds:0x570188 | 加入 const 迁移清单（见 §3） |
| 41 | `g_nSpriteSize_64` | `0x00570198` | `int[5]` | `4000000040000000` | **should_const** | `0x516b13` mov    ecx,DWORD PTR [edi+0x570198] | 加入 const 迁移清单（见 §3） |
| 42 | `g_nSpriteSize_82` | `0x005701AC` | `int[5]` | `5200000052000000` | **should_const** | `0x516b0d` mov    edx,DWORD PTR [edi+0x5701ac] | 加入 const 迁移清单（见 §3） |
| 43 | `g_nSpriteSize_20` | `0x005701C0` | `int[5]` | `1400000014000000` | **should_const** | `0x516b6f` mov    ecx,DWORD PTR [edi+0x5701c0] | 加入 const 迁移清单（见 §3） |
| 44 | `g_nUnkDataTable` | `0x005701D4` | `int[30]` | `2000000020000000` | **should_const** | `0x516b69` mov    edx,DWORD PTR [edi+0x5701d4] | 加入 const 迁移清单（见 §3） |
| 45 | `g_nUnkTable_24C` | `0x0057024C` | `int[7]` | `0000000068000000` | **should_const** | `0x518db3` mov    eax,DWORD PTR [eax+0x57024c] | 加入 const 迁移清单（见 §3） |
| 46 | `g_nUnkTable_268` | `0x00570268` | `int[7]` | `00000000bc000000` | **should_const** | `0x518dad` mov    edx,DWORD PTR [eax+0x570268] | 加入 const 迁移清单（见 §3） |
| 47 | `g_nCCBParabolaWindowCCBParaHandle` | `0x00570284` | `unsigned int` | `c8f85d00a0f85d00` | **pseudo** | `0x51b7c7` mov    eax,DWORD PTR [edi+0x570284] | 不列入 const；改 fn-ptr/父表 |
| 48 | `off_57042C` | `0x0057042C` | `unsigned int` | `40ee5d0024ee5d00` | **pseudo** | `0x516b4c` mov    eax,DWORD PTR [edi+0x57042c] | 不列入 const；并入父串表 |
| 49 | `off_570440` | `0x00570440` | `unsigned int` | `a8ed5d0088ed5d00` | **pseudo** | `0x516ba2` mov    eax,DWORD PTR [edi+0x570440] | 不列入 const；并入父串表 |
| 50 | `off_570748` | `0x00570748` | `int` | `01ab800002ab8000` | **pseudo** | `0x5298bb` mov    DWORD PTR [esp+0x10],0x570748 | 不列入 const；按父表/块复核 |
| 51 | `g_pStarTemplates` | `0x005707F0` | `void *[]` | `28fd5e0008fd5e00` | **should_const** | `0x52c053` mov    eax,ds:0x5707f0 | 加入 const 迁移清单（见 §3） |
| 52 | `g_pszUIScenePanelActivatePaneIPD` | `0x0057081C` | `unsigned int` | `f46f5b00c86f5b00` | **pseudo** | `0x52cb86` mov    ecx,DWORD PTR [ebx*4+0x57081c] | 不列入 const；改 const char*[] |
| 53 | `ValueName_0` | `0x00575098` | `char[256]` | `0000000028005600` | **pseudo** | `` pal3/src/globals.cpp:359 pal3/src/globals.cpp:359 char ValueName_0[] = ""; 全库 0 读 0 写 | 不列入 const；空串占位，建议删/并入字符串池 |
| 54 | `gbVec3D_ctor` | `0x0057C068` | `skip` | `cadc1700e2dc1700` | **pseudo** | `` gbengine.dll ??0gbVec3D 的 IAT 槽；全库 0 读 0 写，归 functions/IAT，不按数据全局 | 不列入 const；归 functions.json/IAT 白名单 |
| 55 | `gbVec3D_Normalize` | `0x0057C1EC` | `skip` | `baeb1700d8eb1700` | **pseudo** | `` gbengine.dll gbVec3D::Normalize 的 IAT 槽；全库 0 读 0 写，归 functions/IAT，不按数据全局 | 不列入 const；归 functions.json/IAT 白名单 |

## 3. const 落地清单（`should_const`，31 条）

`globals.json` 的 `type` 改为下表 `target_type`；`globals.cpp` 不能手改。生效链路是 **改 `globals.json` → `apply` → `export`（刷新 `asm/pal3/ida_structs.json`）→ `codegen`**；只跑 `codegen` 会继续读旧 `ida_structs.json`，`globals.cpp` 不会变（其首行 `Generated from ida_structs.json _globals` 即证）。**不跑 `apply`/`export` 时本清单不生效。** `target_decl` 是期望声明形态。

| # | name | VA | 当前 type | target_type | target_decl |
|---:|---|---|---|---|---|
| 1 | `g_fHeuristicScale` | `0x0056A5E0` | `float[8]` | `const float[8]` | `const float g_fHeuristicScale[8]` |
| 2 | `g_CBUICommandIdTable` | `0x0056B220` | `int[3]` | `const int[3]` | `const int g_CBUICommandIdTable[3]` |
| 3 | `g_pMonsterEntryTemplates` | `0x0056C534` | `void *[]` | `void *const[]` | `void *const g_pMonsterEntryTemplates[]` |
| 4 | `g_MonsterEntryTable` | `0x0056C568` | `int[]` | `const int[]` | `const int g_MonsterEntryTable[]` |
| 5 | `g_pMonsterEntry2Templates` | `0x0056E11C` | `void *[]` | `void *const[]` | `void *const g_pMonsterEntry2Templates[]` |
| 6 | `g_ComposeUIChildIDs` | `0x0056F02C` | `int[]` | `const int[]` | `const int g_ComposeUIChildIDs[]` |
| 7 | `g_HelpNoteIdxCol0` | `0x0056F224` | `int` | `const int` | `const int g_HelpNoteIdxCol0` |
| 8 | `g_HelpNoteIdxCol1` | `0x0056F228` | `int` | `const int` | `const int g_HelpNoteIdxCol1` |
| 9 | `g_HelpNoteIdxCol2` | `0x0056F22C` | `int` | `const int` | `const int g_HelpNoteIdxCol2` |
| 10 | `g_HelpNoteIdxCol3` | `0x0056F230` | `int` | `const int` | `const int g_HelpNoteIdxCol3` |
| 11 | `g_HelpNoteIdxCol4` | `0x0056F234` | `int` | `const int` | `const int g_HelpNoteIdxCol4` |
| 12 | `g_nStatePanelL` | `0x0056FCC8` | `int[4]` | `const int[4]` | `const int g_nStatePanelL[4]` |
| 13 | `g_nStatePanelT` | `0x0056FCD8` | `int[4]` | `const int[4]` | `const int g_nStatePanelT[4]` |
| 14 | `g_fEffectLinkerScale` | `0x0056FF84` | `float` | `const float` | `const float g_fEffectLinkerScale` |
| 15 | `g_nItemTypeBase` | `0x00570080` | `int[4]` | `const int[4]` | `const int g_nItemTypeBase[4]` |
| 16 | `g_nSkillTabIDs` | `0x00570090` | `int[4]` | `const int[4]` | `const int g_nSkillTabIDs[4]` |
| 17 | `g_nMagicTabIDs` | `0x005700A0` | `int[4]` | `const int[4]` | `const int g_nMagicTabIDs[4]` |
| 18 | `g_nItemTabIDs` | `0x005700B0` | `int[4]` | `const int[4]` | `const int g_nItemTabIDs[4]` |
| 19 | `g_nItemIDs_69` | `0x005700C0` | `int[5]` | `const int[5]` | `const int g_nItemIDs_69[5]` |
| 20 | `g_nSkillItemIDTable` | `0x005700D4` | `int[25]` | `const int[25]` | `const int g_nSkillItemIDTable[25]` |
| 21 | `g_nPropIDs_208` | `0x00570138` | `int[5]` | `const int[5]` | `const int g_nPropIDs_208[5]` |
| 22 | `g_nWindowPropIDs` | `0x0057014C` | `int[11]` | `const int[11]` | `const int g_nWindowPropIDs[11]` |
| 23 | `g_nStatePanelL_dup` | `0x00570178` | `int[4]` | `const int[4]` | `const int g_nStatePanelL_dup[4]` |
| 24 | `g_nStatePanelT_dup` | `0x00570188` | `int[4]` | `const int[4]` | `const int g_nStatePanelT_dup[4]` |
| 25 | `g_nSpriteSize_64` | `0x00570198` | `int[5]` | `const int[5]` | `const int g_nSpriteSize_64[5]` |
| 26 | `g_nSpriteSize_82` | `0x005701AC` | `int[5]` | `const int[5]` | `const int g_nSpriteSize_82[5]` |
| 27 | `g_nSpriteSize_20` | `0x005701C0` | `int[5]` | `const int[5]` | `const int g_nSpriteSize_20[5]` |
| 28 | `g_nUnkDataTable` | `0x005701D4` | `int[30]` | `const int[30]` | `const int g_nUnkDataTable[30]` |
| 29 | `g_nUnkTable_24C` | `0x0057024C` | `int[7]` | `const int[7]` | `const int g_nUnkTable_24C[7]` |
| 30 | `g_nUnkTable_268` | `0x00570268` | `int[7]` | `const int[7]` | `const int g_nUnkTable_268[7]` |
| 31 | `g_pStarTemplates` | `0x005707F0` | `void *[]` | `void *const[]` | `void *const g_pStarTemplates[]` |

## 4. 指针变量与伪名（不直接加 const）

### 4.1 is_pointer_var（1 条）

- `g_pVFileSys` @ `0x0056A598`（`gbVFileSystem *`）：0x401dc7/401dcd 读出槽后写 [eax]；OpenSceneFile/FileSysDestory 的 Hex-Rays 赋值文本指对象/槽，槽本身无直接 store。处置：不列入 const 迁移；保留 gbVFileSystem*，若证槽只读再评估 *const。

### 4.2 pseudo（23 条）

| # | name | VA | 伪名形态 | 父/归属或处置 |
|---:|---|---|---|---|
| 1 | `g_bActorFlag` | `0x0056A634` | **blob_or_buffer** | 0x56a634 被取址后作为 byte 缓冲/拷贝源使用；当前单字节类型不足 |
| 2 | `g_vtbl_UITitle_YXXX` | `0x0056A9C0` | **vtable** | 0x56a9c0 被多个 ctor 写入对象槽，是 vtable 表起点，不是数据全局 |
| 3 | `off_56B22C` | `0x0056B22C` | **pointer_table** | 0x56B22C 处 7×4B 指针数组，基址被 &off_56B22C 比较 |
| 4 | `off_56B24C` | `0x0056B24C` | **string_pointer_table** | 0x56B24C 处 2 个指针指向 0x5B0A6C/0x5B0A50 串 |
| 5 | `g_pszTaskBookUISaveDataHandle` | `0x0056B260` | **string_pointer_table** | 指针表首项指向 0x5B09DC/0x5B09BC 串 |
| 6 | `g_nSaleUIInitCombatUITable` | `0x0056B43C` | **pointer_table** | 4 字节值 0x5B6FF4/0x5B6FC8 是代码/表指针，当前 unsigned int 是伪型 |
| 7 | `g_nPropUIInitPlayerListTable` | `0x0056B674` | **pointer_table** | 4 字节值 0x5B6FF4/0x5B6FC8 是代码/表指针，当前 unsigned int 是伪型 |
| 8 | `g_pszLineupUIInitListViewAcbdataPal3SoftstarGdb` | `0x0056B754` | **string_pointer_table** | 首项 0x5B6FF4，当前 char** 实际是串/指针表 |
| 9 | `g_ArcSceneMonsterTable` | `0x0056C57C` | **pointer_table** | void* 单指针声明但被 [base+idx] 当表基址访问 |
| 10 | `off_56D5A0` | `0x0056D5A0` | **pointer_table** | 4 字节值 0x5CA940/0x5CA91C，ptr_table 注解 |
| 11 | `g_nUIBigMapGetChildCountHandle` | `0x0056D5B0` | **function_pointer** | 4 字节值 0x5C75BC/0x5C7598，句柄实为函数/表指针 |
| 12 | `off_56D5C4` | `0x0056D5C4` | **pointer_table** | 4 字节值 0x00A00309/0x00A00310，ptr_table 注解 |
| 13 | `g_pfnCallback` | `0x0056D604` | **pointer_table** | void* 单指针声明但被 *(&g_pfnCallback+n) 当指针数组访问 |
| 14 | `g_ArcSceneMonsterTable2` | `0x0056E15C` | **pointer_table** | void* 单指针声明但被 [base+idx] 当表基址访问 |
| 15 | `g_nStateUIGetChildPtrHandle` | `0x0056F018` | **function_pointer** | 4 字节值 0x5C75BC/0x5C7598，句柄实为函数/表指针 |
| 16 | `g_nCCBParabolaWindowCCBParaHandle` | `0x00570284` | **function_pointer** | 4 字节值 0x5DF8C8/0x5DF8A0，ptr_table 注解 |
| 17 | `off_57042C` | `0x0057042C` | **string_pointer_table** | 0x57042C 起 31×4B 指向 ui\combat\state\*.tga 串表 |
| 18 | `off_570440` | `0x00570440` | **string_pointer_table** | 0x570440 起 31×4B 指向 ui\combat\state\*.tga 串表 |
| 19 | `off_570748` | `0x00570748` | **pointer_table** | 4 字节值 0x8000AB01/0x8000AB02，被 &off_570748 传入，偏向表/块 |
| 20 | `g_pszUIScenePanelActivatePaneIPD` | `0x0057081C` | **string_pointer_table** | 4 字节值 0x5B6FF4/0x5B6FC8，当前 unsigned int 是伪型 |
| 21 | `ValueName_0` | `0x00575098` | **empty_string** | globals.cpp:359 char ValueName_0[] = ""；全库 0 读 0 写 |
| 22 | `gbVec3D_ctor` | `0x0057C068` | **iat_function_slot** | gbengine.dll ??0gbVec3D 的 IAT 槽，函数值不当数据全局 |
| 23 | `gbVec3D_Normalize` | `0x0057C1EC` | **iat_function_slot** | gbengine.dll gbVec3D::Normalize 的 IAT 槽，函数值不当数据全局 |

## 5. Top5 风险条目

> 全库扫描结果：0 条对槽的写指令（见 §1），所以不存在“被写到 `.rdata` 的写指令样例”；以下 Top5 是“若误判会出问题”的风险条目。

1. `g_pVFileSys`：`401dc7 mov eax,ds:0x56a598` / `401dcd mov DWORD PTR [eax],0`——被写的是 pointee，不是槽；误当前置 const 会改对象语义。
2. `g_bActorFlag`：`402e11 mov esi,0x56a634` 后作为 `qmemcpy` 源；单字节标量类型不足，误加 const 会掩盖 blob/数组。
3. `g_vtbl_UITitle_YXXX`：`411ba0 mov DWORD PTR [ecx],0x56a9c0`——0x56A9C0 是 vtable 表起点，不是数据全局。
4. `gbVec3D_ctor` / `gbVec3D_Normalize`：IAT 函数槽，0 读 0 写；按数据全局加 const 会与 `functions.json`/IAT 白名单冲突。
5. `ValueName_0`：`pal3/src/globals.cpp:359 char ValueName_0[] = "";` 空串占位，0 引用；不应进 const 清单。

## 6. 复跑命令

```bash
python3 -m json.tool data/status/rdata_nonconst_triage.json >/dev/null
python3 - <<'PY'
import json; d=json.load(open('data/status/rdata_nonconst_triage.json'));
print(len(d['rows']), d['meta']['class_counts'])
print(len(d['const_worklist']), len(d['pseudo_worklist']))
PY
```

人口复算脚本（PE 节表映射，直接输出 55；`.rdata` 起点 0x56A000）：

```bash
python3 - <<'PY'
import json,struct
d=open('original/PAL3.exe','rb').read()
e=struct.unpack_from('<I',d,0x3c)[0]; c=e+4
n=struct.unpack_from('<H',d,c+2)[0]; o=c+20
ib=struct.unpack_from('<I',d,o+28)[0]; so=o+struct.unpack_from('<H',d,c+16)[0]
ss=[]
for i in range(n):
 p=so+i*40; nm=d[p:p+8].split(b'\0')[0].decode('latin1')
 vs,va,rs,_=struct.unpack_from('<IIII',d,p+8); ss.append((nm,va,max(vs,rs)))
g=json.load(open('data/annotations/globals.json'))
def sec(va):
 r=va-ib
 for nm,a,z in ss:
  if a<=r<a+z: return nm
R=[v['name'] for k,v in g.items() if sec(int(k,0))=='.rdata' and not str(v.get('type','')).lstrip().startswith('const')]
print(len(R)); print('\n'.join(R))
PY
```

实跑输出：`55`，名单与 `data/status/rdata_nonconst_triage.json` 的 `rows` 逐条相同。所有 VA 均可用 `grep -i "<6位十六进制>" data/status/_disasm_cache.txt` 回查。

