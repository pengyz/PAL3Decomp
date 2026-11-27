# R7-T3：SwordUI 洞区落位（#75）

- 任务：`tsk_01M8CXK4ES1MCFFK04BMER`（R7-T3，SwordUI 402,824B）
- 依据：#69 落位 oracle（`docs/audit/2026-11-27-swordui-landing-oracle.md`）、#60 定名与改动包、#63/#65 相关勘误
- 口径说明：#72 六列清单**没有 SwordUI 小节**（`grep -n "SwordUI" docs/audit/2026-11-27-r7-placement-exec-plans.md` = 0 命中），故本卡以 #69 §2 ctor 39 段 + §4 洞面表为逐段清单；卡面 checklist 的「按 #72」按此口径执行，差异已在此写明。

## 0 结论

1. 尺寸定谳 **402,824 = 0x62588**（三证，见 §1），注解 `binary_size` 由 388,952 改正。
2. 基类定谳 **UIListBox@0**（ctor 首调 + 己表 slot3 与基类相同），`vtables[0]=0x0056F29C` 7 槽齐。
3. 成员按 ctor 39 段重建：134 → **106 员**；`<0x5BA0` 头域/字段区保留，`>=0x5BA0` 全按 ctor 重排。
4. census 洞面 **12,700B / 46 段 → 536B / 8 段**（精确差 −12,164B）；全库 785,280 → **773,116B / 968 段**。
5. 门禁：`check` 0 new PASS；loop apply/export rc=0、codegen rc=1（已知恒红）、probe rc=1（既有）；`match` rc=0、**L1 193（≥189）**、无 LOST、未 rebaseline。
6. 遗留 1 项阻塞（档外）：ctor `0x004A6F10` 仍被 `data/annotations/structs/CCCTData.json:228` 误登记为 `CCCTData_6F10`（见 §6.1），本类暂不重复认领；需单开卡删该条后补 SwordUI ctor 条目。

## 1 尺寸三证（402,824 = 0x62588）

| # | 证据 | 实测 |
|---|------|------|
| 1 | 分配立即数唯一 | `objdump -d original/PAL3.exe` 全量 `push $0x62588` **仅 1 处**：VA `0x4A4651`（asm:240548），随后 `call 0x55353B`(operator new)，`call sub_4A6F10`（VA `0x4A467A`），`mov [esi+2AFC8h],eax`（VA `0x4A468C`）⇒ RoleStatePanel::Init 构造并持有 |
| 2 | ctor 建链闭合 | `sub_4A6F10`（0x4A6F10–0x4A7C3F）39 段 lea/call 全表见 §2；最高直接 store `[esi+5D8E8h]`（asm:245120），末对象 `m_Msg`(UIRoleDialog@0x62028, 0x558) 止于 `0x62580` |
| 3 | 尾段闭合 | `0x62580` 一个 dword（OnMessage 三写 asm:253364/253649/253794）+ `0x62584` 一字节（m_bHasWeapon，OnMessage 写 asm:253370/253375、Render 读 asm:252407）+ `0x62585..0x62587` 3B 对齐 = `0x62588` |
| 反证 | 旧值零命中 | `0x5EC28`(388952) 与 `0x62588` 之外无任何 `push` 立即数命中；注解旧值无分配证据 |

> 复核更正（已采纳）：`push` 与 `call ctor` 顺序是「先 call 0x4A6F10（0x4A467A）、后 store（0x4A468C）」；ctor 内**没有** `[esi+62584h]` 写点，0x62584 由 OnMessage 写。上述表述已按此修正。

## 2 四条改动包（已落盘）

| 字段 | 旧值 | 新值 | 证据 |
|------|------|------|------|
| `binary_size` | 388952 | **402824** | §1 三证 |
| `base_size` | 72 | 72（不变） | UIListBox 基类 72B，ctor 首调其 ctor |
| `bases` | `[UIFrameWnd@0]` | **`[UIListBox@0]`** | ctor `0x4A6F32 call 0x43DCD0`（其体 `0x43DCD3 call 0x445AA0`、`0x43DCD8 movl $0x56AD20,(%esi)`）；`0x56F29C` slot3=`0x43DE40` 与 UIListBox 相同（UIFrameWnd slot3=`0x445C10`）；裁决条 `data/status/bases_adjudications.json` |
| `vtables[0]` | null | **`0x0056F29C`** 7 槽 | ctor `0x4A76AE/0x4A7676` 族写表；槽 0=445E70(ShowClipped)/1=4AD140(Render)/2=4AD540(Update)/3=43DE40(HideAll)/4=445B90(Create)/5=4A7670(scalar dtor)/6=4ADC30(OnMessage) |

