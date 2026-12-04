# SDK 头原型修正（第一批：清单 + 分流，零头文件改动）
2026-12-04 · #409 · 数据源 `data/status/probe_census.json`（`s2`，2026-12-04T15:1x 快照，229 单元 / ok184 / fail_own45）。
## 0. 结论
- C2664/C2784 共 **55 条**（36 个符号）。按「该不该改 `include/gbengine/**`」分流：
| 分类 | 条数 | 处置 |
|---|---:|---|
| SDK 头声明与 `gbengine.dll` 导出一致（调用点/注解错） | 1 | 不改头，交注解/调用点卡 |
| 排除：系统 API/COM（`dinput.h`/`windows.h`/CRT） | 6 | 不属项目头 |
| 范围外：`include/pal3/ida_defs.h`（Bink） | 4 | 本卡写域不含，另卡 |
| 改注解/生成侧（`gbengine.dll` 无此导出） | 44 | 不进头，列注解归属段 |

**首批可改 `include/gbengine/**` 的条目 = 0**：唯一命中 SDK 头的 `gbRay::IsColTriangle`，我方声明（`gbengine_types.h:201`，四个 `gbVec3D &`）与 DLL 导出修饰 `?IsColTriangle@gbRay@@QAEHAAUgbVec3D@@000@Z` 完全一致（`AAU`=引用），错在调用点传了指针（`GRPinput.cpp:1698` `from gbVec3D * to gbVec3D &`）⇒ 属注解/调用点，不改头。
## 1. 全量清单（55 条）
| # | 单元:行 | 符号（截断） | from → to | 我方声明原文 | gbengine.dll 侧原型证据 | 分类 |
|---:|---|---|---|---|---|---|
| 1 | `Combat/CCBSystem.cpp:1662` | `EditorUpdate` | `class CCBStage *` → `float` | 无项目头声明（Hex-Rays 生成端/我方类方法） | `gbengine.dll` 无此导出 ⇒ 不是 SDK 原型问题 | 改注解/生成侧（非 SDK 头） |
| 2 | `GameBase/GRPinput.cpp:40` | `int (struct IDirectInput8A *,int *,struct IDirectInputDevice` | `int` → `int *` | 无项目声明（DirectInput/`SendMessageA`/CRT） | `gbengine.dll` 无此导出；属 `dinput.h`/`windows.h`/CRT | 排除·系统 API/COM |
| 3 | `GameBase/GRPinput.cpp:44` | `void (struct IDirectInputDevice8A *,int *)` | `int` → `int *` | 无项目声明（DirectInput/`SendMessageA`/CRT） | `gbengine.dll` 无此导出；属 `dinput.h`/`windows.h`/CRT | 排除·系统 API/COM |
| 4 | `GameBase/GRPinput.cpp:59` | `int (struct IDirectInput8A *,int *,struct IDirectInputDevice` | `int` → `int *` | 无项目声明（DirectInput/`SendMessageA`/CRT） | `gbengine.dll` 无此导出；属 `dinput.h`/`windows.h`/CRT | 排除·系统 API/COM |
| 5 | `GameBase/GRPinput.cpp:63` | `void (struct IDirectInputDevice8A *,int *)` | `int` → `int *` | 无项目声明（DirectInput/`SendMessageA`/CRT） | `gbengine.dll` 无此导出；属 `dinput.h`/`windows.h`/CRT | 排除·系统 API/COM |
| 6 | `GameBase/GRPinput.cpp:1698` | `int __thiscall gbRay::IsColTriangle(struct gbVec3D &,struct ` | `struct gbVec3D *` → `struct gbVec3D &` | `include/gbengine/gbengine_types.h:201` `int IsColTriangle(struct gbVec3D &p0, struct gbVec3D &p1, struct gbVec3D &p2, struct gbVec3D &p3);` | `original/gbengine.dll` 导出 `?IsColTriangle@gbRay@@QAEHAAUgbVec3D@@000@Z`（`AAU`=引用；同族 3 参版 `@@00@Z`） | SDK头声明与导出修饰一致·调用点/注解 |
| 7 | `GameBase/InputSystem.cpp:50` | `SetAt` | `void *` → `int` | 无项目头声明（Hex-Rays 生成端/我方类方法） | `gbengine.dll` 无此导出 ⇒ 不是 SDK 原型问题 | 改注解/生成侧（非 SDK 头） |
| 8 | `Misc/CCBUICtrl.cpp:625` | `CreateUIObj` | `int *` → `class CCBUI ** ` | 无项目头声明（Hex-Rays 生成端/我方类方法） | `gbengine.dll` 无此导出 ⇒ 不是 SDK 原型问题 | 改注解/生成侧（非 SDK 头） |
| 9 | `Misc/CCBUICtrl.cpp:1789` | `void (struct HWND__ *,unsigned int,unsigned int,long)` | `void *` → `struct HWND__ *` | 无项目头声明（Hex-Rays 生成端/我方类方法） | `gbengine.dll` 无此导出 ⇒ 不是 SDK 原型问题 | 改注解/生成侧（非 SDK 头） |
| 10 | `Misc/CCBUICtrl.cpp:1916` | `SendMessageA` | `void *` → `struct HWND__ *` | 无项目声明（DirectInput/`SendMessageA`/CRT） | `gbengine.dll` 无此导出；属 `dinput.h`/`windows.h`/CRT | 排除·系统 API/COM |
| 11 | `Misc/CCBUICtrl.cpp:2313` | `SendWindowMessage` | `class CCBUICtrl *` → `struct HWND__ *` | 无项目头声明（Hex-Rays 生成端/我方类方法） | `gbengine.dll` 无此导出 ⇒ 不是 SDK 原型问题 | 改注解/生成侧（非 SDK 头） |
| 12 | `Misc/CCBUICtrl.cpp:2315` | `SendWindowMessage` | `class CCBUICtrl *` → `struct HWND__ *` | 无项目头声明（Hex-Rays 生成端/我方类方法） | `gbengine.dll` 无此导出 ⇒ 不是 SDK 原型问题 | 改注解/生成侧（非 SDK 头） |
| 13 | `Misc/CCBUICtrl.cpp:2468` | `FormatCombatBuffer` | `class CCBUICtrl *` → `struct HWND__ *` | 无项目头声明（Hex-Rays 生成端/我方类方法） | `gbengine.dll` 无此导出 ⇒ 不是 SDK 原型问题 | 改注解/生成侧（非 SDK 头） |
| 14 | `Misc/LineupUI.cpp:496` | `void (char *,int,void ** ,class LineupUI *,unsigned long,int` | `unsigned char *` → `char *` | 无项目头声明（Hex-Rays 生成端/我方类方法） | `gbengine.dll` 无此导出 ⇒ 不是 SDK 原型问题 | 改注解/生成侧（非 SDK 头） |
| 15 | `Misc/SaleUI.cpp:1025` | `CreateFromTemplate` | `unsigned long *` → `int` | 无项目头声明（Hex-Rays 生成端/我方类方法） | `gbengine.dll` 无此导出 ⇒ 不是 SDK 原型问题 | 改注解/生成侧（非 SDK 头） |
| 16 | `Misc/ScriptVM.cpp:758` | `CmdUpdateRolePath` | `unsigned long` → `float *` | 无项目头声明（Hex-Rays 生成端/我方类方法） | `gbengine.dll` 无此导出 ⇒ 不是 SDK 原型问题 | 改注解/生成侧（非 SDK 头） |
| 17 | `Misc/UIBigMap.cpp:1801` | `void (int *,unsigned long)` | `long *` → `int *` | 无项目头声明（Hex-Rays 生成端/我方类方法） | `gbengine.dll` 无此导出 ⇒ 不是 SDK 原型问题 | 改注解/生成侧（非 SDK 头） |
| 18 | `Misc/UITitle.cpp:83` | `void (class UIFrameContainer *,unsigned char *,struct tagREC` | `unsigned __int8 []` → `unsigned char *` | 无项目头声明（Hex-Rays 生成端/我方类方法） | `gbengine.dll` 无此导出 ⇒ 不是 SDK 原型问题 | 改注解/生成侧（非 SDK 头） |
| 19 | `Misc/UITitle.cpp:95` | `void (class UIFrameContainer *,unsigned char *,struct tagREC` | `unsigned __int8 []` → `unsigned char *` | 无项目头声明（Hex-Rays 生成端/我方类方法） | `gbengine.dll` 无此导出 ⇒ 不是 SDK 原型问题 | 改注解/生成侧（非 SDK 头） |
| 20 | `Misc/UITitle.cpp:107` | `void (class UIFrameContainer *,unsigned char *,struct tagREC` | `unsigned __int8 []` → `unsigned char *` | 无项目头声明（Hex-Rays 生成端/我方类方法） | `gbengine.dll` 无此导出 ⇒ 不是 SDK 原型问题 | 改注解/生成侧（非 SDK 头） |
| 21 | `Misc/UITitle_BBTY.cpp:75` | `void (char *,int,struct tagRECT *,class UITitle_BBTY *)` | `unsigned char *` → `char *` | 无项目头声明（Hex-Rays 生成端/我方类方法） | `gbengine.dll` 无此导出 ⇒ 不是 SDK 原型问题 | 改注解/生成侧（非 SDK 头） |
| 22 | `Misc/gbBinkVideo.cpp:1504` | `BinkCopyToBuffer` | `int` → `void *` | include/pal3/ida_defs.h:223 int BinkCopyToBuffer(void *bink, void *buf, int pitch, int height, int x, int y, int flags); | Bink 来自 `binkw32.dll`，`gbengine.dll` 无导出；不在本卡写域（lead 限 `include/gbengine/**`） | 范围外·include/pal3/ida_defs.h |
| 23 | `Misc/gbBinkVideo.cpp:1989` | `AddSoundEntry` | `unsigned char *` → `char *` | 无项目头声明（Hex-Rays 生成端/我方类方法） | `gbengine.dll` 无此导出 ⇒ 不是 SDK 原型问题 | 改注解/生成侧（非 SDK 头） |
| 24 | `Misc/gbBinkVideo.cpp:2400` | `ComparePointers` | `long *` → `int *` | 无项目头声明（Hex-Rays 生成端/我方类方法） | `gbengine.dll` 无此导出 ⇒ 不是 SDK 原型问题 | 改注解/生成侧（非 SDK 头） |
| 25 | `Misc/gbBinkVideo.cpp:2639` | `BinkOpen` | `const char *` → `void *` | include/pal3/ida_defs.h:218 void *BinkOpen(void *data, unsigned int flags); | Bink 来自 `binkw32.dll`，`gbengine.dll` 无导出；不在本卡写域（lead 限 `include/gbengine/**`） | 范围外·include/pal3/ida_defs.h |
| 26 | `Misc/gbBinkVideo.cpp:2658` | `BinkOpen` | `unsigned int` → `void *` | include/pal3/ida_defs.h:218 void *BinkOpen(void *data, unsigned int flags); | Bink 来自 `binkw32.dll`，`gbengine.dll` 无导出；不在本卡写域（lead 限 `include/gbengine/**`） | 范围外·include/pal3/ida_defs.h |
| 27 | `Misc/gbBinkVideo.cpp:2666` | `BinkSetVolume` | `class BINK *` → `int` | include/pal3/ida_defs.h:60 extern "C" int __cdecl BinkSetVolume(int hBink, __int64 volume); | Bink 来自 `binkw32.dll`，`gbengine.dll` 无导出；不在本卡写域（lead 限 `include/gbengine/**`） | 范围外·include/pal3/ida_defs.h |
| 28 | `Role/Actor.cpp:2329` | `LoadAudioFromFile` | `struct _iobuf *` → `int` | 无项目头声明（Hex-Rays 生成端/我方类方法） | `gbengine.dll` 无此导出 ⇒ 不是 SDK 原型问题 | 改注解/生成侧（非 SDK 头） |
| 29 | `Role/RoleSystem.cpp:1156` | `SetMoveTarget` | `struct gbVec3D *` → `float *` | 无项目头声明（Hex-Rays 生成端/我方类方法） | `gbengine.dll` 无此导出 ⇒ 不是 SDK 原型问题 | 改注解/生成侧（非 SDK 头） |
| 30 | `Role/RoleSystem.cpp:1800` | `NormalizeDirection` | `unsigned long` → `float *` | 无项目头声明（Hex-Rays 生成端/我方类方法） | `gbengine.dll` 无此导出 ⇒ 不是 SDK 原型问题 | 改注解/生成侧（非 SDK 头） |
| 31 | `Role/RoleSystem.cpp:1866` | `Vec3Cross` | `unsigned long` → `struct gbVec3D *` | 无项目头声明（Hex-Rays 生成端/我方类方法） | `gbengine.dll` 无此导出 ⇒ 不是 SDK 原型问题 | 改注解/生成侧（非 SDK 头） |
| 32 | `Scene/CameraCtrl.cpp:239` | `sin` | `float *` → `double` | 无项目声明（DirectInput/`SendMessageA`/CRT） | `gbengine.dll` 无此导出；属 `dinput.h`/`windows.h`/CRT | 排除·系统 API/COM |
| 33 | `Scene/CameraCtrl.cpp:1022` | `GetPosition` | `float` → `float *` | 无项目头声明（Hex-Rays 生成端/我方类方法） | `gbengine.dll` 无此导出 ⇒ 不是 SDK 原型问题 | 改注解/生成侧（非 SDK 头） |
| 34 | `Scene/CameraCtrl.cpp:1067` | `GetPosition` | `float` → `float *` | 无项目头声明（Hex-Rays 生成端/我方类方法） | `gbengine.dll` 无此导出 ⇒ 不是 SDK 原型问题 | 改注解/生成侧（非 SDK 头） |
| 35 | `Scene/CameraCtrl.cpp:1184` | `GetPosition` | `float` → `float *` | 无项目头声明（Hex-Rays 生成端/我方类方法） | `gbengine.dll` 无此导出 ⇒ 不是 SDK 原型问题 | 改注解/生成侧（非 SDK 头） |
| 36 | `Scene/CameraCtrl.cpp:2894` | `void (void ** ,short *,unsigned long *,class CameraCtrl *,ch` | `unsigned short *` → `short *` | 无项目头声明（Hex-Rays 生成端/我方类方法） | `gbengine.dll` 无此导出 ⇒ 不是 SDK 原型问题 | 改注解/生成侧（非 SDK 头） |
| 37 | `Script/PalScript.cpp:635` | `CopyFrom` | `char [5]` → `unsigned long *` | 无项目头声明（Hex-Rays 生成端/我方类方法） | `gbengine.dll` 无此导出 ⇒ 不是 SDK 原型问题 | 改注解/生成侧（非 SDK 头） |
| 38 | `Script/PalScript.cpp:641` | `CopyFrom` | `int *` → `char *` | 无项目头声明（Hex-Rays 生成端/我方类方法） | `gbengine.dll` 无此导出 ⇒ 不是 SDK 原型问题 | 改注解/生成侧（非 SDK 头） |
| 39 | `Script/PalScriptMgr.cpp:109` | `SetAt` | `void *` → `int` | 无项目头声明（Hex-Rays 生成端/我方类方法） | `gbengine.dll` 无此导出 ⇒ 不是 SDK 原型问题 | 改注解/生成侧（非 SDK 头） |
| 40 | `Script/PalScriptMgr.cpp:3212` | `CopyRange` | `char (*)[32]` → `int *` | 无项目头声明（Hex-Rays 生成端/我方类方法） | `gbengine.dll` 无此导出 ⇒ 不是 SDK 原型问题 | 改注解/生成侧（非 SDK 头） |
| 41 | `Script/PalScriptMgr.cpp:3216` | `CopyRange` | `short *` → `int *` | 无项目头声明（Hex-Rays 生成端/我方类方法） | `gbengine.dll` 无此导出 ⇒ 不是 SDK 原型问题 | 改注解/生成侧（非 SDK 头） |
| 42 | `Script/ScriptSystem.cpp:251` | `SetAt` | `void *` → `int` | 无项目头声明（Hex-Rays 生成端/我方类方法） | `gbengine.dll` 无此导出 ⇒ 不是 SDK 原型问题 | 改注解/生成侧（非 SDK 头） |
| 43 | `UI/EquipUI.cpp:1695` | `void (char *,int,int *,class EquipUI *)` | `unsigned char *` → `char *` | 无项目头声明（Hex-Rays 生成端/我方类方法） | `gbengine.dll` 无此导出 ⇒ 不是 SDK 原型问题 | 改注解/生成侧（非 SDK 头） |
| 44 | `UI/PropUI.cpp:873` | `void (float *,int,char *,class PropUI *,char *,unsigned long` | `unsigned char *` → `char *` | 无项目头声明（Hex-Rays 生成端/我方类方法） | `gbengine.dll` 无此导出 ⇒ 不是 SDK 原型问题 | 改注解/生成侧（非 SDK 头） |
| 45 | `UI/StateUI.cpp:2312` | `void (unsigned long,unsigned long)` | `void (__cdecl ***  )(unsigned long,unsigned long)` → `unsigned long` | 无项目头声明（Hex-Rays 生成端/我方类方法） | `gbengine.dll` 无此导出 ⇒ 不是 SDK 原型问题 | 改注解/生成侧（非 SDK 头） |
| 46 | `UI/StateUI.cpp:2334` | `void (unsigned long,int)` | `void (__cdecl ***  )(unsigned long,int)` → `unsigned long` | 无项目头声明（Hex-Rays 生成端/我方类方法） | `gbengine.dll` 无此导出 ⇒ 不是 SDK 原型问题 | 改注解/生成侧（非 SDK 头） |
| 47 | `free_functions.cpp:6174` | `void (int,char *,int *,int)` | `unsigned char *` → `char *` | 无项目头声明（Hex-Rays 生成端/我方类方法） | `gbengine.dll` 无此导出 ⇒ 不是 SDK 原型问题 | 改注解/生成侧（非 SDK 头） |
| 48 | `free_functions.cpp:6184` | `void (int,char *,int *,int)` | `unsigned char *` → `char *` | 无项目头声明（Hex-Rays 生成端/我方类方法） | `gbengine.dll` 无此导出 ⇒ 不是 SDK 原型问题 | 改注解/生成侧（非 SDK 头） |
| 49 | `free_functions.cpp:6198` | `void (int,char *,int *,int)` | `unsigned char *` → `char *` | 无项目头声明（Hex-Rays 生成端/我方类方法） | `gbengine.dll` 无此导出 ⇒ 不是 SDK 原型问题 | 改注解/生成侧（非 SDK 头） |
| 50 | `free_functions.cpp:6222` | `int (int,char *,int *,int)` | `unsigned char *` → `char *` | 无项目头声明（Hex-Rays 生成端/我方类方法） | `gbengine.dll` 无此导出 ⇒ 不是 SDK 原型问题 | 改注解/生成侧（非 SDK 头） |
| 51 | `free_functions.cpp:6255` | `void (int,char *,int *,int)` | `unsigned char *` → `char *` | 无项目头声明（Hex-Rays 生成端/我方类方法） | `gbengine.dll` 无此导出 ⇒ 不是 SDK 原型问题 | 改注解/生成侧（非 SDK 头） |
| 52 | `free_functions.cpp:6280` | `int (int,char *,int *,int)` | `unsigned char *` → `char *` | 无项目头声明（Hex-Rays 生成端/我方类方法） | `gbengine.dll` 无此导出 ⇒ 不是 SDK 原型问题 | 改注解/生成侧（非 SDK 头） |
| 53 | `free_functions.cpp:6305` | `int (int,char *,int *,int)` | `unsigned char *` → `char *` | 无项目头声明（Hex-Rays 生成端/我方类方法） | `gbengine.dll` 无此导出 ⇒ 不是 SDK 原型问题 | 改注解/生成侧（非 SDK 头） |
| 54 | `free_functions.cpp:6323` | `void (int,char *,int *,int)` | `unsigned char *` → `char *` | 无项目头声明（Hex-Rays 生成端/我方类方法） | `gbengine.dll` 无此导出 ⇒ 不是 SDK 原型问题 | 改注解/生成侧（非 SDK 头） |
| 55 | `free_functions.cpp:6339` | `void (int,char *,int *,int)` | `unsigned char *` → `char *` | 无项目头声明（Hex-Rays 生成端/我方类方法） | `gbengine.dll` 无此导出 ⇒ 不是 SDK 原型问题 | 改注解/生成侧（非 SDK 头） |

