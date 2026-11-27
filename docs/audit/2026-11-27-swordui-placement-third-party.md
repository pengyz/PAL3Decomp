# SwordUI 落位第三方核对（402,824 / 成员数 / 536B 残洞）

- 卡：`tsk_01M8D2PMZEC99Y5NEN08ZT`（#90，第三方核对；只读）
- 被核对对象：#75 `tsk_01M8CXK4ES1MCFFK04BMER`「R7-T3 SwordUI 洞区落位」rev3
- 核对时点：2026-11-27 07:2x–07:3x（Asia/Shanghai）
- 写面：仅本文件。未改 annotation、未跑管线（apply/export/codegen/probe/match 均未执行）。
- 本文所有数字都给了复现命令或文件路径；「文档值」= #75 报告/卡面，「实测值」= 本次独立计算。

## §0 结论（先看这段）

| # | 核对项 | 文档值（#75 / 卡面） | 实测值（本卡） | 差异 | 判定 |
|---|---|---|---|---|---|
| 1 | sizeof | 402,824（#75 报告与提交一致） | **402,824**（json `binary_size`；72 base + 402,216 成员 + 536 洞 = 402,824） | 0 | 一致 |
| 2 | 成员数 | **卡面写 104**；#75 报告 §11 **写 106** | **106**（json `known_members` 106 键；census `members` 106） | 卡面 −2；报告 0 | 卡面陈旧，报告正确（见 §6.1） |
| 3 | 洞面 | 536B / 8 段（#75 报告） | **536B / 8 段**（独立重算，逐段与 census 相同） | 0 | 算术一致，但**语义需修正**：8 段里 6 段有 this 相对读写（已确证连续覆盖 325B），这些是漏成员而非「无归属留白」（§2） |
| 4 | 全库 census | #75 报告写 785,280 → **773,116B / 968 段**；卡面写 773,264 | 当前 `_meta` = **773,116B / 968 段** | 卡面 +148B/2 段 | 卡面取的是 rev1 快照（§6.1） |
| 5 | checker | 卡面要求「PASS 或明确偏差」 | `check_class.py --all` 给 **待落位**；原因是 ORACLE 里 `landed=False` 硬编码，不是尺寸/洞不符 | — | 需工具侧一行修正；内存置 True 后实跑 **PASS**（§5） |

一句话：**尺寸与洞字节算术都对得上；但「536B 残洞」里 6 段有真实 this 相对读写（已确证覆盖 325B），真正无归属的只有 211B（192B 头域 + 3B 对齐 pad + 0x2BCFC 内 16B 未见访问）；此外卡面的 104 员/773,264 是 rev1 读数，终稿是 106 员/773,116。**

## §1 三项独立重算（不调用落位脚本）

### 1.1 算法与命令

- 输入 1：`data/annotations/structs/SwordUI.json`（`binary_size`、`known_members`、`bases`）。
- 输入 2：`data/status/struct_holes_20261125.json`（census 产物，只读对照）。
- 输入 3（二进制，独立于注解）：`original/PAL3.exe.asm:240548 push 62588h ; Size` → `240551 call ??2@YAPAXI@Z` → `240558 call sub_4A6F10`（ctor）→ `240568 mov [esi+2AFC8h],eax`（RoleStatePanel 的 `m_pSwordUI`，`0x2AFC8`）。`0x62588 = 402,824`，与注解 `binary_size` 独立吻合。全库 `push 62588h` 仅此 1 处。
- 独立实现：按 census v3 公开口径自行实现成员 span → 对齐 pad → 洞（`char` 1 / `short` 2 / `double·__int64` 8 / 其余 4；数组按元素对齐；结构体查 `binary_size`；bases 子对象计入覆盖；多态类 `[0,4)` vptr 豁免）。随后与 census 逐段比对。
- 复现（要点）：

```
python3 - <<'EOF'
import json
d=json.load(open('data/annotations/structs/SwordUI.json'))
print(d['binary_size'], len(d['known_members']))      # 402824 106
EOF
# 洞面：用同口径独立实现后与 census 条目逐段比对（输出见 1.2）
```

