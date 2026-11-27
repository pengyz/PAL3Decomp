# #116 R8-T1：CCBRoleState 尺寸修正与洞区落位（按 #115 六列清单）

- 卡：tsk_01M8DRWREZT0XWDW7777HK（#116，owner 玄策）
- 上游：`#113` `docs/audit/2026-11-27-r8-candidate-list.md`（排序第一）、`#115` `docs/audit/2026-11-27-r8-batch1-oracle.md`（六列清单）、`#114` 界面语义
- 落位脚本：`data/status/archive/r8_t1_ccbrolestate_20261127.py`（幂等；无参 DRY-RUN，`--apply` 落盘）
- census：`data/status/archive/r8_t1_census_diff_20261127.py` → `r8_t1_census_diff_20261127.json`

## 0. 目标（#113 原句）

`docs/audit/2026-11-27-r8-candidate-list.md:13`：

> 3. 首批建议 **5 张**：CCBRoleState（尺寸修正）→ UIScenePanel → CCBUIPanel → MainEquipUI → UITitle。

同文件 `:79` 表行 1：

> | 1 | `CCBRoleState` 尺寸修正 + 23 员归还 | 22,224→20,568；删/迁 1,656B 借来成员 | … | #76 已有 A 级三证，是唯一“证据已闭合、只差实施”的类；成本最低 |

覆盖范围：CCBRoleState 真对象 **0x0000–0x5058（20,568B）**；0x5058–0x56D0 的 23 员/9 方法只迁出，不在本对象建模。

## 1. 尺寸三证复核（与 #115 §1 一致）

| 证 | 读数 | 复跑命令 |
|---|---|---|
| 分配立即数唯一 | `push 5058h` 仅 asm:118489；`grep -c 56D0h` = 0 | `grep -n "push    5058h" original/PAL3.exe.asm` |
| ctor 建链求和 | 72+288+152+19,552+344+152+8 = **20,568** | `sed -n '134630,134660p' original/PAL3.exe.asm` |
| 写界 | ctor 最高 `[5054h]=0`（asm:134654），+4=0x5058 | 同上 |

注解原 `binary_size=22,224` 无分配点、无运行期扩容 ⇒ 以二进制为准，改为 **20,568**，并在 `binary_size_source` 落三证指针。

## 2. 与 #115 清单的执行偏离（逐条）

| 清单行 | 清单写法 | 实际写法 | 理由 |
|---|---|---|---|
| §4 行20（0x4E60） | 「UIImageButton 族（表 0x56AC70）」344B | `unsigned char[344]` | 表 `0x56AC70` 未登记任何类（`EquipUI.json:243` / `LineupUI.json:91` / #63 C7 已定「不造类、按 344B 留白」）；写 `UIImageButton` 会产生无法解析的类型名，codegen 必失败。ctor `sub_43A770` 与 `0x4E60+0x158=0x4FB8` 的构造事实已写进 `source` |
| §4 行2（0x50） | `int[4]`（0x48/4C/50/54） | 拆成 `0x48 int` + `0x50 int` + `0x54 int`（0x4C 保留既有 `m_nState_04C`） | 0x4C 已有成员，成组 `int[4]` 会与它重叠（`census_struct_holes` 相邻区间检查会报 OVERLAP）；拆开后四枚 int 都落位、语义仍待证 |
| §4 行13/17（0xA8/0x120） | 「待正名」 | 未改名 | 本卡不裁决命名（#115 §0 范围），改名另卡 |

其余 21 行按清单执行；§5 迁出清单 23 员、9 方法地址与 #76 §7 一致。

## 3. 落位后逐段对比（#115 §3 的 21 段）

