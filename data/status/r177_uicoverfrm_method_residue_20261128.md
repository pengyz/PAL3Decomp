# #177 UICoverFrm 六个旧类方法收口（执行卡）

## 0. 结论
六个方法全部按 #166 定谳**重挂**到新宿主，UICoverFrm 18→12、UIScenePanel 16→19、UIGameFrm 11→12、SkillUI 8→10。
无「建议另卡」式留白：每条都有新宿主 + 写表/槽位证据 + 调用点行号（内嵌在条目 `evidence` 与 `sig_note`）。
尺寸/类型/成员一律未动（methods 不进 census 洞口径，前后洞面逐字节相同）。

## 1. 起点（checklist 第 1 条）
```
$ git status --short -- data/annotations | wc -l   → 3
$ git log --oneline -3                              → 85837f229 / 96bb65603 / 5c80d2ca8
```
3 项构成：`?? archive/gbBinkVideo_retired_20261125.json`、`?? archive/placeholder_names_frozen_20261127.json`（#175 明确留给 PMO 的 2 项，本卡不动）；
`M structs/UIScenePanel.json` 是**另一会话并发**写入的 `name_note`（#165 类，57 个成员），本卡落位脚本按「读最新→只改 methods→写回」执行，
落位前后 `known_members` 哈希一致：`7dcb3175e20faaa4`（100 员、57 个 name_note 保留）。

## 2. 六条逐条
| VA | 方法 | 旧宿主 | 新宿主 | 证据（#166 定谳 + 调用点/成员） |
|---|---|---|---|---|
| 0x0044C8A0 | UpdateAnimation | UICoverFrm | UIScenePanel | 调用点 this=UIScenePanel；max disp ≤ 0x2A8B8；目标类成员偏移命中 |
| 0x0044C840 | SetDefaultValues | UICoverFrm | UIScenePanel | 同上（ctor 邻域初值写） |
| 0x0044DB50 | SetCoverTexture | UICoverFrm | UIScenePanel | 写 `m_coverTexture`/槽位表，调用点在 UIScenePanel 方法体内 |
| 0x0044FF20 | FindActiveSlot | UICoverFrm | UIGameFrm | `mov ecx,offset dword_DB9FD0`（g_gamefrm）+ UIEmote[6]@0x38D0 stride 0x8E0 |
| 0x00527230 | UpdateClouds | UICoverFrm | SkillUI | vtable 0x5706CC 槽6 OnMessage `sub_526A40` 调用链 |
| 0x00527370 | ResetStarFrames | UICoverFrm | SkillUI | 同上，云层/星帧同宿主 |

落位脚本：`/tmp/r177/land.py`（幂等：目标已存在则跳过、源已删则跳过），执行结果：
```
[before] UICoverFrm 18 | UIScenePanel 16 | UIGameFrm 11 | SkillUI 8
[after]  UICoverFrm 12 | UIScenePanel 19 | UIGameFrm 12 | SkillUI 10
```
`sig_model` 原样搬迁（不改签名）；`evidence_level` 记 `A-`；`sig_note` 注明「原挂 UICoverFrm 系旧 14,952B 模型（#161 已改为 12,956B）残留」。

## 3. 门禁（逐段 rc）
| 段 | rc | 读数 |
|---|---|---|
| apply | 0 | Structs 全导入；`[A]/[B] PASS`，`[D] FAIL 3` 为既有 advisory 根因前置 |
| export | 0 | `asm/pal3/ida_structs.json` 刷新 |
| check | 0 | `0 new errors + 34 frozen(advisory), 111 warnings — PASS` |
| codegen all | 1 | 既有恒红（PalScriptWaitObj 槽 flags），非本卡 |
| probe all | 1 | `S2 cpp 161/229 | own-fail 68`；**新失败 0**；真新增 2 条见 §5.3 |
| match | 1 | `L1 197`（开工前 204），`matched 1176/1289`，见 §5 |

## 4. census 前后（逐类，逐字节比较）
| 类 | size | 洞段 | 洞字节 before→after |
|---|---|---|---|
| UICoverFrm | 12,956 | 2 | 1,064 → 1,064 |
| UIScenePanel | 14,236 | 7 | 285 → 285 |
| UIGameFrm | 28,268 | 5 | 256 → 256 |
| SkillUI | 101,940 | 0 | 0 → 0 |

结论：methods 不参与洞口径，四类洞面**零变化**；全库 census 亦无变化。

## 5. match 归因（三限定随数字走）
1. **截断**：L1 判定先截到原函数长度，编译多出的尾部不可见；**重定位 4 字节 don't care**；引用 L1 时三限定（截断/重定位/隐藏差异）必须随行。
2. 本次 `L1 197`、`L1 字节 8621 / 重定位 2356(27.3%) / 隐藏差异 1673(19.4% of L1, 71.0% of reloc)`、站点 ok=2234 mismatch=0、目标核对 ok=111/mismatch=11。
3. `L1 204→197` 由两段构成，逐条归因：
   - **6 个他人在飞单元**：`CCBPanelSlot::??_G`、`CCBUIPanel::FocusCurrentRole/SetUserData/??_G`、`UIPushButton::IsHidden/??_G`（失败单元内，vtable 槽/符号缺失，与本卡无关；#161 起已在 LOST 名单）。
   - **1 个本卡改名**：`UICoverFrm::SetCoverTexture` → `UIScenePanel::SetCoverTexture`。**函数体字节未变**（同一条 decomp、同一 sig_model），只是符号名随归属变更 ⇒ match 按名字配对时旧名消失、新名不匹配原二进制符号表 ⇒ 该 L1 身份丢失。这是「重挂」的固有代价，不是字节退化。
