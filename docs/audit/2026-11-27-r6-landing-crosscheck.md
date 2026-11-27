# UIGameFrm + UITitle_JDHY 落位第三方核对

> 任务 #98（`tsk_01M8D82PG615R9J7PAQ1E7`）。只读卡：不改 annotation、不跑管线；写面仅 `docs/audit/`。
> 行号口径 = `original/PAL3.exe.asm` 的文件行号（不是 VA）。所有「命中/0 命中」都由本节给出的命令实跑得到。
> 结论先行：**两类当前落位都不是卡面写的数字**。JDHY 是 290,488 / 43 员 / 洞 8B；UIGameFrm 是 28,268（估算）/ 36 员 / 洞 256B。卡面的 39 员、160B、29 员、540B 在现有任何快照里都不存在。

## §0 结论表

| 项 | UITitle_JDHY | UIGameFrm |
|---|---|---|
| 注解 binary_size | **290,488**（0x46EB8） | **28,268**（0x6E6C，估算） |
| 当前成员数 | **43** | **36** |
| census 洞 | **1 段 / 8B**（0x160–0x168） | **5 段 / 256B** |
| 尺寸三证 | 分配立即数 + ctor 跨度 + 末员闭合，**三证齐** | **无分配立即数**（静态全局对象）；ctor 建链到 0x6E1C；上界 0x712C，估算 28,268 留 704B 余量 |
| oracle（#25/#26）差 | 旧 377,700→290,488（−87,212）；洞 164B→8B | 洞 444B→256B（差 −188）；尺寸只有窗口，无精确值 |
| 卡面数字 | 39 员 / 5 段 160B | 29 员 / 6 段 540B |
| 卡面数字核对 | **无来源**：HEAD 是 28 员/377,700；落位后所有快照都是 43 员/8B | **无来源**：HEAD 63 员，当前 36 员（删 38、增 11），不是 29 |
| checker 覆盖 | **不在表内**（`未知类`，rc=1） | **不在表内**（`未知类`，rc=1） |

## §1 UITitle_JDHY（290,488）

### 1.1 尺寸三证

1. **分配立即数全库唯一**：`grep -n "push    46EB8h" original/PAL3.exe.asm` → 仅 `240584`。
   ```
   240584  push    46EB8h          ; Size
   240594  call    sub_4B01D0
   ```
   `??2`（operator new）在 240585–240593 之间，`240594 call sub_4B01D0` 是 ctor 唯一调用点。
2. **ctor 跨度**：`sub_4B01D0` = asm 257244–257424。ctor 起始 `call sub_43DCD0`（UIFrameWnd 基类），随后逐个 `lea`+`call` 构造子件；最后一段构造是 257369 `lea ecx,[esi+45768h]`。
3. **末员闭合**：最后一个成员 `m_unk_0x46960`（UIRoleDialog，1,368B）从 0x46960 起，止于 `0x46960+0x558=0x46EB8`，与 size 完全相等。

**旧值 377,700**：`grep -n "5C364h" original/PAL3.exe.asm` → 0 命中；`377,700=0x5C364` 只存在于 `git show HEAD:data/annotations/structs/UITitle_JDHY.json`（HEAD 文件：binary_size 377,700 / 28 员）。落位后改为 290,488，差额 `377,700−290,488=87,212=0x154AC`，是旧注解把 Note_Item 写成 `[99]`、尾部多出 8 段伪洞的账面残影（#25 §4 已逐段说明）。

### 1.2 Note_Item 落点（0x24 × 0xDE8）

```
257358  push    offset sub_454AA0
257359  push    offset sub_4549A0
257360  push    24h             ; int（元素个数 36）
257361  lea     edx, [esi+262C8h]
257362  push    0DE8h           ; unsigned int（元素大小 3,560）
257363  push    edx
257365  call    ??_L ...        ; eh vector constructor iterator
257369  lea     ecx, [esi+45768h]   ; 下一个成员，紧接数组末端
```
`0x262C8 + 36×0xDE8 = 0x262C8 + 0x1F4A0 = 0x45768`，与下一成员起点**逐字节重合**；数组内 36 个元素全部由 `??_L` 构造（构造函数 `sub_4549A0`、析构 `sub_454AA0`），不存在部分构造。

