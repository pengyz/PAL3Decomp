# Top20 命名候选取证包（#138）

> 零落地：本文件与 `data/status/naming_top20_packets_20261201.json` 是唯一产物；未改注解、未跑 apply/export/codegen/probe/match。数据来源=#137 `naming_candidates_20261201.json` 的 Top20；语料来源=#135 `naming_context_census_20261201.json`。

## §0 交付面

- 20 包齐全，字段：类/偏移/占位名/候选名/推断类型与宽度/≥2 访问函数(VA+函数名)/decomp 路径+行号/建议 A 级判据/反例风险。
- 对象来源：**20/20** 包有 decomp 明确基址行（`this->`、`&this[… ]` 或 `g_PAL3` 全局），不是栈址。
- 访问函数：**20/20** 包 ≥2 个不同函数；A 级机器码：自身类命中 9、只撞别类 7、无归属 4（见 §3，均为待补项，不冒充 A 级）。
- 宽度：4B 实参/取址 18 包；未判定 2 包（第6、15，见 §3）；1B 标量 0。
- **候选名一律 null**：命名铁律禁止无证据语义名；本包只把证据与复核判据固化，命名由复核后另行裁决。

## §1 阅读顺序（按类聚类，减少上下文切换）

推荐顺序：UITitle_JDHY（#1/#3/#4/#11/#12）→ RoleStatePanel（#8/#9/#10/#16–#20）→ UI3DModelNode（#5/#7）→ CCBUIPanel（#2）→ RenderTarget（#6）→ CCBRoleState（#13）→ NPC（#14）→ PAL3（#15）。

单包复核步数：**2 步**——①看 `a_level_check` 的机器码/对象来源，确认基址是类实例 this（或 `g_PAL3`）且访问宽度；②读 `access_functions` 里 ≥2 个函数的 decomp 行，确认共用同一偏移语义。20 包合计约 **40 步**；按每包 2–4 分钟估，全包约 1–1.5 小时。

## §2 20 包总表（阅读顺序）

| rank | 类 | 偏移 | 候选方向 | 宽度 | A 级状态 |
|---|---|---|---|---|---|
| 1 | `UITitle_JDHY` | `0x46408` | `arg:UIRoleDialog::UIRoleDialog` | 4 | own |
| 3 | `UITitle_JDHY` | `0x45eb0` | `arg:UIRoleDialog::UIRoleDialog` | 4 | own |
| 4 | `UITitle_JDHY` | `0x46960` | `arg:UIRoleDialog::UIRoleDialog` | 4 | own |
| 11 | `UITitle_JDHY` | `0x45d60` | `arg:ResetContainerState` | 4 | own |
| 12 | `UITitle_JDHY` | `0x45df8` | `arg:ResetContainerState` | 4 | own |
| 8 | `RoleStatePanel` | `0x2a8` | `arg:ResetContainerState` | 4 | other:Role |
| 9 | `RoleStatePanel` | `0x11c8` | `arg:ResetContainerState` | 4 | other:RoleSystem |
| 10 | `RoleStatePanel` | `0x1260` | `arg:ResetContainerState` | 4 | own |
| 16 | `RoleStatePanel` | `0x178` | `arg:ResetContainerState` | 4 | other:BINK |
| 17 | `RoleStatePanel` | `0x210` | `arg:ResetContainerState` | 4 | other:Camera |
| 18 | `RoleStatePanel` | `0x340` | `arg:ResetContainerState` | 4 | other:BINK |
| 19 | `RoleStatePanel` | `0x3d8` | `arg:ResetContainerState` | None | other:CCBUIPanel |
| 20 | `RoleStatePanel` | `0x470` | `arg:ResetContainerState` | 4 | own |
| 5 | `UI3DModelNode` | `0x64` | `arg:gbDynVertBuf::RenderGeomQuad` | 4 | none |
| 7 | `UI3DModelNode` | `0xec` | `arg:gbRefObject::Release` | 4 | other:RoleSystem |
| 2 | `CCBUIPanel` | `0x168` | `arg:ResetContainerState` | 4 | none |
| 6 | `RenderTarget` | `0xbc` | `arg:UIFrameContainer` | 4 | none |
| 13 | `CCBRoleState` | `0x4fb8` | `arg:ResetContainerState` | 4 | own |
| 14 | `NPC` | `0x24` | `arg:fread` | None | none |
| 15 | `PAL3` | `0xf9c` | `arg:ScreenEffectRingNode::ResetFadeState` | 4 | own |

## §3 A 级缺口（不冒充证据）

- **无归属机器码 4 包**（#6 RenderTarget 0xbc、#15 PAL3 0xf9c 等）：`attribute_offset` 只按 `[reg+off]` 形态匹配，未覆盖基址经寄存器传递的站点；这 4 包的对象来源已由 decomp 行给出，但机器码站点需用 IDA xref 或函数容器反查补。
- **只撞别类 7 包**：命中站点 owner 不是本类（如 #6 的 0x4204f5 落在 RoleSystem 区、#15 的 0x47c1e8 落在 UITitle_JDHY），只能作偏移形态旁证，不能当 A 级；复核时须先证该函数确属本类，否则按「同偏移跨类复用」处理。
- **宽度未判定 2 包**（#6、#15）：decomp 行是数组/子对象指针运算（`this[1059]`、`&g_PAL3.m_nTodo_F9C+65`），不能直接读字段宽度；需 A 级看 `mov/lea` 的操作数宽度后再定。
- 结论：本包**没有把任何一包抬到 A 级**；它给的是「复核者能直接开查」的入口与反例清单。

## §4 Top20 排序键（与 #137 一致）

`expected_value`（tier_base×width_factor×泛化方向 0.80）→ `direction_specific` → `function_count` → cls/offset。期望值是先验折算（非实测命中率），复核时应按实际 A 级通过数回填。

## §5 复现与边界

```bash
# 重建 JSON（脚本在 /tmp，逻辑与本文件 §0–§4 一致）
python3 /tmp/t138/build2.py
# 只读核对
python3 - <<'PY'
import json;d=json.load(open("data/status/naming_top20_packets_20261201.json"));print(len(d["packets"]))
PY
```
- `data/annotations/structs` 仅 `M UIButton.json`（#123 遗留，非本卡）；未跑管线；未 git commit。
- JSON：`data/status/naming_top20_packets_20261201.json`，20 包，36,135B / 912 行，sha256 `327745426fe2bde0e5a302960bd50463a274be024dafcfc804b1f75453cc3ff5`。
