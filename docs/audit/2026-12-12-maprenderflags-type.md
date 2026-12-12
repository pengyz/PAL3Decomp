# `ScriptSystemData::m_bMapRenderFlags` 数组/标量修正（#697）

日期：2026-12-12
任务：`#697`（`tsk_01M9N93RJCDT28W5SHKHWW`）
写域：`data/annotations/structs/ScriptSystemData.json`、本文件

## 1. 症状

`pal3/src/Misc/UIBigMap.cpp` 在 `census 2026-12-12T21:45:14` 有 8 条 C2296：

```
L867/L870  g_ScriptSystemData.m_bMapRenderFlags & 1 / |= 1u
L875/L878  ... & 2 / |= 2u
L883/L886  ... & 4 / |= 4u
L940/L942  ... & 8 / |= 8u
```

`&`/`|` 的操作数是数组名（数组退化指针）⇒ C2296。

## 2. 二进制证据（A 级）

地址换算：`g_ScriptSystemData = 0x00d8b318`（`data/annotations/globals.json`），`+0x914` ⇒ **`0x00d8bc2c`**，与全局 `byte_D8BC2C` 同址。

`original/PAL3.exe.asm` 的访问形全是 **BYTE 标量**：

```
55221:  mov     al, byte_D8BC2C      ; 读 1 字节
55228:  mov     byte_D8BC2C, dl      ; 写 1 字节
55235:  mov     cl, byte_D8BC2C
55243:  mov     byte_D8BC2C, dl
55250:  mov     cl, byte_D8BC2C
55258:  mov     byte_D8BC2C, dl
55388:  mov     dl, byte_D8BC2C
55394:  mov     byte_D8BC2C, dl
575445: byte_D8BC2C     db ?          ; DATA XREF: sub_424570+48↑r
```

- 无 `mov ... [byte_D8BC2C+...]` / `[...+byte_D8BC2C]` 之类数组索引访问；
- 宽度固定 1 字节 ⇒ 标量 `unsigned char`，不是 `unsigned char[1]`。

decomp 侧（`asm/pal3/decomp/UIBigMap_RenderRolegbMatrixStack_int_00424570.json`）当前也是标量形：

```c
if ( (byte_D8BC2C & 1) == 0 ) { ... byte_D8BC2C |= 1u; ... }
```

旧标注依据的 `byte_D8BC2C[0]` 视图已被本次导出取代（#419 的历史记录）。

## 3. 修订

`data/annotations/structs/ScriptSystemData.json` 的 `known_members["0x914"]`：

- `type`: `unsigned char[1]` → **`unsigned char`**；
- `source`: 写入上述 asm 行号与「无 [0] 索引」的反证；
- `evidence_level`: `B` → **`A`**。

布局不变（1 字节），`binary_size` 与后续偏移不受影响。

## 4. 门禁读数（`2026-12-12T22:43:53`）

- `apply→export`：`tools/run_apply_export_idalib.py` 完成（`/tmp/cg697.log` 的 `[runner] apply done` / `export done`）。
- `codegen all` 内 probe：`S2 cpp: 231/231 ok | own-fail 0 | imported-only 0`；`probe_census.generated_at = 2026-12-12T22:43:53`。
- `pal3/src/Misc/UIBigMap.cpp` 错误数：**8 → 0**（census `s2.results` 该单元 0 条）。
- `codegen all` 进程 rc=1：仅回归门对 2026-12-03 旧基线的两条既有漂移（`s1:pal3/src/Misc/CPKTableU.h` 蒸发、`s1:pal3/src/_ns_udts.h 18→27`），与本卡无关。
- `check`（`/tmp/check697.log:114`）：`0 new errors, 8 warnings — PASS`。
- `[Holes]`：`ScriptSystemData` `size=4128 uncovered=1944 tail=0 interior=48/1944B`；基线 `struct_holes_baseline.json` 为 `uncovered=2044` ⇒ **未增加（−100B）**，内部洞 48 段不变。类型 `unsigned char[1]→unsigned char` 覆盖宽度同为 1 字节，布局/偏移不变。
