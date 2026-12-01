# UIRoleDialog 类身份核验（#101）

> 用途：`UIRoleDialog` 被 SkillUI（`0x18384`，两个，**待落位**）与 EquipUI（`0x25CA0`，一个，**已落位**）等多个宿主按名字引用；
> 本卡回答「这个名字能不能继续用」——几何三件套（ctor / vtable / 尺寸）与界面语义各给一次机器可核的判定。
> 只读：不改 annotation、不跑管线；行号由生成器 `find()` 在 asm 里唯一命中求得。

## §0 结论摘要（先看这段）

| 维度 | 判定 | 依据 |
|---|---|---|
| 几何（ctor/vtable/尺寸） | **一致**：ctor `sub_4A12F0`@L236287、vtable `0x56E190` 7 槽@L537505、尺寸 **1,368 = 0x558**（最大写点 L236332 + 五个宿主步长全 0x558） | §1–§3 |
| 两宿主尺寸 | **一致**：SkillUI 2×1,368（`0x18384+0x558=0x188DC`，再 +0x558=类尾 0x18E34）、EquipUI 1×1,368（`0x25CA0+0x558=0x261F8`） | §3 |
| 界面语义 | **MUIDialog 风格的两按钮文本提示框**（背景 `DlgBackground.tga`、按钮 `Yes`/`No`、正文 `UI\Flex\Note`、三种布局 mode 0/2/3） | §4 |
| 名字「Role」 | **语义未证**：资产/消息/数据里都没有角色（立绘、角色 id）证据；名字来自 `pal3_names`/IDA 名形态 | §5 |
| 给 #84 的写法 | **可以继续写 `UIRoleDialog`（1,368B）**，但 `name_note` 必须写「Role 语义未证、暂用现名」；候选名见 §5 交归属卡 | §5 |

## §1 类身份三件套

| 项 | 值 | 证据（asm 行 / 文件） | 等级 |
|---|---|---|---|
| ctor | `sub_4A12F0`（L236287 起，写本类表于 L236336） | 本卡实读 | A |
| dtor（完全形） | `sub_4A1410`（复写同表于 L236410）；删除式 `sub_4A13F0` 调它 | 本卡实读 | A |
| vtable | `0x56E190`，**7 槽**，表体 L537505–L537511，下一符号 `dword_56E1AC`（L537513）⇒ `0x56E190+7×4=0x56E1AC` 闭合 | §2 | A |
| 基类 | `UIFrameWnd`（72B）：ctor 首调 `sub_43BB70`@L236306，其体写 `off_56ACB8` | `UIRoleDialog.json` bases / `UIFrameWnd.json` vtable | A |
| binary_size | **1,368 = 0x558**；ctor 最大写 `[esi+550h]`(byte)@L236332 ⇒ 对象 ≥0x551，与注解 1,368 一致 | §3 五宿主步长互证 | A |

另：ctor 还写 `[0x528]=0`、`[0x530]=-1`（未选态）、`[0x534]=0xD0`、`[0x538]=0x67`、`[44h]=0`，均落在 0x558 内（L236327 附近），与「类尾 0x558」不冲突。

> 注解侧一处**过期文字**（只登记）: `UIRoleDialog.json` 的 `_note` 仍写「binary_size 808 / 全类重建挂起」，与当前 `binary_size=1368` 矛盾；`§6` 给出该 note 里 4 个 `_todo_` 段现在都已能被 ctor 证据解开。

## §2 vtable `0x56E190`（7 槽）

| 槽 | 目标 | 语义 | 证据 |
|---|---|---|---|
| 0 | `0x00445e70` | ShowClipped（基类继承位） | 本卡实读表体 L537505；注解 vtables 第 1 项 |
| 1 | `0x004a1a80` | Render | 本卡实读表体 L537506；注解 vtables 第 2 项 |
| 2 | `0x004a1aa0` | Update | 本卡实读表体 L537507；注解 vtables 第 3 项 |
| 3 | `0x004a14c0` | HideAll（thunk→`sub_445C10` 清子控件） | 本卡实读表体 L537508；注解 vtables 第 4 项 |
| 4 | `0x00445b90` | Create（基类继承位） | 本卡实读表体 L537509；注解 vtables 第 5 项 |
| 5 | `0x004a13f0` | scalar deleting dtor | 本卡实读表体 L537510；注解 vtables 第 6 项 |
| 6 | `0x004a1d10` | OnMessage | 本卡实读表体 L537511；注解 vtables 第 7 项 |