### 1.3 43 员是否站在构造点上

扫描口径：对每个成员偏移 `off`，在 ctor 体（257244–257424）内搜 `\+offh\]`；同一命令再扩大到全文件确认方法体访问。

- **35/43 员在 ctor 内有直接 `lea` 或写点**（含 6 个 152B 容器、13 个 UIFrameContainer、3 个 UIRoleDialog、3 个 `uchar[344]` 按钮容器数组、Note_Item 等）。
- **8 员 ctor 0 命中、但有方法体访问**（不是「无写点」）：

| 偏移 | 成员 | 首次/方法写点（asm 行） |
|---|---|---|
| 0x48 | `rc tagRECT` | 263143 `mov [esi+48h], ebx`；257665 `lea ebp,[esi+48h]` |
| 0x60 | `buf char[256]` | 263148 `mov [esi+60h], ebx`；244769 `mov [esi+60h], ebx` |
| 0x11b0 | `int[4]` | 459708/460671/460680 `mov [esi+11B0h], ...`；195586 `lea edi,[esi+11B0h]` |
| 0x25af0 | `int[8]` | 262478 `mov [esi+25AF0h], edx` |
| 0x25b10 | `int[6][4]` | 213520 / 238138 / 262534 `mov [esi+25B10h], edx` |
| 0x45a18 | `int[4]` | 257948 `lea eax,[esi+45A18h]` |
| 0x45b38 | `int[2]` | 258595 `mov [esi+45B38h], edi`；261977 `mov eax,[esi+45B38h]` |
| 0x45eac | `uchar` | 261935 `mov byte ptr [esi+45EACh], 1` |

结论：这 8 个是 **POD 字段/视图片段**，首次写点在业务方法而不是 ctor；`rc` 与 `buf` 属 C 级推定（无 ctor 证据、有密集方法访问）。它们不是「凭空补的成员」，但也拿不到「ctor 构造点」这一级证据，报告按 B/C 分级。

### 1.4 洞面 8B 与 #25 的 164B

census（`data/status/struct_holes_20261125.json`）：
```
{'cls':'UITitle_JDHY','size':290488,'members':43,
 'holes':[['0x160','0x168',8]],'hole_bytes':8,'total_holes':1}
```
唯一 8B 洞在 `0x60 + 256 = 0x160` 与下一成员 `0x168` 之间。ctor 只写 `0x168` 的 byte 0 和 `0x16C` 的 dword 0：
```
257270  mov [esi+168h], bl
257271  mov [esi+16Ch], ebx
```
所以 `0x160–0x168` 这 8B 是无写点的对齐留白（buf 是 char[256]，没有尾部字段）。
#25 预测「修正后 ≈164B（2 段）」，其中第一段是 `0x158–0x170` 24B；实际 ctor 对 0x168/0x16C 有写、buf 到 0x160 截止，只剩 8B。**差额 156B 是 #25 用旧偏移推的保守上界，不是落位漏填**。

## §2 UIGameFrm（28,268 估算 / 36 员 / 256B）

### 2.1 对象是静态全局，不是 new 出来的

`g_gamefrm` 在 `data/annotations/globals.json` 的地址是 `0xDB9FD0`。启动代码直接对这块静态存储调 ctor：
```
 6425  mov ecx, offset dword_DB9FD0
 6427  call sub_44F130          ; UIGameFrm ctor
 6430  mov ecx, offset dword_DB9FD0
 6431  call sub_44F610          ; Load
```
因此**不存在分配立即数**可以当尺寸锚；卡面要求的「分配立即数唯一」对这一类不适用，只能给窗口。

窗口下界：ctor 建链把成员构造到 `+0x6E18`（`mov [esi+6E18h], eax`，122481），最后一个成员结束于 `0x6E1C`。
窗口上界：`g_gamefrm` 之后第一个不属于该对象的全局是 `g_nsub_41FA90_DC10FC @0xDC10FC`，距对象基址 `0xDC10FC−0xDB9FD0=0x712C=28,972`。
当前 size 28,268 结束于 `0xDC0E3C`，距上界还有 `0x2C0=704B`。⇒ **28,268 是保守估计，不是可证精确值**；可证的是 `[0x6E1C, 0x712C)` 这个窗口。