### 1.2 三项读数

| 项 | 文档值 | 实测值 | 差异 |
|---|---:|---:|---:|
| `binary_size` | 402,824 | 402,824 | 0 |
| 成员数 | 106（报告）/ 104（卡面） | 106 | 报告 0 / 卡面 −2 |
| 洞字节 | 536 | 536（8 段） | 0 |
| 二进制分配立即数 | — | `push 62588h`（0x62588=402,824，全库唯一，asm:240548） | 与 sizeof 一致 |

独立闭合：**72（UIListBox 基类）+ 402,216（106 员 span 之和）+ 536（8 段）= 402,824** ✓
（402,216 是成员自身字节和；洞 536 是成员 span 之外、扣掉对齐 pad 的字节。）

census 现条目（原样）：

```
{'cls': 'SwordUI', 'size': 402824, 'members': 106, 'bases': 1,
 'holes': [['0x4c','0x58',12],['0xa8','0x168',192],['0x5554','0x5559',5],
           ['0x555c','0x5568',12],['0x2bcfc','0x2bd34',56],['0x2d38d','0x2d390',3],
           ['0x45428','0x45438',16],['0x5d628','0x5d718',240]],
 'hole_bytes': 536, 'total_holes': 8, 'vptr_slot_exempt': True}
```

与我的独立重算**逐段相同**（同 8 段、同偏移、同长度、同 536）。

## §2 536B / 8 段逐段：能不能落

扫描口径（先声明）：
- 函数域 = SwordUI 自己的方法/直接调用者，且 **this 基址有 prologue 证据**：
  `sub_4A6F10`(ctor，`mov esi,ecx`)、`sub_4AD140`(Render，`mov esi,ecx`)、`sub_4AD540`(Update，`mov esi,ecx`)、`sub_4ADC30`(OnMessage，`mov esi,ecx`)、`sub_4AAD90`(RenderSword 辅助，`mov esi,ecx`)、`sub_4AB6B0`(InitUI，`mov ebp,ecx`)。
- 偏移域 = 洞区间 `[start,end)`；基址只认上列 this 寄存器（`esi`/`ebp`）；其他函数里的 `[ecx+..]`（局部指针）不算。
- 另对照 #69 oracle §2 的 39 段构造表与段间 gap 清单。

| # | 偏移 | 长度 | 前/后成员 | this 相对命中 | 能不能落 | 判据 |
|---|---:|---:|---|---:|---|---|
| 1 | `0x4C–0x58` | 12 | 前 `m_PurgeNum@0x48` / 后 `m_nBkWndX@0x58` | **6** | **能落** | InitUI `[ebp+4Ch]/[ebp+50h]/[ebp+54h]` 三写（asm:250334/250339/250342）+ 多处读（250355/250474/250596）⇒ 12B 恰为 3×int |
| 2 | `0xA8–0x168` | 192 | 前 `m_szSwordBuf@0x68` / 后 `m_ljsNum@0x168` | **0** | **不能落** | 在 6 个 this 函数（含 ctor/Render/Update/OnMessage/InitUI）0 命中；ctor 也不构造该区间 ⇒ 头域留白（#69 已列 204B 头域的一部分） |
| 3 | `0x5554–0x5559` | 5 | 前 `m_unk_0x5551` / 后 `m_IsCreateable@0x5559` | **12** | **能落** | ctor 写 `[esi+5554h]`/`[esi+5558h]`（244809/244810）；OnMessage 读 5558h（254378/254388）、写 5554h（255143/255169/255188/255202）⇒ int+char 共 5B |
| 4 | `0x555C–0x5568` | 12 | 前 `m_is3dLunar@0x555b` / 后 `rot@0x5568` | **13** | **能落** | ctor 写 `[esi+555Ch]=43340000h`（244811）；Update 读/写 `[esi+5560h]`（253116/253117/253122/253126）；InitUI 读 555Ch、取址 5564h（251313/251504）⇒ float@5560 + 4B@5564 |
| 5 | `0x2BCFC–0x2BD34` | 56 | 前 `m_Yjfx@0x2BBA4`(344B，止 0x2BCFC) / 后 `mb_Positive@0x2BD34` | **40** | **能落** | InitUI 从 `[ebp+2BD0Ch]` 到 `[ebp+2BD2Eh]` 连续读写（asm:250478–250497 等）；Update 读 2BD0Ch/2BD2Ch/2BD30h（253159/253161/253165）⇒ 至少 40B 活字段 |
| 6 | `0x2D38D–0x2D390` | 3 | 前 `m_bPerfectMode@0x2D38C` / 后 `mb_Test@0x2D390`(char[344]) | **0** | **不能落** | 3B = 0x2D390 的 4 对齐 pad；无任何 this 访问；census 因下一成员元素对齐=1 才计入，实为编译器填充 |
| 7 | `0x45428–0x45438` | 16 | 前 `m_parSword@0x2D4E8`(98,112B，止 0x45428) / 后 `m_parPurge@0x45438` | **9** | **能落** | InitUI 写 4542Ch/45428h/45430h/45434h（251322–251325）；Render 读 4542Ch/45430h/45428h/45434h（252416–252422）⇒ 恰 16B=4×int（疑矩形/颜色） |
| 8 | `0x5D628–0x5D718` | 240 | 前 `m_LunarBtn@0x5D4D0` / 后 `m_PurgeEffect@0x5D718` | **60** | **能落** | InitUI 依次写 `[ebp+5D628h]` 起 240B（asm:251355–251364 等）；sub_4AAD90 从 `[esi+5D628h]` 拷 16B 到栈再调 `sub_4A6960`（249830 区）⇒ 15×16B 记录 |

