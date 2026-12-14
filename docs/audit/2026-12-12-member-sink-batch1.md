# #695 成员落地第一批：PalScript 4 + UIManager 1

## 0. 结果

| 项 | 数值 |
|---|---|
| 工单 5 条 | 1 落地 / 4 blocked |
| 落地 | `UIManager::m_pUIQuadRenderEffect` @0x8 |
| blocked | PalScript 0x364 / 0x3E8 / 0x420（同属 `m_RoleSlotArray` 数组内部）；0x734 已有同址 `m_fSceneTileSize` 视图 |
| check | `0 new errors, 8 warnings — PASS` |
| codegen S2 | `probe_census.generated_at=2026-12-12T21:45:14`；`total 231 / ok 230 / fail_own 1`；`sum_errors 8`；失败单元 `pal3/src/Misc/UIBigMap.cpp`（8×C2296，非本卡；见 §4） |
| 写域外改动 | 无。仅 `UIManager.json` 14+/2- |

## 1. UIManager 0x8 落地

`UIManager.json` 原 `_gap_004 char[12]` 拆成：

| offset | name | type | 说明 |
|---|---|---|---|
| 0x4 | `_gap_004` | `char[4]` | 保留原 ctor 首 dword 清零的 gap |
| 0x8 | `m_pUIQuadRenderEffect` | `gbRenderEffect *` | 本卡新增 |
| 0xc | `_gap_00C` | `char[4]` | 原 gap 第三 dword 保留 |

二进制 A 级：

- `0x41f643  mov DWORD PTR [esi+0x8],eax`：`UIManager::LoadShadowTexture` 0x41f5e0 把 `gbEffectMgr::NewRenderEffect("gfxscript\\shadow.gbf",0)` 的返回值写入 `this+8`。
- `0x4b6e6a  mov eax,ds:0xC11760`、`0x4b6eef  mov edx,DWORD PTR ds:0xC11760`：`RenderTarget3::Resolve` 读取 `g_UIManager+8`，作为 `gbRenderEffect*` 第 4 参传 `gbDynVertBuf::RenderUIQuad`。
- 类型由写入源（`NewRenderEffect` 返回效果指针）与调用形（`RenderUIQuad` 第 4 参）双向确定，不是按名字猜。

生成物核验：

```text
pal3/src/UI/UIManager.h:11:    gbRenderEffect * m_pUIQuadRenderEffect; // +0x8
pal3/src/UI/UIManager.cpp:148:  this->m_pUIQuadRenderEffect = ((gbRenderEffect *)((((gbEffectMgr *)gfxMgr->pEffectMgr))->gbEffectMgr::NewRenderEffect("gfxscript\\shadow.gbf", 0)));
```

`UIManager.binary_size` 仍 3756（0xEAC），拆 gap 不改尺寸。`globals.h` 符号数不增：`/tmp/codegen695.log:285  Globals: 2512 in globals.h`（本轮无 tree_sha 产物；变化面=`UIManager.json` + 生成树 `UIManager.h/.cpp`、`asm/pal3/ida_structs.json`、`include/pal3/gen/*`，均由 apply/export/codegen 重生成）。

## 2. PalScript 4 条 blocked

`PalScript.m_RoleSlotArray`：

```text
known_members["0x18C"] name=m_RoleSlotArray
type.union[*].size=896
范围 0x18C..0x50C
```

| 工单偏移 | 名称/语义 | 为何不能另立成员 |
|---|---|---|
| 0x364 | `m_nFullInitState` | 0x18C..0x50C 内；`check` overlap：`m_RoleSlotArray ends@1292 > next m_nFullInitState@868`（868=0x364） |
| 0x3E8 | `m_aMoveProbeOffsets float[12]` | 同上，0x3E8..0x417 在 union 内 |
| 0x420 | `m_vRotationReset gbVec3D` | 同上，0x420..0x42B 在 union 内 |
| 0x734 | `m_fSceneTileSize` | 已有同址 `m_fSceneTileSize float`；`0x734` 是 `flt_C1109C`/`g_fTileWidth` 的同址视图，按 blocked-normalized 保留原字段，不覆盖 |

正解是给 `m_RoleSlotArray` 的元素类型 / union 视图建模（slot 内字段），不是给 PalScript 另立成员；本卡不越界，交下一张数组元素建模卡。

## 3. 第一次尝试的反例（保留证据）

第一版曾加：

```text
0x364 m_nFullInitState int
0x3E8 m_aMoveProbeOffsets float[12]
0x420 m_vRotationReset gbVec3D
```

`check` 首轮直接 5 new FAIL：

```text
ERROR: structs[PalScript]: member overlap:
m_RoleSlotArray(... size=896)@396 ends@1292 > next m_nFullInitState@868
ERROR: KEYCASE: ... '0x3E8' / '0x3e8'
ERROR: KEYCASE: UIManager '0xC'
```

删除这三条、把 `0xC` 改 `0xc` 后，重新 apply/export 得 `0 new errors, 8 warnings PASS`。这说明 check 的 overlap 判据正确；不能靠改 `binary_size` 或拆 union 绕过。

## 4. UIBigMap 8 条 C2296（阻断，非本卡）

`codegen all` 后 `S2 230/231`（`probe_census.generated_at=2026-12-12T21:45:14`，`total 231 / ok 230 / fail_own 1 / sum_errors 8`），唯一失败 `pal3/src/Misc/UIBigMap.cpp`：

```text
L867: C2296 - '&' : illegal, left operand has type 'unsigned char [1]'
L870: C2296 - '|=' : illegal, left operand has type 'unsigned char [1]'
... 共 8 条
```

来源是既有注解 `ScriptSystemData.json` 的 `m_bMapRenderFlags`：

```text
"0x914": {"name":"m_bMapRenderFlags","type":"unsigned char[1]",...}
```

生成代码 `if ((g_ScriptSystemData.m_bMapRenderFlags & 1) == 0)` 对数组做位运算，类型本身不合法。该字段不在本卡写域，lead seq4 已裁：不授权本卡改，另开 `ScriptSystemData.m_bMapRenderFlags` 卡；本卡按 B 交，门禁记 `230/231（阻断非本卡）` 并附 `probe_census.generated_at`。

## 5. 复跑

```bash
git diff --stat -- data/annotations/structs/UIManager.json
python3 tools/run_apply_export_idalib.py
python3 pipeline/cli.py check
python3 pipeline/cli.py codegen all
python3 pipeline/cli.py probe all
sha256sum docs/audit/2026-12-12-member-sink-batch1.md
```

证据文件：本 doc；生成物 `pal3/src/UI/UIManager.h:11`、`pal3/src/UI/UIManager.cpp:148`；日志 `/tmp/codegen695.log`。
