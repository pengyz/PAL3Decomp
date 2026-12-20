#pragma once
// IDA Hex-Rays pseudo-code compatibility macros
// These allow IDA-generated code to compile directly

#include <windows.h>
#include <string.h>
#include <stdlib.h>
#include <stdio.h>
#include <math.h>
#include <malloc.h>
#include <time.h>   // [CRT 声明 20261123] _strdate/_strtime 语料渲染(Logger 域)+auto-include 检测不覆盖 CRT 头 ⇒ C2065

#include "pal3/pal3_stl.h"
#include "gbengine/gbengine_types.h"
#include "gbengine/gbTexture.h"
#include "gbengine/gbMesh.h"
#include "gbengine/gbCamera.h"
#include "gbengine/gbActor.h"
#include "gbengine/gbActorMgr.h"
#include "gbengine/gbAudio.h"
#include "gbengine/gbGeomNode.h"
#include "gbengine/gbGfxManager.h"
#include "gbengine/gbMisc.h"
#include "gbengine/gbParticle.h"
#include "gbengine/gbPrintFont.h"
#include "gbengine/gbRenderEffect.h"
#include "gbengine/gbSceneGraph.h"
#include "gbengine/gbVFileSystem.h"
#include "gbengine/gbVisNode.h"

// ttl aliases + uchar/uint now live in pal3/ida_types.h (single definition
// site, shared with standalone-compiled generated headers)
#include "pal3/ida_types.h"

// DirectInput 8 (DX SDK provides full dinput.h with IDirectInput8A)
#define DIRECTINPUT_VERSION 0x0800
// [batch-link-imp] dinput.h declares DirectInput8Create with C++ REFIID (=const IID&),
// but the decomp call site passes `&riidltf` (const IID*) and the binary imports the
// plain stdcall `_DirectInput8Create@20`. Rename the SDK declaration while including
// dinput.h, then declare the pointer form below (binary evidence: original/PAL3.exe
// import DINPUT8.DLL -> DirectInput8Create; dinput8.lib exports __imp__DirectInput8Create@20).
#define DirectInput8Create DirectInput8Create_SDK
#include <dinput.h>
#undef DirectInput8Create

// (DirectInput forward declarations moved above GRPinput include)

// Allow C-style implicit void* conversion (IDA generated code relies on this)
#pragma warning(disable: 4133)  // incompatible pointer types

#define LOBYTE(x)   (*((_BYTE*)&(x)))
#define HIBYTE(x)   (*(((_BYTE*)&(x))+(sizeof(x)-1)))
#define LOWORD(x)   (*((_WORD*)&(x)))
#define HIWORD(x)   (*(((_WORD*)&(x))+1))
// 挂账⑥ C2065 补 2026-10-06：IDA 符号字宏（HIWORD 同款解引用形——位保持） 
#define SLOWORD(x)  (*(((__int16*)&(x))))
#define SHIWORD(x)  (*(((__int16*)&(x))+1))
// [SLOBYTE 族补 20261123] hexrays 对**有符号**窄读渲染 SLOBYTE/SHIBYTE
//   (RoleSystem.cpp L9957 UpdateAnimState(SLOBYTE(m_nMovement)) 实证)—— 
//   旧表只有 LOBYTE/HIWORD 族, 有符号变体缺位 ⇒ C2065。解引用形=位保持,
//   符号性由消费上下文(int 提升前 short 截断)承接, 与 hexrays 值语义一致。 
#define SLOBYTE(x)  (*(((__int8*)&(x))))
#define SHIBYTE(x)  (*(((__int8*)&(x))+1))
#define SLODWORD(x) (*(((__int32*)&(x))))
#define SHIDWORD(x) (*(((__int32*)&(x))+1))
// Bink API declarations live together with the rest of Bink below.
// 阶2批 2026-10-06：MMX 型（MagicUI __m64 C2065 族——MSVC6 内建型缺声明；`__int64` MSVC6 形）
typedef __int64 __m64;
#define LODWORD(x)  (*((_DWORD*)&(x)))
#define HIDWORD(x)  (*(((_DWORD*)&(x))+1))

#define BYTE1(x)    (*(((_BYTE*)&(x))+1))
#define BYTE2(x)    (*(((_BYTE*)&(x))+2))
#define BYTE3(x)    (*(((_BYTE*)&(x))+3))

#define BYTEn(x, n) (*(((_BYTE*)&(x))+(n)))
#define WORDn(x, n) (*(((_WORD*)&(x))+(n)))

