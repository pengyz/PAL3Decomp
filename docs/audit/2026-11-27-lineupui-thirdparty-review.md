# LineupUI 落位第三方核对（#108）

> 只读核对：本报告只新增本文件，不改 `data/annotations/`、不跑 apply/export/codegen/probe/match。
> 时点：2026-11-27 12:15 起；HEAD `140c59b5`（08:23:23 +0800）。

## 0 结论表

| 项 | 卡面 | 本次实测 | 判定 |
|---|---|---|---|
| sizeof | 162,772 / 0x27BD4 | **162,772 / 0x27BD4** | 一致（三证，见 §1） |
| 成员数 | 60（spec） | **60** | 一致 |
| 残洞 | **282B / 5 段** | **210B / 4 段** | **卡面数字是旧快照**；当前 census 与 #83 spec 都是 210B/4 段 |
| 双池 | 128×584 @0x1258/0x13658 | **UIParticle[128]×584，两处** | 一致；旧 112×584 无类型残留 |
| 尾块 | 0x27154–0x27BD4 按 `sub_47EC00` | **2,432 + 256 = 2,688B，写界到 0x27BD0** | 一致；无 220B 对齐成员 |
| checker | 判定与洞面自洽 | LineupUI **210/4、待落位** | 尺寸/洞一致；「待落位」来自 `landed:False` 陈旧配置 |

一句话：**162,772 与 60 员成立；282B/5 段不成立（当前 210B/4 段）；四个残洞全部有真实读写，不是「改名把洞藏起来」，而是注解未建模。**

## 1 三证独立重算

### 1.1 分配立即数

```
asm:240566  push    27BD4h          ; Size      ← 全库 grep -c "push    27BD4h" = 1
asm:240567  mov     [esp+68h+var_4], edi
asm:240568  mov     [esi+2AFC8h], eax          ; 上一件 402,824（SwordUI）
asm:240569  call    ??2@YAPAXI@Z
asm:240576  call    sub_47E5C0                ; LineupUI ctor
asm:240586  mov     [esi+2AFCCh], eax          ; RoleStatePanel.m_pLineupUI
```

`grep -c "27BD4h" original/PAL3.exe.asm` = **1**（仅 240566）；`grep -c "push    27BD4h"` = **1**。0x27BD4 = 162,772。

### 1.2 ctor `sub_47E5C0` 建链求和

ctor 体（asm:187079–187258）内的构造点共 **48 个对象**，分组如下（`lea`/`??_L`/`call` 均在体内）：

| 组 | 数量 | 单元尺寸 | 小计 |
|---|---|---|---|
| UIFrameContainer（`sub_4422E0`，含 `??_L` 5/5/4 组） | 27 | 152 | 4,104 |
| 344B 段（`sub_43A770`，表 0x56AC70） | 11 | 344 | 3,784 |
| `sub_439030` 段（0x25AE4/0x25C18） | 2 | 308 | 616 |
| UIPushButton（`sub_440740`，表 0x56AD88） | 6 | 248 | 1,488 |
| UIParticle 双池（`??_L(push 80h, push 248h)`） | 2 | 128×584 | 149,504 |
| 头块 0x48–0x170 的标量/数组（rc/bkWndX/Y/i/j/buf/m_IsMsg/m_Is） | — | — | 294 |
| 0x25AD8 组（`m_aParGroupOn uchar[8]` + `m_nCurParGroup int`） | — | 8 + 4 | 12 |
| 尾块 `m_lineupScratch` + `m_lineupActionState` | — | 2,432 + 256 | 2,688 |
| 基类 UIListBox | 1 | 72 | 72 |
| 残洞（见 §2） | — | 2+16+128+64 | 210 |
| **合计** | **48** | | **162,772** |

脚本复核：`sum(member_size)=162,490`；`72 + 162,490 + 210 = 162,772`。48 个构造点与 oracle 的 48 段同数。
（注：上表 0x25AD8 组 12B 是首版漏列项；补上后各行分组合计=162,772。头块仍为 294（16+20+256+1+5），不是 306；12B 不属于头块。）

### 1.3 写界

- ctor 体直接 `[esi+disp]` 最高 **0x2705C**（第 6 个 UIPushButton 的起点），其尾 0x2705C+248 = **0x27154**。
- ctor 末尾 `asm:187249 call sub_47EC00`；该函数写 `0x27154/0x27158`、`rep stosd` 24B @0x2715C、`rep stosd` 2,400B @0x27174，再写 `0x27AD4`…`0x27BD0`，**最高写 `[edx+27BD0h], bl`（1B）→ 写界 0x27BD4**。
- 结论：建链 + 尾块初始化覆盖到类尾 0x27BD4，无「类尾之外」写点。

