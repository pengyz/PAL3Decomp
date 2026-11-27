# #124 R8 首批第三类落位 oracle：CCBUIPanel（22,112B / 18段6,288B）

> 本卡只做取证与执行清单，不改 annotation、不跑管线。写面 `docs/audit/`。
> 数据时点：2026-11-27 15:35–15:50（+08:00）。

## 0. 结论摘要

| 项 | 结论 | 证据强度 |
|---|---|---|
| 对象 | `CCBUIPanel`（`#113` 首批第三位） | A（#113 原句+表行） |
| 真尺寸 | **22,112B = 0x5660**，与注解 `binary_size` 一致（差额 +0） | A（alloc 立即数全库唯一 + ctor/dtor 建链求和） |
| 基类 | **UIListBox（72B）**；注解 `UIWnd@0` 少 4B，错 | A（ctor 首调 `sub_43DCD0` 写表 `0x56AD20`） |
| 洞面 | census 现报 18 段 / **6,288B**；逐段回读后，**其中 5,988B 是注解模型错位造成的“假洞”**，只有 **300B** 没有构造证据（ctor/dtor 不覆盖；方法体 this 判定未做） | A（ctor/dtor 构造点覆盖） |
| 主要错位 | ①base 少 4B；②0x48–0x58 header 未建模；③0x168 UIStatic 152B 未建模；④真槽数组是 `CCBPanelSlot[38]@0x200`（18,088B），注解 `m_Slots[30]@0x10E4` 起点落在数组第 8 个元素内、只到 0x48AC；⑤0x48B8 是 224B 对象，注解写成 `int`；⑥0x4998/0x4EF0 是两个 UIRoleDialog（各 1,368B），注解写成 `int`/`void*`；⑦数据区真起点 0x5448，注解 `m_Data@0x5434` 差 20B | A（逐构造点 asm 行号见表 3） |
| 建议 | **不要按 18 段直接填成员**。先开“结构修正”卡：bases、header、UIStatic、38 槽数组、两 dialog、数据区；结构修正后洞面预期 6,288→300B。填洞卡只处理 3 段 300B | — |
| 与 #115/#117 口径 | 尺寸三证同版式；本类注解尺寸已等于真尺寸（不像 #117 少 4B）；#76 共用 0x5660 边界证据与本类一致 | — |

## 1. 对象与引用

- `docs/audit/2026-11-27-r8-candidate-list.md:13`：
  > 首批建议5张：CCBRoleState（尺寸修正）→ UIScenePanel → CCBUIPanel → MainEquipUI → UITitle
- 同文件 `:81` 表行3：

  | 类 | 建议 | 依据 |
  |---|---|---|
  | CCBUIPanel | 洞段落位 | 18段/6,288B；与 #76 共用 0x5660 边界证据 |

- 注解：`data/annotations/structs/CCBUIPanel.json`
  - `binary_size=22112`、`known_members=58`、`bases=[UIWnd@0]`、`vtables[0]=0x0056AF80`、`methods=24`。
- 分配即时数：`original/PAL3.exe.asm:123627`
  ```
  push    5660h ; Size
  call    ??2@YAPAXI@Z
  ...
  call    sub_4460D0
  ```
  `grep -c "push    5660h"` = **1**（全库唯一）。

## 2. 尺寸三证

### 2.1 分配立即数（唯一性）

| 检查 | 结果 |
|---|---|
| `grep -n "push    5660h" original/PAL3.exe.asm` | 仅 123627 一处 |
| 调用者 | `sub_44F8D0+5B4`（工厂，jump table `0044F8F6` case13，`loc_44FE65`） |
| ctor | `asm:123635 call sub_4460D0` |
| ctor 后处理 | `asm:123646 call sub_4462C0`（本类方法，工厂内紧接 ctor） |

### 2.2 ctor/dtor 建链求和

`sub_4460D0`（asm:111072–111127）构造顺序：