#define PAIR64(high, low) (((unsigned __int64)(high) << 32) | (unsigned long)(low))

// IDA boolean type
#ifndef BOOL
typedef int BOOL;
#endif

// Allow void* implicit conversion (C++ compatibility for IDA code)
#pragma warning(disable: 4312)  // conversion to greater size
#pragma warning(disable: 4311)  // pointer truncation
#pragma warning(disable: 4302)  // truncation
#pragma warning(disable: 4267)  // size_t conversion
#pragma warning(disable: 4244)  // narrowing
#pragma warning(disable: 4018)  // signed/unsigned mismatch

// IDA decompiler artifacts (Hex-Rays pseudo-code that leaked through codegen)
#define JUMPOUT(x)
typedef void _UNKNOWN;
#define _EAX 0
#define _EBX 0
#define _ECX 0
#define _EDX 0
#define _ESI 0
#define _EDI 0
#define _EBP 0
#define _AX 0
#define _ET1 0
#define Func 0
static void *retaddr = 0;
#define BYTE4(x) (*(((_BYTE*)&(x))+4))
#define SBYTE4(x) (*(((char*)&(x))+4))
#define COERCE_VOID_THISCALL_DWORD_DWORD_(x) ((void*)(x))

// IDA helpers
#define qmemcpy memcpy

// CRT 前向声明（T145）。A 级证据：PAL3.exe@0x55434F
//   `6a 19` push 0x19 ; `e8 1c 0e 00 00` call 0x555172 ; `59` pop ecx ; `c3` ret
//   ⇒ caller-clean = __cdecl，1 个 int 形参，void 返回。 
//   VC6 公开头未声明该符号 ⇒ RenderTarget2.cpp:3262 C2065。 
extern "C" void __cdecl _amsg_exit(int);
#define SLODWORD(x) (*((_DWORD*)&(x)))
#define SHIDWORD(x) (*(((_DWORD*)&(x))+1))
#define COERCE_FLOAT(x) (*(float*)&(x))
#define COERCE_DOUBLE(x) (*(double*)&(x))
// [COERCE_INT 补宏 2026-10-16] 词法产物 `COERCE_INT(x)` 原 0 定义/2+ 引用（宏缺口）：
// 语义=**浮点位重解释为 int**（COERCE 族逆向；实测 CCBRoleState:1864 等 4 站 
// `COERCE_INT(*(float *)(...+916))` = float 槽位传 int 形参）。同族 rvalue 教训： 
// 宏内取址仅限左值；rvalue 用 _pal3_coerce_i32 helper（取值传参）。 
#define COERCE_INT(x) (*(int*)&(x))
#define __PAIR64__(high, low) (((unsigned __int64)(high) << 32) | (unsigned int)(low))

// [F-CG#731 2026-12-14] Hex-Rays 对相邻字节比较会产出 __PAIR16__(hi,lo) .
// （hi 在高 16 位、lo 在低 16 位）。MSVC6 无该 intrinsics；用 __inline 函数 .
// 而不是宏，避免实参双求值（实参可能带 ++/函数调用）。 .
// 真实调用样例：asm/pal3/decomp/PAL3_GetCommandLineParamvoid_00406980.json .
//   __PAIR16__(g_RoleSlotBuf.m_unk_0x196c.raw[590], 0) == (unsigned __int8)...raw[591] .
static __inline unsigned int __PAIR16__(unsigned int hi, unsigned int lo) {
  return ((hi & 0xFFFFu) << 16) | (lo & 0xFFFFu);
}

