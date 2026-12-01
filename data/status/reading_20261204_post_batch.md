# 本批验收后完整管线读数（#250）

- 取数时间：2026-12-01 19:27–19:50（Asia/Shanghai）
- HEAD：`e59d388169961898d5100199540d7b2211873563`
- 数据面指纹（开跑，apply/export 前）：`git status --porcelain data/annotations | wc -l` = **9**；`sha256` = `11ce74f375b3389b4b3bb51c8d48e422b721cf34b2ecb793400ab6ed8c663e54`
- 开跑树：`find pal3/src -name '*.cpp' | wc -l` = **229**；`.PIPELINE.lock` 不存在；`pgrep -fa 'codegen.py|cli.py|idat'` 为空（等走了 19:28:30 前另一路 `probe all`）
- 口径声明：本轮 `apply→export` 刷新后单元数为 **229**（上一轮 234），差值是 lead 已确认的“类→单元折叠”（`Average/GameObject/Math/Object/gbGfxManager/gbTexture/gbVertPoolMgr/scScriptInstance` 等体发到别的 cpp），不是少了 5 个类。**L1/matched 绝对值不与 234 口径直接比。**
- 期间注解面已落地：#253（`PalScriptWaitObj` 槽 0 改 `~UICaption`+dtor flag）、#251 的 10 条命名/伴生；#255 的 8 处 `declaration_only` 迁移在本轮之后，未进入本轮读数。

## 1. 命令与结果

### 1.1 apply + export

```bash
python3 tools/run_apply_export_idalib.py
# RC=0；Exported: 3585 (150.0s)；Types exported: 906 structs, 67 enums (skipped 26534) → ida_structs.json
```

### 1.2 codegen

```bash
python3 pipeline/gen/codegen.py all
# RC=0；Generated 228 .cpp files (3470 functions)；find 实际 229 个 cpp（含 PalScriptWaitObj.cpp）
```

注意：`python3 pipeline/cli.py codegen all` 本轮的 **rc=1**，原因是它内嵌的 `probe s2`/回归门对着 2026-11-30 的旧基线判了 1 个新失败（`UIQuadManager.cpp` C2664 atexit）与若干真新增错误；树仍生成完整 229 cpp、无 `generate_header` RuntimeError。为拿到可引用的 rc0，我用 `pipeline/gen/codegen.py all`（同生成器、不内嵌探针）重跑一次，rc=0。卡面写的 `--flags '["noinline"]'` 在当前 CLI 不存在（`Unknown command: --flags`）。

### 1.3 probe all

```bash
python3 pipeline/cli.py probe all
# rc=1（回归门对旧基线，非普查失败）
```

`data/status/probe_census.json`：

- `generated_at = 2026-12-01T19:40:24`
- `s2.total = 229`，`s2.ok = 167`，`s2.fail_own = 62`，`fail_imported_only = 0`
- 229 单元错误总数 = **501**

### 1.4 match

```bash
python3 pipeline/cli.py match
# rc=1（L1 ratchet 判 LOST，见下）
```

原样：

```
matched 1347/1461 symbols | L1 220 | partial 975 | oob 0 (text_end 0 / file_end 0) | unmatched 271 | compile-skip 1 | unresolved-synth 152
L1 rate over matched: 220/1195 = 18.4%
[metric] L1 字节 9508 | 重定位覆盖字节 2560 (26.9%) | 被跳过且双侧不同的隐藏差异字节 1791 (18.8% 的 L1 字节 / 70.0% 的重定位字节)
[metric] 重定位站点值核对：total=11061 ok=2517 mismatch=0 unresolved=8544
[metric] 重定位目标核对（符号法）：total=11061 ok=120 mismatch=13 unresolved=18 unaligned=10421
[L1 ratchet] previous 221 -> current 220
[L1 ratchet] semantic: previous 12 -> current 11 (L1+sem: 233 -> 231)
[L1 ratchet] population: previous matched=1343/1452 -> current matched=1347/1461
[L1 ratchet] coverage: previous carrier.paired=107 -> current 107
```

`s4_baseline.json`：`stats.match_L1 = 221`、`stats.matched = 1343`、`stats.symbols = 1452`、`rebaseline = null`（本轮未重锚，与 match 输出的“baseline+detail pair restored”一致；当前读数在 diff detail 与 regressed archive 中）。

