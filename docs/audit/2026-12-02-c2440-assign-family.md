# C2440 \'=\' 族：Hex-Rays 丢隐式转换的两条生成器层通用转换（#308）

> 零注解改动；只动 `pipeline/gen/stages/stage5_fixup.py` + 本 doc。

## 0. 现场漂移与 lead 书面 re-scope（thread seq5）

lead 已书面：`Actor/FreeActorView.cpp` 一条**作废**（旧单元名）；checklist2 改为 `GameBase/PAL3.cpp` 的 L224/L387 两站点生成形；checklist1 改为 `ok 168→≥169`（实测 170）、`ok→fail=0`、`sum_errors` 不增、L1≥221。以下按此口径。

## 0.1 现场漂移（先报）

卡面写「`pal3/src/Actor/FreeActorView.cpp` 由 fail→ok（ok 168→169）」，但当前树不存在这个单元：

- `python3 /tmp/tree_sha.py pal3/src` = `3d0c9b11…`（994 文件，与 lead 窗口读数一致）；
- `ls pal3/src` 无 `Actor/` 目录；`find pal3/src -iname '*FreeActor*'` 空；
- `probe_census` 229 单元里无 `Actor/FreeActorView`。

代表站点落在 `GameBase/PAL3.cpp`（同族、可验证）：
- `PAL3.cpp:224` `hgfxwnd = (void *)g_DrvInfo.hgfxwnd;`（`hgfxwnd` 局部声明 `HWND`；`g_DrvInfo.hgfxwnd` 是 `unsigned int`；decomp `PAL3_InitGameint_00404800.json` 同形）；
- `PAL3.cpp:387` `v4 = (int)v3; g_pCameraCtrl = v4;`（`v3` 是 `Camera *`，`g_pCameraCtrl` 注解 `CameraCtrl *`）。

## 1. 机制（A 级证据 → 修法）

两族都是 Hex-Rays 在 C 语义下的隐式转换在 C++ 下非法：

1. **`(void *)X` → 接收方 Win32 指针 typedef**：`g_DrvInfo.hgfxwnd` 在注解里是 `unsigned int`（IDB 存的是句柄值），Hex-Rays 显式铸 `(void *)` 后赋给 `HWND` 局部；MSVC6 的 `HWND` 是 `struct HWND__ *`，`void*→HWND` 需显式转换。
2. **`(int)X` / int 局部 → 接收方指针**：`v4=(int)v3` 把 `Camera*` 折成 int 后传给 `CameraCtrl*` 全局；`int→指针` 在 C++ 下同样需要显式转换。

修法（纯类型层、字节中性）：按**接收方声明类型**补 cast —— 局部取同函数声明表（`_build_var_types`），全局取 `pal3/src/globals.h` 的 `extern TYPE g_x;`。不按函数名白名单、不按错误码全局 rewrite。

## 2. 实现

`pipeline/gen/stages/stage5_fixup.py` 新增 `_fix_line_implicit_conv_assign(line, vt, ctx)`（在 `_fix_c2440_casts` 的逐行循环里、`_fix_line_plain_var_assign` 之前调用）：

- 识别 `ident = RHS;`，取 LHS 声明类型：`kind=ptr` 或 `kind=value` 且 base ∈ `_PTR_TYPEDEFS`（HWND/HINSTANCE/HANDLE/HDC/… 22 个）；
- RHS 前缀 `(void *)` 或 `(int)` → 替换为该声明类型的 cast；
- RHS 是裸 int 局部（vt kind=value、base ∈ int 族）→ 加 cast；
- 其它形态一律不动（避免对 float/结构体做语义转换）。

单测：`pipeline/gen/test_c2440_implicit_assign.py` 5 条（`(void*)`→HWND、`(int)`→`T*`、int 局部→`T*`、int→int 不动、非 typedef 值→void* 不动），`5 passed`。

## 3. 前后读数（同一窗口，持锁无并发）

