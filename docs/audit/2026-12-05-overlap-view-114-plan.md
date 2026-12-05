# OVERLAP-VIEW 114 条 owner 处置方案（只读）

- 来源：`python3 pipeline/cli.py check`（2026-12-05 18:40 运行）的 `OVERLAP-VIEW` 114 行；判据=`pipeline/check_annotations.py:651-671`。
- 访问证据：`data/status/_disasm_cache.txt` 中首次直接引用别名绝对地址的指令；无直接引用时，找引用 owner 基址的函数里 `[reg+off]` 的访问。
- 处置口径：`补成员`=owner 该偏移无任何已建模成员覆盖且别名有访问；`并进已有成员`=偏移能递归解析到已有成员/数组元素/嵌套子字段；`不可建模`=全库无访问且无可挂成员。

**统计**：114 条 / 16 个 owner 全局 / 14 个 owner 类；补成员 88、并进已有 22、不可建模 4。
- 按当前 check 的精确成员判据，归零仍需 **114** 个精确成员键（22 条并进项也要有该偏移的精确键，check 才会不报）；若按语义并进，则新增 88 + 并进 22。
- 114 条全部落在各自 owner 的 `binary_size` 内；按别名类型/指针4B估算，**会改 binary_size 的条数=0**。

## 1. 分组汇总（按 owner 全局）

| owner 全局 | owner 类 | 条数 | 补成员 | 并进 | 不可建模 |
|---|---|---:|---:|---:|---:|
| g_RoleSystemCombat | RoleSystem | 37 | 20 | 17 | 0 |
| g_palScript | PalScript | 27 | 25 | 2 | 0 |
| g_ScreenMode | gbBinkVideo | 19 | 19 | 0 | 0 |
| g_BaseVFileSystem | gbVFileSystem | 12 | 8 | 0 | 4 |
| g_ScriptSystemData | ScriptSystemData | 5 | 3 | 2 | 0 |
| g_RoleSystemMain | RoleSystem | 2 | 1 | 1 | 0 |
| g_effectLogger | Logger | 2 | 2 | 0 | 0 |
| g_gamefrm | UIGameFrm | 2 | 2 | 0 | 0 |
| g_17A7BData | tag17A7BData | 1 | 1 | 0 | 0 |
| g_C10Data | tagC10Data | 1 | 1 | 0 | 0 |
| g_CombatTaskData | tagCombatTaskData | 1 | 1 | 0 | 0 |
| g_EffMgrData | tagEffMgrData | 1 | 1 | 0 | 0 |
| g_PlayerAttBuffer2 | ARC_PlayerAtt | 1 | 1 | 0 | 0 |
| g_RoleSlotBuf | RoleSystem | 1 | 1 | 0 | 0 |
| g_RoleSystemData | tagRoleSystemData | 1 | 1 | 0 | 0 |
| g_StageRoleData | tagStageRoleData | 1 | 1 | 0 | 0 |

## 2. 逐条处置表

