# 全局≡结构体成员别名候选普查（只读）

生成于 2026-12-03，对象：`data/annotations/globals.json`（2435 条）与 `asm/pal3/ida_structs.json`（结构体布局）。本卡未改任何注解、未跑 codegen/probe/match。

## §1 候选来源与区间算法

1. 实例集合：`globals.json` 中 `type` 恰好是 `ida_structs.json` 的键且该结构体有 `size` 的 45 条全局（如 `g_RoleSystemData`、`g_palScript`、`g_UIGameFrm`）。
2. 对每个全局 G，按地址找第一个满足 `base < G.va < base+size` 的实例；要求严格大于 base（同址基址是实例自己，不是别名）。
3. 偏移 `off = G.va - base`；在实例 `data_members` 中找 `offset==off` 的成员（exact），否则取 `offset<=off` 的最后一个成员（inside）。
4. 档位规则：
   - **A**：exact 且成员类型与全局类型逐字相同；
   - **B**：在实例内但 exact 类型不同，或落在成员内部/空洞，需要再分解视图；
   - **C**：owner 本身是已知字符串池 `stru_5D550C`、或 owner 声明尺寸与内部独立结构体实例重叠（`g_ScreenMode` 的 1.8MB gbBinkVideo）、或该全局本身是另一个结构体实例（独立对象）。

## §2 总数

| 档位 | 计数 |
|---|---|
| A | 10 |
| B | 349 |
| C | 27 |
| 合计 | 386 |

候选总数 386 = A 10 + B 349 + C 27。

## §3 A 档（同址且类型一致）计数与 top10

A 档全部 10 条，按命中成员跨度降序 top10：

| 全局VA | 名字 | 类型 | 大小 | owner | 偏移 | 命中成员 | 档位 | 证据 |
|---|---|---|---|---|---|---|---|---|
| 0x017AA450 | dword_17AA450 | int | 4 | g_RoleSystemCombat (RoleSystem) | +0x1968 | dword_17AA450 | A | ida_structs:RoleSystem.data_members @0x1968 = dword_17AA450:int |
| 0x00D8BBC0 | flt_D8BBC0 | float | 4 | g_ScriptSystemData (ScriptSystemData) | +0x8A8 | m_fTimerA | A | ida_structs:ScriptSystemData.data_members @0x8A8 = m_fTimerA:float |
| 0x00D8BEF0 | flt_D8BEF0 | float | 4 | g_ScriptSystemData (ScriptSystemData) | +0xBD8 | m_fTimerB | A | ida_structs:ScriptSystemData.data_members @0xBD8 = m_fTimerB:float |
| 0x00C0436C | g_pRoleTeam1_Capacity | int | 4 | g_RoleTeamArray (Array) | +0xC | m_nCapacity | A | ida_structs:Array.data_members @0xC = m_nCapacity:int |
| 0x00C04374 | g_nSceneMode | int | 4 | g_nSceneFlags (Array) | +0x4 | m_nSize | A | ida_structs:Array.data_members @0x4 = m_nSize:int |
| 0x00C0437C | g_nPAL3_C0437C | int | 4 | g_nSceneFlags (Array) | +0xC | m_nCapacity | A | ida_structs:Array.data_members @0xC = m_nCapacity:int |
| 0x00C04384 | g_nSceneState_0 | int | 4 | g_SceneArray (Array) | +0x4 | m_nSize | A | ida_structs:Array.data_members @0x4 = m_nSize:int |
| 0x00C0438C | g_pSceneArrayEnd | int | 4 | g_SceneArray (Array) | +0xC | m_nCapacity | A | ida_structs:Array.data_members @0xC = m_nCapacity:int |
| 0x00DBA134 | unk_DBA134 | int | 4 | g_gamefrm (UIGameFrm) | +0x164 | m_nSaveSlot | A | ida_structs:UIGameFrm.data_members @0x164 = m_nSaveSlot:int |
| 0x00DBA25C | byte_DBA25C | char | 1 | g_gamefrm (UIGameFrm) | +0x28C | m_bSceneLoaded | A | ida_structs:UIGameFrm.data_members @0x28C = m_bSceneLoaded:char |

### §3.1 两条 A 档字段写指令原文

- `byte_DBA25C` / owner `UIGameFrm` +0x28C / 成员 `m_bSceneLoaded:char`：
  `0x44F72B  c6 85 8c 02 00 00 01   mov BYTE PTR [ebp+0x28c],0x1`（UIGameFrm method @0x44F610）
  `0x44F74B  c6 85 8c 02 00 00 00   mov BYTE PTR [ebp+0x28c],0x0`（同函数）
- `g_nSceneMode` / owner `Array` +0x4 / 成员 `m_nSize:int`（Array 包装在 0xC04370）：
  `0x410976  89 46 04   mov DWORD PTR [esi+0x4],eax`（Array method @0x410960）
  同一指令也被 `g_nSceneState_0`（同址 +0x4 的另一个全局名）命中。

## §4 B 档 top10（视图待分解）

B 档全部 349 条，按成员跨度降序 top10：

| 全局VA | 名字 | 类型 | 大小 | owner | 偏移 | 命中成员 | 档位 | 证据 |
|---|---|---|---|---|---|---|---|---|
| 0x008834C0 | g_nSaveDataSize | int | 4 | g_BaseVFileSystem (gbVFileSystem) | +0xB7348 | m_cpk | B | inside member m_cpk:CPK span +0x18..+0xE01D4 |
| 0x00800000 | dword_800000 | int | 4 | g_BaseVFileSystem (gbVFileSystem) | +0x33E88 | m_cpk | B | inside member m_cpk:CPK span +0x18..+0xE01D4 |
| 0x0080AB19 | byte_80AB19 | int | 4 | g_BaseVFileSystem (gbVFileSystem) | +0x3E9A1 | m_cpk | B | inside member m_cpk:CPK span +0x18..+0xE01D4 |
| 0x0080AB20 | byte_80AB20 | int | 4 | g_BaseVFileSystem (gbVFileSystem) | +0x3E9A8 | m_cpk | B | inside member m_cpk:CPK span +0x18..+0xE01D4 |
| 0x0080AB21 | byte_80AB21 | int | 4 | g_BaseVFileSystem (gbVFileSystem) | +0x3E9A9 | m_cpk | B | inside member m_cpk:CPK span +0x18..+0xE01D4 |
| 0x0080AC01 | byte_80AC01 | int | 4 | g_BaseVFileSystem (gbVFileSystem) | +0x3EA89 | m_cpk | B | inside member m_cpk:CPK span +0x18..+0xE01D4 |
| 0x0080AC02 | byte_80AC02 | int | 4 | g_BaseVFileSystem (gbVFileSystem) | +0x3EA8A | m_cpk | B | inside member m_cpk:CPK span +0x18..+0xE01D4 |
| 0x0080AC03 | byte_80AC03 | int | 4 | g_BaseVFileSystem (gbVFileSystem) | +0x3EA8B | m_cpk | B | inside member m_cpk:CPK span +0x18..+0xE01D4 |
| 0x0080AC04 | byte_80AC04 | int | 4 | g_BaseVFileSystem (gbVFileSystem) | +0x3EA8C | m_cpk | B | inside member m_cpk:CPK span +0x18..+0xE01D4 |
| 0x0080AC05 | byte_80AC05 | int | 4 | g_BaseVFileSystem (gbVFileSystem) | +0x3EA8D | m_cpk | B | inside member m_cpk:CPK span +0x18..+0xE01D4 |

## §5 C 档判例

C 档共 27 条。前 12 条：

| 全局VA | 名字 | 类型 | 大小 | owner | 偏移 | 命中成员 | 档位 | 证据 |
|---|---|---|---|---|---|---|---|---|
| 0x005D558C | FileName | int | 4 | stru_5D550C (Logger) | +0x80 | m_callbacks | C | C: owner stru_5D550C 是字符串池，不是结构体实例 |
| 0x005D5FE8 | g_nTargetSlot | int | 4 | stru_5D550C (Logger) | +0xADC | m_callbacks | C | C: owner stru_5D550C 是字符串池，不是结构体实例 |
| 0x00AA0B00 | g_PlayerAttBuffer | ARC_PlayerAtt | 1412 | g_ScreenMode (gbBinkVideo) | +0x66328 | m_Cpk | C | C: owner gbBinkVideo(1,835,912B) 与内部独立实例重叠，尺寸/归属可疑 |
| 0x00AABEF6 | g_PalScriptTemplate | unsigned char[] | ? | g_ScreenMode (gbBinkVideo) | +0x7171E | m_Cpk | C | C: owner gbBinkVideo(1,835,912B) 与内部独立实例重叠，尺寸/归属可疑 |
| 0x00ABCD00 | g_PlayerAttBuffer2 | ARC_PlayerAtt | 1412 | g_ScreenMode (gbBinkVideo) | +0x82528 | m_Cpk | C | C: owner gbBinkVideo(1,835,912B) 与内部独立实例重叠，尺寸/归属可疑 |
| 0x00ABD000 | g_PlayerAttTemplate | int | 4 | g_ScreenMode (gbBinkVideo) | +0x82828 | m_Cpk | C | C: owner gbBinkVideo(1,835,912B) 与内部独立实例重叠，尺寸/归属可疑 |
| 0x00D8BC20 | g_vRotateAxis | gbVec3D | 12 | g_ScriptSystemData (ScriptSystemData) | +0x908 | m_nTodo_900 | C | C: 该地址本身是另一结构体全局实例（独立对象），不构成 owner 成员视图 |
| 0x00DBA260 | g_UIListBoxDlg | UIListBox | 72 | g_gamefrm (UIGameFrm) | +0x290 | m_bAnimLoop | C | C: 该地址本身是另一结构体全局实例（独立对象），不构成 owner 成员视图 |
| 0x00DBAF10 | g_UISceneMapDlg | UISceneMap | 1108 | g_gamefrm (UIGameFrm) | +0xF40 | m_SceneMap | C | C: 该地址本身是另一结构体全局实例（独立对象），不构成 owner 成员视图 |
| 0x00DBB364 | g_CCBEditorInst | CCBEditor | 9624 | g_gamefrm (UIGameFrm) | +0x1394 | m_pDialog | C | C: 该地址本身是另一结构体全局实例（独立对象），不构成 owner 成员视图 |
| 0x00AABC04 | dword_AABC04 | int | 4 | g_ScreenMode (gbBinkVideo) | +0x7142C | m_Cpk | C | C: owner gbBinkVideo(1,835,912B) 与内部独立实例重叠，尺寸/归属可疑 |
| 0x00AABC03 | dword_AABC03 | unsigned int | 4 | g_ScreenMode (gbBinkVideo) | +0x7142B | m_Cpk | C | C: owner gbBinkVideo(1,835,912B) 与内部独立实例重叠，尺寸/归属可疑 |

### §5.1 两个 C 档判例说明
- `FileName` @0x5D558C / `g_nTargetSlot` @0x5D5FE8：owner `stru_5D550C` 的 6360B 区间已由既往普查证明是字符串/日志池（含 `D:\Proje…` 等文本），不是 `Logger` 结构体实例。
- `g_PlayerAttBuffer` @0xAA0B00、`g_PlayerAttBuffer2` @0xABCD00：它们本身是 `ARC_PlayerAtt` 结构体实例（1412B）；被 `g_ScreenMode` 声明的 1,835,912B `gbBinkVideo` 区间覆盖，两个独立实例同处一区间，说明 owner 尺寸/归属可疑，不能归为 owner 成员。

## §6 完整候选表（386 行）