// 【2026-09-15 加】上面三个宏内部对实参取地址（`&(x)`）⇒ **实参必须是 lvalue**。 
// 而 Hex-Rays 会产出 `COERCE_FLOAT(GetTickCount())` 这类**对 rvalue 取地址**的形态 
// ⇒ MSVC6 报 `C2102: '&' requires l-value`（实测 pal3/src/Misc/UI3DCtrl.cpp:384/389）。 
// 下面用**取值传参的 inline 函数**替代：形参本身即 lvalue ⇒ 语义等价（按位重解释）， 
// 且 __forceinline 保证与宏一致的零开销（MSVC6 支持 __forceinline）。 
// ⚠️ 名字刻意避开双下划线开头（那是实现保留命名空间）。 
// [F-CG#15 回归修 2026-10-15] 模板化（任意实参型保位）：非模板版签名过窄—— 
// 指针/cast 形实参（`(UIBigMap *)&x` 等）过 `unsigned long` 断型 C2664（实测 
// UIBigMap.cpp:300）；模板取值传参 = 形参 lvalue + 位重解释 ⇒ 与宏语义等价且 
// 覆盖全型。双参版本（f64 对 32 位实参的 8 字节读）与原宏同语义（刻意保留）。 
template<class T> __forceinline float  _pal3_coerce_f32(T v) { return *(float *)&v; }
template<class T> __forceinline double _pal3_coerce_f64(T v) { return *(double *)&v; }
__forceinline long   _pal3_slo_dword(unsigned __int64 v) { return (long)(unsigned long)v; }
__forceinline long   _pal3_shi_dword(unsigned __int64 v) { return (long)(unsigned long)(v >> 32); }
// [F-CG#19 2026-10-15] (POINT)__PAIR64__(H,L) 的位等价 helper：宏低 32=L=POINT.x、 
// 高 32=H=POINT.y（PtInRect 按值传 8B）。MSVC6 拒 __int64→struct 直转（C2440/C2102）。 
// [COERCE_INT 补宏 2026-10-16] rvalue 形 helper（同 COERCE_FLOAT 族教训：宏内取址
// 仅限左值 ⇒ rvalue 走取值传参形）。位等价：float 位模式 → int 同位。 
__forceinline int    _pal3_coerce_i32(float v) { return *(int *)&v; }
__forceinline POINT  _pal3_pair_to_point(unsigned int high, unsigned int low) {
    POINT p; p.x = (long)low; p.y = (long)high; return p;
}

// IDA FLIRT misidentifications
#define CRT_set_new_handler srand
#define __OFSUB__(x, y) (((x) ^ ((x) - (y))) & ((x) ^ (y)))

// IDA helper functions
inline int abs32(int x) { return x < 0 ? -x : x; }
inline void memset32(void *dst, unsigned long val, unsigned int count) {
    unsigned long *p = (unsigned long *)dst;
    while (count--) *p++ = val;
}
#define NAN (*(float*)&_nan_bytes)
static unsigned int _nan_bytes = 0x7FC00000;

// [CRT 2026-12-20] Original throw object type (1024 bytes; original PE
// call sites push __TI1?AV_Exception@@ and call __CxxThrowException@8).
// Declaring the real class and using `throw` lets VC6 generate the exact
// ThrowInfo/RTTI symbols (__TI1?AV_Exception@@, ??_R0?AV_Exception@@@8,
// __CT??_R0?AV_Exception@@@81024, __CTA1?AV_Exception@@) instead of the
// hand-written `_TI1_AV_Exception__` global that left 31 unresolved link
// symbols.  Size 1024 = original _Exception object payload.
class _Exception { public: char buf[1024]; };

// Forward declarations for common game/engine types used in generated code
class gbMatrixStack;
class gbSound2DNode;
class gbSound3DNode;

// Note: IDA misidentifies UIWnd as stdiobuf/std::ios_base in this binary.
// gen_cpp.py post-processing replaces these with UIWnd* automatically.
class UIWnd;

// Common game functions (should be declared via annotations + codegen pipeline)
// DO NOT add function declarations here - use data/annotations/functions.json
//
// F80 (round 138): these two stubs were declared `void f(int nMode = 0)`
// (free function, argument passed on the STACK), which does not match the binary.
// Evidence (IDA disassembly, A-level):
//   * every one of the 22 call sites is `lea ecx, [esp+..]` / `mov ecx, ..`
//     immediately followed by `call 0x00540F60 / 0x00540FA0` -> the argument
//     travels in ECX, there is no `push` at all;
//   * callee 0x00540F60: `mov ebx, ecx ... mov eax, ebx; retn` (no stack args,
//     returns the value unchanged) -> the parameter is a POINTER, not an int.
// Correct declaration is `void __fastcall f(void *a1)`: VC6 __fastcall puts the
// first argument in ECX and the callee does its own `retn`. This both clears the
// 11+11 `cannot convert parameter 1 from 'char [4]' / '.. *' to 'int'` errors and
// makes the emitted call sequence (`lea ecx`, not the former `push`) match the
// binary. NOTE: keep this comment ASCII-only - a UTF-8 Chinese comment read as
// GBK can end a line with byte 0x5C and swallow the next line (documented gotcha).
void __fastcall PushMatrixStacks(void *a1 = 0);
void __fastcall PopMatrixStacks(void *a1 = 0);
int UIRenderQuad(...);
void UIQuadManager_Reset();