| # | 全局(别名) | owner 全局 | owner 类 | 偏移 | 访问指令 | 处置 | 成员/目标 | 说明 |
|---:|---|---|---|---:|---|---|---|---|
| 1 | flt_17A8E68 | g_RoleSystemCombat | RoleSystem | 0x380 | `fstp   DWORD PTR ds:0x17a8e68` | 补成员 | float | 建议 `flt_17A8E68` : `float` @0x380；访问 0x004db2a8 |
| 2 | dword_17A8E6C | g_RoleSystemCombat | RoleSystem | 0x384 | `mov    ds:0x17a8e6c,eax` | 补成员 | DWORD | 建议 `dword_17A8E6C` : `DWORD` @0x384；访问 0x004db285 |
| 3 | dword_17A8E74 | g_RoleSystemCombat | RoleSystem | 0x38c | `mov    ds:0x17a8e74,eax` | 并进已有成员 | m_partyActor.m_fBlendWeight | 并进 `m_partyActor.m_fBlendWeight`；访问 0x004db2d4 |
| 4 | dword_17A8E78 | g_RoleSystemCombat | RoleSystem | 0x390 | `mov    DWORD PTR ds:0x17a8e78,ecx` | 并进已有成员 | m_partyActor.m_obbox | 并进 `m_partyActor.m_obbox`；访问 0x004db2e7 |
| 5 | dword_17A8E7C | g_RoleSystemCombat | RoleSystem | 0x394 | `mov    DWORD PTR ds:0x17a8e7c,edx` | 补成员 | DWORD | 建议 `dword_17A8E7C` : `DWORD` @0x394；访问 0x004db2ed |
| 6 | dword_17A8E80 | g_RoleSystemCombat | RoleSystem | 0x398 | `mov    ds:0x17a8e80,eax` | 并进已有成员 | m_partyActor.m_pSelfAtt | 并进 `m_partyActor.m_pSelfAtt`；访问 0x004db2f3 |
| 7 | dword_17A8E84 | g_RoleSystemCombat | RoleSystem | 0x39c | `mov    ds:0x17a8e84,eax` | 补成员 | unsigned int | 建议 `dword_17A8E84` : `unsigned int` @0x39c；访问 0x004db324 |
| 8 | dword_17A8E88 | g_RoleSystemCombat | RoleSystem | 0x3a0 | `mov    DWORD PTR ds:0x17a8e88,ecx` | 补成员 | DWORD | 建议 `dword_17A8E88` : `DWORD` @0x3a0；访问 0x004db337 |
| 9 | dword_17A8E8C | g_RoleSystemCombat | RoleSystem | 0x3a4 | `mov    DWORD PTR ds:0x17a8e8c,edx` | 补成员 | DWORD | 建议 `dword_17A8E8C` : `DWORD` @0x3a4；访问 0x004db33d |
| 10 | dword_17A8E90 | g_RoleSystemCombat | RoleSystem | 0x3a8 | `mov    ds:0x17a8e90,eax` | 并进已有成员 | m_partyActor.m_pParticleData | 并进 `m_partyActor.m_pParticleData`；访问 0x004db343 |
| 11 | dword_17A8E94 | g_RoleSystemCombat | RoleSystem | 0x3ac | `mov    ds:0x17a8e94,eax` | 补成员 | DWORD | 建议 `dword_17A8E94` : `DWORD` @0x3ac；访问 0x004db376 |
| 12 | dword_17A8E98 | g_RoleSystemCombat | RoleSystem | 0x3b0 | `mov    DWORD PTR ds:0x17a8e98,ecx` | 补成员 | DWORD | 建议 `dword_17A8E98` : `DWORD` @0x3b0；访问 0x004db389 |
| 13 | dword_17A8E9C | g_RoleSystemCombat | RoleSystem | 0x3b4 | `mov    DWORD PTR ds:0x17a8e9c,edx` | 补成员 | DWORD | 建议 `dword_17A8E9C` : `DWORD` @0x3b4；访问 0x004db38f |
| 14 | dword_17A8EA0 | g_RoleSystemCombat | RoleSystem | 0x3b8 | `mov    ds:0x17a8ea0,eax` | 补成员 | DWORD | 建议 `dword_17A8EA0` : `DWORD` @0x3b8；访问 0x004db395 |
| 15 | dword_17A8EA4 | g_RoleSystemCombat | RoleSystem | 0x3bc | `mov    ds:0x17a8ea4,eax` | 补成员 | DWORD | 建议 `dword_17A8EA4` : `DWORD` @0x3bc；访问 0x004db3c4 |
| 16 | dword_17A8EA8 | g_RoleSystemCombat | RoleSystem | 0x3c0 | `mov    DWORD PTR ds:0x17a8ea8,ecx` | 并进已有成员 | m_partyActor.m_fAnimDelta | 并进 `m_partyActor.m_fAnimDelta`；访问 0x004db3d7 |
| 17 | dword_17A8EAC | g_RoleSystemCombat | RoleSystem | 0x3c4 | `mov    DWORD PTR ds:0x17a8eac,edx` | 并进已有成员 | m_partyActor.m_dwMatMsg[0] | 并进 `m_partyActor.m_dwMatMsg[0]`；访问 0x004db3dd |
| 18 | dword_17A8EB0 | g_RoleSystemCombat | RoleSystem | 0x3c8 | `mov    ds:0x17a8eb0,eax` | 并进已有成员 | m_partyActor.m_dwMatMsg[1] | 并进 `m_partyActor.m_dwMatMsg[1]`；访问 0x004db3e3 |
| 19 | dword_17A8EB4 | g_RoleSystemCombat | RoleSystem | 0x3cc | `mov    ds:0x17a8eb4,eax` | 并进已有成员 | m_partyActor.m_dwMatMsg[2] | 并进 `m_partyActor.m_dwMatMsg[2]`；访问 0x004db414 |
| 20 | dword_17A8EB8 | g_RoleSystemCombat | RoleSystem | 0x3d0 | `mov    DWORD PTR ds:0x17a8eb8,ecx` | 并进已有成员 | m_partyActor.m_dwMatMsg[3] | 并进 `m_partyActor.m_dwMatMsg[3]`；访问 0x004db427 |
| 21 | dword_17A8EBC | g_RoleSystemCombat | RoleSystem | 0x3d4 | `mov    DWORD PTR ds:0x17a8ebc,edx` | 并进已有成员 | m_partyActor.m_dwMatMsg[4] | 并进 `m_partyActor.m_dwMatMsg[4]`；访问 0x004db42d |
| 22 | dword_17A8EC0 | g_RoleSystemCombat | RoleSystem | 0x3d8 | `mov    ds:0x17a8ec0,eax` | 并进已有成员 | m_partyActor.m_dwMatMsg[5] | 并进 `m_partyActor.m_dwMatMsg[5]`；访问 0x004db433 |
| 23 | dword_17A8EC4 | g_RoleSystemCombat | RoleSystem | 0x3dc | `mov    ds:0x17a8ec4,eax` | 并进已有成员 | m_partyActor.m_dwMatMsg[6] | 并进 `m_partyActor.m_dwMatMsg[6]`；访问 0x004db464 |
| 24 | dword_17A8EC8 | g_RoleSystemCombat | RoleSystem | 0x3e0 | `mov    DWORD PTR ds:0x17a8ec8,ecx` | 并进已有成员 | m_partyActor.m_dwMatMsg[7] | 并进 `m_partyActor.m_dwMatMsg[7]`；访问 0x004db477 |
| 25 | dword_17A8ECC | g_RoleSystemCombat | RoleSystem | 0x3e4 | `mov    DWORD PTR ds:0x17a8ecc,edx` | 并进已有成员 | m_partyActor.m_dwMatMsg[8] | 并进 `m_partyActor.m_dwMatMsg[8]`；访问 0x004db47d |
| 26 | dword_17A8ED0 | g_RoleSystemCombat | RoleSystem | 0x3e8 | `mov    ds:0x17a8ed0,eax` | 并进已有成员 | m_partyActor.m_dwMatMsg[9] | 并进 `m_partyActor.m_dwMatMsg[9]`；访问 0x004db483 |
| 27 | dword_17A8ED8 | g_RoleSystemCombat | RoleSystem | 0x3f0 | `mov    DWORD PTR ds:0x17a8ed8,ecx` | 补成员 | unsigned int | 建议 `dword_17A8ED8` : `unsigned int` @0x3f0；访问 0x004de4a8 |
| 28 | dword_17A8EDC | g_RoleSystemCombat | RoleSystem | 0x3f4 | `mov    ds:0x17a8edc,eax` | 补成员 | DWORD | 建议 `dword_17A8EDC` : `DWORD` @0x3f4；访问 0x004de4b3 |
| 29 | g_MagicUseTimeByRole | g_RoleSystemCombat | RoleSystem | 0x3f8 | `mov    eax,0x17a8ee0` | 补成员 | int | 建议 `g_MagicUseTimeByRole` : `int` @0x3f8；访问 0x004ddcd8 |
| 30 | g_pCCBRoleStateArrayEnd | g_RoleSystemCombat | RoleSystem | 0x40c | `mov    BYTE PTR ds:0x17a8ef4,cl` | 补成员 | int | 建议 `g_pCCBRoleStateArrayEnd` : `int` @0x40c；访问 0x004dd6fe |
| 31 | byte_17A8EF5 | g_RoleSystemCombat | RoleSystem | 0x40d | `mov    ds:0x17a8ef5,al` | 补成员 | BYTE | 建议 `byte_17A8EF5` : `BYTE` @0x40d；访问 0x004dd6ea |
| 32 | byte_17A8EF6 | g_RoleSystemCombat | RoleSystem | 0x40e | `mov    BYTE PTR ds:0x17a8ef6,dl` | 补成员 | BYTE | 建议 `byte_17A8EF6` : `BYTE` @0x40e；访问 0x004dd6d5 |
| 33 | byte_17A8EF7 | g_RoleSystemCombat | RoleSystem | 0x40f | `mov    BYTE PTR ds:0x17a8ef7,cl` | 补成员 | BYTE | 建议 `byte_17A8EF7` : `BYTE` @0x40f；访问 0x004dd6c0 |
| 34 | byte_17A8EF8 | g_RoleSystemCombat | RoleSystem | 0x410 | `mov    ds:0x17a8ef8,al` | 补成员 | BYTE | 建议 `byte_17A8EF8` : `BYTE` @0x410；访问 0x004dd6ac |
| 35 | unk_17A9B50 | g_RoleSystemCombat | RoleSystem | 0x1068 | `push   0x17a9b50` | 并进已有成员 | m_configData[26] | 并进 `m_configData[26]`；访问 0x004f929c（仅地址引用，目标下标按布局推定） |
| 36 | g_AISelectItems | g_RoleSystemCombat | RoleSystem | 0x1168 | `mov    DWORD PTR [esp+0x18],0x17a9c50` | 并进已有成员 | m_configData[90] | 并进 `m_configData[90]`；访问 0x004f671d |
| 37 | g_AISelectSkills | g_RoleSystemCombat | RoleSystem | 0x1268 | `mov    DWORD PTR [esp+0x60],0x17a9d50` | 补成员 | int | 建议 `g_AISelectSkills` : `int` @0x1268；访问 0x004f640e |
| 38 | dword_C1096C | g_palScript | PalScript | 0x4 | `cmp    esi,0xc1096c` | 补成员 | unsigned int | 建议 `dword_C1096C` : `unsigned int` @0x4；访问 0x004057a7 |
| 39 | dword_C109F0 | g_palScript | PalScript | 0x88 | `cmp    ebp,0xc109f0` | 补成员 | unsigned int | 建议 `dword_C109F0` : `unsigned int` @0x88；访问 0x0041f465 |
| 40 | byte_C10A0E | g_palScript | PalScript | 0xa6 | `cmp    esi,0xc10a0e` | 补成员 | char | 建议 `byte_C10A0E` : `char` @0xa6；访问 0x004091c4 |
| 41 | dword_C10A1C | g_palScript | PalScript | 0xb4 | `mov    DWORD PTR ds:0xc10a1c,ebx` | 补成员 | unsigned int | 建议 `dword_C10A1C` : `unsigned int` @0xb4；访问 0x0040bb2d |
| 42 | dword_C10A20 | g_palScript | PalScript | 0xb8 | `mov    DWORD PTR ds:0xc10a20,0x12e` | 补成员 | unsigned int | 建议 `dword_C10A20` : `unsigned int` @0xb8；访问 0x0040bb39 |
| 43 | dword_C10A28 | g_palScript | PalScript | 0xc0 | `mov    DWORD PTR ds:0xc10a28,edi` | 补成员 | unsigned int | 建议 `dword_C10A28` : `unsigned int` @0xc0；访问 0x0040bb4d |
| 44 | dword_C10A38 | g_palScript | PalScript | 0xd0 | `mov    DWORD PTR ds:0xc10a38,0xf` | 补成员 | unsigned int | 建议 `dword_C10A38` : `unsigned int` @0xd0；访问 0x0040bb63 |
| 45 | dword_C10A48 | g_palScript | PalScript | 0xe0 | `mov    DWORD PTR ds:0xc10a48,edx` | 补成员 | unsigned int | 建议 `dword_C10A48` : `unsigned int` @0xe0；访问 0x0040bb81 |
| 46 | dword_C10A4C | g_palScript | PalScript | 0xe4 | `mov    DWORD PTR ds:0xc10a4c,0x14` | 补成员 | unsigned int | 建议 `dword_C10A4C` : `unsigned int` @0xe4；访问 0x0040bb77 |
| 47 | dword_C10A50 | g_palScript | PalScript | 0xe8 | `mov    DWORD PTR ds:0xc10a50,0x131` | 补成员 | unsigned int | 建议 `dword_C10A50` : `unsigned int` @0xe8；访问 0x0040bb87 |
| 48 | dword_C10A70 | g_palScript | PalScript | 0x108 | `mov    DWORD PTR ds:0xc10a70,0x142` | 并进已有成员 | m_WaitObjList.m_nSize | 并进 `m_WaitObjList.m_nSize`；访问 0x0040bbb2 |
| 49 | dword_C10A78 | g_palScript | PalScript | 0x110 | `mov    DWORD PTR ds:0xc10a78,ecx` | 并进已有成员 | m_WaitObjList.m_nGrowBy | 并进 `m_WaitObjList.m_nGrowBy`；访问 0x0040bbc2 |
| 50 | dword_C10A88 | g_palScript | PalScript | 0x120 | `mov    DWORD PTR ds:0xc10a88,0xf` | 补成员 | unsigned int | 建议 `dword_C10A88` : `unsigned int` @0x120；访问 0x0040bbdc |
| 51 | dword_C10A98 | g_palScript | PalScript | 0x130 | `mov    DWORD PTR ds:0xc10a98,edi` | 补成员 | unsigned int | 建议 `dword_C10A98` : `unsigned int` @0x130；访问 0x0040bbfa |
| 52 | dword_C10A9C | g_palScript | PalScript | 0x134 | `mov    DWORD PTR ds:0xc10a9c,0x17` | 补成员 | unsigned int | 建议 `dword_C10A9C` : `unsigned int` @0x134；访问 0x0040bbf0 |
| 53 | dword_C10AA8 | g_palScript | PalScript | 0x140 | `mov    DWORD PTR ds:0xc10aa8,edx` | 补成员 | unsigned int | 建议 `dword_C10AA8` : `unsigned int` @0x140；访问 0x0040bc20 |
| 54 | dword_C10AAC | g_palScript | PalScript | 0x144 | `mov    DWORD PTR ds:0xc10aac,esi` | 补成员 | unsigned int | 建议 `dword_C10AAC` : `unsigned int` @0x144；访问 0x0040bc1a |
| 55 | dword_C10AB0 | g_palScript | PalScript | 0x148 | `mov    DWORD PTR ds:0xc10ab0,0x137` | 补成员 | unsigned int | 建议 `dword_C10AB0` : `unsigned int` @0x148；访问 0x0040bc26 |
| 56 | dword_C10AB8 | g_palScript | PalScript | 0x150 | `mov    DWORD PTR ds:0xc10ab8,edi` | 补成员 | unsigned int | 建议 `dword_C10AB8` : `unsigned int` @0x150；访问 0x0040bc36 |
| 57 | dword_C10ABC | g_palScript | PalScript | 0x154 | `mov    DWORD PTR ds:0xc10abc,ebx` | 补成员 | unsigned int | 建议 `dword_C10ABC` : `unsigned int` @0x154；访问 0x0040bc30 |
| 58 | dword_C10AC0 | g_palScript | PalScript | 0x158 | `mov    DWORD PTR ds:0xc10ac0,0x138` | 补成员 | unsigned int | 建议 `dword_C10AC0` : `unsigned int` @0x158；访问 0x0040bc3c |
| 59 | dword_C10ACC | g_palScript | PalScript | 0x164 | `mov    DWORD PTR ds:0xc10acc,0x5` | 补成员 | unsigned int | 建议 `dword_C10ACC` : `unsigned int` @0x164；访问 0x0040bc46 |
| 60 | dword_C10AD0 | g_palScript | PalScript | 0x168 | `mov    DWORD PTR ds:0xc10ad0,0x139` | 补成员 | unsigned int | 建议 `dword_C10AD0` : `unsigned int` @0x168；访问 0x0040bc56 |
| 61 | dword_C10AE8 | g_palScript | PalScript | 0x180 | `mov    DWORD PTR ds:0xc10ae8,edi` | 补成员 | unsigned int | 建议 `dword_C10AE8` : `unsigned int` @0x180；访问 0x0040bc88 |
| 62 | dword_C10AEC | g_palScript | PalScript | 0x184 | `mov    DWORD PTR ds:0xc10aec,0x19` | 补成员 | unsigned int | 建议 `dword_C10AEC` : `unsigned int` @0x184；访问 0x0040bc7e |
| 63 | dword_C10AF0 | g_palScript | PalScript | 0x188 | `mov    DWORD PTR ds:0xc10af0,0x13b` | 补成员 | unsigned int | 建议 `dword_C10AF0` : `unsigned int` @0x188；访问 0x0040bc8e |
| 64 | g_pathFinder | g_palScript | PalScript | 0x488 | `mov    ecx,0xc10df0` | 补成员 | AStarPathFinder | 建议 `g_pathFinder` : `AStarPathFinder` @0x488；访问 0x004117a0 |
| 65 | g_PlayerAttBuffer | g_ScreenMode | gbBinkVideo | 0x66328 | `push   0xaa0b00` | 补成员 | ARC_PlayerAtt | 建议 `g_PlayerAttBuffer` : `ARC_PlayerAtt` @0x66328；访问 0x00449847 |
| 66 | dword_AABC03 | g_ScreenMode | gbBinkVideo | 0x7142b | `push   0xaabc03` | 补成员 | unsigned int | 建议 `dword_AABC03` : `unsigned int` @0x7142b；访问 0x00532130 |
| 67 | dword_AABC04 | g_ScreenMode | gbBinkVideo | 0x7142c | `push   0xaabc04` | 补成员 | int | 建议 `dword_AABC04` : `int` @0x7142c；访问 0x00532190 |
| 68 | g_PalScriptTemplate | g_ScreenMode | gbBinkVideo | 0x7171e | `push   0xaabef6` | 补成员 | unsigned char[] | 建议 `g_PalScriptTemplate` : `unsigned char[]` @0x7171e；访问 0x0044adf4 |
| 69 | dword_AABEF7 | g_ScreenMode | gbBinkVideo | 0x7171f | `push   0xaabef7` | 补成员 | unsigned int | 建议 `dword_AABEF7` : `unsigned int` @0x7171f；访问 0x0044aee1 |
| 70 | byte_AABEF8 | g_ScreenMode | gbBinkVideo | 0x71720 | `push   0xaabef8` | 补成员 | int | 建议 `byte_AABEF8` : `int` @0x71720；访问 0x0044af20 |
| 71 | byte_AABEF9 | g_ScreenMode | gbBinkVideo | 0x71721 | `push   0xaabef9` | 补成员 | int | 建议 `byte_AABEF9` : `int` @0x71721；访问 0x0044af5f |
| 72 | byte_ABAB09 | g_ScreenMode | gbBinkVideo | 0x80331 | `push   0xabab09` | 补成员 | char[5367] | 建议 `byte_ABAB09` : `char[5367]` @0x80331；访问 0x0049eb21 |
| 73 | byte_ABC000 | g_ScreenMode | gbBinkVideo | 0x81828 | `push   0xabc000` | 补成员 | int | 建议 `byte_ABC000` : `int` @0x81828；访问 0x0048e4e0 |
| 74 | byte_ABC001 | g_ScreenMode | gbBinkVideo | 0x81829 | `push   0xabc001` | 补成员 | int | 建议 `byte_ABC001` : `int` @0x81829；访问 0x0048e539 |
| 75 | word_ABC002 | g_ScreenMode | gbBinkVideo | 0x8182a | `push   0xabc002` | 补成员 | int | 建议 `word_ABC002` : `int` @0x8182a；访问 0x0048e586 |
| 76 | dword_ABC00B | g_ScreenMode | gbBinkVideo | 0x81833 | `push   0xabc00b` | 补成员 | unsigned int | 建议 `dword_ABC00B` : `unsigned int` @0x81833；访问 0x004b14a8 |
| 77 | byte_ABC00C | g_ScreenMode | gbBinkVideo | 0x81834 | `push   0xabc00c` | 补成员 | int | 建议 `byte_ABC00C` : `int` @0x81834；访问 0x0052617f |
| 78 | byte_ABC00D | g_ScreenMode | gbBinkVideo | 0x81835 | `push   0xabc00d` | 补成员 | int | 建议 `byte_ABC00D` : `int` @0x81835；访问 0x005320e2 |
| 79 | word_ABC00E | g_ScreenMode | gbBinkVideo | 0x81836 | `push   0xabc00e` | 补成员 | int | 建议 `word_ABC00E` : `int` @0x81836；访问 0x005321c7 |
| 80 | g_PlayerAttBuffer2 | g_ScreenMode | gbBinkVideo | 0x82528 | `push   0xabcd00` | 补成员 | ARC_PlayerAtt | 建议 `g_PlayerAttBuffer2` : `ARC_PlayerAtt` @0x82528；访问 0x00454eb7 |
| 81 | g_PlayerAttTemplate | g_ScreenMode | gbBinkVideo | 0x82828 | `push   0xabd000` | 补成员 | int | 建议 `g_PlayerAttTemplate` : `int` @0x82828；访问 0x0044afb6 |
| 82 | byte_ABE000 | g_ScreenMode | gbBinkVideo | 0x83828 | `push   0xabe000` | 补成员 | int | 建议 `byte_ABE000` : `int` @0x83828；访问 0x0047dfdf |
| 83 | byte_ABE00B | g_ScreenMode | gbBinkVideo | 0x83833 | `push   0xabe00b` | 补成员 | int | 建议 `byte_ABE00B` : `int` @0x83833；访问 0x005260e4 |
| 84 | dword_800000 | g_BaseVFileSystem | gbVFileSystem | 0x33e88 | `or     edx,0x800000` | 补成员 | int | 建议 `dword_800000` : `int` @0x33e88；访问 0x005421ba |
| 85 | byte_80AB19 | g_BaseVFileSystem | gbVFileSystem | 0x3e9a1 | `push   0x80ab19` | 补成员 | int | 建议 `byte_80AB19` : `int` @0x3e9a1；访问 0x00529b4e |
| 86 | byte_80AB20 | g_BaseVFileSystem | gbVFileSystem | 0x3e9a8 | `push   0x80ab20` | 补成员 | int | 建议 `byte_80AB20` : `int` @0x3e9a8；访问 0x00529a96 |
| 87 | byte_80AB21 | g_BaseVFileSystem | gbVFileSystem | 0x3e9a9 | `push   0x80ab21` | 补成员 | int | 建议 `byte_80AB21` : `int` @0x3e9a9；访问 0x005299b7 |
| 88 | byte_80AC01 | g_BaseVFileSystem | gbVFileSystem | 0x3ea89 | `push   0x80ac01` | 补成员 | int | 建议 `byte_80AC01` : `int` @0x3ea89；访问 0x0052c1c5 |
| 89 | byte_80AC02 | g_BaseVFileSystem | gbVFileSystem | 0x3ea8a | `push   0x80ac02` | 补成员 | int | 建议 `byte_80AC02` : `int` @0x3ea8a；访问 0x0052c259 |
| 90 | byte_80AC03 | g_BaseVFileSystem | gbVFileSystem | 0x3ea8b | `无` | 不可建模 | 全库无访问且无已建模成员覆盖 | 全库无访问；仅地址重叠，无类型/访问证据 |
| 91 | byte_80AC04 | g_BaseVFileSystem | gbVFileSystem | 0x3ea8c | `无` | 不可建模 | 全库无访问且无已建模成员覆盖 | 全库无访问；仅地址重叠，无类型/访问证据 |
| 92 | byte_80AC05 | g_BaseVFileSystem | gbVFileSystem | 0x3ea8d | `无` | 不可建模 | 全库无访问且无已建模成员覆盖 | 全库无访问；仅地址重叠，无类型/访问证据 |
| 93 | byte_80AC06 | g_BaseVFileSystem | gbVFileSystem | 0x3ea8e | `无` | 不可建模 | 全库无访问且无已建模成员覆盖 | 全库无访问；仅地址重叠，无类型/访问证据 |
| 94 | byte_80AC07 | g_BaseVFileSystem | gbVFileSystem | 0x3ea8f | `push   0x80ac07` | 补成员 | int | 建议 `byte_80AC07` : `int` @0x3ea8f；访问 0x0052bf0a |
| 95 | g_nSaveDataSize | g_BaseVFileSystem | gbVFileSystem | 0xb7348 | `push   0x8834c0` | 补成员 | int | 建议 `g_nSaveDataSize` : `int` @0xb7348；访问 0x004ce317 |
| 96 | unk_D8B4A0 | g_ScriptSystemData | ScriptSystemData | 0x188 | `mov    ecx,0xd8b4a0` | 并进已有成员 | m_mapPlayer[1] | 并进 `m_mapPlayer[1]`；访问 0x00407815（仅地址引用，目标下标按布局推定） |
| 97 | g_vRotateAxis | g_ScriptSystemData | ScriptSystemData | 0x908 | `mov    DWORD PTR ds:0xd8bc20,0x0` | 补成员 | gbVec3D | 建议 `g_vRotateAxis` : `gbVec3D` @0x908；访问 0x004245cb |
| 98 | g_iniReadBuf | g_ScriptSystemData | ScriptSystemData | 0xe94 | `push   0xd8c1ac` | 补成员 | CHAR[260] | 建议 `g_iniReadBuf` : `CHAR[260]` @0xe94；访问 0x0042fdf6 |
| 99 | g_ScriptMgrStringBuffer | g_ScriptSystemData | ScriptSystemData | 0xfa0 | `mov    ds:0xd8c2b8,al` | 补成员 | char[16] | 建议 `g_ScriptMgrStringBuffer` : `char[16]` @0xfa0；访问 0x00431f15 |
| 100 | g_nSceneScriptCount | g_ScriptSystemData | ScriptSystemData | 0x1014 | `mov    eax,ds:0xd8c32c` | 并进已有成员 | m_CmdObjArray0.m_nSize | 并进 `m_CmdObjArray0.m_nSize`；访问 0x00432237 |
| 101 | g_nRoleMoveParam | g_RoleSystemMain | RoleSystem | 0x278 | `mov    DWORD PTR ds:0xc02370,ebx` | 并进已有成员 | m_partyActor.m_pRoleObj | 并进 `m_partyActor.m_pRoleObj`；访问 0x0040921c |
| 102 | g_fScriptTimeAccum | g_RoleSystemMain | RoleSystem | 0x21f0 | `mov    ds:0xc042e8,eax` | 补成员 | float | 建议 `g_fScriptTimeAccum` : `float` @0x21f0；访问 0x0040e772 |
| 103 | FileName | g_effectLogger | Logger | 0x80 | `push   0x5d558c` | 补成员 | int | 建议 `FileName` : `int` @0x80；访问 0x004ce2ac |
| 104 | g_nTargetSlot | g_effectLogger | Logger | 0xadc | `mov    DWORD PTR ds:0x5d5fe8,ebp` | 补成员 | int | 建议 `g_nTargetSlot` : `int` @0xadc；访问 0x004ddedf |
| 105 | dword_DBA118 | g_gamefrm | UIGameFrm | 0x148 | `and    eax,0xdba118` | 补成员 | int | 建议 `dword_DBA118` : `int` @0x148；访问 0x00437b70 |
| 106 | dword_DBA2B0 | g_gamefrm | UIGameFrm | 0x2e0 | `mov    eax,ds:0xdba2b0` | 补成员 | unsigned int | 建议 `dword_DBA2B0` : `unsigned int` @0x2e0；访问 0x00428f10 |
| 107 | g_EffTableEnd | g_17A7BData | tag17A7BData | 0x20 | `cmp    ecx,0x17a7b74` | 补成员 | int | 建议 `g_EffTableEnd` : `int` @0x20；访问 0x004ce021 |
| 108 | g_nPtrArray_C04300 | g_C10Data | tagC10Data | 0x8 | `mov    DWORD PTR ds:0xc04300,0xc2153d70` | 补成员 | int | 建议 `g_nPtrArray_C04300` : `int` @0x8；访问 0x00408c78 |
| 109 | g_fCombatHalfParam | g_CombatTaskData | tagCombatTaskData | 0x8 | `fstp   DWORD PTR ds:0x17aad54` | 补成员 | int | 建议 `g_fCombatHalfParam` : `int` @0x8；访问 0x00505aac |
| 110 | g_EffEditorState | g_EffMgrData | tagEffMgrData | 0x48 | `mov    eax,0x5d4df4` | 补成员 | int | 建议 `g_EffEditorState` : `int` @0x48；访问 0x004c12cc |
| 111 | g_PlayerAttTemplate | g_PlayerAttBuffer2 | ARC_PlayerAtt | 0x300 | `push   0xabd000` | 补成员 | int | 建议 `g_PlayerAttTemplate` : `int` @0x300；访问 0x0044afb6 |
| 112 | g_pRoleSystems | g_RoleSlotBuf | RoleSystem | 0x1bc0 | `push   0xc05f60` | 补成员 | int | 建议 `g_pRoleSystems` : `int` @0x1bc0；访问 0x0040700c |
| 113 | g_nRoleSystem_58B38C | g_RoleSystemData | tagRoleSystemData | 0x12c | `mov    eax,ds:0x58b38c` | 补成员 | int | 建议 `g_nRoleSystem_58B38C` : `int` @0x12c；访问 0x004128dd |
| 114 | g_fCombatTimer | g_StageRoleData | tagStageRoleData | 0x7c | `fstp   DWORD PTR ds:0x17abcdc` | 补成员 | int | 建议 `g_fCombatTimer` : `int` @0x7c；访问 0x0050d680 |

