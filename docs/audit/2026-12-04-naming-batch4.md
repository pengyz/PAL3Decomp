# 命名/伴生下一批 10 条落地（batch4）

> 来源：`docs/audit/2026-12-01-naming-debt-inventory.md` §4 与 `docs/audit/2026-12-04-dtor-pair-census.md` §5。命名清单的 10 条已在 #242/#243/#247 落地，本卡取 dtor 伴生普查的 10 条（8 对 + 1 调整 thunk + 1 条 C 级）。

## 1. 落地表（9 条 A 级 + 1 条 C 级）

| # | 类 | ??1 VA | ??_G VA | 证据（`_disasm_cache.txt` 原文） | 写入字段 |
|---|---|---|---|---|---|
| 1 | `AStarPathFinder` | `0x00401050` | `0x00401030` | `401030: 56（`cache:32`） 401031: 8b f1; 401033: e8 18 00 00 00 call 0x401050; 401038: f6 44 24 08 01; 40103f: 56; 401040: e8 cb 0c 14 00 call 0x541d10; 40104b: c2 04 00 ret 4` | 两侧 `role`，??_G `product_of=0x00401050` + `declaration_only` |
| 2 | `GRPinput` | `0x00402bf0` | `0x00402bd0` | `402bf0: 56（`cache:2712`） 402bd3: e8（`cache:2699`） 18 00 00 00 call 0x402bf0; 402bd8: f6 44 24 08 01; 402be0: call 0x541d10; 402beb: c2 04 00` | 同上 |
| 3 | `PalScriptBlendTimer` | `0x00411ba0` | `0x00434d50` | `434d53: e8（`cache:69229`） 48 ce fd ff call 0x411ba0; 434d58: f6 44 24 08 01; 434d60: call 0x541d10; 434d6b: c2 04 00` | 同上 |
| 4 | `PalScriptAnimTimer` | `0x00438eb0` | `0x00438e90` | `438e93: e8（`cache:75778`） 18 00 00 00 call 0x438eb0; 438e98: test [esp+8],1; 438ea0: call 0x541d10; 438eab: ret 4` | 同上 |
| 5 | `UI3DModelNode` | `0x004b7510` | `0x004b74f0` | `4b74f3: e8（`cache:231224`） 18 00 00 00 call 0x4b7510; 4b74f8: test [esp+8],1; 4b7500: call 0x541d10; 4b750b: ret 4` | 同上 |
| 6 | `ScreenEffectNode` | `0x004b7ce0` | `0x004b7cc0` | `4b7cc3: e8（`cache:231899`） 18 00 00 00 call 0x4b7ce0; 4b7cc8: test [esp+8],1; 4b7cd0: call 0x541d10; 4b7cdb: ret 4` | 同上 |
| 7 | `ScreenEffectMgr` | `0x004be080` | `0x004be060` | `4be063: e8（`cache:240082`） 18 00 00 00 call 0x4be080; 4be068: test [esp+8],1; 4be070: call 0x541d10; 4be07b: ret 4` | 同上 |
| 8 | `CEffCylinder` | `0x004c3dd0` | `0x004c3db0` | `4c3db3: e8（`cache:248572`） 18 00 00 00 call 0x4c3dd0; 4c3db8: test [esp+8],1; 4c3dc0: call 0x541d10; 4c3dcb: ret 4` | 同上 |
| 9 | `CEffCylinder`（adjustor） | `0x004c5810`（thunk 站址，目标 `0x004c3db0`） | — | `4c5810: 83 e9（`cache:250727`） 0c sub ecx,0xc; 4c5813: e9 98 e5 ff ff jmp 0x4c3db0` | `role=adjustor_thunk` + `product_of=0x004c3db0` |
| 10 | `PtrArray` | `0x004341e0`（claimed） | `0x00432960` | `432960: e8（`cache:?`） 18 00 00 00 call 0x432980`；但 `432980` 现名 `ResizeOpcodeParams`，体 `c7 01 9c ab 56 00 mov [ecx],0x56ab9c; e9 b5 18 00 00 jmp 0x434240`，与 `0x004341e0` 的 `~PtrArray` 是两条不同 `??1` 形 | **C 级待证据**：`0x432980` 的归属未定（同名 `ResizeOpcodeParams` 与 dtor 体矛盾），未改名、未写 product_of；缺「一址一归属」裁决 |

