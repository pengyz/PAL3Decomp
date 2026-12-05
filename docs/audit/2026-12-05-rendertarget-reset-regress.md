# RenderTarget::Reset* 四函数 L1 回归：vptr 首写补齐（#471）

日期：2026-12-05 · 执行：承宇 · 卡：#471

## §0 结论

四函数 `ResetHorizontal/ResetVertical/ResetVertical2/ResetBase` 全部从 `partial（first_diff=9）` 变为 **`match_L1 100%`**。根因：`pipeline/gen/stages/collect.py::_apply_export_surface_facts` 的 vptr 首写注入只认 `x = this;` 别名行，而这四个函数的 decomp 体是 `ScreenEffect::ScreenEffect((ScreenEffect *)this); …`（无别名行）；补「用签名类名强转 this」的回退后，生成 `*(unsigned int *)((RenderTarget *)this) = 0x56F5xxUL;` 恰为真值 `c7 06 xx f5 56 00`。

## §1 前后对比（per-function）

| 函数 | VA | 改前 | 改后（`data/status/s4_baseline.json` rows） |
|---|---|---|---|
| RenderTarget::ResetHorizontal | 0x4be8d0 | partial，first_diff=9 | `match_L1`，`match_pct=100.0`，size32 |
| RenderTarget::ResetVertical | 0x4bea60 | partial，first_diff=9 | `match_L1`，100.0，size29 |
| RenderTarget::ResetVertical2 | 0x4bebb0 | partial，first_diff=9 | `match_L1`，100.0，size29 |
| RenderTarget::ResetBase | 0x4bed00 | partial，first_diff=9 | `match_L1`，100.0，size25 |

真值字节（`original/PAL3.exe`）：`56 8b f1 e8 … c7 06 10 f5 56 00 … 8b c6 5e c3`（Horizontal；其余三个 imm 分别是 0x56F564/0x56F52C/0x56F548）。

## §2 实现（单点，写域内）

`collect.py::_apply_export_surface_facts`：vptr 注入的「别名」解析增加回退——当无 `x = this;` 且函数名为 `Cls::Reset*` 时，用 `((Cls *)this)`（Cls 取 `d['name']` 的 `::` 前段）作为写入对象；插入位置仍在基类 ctor 调用之后。其它函数条件不变（避免全局注入）。

- 未改 `asm/pal3/decomp/*.json`（`git status` 该目录为空）；
- 未手工补事实：vtable 地址来自 `asm/pal3/vtables.json` + decomp `data_refs`（#448 导出面）。

## §3 读数

- `[L1 ratchet] previous 314 -> current 316`；`semantic 24 -> 23`（L1+sem 338→339）；`population matched 1950/2108` 不变；`coverage carrier.paired=144` 不变。
- `[metric] L1 字节 13007 / 重定位覆盖 3080 (23.7%) / 隐藏差异 2132 (16.4%)`。
- `probe s2`：`generated_at=2026-12-05T20:59:43`，229 units、ok **193**、own-fail 36、错误 **167**。
- `check_annotations.py`：`0 new errors + 17 frozen(advisory), 108 warnings — PASS`。
- `codegen all` 退出 1 的归因：`s1:pal3/src/_ns_udts.h 18→27` 在本次改动前的 `codegen` 日志（`/tmp/cg465b.log`）已存在（#466 在途布局刷新），非本卡引入；本卡只影响 `RenderTarget.cpp`。

## §4 单测

`tests/test_collect_vptr_reset.py` 3 passed：
1. ResetHorizontal 注入 `0x56F510UL`；
2. ResetBase 注入 `0x56F564UL`；
3. ResetVertical 只注入一次（幂等）。

## §5 复现

```
python3 -m pytest -q tests/test_collect_vptr_reset.py
python3 pipeline/cli.py codegen all   # 或对单单元
python3 pipeline/cli.py match
python3 - <<'PY'
import json
d=json.load(open('data/status/s4_baseline.json'))
for r in d['rows']:
    if 'Reset' in r['name'] and 'RenderTarget' in r['name']:
        print(r['name'], r['status'], r['match_pct'], r['size'])
PY
```
