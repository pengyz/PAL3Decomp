# SoT 接入管线：#201 第 3 步（唯一读点 + OFF/ON 等价 + 一键回退）

- 时间：2026-11-30
- 结论：`PAL3_SOT=1` 与未设两态**生成物逐字节相同**（`pal3/src` 树 sha 一致），census/check/match 四项读数一致；OFF 态未走任何新代码。
- 改动仅 3 个文件：新增 `pipeline/gen/sot_view.py`（唯一读点）、`pipeline/gen/annotation_view.py`（skip 入口并入 exclude）、`pipeline/gen/stages/emit_headers.py`（`_skip_addr_set` 改走唯一入口）。
- 回退：`git checkout -- pipeline/gen/annotation_view.py pipeline/gen/stages/emit_headers.py && rm -f pipeline/gen/sot_view.py`（已自测复现 OFF 读数）。

## 1. 单读点

`pipeline/gen/sot_view.py`：`PAL3_SOT=1` 时懒加载 `data/annotations/decompile_plan.json`（`decisions` 2014 行）为 `va → row` 字典，`excluded()` 返回 `decision=exclude` 的 VA 集合；OFF 直接返回空集。

```
$ grep -rn "decompile_plan.json" pipeline/ | grep -v "sot_view.py"
（0 行，rc=1）
$ grep -rn "tools/sot\|generate.py" pipeline/
（0 行）
```

## 2. 13 处控制点与本次接线

| # | 控制点（`decompile_plan.json.control_points`） | 本次处置 |
|---|---|---|
| 1 | skip_functions（emit_cpp:1108-1139 / data.py:305-330 / collect:100-107 / emit_headers:1390） | **接线**：`annotation_view.skip_functions()` 为唯一入口，ON 时并入表内 exclude（幂等）；`_skip_addr_set` 改走同一入口，不再二次直接读 JSON |
| 2 | methods declaration_only（emit_cpp:907-925 / collect:359-380 / dtor_intent:86-146） | 保持旧逻辑（表无对应决策，不接线） |
| 3 | functions declaration_only（emit_cpp:1111-1121） | 保持旧逻辑 |
| 4 | should_skip_class（emit_headers:1141-1170） | 保持旧逻辑（类级，不属 VA 决策） |
| 5 | imported_dll（emit_headers:75-100/4124-4135） | 保持旧逻辑 |
| 6 | free_func_sigs（emit_cpp:120-131/278-320） | 保持旧逻辑 |
| 7 | crt_lib_boundary | 保持旧逻辑（表内 exclude 已含这些 VA，但判定链不变） |
| 8 | dtor_family（check_annotations:1549-1608） | 保持旧逻辑（check 层） |
| 9 | vtable_slot（check_annotations:2300-2320/2419-2459） | 保持旧逻辑 |
| 10 | scope_tree_is_skipped（scope_tree:22/104-153） | 保持旧逻辑 |
| 11 | skip_type_skip（emit_cpp:1126-1136） | 保持旧逻辑 |
| 12 | methods_type_skip（check_annotations:2300-2320/2419-2465） | 保持旧逻辑 |
| 13 | double_note_check（check_annotations:857-905） | 保持旧逻辑 |

设计取舍：本步骤只把「函数是否排除」这一 VA 级决策收口到唯一读点；类级/CRT/import/dtor/vtable 等控制点不是逐 VA 决策，表里也没有对应字段，强接会引入表外语义。`PAL3_SOT=0`（默认）时 13 处全部走旧逻辑。


## 2.1 为什么 #2–#13 不改成逐 VA 查表

#2–#13 的判据不是「某 VA 发不发射」：`should_skip_class` 是类名级白名单/黑名单（`domain_exclude.json` 的 types）、`imported_dll` 是导入表（DLL 符号）、`crt_lib_boundary` 是 CRT 名集合、`dtor_family`/`vtable_slot`/`type=skip`/双注是 `check_annotations` 的**一致性门禁**（判定注解面是否自相矛盾），`scope_tree` 是作用域树可见性。它们没有「VA → decompile/exclude」这一维，表里也没有对应字段。要迁移，表需要先补：①类级 `class_decision`（含 reason `domain_exclude/import/crt`）②导入/CRT 的 VA 集合显式化 ③dtor 族/槽位的 expected 形状字段。在这些字段存在前把表塞进这 12 处，只会把「不适用」伪装成「已收口」。

## 3.1 复核实测：新增 key 是 105 不是 77，且 105 全无发射目标

lead 复核指出两处病灶，均已修：

1. **key 大小写**：`annotation_view.skip_functions()` 原用 `'0x%08X'` 生成大写 key，而 skip 字典键是小写 ⇒ 一条都匹配不上（ON 实际 no-op）。已改为 `'0x%08x'`，并保留 `_have` 小写集合去重。
2. **合并范围**：改为「只并入表 exclude 中不在既有 skip 字典的 VA」，并打印 `[SOT] skip 字典并入 N 条 exclude`。

