# MiniGame3 占位类重建（4B → 0x40）

- 任务：#418 `tsk_01M907Q1JPRMEJ14JPH5EW`
- 结论：`MiniGame3.binary_size = 0x40`（64B），20 个成员；分配点 `0x44FDF0 push 40h` 铁证。
- 范围：仅 `data/annotations/structs/MiniGame3.json`、本 doc、`tests/test_minigame3_layout.py`；未改管线、未改 methods。

## 1. 分配点与 ctor

`original/PAL3.exe.asm`：

```
123583: loc_44FDF0: push 40h ; '@' ; Size
123584: call ??2@YAPAXI@Z ; operator new(uint)
123591: call sub_534F50            ; ctor
```

`sub_534F50`（0x534F50，asm 464229-464270）清零/置位：`[esi+18h]=0`、`[esi+1Ch]=0`、`[esi+20h]=0`、`[esi+28h]=0`、`[esi+2Ch]=0`、`[esi+34h]=0`、`[esi+3Ch]=1`、`[esi+3Dh]=1`、`[esi+3Eh]=0`；随后 `call sub_535010`。
`sub_535120`（init，asm 464480-464660）构造成员并写 `[esi]=…`、`[esi+4]=…`、`[esi+8]=…`、`[esi+0Ch]=…`、`[esi+10h]=…`、`[esi+14h]=…`、`[esi+28h]=24h`、`[esi+2Ch]=new(0x90)`、`[esi+34h]=0`、`[esi+26h]=1`。
分配 0x40、ctor/init 写到 0x3E，0x3F 为对齐填充 ⇒ 尺寸 0x40。

## 2. 成员表（20 项）

| 偏移 | 名称 | 类型 | 证据 | 等级 |
|---|---|---|---|---|
| 0x00 | m_pArcScene | ArcSceneObject * | init new sub_535A70 + LoadModels("q17.pol")；Update `(*this)->info.path.pt[]` | B（类型待证） |
| 0x04 | m_pUnknownObject | void * | init new(0xC94)+sub_535600；Render asm 53533C `mov edx,[esi+4]; mov ecx,[edx+0C90h]` | C |
| 0x08 | m_pStatistics | ExternalStatistics * | Update `ExternalStatistics::UpdateFromRole((ExternalStatistics*)this[2],…)` | B |
| 0x0C | m_pRoleAtt | RoleAtt * | Update `RoleAtt::SetPositionFromInts/UpdateDirectionalMotion/SetFightState`；Render 将其 +4 当 gbCamera*（533FD0 `add ecx,4`） | B |
| 0x10 | m_pBinkVideo | gbBinkVideo * | Update `gbBinkVideo::LoadScreenScene((gbBinkVideo*)this[4],…)`；init new(0x90) | B |
| 0x14 | m_pUnknownScene | void * | init new(0xDA8)+sub_536260；sub_535E50 | C |
| 0x18 | m_dwTickStart | unsigned int | Update `this[6]=GetTickCount()`；ctor 清0 | A |
| 0x1C | m_dwTickLast | unsigned int | Update 差值>0x3E8 重置；ctor 清0 | A |
| 0x20 | m_bFlag20 | unsigned char | ctor `[esi+20h]=0`；Update byte+32 | A |
| 0x24 | m_bFlag24 | unsigned char | Update `*((_BYTE*)this+36)` | A |
| 0x25 | m_bFlag25 | unsigned char | Update `*((_BYTE*)this+37)` | A |
| 0x26 | m_bFlag26 | unsigned char | init 末尾 `[esi+26h]=1` | A |
| 0x28 | m_nPointCount | int | init `[esi+28h]=24h`(36)；Update `this[10]` | A |
| 0x2C | m_pPointValues | float * | init 按 `[esi+28h]*4=0x90` 分配并清零；Update `this[11]` float 基 | A |
| 0x30 | m_fPointSum | float | Update `this[12]` 累加 | A |
| 0x34 | m_nPointIndex | int | init `[esi+34h]=0`；Update `this[13]` | A |
| 0x38 | m_unusedPad038 | unsigned int | 无访问点（保留占位） | C |
| 0x3C | m_bFlag3C | unsigned char | ctor 置1；Update byte+60 | A |
| 0x3D | m_bFlag3D | unsigned char | ctor 置1；Update byte+61 | A |
| 0x3E | m_bFlag3E | unsigned char | ctor 清0；Update byte+62 | A |

`pdb_size` 已移除：PAL3A PDB 无 `MiniGame3` 记录（`pdb_v2_export.json` 查无此名），原 4 是空壳占位值。

