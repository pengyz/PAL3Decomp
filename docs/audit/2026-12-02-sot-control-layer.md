# SoT 控制层设计：单一判定「哪些实体需要反编译」（零落地）

> 设计日期 2026-12-01。输入：`data/annotations/skip_functions.json`(1909)、`functions.json`(243)、928 个 struct JSON(methods declaration_only 128)、`domain_exclude.json`、`ida_structs.json`(911 类)。

## §0 结论

1. 现有发射控制点 **13 处**（§1 表），分布在 codegen、check_annotations、apply；同一实体被 2–3 处同时判定：`skip∩structs=64`、`skip∩functions=23`、`type=skip∩declaration_only=10`。
2. SoT 只回答一个问题：**「这个实体是否反编译（发射定义）」**。数据形状 `decision ∈ {decompile, exclude}` + `reason` 枚举 + `relation`（结构性关系）+ `provenance`，**不含 `declaration_only` 布尔位**；「只声明不定义」由 `reason=COMPILER_PRODUCT/COMPILER_THUNK/SIGNATURE_ONLY` 加 `relation` 唯一决定。
3. 128 条 `declaration_only` 分五批迁出：dtor 伴生 62、thunk/adjthunk 38、只有签名无体 16、其它 11、导入 1（体借用垃圾实测 0，单列对齐卡面桶名）。

## §1 控制矩阵（列=卡面五列；13 条）

| # | 控制点 | 文件:行号 | ①管哪类实体 | ②粒度 | ③是否影响字节 | ④替代品 | ⑤实测用量 | 判定输出 |
|---|---|---|---|---|---|---|---|---|
| 1 | `skip_functions.json` | `pipeline/gen/stages/emit_cpp.py:1108-1139`；`data.py:305-330`；`collect.py:100-107`；`emit_headers.py:1390` | 自由函数 | 函数 | 是（体与签名） | 无（skip 表是自由函数体排除的唯一开关） | 1909 | 不生成定义体 / 按 thunk 名改签名 |
| 2 | methods `declaration_only` | `emit_cpp.py:907-925`；`collect.py:359-380`；`dtor_intent.py:86-146` | 成员函数 | 成员 | 是 | 有：SoT `reason`+`relation` | 128 | 声明照发、定义不发射 |
| 3 | functions `declaration_only` | `emit_cpp.py:1111-1121` | 自由函数 | 函数 | 是 | 有：SoT `reason` | 26 | 自由函数体不发 |
| 4 | `should_skip_class`/`domain_exclude` | `emit_headers.py:1141-1170`、`:412-425`；`scope_tree.py:104-110` | 整类 | 类 | 是 | 无（类级域判定唯一开关） | 177/911 | 类不发射 |
| 5 | `imported_dll` | `emit_headers.py:75-100`、`:4124-4135`；`data.py:192-220` | 类内全部方法 | 类 | 否（只发声明，链接期符号） | 有：SoT `IMPORTED_SYMBOL` | 1（gbMatrixStack） | 只声明 |
| 6 | `free_func_sigs` | `emit_cpp.py:120-131`、`:278-320` | 自由函数（只控声明） | 函数 | 否（声明通道） | 无（functions sig_model 即源） | 239 | 头声明自动覆盖 |
| 7 | CRT/lib 边界 | `skip reason=crt_runtime` + `should_skip_class` | CRT/初始化族 | 函数/类 | 是 | 部分：SoT `CRT_RUNTIME`（判据未自动前靠白名单） | 961（919+42） | 不反编译 |
| 8 | dtor 伴生/`??_G`/`??1` 豁免 | `check_annotations.py:1549-1608`；`dtor_intent.py:22-146` | dtor 伴生侧 | 成员 | 间接（冲突判定，不改体） | 有：SoT `relation.product_of` | 22 frozen 中 7 条 | 伴生不参与同名冲突 |
| 9 | vtable/槽抑制 | `check_annotations.py:2295-2320`、`:2419-2459` | 虚槽定义 | 成员 | 是（切断虚供给→`??_G` 丢失） | 部分：SoT `relation`+槽位律 | 112 类/931 槽 | 压制/告警 |
| 10 | `scope_tree.is_skipped` | `scope_tree.py:22`、`:104-153` | 类/成员 | 类 | 是 | 重复：与 #4 同源，读点不同 | 同 177 类 | 整树不发射 |
| 11 | `skip type=skip` | `emit_cpp.py:1126-1136` | 自由函数 | 函数 | 是 | 重复：与 ①同源，仅语义显式 | 4（0x401820 等） | 抑制体 |
| 12 | methods `type=skip` | `check_annotations.py:2234`、`:2458` | 成员函数 | 成员 | 是 | 有：SoT `COMPILER_PRODUCT/THUNK` | 44（含 decl 10） | 压制删除式供给 |
| 13 | 双注检查 | `check_annotations.py:857-905` | 同址双注 | 函数/成员 | 否（只报冲突） | 无（门禁，不是发射控制） | 64+23 | 报「真双注」 |

