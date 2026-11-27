# R8-T6 落位第三方核对：UICoverFrm（12,956B）

- 卡：`tsk_01M8ETG2N87G10D1A2W9Y5`（R8-T6 落位第三方核对）
- 对象：`data/annotations/structs/UICoverFrm.json`（当前 12 员 / binary_size 12,956 / bases UIListBox@0；落位提交 `e5b71f7d5` 2026-11-27 23:24）
- 落位前基线：`git show d80ef40fe:data/status/struct_holes_20261125.json`（census 21:40 历史版本；当前文件已在 23:24 被 #156 重跑覆盖）
- 生成器：`docs/audit/2026-11-27-r8-t6-uicoverfrm-crosscheck-gen.py`（本报告所有数字由它输出；末行 `PASS`，EXIT=0）

## §0 结论摘要

| 项 | 判 | 说明 |
|---|---|---|
| 尺寸 12,956 | ✅ | `push 329Ch` 全库 1；ctor 17 段 Σ12,952 + 尾隙 4B |
| 写界 | ✅ | ctor 最高 `[esi+3299h]=1`；0x329C 起无 ctor 写点 |
| bases | ✅ / ⚠️ | bases=UIListBox@0 正确；**base_size=68 应为 72**（UIListBox 自身 size=72，0x44 是基类字段） |
| 洞面 20/2,932→4/1,072 | ✅ | 四类分解和=1,860，见 §4 |
| 四个 C 段 | ✅ | 0x48/0x50/0x160/0x36C 仍在洞内（census 合并成 0x48–0x46C/1,060B），未被命名 |
| 12 成员 | ⚠️ | 10 个 A/A- 精确落位；2 个 A 行被截短 4B（0x46C、0x27C8） |
| 17 段口径 | ✅ | 0x5D4 4B 未被建成成员/第 18 段 |
| 方法归属 | ❌ | 18 方法中 6 个方法体访问 ≥0x329C（旧类残留，且不在当前 vtable） |
| checker 覆盖 | ❌ | UICoverFrm 未入 ORACLE，`--all` 不含本类 |

**结论：需补证（尺寸与洞面可验收；bases 元数据、两处成员长度、旧方法残留需另卡补正）。**

## §1 尺寸三证（独立重算）

### 1.1 分配立即数唯一

```
$ grep -n "push    329Ch" original/PAL3.exe.asm
450474:                push    329Ch           ; Size
$ grep -c "push    329Ch" original/PAL3.exe.asm
1
```

`450477 call ??2` → `450482 call sub_52BA10`（ctor）。

### 1.2 ctor 17 段（偏移/长度/证据）

| 段 | 偏移 | 长度 | 段内容 | ctor 证据 |
|---|---|---:|---|---|
| 1 | 0x0000 | 72 | UIListBox 基类 | `L450731 call sub_43DCD0`（表 0x56AD20） |
| 2 | 0x0048 | 8 | 待补证（C） | 无本类写点；L450735/736 只写 0x58/0x5C |
| 3 | 0x0050 | 272 | 待补证（C） | 同上；到 0x160 |
| 4 | 0x0160 | 524 | 待补证（C） | `L450737 call sub_431870`（512B 清零 + `[+200h/+204h/+208h]`） |
| 5 | 0x036C | 256 | 待补证（C） | 无写点；到 0x46C |
| 6 | 0x046C | 28 | int[6]+uchar[4] | `L450740` 簇写 46C/470/474/478/47C/480/484/485/487 |
| 7 | 0x0488 | 152 | UIFrameContainer | `L450751 call sub_4422E0`（表 0x56ADD0） |
| 8 | 0x0520 | 180 | 待补证（B，类未注册） | `L450754 call sub_442E10`（表 0x56AE10） |
| 9 | 0x05D8 | 608 | UIFrameContainer[4] | `L450758 ??_L(0x5D8,0x98,4)` |
| 10 | 0x0838 | 16 | int[4] | `L450789` 写 [838h..847h]=−1 |
| 11 | 0x0848 | 152 | UIFrameContainer | `L450751 call sub_4422E0` |
| 12 | 0x08E0 | 152 | UIFrameContainer | `L450751 call sub_4422E0` |
| 13 | 0x0978 | 7,760 | uchar[7,760]（B） | `L450772 ??_L(0x978,0x610,5)`；元素 ctor `sub_52BBD0` |
| 14 | 0x27C8 | 24 | int[5]+uchar[4] | `L450797` 簇写 27C8/27CC/27D0/27D4/27D8/27D9/27DE |
| 15 | 0x27E0 | 1,368 | UIRoleDialog | `L450777 call sub_4A12F0` |
| 16 | 0x2D38 | 1,368 | UIRoleDialog | `L450786 call sub_4A12F0` |
| 17 | 0x3290 | 12 | uchar[12] | `L450801 [3299h]=1`；[3290h]/[3294h] 见方法体 |