三条内部一致性：
- `+0x44` 的 `dword_DBA014`（0xDB9FD0+0x44）与全局同名地址一致；
- `+0xDC` 的 `g_pSceneTransitionEnd` 地址 = `0xDBA0AC` = 基址+0xDC，与 `globals.json` 的 `g_pSceneTransitionEnd @0xDBA0AC` 对上；
- `+0x148` 的 `dword_DBA118` = 基址+0x148，说明该字节是 UICaption 内按钮的全局别名，不是独立成员。

### 2.2 0xF40：1108B 结论复核（#85 原结论成立）

对象写在 ctor/dtor 里两次出现：
```
125444  mov dword ptr [esi], offset off_56B14C
125445  mov dword ptr [esi+48h], offset off_56B140
125510  mov dword ptr [esi], offset off_56B14C
125511  mov dword ptr [edi], offset off_56B140
```
`0x451800` 是 `sub ecx,48h; jmp sub_450E90` 的 adjustor thunk（`original/PAL3.exe.asm:126396–126398`，XREF `.rdata:off_56B140`），证明 `+0x48` 是第二基类子对象。
HandleInput `sub_4515E0`（126151 起）**确实访问 `+0x448/+0x44C/+0x450`**：
```
126184  mov eax, [esi+448h]
126203  mov dword ptr [esi+450h], 1
126211  fadd dword ptr [esi+44Ch]
126223  mov dword ptr [esi+450h], 0
```
这三个偏移都 `< 0x454`（1108），但 `> 0x3F4`（1012）。UISceneMap 的 1012B 装不下 ⇒ **1108 成立**；另 `sub_451200` 也写 448/44C/450（125793/125801），是 SetMode。
下一成员在 `+0x1394` 构造（`122552 lea ecx,[esi+1394h]`→`call sub_44ADE0`），`0xF40+0x454=0x1394` 逐字节闭合。

### 2.3 +0x6E10 / +0x6E14 / +0x6E18

| 偏移 | 分配（asm 行） | ctor | 存储 | 注解类型 | 与 #88 一致性 |
|---|---|---|---|---|---|
| +0x6E10 | `122403 push 0B30h`（2,864） | `sub_452580` | `122421 mov [esi+6E10h],eax` | `unsigned char *m_pGameObj` | 一致：外层 72 + 地图 panel 1,012 + 头像 panel 1,780 = 2,864；三张表 0x56AD20/0x56B1DC/0x56B19C |
| +0x6E14 | `122423 push 2B080h`（176,256） | `sub_4A1E40` | `122441 mov [esi+6E14h],eax` | `RoleStatePanel *m_nMode` | 一致：RoleStatePanel 就是 0x2B080；随后 `sub_4A4220` 工厂继续建子 UI |
| +0x6E18 | `122463 push 0EF8h`（3,832） | `sub_47DCA0` | `122481 mov [esi+6E18h],eax` | `UITitle_YXXX *m_pGameObjB` | 一致：0xEF8 与 UITitle 族尺寸同档 |

三者是**兄弟**（同一个 InitUIComponents 顺序 new），不是嵌套；#88 的 2,864 复合结构成立。

### 2.4 删除的 38 个伪字段抽样（≥8）

`git show HEAD` 的 UIGameFrm 是 63 员，当前 36 员：删 38、增 11（0x108/0x1394/0x1398/0x168/0x16c/0x290/0x294/0x298/0x38d4/0x860/0xf40）。抽样 9 个被删偏移，扫描 ctor（122358–122595）与 dtor（122290–122349）内的精确 disp：