// gbengine imports used across many files
gbVisNode * __cdecl gbLoadLightFile(const char *szFilename); // [2026-12-17] 返回型修正: PE 导入名 ?gbLoadLightFile@@YAPAVgbVisNode@@PBD@Z (0x56a318) 为 gbVisNode*
// [T10] 形参实证：PAL3::InitGFX@0x404FF0 调用点 `0x40500e push 0xbfd6c8` 后 
// `0x405013 call [0x56a1fc]`（gbengine 导入）——0xbfd6c8 = &g_DrvInfo（globals.json
// 结构体全局，含 display/window 参数）⇒ 实参是结构体指针，`int mode` 为占位误标。 
gbGfxManager * __cdecl gbCreateGraphManager(struct gbGfxDriverInfo *pDriverInfo); /* [L-VAR 2026-11-11d] return retyped: factory, sole call site assigns to gbGfxManager* */

// [CRT 2026-12-20] fs:[0] read helper for SEH prologues.  Original
// CEffGrid::Create 0x004c98f0 does `mov eax,fs:0x0` / `mov fs:0x0,esp`;
// VC6 has no __readfsdword intrinsic and winnt.h declares NtCurrentTeb as
// an external function (unresolved `_NtCurrentTeb`).  The inline asm below
// compiles to `mov eax,fs:0x0` and inlines under /O2.
static __inline void *pal3_GetExceptionList(void)
{
    void *pExceptionList;
    __asm { mov eax, fs:[0] }
    __asm { mov pExceptionList, eax }
    return pExceptionList;
}

// [CRT/import 2026-12-20] gbVec3D compiler-generated default-constructor
// closure.  Original Actor::SortAnimData 0x0041f30d does
// `mov eax, ds:0x56a56c; ... push eax`; 0x56a56c is the IAT slot for
// GBENGINE.DLL import ??_FgbVec3D@@QAEXXZ (PE import name RVA 0x17ecc8,
// hint 0x123 = "??_FgbVec3D@@QAEXXZ"; objdump -p PAL3.exe).  IDA names the
// slot ??_FgbVec3D@@QAEXXZ (gbVec3D::`default constructor closure').
// The backtick name is not a legal C++ identifier; reading the IAT slot
// through its absolute VA compiles to the same `mov eax,0x56a56c` load
// (tested with VC6: f(..., (int)(*(fn_t*)0x56a56c)) => a1 6c a5 56 00).
// The int-typed expression is used as ArraySort's int argument.
#define PAL3_GBVEC3D_DEFAULT_CTOR_CLOSURE ((int)(*(void (__thiscall **)(void *))0x56a56c))

// [T18] _TEB 最小定义：IDA 伪代码 `NtCurrentTeb()->NtTib.ExceptionList` 引用
// Windows SDK 的 _TEB（winnt.h 只前向声明、winternl.h 未引入 ⇒ C2027/C2227/C2228
// 三错同源）。A 级证据：CEffGrid@0x004C98F0 内 4c98f2 mov eax,fs:0x0 读 +
// 4c9903 mov fs:0x0,esp 写 —— fs:[0] 即 TEB.NtTib.ExceptionList（NtTib=TEB 首 
// 成员、ExceptionList=NT_TIB 首成员，二者皆 offset 0，段寄存器寻址直证）。 
// 仅补被引用通路所需的最小形；NT_TIB 复用 SDK winnt.h 既有定义。 
struct _TEB {
    NT_TIB NtTib;
};

// CRT functions that IDA references directly
// `_ftol` is MSVC's x87 ST0 -> long conversion helper: the original at
// 0x553514 reads the implicit x87 ST0 value and takes no stack parameters
// (plain `ret`; callers do `fld/fsub/fmul ...; call _ftol`).  A `(double)`
// parameter made Hex-Rays' zero-argument call sites fail C2660 and led
// stage5 to inject a bogus `0.0` argument, discarding ST0.  Keep the ABI
// as a no-argument cdecl function so `_ftol()` emits `call _ftol` with no
// push and consumes the same ST0 value as the original code.
extern "C" long __cdecl _ftol(void);
extern "C" unsigned char * __cdecl _mbsrchr(const unsigned char *, unsigned int);

