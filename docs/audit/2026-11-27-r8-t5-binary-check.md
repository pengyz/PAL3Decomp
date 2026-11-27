# R8-T5 落位第三方核对 + UITitle 三证 / bases 定谳

- 卡：`tsk_01M8EHZ86R0P6VQRX9328R`（#154，#149 的替代卡；#149 因 #145 依赖永不解除作废）
- #149 `tsk_01M8EEFTYNRTER8PZH60MQ`：同一交付（#149 因 #145 阻塞由 #154 完成并验收；本报告即其输出）。卡面「ctor 21 段 / 落位后 2,083B 真无证据」是落位前预估，落位后实测 **24 段 / 4 段 18B**；§2.2、§3.2、§3.3 已逐条校正，结论与 #154 一致。
- 上游：#143 oracle（`docs/audit/2026-11-27-r8-batch1-oracle-5.md`）、#145 落位（`data/annotations/structs/UITitle.json`）、#144 界面语义
- 执行：观澜（只读，写面 `docs/audit/`）
- 时点：2026-11-27 21:10（census / annotations mtime 见各节；工作树 `UITitle.json` 为未提交 M，最近 commit d17eda1df 2026-11-21）

## §0 结论

| 项 | 结论 | 依据 |
|---|---|---|
| 尺寸 9,520=0x2530 | **成立** | 无独立分配；父边界 0x1394–0x38C4；ctor 24 段和=9,520（成员和 9,513+尾 pad 7）；写界 `[esi+2528h]` |
| bases | **UIWnd 68B**，注解 `UIFrameWnd/base72` 错 | ctor `call sub_445AA0`→表 0x56AEC8；UIFrameWnd ctor `sub_43BB70` 从未被调用 |
| 洞面 | 落位前 19 段/8,223B → **4 段/18B** | 独立 census v3 复算；不是「改名归零」 |
| 真无证据 | 落位后只剩 **8B**（0x44–0x4C 尾隙，含 0x48；不是仅 0x48 的 4B）+0x252C 4 父写，另 6B 对齐 pad、4B 新 pad | 19 段逐笔对账 |
| 尾 4B | 父 ctor `[38C0]=3` = UITitle+0x252C；本类 0 访问，未私有化表达正确 | `asm:122557` |
| inline union | 6 条旧 int 并入 3 个 `union{char[344]/struct{int@104,int@108}}`，字节覆盖与尺寸等价（41→35 员，size 不变） | §4.1 |
| 命名 | 9 条 `m_nTodo_<hex>` 地址式伪名仍在（含 union 内 6 条）；#139 未覆盖本类 | #144 §7 同判，本卡独立复核 |

## §1 对象与父边界

- 对象：`UITitle`，UIGameFrm 内嵌成员 @+0x1394；父 ctor `asm:122549 lea ecx,[esi+1394h]` → `asm:122552 call sub_44ADE0`（#85 定名 InitRoles 的构造点；#87 已证 0xF40 对象到 0x1394）。
- 边界：`0x1394+0x2530=0x38C4`；下一子对象 UIEmote[6] @0x38D0（父 ctor `asm:122557 mov [esi+38C0h],3`、`asm:122559` 起构造），中间 12B 对齐。
- 对象没有独立 `operator new`：`grep -c "push    2530h"` = 0（全库）。

## §2 尺寸三证

### 2.1 无独立分配

```
$ grep -c "push    2530h" original/PAL3.exe.asm
0
```

### 2.2 ctor 建链求和

ctor `sub_44AB90`（asm:116288–116363，CODE XREF `unknown_libname_89+241`，即 UIGameFrm 折叠 ctor）：

