# #255 迁移 8 处 `declaration_only`（字段退役，信息保留在 `role`+`product_of`）

> 生成时间：2026-12-01T20:12+08:00
> 写域：`data/annotations/structs/*.json` + 本文件。零 pipeline 改动。

## 0. 口径

`declaration_only` 这个**字段名**退役；「该条目是伴生产物、不单独发射」的信息保留在 `role`（`scalar_deleting_dtor`/`complete_dtor`/`adjustor_thunk`）与 `product_of`（指向该类 `??1`）里。删的是键，不是信息。

## 1. 8 条 before / after（JSON 原文）

### BEFORE（删前，均含 `"declaration_only": true`）

```
### AStarPathFinder 0x00401030
BEFORE: {"name": "~AStarPathFinder", "role": "scalar_deleting_dtor", "product_of": "0x00401050", "declaration_only": true}
AFTER : {"name": "~AStarPathFinder", "role": "scalar_deleting_dtor", "product_of": "0x00401050"}

### GRPinput 0x00402bd0
BEFORE: {"name": "~GRPinput", "role": "scalar_deleting_dtor", "product_of": "0x00402bf0", "declaration_only": true}
AFTER : {"name": "~GRPinput", "role": "scalar_deleting_dtor", "product_of": "0x00402bf0"}

### PalScriptBlendTimer 0x00434d50
BEFORE: {"name": "~PalScriptBlendTimer", "role": "scalar_deleting_dtor", "product_of": "0x00411ba0", "declaration_only": true}
AFTER : {"name": "~PalScriptBlendTimer", "role": "scalar_deleting_dtor", "product_of": "0x00411ba0"}

### PalScriptAnimTimer 0x00438e90
BEFORE: {"name": "~PalScriptAnimTimer", "role": "scalar_deleting_dtor", "product_of": "0x00438eb0", "declaration_only": true}
AFTER : {"name": "~PalScriptAnimTimer", "role": "scalar_deleting_dtor", "product_of": "0x00438eb0"}

### UI3DModelNode 0x004b74f0
BEFORE: {"name": "~UI3DModelNode", "role": "scalar_deleting_dtor", "product_of": "0x004b7510", "declaration_only": true}
AFTER : {"name": "~UI3DModelNode", "role": "scalar_deleting_dtor", "product_of": "0x004b7510"}

### ScreenEffectNode 0x004b7cc0
BEFORE: {"name": "~ScreenEffectNode", "role": "scalar_deleting_dtor", "product_of": "0x004b7ce0", "declaration_only": true}
AFTER : {"name": "~ScreenEffectNode", "role": "scalar_deleting_dtor", "product_of": "0x004b7ce0"}

### ScreenEffectMgr 0x004be060
BEFORE: {"name": "~ScreenEffectMgr", "role": "scalar_deleting_dtor", "product_of": "0x004be080", "declaration_only": true}
AFTER : {"name": "~ScreenEffectMgr", "role": "scalar_deleting_dtor", "product_of": "0x004be080"}

### CEffCylinder 0x004c3db0
BEFORE: {"name": "~CEffCylinder", "role": "scalar_deleting_dtor", "product_of": "0x004c3dd0", "declaration_only": true}
AFTER : {"name": "~CEffCylinder", "role": "scalar_deleting_dtor", "product_of": "0x004c3dd0"}

### CEffCylinder 0x004c5810 (adjustor) BEFORE: {"name": "~CEffCylinder", "role": "adjustor_thunk", "product_of": "0x004c3db0"}
### CEffCylinder 0x004c5810 AFTER : role=adjustor_thunk, product_of=0x004c3db0, 无 declaration_only

```

### AFTER（删后，`role`/`product_of`/`name`/`name_note` 原样）