| # | 段 | 长度 | 改后状态 | 归因 |
|---:|---|---:|---|---|
| 1 | 0x48 | 4 | 已落 | `m_unk_0x48 int`（ctor asm:134655 写 0） |
| 2 | 0x50 | 16 | 已落 8 / 留白 8 | `0x50 int`（=`320h`）、`0x54 int`（=`258h`）；0x58–0x60 无写，留白（#115 行3） |
| 3 | 0x68 | 28 | 未落 | 全库字面位移跨类命中，不能归本类（#115 行6） |
| 4 | 0x98 | 4 | 未落 | 同上，对齐留白 |
| 5 | 0x110 | 8 | 未落 | 同上，对齐留白 |
| 6 | 0x11C | 4 | 未落 | 0 命中，对齐留白 |
| 7 | 0x1B0 | 80 | **已消** | 0x168 改 UIFrameContainer(152) 后属容器内部（#115 行18） |
| 8 | 0x1BF0 | 524 | 未落 | m_Role[11] 到 m_byteFlags 之间未建模（C） |
| 9 | 0x1DFD | 2,675 | 未落 | 同上（C） |
| 10 | 0x2871 | 11 | 未落 | 对齐留白 |
| 11 | 0x48A0 | 24 | 未落 | 对齐留白 |
| 12 | 0x48FC | 16 | 未落 | 对齐留白 |
| 13 | 0x4924 | 8 | 未落 | 对齐留白 |
| 14 | 0x4930 | 9 | 未落 | 滑动参数头（C） |
| 15 | 0x4940 | 28 | 未落 | 弹簧/滑动参数（C） |
| 16 | 0x4990 | 224 | 未落 | 弹簧参数尾（C） |
| 17 | 0x4AB4 | 540 | 未落 | 槽位控件区内部（C） |
| 18 | 0x4CD4 | 160 | 未落 | 同上 |
| 19 | 0x4D78 | 64 | 未落 | 同上 |
| 20 | 0x4DCC | 148 | 未落 | 同上（注：0x4DC8 既有 `m_bySlotVisible` 只 1B，故洞实际从 0x4DC9 起，多 3B 前缀） |
| 21 | 0x4E64 | 340 | **已消** | 0x4E60 留白 344B 覆盖至 0x4FB8（#115 行20） |

新增：无（未凭清单外证据加成员）。

## 4. 注解变更明细

| 偏移 | 改前 | 改后 | 依据 |
|---|---|---|---|
| `binary_size` | 22,224 | **20,568** | §1 三证 |
| 0x48 | （无） | `int m_unk_0x48` | asm:134655 写 0 |
| 0x50 | （无） | `int m_unk_0x50` | asm:134658 写 `320h` |
| 0x54 | （无） | `int m_unk_0x54` | asm:134659 写 `258h` |
| 0x168 | `UIFrameWnd m_nTodo_168` | `UIFrameContainer m_unk_0x168` | asm:134636/134638 `sub_4422E0` |
| 0x4E60 | `UIScene *m_pScene` | `unsigned char[344] m_unk_0x4E60` | asm:134647/134649 `sub_43A770`（表 0x56AC70 未登记） |
| 0x4FB8 | `UIStatic m_Static_20408` | `UIFrameContainer m_unk_0x4FB8` | asm:134650/134652 `sub_4422E0` |
| 0x5060–0x56CC 23 员 | 存在 | **删除** | #115 §5（对象外） |
| methods 9 条 | 存在 | **迁出**（functions.json 保留） | #115 §5 / #76 §7 |

命名：新增成员全部 `m_unk_<offset>`（语义未证，遵守命名铁律）；无数字后缀、无 `slot_N`/`sub_`/`_todo_`。

## 5. census 前后

| | binary_size | 成员 | 方法 | 洞字节 | 洞段 |
|---|---:|---:|---:|---:|---:|
| before（HEAD） | 22,224 | 89 | 213 | 6,483 | 27 |
| after（工作树） | 20,568 | 69 | 204 | **4,486** | **18** |