合计：
- **有 this 读写、应落成员**：6 段，洞跨 **341B**；其中已确证连续覆盖 **325B**（12+5+12+40+16+240），`0x2BCFC` 56B 内另有 16B（约 `0x2BD20–0x2BD2B`）未见直接偏移访问。
- **真正无归属**：192（头域）+3（对齐 pad）+16（0x2BCFC 内未见访问）= **211B**

> 这与 #75「536B 残洞 = 204B 头域 + 对齐 pad」的表述不一致：536B 是 census 残值，但其中 6 段、325B 已确证有 this 相对消费。**算术对、语义不对**。本卡只指出，不改 annotation（写面限制）。

## §3 106 员 vs #69 oracle 的 39 段

39 段表见 `docs/audit/2026-11-27-swordui-landing-oracle.md` §2.2（段起点/长度/构成/ctor 行号）。

| 关系 | 数量 | 说明 |
|---|---:|---|
| 段 = 基类子对象 | 1 | `0x0–0x48` = UIListBox@0，由 `bases` 覆盖，不是成员 |
| 段 → 单个成员（整段一个数组/结构） | 29 | 例：`0x2D4E8` 98,112B → `m_parSword`（168×584 整体一元）；`0x61AD0`/`0x62028` 各 1,368B UIRoleDialog |
| 段 → 多个成员（按元素拆） | 9 | `0x5BA0`(5×152→5员)、`0x5E98`(9×344→9员)、`0x6AB0`(3×152，实际4员)、`0x2B514`(4×152→4员)、`0x2B774`(2×308→2员)、`0x2B9DC`(3×152→3员)、`0x5E228`(5×152→5员)、`0x5F360`(6×1208→6员)、`0x60FC0`(3×152→3员) |
| 段 → 0 成员（完全未建模） | 0 | 除基类段外无空段 |

**与卡面「104 员」的关系**：卡面 104 是 rev1 快照的读数（`struct_holes_after_swordui_20261127.json`：104 员/684B/10 段）；rev2 补了 2 员、消掉 2 段后为 106 员/536B/8 段。卡面 104 与终稿 106 相差 2 员；rev1 快照只存了计数、没有存成员名单，因此**无法从现有产物逐名指认这 2 员是谁**（不臆造）。本卡按「当前注解 106 员」与 39 段逐项对照：段内 70、段外 36；若强行按 104 口径，只能给出「差 2 员」这一差值，不能给出分解。

成员归属分布（按是否落在 39 段区间内）：