| # | 区间 | 长度 | 构造调用 | 证据行 |
|---|---|---|---|---|
| 1 | 0x0–0x48 | 72 | `sub_43DCD0`（UIListBox） | 111091 |
| 2 | 0x48–0x58 | 16 | 四 int：0,0,800,600 | 111124–111127 |
| 3 | 0x58–0x168 | 272 | **无构造** | — |
| 4 | 0x168–0x200 | 152 | `sub_4434C0`（表 0x56AE64） | 111092 |
| 5 | 0x200–0x48A8 | 18,088 | `??_L(0x1DC,0x26)`=476×38 | 111096–111101 |
| 6 | 0x48A8–0x48B8 | 16 | **无构造** | — |
| 7 | 0x48B8–0x4998 | 224 | `sub_43A160`（表 0x56AC4C） | 111102 |
| 8 | 0x4998–0x4EF0 | 1,368 | `sub_4A12F0`（UIRoleDialog） | 111104–111106 |
| 9 | 0x4EF0–0x5448 | 1,368 | `sub_4A12F0`（UIRoleDialog） | 111107–111109 |
| 10 | 0x5448–0x5654 | 524 | `sub_431870`（清 512B + 3 dword@+0x200） | 111110–111112 |
| 11 | 0x5654–0x5660 | 12 | **无构造/无写点** | — |
|  | **合计** | **22,112** |  |  |

断言：`72+16+272+152+18088+16+224+1368+1368+524+12 = 22112`（脚本已跑）。

dtor `sub_446200`（asm:111161–111211）按逆序析构同一组对象：
- `lea ecx,[esi+5448h]`→`sub_4318A0`（111171–111173）
- `lea ecx,[esi+4EF0h]`→`sub_4A1410`（111174–111177）
- `lea ecx,[esi+4998h]`→`sub_4A1410`（111178–111181）
- `lea ecx,[esi+48B8h]`→`sub_43A1F0`（111182–111184）
- `??_M(esi+0x200, 0x1DC, 0x26, sub_4461F0)`（111185–111191）
- `lea ecx,[esi+168h]`→`??1stdiobuf`（111192–111194）
- 基类 dtor（111196）

### 2.3 写界

- ctor 内对“面板自身”的直接写最高：`[esi+54h]=258h`（asm:111127）——只覆盖 header，之后全部是子对象构造。
- `grep -nE "\+566[0-9A-F]h|\+56[7-9A-F][0-9A-F]h"` = **0 命中**（无超出 0x5660 的成员访问）。
- 末子对象 `sub_431870` 的写界：`mov [edx+200h]/[+204h]/[+208h]`（asm:75545–75547），起点 0x5448 ⇒ 最高 0x5654。
- 结论：真尺寸 22,112，注解尺寸一致；**问题不在尺寸，在本类内部模型**。

## 3. 注解模型 vs ctor 实际布局（错位表）

| 注解成员 | 注解偏移/类型 | ctor 实际 | 判定 |
|---|---|---|---|
| `bases` | UIWnd@0（68B） | UIListBox@0（72B，表 0x56AD20） | **错**，少 4B |
| （无） | — | 0x48–0x58 四 int（0,0,800,600） | **缺** |
| （无） | — | 0x168–0x200 UIStatic 152B | **缺** |
| `m_Slots` | CCBPanelSlot[30]@0x10E4 | CCBPanelSlot[38]@0x200（0x10E4−0x200=0xEE4=476×8+4） | **错起点/错数量**；注解覆盖数组第 8 元素+4B 到末尾+4B |
| `m_PanelOffsetX`…`m_MaxItemNum`（0x540–0x608） | int/float 单字段 | 落在槽元素内部（元素 1/2 的 `m_Widget` 区） | **假私有成员** |
| `m_SubPanel1/2/3/4` | void*@0x700/0xB50/0xCA8/0xE00 | 同上，槽元素内部指针 | **假私有成员** |
| `m_SubRoleDialog` | void*@0xF58 | 槽元素内部 | **假** |
| `m_bActive` | uchar@0x10DC | 槽元素 7 内 | **假** |
| `m_EmbedPalScript` | int@0x48B8 | 224B 对象（表 0x56AC4C，dtor `sub_43A1F0`） | **类型错** |
| `m_EmbedPlayerAtt` | int@0x4998 | UIRoleDialog 1,368B | **类型错** |
| `m_SubCaptionGroup` | void*@0x4B60 | 第 1 个 dialog 内部 | **假** |
| `m_EmbedCaption` | void*@0x50B8 | 第 2 个 dialog 内部 | **假** |
| `m_Data` | char[512]@0x5434 | 真数据对象@0x5448（524B） | **错 20B** |
| `m_nSlotBaseX/Y` | int@0x48AC/0x48B0 | 0x48A8–0x48B8 无构造空隙内 | **未证**（可保留待证，不可升 A） |

