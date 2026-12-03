# #368 C 后校核：CCBStage 0xA8 回退、干净基线、union 生成缺陷

日期：2026-12-03
结论：`CCBStage+0xA8` 已确认是**纯 `tagStageTask[255]` 数组**（注解与 `ida_structs.json` 双处一致，`binary_size=672040` 不变）；按 lead seq2 的 stash→apply→export→codegen 全链跑出 **S2 `182/229 ok`**，与 #361 开工前基线一致；union 生成缺陷的历史现场（17:22 `_ns_udts.h:270 C2501 tagStageTask`）在当前生成器上未能复现，最小方案二选一见 §5，未改生成器。

## §1 注解 0xA8 = 纯数组

```bash
git diff data/annotations/structs/CCBStage.json
# +    "0xa8": {
# +      "name": "m_aTask",
# +      "type": "tagStageTask[255]",
# +      "source": "binary:stride_0xA48_base_0xA8 (0x4FC731 add eax,0xA48; 0x4FC758 lea edi,[ebx+edx*8])",
# +      "evidence_level": "B",
# +      "name_note": "GetRoleIndex 0x004fc700 loops 256 elements at stride 0xA48; base 0xA8; 纯 tagStageTask[255] 数组（#368 校核，0xA8 无 union）"
# +    }
```

`type` 是字符串 `tagStageTask[255]`，不是 `union`/`struct` 字典；同文件 `binary_size` 仍是 `672040`。

步长/基址证据（与 #355/#361 一致）：

```text
0x4FC725  lea eax,[ebx+0xaec]
0x4FC731  add eax,0xa48
0x4FC736  cmp ebp,0x100          ; 255+1 上限
0x4FC758  lea edi,[ebx+edx*8]
```

## §2 IDA 侧 0xA8 = 数组

```bash
/home/peng/.local/ida-mcp-venv/bin/python tools/run_apply_export_idalib.py
# [runner] apply done / [runner] export done
python3 - <<'PY'
import json
i=json.load(open('asm/pal3/ida_structs.json'))['CCBStage']
print(i['size'])
for m in i['data_members']:
    if m.get('offset')==0xa8: print(m['name'], m['type'])
PY
# 672040
# m_aTask tagStageTask[255]
```

⇒ 注解与 IDB 导出双处一致，无 union 残留。

## §3 干净全链读数

**跑之前 stash（只 stash `data/annotations` + `pipeline/gen`，不动 `asm/pal3`）**：

```text
before = 5   # git status --porcelain data/annotations pipeline/gen | wc -l
git stash push -u -m 'wip-368-others' -- data/annotations pipeline/gen
after  = 0
```

> 说明：stash 后、跑链过程中仍有其他成员写入工作树（`CCBStage.json` 一度被外部 checkout 回 HEAD）；我在最终读数前把 0xA8 数组重新落回并重跑 `check`。下面读数的代码生成阶段（19:26）与最终 `check`（19:30 后）均在“0xA8 数组”状态下取得；未把外部改动混入归因。

```bash
# 1) apply→export
/home/peng/.local/ida-mcp-venv/bin/python tools/run_apply_export_idalib.py   # RC=0
# 2) codegen（含 probe s2）
python3 pipeline/cli.py codegen all
# S2 cpp: 182/229 ok | own-fail 47 | imported-only 0  (17s)
# Generated 228 .cpp files (3465 functions)
# 磁盘 find pal3/src -name '*.cpp' | wc -l = 229（与 229 基线集合一致）
# 3) check
python3 pipeline/cli.py check
# 0 new errors + 19 frozen(advisory), 491 warnings — PASS
```

`data/status/probe_census.json`：`generated_at=2026-12-03T19:26:22`，`s2 total=229 / ok=182 / fail_own=47 / fail_imported_only=0`。

**结论**：`ok=182`，与 lead 给的 #361 开工前 `ok 182 / sum 408` 对齐；`ok<182` 的逐单元归因分支不触发（无需列“回退残留/他人在途”）。

## §4 union 生成缺陷：历史现场与现状

**历史现场（lead 17:22 实跑）**：