```
Σ17 构造段 = 12,952
0x5D4–0x5D8 尾隙 = 4（0x520+180=0x5D4，下一构造点 0x5D8；[5D4h] 无写点）
12,952 + 4 = 12,956 = 0x329C
```

脚本断言：`SEGMENTS=17 SUM=12952 +GAP4=12956`。

### 1.3 写界

ctor `sub_52BA10` 内 `[esi+disp]` 最高位移为 `asm:450801 mov byte ptr [esi+3299h], 1`；无 `[esi+3xxx]` 且 disp ≥ 0x329C 的 ctor 写点。

**注意**：本节只证 ctor 写界。全类 18 方法体的扫描见 §6：6 个方法访问 ≥0x329C，属旧类方法残留，不是本对象尺寸证据。

## §2 bases / base_size 定谳

- 正证：ctor 首调 `asm:450731 call sub_43DCD0`；该函数体 `asm:96582 mov [esi],off_56AD20`、`asm:96583 mov [esi+44h],0` ⇒ 基类是 UIListBox，且 0x44 属基类字段。
- 反证：全类 0 处调用 UIFrameWnd ctor `sub_43BB70`（该函数才会写 `off_56ACB8` 与 `[esi+44]=0`）。
- **bases=UIListBox@0 成立；但 base_size 应为 72，不是 68**：`UIListBox.json binary_size=72`，其 ctor 已把 0x44 写 0；0x44–0x48 不是 UICoverFrm 的尾隙。当前 json `base_size=68` 与 `UIListBox` 的 size 矛盾（census 用 bases 类型 72 计算，洞起点仍为 0x48，暂无字节后果，但元数据错误）。
- 落位前注解 `bases=UIFrameWnd@0/base_size72` 判 **错**：本类不调 UIFrameWnd ctor，且 UIFrameWnd 的 0x44 语义（`[44]=0` 后由子类写）不适用。

## §3 洞面：2,932 → 1,072（−1,860）

### 3.1 落位前后

| 口径 | 段数 | 字节 |
|---|---:|---:|
| 落位前（census 21:40，`git show d80ef40fe:...`） | 20 | 2,932 |
| 落位后（当前 census） | 4 | 1,072 |
| 差 | | **−1,860** |

落位后 4 段（脚本输出）：

| 起点 | 终点 | 字节 | 性质 |
|---|---|---:|---|
| 0x48 | 0x46C | 1,060 | 四个 C 段合并：0x48(8)+0x50(272)+0x160(524)+0x36C(256)=1,060 |
| 0x484 | 0x488 | 4 | **新增**：m_layoutParams 被截成 int[6]（24B），少了 uchar[4] |
| 0x5D4 | 0x5D8 | 4 | 尾隙（非构造段，非成员） |
| 0x27DC | 0x27E0 | 4 | **新增**：m_stateBlock 被截成 int[5]（20B），少了 uchar[4] |

校验：1,060+4+4+4=**1,072**。

### 3.2 四类分解（有符号，和=1,860）

