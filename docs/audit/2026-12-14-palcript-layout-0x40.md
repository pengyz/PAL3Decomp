# #750 PalScript 0x44..0x614 成员表定界：0x40 整体位移根因 + 行级补丁清单
- 生成时间：2026-12-14T17:15:23+08:00；只读，未改 annotations/pal3/src/pipeline。
## §0 结论
**(a) 0x40 整体位移不是成员表偏移错，而是 `PalScript.json` 缺 `base_size:68`。** `bases` 是 `UIWnd`（binary_size=68），但 JSON 没有 `base_size`；`pipeline/ida/apply_annotations.py:528-536` 在 `base_size=0` 时丢弃 `base_class`，IDA 导出 `PalScript.bases=[]`；`emit_headers.py:3122/3139/3311/3316` 在成员循环里从 `start_off=0` 补 `_gap_004[64]`。补 `"base_size": 68` 后，0x44 以后成员偏移无需任何修改。
**(b) 0x5B8..0x613 的 gap 是 `m_szDialog1` union 的未标注尾部（推断）。** `m_szDialog1@0x514` 到 `m_szDialog2@0x614` 差 0x100；overlay 最后字段 `pScriptPtrC` 相对0xA0（绝对0x5B4）+4=0xA4（绝对0x5B8），此后92B无方法访问；目前只能由「下一成员在0x614」推 0x100 分配，不能由块访问直接证明。补 `_tail_5B8 char[92]` 是声明性补齐，不改变访问。
## §1 根因证据链
```text
$ python3 tools/layout_probe.py PalScript
PalScript        ann_size=2176    msvc_size=None    drift=65  DRIFT
   首个分歧: _gap_004 注解 4 → 实际 68 (Δ+64)

$ python3 tools/layout_probe.py UIWnd
UIWnd            ann_size=68      msvc_size=None    drift=0  OK
```
`pipeline/ida/apply_annotations.py:528-536`：`base_class = struct_info.get("base_class")`、`base_size = struct_info.get("base_size",0)`；`if base_class and not base_size: base_class=None`。`PalScript` 当前 `base_size` 缺失 → 丢弃 `UIWnd` → `asm/pal3/ida_structs.json` 的 `PalScript.bases=[]`。
`pipeline/gen/stages/emit_headers.py:3122` 读 `base_size`、`:3139` F18 推导、`:3311/3316` 成员循环生成 `char _gap_%03X[...]`；`start_off=base_size` 在 `:3191` 附近。缺口在 apply 前的注解元数据，不在成员表。
关键成员边界指令：
- `0x18C`：`0x421560` SetAction `lea edx,[ecx+0x18c]`；`0x421ca0` `lea esi,[edi+0x1d4]` + `add esi,0x380`（元素步长0x380=896）
- `0x44`：`0x43A1AA` `mov [esi+0x44],0x41200000`；`0x48`：`0x43A19B` `mov [esi+0x48],edi`；`0x4C`：`0x43A185` `lea ecx,[esi+0x4c]`→`call 0x445ea0`；`0x90/0x94`：`0x43A195/0x43A19E` `mov [esi+off],edi`；`0x9C`：`0x43A1B1` `mov [esi+0x9c],-1`
## §2 0x44..0x614 成员表（区间内 60 项；跨度=至下一成员，含 padding）
> **41/60 行无直接访问，边界由邻接成员/IDA data_members 推出（非指令证据）**；其余行有 ctor 写点、decomp 名称引用或 union 步长指令。QA 口径是 45 行「无直接访问」；本轮补了 4 行名称级 decomp 引用后，严格仍无任何证据的是 41 行。
| old off | new off | name | type | span | evidence |
|---:|---:|---|---|---:|---|
| 0x44 | 0x44 | `m_fTimerLimit` | `float` | 0x4 | ctor 0x43A1AA `c7 46 44 00 00 20 41  mov [esi+0x44],0x41200000` |
| 0x48 | 0x48 | `m_fTimerAccum` | `float` | 0x4 | ctor 0x43A19B `89 7e 48  mov [esi+0x48],edi` (edi=0) |
| 0x4C | 0x4C | `m_pRoleEmoteWnd` | `_BYTE[68]` | 0x44 | ctor 0x43A185 `8d 4e 4c  lea ecx,[esi+0x4c]` → `call 0x445ea0` (68B ZeroInit) |
| 0x90 | 0x90 | `m_pCurrentTask` | `union` | 0x4 | ctor 0x43A195 `89 be 90 00 00 00  mov [esi+0x90],edi` (edi=0) |
| 0x94 | 0x94 | `m_pTaskPtr` | `void*` | 0x4 | ctor 0x43A19E `89 be 94 00 00 00  mov [esi+0x94],edi` |
| 0x98 | 0x98 | `m_nTimerCount` | `int` | 0x4 | decomp `PalScript_Updateint_int_0043a3e0.json:29` `m_nTimerCount = this->m_nTimerCount;` |
| 0x9C | 0x9C | `m_nWaitTimer` | `int` | 0x4 | ctor 0x43A1B1 `c7 86 9c 00 00 00 ff ff ff ff  mov [esi+0x9c],-1` |
| 0xA0 | 0xA0 | `m_nAnimState` | `int` | 0x4 | decomp `PalScript_Rendervoid_0043a270.json:19` `m_nAnimState = this->m_nAnimState;` |
| 0xA4 | 0xA4 | `m_nSnowParticles` | `int` | 0x4 | 边界=下一成员起始；该类无直接写点 |
| 0xA8 | 0xA8 | `m_nItemCheck` | `int` | 0x4 | 边界=下一成员起始；该类无直接写点 |
| 0xAC | 0xAC | `m_bEmoteFlags` | `unsigned char[4]` | 0x4 | 边界=下一成员起始；该类无直接写点 |
| 0xB0 | 0xB0 | `m_RoleEmoteData` | `int` | 0x4 | 边界=下一成员起始；该类无直接写点 |
| 0xB4 | 0xB4 | `m_unk_0xB4` | `unsigned int` | 0x4 | 边界=下一成员起始；该类无直接写点 |
| 0xB8 | 0xB8 | `m_unk_0xB8` | `unsigned int` | 0x8 | 边界=下一成员起始；该类无直接写点 |
| 0xC0 | 0xC0 | `m_unk_0xC0` | `unsigned int` | 0x4 | 边界=下一成员起始；该类无直接写点 |
| 0xC4 | 0xC4 | `m_pTexture` | `gbTexture *` | 0x4 | decomp `PalScript_OpenScriptchar_const_char_0043aa00.json:15` `m_pTexture = this->m_pTexture;` |
| 0xC8 | 0xC8 | `m_pTextureInfo` | `_PlugInfo *` | 0x8 | decomp `PalScript_OpenScriptchar_const_char_0043aa00.json:23` `this->m_pTextureInfo = (_PlugInfo *)TextureLibDataBase::CreateParentData(` |
| 0xD0 | 0xD0 | `m_unk_0xD0` | `unsigned int` | 0x4 | 边界=下一成员起始；该类无直接写点 |
| 0xD4 | 0xD4 | `m_RoleEmoteSub` | `int` | 0x4 | 边界=下一成员起始；该类无直接写点 |
| 0xD8 | 0xD8 | `m_nTodo_0D8` | `int` | 0x4 | 边界=下一成员起始；该类无直接写点 |
| 0xDC | 0xDC | `m_nRoleCount` | `int` | 0x4 | decomp `PalScript_BindRolesToStagevoid_00421ca0.json:11` `if ( this->m_nRoleCount > 0 )` |
| 0xE0 | 0xE0 | `m_unk_0xE0` | `unsigned int` | 0x4 | 边界=下一成员起始；该类无直接写点 |
| 0xE4 | 0xE4 | `m_unk_0xE4` | `unsigned int` | 0x4 | 边界=下一成员起始；该类无直接写点 |
| 0xE8 | 0xE8 | `m_unk_0xE8` | `unsigned int` | 0x4 | 边界=下一成员起始；该类无直接写点 |
| 0xEC | 0xEC | `m_nScriptState` | `int` | 0x4 | 边界=下一成员起始；该类无直接写点 |
| 0xF0 | 0xF0 | `m_bCamActive` | `unsigned char` | 0x4 | 边界=下一成员起始；该类无直接写点 |
| 0xF4 | 0xF4 | `m_bSoundType` | `unsigned char` | 0x4 | decomp `PalScript_StopSound3Dvoid_0042c700.json:5` `if ( this->m_bSoundType == 43 )` |
| 0xF8 | 0xF8 | `m_fCamScale` | `float` | 0x4 | 边界=下一成员起始；该类无直接写点 |
| 0xFC | 0xFC | `m_fScaleX` | `float` | 0x4 | 边界=下一成员起始；该类无直接写点 |
| 0x100 | 0x100 | `m_nUpdateState` | `int` | 0x4 | 边界=下一成员起始；该类无直接写点 |
| 0x104 | 0x104 | `m_WaitObjList` | `PtrArray` | 0x10 | 边界=下一成员起始；该类无直接写点 |
| 0x114 | 0x114 | `m_fRenderScaleX` | `float` | 0x4 | 边界=下一成员起始；该类无直接写点 |
| 0x118 | 0x118 | `m_fScaleY` | `float` | 0x4 | 边界=下一成员起始；该类无直接写点 |
| 0x11C | 0x11C | `m_fScaleZ` | `float` | 0x4 | 边界=下一成员起始；该类无直接写点 |
| 0x120 | 0x120 | `m_unk_0x120` | `unsigned int` | 0x4 | 边界=下一成员起始；该类无直接写点 |
| 0x124 | 0x124 | `m_fInterval` | `float` | 0x4 | decomp `PalScript_GetRayToScreenvoid_int_00439fe0.json:11` `gbCamera::GetRayToScreen((gbCamera *)LODWORD(this->m_fInterval), v4, v5, &v6);` |
| 0x128 | 0x128 | `m_fElapsed` | `float` | 0x8 | decomp `PalScriptWaitTimer_UpdateIdleTimervoid_004382a0.json:7` `v1 = v3 + this->m_fElapsed;` |
| 0x130 | 0x130 | `m_unk_0x130` | `unsigned int` | 0x4 | 边界=下一成员起始；该类无直接写点 |
| 0x134 | 0x134 | `m_unk_0x134` | `unsigned int` | 0x4 | 边界=下一成员起始；该类无直接写点 |
| 0x138 | 0x138 | `m_nTodo_138` | `int` | 0x8 | 边界=下一成员起始；该类无直接写点 |
| 0x140 | 0x140 | `m_unk_0x140` | `unsigned int` | 0x4 | 边界=下一成员起始；该类无直接写点 |
| 0x144 | 0x144 | `m_unk_0x144` | `unsigned int` | 0x4 | 边界=下一成员起始；该类无直接写点 |
| 0x148 | 0x148 | `m_unk_0x148` | `unsigned int` | 0x4 | 边界=下一成员起始；该类无直接写点 |
| 0x14C | 0x14C | `m_nScriptCount` | `int` | 0x4 | decomp `PalScriptMgr_UpdateScriptRolesdouble_int_int_0042b5b0.json:52` `if ( m_nExecRangeD != 11 \|\| !this->m_nScriptCount && (v6 = UISceneUpdate(), _strcmpi((const char *)v6, aM02)) )` |
| 0x150 | 0x150 | `m_unk_0x150` | `unsigned int` | 0x4 | 边界=下一成员起始；该类无直接写点 |
| 0x154 | 0x154 | `m_unk_0x154` | `unsigned int` | 0x4 | 边界=下一成员起始；该类无直接写点 |
| 0x158 | 0x158 | `m_unk_0x158` | `unsigned int` | 0x8 | 边界=下一成员起始；该类无直接写点 |
| 0x160 | 0x160 | `m_EncampConfig` | `int` | 0x4 | decomp `PalScript_LoadEncampConfigvoid_0052be40.json:6` `p_m_EncampConfig = &this->m_EncampConfig;` |
| 0x164 | 0x164 | `m_unk_0x164` | `unsigned int` | 0x4 | 边界=下一成员起始；该类无直接写点 |
| 0x168 | 0x168 | `m_unk_0x168` | `unsigned int` | 0x8 | 边界=下一成员起始；该类无直接写点 |
| 0x170 | 0x170 | `m_nRepeatCount` | `int` | 0x4 | 边界=下一成员起始；该类无直接写点 |
| 0x174 | 0x174 | `m_nMaxRepeats` | `int` | 0x4 | 边界=下一成员起始；该类无直接写点 |
| 0x178 | 0x178 | `m_nCycleCount` | `int` | 0x4 | 边界=下一成员起始；该类无直接写点 |
| 0x17C | 0x17C | `m_nMaxCycles` | `int` | 0x4 | 边界=下一成员起始；该类无直接写点 |
| 0x180 | 0x180 | `m_unk_0x180` | `unsigned int` | 0x4 | 边界=下一成员起始；该类无直接写点 |
| 0x184 | 0x184 | `m_unk_0x184` | `unsigned int` | 0x4 | 边界=下一成员起始；该类无直接写点 |
| 0x188 | 0x188 | `m_unk_0x188` | `unsigned int` | 0x4 | 边界=下一成员起始；该类无直接写点 |
| 0x18C | 0x18C | `m_RoleSlotArray` | `union` | 0x384 | `0x421560` SetAction `8d 91 8c 01 00 00  lea edx,[ecx+0x18c]`；`0x421ca0` `8d b7 d4 01 00 00  lea esi,[edi+0x1d4]` + `add esi,0x380`（元素步长0x380=896） |
| 0x510 | 0x510 | `m_nTodo_510` | `int` | 0x4 | m_szDialog1@0x514 前4B；`m_RoleSlotArray` 0x18C+0x380=0x50C，余4B |
| 0x514 | 0x514 | `m_szDialog1` | `union` | 0x100 | m_szDialog2@0x614 − 0x514 = 0x100；overlay pScriptPtrC@相对0xA0，末4B至0xA4；0xA4..0x100 为尚未标注尾部 |