## 2.1 IDB UDT 读回（第二证据源）

`asm/pal3/ida_structs.json`（mtime 2026-12-04 18:07:56，`apply→export` 产物）读回 `MiniGame3`：

```
size=64, data_members=20
0x0 ArcSceneObject *   0x4 void *   0x8 ExternalStatistics *
0xc RoleAtt *          0x10 gbBinkVideo *  0x14 void *
0x18 unsigned int      0x1c unsigned int   0x20 unsigned char
0x24 unsigned char     0x25 unsigned char  0x26 unsigned char
0x28 int               0x2c float *        0x30 float
0x34 int               0x38 unsigned int   0x3c unsigned char
0x3d unsigned char     0x3e unsigned char
```

待证成员（`evidence_level="待证"`）：0x00、0x04、0x14、0x38 —— 只有单条访问形或零访问，类型属于按访问宽度与 call-site 推断，未作 A/B 级断言。

## 3. 方法归属的待证项（本卡不改）

`Render`（0x535320）以 `this` 为 MiniGame3 访问 0x0/0x4/0xC，成立。
`LoadModels`（0x535C30）调用点 ecx=init 分配的 0x0 对象（sub_535A70），其体按 `this[0..2]` 存 gbGeomNode*、`this[3]` 起 OBBox ⇒ **其 this 很可能不是 MiniGame3**；
`SetCameraActive`（0x533FD0）`add ecx,4` 后调 gbCamera::SetAsCurrent，调用点 ecx=this[0xC]；
`RenderWithTransform`（0x535F10）访问 `this[42]/[48]/[49]`（0xA8/0xC0/0xC4），超出 0x40，调用点 ecx=this[0]。
⇒ 这三条 methods 归属可疑（类似 #394 误挂），本卡按写域只重建尺寸/成员，methods 原样保留，建议另卡做归属复核。

## 4. 复现与两态读数

```
python3 tools/run_apply_export_idalib.py            # APPLY/EXPORT rc=0，ida_structs.json mtime 2026-12-04 18:07:56（晚于 JSON 改动）
python3 pipeline/cli.py codegen all                 # rc=0（内部 probe）
python3 pipeline/cli.py probe all                   # rc=1（regression vs 旧 baseline，见下）
python3 pipeline/check_annotations.py | tail -1     # 0 new errors + 17 frozen(advisory), 500 warnings — PASS
python3 -m pytest -q tests/test_minigame3_layout.py # 3 passed
```

| 读数 | 改前（#416 census 2026-12-04T16:43:14） | 改后（2026-12-04T18:12:52） |
|---|---|---|
| ok | 184 | **185** |
| fail_own | 45 | 44 |
| C2440 | 86 | **81** |
| `MiniGame3.cpp` | FAIL | **ok** |

- `MiniGame3.cpp` 由 fail→ok 是 +1 的唯一来源；该单元原有占位类型派生错误（int→指针等）随成员类型化消失，C2440 减 5。
- 其余在途规则（#402/#408/#411 已验收、未提交）在当前工作树；本卡 A/B 只动 `MiniGame3.json`，未改它们。
- `probe all` rc=1 来自 regression_detector 对旧 baseline 的既有判定（`[Baseline] NOT refreshing`），非本卡新增编译错误。
- C2440 受控两态（旧 4B JSON vs 新 0x40 JSON，各自 `apply→export→codegen→probe`）：

| 项 | before（旧 JSON） | after（新 JSON） |
|---|---|---|
| census | `/tmp/census_418_before.json` 18:37:19 | `/tmp/census_418_after.json` 18:47:03 |
| ok / fail_own | 184 / 45 | 185 / 44 |
| C2440 行集 | 86 | 81 |

`(unit,line,msg)` 集合 diff：removed 6 / added 1，净 −5。
- 消失 5 条：`MiniGame3.cpp:87/103/119 'type cast' : cannot convert from 'class gbGeomNode *' to 'class MiniGame3'`（3 条）、`UIGameFrm.cpp:660/675 'type cast' : cannot convert from 'class MiniGame3' to 'class CCBUI *'`（2 条）。
- 1 条为行号平移（同 msg）：`UIGameFrm.cpp:739 '''=''' : cannot convert from '''char *''' to '''unsigned long *'''` → `:743`，非新增错误。

## 5. 边界

`git status --porcelain` 本卡只含：`M data/annotations/structs/MiniGame3.json`、`?? docs/audit/2026-12-04-minigame3-rebuild.md`、`?? tests/test_minigame3_layout.py`。
未改 `pipeline/gen/`、未改其它 structs、未跑 match。