methods：Scene → SwordUI 迁入 4 个源函数（5 个二进制地址）：
- Render `0x004AD140`、Update `0x004AD540`、OnMessage `0x004ADC30`；
- `~SwordUI` 两产物：`0x004A7690` 完整形（定义源，`flags:["dtor"]`）+ `0x004A7670` deleting 伴生（`declaration_only:true`、`flags:["dtor","deleting"]`）。
- Scene.json 同步删除这 5 个地址（methods 40→35，`binary_size` 仍 493,156，另 0x78664 步长三重复核在 #69）。

RoleStatePanel：`0x2AFC8` 由 `void*` 改 `SwordUI *`、改名 `m_pSwordUI`，source 改为「分配点 + pointee 表 + 消费路径」三证（旧「类Y未名」文字已删）。

## 3 成员与洞面

- 成员 106（`data/annotations/structs/SwordUI.json`），每员 `source` 带 ctor/消费点 VA；证据等级分布：A 约 60、B/B- 约 35、C 约 10。
- 主要段落（全按 ctor lea 起点，交叉复核已逐项吻合）：
  - 容器 152B：`0x16C`(m_ljsNumber)、`0x5BA0` 5 个（m_FrameLine/m_TimeMoney/stp_BarL/M/R）、`0x6AB0` stp_Effect、`0x6B58`/`0x6BF0`（m_GameTime/m_GameMoney）、`0x2B514` 4 个、`0x2B9DC` 3 个、`0x2C3EC`×5、`0x2CD9C`×5、`0x2D094`×5、`0x5E0A4`/`0x5E13C`、`0x5E228`×5、`0x5E520`/`0x5EC40` 各 12、`0x60FC0`×3、`0x61198`；
  - 344B 未名族（表 0x56AC70，无类登记）：`0x5E98` 9 个（stp_State…stp_Exit + 2 未名）、0x2BBA4 m_Yjfx、0x2BD34×5 mb_Positive、0x2C6E4×5 mb_Lunar、0x2D390 mb_Test、0x5D378/0x5D4D0（m_PositiveBtn/m_LunarBtn）、0x5D9EC×5 m_Pushbtn、0x61294×6 m_aDlgButtons；
  - UIParticle 584：`0x6C88`/`0x19088` 各 128、`0x2D4E8`/`0x45438` 各 168；
  - UI3DCtrl 308：`0x2B774`/`0x2B8A8`（m_Sword/m_ljs3D）；
  - 1208B 未名族（表 0x56AD40=cls_43dfc0）：`0x5F360+1208*i` 六个（m_WeaponList/m_ClothList/m_HatList/m_ShoesList/m_AdornList/m_StuffList）；
  - UIRoleDialog 1368：`0x61AD0` m_Dlg、`0x62028` m_Msg；
  - 标量/小段：`0x204` int[2]、`0x224` FightSkill[28]（base 0x224/count 0x1C/stride 0x2F8）、`0x5544` m_wskillNum、`0x5548` 洞、`0x5550` m_IsMsg、`0x5551` uchar[3]、`0x5554` m_CtrlRole、`0x5558..0x555B` 四 flag、`0x555C` m_SelNum、`0x5560` m_CurPage、`0x6B48` m_EffectRc(tagRECT)、`0x2B488` tagRECT[8]、`0x2B508` uchar[8]、`0x2B510` int、`0x2D38C` m_bPerfectMode、`0x5D718` 556B m_PurgeEffect、`0x5D944`/`0x5D998`/`0x5E1D4`/`0x61230` 84B（类型落 byte[84]，UIFlexBar 类名未证）、`0x61AA4` m_bDlgState、`0x61AA8` 40B 未名记录、`0x62580` int、`0x62584` m_bHasWeapon、`0x62585` 3B 尾对齐。