| 段 | 偏移 | 长度 | 说明 |
|---|---|---|---|
| 基类 | 0x0 | 68 | `sub_445AA0` 写表 0x56AEC8（UIWnd） |
| 尾隙 | 0x44 | 4 | 0x44–0x48 |
| header | 0x48 | 4 | census 洞（无 ctor 写） |
| rc | 0x4C | 16 | tagRECT |
| rect | 0x5C | 16 | tagRECT |
| int×2 | 0x6C | 8 | 0x6C/0x70 |
| int×2 | 0x74 | 8 | ctor 写 0x74=0x5A、0x78=0x18 |
| container | 0x7C | 152 | `sub_4422E0` 表 0x56ADD0 |
| container | 0x114 | 152 | 同上 |
| container×3 | 0x1AC | 456 | `UIFrameContainer[3]` |
| button | 0x374 | 344 | union{unsigned char[344] / …}，表 0x56AC70 未注册 |
| button | 0x4CC | 344 | 同上 |
| button | 0x624 | 344 | 同上 |
| dialog | 0x77C | 1368 | `UIRoleDialog` 表 0x56E190 |
| fields | 0xCD4 | 24 | 0xCD4–0xCEC |
| dialog×3 | 0xCEC | 4104 | 0xCEC/0x1244/0x179C |
| flags | 0x1CF4 | 8 | 0x1CF4 int + 0x1CF8 uchar |
| block | 0x1CFC | 1040 | `sub_44B850` 内嵌对象前半，止于 0x210C |
| int | 0x210C | 4 | `m_nTitleScript`（source：段止于 0x210C） |
| block | 0x2110 | 1024 | 同对象后半，止于 0x2510 |
| handles | 0x2510 | 24 | 6×int |
| flag | 0x2528 | 1 | `m_bScriptRunning` |
| pad | 0x2529 | 7 | 尾 pad，到 0x2530 |

脚本断言（24 段，首尾相接）：`68+4+4+16+16+8+8+152+152+456+344+344+344+1368+24+1368+1368+1368+8+1040+4+1024+24+1+7=9520`；成员和 9,513 + 尾 pad 7 = 9,520。

### 2.3 写界

- ctor 最高 `asm:116354 mov [esi+2528h],ebx`（另 116356/116357 写 [74]/[78]）；
- dtor `sub_44ACE0`（asm:116398–116464）无更高写；
- 0x2529–0x2530 为尾部 pad。

## §3 洞面前后

### 3.1 落位前（census 19:11:03）

19 段 / 8,223B：

| # | 起点–终点 | B | #143 分类 |
|---|---|---|---|
| 1 | 0x48–0x4C | 4 | header 无证据 |
| 2 | 0x74–0x7C | 8 | 活字段（ctor 写） |
| 3 | 0x80–0x114 | 148 | container@7C 内腔 |
| 4 | 0x118–0x1AC | 148 | container@114 内腔 |
| 5 | 0x244–0x374 | 304 | container[3] 内腔 |
| 6 | 0x378–0x3DC | 100 | button@374 内腔 |
| 7 | 0x3E4–0x4CC | 232 | button@374 内腔 |
| 8 | 0x4D0–0x53C | 100 | button@4CC 内腔 |
| 9 | 0x53C–0x628 | 232 | button@4CC 内腔 |
| 10 | 0x628–0x694 | 100 | button@624 内腔 |
| 11 | 0x694–0x864 | 232 | button@624 内腔 |
| 12 | 0x864–0xCD4 | 1136 | dialog@77C 内腔 |
| 13 | 0xCE5–0xCE8 | 3 | 对齐 |
| 14 | 0xDD4–0x132C | 1136 | dialog B/C 内腔 |
| 15 | 0x132C–0x1884 | 1136 | dialog C/D 内腔 |
| 16 | 0x1884–0x1CFC | 1136 | dialog D 内腔 |
| 17 | 0x1CFC–0x2110 | 1040 | 无证据块 |
| 18 | 0x2110–0x252C | 1024 | 无证据块 |
| 19 | 0x252C–0x2530 | 4 | 父级写 |

### 3.2 落位后（2026-11-27 20:51:25 文件，独立 census v3 复算）