### 1.1 代表原文（每类前 3 条，`pal3/src/<unit>`）
- **改注解/生成侧（非 SDK 头）**
  - `Combat/CCBSystem.cpp:1662` `(((CCBStage *)this->m_pStage))->CCBStage::EditorUpdate(v3);`
  - `GameBase/InputSystem.cpp:50` `(((PtrArray *)&g_pScriptObjArray))->PtrArray::SetAt(nIndex, (int)v4);`
  - `Misc/CCBUICtrl.cpp:625` `result = (((CCBSystem *)*(CCBSystem **)((UIWnd *)this)))->CCBSystem::CreateUIObj(&ppUI, 0, 0x40u);`
- **排除·系统 API/COM**
  - `GameBase/GRPinput.cpp:40` `0) )`
  - `GameBase/GRPinput.cpp:44` `dword_573C64);`
  - `GameBase/GRPinput.cpp:59` `0) )`
- **SDK头声明与导出修饰一致·调用点/注解**
  - `GameBase/GRPinput.cpp:1698` `if ( (((gbRay *)v3))->gbRay::IsColTriangle(*v7,   v7 + 1,   v7 + 2,  v23) )`
- **范围外·include/pal3/ida_defs.h**
  - `Misc/gbBinkVideo.cpp:1504` `BinkCopyToBuffer(this->m_hBink, nVal, nVal2, nVal3, nVal4, nVal5, nVal6 | 0x80000000);`
  - `Misc/gbBinkVideo.cpp:2639` `a1->m_hBink = (BINK *)BinkOpen(a2, a5);`
  - `Misc/gbBinkVideo.cpp:2658` `(unsigned int)&g_BaseVFileSystem.m_cpk.m_tableU.m_CPKTable[7587].dwOriginSize | a5);`

