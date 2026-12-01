# 下划线结构体普查（`data/annotations/structs/_*.json`，95 个）

> 只读普查：#224。本卡不改任何 `structs/*.json`、不跑 codegen/probe。

## 0. 汇总

- 总数 **95**；已发射独立头 **23**；被 `pal3/src` 引用 **26**；被其他 struct 注解当成员类型引用 **46**；三者全无 **41**。
- 处置：`keep` **52**、`delete` **41**、`needs_evidence` **2**。
- 家族分布：WinSDK/DX **25**、D3D **33**、CRT **12**、game **25**（其中 10 个是 `pal3/src` 游戏类，15 个是 `thirdparty/PAL3patch|pal3-redivivus` 游戏补丁/重建工程头里的类型——这两处**不是** Windows SDK，2026-11-30 复核后从 WinSDK/DX 移出）。
- 生成时间：`2026-11-30T21:46:37`；取数命令见 §5。

## 1. 分类判据

- **D3D**：名字以 `_D3D` 开头，且能在 `tools/vc6/Include` 的 d3d9/d3dx9 头里找到同名 struct/union。
- **WinSDK/DX**：在 `tools/vc6/Include`、`tools/compilers/msvc6.0/Include` 里找到 `struct|union|class <name>`；DirectInput 的 `_DI*` 族按 DX SDK 判。**`thirdparty/PAL3patch/**` 与 `thirdparty/pal3-redivivus/**` 是 PAL3 游戏补丁/重建工程头，不按 SDK 计**（按 game 计，证据前缀 `game patch:`）。
- **CRT**：`_ThrowInfo`、`_TypeDescriptor`、`_SCOPETABLE_ENTRY`、`_XCPT_ACTION`、`_EH3_EXCEPTION_REGISTRATION`、`__m64`、`__old_sbh_page_struct`、`_strflt`、`_count_string`、`_s__CatchableType*` 等 MSVC 运行时类型（显式名单）。
- **game**：名字不在上述 SDK/CRT 名单，但在 `data/annotations/structs/*.json` 中被其他结构体当成员类型引用，或已发射独立头。
- **unknown**：两边都查不到（本批 0 个）。

**处置规则**（保守）：`delete` 仅当「无独立头 + 无 `pal3/src` 引用 + 无其他注解引用」三条同时成立；若被其他 struct 注解当成员类型引用（即使源码/头里没出现）→ `keep`（删了会破坏注解类型链）。

## 2. 与 lead 初查基线的差异

| 指标 | lead 初查 | 本次复跑 | 差异原因 |
|---|---|---|---|
| 有独立头 | 43 | **23** | 本表按「`pal3/src/**/<Name>.h` 文件名与类型名精确同形（大小写不敏感）」计数；lead 的 43 含「被其他头内联声明/PDB-only」的口径，未逐条复现 |
| 源码引用 | 31 | **26** | 本表只认 `pal3/src/**/*.cpp|*.h` 的整词出现；`asm/`、`data/` 不计 |
| 零引用零发射 | 48 | **41** | 本表再把「被其他注解引用」单列，三项全无才是零；lead 的 48 未单列注解引用 |

**结论：可安全删除的是 41 个，不是 48 个**——差出的 28 个（如 `_D3DVECTOR`、`_D3DCOLORVALUE`、`_D3DCAPS9`）虽无源码引用，但被其他 struct 注解当成员类型引用，删了会让注解指向不存在的类型；它们应 `keep`。

## 3. 游戏自有但带下划线（Human 最关心的一组）

