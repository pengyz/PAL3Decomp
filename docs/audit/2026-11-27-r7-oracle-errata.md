# R7 oracle 数字勘误合并（#65）

> 任务：tsk_01M8CSK60QSARBZ8ZYPGG4。只读汇总，不重新取证、不改注解、不跑管线。
> 目标：把 R7 已定稿的五类 oracle 及其已被证伪/修正的描述，收敛成一份单一真值源，并让 `tools/r7_check/check_class.py` 与之一致。

## §0 一句话结论

**11 条勘误全部有产物支撑**（#62 四条描述性勘误 + #63 七条上游变更），其中 **0 条改动「真尺寸 / oracle 段数」**，**7 条改的是「段性质 / 类型 / 归属 / 判据」**（即尺寸不变、语义与验收判据要跟着改）。
五类真值表见 §3；`check_class.py` 的尺寸/段数/洞上限与真值表**逐项一致**，本轮只加 errata 引用注释、不改任何数值，`--all` 实跑 rc=0（§4）。

## §1 口径与复现

- 只读来源（本轮不重新取证，只做引用与比对）：
  - `docs/audit/2026-11-27-r5r7-landed-vs-oracle.md`（#62，176 行）§4 的四条 oracle 勘误。
  - `docs/ui-inventory/2026-11-27-r7-conflict-adjudication.md`（#63，178 行）§8「改了上游哪些结论」七条 + §2 结论总表。
  - `tools/r7_check/check_class.py`（#64，常量表 `ORACLE`）。
- census：`data/status/struct_holes_20261125.json`，mtime **2026-11-27 04:31:10**（本轮 `--all` 时点）。
- 复现命令：

```bash
cd /home/peng/workspace/PAL3Decomp
# 1) 勘误来源原文
grep -n "P-2\|P-3\|P-4\|S-1" docs/audit/2026-11-27-r5r7-landed-vs-oracle.md
sed -n '131,141p' docs/ui-inventory/2026-11-27-r7-conflict-adjudication.md
# 2) 脚本常量表与实跑
sed -n '25,60p' tools/r7_check/check_class.py
python3 tools/r7_check/check_class.py --all
```

实测输出（`--all`，04:47 与 04:56 两次一致，census mtime 04:31:10）：

```
类       oracle尺寸  注解sizeof  差额      成员数     oracle段数  census洞字节  判定
EquipUI  266260    266260    +0      23      39        15960      待落位
LineupUI 162772    162772    +0      65      48        13928      待落位
MainPropUI 219984  219984    +0      36      30        -          待落位 (census无条目)
PropUI   28892     28892     +0      50      39        292        PASS
SkillUI  101940    101940    +0      53      25        99428      待落位
汇总: 5 类 · PASS 1，待落位 4；rc=0
```

## §2 勘误清册（11 条）

判定口径：**oracle 错**＝上游定稿描述与产物不符；**口径不同**＝两侧都对、只是计量单位/命名不同；**实测错**＝本轮发现是下游读错（本次 0 条）。
证据指针均为「文件:行 + asm 行号」，本轮全部沿用上游已跑过的同一条指令，未另取新证。