```json
{"cls":"UITitle","size":9520,"members":35,"bases":1,
 "holes":[["0x44","0x4c",8],["0xce5","0xce8",3],
          ["0x1cf9","0x1cfc",3],["0x252c","0x2530",4]],
 "hole_bytes":18,"total_holes":4,"vptr_slot_exempt":true}
```

19 段 → 4 段逐笔：

| 落位前段 | 去向 | 类型 |
|---|---|---|
| 0x74–0x7C(8) | 新成员 `m_unk_0x74/m_unk_0x78 int` | 真字段（B，语义待补） |
| 0x80–0xCD4 的全部 9 段 | UIFrameContainer×2、[3]、3×char[344]、UIRoleDialog×4 | 子对象内腔（A-/C） |
| 0x1CFC–0x2110、0x2110–0x252C | `m_unk_0x1cfc[1040]`、`m_unk_0x2110[1024]` | 不透明块（C，内部语义未建模） |
| 0x48–0x4C(4) | 未落 | **真无证据** |
| 0xCE5–0xCE8(3) | 未落 | 对齐 pad |
| 0x1CF9–0x1CFC(3) | 新增 pad（0x1CF8 后到 0x1CFC） | 对齐 pad |
| 0x252C–0x2530(4) | 未落 | **父级写、无本类证据** |

**口径校正**：#149 卡面写「落位后应只剩 2,083B 真无证据 + 对齐」，那是 #143 在未落块时的预估；#145 把 1CFC/2110 两个块按 C 级不透明字节落了，所以落位后**总洞 18B**，真无证据 8B，对齐 6B，另有 4B 父级写。两者不矛盾，但报告不得沿用「2,083B」当前值。

### 3.3 卡面「2,083B 真无证据」六项逐段裁决

#154 卡面按 #143 早期口径列了 2,083B（4+8+3+1040+1024+4）。按落位后工作树实况逐项裁决：

| 卡面项 | 字节 | 落位后实况 | 裁决 |
|---|---:|---|---|
| `0x48` | 4 | 实际洞是 **0x44–0x4C 共 8B**（base 止于 0x44，`m_rcWindow@0x4C`）；0x48 只是其中后 4B | 卡面区间不完整；真无证据 8B |
| `0x74` | 8 | ctor `asm:116354/116355` 写 0x5A/0x18；落位已建 `m_unk_0x74/m_unk_0x78 int` | **不是无证据**；#143 把它同时标“活字段”和“真无证据”自相矛盾，本卡判为 B 级成员（有写点、无读点） |
| `0xCE5` | 3 | `m_bTimerActive@0xCE4` 后到 `m_bTimerDone@0xCE8` 的 pad | 对齐 pad，非语义空洞 |
| `0x1CFC` | 1040 | 落位为 `m_unk_0x1cfc unsigned char[1040]`（`sub_44B850` 内嵌对象 0x814 的前半，C 级） | 已由 C 级不透明块覆盖，不是“无证据” |
| `0x2110` | 1024 | 落位为 `m_unk_0x2110 unsigned char[1024]`（同一内嵌对象后半） | 同上 |
| `0x252C` | 4 | 父 ctor `asm:122557 [esi+38C0h]=3`；本类 0 访问 | 跨类写点，保持洞，不私有化 |

按当前注解重算的 4 段/18B：0x44–0x4C 8（真间隙）、0xCE5–0xCE8 3（pad）、0x1CF9–0x1CFC 3（`m_bScriptActive` 后 pad）、0x252C–0x2530 4（父写）。2,083B 中 2,072B 已由成员/不透明块覆盖，剩余与新增 pad 合计 18B；`0x74` 的 8B 必须从“无证据”改为“成员”，这是本卡对 #143 的纠正项。

### 3.4 union 等价性（6 条旧 int → 3 个 union）

落位把 6 条独立 int 成员并进 3 个 344B 按钮对象的 inline union，成员数 41→35，`binary_size` 不变：