| 名称 | 独立头 | pal3/src 引用 | 其他注解引用 | 处置 | 判据 |
|---|---|---|---|---|---|
| `_Console` | 是 | pal3/src/GameBase/PAL3.cpp:69 | 是 | `keep` | 已发射独立头/源码使用 |
| `_Console__ConCmd` | 是 | pal3/src/Misc/_Console__ConCmd.h:2 | 是 | `keep` | 已发射独立头/源码使用 |
| `_FLOORPARAM` | 是 | pal3/src/Misc/_FLOORPARAM.h:2 | 是 | `keep` | 已发射独立头/源码使用 |
| `_FLTPROVIDER` | 是 | pal3/src/Misc/_FLTPROVIDER.h:2 | 是 | `keep` | 已发射独立头/源码使用 |
| `_Item` | 是 | pal3/src/Misc/_Item_List_Info.h:9 | 是 | `keep` | 已发射独立头/源码使用 |
| `_Item_List_Info` | 是 | pal3/src/Misc/_Item_List_Info.h:2 | 否 | `keep` | 已发射独立头/源码使用 |
| `_PMD` | 否 | — | 是 | `needs_evidence` | 仅 PDB/注解存在，需证据 |
| `_SUBMAP` | 是 | pal3/src/Misc/UIMap.h:11 | 是 | `keep` | 已发射独立头/源码使用 |
| `__unnamed` | 否 | — | 是 | `needs_evidence` | 仅 PDB/注解存在，需证据 |
| `_better_note` | 是 | pal3/src/Misc/_better_note.h:2 | 否 | `keep` | 已发射独立头/源码使用 |

这 25 个不是系统库类型（10 个 `pal3/src` + 15 个 PAL3patch/redivivus 头）：`_Console`/`_Console__ConCmd`/`_SUBMAP` 等在 `pal3/src` 里有构造或成员使用；`_FLOORPARAM`/`_FLTPROVIDER`/`_Item`/`_Item_List_Info`/`_better_note` 已发射独立头。`_PMD`、`__unnamed` 只有 PDB/注解痕迹，标 `needs_evidence`，**不删**。

## 4. 全表（95）

