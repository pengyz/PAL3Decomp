# R7-T2 MainPropUI 洞区落位（#61）

日期：2026-11-27 · 任务：`tsk_01M8CRAMT4RK5QTZ222V05` · 写面：`data/annotations/structs/MainPropUI.json`、`data/annotations/functions/`、`data/status/`、`docs/specs/`

## 0 结论

> rev5（2026-11-27 05:58）：按 checklist 自查完成两处补正——16 个数字后缀/尺寸编码成员改 `m_unk_<offset>` 留白形、MainPropUI 显式零洞快照落档；门禁读数见 §4（check 0 new PASS、match L1 192 稳定/无 LOST、未 rebaseline）。

1. **尺寸定谳：binary_size = 219,984 = 0x35B50**（原值未变，但本次用三证复核：`push 35B50h` 全镜像唯一、`call sub_4909F0` 唯一、ctor 建链求和 `0x35A1C+308` 精确等于该值）。
2. **落位：80 员 → 36 员**（+193/−455 行；含后续 bases 修正）。成员从 `0x48`（base_size 72）到 `0x35B50` 首尾相接、无洞、无重叠；每员 `source` 带 ctor 偏移/指令或 #51 段号。
3. **共用层按 #51 §4 处理**：段 7–12 是运行期由 `sub_491630` 灌入的页签栏（3×152 容器 + 9×344 页签 + 152 Effect 页签 + 16B 状态），整块建 `m_sharedTabBarBlock unsigned char[3720]`，**不拆成 MainPropUI 私有成员**。
4. **基类归属被纠正**：独立复核用 ctor 直调 + 槽位 + dtor 链三证否定原 `bases=[UIFrameWnd@0]` 与 `vtables[0].base="UIBigMap"`，改为 **`UIListBox@0`**（base_size 72 不变），并落 `data/status/bases_adjudications.json`（C11 门禁要求）。
5. **census：16,896B → 0B**（该类已不在 v3 洞清单；全库 802,176→785,280B，差正好 16,896B）。
6. **门禁**：`check` = 0 new + 34 frozen(advisory) / 163 warnings PASS（改 bases 后；落位版为 0 new/111 warnings PASS）；`loop` apply rc=0、export rc=0、codegen rc=1（已知恒红）、probe rc=1（早停，S2 159/230）；`match` 单独 rc=0，L1 192→190 但 **L1+semantic 205→205**，棘轮判定「寄存器分配迁移（非真退步），维持基线」，**未 rebaseline**。
7. 本卡单元 `pal3/src/Misc/MainPropUI.cpp` 错误 **5→4**（改善 1 条）；剩余 4 条为既有 codegen 族（3×C2109 常量当下标 + 1×C2065 `SceneMgr_FormatStatusCaption` 缺声明），不属本卡写面。

## 1 尺寸三证

| # | 证据 | 位置 |
|---|---|---|
| 1 | `push $0x35b50` 全镜像唯一 | `original/PAL3.exe.asm:240512`；objdump 唯一站点 `0x4A45ED`，其前 `call ??2@YAPAXI@Z`（operator new）、其后 `mov %eax,0x2afbc(%esi)` + `call 0x4909F0` |
| 2 | 真 ctor `sub_4909F0`，唯一调用点 | `asm:240522`（另一处写表在工厂分支） |
| 3 | ctor 建链末端求和 | 末成员 `lea 0x35A1C,%ecx; call 0x439030`（308B）⇒ `0x35A1C+0x134=0x35B50`；ctor 内最大 this 位移即 `0x35A1C` |

类型尺寸（由被调 ctor 写面/表定）：UIParticle 584、UIButton 344、UIFrameContainer 152、UIRoleDialog 1368、UI3DCtrl 308（名字见 §6 交叉线）、UIFrameWnd 72、UIListBox 72。

## 2 落位表（36 员，按偏移）