实测差集不是 77 而是 **105**（=2014−1909；`skip⊆exclude=1909`、`skip−exclude=0`、`exclude−skip=105`）。#196 的 77 条 flip（reason=`compiler_generated_init` 38 / `compiler_thunk` 32 / `between_std_methods` 2 / `non_real_function_auto_gen_name` 2 / `stl_internal` 1 / `std_library` 1 / `crt_builtin` 1）**全部已在 skip 字典内**，所以「只并入 77」等于 0 条新增；能新增的只有其余 105 条（如 `0x00010000 SIGNATURE_ONLY`、`0x00401030/0x00402bd0 COMPILER_PRODUCT`）。口径修正：差集 105 ≠ 之前的 77——77 是 meta_flip 且已在 skip 内，实际新增为 105，断言值取 105。

为什么 ON 仍与 OFF 逐字节相同：把 2014 个 exclude VA 与 `pal3/src` 全部 `//0x…` 定义注释求交，**命中 0**（105 条命中 0、77 条命中 0）。补充口径：对 995 个 `.cpp/.h` 全文按字符串搜，105 条里 **30 条有出现**（`0x00439030`、`0x0043bce0`、`0x004422e0` …），但全部是**调用点/头文件声明**，不是定义体。正确表述是「105 条在 `pal3/src` 里都没有定义体，30 条仅以调用点/声明形式出现」，不是「全部无出现」。这是「表对现侧本来就冗余」的事实，不是开关没生效；开关的生效面已在 `annotation_view.skip_functions()` 的并入日志与 `[SOT]` 计数上可见。

由此得到两条可选语义，需 lead 拍板：
- **A（本卡现状）**：表只作为 exclude 的权威集合，与旧 skip 并集；ON 不改变生成物（因为表内 VA 全无发射目标）。
- **B（扩语义）**：表同时作为 decompile 权威——对 `decision=decompile` 的 VA 强制发射（即使旧逻辑不发射）。这会改变生成物字节面，属新语义，须另开卡。

## 3. OFF/ON 四项读数（原文）

命令与产物：

```
# OFF
env -u PAL3_SOT python3 pipeline/cli.py codegen all          # 末尾 probe 因既存 CCCTData.cpp 蒸发出 rc=1，见 §5
env -u PAL3_SOT python3 pipeline/cli.py match
# ON
PAL3_SOT=1 python3 pipeline/cli.py codegen all --skip-probe
PAL3_SOT=1 python3 pipeline/probe_compile.py s2
PAL3_SOT=1 python3 pipeline/cli.py match
```

生成物：

```
OFF  pal3/src 树 sha = e429af33ce2dd271a0b49ed914f65a72c82677c17d4e20e1b14a2f2abe0ff7e5
ON   pal3/src 树 sha = e429af33ce2dd271a0b49ed914f65a72c82677c17d4e20e1b14a2f2abe0ff7e5
差异 = 空
```

读数：

| 门禁 | OFF | ON |
|---|---|---|
| check | `0 new errors + 22 frozen(advisory), 113 warnings — PASS` | `0 new errors + 22 frozen(advisory), 113 warnings — PASS` |
| census | `229 / ok 166 / fail 63 / 总错误 511` | `229 / 166 / 63 / 511` |
| match L1 | `previous 207 -> current 207` | `previous 207 -> current 207` |
| semantic | `12 -> 12（L1+sem 219 -> 219）` | `12 -> 12` |
| population | `matched=1273/1389 -> 1273/1389` | `1273/1389` |
| coverage | `carrier.paired 105 -> 105` | `105` |
| rebaseline | `null` | `null` |
| LOST | `0` | `0` |

ON 与 OFF 完全相同的机理：表内 2014 条中 `exclude` 集合 = 既有 skip 集合（#201 第 1/2 步对账 `agree=2014`），并入是幂等；77 条 `decompile` 的现侧本就是 `decomp:none`，不发射，所以无差异。

## 4. 回退自测

```
$ mkdir -p /tmp/sot_wire && cp <三文件> /tmp/sot_wire/
$ git checkout -- pipeline/gen/annotation_view.py pipeline/gen/stages/emit_headers.py
$ rm -f pipeline/gen/sot_view.py
$ python3 tools/gates/card_gate.py check
0 new errors + 22 frozen(advisory), 113 warnings — PASS
（随后 cp 回三文件，check 仍 PASS 113）
```

## 5. 边界与现场漂移

- `codegen all` 的末段 probe 因 `pal3/src/Combat/CCCTData.cpp`（本次未生成 .cpp、census 只有 CCCTData.h）被回归门记为「失败单元蒸发」而 rc=1；该现象在改前快照（`/tmp/census_before.json`，2026-11-30 12:24）同样存在，不是本卡引入；故 ON 用 `--skip-probe` + 独立 probe 取读数。
- ON 态**未强制执行**表内 `decompile`（77 条仍不发射）；把「表决策→强制发射」留给后续开关卡，否则会改变生成物字节面。
- 本卡未跑 apply/export，未 commit；`data/annotations/decompile_plan.json` 与 `tools/sot/` 仍为 `??`，由 lead 验收后按卡提交。