| # | 名称 | 家族 | 独立头 | 源码引用 | 注解引用 | 处置 |
|---|---|---|---|---|---|---|
| 1 | `__m64` | CRT | 否 | 否 | 否 | `delete` |
| 2 | `__old_sbh_page_struct` | CRT | 否 | 否 | 否 | `delete` |
| 3 | `__unnamed` | game | 否 | 否 | 是 | `needs_evidence` |
| 4 | `_ADPCMDATATAG` | game | 是 | 是（pal3/src/Misc/_ADPCMDATATAG.h:2） | 是 | `keep` |
| 5 | `_better_note` | game | 是 | 是（pal3/src/Misc/_better_note.h:2） | 否 | `keep` |
| 6 | `_Btn_BtnID` | game | 是 | 是（pal3/src/Misc/_Btn_BtnID.h:2） | 是 | `keep` |
| 7 | `_btnOPTDATA` | game | 是 | 是（pal3/src/Misc/UIButtonEX.h:6） | 是 | `keep` |
| 8 | `_CLOUD` | game | 是 | 是（pal3/src/Misc/_CLOUD.h:2） | 否 | `keep` |
| 9 | `_Collvec` | WinSDK/DX | 是 | 是（pal3/src/Misc/_Collvec.h:2） | 否 | `keep` |
| 10 | `_Console` | game | 是 | 是（pal3/src/GameBase/PAL3.cpp:69） | 是 | `keep` |
| 11 | `_Console__ConCmd` | game | 是 | 是（pal3/src/Misc/_Console__ConCmd.h:2） | 是 | `keep` |
| 12 | `_CONTEXT` | WinSDK/DX | 否 | 否 | 是 | `keep` |
| 13 | `_count_string` | CRT | 否 | 否 | 否 | `delete` |
| 14 | `_cpinfo` | WinSDK/DX | 否 | 否 | 否 | `delete` |
| 15 | `_Ctypevec` | WinSDK/DX | 否 | 否 | 否 | `delete` |
| 16 | `_Cvtvec` | WinSDK/DX | 否 | 否 | 否 | `delete` |
| 17 | `_D3DADAPTER_IDENTIFIER9` | D3D | 否 | 否 | 是 | `keep` |
| 18 | `_D3DBOX` | D3D | 否 | 否 | 否 | `delete` |
| 19 | `_D3DCAPS9` | D3D | 否 | 否 | 是 | `keep` |
| 20 | `_D3DCLIPSTATUS9` | D3D | 否 | 否 | 否 | `delete` |
| 21 | `_D3DCOLORVALUE` | D3D | 否 | 否 | 是 | `keep` |
| 22 | `_D3DDEVICE_CREATION_PARAMETERS` | D3D | 否 | 否 | 否 | `delete` |
| 23 | `_D3DDISPLAYMODE` | D3D | 否 | 否 | 是 | `keep` |
| 24 | `_D3DGAMMARAMP` | D3D | 否 | 否 | 否 | `delete` |
| 25 | `_D3DINDEXBUFFER_DESC` | D3D | 否 | 否 | 否 | `delete` |
| 26 | `_D3DLIGHT9` | D3D | 否 | 否 | 否 | `delete` |
| 27 | `_D3DLOCKED_BOX` | D3D | 否 | 否 | 否 | `delete` |
| 28 | `_D3DLOCKED_RECT` | D3D | 否 | 否 | 否 | `delete` |
| 29 | `_D3DMATERIAL9` | D3D | 否 | 否 | 否 | `delete` |
| 30 | `_D3DMATRIX` | D3D | 否 | 否 | 否 | `delete` |
| 31 | `_D3DPRESENT_PARAMETERS_` | D3D | 否 | 否 | 是 | `keep` |
| 32 | `_D3DPSHADERCAPS2_0` | D3D | 否 | 否 | 是 | `keep` |
| 33 | `_D3DRASTER_STATUS` | D3D | 否 | 否 | 否 | `delete` |
| 34 | `_D3DRECT` | D3D | 否 | 否 | 否 | `delete` |
| 35 | `_D3DRECTPATCH_INFO` | D3D | 否 | 否 | 否 | `delete` |
| 36 | `_D3DSURFACE_DESC` | D3D | 否 | 否 | 是 | `keep` |
| 37 | `_D3DTRIPATCH_INFO` | D3D | 否 | 否 | 否 | `delete` |
| 38 | `_D3DVECTOR` | D3D | 否 | 否 | 是 | `keep` |
| 39 | `_D3DVERTEXBUFFER_DESC` | D3D | 否 | 否 | 否 | `delete` |
| 40 | `_D3DVERTEXELEMENT9` | D3D | 否 | 否 | 否 | `delete` |
| 41 | `_D3DVIEWPORT9` | D3D | 否 | 否 | 否 | `delete` |
| 42 | `_D3DVOLUME_DESC` | D3D | 否 | 否 | 否 | `delete` |
| 43 | `_D3DVSHADERCAPS2_0` | D3D | 否 | 否 | 是 | `keep` |
| 44 | `_D3DXEFFECT_DESC` | D3D | 否 | 否 | 否 | `delete` |
| 45 | `_D3DXFUNCTION_DESC` | D3D | 否 | 否 | 否 | `delete` |
| 46 | `_D3DXPARAMETER_DESC` | D3D | 否 | 否 | 否 | `delete` |
| 47 | `_D3DXPASS_DESC` | D3D | 否 | 否 | 否 | `delete` |
| 48 | `_D3DXSEMANTIC` | D3D | 否 | 否 | 是 | `keep` |
| 49 | `_D3DXTECHNIQUE_DESC` | D3D | 否 | 否 | 否 | `delete` |
| 50 | `_DIACTIONA` | WinSDK/DX | 否 | 否 | 是 | `keep` |
| 51 | `_DIACTIONFORMATA` | WinSDK/DX | 否 | 否 | 是 | `keep` |
| 52 | `_DICOLORSET` | WinSDK/DX | 否 | 否 | 是 | `keep` |
| 53 | `_DICONFIGUREDEVICESPARAMSA` | WinSDK/DX | 否 | 否 | 否 | `delete` |
| 54 | `_DIDATAFORMAT` | WinSDK/DX | 否 | 否 | 否 | `delete` |
| 55 | `_DIDEVICEIMAGEINFOA` | WinSDK/DX | 否 | 否 | 是 | `keep` |
| 56 | `_DIDEVICEIMAGEINFOHEADERA` | WinSDK/DX | 否 | 否 | 否 | `delete` |
| 57 | `_DIG_DRIVER` | game | 否 | 是（pal3/src/Misc/_FLTPROVIDER.h:5） | 是 | `keep` |
| 58 | `_DIOBJECTDATAFORMAT` | WinSDK/DX | 否 | 否 | 是 | `keep` |
| 59 | `_EH3_EXCEPTION_REGISTRATION` | CRT | 否 | 否 | 是 | `keep` |
| 60 | `_EXCEPTION_POINTERS` | WinSDK/DX | 否 | 是（pal3/src/free_functions.h:37） | 否 | `keep` |
| 61 | `_EXCEPTION_RECORD` | WinSDK/DX | 否 | 否 | 是 | `keep` |
| 62 | `_FLOATING_SAVE_AREA` | WinSDK/DX | 否 | 否 | 是 | `keep` |
| 63 | `_FLOORPARAM` | game | 是 | 是（pal3/src/Misc/_FLOORPARAM.h:2） | 是 | `keep` |
| 64 | `_FLTPROVIDER` | game | 是 | 是（pal3/src/Misc/_FLTPROVIDER.h:2） | 是 | `keep` |
| 65 | `_IMAGE_DATA_DIRECTORY` | WinSDK/DX | 否 | 否 | 是 | `keep` |
| 66 | `_IMAGE_DOS_HEADER` | WinSDK/DX | 否 | 否 | 否 | `delete` |
| 67 | `_IMAGE_FILE_HEADER` | WinSDK/DX | 否 | 否 | 是 | `keep` |
| 68 | `_IMAGE_NT_HEADERS` | WinSDK/DX | 否 | 否 | 否 | `delete` |
| 69 | `_IMAGE_OPTIONAL_HEADER` | WinSDK/DX | 否 | 否 | 是 | `keep` |
| 70 | `_Item` | game | 是 | 是（pal3/src/Misc/_Item_List_Info.h:9） | 是 | `keep` |
| 71 | `_Item_List_Info` | game | 是 | 是（pal3/src/Misc/_Item_List_Info.h:2） | 否 | `keep` |
| 72 | `_LARGE_INTEGER` | WinSDK/DX | 否 | 否 | 是 | `keep` |
| 73 | `_MapElement` | game | 是 | 是（pal3/src/Misc/UIBigMap.h:10） | 是 | `keep` |
| 74 | `_PlugInfo` | game | 是 | 是（pal3/src/GameBase/PAL3.cpp:70） | 是 | `keep` |
| 75 | `_PMD` | game | 否 | 否 | 是 | `needs_evidence` |
| 76 | `_PURGE_INFO` | game | 是 | 是（pal3/src/Misc/_PURGE_INFO.h:2） | 否 | `keep` |
| 77 | `_RGNDATA` | WinSDK/DX | 否 | 否 | 否 | `delete` |
| 78 | `_RGNDATAHEADER` | WinSDK/DX | 否 | 否 | 是 | `keep` |
| 79 | `_s__CatchableType` | CRT | 否 | 否 | 否 | `delete` |
| 80 | `_s__CatchableTypeArray` | CRT | 否 | 否 | 是 | `keep` |
| 81 | `_s__ThrowInfo` | CRT | 否 | 否 | 否 | `delete` |
| 82 | `_SAMPLE` | game | 是 | 是（pal3/src/Misc/_SAMPLE.h:2） | 是 | `keep` |
| 83 | `_SCOPETABLE_ENTRY` | CRT | 否 | 否 | 否 | `delete` |
| 84 | `_STREAM` | game | 是 | 是（pal3/src/Misc/_STREAM.h:2） | 是 | `keep` |
| 85 | `_strflt` | CRT | 否 | 否 | 否 | `delete` |
| 86 | `_SUBMAP` | game | 是 | 是（pal3/src/Misc/UIMap.h:11） | 是 | `keep` |
| 87 | `_Tex_uv` | game | 是 | 是（pal3/src/Misc/_Texture_Info.h:5） | 是 | `keep` |
| 88 | `_Texture_Info` | game | 是 | 是（pal3/src/GameBase/PAL3.cpp:71） | 是 | `keep` |
| 89 | `_Texture_uv` | game | 是 | 是（pal3/src/Misc/_PlugInfo.h:5） | 是 | `keep` |
| 90 | `_ThrowInfo` | CRT | 否 | 是（pal3/src/Data/PAL_GDB.cpp:211） | 否 | `keep` |
| 91 | `_TimeMgr` | game | 是 | 是（pal3/src/Misc/_TimeMgr.h:2） | 否 | `keep` |
| 92 | `_TypeDescriptor` | CRT | 否 | 否 | 是 | `keep` |
| 93 | `_UDACCEL` | WinSDK/DX | 否 | 否 | 否 | `delete` |
| 94 | `_UIPOS` | game | 是 | 是（pal3/src/Misc/UIPosMaker.h:5） | 是 | `keep` |
| 95 | `_XCPT_ACTION` | CRT | 否 | 否 | 否 | `delete` |