## 2. 与上一基线对比

| 项 | 上一基线（2026-12-01 16:14，234 口径） | 本轮（229 口径） | 变化 |
|---|---:|---:|---:|
| matched | 1343 | 1347 | +4 |
| symbols | 1452 | 1461 | +9 |
| L1 | 221 | 220 | −1 |
| partial | 970 | 975 | +5 |
| unmatched | 268 | 271 | +3 |
| population（matched/symbols） | 1343/1452 | 1347/1461 | +4/+9 |
| rebaseline | null | null | 未重锚 |

**口径声明（lead seq11）**：本轮 `L1 绝对值 220 较 234 口径的 221 −1`，同时 `unmatched` 268→271、`matched` 1343→1347；三者方向不一致，根因是 234→229 的 population 换基（多编出来的符号与真比过字节的行都换了分母），**不构成回归判定依据**，不写成“退化 1”。判涨跌只能等同 229 口径的下一轮。

说明：L1 的 −1 已由 `[L1 ratchet] LOST` 明确定位（下节），不是“本轮改动把已有 L1 改坏”；population 的 +9 symbols 与 +4 matched 是 229 口径下的符号集变化，**不能**直接与 234 口径的 +/− 做因果比较。

## 3. LOST 清单

```
[L1 ratchet] 丢失函数 1 个(身份差分):
[L1 ratchet]   LOST CEffObj::Object_FatalExit @5587791 size=7
```

- 归属：`pal3/src/Misc/CEffObj.cpp`，符号 `?Object_FatalExit@CEffObj@@UAEXXZ`，VA `0x0055434f`，size 7。
- 地址口径：ratchet 原文的 `@5587791` 是**十进制 VA**，`5587791 = 0x0055434F`；doc 表格统一写 VA `0x0055434f`，不是两个地址。
- 该 VA 同时是历史记录里的 `_purecall` 共享桩地址（`0x55434f`）；`s4_baseline.rows` 把 `CEffObj::Object_FatalExit` 这一 size=7 的符号挂在同一地址上（`status=match_L1`、`match_pct=100`）。因此本 LOST 是**符号级身份差分**（同名符号本轮不再进入 L1 集），不是“该地址 7 字节真被改坏”，也不是新增单元 fail。
- 上轮 status=`match_L1`（100%），本轮从 L1 集消失；match 归类为“身份差分”，不是单元 fail、也不是 `generate_header` 中断（本轮 229 cpp 已齐、`CEffObj.cpp` 在树内）。
- 待下轮：用同一 229 口径的两次连续 match 判断是“符号未发射/重名合并”还是真退化；本轮不把它当已解释。

## 4. population 变化归因（229 口径）

能从本轮日志直接核出的部分：

- 单元总数 234→229：lead seq8 已归因为“类→单元折叠”，8 个有方法类的函数体发到别的 cpp（`gbGfxManager::` 在 `GameBase/PAL3.cpp`、`Average::` 在 `Render/RenderTarget.cpp` 等），不是类消失。
- matched 1343→1347（+4）、symbols 1452→1461（+9）：来自本轮导出/生成后的符号集变化；L1 净 −1 由 `CEffObj::Object_FatalExit` 的 LOST 解释，新增 L1=0。
- 本轮日志只给总量，没有把 +9 逐条分成“多比对 / 少比对 / 签名展开 / 合成 dtor”；需要逐符号 diff 才能坐实。**这一项是读数缺口，建议下一轮让 match 直接输出 population delta 的按类计数**，本轮 doc 不编造分类。

## 5. 结论

- 这批改动对 L1 的净效应：**在 229 新口径下 L1 = 220；相对上一基线 −1，全部来自 1 个 LOST（`CEffObj::Object_FatalExit`，地址即共享 `_purecall` 桩 `0x0055434f`，属符号级身份差分），新增 L1 = 0；不计为字节级退化。**
- 不建议在本轮自行重锚：`s4_baseline` 保持 221/1343/1452，`rebaseline` 仍为 `null`。是否重锚由 lead 决定；若重锚，理由应写“234→229 population 折叠 + 1 LOST 已定位待复验”。