| # | 来源卡 | oracle 原值（说法） | 实测/真值 | 判定 | 证据指针 |
|---|--------|--------------------|-----------|------|----------|
| E1 | #62/#36 | PropUI `0x68A8–0x68B8`（16B）是「对齐间隙」 | **活跃区**：int + float + 2×byte 混合视图；被 #52 的 `int[7]`（0x689C–0x68B8）吸收 | oracle 错（描述） | `2026-11-27-r5r7-landed-vs-oracle.md:129`；asm:164626 `mov dword [esi+68A8h],14h`、165973/165976 fadd/fst `[esi+68B0h]`、165949/165950/166380/166381 写 0x68B4/0x68B5 |
| E2 | #62/#36 | PropUI `0x70D0–0x70D8`（8B）「未写（无构造、无字段）」 | **有写读**的对象指针域 | oracle 错（描述） | 同上 `:130`；asm:165097/165108 写 0x70D4/0x70D0，165700/165708/167700 读 |
| E3 | #62/#36 | PropUI `0x4D68–0x4DD0`（104B）「纯对齐间隙」 | 低 80B 未写、**高 24B 有常量写**（44h/41h/56h 等） | oracle 错（描述） | 同上 `:131`；asm:163372–163379 |
| E4 | #62/#22 | SaleUI `0x10564` 是「dword 指针字段」 | **int 索引**（`m_nLastGridItemIndex`），全库仅 3 处引用且无 lea/解引用 | oracle 错（类型） | 同上 `:132`；asm:141136 清零、150262 读比较、150274 回写 |
| E5 | #63/#44 | LineupUI 粒子池 = `UIParticle[16][7]`（**112×584**） | **两个独立 128 元素池**：`m_btnPar[8][16] @0x1258` + `m_btnPar2[8][16] @0x13658`（各 74,752B，索引 = 组号×16×584） | oracle 错（真值 128） | `2026-11-27-r7-conflict-adjudication.md:135`（§8 表行）、`:32`（C1 结论）、§3 行41–59；asm:187159–187168 两次 `push 80h`/`push 248h`；188497–188501 索引、188535 `cmp edi,10h` |
| E6 | #63/#44 | LineupUI bases = `UIFrameWnd@0` | **`UIListBox@0`**（ctor 首调 `sub_43DCD0` 写 `off_56AD20`；两基类均 72B ⇒ 尺寸/mangle 不变，Render 链改走 `UIListBox::Render`） | oracle 错（归属） | `:136`（§8 表行）、`:33`（C2 结论）、§4 行69–83；asm:187098 call sub_43DCD0 → 96584 `mov [esi],offset off_56AD20` |
| E7 | #63/#54 | 共用层判据「ctor 里有没有 `call A_k`」 | **判据不成立**（四个 ctor 均不直接调 A 族）；改用三条：A_k 写该偏移且非宿主方法 / A5 由 wrapper `sub_49F2E0` 以宿主为 this 调用 / 同一套控件在三宿主偏移各异 | oracle 错（判据） | `:137`（§8 表）、§7 行121 |
| E8 | #63/#43 | `InitEquipUI@0x4AB6B0` 归属待定 | 属 **402,824B SwordUI**（ecx=`[esi+2AFC8h]`），资产 `SwordRemark.tga`；应从 EquipUI 方法表删 | oracle 错（归属） | `:138`（§8 表）、§5 行85–101；asm:240616/240618、250513 |
| E9 | #63/#43 | EquipUI 四个页签方法地址待定 | 分属 `[2AFB8h]`（StateUI）/`[2AFBCh]`（353,840B）/`[2AFC0h]`（MainPropUI）三宿主；EquipUI 自用 `sub_49E840`（`setSubTab2` 保留） | oracle 错（归属） | `:139`（§8 表）、§5 行84–100；asm:240815–240826、197546 |
| E10 | #63/#43 | EquipUI 宽高 `bkWndX/Y@0x48/0x4C` | 宽高在 **`0x58`/`0x5C`**（写 320h/258h=800×600），`0x48/0x4C` 无写点；按 #51 row2 头块整块落（+0x10/+0x14） | oracle 错（偏移） | `:140`（§8 表）、§6 行114–118；asm:223667/223668 |
| E11 | #63/#51 | row32「ctor 未写 vtable」（6×344B 元素） | 元素 ctor `sub_43A770` **写 `0x56AC70`**（表头 .rdata:535638，与 UIButton `0x56AD64` 不同表）⇒ 元素有表，但仍不能写 `UIButton*` | oracle 错（描述） | `:141`（§8 表）；`2026-11-27-r7-placement-exec-plans.md:107`/`:199`；asm:91334/91403 |

> 说明：E1–E4 是 #62 对 #36/#22 的勘误；E5–E11 是 #63 对 #44/#54/#43/#51 的七条上游变更（#63 自己已列入 §8，本卡只做合并入真值源，不重复取证）。
> 「实测错」0 条：本轮没有发现任何下游读数把真值读错。

## §3 单一真值表（五类）

| 类 | 真 sizeof | 依据 | oracle 段数 | 洞上限（验收口径） | 已知偏差（本表必须随引用带走） | 出处卡 |
|----|-----------|------|-------------|--------------------|------------------------------|--------|
| PropUI | **28,892**（0x70DC） | 两处 `push 70DCh`；ctor `sub_46D140` 建链 | **39** | **≤1,500B**（#52 落位卡）；当前实跑 292B | E1/E2/E3（描述）；0x58 是 `unsigned char[17504]` 容量视图、`bases` 仍 UIFrameWnd 与 ctor 写 `off_56AD20` 不符（#62 §4 P-1） | #36 oracle、#48 清单、#52 实施、#62 核对 |
| MainPropUI | **219,984**（0x35B50） | `push 35B50h` 全库唯一；ctor `sub_4909F0` 30 段求和 | **30** | **≤1,500B**（#61 落位卡目标） | census 04:31 已无该类条目（洞=0），但 #61 未验收，不能当「落位完成」；#63 未裁该类语义 | #39 oracle、#51 清单、#61 实施 |
| EquipUI | **266,260**（0x41014） | `push 41014h` 唯一；ctor `sub_498820` 39 段求和 | **39** | 未设（落位卡未开） | E7/E8/E9/E10/E11：InitEquipUI 属 SwordUI、四方法分属三宿主、宽高在 0x58/0x5C、两段字节数组实为 5×0x131C 与 6×344（元素表 0x56AC70） | #41 oracle、#51 清单、#63 裁决 |
| LineupUI | **162,772**（0x27BD4） | `push 27BD4h` 唯一；ctor `sub_47E5C0` 48 对象+尾块求和 | **48**（48 对象+尾块） | 未设（落位卡未开） | E5（两个 128×584 池，非 112）、E6（bases=UIListBox@0）；落位按 `[8][16]`，并注注解旧值 112 | #42 oracle、#51 清单、#63 裁决 |
| SkillUI | **101,940**（0x18E34） | `push 18E34h` 唯一；ctor `sub_525120` 分区求和 | **25** | 未设（落位卡未开） | 53 员是 CCBUI 移植物（#20/#27/#28）；无 #63 级勘误 | #56 分区底稿 |

