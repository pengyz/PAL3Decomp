# GRPinput 单单元：C2664 实参形态与 v9 同根（#485/#487）

日期：2026-12-06　范围：`pal3/src/GameBase/GRPinput.cpp`　改动面：生成端 `stage5_fixup.py`（规则 `fix_directinput_int_ptr_args`）

## 1. 10 条逐条形态（卡面基线）

| 行 | 码 | 形态 | 责任层 |
|---|---|---|---|
| 40/59 | C2664 | `(*…__stdcall **)(IDirectInput8 *, int *, …)` 第2参 `int *` 收到 `dword_573810`/`dword_573800`（int） | 生成端实参 |
| 44/63 | C2664 | `(*…__stdcall **)(IDirectInputDevice8 *, int *)` 第2参收到 `dword_573C64`/`dword_573A5C` | 生成端实参 |
| 790 | C2259×2 | `IDirectInputDevice8 v9;` 按值实例化抽象类 | decomp 把指针当值，注解改不动 |
| 827 | C2678 | `v9 == 0xFF` 值比较 | 同上 |
| 830 | C2259/C2440 | `*v8 = (IDirectInputDevice8)(*(_BYTE*)&v9 - 1)` 值转换 | 同上 |
| 1700 | C2664 | `gbRay::IsColTriangle(v3, v7, v7+1, v7+2, &v23)` 被 `transform_oop_calls` 当成员调用（`->gbRay::IsColTriangle(*v7, v7+1, v7+2, v23)`），引用形参收指针/值 | decomp 静态调用形态 + 生成端 oop 改写 |

## 2. 落地（只动生成端）

规则 `fix_directinput_int_ptr_args`：命中 `(* (…__stdcall **)(…` 签名 cast 后，把调用实参表内**首个** `dword_X` 改写为 `(int *)dword_X`；普通 `dword_` 读/赋值不动。开关 `PAL3_DISABLE_485_DINPUT_INTPTR`（默认开）。

两态（同树、完整 codegen）：

| 态 | generated_at | 单元 | ok | own-fail | 总错 | GRPinput |
|---|---|---|---|---|---|---|
| OFF（env=1） | 2026-12-06T04:00:28 | 229 | 195 | 34 | 134 | **10** |
| ON（默认） | 2026-12-06T04:10:01 | 229 | 195 | 34 | 132 | **6**（C2259 3/C2678 1/C2440 1/C2664 1） |

`ok→fail=0`：OFF/ON 的 ok 单元集合一致。`check` 未改检查器；注解文件零改动。`codegen rc1` 为 `regression_detector` 对 2026-11-27 旧 baseline 的既有漂移（两态同）。

## 3. 剩余 6 条（交下一卡）

- **v9 同根 5 条**（790×2/827/830×2）：decomp 把 `IDirectInputDevice8*` 当值；需重新导出该函数或生成端把抽象类局部按指针处理，本卡未做。
- **IsColTriangle 1 条**（1700）：需 `transform_oop_calls` 对「静态/自由调用、首参为对象指针」的形态保留 5 实参（或 annotation 标 static），属 oop 改写面，本卡未动。

## 4. 复现

```bash
python3 pipeline/cli.py codegen all                      # ON
PAL3_DISABLE_485_DINPUT_INTPTR=1 python3 pipeline/cli.py codegen all  # OFF
python3 -m pytest -q tests/test_grpinput_argforms.py     # 4 passed
```