| 类 | 字节 | 依据 |
|---|---:|---|
| 真建模（新成员覆盖旧洞） | +1,041 | 旧对象内 13 洞中，除 0x1F0(8B) 外全部落入新成员：云层元素内部 10 段=396B、dialogB 内部 644B、0x3298 1B；合计 1,041 |
| 改名搬家 | 0 | 无成员改名/搬家（旧表整体替换，不是重命名） |
| 错尺寸重算 | +1,883 | 旧 14,952 模型中 0x32A1–0x3A68 的 7 段越界洞，随 size 14,952→12,956 消失 |
| 删除成员（含类型截短/新尾隙） | −1,064 | 新洞 1,072 中扣除旧洞 0x1F0(8B) 后 =1,064：C 段新露 1,052 + 截短 8 + 尾隙 4 |
| **合计** | **+1,860** | 1,041+0+1,883−1,064=1,860 ✅ |

脚本断言：`DECOMP true_model=1041 size_fix=1883 deleted=-1064 rename=0 SUM=1860`。

**四个 C 段仍在洞里且未被命名**：当前 `known_members` 的键最小为 0x46C；0x48/0x50/0x160/0x36C 无成员、无 name。C 段证据同 #155（无本类写点/仅算术边界），不因落位而改变。

## §4 12 成员 vs #155 六列清单（逐项）

| #155 段 | 期望类型/长度 | 落位成员 | 判 |
|---|---|---|---|
| 0x0000 | UIListBox 72 | bases UIListBox@0（base_size 68 ⚠️） | 基类对，base_size 错 |
| 0x0048/0x0050/0x0160/0x036C | C：待补证 | 无成员（洞） | ✅ 未命名 |
| 0x046C | int[6]+uchar[4] / 28B | `int[6] m_layoutParams` / 24B | ❌ 少 4B（0x484–0x488 洞） |
| 0x0488 | UIFrameContainer 152 | `UIFrameContainer m_frameA` | ✅ |
| 0x0520 | B：180B 不透明 | `unsigned char[180] m_unk_0x520` | 类型允许（B），**名违规**（地址后缀） |
| 0x05D8 | UIFrameContainer[4] 608 | `UIFrameContainer[4] m_frames` | ✅ |
| 0x0838 | int[4] 16 | `int[4] m_invalidIdx` | ✅ |
| 0x0848 | UIFrameContainer 152 | `UIFrameContainer m_frameB` | ✅ |
| 0x08E0 | UIFrameContainer 152 | `UIFrameContainer m_frameC` | ✅ |
| 0x0978 | uchar[7,760] B | `unsigned char[7760] m_cloudElements` | ✅ |
| 0x27C8 | int[5]+uchar[4] / 24B | `int[5] m_stateBlock` / 20B | ❌ 少 4B（0x27DC–0x27E0 洞） |
| 0x27E0 | UIRoleDialog 1,368 | `UIRoleDialog m_dialogA` | ✅ |
| 0x2D38 | UIRoleDialog 1,368 | `UIRoleDialog m_dialogB` | ✅ |
| 0x3290 | uchar[12] | `unsigned char[12] m_logoState` | ✅ |

**A/A- 实际是 10 个，不是 12**（12=10 A/A- + 2 个 B：0x520、0x978）；卡面「12 个 A/A-」是口径误写，需在实施卡按「12 落位成员=10 A/A-+2 B」表述。

0x5D4 4B：未建成员、未成第 18 段 ✅（见 §1.2 尾隙）。

## §5 方法归属残留（本卡新发现）

当前 `methods` 仍保留落位前 18 个方法。按方法体独立扫描（`[reg+disp]`，取该函数内最大 disp），**6 个方法访问 ≥0x329C**：

| 方法地址 | 名 | max disp | 证据行 |
|---|---|---|---|
| 0x0044C8A0 | UpdateAnimation | 0x3798 | asm:118740 `mov byte [esi+3798h],0` |
| 0x0044FF20 | FindActiveSlot | 0x3908 | asm:123707 `lea edx,[ecx+3908h]` |
| 0x0044C840 | SetDefaultValues | 0x3798 | asm:118700 `mov byte [esi+3798h],1` |
| 0x0044DB50 | SetCoverTexture | 0x364C | asm:120409 `mov [ecx+364Ch],eax` |
| 0x00527230 | UpdateClouds | 0x3AAC | asm:444206 `mov eax,[esi+3AACh]` |
| 0x00527370 | ResetStarFrames | 0x3AAA | asm:444340 `mov byte [esi+3AAAh],0` |