> 结论：本类注解是把“槽元素内部字段”当成了面板字段，又把三个子对象写成标量/指针；尺寸对只是巧合（尾部 1,656B 的抵消不存在，本类是区间重排）。

## 4. 当前 census 18 洞逐段处置

census：`data/status/struct_holes_20261125.json`（mtime 2026-11-27 12:08:13），18 段合计 **6,288B**（脚本断言）。

| # | 区间 | 长度 | 覆盖来源（按 ctor 真布局） | 处置 |
|---|---|---|---|---|
| 1 | 0x44–0x540 | 1,276 | 4B 基类修正 + 16B header + 152B static@168 + 832B 槽元素 0/1 + **272B 真空隙** | 拆：4/16/152/832 由结构修正覆盖；272B 真未知 |
| 2 | 0x548–0x5BC | 116 | 槽元素 1（0x3DC–0x5B8）与元素 2（0x5B8–0x794） | 假洞，结构修正覆盖 |
| 3 | 0x60C–0x618 | 12 | 槽元素 2 | 假洞 |
| 4 | 0x61C–0x700 | 228 | 槽元素 2 | 假洞 |
| 5 | 0x704–0x858 | 340 | 槽元素 3（0x794–0x970） | 假洞 |
| 6 | 0xB54–0xCA8 | 340 | 槽元素 5（0xB4C–0xD28） | 假洞 |
| 7 | 0xCAC–0xE00 | 340 | 槽元素 5/6 | 假洞 |
| 8 | 0xE04–0xF58 | 340 | 槽元素 6/7 | 假洞 |
| 9 | 0xF5C–0x10DC | 384 | 槽元素 7（0xF04–0x10E0） | 假洞 |
| 10 | 0x10E0–0x10E4 | 4 | 槽元素 8 起点（0x10E0） | 假洞 |
| 11 | 0x48BC–0x495C | 160 | 224B 对象@0x48B8 内部 | 假洞（归该对象） |
| 12 | 0x497C–0x4988 | 12 | 同上 | 假洞 |
| 13 | 0x499C–0x4B60 | 452 | UIRoleDialog#1 内部 | 假洞（归 dialog） |
| 14 | 0x4B64–0x4EF0 | 908 | UIRoleDialog#1 内部 | 假洞 |
| 15 | 0x4EF4–0x5050 | 348 | UIRoleDialog#2 内部 | 假洞 |
| 16 | 0x5058–0x50B8 | 96 | UIRoleDialog#2 内部 | 假洞 |
| 17 | 0x50BC–0x5434 | 888 | UIRoleDialog#2 内部 | 假洞 |
| 18 | 0x5634–0x5660 | 44 | 数据对象@0x5448（到 0x5654）+ **尾部 12B 真空隙** | 拆：32B 归数据对象；12B 真未知 |

**没有构造证据的合计 300B**（“真实未知”仅按 ctor/dtor 覆盖定义）：0x58–0x168（272）+0x48A8–0x48B8（16）+0x5654–0x5660（12）。
其余 5,988B 全部落在 ctor 已构造的对象/数组内，不应再记成 CCBUIPanel 私有洞。

## 5. 六列执行清单（按 ctor 真布局；共 11 行，Σ=22,112）

列：偏移 / 长度 / 类型 / 拟用名 / 等级 / 证据指针。等级：A=分配/构造/析构三证齐全；B=构造对象存在但类名或类型待定；C=无构造/无写点，只给区间不给类型。