## §2 重叠/冲突对（实测，含 check 原文）

- **冲突 1：`skip ∩ structs methods = 64`，7 条无 decl**（`0x00411ba0`、`0x004c5d70`、`0x0053d3f0`、`0x00541e40`、`0x004506c0`、`0x004431b0`、`0x0053c2b0`）。check 报 FROZEN，原文：
  `FROZEN: skip_functions[0x00411ba0] 'Array::_nearby_411ba0' also exists in struct methods or functions.json — 真双注（同为定义意图）；若为声明收编形请标 declaration_only 或变参签名`（`check_annotations.py:900-905`）。
- **冲突 2：`skip ∩ functions = 23`，2 条无 decl**（`0x00540b20 ?UIInitSystem@@YAXXZ`、`0x00540c60 ?UIDestorySystem@@YAXXZ`）。**check 当前不报**：两条 `sig_model.varargs=true`，命中 `check_annotations.py:896-897` 的变参签名 `(...)` 豁免分支（`_decl_only = declaration_only or sig endswith '(...)'`），所以 `skip_functions[...]` 告警不产生；但发射端仍按 skip 抑制体（`emit_cpp.py:1126-1136`）⇒ 门禁静默、发射端分叉。
- **冲突 3：`type=skip ∩ declaration_only = 10`**（同一成员两条压制理由并存）。**check 不报冲突**，但两处读取不同：
  - `emit_cpp.py:907-925` 只读 `declaration_only`（`:912`），`type=skip` 不参与方法体发射判定；
  - `check_annotations.py:2458`（N20 载体门）把 `m.get('type')=='skip' or declaration_only` 都记为 `suppressed`，`:2419` 注释明确「压制（declaration_only/type='skip'）会切断 virtual 供给 → `??_G` 丢失」。
  ⇒ 同一事实两处判定，谁生效取决于读点；需收敛（本设计目标）。
- **冲突消解顺序**：`imported > non_game_domain > crt > compiler_product/thunk > empty_body > within_std/trivial > signature_only > game_logic`。前三条是二进制级事实（import 表/域归属/CRT 段），后四条是结构派生，最后默认。
- **最小反例**：`0x00411ba0`（完整形 `~PalScriptBlendTimer`，flags=[dtor]，skip=compiler_thunk）。不是 imported/非游戏域/CRT；`compiler_product` 需 `relation.product_of`（此条无伴生指向）⇒ 按顺序落 `game_logic`（decompile），skip 侧降为旧登记。

## §3 SoT 单一判定

**唯一问题**：这个实体是否发射定义？

**判定顺序**（先命中先定，`reason` 记录第一命中）：

1. 实体不可定位/证据不足 → `exclude/NEEDS_PROBE`；
2. 导入表命中（IAT 槽/DLL 名）→ `exclude/IMPORTED_SYMBOL`；
3. 类 ∈ 非游戏域 → `exclude/NON_GAME_DOMAIN`；
4. CRT/lib（签名/段/初始化族）→ `exclude/CRT_RUNTIME`；
5. 编译器产物且有结构关系：`??_G/??1` 伴生 → `exclude/COMPILER_PRODUCT` + `relation{product_of, role:deleting_dtor|complete_dtor|adjthunk}`；thunk → `exclude/COMPILER_THUNK` + `relation{target_of}`；
6. 体为空/`ret` → `exclude/EMPTY_BODY`；
7. `between_std_methods`/`trivial_accessor` → `exclude/WITHIN_STD_METHODS`/`TRIVIAL_ACCESSOR`；
8. 只有签名无体 → `exclude/SIGNATURE_ONLY`；
9. 其余 → `decompile/GAME_LOGIC`。

**数据形状**（`version:1`）：

```json
{"key":"0x004c5d50","kind":"function","decision":"exclude","reason":"COMPILER_PRODUCT",
 "relation":{"product_of":"0x004c5d70","role":"deleting_dtor"},
 "evidence_level":"A","source":{"skip":"skip_functions.json#0x004c5d50","methods":"structs/CEffectSystem.json:378"},
 "provenance":[{"by":"#176","at":"2026-11-30","why":"卡面裁决 V1，dtor 伴生族转关系建模"}]}
```

**两个示例（真实 VA + 注解行号）**：

- `decompile`：`0x004b7650`（`UI3DModelNode::Render`）→ `decompile/GAME_LOGIC`，`source.methods=data/annotations/structs/UI3DModelNode.json:160`。
- `exclude`：`0x004c5d50`（`~CEffectSystem` 删除式，`flags=[dtor,deleting]`，`CEffectSystem.json:378`；完整形 `0x004c5d70` 在 `:554`）→ `exclude/COMPILER_PRODUCT`，`product_of=0x004c5d70, role=deleting_dtor`。


