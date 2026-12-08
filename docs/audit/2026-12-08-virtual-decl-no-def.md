# 虚函数「有声明无定义」定性（#586，严格口径）

> 只读审计。生成器：`tools/census_virtual_no_def.py`；数据：`data/status/virtual_decl_no_def.json`；源树快照 sha256 `65823bdc…`（2026-12-08 21:10 稳定态）。

## §0 结论

- 生成头 `virtual` 声明 **820** 条；`*.cpp` 中 `Class::name(` 定义 **3435** 条；按 (类,方法) 去重，**有声明无定义 = 383 条 / 93 类**。
- 三分类：**a 有独立体 4**、**b 独立体在失败单元 2**、**c 真无体/待证 377**。
- a 判据（lead seq11 收敛）：直接 `address` + 首指令真实体 ≥5 条指令 + 该地址只有一个注解 owner；只有 `slot_addr`、共享基类实现、跨类共享体、空桩、thunk 一律归 c。
- 跨类共享体：`0x0044e980` 同时是 `UIEmote::OnVisible` 与 `scScriptInstance::Update` 的注解地址，按「体与同址其他函数不同」不成立，已移 c（`cross_class_shared`，`shared_with=UIEmote`），a 5→4。
- 与当前 `link_census.unresolved` 685 的匹配：**65 个唯一符号**（按行计 67 行：B1 27/B2 40；其中两条声明共享同一符号）。命令见 §4。旧 1014 人口对应 324（B2 256/B1 62/A3/C3），差异仅来自人口缩减。
- lead 初测 420/96 是粗糙正则上界；本卡按重建人口 383/93 为准。

## §1 人口与分类规则

1. 扫稳定快照 `pal3/src/**/*.h`，只在 `class/struct` 体内识别 `virtual` 声明，跨行拼接到 `;`，去注释、按 (类,方法) 去重。
2. 扫 `pal3/src/**/*.cpp` 的 `Class::name(` 作为定义；差集即对象。
3. 直接地址取 `address`；只有 `slot_addr` 的视为「无直接独立地址」。同一地址对应多个类注解时，`shared_with` 记录其他类并归 c。
4. 首指令与指令数取 `_disasm_cache`/`function_identity`；`ff25` IAT、`sub ecx` this 调整、`0x408bd0`/`0x4af760` 空桩、purecall 均不算体。

命令：`PAL3_SRC_ROOT=/tmp/src586 python3 tools/census_virtual_no_def.py`（不设环境变量则读当前 `pal3/src`）。

## §2 三分类计数

| 分类 | 条数 | 涉及类 | 判据 |
|---|---:|---:|---|
| a 有独立体 | 4 | 4 | 直接 address、首指令真实体 ≥5 条、单一 owner、非共享槽/空桩/thunk |
| b 独立体在失败单元 | 2 | 2 | 同 a 判据，且 owner 单元 probe=fail |
| c 真无体/待证 | 377 | 91 | 共享基类实现/跨类共享体/空桩/thunk/仅声明/无直接地址 |

c 细分：`decl_only` 182、`no_direct_address` 122、`empty_stub` 31、`iat_import_jump` 26、`this_adjust_entry` 9、`cross_class_shared` 3、`no_body` 2、`purecall` 2。
快照：probe `2026-12-08T21:01:11` ok154/fail76；link `2026-12-08T21:04:06` unresolved685。

## §3 a/b 全表（可直接交给 #587）

| 类 | 方法 | 地址 | 分类 | 证据/指令数 | cpp 落点建议 |
|---|---|---|---|---|---|
| RenderTarget3 | ~RenderTarget3 | 0x004b6c80 | a | direct address has independent body (11 instructions) but source definition absent | pal3/src/Render/RenderTarget3.cpp |
| CEffectSystem | ~CEffectSystem | 0x004c5d50 | a | direct address has independent body (11 instructions) but source definition absent | pal3/src/Effect/CEffectSystem.cpp |
| CEffQuake | ~CEffQuake | 0x004d3300 | a | direct address has independent body (54 instructions) but source definition absent | pal3/src/Effect/CEffQuake.cpp |
| PalScriptBlendTimer | ~PalScriptBlendTimer | 0x00434d50 | a | direct address has independent body (11 instructions) but source definition absent | pal3/src/Misc/PalScriptBlendTimer.cpp |
| UIListBox | HideAll | 0x0043de40 | b | independent body; owner unit pal3/src/UI/UIListBox.cpp status=fail | pal3/src/UI/UIListBox.cpp |
| CCBRoleState | OnMessage | 0x00457070 | b | independent body; owner unit pal3/src/Combat/CCBRoleState.cpp status=fail | pal3/src/Combat/CCBRoleState.cpp |

- `0x43de40`（b）的 decomp 名为 `JusticeBookUI_HideAll_3DE40`，#567 定谳为 27 表同槽 ICF 折叠体；#587 补定义前必须先确认这是同一实现。
- `scScriptInstance::Update` 0x44e980 已移 c（`shared_with=UIEmote`），不再列入 a。
- 其余 377 条在 c：不给补定义建议；#587 不应按 c 行直接造体。

## §4 与 unresolved 的交集

复跑命令：`python3 - <<'PY'` 见下（只读，打印旧 B1/B2 符号与当前 `link_census.unresolved` 的交集和本 JSON 的命中行数）：

```
import json
cur=set(json.load(open('data/status/link_census.json'))['unresolved'])
old=json.load(open('data/status/link_unresolved_buckets_20261208.json'))['rows']
print(len({r['symbol'] for r in old if r['bucket'] in ('B1_emit_missing','B2_annotation_missing')} & cur))
v=json.load(open('data/status/virtual_decl_no_def.json')); print(v['unresolved_intersection'])
```

- 旧桶精确符号交集 85；本 JSON 按「类名+方法名+fn 结尾」匹配、按唯一符号去重后命中 **65**（行级 67：B1 27/B2 40）。
- 旧 #578 的 1014 人口对应 324（B2 256/B1 62/A3/C3）；当前 685 人口下这些行没有直接独立体，按严格口径归 c 待证。
- 因此本卡解释的是「虚声明无定义」383 条，不把 unresolved 全量当成可补定义清单。

## §5 边界

- 只读：本卡只写脚本/JSON/doc 三文件；`pal3/src` 由并发 codegen 重生成，数字绑定 §0 快照 sha。
- JSON 全量 383 行，含 `class/method/address/vtable_addr/slot/slot_addr/owner_unit/unit_status/category/a_kind/c_subkind/reason/decl_file/decl_line/evidence/unresolved_bucket/shared_with`。
