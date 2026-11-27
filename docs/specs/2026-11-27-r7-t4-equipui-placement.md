# R7-T4 EquipUI 洞区落位（266,260B / 39 段）

- 卡：`tsk_01M8CZFKJMZ0DGZ3PJNETF`（#82），writeScopes：`structs/EquipUI.json`、`data/annotations/functions/`、`data/status/`、`docs/specs/`
- 依据：#41 oracle（`docs/audit/2026-11-27-equipui-expectation-baseline.md`）、#43 语义（`docs/ui-inventory/2026-11-27-equipui-span-ui-semantics.md`）、#67 缺口（`docs/audit/2026-11-27-r7-gap-fills.md`）、#63 裁决（`docs/ui-inventory/2026-11-27-r7-conflict-adjudication.md`）、#77 控件表（`docs/ui-inventory/2026-11-27-equipui-checklist.md`）
- 落位脚本：`data/status/archive/r7_t4_equipui_placement_20261127.py`（干跑默认，`--apply` 幂等；自校验连续且 `sum=0x41014`）

## 0 结论

1. 尺寸 **266,260 = 0x41014** 三证一致（§1）；`binary_size` 原值已正确，本轮未改。
2. 成员 **23 → 55**：`<0x26C` 头域/字段区保留既有可引用名，`>=0x26C` 按 ctor 39 段重建；`0x45C–0x12E4` 共用层整块（#63 C8）。
3. 洞面 **15,960B / 7 段 → 0B / 0 段**；全库 773,116 → **757,156B / 961 洞**（差 15,960 精确）。
4. 方法表删 5 条错归属（#63 C3/C4），保留 `setSubTab2@0x49E840`；`vtables[0].base` UIWnd → **UIListBox**。
5. 门禁：`check` 0 new PASS；loop apply/export rc=0、codegen rc=1（恒红）、probe rc=1（既有）；`match` rc=0、**L1 193（≥189）**、无 LOST、未 rebaseline。
6. 独立只读复核 `pass_with_fixes`，4 条 P1（均为类型/注，非尺寸）已全部修正（§6）。

## 1 尺寸三证（266,260 = 0x41014）

| # | 证据 | 实测 |
|---|------|------|
| 1 | 分配立即数唯一 | `original/PAL3.exe.asm:240530 push 41014h`；全库 `grep -c 41014h` = **1** |
| 2 | 工厂槽闭合 | `L240540 call sub_498820` → `L240550 mov [esi+2AFC4h], eax`（六槽之一，EquipUI） |
| 3 | ctor 建链末端 | ctor `sub_498820` 最后构造 `L223859 lea edx,[esi+386E4h]` + `??_L(248h,3Ch)` → `0x386E4 + 0x3C×0x248 = 0x40FC4`，尾 RECT[5] 80B → `0x41014` |

## 2 成员表（55 员，按偏移）

`0x48 rc`(tagRECT)、`0x58 m_equipWndWidth`、`0x5c m_equipWndHeight`(800×600)、`0x60 m_nCurPage`、`0x64 m_unk_0x64`、`0x68 m_equipItemPathBuf`(char[232])、`0x150–0x174` 九个既有弱名、`0x178 m_EquipData`(st_Manager 244)、`0x26c m_unk_0x26c`(16)、`0x27c m_unk_0x27c`(int[4])、`0x28c m_unk_0x28c`(8)、`0x294/0x32c/0x3c4` 三 UIFrameContainer、`0x45c m_sharedTabBarBlock`(3720，共用层)、`0x12e4/0x137c` 两容器、`0x1414 m_par`/`0x13814 m_par2`(UIParticle[128])、`0x25c14 m_equipEffectState`(128)、`0x25c94 m_equipEffectTail`(int[3])、`0x25ca0 m_equipRoleDialog`(UIRoleDialog)、`0x261f8 m_equipRecords`(uchar[5][4892])、`0x2c184/0x2c21c/0x2c2b4` 容器、`0x2c34c m_unk_0x2c34c`(16 对齐)、`0x2c35c/0x2c3f4` 容器、`0x2c48c m_equipPageButtons`(uchar[6][344])、`0x2cc9c m_Pushbtn`(UIPushButton[6])、`0x2d26c` 容器、`0x2d304 m_equipFlexBar`(UIFlexBar 84)、`0x2d358` 容器、`0x2d3f0 m_Frames`(UIFrameContainer[12])、`0x2db10 m_equipDialogs`(uchar[6][1208])、`0x2f760 m_Player`(tagPlayerSet[5])、`0x2f864 m_equipSlotRects`(tagRECT[5])、`0x2f8b4 m_unk_0x2f8b4`(16)、`0x2f8c4 m_equipActionButtons`(uchar[3][344])、`0x2fccc m_equipSentinel`(-1)、`0x2fcd0 m_equipGauge`(UI3DCtrl)、`0x2fe04 m_par3`/`0x386e4 m_par4`(UIParticle[60])、`0x40fc4 m_equipParticleRects`(tagRECT[5])。

