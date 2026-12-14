# 链接未解析全量归因：族 × 根因 × 可消路径

- 任务：#718；日期：2026-12-13；只读。
- 人口：**504 个符号 / 799 个 LNK2001 站点**（231/231 单元、0 skipped、LNK2005 1、LNK1120 1）。
- 三路径：**补 annotation 实体 333** / **少发符号 125** / **导入库或 CRT，不该追 46**。
- 机器清单：`data/status/unresolved_families.json`（504 行逐符号 + 30 个 family + 11 个展示组）。

## §0 结论
当前树真值是 **504 符号 / 799 站点**，不是 #712 的 665、也不是 #658 的 678：665 是 claim 时工作树里的未提交快照（2026-12-12T02:26:09），678 是 12-10 的归因快照；本卡在 2026-12-13T18:48:48 用 `link_probe --check --keep-objs` 实测 231/231 单元、504 符号、799 站点，跑后工作树已还原 HEAD 672。

665→504 与 lead seq3 引用的 #717 继承槽修正（`7e0fa87fd`）一致；本卡独立 probe 也得到 504，故以 504 为人口。

全量分族后，**333 条必须补实体**（data 134、global 157、member 26、ctor 16），**125 条可靠少发符号/删空引用消掉**（nullsub 88、phantom data 18、ctor/dtor 8、inherited/phantom member 6、no-local-body global 5），**46 条属 CRT/导入库/外部库，不应按游戏符号追**（import.crt 22、WeatherEffectNode IAT 17、external 6、CRT RTTI 1）。

优先做 **P0 nullsub 88**（96 站点，零散、无体、可直接少发）与 **P1 data 153**（134 条已有定义、18 条 phantom、1 条 CRT RTTI）；global 157 条是第二大块，但需要逐类补 annotation 实体；member/ctor 只做有 PDB/注解的条目；import 46 条明确不追。

## §1 口径与规范化
链接日志的 `unresolved` 不是稳定键：有 18 个键带 `unresolved external symbol ` 前缀，另有 4 个键被额外包了一层括号。规范化规则（`/tmp/classify718.py`）：
```python
def canon(k):
    k = re.sub(r"^unresolved external symbol\s+", "", k)
    if k.startswith("(") and k.endswith(")"): k = k[1:-1]
    return k
```
- 例 1：`unresolved external symbol _NtCurrentTeb` → `_NtCurrentTeb`；
- 例 2：`(__imp_?GetWorldMatrix@gbGfxManager@@QAEPBUgbMatrix4@@XZ)` → `__imp_?GetWorldMatrix@gbGfxManager@@QAEPBUgbMatrix4@@XZ`；
- 例 3：`?Draw@WeatherEffectNode@@UAEXXZ` 原样保留。
规范化后 504 个键仍 504 个唯一键，无碰撞；计数以规范化后的键为准。

## §2 人口与旧数对账
| 来源 | 时间 | 符号数 | 说明 |
|---|---|---:|---|
| `link_unresolved_triage_20261210.json` | 2026-12-10T18:10 | 678 | #658 的旧快照 |
| claim 时工作树 | 2026-12-12T02:26:09 | 665 | 未提交快照，不是 HEAD，也不在当前工作树 |
| HEAD / 还原后工作树 | 2026-12-11T20:57:39 | 672 | `git show HEAD:data/status/link_census.json`；跑后已还原 |
| 本卡现场 probe | 2026-12-13T18:48:48 | 504 | 231/231、799 站点；副本 `/tmp/linkcensus_720.json` |

与 #658 的 678 对比：交集 **396**、新增 **108**、已消 **282**；与 665 claim 快照的差是并发 codegen/基线漂移，不能拿 665 当验收人口；HEAD 是 672，也不是 504。

