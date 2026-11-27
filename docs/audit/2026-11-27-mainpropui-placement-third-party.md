# MainPropUI 落位第三方核对（219,984 / 30 段）

- 卡：#92 `tsk_01M8D38QFJ2K4RPH86WDP5`
- 性质：只读第三方核对。不改 annotation、不跑管线；写面 `docs/audit/`。
- 核对对象：`data/annotations/structs/MainPropUI.json`（mtime 2026-11-27 05:42:25）、#61 落位规格 `docs/specs/2026-11-27-r7-t2-mainpropui-placement.md`、#79 核对表 `docs/ui-inventory/2026-11-27-mainpropui-checklist.md`、census `data/status/struct_holes_20261125.json`。

## §0 结论

| 项 | 注解值 | 本次独立重算 | 对照 oracle | 判定 |
|---|---|---|---|---|
| sizeof | 219,984 | 219,984（base 72 + 成员和 219,912） | 219,984（#39） | 一致 |
| 成员数 | 36 | 36（逐个 type_size 求和） | #79 30 个对象级段 | 粒度不同，可解释（见 §3） |
| 洞 | census 无条目（零洞类不列） | 0 段 / 0B（0x48→0x35B50 无 gap、无 overlap） | #39 的 16,896B | 16,896B 已全部消掉；残留语义缺口见 §2.3 |
| bases | UIListBox@0 | 与注解一致（72B 基类区） | — | 一致 |
| vtable | 0x56D618（7 槽） | 未复核（不在本卡范围） | — | 未核，不作 PASS 依据 |
| checker | — | 原样「待落位 (census无条目)」 | — | 尺寸/成员/洞三项均一致；待落位是 ORACLE `landed=False` 的刻章问题 |

一句话：**219,984 / 36 员 / 0 洞三项可独立复算通过；checker 的「待落位」不是落位事实不符，是 `tools/r7_check/check_class.py` 里 MainPropUI 的 `landed` 仍为 False。**

## §1 尺寸三证

### 1.1 二进制分配立即数（不读注解）

```
original/PAL3.exe.asm:240512   push 35B50h          ; Size
original/PAL3.exe.asm:240515   call ??2@YAPAXI@Z    ; operator new(uint)
original/PAL3.exe.asm:240522   call sub_4909F0      ; ctor，全库唯一调用点
```

`grep -n "35B50h" original/PAL3.exe.asm` 只有这一处（`push 35B50h ; Size`；`240514` 的 `mov [esi+2AFBCh],eax` 属于**上一件** 353,840B 对象，不是本类）。

### 1.2 存储点（RoleStatePanel 槽）

```
original/PAL3.exe.asm:240532   mov [esi+2AFC0h],eax
```

`RoleStatePanel.json` 的 `0x2afc0` 即 `m_pMainPropUI`（MainPropUI*）。⚠️ #61 规格第 21 行写「其后 `mov %eax,0x2afbc(%esi)`」，**偏移写错**：`0x2afbc` 存的是 353,840B 子页签面板（asm:240514，`push 56630h` 那件）；证据等级 A，仍成立，只是落点应改 0x2AFC0（见 §6）。

### 1.3 ctor 建链跨度

```
original/PAL3.exe.asm:212807   lea ecx,[esi+35A1Ch]
original/PAL3.exe.asm:212810   call sub_439030      ; UI3DCtrl，308B（0x134）
```

0x35A1C + 0x134 = **0x35B50**，与分配立即数闭合。ctor 之后（212811 起）只回写 0x25B80 字段，不再构造新子对象。

### 1.4 成员 span 闭合（独立实现，只读注解）

- base：`bases=[UIListBox@0]`，UIListBox binary_size=72。
- 成员：从 0x48 到 0x35B50，按每个成员 `offset + type_size` 排序后**相邻无间隙、无重叠**。
- 72 + 219,912 = **219,984**。

## §2 洞字节归因（16,896B → 0）

### 2.1 前后快照

| 时点 | 成员 | 洞段 | 洞字节 | 出处 |
|---|---|---|---|---|
| #61 落位前 | 80 | 34 | 16,896 | `data/status/archive/struct_holes_before_mainpropui_20261127.json` |
| #61 落位后 | 36 | 0 | 0 | `data/status/archive/struct_holes_after_mainpropui_explicit_20261127.json`（零洞类由同 v3 口径内存重算落档） |
| 当前 census | 36 | 无条目 | — | `struct_holes_20261125.json`（零洞类不列） |