断言：槽数 7、`0x56E190+7×4 == 0x56E1AC`（下一个符号地址）。表体后紧跟常量 `dword_56E1AC = 41400000h`(12.0f)，不是槽。

## §3 两个宿主（及另三个引用方）的实例核对

| 宿主 | 偏移 | 个数 | 步长/尺寸证据 | 注解现状 |
|---|---|---|---|---|
| SkillUI | `0x18384` | **2** | `lea ecx,[esi+18384h]`@L441674 + `lea ecx,[esi+188DCh]`@L441680；`0x18384+0x558=0x188DC`、`0x188DC+0x558=0x18E34`（类尾） | 注解尚无该成员（#84 未落位）；引用出自 #99 §1 第 25 行、#58 §2 |
| EquipUI | `0x25CA0` | **1** | `lea ecx,[esi+25CA0h]`@L223749；`0x25CA0+0x558=0x261F8`（= `0x261F8` 成员起点） | `m_equipRoleDialog`，类型 `UIRoleDialog`，A 级（已落位） |
| PropUI | `0x4DD0` | 1 | ctor `sub_46D140` 内 L163273（#48/#58 已核） | `m_roleDialog`，A 级 |
| MainPropUI | `0x33234` | 1 | ctor `sub_4909F0` 内（#40 已核） | `m_roleDialog`，A 级 |
| SwordUI | `0x61AD0` | 2 | ctor `sub_4A6F10` 内 L245121/L245126；`0x62028-0x61AD0=0x558` | `m_Dlg`/`m_Msg`，A 级 |

**结论**：五个宿主的实例尺寸全部 `0x558`，没有「同名不同尺寸/不同 ctor」的分叉 ⇒ 不存在「两个类共用一个名字」的问题。

另：`sub_4A12F0` 在全 asm 被 `call` **41** 次、`sub_4A16C0`（Show）**41** 次 ⇒ 它是被多面板复用的通用对话框，不是一个面板的私有件。

## §4 界面语义（它到底是什么）

| 观察 | 内容 | 证据 |
|---|---|---|
| 组合 | 内嵌 `UITextArea`(192B)@`+0x70`（表 `0x56AEA4`@L109064）+ 2×`UIFrameContainer`(152B)@`+0x130`/`+0x1C8`（表 `0x56ADD0`@L104053）+ 2×344B 未注解类@`+0x278`/`+0x3D0`（表 `0x56AC70`@L91334，无任何注解类登记该表） | ctor `lea`@L236307/L236310/L236313/L236316/L236321 + 三个子 ctor 体的表写点（本卡实读） |
| 背景 | `UI\GameMainUI\MUIDialog\Normal\DlgBackground.tga` | Show 里 `push offset aUiGamemainuiMu`@L236712；串定义 L561359 |
| 按钮 | `...\MUIDialog\Normal\Yes` 与 `No`（分别挂到两个 344B 按钮） | L236727 / L236732 |
| 正文 | `UI\Flex\Note`（mode 3 时把文本区换成 Note 皮肤） | L236753 |
| 布局 mode | `[0x52C]` 三分支：**0** = 容器 `0x130` + 单按钮 `0x278`（令牌 `0xA0002`）；**2** = 容器 `0x130` + 双按钮 `0x278`/`0x3D0`（令牌 `0xA0002`/`0xA0003` = Yes/No）；**3** = 文本区 `0x70` 换 `UI\Flex\Note` 皮肤。三分支收尾都走容器 `0x1C8` 挂令牌 `0xA0000` | Show `sub_4A16C0`@L236657 的 `[esi+52Ch]` 分支（L236742 起分派，收尾 `loc_4A1A2B`） |
| 交互 | OnMessage `sub_4A1D10`@L237253：消息 `0x3E9`(1001) + 令牌 `0xA0002`/`0xA0003` 把 `[0x530]` 置 **0 / 1**（ctor 初值 −1 = 未选，故 0/1 = No/Yes 选中态）；`[0x555]!=0` 时放 `wa001` | L237277 / L237289；初值见 §1 |