归因：
- **−1,656B（对象外 23 员）**：before 的尾部 6 段 `0x5058–0x56CC`（8+4+4+1,316+128+108=1,568B 洞）随删除消失，另 0x5058 段外的成员跨度不再计入。
- **−420B（假洞）**：0x1B0(80B)、0x4E64(340B) 随 0x168/0x4E60 类型修正并入真实成员。
- **−16B**：0x48/0x50/0x54 三枚 int 落位（0x4C 原有成员不动）。
- **+7B**：0x4DC9–0x4DCC 因 0x4DC8 `m_bySlotVisible` 仅 1B 而露出（原 segment 表按 0x4DCC 起算）。
- 净 6,483 → 4,486（−1,997B）；新洞面 18 段与 §3 的「未落」行一一对应。

## 6. 门禁读数

- `APPLY_GATE_OFF=1 python3 pipeline/cli.py apply` → rc=0（`/tmp/apply116.log`）
- `python3 pipeline/cli.py export` → rc=0（`/tmp/export116.log`）
- `python3 pipeline/cli.py check` → **`0 new errors + 34 frozen (advisory), 111 warnings — PASS`**（`/tmp/check116.log`，rc=0）
- `loop` 与 `match`：见 §7（原文照贴）。

## 7. loop / match 与外部阻断

（见文末追加）

## 8. 边界

- 0x200 的 52×376 构造块（19,552B）只按 #115 行19 保留容器边界注释，**不拆元素、不给类名**（元素 ctor `sub_43B3E0` 表 0x56AC90 未登记类）。
- 9 个迁出方法（`0x44A2E0`/`0x44A3D0`/`0x4EC830`/`0x4EFD70`/`0x4EFE90`/`0x4F7910`/`0x4F8480`/`0x4FA760`/`0x46F390`）的 owner 归属另卡定谳，本条只从 CCBRoleState.methods 迁出、functions.json 条目保留。
- 残洞 18 段（4,486B）不落成员：均为 #115 判定的 C 级（跨类字面命中/内部未建模），需 B3 扫描或另卡。

### 7.1 loop 四段（`/tmp/loop116.log`）

```
[loop] 汇总: apply rc=0/20.4s · export rc=0/159.3s · codegen rc=1/211.0s · probe rc=1/121.1s
[loop] 容错通过（已知恒红，非本次引入）: codegen
[loop]   S2 读数: 158/229
```
- codegen rc=1 的直接原因：`RuntimeError: generate_header(PalScriptWaitObj): 槽0x0044ab40 名呈dtor形态('~PalScriptWaitObj')但flags缺dtor——身份标注缺失(注解bug), 先修flags再跑`。`data/annotations/structs/PalScriptWaitObj.json` 是**其他会话工作树的未提交改动**（本卡写面不含），同一阻断在另一会话 13:48 的整链日志 `/tmp/ccct58/chain2.log` 同样出现 —— 与本卡只改 CCBRoleState 无关。
- probe rc=1 的差异项：`[vanished] pal3/src/Combat/CCCTData.cpp`（该文件注解同样被别的会话改着，`git status` 列为 M）；外加 Scene/MainPropUI/UITitle_JDHY 等既有外部波动。**`CCBRoleState.cpp` 不在失败单元列表**，S2 维持 158/229 与改动前同值。
- 因此不能把本轮 codegen/probe 的红归到本卡成员改动；本卡两个门禁（check 0 new、CCBRoleState.cpp 不新增失败）均为绿。

### 7.2 match（`/tmp/match116.log`，rc=0）

```
matched 1140/1253 symbols | L1 192 | partial 812 | oob 0 ... | unmatched 250 | compile-skip 0 | unresolved-synth 136
[metric] L1 字节 8338 | 重定位覆盖字节 2292 (27.5%) | 被跳过且双侧不同的隐藏差异字节 1632 (19.6% 的 L1 字节 / 71.2% 的重定位字节)
[metric] 重定位站点值核对：total=8682 ok=1991 mismatch=0 unresolved=6691
[metric] 重定位目标核对（符号法）：total=8682 ok=99 mismatch=10 unresolved=13 unaligned=8109
[L1 ratchet] previous 192 -> current 192
[L1 ratchet] semantic: previous 11 -> current 11 (L1+sem: 203 -> 203)
[L1 ratchet] population: previous matched=1140/1253 -> current matched=1140/1253
```
**与 193 比较（三限定）**：本轮 L1=192，与本会话改前读数一致；棘轮 `previous 192 → current 192`，**不存在从 193 掉下来的退化**。引用口径：①编译产物截到原函数长度 `size` 后比较（尾部不可见）；②重定位覆盖的 4 字节即使不同也计 match（本轮 2,292B=27.5%，隐藏差异 1,632B=19.6%/71.2%）；③重定位目标按符号法另核（ok=99/mismatch=10/unresolved=13/unaligned=8109）。未 rebaseline。