- 这 6 个地址都不在当前两张 vtable 槽里（`0x570830` 槽 1/2/5/6=0x52C450/0x52C480/0x52BBB0/0x52CA10；`0x5706EC`=0x527D80/0x527DC0/0x5279D0/0x527EA0），属旧类（原 14,952/主菜单 cover）方法被整表替换后遗留。
- 影响：annotation 仍把 12,956B 的扎营类与 14,952B 旧类混在一起；不影响尺寸/洞面，但“落位完整”不成立。建议另卡：删除/重挂这 6 个方法，并核对剩余 12 个方法的 this 归属。
- 脚本输出：`OVER_METHODS=[...6 条...]`。

## §6 checker 覆盖

`python3 tools/r7_check/check_class.py --all`（原样摘要）：

```
汇总: 12 类 · PASS 4，偏差需修 2，待落位 6
  PASS: CCBRoleState, CCBUIPanel, MainEquipUI, UITitle
  偏差: PropUI +164；UIScenePanel vtable≠0x56AFFC
  待落位: EquipUI, LineupUI, MainPropUI, SkillUI, StateUI, SwordUI
```

- **UICoverFrm 未在 ORACLE**（12 类中没有本类），checker 对本类返回「未知类 rc=1」。
- 待补：ORACLE 增 `UICoverFrm`：sizeof12956、segments17、landed True、max_holes 需按修正后洞面上限（当前1,072；修完两处截短后应为1,064）、bases UIListBox@0、base_size72、vtable0x570830、source `#155 17段 + #156 落位 + #164 核对`。
- 其余 R8 已落位类均已在表（CCBRoleState/UIScenePanel/CCBUIPanel/MainEquipUI/UITitle/StateUI）；本类为唯一漏项。

## §7 结论三档

**需补证**（尺寸与洞面可验收；以下不修完不建议标“落位完成”）：

1. `0x046C m_layoutParams`：`int[6]` → `int[6]+uchar[4]`（28B）。证据：ctor `asm:450793/794/796` 写 0x484/0x485/0x487；现 0x484–0x488 4B 洞。
2. `0x27C8 m_stateBlock`：`int[5]` → `int[5]+uchar[4]`（24B）。证据：ctor `asm:450790` 写 `[esi+27D9h]`（dword 覆盖 27D9–27DC）、`asm:450793` 写 `[edx+4]`=27DD、`asm:450796` 写 27DE；现 0x27DC–0x27E0 4B 洞。
3. `base_size=68` → **72**（UIListBox binary_size=72；0x44 是基类字段，不是尾隙）。bases 本身不改。
4. 方法残留：删除/重挂 §5 的 6 个方法（0x44C8A0/0x44FF20/0x44C840/0x44DB50/0x527230/0x527370），并复核其余方法的 this 归属；`m_unk_0x520` 为地址后缀伪名，按命名铁律正名或写 name_note 证据链。
5. checker：把 UICoverFrm 加入 ORACLE（见 §6 待补项）。

**可验收部分**：12,956 三证、bases=UIListBox@0、洞面四类分解与四个 C 段未命名、0x5D4 未成段。

**不退回的理由**：尺寸与洞面主结论成立，剩余为元数据/成员长度/方法清册层面，可在实施卡内定点修；但若验收口径要求“annotation 不再混旧类”，则应按第 4 条退回。

## §8 复现

```
python3 docs/audit/2026-11-27-r8-t6-uicoverfrm-crosscheck-gen.py
git show d80ef40fe:data/status/struct_holes_20261125.json | python3 -c "import json,sys;d=json.load(sys.stdin);print([c for c in d['classes'] if c['cls']=='UICoverFrm'])"
python3 tools/r7_check/check_class.py --all
```

## §9 只读自证

- 本卡新增：`docs/audit/2026-11-27-r8-t6-uicoverfrm-crosscheck.md`、`docs/audit/2026-11-27-r8-t6-uicoverfrm-crosscheck-gen.py`（均 `??`）。
- 未改 `data/annotations/structs/UICoverFrm.json`；其当前版本是 #156 的落位提交 `e5b71f7d5`（工作树无 M），非本卡。
- 未跑 apply/export/codegen/probe/match；未改 `data/status/`。