### §2.1 0x44..0x18C 能拿到的直接指令
`0x43A160` 构造函数覆盖：`0x44`(float 20.0)、`0x48`(0)、`0x4C`(68B ZeroInit call)、`0x90`(0)、`0x94`(0)、`0x9C`(-1)。其余 60 项中 19 项有 ctor/decomp/union 级证据（见 evidence 列），41 项只有邻接边界。
### §2.2 0x18C m_RoleSlotArray 三视图
| 视图 | 相对区间 | 关键成员 |
|---|---:|---|
| `slot: tagRoleSlot` | 0x0..0x37F（896B） | 元素本体；`0x421ca0` `add esi,0x380` |
| `overlay` | 0x0..0x37F | `_todo_18D@1`、`m_bRoleAction@52`、`m_nLoadFromFile@116`、`m_fSceneCfg float[48]@164`、`m_nDialogData@384`、`m_nPathState@876`、`m_nOverlapId@880`、`_todo_508@892` |
| `script_state` | 0x1C8..0x35F | `m_pCurrentScript@456`、`m_szSceneUIText char[256]@580`、`_todo_4e8@860` |

> union 实际 896B；0x50C..0x50F 为 4B padding。

### §2.3 区间外 6 项（0x614..0x768，附录）
| off | name | type | span |
|---:|---|---|---:|
| 0x614 | `m_szDialog2` | `char[256]` | 0x100 |
| 0x714 | `m_DialogSub` | `unsigned char` | 0x14 |
| 0x728 | `_todo_730` | `float` | 0xC |
| 0x734 | `m_fSceneTileSize` | `float` | 0x30 |
| 0x764 | `_todo_764` | `int` | 0x4 |
| 0x768 | `m_roleEmoteState` | `int` | 0x118 |