## 2 残洞：卡面 282B/5 段不成立，实测 210B/4 段

census（`data/status/struct_holes_20261125.json`，mtime 12:08:13）与自写重算（import `tools/census_struct_holes.type_size`）一致：

| 段 | 长度 | 写点（asm 行号 + 原文） | 读/消费 | 为何未闭合 |
|---|---|---|---|---|
| 0x16E–0x170 | 2 | `187104 mov [esi+168h], bl`；`187105 mov [esi+169h], bl`；`187106 mov [esi+16Ch], ebx` | — | **不是 pad**：dword @0x16C 占 0x16C–0x16F，覆盖洞的 0x16E–0x16F；注解把 `m_Is` 写成 `uchar[5]@0x169`（169–16D）与 dword 重叠，才留下 2B。修法：`m_Is uchar[3]@0x169` + `int@0x16C` |
| 0x1118–0x1128 | 16 | `192922 lea edi,[esi+1118h]`；`192923 mov [esi+111Ch], ebx`；`192924 mov dword [edi],26h`；`192925 mov [esi+1120h],94h`；`192928 mov [esi+1124h],ecx`；`192937 push edi` 作为 StpBa 资产的 rect 传入 `call [edx+1Ch]` | 同上，作 rect 消费 | 16B 是一个 rect（x/y/w/h 四次写），未建模；不是对齐 |
| 0x25A58–0x25AD8 | 128 | `192945 mov [esi+25A58h],edx`；`192942 [25A5Ch]`；`192948 [25A60h]`；`192951 [25A64h]`；`193029 [25A68h]`；`193026 [25A6Ch]`；`193036 [25A70h]`；`193037 [25A74h]`；`193001 [25A78h]`；`192998 [25A7Ch]`；`193009 [25A80h]`/`193010 [25A84h]`… | `193311 mov ebp,[edi+25A58h]`；`193312 lea ebx,[edi+25A58h]`（按基址走查） | 页签矩形缓存（≥8×16B 已见写），语义未定；不是改名藏洞 |
| 0x26764–0x267A4 | 64 | 写点（4×16B 全写）：`187966 lea ebx,[esi+26764h]`；`187975 mov [ebp+0],edx`、`187977 mov [ebp+4],eax`、`187979 mov [ebp+8],edx`、`187981 mov [ebp+0Ch],ecx`（`ebp=ebx`，循环 4 次、`add ebx,10h` @187998）；另有 `192727 lea ecx,[edi+26764h]` 把该区作参数传给 `sub_445FA0` | 同上（4 个 rect） | **4×16B=64B 四个 rect 全部写满**（x/y/w/h）；不是段间 pad，属未建模成员 |

补充：
- 4 段合计 **2+16+128+64=210B**，与 census `hole_bytes=210 / total_holes=4` 一致。
- **卡面 282B/5 段**在当前仓库没有任何对应文件：census=210/4，#83 spec §6=210/4；旧 13,928B/5 段是落位**前**的 `before` 快照。282 既非 before 也非 after，判定为旧中间稿数字（#83 早期版本），**报告与看板应改用 210/4**。
- #83 spec §2 求和行写「220(对齐)」，与实测 210 差 10B；原因是该行把 `0x16E` 的 2B 洞同时算进 296 头块、又单列 220 对齐，**算术重复计 10B**。正确口径：`72 + 162,490(成员) + 210(残洞) = 162,772`。

## 3 双池 128×584 与旧 112×584

注解：
- `0x1258 m_btnPar UIParticle[128]`（74752B）
- `0x13658 m_btnPar2 UIParticle[128]`（74752B）
- 两段相邻：0x1258+0x12400 = **0x13658**；0x13658+0x12400 = **0x25A58**（残洞起点），闭合。

ctor 证据：`187159 push 80h` / `187160 lea eax,[esi+1258h]` / `187161 push 248h`；`187166 push 80h` / `187167 lea ecx,[esi+13658h]` / `187168 push 248h`；两次 `??_L`。

旧 112×584：
- `grep -rn "UIParticle\[112\]\|112×584"` 在 `data/annotations/`、`asm/pal3/`、`pal3/src/` 只命中 **source/note 的「旧视图 112×584 作废」说明文字**，没有任何 typed 成员或导出结构。
- `pal3/src/Misc/LineupUI.h:43-44` 已是 `UIParticle m_btnPar[128]` / `m_btnPar2[128]`。
- 结论：旧 112 已清除，仅留历史说明；不需要再改。

## 4 尾块与对齐