### §3.1 词汇表（本文档为唯一权威词表，别处引用不得改写）

- `decision`：`decompile` | `exclude`
- `reason`（11）：`GAME_LOGIC`、`NEEDS_PROBE`、`IMPORTED_SYMBOL`、`NON_GAME_DOMAIN`、`CRT_RUNTIME`、`COMPILER_PRODUCT`、`COMPILER_THUNK`、`EMPTY_BODY`、`WITHIN_STD_METHODS`、`TRIVIAL_ACCESSOR`、`SIGNATURE_ONLY`
- `relation`：`product_of`（指向源函数实体 key）、`target_of`（thunk 目标）、`role`（`complete_dtor` | `deleting_dtor` | `adjthunk` | `borrowed_body`）

混用 `define/decompile` 属违例（本卡 rev3 即因此退回）；新增 reason/role 必须先在本表登记。

**「只声明不定义」唯一决定**：定义发射器读 `decision`；`exclude` 且被调用点/虚槽引用时，声明由 `relation`/`kind` 派生（`product_of` 指向的定义源已发射 ⇒ 伴生声明自动生成），不读布尔位。

## §4 `declaration_only` 128 条迁移（分批 + 门槛 + 回滚）

| 批 | 桶 | 条数 | 去向（SoT） | 验证命令 |
|---|---|---|---|---|
| B0 | 体借用垃圾 | 0（#179 实测） | 若出现 → `exclude/COMPILER_PRODUCT(role=borrowed_body)` | 同下 |
| B1 | dtor 伴生对 | 62 | `exclude/COMPILER_PRODUCT` + `relation.product_of` | check → probe → match（见步） |
| B2 | thunk/adjthunk | 38 | `exclude/COMPILER_THUNK` + `relation.target_of` | 同上 |
| B3 | 只有签名无体 | 16 | `exclude/SIGNATURE_ONLY`（带 NEEDS_PROBE） | 同上 |
| B4 | 其它 | 11 | 逐条裁决 `INFO_ONLY`/`NEEDS_PROBE`/`decompile` | 同上 |
| B5 | 导入引擎类 | 1 | `exclude/IMPORTED_SYMBOL` | 同上 |

每批：①脚本生成 SoT 条目 → ②`python3 pipeline/check_annotations.py`（期望 `0 new errors + 22 frozen`）→ ③`python3 tools/gates/card_gate.py probe --only <单位>`（ok≥166）→ ④`card_gate match --only <单位>`（L1≥207、population 不缩、`rebaseline=None`）→ ⑤记录批前 sha。
**回滚**：`git checkout -- data/annotations/skip_functions.json data/annotations/functions.json data/annotations/structs/ && python3 pipeline/check_annotations.py`。

**产物对建模（不依赖布尔位）**：每对给 `relation.product_of`+`role`；源函数 `decompile` ⇒ 伴生侧 `exclude/COMPILER_PRODUCT` 由判定顺序第 5 条自动落，不逐条打标记。最小实验：改 `CEffectSystem` 一处，检查 `0x004c5d50` 仍被抑制而 `??_G` 仅由 `0x004c5d70` 定义源生成。

## §5 排除列表五类（可判定依据）

| 类 | 判据来源（二进制级） | 误判场景 |
|---|---|---|
| CRT/运行时 | `skip reason=crt_runtime` 919+`crt_init` 42；`__chkstk`/初始化族 | 自写 memcpy 类 |
| Win32/DX/D3DX | `.idata` 命中 kernel32/user32/gdi32/d3d9/d3dx9；`call ds:[IAT]` | 引擎封装层 |
| Miles/Bink | `.idata` mss32/binkw32 + 专有导出名 | 静态链接库函数 |
| 第三方库 | 177 `should_skip_class`（CPK/CIniFile/BEZIER）+ PDB 无类 | 同前缀游戏类 |
| 游戏自有 | PAL3 `.text` 调用点/虚槽 + methods 归属 | 仅凭「像库」排除=错 |

## §6 验证与零落地

- 开工前 `python3 pipeline/check_annotations.py` → `0 new errors + 22 frozen(advisory), 114 warnings — PASS`。
- 零落地：本卡只新增本 doc 与 JSON；`git status --porcelain data/annotations/` **非空**，逐条归属：8 个 struct（CEffGroupNode/CEffObj/EffBinkNode/MagicUI/ParticleVisNode/RenderTargetNode/UI3DModelNode/UICursor）+ globals.json 属 #176/#173 已验收未提交；`?? archive/gbBinkVideo_retired_20261125.json` 为 2026-11-25 既存。**本卡写入 0 行**（dirty 均他卡）。
- 未跑 apply/export/codegen/probe/match。