| 全局VA | 名字 | 类型 | 大小 | owner | 偏移 | 命中成员 | 档位 | 证据 |
|---|---|---|---|---|---|---|---|---|
| 0x00C0436C | g_pRoleTeam1_Capacity | int | 4 | g_RoleTeamArray (Array) | +0xC | m_nCapacity | A | ida_structs:Array.data_members @0xC = m_nCapacity:int |
| 0x00C04374 | g_nSceneMode | int | 4 | g_nSceneFlags (Array) | +0x4 | m_nSize | A | ida_structs:Array.data_members @0x4 = m_nSize:int |
| 0x00C0437C | g_nPAL3_C0437C | int | 4 | g_nSceneFlags (Array) | +0xC | m_nCapacity | A | ida_structs:Array.data_members @0xC = m_nCapacity:int |
| 0x00C04384 | g_nSceneState_0 | int | 4 | g_SceneArray (Array) | +0x4 | m_nSize | A | ida_structs:Array.data_members @0x4 = m_nSize:int |
| 0x00C0438C | g_pSceneArrayEnd | int | 4 | g_SceneArray (Array) | +0xC | m_nCapacity | A | ida_structs:Array.data_members @0xC = m_nCapacity:int |
| 0x00D8BBC0 | flt_D8BBC0 | float | 4 | g_ScriptSystemData (ScriptSystemData) | +0x8A8 | m_fTimerA | A | ida_structs:ScriptSystemData.data_members @0x8A8 = m_fTimerA:float |
| 0x00D8BEF0 | flt_D8BEF0 | float | 4 | g_ScriptSystemData (ScriptSystemData) | +0xBD8 | m_fTimerB | A | ida_structs:ScriptSystemData.data_members @0xBD8 = m_fTimerB:float |
| 0x00DBA134 | unk_DBA134 | int | 4 | g_gamefrm (UIGameFrm) | +0x164 | m_nSaveSlot | A | ida_structs:UIGameFrm.data_members @0x164 = m_nSaveSlot:int |
| 0x00DBA25C | byte_DBA25C | char | 1 | g_gamefrm (UIGameFrm) | +0x28C | m_bSceneLoaded | A | ida_structs:UIGameFrm.data_members @0x28C = m_bSceneLoaded:char |
| 0x017AA450 | dword_17AA450 | int | 4 | g_RoleSystemCombat (RoleSystem) | +0x1968 | dword_17AA450 | A | ida_structs:RoleSystem.data_members @0x1968 = dword_17AA450:int |
| 0x0058B38C | g_nRoleSystem_58B38C | int | 4 | g_RoleSystemData (tagRoleSystemData) | +0x12C | _todo_118 | B | inside member _todo_118:float span +0x118..+0x154 |
| 0x005D4DF4 | g_EffEditorState | int | 4 | g_EffMgrData (tagEffMgrData) | +0x48 | _tail_000 | B | inside member _tail_000:char[1500] span +0x0..+0x5DC |
| 0x00800000 | dword_800000 | int | 4 | g_BaseVFileSystem (gbVFileSystem) | +0x33E88 | m_cpk | B | inside member m_cpk:CPK span +0x18..+0xE01D4 |
| 0x0080AB19 | byte_80AB19 | int | 4 | g_BaseVFileSystem (gbVFileSystem) | +0x3E9A1 | m_cpk | B | inside member m_cpk:CPK span +0x18..+0xE01D4 |
| 0x0080AB20 | byte_80AB20 | int | 4 | g_BaseVFileSystem (gbVFileSystem) | +0x3E9A8 | m_cpk | B | inside member m_cpk:CPK span +0x18..+0xE01D4 |
| 0x0080AB21 | byte_80AB21 | int | 4 | g_BaseVFileSystem (gbVFileSystem) | +0x3E9A9 | m_cpk | B | inside member m_cpk:CPK span +0x18..+0xE01D4 |
| 0x0080AC01 | byte_80AC01 | int | 4 | g_BaseVFileSystem (gbVFileSystem) | +0x3EA89 | m_cpk | B | inside member m_cpk:CPK span +0x18..+0xE01D4 |
| 0x0080AC02 | byte_80AC02 | int | 4 | g_BaseVFileSystem (gbVFileSystem) | +0x3EA8A | m_cpk | B | inside member m_cpk:CPK span +0x18..+0xE01D4 |
| 0x0080AC03 | byte_80AC03 | int | 4 | g_BaseVFileSystem (gbVFileSystem) | +0x3EA8B | m_cpk | B | inside member m_cpk:CPK span +0x18..+0xE01D4 |
| 0x0080AC04 | byte_80AC04 | int | 4 | g_BaseVFileSystem (gbVFileSystem) | +0x3EA8C | m_cpk | B | inside member m_cpk:CPK span +0x18..+0xE01D4 |
| 0x0080AC05 | byte_80AC05 | int | 4 | g_BaseVFileSystem (gbVFileSystem) | +0x3EA8D | m_cpk | B | inside member m_cpk:CPK span +0x18..+0xE01D4 |
| 0x0080AC06 | byte_80AC06 | int | 4 | g_BaseVFileSystem (gbVFileSystem) | +0x3EA8E | m_cpk | B | inside member m_cpk:CPK span +0x18..+0xE01D4 |
| 0x0080AC07 | byte_80AC07 | int | 4 | g_BaseVFileSystem (gbVFileSystem) | +0x3EA8F | m_cpk | B | inside member m_cpk:CPK span +0x18..+0xE01D4 |
| 0x008834C0 | g_nSaveDataSize | int | 4 | g_BaseVFileSystem (gbVFileSystem) | +0xB7348 | m_cpk | B | inside member m_cpk:CPK span +0x18..+0xE01D4 |
| 0x00C02370 | g_nRoleMoveParam | int | 4 | g_RoleSystemMain (RoleSystem) | +0x278 | m_partyActor | B | inside member m_partyActor:Actor span +0x1A8..+0x4DC |
| 0x00C042E8 | g_fScriptTimeAccum | float | 4 | g_RoleSystemMain (RoleSystem) | +0x21F0 | dword_17AA450 | B | inside member dword_17AA450:int span +0x1968..+0x21F4 |
| 0x00C04300 | g_nPtrArray_C04300 | int | 4 | g_C10Data (tagC10Data) | +0x8 | m_nEffParamBase | B | inside member m_nEffParamBase:int[2] span +0x0..+0xC |
| 0x00C04364 | arr | skip | ? | g_RoleTeamArray (Array) | +0x4 | m_nSize | B | exact-start 但类型不同: member m_nSize:int vs global skip |
| 0x00C04368 | None | skip | ? | g_RoleTeamArray (Array) | +0x8 | m_pData | B | exact-start 但类型不同: member m_pData:char * vs global skip |
| 0x00C04378 | None | skip | ? | g_nSceneFlags (Array) | +0x8 | m_pData | B | exact-start 但类型不同: member m_pData:char * vs global skip |
| 0x00C04388 | g_nSceneType | int | 4 | g_SceneArray (Array) | +0x8 | m_pData | B | exact-start 但类型不同: member m_pData:char * vs global int |
| 0x00C04394 | pElem | skip | ? | g_SceneArray2 (Array) | +0x4 | m_nSize | B | exact-start 但类型不同: member m_nSize:int vs global skip |
| 0x00C04398 | None | skip | ? | g_SceneArray2 (Array) | +0x8 | m_pData | B | exact-start 但类型不同: member m_pData:char * vs global skip |
| 0x00C0439C | g_pSceneArrayEnd2 | int * | 4 | g_SceneArray2 (Array) | +0xC | m_nCapacity | B | exact-start 但类型不同: member m_nCapacity:int vs global int * |
| 0x00C04920 | None | skip | ? | g_RoleSlotBuf (RoleSystem) | +0x580 | m_nAnimCopy3 | B | exact-start 但类型不同: member m_nAnimCopy3:int vs global skip |
| 0x00C057EC | None | skip | ? | g_RoleSlotBuf (RoleSystem) | +0x144C | m_teamData3 | B | inside member m_teamData3:int[29] span +0x1290..+0x1968 |
| 0x00C05F60 | g_pRoleSystems | int | 4 | g_RoleSlotBuf (RoleSystem) | +0x1BC0 | dword_17AA450 | B | inside member dword_17AA450:int span +0x1968..+0x21F4 |
| 0x00C061D8 | g_nUnk61D8 | int | 4 | g_RoleSlotBuf (RoleSystem) | +0x1E38 | dword_17AA450 | B | inside member dword_17AA450:int span +0x1968..+0x21F4 |
| 0x00C1096C | dword_C1096C | unsigned int | 4 | g_palScript (PalScript) | +0x4 | (none) | B | off=0x4 小于首个成员偏移，落在实例头部空洞 |
| 0x00C109F0 | dword_C109F0 | unsigned int | 4 | g_palScript (PalScript) | +0x88 | m_nTodo_04C | B | inside member m_nTodo_04C:_BYTE[68] span +0x4C..+0x90 |
| 0x00C10A08 | dword_C10A08 | unsigned int | 4 | g_palScript (PalScript) | +0xA0 | m_nAnimState | B | exact-start 但类型不同: member m_nAnimState:int vs global unsigned int |
| 0x00C10A0E | byte_C10A0E | char | 1 | g_palScript (PalScript) | +0xA6 | m_nSnowParticles | B | inside member m_nSnowParticles:int span +0xA4..+0xA8 |
| 0x00C10A10 | dword_C10A10 | unsigned int | 4 | g_palScript (PalScript) | +0xA8 | m_nItemCheck | B | exact-start 但类型不同: member m_nItemCheck:int vs global unsigned int |
| 0x00C10A18 | dword_C10A18 | unsigned int | 4 | g_palScript (PalScript) | +0xB0 | m_RoleEmoteData | B | exact-start 但类型不同: member m_RoleEmoteData:int vs global unsigned int |
| 0x00C10A1C | dword_C10A1C | unsigned int | 4 | g_palScript (PalScript) | +0xB4 | m_RoleEmoteData | B | inside member m_RoleEmoteData:int span +0xB0..+0xC4 |
| 0x00C10A20 | dword_C10A20 | unsigned int | 4 | g_palScript (PalScript) | +0xB8 | m_RoleEmoteData | B | inside member m_RoleEmoteData:int span +0xB0..+0xC4 |
| 0x00C10A28 | dword_C10A28 | unsigned int | 4 | g_palScript (PalScript) | +0xC0 | m_RoleEmoteData | B | inside member m_RoleEmoteData:int span +0xB0..+0xC4 |
| 0x00C10A2C | dword_C10A2C | unsigned int | 4 | g_palScript (PalScript) | +0xC4 | m_pTexture | B | exact-start 但类型不同: member m_pTexture:gbTexture * vs global unsigned int |
| 0x00C10A30 | dword_C10A30 | unsigned int | 4 | g_palScript (PalScript) | +0xC8 | m_pTextureInfo | B | exact-start 但类型不同: member m_pTextureInfo:_PlugInfo * vs global unsigned int |
| 0x00C10A38 | dword_C10A38 | unsigned int | 4 | g_palScript (PalScript) | +0xD0 | m_pTextureInfo | B | inside member m_pTextureInfo:_PlugInfo * span +0xC8..+0xD4 |
| 0x00C10A3C | dword_C10A3C | unsigned int | 4 | g_palScript (PalScript) | +0xD4 | m_RoleEmoteSub | B | exact-start 但类型不同: member m_RoleEmoteSub:int vs global unsigned int |
| 0x00C10A40 | dword_C10A40 | unsigned int | 4 | g_palScript (PalScript) | +0xD8 | m_nTodo_0D8 | B | exact-start 但类型不同: member m_nTodo_0D8:int vs global unsigned int |
| 0x00C10A48 | dword_C10A48 | unsigned int | 4 | g_palScript (PalScript) | +0xE0 | m_nRoleCount | B | inside member m_nRoleCount:int span +0xDC..+0xEC |
| 0x00C10A4C | dword_C10A4C | unsigned int | 4 | g_palScript (PalScript) | +0xE4 | m_nRoleCount | B | inside member m_nRoleCount:int span +0xDC..+0xEC |
| 0x00C10A50 | dword_C10A50 | unsigned int | 4 | g_palScript (PalScript) | +0xE8 | m_nRoleCount | B | inside member m_nRoleCount:int span +0xDC..+0xEC |
| 0x00C10A58 | dword_C10A58 | unsigned int | 4 | g_palScript (PalScript) | +0xF0 | m_bCamActive | B | exact-start 但类型不同: member m_bCamActive:unsigned char vs global unsigned int |
| 0x00C10A5C | dword_C10A5C | unsigned int | 4 | g_palScript (PalScript) | +0xF4 | m_bSoundType | B | exact-start 但类型不同: member m_bSoundType:unsigned char vs global unsigned int |
| 0x00C10A60 | dword_C10A60 | unsigned int | 4 | g_palScript (PalScript) | +0xF8 | m_fCamScale | B | exact-start 但类型不同: member m_fCamScale:float vs global unsigned int |
| 0x00C10A68 | dword_C10A68 | unsigned int | 4 | g_palScript (PalScript) | +0x100 | m_nUpdateState | B | exact-start 但类型不同: member m_nUpdateState:int vs global unsigned int |
| 0x00C10A6C | dword_C10A6C | unsigned int | 4 | g_palScript (PalScript) | +0x104 | m_WaitObjList | B | exact-start 但类型不同: member m_WaitObjList:PtrArray vs global unsigned int |
| 0x00C10A70 | dword_C10A70 | unsigned int | 4 | g_palScript (PalScript) | +0x108 | m_WaitObjList | B | inside member m_WaitObjList:PtrArray span +0x104..+0x114 |
| 0x00C10A78 | dword_C10A78 | unsigned int | 4 | g_palScript (PalScript) | +0x110 | m_WaitObjList | B | inside member m_WaitObjList:PtrArray span +0x104..+0x114 |
| 0x00C10A7C | dword_C10A7C | unsigned int | 4 | g_palScript (PalScript) | +0x114 | m_fRenderScaleX | B | exact-start 但类型不同: member m_fRenderScaleX:float vs global unsigned int |
| 0x00C10A80 | dword_C10A80 | unsigned int | 4 | g_palScript (PalScript) | +0x118 | m_fScaleY | B | exact-start 但类型不同: member m_fScaleY:float vs global unsigned int |
| 0x00C10A88 | dword_C10A88 | unsigned int | 4 | g_palScript (PalScript) | +0x120 | m_fScaleZ | B | inside member m_fScaleZ:float span +0x11C..+0x124 |
| 0x00C10A8C | dword_C10A8C | unsigned int | 4 | g_palScript (PalScript) | +0x124 | m_fInterval | B | exact-start 但类型不同: member m_fInterval:float vs global unsigned int |
| 0x00C10A90 | dword_C10A90 | unsigned int | 4 | g_palScript (PalScript) | +0x128 | m_fElapsed | B | exact-start 但类型不同: member m_fElapsed:float vs global unsigned int |
| 0x00C10A98 | dword_C10A98 | unsigned int | 4 | g_palScript (PalScript) | +0x130 | m_fElapsed | B | inside member m_fElapsed:float span +0x128..+0x138 |
| 0x00C10A9C | dword_C10A9C | unsigned int | 4 | g_palScript (PalScript) | +0x134 | m_fElapsed | B | inside member m_fElapsed:float span +0x128..+0x138 |
| 0x00C10AA0 | dword_C10AA0 | unsigned int | 4 | g_palScript (PalScript) | +0x138 | m_nTodo_138 | B | exact-start 但类型不同: member m_nTodo_138:int vs global unsigned int |
| 0x00C10AA8 | dword_C10AA8 | unsigned int | 4 | g_palScript (PalScript) | +0x140 | m_nTodo_138 | B | inside member m_nTodo_138:int span +0x138..+0x14C |
| 0x00C10AAC | dword_C10AAC | unsigned int | 4 | g_palScript (PalScript) | +0x144 | m_nTodo_138 | B | inside member m_nTodo_138:int span +0x138..+0x14C |
| 0x00C10AB0 | dword_C10AB0 | unsigned int | 4 | g_palScript (PalScript) | +0x148 | m_nTodo_138 | B | inside member m_nTodo_138:int span +0x138..+0x14C |
| 0x00C10AB8 | dword_C10AB8 | unsigned int | 4 | g_palScript (PalScript) | +0x150 | m_nScriptCount | B | inside member m_nScriptCount:int span +0x14C..+0x160 |
| 0x00C10ABC | dword_C10ABC | unsigned int | 4 | g_palScript (PalScript) | +0x154 | m_nScriptCount | B | inside member m_nScriptCount:int span +0x14C..+0x160 |
| 0x00C10AC0 | dword_C10AC0 | unsigned int | 4 | g_palScript (PalScript) | +0x158 | m_nScriptCount | B | inside member m_nScriptCount:int span +0x14C..+0x160 |
| 0x00C10AC8 | dword_C10AC8 | unsigned int | 4 | g_palScript (PalScript) | +0x160 | m_EncampConfig | B | exact-start 但类型不同: member m_EncampConfig:int vs global unsigned int |
| 0x00C10ACC | dword_C10ACC | unsigned int | 4 | g_palScript (PalScript) | +0x164 | m_EncampConfig | B | inside member m_EncampConfig:int span +0x160..+0x170 |
| 0x00C10AD0 | dword_C10AD0 | unsigned int | 4 | g_palScript (PalScript) | +0x168 | m_EncampConfig | B | inside member m_EncampConfig:int span +0x160..+0x170 |
| 0x00C10AD8 | dword_C10AD8 | unsigned int | 4 | g_palScript (PalScript) | +0x170 | m_nRepeatCount | B | exact-start 但类型不同: member m_nRepeatCount:int vs global unsigned int |
| 0x00C10ADC | dword_C10ADC | unsigned int | 4 | g_palScript (PalScript) | +0x174 | m_nMaxRepeats | B | exact-start 但类型不同: member m_nMaxRepeats:int vs global unsigned int |
| 0x00C10AE0 | dword_C10AE0 | unsigned int | 4 | g_palScript (PalScript) | +0x178 | m_nCycleCount | B | exact-start 但类型不同: member m_nCycleCount:int vs global unsigned int |
| 0x00C10AE8 | dword_C10AE8 | unsigned int | 4 | g_palScript (PalScript) | +0x180 | m_nMaxCycles | B | inside member m_nMaxCycles:int span +0x17C..+0x18C |
| 0x00C10AEC | dword_C10AEC | unsigned int | 4 | g_palScript (PalScript) | +0x184 | m_nMaxCycles | B | inside member m_nMaxCycles:int span +0x17C..+0x18C |
| 0x00C10AF0 | dword_C10AF0 | unsigned int | 4 | g_palScript (PalScript) | +0x188 | m_nMaxCycles | B | inside member m_nMaxCycles:int span +0x17C..+0x18C |
| 0x00C10AF8 | dword_C10AF8 | unsigned int | 4 | g_palScript (PalScript) | +0x190 | m_RoleSlotArray | B | inside member m_RoleSlotArray:_inline_PalScript_m_RoleSlotArray span +0x18C..+0x510 |
| 0x00C10AFC | dword_C10AFC | unsigned int | 4 | g_palScript (PalScript) | +0x194 | m_RoleSlotArray | B | inside member m_RoleSlotArray:_inline_PalScript_m_RoleSlotArray span +0x18C..+0x510 |
| 0x00C10B00 | dword_C10B00 | unsigned int | 4 | g_palScript (PalScript) | +0x198 | m_RoleSlotArray | B | inside member m_RoleSlotArray:_inline_PalScript_m_RoleSlotArray span +0x18C..+0x510 |
| 0x00C10B08 | dword_C10B08 | unsigned int | 4 | g_palScript (PalScript) | +0x1A0 | m_RoleSlotArray | B | inside member m_RoleSlotArray:_inline_PalScript_m_RoleSlotArray span +0x18C..+0x510 |
| 0x00C10B0C | dword_C10B0C | unsigned int | 4 | g_palScript (PalScript) | +0x1A4 | m_RoleSlotArray | B | inside member m_RoleSlotArray:_inline_PalScript_m_RoleSlotArray span +0x18C..+0x510 |
| 0x00C10B10 | dword_C10B10 | unsigned int | 4 | g_palScript (PalScript) | +0x1A8 | m_RoleSlotArray | B | inside member m_RoleSlotArray:_inline_PalScript_m_RoleSlotArray span +0x18C..+0x510 |
| 0x00C10B18 | dword_C10B18 | unsigned int | 4 | g_palScript (PalScript) | +0x1B0 | m_RoleSlotArray | B | inside member m_RoleSlotArray:_inline_PalScript_m_RoleSlotArray span +0x18C..+0x510 |
| 0x00C10B1C | dword_C10B1C | unsigned int | 4 | g_palScript (PalScript) | +0x1B4 | m_RoleSlotArray | B | inside member m_RoleSlotArray:_inline_PalScript_m_RoleSlotArray span +0x18C..+0x510 |
| 0x00C10B20 | dword_C10B20 | unsigned int | 4 | g_palScript (PalScript) | +0x1B8 | m_RoleSlotArray | B | inside member m_RoleSlotArray:_inline_PalScript_m_RoleSlotArray span +0x18C..+0x510 |
| 0x00C10B28 | dword_C10B28 | unsigned int | 4 | g_palScript (PalScript) | +0x1C0 | m_RoleSlotArray | B | inside member m_RoleSlotArray:_inline_PalScript_m_RoleSlotArray span +0x18C..+0x510 |
| 0x00C10B2C | dword_C10B2C | unsigned int | 4 | g_palScript (PalScript) | +0x1C4 | m_RoleSlotArray | B | inside member m_RoleSlotArray:_inline_PalScript_m_RoleSlotArray span +0x18C..+0x510 |
| 0x00C10B30 | dword_C10B30 | unsigned int | 4 | g_palScript (PalScript) | +0x1C8 | m_RoleSlotArray | B | inside member m_RoleSlotArray:_inline_PalScript_m_RoleSlotArray span +0x18C..+0x510 |
| 0x00C10B38 | dword_C10B38 | unsigned int | 4 | g_palScript (PalScript) | +0x1D0 | m_RoleSlotArray | B | inside member m_RoleSlotArray:_inline_PalScript_m_RoleSlotArray span +0x18C..+0x510 |
| 0x00C10B3C | dword_C10B3C | unsigned int | 4 | g_palScript (PalScript) | +0x1D4 | m_RoleSlotArray | B | inside member m_RoleSlotArray:_inline_PalScript_m_RoleSlotArray span +0x18C..+0x510 |
| 0x00C10B40 | dword_C10B40 | unsigned int | 4 | g_palScript (PalScript) | +0x1D8 | m_RoleSlotArray | B | inside member m_RoleSlotArray:_inline_PalScript_m_RoleSlotArray span +0x18C..+0x510 |
| 0x00C10B48 | dword_C10B48 | unsigned int | 4 | g_palScript (PalScript) | +0x1E0 | m_RoleSlotArray | B | inside member m_RoleSlotArray:_inline_PalScript_m_RoleSlotArray span +0x18C..+0x510 |
| 0x00C10B4C | dword_C10B4C | unsigned int | 4 | g_palScript (PalScript) | +0x1E4 | m_RoleSlotArray | B | inside member m_RoleSlotArray:_inline_PalScript_m_RoleSlotArray span +0x18C..+0x510 |
| 0x00C10B50 | dword_C10B50 | unsigned int | 4 | g_palScript (PalScript) | +0x1E8 | m_RoleSlotArray | B | inside member m_RoleSlotArray:_inline_PalScript_m_RoleSlotArray span +0x18C..+0x510 |
| 0x00C10B58 | dword_C10B58 | unsigned int | 4 | g_palScript (PalScript) | +0x1F0 | m_RoleSlotArray | B | inside member m_RoleSlotArray:_inline_PalScript_m_RoleSlotArray span +0x18C..+0x510 |
| 0x00C10B5C | dword_C10B5C | unsigned int | 4 | g_palScript (PalScript) | +0x1F4 | m_RoleSlotArray | B | inside member m_RoleSlotArray:_inline_PalScript_m_RoleSlotArray span +0x18C..+0x510 |
| 0x00C10B60 | dword_C10B60 | unsigned int | 4 | g_palScript (PalScript) | +0x1F8 | m_RoleSlotArray | B | inside member m_RoleSlotArray:_inline_PalScript_m_RoleSlotArray span +0x18C..+0x510 |
| 0x00C10B68 | dword_C10B68 | unsigned int | 4 | g_palScript (PalScript) | +0x200 | m_RoleSlotArray | B | inside member m_RoleSlotArray:_inline_PalScript_m_RoleSlotArray span +0x18C..+0x510 |
| 0x00C10B6C | dword_C10B6C | unsigned int | 4 | g_palScript (PalScript) | +0x204 | m_RoleSlotArray | B | inside member m_RoleSlotArray:_inline_PalScript_m_RoleSlotArray span +0x18C..+0x510 |
| 0x00C10B70 | dword_C10B70 | unsigned int | 4 | g_palScript (PalScript) | +0x208 | m_RoleSlotArray | B | inside member m_RoleSlotArray:_inline_PalScript_m_RoleSlotArray span +0x18C..+0x510 |
| 0x00C10B78 | dword_C10B78 | unsigned int | 4 | g_palScript (PalScript) | +0x210 | m_RoleSlotArray | B | inside member m_RoleSlotArray:_inline_PalScript_m_RoleSlotArray span +0x18C..+0x510 |
| 0x00C10B7C | dword_C10B7C | unsigned int | 4 | g_palScript (PalScript) | +0x214 | m_RoleSlotArray | B | inside member m_RoleSlotArray:_inline_PalScript_m_RoleSlotArray span +0x18C..+0x510 |
| 0x00C10B80 | dword_C10B80 | unsigned int | 4 | g_palScript (PalScript) | +0x218 | m_RoleSlotArray | B | inside member m_RoleSlotArray:_inline_PalScript_m_RoleSlotArray span +0x18C..+0x510 |
| 0x00C10B88 | dword_C10B88 | unsigned int | 4 | g_palScript (PalScript) | +0x220 | m_RoleSlotArray | B | inside member m_RoleSlotArray:_inline_PalScript_m_RoleSlotArray span +0x18C..+0x510 |
| 0x00C10B8C | dword_C10B8C | unsigned int | 4 | g_palScript (PalScript) | +0x224 | m_RoleSlotArray | B | inside member m_RoleSlotArray:_inline_PalScript_m_RoleSlotArray span +0x18C..+0x510 |
| 0x00C10B90 | dword_C10B90 | unsigned int | 4 | g_palScript (PalScript) | +0x228 | m_RoleSlotArray | B | inside member m_RoleSlotArray:_inline_PalScript_m_RoleSlotArray span +0x18C..+0x510 |
| 0x00C10B98 | dword_C10B98 | unsigned int | 4 | g_palScript (PalScript) | +0x230 | m_RoleSlotArray | B | inside member m_RoleSlotArray:_inline_PalScript_m_RoleSlotArray span +0x18C..+0x510 |
| 0x00C10B9C | dword_C10B9C | unsigned int | 4 | g_palScript (PalScript) | +0x234 | m_RoleSlotArray | B | inside member m_RoleSlotArray:_inline_PalScript_m_RoleSlotArray span +0x18C..+0x510 |
| 0x00C10BA0 | dword_C10BA0 | int | 4 | g_palScript (PalScript) | +0x238 | m_RoleSlotArray | B | inside member m_RoleSlotArray:_inline_PalScript_m_RoleSlotArray span +0x18C..+0x510 |
| 0x00C10BA4 | dword_C10BA4 | unsigned int | 4 | g_palScript (PalScript) | +0x23C | m_RoleSlotArray | B | inside member m_RoleSlotArray:_inline_PalScript_m_RoleSlotArray span +0x18C..+0x510 |
| 0x00C10BA8 | dword_C10BA8 | unsigned int | 4 | g_palScript (PalScript) | +0x240 | m_RoleSlotArray | B | inside member m_RoleSlotArray:_inline_PalScript_m_RoleSlotArray span +0x18C..+0x510 |
| 0x00C10BAC | dword_C10BAC | unsigned int | 4 | g_palScript (PalScript) | +0x244 | m_RoleSlotArray | B | inside member m_RoleSlotArray:_inline_PalScript_m_RoleSlotArray span +0x18C..+0x510 |
| 0x00C10BB0 | dword_C10BB0 | unsigned int | 4 | g_palScript (PalScript) | +0x248 | m_RoleSlotArray | B | inside member m_RoleSlotArray:_inline_PalScript_m_RoleSlotArray span +0x18C..+0x510 |
| 0x00C10BB4 | dword_C10BB4 | unsigned int | 4 | g_palScript (PalScript) | +0x24C | m_RoleSlotArray | B | inside member m_RoleSlotArray:_inline_PalScript_m_RoleSlotArray span +0x18C..+0x510 |
| 0x00C10BB8 | dword_C10BB8 | unsigned int | 4 | g_palScript (PalScript) | +0x250 | m_RoleSlotArray | B | inside member m_RoleSlotArray:_inline_PalScript_m_RoleSlotArray span +0x18C..+0x510 |
| 0x00C10BBC | dword_C10BBC | unsigned int | 4 | g_palScript (PalScript) | +0x254 | m_RoleSlotArray | B | inside member m_RoleSlotArray:_inline_PalScript_m_RoleSlotArray span +0x18C..+0x510 |
| 0x00C10BC0 | dword_C10BC0 | unsigned int | 4 | g_palScript (PalScript) | +0x258 | m_RoleSlotArray | B | inside member m_RoleSlotArray:_inline_PalScript_m_RoleSlotArray span +0x18C..+0x510 |
| 0x00C10BC4 | dword_C10BC4 | unsigned int | 4 | g_palScript (PalScript) | +0x25C | m_RoleSlotArray | B | inside member m_RoleSlotArray:_inline_PalScript_m_RoleSlotArray span +0x18C..+0x510 |
| 0x00C10BC8 | dword_C10BC8 | unsigned int | 4 | g_palScript (PalScript) | +0x260 | m_RoleSlotArray | B | inside member m_RoleSlotArray:_inline_PalScript_m_RoleSlotArray span +0x18C..+0x510 |
| 0x00C10BCC | dword_C10BCC | unsigned int | 4 | g_palScript (PalScript) | +0x264 | m_RoleSlotArray | B | inside member m_RoleSlotArray:_inline_PalScript_m_RoleSlotArray span +0x18C..+0x510 |
| 0x00C10BD0 | dword_C10BD0 | unsigned int | 4 | g_palScript (PalScript) | +0x268 | m_RoleSlotArray | B | inside member m_RoleSlotArray:_inline_PalScript_m_RoleSlotArray span +0x18C..+0x510 |
| 0x00C10BD4 | dword_C10BD4 | unsigned int | 4 | g_palScript (PalScript) | +0x26C | m_RoleSlotArray | B | inside member m_RoleSlotArray:_inline_PalScript_m_RoleSlotArray span +0x18C..+0x510 |
| 0x00C10BD8 | dword_C10BD8 | unsigned int | 4 | g_palScript (PalScript) | +0x270 | m_RoleSlotArray | B | inside member m_RoleSlotArray:_inline_PalScript_m_RoleSlotArray span +0x18C..+0x510 |
| 0x00C10BDC | dword_C10BDC | unsigned int | 4 | g_palScript (PalScript) | +0x274 | m_RoleSlotArray | B | inside member m_RoleSlotArray:_inline_PalScript_m_RoleSlotArray span +0x18C..+0x510 |
| 0x00C10BE0 | dword_C10BE0 | unsigned int | 4 | g_palScript (PalScript) | +0x278 | m_RoleSlotArray | B | inside member m_RoleSlotArray:_inline_PalScript_m_RoleSlotArray span +0x18C..+0x510 |
| 0x00C10BE4 | dword_C10BE4 | unsigned int | 4 | g_palScript (PalScript) | +0x27C | m_RoleSlotArray | B | inside member m_RoleSlotArray:_inline_PalScript_m_RoleSlotArray span +0x18C..+0x510 |
| 0x00C10BE8 | dword_C10BE8 | unsigned int | 4 | g_palScript (PalScript) | +0x280 | m_RoleSlotArray | B | inside member m_RoleSlotArray:_inline_PalScript_m_RoleSlotArray span +0x18C..+0x510 |
| 0x00C10BEC | dword_C10BEC | unsigned int | 4 | g_palScript (PalScript) | +0x284 | m_RoleSlotArray | B | inside member m_RoleSlotArray:_inline_PalScript_m_RoleSlotArray span +0x18C..+0x510 |
| 0x00C10BF0 | dword_C10BF0 | unsigned int | 4 | g_palScript (PalScript) | +0x288 | m_RoleSlotArray | B | inside member m_RoleSlotArray:_inline_PalScript_m_RoleSlotArray span +0x18C..+0x510 |
| 0x00C10BF4 | dword_C10BF4 | unsigned int | 4 | g_palScript (PalScript) | +0x28C | m_RoleSlotArray | B | inside member m_RoleSlotArray:_inline_PalScript_m_RoleSlotArray span +0x18C..+0x510 |
| 0x00C10BF8 | dword_C10BF8 | unsigned int | 4 | g_palScript (PalScript) | +0x290 | m_RoleSlotArray | B | inside member m_RoleSlotArray:_inline_PalScript_m_RoleSlotArray span +0x18C..+0x510 |
| 0x00C10BFC | dword_C10BFC | unsigned int | 4 | g_palScript (PalScript) | +0x294 | m_RoleSlotArray | B | inside member m_RoleSlotArray:_inline_PalScript_m_RoleSlotArray span +0x18C..+0x510 |
| 0x00C10C00 | dword_C10C00 | unsigned int | 4 | g_palScript (PalScript) | +0x298 | m_RoleSlotArray | B | inside member m_RoleSlotArray:_inline_PalScript_m_RoleSlotArray span +0x18C..+0x510 |
| 0x00C10C04 | dword_C10C04 | unsigned int | 4 | g_palScript (PalScript) | +0x29C | m_RoleSlotArray | B | inside member m_RoleSlotArray:_inline_PalScript_m_RoleSlotArray span +0x18C..+0x510 |
| 0x00C10C08 | dword_C10C08 | unsigned int | 4 | g_palScript (PalScript) | +0x2A0 | m_RoleSlotArray | B | inside member m_RoleSlotArray:_inline_PalScript_m_RoleSlotArray span +0x18C..+0x510 |
| 0x00C10C0C | dword_C10C0C | unsigned int | 4 | g_palScript (PalScript) | +0x2A4 | m_RoleSlotArray | B | inside member m_RoleSlotArray:_inline_PalScript_m_RoleSlotArray span +0x18C..+0x510 |
| 0x00C10C10 | dword_C10C10 | unsigned int | 4 | g_palScript (PalScript) | +0x2A8 | m_RoleSlotArray | B | inside member m_RoleSlotArray:_inline_PalScript_m_RoleSlotArray span +0x18C..+0x510 |
| 0x00C10C14 | dword_C10C14 | unsigned int | 4 | g_palScript (PalScript) | +0x2AC | m_RoleSlotArray | B | inside member m_RoleSlotArray:_inline_PalScript_m_RoleSlotArray span +0x18C..+0x510 |
| 0x00C10C18 | dword_C10C18 | unsigned int | 4 | g_palScript (PalScript) | +0x2B0 | m_RoleSlotArray | B | inside member m_RoleSlotArray:_inline_PalScript_m_RoleSlotArray span +0x18C..+0x510 |
| 0x00C10C1C | dword_C10C1C | unsigned int | 4 | g_palScript (PalScript) | +0x2B4 | m_RoleSlotArray | B | inside member m_RoleSlotArray:_inline_PalScript_m_RoleSlotArray span +0x18C..+0x510 |
| 0x00C10C20 | dword_C10C20 | unsigned int | 4 | g_palScript (PalScript) | +0x2B8 | m_RoleSlotArray | B | inside member m_RoleSlotArray:_inline_PalScript_m_RoleSlotArray span +0x18C..+0x510 |
| 0x00C10C24 | dword_C10C24 | unsigned int | 4 | g_palScript (PalScript) | +0x2BC | m_RoleSlotArray | B | inside member m_RoleSlotArray:_inline_PalScript_m_RoleSlotArray span +0x18C..+0x510 |
| 0x00C10C28 | dword_C10C28 | unsigned int | 4 | g_palScript (PalScript) | +0x2C0 | m_RoleSlotArray | B | inside member m_RoleSlotArray:_inline_PalScript_m_RoleSlotArray span +0x18C..+0x510 |
| 0x00C10C2C | dword_C10C2C | unsigned int | 4 | g_palScript (PalScript) | +0x2C4 | m_RoleSlotArray | B | inside member m_RoleSlotArray:_inline_PalScript_m_RoleSlotArray span +0x18C..+0x510 |
| 0x00C10C30 | dword_C10C30 | unsigned int | 4 | g_palScript (PalScript) | +0x2C8 | m_RoleSlotArray | B | inside member m_RoleSlotArray:_inline_PalScript_m_RoleSlotArray span +0x18C..+0x510 |
| 0x00C10C34 | dword_C10C34 | unsigned int | 4 | g_palScript (PalScript) | +0x2CC | m_RoleSlotArray | B | inside member m_RoleSlotArray:_inline_PalScript_m_RoleSlotArray span +0x18C..+0x510 |
| 0x00C10C38 | dword_C10C38 | unsigned int | 4 | g_palScript (PalScript) | +0x2D0 | m_RoleSlotArray | B | inside member m_RoleSlotArray:_inline_PalScript_m_RoleSlotArray span +0x18C..+0x510 |
| 0x00C10C3C | dword_C10C3C | unsigned int | 4 | g_palScript (PalScript) | +0x2D4 | m_RoleSlotArray | B | inside member m_RoleSlotArray:_inline_PalScript_m_RoleSlotArray span +0x18C..+0x510 |
| 0x00C10C40 | dword_C10C40 | unsigned int | 4 | g_palScript (PalScript) | +0x2D8 | m_RoleSlotArray | B | inside member m_RoleSlotArray:_inline_PalScript_m_RoleSlotArray span +0x18C..+0x510 |
| 0x00C10C44 | dword_C10C44 | unsigned int | 4 | g_palScript (PalScript) | +0x2DC | m_RoleSlotArray | B | inside member m_RoleSlotArray:_inline_PalScript_m_RoleSlotArray span +0x18C..+0x510 |
| 0x00C10C48 | dword_C10C48 | unsigned int | 4 | g_palScript (PalScript) | +0x2E0 | m_RoleSlotArray | B | inside member m_RoleSlotArray:_inline_PalScript_m_RoleSlotArray span +0x18C..+0x510 |
| 0x00C10C4C | dword_C10C4C | unsigned int | 4 | g_palScript (PalScript) | +0x2E4 | m_RoleSlotArray | B | inside member m_RoleSlotArray:_inline_PalScript_m_RoleSlotArray span +0x18C..+0x510 |
| 0x00C10C50 | dword_C10C50 | unsigned int | 4 | g_palScript (PalScript) | +0x2E8 | m_RoleSlotArray | B | inside member m_RoleSlotArray:_inline_PalScript_m_RoleSlotArray span +0x18C..+0x510 |
| 0x00C10C54 | dword_C10C54 | unsigned int | 4 | g_palScript (PalScript) | +0x2EC | m_RoleSlotArray | B | inside member m_RoleSlotArray:_inline_PalScript_m_RoleSlotArray span +0x18C..+0x510 |
| 0x00C10C58 | dword_C10C58 | unsigned int | 4 | g_palScript (PalScript) | +0x2F0 | m_RoleSlotArray | B | inside member m_RoleSlotArray:_inline_PalScript_m_RoleSlotArray span +0x18C..+0x510 |
| 0x00C10C5C | dword_C10C5C | unsigned int | 4 | g_palScript (PalScript) | +0x2F4 | m_RoleSlotArray | B | inside member m_RoleSlotArray:_inline_PalScript_m_RoleSlotArray span +0x18C..+0x510 |
| 0x00C10C60 | dword_C10C60 | unsigned int | 4 | g_palScript (PalScript) | +0x2F8 | m_RoleSlotArray | B | inside member m_RoleSlotArray:_inline_PalScript_m_RoleSlotArray span +0x18C..+0x510 |
| 0x00C10C64 | dword_C10C64 | unsigned int | 4 | g_palScript (PalScript) | +0x2FC | m_RoleSlotArray | B | inside member m_RoleSlotArray:_inline_PalScript_m_RoleSlotArray span +0x18C..+0x510 |
| 0x00C10C68 | dword_C10C68 | unsigned int | 4 | g_palScript (PalScript) | +0x300 | m_RoleSlotArray | B | inside member m_RoleSlotArray:_inline_PalScript_m_RoleSlotArray span +0x18C..+0x510 |
| 0x00C10C6C | dword_C10C6C | unsigned int | 4 | g_palScript (PalScript) | +0x304 | m_RoleSlotArray | B | inside member m_RoleSlotArray:_inline_PalScript_m_RoleSlotArray span +0x18C..+0x510 |
| 0x00C10C70 | dword_C10C70 | unsigned int | 4 | g_palScript (PalScript) | +0x308 | m_RoleSlotArray | B | inside member m_RoleSlotArray:_inline_PalScript_m_RoleSlotArray span +0x18C..+0x510 |
| 0x00C10C74 | dword_C10C74 | unsigned int | 4 | g_palScript (PalScript) | +0x30C | m_RoleSlotArray | B | inside member m_RoleSlotArray:_inline_PalScript_m_RoleSlotArray span +0x18C..+0x510 |
| 0x00C10C78 | dword_C10C78 | unsigned int | 4 | g_palScript (PalScript) | +0x310 | m_RoleSlotArray | B | inside member m_RoleSlotArray:_inline_PalScript_m_RoleSlotArray span +0x18C..+0x510 |
| 0x00C10C7C | dword_C10C7C | unsigned int | 4 | g_palScript (PalScript) | +0x314 | m_RoleSlotArray | B | inside member m_RoleSlotArray:_inline_PalScript_m_RoleSlotArray span +0x18C..+0x510 |
| 0x00C10C80 | dword_C10C80 | unsigned int | 4 | g_palScript (PalScript) | +0x318 | m_RoleSlotArray | B | inside member m_RoleSlotArray:_inline_PalScript_m_RoleSlotArray span +0x18C..+0x510 |
| 0x00C10C84 | dword_C10C84 | unsigned int | 4 | g_palScript (PalScript) | +0x31C | m_RoleSlotArray | B | inside member m_RoleSlotArray:_inline_PalScript_m_RoleSlotArray span +0x18C..+0x510 |
| 0x00C10C88 | dword_C10C88 | unsigned int | 4 | g_palScript (PalScript) | +0x320 | m_RoleSlotArray | B | inside member m_RoleSlotArray:_inline_PalScript_m_RoleSlotArray span +0x18C..+0x510 |
| 0x00C10C8C | dword_C10C8C | unsigned int | 4 | g_palScript (PalScript) | +0x324 | m_RoleSlotArray | B | inside member m_RoleSlotArray:_inline_PalScript_m_RoleSlotArray span +0x18C..+0x510 |
| 0x00C10CBC | g_bParticleSlhtInitFlag | unsigned int | 4 | g_palScript (PalScript) | +0x354 | m_RoleSlotArray | B | inside member m_RoleSlotArray:_inline_PalScript_m_RoleSlotArray span +0x18C..+0x510 |
| 0x00C10CC0 | g_bPartyFormationFlag | char | 1 | g_palScript (PalScript) | +0x358 | m_RoleSlotArray | B | inside member m_RoleSlotArray:_inline_PalScript_m_RoleSlotArray span +0x18C..+0x510 |
| 0x00C10CC1 | byte_C10CC1 | char | 1 | g_palScript (PalScript) | +0x359 | m_RoleSlotArray | B | inside member m_RoleSlotArray:_inline_PalScript_m_RoleSlotArray span +0x18C..+0x510 |
| 0x00C10CC4 | g_nPrevActiveRoleIndex | unsigned int | 4 | g_palScript (PalScript) | +0x35C | m_RoleSlotArray | B | inside member m_RoleSlotArray:_inline_PalScript_m_RoleSlotArray span +0x18C..+0x510 |
| 0x00C10CC8 | g_nActiveRoleIndex | unsigned int | 4 | g_palScript (PalScript) | +0x360 | m_RoleSlotArray | B | inside member m_RoleSlotArray:_inline_PalScript_m_RoleSlotArray span +0x18C..+0x510 |
| 0x00C10CD0 | dword_C10CD0 | unsigned int | 4 | g_palScript (PalScript) | +0x368 | m_RoleSlotArray | B | inside member m_RoleSlotArray:_inline_PalScript_m_RoleSlotArray span +0x18C..+0x510 |
| 0x00C10CD4 | dword_C10CD4 | unsigned int | 4 | g_palScript (PalScript) | +0x36C | m_RoleSlotArray | B | inside member m_RoleSlotArray:_inline_PalScript_m_RoleSlotArray span +0x18C..+0x510 |
| 0x00C10D38 | unk_C10D38 | int | 4 | g_palScript (PalScript) | +0x3D0 | m_RoleSlotArray | B | inside member m_RoleSlotArray:_inline_PalScript_m_RoleSlotArray span +0x18C..+0x510 |
| 0x00C10D40 | dword_C10D40 | unsigned int | 4 | g_palScript (PalScript) | +0x3D8 | m_RoleSlotArray | B | inside member m_RoleSlotArray:_inline_PalScript_m_RoleSlotArray span +0x18C..+0x510 |
| 0x00C10D44 | flt_C10D44 | float | 4 | g_palScript (PalScript) | +0x3DC | m_RoleSlotArray | B | inside member m_RoleSlotArray:_inline_PalScript_m_RoleSlotArray span +0x18C..+0x510 |
| 0x00C10D48 | g_fRoleMoveSpeedThreshold | float | 4 | g_palScript (PalScript) | +0x3E0 | m_RoleSlotArray | B | inside member m_RoleSlotArray:_inline_PalScript_m_RoleSlotArray span +0x18C..+0x510 |
| 0x00C10D50 | dword_C10D50 | unsigned int | 4 | g_palScript (PalScript) | +0x3E8 | m_RoleSlotArray | B | inside member m_RoleSlotArray:_inline_PalScript_m_RoleSlotArray span +0x18C..+0x510 |
| 0x00C10D54 | dword_C10D54 | unsigned int | 4 | g_palScript (PalScript) | +0x3EC | m_RoleSlotArray | B | inside member m_RoleSlotArray:_inline_PalScript_m_RoleSlotArray span +0x18C..+0x510 |
| 0x00C10D58 | dword_C10D58 | unsigned int | 4 | g_palScript (PalScript) | +0x3F0 | m_RoleSlotArray | B | inside member m_RoleSlotArray:_inline_PalScript_m_RoleSlotArray span +0x18C..+0x510 |
| 0x00C10D5C | dword_C10D5C | unsigned int | 4 | g_palScript (PalScript) | +0x3F4 | m_RoleSlotArray | B | inside member m_RoleSlotArray:_inline_PalScript_m_RoleSlotArray span +0x18C..+0x510 |
| 0x00C10D60 | dword_C10D60 | unsigned int | 4 | g_palScript (PalScript) | +0x3F8 | m_RoleSlotArray | B | inside member m_RoleSlotArray:_inline_PalScript_m_RoleSlotArray span +0x18C..+0x510 |
| 0x00C10D64 | dword_C10D64 | unsigned int | 4 | g_palScript (PalScript) | +0x3FC | m_RoleSlotArray | B | inside member m_RoleSlotArray:_inline_PalScript_m_RoleSlotArray span +0x18C..+0x510 |
| 0x00C10D68 | dword_C10D68 | unsigned int | 4 | g_palScript (PalScript) | +0x400 | m_RoleSlotArray | B | inside member m_RoleSlotArray:_inline_PalScript_m_RoleSlotArray span +0x18C..+0x510 |
| 0x00C10D6C | dword_C10D6C | unsigned int | 4 | g_palScript (PalScript) | +0x404 | m_RoleSlotArray | B | inside member m_RoleSlotArray:_inline_PalScript_m_RoleSlotArray span +0x18C..+0x510 |
| 0x00C10D70 | dword_C10D70 | unsigned int | 4 | g_palScript (PalScript) | +0x408 | m_RoleSlotArray | B | inside member m_RoleSlotArray:_inline_PalScript_m_RoleSlotArray span +0x18C..+0x510 |
| 0x00C10D74 | dword_C10D74 | unsigned int | 4 | g_palScript (PalScript) | +0x40C | m_RoleSlotArray | B | inside member m_RoleSlotArray:_inline_PalScript_m_RoleSlotArray span +0x18C..+0x510 |
| 0x00C10D78 | dword_C10D78 | unsigned int | 4 | g_palScript (PalScript) | +0x410 | m_RoleSlotArray | B | inside member m_RoleSlotArray:_inline_PalScript_m_RoleSlotArray span +0x18C..+0x510 |
| 0x00C10D7C | dword_C10D7C | unsigned int | 4 | g_palScript (PalScript) | +0x414 | m_RoleSlotArray | B | inside member m_RoleSlotArray:_inline_PalScript_m_RoleSlotArray span +0x18C..+0x510 |
| 0x00C10D80 | byte_C10D80 | char | 1 | g_palScript (PalScript) | +0x418 | m_RoleSlotArray | B | inside member m_RoleSlotArray:_inline_PalScript_m_RoleSlotArray span +0x18C..+0x510 |
| 0x00C10D88 | dword_C10D88 | unsigned int | 4 | g_palScript (PalScript) | +0x420 | m_RoleSlotArray | B | inside member m_RoleSlotArray:_inline_PalScript_m_RoleSlotArray span +0x18C..+0x510 |
| 0x00C10D8C | dword_C10D8C | unsigned int | 4 | g_palScript (PalScript) | +0x424 | m_RoleSlotArray | B | inside member m_RoleSlotArray:_inline_PalScript_m_RoleSlotArray span +0x18C..+0x510 |
| 0x00C10D90 | dword_C10D90 | unsigned int | 4 | g_palScript (PalScript) | +0x428 | m_RoleSlotArray | B | inside member m_RoleSlotArray:_inline_PalScript_m_RoleSlotArray span +0x18C..+0x510 |
| 0x00C10D94 | byte_C10D94 | char | 1 | g_palScript (PalScript) | +0x42C | m_RoleSlotArray | B | inside member m_RoleSlotArray:_inline_PalScript_m_RoleSlotArray span +0x18C..+0x510 |
| 0x00C10D98 | dword_C10D98 | unsigned int | 4 | g_palScript (PalScript) | +0x430 | m_RoleSlotArray | B | inside member m_RoleSlotArray:_inline_PalScript_m_RoleSlotArray span +0x18C..+0x510 |
| 0x00C10D9C | dword_C10D9C | unsigned int | 4 | g_palScript (PalScript) | +0x434 | m_RoleSlotArray | B | inside member m_RoleSlotArray:_inline_PalScript_m_RoleSlotArray span +0x18C..+0x510 |
| 0x00C10DA0 | dword_C10DA0 | unsigned int | 4 | g_palScript (PalScript) | +0x438 | m_RoleSlotArray | B | inside member m_RoleSlotArray:_inline_PalScript_m_RoleSlotArray span +0x18C..+0x510 |
| 0x00C10DA4 | byte_C10DA4 | char | 1 | g_palScript (PalScript) | +0x43C | m_RoleSlotArray | B | inside member m_RoleSlotArray:_inline_PalScript_m_RoleSlotArray span +0x18C..+0x510 |
| 0x00C10E2C | byte_C10E2C | char | 1 | g_palScript (PalScript) | +0x4C4 | m_RoleSlotArray | B | inside member m_RoleSlotArray:_inline_PalScript_m_RoleSlotArray span +0x18C..+0x510 |
| 0x00C10E50 | dword_C10E50 | unsigned int | 4 | g_palScript (PalScript) | +0x4E8 | m_RoleSlotArray | B | inside member m_RoleSlotArray:_inline_PalScript_m_RoleSlotArray span +0x18C..+0x510 |
| 0x00C1109C | g_fTileWidth | unsigned int | 4 | g_palScript (PalScript) | +0x734 | m_fSceneTileSize | B | exact-start 但类型不同: member m_fSceneTileSize:float vs global unsigned int |
| 0x00C110CC | dword_C110CC | unsigned int | 4 | g_palScript (PalScript) | +0x764 | _todo_764 | B | exact-start 但类型不同: member _todo_764:int vs global unsigned int |
| 0x00C110D0 | dword_C110D0 | unsigned int | 4 | g_palScript (PalScript) | +0x768 | _todo_768 | B | exact-start 但类型不同: member _todo_768:int vs global unsigned int |
| 0x00D8B4A0 | unk_D8B4A0 | int | 4 | g_ScriptSystemData (ScriptSystemData) | +0x188 | m_mapPlayer | B | inside member m_mapPlayer:SceneMapPlayer[4] span +0x0..+0x620 |
| 0x00D8B938 | unk_D8B938 | int | 4 | g_ScriptSystemData (ScriptSystemData) | +0x620 | m_scriptArray | B | exact-start 但类型不同: member m_scriptArray:PtrArray vs global int |
| 0x00D8BBEC | g_nSceneLoadMode | unsigned int | 4 | g_ScriptSystemData (ScriptSystemData) | +0x8D4 | m_nGameMode | B | exact-start 但类型不同: member m_nGameMode:int vs global unsigned int |
| 0x00D8BBF0 | dword_D8BBF0 | unsigned int | 4 | g_ScriptSystemData (ScriptSystemData) | +0x8D8 | m_nTodo_8D8 | B | exact-start 但类型不同: member m_nTodo_8D8:float vs global unsigned int |
| 0x00D8BBF4 | dword_D8BBF4 | unsigned int | 4 | g_ScriptSystemData (ScriptSystemData) | +0x8DC | m_nTodo_8DC | B | exact-start 但类型不同: member m_nTodo_8DC:float vs global unsigned int |
| 0x00D8BBF8 | dword_D8BBF8 | unsigned int | 4 | g_ScriptSystemData (ScriptSystemData) | +0x8E0 | m_nTodo_8E0 | B | exact-start 但类型不同: member m_nTodo_8E0:float vs global unsigned int |
| 0x00D8BC00 | dword_D8BC00 | unsigned int | 4 | g_ScriptSystemData (ScriptSystemData) | +0x8E8 | m_nTodo_8E8 | B | exact-start 但类型不同: member m_nTodo_8E8:float vs global unsigned int |
| 0x00D8BC04 | dword_D8BC04 | unsigned int | 4 | g_ScriptSystemData (ScriptSystemData) | +0x8EC | m_nTodo_8EC | B | exact-start 但类型不同: member m_nTodo_8EC:float vs global unsigned int |
| 0x00D8BC08 | dword_D8BC08 | unsigned int | 4 | g_ScriptSystemData (ScriptSystemData) | +0x8F0 | m_nTodo_8F0 | B | exact-start 但类型不同: member m_nTodo_8F0:int vs global unsigned int |
| 0x00D8BC10 | g_vecBigMapRoleRotation | unsigned int | 4 | g_ScriptSystemData (ScriptSystemData) | +0x8F8 | m_nTodo_8F8 | B | exact-start 但类型不同: member m_nTodo_8F8:int vs global unsigned int |
| 0x00D8BC14 | dword_D8BC14 | unsigned int | 4 | g_ScriptSystemData (ScriptSystemData) | +0x8FC | m_nTodo_8FC | B | exact-start 但类型不同: member m_nTodo_8FC:int vs global unsigned int |
| 0x00D8BC18 | dword_D8BC18 | unsigned int | 4 | g_ScriptSystemData (ScriptSystemData) | +0x900 | m_nTodo_900 | B | exact-start 但类型不同: member m_nTodo_900:int vs global unsigned int |
| 0x00D8BC2C | byte_D8BC2C | char | 1 | g_ScriptSystemData (ScriptSystemData) | +0x914 | m_bMapRenderFlags | B | exact-start 但类型不同: member m_bMapRenderFlags:unsigned char vs global char |
| 0x00D8BC30 | g_nSceneTransitionParamA | unsigned int | 4 | g_ScriptSystemData (ScriptSystemData) | +0x918 | m_nScriptCounter0 | B | exact-start 但类型不同: member m_nScriptCounter0:int vs global unsigned int |
| 0x00D8BC34 | g_nSceneTransitionParamB | unsigned int | 4 | g_ScriptSystemData (ScriptSystemData) | +0x91C | m_nScriptCounter1 | B | exact-start 但类型不同: member m_nScriptCounter1:int vs global unsigned int |
| 0x00D8BC38 | g_bScriptPauseState | unsigned int | 4 | g_ScriptSystemData (ScriptSystemData) | +0x920 | m_nScriptFlag | B | exact-start 但类型不同: member m_nScriptFlag:int vs global unsigned int |
| 0x00D8BEC4 | g_fTileHeight | unsigned int | 4 | g_ScriptSystemData (ScriptSystemData) | +0xBAC | m_g_fTimeDelta | B | exact-start 但类型不同: member m_g_fTimeDelta:float vs global unsigned int |
| 0x00D8BEEC | dword_D8BEEC | unsigned int | 4 | g_ScriptSystemData (ScriptSystemData) | +0xBD4 | m_nTodo_D8BEEC | B | exact-start 但类型不同: member m_nTodo_D8BEEC:RoleSystem * vs global unsigned int |
| 0x00D8C17C | dword_D8C17C | unsigned int | 4 | g_ScriptSystemData (ScriptSystemData) | +0xE64 | m_fScriptTileSize2 | B | exact-start 但类型不同: member m_fScriptTileSize2:float vs global unsigned int |
| 0x00D8C1AC | g_iniReadBuf | CHAR[260] | ? | g_ScriptSystemData (ScriptSystemData) | +0xE94 | m_fScriptTileSize2 | B | inside member m_fScriptTileSize2:float span +0xE64..+0xEF4 |
| 0x00D8C2B0 | g_pScriptScopeSentinel | unsigned int | 4 | g_ScriptSystemData (ScriptSystemData) | +0xF98 | m_pCurrentBlock | B | exact-start 但类型不同: member m_pCurrentBlock:PalScript * vs global unsigned int |
| 0x00D8C2B8 | byte_D8C2B8 | char[16] | 16 | g_ScriptSystemData (ScriptSystemData) | +0xFA0 | m_pCurrentBlock | B | inside member m_pCurrentBlock:PalScript * span +0xF98..+0xFA4 |
| 0x00D8C2C8 | unk_D8C2C8 | int | 4 | g_ScriptSystemData (ScriptSystemData) | +0xFB0 | m_nTodo_FB0 | B | exact-start 但类型不同: member m_nTodo_FB0:char[32] vs global int |
| 0x00D8C2E8 | unk_D8C2E8 | int | 4 | g_ScriptSystemData (ScriptSystemData) | +0xFD0 | m_nCmdFD0 | B | exact-start 但类型不同: member m_nCmdFD0:signed __int16 vs global int |
| 0x00D8C31C | g_nScriptEventCount | unsigned int | 4 | g_ScriptSystemData (ScriptSystemData) | +0x1004 | m_nTodo_1004 | B | exact-start 但类型不同: member m_nTodo_1004:int vs global unsigned int |
| 0x00D8C320 | g_pScriptEventArray | unsigned int | 4 | g_ScriptSystemData (ScriptSystemData) | +0x1008 | m_nTodo_1008 | B | exact-start 但类型不同: member m_nTodo_1008:int vs global unsigned int |
| 0x00D8C324 | byte_D8C324 | char | 1 | g_ScriptSystemData (ScriptSystemData) | +0x100C | m_bScriptFlag | B | exact-start 但类型不同: member m_bScriptFlag:_BYTE[4] vs global char |
| 0x00D8C32C | g_nSceneScriptCount | unsigned int | 4 | g_ScriptSystemData (ScriptSystemData) | +0x1014 | m_CmdObjArray0 | B | inside member m_CmdObjArray0:PtrArray span +0x1010..+0x1020 |
| 0x00DBA014 | g_anScriptHSPeriodTable | unsigned int | 4 | g_gamefrm (UIGameFrm) | +0x44 | m_nField_044 | B | exact-start 但类型不同: member m_nField_044:int vs global unsigned int |
| 0x00DBA0AC | g_pSceneTransitionEnd | unsigned char * | 4 | g_gamefrm (UIGameFrm) | +0xDC | g_pSceneTransitionEnd | B | exact-start 但类型不同: member g_pSceneTransitionEnd:unchar * vs global unsigned char * |
| 0x00DBA0D4 | unk_DBA0D4 | int | 4 | g_gamefrm (UIGameFrm) | +0x104 | m_nInit | B | exact-start 但类型不同: member m_nInit:UIWnd * vs global int |
| 0x00DBA118 | dword_DBA118 | int | 4 | g_gamefrm (UIGameFrm) | +0x148 | m_CaptionBytes | B | inside member m_CaptionBytes:_BYTE[92] span +0x108..+0x164 |
| 0x00DBA240 | dword_DBA240 | unsigned int | 4 | g_gamefrm (UIGameFrm) | +0x270 | m_nPlayerMoney | B | exact-start 但类型不同: member m_nPlayerMoney:int vs global unsigned int |
| 0x00DBA244 | dword_DBA244 | unsigned int | 4 | g_gamefrm (UIGameFrm) | +0x274 | m_nMoneyAdd | B | exact-start 但类型不同: member m_nMoneyAdd:int vs global unsigned int |
| 0x00DBA248 | dword_DBA248 | unsigned int | 4 | g_gamefrm (UIGameFrm) | +0x278 | m_nMoneySub | B | exact-start 但类型不同: member m_nMoneySub:int vs global unsigned int |
| 0x00DBA24C | dword_DBA24C | unsigned int | 4 | g_gamefrm (UIGameFrm) | +0x27C | m_nStorePriceMod | B | exact-start 但类型不同: member m_nStorePriceMod:int vs global unsigned int |
| 0x00DBA250 | g_pScenePanelConfig | unsigned int | 4 | g_gamefrm (UIGameFrm) | +0x280 | m_nTodo_280 | B | exact-start 但类型不同: member m_nTodo_280:unsigned char vs global unsigned int |
| 0x00DBA254 | dword_DBA254 | unsigned int | 4 | g_gamefrm (UIGameFrm) | +0x284 | m_nReputation | B | exact-start 但类型不同: member m_nReputation:int vs global unsigned int |
| 0x00DBA2B0 | dword_DBA2B0 | unsigned int | 4 | g_gamefrm (UIGameFrm) | +0x2E0 | m_ListBoxDialogBytes | B | inside member m_ListBoxDialogBytes:_BYTE[1480] span +0x298..+0x860 |
| 0x00DBA830 | dword_DBA830 | int | 4 | g_gamefrm (UIGameFrm) | +0x860 | m_aDialogItems | B | exact-start 但类型不同: member m_aDialogItems:_BYTE[5][352] vs global int |
| 0x00DC0DE8 | dword_DC0DE8 | unsigned int | 4 | g_gamefrm (UIGameFrm) | +0x6E18 | m_pGameObjB | B | exact-start 但类型不同: member m_pGameObjB:UITitle_YXXX * vs global unsigned int |
| 0x017A7B74 | g_EffTableEnd | int | 4 | g_17A7BData (tag17A7BData) | +0x20 | m_nEffParam1C | B | inside member m_nEffParam1C:int span +0x1C..+0x24 |
| 0x017A8E68 | flt_17A8E68 | float | 4 | g_RoleSystemCombat (RoleSystem) | +0x380 | m_partyActor | B | inside member m_partyActor:Actor span +0x1A8..+0x4DC |
| 0x017A8E6C | dword_17A8E6C | DWORD | 4 | g_RoleSystemCombat (RoleSystem) | +0x384 | m_partyActor | B | inside member m_partyActor:Actor span +0x1A8..+0x4DC |
| 0x017A8E74 | dword_17A8E74 | unsigned int | 4 | g_RoleSystemCombat (RoleSystem) | +0x38C | m_partyActor | B | inside member m_partyActor:Actor span +0x1A8..+0x4DC |
| 0x017A8E78 | dword_17A8E78 | unsigned int | 4 | g_RoleSystemCombat (RoleSystem) | +0x390 | m_partyActor | B | inside member m_partyActor:Actor span +0x1A8..+0x4DC |
| 0x017A8E7C | dword_17A8E7C | DWORD | 4 | g_RoleSystemCombat (RoleSystem) | +0x394 | m_partyActor | B | inside member m_partyActor:Actor span +0x1A8..+0x4DC |
| 0x017A8E80 | dword_17A8E80 | unsigned int | 4 | g_RoleSystemCombat (RoleSystem) | +0x398 | m_partyActor | B | inside member m_partyActor:Actor span +0x1A8..+0x4DC |
| 0x017A8E84 | dword_17A8E84 | unsigned int | 4 | g_RoleSystemCombat (RoleSystem) | +0x39C | m_partyActor | B | inside member m_partyActor:Actor span +0x1A8..+0x4DC |
| 0x017A8E88 | dword_17A8E88 | DWORD | 4 | g_RoleSystemCombat (RoleSystem) | +0x3A0 | m_partyActor | B | inside member m_partyActor:Actor span +0x1A8..+0x4DC |
| 0x017A8E8C | dword_17A8E8C | DWORD | 4 | g_RoleSystemCombat (RoleSystem) | +0x3A4 | m_partyActor | B | inside member m_partyActor:Actor span +0x1A8..+0x4DC |
| 0x017A8E90 | dword_17A8E90 | unsigned int | 4 | g_RoleSystemCombat (RoleSystem) | +0x3A8 | m_partyActor | B | inside member m_partyActor:Actor span +0x1A8..+0x4DC |
| 0x017A8E94 | dword_17A8E94 | DWORD | 4 | g_RoleSystemCombat (RoleSystem) | +0x3AC | m_partyActor | B | inside member m_partyActor:Actor span +0x1A8..+0x4DC |
| 0x017A8E98 | dword_17A8E98 | DWORD | 4 | g_RoleSystemCombat (RoleSystem) | +0x3B0 | m_partyActor | B | inside member m_partyActor:Actor span +0x1A8..+0x4DC |
| 0x017A8E9C | dword_17A8E9C | DWORD | 4 | g_RoleSystemCombat (RoleSystem) | +0x3B4 | m_partyActor | B | inside member m_partyActor:Actor span +0x1A8..+0x4DC |
| 0x017A8EA0 | dword_17A8EA0 | DWORD | 4 | g_RoleSystemCombat (RoleSystem) | +0x3B8 | m_partyActor | B | inside member m_partyActor:Actor span +0x1A8..+0x4DC |
| 0x017A8EA4 | dword_17A8EA4 | DWORD | 4 | g_RoleSystemCombat (RoleSystem) | +0x3BC | m_partyActor | B | inside member m_partyActor:Actor span +0x1A8..+0x4DC |
| 0x017A8EA8 | dword_17A8EA8 | unsigned int | 4 | g_RoleSystemCombat (RoleSystem) | +0x3C0 | m_partyActor | B | inside member m_partyActor:Actor span +0x1A8..+0x4DC |
| 0x017A8EAC | dword_17A8EAC | unsigned int | 4 | g_RoleSystemCombat (RoleSystem) | +0x3C4 | m_partyActor | B | inside member m_partyActor:Actor span +0x1A8..+0x4DC |
| 0x017A8EB0 | dword_17A8EB0 | DWORD | 4 | g_RoleSystemCombat (RoleSystem) | +0x3C8 | m_partyActor | B | inside member m_partyActor:Actor span +0x1A8..+0x4DC |
| 0x017A8EB4 | dword_17A8EB4 | DWORD | 4 | g_RoleSystemCombat (RoleSystem) | +0x3CC | m_partyActor | B | inside member m_partyActor:Actor span +0x1A8..+0x4DC |
| 0x017A8EB8 | dword_17A8EB8 | DWORD | 4 | g_RoleSystemCombat (RoleSystem) | +0x3D0 | m_partyActor | B | inside member m_partyActor:Actor span +0x1A8..+0x4DC |
| 0x017A8EBC | dword_17A8EBC | DWORD | 4 | g_RoleSystemCombat (RoleSystem) | +0x3D4 | m_partyActor | B | inside member m_partyActor:Actor span +0x1A8..+0x4DC |
| 0x017A8EC0 | dword_17A8EC0 | DWORD | 4 | g_RoleSystemCombat (RoleSystem) | +0x3D8 | m_partyActor | B | inside member m_partyActor:Actor span +0x1A8..+0x4DC |
| 0x017A8EC4 | dword_17A8EC4 | DWORD | 4 | g_RoleSystemCombat (RoleSystem) | +0x3DC | m_partyActor | B | inside member m_partyActor:Actor span +0x1A8..+0x4DC |
| 0x017A8EC8 | dword_17A8EC8 | DWORD | 4 | g_RoleSystemCombat (RoleSystem) | +0x3E0 | m_partyActor | B | inside member m_partyActor:Actor span +0x1A8..+0x4DC |
| 0x017A8ECC | dword_17A8ECC | DWORD | 4 | g_RoleSystemCombat (RoleSystem) | +0x3E4 | m_partyActor | B | inside member m_partyActor:Actor span +0x1A8..+0x4DC |
| 0x017A8ED0 | dword_17A8ED0 | DWORD | 4 | g_RoleSystemCombat (RoleSystem) | +0x3E8 | m_partyActor | B | inside member m_partyActor:Actor span +0x1A8..+0x4DC |
| 0x017A8ED8 | dword_17A8ED8 | unsigned int | 4 | g_RoleSystemCombat (RoleSystem) | +0x3F0 | m_partyActor | B | inside member m_partyActor:Actor span +0x1A8..+0x4DC |
| 0x017A8EDC | dword_17A8EDC | DWORD | 4 | g_RoleSystemCombat (RoleSystem) | +0x3F4 | m_partyActor | B | inside member m_partyActor:Actor span +0x1A8..+0x4DC |
| 0x017A8EE0 | g_MagicUseTimeByRole | int | 4 | g_RoleSystemCombat (RoleSystem) | +0x3F8 | m_partyActor | B | inside member m_partyActor:Actor span +0x1A8..+0x4DC |
| 0x017A8EF4 | g_pCCBRoleStateArrayEnd | int | 4 | g_RoleSystemCombat (RoleSystem) | +0x40C | m_partyActor | B | inside member m_partyActor:Actor span +0x1A8..+0x4DC |
| 0x017A8EF5 | byte_17A8EF5 | BYTE | ? | g_RoleSystemCombat (RoleSystem) | +0x40D | m_partyActor | B | inside member m_partyActor:Actor span +0x1A8..+0x4DC |
| 0x017A8EF6 | byte_17A8EF6 | BYTE | ? | g_RoleSystemCombat (RoleSystem) | +0x40E | m_partyActor | B | inside member m_partyActor:Actor span +0x1A8..+0x4DC |
| 0x017A8EF7 | byte_17A8EF7 | BYTE | ? | g_RoleSystemCombat (RoleSystem) | +0x40F | m_partyActor | B | inside member m_partyActor:Actor span +0x1A8..+0x4DC |
| 0x017A8EF8 | byte_17A8EF8 | BYTE | ? | g_RoleSystemCombat (RoleSystem) | +0x410 | m_partyActor | B | inside member m_partyActor:Actor span +0x1A8..+0x4DC |
| 0x017A9180 | g_fCBTimer | int | 4 | g_RoleSystemCombat (RoleSystem) | +0x698 | m_defaultPositionData | B | inside member m_defaultPositionData:float span +0x690..+0xB90 |
| 0x017A94E0 | pfVal | int | 4 | g_RoleSystemCombat (RoleSystem) | +0x9F8 | m_defaultPositionData | B | inside member m_defaultPositionData:float span +0x690..+0xB90 |
| 0x017A94E4 | g_CCBStageCamBuffer | int | 4 | g_RoleSystemCombat (RoleSystem) | +0x9FC | m_defaultPositionData | B | inside member m_defaultPositionData:float span +0x690..+0xB90 |
| 0x017A95E4 | unk_17A95E4 | int | 4 | g_RoleSystemCombat (RoleSystem) | +0xAFC | m_defaultPositionData | B | inside member m_defaultPositionData:float span +0x690..+0xB90 |
| 0x017A990C | g_nCombatViewMode | int | 4 | g_RoleSystemCombat (RoleSystem) | +0xE24 | m_teamSlotsB | B | inside member m_teamSlotsB:_inline_RoleSystem_m_teamSlotsB span +0xC00..+0xFBC |
| 0x017A9910 | dwInitParam | int | 4 | g_RoleSystemCombat (RoleSystem) | +0xE28 | m_teamSlotsB | B | inside member m_teamSlotsB:_inline_RoleSystem_m_teamSlotsB span +0xC00..+0xFBC |
| 0x017A9914 | g_hCombatDlg1 | int | 4 | g_RoleSystemCombat (RoleSystem) | +0xE2C | m_teamSlotsB | B | inside member m_teamSlotsB:_inline_RoleSystem_m_teamSlotsB span +0xC00..+0xFBC |
| 0x017A9918 | g_hCombatDlg2 | int | 4 | g_RoleSystemCombat (RoleSystem) | +0xE30 | m_teamSlotsB | B | inside member m_teamSlotsB:_inline_RoleSystem_m_teamSlotsB span +0xC00..+0xFBC |
| 0x017A991C | g_nActorRenderCount | int | 4 | g_RoleSystemCombat (RoleSystem) | +0xE34 | m_teamSlotsB | B | inside member m_teamSlotsB:_inline_RoleSystem_m_teamSlotsB span +0xC00..+0xFBC |
| 0x017A9920 | g_hCBStageCamDlg | int | 4 | g_RoleSystemCombat (RoleSystem) | +0xE38 | m_teamSlotsB | B | inside member m_teamSlotsB:_inline_RoleSystem_m_teamSlotsB span +0xC00..+0xFBC |
| 0x017A9924 | byte_17A9924 | BYTE | ? | g_RoleSystemCombat (RoleSystem) | +0xE3C | m_teamSlotsB | B | inside member m_teamSlotsB:_inline_RoleSystem_m_teamSlotsB span +0xC00..+0xFBC |
| 0x017A9925 | byte_17A9925 | BYTE | ? | g_RoleSystemCombat (RoleSystem) | +0xE3D | m_teamSlotsB | B | inside member m_teamSlotsB:_inline_RoleSystem_m_teamSlotsB span +0xC00..+0xFBC |
| 0x017A9926 | g_bWPARAM_17A9926 | int | 4 | g_RoleSystemCombat (RoleSystem) | +0xE3E | m_teamSlotsB | B | inside member m_teamSlotsB:_inline_RoleSystem_m_teamSlotsB span +0xC00..+0xFBC |
| 0x017A9927 | byte_17A9927 | BYTE | ? | g_RoleSystemCombat (RoleSystem) | +0xE3F | m_teamSlotsB | B | inside member m_teamSlotsB:_inline_RoleSystem_m_teamSlotsB span +0xC00..+0xFBC |
| 0x017A9930 | byte_17A9930 | BYTE | ? | g_RoleSystemCombat (RoleSystem) | +0xE48 | m_teamSlotsB | B | inside member m_teamSlotsB:_inline_RoleSystem_m_teamSlotsB span +0xC00..+0xFBC |
| 0x017A9931 | byte_17A9931 | BYTE | ? | g_RoleSystemCombat (RoleSystem) | +0xE49 | m_teamSlotsB | B | inside member m_teamSlotsB:_inline_RoleSystem_m_teamSlotsB span +0xC00..+0xFBC |
| 0x017A9932 | byte_17A9932 | BYTE | ? | g_RoleSystemCombat (RoleSystem) | +0xE4A | m_teamSlotsB | B | inside member m_teamSlotsB:_inline_RoleSystem_m_teamSlotsB span +0xC00..+0xFBC |
| 0x017A9933 | byte_17A9933 | BYTE | ? | g_RoleSystemCombat (RoleSystem) | +0xE4B | m_teamSlotsB | B | inside member m_teamSlotsB:_inline_RoleSystem_m_teamSlotsB span +0xC00..+0xFBC |
| 0x017A9934 | byte_17A9934 | BYTE | ? | g_RoleSystemCombat (RoleSystem) | +0xE4C | m_teamSlotsB | B | inside member m_teamSlotsB:_inline_RoleSystem_m_teamSlotsB span +0xC00..+0xFBC |
| 0x017A9935 | byte_17A9935 | BYTE | ? | g_RoleSystemCombat (RoleSystem) | +0xE4D | m_teamSlotsB | B | inside member m_teamSlotsB:_inline_RoleSystem_m_teamSlotsB span +0xC00..+0xFBC |
| 0x017A9936 | byte_17A9936 | BYTE | ? | g_RoleSystemCombat (RoleSystem) | +0xE4E | m_teamSlotsB | B | inside member m_teamSlotsB:_inline_RoleSystem_m_teamSlotsB span +0xC00..+0xFBC |
| 0x017A9937 | byte_17A9937 | BYTE | ? | g_RoleSystemCombat (RoleSystem) | +0xE4F | m_teamSlotsB | B | inside member m_teamSlotsB:_inline_RoleSystem_m_teamSlotsB span +0xC00..+0xFBC |
| 0x017A9938 | byte_17A9938 | BYTE | ? | g_RoleSystemCombat (RoleSystem) | +0xE50 | m_teamSlotsB | B | inside member m_teamSlotsB:_inline_RoleSystem_m_teamSlotsB span +0xC00..+0xFBC |
| 0x017A993C | g_nCCBUISelectedRole | int | 4 | g_RoleSystemCombat (RoleSystem) | +0xE54 | m_teamSlotsB | B | inside member m_teamSlotsB:_inline_RoleSystem_m_teamSlotsB span +0xC00..+0xFBC |
| 0x017A9940 | g_nCCBUI_17A9940 | int | 4 | g_RoleSystemCombat (RoleSystem) | +0xE58 | m_teamSlotsB | B | inside member m_teamSlotsB:_inline_RoleSystem_m_teamSlotsB span +0xC00..+0xFBC |
| 0x017A9944 | byte_17A9944 | BYTE | ? | g_RoleSystemCombat (RoleSystem) | +0xE5C | m_teamSlotsB | B | inside member m_teamSlotsB:_inline_RoleSystem_m_teamSlotsB span +0xC00..+0xFBC |
| 0x017A9945 | byte_17A9945 | BYTE | ? | g_RoleSystemCombat (RoleSystem) | +0xE5D | m_teamSlotsB | B | inside member m_teamSlotsB:_inline_RoleSystem_m_teamSlotsB span +0xC00..+0xFBC |
| 0x017A9946 | g_bCommandEdited | int | 4 | g_RoleSystemCombat (RoleSystem) | +0xE5E | m_teamSlotsB | B | inside member m_teamSlotsB:_inline_RoleSystem_m_teamSlotsB span +0xC00..+0xFBC |
| 0x017A9947 | byte_17A9947 | BYTE | ? | g_RoleSystemCombat (RoleSystem) | +0xE5F | m_teamSlotsB | B | inside member m_teamSlotsB:_inline_RoleSystem_m_teamSlotsB span +0xC00..+0xFBC |
| 0x017A9948 | byte_17A9948 | BYTE | ? | g_RoleSystemCombat (RoleSystem) | +0xE60 | m_teamSlotsB | B | inside member m_teamSlotsB:_inline_RoleSystem_m_teamSlotsB span +0xC00..+0xFBC |
| 0x017A9949 | byte_17A9949 | BYTE | ? | g_RoleSystemCombat (RoleSystem) | +0xE61 | m_teamSlotsB | B | inside member m_teamSlotsB:_inline_RoleSystem_m_teamSlotsB span +0xC00..+0xFBC |
| 0x017A994A | byte_17A994A | BYTE | ? | g_RoleSystemCombat (RoleSystem) | +0xE62 | m_teamSlotsB | B | inside member m_teamSlotsB:_inline_RoleSystem_m_teamSlotsB span +0xC00..+0xFBC |
| 0x017A994B | byte_17A994B | BYTE | ? | g_RoleSystemCombat (RoleSystem) | +0xE63 | m_teamSlotsB | B | inside member m_teamSlotsB:_inline_RoleSystem_m_teamSlotsB span +0xC00..+0xFBC |
| 0x017A994C | byte_17A994C | BYTE | ? | g_RoleSystemCombat (RoleSystem) | +0xE64 | m_teamSlotsB | B | inside member m_teamSlotsB:_inline_RoleSystem_m_teamSlotsB span +0xC00..+0xFBC |
| 0x017A994D | byte_17A994D | BYTE | ? | g_RoleSystemCombat (RoleSystem) | +0xE65 | m_teamSlotsB | B | inside member m_teamSlotsB:_inline_RoleSystem_m_teamSlotsB span +0xC00..+0xFBC |
| 0x017A994E | byte_17A994E | BYTE | ? | g_RoleSystemCombat (RoleSystem) | +0xE66 | m_teamSlotsB | B | inside member m_teamSlotsB:_inline_RoleSystem_m_teamSlotsB span +0xC00..+0xFBC |
| 0x017A994F | byte_17A994F | BYTE | ? | g_RoleSystemCombat (RoleSystem) | +0xE67 | m_teamSlotsB | B | inside member m_teamSlotsB:_inline_RoleSystem_m_teamSlotsB span +0xC00..+0xFBC |
| 0x017A9950 | unk_17A9950 | int | 4 | g_RoleSystemCombat (RoleSystem) | +0xE68 | m_teamSlotsB | B | inside member m_teamSlotsB:_inline_RoleSystem_m_teamSlotsB span +0xC00..+0xFBC |
| 0x017A9A50 | unk_17A9A50 | int | 4 | g_RoleSystemCombat (RoleSystem) | +0xF68 | m_teamSlotsB | B | inside member m_teamSlotsB:_inline_RoleSystem_m_teamSlotsB span +0xC00..+0xFBC |
| 0x017A9B50 | unk_17A9B50 | int | 4 | g_RoleSystemCombat (RoleSystem) | +0x1068 | m_configData | B | inside member m_configData:int[96] span +0x1000..+0x1184 |
| 0x017A9C50 | g_AISelectItems | int | 4 | g_RoleSystemCombat (RoleSystem) | +0x1168 | m_configData | B | inside member m_configData:int[96] span +0x1000..+0x1184 |
| 0x017A9D50 | g_AISelectSkills | int | 4 | g_RoleSystemCombat (RoleSystem) | +0x1268 | m_partyUI3 | B | inside member m_partyUI3:UIItem span +0x11A8..+0x1290 |
| 0x017A9E50 | g_AISelectHealItems | int | 4 | g_RoleSystemCombat (RoleSystem) | +0x1368 | m_teamData3 | B | inside member m_teamData3:int[29] span +0x1290..+0x1968 |
| 0x017A9F50 | dword_17A9F50 | int | 4 | g_RoleSystemCombat (RoleSystem) | +0x1468 | m_teamData3 | B | inside member m_teamData3:int[29] span +0x1290..+0x1968 |
| 0x017AA050 | dword_17AA050 | int | 4 | g_RoleSystemCombat (RoleSystem) | +0x1568 | m_teamData3 | B | inside member m_teamData3:int[29] span +0x1290..+0x1968 |
| 0x017AA150 | dword_17AA150 | int | 4 | g_RoleSystemCombat (RoleSystem) | +0x1668 | m_teamData3 | B | inside member m_teamData3:int[29] span +0x1290..+0x1968 |
| 0x017AA250 | dword_17AA250 | int | 4 | g_RoleSystemCombat (RoleSystem) | +0x1768 | m_teamData3 | B | inside member m_teamData3:int[29] span +0x1290..+0x1968 |
| 0x017AA350 | dword_17AA350 | int | 4 | g_RoleSystemCombat (RoleSystem) | +0x1868 | m_teamData3 | B | inside member m_teamData3:int[29] span +0x1290..+0x1968 |
| 0x017AA550 | g_afRoleDebuffTickFactor | float | 4 | g_RoleSystemCombat (RoleSystem) | +0x1A68 | dword_17AA450 | B | inside member dword_17AA450:int span +0x1968..+0x21F4 |
| 0x017AA800 | flt_17AA800 | float | 4 | g_RoleSystemCombat (RoleSystem) | +0x1D18 | dword_17AA450 | B | inside member dword_17AA450:int span +0x1968..+0x21F4 |
| 0x017AA808 | dword_17AA808 | int | 4 | g_RoleSystemCombat (RoleSystem) | +0x1D20 | dword_17AA450 | B | inside member dword_17AA450:int span +0x1968..+0x21F4 |
| 0x017AA818 | dword_17AA818 | int | 4 | g_RoleSystemCombat (RoleSystem) | +0x1D30 | dword_17AA450 | B | inside member dword_17AA450:int span +0x1968..+0x21F4 |
| 0x017AA828 | dword_17AA828 | int | 4 | g_RoleSystemCombat (RoleSystem) | +0x1D40 | dword_17AA450 | B | inside member dword_17AA450:int span +0x1968..+0x21F4 |
| 0x017AA838 | dword_17AA838 | int | 4 | g_RoleSystemCombat (RoleSystem) | +0x1D50 | dword_17AA450 | B | inside member dword_17AA450:int span +0x1968..+0x21F4 |
| 0x017AA848 | dword_17AA848 | int | 4 | g_RoleSystemCombat (RoleSystem) | +0x1D60 | dword_17AA450 | B | inside member dword_17AA450:int span +0x1968..+0x21F4 |
| 0x017AA858 | dword_17AA858 | int | 4 | g_RoleSystemCombat (RoleSystem) | +0x1D70 | dword_17AA450 | B | inside member dword_17AA450:int span +0x1968..+0x21F4 |
| 0x017AA870 | g_CCBStageState | unsigned char | 1 | g_RoleSystemCombat (RoleSystem) | +0x1D88 | dword_17AA450 | B | inside member dword_17AA450:int span +0x1968..+0x21F4 |
| 0x017AA880 | g_nCBStageFlags | int[8] | 32 | g_RoleSystemCombat (RoleSystem) | +0x1D98 | dword_17AA450 | B | inside member dword_17AA450:int span +0x1968..+0x21F4 |
| 0x017AA8A0 | g_nCBRoleAnimData | int[24] | 96 | g_RoleSystemCombat (RoleSystem) | +0x1DB8 | dword_17AA450 | B | inside member dword_17AA450:int span +0x1968..+0x21F4 |
| 0x017AA914 | dword_17AA914 | int | 4 | g_RoleSystemCombat (RoleSystem) | +0x1E2C | dword_17AA450 | B | inside member dword_17AA450:int span +0x1968..+0x21F4 |
| 0x017AA918 | dword_17AA918 | int | 4 | g_RoleSystemCombat (RoleSystem) | +0x1E30 | dword_17AA450 | B | inside member dword_17AA450:int span +0x1968..+0x21F4 |
| 0x017AA91C | byte_17AA91C | int | 4 | g_RoleSystemCombat (RoleSystem) | +0x1E34 | dword_17AA450 | B | inside member dword_17AA450:int span +0x1968..+0x21F4 |
| 0x017AA920 | byte_17AA920 | char[256] | 256 | g_RoleSystemCombat (RoleSystem) | +0x1E38 | dword_17AA450 | B | inside member dword_17AA450:int span +0x1968..+0x21F4 |
| 0x017AAA20 | dword_17AAA20 | int | 4 | g_RoleSystemCombat (RoleSystem) | +0x1F38 | dword_17AA450 | B | inside member dword_17AA450:int span +0x1968..+0x21F4 |
| 0x017AAA24 | dword_17AAA24 | int | 4 | g_RoleSystemCombat (RoleSystem) | +0x1F3C | dword_17AA450 | B | inside member dword_17AA450:int span +0x1968..+0x21F4 |
| 0x017AAA28 | dword_17AAA28 | int | 4 | g_RoleSystemCombat (RoleSystem) | +0x1F40 | dword_17AA450 | B | inside member dword_17AA450:int span +0x1968..+0x21F4 |
| 0x017AAA2C | byte_17AAA2C | int | 4 | g_RoleSystemCombat (RoleSystem) | +0x1F44 | dword_17AA450 | B | inside member dword_17AA450:int span +0x1968..+0x21F4 |
| 0x017AAD54 | g_fCombatHalfParam | int | 4 | g_CombatTaskData (tagCombatTaskData) | +0x8 | m_nEffParamBase | B | inside member m_nEffParamBase:int[2] span +0x0..+0xC |
| 0x017ABCDC | g_fCombatTimer | int | 4 | g_StageRoleData (tagStageRoleData) | +0x7C | m_nEffParam6 | B | inside member m_nEffParam6:float span +0x78..+0x84 |
| 0x005D558C | FileName | int | 4 | stru_5D550C (Logger) | +0x80 | m_callbacks | C | C: owner stru_5D550C 是字符串池，不是结构体实例 |
| 0x005D5FE8 | g_nTargetSlot | int | 4 | stru_5D550C (Logger) | +0xADC | m_callbacks | C | C: owner stru_5D550C 是字符串池，不是结构体实例 |
| 0x00AA0B00 | g_PlayerAttBuffer | ARC_PlayerAtt | 1412 | g_ScreenMode (gbBinkVideo) | +0x66328 | m_Cpk | C | C: owner gbBinkVideo(1,835,912B) 与内部独立实例重叠，尺寸/归属可疑 |
| 0x00AABC03 | dword_AABC03 | unsigned int | 4 | g_ScreenMode (gbBinkVideo) | +0x7142B | m_Cpk | C | C: owner gbBinkVideo(1,835,912B) 与内部独立实例重叠，尺寸/归属可疑 |
| 0x00AABC04 | dword_AABC04 | int | 4 | g_ScreenMode (gbBinkVideo) | +0x7142C | m_Cpk | C | C: owner gbBinkVideo(1,835,912B) 与内部独立实例重叠，尺寸/归属可疑 |
| 0x00AABEF6 | g_PalScriptTemplate | unsigned char[] | ? | g_ScreenMode (gbBinkVideo) | +0x7171E | m_Cpk | C | C: owner gbBinkVideo(1,835,912B) 与内部独立实例重叠，尺寸/归属可疑 |
| 0x00AABEF7 | dword_AABEF7 | unsigned int | 4 | g_ScreenMode (gbBinkVideo) | +0x7171F | m_Cpk | C | C: owner gbBinkVideo(1,835,912B) 与内部独立实例重叠，尺寸/归属可疑 |
| 0x00AABEF8 | byte_AABEF8 | int | 4 | g_ScreenMode (gbBinkVideo) | +0x71720 | m_Cpk | C | C: owner gbBinkVideo(1,835,912B) 与内部独立实例重叠，尺寸/归属可疑 |
| 0x00AABEF9 | byte_AABEF9 | int | 4 | g_ScreenMode (gbBinkVideo) | +0x71721 | m_Cpk | C | C: owner gbBinkVideo(1,835,912B) 与内部独立实例重叠，尺寸/归属可疑 |
| 0x00ABAB09 | byte_ABAB09 | char[5367] | 5367 | g_ScreenMode (gbBinkVideo) | +0x80331 | m_Cpk | C | C: owner gbBinkVideo(1,835,912B) 与内部独立实例重叠，尺寸/归属可疑 |
| 0x00ABC000 | byte_ABC000 | int | 4 | g_ScreenMode (gbBinkVideo) | +0x81828 | m_Cpk | C | C: owner gbBinkVideo(1,835,912B) 与内部独立实例重叠，尺寸/归属可疑 |
| 0x00ABC001 | byte_ABC001 | int | 4 | g_ScreenMode (gbBinkVideo) | +0x81829 | m_Cpk | C | C: owner gbBinkVideo(1,835,912B) 与内部独立实例重叠，尺寸/归属可疑 |
| 0x00ABC002 | word_ABC002 | int | 4 | g_ScreenMode (gbBinkVideo) | +0x8182A | m_Cpk | C | C: owner gbBinkVideo(1,835,912B) 与内部独立实例重叠，尺寸/归属可疑 |
| 0x00ABC00B | dword_ABC00B | unsigned int | 4 | g_ScreenMode (gbBinkVideo) | +0x81833 | m_Cpk | C | C: owner gbBinkVideo(1,835,912B) 与内部独立实例重叠，尺寸/归属可疑 |
| 0x00ABC00C | byte_ABC00C | int | 4 | g_ScreenMode (gbBinkVideo) | +0x81834 | m_Cpk | C | C: owner gbBinkVideo(1,835,912B) 与内部独立实例重叠，尺寸/归属可疑 |
| 0x00ABC00D | byte_ABC00D | int | 4 | g_ScreenMode (gbBinkVideo) | +0x81835 | m_Cpk | C | C: owner gbBinkVideo(1,835,912B) 与内部独立实例重叠，尺寸/归属可疑 |
| 0x00ABC00E | word_ABC00E | int | 4 | g_ScreenMode (gbBinkVideo) | +0x81836 | m_Cpk | C | C: owner gbBinkVideo(1,835,912B) 与内部独立实例重叠，尺寸/归属可疑 |
| 0x00ABCD00 | g_PlayerAttBuffer2 | ARC_PlayerAtt | 1412 | g_ScreenMode (gbBinkVideo) | +0x82528 | m_Cpk | C | C: owner gbBinkVideo(1,835,912B) 与内部独立实例重叠，尺寸/归属可疑 |
| 0x00ABD000 | g_PlayerAttTemplate | int | 4 | g_ScreenMode (gbBinkVideo) | +0x82828 | m_Cpk | C | C: owner gbBinkVideo(1,835,912B) 与内部独立实例重叠，尺寸/归属可疑 |
| 0x00ABE000 | byte_ABE000 | int | 4 | g_ScreenMode (gbBinkVideo) | +0x83828 | m_Cpk | C | C: owner gbBinkVideo(1,835,912B) 与内部独立实例重叠，尺寸/归属可疑 |
| 0x00ABE00B | byte_ABE00B | int | 4 | g_ScreenMode (gbBinkVideo) | +0x83833 | m_Cpk | C | C: owner gbBinkVideo(1,835,912B) 与内部独立实例重叠，尺寸/归属可疑 |
| 0x00C10DF0 | g_pathFinder | AStarPathFinder | 24 | g_palScript (PalScript) | +0x488 | m_RoleSlotArray | C | C: 该地址本身是另一结构体全局实例（独立对象），不构成 owner 成员视图 |
| 0x00D8BC20 | g_vRotateAxis | gbVec3D | 12 | g_ScriptSystemData (ScriptSystemData) | +0x908 | m_nTodo_900 | C | C: 该地址本身是另一结构体全局实例（独立对象），不构成 owner 成员视图 |
| 0x00D8C328 | g_apSceneScriptPtrs | PtrArray | 16 | g_ScriptSystemData (ScriptSystemData) | +0x1010 | m_CmdObjArray0 | C | C: 该地址本身是另一结构体全局实例（独立对象），不构成 owner 成员视图 |
| 0x00DBA260 | g_UIListBoxDlg | UIListBox | 72 | g_gamefrm (UIGameFrm) | +0x290 | m_bAnimLoop | C | C: 该地址本身是另一结构体全局实例（独立对象），不构成 owner 成员视图 |
| 0x00DBAF10 | g_UISceneMapDlg | UISceneMap | 1108 | g_gamefrm (UIGameFrm) | +0xF40 | m_SceneMap | C | C: 该地址本身是另一结构体全局实例（独立对象），不构成 owner 成员视图 |
| 0x00DBB364 | g_CCBEditorInst | CCBEditor | 9624 | g_gamefrm (UIGameFrm) | +0x1394 | m_pDialog | C | C: 该地址本身是另一结构体全局实例（独立对象），不构成 owner 成员视图 |