| 区域 | 成员数 | 例子 |
|---|---:|---|
| 落在 39 段内 | **70** | 各数组元素/复合成员 |
| 段外（头部字段 + 段间补员 + 尾部 scalar） | **36** | `m_PurgeNum@0x48`…`m_ljsNum@0x168`（7 员头部）、`m_aSlotRects@0x2B488`/`m_aSlotFlags@0x2B508`/`m_nSlotIndex@0x2B510`、`m_bPerfectMode@0x2D38C`、`m_StrRc@0x60FB0`/`m_MsgRc@0x61188`/`m_BtnRc@0x61284`、`m_bDlgState@0x61AA4`、`m_nTailState@0x62580`/`m_bHasWeapon@0x62584`/`m_unk_0x62585` |
| 合计 | **106** | — |

总长闭合（#69 表已断言，本次复核）：
- 已构造段合计 **379,060B**；段间/头域间隙合计 **23,764B**；379,060+23,764 = **402,824** ✓
- 逐段 `off == 上一段 end`，无重叠、无空洞。

## §4 旁证 grep（原样）

```
$ python3 -c "import json;d=json.load(open('data/annotations/structs/Scene.json'));print(d['binary_size'],len(d['methods']))"
493156 35                         # Scene 尺寸未变；methods 40→35（迁出 5 地址）

# census 里 Scene 条目
Scene: size 493156, hole_bytes 368

# RoleStatePanel 0x2afc8
{'name': 'm_pSwordUI', 'type': 'SwordUI *', 'evidence_level': 'verified',
 'source': '…①分配 push 62588h→operator new→call sub_4A6F10(asm:240558)→mov [esi+2AFC8h],eax(asm:240568)；②pointee 表 0x56F29C…；③消费…'}

# SwordUI methods
0x004aad90 RenderSword
0x004ad140 Render
0x004ad540 Update
0x004adc30 OnMessage
0x004a7670 ~SwordUI   declaration_only=True（删除式伴生）
0x004a7690 ~SwordUI   （完整形定义源）
```

## §5 核对器实跑（原样）

```
$ python3 tools/r7_check/check_class.py --all; echo rc=$?
census: data/status/struct_holes_20261125.json (mtime 2026-11-27 07:05:27)
类       oracle尺寸  注解sizeof  差额      成员数     oracle段数  census洞字节  判定
EquipUI  266260    266260    +0      53      39        15960      待落位 (census可能陈旧(注解晚于census))
LineupUI 162772    162772    +0      65      48        13928      待落位
MainPropUI 219984   219984    +0      36      30        -          待落位 (census无条目)
PropUI   28892     28892     +0      50      39        292        PASS
SkillUI  101940    101940    +0      53      25        99428      待落位
SwordUI  402824    402824    +0      106     39        536        待落位
汇总: 6 类 · PASS 1，待落位 5
rc=0
```

**SwordUI 为什么是「待落位」**：`tools/r7_check/check_class.py` 的 ORACLE 表里 SwordUI 条目是 #80 入表时写的 `"landed": False`（当时 #75 尚未落位）；判定分支 `elif not landed → 待落位`。尺寸/成员/洞三项均已 diff=0。

内存置 `landed=True` 后实跑（不改仓库文件；`check_one` 原样返回）：

```
{'cls': 'SwordUI', 'oracle': 402824, 'size': 402824, 'diff': 0, 'members': 106,
 'oracle_segments': 39, 'hole_bytes': 536, 'total_holes': 8, 'verdict': 'PASS',
 'notes': [], 'annotation': 'data/annotations/structs/SwordUI.json'}
```

即：`landed=True` 时判定为 **PASS**，且尺寸/成员/段数/洞字节四项与独立重算完全一致。

⇒ 核对器与我的独立算法**在尺寸/成员/洞三项上完全一致**；差异只在 `landed` 标志。修法一行（本卡写面外，未执行）：

```diff
--- a/tools/r7_check/check_class.py
+++ b/tools/r7_check/check_class.py
@@
-    "SwordUI": {"sizeof": 402824, "segments": 39, "landed": False, "max_holes": None,
+    "SwordUI": {"sizeof": 402824, "segments": 39, "landed": True, "max_holes": None,
```