| 偏移 | 名称 | 类型 | 等级 | 证据锚 |
|---|---|---|---|---|
| 0x48 | `rc` | tagRECT | A- | 段2 首 16B |
| 0x58 / 0x5c | `m_nBkWndX` / `m_nBkWndY` | int | A | ctor+0xA5/+0xAC `mov dword [esi+58h],320h` / `[5Ch]=258h` |
| 0x60 | `m_unk_0x60` | uchar[264] | C | 段2 余量；旧 m_nListIdx/m_szListBuf 起点与 ctor 冲突不沿用 |
| 0x168 | `m_pageFlags` | uchar[24] | A- | ctor+0xB3–0xC0；`[178h]=7` |
| 0x180/0x218/0x2B0 | `m_unk_0x180` / `m_unk_0x218` / `m_unk_0x2B0` | UIFrameContainer | A- | 三次 `call sub_4422E0`；名字留白 |
| 0x348 | `m_sharedTabBarBlock` | uchar[3720] | A | #51 §4 共用层整块（到 0x11D0） |
| 0x11D0 / 0x1268 | `m_unk_0x11D0` / `m_unk_0x1268` | UIFrameContainer | A- | 两次 `call sub_4422E0`；名字留白（语料零语义访问，见 §4 命名修订） |
| 0x1300 | `m_particlePoolUpdateByMode` | UIParticle[128] | A- | `??_L(0x248,0x80)`；Render 传 Apply 模式 0Bh |
| 0x13700 | `m_particlePoolLoadLibrary` | UIParticle[128] | A- | `??_L(0x248,0x80)`；Render 传 Apply 模式 0Ah |
| 0x25B00 | `m_unk_0x25B00` | uchar[140] | C | ctor 不构造，仅收尾清零 12B |
| 0x25B8C | `m_pageRecords` | uchar[49916] | B | `??_L(0x26FC,5)` = 5×9980B=49,900B，另 16B 未构造 tail |
| 0x31E88 | `m_unk_0x31E88` | UIFrameContainer[5] | A- | 5×0x98 lea/call；名字留白（原 m_frame152_grp2） |
| 0x32180 | `m_unk_0x32180` | uchar[16] | C | 段19 未构造 |
| 0x32190 | `m_slotRecords` | uchar[4260] | B | 循环 5×0x354（lstrcpyA×4 + rep stosd 12 dword） |
| 0x33234 | `m_roleDialog` | UIRoleDialog | A | `call sub_4A12F0` |
| 0x3378C | `m_unk_0x3378C` | UIButton[5] | A- | `??_L(0x158,5)`；名字留白 |
| 0x33E44 | `m_unk_0x33E44` | UIFrameContainer[6] | A- | 6×0x98；名字留白 |
| 0x341D4 | `m_unk_0x341D4` | uchar[16] | C | 段24 未构造 |
| 0x341E4 | `m_unk_0x341E4` | UIButton[5] | A- | `??_L(0x158,5)`；名字留白 |
| 0x3489C | `m_gaugeIndex` | int | A- | `[3489Ch]=-1` |
| 0x348A0 | `m_unk_0x348A0` | uchar[84] | B- | `call sub_43D830`（类名交叉线，见 §6）；名字留白（原 m_ctrl84） |
| 0x348F4 | `m_unk_0x348F4` | UIFrameContainer | A- | `call sub_4422E0`；名字留白 |
| 0x3498C | `m_unk_0x3498C` | UIFrameContainer[12] | A- | `??_L(0x98,0xC)`；名字留白 |
| 0x350AC | `m_unk_0x350AC` | UIFrameContainer | A- | `call sub_4422E0`；名字留白 |
| 0x35144 | `m_itemList` | uchar[1208] | A- | `call sub_43DFC0`（列表控件，类未登记注解） |
| 0x355FC | `m_listIndex` | int | B- | `[355FCh]=-1` |
| 0x35600 | `m_unk_0x35600` | uchar[16] | C | 段32 尾 16B 未构造 |
| 0x35610/0x35768/0x358C0 | `m_unk_0x35610` / `m_unk_0x35768` / `m_unk_0x358C0` | UIButton | A- | 三次 `call sub_43A770`；名字留白 |
| 0x35A18 | `m_scaleIndex` | int | A- | `[35A18h]=-1` |
| 0x35A1C | `m_scaleCtrl` | UI3DCtrl | A- | `call sub_439030`，308B 至 sizeof |

无证据区段（保留 C 级不透明块，未编造命名）：`0x60+264`、`0x25B00+140`、`0x32180+16`、`0x341D4+16`、`0x35600+16`；另有 `0x25B8C` 的 16B tail 与 `0x355FC+4` 后的 16B 未构造区（已并入相邻成员或标注）。

## 3 与 #51 清单对账

- #51 §2 的 37 行为**段**（含 14 个 gap 段与 4 个基类/头段）；本卡按 ctor 实测把段映射为 36 个 member：gap 段作为成员内部对齐余量（如 `0x60+264` 含 0x1F0 等旧 8B 假缝），对象段按类型落位；段长总和 219,984 与成员求和一致（脚本自校验）。
- 共用层段 7–12 按 §4 整块保留，不私有化。
- #51 §7 的旧注解冲突成员（`m_btnPar UIParticle[16][7]`、`m_Role p_RoleState[5]`、`m_Dlg MUIDialog`、21 个旧 8B 假洞）全部随整体替换消失。
- 尾段 `0x33D1C–0x35B50` 旧注解无 owner：现由 `0x33234/0x3378C/0x33E44/0x341E4/0x3489C…0x35A1C` 覆盖闭合。