## §3 行级补丁清单
1. `data/annotations/structs/PalScript.json:9`（`"binary_size": 2176` 后）新增 `"base_size": 68`。**这一项单独修复所有 +0x40**；不移动成员。
2. `data/annotations/structs/PalScript.json:1203` 的 `m_szDialog1.type.union[0].overlay.struct` 末尾追加 `{"name":"_tail_5B8","offset":164,"type":"char[92]"}`。声明性补齐，不改变方法访问；只让 union 声明大小 0xA4→0x100。
3. **不动** 0x44..0x614 任一成员 offset/type；`m_szDialog2` 仍 0x614。
4. 顺序：`apply → export（刷新 ida_structs）→ codegen`；只改 JSON 不跑 apply/export 不生效。
## §4 依赖与风险
`PalScript` 无派生类（扫 `data/annotations/structs/*.json` 的 `bases` 0 命中）。真实调用方：
- `PalScript::Cleanup` 0x004318a0 @ pal3/src/Script/PalScript.cpp:1174 → `FreeLoadBuffer`
- `PalScript::LoadFromFile` 0x004318b0 @ pal3/src/Script/PalScript.cpp:1190 → `FreeLoadBuffer`
- `PalScript::FindSaveStateString` 0x00431c10 @ pal3/src/Script/PalScript.cpp:1403 → `SaveLoadState`
- `PalScript::Op_HY_FLY` 0x00436cb0 @ pal3/src/Script/PalScript.cpp:3640 → `GetScriptBufferAddr`
- `PalScript::FreeScriptBuffers` 0x004573a0 @ pal3/src/Script/PalScript.cpp:5956 → `FreeLoadBuffer`

风险：`base_size` 是全局布局元数据，会影响全部 PalScript 成员；必须全链 probe。
## §5 改后复测点
| 函数 | VA | 当前编译偏移 | 修复后预期 |
|---|---:|---|---:|
| GetScriptBufferAddr | 0x523E70 | 0x70C | 0x6CC |
| SaveLoadState | 0x431C00 | 0x244/0x248 | 0x204/0x208 |
| FreeLoadBuffer | 0x4319C0 | 0x240/244/248 | 0x200/204/208 |

```bash
python3 tools/run_apply_export_idalib.py
python3 pipeline/cli.py codegen all
python3 pipeline/cli.py probe s2
python3 pipeline/cli.py match
```