| union 成员 | 基址 | 旧 int 绝对偏移 | union 内偏移 | 长度 | 字节覆盖 |
|---|---|---:|---:|---:|---|
| `m_RoleDataA` | 0x374 | 0x3DC / 0x3E0 | 104 / 108 | 4+4 | char[344] 覆盖 0x374–0x4CC；struct 变体 size=112 <344，union size=344 |
| `m_RoleDataB` | 0x4CC | 0x534 / 0x538 | 104 / 108 | 4+4 | char[344] 覆盖 0x4CC–0x624 |
| `m_RoleDataC` | 0x624 | 0x68C / 0x690 | 104 / 108 | 4+4 | char[344] 覆盖 0x624–0x77C |

等价性数字：三个 union 的 `max(344, 112)=344`，成员绝对跨度分别 0x374–0x4CC / 0x4CC–0x624 / 0x624–0x77C，与落位前 char[344] 完全一致；6 条 int 的绝对地址=基址+104/+108，逐条等于旧偏移（0x374+0x68=0x3DC 等），无位移、无重叠外溢；后续 `UIRoleDialog@0x77C` 起点不变。因此 union 是**纯视图合并**，不改布局与字节覆盖。

## §4 按 #143 六列逐段核已落/未落

（完整 19 行见 §3；落位动作按 #145 实际）

- **已落为私有成员**：0x74–0x7C（B int×2）——#143 等级 B，与落位一致。
- **已落为共用层成员（不私有命名）**：0x7C/0x114 container、1AC container[3]、77C/CEC/1244/179C dialog——#143 标 A-，一致。
- **已落为 C 级字节块**：0x374/4CC/624 char[344]、1CFC/2110 `m_unk`——#143 标 C「实施时需补证」，落位沿用 C，未硬造类型。
- **未落**：0x48（4B，无证据）、0xCE5（3B 对齐）、0x252C（4B，父写）——三种都不得私有化，正确。

### 4.1 19 段逐段「已落/未落」表（#143 六列 → 落位实况）

| # | 落位前段 | B | 六列类型/等级 | 落位状态 | 未落理由 |
|---|---|---:|---|---|---|
| 1 | 0x48–0x4C | 4 | header，无ctor写 | 未落 | 属 0x44–0x4C 8B 尾隙的一部分，真无证据 |
| 2 | 0x74–0x7C | 8 | int×2，B | 已落 `m_unk_0x74/0x78` | — |
| 3 | 0x80–0x114 | 148 | UIFrameContainer@7C 内腔 | 已覆盖（容器内部） | 不建私有成员 |
| 4 | 0x118–0x1AC | 148 | UIFrameContainer@114 内腔 | 同上 | 同上 |
| 5 | 0x244–0x374 | 304 | UIFrameContainer[3] 内腔 | 同上 | 同上 |
| 6 | 0x378–0x3DC | 100 | 344B 按钮@374 内腔 | 已覆盖（union char[344]） | C 级不给类型 |
| 7 | 0x3E4–0x4CC | 232 | 同按钮内腔 | 同上 | 同上 |
| 8 | 0x4D0–0x53C | 100 | 按钮@4CC 内腔 | 同上 | 同上 |
| 9 | 0x53C–0x628 | 232 | 同按钮内腔 | 同上 | 同上 |
| 10 | 0x628–0x694 | 100 | 按钮@624 内腔 | 同上 | 同上 |
| 11 | 0x694–0x864 | 232 | 同按钮内腔 | 同上 | 同上 |
| 12 | 0x864–0xCD4 | 1136 | UIRoleDialog@77C 内腔 | 已覆盖（dialog 内部） | 不建私有成员 |
| 13 | 0xCE5–0xCE8 | 3 | 对齐 pad | 未落 | 对齐 |
| 14 | 0xDD4–0x132C | 1136 | UIRoleDialog B/C 内腔 | 已覆盖 | — |
| 15 | 0x132C–0x1884 | 1136 | UIRoleDialog C/D 内腔 | 已覆盖 | — |
| 16 | 0x1884–0x1CFC | 1136 | UIRoleDialog D 内腔 | 已覆盖 | — |
| 17 | 0x1CFC–0x2110 | 1040 | 内嵌对象，C | 已落 `m_unk_0x1cfc[1040]` | 内部语义未建模 |
| 18 | 0x2110–0x252C | 1024 | 同一对象后半，C | 已落 `m_unk_0x2110[1024]` | 同上 |
| 19 | 0x252C–0x2530 | 4 | 父级写，归属未定 | 未落 | 跨类写点，不私有化 |