## §7 复跑脚本

```python
#!/usr/bin/env python3
import json, re
from collections import Counter
G = json.load(open('data/annotations/globals.json'))
S = json.load(open('asm/pal3/ida_structs.json'))
def va(k): return int(k, 16)
def size_of(t):
    t = (t or '').strip()
    m = re.match(r'(.+?)\[(\d+)\]$', t)
    if m:
        b = size_of(m.group(1)); return b * int(m.group(2)) if b else None
    base = {'char':1,'unsigned char':1,'_BYTE':1,'byte':1,'bool':1,'short':2,'unsigned short':2,
            '_WORD':2,'wchar_t':2,'int':4,'unsigned int':4,'long':4,'unsigned long':4,'float':4,
            'DWORD':4,'_DWORD':4,'BOOL':4,'double':8,'__int64':8,'unsigned __int64':8}
    if t in base: return base[t]
    if t.endswith('*'): return 4
    return S[t]['size'] if t in S and S[t].get('size') else None
insts = [(va(k), (v.get('type') or '').strip(), k, v.get('name'))
         for k, v in G.items()
         if (v.get('type') or '').strip() in S and S[(v.get('type') or '').strip()].get('size')]
rows = []
for k, v in G.items():
    a = va(k); gt = (v.get('type') or '').strip()
    for b, t, ok, on in insts:
        sz = S[t]['size']
        if b < a < b + sz:
            off = a - b
            mems = S[t].get('data_members') or []
            exact = [m for m in mems if m.get('offset') == off]
            prev = [m for m in mems if m.get('offset', 0) <= off]
            mem = exact[0] if exact else (prev[-1] if prev else None)
            nxt = [m['offset'] for m in mems if m.get('offset', 0) > mem['offset']] if mem else []
            mend = (nxt[0] if nxt else sz) if mem else None
            same = bool(exact) and (mem.get('type') or '').strip() == gt
            tier = 'C' if (on in ('stru_5D550C', 'g_ScreenMode') or gt in S) else ('A' if same else 'B')
            rows.append(dict(a=a, owner=on, cls=t, off=off, name=v.get('name'), gtype=gt,
                             tier=tier, mem=mem, msize=(mend - mem['offset']) if mem else None))
            break
print(Counter(r['tier'] for r in rows), 'total', len(rows))
```

预期输出：`Counter({'B': 349, 'A': 10, 'C': 27}) total 386`。

## §8 未修改注解的证据

`git status --porcelain data/annotations` 当前输出：

```
 M data/annotations/annotation_schema.json
 M data/annotations/globals.json
```

这两项 mtime 均为 `2026-12-03 15:09:57`，早于本卡认领（15:30），是他人遗留的在途改动；本卡只新增本 doc，`data/annotations/structs/` 无变更。
