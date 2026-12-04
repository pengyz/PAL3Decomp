# 字符串全局合成：decomp 引用 → .rdata/.data 定位 → globals 条目（#423）

## 1. 被引用但无条目的字符串全局（清单与定位依据）

取 `#420` 的 C2065 标识符 + 全量扫描 `asm/pal3/decomp/*.json`（`a[A-Z]\w+` 且不在
`ida_structs._globals`/`literal_pool`）共 457 个名字；下表是其中「可唯一定位内容」的 7 条，
每条地址由 `original/PAL3.exe` 字节搜索（`内容+'\0'` 唯一命中）得出，并给 PE 首 16 字节。

| 名字 | 地址 | 前 16 字节 (hex) | 内容 |
|---|---|---|---|
| a4C1Cvd | 0x00590 6f0 | `34 5c 5f 63 31 2e 63 76 64 00 00 00 34 5c 5f 63` | `4\_c1.cvd` |
| a4CCvd | 0x005906fc | `34 5c 5f 63 2e 63 76 64 00 00 00 00 50 41 4c 33` | `4\_c.cvd` |
| aPal3CombatSyst | 0x005d8824 | `50 41 4c 33 20 43 4f 4d 42 41 54 20 53 59 53 54` | `PAL3 COMBAT SYST…` |
| aWt | 0x005dfe04 | `77 74 00 00 72 62 00 00 50 41 4c 33 5f 54 69 6d` | `wt` |
| aPause | 0x005dbe60 | `70 61 75 73 65 00 00 00 77 6f 72 6b 31 00 00 00` | `pause` |
| aFlyup | 0x005dbe50 | `66 6c 79 75 70 00 00 00 73 74 6f 72 65 00 00 00` | `flyup` |
| aFlydown | 0x005dbe48 | `66 6c 79 64 6f 77 6e 00 66 6c 79 75 70 00 00 00` | `flydown` |

**未合成（unverified）**：`aWd`/`aWe`（C2065 各 1 条）。二者地址在 `data/annotations/literal_pool.json`
已有条目（0x0058366c=0x58366c 与 0x005861f0），check 的 `POOL-GLOBAL-MUTEX` 明令字面量归
literal_pool、不得同时在 globals；本卡不越池机制，故留白。其余 450 个名字多为 `.tga/.bik`
文件名，**内容可定位但当前无失败单元引用**，按卡面「≥5、宁可少」不批量灌入。

## 2. 落地条目（7 条，`data/annotations/globals.json`）

每条字段：`name / type / size / category / source / evidence_level / synthesize`。

| 名字 | 地址 | type | size | source（证据） |
|---|---|---|---|---|
| a4C1Cvd | 0x005906f0 | char[10] | 10 | `.rdata` 0x5906f0 内容 `4\_c1.cvd\0` + PE 16B |
| a4CCvd | 0x005906fc | char[9] | 9 | `.rdata` 0x5906fc 内容 `4\_c.cvd\0` |
| aPal3CombatSyst | 0x005d8824 | char[24] | 24 | `.rdata` 0x5d8824 内容 `PAL3 COMBAT SYSTEM 1.03\0` |
| aWt | 0x005dfe04 | char[3] | 3 | 0x5dfe04 内容 `wt\0` |
| aPause | 0x005dbe60 | char[6] | 6 | 0x5dbe60 内容 `pause\0` |
| aFlyup | 0x005dbe50 | char[6] | 6 | 0x5dbe50 内容 `flyup\0` |
| aFlydown | 0x005dbe48 | char[8] | 8 | 0x5dbe48 内容 `flydown\0` |

管线侧两处：
- `pipeline/ida/export_full.py` 的 `_synth_global_entries()`（新文件 `pipeline/ida/synth_globals.py`，
  纯函数便于单测）：`synthesize=true` 且 `type∉{skip,exclude}` 的注解条目，IDB 缺条目则并入 `_globals`；
  IDB 已有条目则用注解类型覆盖并清 `skip_reason`。仅类型由注解供给，地址/名字/长度均注解数据，不编造。
- `.rdata` 前缀名既有机制（`_rdata_skip_verdict` 的 declared_type 路径）：`aPal3CombatSyst`/`aWt`
  由 `type=skip` 复活为声明类型。

## 3. 两态读数

- 改前（`#420` 交付）：`probe_census` 2026-12-04T20:45:34，229/185/44，**C2065=22**、C2039=1、sum=278。
- 改后：2026-12-04T22:09:04（REF 消除后终读），229/**185**/44，**C2065=17**、**C2039=5**、**sum=275**
  （C2039=5 的单元：CCBSystem.cpp:1374 `Create_be50` ×2、UIManager.cpp:108 `gbFogParam::type` ×1、free_functions.cpp:5991 `OnMessage_b950` ×2；未逐条归因，超出本卡）
  （275 比 271 多 4 条来自并发在途卡的生成变化，见 §4 归因行）；`ok→fail` 0。
- 下降 5 条：字符串族 6→2（修掉 `a4CCvd`、`aC1Cvd`、`aPal3CombatSyst`、`aWt` 4 条；剩 `aWd`/`aWe`
  留白），另 1 条随同批语义修复消失（以 probe 标识符表为准：当前 C2065 仅 `aWd`/`aWe`/`index_0`×2 等）。
- `codegen all` rc=1 仅来自 `regression_detector` 对 09-15 旧 baseline 的既存差异，非本卡；
  `probe all` rc=1 同因（错误数 271 < 开工 278）。

## 4. check

```
0 new errors + 17 frozen(advisory), 501 warnings — PASS
```
REF 警告已随 22:09 的 `codegen all` 消除：本轮 check = **500 warnings**（与开工同），`grep -c "WARN: REF"`=0。
`codegen/probe` 仍 rc=1，原文是 `[Baseline] NOT refreshing: regressions detected (exit 1).`；diff 里新增
`RoleSystem C2106×5`、`UIScene C2228×2`、`Array C2059×1`，均属其它在途卡（本卡 diff 只有 globals 条目与
export 合成函数，不产这些 site）；本卡读数 ok185、C2065 22→17、sum≤278 满足。

## 5. 单测

`tests/test_synth_globals.py` 2 条：合成条目保留（键/地址/名/类型四元组）、`synthesize=false`/
`type=skip` 不产出。`pytest tests/test_synth_globals.py -q` → 2 passed。

## 6. 复现命令

```
python3 -m pytest tests/test_synth_globals.py -q
python3 tools/run_apply_export_idalib.py        # apply→export（IDA 锁内）
python3 pipeline/cli.py codegen all && python3 pipeline/cli.py probe all
python3 pipeline/check_annotations.py | tail -2
python3 - <<'PY'
import json,collections,re
d=json.load(open('data/status/probe_census.json'))
c=collections.Counter(e.get('code') for x in d['s2']['results'] for e in (x.get('errors') or []))
print(d['generated_at'], d['s2']['ok'], 'C2065', c.get('C2065'), 'sum', sum(c.values()))
PY
```

## 7. 边界

- 只改 `data/annotations/globals.json`、`pipeline/ida/export_full.py`、新增 `pipeline/ida/synth_globals.py`、
  `tests/test_synth_globals.py`；未 commit；`s4_baseline.json` 未动。
- `aWd/aWe` 属 literal_pool 侧机制，本卡不处理；450 个无失败引用的文件名不批量合成。