## 3. 「补成员」建议明细（88 条）

| 全局 | owner 全局 | owner 类 | offset | 建议成员 | 类型 | 访问指令 VA |
|---|---|---|---:|---|---|---|
| g_nRoleSystem_58B38C | g_RoleSystemData | tagRoleSystemData | 0x12c | g_nRoleSystem_58B38C | `int` | 0x004128dd |
| g_EffEditorState | g_EffMgrData | tagEffMgrData | 0x48 | g_EffEditorState | `int` | 0x004c12cc |
| FileName | g_effectLogger | Logger | 0x80 | FileName | `int` | 0x004ce2ac |
| g_nTargetSlot | g_effectLogger | Logger | 0xadc | g_nTargetSlot | `int` | 0x004ddedf |
| g_nSaveDataSize | g_BaseVFileSystem | gbVFileSystem | 0xb7348 | g_nSaveDataSize | `int` | 0x004ce317 |
| g_PlayerAttBuffer | g_ScreenMode | gbBinkVideo | 0x66328 | g_PlayerAttBuffer | `ARC_PlayerAtt` | 0x00449847 |
| g_PalScriptTemplate | g_ScreenMode | gbBinkVideo | 0x7171e | g_PalScriptTemplate | `unsigned char[]` | 0x0044adf4 |
| g_PlayerAttBuffer2 | g_ScreenMode | gbBinkVideo | 0x82528 | g_PlayerAttBuffer2 | `ARC_PlayerAtt` | 0x00454eb7 |
| g_PlayerAttTemplate | g_ScreenMode | gbBinkVideo | 0x82828 | g_PlayerAttTemplate | `int` | 0x0044afb6 |
| g_PlayerAttTemplate | g_PlayerAttBuffer2 | ARC_PlayerAtt | 0x300 | g_PlayerAttTemplate | `int` | 0x0044afb6 |
| g_fScriptTimeAccum | g_RoleSystemMain | RoleSystem | 0x21f0 | g_fScriptTimeAccum | `float` | 0x0040e772 |
| g_nPtrArray_C04300 | g_C10Data | tagC10Data | 0x8 | g_nPtrArray_C04300 | `int` | 0x00408c78 |
| g_pRoleSystems | g_RoleSlotBuf | RoleSystem | 0x1bc0 | g_pRoleSystems | `int` | 0x0040700c |
| g_vRotateAxis | g_ScriptSystemData | ScriptSystemData | 0x908 | g_vRotateAxis | `gbVec3D` | 0x004245cb |
| g_iniReadBuf | g_ScriptSystemData | ScriptSystemData | 0xe94 | g_iniReadBuf | `CHAR[260]` | 0x0042fdf6 |
| g_EffTableEnd | g_17A7BData | tag17A7BData | 0x20 | g_EffTableEnd | `int` | 0x004ce021 |
| g_pCCBRoleStateArrayEnd | g_RoleSystemCombat | RoleSystem | 0x40c | g_pCCBRoleStateArrayEnd | `int` | 0x004dd6fe |
| g_fCombatHalfParam | g_CombatTaskData | tagCombatTaskData | 0x8 | g_fCombatHalfParam | `int` | 0x00505aac |
| g_fCombatTimer | g_StageRoleData | tagStageRoleData | 0x7c | g_fCombatTimer | `int` | 0x0050d680 |
| g_AISelectSkills | g_RoleSystemCombat | RoleSystem | 0x1268 | g_AISelectSkills | `int` | 0x004f640e |
| dword_800000 | g_BaseVFileSystem | gbVFileSystem | 0x33e88 | dword_800000 | `int` | 0x005421ba |
| dword_AABC04 | g_ScreenMode | gbBinkVideo | 0x7142c | dword_AABC04 | `int` | 0x00532190 |
| dword_DBA118 | g_gamefrm | UIGameFrm | 0x148 | dword_DBA118 | `int` | 0x00437b70 |
| byte_80AB19 | g_BaseVFileSystem | gbVFileSystem | 0x3e9a1 | byte_80AB19 | `int` | 0x00529b4e |
| byte_80AB20 | g_BaseVFileSystem | gbVFileSystem | 0x3e9a8 | byte_80AB20 | `int` | 0x00529a96 |
| byte_80AB21 | g_BaseVFileSystem | gbVFileSystem | 0x3e9a9 | byte_80AB21 | `int` | 0x005299b7 |
| byte_80AC01 | g_BaseVFileSystem | gbVFileSystem | 0x3ea89 | byte_80AC01 | `int` | 0x0052c1c5 |
| byte_80AC02 | g_BaseVFileSystem | gbVFileSystem | 0x3ea8a | byte_80AC02 | `int` | 0x0052c259 |
| byte_80AC07 | g_BaseVFileSystem | gbVFileSystem | 0x3ea8f | byte_80AC07 | `int` | 0x0052bf0a |
| dword_AABC03 | g_ScreenMode | gbBinkVideo | 0x7142b | dword_AABC03 | `unsigned int` | 0x00532130 |
| dword_AABEF7 | g_ScreenMode | gbBinkVideo | 0x7171f | dword_AABEF7 | `unsigned int` | 0x0044aee1 |
| byte_AABEF8 | g_ScreenMode | gbBinkVideo | 0x71720 | byte_AABEF8 | `int` | 0x0044af20 |
| byte_AABEF9 | g_ScreenMode | gbBinkVideo | 0x71721 | byte_AABEF9 | `int` | 0x0044af5f |
| byte_ABAB09 | g_ScreenMode | gbBinkVideo | 0x80331 | byte_ABAB09 | `char[5367]` | 0x0049eb21 |
| byte_ABC000 | g_ScreenMode | gbBinkVideo | 0x81828 | byte_ABC000 | `int` | 0x0048e4e0 |
| byte_ABC001 | g_ScreenMode | gbBinkVideo | 0x81829 | byte_ABC001 | `int` | 0x0048e539 |
| word_ABC002 | g_ScreenMode | gbBinkVideo | 0x8182a | word_ABC002 | `int` | 0x0048e586 |
| dword_ABC00B | g_ScreenMode | gbBinkVideo | 0x81833 | dword_ABC00B | `unsigned int` | 0x004b14a8 |
| byte_ABC00C | g_ScreenMode | gbBinkVideo | 0x81834 | byte_ABC00C | `int` | 0x0052617f |
| byte_ABC00D | g_ScreenMode | gbBinkVideo | 0x81835 | byte_ABC00D | `int` | 0x005320e2 |
| word_ABC00E | g_ScreenMode | gbBinkVideo | 0x81836 | word_ABC00E | `int` | 0x005321c7 |
| byte_ABE000 | g_ScreenMode | gbBinkVideo | 0x83828 | byte_ABE000 | `int` | 0x0047dfdf |
| byte_ABE00B | g_ScreenMode | gbBinkVideo | 0x83833 | byte_ABE00B | `int` | 0x005260e4 |
| g_pathFinder | g_palScript | PalScript | 0x488 | g_pathFinder | `AStarPathFinder` | 0x004117a0 |
| dword_C1096C | g_palScript | PalScript | 0x4 | dword_C1096C | `unsigned int` | 0x004057a7 |
| dword_C109F0 | g_palScript | PalScript | 0x88 | dword_C109F0 | `unsigned int` | 0x0041f465 |
| byte_C10A0E | g_palScript | PalScript | 0xa6 | byte_C10A0E | `char` | 0x004091c4 |
| byte_17A8EF5 | g_RoleSystemCombat | RoleSystem | 0x40d | byte_17A8EF5 | `BYTE` | 0x004dd6ea |
| byte_17A8EF6 | g_RoleSystemCombat | RoleSystem | 0x40e | byte_17A8EF6 | `BYTE` | 0x004dd6d5 |
| byte_17A8EF7 | g_RoleSystemCombat | RoleSystem | 0x40f | byte_17A8EF7 | `BYTE` | 0x004dd6c0 |
| byte_17A8EF8 | g_RoleSystemCombat | RoleSystem | 0x410 | byte_17A8EF8 | `BYTE` | 0x004dd6ac |
| dword_17A8E6C | g_RoleSystemCombat | RoleSystem | 0x384 | dword_17A8E6C | `DWORD` | 0x004db285 |
| dword_17A8E7C | g_RoleSystemCombat | RoleSystem | 0x394 | dword_17A8E7C | `DWORD` | 0x004db2ed |
| dword_17A8E88 | g_RoleSystemCombat | RoleSystem | 0x3a0 | dword_17A8E88 | `DWORD` | 0x004db337 |
| dword_17A8E8C | g_RoleSystemCombat | RoleSystem | 0x3a4 | dword_17A8E8C | `DWORD` | 0x004db33d |
| dword_17A8E94 | g_RoleSystemCombat | RoleSystem | 0x3ac | dword_17A8E94 | `DWORD` | 0x004db376 |
| dword_17A8E98 | g_RoleSystemCombat | RoleSystem | 0x3b0 | dword_17A8E98 | `DWORD` | 0x004db389 |
| dword_17A8E9C | g_RoleSystemCombat | RoleSystem | 0x3b4 | dword_17A8E9C | `DWORD` | 0x004db38f |
| dword_17A8EA0 | g_RoleSystemCombat | RoleSystem | 0x3b8 | dword_17A8EA0 | `DWORD` | 0x004db395 |
| dword_17A8EA4 | g_RoleSystemCombat | RoleSystem | 0x3bc | dword_17A8EA4 | `DWORD` | 0x004db3c4 |
| dword_17A8EDC | g_RoleSystemCombat | RoleSystem | 0x3f4 | dword_17A8EDC | `DWORD` | 0x004de4b3 |
| flt_17A8E68 | g_RoleSystemCombat | RoleSystem | 0x380 | flt_17A8E68 | `float` | 0x004db2a8 |
| g_MagicUseTimeByRole | g_RoleSystemCombat | RoleSystem | 0x3f8 | g_MagicUseTimeByRole | `int` | 0x004ddcd8 |
| g_ScriptMgrStringBuffer | g_ScriptSystemData | ScriptSystemData | 0xfa0 | g_ScriptMgrStringBuffer | `char[16]` | 0x00431f15 |
| dword_17A8E84 | g_RoleSystemCombat | RoleSystem | 0x39c | dword_17A8E84 | `unsigned int` | 0x004db324 |
| dword_17A8ED8 | g_RoleSystemCombat | RoleSystem | 0x3f0 | dword_17A8ED8 | `unsigned int` | 0x004de4a8 |
| dword_C10A1C | g_palScript | PalScript | 0xb4 | dword_C10A1C | `unsigned int` | 0x0040bb2d |
| dword_C10A20 | g_palScript | PalScript | 0xb8 | dword_C10A20 | `unsigned int` | 0x0040bb39 |
| dword_C10A28 | g_palScript | PalScript | 0xc0 | dword_C10A28 | `unsigned int` | 0x0040bb4d |
| dword_C10A38 | g_palScript | PalScript | 0xd0 | dword_C10A38 | `unsigned int` | 0x0040bb63 |
| dword_C10A48 | g_palScript | PalScript | 0xe0 | dword_C10A48 | `unsigned int` | 0x0040bb81 |
| dword_C10A4C | g_palScript | PalScript | 0xe4 | dword_C10A4C | `unsigned int` | 0x0040bb77 |
| dword_C10A50 | g_palScript | PalScript | 0xe8 | dword_C10A50 | `unsigned int` | 0x0040bb87 |
| dword_C10A88 | g_palScript | PalScript | 0x120 | dword_C10A88 | `unsigned int` | 0x0040bbdc |
| dword_C10A98 | g_palScript | PalScript | 0x130 | dword_C10A98 | `unsigned int` | 0x0040bbfa |
| dword_C10A9C | g_palScript | PalScript | 0x134 | dword_C10A9C | `unsigned int` | 0x0040bbf0 |
| dword_C10AA8 | g_palScript | PalScript | 0x140 | dword_C10AA8 | `unsigned int` | 0x0040bc20 |
| dword_C10AAC | g_palScript | PalScript | 0x144 | dword_C10AAC | `unsigned int` | 0x0040bc1a |
| dword_C10AB0 | g_palScript | PalScript | 0x148 | dword_C10AB0 | `unsigned int` | 0x0040bc26 |
| dword_C10AB8 | g_palScript | PalScript | 0x150 | dword_C10AB8 | `unsigned int` | 0x0040bc36 |
| dword_C10ABC | g_palScript | PalScript | 0x154 | dword_C10ABC | `unsigned int` | 0x0040bc30 |
| dword_C10AC0 | g_palScript | PalScript | 0x158 | dword_C10AC0 | `unsigned int` | 0x0040bc3c |
| dword_C10ACC | g_palScript | PalScript | 0x164 | dword_C10ACC | `unsigned int` | 0x0040bc46 |
| dword_C10AD0 | g_palScript | PalScript | 0x168 | dword_C10AD0 | `unsigned int` | 0x0040bc56 |
| dword_C10AE8 | g_palScript | PalScript | 0x180 | dword_C10AE8 | `unsigned int` | 0x0040bc88 |
| dword_C10AEC | g_palScript | PalScript | 0x184 | dword_C10AEC | `unsigned int` | 0x0040bc7e |
| dword_C10AF0 | g_palScript | PalScript | 0x188 | dword_C10AF0 | `unsigned int` | 0x0040bc8e |
| dword_DBA2B0 | g_gamefrm | UIGameFrm | 0x2e0 | dword_DBA2B0 | `unsigned int` | 0x00428f10 |

