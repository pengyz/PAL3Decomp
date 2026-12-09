# #603 include/pal3/gen 悬空 shim 清零

## 0. 结论

- 裁剪前：镜像目录 **900** 个 `.h`（693 现役 shim + 111 悬空 shim + 96 旧全副本，含 `globals.h`）。
- 裁剪后：**694**（693 shim + `_ns_udts.h`），悬空 include **0**；连续两次 `codegen headers` 后仍 0。
- `globals.h` 属**旧全副本**，无人引用：`grep -rn 'pal3/gen/globals.h' pal3/src include` = **0**；删除后 probe 无 C1083。
- `ok` 回到 **220**：`probe_census.s2` = `231 units / ok 220 / fail_own 11`，`generated_at 2026-12-09T10:48:46`；`_virtual_stubs.cpp` 保留（N33 判 `empty_stub` 的 10 个符号，空体桩，非假定义）。

## 1. 900 全量对账（扫描时点 2026-12-09 10:04）

| 类 | 数量 | 处置 |
|---|---:|---|
| 现役 shim（指向 pal3/src 现存头） | 693 | 保留 |
| 悬空 shim（目标头已不存在） | 111 | 删 |
| 旧全副本（非 shim：globals.h 等） | 96 | 删 |

- 悬空判据：`#include` 路径分别按「相对 shim 目录 / include/ / pal3/src/」解析，三者都不存在即悬空。卡面 108 是未做相对解析的口径；本卡统一按解析后计。
- 是否进编译：94 个旧全副本 + 111 悬空 shim 均 **0 个消费者**（`grep '#include "pal3/gen/' pal3/src include/gbengine` 只命中 `_ns_udts.h` 16 处）；其余 693 shim 只被 `-Iinclude` 的 include 链间接用。

## 2. 生成器改动

1. `pipeline/gen/stages/emit_headers.py`：类头生成后对 `include/pal3/gen/*.h` 做**按本轮 shim 集合裁剪**（`_shim_names` 外的旧文件，含旧全副本，直接删；`_ns_udts.h` 由后续 UDT 段重写）。打印 `[603] pruned dangling shims: N (kept M)`。
2. `pipeline/gen/stages/emit_cpp.py`：无桩时也写空 `_virtual_stubs.cpp`（保持单元数），并把 N33 `empty_stub && still_unresolved` 作为桩人口来源（修「link_census 滞后导致不再打桩」的自我锁定）。

## 3. 幂等与门禁

| 项 | 值 |
|---|---|
| 悬空 include | 0（两次 headers 后） |
| 镜像文件数 | 694（693 shim + `_ns_udts.h`） |
| 单元数 | 231（229 类/自由 + `_link_emit` + `_virtual_stubs`） |
| ok / fail_own | **220 / 11**（`probe_census` 10:48:46） |
| link | 220 objs / unresolved **762** / duplicates 0（`link-gate ✓ 无回归`，10:51:56） |
| check | `0 new errors + 17 frozen(advisory), 58 warnings — PASS` |
| globals.h 消费者 | 0 |

- `git status --porcelain include/pal3/gen` 为空（该目录未被 git 跟踪）。
- `pal3/src` 的 tree_sha 变化来自同一轮 codegen 重建 + `_virtual_stubs.cpp` 重新出现（见 §2.2）；`include/pal3/gen` 的变化只有裁剪。