**A 级判据**：??_G 体内 `call rel32` 目标 == 该类 `??1` VA，且带 `test BYTE[esp+8],1 / call 0x541d10(operator delete) / ret 4`——MSVC 标量删除析构的标准形。

## 2. 不撞名检查（同类现有名，实跑输出）

```bash
python3 - <<'PY'
import json
for c in ['AStarPathFinder','GRPinput','PalScriptBlendTimer','PalScriptAnimTimer','UI3DModelNode','ScreenEffectNode','ScreenEffectMgr','CEffCylinder']:
    d=json.load(open(f'data/annotations/structs/{c}.json'))
    same=[(va,m.get('flags'),m.get('role')) for va,m in d['methods'].items() if m.get('name')=='~'+c]
    print(c, 'dtor名重复:', len(same), same)
PY
```
输出（盘上实读，按 dict 遍历顺序）：
```
AStarPathFinder 2 [('0x00401030', ['dtor', 'deleting'], 'scalar_deleting_dtor'), ('0x00401050', ['dtor'], 'complete_dtor')]
GRPinput 2 [('0x00402bf0', ['dtor'], 'complete_dtor'), ('0x00402bd0', ['dtor', 'deleting'], 'scalar_deleting_dtor')]
PalScriptBlendTimer 2 [('0x00434d50', ['dtor', 'deleting'], 'scalar_deleting_dtor'), ('0x00411ba0', ['dtor'], 'complete_dtor')]
PalScriptAnimTimer 2 [('0x00438e90', ['dtor', 'deleting'], 'scalar_deleting_dtor'), ('0x00438eb0', ['dtor'], 'complete_dtor')]
UI3DModelNode 2 [('0x004b7510', ['dtor'], 'complete_dtor'), ('0x004b74f0', ['dtor', 'deleting'], 'scalar_deleting_dtor')]
ScreenEffectNode 2 [('0x004b7ce0', ['dtor'], 'complete_dtor'), ('0x004b7cc0', ['dtor', 'deleting'], 'scalar_deleting_dtor')]
ScreenEffectMgr 2 [('0x004be060', ['dtor', 'deleting'], 'scalar_deleting_dtor'), ('0x004be080', ['dtor'], 'complete_dtor')]
CEffCylinder 4 [('0x004c3dd0', ['dtor'], 'complete_dtor'), ('0x004c3eb0', ['dtor'], None), ('0x004c3db0', ['dtor', 'deleting'], 'scalar_deleting_dtor'), ('0x004c5810', ['dtor', 'deleting'], 'adjustor_thunk')]
```

解释 `CEffCylinder=4`：两条是标准 dtor 对（`0x4c3dd0` ??1 / `0x4c3db0` ??_G），`0x4c3eb0` 是类内既有第二条 `??1` 形（未在本批改动），`0x4c5810` 是本批新标 `role=adjustor_thunk` 的 8B 调整 thunk（`sub ecx,0xc; jmp 0x4c3db0`）；三者同用 `~CEffCylinder` 名，属「dtor 族多入口 + 调整 thunk」的合法形态，非第三语义名。

## 3. 落地验证（本机实跑）

| 命令 | 退出码 | 关键输出 |
|---|---|---|
| `python3 tools/run_apply_export_idalib.py` | **0** | `Exported: 3585`；`[runner] export done`；`[HappyIDA] Plugin terminated` |
| `python3 pipeline/cli.py codegen all` | **1** | 生成 `228 .cpp / 3470 functions`；rc=1 来自链尾 `compile_regression`（陈旧基线，仓内已知红），非生成失败 |
| `python3 pipeline/cli.py codegen all --skip-probe` | **1** | 同上，链尾判定；生成阶段完成 |
| `python3 pipeline/probe_compile.py all` | **0** | `total 229 / ok 167 / fail_own 62`（`data/status/probe_census.json` 18:53） |
| `python3 pipeline/check_annotations.py` | **0** | `0 new errors + 22 frozen(advisory), 112 warnings — PASS` |