| 被删偏移 | 旧名 | ctor/dtor 命中 | 当前覆盖它的 span | 结论 |
|---|---|---|---|---|
| 0x148 | m_nField_148 | 0/0 | m_CaptionBytes 0x108+92 | UICaption 内部，非顶层 |
| 0x198 | m_nSceneTransFlag | 0/0 | m_CameraCtrlBytes 0x16c+256 | RoleCamera/相机区内部 |
| 0x2d8 | m_nBattleResult | 0/0 | m_ListBoxDialogBytes 0x298+1480 | 对话框子对象内部 |
| 0x600 | m_nLossCount | 0/0 | m_aDialogItems 0x860+5×352 | 数组元素内部 |
| 0x8ac | m_pItemArray | 0/0 | 同上 | 数组元素内部 |
| 0xed4 | m_nUIDialogId | 0/0 | 同上 | 数组元素内部 |
| 0x1680 | m_fUIFadeAlpha | 0/0 | m_TitleBytes 0x1398+9516 | UITitle 内部 |
| 0x1ba0 | m_fTimerC | 0/0 | 同上 | UITitle 内部 |
| 0x38c0 | m_pDialog char* | **1/0** | m_TitleBytes 尾 4B（0x1398+0x2528） | 写点 `122557 mov [esi+38C0h], 3` 属 UITitle 内部字段；删「char* 顶层字段」正确，但该 4B 是活字段，应由 UITitle 建模 |
| 0x4028 | m_bGameUpdating | 0/0 | m_EmotesBytes 0x38d4+13628 | UIEmote[6] 内部 |

⇒ 38 个删除项不是「全无写点」，而是**写点属于内嵌子对象或数组元素**，删掉顶层伪字段正确；唯一要注意的是 0x38C0 的 4B 有 ctor 写 3，需确认 UITitle 在 +0x2528 有对应字段（当前 UITitle 注解待核）。

### 2.5 洞 256B 与 #26 的 444B

census：
```
{'cls':'UIGameFrm','size':28268,'members':36,
 'holes':[['0x4c','0xdc',144],['0xe0','0xf4',20],['0xf8','0x100',8],
          ['0x26c','0x270',4],['0x6e1c','0x6e6c',80]],'hole_bytes':256,'total_holes':5}
```
#26 的 444 = 144+20+8+**192**+80；当前 256 = 144+20+8+**4**+80。差 188 = 192−4。
- 192B 段是 #26 的 `0x1B0–0x270`：当时注解没有覆盖这段；当前用 `m_CameraCtrlBytes uchar[256] @0x16C` 把 `0x16C–0x26C` 全盖住（其中 0x1B0–0x26C 188B 属这段），只剩 `0x26C–0x270` 4B 对齐 pad。
- **语义债**：ctor 在 `0x164` 构造 RoleCameraCtrl76（`122549 lea ecx,[esi+164h]`→`122550 call sub_450B30`，写表 0x56B120），当前注解却把 0x164 写成 `int m_nSaveSlot`、0x168 写 `int`、0x16C 写 byte[256]，把一个 76B 类型化子对象拆成标量+字节。洞计量因此从 192 降到 4，但类型模型比 #26 退了一步；这是本卡要报的**注解债**（不在本卡写面，建议另卡）。

## §3 与 #25/#26 oracle 的差额归因

### 3.1 JDHY

| 项 | #25 oracle | 当前 | 差额 | 归因 |
|---|---|---|---|---|
| size | 290,488 | 290,488 | 0 | 一致 |
| 洞 | 164B / 2 段（预测） | 8B / 1 段 | −156 | oracle 的 `0x158–0x170` 24B 上界；ctor 对 0x168/0x16C 有写，buf 到 0x160 截止，只剩 8B |
| 成员 | 未定（要求 36 个 Note_Item 落位） | 43 | — | Note_Item 1 员 + 其余 42 员；#25 未给成员总数 |

卡面「39 员 / 5 段 160B」：**在任何 census 快照里都不存在**。全部 JDHY 快照只有两态：HEAD 前 28 员/14 段/19,396B；落位后 43 员/1 段/8B。160B 与 #25 的 164B 量级接近，推测是计划数被当成结果；报告不采用。

### 3.2 UIGameFrm

| 项 | #26 oracle | 当前 | 差额 | 归因 |
|---|---|---|---|---|
| size | 28,268（窗口估计） | 28,268 | 0 | 同一估计，未独立证明 |
| 洞 | 444B / 5 段 | 256B / 5 段 | −188 | 192B 段被 `m_CameraCtrlBytes[256]` 字节视图覆盖，只留下 4B pad |
| 成员 | 29（#26 期望） | 36 | +7 | 36 是当前落位后的真实数；29 无对应快照 |

## §4 checker 原样输出