## 4 门禁读数（本卡实跑，rev5 = 命名修订后）

| 阶段 | rc | 耗时 | 备注 |
|---|---|---|---|
| apply | 0 | 18.4s | IDB `[*] Done. Database saved.`（改名后重跑） |
| export | 0 | 139.9s | `asm/pal3/ida_structs.json` 重生成 |
| codegen | 1 | 175.1s | 已知恒红（TOLERATED） |
| probe | 1 | 87.7s | 早停；S2 **159/230** |
| match（单独） | 0 | — | 见下 |

- `regression_detector --check --report`（rev5）：新失败 0；真新增 6 条全在 `pal3/src/Misc/SaleUI.cpp`（C2107×4 + C2102×2，L755/756/9268，既有 codegen 族，#9 在途）；本卡单元 `MainPropUI.cpp` **5→4**；同时 `PropUI.cpp 4→1`、`UIGameFrm.cpp 12→9`、`UITitle_JDHY.cpp 6→1`、`RoleStatePanel.cpp` 已修复。日志 `data/status/archive/r7_t2_mainpropui_regression_rev5_20261127.log`。
- `match`（rev5，`data/status/archive/r7_t2_mainpropui_match_rev5_20261127.log`）：`matched 1154/1265 | L1 192 | partial 826 | compile-skip 0 | unresolved-synth 136`；`[metric] L1 字节 8317 | 重定位覆盖 2320(27.9%) | 隐藏差异 1653(19.9% L1 / 71.2% reloc)`；棘轮 `previous 192 → current 192`、`semantic 13→13`、`L1+semantic 205→205`、population `1154/1265` 稳定、coverage 94→94；**无 LOST、未执行 `--rebaseline`**。
- L1 逐单元：`pal3/src/Misc/UICaption.cpp` L1=1、`pal3/src/Misc/PalScriptIdleObj.cpp` L1=1（相对 rev3 的 0/0 各 +1，rev4 已恢复）；其余 157 个可比单元无下降；`MainPropUI.cpp` 不在可比域（无基线行），不把 L1 计入本卡贡献。
- census：before（HEAD 版注解 + v3 内存重算）`80 员 / 16,896B / 34 洞`；after 全库 `199 类 / 785,280B`（扣除 16,896B 精确），**MainPropUI 显式 0 洞**：`data/status/archive/struct_holes_after_mainpropui_explicit_20261127.json` = `holes:[] hole_bytes:0 total_holes:0`（注：`census_struct_holes.census_class` 对零洞类返回 None、工具不列该类，故此条目为同 v3 口径内存重算后的显式落档；字段含义与文件内其他条目一致）。
- **rev5 命名修订（16 员）**：rev3 有 16 个成员沿用 #51 拟用名的数字后缀/尺寸编码——`m_frame152_0/1/2/3`、`m_frame152_grp2/3/4`、`m_btn344_grp3/grp4`、`m_btn344_5/6/7`、`m_topFrame0/1/2`、`m_ctrl84`。这些偏移在 `asm/pal3/decomp/MainPropUI_*.json` 中零语义访问（`grep -l` 逐个 0 命中），按卡面「证不出留白」改为 `m_unk_<offset>`（0x180/0x218/0x2B0/0x11D0/0x1268/0x31E88/0x3378C/0x33E44/0x341E4/0x348F4/0x348A0/0x3498C/0x350AC/0x35610/0x35768/0x358C0），每员 source 追加「命名修订：原拟用名含数字后缀/尺寸编码，按验收口径改留白形，类型与证据不变」。类型与证据等级不变，落位脚本同步（干跑 `old=36 new=36 sum=219984 added=0 removed=0`）。改名后须 apply→export 再 check（否则报 N13a 字段契约断），实测 `check` 0 new PASS。

## 5 独立对抗复核与处置

只读复核（workflow 单 agent，未复用本卡脚本）verdict **pass_with_fixes**：