等价命令：`sed -i 's/"SwordUI": {"sizeof": 402824, "segments": 39, "landed": False/"SwordUI": {"sizeof": 402824, "segments": 39, "landed": True/' tools/r7_check/check_class.py`，然后重跑 `--all` 应显示 `SwordUI ... PASS`。

## §6 差异与风险

### 6.1 卡面 104 员 / 773,264 的来源

- `data/status/archive/struct_holes_after_swordui_20261127.json`（rev1 快照）：全库 **773,264B / 970 段**，SwordUI **104 员 / 684B / 10 段**。
- `data/status/archive/struct_holes_after_swordui_rev2_20261127.json`（rev2 终稿）：全库 **773,116B / 968 段**，SwordUI **106 员 / 536B / 8 段**。
- #75 报告 §11 与提交均为 **106 员 / 536B / 773,116**（`docs/specs/2026-11-27-r7-t3-swordui-placement.md:11-12`）。
- ⇒ 卡面「104 员 / 773,264」是 rev1 读数；**核对以 rev2/终稿 106 员 / 536B / 773,116 为准**。

### 6.2 「536B 残洞」中有 6 段（325B 已确证）是漏成员

见 §2。风险：若把 536B 当作「已收敛、可接受」，这 6 段的字段将长期无注解，后续 oracle/核对器会把「洞 536」当成健康值；实际应另开补员卡（写面含 `data/annotations/structs/SwordUI.json`）落 6 段字段，预计把洞压到 **211B**（192 头域 + 3 pad + 0x2BCFC 内 16B 未见访问）。

### 6.3 门禁数字（只读复核 #75 日志，未重跑）

`data/status/archive/r7_t3_swordui_match_rev2_20261127.log`：
```
matched 1161/1272 symbols | L1 193 | partial 830 | unresolved-synth 138
[metric] L1 字节 8347 | 重定位覆盖 2328 (27.9%) | 隐藏差异 1657 (19.9%/71.2%)
[L1 ratchet] previous 193 -> current 193
```
`data/status/archive/r7_t3_swordui_loop_rev2_20261127.log`：
```
apply rc=0/20.6s · export rc=0/154.9s · codegen rc=1/196.7s · probe rc=1/101.0s
S2 159/230
```
与 #75 提交描述一致。probe 的「新失败/真新增」归因不在本卡复算范围，仅记录日志原文。

## §7 施工建议（按优先级）

1. **工具一行修正（P1，不改 annotation）**：`tools/r7_check/check_class.py` ORACLE `SwordUI.landed` 改 `True`（或改判据为 census 命中）。改后 `--all` 变 PASS 6 类，SwordUI 不再是「待落位」。
2. **补员卡（P1，另开）**：按 §2 的 6 段落 341B 字段（`0x4C` 3×int、`0x5554` int+char、`0x555C` float+4B、`0x2BCFC` 至少 40B、`0x45428` 4×int、`0x5D628` 15×16B）；落完 census 应为 **约 211B / 2 段**（或按实际字段再核）。写面需含 `data/annotations/structs/SwordUI.json`，并跑 loop 四段门禁。
3. **文档口径（P2）**：后续卡面/看板引用 SwordUI 时统一写 **106 员 / 536B（其中 341B 待补员）/ 773,116B**，不要再用 104/773,264。

## §8 只读自证

- 本卡仅新增本文件（`git status` 中 `?? docs/audit/2026-11-27-swordui-placement-third-party.md`）。
- 未改 `data/annotations/`、`pal3/src/`、`data/status/`、`tools/`；未执行 apply/export/codegen/probe/match。
- 读过的文件：`SwordUI.json`、`Scene.json`、`RoleStatePanel.json`、`struct_holes_20261125.json`、两份 after 快照、`struct_holes_before_swordui_20261127.json`、#75 报告/提交、#69 oracle、两份 #75 日志、`tools/census_struct_holes.py`、`tools/r7_check/check_class.py`。
- 工作树里其他 `M` 文件均为他人并发改动（HEAD `aa894e694`，本卡未提交任何修改）。