⇒ 它是一个**通用两按钮文本提示框**（MUIDialog 皮肤 + Yes/No + 正文），由脚本填文本与矩形后 Show。

## §5 名字裁决：几何可信，语义未证

| 检查项 | 结果 |
|---|---|
| 尺寸对不上？ | **否**：注解 1,368 与 ctor 最大写点、五宿主步长一致 |
| ctor 对不上？ | **否**：`sub_4A12F0` 首调基类 `sub_43BB70`(UIFrameWnd)、写本类表 `0x56E190` |
| vtable 对不上？ | **否**：7 槽表、表尾 `+0x1C` 对齐下一符号 |
| 「Role」有界面证据？ | **否**：资产只有 `DlgBackground`/`Yes`/`No`/`Flex\Note`（通用 MUIDialog 件）；没有立绘、没有角色 id、没有角色数据读写 |
| 名字来源 | `asm/pal3/pal3_names.json` 的 `UIRoleDialog`（同表还把 `0x4A1D10` 记作 `OnCommand`，与「OnMessage 三参」形态不符）⇒ 名层只作线索 |

**裁决**：

1. **几何层面名字可用**——#84 落位可以继续写 `UIRoleDialog`（1,368B），不必等改名；
2. **语义层面名字未被证**——`name_note` 必须写「Role 语义未证（无立绘/无角色数据），暂用现名；候选见下」；
3. 候选名（只给候选，不裁决；定名属归属卡）：`UIMsgDialog`（最贴合「两按钮文本提示」）、`UIPromptDialog`、`UIYesNoDialog`；
4. **不许**为了维持现名去编「角色对话」的语义解释；也不许用 `cls_4a12f0` 这类地址式名。

## §6 注解侧欠账（给后续正名/重建卡，不属本卡动作）

| 项 | 现状 | 本卡证据 |
|---|---|---|
| `_note` 写「binary_size 808 / 全类重建挂起」 | 与当前 `binary_size=1368` 矛盾（过期文字） | §1 |
| `0x130`/`0x1c8` 是 `char[152]`/`char[176]` | 实为 2×`UIFrameContainer`(152B)；`0x1C8..0x260` 容器 + `0x260..0x278` 24B 标量（ctor 写 `0x5A`/`0x1A`@L236318） | ctor L236310/L236313 |
| `0x278`/`0x3d0` 是 `char[344]`/`char[328]` | 实为 2×344B 未注解类（vtable `0x56AC70`，即 #94 的 344B 族） | L236316/L236321 |
| `0x50` 是 `char[32]` | Show 里按 4 dword 拷矩形（`[0x50..0x5C]`），语义是「对话框矩形」而非任意缓冲 | §4 |

## §7 复现与断言

```bash
python3 docs/ui-inventory/2026-11-27-uiroledialog-identity-gen.py
```

| 断言 | 期望 |
|---|---|
| 注解 `binary_size` / `base_size` | 1,368 / 72 |
| vtable 槽数 | 7，且 `0x56E190+28 == 0x56E1AC` |
| SkillUI 两实例 | `0x18384+0x558==0x188DC`、`0x188DC+0x558==0x18E34` |
| EquipUI 实例 | `0x25CA0+0x558==0x261F8` |
| 每张表列数与表头一致 | 0 处不符 |
| 子对象类表归属 | `UITextArea`=192B/表 `0x56AEA4`；`UIFrameContainer`=152B/表 `0x56ADD0`；`0x56AC70` 无任何注解类登记（344B 族仍待正名） |

## §8 边界自证（生成时实跑）

```
`git status --short pal3/src asm/pal3` → （无输出）
`git ls-files docs/ui-inventory | wc -l` → 0（整目录未纳入 git）
本卡未改 `data/annotations/`、`pal3/src`、`asm/pal3`；未跑 `pipeline/cli.py`。
```

| 检查 | 实跑结果 |
|---|---|
| `git status --short data/annotations/structs/UIRoleDialog.json` | 无输出（本卡未改） |
| `git status --short docs/ui-inventory` | ?? docs/ui-inventory/ |
| 其它 `data/annotations/*.json` 的 M | 属并发卡（mtime 早于本卡，如 `EquipUI.json` 07:54）；本卡只新增 `docs/ui-inventory/` 两个文件 |