每员 `source` 带 ctor/dtor 指令地址或 #51/#77 段号；`evidence_level` 以 A/A- 为主，既有弱名保留 `unverified`。

## 3 三段缺口处置（#67）

| 缺口 | 处置 | 依据 |
|---|---|---|
| G1 `0x26C–0x1414`(4,520) | 40B 标量区 + 5×UIFrameContainer + 共用层整块 3,720B | #63 C8：共用层 14 件「本类不得命名」；合计 `0x26C+40+0x1C8+0xE88+0x130=0x1414` |
| G2 `UIRoleDialog@0x25CA0`(1,368) | 直接 typed 成员 + name_note（语义未证） | ctor `L223749/223751 sub_4A12F0`；dtor `sub_4A1410` |
| G3 `6×1208@0x2DB10` | `uchar[6][1208]` 二维元素数组（元素类 `cls_43dfc0` 未登记，不造名、不用 ProtectPanel 顶替） | ctor 六次 `sub_43DFC0`，步长 0x4B8；表 0x56AD40 |
| C6 `0x261F8` | 5×4892 元素数组（旧单块 24,460 去 byte 化） | `??_L(261F8,131Ch,5,sub_498C90,sub_498E60)` |
| C7 `0x2C48C` / `0x2F8C4` | 6×344 / 3×344 元素数组（元素表 0x56AC70 未登记 ⇒ 不写 UIButton） | `??_L(2C48C,158h,6,sub_43A770,...)`；表 0x56AC70 ≠ UIButton 0x56AD64 |

## 4 方法与基类（#63 C3/C4）

- 删：`InitEquipUI@0x4AB6B0`（`L240616 ecx=[2AFC8h]`=SwordUI，资产 `SwordRemark.tga`）、`ShowPage@0x484D20`（XREF 在 `sub_485DF0`，0x56BA48 槽）、`SelectTab0@0x484E70`（`[2AFB8h]`）、`SetSubTab@0x48A2F0`（`[2AFBCh]`）、`SelectBigMapTab0@0x4945C0`（`[2AFC0h]`=MainPropUI）。
- 留：`setSubTab2@0x49E840`（`L240821/240823 ecx=[2AFC4h]`）；其余 18 条方法未动。
- 基类：ctor 首调 `sub_43DCD0`（其体 `sub_445AA0` + `mov [esi],off_56AD20`=UIListBox）；己表 `0x56E170` 槽 0/3/4 与 UIListBox 一致 ⇒ `bases=[UIListBox@0]`、`vtables[0].base=UIListBox`、`base_size=72`。

## 5 门禁读数

- `apply` rc=0（`APPLY_GATE_OFF=1`，因改名契约断需先落 IDB）→ `export` rc=0 → `check` = `0 new errors + 35 frozen(advisory), 111 warnings — PASS`（`data/status/archive/r7_t4_equipui_check_20261127.log`，sha `c9182210d758`）
- `loop`：apply rc=0/20.3s · export rc=0/157.5s · codegen rc=1（已知恒红 TOLERATED）· probe rc=1/109.4s 早停，S2 **159/230**（`..._loop_...log`，sha `1dc72b67cd3a`）
- `match` rc=0（`..._match_...log`，sha `6e39db114fbb`）：`matched 1161/1272 | L1 193 | partial 830 | compile-skip 0 | unresolved-synth 138`；`[metric] L1 字节 8347 / 重定位覆盖 2328(27.9%) / 隐藏差异 1657(19.9% L1 / 71.2% reloc)`；目标核对 `ok=102 mismatch=10 unresolved=13 unaligned=7999`；**无 LOST、未 rebaseline**。棘轮行显示 `previous 189 → 193` 且 population `1152/1259 → 1161/1272`，日志原句「可比总体已变化 ⇒ 两次 L1 不可直接比较」——本卡未显式 rebaseline。
- 回归归因（`tools/regression_detector.py --check --report`）：新失败 0；真新增仅 `pal3/src/Misc/SaleUI.cpp` 6 条（C2107×4 + C2102×2，L755/756/9268，既有 codegen 族 #9 在途）；本卡单元 `pal3/src/UI/EquipUI.cpp` **9 → 6**（消失 3）。
- census：before `data/status/archive/struct_holes_before_equipui_20261127.json`（HEAD 注解 + v3 内存重算）= `266260 / 23 员 / 15,960B / 7 段`；after `struct_holes_after_equipui_20261127.json` 与 `struct_holes_20261125.json`（sha `7b7c4ec3a2e7`）：EquipUI **不在清单**（0 洞），全库 **757,156B / 961 洞**；另落显式零洞条目 `struct_holes_after_equipui_explicit_20261127.json`。

