# Free-helper thiscall ABI probe on MSVC6 (2026-12-21, ev_0485)

## Scope / question

The generated tree currently emits `free_helper_confirmed` thiscall annotations as
`__cdecl` free functions:

- `pal3/src/free_functions.h:261`: `void UpdateSceneEffectInput(void *a1, double fVal);`
- `pal3/src/free_functions.cpp:9385` call and `:9392` definition use the same cdecl form.

Original `0x005359b0` is thiscall: ECX = object (`a1`), double `fVal` on stack, epilogue
`ret 8`. There are **16** `free_helper_confirmed` thiscall entries in
`data/annotations/functions.json` (all `sig_model.cc == thiscall`). Note:
`0x00541490 j_UIQuadManager_Destroy` is also a free thiscall
(`void __thiscall (UIQuadManager *)`) but its annotation does **not** set
`free_helper_confirmed`; it is outside the 16-entry guarded subset and receives the
same cdecl fallback.

Question: does MSVC6.0 SP0 actually reject `__thiscall` on free functions? If it accepted
it, `pipeline/gen/data.py::free_sig_decl` could emit it for the guarded subset. This
probe tested the toolchain directly instead of relying on the existing claim in the
docstring.

## Probe

Worktree: `/home/peng/workspace/pal3_wt_loss_abi` (branch `loss-abi`, base `c6617cdb1`).
Compiler: `tools/wine_cl.sh` -> `tools/compilers/msvc6.0/Bin/CL.EXE` (Version 12.00.8168).
Exact flags (same as `data/status/s4_baseline.json`):

```
/nologo /TP /c /W3 /O2 /Ob2 /Oi /Ot /Oy /GF /Gy /GX /GR /MT /Gd
```

Command (per TU):

```
tools/wine_cl.sh /nologo /TP /c /W3 /O2 /Ob2 /Oi /Ot /Oy /GF /Gy /GX /GR /MT /Gd \
  /FoZ:\tmp\loss_abi_test\<probe>.obj Z:\tmp\loss_abi_test\<probe>.cpp
```

The four tiny TUs are under `/tmp/loss_abi_test/`; full output including disassembly is
in `pipeline/_logs/loss_abi_msvc6_probe.log` (worktree-local, not committed).

### Result A/B: explicit `__thiscall` on a free function / free function-pointer typedef

`probe_free_thiscall.cpp`:

```cpp
int __thiscall free_fn(int a) { return a + 1; }
```

```
Z:\tmp\loss_abi_test\probe_free_thiscall.cpp(2) : error C4234: nonstandard extension used : '__thiscall' keyword reserved for future use
exit=2
```

`probe_typedef.cpp`:

```cpp
typedef int (__thiscall *FN)(int);
```

```
Z:\tmp\loss_abi_test\probe_typedef.cpp(2) : error C4234: nonstandard extension used : '__thiscall' keyword reserved for future use
exit=2
```

The same error is produced at `/W0`, `/W1`, `/W3`, `/W4`, and `/w`. No `.obj` is
produced. **There is no warning level that makes this legal.**

### Result C: pragma-disabled path (mirrors `include/pal3/ida_defs.h:301`)

`include/pal3/ida_defs.h:301` contains `#pragma warning(disable: 4234)` globally. With
the same pragma in a TU (`probe_disabled.cpp`), compilation exits 0, but `__thiscall`
is **silently ignored** and the ABI is cdecl:

| Test (pragma disabled) | Mangled name | Code evidence |
|---|---|---|
| `int __thiscall free_fn(int)` | `?free_fn@@YAHH@Z` | `mov eax,[esp+4]; inc eax; ret` — byte-identical to `__cdecl` |
| `typename __thiscall *FN` through call | `?viaptr@@YAHP6AHH@ZH@Z` | parameter is pushed; caller does `add esp,4` |
| `static int S::sm(int)` with thiscall | `?sm@S@@SAHH@Z` | `mov eax,[esp+4]; inc eax; ret` (cdecl) |
| `extern "C" int __thiscall c_free(int)` | `_c_free` | `mov eax,[esp+4]; inc eax; ret` (cdecl) |
| non-static `int C::m(int)` | `?m@C@@QAEHH@Z` | `mov eax,[ecx]; mov ecx,[esp+4]; add eax,ecx; ret 4` (real thiscall) |