## 4. 「并进已有成员」（22 条）

| 全局 | owner 全局 | 偏移 | 目标成员/下标 | 访问指令 |
|---|---|---:|---|---|
| g_nRoleMoveParam | g_RoleSystemMain | 0x278 | `m_partyActor.m_pRoleObj` | `mov    DWORD PTR ds:0xc02370,ebx` |
| g_AISelectItems | g_RoleSystemCombat | 0x1168 | `m_configData[90]` | `mov    DWORD PTR [esp+0x18],0x17a9c50` |
| dword_17A8EB0 | g_RoleSystemCombat | 0x3c8 | `m_partyActor.m_dwMatMsg[1]` | `mov    ds:0x17a8eb0,eax` |
| dword_17A8EB4 | g_RoleSystemCombat | 0x3cc | `m_partyActor.m_dwMatMsg[2]` | `mov    ds:0x17a8eb4,eax` |
| dword_17A8EB8 | g_RoleSystemCombat | 0x3d0 | `m_partyActor.m_dwMatMsg[3]` | `mov    DWORD PTR ds:0x17a8eb8,ecx` |
| dword_17A8EBC | g_RoleSystemCombat | 0x3d4 | `m_partyActor.m_dwMatMsg[4]` | `mov    DWORD PTR ds:0x17a8ebc,edx` |
| dword_17A8EC0 | g_RoleSystemCombat | 0x3d8 | `m_partyActor.m_dwMatMsg[5]` | `mov    ds:0x17a8ec0,eax` |
| dword_17A8EC4 | g_RoleSystemCombat | 0x3dc | `m_partyActor.m_dwMatMsg[6]` | `mov    ds:0x17a8ec4,eax` |
| dword_17A8EC8 | g_RoleSystemCombat | 0x3e0 | `m_partyActor.m_dwMatMsg[7]` | `mov    DWORD PTR ds:0x17a8ec8,ecx` |
| dword_17A8ECC | g_RoleSystemCombat | 0x3e4 | `m_partyActor.m_dwMatMsg[8]` | `mov    DWORD PTR ds:0x17a8ecc,edx` |
| dword_17A8ED0 | g_RoleSystemCombat | 0x3e8 | `m_partyActor.m_dwMatMsg[9]` | `mov    ds:0x17a8ed0,eax` |
| dword_17A8E74 | g_RoleSystemCombat | 0x38c | `m_partyActor.m_fBlendWeight` | `mov    ds:0x17a8e74,eax` |
| dword_17A8E78 | g_RoleSystemCombat | 0x390 | `m_partyActor.m_obbox` | `mov    DWORD PTR ds:0x17a8e78,ecx` |
| dword_17A8E80 | g_RoleSystemCombat | 0x398 | `m_partyActor.m_pSelfAtt` | `mov    ds:0x17a8e80,eax` |
| dword_17A8E90 | g_RoleSystemCombat | 0x3a8 | `m_partyActor.m_pParticleData` | `mov    ds:0x17a8e90,eax` |
| dword_17A8EA8 | g_RoleSystemCombat | 0x3c0 | `m_partyActor.m_fAnimDelta` | `mov    DWORD PTR ds:0x17a8ea8,ecx` |
| dword_17A8EAC | g_RoleSystemCombat | 0x3c4 | `m_partyActor.m_dwMatMsg[0]` | `mov    DWORD PTR ds:0x17a8eac,edx` |
| dword_C10A70 | g_palScript | 0x108 | `m_WaitObjList.m_nSize` | `mov    DWORD PTR ds:0xc10a70,0x142` |
| dword_C10A78 | g_palScript | 0x110 | `m_WaitObjList.m_nGrowBy` | `mov    DWORD PTR ds:0xc10a78,ecx` |
| g_nSceneScriptCount | g_ScriptSystemData | 0x1014 | `m_CmdObjArray0.m_nSize` | `mov    eax,ds:0xd8c32c` |
| unk_17A9B50 | g_RoleSystemCombat | 0x1068 | `m_configData[26]` | `push   0x17a9b50（仅地址引用，下标按布局推定）` |
| unk_D8B4A0 | g_ScriptSystemData | 0x188 | `m_mapPlayer[1]` | `mov    ecx,0xd8b4a0（仅地址引用，下标按布局推定）` |

