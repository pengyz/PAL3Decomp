# #617 GRPinput 单类攻坚：5 错 → 0（ok）

## 0. 结论

`pal3/src/GameBase/GRPinput.cpp` **ok（0 错）**；全树 `230 units / ok 221 / fail_own 9 / sum 37`（开工 220/10/42），`check 0 new + 17 frozen, 58w PASS`。根因一个：Hex-Rays 把 COM 接口按值当局部。

## 1. 逐条（开工 5）

全部在 `GRPinput::PollInputState`：

- 783/823 `IDirectInputDevice8 v9;` 按值声明抽象 COM 类（C2259 ×2）；
- 820 `v9 == 0xFF`（C2678）；
- 823 `*v8 = (IDirectInputDevice8)(*(_BYTE *)&v9 - 1);`（C2440 int→结构值）。

## 2. 修复（生成端规则，带 env）

`pipeline/gen/stages/stage5_fixup.py::_fix_617_com_value_locals`（env `PAL3_DISABLE_617_COMVAL=1` 关闭）：

1. 局部声明 `IDirectInputDevice8 v9;` → `unsigned char v9;`；
2. `v9 = <ptr>[...];` → `v9 = *(unsigned char *)&<ptr>[...];`（位面取字节）；
3. `*(_BYTE *)&v9` → `v9`；
4. `*p = (IDirectInputDevice8)(e);` → `*(unsigned char *)p = e;`。

单测 `tests/test_617_com_value.py` 2 passed（改写形 + env 关）。

## 3. 两态

| 项 | 开工 | 终态 |
|---|---|---|
| GRPinput | fail 5 | **ok 0** |
| 全树 ok/fail_own | 220 / 10 | **221 / 9** |
| sum_errors | 42 | **37** |
| check | 0 new + 17 frozen | 0 new + 17 frozen, 58w PASS |

link：`unresolved 858`（#615 退役后的真实值，按豁免不 rebaseline）、`duplicates 0`。

## 4. 复现

```
python3 pipeline/cli.py codegen all --skip-probe
python3 - <<'PY'
import sys; sys.path.insert(0,'pipeline'); import probe_compile as pc
print(pc.probe_unit('pal3/src/GameBase/GRPinput.cpp',None,'x')['status'])
PY
python3 pipeline/cli.py probe all && python3 pipeline/cli.py check
```