`sub_47EC00`（asm:187462–187500，CODE XREF `sub_47E5C0+314`）逐条：
- `[27154]=0`、`[27158]=0`（2 dword）
- `lea edi,[edx+2715Ch]`、`ecx=6`、`rep stosd` ⇒ 24B
- `ecx=258h`（600 dword）、`lea edi,[edx+27174h]`、`rep stosd` ⇒ 2,400B
- 以上 8+24+2,400 = **2,432B** = `m_lineupScratch[2432]@0x27154`，尾 0x27154+0x980 = **0x27AD4**
- 再写 `27AD4/27AD8/27ADC/27AE0`、`27BA4` 起 6 dword、`27BB8` 区、`27BC0=-1`、`27BC4`、`27BC8/9/A/B/C`、`27BD0` ⇒ **256B** = `m_lineupActionState[256]@0x27AD4`，尾 0x27BD4。

对齐：注解里没有 220B 的成员，也没有把对齐字节落成成员；尾块两员 2,432+256=2,688 精确到类尾。**220B 只出现在 #83 spec 的求和行（且与实测 210 差 10B），是文档算术问题，不是布局问题。**

## 5 核对器原样输出

```
$ python3 tools/r7_check/check_class.py --all
census: data/status/struct_holes_20261125.json (mtime 2026-11-27 12:08:13)
类       oracle尺寸  注解sizeof  差额      成员数     oracle段数  census洞字节  判定
------  --------  --------  ------  ------  --------  ---------  ------
EquipUI  266260    266260    +0      55      39        -          待落位 (census无条目)
LineupUI  162772    162772    +0      60      48        210        待落位
MainPropUI  219984    219984    +0      36      30        -          待落位 (census无条目)
PropUI  28892     28892    +0      50      39        292        PASS
SkillUI  101940    101940    +0      39      25        -          待落位 (census无条目)
SwordUI  402824    402824    +0      106      39        536        待落位
汇总: 6 类 · PASS 1，待落位 5
rc=0
```

判定自洽性：
- LineupUI 行 `162772/162772 +0 60 48 210` 与 §1/§2 完全一致；「待落位」不是尺寸/洞不符，而是 `tools/r7_check/check_class.py:46` 的 `landed:False`（#83 已于 11:02 验收，应改 True）。
- 内存置 `landed=True` 后 `check_one` 返回：
  `{'cls':'LineupUI','oracle':162772,'size':162772,'diff':0,'members':60,'oracle_segments':48,'hole_bytes':210,'total_holes':4,'verdict':'PASS','notes':[]}`
- 修法一行：`"LineupUI": {"sizeof": 162772, "segments": 48, "landed": True, ...}`（tools/ 不在本卡写面，不执行）。

## 6 发现与建议（不代改）

1. **卡面 282B/5 段应改为 210B/4 段**；看板/README 若引用卡面数，会与 census、spec 不一致。
2. **0x16E–0x170 是注解类型错位，不是 pad**：`m_Is uchar[5]@0x169` 与 ctor `mov dword [esi+16Ch], ebx` 重叠；建议拆 `uchar[3]@0x169` + `int@0x16C`，洞 2B 归零（需 apply/check）。
3. **0x1118–0x1128 是 16B rect 成员**（`sub_47ECB0` 写入并作为 StpBa 的 rect 传入），建议建模 `tagRECT@0x1118`。
4. **0x25A58–0x25AD8 是页签矩形缓存**（9 个 `StpCtl\*` 资产的 rect，至少 8×16B 已写），建议建模为 `tagRECT[8]@0x25A58`（长度待页签数证据，暂不硬定 9）。
5. **0x26764–0x267A4 是 4×16B=64B 的 rect 数组**（`sub_47ECB0` 循环 4 次写满 `+0/+4/+8/+C`，步长 16B），不是段间 pad；建议建模 `tagRECT[4]@0x26764`，长度/顺序由该循环确定。
6. **#83 spec 的求和行**「220(对齐)」与 census 的 210 差 10B，是重复计了 0x16E 的 2B；建议把求和行改为 `72+162,490+210=162,772`，并在 §6 表头写「210B/4 段」。
7. **checker `landed` 陈旧**：LineupUI 已验收，`landed` 应为 True；否则六类永远 5 个「待落位」，看板无法反映真实落位状态。

## 7 只读自证

- 本卡只新增本文件：`git status --short docs/audit/2026-11-27-lineupui-thirdparty-review.md` 为 `??`。
- 未修改 `data/annotations/`、`pal3/src/`、`data/status/`；未运行 apply/export/codegen/probe/match。
- 读取的既有文件：`data/annotations/structs/LineupUI.json`（mtime 10:47）、`data/status/struct_holes_20261125.json`（12:08:13）、`docs/specs/2026-11-27-r7-t5-lineupui-landing.md`、`original/PAL3.exe.asm`。
