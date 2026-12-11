# 字符串伪全局下沉：`asc_` 76 条迁入 literal_pool 的机制与现状（#671）

任务：#671 `tsk_01M9HB8AEX7RHRHR2DDRAK`。本卡按 lead seq5 改判为「机制证伪 + 证据」，**验收项「globals.cpp 定义数下降 ≥60」已实测证伪**，不在本卡强推。

## §1 人口与交集

- `asc_*` 76 条（`globals.json` 中 VA→name 全量，76/76 为串首）。
- `#659` 的 `string_as_scalar` 86 条（char 68 / unsigned int 13 / int 5）：与 76 条 `asc_` **零交集**（`asc_` 已在 #669 全部 `char[N]`）。本卡不处理这 86 条。

## §2 已做的迁移

- `data/annotations/literal_pool.json` 新增 **77 条** `{ida_name, type: char[N], _value_preview, _auto:false, source}`；`data/annotations/globals.json` 删除同 76 条（POOL-GLOBAL-MUTEX 互斥；check 已过 0 new）。
- 迁移前备份：`/tmp/globals_before_671.json`、`/tmp/litpool_before_671.json`。

## §3 实测结果（决定性）

1. **decomp 内联生效**：`asc_` 引用 133 → **26** 处（distinct 5；改前 81 名/133 处）。剩余 5 名（`asc_5BC720` 21、`asc_5D5394` 1、`asc_5DBA0C` 2、`asc_592DA8` 1、`asc_5BC6E0` 1）**都不在池内**——池内 76 个 VA 在 decomp 中零引用。
2. **导出层仍保留**：`asm/pal3/ida_structs.json._globals` 中 76/76 仍在，名 `byte_*`、类型 `char[N]`（抽：`byte_5C9190=char[5]`、`byte_5D8938=char[3]`、`byte_5D8B80=char[2]`）。
3. **globals.cpp 定义没有减少，只是改名**：`asc_*` 定义 83→7（迁走的 76 条被导出层以 `byte_*` 重新发射：`globals.cpp:705 char byte_5C9190[] = "    ";`、`:824 char byte_5D8938[] = "MP";`、`:885 char byte_5D8B80[] = "x";`）；生成器计数 `Globals: 3089 → 3093`（`/tmp/cg669a.log:301` → `/tmp/cg671.log:302`），**净 +4，不是下降**。
4. 编译门：`S2 cpp: 231/231 ok | own-fail 0`（`/tmp/cg671.log:335`）；`probe_census.json` `generated_at 2026-12-11T10:25:34`；`check` `/tmp/check671.log:90` → `0 new errors, 8 warnings — PASS`。

## §4 该在哪一层关门（判断）

- **推荐导出层**（`pipeline/ida/export_full.py`）：对 `literal_pool.json` 覆盖的地址，在 `_globals` 里直接标 `type=skip`（或剔除）。理由：①生成器唯一数据源是导出层，导出层干净则 `globals.h`/`globals.cpp`/plan 同时干净；②避免生成器再读第二个注解源，与 #666「同址别名/串名」教训一致；③`#317` 已有「literal_pool 声明类型优先于段判据」先例，同处扩展成本最低。
- 备选生成层（`emit_headers` 判 VA∈literal_pool 即跳过）：改动局部，但只修两个消费者，其他消费者仍见伪全局，长期易分叉。
- **安全前提已核**：池内 76 个 VA 在 decomp 零名字引用（§3 第 1 条），跳过定义不会 C2065；剩余 `asc_` 引用都不在池内。

## §5 复跑命令

```
python3 tools/run_apply_export_idalib.py
python3 pipeline/cli.py codegen all
python3 pipeline/cli.py check --no-write
grep -n 'S2 cpp' /tmp/cg671.log | tail -1
```

## §6 未做 / 交接 #673

- 导出层/生成层关门未做（#671 写域不含 `pipeline/ida/`、`pipeline/gen/`）；已由 **#673** 承接。
- `#659` 的 86 条 `string_as_scalar` 未迁（不在本卡人口；需关门先落地，否则重演 #659 的 C2664）。
- `_ns_udts.h` 的 18→27 L0 错误与本卡无关（同文件与 `/tmp/t663` 旧快照逐字节相同，`_BYTE` 缺 include 是生成器历史缺陷），留 #673 一并修。