### AStarPathFinder 0x00401030
```json
{
 "name": "~AStarPathFinder",
 "role": "scalar_deleting_dtor",
 "product_of": "0x00401050",
 "name_note": "删除式析构（??_G 形）：401030: 56 8b f1 e8 18 00 00 00 call 0x401050; test [esp+8],1; call 0x541d10; ret 4"
}
```

### GRPinput 0x00402bd0
```json
{
 "name": "~GRPinput",
 "role": "scalar_deleting_dtor",
 "product_of": "0x00402bf0",
 "name_note": "删除式析构（??_G 形）：402bd0: 56 8b f1 e8 18 00 00 00 call 0x402bf0; test [esp+8],1; call 0x541d10; ret 4"
}
```

### PalScriptBlendTimer 0x00434d50
```json
{
 "name": "~PalScriptBlendTimer",
 "name_note": "删除式析构（??_G 形）：434d50: 56 8b f1 e8 48 ce fd ff call 0x411ba0; test [esp+8],1; call 0x541d10; ret 4",
 "role": "scalar_deleting_dtor",
 "product_of": "0x00411ba0"
}
```

### PalScriptAnimTimer 0x00438e90
```json
{
 "name": "~PalScriptAnimTimer",
 "role": "scalar_deleting_dtor",
 "product_of": "0x00438eb0",
 "name_note": "删除式析构（??_G 形）：438e90: 56 8b f1 e8 18 00 00 00 call 0x438eb0; test [esp+8],1; call 0x541d10; ret 4"
}
```

### UI3DModelNode 0x004b74f0
```json
{
 "name": "~UI3DModelNode",
 "role": "scalar_deleting_dtor",
 "product_of": "0x004b7510",
 "name_note": "删除式析构（??_G 形）：4b74f0: 56 8b f1 e8 18 00 00 00 call 0x4b7510; test [esp+8],1; call 0x541d10; ret 4"
}
```

### ScreenEffectNode 0x004b7cc0
```json
{
 "name": "~ScreenEffectNode",
 "role": "scalar_deleting_dtor",
 "product_of": "0x004b7ce0",
 "name_note": "删除式析构（??_G 形）：4b7cc0: 56 8b f1 e8 18 00 00 00 call 0x4b7ce0; test [esp+8],1; call 0x541d10; ret 4"
}
```

### ScreenEffectMgr 0x004be060
```json
{
 "name": "~ScreenEffectMgr",
 "name_note": "删除式析构（??_G 形）：4be060: 56 8b f1 e8 18 00 00 00 call 0x4be080; test [esp+8],1; call 0x541d10; ret 4",
 "role": "scalar_deleting_dtor",
 "product_of": "0x004be080"
}
```

### CEffCylinder 0x004c3db0
```json
{
 "name": "~CEffCylinder",
 "role": "scalar_deleting_dtor",
 "product_of": "0x004c3dd0",
 "name_note": "删除式析构（??_G 形）：4c3db0: 56 8b f1 e8 18 00 00 00 call 0x4c3dd0; test [esp+8],1; call 0x541d10; ret 4"
}
```

## 2. `role` / `product_of` 对照表

| 类 | 侧重 VA | role（删后不变） | product_of |
|---|---|---|---|
| AStarPathFinder | `0x00401030` | scalar_deleting_dtor | `0x00401050` |
| GRPinput | `0x00402bd0` | scalar_deleting_dtor | `0x00402bf0` |
| PalScriptBlendTimer | `0x00434d50` | scalar_deleting_dtor | `0x00411ba0` |
| PalScriptAnimTimer | `0x00438e90` | scalar_deleting_dtor | `0x00438eb0` |
| UI3DModelNode | `0x004b74f0` | scalar_deleting_dtor | `0x004b7510` |
| ScreenEffectNode | `0x004b7cc0` | scalar_deleting_dtor | `0x004b7ce0` |
| ScreenEffectMgr | `0x004be060` | scalar_deleting_dtor | `0x004be080` |
| CEffCylinder | `0x004c3db0` | scalar_deleting_dtor | `0x004c3dd0` |