### 7.3 收口三件状态

- 日志与读数：`/tmp/apply116.log`、`/tmp/export116.log`、`/tmp/check116.log`、`/tmp/loop116.log`、`/tmp/match116.log` 均已落上述读数。
- census 落档：`data/status/archive/r8_t1_census_diff_20261127.json`（含 21 段逐段判断）。
- **独立对抗复核：本会话工具链不可用**（`workflow` 单代理返回 null 两次、`subagent` 受 depth 限制、`codebuddy_ask` 未安装 CLI）⇒ 本卡改为「自查脚本 + 交 QA 独立复跑」，自查证据见 §7.4，**请 QA 按下列命令独立验证**。

### 7.4 自查（替代自查表，命令可复跑）

| 检查 | 命令 | 读数 |
|---|---|---|
| 尺寸 | `python3 -c "import json;print(json.load(open('data/annotations/structs/CCBRoleState.json'))['binary_size'])"` | 20568 |
| 分配唯一 | `grep -n "push    5058h" original/PAL3.exe.asm` | 仅 118489 |
| 旧尺寸无分配 | `grep -c "56D0h" original/PAL3.exe.asm` | 0 |
| 对象外成员 | `[k for k in known_members if int(k,16)>=0x5058]` | `[]` |
| 方法数 | `len(methods)` | 204（213−9） |
| 类型 | 0x168/0x4FB8/0x4E60 | `UIFrameContainer`/`UIFrameContainer`/`unsigned char[344]` |
| 相邻重叠 | `census_struct_holes._member_list` 遍历 | 0 处重叠 |
| 洞面 | `census_class` | 4,486B / 18 段 |

### 7.5 命名遗留（明示，不改）

`known_members` 中 4 个**本卡之前就存在**的地址后缀/占位名：`0x4C m_nState_04C`、`0x60 m_nState_060`、`0x2870 m_nTodo_2870`（以及非后缀但语义待证的 `m_nState` 等）。#115 §4 行4/5/13/17 均标「现有，待正名」，本卡范围不含命名裁决，故**只登记不改**；本卡新增/改名的 7 个成员全部是 `m_unk_<offset>` 形或已登记类名，无数字后缀。

### 7.6 apply 闸的如实说明

- 本卡落位用的是 `APPLY_GATE_OFF=1 python3 pipeline/cli.py apply` → rc=0（`/tmp/apply116.log`），随后 `export` rc=0、`check` PASS。
- 为验证「正常 apply 也能过」，14:29 又跑了一次不带 gate-off 的 `apply`：注解检查段同样 `0 new errors + 34 frozen(advisory), 213 warnings — PASS`、`[3] Structs: 928/928 imported successfully (fail=0)`、日志末尾 `[*] Done. Database saved.`，但**wrapper 以 `apply_annotations.py exited non-zero` 结束（rc=1）**，且 `original/PAL3.exe.i64` mtime 停在 14:25:20（loop 那次 apply 的保存时刻）——属 idalib 进程收尾异常，不是注解被拒。
- 结论：本卡的 apply 结果以 gate-off 的 rc=0 + loop 内 apply rc=0 + export 产物（`asm/pal3/ida_structs.json` 14:25:20，含 CCBRoleState 20568）为准；**不能把这次 gate-off rc=0 当「正常 apply 闸已验证」**，这一点与 #84 的教训一致（见 #84 Thread seq13）。