## 2. 两条 SDK 符号的详证
### 2.1 `gbRay::IsColTriangle`（唯一命中 `include/gbengine` 的条目）
- 我方声明：`include/gbengine/gbengine_types.h:201` `int IsColTriangle(struct gbVec3D &p0, struct gbVec3D &p1, struct gbVec3D &p2, struct gbVec3D &p3);`（`:202` 三参版）。
- DLL 侧：`original/gbengine.dll` 导出 `?IsColTriangle@gbRay@@QAEHAAUgbVec3D@@000@Z` 与 `?IsColTriangle@gbRay@@QAEHAAUgbVec3D@@00@Z`；`QAE`=thiscall，`AAU`=`gbVec3D &` ⇒ 头声明正确。
- 调用点：`pal3/src/GameBase/GRPinput.cpp:1698` `IsColTriangle(*v7, v7 + 1, ...)` 第 2 参是 `gbVec3D *` ⇒ 生成/注解侧修（`*` 缺一或局部类型错），不属头。
### 2.2 `GetPosition` 一族（3 条）
- 符号是 `RoleSystem::GetPosition`（`CameraCtrl.cpp:1022/1067/1184`），**不是** `gbEngine` 的 `gbAudioManager::GetPosition(gbVec3D&)`；`gbengine.dll` 只有 `?GetPosition@gbSound3DNode@@QAEXAAUgbVec3D@@@Z`。
- 分类=改注解：`RoleSystem::GetPosition` 形参/成员类型与调用实参（`pOut[0].x` 为 `float`）不一致。