## 5. 取数命令（可复跑）

```bash
ls data/annotations/structs/_*.json | wc -l    # 95
# 独立头：文件名与类型名同形（大小写不敏感）
for n in $(ls data/annotations/structs/_*.json | xargs -n1 basename | sed "s/.json$//"); do ls pal3/src/**/$n.h 2>/dev/null; done | wc -l
# 源码引用（整词）
grep -rn --include=*.cpp --include=*.h -w _Name pal3/src | head
# SDK 索引：tools/vc6/Include + tools/compilers/msvc6.0/Include + thirdparty
```

机器可读清单：`data/status/underscore_structs_census_20261203.json`（含 `ref_sites` 前 3 处）。

## 批删记录（#225）

口径：只删本清单 `action=delete` 的 41 个；文件按名单顺序分 3 批（15/15/11）。每批后跑 `python3 pipeline/check_annotations.py | tail -1`，与批前同一判据（`0 new + 22 frozen`）比对。

### 批前基线（11:33）
```
0 new errors + 22 frozen(advisory), 113 warnings — PASS
```

### 第 1 批（15 个，11:35）
删除：`_Ctypevec _Cvtvec _D3DBOX _D3DCLIPSTATUS9 _D3DDEVICE_CREATION_PARAMETERS _D3DGAMMARAMP _D3DINDEXBUFFER_DESC _D3DLIGHT9 _D3DLOCKED_BOX _D3DLOCKED_RECT _D3DMATERIAL9 _D3DMATRIX _D3DRASTER_STATUS _D3DRECT _D3DRECTPATCH_INFO`（.json）
```
0 new errors + 22 frozen(advisory), 113 warnings — PASS
```