- 洞面（census v3，`data/status/struct_holes_20261125.json` sha `9405a1cf…`，SwordUI 条目）：
  `{"size":402824,"members":106,"bases":1,"holes":[[0x4c,0x58,12],[0xa8,0x168,192],[0x5554,0x5559,5],[0x555c,0x5568,12],[0x2bcfc,0x2bd34,56],[0x2d38d,0x2d390,3],[0x45428,0x45438,16],[0x5d628,0x5d718,240]],"hole_bytes":536,"total_holes":8}`
  - 无构造归属 204B（`0x4C–0x58` 12B、`0xA8–0x168` 192B）在 ctor+全代码簇内零直接访问 ⇒ 留白，name_note 写「无构造归属，无写点/消费点，留白不编名」；
  - 其余 8 段为对齐间隙（5/12/56/3/16/240B）：均落在两个构造段之间、无 ctor 写点。
- before 快照：`data/status/archive/struct_holes_before_swordui_20261127.json`（`git show HEAD:data/annotations/structs/SwordUI.json` + 同 v3 口径内存重算）= `388952 / 134 员 / 12,700B / 46 洞`；after 快照 `data/status/archive/struct_holes_after_swordui_rev2_20261127.json`。

## 4 门禁读数（原文）

- `check`：`0 new errors + 35 frozen (advisory), 111 warnings — PASS`（EXIT=0）。
- `loop`（`data/status/archive/r7_t3_swordui_loop_rev2_20261127.log`）：`apply rc=0/20.6s · export rc=0/154.9s · codegen rc=1/196.7s（已知恒红 TOLERATED）· probe rc=1/101.0s`，`S2 159/230`。
- `regression_detector --check --report`：新失败 0；真新增 6 条全在 `pal3/src/Misc/SaleUI.cpp`（C2107×4+C2102×2，L755/756/9268，既有 codegen 族 #9 在途）；本卡单元 `swordui.cpp` 由失败转成功（消失 1），Scene.cpp 24→22。
- `match`（`data/status/archive/r7_t3_swordui_match_rev2_20261127.log`，rc=0）：
  `matched 1161/1272 symbols | L1 193 | partial 830 | unresolved-synth 138`；
  `[metric] L1 字节 8347 | 重定位覆盖字节 2328 (27.9%) | 隐藏差异 1657 (19.9% L1 / 71.2% reloc)`；
  `[L1 ratchet] previous 193 → current 193`、`semantic 13→13`、`L1+sem 206→206`、population/coverage 稳定、**无 LOST、未 rebaseline**；
  `SwordUI.cpp funcs=9 matched=6 L1=1`（`swordui.cpp` 单元首次进入可比域）。

## 5 独立对抗复核与处置

只读复核（workflow 单 agent，未给落位脚本；证据来自 objdump + asm 文本）verdict：**fail（初版）→ 修后复审判定见下**。已按清单逐条处置：

| # | 复核问题 | 处置 |
|---|----------|------|
| 1 | ctor `0x4A6F10` 仍登记在 CCCTData（阻塞） | **档外**：本类 methods 不重复认领（避免 CLAIM_GATE/N17 多认领）；`SwordUI.json.note` 记录阻塞与后续动作，报告 §6.1 列为需另开卡 |
| 2 | m_WSkill/m_wskillNum 晚 8B | 已改 `m_WSkill FightSkill[28]@0x224`（stride 0x2F8）、`m_wskillNum int@0x5544`；删除误落的 m_adornNum/m_defNum |
| 3 | m_GameTime/m_GameMoney 错 16B | 已改 `0x6B58`/`0x6BF0`，并补 `0x6B48 m_EffectRc tagRECT` |
| 4 | 缺 0x2B488 RECT[8]+flags+index 140B | 已补 `m_aSlotRects tagRECT[8]@0x2B488`、`m_aSlotFlags uchar[8]@0x2B508`、`m_nSlotIndex int@0x2B510` |
| 5 | 缺 0x2D38C / 0x61AA4 / 0x62580 / 0x5551-3 | 已补 `m_bPerfectMode`、`m_bDlgState`、`m_nTailState`、`m_unk_0x5551 uchar[3]` |
| 6 | 尺寸取证两条表述错 | 已按复核更正 §1 表格（顺序、最高写、0x62584 由 OnMessage 写） |
| 7 | RoleStatePanel 名/source 陈旧三重复 | 已改名 `m_pSwordUI`、source 重写为三证、删旧「类Y」文字 |
| 8 | Scene 陈旧提及 | 已清 |
| 9 | UIFlexBar 命名未证 | 四段 84B 改 `unsigned char[84]`，source 写「类名待证」 |