So disabling C4234 only makes the bad token compile; it **does not produce thiscall
ABI**. Emitting `__thiscall` on a free function would therefore be either a hard error
or a silent cdecl mismatch, never the original ABI.

### Result D: `__fastcall` equivalence boundary

`__fastcall` is legal on free functions and passes the first integer/pointer argument in
ECX. The probe (`probe_fastcall.cpp`) confirms it is ABI-equivalent to thiscall **only
when there are no further integer/pointer parameters**:

| Signature | Code evidence | Matches thiscall(double/float)? |
|---|---|---|
| `void __fastcall f(void *, double)` | ECX = ptr; double loaded from `[esp+4]/[esp+8]`; `ret 8` | yes |
| `void __fastcall f(void *, float)` | ECX = ptr; float loaded from `[esp+4]`; `ret 4` | yes |
| `void __fastcall f(void *)` | ECX = ptr; `ret` | yes |
| `void __fastcall f(void *, int)` | ECX = ptr; second int in **EDX**; `ret` | **no** (thiscall puts int on stack and uses `ret 4`) |

## Conclusion

1. **MSVC6 has no legal free-function `__thiscall`.** Without suppression it is
   `error C4234`; with suppression it is ignored and emitted as cdecl. A free
   function-pointer typedef has the same behavior. The existing comment in
   `pipeline/gen/data.py:17` is correct.
2. **Do not emit free `__thiscall`, and do not emulate it with a dummy struct/class
   wrapper, inline asm, or typedef tricks.** Those change symbol/name/ABI or invent a
   class without evidence; the repo rule forbids guessing class attribution.
   `free_sig_decl` dropping to cdecl is the only legal compilation form and must stay
   as-is for this probe outcome.
3. **Residual ABI mismatch is real but bounded to existing annotations.** The 16
   `free_helper_confirmed` thiscall entries (including `0x005359b0
   UpdateSceneEffectInput(void *, double)`) still compile as cdecl and therefore differ
   from the original binary's ECX receiver; this is not fixed here.

## Viable alternatives (not implemented in this change)

1. **Proper class attribution for `0x005359b0`.** Its body reads `Scene *` at `+0`,
   checks byte `+0xC0C`, and passes `+0xC0D` to `InputSystem::ProcessFrame`; caller
   `MiniGame3Update` passes `[MiniGame3+4]` as ECX. No named class with those offsets
   is currently evidenced, so `free_helper_confirmed` was used rather than inventing
   one. If a class with these member offsets is proven, emit a normal member function
   (real thiscall, `ret 8`) and rewrite the call site to member form.
2. **Guarded `__fastcall` emission for the signature-compatible subset.** For the 12
   entries whose explicit params after `this` are none or floating-point-only
   (e.g. `UpdateSceneEffectInput(void *, double)`, `NormalizeAngle(int, float)`), a
   `__fastcall` declaration is ABI-identical. The 4 entries with a second integer/pointer
   parameter (`ProcessTree`, `Method_B560`, `SetValue`, `PauseAllStreams`) are **not**
   equivalent because `__fastcall` moves that parameter to EDX. Any such emission
   would change mangled names and call sites and must be gated precisely + verified by a
   full isolated loop; it is not implemented here.
3. **ABI wrapper / inline asm** only if a specific function/target is justified by
   binary evidence; not appropriate as a general codegen rule.

## Guard / regression test

`tests/test_free_func_sig_decl.py::test_free_thiscall_is_downgraded_to_cdecl_never_emitted`
asserts that free `__thiscall` signatures are always emitted as cdecl (no `__thiscall`
token) for the direct, named, and multi-parameter forms, citing this probe and ev_0485.

## Validation

No production semantic code changed (only docstring/docs/test). No full loop was run;
the generated tree is unchanged from the seeded base. Existing worktree seed readings:
`data/status/s4_baseline.json` L1 baseline 642 (stale relative to merged main 646),
`data/status/baselines/latest.json` S2 249/249, `data/status/link_census.json`
units_linked 249 / LNK2005 3 / LNK1169 1 / unresolved 0. See `ev_0485`.