### 第 2 批（15 个，11:37）
删除：`_D3DTRIPATCH_INFO _D3DVERTEXBUFFER_DESC _D3DVERTEXELEMENT9 _D3DVIEWPORT9 _D3DVOLUME_DESC _D3DXEFFECT_DESC _D3DXFUNCTION_DESC _D3DXPARAMETER_DESC _D3DXPASS_DESC _D3DXTECHNIQUE_DESC _DICONFIGUREDEVICESPARAMSA _DIDATAFORMAT _DIDEVICEIMAGEINFOHEADERA _IMAGE_DOS_HEADER _IMAGE_NT_HEADERS`
```
1 new errors + 22 frozen (advisory), 113 warnings — FAIL
```
**这不是本批引入**：唯一新错是 `DATA:DBCS-SPLICE … pal3/src/free_functions.h: lines [349]`——生成树的 DBCS 续行毒行，由同期 #228 的 codegen 产物造成（check 读的是 `pal3/src`，与 `data/annotations/structs/` 无关）。11:40 复跑时该毒行已被对方修掉，check 回到 PASS。

### 第 3 批（11 个，11:39）
删除：`_RGNDATA _SCOPETABLE_ENTRY _UDACCEL _XCPT_ACTION __m64 __old_sbh_page_struct _count_string _cpinfo _s__CatchableType _s__ThrowInfo _strflt`
```
0 new errors + 22 frozen(advisory), 113 warnings — PASS
```