### 2.2 16,896B 四类与消解方式（对照 #39 归因）

| 类 | #39 字节 | 旧成因 | 落位后如何消掉 | 现在是否真的建模 |
|---|---|---|---|---|
| A 步长错位 | 168（21 段×8） | 注解按 0xA0 步长放 UIFrame 系列 | 改 0x98 步长（0x180/0x218/0x2B0，块尾 0x348） | 是（容器类型+偏移） |
| B 大数组误建模 | 1,984（96+896+896+96） | `UIParticle[16][7]` vs 128×584×2 | 改两段 `UIParticle[128]`@0x1300/0x13700 | 是（数组类型+计数闭合） |
| C 记录内部 | 7,012（8 段） | 0x26FC 记录内部字段未建模 | 整段并入 `m_pageRecords` uchar[49,916]@0x25B8C | **否**（不透明块，内部字段仍未建模） |
| D 尾跨对象 | 7,732（1 段 0x33D1C–0x35B50） | 注解尾部越界/缺成员 | 由 `m_roleDialog`、`m_unk_0x3378C`…`m_scaleCtrl` 连续成员覆盖 | 部分（对象级有类型，内部字段未逐段核） |

### 2.3 残留口径（必须与「0 洞」一起读）

- census 的 0 洞是**算术口径**：成员表首尾相接，没有未覆盖字节。
- #79 的 7 行「无构造间隙」合计 216B（0x25B00 140、0x31E78 16、0x32180 16、0x341D4 16、0x3489C 4、0x355FC 20、0x35A18 4）**不是消失，而是被吸收进成员**：140/16/16/16 进入对应 `m_unk_*` uchar 块，4/20 进入 `m_gaugeIndex`/`m_listIndex`（20=4+16）。它们大多只有标量写、无对象构造，属真实布局，但语义未定。
- C 类 7,012B 与 D 类 7,732B 的「洞消失」也是**并入不透明成员**，不等于内部字段已建模。对外只能说「census 洞=0；语义未建模字节仍存在（pageRecords 内部 + 尾部对象内部）」。

## §3 30 段逐段对照（#79 对象级 → 注解成员）

#79 表 30 行合计 219,984（=sizeof）。用脚本把每行区间与注解成员相交，结果：