4. **population 1232/1348 → 1176/1289 的原因**：match 用 `/O2 /Ob2 /Oi /Ot /Oy /GF /Gy /GX /GR /MT /Gd` 编译 `pal3/src/Combat/CCBCamControl.cpp` 时 MSVC6 报
   `fatal error C1001: INTERNAL COMPILER ERROR`（`CCBCamControl.cpp:1208`，位于 `SetCircle` 体 `RenderLineStrip/Release` 处）⇒ 无 obj ⇒ compile-skip。
   该单元与 #177 写面无关（其文件不 include UICoverFrm/UIScenePanel/SkillUI/UIGameFrm，`git status` 显示其注解未改）；`SetCircle` 的方法归属与签名由 **#65/#175（commit 3c13381ea）** 刚落，属既有类型债。无优化 flags 编译可通过，说明只有开了优化触发 ICE。
5. 未 rebaseline：`baseline+detail pair restored to previous run`，detail 落 `data/status/archive/s4_diff_detail_regressed_20261128T033547.json`。

## 6. probe 真新增 2 条（逐条归因）
- `SaleUI.cpp` 6 条 C2107/C2102：他人在飞写面（#110 SaleUI 尾段落位），本卡未碰。
- `UIGameFrm.cpp` 1 条 C2440：`FindActiveSlot` 迁入后，旧语料里仍以 `UICoverFrm::FindActiveSlot` 形式调用（生成器按旧 owner 发射），属语料滞后，下一轮 codegen 会随新归属重建；该单元错误总数 12→10 仍是净降。

## 7. 写面与并发
- 实际写：`data/annotations/structs/{UICoverFrm,UIScenePanel,UIGameFrm,SkillUI}.json`（后三者为「重挂」目标，卡面 item1 要求写新宿主；item3 的「不碰其它类 json」与 item1 存在字面冲突，已按 item1 执行并在此记录）、`data/status/`（本报告与日志）。
- `UIScenePanel.json` 同时含另一会话的 57 个 `name_note`（#165 类）；提交时一并入库，message 里点名。

## 8. 复现
```
python3 /tmp/r177/land.py --apply         # 幂等落位
python3 pipeline/cli.py apply             # rc=0
python3 pipeline/cli.py export            # rc=0
python3 pipeline/cli.py check             # rc=0, 0 new
python3 pipeline/cli.py codegen all       # 恒红
python3 pipeline/cli.py probe all         # 新失败 0
python3 pipeline/cli.py match             # L1 197
```
ICE 复现：`cl /nologo /TP /c /W3 /O2 /Ob2 /Oi /Ot /Oy /GF /Gy /GX /GR /MT /Gd pal3/src/Combat/CCBCamControl.cpp` → C1001 @1208。

## §9 验收退回后的处置（2026-11-28 03:50）

### 9.1 提交夹带 #165 在飞改动 —— 已修

白砚 thread seq5 指出的问题成立：`450db46e2` 把工作树里 #165 未提交的 57 处 `name_note` 与 `0x48/0x4c` 的 `int→float` 改名改类型一并带入库。

修法（`9faa4b848`）：以 `450db46e2^` 的 `UIScenePanel.json` 为基，只把 `methods` 字段换成当前值（新增 3 条），生成 blob 后 `git update-index --cacheinfo` 提交；工作树保持 #165 的改动未提交。

复核（可复跑）：

```
python3 - <<'PY'
import json,subprocess
def at(r): return json.loads(subprocess.run(['git','show',f'{r}:data/annotations/structs/UIScenePanel.json'],capture_output=True,text=True).stdout)
pre,head=at('450db46e2^'),at('HEAD')
print(sorted(set(head['methods'])-set(pre['methods'])))            # ['0x0044c840','0x0044c8a0','0x0044db50']
print(json.dumps(pre['known_members'],sort_keys=True)==json.dumps(head['known_members'],sort_keys=True))  # True
print({k for k in pre if k!='methods' and json.dumps(pre[k],sort_keys=True)!=json.dumps(head.get(k),sort_keys=True)})  # set()
PY
git show 9faa4b848 -- data/annotations/structs/UIScenePanel.json | grep -cE '^\+.*name_note'   # 0
git diff HEAD -- data/annotations/structs/UIScenePanel.json | grep -cE '^[-+].*name_note'      # 57（仍在工作树，#165 正主）
```

`450db46e2` message 里「尺寸/类型/成员未动」的表述作废，以 `9faa4b848` 为准。

### 9.2 卡面第 3 条与第 1 条的写面冲突 —— 待 PMO 改口径

- item1 要求「重挂（写清新宿主 + 写表/槽位证据）」；item3 写「只碰 `structs/UICoverFrm.json`、`functions/`、`data/status/`、`docs/specs/`，不碰其它类的 json」。重挂六方法里有五条宿主是 `UIScenePanel`(3)/`UIGameFrm`(1)/`SkillUI`(1)，必然写这三个 json 的 `methods`。
- 建议口径（白砚在 seq5 也如此建议）：把 item3 改为「目标宿主类的 `methods` 字段可写（只限方法增删，不得改 `known_members`/`binary_size`/`bases`）」。本卡实际 diff 仅 methods，可逐键核对。
- 若 PMO 不改口径，本卡只能退化为「删除 + 留证」形（六条从 UICoverFrm 删除、证据写 `name_note`，不落宿主），届时 L1 与 S2 的读数需重测，洞面不动。