```text
include/pal3/gen/_ns_udts.h:270 C2501 'tagStageTask' : missing storage-class or type specifiers
include/pal3/gen/_ns_udts.h:276 C2501 'tagStageSubTask' : ...
```

当时 `CCBStage+0xA8` 是 `union { tagStageTask m_aTask[255]; struct {…} m_task0; }`，union 块被 hoist 到 `_ns_udts.h`，块内按值使用 `tagStageTask`/`tagStageSubTask`，但共享头未带这两个类型的完整定义 ⇒ 全 TU C2501。

**当前复现实验（/tmp 结果，未改生成器）**：

```bash
cp /tmp/ccb361_union.json data/annotations/structs/CCBStage.json   # 0xA8=union 输入
python3 -m pipeline.gen.codegen headers > /tmp/hdr_union.log 2>&1  # RC=1（另因 UIButton 既有警告）
cp include/pal3/gen/_ns_udts.h /tmp/ns_udts_union.h
grep -n 'tagStageTask' /tmp/ns_udts_union.h        # 0 命中（286 行）
grep -n 'tagStageTask\|m_aTask' pal3/src/Combat/CCBStage.h
# 13:#include "Misc/tagStageTask.h"
# 44:    tagStageTask m_aTask[255]; // +0xA8
# （union 输入被渲染为数组，_ns_udts.h 无 CCBStage union 块）
```

⇒ 当前生成器已不把该 union 原样 hoist 到 `_ns_udts.h`，C2501 **不可复现**；历史缺陷仍在构建链上真实发生过（17:22 全树 ok0），不能当作“从未存在”。

相关代码位置：

- `pipeline/gen/stages/emit_headers.py:41` `_byval_decl_types()`，正则 `_BYVAL_DECL_RE` 已数组感知（`Type name[N];`）；
- `:4743` `_byval_types = _byval_decl_types(_all_lines, _builtin)`——只扫描 `_all_lines`（已 hoist 的 ns 块），不是原始类体；
- `:4750-4780` 按 `_byval_needed` 生成 `#include "<sub>/<Type>.h"`；
- `:4801-4806` 写 `include/pal3/gen/_ns_udts.h` 与镜像。

## §5 最小方案（二选一，不改生成器）

**A（本卡已落地，推荐）**：0xA8 保持纯数组 `tagStageTask[255]`。union 首记录字段视图不再放进注解；若将来要按记录字段访问，另开卡给 `tagStageTask` 加具名字段，不在本类 0xA8 叠匿名 union。收益：无 hoist、无 `_ns_udts.h` 依赖、C2501 路径不可达；代价：首记录字段名暂不可用（保持 B 级证据）。

**B（若必须支持 union 输入）**：在 `emit_headers.py:3193`（`hoist_udt_block` 之后）对 `_ns_lines` 再做一次 `_byval_decl_types()`，把数组形 `Type name[N]` 也并入 `_byval_needed`，强制生成 `#include "<sub>/<Type>.h"`；并加单测：以 `CCBStage` union 为输入，断言 `_ns_udts.h` 含 `#include "Misc/tagStageTask.h"`，否则报 C2501。该方案需改生成器+单测，另开卡。

## §6 复跑命令

```bash
cd /home/peng/workspace/PAL3Decomp
python3 - <<'PY'
import json
d=json.load(open('data/annotations/structs/CCBStage.json'))
print(d['binary_size'], d['known_members']['0xa8']['type'])
i=json.load(open('asm/pal3/ida_structs.json'))['CCBStage']
print([m for m in i['data_members'] if m.get('offset')==0xa8])
PY
python3 pipeline/cli.py codegen all | grep -E 'S2 cpp|Generated .* cpp'
python3 pipeline/cli.py check | tail -20
```

## §7 缺口

- 运行期间工作树有外部写入；本次以“0xA8 数组状态”的 codegen+S2 与最终 check 为准，未把外部改动归因给本卡。
- B 方案未实现（本卡要求不改生成器）。
- `probe_census` 的 `sum(errors)` 未单独列出；本卡验收只要求 `ok/229` 与 check 尾行。