## §3 族 × 根因 × 可消路径（全量）
| 展示组 | 符号 | 站点 | 根因 | 可消路径 | 代表符号（站点） |
|---|---:|---:|---|---|---|
| `data.string` | 146 | 160 | definition_exists_not_annotated:129 / phantom_string_global:17 | annotation_entity:129 / less_symbols:17 | `byte_5D8B80`(4)、`aRoll`(3)、`byte_5D41EC`(3) |
| `global.sub` | 134 | 158 | body_in_binary_not_annotated:129 / no_local_body:5 | annotation_entity:129 / less_symbols:5 | `sub_43DFC0`(8)、`sub_43E120`(5)、`sub_4A9870`(3) |
| `global.nullsub` | 88 | 96 | empty_stub_reference:88 | less_symbols:88 | `nullsub_2`(9)、`nullsub_10`(1)、`nullsub_12`(1) |
| `global.named` | 34 | 160 | body_exists_not_emitted:28 / external_lib_symbol:6 | annotation_entity:28 / import_lib:6 | `ResetContainerState`(37)、`sub_445E50`(26)、`HideAll_3DE40`(16) |
| `ctor_dtor` | 24 | 68 | body_in_binary_not_annotated:16 / phantom_ctor_dtor:8 | annotation_entity:16 / less_symbols:8 | `UIWnd`(25)、`UIFrameContainer`(8)、`PalScriptWaitObj`(5) |
| `member.other` | 23 | 59 | body_in_binary_not_annotated:22 / inherited_or_phantom_slot:1 | annotation_entity:22 / less_symbols:1 | `DestroyEffect`(12)、`ctor`(8)、`BBB0`(5) |
| `import.crt` | 22 | 34 | import_lib_unlinked:22 | import_lib:22 | `_NtCurrentTeb`(6)、`__imp_?Init@gbLightObj@@QAEXW4LIGHT_TYPE@@@Z`(4)、`__imp__RegCloseKey@4`(2) |
| `member.WeatherEffectNode` | 17 | 17 | vtable_import_thunk:17 | import_lib:17 | `Attach`(1)、`AttachSelf`(1)、`Compute`(1) |
| `data.scalar` | 7 | 38 | definition_exists_not_annotated:5 / crt_exception_rtti:1 / phantom_string_global:1 | import_lib:1 / less_symbols:1 / annotation_entity:5 | `_TI1_AV_Exception__`(32)、`dword_5D8C3C`(1)、`dword_A01B04`(1) |
| `member.scScriptInstance` | 6 | 6 | inherited_or_phantom_slot:5 / body_in_binary_not_annotated:1 | less_symbols:5 / annotation_entity:1 | `Create`(1)、`HideAll`(1)、`OnMessage`(1) |
| `member.SceneObj` | 3 | 3 | body_in_binary_not_annotated:3 | annotation_entity:3 | `ProcessNearby`(1)、`_init_4530c0`(1)、`ctor`(1) |
| **合计** | **504** | **799** | — | annotation 333 / less 125 / import 46 | — |

### §3.1 根因计数（504）
| 根因 | 符号数 | 含义 |
|---|---:|---|
| `body_in_binary_not_annotated` | 171 | 二进制有体，注解/发射链没发射 |
| `definition_exists_not_annotated` | 134 | PDB/IDA/注解有定义，链接没拿到声明/定义 |
| `empty_stub_reference` | 88 | `nullsub_N` 空桩名被引用 |
| `body_exists_not_emitted` | 28 | 注解有函数体，生成树没发射 |
| `import_lib_unlinked` | 22 | CRT/导入库没链 |
| `phantom_string_global` | 18 | 无 PDB/IDA/注解的字符串/标量名 |
| `vtable_import_thunk` | 17 | WeatherEffectNode 槽是 IAT thunk |
| `phantom_ctor_dtor` | 8 | PDB/注解无 ctor/dtor 体 |
| `external_lib_symbol` | 6 | 外部库函数 |
| `inherited_or_phantom_slot` | 6 | 继承槽名/无自有体 |
| `no_local_body` | 5 | `sub_` 无本地体 |
| `crt_exception_rtti` | 1 | CRT 异常 RTTI |

### §3.2 机器判据
- **data**：canonical 名精确匹配 `pdb_export.globals` / `ida_structs._globals` / `data/annotations/globals.json` 之一→`definition_exists_not_annotated`（补实体）；三者皆无→`phantom_string_global`（少发）。
- **global.sub**：从 mangled 名抽 `sub_<hex>`，地址在 `_disasm_cache.txt` 有 `ADDR:` 行→有体；否则 `no_local_body`。注解/PDB 有函数→`body_exists_not_emitted`。
- **global.nullsub**：`^nullsub_\d+$` 且无 VA/PDB/注解→空桩；不是“缺体”，是名字本身该少发。
- **global.named**：注解函数或 PDB 名→有体；`PopMatrixStacks`/`PushMatrixStacks`/`gbLoadLightFile`/`DirectInput8Create`/`FileSysInit`/`PalScript_Cleanup`→外部库，不追。
- **ctor/dtor**：PDB 有 `??0/??1` 签名或注解 ctor/dtor→有体；否则 phantom（名字对，但 PDB/注解没有体）。
- **WeatherEffectNode**：vtable `0x56A66C` 的 17 槽值全在 `0x5420A2..0x5420C0`，均 `jmp DWORD PTR ds:IAT`→导入 thunk，不是 17 个缺失方法。
- **scScriptInstance**：`OnMessage/Create/HideAll/ShowClipped` 是继承槽名，`Update` 有体；继承名少发，体补实体。
- **import.crt**：`_NtCurrentTeb`、`__imp__Reg*`、`__imp_?Init@gbLightObj` 等走导入库；`_TI1_AV_Exception__` 是 CRT RTTI，不按游戏符号追。