注：`unk_17A9B50`/`unk_D8B4A0` 的引用是 `push 0x17a9b50`（0x004F929C）/`mov ecx,0xd8b4a0`（0x00407815），只证明地址被引用，不是类型化成员读写；其 `m_configData[26]`/`m_mapPlayer[1]` 下标是布局推定。

## 5. 「不可建模」（4 条）

| 全局 | owner 全局 | 偏移 | 原因 |
|---|---|---:|---|
| byte_80AC03 | g_BaseVFileSystem | 0x3ea8b | 全库无访问；4 个相邻单字节别名（0x80AC03–06）只暴露地址，无类型/读写证据 |
| byte_80AC04 | g_BaseVFileSystem | 0x3ea8c | 全库无访问；4 个相邻单字节别名（0x80AC03–06）只暴露地址，无类型/读写证据 |
| byte_80AC05 | g_BaseVFileSystem | 0x3ea8d | 全库无访问；4 个相邻单字节别名（0x80AC03–06）只暴露地址，无类型/读写证据 |
| byte_80AC06 | g_BaseVFileSystem | 0x3ea8e | 全库无访问；4 个相邻单字节别名（0x80AC03–06）只暴露地址，无类型/读写证据 |

## 6. 只读声明

本卡未改 `data/annotations/`、未跑 codegen/probe。`git status --porcelain` 中本卡唯一新增为本文；`M globals.json`、`thirdparty/*`、`?? check-warn-name-drift.md` 等为开工前/他人改动。