| 偏移 | 长度 | 类型 | 拟用名 | 等级 | 证据指针 |
|---|---|---|---|---|---|
| 0x0 | 72 | `UIListBox`（基类） | —（bases 修正） | A | ctor 111091 `sub_43DCD0`；表 0x56AD20 |
| 0x48 | 16 | `int[4]` | `m_rcPanel`（0,0,800,600） | A | ctor 111124–111127 |
| 0x58 | 272 | **未证** | —（不命名） | C | ctor 无写；方法体 this 判定未做，列 C 待证 |
| 0x168 | 152 | UIStatic 候选（表 0x56AE64 未登记） | `m_StatusWidget`（候选） | B | ctor 111092 `sub_4434C0`；dtor 111192 |
| 0x200 | 18,088 | `CCBPanelSlot[38]` | `m_aSlots` | A | ctor 111096–111101 `??_L(0x1DC,0x26)`；dtor 111185–111191 `??_M(...,0x26,...)`；元素 dtor `sub_4461F0` `add ecx,60h` |
| 0x48A8 | 16 | **未证** | —（不命名） | C | 0x48A8–0x48B8 无构造；0x48AC/48B0/48B4 旧三 int 待证，不升 A；方法体 this 判定未做 |
| 0x48B8 | 224 | 表 0x56AC4C 对象（PalScript 候选；注解 PalScript=2176 与本处矛盾，另卡） | `m_EmbedScript`（候选） | B | ctor 111102 `sub_43A160`；dtor 111182 `sub_43A1F0` |
| 0x4998 | 1,368 | `UIRoleDialog` | `m_SubRoleDialog` | A | ctor 111104–111106 `sub_4A12F0`；dtor 111178 |
| 0x4EF0 | 1,368 | `UIRoleDialog` | `m_SubRoleDialog2` | A | ctor 111107–111109；dtor 111174 |
| 0x5448 | 524 | 未登记数据对象（无 vtable；ctor `sub_431870`：清 512B + 3 dword@+0x200） | `m_Data` | B | ctor 111110–111112；dtor 111171 `sub_4318A0`→`sub_4319C0` |
| 0x5654 | 12 | **未证** | —（不命名） | C | ctor/dtor 均不覆盖；字面 `+5654h/+5658h/+565Ch` 命中不能证明 this，列 C 待证 |

**Σ=22,112**（脚本断言）。清单里 3 行 C 级（300B）是唯一需要“填洞”的对象；其余 8 行是结构修正项。

## 6. 共用构建层（不私有命名）

| 构建物 | 尺寸 | 表/ctor | 在本类的用法 |
|---|---|---|---|
| `UIListBox` | 72 | 表 0x56AD20 / ctor `sub_43DCD0` | 基类 |
| UIStatic 候选 | 152 | 表 0x56AE64 / ctor `sub_4434C0` | 单实例@0x168；**表未登记，禁止私有造类名** |
| `CCBPanelSlot` | 476 | 元素 ctor `sub_4461B0` / dtor `sub_4461F0` | 38 个连续数组@0x200；元素内 `+0x60` 子对象、`+0x1D8` 标志 |
| `UIRoleDialog` | 1,368 | ctor `sub_4A12F0` / dtor `sub_4A1410` | 两个实例 |
| 数据对象 | 524 | ctor `sub_431870` / dtor `sub_4319C0` | 单实例@0x5448 |
| 表 0x56AC4C 对象 | 224 | ctor `sub_43A160` / dtor `sub_43A1F0` | 单实例@0x48B8；类名候选 PalScript，尺寸冲突另卡 |

## 7. 与 #115/#117/#76 口径对照

| 项 | #115 CCBRoleState | #117 UIScenePanel | 本卡 CCBUIPanel |
|---|---|---|---|
| 尺寸三证 | alloc 唯一 + ctor 七段和 + 写界 | alloc 唯一 + ctor 和（注解少 4B） | alloc 唯一 + ctor 十一段和 + 写界；尺寸一致 |
| 洞面性质 | 21 段中部分假洞 | 28 段多由元素未建模 | 18 段中 5,988B 假洞，真未知 300B |
| 结论 | 尺寸修正 | 尺寸修正+结构 | **结构修正优先；填洞只 300B** |
| 共用层 | UIFrameContainer/UIImageButton | UIStatic/208 元素等 | UIListBox/UIStatic/CCBPanelSlot/UIRoleDialog |

与 #76 的共用边界：`#76` 证 CCBStage ctor 末 `lea ecx,[esi+0A3BD0h]` 构造 UIRoleDialog(0x558)，`0xA3BD0+0x558=0xA4128`；本类完整跨度 `0x5660` 与 #113 表行3 一致，无冲突。

## 8. 检查点（≥5，已逐条执行）