| # | 区间 | 长度 | 注解成员（offset） | 关系 |
|---|---|---|---|---|
| 1 | 0x0000–0x0180 | 384 | rc(0x48)、m_nBkWndX(0x58)、m_nBkWndY(0x5C)、m_unk_0x60(0x60)、m_pageFlags(0x168) | 1 段拆 5 员（base 72B 无成员） |
| 2 | 0x0180–0x0510 | 912 | m_unk_0x180、0x218、0x2B0、m_sharedTabBarBlock(0x348) | 1 段拆 4 员 |
| 3 | 0x0510–0x1128 | 3,096 | —（落在 m_sharedTabBarBlock 0x348[3720] 内） | 共用层整块，无独立成员 |
| 4 | 0x1128–0x11C0 | 152 | —（同上） | 共用层整块 |
| 5 | 0x11C0–0x11D0 | 16 | —（同上，块尾状态） | 共用层整块 |
| 6 | 0x11D0–0x1268 | 152 | m_unk_0x11D0 | 1:1 |
| 7 | 0x1268–0x1300 | 152 | m_unk_0x1268 | 1:1 |
| 8 | 0x1300–0x13700 | 74,752 | m_particlePoolUpdateByMode | 1:1（128×584） |
| 9 | 0x13700–0x25B00 | 74,752 | m_particlePoolLoadLibrary | 1:1（128×584） |
| 10 | 0x25B00–0x25B8C | 140 | m_unk_0x25B00 | 1:1（原「无构造间隙」） |
| 11 | 0x25B8C–0x31E78 | 49,900 | m_pageRecords(0x25B8C，49,916) | 段尾 16B 落在同一成员内 |
| 12 | 0x31E78–0x31E88 | 16 | —（m_pageRecords 尾部） | 原「无构造间隙」，并入 pageRecords |
| 13 | 0x31E88–0x32180 | 760 | m_unk_0x31E88（UIFrameContainer[5]） | 1:1 |
| 14 | 0x32180–0x32190 | 16 | m_unk_0x32180 | 1:1（原「无构造间隙」） |
| 15 | 0x32190–0x33234 | 4,260 | m_slotRecords | 1:1 |
| 16 | 0x33234–0x3378C | 1,368 | m_roleDialog | 1:1 |
| 17 | 0x3378C–0x33E44 | 1,720 | m_unk_0x3378C（UIButton[5]） | 1:1 |
| 18 | 0x33E44–0x341D4 | 912 | m_unk_0x33E44（UIFrameContainer[6]） | 1:1 |
| 19 | 0x341D4–0x341E4 | 16 | m_unk_0x341D4 | 1:1（原「无构造间隙」） |
| 20 | 0x341E4–0x3489C | 1,720 | m_unk_0x341E4（UIButton[5]） | 1:1 |
| 21 | 0x3489C–0x348A0 | 4 | m_gaugeIndex | 1:1（原「无构造间隙」） |
| 22 | 0x348A0–0x348F4 | 84 | m_unk_0x348A0 | 1:1 |
| 23 | 0x348F4–0x3498C | 152 | m_unk_0x348F4 | 1:1 |
| 24 | 0x3498C–0x350AC | 1,824 | m_unk_0x3498C（UIFrameContainer[12]） | 1:1 |
| 25 | 0x350AC–0x35144 | 152 | m_unk_0x350AC | 1:1 |
| 26 | 0x35144–0x355FC | 1,208 | m_itemList | 1:1 |
| 27 | 0x355FC–0x35610 | 20 | m_listIndex(0x355FC)、m_unk_0x35600 | 1 段拆 2 员（原「无构造间隙」=4+16） |
| 28 | 0x35610–0x35A18 | 1,032 | m_unk_0x35610、0x35768、0x358C0（3×UIButton 344） | 1 段拆 3 员 |
| 29 | 0x35A18–0x35A1C | 4 | m_scaleIndex | 1:1（原「无构造间隙」） |
| 30 | 0x35A1C–0x35B50 | 308 | m_scaleCtrl（UI3DCtrl） | 1:1，ctor 尾闭合 |

计数核对：4 行（3/4/5/12）整段落在两个多成员块内；其余 26 行含 36 员（行1×5、行2×4、行27×2、行28×3、其余 22 行×1）。5+4+2+3+22=36，与注解成员数一致。

## §4 共用层 0x348/0x3E0/0x478 命名检查

`MainPropUI.json` 在 0x348–0x11D0 区间**只有一个成员**：

```
0x348  m_sharedTabBarBlock  unsigned char[3720]
source: 共用层页签栏整块（#51 §4）：3×152 容器 0x348/0x3E0/0x478 +
        9×344 页签 0x510..0xFD0(步长 0x158) + 152 Effect 页签 0x1128 +
        16B 状态 0x11C0；ctor 只建空容器，运行期由 sub_491630 灌入，
        故不拆成 MainPropUI 私有成员
```

grep 结果（成员名/类型域）：
- `stp_` / `StpBar` / `m_frame152` / `m_btn344` / `m_topFrame` 作为**成员名**均 0 命中；旧拟用名只出现在若干成员的 `source`「命名修订」说明里（如 0x180 的 `m_topFrame0`、0x11D0 的 `m_frame152_0`），不是生效名。
- 0x348/0x3E0/0x478 没有独立成员条目，也没有被命名成任何私有控件。**符合「共用构建层，不冒认私有成员」的要求。**

## §5 checker 一致性

仓库原样运行：

```
$ python3 tools/r7_check/check_class.py MainPropUI
census: data/status/struct_holes_20261125.json (mtime 2026-11-27 07:40:52)
类       oracle尺寸  注解sizeof  差额      成员数     oracle段数  census洞字节  判定
------  --------  --------  ------  ------  --------  ---------  ------
MainPropUI  219984    219984    +0      36      30        -          待落位 (census无条目)

汇总: 1 类 · 待落位 1
  MainPropUI oracle=219984 段数=30 出处=#39 oracle + #51 清单
rc=0
```

`--all`：6 类 · PASS 1（PropUI）、待落位 5，rc=0。