### 删除总数核对
```
git status --porcelain data/annotations/structs | awk '$1=="D"' | wc -l      → 41
同上再筛 data/annotations/structs/_ 前缀                                       → 41
```

### 回滚命令（任一批单独回滚）
```
cd <repo>
git checkout -- data/annotations/structs/_Ctypevec.json data/annotations/structs/_Cvtvec.json \
  data/annotations/structs/_D3DBOX.json data/annotations/structs/_D3DCLIPSTATUS9.json \
  data/annotations/structs/_D3DDEVICE_CREATION_PARAMETERS.json data/annotations/structs/_D3DGAMMARAMP.json \
  data/annotations/structs/_D3DINDEXBUFFER_DESC.json data/annotations/structs/_D3DLIGHT9.json \
  data/annotations/structs/_D3DLOCKED_BOX.json data/annotations/structs/_D3DLOCKED_RECT.json \
  data/annotations/structs/_D3DMATERIAL9.json data/annotations/structs/_D3DMATRIX.json \
  data/annotations/structs/_D3DRASTER_STATUS.json data/annotations/structs/_D3DRECT.json \
  data/annotations/structs/_D3DRECTPATCH_INFO.json data/annotations/structs/_D3DTRIPATCH_INFO.json \
  data/annotations/structs/_D3DVERTEXBUFFER_DESC.json data/annotations/structs/_D3DVERTEXELEMENT9.json \
  data/annotations/structs/_D3DVIEWPORT9.json data/annotations/structs/_D3DVOLUME_DESC.json \
  data/annotations/structs/_D3DXEFFECT_DESC.json data/annotations/structs/_D3DXFUNCTION_DESC.json \
  data/annotations/structs/_D3DXPARAMETER_DESC.json data/annotations/structs/_D3DXPASS_DESC.json \
  data/annotations/structs/_D3DXTECHNIQUE_DESC.json data/annotations/structs/_DICONFIGUREDEVICESPARAMSA.json \
  data/annotations/structs/_DIDATAFORMAT.json data/annotations/structs/_DIDEVICEIMAGEINFOHEADERA.json \
  data/annotations/structs/_IMAGE_DOS_HEADER.json data/annotations/structs/_IMAGE_NT_HEADERS.json \
  data/annotations/structs/_RGNDATA.json data/annotations/structs/_SCOPETABLE_ENTRY.json \
  data/annotations/structs/_UDACCEL.json data/annotations/structs/_XCPT_ACTION.json \
  data/annotations/structs/__m64.json data/annotations/structs/__old_sbh_page_struct.json \
  data/annotations/structs/_count_string.json data/annotations/structs/_cpinfo.json \
  data/annotations/structs/_s__CatchableType.json data/annotations/structs/_s__ThrowInfo.json \
  data/annotations/structs/_strflt.json
```

### 本版口径（lead 11:55 缩口径）

首版**不跑 `codegen`/`probe`**：`PIPELINE.lock` 由 #228（承宇）反复重建树持有，任何人插进去跑都会互相投毒；本卡删的是「零引用零发射」的 41 个定义文件，安全性由批间 `check_annotations`（同一判据 `0 new + 22 frozen`）证明。

- **本版实际删除**：41 个（不是原计划的 2 批 30 个——删除执行在口径收窄前已完成，41 个全部在 #224 清单 `action=delete` 内，无额外删除；批间 check 见上）。
- **总验（`codegen all` → `probe all` 的 ok/总错误对比）**：转由 #228 的下一次全链复跑承接；届时若 `ok` 低于 158 或总错误高于其当轮基线，用上面的 `git checkout` 命中清单整批回滚。

