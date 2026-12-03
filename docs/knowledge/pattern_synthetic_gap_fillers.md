---
type: pattern
title: 生成头里的 `_gap_XXX` 多为 codegen 合成填充，不是注解成员
date: 2026-12-03
status: verified
related: [2026-12-03-hole-b-batch2.md, 2026-12-03-hole-b-batch3.md]
---

## 事实

- `data/annotations/structs/*.json` 里带 `_gap_` 成员的类：**48 个**（`grep -l "_gap_" data/annotations/structs/*.json | wc -l`）。
- 生成头 `pal3/src/**/*.h` 里出现 `_gap_` 的文件：**260 个**（`grep -rl "_gap_" pal3/src --include=*.h | wc -l`）。
- 差额来源：`pipeline/gen/stages/emit_headers.py:3019`
  `lines.append("    char _gap_%03X[%d]; // +0x%X" % (start_off, _gap, start_off))`
  —— 对每个类「已覆盖区间之外」的字节现场合成填充成员。

## 推论（写报告时按这个口径）

1. 200+ 个头里的大部分 `_gap_XXX[N]` **在注解里不存在**，是布局补齐的产物；不要拿生成头去反推注解成员。
2. `[Holes].uncovered_bytes`（`pipeline/gen/struct_holes.py` + `tools/census_struct_holes.py::scan_annotation_holes`）
   数值上等于「该类合成填充字节数」，度量的是**对该类对象内存的不理解量**，不是「漏填成员数」。
3. 100% uncovered 的类（如 `tagCpkAudioOvl` 916,844/917,504、`ParticleEffect` 362,836/362,860）
   通常是原始缓冲/竞技场容器，Top20 里要单独标 `blob`/`arena`，不要当作缺陷追。
4. `_gap_` 的**注解侧**成员（那 48 个类）带 `source` 字段（如 `vtable_gap_fill_v1`），
   与合成填充同形不同源；判断来源看 `structs/*.json` 有没有这个键，不看生成头。

## 验证命令

```bash
grep -l "_gap_" data/annotations/structs/*.json | wc -l     # 48
grep -rl "_gap_" pal3/src --include=*.h | wc -l             # 260
sed -n '3014,3022p' pipeline/gen/stages/emit_headers.py     # 合成逻辑
python3 -c "import sys;sys.path.insert(0,'tools');import census_struct_holes as c;r=c.scan_annotation_holes();print(r['summary'])"
```