| # | 检查 | 结果 |
|---|---|---|
| 1 | 分配立即数唯一 | `push 5660h` 全库 1 处（asm:123627） |
| 2 | ctor 各段长度相加=注解尺寸 | 11 段 Σ=22,112 ✓ |
| 3 | dtor 逆序析构覆盖同一组对象 | dtor 111161–111211 与 ctor 对称 ✓ |
| 4 | 写界不越界 | 无 ≥0x5660 访问 ✓ |
| 5 | 洞面逐段合计=census | 18 段 Σ=6,288 ✓ |
| 6 | 结构修正后可解释字节 | 6,288−300=5,988 落构造区 ✓ |
| 7 | `m_Slots` 起点/数量 | 0x200+38×476=0x48A8；注解 0x10E4=0x200+8×476+4，错位 4B ✓ |
| 8 | 子对象尺寸独立证据 | UIRoleDialog 1,368（#25/#76 同源）、CCBPanelSlot 476（`??_L` push）、数据 524（rep stosd 512+12） |
| 9 | 共用层不私有命名 | 表 0x56AE64 未登记→只写“UIStatic 候选”，不造类名 |
| 10 | 只读自证 | `git status` 仅本报告 `??`；annotation 无 diff；未跑管线 |

## 9. 复现命令

```bash
grep -n "push    5660h" original/PAL3.exe.asm
sed -n '111072,111128p' original/PAL3.exe.asm   # ctor
sed -n '111161,111211p' original/PAL3.exe.asm   # dtor
python3 - <<'PY'
holes=[(0x44,0x540),(0x548,0x5bc),(0x60c,0x618),(0x61c,0x700),(0x704,0x858),(0xb54,0xca8),(0xcac,0xe00),(0xe04,0xf58),(0xf5c,0x10dc),(0x10e0,0x10e4),(0x48bc,0x495c),(0x497c,0x4988),(0x499c,0x4b60),(0x4b64,0x4ef0),(0x4ef4,0x5050),(0x5058,0x50b8),(0x50bc,0x5434),(0x5634,0x5660)]
print(len(holes), sum(b-a for a,b in holes))
segs=[(0,0x48),(0x48,0x58),(0x58,0x168),(0x168,0x200),(0x200,0x48a8),(0x48a8,0x48b8),(0x48b8,0x4998),(0x4998,0x4ef0),(0x4ef0,0x5448),(0x5448,0x5654),(0x5654,0x5660)]
print(sum(b-a for a,b in segs))
PY
python3 tools/r7_check/check_class.py --all; echo RC=$?
```

checker 原样输出（本机 2026-11-27 15:47 实跑）：

```
census: data/status/struct_holes_20261125.json (mtime 2026-11-27 12:08:13)
EquipUI    266260  266260  +0  55  39  -      待落位 (census无条目)
LineupUI   162772  162772  +0  60  48  210    待落位
MainPropUI 219984  219984  +0  36  30  -      待落位 (census无条目)
PropUI     28892   29056   +164 100 39  292    偏差需修 (尺寸差=+164,census可能陈旧(注解晚于census))
SkillUI    101940  101940  +0  39  25  -      待落位 (census无条目)
SwordUI    402824  402824  +0  106 39  536    待落位
汇总: 6 类 · 偏差需修 1，待落位 5
RC=1   # 由 PropUI +164 决定，与本类无关
```

> `check_class.py` 的 ORACLE 无 `CCBUIPanel`，本卡无法用 checker 判本类；RC=1 是既有 PropUI 偏差，不是本卡引入。

## 10. 未决与建议下一步

1. **建议开结构修正卡（P0）**：bases→UIListBox、补 header 16B、补 UIStatic 152B、`m_Slots`→`CCBPanelSlot[38]@0x200`、删 0x540–0x48B4 假私有成员、0x48B8/0x4998/0x4EF0/0x5448 改对象类型、`m_Data`→0x5448。改动面大（58 员里约 40 员受影响），需 loop 门禁与逐段字节回归。
2. **填洞卡只做 300B**：0x58（272B）、0x48A8（16B）、0x5654（12B）。在结构修正前，这 300B 也无法判语义（都在结构空隙中）。
3. **另卡**：`PalScript.binary_size=2176` 与表 0x56AC4C 实例 224B 的矛盾；表 0x56AE64（UIStatic 候选 152B）未登记；`m_Data@0x5434` 与真数据起点差 20B 的来源。
4. 本卡不执行任何修改：只读交付。

## 11. 只读自证

```
$ git status --short -- docs/audit/2026-11-27-r8-batch1-oracle-3.md data/annotations/structs/CCBUIPanel.json
?? docs/audit/2026-11-27-r8-batch1-oracle-3.md
```
- 本卡仅新增本报告；`CCBUIPanel.json` 无 diff；未运行 apply/export/codegen/probe/match。
- 所有 asm 行号来自 `original/PAL3.exe.asm`（Objdump 反汇编），未改 IDB。