## 6 独立对抗复核与处置（checklist⑥）

只读 agent（workflow 单 agent，未复用落位脚本，只用 objdump/asm/json）verdict **pass_with_fixes**，无 P0。四项 P1 已全部修正（本轮二次 apply/export/check/loop/match 即为此）：

| P1 | 原值 | 改为 | 证据 |
|---|---|---|---|
| 1 | `0x48 uchar[16] m_unk_0x48` | `tagRECT rc` | `L233245–233266` 写 0/0/800/600 并整块传 `sub_43DD60` |
| 2 | `0x60 uchar[8] m_unk_0x60` | `int m_nCurPage` + `0x64 uchar[4]` | `L234645` 页索引、`L234826` 写、`L226221/226261/226270` 循环读写 |
| 3 | `0x40FC4 uchar[80]` | `tagRECT[5] m_equipParticleRects` | `L225875–225881` 写、`L233970–233983` 读（idx 0..4） |
| 4 | `0x2F864 uchar[96]` | `tagRECT[5] m_equipSlotRects` + `0x2F8B4 uchar[16]` | `L225994–226002` 写、`L234652–234665` 读 |

复核另确认：A 尺寸 pass、C 三段缺口 pass、D 五删 pass（逐条 ecx 来源行）、E 基类 pass、F ctor/dtor 无 `40FC4h` 写点 pass（但它是活 RECT[5]，name_note 已改）。

## 7 遗留（另案，不在本卡裁决）

- G3 元素类 `cls_43dfc0` 未建 struct；344B 元素表 `0x56AC70` 未登记 ⇒ 现状按元素数组留白（符合「不造类」），待类登记卡。
- `0x5137EF`（ControlDealBTWnd）键地址 off-by-1（真体 0x5137F0）且疑外类误挂；非本轮引入。
- `0x49E840` 保留但同名族 setter（如 0x49E860）未登记，建议另案核名补登。
- 旁证：[2AFB8] 宿主 `new 0x29CEC` 与 `StateUI.json` 162,000 不一致，另案。

## 8 台账

- `ev_0034`（A/open）：尺寸三证 + 55 员落位 + 洞面 15,960→0。
- `ev_0035`（A/open）：共用层整块（0x45C–0x12E4）与三段缺口处置口径。
- `ev_0036`（A/open）：方法表五删与基类 UIListBox（含 ecx 来源行）。
- `ev_0037`（A/open）：独立复核四项 P1 类型修正及证据行。

## 9 复现命令

```bash
cd /home/peng/workspace/PAL3Decomp
python3 data/status/archive/r7_t4_equipui_placement_20261127.py          # 干跑：应输出 DRY ... sum=0x41014
APPLY_GATE_OFF=1 python3 pipeline/cli.py apply && python3 pipeline/cli.py export
python3 pipeline/cli.py check | grep "new errors"
python3 pipeline/cli.py loop   # codegen 恒红、probe 早停属已知
python3 pipeline/cli.py match | grep -E "^matched|\[metric\]|L1 ratchet"
python3 tools/census_struct_holes.py && python3 -c "import json;d=json.load(open('data/status/struct_holes_20261125.json'));print([c for c in d['classes'] if c['cls']=='EquipUI'])"
```

## 10 QA 六项对照

| checklist | 结果 |
|---|---|
| ①尺寸 266,260 三证一致、未用 void*/字节数组糊三段缺口 | §1 三证；三段缺口按 typed/元素数组处置（§3） |
| ②三段缺口按 #67/#43 落、元素尺寸独立证据 | §3 表；G3 元素 1208B 由 ctor 步长 0x4B8 证 |
| ③InitEquipUI 删除后 ecx=[esi+2AFC8h] SwordUI 归属不改错 | 已删；SwordUI 条目在 #89 另行补登（本卡未碰 SwordUI.json） |
| ④四条旧冲突按 #63 处理 | 五删+留 setSubTab2；0x58/0x5C=800×600；两段改元素数组（§3/§4） |
| ⑤census 前后对比、check 0 new、loop rc、match [metric]、L1≥189 | §5：15,960→0；0 new PASS；L1 193 |
| ⑥独立对抗复核（只读、不复用脚本）结论附上 | §6，含四项 P1 与二次复跑 |