## 6 遗留与建议

**6.1（阻塞，档外）ctor 归属冲突**：`data/annotations/structs/CCCTData.json:228` 将 `0x004A6F10` 登记为 `CCCTData_6F10`（CCCTData 自身 ctor 在 `0x5058F0`），`:326` 把 402,824 映射「类Y」。现 apply 会按 CCCTData 的 this 反编译该 ctor。本卡不越界（写面不含 CCCTData.json），建议：
1) 单开卡删除 CCCTData 该条（及 402,824 映射）；
2) 在 SwordUI.methods 补 `0x004A6F10` ctor 条目（本卡已写好内容留档在本报告，删除后可一条命令恢复）；
3) 复跑 apply/export 后确认 `SwordUI.cpp` 出现 ctor。

**6.2 类名挂账**：344B（表 0x56AC70）、1208B（表 0x56AD40）、556B（无表）、40B（sub_40CC60）四族无已登记类名 ⇒ 按几何 byte 落位，source 已写「禁发明类名」，待表定谳卡处理。

**6.3 命名**：`m_unk_0x5548`、`m_unk_0x5551`、`m_unk_0x61AA8`、`m_unk_0x62585` 为留白形（无语义证据）；其余成员名来自 PDB 顺序/语料，已在 source 标明来源。

## 7 台账

- `ev_0029`：SwordUI 尺寸=402,824 三证（唯一 push 0x62588 / ctor 39 段闭合 / 尾段 0x62580+0x62584+3B）。
- `ev_0030`：SwordUI 基类=UIListBox（ctor 首调 0x43DCD0 + 己表 0x56F29C slot3=0x43DE40）。
- `ev_0031`：洞面 12,700B/46 段 → 536B/8 段（before/after 快照 + 精确差）。
- `ev_0032`：ctor 0x4A6F10 归属冲突（CCCTData 误登记）——open 阻塞项。

## 8 复现命令

```bash
python3 data/status/archive/r7_t3_swordui_placement_20261127.py            # 干跑
python3 data/status/archive/r7_t3_swordui_placement_20261127.py --apply    # 写盘（幂等）
python3 pipeline/cli.py check
APPLY_GATE_OFF=1 python3 pipeline/cli.py apply   # gate 仅用于档外 N13a/CCCTData 阻断
python3 pipeline/cli.py export
python3 pipeline/cli.py codegen all
python3 pipeline/cli.py probe all
python3 pipeline/cli.py match
python3 tools/census_struct_holes.py
objdump -d --start-address=0x4a6f10 --stop-address=0x4a7c40 original/PAL3.exe
```

## 9 QA 对照（6 项）

1. 四条改动包：§2（402,824 / base_size 72 / UIListBox@0 / 0x56F29C，均落盘，`check` 与 `bases_adjudications.json` 佐证）。
2. Scene 删 4 方法保 493,156：Scene.json `binary_size=493156`、methods 40→35（4 源 + 1 伴生地址迁出），SwordUI methods 由 1→5（RenderSword + Render/Update/OnMessage/~SwordUI 两产物）。
3. RoleStatePanel 0x2afc8 → `SwordUI *`：apply/export rc=0，`SwordUI.cpp` 首次进入可比域，无新失败。
4. 洞面实际读数：536B / 8 段（before 12,700B / 46 段，两份快照 SHA 见 §3）。
5. check 0 new；loop 四段 rc 与 match `[metric]` 原文见 §4；L1 193 ≥ 189。
6. 独立对抗复核结论与逐条处置见 §5。
