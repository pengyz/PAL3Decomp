# partial→L1 落地：早返回形态生成器修复（#511）

2026-12-07 · 承宇 · 只读验证 + 生成器一条规则 · 未改 annotations/导出产物

## 1 partial（非 L1）Top10 与差异族

数据源：`data/status/s4_baseline.json`（partial 1446 条）× `data/status/asm_truth/`（仅 17 单元有真值）。
17 单元内 228 条 partial，按 `match_pct` 降序取前 10：

| # | 函数 | VA | size | match% | 差异族（asm_diff） |
|---|------|----|------|--------|--------------------|
| 1 | CCBLineupWindow::RefreshFacePos | 0x0051d6d0 | 5 | 100.0 | 已 exact（s4 行陈旧） |
| 2 | CCBUIPanel::HideAll | 0x00449990 | 5 | 100.0 | 已 exact（s4 行陈旧） |
| 3 | SaleUI::InitColumnWidths | 0x004ab5e0 | 208 | 96.6 | 栈帧/常量折叠混族 |
| 4 | CEffgbParticle::Init | 0x004c8830 | 80 | 95.0 | 常数折叠 + 建对象形态 |
| 5 | RenderTarget::OnDeviceLost | 0x004bdc10 | 40 | 95.0 | 分支序/返回块 |
| 6 | RenderTarget::SetColor | 0x004b4850 | 90 | 94.4 | SEH/展开序 |
| 7 | UIWnd::SetRect | 0x00445fa0 | 52 | 86.5 | 注解签名/成员偏移 |
| 8 | UIFrameWnd::Update | 0x0043bbc0 | 161 | 86.3 | 局部布局/展开序 |
| 9 | UISceneMap::GetSceneInfo | 0x00523e60 | 12 | 75.0 | `sizeof(gbTexture)` 84 vs 128（SDK 头尺寸差） |
| 10 | CCBLineupWindow::SetFaceLineup | 0x0051d610 | 129 | 73.6 | 参数/局部布局 |

另有 **`UIListBox::GetItemData`（0x0043f650，20B，partial 45%）**：唯一差异是 `if (x>0) return A; else return 0;` 被编译成 `jle + A/ret + 0/ret`，而真值是 `jg + xor/ret + A/ret`——即早返回块序。

## 2 候选族离线验证（partial→L1 是否成立）

基准：原程序字节 `8b81b001000085c07f0333c0c38b81f8010000c3`（0x0043f650，20B）。

| 变体 | 生成形态 | 结果 |
|------|----------|------|
| A 原样 `if (x>0) return A; else return 0;` | `mov/test/jle A/ret/xor/ret` | 与真值不同（branch layout） |
| B `if (x>0) return A; return 0;` | 同上 | 仍不同（MSVC 同形） |
| C `if (x<=0) return 0; return A;` | `mov/test/jg xor/ret A/ret` | **逐字节相同**（20/20） |

⇒ 原程序写法是 C（早返回），Hex-Rays/生成端输出 A（if/else）。族 = 「`>0` 早返回被判成 if/else」的**分支块序**差异，生成器可修。

## 3 落地

- 文件：`pipeline/gen/stages/stage5_fixup.py::_fix_early_return_inversion`（`run()` 末尾，env `PAL3_DISABLE_511_EARLYRET=1` 关闭，默认开）。
- 规则窄化：仅当 `if ( COND )` 的两条分支都是 `return 语句;`、else 恰为 `return 0;`、COND 以 `>0` 结尾时，改写成 `if ( 取反 ) return 0; return A;`；只处理两行无嵌套形态。
- 取反只在顶层比较符处做，跳过 `->`/`::`/`<<`/`>>`（首版未跳 `->` 曾把 `this->m_x` 改成 `this- <= m_x`，已修并加回归）。
- 单测：`tests/test_early_return_inversion.py` 4 passed（`>0` 取反、复杂式不动、`return0` 以外不动、非比较不动）。

## 4 全量两态（同树、同窗口）

| 态 | 命令 | probe s2 | L1 | check |
|----|------|----------|----|-------|
| OFF | `PAL3_DISABLE_511_EARLYRET=1 codegen all` + `match` | `197/229 ok, own-fail 32`（sum 106，与开卡前 10:0x 快照一致） | **327** | PASS |
| ON | `codegen all` + `match` | `197/229 ok, own-fail 32`, sum 106 | **328** | PASS |

- `match` 尾部：`matched 1995/2157 | L1 328 | partial 1475`；ratchet `previous 327 -> current 328`，population 未变（1995/2157）。
- `GetItemData` 行：`status: match_L1, match_pct 100.0`。
- `check` 尾行：`0 new errors + 17 frozen(advisory), 46 warnings — PASS`。
- 诚实留白：宽口径版（对任意 `if/else` 两 return 做取反）曾实测 L1 327→323（净 −4），已废弃，只保留本窄口径。

## 5 复现

```bash
# OFF
PAL3_DISABLE_511_EARLYRET=1 python3 pipeline/cli.py codegen all
PAL3_DISABLE_511_EARLYRET=1 python3 pipeline/cli.py match
# ON
python3 pipeline/cli.py codegen all
python3 pipeline/cli.py match
# 单点离线验证（真实头）
wine tools/compilers/msvc6.0/Bin/CL.EXE /nologo /c /O2 /Ob2 /Oi /Ot /Oy /GF /Gy /GX /GR /MT /Gd \
  /Itools/compilers/msvc6.0/Include /Itools/vc6/Include /Iinclude /Ipal3/src \
  /Fo/tmp/UIListBox.obj pal3/src/UI/UIListBox.cpp
objdump -d /tmp/UIListBox.obj | sed -n '/GetItemData/,/ret/p'
```

## 6 边界

- 未改 `data/annotations/structs/`、未改导出产物；只改 `stage5_fixup.py` 与新单测。
- 本族只覆盖「`>0` + `return 0`」的早返回；其余 partial 族（常量折叠、SEH、SDK 尺寸）未动，留后续卡。