## 4. N12/占位名自检

**口径 A（本批 9 个落地键，必须为 0）**：

```bash
python3 - <<'PY'
import json
keys={'AStarPathFinder':['0x00401050','0x00401030'],'GRPinput':['0x00402bf0','0x00402bd0'],
'PalScriptBlendTimer':['0x00411ba0','0x00434d50'],'PalScriptAnimTimer':['0x00438eb0','0x00438e90'],
'UI3DModelNode':['0x004b7510','0x004b74f0'],'ScreenEffectNode':['0x004b7ce0','0x004b7cc0'],
'ScreenEffectMgr':['0x004be080','0x004be060'],'CEffCylinder':['0x004c3dd0','0x004c3db0','0x004c5810']}
bad=[(c,k,m.get('name')) for c,ks in keys.items() for k in ks
     for m in [json.load(open(f'data/annotations/structs/{c}.json'))['methods'][k]]
     if any(t in (m.get('name') or '') for t in ('adjthunk','_todo_','slot_'))]
print(bad)
PY
```
输出：`[]`（本批 9 个落地键的名字里无 `adjthunk`/`_todo_`/`slot_`）。

**口径 B（整个文件，实测非 0，如实披露）**：

```bash
grep -rnE '"(name|slot_name)": *"[^"]*(adjthunk|_todo_|slot_[0-9]+|sub_[0-9A-Fa-f]{6,})' \
  data/annotations/structs/{UI3DModelNode,ScreenEffectNode}.json | wc -l
```
输出：`6`，全部是**本批未触碰的既有条目**：
- `UI3DModelNode.json:110 name _todo_7B60`、`:123 name _todo_7BA0`、`:258 slot _todo_7B60`
- `ScreenEffectNode.json:60 name _todo_7F60`、`:73 name _todo_81A0`、`:208 slot _todo_7F60`

这些不在本批 10 条范围内（本批只动 `0x4b7510/0x4b74f0` 与 `0x4b7ce0/0x4b7cc0`），留给后续占位名批次。

## 5. 未覆盖

- `PtrArray 0x00432960`（第 10 条）判 C：对端 `0x432980` 现名与体形矛盾，需先做一址一归属；本卡不动名。
- `CEffgbParticle 0x004c8950` 未入本批：其 `??_G` 体 call `0x4c8970`（现名 `Destroy__fastcall`），而类内另有 `~CEffgbParticle@0x004c6980`，两条 `??1` 形需先裁决，留「一址一归属」卡。

## 6. `product_of` 一址一归属裁决记录

本批处理 `product_of` 时按以下顺序裁决（后续批次沿用）：

1. **先看目标地址是否已有名字与体**：目标在 annotations 里已有语义名、且体与该名字自洽 ⇒ 该名字是 incumbent，`product_of` 指向它，不改目标名。
2. **目标名与体矛盾**：如 `PtrArray 0x432960` 体内 `call 0x432980`，而 `0x432980` 现名 `ResizeOpcodeParams`、体为 `mov [ecx],0x56ab9c; jmp 0x434240`（另一条 `??1` 形），与 `0x4341e0` 的 `~PtrArray` 也不是同一入口 ⇒ **不改名、不写 `product_of`**，判 C 待证据（本批第 10 条）。
3. **同址多归属**：以 incumbent（先到且体自洽的名字）为准；新名只做 `name_note` 记录，不覆盖。
4. **`declaration_only`**：只加在 `??_G` 删除式那一侧；`??1` 完整形不加。
5. **裁决必须留原文**：`_disasm_cache.txt` 行号或 decomp 文件行；只有名字没有体的条目不算证据。

本批 8 对 dtor 与 1 条 adjustor 都走 1/4；第 10 条 PtrArray 走 2（C 级）。