## 3. 排除项与原因（10 条）
- **系统 API/COM（6）**：`GRPinput.cpp:40/44/59/63` 的 `IDirectInput8A/IDirectInputDevice8A` 函数指针、`CCBUICtrl.cpp:1916` `SendMessageA`、`CCBUICtrl.cpp:1789` `HWND` 回调、`CameraCtrl.cpp:239` `sin`。这些来自 `dinput.h`/`windows.h`/CRT，`gbengine.dll` 无对应导出，不属项目头。
- **范围外（4）**：`gbBinkVideo.cpp:1504/2639/2658/2666` 的 `BinkCopyToBuffer/BinkOpen/BinkSetVolume`，声明在 `include/pal3/ida_defs.h`（项目自有头），来自 `binkw32.dll`；lead seq1 限定本卡只动 `include/gbengine/**` ⇒ 另卡。

## 4. 注解归属段（不进头文件，按类聚合）
| 类/符号组 | 条数 | 典型条目 |
|---|---:|---|
| `回调函数指针` | 21 | 见 §1 |
| `PtrArray` | 5 | 见 §1 |
| `GetPosition` | 3 | 见 §1 |
| `SendWindowMessage` | 2 | 见 §1 |
| `CopyFrom` | 2 | 见 §1 |
| `EditorUpdate` | 1 | 见 §1 |
| `CreateUIObj` | 1 | 见 §1 |
| `FormatCombatBuffer` | 1 | 见 §1 |
| `CreateFromTemplate` | 1 | 见 §1 |
| `CmdUpdateRolePath` | 1 | 见 §1 |
| `AddSoundEntry` | 1 | 见 §1 |
| `ComparePointers` | 1 | 见 §1 |
| `LoadAudioFromFile` | 1 | 见 §1 |
| `SetMoveTarget` | 1 | 见 §1 |
| `NormalizeDirection` | 1 | 见 §1 |
| `Vec3Cross` | 1 | 见 §1 |

## 5. 复现
```bash
python3 - <<PY
import json,re
d=json.load(open("data/status/probe_census.json"))["s2"]
for u in d["results"]:
  for e in u["errors"]:
    if e["code"] in ("C2664","C2784"): print(u["unit"],e["line"],e["msg"])
PY
objdump -p original/gbengine.dll | grep -E "IsColTriangle|GetPosition"
```

## 6. 边界
- 首批**零头文件改动**：`git diff --stat -- include/ tools/compilers` 为空；doc 之外无写入。
- 落地批次：等这批分流被签后，另卡只处理「真原型不符且证据齐全」的条目（本批为 0），每批 ≤10。
