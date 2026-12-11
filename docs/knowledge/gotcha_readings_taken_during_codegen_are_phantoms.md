---
type: gotcha
date: 2026-12-11
status: active
tags: [codegen, probe, reading, window-discipline, phantom-regression]
---

# 在 codegen 进行中取 probe 读数 = 幽灵回归

## 现象（2026-12-11 实证）

12:0x，两名成员几乎同时观察到同一条「真新增错误」：

```
s1:pal3/src/_ns_udts.h
  错误数: 18 -> 27  真新增 9 {'C2501': 6, 'C2146': 3}
  新增 L0: C2501 - '_BYTE' : missing storage-class or type specifiers
  新增 L0: C2146 - syntax error : missing ';' before identifier 'raw'
```

`_ns_udts.h` 里对应的是三条 SaleUI union 视图（`_BYTE raw[176|40|104]`），
看起来像是「`unsigned char` 被写成了未定义的 `_BYTE`」。

## 核验（三步，全部在树空闲时）

1. 手工按 s1 方式单编该头 → **0 error**
   `tools/wine_cl.sh /nologo /c /I pal3/src /I include /I tools/vc6/Include /I tools/compilers/msvc6.0/Include ...`
2. `PROBE_ONLY=_ns_udts.h python3 pipeline/probe_compile.py s1` → `1/1 ok`
3. 全量 s1：`s1 765 / ok 744 / fail 21`，`_ns_udts.h` 的 `errors` 为空

⇒ 那条 18→27 **不存在**。它是 codegen 中途取到的：`cmd_clean()` 已清树、
`emit_*` 正在逐个写文件，`s1` 编译到的是半成品/上一版混合状态。

## 代价

两组人各自去追同一条假回归，合计 >1.5 小时；它还被写进了两张卡的 thread。

## 纪律（读任何编译/匹配读数前的三件套）

```bash
pgrep -af "python3 pipeline/cli.py (codegen|probe|match)"   # 必须为空
find pal3/src -name '*.cpp' | wc -l                          # 必须=231
python3 -c "import json;print(json.load(open('data/status/probe_census.json'))['generated_at'])"
# 必须晚于你自己 codegen 的启动时间
```

另：`PROBE_ONLY=<unit>` 会**覆盖** `data/status/probe_census.json` 的对应层
（s1 只含 1 单元）。用完后必须立刻全量重跑该层恢复，否则 `compile_regression`
读到的是残缺台帐。（2026-12-11 本会话已发生一次，已恢复。）

## 附：`asm/pal3/decomp` 计数先排除 purge 归档目录（2026-12-11 实证）

`find asm/pal3/decomp -name '*.json' | wc -l` 会把 `_stale_purged_20261121/`
里的历史归档一起算进去（实测 134 个）。我当时读到 3,717，据此在 #676 thread
里报「人口 +135、跨轮 L1 不可比」，是错的；真实函数人口仍是 **3,582**。

正确命令（排除归档子目录）：

```bash
find asm/pal3/decomp -maxdepth 1 -name '*.json' | wc -l
```

教训与正文同源：**任何「人口/基数」读数都要在命令里写清排除项**，否则会把
历史归档当成新导出，进而误判「换总体」。