三段未落合计 4+3+4=11B；落位后新增 pad 0x1CF9–0x1CFC 3B，加上 0x44 前段 4B，合计 18B，与 census 4 段一致。

## §5 bases 定谳

- `UITitle` ctor `asm:116307 call sub_445AA0`。
- `sub_445AA0`（asm:110222 起）`asm:110235 mov dword ptr [esi],offset off_56AEC8` → `off_56AEC8` 是 UIWnd 表，`UIWnd.json binary_size=68`。
- `UIFrameWnd` ctor `sub_43BB70`（asm:93528）**先** `asm:93532 call sub_445AA0`，**再** `asm:93533 mov [esi],offset off_56ACB8`、`asm:93534 mov [esi+44h],0`。UITitle 从未调用 `sub_43BB70`，ctor 末尾直接写自己的表 `off_56AFD4`。
- 因此：**bases = UIWnd@0，68B**；注解 `UIFrameWnd/base72` 错。落位后 0x44–0x48 显 4B 尾隙（父 ctor 随后从 child+0x44 起写 9 dword+1 word，属父级清零，不改变子对象边界）。
- 与 #144 §3 的独立结论一致，属「两处独立同判」，不是互相引用。

## §6 尾 4B 归属

- 父 ctor `asm:122557 mov dword ptr [esi+38C0h],3`；`0x38C0−0x1394=0x252C`。
- 本类 7 方法（0x44AB90/0x44ACE0/0x44ADE0/0x44B0F0/0x44B3E0/0x450…）`[esi+252C]` 0 命中。
- 结论：该 4B 是父对象对子对象尾部的字段写，归属未定；注解不建成员、census 计 4B 洞，是**正确表达**。若后续判为 UITitle 字段，应先找到本类读点或父级字段名，不能只凭一次写就私有化。

## §7 checker 原样（20:32 实跑）

```
census: data/status/struct_holes_20261125.json (mtime 2026-11-27 19:11:03)
类             oracle尺寸 注解sizeof 差额  成员数 oracle段数 census洞字节 判定
CCBRoleState   20568     20568     +0    69    21        4486      PASS
CCBUIPanel     22112     22112     +0    11    11        284       PASS
EquipUI        266260    266260    +0    55    39        -         待落位
LineupUI       162772    162772    +0    60    48        210       待落位
MainEquipUI    209008    209008    +0    76    40        10148     PASS
MainPropUI     219984    219984    +0    36    30        -         待落位
PropUI         28892     29056     +164  95    39        19724     偏差需修
SkillUI        101940    101940    +0    39    25        -         待落位
SwordUI        402824    402824    +0    106   39        536       待落位
UIScenePanel   14236     14236     +0    100   28        285       偏差需修 (vtable≠0x56AFFC)
汇总: 10 类 · PASS 3，偏差需修 2，待落位 5；RC=1
```

`check_class.py UITitle` → `未知类 UITitle；…`，RC=1：UITitle 不在 ORACLE（8 类之后又加 R8 四类，共 10 类），本卡未扩表；是否入表由 PMO 另卡决定。

## §8 命名抽检（10 条，落位后现状）

