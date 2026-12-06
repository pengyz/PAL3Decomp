# GRPinput 生成端：C2664 实参形态归一（#487）

日期：2026-12-06　范围：`pal3/src/GameBase/GRPinput.cpp`　改动面：**仅** `pipeline/gen/stages/stage5_fixup.py` + `tests/test_grpinput_argforms.py` + 本 doc

## 1. 规则

- 函数：`fix_directinput_int_ptr_args(code)`（`pipeline/gen/stages/stage5_fixup.py`）
- 开关：`PAL3_DISABLE_485_DINPUT_INTPTR`（默认关=规则开；`=1` 关规则）
- 判据：`(* (… __stdcall **)(…` 函数指针 cast 后，调用实参表内**首个** `dword_X` 改写为 `(int *)dword_X`；只改「签名已声明 `int *` 形参」的 DirectInput 调用，普通 `dword_` 读/赋值不动。
- 单测：`tests/test_grpinput_argforms.py` 4 passed（CreateDevice 形 / DeviceMethod 形 / 非 int* 签名不动 / 普通 dword 不动）。

## 2. 两态（同树、完整 codegen）

| 态 | generated_at | 单元 | ok | own-fail | 总错 | GRPinput.cpp |
|---|---|---|---|---|---|---|
| OFF（`PAL3_DISABLE_485_DINPUT_INTPTR=1`） | 2026-12-06T04:00:28 | 229 | 195 | 34 | 134 | **10** |
| ON（默认） | 2026-12-06T04:10:01 | 229 | 195 | 34 | 132 | **6** |

`ok→fail=0`：OFF/ON 的 ok 单元集合一致。`check` 未改检查器（`0 new errors + 17 frozen`）。`codegen rc1` 为 `regression_detector` 对 2026-11-27 旧 baseline 的既有漂移（两态同）。

## 3. 未触碰 annotations

本卡 `git diff --stat` 只有 `pipeline/gen/stages/stage5_fixup.py`（+39 行）与 `tests/test_grpinput_argforms.py`（新增）；`data/annotations/**` 零改动。现场 `git status` 里 `globals.json`、`CCBUICtrl.json` 的 M 属他卡在途（#484/拆骨），非本卡。

## 4. 判为「注解签名错」、留待注解卡

- 790/827/830 共 5 条（C2259×3、C2678×1、C2440×1）：`IDirectInputDevice8 v9;` 按值实例化/比较/赋值，decomp 把指针当值；生成端无法在不知道真实类型时修正，需重新导出该函数（或注解卡按指针重建局部）。
- 1700 1 条（C2664）：`gbRay::IsColTriangle` 静态/自由调用被 `transform_oop_calls` 当成员调用（引用形参收指针/值），属 oop 改写面；若确认它应为 static，可在注解层标 static 让改写跳过，属另一张卡。

## 5. 复现

```bash
python3 pipeline/cli.py codegen all                                   # ON
PAL3_DISABLE_485_DINPUT_INTPTR=1 python3 pipeline/cli.py codegen all  # OFF
python3 -m pytest -q tests/test_grpinput_argforms.py                  # 4 passed
```