// Bink Video SDK (external library, binkw32.dll; original/PAL3.exe imports
// BINKW32.DLL -> _BinkOpen@8/_BinkClose@4/_BinkDoFrame@4/_BinkWait@4/
// _BinkNextFrame@4/_BinkCopyToBuffer@28/_BinkOpenMiles@4/
// _BinkOpenDirectSound@4/_BinkSetSoundSystem@8/_BinkSetVolume@8).
// [batch-link-imp] stdcall + dllimport so the mangled names match binkw32.dll's
// exported stdcall decorations; lib/binkw32.def/.lib provide the import symbols.
typedef void *(__stdcall *BinkSoundSystemOpenFn)(unsigned int);
extern "C" {
__declspec(dllimport) void * __stdcall BinkOpen(void *data, unsigned int flags);
__declspec(dllimport) void __stdcall BinkClose(void *bink);
__declspec(dllimport) int __stdcall BinkDoFrame(void *bink);
__declspec(dllimport) int __stdcall BinkWait(void *bink);
__declspec(dllimport) void __stdcall BinkNextFrame(void *bink);
__declspec(dllimport) int __stdcall BinkCopyToBuffer(void *bink, void *buf, int pitch, int height, int x, int y, int flags);
__declspec(dllimport) void * __stdcall BinkOpenMiles(unsigned int freq);
__declspec(dllimport) void * __stdcall BinkOpenDirectSound(unsigned int freq);
__declspec(dllimport) int __stdcall BinkSetSoundSystem(BinkSoundSystemOpenFn soundsys, unsigned int freq);
__declspec(dllimport) int __stdcall BinkSetVolume(int hBink, int volume);
}
// [batch-link-imp] pointer-form DirectInput8Create (see dinput.h rename above);
// stdcall (_DirectInput8Create@20) resolved by dinput8.lib.
extern "C" __declspec(dllimport) HRESULT WINAPI DirectInput8Create(
    HINSTANCE hinst, DWORD dwVersion, const IID *riidltf, LPVOID *ppvOut, LPUNKNOWN punkOuter);

// Forward declarations for types used by decomp but not in VC6 SDK
// LPSPropValue is from MAPI (propidl.h/mapidefs.h) — not available in VC6
struct _SPropValue;
typedef struct _SPropValue *LPSPropValue;

// Suppress [[maybe_unused]] equivalent for MSVC6 (no-op)
// MSVC6 calls __thiscall "reserved for future use" when used in function pointer types
#pragma warning(disable: 4234)

// Direct calls to the gbVec3D compiler-generated default-constructor closure
// appear in Hex-Rays as `((void (__thiscall *)(T *))gbVec3D::`default
// constructor closure')(arg)`.  VC6 ignores `__thiscall` on function-pointer
// types, so a cast+call would pass the argument on the stack instead of in
// ECX.  This helper reproduces the original thiscall lowering exactly:
// `mov ecx, pThis; call dword ptr [0x56a56c]` (the raw-byte _emit avoids the
// extra 0x3E DS prefix that `__asm { call dword ptr ds:[...] }` emits).
static __inline void pal3_gbVec3D_default_ctor_closure_call(void *pThis)
{
    __asm { mov ecx, pThis }
    __asm { _emit 0xFF }
    __asm { _emit 0x15 }
    __asm { _emit 0x6C }
    __asm { _emit 0xA5 }
    __asm { _emit 0x56 }
    __asm { _emit 0x00 }
}

// CCBSystem member function to __cdecl function pointer cast (via union type pun).
// MSVC6 C-style cast from member fn ptr to __cdecl fn ptr is illegal.
// Overloaded overloads need explicit static_cast to disambiguate.
template <typename F, typename M>
inline F mfp_cast(M mfp) {
    union { M m; F f; } u;
    u.m = mfp;
    return u.f;
}

// [T14/T9-F-memfnptr] 成员函数指针→位模式（实参形等价变换）：
// MSVC6 单继承 PMF 紧凑表示=4 字节纯地址（实测 sizeof==4）⇒ union 位拷贝取出 
// 的 u 与原始「地址入参」字节一致；MSVC6 拒绝 PMF↔整型直接 cast（C2440， 
// T9 探针实测）⇒ union 旁路是唯一不改字节的表达式形。模板参数化以容纳任意 PMF 形。 
template <class PMF>
inline unsigned int pmf_to_u32(PMF pmf) {
    union { PMF p; unsigned int u; } _c;
    _c.p = pmf;
    return _c.u;
}

// Hex-Rays MACRO_NULL enumeration (None = 0)
#ifndef None
#define None 0
#endif