| 偏移 | 现名 | 形态 | name_note | 等级 | 判 |
|---|---|---|---|---|---|
| 0x6C | m_nTodo_06C | 地址式 | 无 | unverified | 违规（#139 遗漏） |
| 0x70 | m_nTodo_070 | 地址式 | 无 | unverified | 违规 |
| 0x7C | m_nTodo_07C | 地址式 | 无 | A- | 违规（类型已对、名未正） |
| 0x3DC | m_nTodo_3DC | 地址式 | 无 | unverified | 违规 |
| 0x3E0 | m_nTodo_3E0 | 地址式 | 无 | unverified | 违规 |
| 0x534 | m_nTodo_534 | 地址式 | 无 | unverified | 违规 |
| 0x538 | m_nTodo_538 | 地址式 | 无 | unverified | 违规 |
| 0x68C | m_nTodo_68C | 地址式 | 无 | unverified | 违规 |
| 0x690 | m_nTodo_690 | 地址式 | 无 | unverified | 违规 |
| 0x74 | m_unk_0x74 | m_unk 占位 | 无（source 有依据） | B | 合法留白，缺 name_note |
| 0x2528 | m_bScriptRunning | 语义名 | 无 | unverified | 形态合规、证据待补 |

- 9 条 `m_nTodo_<hex>` 全部落在 #144 §7 K5；#139 五源不含 UITitle，本卡与 #144 一致判「#139 遗漏」。
- 新增 2 条 `m_unk_0x74/78` 形态合法，但没有 `name_note`；建议补「ctor 写 0x5A/0x18，本类无读点」一句。

## §9 检查点（9 条，覆盖 #154 卡面）

1. `grep -c "push    2530h"` 必须为 0；出现即边界错。
2. ctor 24 段求和必须等于 9,520（成员和 9,513+尾 pad 7）；表内每段偏移必须首尾相接，改任一类型后重跑脚本。
3. 父边界必须同时满足 `0x1394+0x2530=0x38C4` 与下一子对象 0x38D0。
4. bases 必须是 UIWnd@0/68；出现 UIFrameWnd 或 base72 即回退。
5. census 落位后必须 4 段/18B；段数变化先查是否新落/新删成员。
6. 0x44–0x4C 的 8B 尾隙（含 0x48）与 0x252C 的 4B 不得私有化，除非给出本类读点或父字段名。
7. checker 跑 `--all` 必须原样贴出（含 RC）；本类当前「未知类」。
8. 命名抽检必须覆盖 9 条 `m_nTodo_` 与 2 条 `m_unk_`，并给 #139 归属。
9. union 等价性必须给数字：6 条旧 int 的绝对偏移=union 基址+104/+108，union size=max(344,112)=344，相邻 union/后续对象起点不变；成员数 41→35 但 size 仍 9,520。

## §10 与 #143 / #144 / #145 的口径差异

- #143：19 段 8,223B、真无证据 2,083B、C 级块「实施时需补证」——**落位前**口径。
- #145：同 19 段，落 0x74/78、把 1CFC/2110 按 C 落成不透明字节；落位后 4 段/18B。
- #144：19 洞分类「4 活字段 + 13 子对象内腔 + 2 对齐」，与 #143 一致；本卡独立复核成立。
- #154：替代 #149 后新增两项要求——union 等价性（§3.4）与「2,083B」六项逐段裁决（§3.3）；结论与 #149 版一致，另纠正 #143 对 0x74 的“真无证据”误判（有 ctor 写点，应为 B 级成员）。
- 本卡：8,223B → 18B，真无证据从 2,083B（预估）降到 8B（实际），差额 2,064B 是 #145 以 C 级不透明块落位、并非证据升级；这些块的**内部语义仍未建模**，需另卡补证。

## §11 只读自证

- 本卡仅新增本报告（`?? docs/audit/2026-11-27-r8-t5-binary-check.md`）。
- `data/annotations/structs/UITitle.json` 的 `M` 是 #145 落位（mtime 20:51:25，早于本卡 claim；未提交，最近 commit 仍是 d17eda1df 2026-11-21）；本卡未改任何 annotation、未跑 pipeline 写盘命令。
- census/checker 均为只读复算；`data/status/struct_holes_20261125.json` mtime 19:11:03（落位前快照），未刷新。