| 主张 | 结论 | 处置 |
|---|---|---|
| A 尺寸 0x35B50 三证 | pass | — |
| B 14 处边界/类型 | pass | 措辞修正：`0x25B8C` 写「5×0x26FC=49,900B + 16B tail」（不写 49,916B 已闭合） |
| C 36 员首尾相接 | pass | — |
| D 两池命名 | pass | 命名依据写进 source：Render 传 Apply 模式 0Bh/0Ah → switch case11/case10 → UpdateByMode/LoadLibrary（名字本身来自 UIParticle 注解，属推断级，已在 source 限定） |
| E 归属/遗留 | **fail** | ①bases 改 `UIListBox@0`、`vtables[0].base` 改 `UIListBox`，落 `bases_adjudications.json`；②报告不得把 PropUI 的 12 旧成员/9 m_unk 混作 MainPropUI（本报告已按此写）；③不以 census 当独立证据（census 为本轮派生产物，仅作一致性观察）；④`m_scaleCtrl` 加 `name_note` 说明 UI3DCtrl/UIProgressBar 交叉线，不标 verified；⑤`0x348A0`（原 m_ctrl84）source 记 0x43D830 在 decomp 名为 `UI3DCtrl::UI3DCtrl`，同样待交叉线裁决 |

修正后重跑：`check` 0 new PASS → `loop`（apply/export 均 rc=0）→ `match` rc=0（见 §4）。

## 6 遗留与边界

1. **UI3DCtrl / UIProgressBar 交叉线（存量债）**：`UIProgressBar.json` 把 ctor 记 0x439030/表 0x56AC20，`UI3DCtrl.json` 记 0x43D830/表 0x56ACFC/308B；两处 ctor 写面都与 UI3DCtrl 成员表吻合。本卡按写面尺寸落位（308B/84B），类名不标 verified，建议另开裁决卡。
2. **bases 门禁**：`check_annotations` 的 vtable/inheritance 子检不校验 `bases` 与 `vtables[].base` 一致性（复核指出的盲区），本次靠人工复核纠正；已在 `bases_adjudications.json` 留证。
3. `m_sharedTabBarBlock` 是共用层整块视图：不声称其内部 3 容器/9 页签/Effect 页签属于 MainPropUI，运行期由 `sub_491630` 灌入（#51 §4）。
4. 本卡单元 `MainPropUI.cpp` 剩余 4 条编译错误：3×C2109（`0x118` 常量当下标，PropUI/UITitle_JDHY 同族 codegen 缺陷）+ 1×C2065（`SceneMgr_FormatStatusCaption` 缺声明，属别卡注解缺口），不在本卡写面。

## 7 证据台账

- `ev_0025`（A/open）MainPropUI 尺寸与落位（三证 + 逐段闭合 + census 16,896→0）。
- `ev_0026`（A/open）MainPropUI 基类归属（ctor 直调 + 槽位 + dtor 链三证 ⇒ UIListBox）。
- `ev_0027`（A/open）rev4 命名留白（11 员数字后缀→m_unk_<offset>，零语义访问证据）与显式零洞快照；含 check/match rev4 读数指针。
- `ev_0028`（A/open）rev5 命名留白扩至 16 员（+m_topFrame0/1/2、m_frame152_grp2、m_ctrl84）与 rev5 门禁读数（L1 192 稳定、无 LOST、未 rebaseline）。

## 8 复现命令

```bash
cd /home/peng/workspace/PAL3Decomp
python3 data/status/archive/r7_t2_mainpropui_placement_20261127.py          # 干跑：old/new/sum 自校验
python3 tools/census_struct_holes.py                                       # 该类应不在清单
python3 pipeline/cli.py check                                              # 0 new PASS
python3 pipeline/cli.py loop                                               # apply/export rc0；codegen 恒红；probe 早停
python3 pipeline/cli.py match                                              # L1/semantic/population 读数
python3 tools/regression_detector.py --check --report                      # 外部红归因
# 尺寸与边界抽查
objdump -d --start-address=0x4A45C0 --stop-address=0x4A45F5 original/PAL3.exe   # push 35B50
objdump -d --start-address=0x4909F0 --stop-address=0x490F00 original/PAL3.exe   # ctor 建链
objdump -d --start-address=0x4915E0 --stop-address=0x491630 original/PAL3.exe   # 析构尾调 ~UIListBox
objdump -s --start-address=0x56D618 --stop-address=0x56D638 original/PAL3.exe   # 己表槽位
```

## 9 边界自证

- 本卡只改 `data/annotations/structs/MainPropUI.json`（+ `data/status/bases_adjudications.json` 一条裁决、`data/status/` census/日志归档、本报告）；`data/annotations/functions/` 未改；未碰 `SaleUI.json`。
- 未修改基线文件、未执行 `--rebaseline`；`s4_baseline.json` 的 rows 刷新为 match 默认行为，棘轮结论已按日志原文引。
- 归档：`data/status/archive/r7_t2_mainpropui_{loop,match,check}_20261127.log`、`struct_holes_{before,after}_mainpropui_20261127.json`、`probe_census_after_mainpropui_20261127.json`、落位脚本。