约定：**「真 sizeof」是二进制证过的值，不是注解现值**；「段数」是 oracle 的构造/分区段数（不是成员数）；「洞上限」只对已定落位卡的目标有效，未开卡的三类不虚构上限。

## §4 与 `check_class.py` 常量表比对

逐项比对结果（脚本 `ORACLE` vs §3 真值表）：

| 类 | 脚本尺寸 | 真值 | 段数脚本/真值 | 洞上限脚本 | 结论 |
|----|----------|------|----------------|------------|------|
| PropUI | 28892 | 28892 | 39/39 | 1500 | 一致 |
| MainPropUI | 219984 | 219984 | 30/30 | None（未落位） | 一致（期望上限 1,500 仅在 #61 卡内，未写入脚本，避免把「目标」当「已定」） |
| EquipUI | 266260 | 266260 | 39/39 | None | 一致 |
| LineupUI | 162772 | 162772 | 48/48 | None | 一致 |
| SkillUI | 101940 | 101940 | 25/25 | None | 一致 |

处理：**数值无需修改**。只在 `ORACLE` 常量表上方补 3 行注释，指向本报告，并说明「oracle 的描述性勘误不改尺寸/段数/洞上限，但实施与验收引用细节时以本报告为准」。改动位置：`tools/r7_check/check_class.py` 第 36–38 行（注释，无逻辑改动）。

实跑（改后）：

```
类       oracle尺寸  注解sizeof  差额      成员数     oracle段数  census洞字节  判定
EquipUI  266260    266260    +0      23      39        15960      待落位
LineupUI 162772    162772    +0      65      48        13928      待落位
MainPropUI 219984  219984    +0      36      30        -          待落位 (census无条目)
PropUI   28892     28892     +0      50      39        292        PASS
SkillUI  101940    101940    +0      53      25        99428      待落位
汇总: 5 类 · PASS 1，待落位 4（rc=0）
```

## §5 仍需实验证 / 本轮未证（不许用「应约为」）

1. **成员数没有 oracle 真值**：五类的成员数只来自注解现值（50/36/23/65/53），`check_class.py` 只打印它、不判它。真值须由落位卡按清单逐段落完后另行登记；本轮不填。
2. **EquipUI / LineupUI / SkillUI 的洞上限未定**：三类的落位卡还没开，没有验收口径；不得把 1,500B 直接套给它们。
3. **PropUI `bases` 仍是 `UIFrameWnd@0`**：ctor 首调写 `off_56AD20`（#62 P-1），但 #63 的 bases 裁决（C2）只针对 LineupUI，PropUI 这条须由实施卡另行确认/修改，本卡不改。
4. **PropUI `0x4D68–0x4DD0` 与 `0x70D0–0x70D8` 的语义未证**：E2/E3 只校正了「不是对齐间隙/未写区」，没给字段类型；仍按洞或占位块处理，不能当已落成员。
5. **SaleUI 不在核对器内**：真值 105,912/58 员/洞 0 由 #62 已核，但本题「五类」不含 SaleUI；若后续纳入，须补 oracle 段数（当前无定稿段数），不得用 #35 的建模自证。
6. **MainPropUI 的「洞=0」是 census 事实，不是验收结论**：#61 仍 in_progress；核对器按「未落位」判定是刻意的，等 #61 验收后再把 landed/上限写进常量表。
7. **E5 的落位形态未见注解实施**：真值要求 `[8][16]` + `_parGroupOn[8]`/`_curParGroup`，当前 LineupUI 注解仍是 `m_btnPar/m_btnPar2`；本卡只记真值，落地归落位卡。

## §6 只读自证

- 本卡写入范围仅两处：`docs/audit/2026-11-27-r7-oracle-errata.md`（新增）与 `tools/r7_check/check_class.py`（3 行注释，见 §4）。
- 未改任何 `data/annotations/`、未改 `pal3/src`、未改 census/基线；未运行 `pipeline/cli.py` 的任何子命令（仅 `python3 tools/r7_check/check_class.py --all` 与只读 grep/sed）。
- `git status --short` 预期：新增本报告；脚本为 M（3 行注释）；其余 M/?? 均为并发卡产物。

```bash
git status --short docs/audit/2026-11-27-r7-oracle-errata.md tools/r7_check/check_class.py
# 注意：tools/r7_check/ 是 #64 新增目录、尚未提交，git diff 对此文件无输出；
# 用 mtime + 行号定位本次 3 行注释（36–38 行）
ls -l --time-style=+%Y-%m-%dT%H:%M:%S tools/r7_check/check_class.py
sed -n '36,38p' tools/r7_check/check_class.py
```