判定与独立算法的一致性：
- 尺寸/成员：checker 与独立重算完全一致（219,984 / 36）。
- 洞：checker 显示 `-` 是因为 MainPropUI 已零洞、census 不列该类（工具对零洞类返回 None）；这不是「缺数据」，与 §2 的 0 洞一致。
- 「待落位」来自 `tools/r7_check/check_class.py` 的 `ORACLE['MainPropUI']['landed']=False`（#80 入表时 #61 尚未验收），不是尺寸或洞不符。
- 内存置 `landed=True` 后原样返回：

```python
{'cls':'MainPropUI','oracle':219984,'size':219984,'diff':0,'members':36,
 'oracle_segments':30,'hole_bytes':None,'total_holes':None,
 'verdict':'PASS','notes':['census无条目'], ...}
```

一行修法（tools/ 不在本卡写面，交 PMO）：把 `ORACLE['MainPropUI']` 的 `landed` 改为 `True`。改后本类应由「待落位」变 PASS，其余 5 类读数不变。

## §6 #61 规格回改清单（本卡发现）

1. **存储偏移写错（A 级证据的落点错）**：`docs/specs/2026-11-27-r7-t2-mainpropui-placement.md:21` 写「其后 `mov %eax,0x2afbc(%esi)` + `call 0x4909F0`」。实际：
   - `0x2AFBC` = 353,840B 子页签面板（asm:240514，紧随 `push 56630h` 那件）；
   - MainPropUI 指针 = `asm:240532 mov [esi+2AFC0h],eax`（在 ctor 返回后的下一分配块开头）。
   建议改为「ctor 返回后存 RoleStatePanel+0x2AFC0（m_pMainPropUI）」。
2. **全局 census 数字需带时点**：第 13 行「全库 802,176→785,280B，差正好 16,896B」是 #61 当时读数；当前 `struct_holes_20261125.json` 已是 198 类/757,156B（后续 #80/#90 等卡又改了别的类）。建议补「截至 #61 落位时」或去掉全局数，只保留类级 80/34/16,896→36/0/0。
3. **「0 洞」措辞**：建议统一写成「census 0 洞；216B 原间隙已并入不透明成员，pageRecords 内部与尾部对象内部语义未建模」，避免读者把 0 洞理解成「全部字节已建模」。

## §7 只读自证

- 本卡只新增本报告：`git status --short` 中 `docs/audit/2026-11-27-mainpropui-placement-third-party.md` 为 `??`。
- 工作树既有 M（非本卡所改，mtime 均早于本卡开工 07:33）：`MainPropUI.json` 05:42:25、`RoleStatePanel.json`、`SwordUI.json`、`UIGameFrm.json`、`README.md`、`data/status/*` 等（`git status --short` 共 20+ 项，略）。
- 未修改 `data/annotations/`、`pal3/src/`；未运行 `pipeline/cli.py`、`apply`、`export`、`codegen`、`probe`、`match`、`loop`。
- 只读命令：`grep`/`awk` 读 asm、`python3` 读注解与 census、`tools/r7_check/check_class.py`（只打印，不写文件）。
- **操作瑕疵（如实记录）**：核对过程中为看 `tools/census_struct_holes.py` 参数，直接运行了该脚本（无 `--help` 保护），它会写 `data/status/struct_holes_20261125.json`。运行后 `_meta` 与运行前一致（198 类/961 洞/757,156B/6 unresolved/57 豁免），但文件 mtime 变为 07:47:16；无法逐字节证明与运行前完全相同（该文件在开工前已是他人改动的 M 状态）。此后未再运行任何会写文件的工具。

## §8 复现命令

```bash
cd /home/peng/workspace/PAL3Decomp
grep -n "35B50h" original/PAL3.exe.asm                 # 1 处：240512
sed -n '240512,240534p' original/PAL3.exe.asm          # new→ctor→存 2AFC0
sed -n '212807,212811p' original/PAL3.exe.asm          # ctor 尾 35A1C+308
python3 tools/r7_check/check_class.py MainPropUI
python3 - <<'PY'                                       # 独立 span 闭合
import json,re,os
d=json.load(open('data/annotations/structs/MainPropUI.json'))
# type_size 按 structs/*.json binary_size、数组展开、tagRECT=16（见 §1.4）
PY
```