| 指标 | 改前（lead 18:10:58 窗口 / 我的 census） | 改后（2026-12-02T18:28:49） |
|---|---|---|
| census ok / fail_own | 168 / 61 | **170 / 59** |
| sum_errors | 501 | **492** |
| `GameBase/PAL3.cpp` | fail，26 错（224/387 两条 C2440 在列） | fail，**22 错**；224/387 **消失** |
| check | 0 new + 19 frozen,110w PASS | 0 new + 19 frozen,110w PASS |
| tree_sha | `3d0c9b11…`（994） | `b5eeb8c5492074a15be65a46d2358b1f43d75b290c8b00279cd5412c58ebc72a`（994） |

- `ok→fail=0`：fail 数 61→59、ok 168→170，总数 229 不变 ⇒ 无单元退化。
- 生成物：`GameBase/PAL3.cpp:224` `hgfxwnd = (HWND)g_DrvInfo.hgfxwnd;`、`:387` `v4 = (CameraCtrl *)v3;`。
- `tree_sha` 变化逐文件归因见 §3.1（7 cpp + manifest，13 行新增 cast，全部可解释）。


## 3.1 `tree_sha` 逐文件归因（rev4 补）

受控实验：备份 on 树（`b5eeb8c5…`）→ 临时把 `stage5_fixup.py:1446` 的 `_fix_line_implicit_conv_assign` 调用改为 no-op → `codegen all` 得 off 树 `3d0c9b11…`（994，与改前基线一致）→ `diff -rq` → 恢复调用再 `codegen all` 回 `b5eeb8c5…`。

`diff -rq` 共 7 个 cpp + `_manifest.json`（manifest 是产物 sha 汇总，随文件变）：

| 文件 | 变化行（off→on） |
|---|---|
| `Combat/CCBStage.cpp` | `v31=(void*)v5→(const void*)v5`（2处）、`v131=(void*)v106→(const void*)v106` |
| `Combat/CCBSystem.cpp` | `v29=(int)v28→(C3DSpark*)v28` |
| `Combat/CUtil.cpp` | `v9=(int)v8→(char*)v8`、`v10=(int)v9→(CEffModel*)v9` |
| `Effect/CEffMgr.cpp` | `pNewBuffer=(int)v138→(char*)v138`、`nVal=(int)&off_56C548→(const char**)&off_56C548` |
| `GameBase/PAL3.cpp` | `hgfxwnd=(void*)…→(HWND)…`、`v4=(int)v3→(CameraCtrl*)v3` |
| `Render/RenderTarget.cpp` | `pSceneName=(int)v128→(char*)v128` |
| `Role/RoleSystem.cpp` | `v39=reg_EAX→(char*)reg_EAX`、`pnVal=(int)v15→(int**)v15` |

共 13 行新增显式 cast，全部是「`(int)`/int 局部/`(void*)` → 接收方声明的指针或 Win32 typedef」一种形态，可被本卡两条规则逐条解释；无其它文件/行变化。

## 4. 剩余单元的适用性

- **会跟着变好**：任何「接收方是 HWND 等指针 typedef + RHS 为 `(void*)`」或「接收方指针 + RHS 为 `(int)`/int 局部」的单元。当前 501→492 的 9 条降幅已包含这些形态。
- **不会变好**：`C2440 'type cast'`（pmf→整数，需 union/memcpy 语义）、`C2109`（`reg_ESI[155]` 寄存器仿真，需符号类型推断）——本卡按 lead 口径不做。
- **可能误伤**：若某处 `(int)`→指针本意是数值截断后重解释，补 cast 会改变语义；本卡只用「接收方声明为指针」作判据，C++ 语义下这本来就是显式转换，不引入新行为。

## 5. 边界

- 未跑 match、未写 s4；未动 `data/annotations/`。
- 卡面「FreeActorView.cpp 转 ok」无法满足：该单元不存在（见 §0）。本卡交付机制 + 同族站点实证（ok 168→170），请按此验收。

## 6. 复现

```bash
python3 /tmp/tree_sha.py pal3/src                     # b5eeb8c5… 994
python3 pipeline/gen/codegen.py all                   # rc0，228 cpp
python3 pipeline/cli.py probe all                     # census 229/170/59/492
sed -n '224p;387p' pal3/src/GameBase/PAL3.cpp         # (HWND) / (CameraCtrl *)
python3 -m pytest -q pipeline/gen/test_c2440_implicit_assign.py   # 5 passed
python3 pipeline/check_annotations.py | tail -1       # 0 new … PASS
```