```
$ python3 tools/r7_check/check_class.py --all
census: data/status/struct_holes_20261125.json (mtime 2026-11-27 08:57:40)
类         oracle尺寸  注解sizeof  差额  成员数  oracle段数  census洞字节  判定
EquipUI    266260    266260    +0    55     39        -          待落位 (census无条目)
LineupUI   162772    162772    +0    65     48        13928      待落位
MainPropUI 219984    219984    +0    36     30        -          待落位 (census无条目)
PropUI     28892     28892     +0    50     39        292        PASS
SkillUI    101940    101940    +0    53     25        99428      待落位
SwordUI    402824    402824    +0    106    39        536        待落位
汇总: 6 类 · PASS 1，待落位 5
rc=0
```
两类**不在 checker 表内**：
```
$ python3 tools/r7_check/check_class.py UITitle_JDHY
未知类 UITitle_JDHY；可用: EquipUI, LineupUI, MainPropUI, PropUI, SkillUI, SwordUI
rc=1
$ python3 tools/r7_check/check_class.py UIGameFrm
未知类 UIGameFrm；可用: EquipUI, LineupUI, MainPropUI, PropUI, SkillUI, SwordUI
rc=1
```
风险：checker 的 PASS 只覆盖 6 类；R6 这两张卡没有任何自动门禁，尺寸/洞回归只能靠本报告与 census 快照人工比对。

## §5 差异与建议（不执行）

1. **卡面数字修正**（供 PMO 改卡/改看板）：JDHY 43 员 / 8B / 1 段；UIGameFrm 36 员 / 256B / 5 段；不存在 39 员、160B、29 员、540B。
2. **UIGameFrm 0x164 类型债**：把 `int m_nSaveSlot@0x164`＋`int@0x168`＋`uchar[256]@0x16C` 改为 RoleCameraCtrl76@0x164（表 0x56B120，ctor `sub_450B30`），0x16C 之后的 188B 另立类型/留白；改后洞面会从 256 回升到约 444（#26 口径），这是**类型正确换洞数**，不是退化。
3. **UITitle_JDHY 0x38C0 4B**：ctor `122557 mov [esi+38C0h],3` 是 UITitle 内部字段；确认 UITitle 注解在 +0x2528 有对应成员，否则补。
4. **命名债**：JDHY 仍有 31 个 `m_unk_0x...` 成员、UIGameFrm 有 `m_nTodo_280/281/282`、`m_pGameObj`/`m_pGameObjB` 泛名；违反命名铁律，建议另卡正名（本卡只读）。
5. **方法名疑点**：JDHY methods 把 ctor `0x4B01D0` 命名为 `DestroyPages`（ctor 体明确写 vtable/构造 17 个子件，不是销毁），且把 vtable 地址 `0x56F33C` 当方法条目；建议另卡修正。
6. **checker 扩展**：把 R6 两类加入 ORACLE（真尺寸/段数/成员数/洞上限），否则本报告是唯一门禁。

## §6 只读自证

- 本卡工作树新增只有本文件：`git status --short docs/audit/2026-11-27-r6-landing-crosscheck.md` → `??`。
- 未修改 `data/annotations/`、`pal3/src/`、`data/status/`；未运行 apply/export/codegen/probe/match。
- 工作树另有他人既有 M（README、MainPropUI/PropUI/RoleStatePanel/SaleUI/SwordUI/UIGameFrm/UITitle_JDHY.json、data/status/* 等），mtime 早于本卡 08:40 开工，非本卡改动。

## §7 复现命令

```bash
grep -n "push    46EB8h" original/PAL3.exe.asm            # 240584
grep -n "push    6E6Ch\|6E6Ch" original/PAL3.exe.asm       # 只有 26E6C，无独立 0x6E6C 分配
sed -n '257244,257424p' original/PAL3.exe.asm              # JDHY ctor
sed -n '257358,257372p' original/PAL3.exe.asm              # Note_Item 0x24×0xDE8
sed -n '126151,126260p' original/PAL3.exe.asm              # HandleInput 0x448/0x44C/0x450
sed -n '122400,122500p' original/PAL3.exe.asm              # 0x6E10/14/18 构造
python3 -c "import json;d=json.load(open('data/status/struct_holes_20261125.json'));print([e for e in d['classes'] if e['cls'] in ('UITitle_JDHY','UIGameFrm')])"
python3 tools/r7_check/check_class.py --all
```