`CEffCylinder 0x004c5810`（adjustor）：`role=adjustor_thunk`、`product_of=0x004c3db0`，本来就没有 `declaration_only`，无需改。

## 3. grep 归零原文

```
$ grep -rc '"declaration_only"' data/annotations/structs/ | grep -v ':0' | wc -l
0
```

删前为 8 个文件各 1 处（`AStarPathFinder/GRPinput/PalScriptBlendTimer/PalScriptAnimTimer/UI3DModelNode/ScreenEffectNode/ScreenEffectMgr/CEffCylinder`）。

## 4. pipeline 消费点清单（只报不改，归 #254/#248）

| 消费点 | 行号 | 读的是什么 | 删键后是否需要改 |
|---|---|---|---|
| `pipeline/gen/stages/emit_cpp.py` | `:906-916`（`store.plan.declaration_only_addrs()`）、`:1123-1128`（legacy 对照分支） | plan 迁移集合；legacy 分支仅同窗口对照 | 不需要：#212 起唯一源是 plan |
| `pipeline/gen/stages/emit_headers.py` | `:4114`（`store.plan.declaration_only_addrs()`） | plan 集合 | 不需要 |
| `pipeline/check_annotations.py` | `_plan_decl_addrs`（`:60-74`）、N16 退役字段扫描（`:1591` 注释、`:1648`/`:2386` 提示） | plan 侧 + N16 直接扫注解字段名 | 不需要：N16 按字段名计数，删后归零即是目标 |

结论：**删键不需要改任何消费点**——#212 起发射侧唯一源是 plan 的 `declaration_only_addrs()`；N16 按字段名计数，删后 `declaration_only=0` 正是本卡目标。legacy 分支（`emit_cpp.py:1123-1128`）读的是 `functions.json` 的 `declaration_only`，不在本卡 8 处范围内。

## 5. 门禁读数

- 删前（#254 schema 改动已在工作树，未提交）：
  `WARN: N16:退役字段遗留(迁移中, WARN) declaration_only=8 signature=69 sig=0 …` / `0 new errors + 22 frozen(advisory), 113 warnings — PASS`
- 删后：`WARN: N16:… declaration_only=0 signature=69 sig=0 …` / `0 new errors + 22 frozen(advisory), 113 warnings — PASS`（RC=0）
- `python3 pipeline/gen/codegen.py all` → **RC=0**，`find pal3/src -name '*.cpp' | wc -l` = **229**（#253 已把「cpp 文件数≠单元数」解释清楚：8 个类的体折进 `GameBase/PAL3.cpp`、`Render/RenderTarget.cpp` 等；229 是 18:54 export 后的正常口径，`probe_census` 同为 229 单元）。

- `python3 pipeline/cli.py probe all`（20:26，树已稳定 229 cpp、无并发 codegen）：
  ```
  S1 headers: 743/766 ok  (66s)
  S2 cpp: 167/229 ok | own-fail 62 | imported-only 0  (26s)
  ```
  **RC=1**，尾部原文 `[Baseline] NOT refreshing: regressions detected (exit 1).`（regression_detector 对既有基线报回归；本卡只删键、未刷新任何基线，读数与 20:17 那次 `S2 cpp: 109/151 ok` 的差异来自当时并发的 `codegen all` 重建，20:26 已复跑稳定树）。

## 6. 复跑

```bash
python3 pipeline/check_annotations.py | tail -2
grep -rc '"declaration_only"' data/annotations/structs/ | grep -v ':0' | wc -l
```

## 7. 说明

- 删键时用 JSON 逐文件改（`json.load` → 删 `methods[va]['declaration_only']` → `dump(indent=1)`），diff 为 8 文件 10 删 2 增，未触碰任何其它字段。
- `annotation_schema.json` 与 `check_annotations.py` 的 #254 改动仍在工作树（未提交），本卡不碰。
