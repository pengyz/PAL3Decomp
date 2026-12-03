# 尺寸后缀型伪语义名全库扫描 + lint 判据草案（#367）
日期：2026-12-03　范围：`data/annotations/structs/*.json` 活跃 methods + `pal3/src` + `asm/pal3/decomp`（只读）。
## §0 结论
- 活跃 methods 3557 条，名字带 `_<数字/hex>` 后缀 **110** 条：**A 地址形后缀 54**、**B 短 hex/位面后缀 50**、**C 其它 2**、**D 源码/decomp 零引用（死名）4**。
- 判据：后缀 6 位以上 hex 且落在 `[0x1000,0x1000000)` 判「地址伪名」；4–5 位 hex 判「位面/折叠序号」，只 WARN；SDK 合法类型名（`D3DXFLOAT16`、`IMAGE_OPTIONAL_HEADER32`）与汇编宏（`A_/F_` 前缀）豁免。
- 不落地任何 lint 代码（本卡只读交付）。
## §1 扫描命令（可复跑）
```bash
python3 - <<'PY'
import json,glob,re,os
pat=re.compile(r"^(.*?)_([0-9A-Fa-f]{2,})$")
for f in glob.glob("data/annotations/structs/*.json"):
    d=json.load(open(f))
    for off,m in (d.get("methods") or {}).items():
        if pat.match(m.get("name") or ""): print(os.path.basename(f), off, m["name"])
PY
```
使用点计数：`pal3/src/**/*.cpp|*.h` 与 `asm/pal3/decomp/*.json` 的 `decompiled_c` 各自 `str.count(name)` 求和。
## §2 A 档（地址形后缀，54 条）
| 类 | 名字 | 后缀 | 源码命 | decomp 命 |
|---|---|---|---|---|
| CUtil | `CUtil_005230f0` | `005230f0` | 1 | 1 |
| CUtil | `sub_523B90` | `523B90` | 1 | 1 |
| OpenSceneFile | `OpenSceneFile_00401f40` | `00401f40` | 1 | 6 |
| UICursor | `_todo_541F13` | `541F13` | 1 | 0 |
| Actor | `_todo_004B72C0` | `004B72C0` | 1 | 1 |
| Actor | `_todo_00532A20` | `00532A20` | 1 | 1 |
| Actor | `_todo_004B73E0` | `004B73E0` | 1 | 1 |
| CEffSParticle | `UpdateFrame_4d4fc0` | `4d4fc0` | 1 | 0 |
| CEffgbParticle | `UpdateFrame_4c8bf0` | `4c8bf0` | 1 | 0 |
| CEffShock | `UpdateTasks_4D3DC0` | `4D3DC0` | 1 | 0 |
| CEffModel | `_todo_004D0C90` | `004D0C90` | 1 | 0 |
| RenderTargetNode | `GetBoundSphere_54210e` | `54210e` | 2 | 0 |
| WeatherEffectNode | `EnableShadow_542072` | `542072` | 1 | 0 |
| WeatherEffectNode | `GetAABBox_542078` | `542078` | 1 | 0 |
| WeatherEffectNode | `GetBoundSphere_54207e` | `54207e` | 1 | 0 |
| WeatherEffectNode | `Reset_542084` | `542084` | 1 | 0 |
| WeatherEffectNode | `Update_54208a` | `54208a` | 1 | 0 |
| WeatherEffectNode | `Attach_542090` | `542090` | 1 | 0 |
| WeatherEffectNode | `AttachSelf_542096` | `542096` | 1 | 0 |
| WeatherEffectNode | `RenderShadowVolume_54209c` | `54209c` | 1 | 0 |

（其余 34 条见 JSON，同字段）

## §3 B 档（短 hex/位面序号，50 条）
| 类 | 名字 | 后缀 | 源码命 | decomp 命 |
|---|---|---|---|---|
| CCBParabolaWindow | `OnMessage_b950` | `b950` | 1 | 2 |
| UICursor | `Update_1CC0` | `1CC0` | 1 | 30 |
| UICursor | `_todo_1DD9` | `1DD9` | 1 | 0 |
| UIFrameWnd | `Render_3950` | `3950` | 1 | 1 |
| Actor | `Method_DB10` | `DB10` | 1 | 1 |
| Actor | `Method_D390` | `D390` | 1 | 1 |
| CEffSParticle | `GetEditorTaskDescription_58d0` | `58d0` | 1 | 20 |
| Object | `slot_unk_1bb0` | `1bb0` | 1 | 0 |
| Object | `slot_unk_1b80` | `1b80` | 1 | 0 |
| CEffShock | `GetEditorTaskDescription_3280` | `3280` | 1 | 3 |
| UICaption | `_todo_0670` | `0670` | 1 | 0 |
| CCBPanelSlot | `Update_2ff0` | `2ff0` | 1 | 1 |
| CCBCamControl | `GetData_B720` | `B720` | 1 | 2 |
| CCBCamControl | `GetData_B8D0` | `B8D0` | 1 | 3 |
| LineupUI | `OnMessage_7bb0` | `7bb0` | 1 | 1 |
| Camera | `UpdateCameraLookAt_9930` | `9930` | 1 | 15 |
| CCBStage | `Create_be50` | `be50` | 1 | 2 |
| CCBStage | `GetTaskState_cc50` | `cc50` | 1 | 2 |
| CCBStage | `Update_C0A0` | `C0A0` | 1 | 2 |
| CCBStage | `DelTask_a8e0` | `a8e0` | 1 | 2 |

（其余 30 条见 JSON）

## §4 C/D 档
- C 其它 2 条：`CopyConstruct_1C`、`CopyConstruct_290`
- D 死名 4 条：`_todo_88B0`、`_todo_010000`、`~UICaption_450370`、`~UIListBox_004518e0`（源码与 decomp 零引用，删除前需再核 PDB/其它引用面）

## §5 lint 判据草案（只给规则，不写实现）
| 形态 | 判定 | 处置 |
|---|---|---|
| `Name_<6+ hex>` 且值∈[0x1000,0x1000000) | 地址伪名（A） | 报 ERROR，要求语义名或从 PDB/decomp 取名 |
| `Name_<4-5 hex>` | 位面/折叠序号（B） | 报 WARN，需 name_note 说明位面 |
| `tagFoo208` / `m_x208` | 尺寸后缀冒充类型名 | 报 ERROR（`CCBTaskSlot208` 已删，作反例） |
| `D3DXFLOAT16`/`IMAGE_OPTIONAL_HEADER32` | SDK 类型名 | 白名单豁免 |
| `A_AddVec3D`/`F_Sin` | 汇编宏/符号 | 白名单豁免（不是函数名） |

## §6 A′ 机制试验记录（落地用，本卡不做）
A′：IDA 侧对 sub_/nullsub_ 地址 Rename（ida_force_rename.json 强制表）→ apply(old_name=None) → export 生成 decomp → 回写 struct methods → check；不经重命名链以免产出 sub_ 名

试验：2026-12-03 18:5x 试验：36 名落地成功（65 处使用点），48B/194B/48B 三个字节等长候选未合并；18:53 clean 窗口后试验产物被回收，落地需另卡

## §7 边界
- 只读：未改生成器、未改 structs；lint 实现留给后续工具卡。
- 建议门禁接入点：`check_annotations.py` 的命名检查段（新增名命中 A 形态即硬错）。