## §4 代表符号与证据
### §4.1 P0：少发符号可消（125）
- `global.nullsub` 88 条 / 96 站点：代表 `nullsub_2`(9)、`nullsub_31`(1)、`nullsub_20`(1)。判据：无 VA、无 PDB、无注解体，仅生成代码引用名。
- phantom data 18：代表 `aUiCombatContro_0_0`..`_8_0`、`aCbdataFlexcamD`、`dword_5D8C3C`；PDB/IDA/注解均无匹配，若确认只是字符串/常量，生成字面量或删 extern，不补空定义。
- phantom ctor/dtor 8：代表 `??0UIFrameContainer`(8)、`??0UIPanel`(2)；PDB/注解无体，删声明或改用已有基类构造。
- inherited/phantom member 6：代表 `JusticeBookUI::HideAll`、`scScriptInstance::OnMessage/Create/HideAll/ShowClipped`；继承槽名，基类已有实现，不重复发。
- no-local global 5：代表 `sub_4D3010`、`sub_4D36C0`、`sub_4C9320`、`sub_4B7220`、`sub_429A90`；`_disasm_cache` 无体，先确认是否外部/别名，再删引用。
### §4.2 P1：补 annotation 实体（333）
- **data 134**：`byte_5D8B80`(4)、`aRoll`(3)、`aUiCombatPointe`(2)、`unk_5D3C6C`(1)；已有 PDB/IDA 定义，补 `globals.json`/`globals.h` 实体。
- **global.sub 129**：`sub_43DFC0`(8)、`sub_43E120`(5)、`sub_4A9870`(3)；`_disasm_cache` 有体，但 mangled `sub_` 名没有注解/发射。
- **global.named 28**：`ResetContainerState`(37)、`sub_445E50`(26)、`HideAll_3DE40`(16)；注解有函数体，生成树未发射，查 collect/emit 链。
- **member 26**：`SceneObj::ctor/_init_4530c0/ProcessNearby`、`PalScriptWaitObj::UpdateFrame/GetType`、`CCBRoleState::OnMessage/Render`、`UIListBox::ctor` 等；PDB/注解有体，补方法归属/签名。
- **ctor 16**：`??0UIWnd`(25)、`??1PalScriptWaitObj`(5)、`??0UIButton`(5)；PDB 有签名，补构造/析构体发射。
### §4.3 P2：导入库/CRT，不追（46）
- import.crt 22：`_NtCurrentTeb`(6)、`__imp_?Init@gbLightObj`(4)、`__imp__RegSetValueExA@24`(2)；`gbLightObj` 是 gbengine 导入库。
- WeatherEffectNode 17：`SnowDraw`、`RainUpdate`、`Compute` 等 IAT thunk；不是 C++ 方法体。
- external 6：`PopMatrixStacks`(9)、`PushMatrixStacks`、`gbLoadLightFile`、`DirectInput8Create`、`FileSysInit`、`PalScript_Cleanup`；对应 lib 未链/未注解。
- CRT RTTI 1：`_TI1_AV_Exception__`(32)；异常类型信息由 CRT 提供。

## §5 优先顺序（按“可消符号数/成本”）
| 序 | 动作 | 覆盖符号 | 落点 | 预期 |
|---|---|---:|---|---|
| P0 | 少发 `nullsub_N` 空桩 | 88 | 生成器/声明面 | 88 消 |
| P1 | 补 data 实体（已有定义） | 134 | globals/globals.h | 134 消 |
| P1 | 少发 phantom data | 18 | 生成器声明面 | 18 消 |
| P2 | 补 global.sub/named 实体 | 157 | annotations/globals | 157 消 |
| P2 | 补 member/ctor 实体 | 42 | structs methods/sig | 42 消 |
| P2 | 少发 phantom ctor/member | 14 | 生成器声明面 | 14 消 |
| P2 | 少发 no-local global | 5 | 声明面/别名 | 5 消 |
| P3 | 导入库/CRT/外部 | 46 | 链接配置/库 | 不按游戏符号追 |

> 总站点以 `link_census` 去重后的 799 为准；本表只用于排序，不做站点相加。

## §6 复跑命令
```bash
# 1) 现场 probe 后立即复制快照，再还原工作树；还原后不要读 data/status/link_census.json
python3 pipeline/link_probe.py --check --keep-objs > /tmp/linkprobe_720.log 2>&1
cp data/status/link_census.json /tmp/linkcensus_720.json
git checkout -- data/status/link_census.json

# 2) 只从快照读 504，不从还原后的工作树读
python3 - <<'PYCODE'
import json,re,collections
d=json.load(open('/tmp/linkcensus_720.json'))
keys=[re.sub(r'^unresolved external symbol\s+','',k).strip('()') for k in d['unresolved']]
print(d['generated_at'],len(keys),d.get('units_linked'),d.get('units_total'))
print(collections.Counter(keys).most_common(5))
PYCODE
```
本卡分类脚本为 `/tmp/classify718.py`、`/tmp/refine718.py`、`/tmp/finalize718.py`、`/tmp/build718.py`；机器清单可直接按 `can_eliminate` 分组复算。
