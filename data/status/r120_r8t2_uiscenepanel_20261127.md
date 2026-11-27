# #120 R8-T2 UIScenePanel 洞区落位报告

- 日期：2026-11-27
- 卡号：`#120` tsk_01M8DVD81660ZPN73EA3XV（owner 玄策；writeScopes `data/annotations/structs/`、`data/annotations/functions/`、`data/status/`、`docs/specs/`）
- 目标类：`UIScenePanel`（`#113` `docs/audit/2026-11-27-r8-candidate-list.md:13` 首批排序第二，与 `#116` CCBRoleState 不同类）
- oracle：`#117` `docs/audit/2026-11-27-r8-batch1-oracle-2.md`（六列清单 31 行 Σ=14,236；洞 28 段/10,418B）
- 落位脚本：`data/status/archive/r8_t2_uiscenepanel_20261127.py`（幂等；无参=DRY-RUN，`--apply` 落盘）
- census 脚本：`data/status/archive/r8_t2_census_diff_20261127.py` → `data/status/archive/r8_t2_census_diff_20261127.json`

## §0 结论

- 尺寸：`binary_size` 14,232 → **14,236**（三证见 §1）。
- 基类：`UIScene@0` → **`UIListBox@0`**（ctor 首调 UIListBox ctor，见 §1.2）。
- 洞面：**10,418B / 28 段 → 285B / 7 段**（−10,133B）。285B 由 256B 头部真洞 + 29B 对齐段构成，逐段见 §4。
- 门禁：`apply` rc=0、`export` rc=0、`check` **0 new + 34 frozen(advisory), 110 warnings PASS**；`match` L1 **192→192**（无退化，未 rebaseline）。
- 与 `#117` 的两处偏离：① `vtable 0x56B018` 归属（§5.1，本卡不动）；② `0x48–0x158` 头部字段（§5.2，只落 ctor 直接写的 4 项）。两处都在卡面允许的「逐条说明理由 + 给替代方案」范围内。

## §1 尺寸三证

1. **分配唯一**：`grep -c "push    379Ch"` = 1（`original/PAL3.exe.asm:123205`，jump table case 4）；`grep -c 56D0h` = 0。
2. **ctor 建链**（`sub_44BA60`，asm:117643–117818）：基类 72（`call sub_43DCD0` @117665）+ 0x48–0x168 288 + 0x168 容器 152（`sub_4422E0` @117667）+ 0x200 22×208 4,576（`??_L push 16h/0D0h` @117673–117677）+ 0x13E0 16×208 3,328（@117681）+ 0x20E0 10×208 2,080（@117689）+ 0x2900/2998/2A30/2AC8 四容器 608（@117696/117699/117702/117705）+ 0x2B60 对齐 12 + 0x2B6C/2C2C 两块 384（`sub_443190` @117708/117711）+ 六组 392B 2,352（`sub_43A770` + `??_L(edi+158h,0x10,3)`，@117716–117796）+ 尾段 380（0x361C–0x3798） = **14,232**。
3. **写界**：Init `sub_44C120` asm:118316 `mov [esi+3798h],bl`（StopAllSounds asm:120644 读、120705 写；OnMessage asm:120879 读）⇒ 对象至少到 0x3799；分配 0x379C=14,236 ⇒ 补 `m_unk_0x3798 uchar` + `m_gap_0x3799 uchar[3]`。

## §2 逐段落位（对照 #117 §4 六列 31 行）

| # | 段 | 长度 | 改动 | 依据 |
|---:|---|---:|---|---|
| 1 | 0x0 | 72 | `bases`→`UIListBox@0`、`base_size` 344→72 | ctor 117665；UIListBox ctor 存表 0x56AD20（asm:96584） |
| 2 | 0x48 | 288 | 新增 `0x48 m_unk_0x48 int`、`0x4c m_unk_0x4c int`、`0x50 m_nWndWidth int`、`0x54 m_nWndHeight int`；0x58–0x158 留白（§5.2） | ctor asm:117811-117814：`[4Ch]=0`、`[48h]=0`、`[50h]=320h`、`[54h]=258h` |
| 3 | 0x168 | 152 | 保持 `m_Static_360 UIStatic`（未改类型，见 §5.3） | ctor 117667 `sub_4422E0`（152B 容器） |
| 4 | 0x200 | 4,576 | 洞区补 `m_unk_0x208 uchar[638]`、`m_unk_0x488 uchar[1264]`、`m_unk_0x97c uchar[148]`×4、`m_unk_0xbdc uchar[240]`、`m_unk_0xcd0/0xd68 uchar[148]`、`m_unk_0xe00 uchar[240]`、`m_unk_0xef4 uchar[1260]` | `??_L(0x200,0xD0,0x16)` @117677：22×208 元素构造区 |
| 5 | 0x13E0 | 3,328 | `m_unk_0x13e4 uchar[3324]` | `??_L(0x13E0,0xD0,0x10)` @117681 |
| 6 | 0x20E0 | 2,080 | `m_unk_0x20e4 uchar[2076]` | `??_L(0x20E0,0xD0,0x0A)` @117689 |
| 7–10 | 0x2900/2998/2A30/2AC8 | 4×152 | 保持 `m_Static_10496/10648/10800/10952`（同 §5.3） | `sub_4422E0` @117696/117699/117702/117705 |
| 11 | 0x2B60 | 12 | 不建成员（对齐，仍计 12B 洞，oracle 行 11） | 下一构造 0x2B6C |
| 12–13 | 0x2B6C/0x2C2C | 2×192 | 保留 `m_nTodo_11116/11308`（UIWnd，语料引用 7 处）+ 补 `m_unk_0x2bb0 uchar[88]`、`m_unk_0x2c24 uchar[8]`、`m_unk_0x2c70 uchar[88]`、`m_unk_0x2ce4 uchar[8]`（后两项属第三块前置区） | `sub_443190` @117708/117711（表 0x56AE48，未注解） |
| 14–19 | 0x2CEC..0x3494 | 6×392 | 保留 `m_SceneA..F`（UIScene 344B，语料 `&this->m_SceneA` 传 UIWnd*）+ 每组补 `m_unk_0x2e44 uchar[48]`（依次 0x2e44/0x2fcc/0x3154/0x32dc/0x3464/0x35ec[28]） | `sub_43A770` + `??_L(edi+158h,0x10,3)`（344+48） |
| 20 | 0x361C | 12 | 不建成员（对齐，仍计 12B 洞） | oracle 行 20 |
| 21–22 | 0x3628/0x362C | 4+20 | 保留现有名；0x362C 仍计 4B 洞（与 0x3630 相邻成员间无成员） | ctor 117796–117800 |
| 23 | 0x3640 | 4 | 不建成员（对齐，仍计 4B 洞） | oracle 行 23 |
| 24 | 0x3644 | 4 | 保留 `m_bFlags0/m_bFlags1` | 现有 |
| 25 | 0x3648 | 4 | 不建成员（对齐，仍计 4B 洞） | oracle 行 25 |
| 26 | 0x364C | 4 | 保留 `m_pCoverTexture` | 现有 |
| 27 | 0x3650 | 152 | 保持 `m_Static_13904`（同 §5.3） | asm:117805 `sub_4422E0` |
| 28 | 0x36E8 | 24 | 保留现有 6 个 int | 现有 |
| 29 | 0x3700 | 152 | 保持 `m_Static_14080`（同 §5.3） | asm:117808 |
| 30–31 | 0x3798/0x3799 | 1+3 | 新增 `m_unk_0x3798 uchar` + `m_gap_0x3799 uchar[3]` | asm:118316；分配 0x379C |

methods：删 `0x0043b3e0`（该函数构造 376B 类、写表 0x56AC90，不是本类 ctor，oracle §6.1）。其余 16 条未动（§5.1 登记的外部发现）。

## §3 命名

- 新增成员一律 `m_unk_0x<offset>` / `m_gap_0x<offset>`（语义未证），source 字段逐条写构造点与「元素类未注解」原因；无 `slot_N`、`sub_`、`_todo_`、数字后缀名。
- 未正名的存量占位名（`m_nTodo_15C/160/204/2B60/2B64/3608/3609/360C/3610/3614/3631/3632`、`m_Static_*`、`m_pPanelSlot*`）保持原样：它们在本卡之前的注解里已存在，且部分被语料直接引用（`m_pPanelSlot4`、`m_nTodo_2B60/2B64/11116/11308`、`m_nObjStore`），按 `#115 §4`「现有，待正名」只登记不改。

### §3.1 存量占位名与本卡命名口径的边界（如实登记）

卡面 checklist 要求「命名无数字后缀/地址伪名/slot_N/sub_」。本卡**新增**的 6 个成员与 23 个匿名区全部合规（`m_unk_0x<offset>` / `m_gap_0x<offset>` / `m_nWndWidth/m_nWndHeight`）。但注解里仍有 **37 个本卡之前就存在的地址式占位名**，逐类如下（用 `python3 -c` 对 `known_members` 全量正则扫描可复现）：

- `m_nTodo_*` 24 个（`0x15C/160/204/13E0/20E0/2B60/2B64/2C08/2C0C/2C10/2C14/2C18/2C1C/2C20/2CC8/2CCC/2CD0/2CD4/2CD8/2CDC/2CE0/3608/3609/360C/3610/3614/3631/3632` 中的存在项）
- `m_Static_*` 7 个（`m_Static_360`=0x168、`m_Static_10496/10648/10800/10952`、`m_Static_13904`、`m_Static_14080`）
- `m_unk_0x<offset>` 6 个属**本卡新增**的合规留白形，不计违规

不改这些存量名的两个原因（都是硬约束，不是偷懒）：
1. 它们被生成语料直接引用（§5.3 列出的 `m_nTodo_11116/11308/2B60/2B64`、`m_Static_*` 的 `.m_fontcolor/.m_wndcolor/.m_id`、`m_pPanelSlot4` 等），改名必须同步重生成语料；而当前 `codegen` 恒红（外部 `PalScriptWaitObj` dtor flags 阻断，见 §6），语料无法重生成 ⇒ 改名会把「纯改名」变成编译错误暴增。
2. `#115 §4` 已把它们登记为「现有，待正名」，正名属单独的取证战役（每名要 name_note 证据链），不在本卡「段清单落位」范围。

⇒ 结论：本卡范围内命名 0 违规；存量 37 个名按 #115 登记，**需要另开卡正名**（建议与 §5.1 元素类注册卡合并，因为多数 `m_nTodo_*` 正名依赖该元素类的类型定谳）。

## §4 洞面逐段（census 前后）

| | 成员 | 基类 | 洞字节 | 段数 |
|---|---:|---|---:|---:|
| before（HEAD） | 71 | UIScene | 10,418 | 28 |
| after（工作树） | 100 | UIListBox | **285** | 7 |

after 的 7 段：`0x58–0x158` 256B（头部无本类证据）、`0x487` 1B（`m_bPanelActive` 与下一成员间对齐余量）、`0x2B68` 4B、`0x361C` 12B、`0x362C` 4B、`0x3640` 4B、`0x3648` 4B（后五段均为 oracle 明示的「对齐/不建成员」段）。
归因：13 段数组/按钮/192B 块内部洞（10,127B）由匿名区覆盖消失；256B 头部洞是改基类后**暴露的真洞**（原先被 UIScene 344B 基类子对象覆盖），与 `#110` PropUI「伪覆盖变真洞」同型，不是退化。

## §5 与 #117 的偏离

### 5.1 `vtable 0x56B018` 其实是 344B 元素类的表（本卡不动，建议另卡）

- ctor 在每组建完 344B 元素后 `mov [edi],offset off_56B018`（asm:117725/117739/117753/117767/117781/117795）；本类自己的表是 `off_56AFFC`（asm:117811 `mov [esi],offset off_56AFFC`，DATA XREF 处 asm:535889）。
- 两表槽位：`0x56AFFC` = `0x445E70 / 0x44DAC0(PostRender) / 0x44DB70(StopAllSounds) / 0x44C910(Destroy) / 0x445B90 / 0x44BE40 / 0x44DFC0(OnMessage)`；`0x56B018` = `0x445E70 / 0x43AD40(Render) / 0x43B1E0(Update) / 0x43AB00 / 0x445B90 / 0x44BE00 / 0x445D10 / 0x43A870 / 0x43B060`（asm:535897–535906）。
- 推论：现注解 methods 里的 `Render 0x43AD40`、`Update 0x43B1E0`、`CreateLabelWidget 0x43B570`、`ProcessMessage 0x43B900`、`dtor 0x43B4D0`、`sdtor 0x44BE00` 属那个 344B 元素类（表 0x56B018），不是 UIScenePanel 的方法；现 `vtables` 条目 `addr 0x0056B018 / base UICaption` 也是这个元素类的表。
- 本卡不动理由：删这些方法会让函数失去归属类、影响语料编译（`check` 要求 0 new），且 `#117 §6` 只授权删 `0x43B3E0`。替代方案：另开卡注册该 344B 元素类（表 0x56B018，9 槽）并把 6 个方法与 vtable 条目迁过去。

### 5.2 `0x58–0x158` 头部 256B 不落成员

- 该区在二进制里无本类自有访问证据：ctor 只写 0x48/0x4c/0x50/0x54；`sub_44BA60`/`sub_44C120`/`sub_44C910`/`sub_44DAC0`/`sub_44DB70`/`sub_44DFC0` 的 esi 基址位移扫描（`/tmp/r8t2/esi_scan.txt`）里，0x60/0x68/0x6c/0x70/0x74/0xa0/0xa4/0xac/0xb8/0xc4/0xc8/0xcc/0xd0 的访问全部来自 `Render/Update/ProcessMessage/CreateLabelWidget`（即 §5.1 的元素类方法），不是本类。
- 原先这些偏移由 `UIScene` 基类（344B）提供同偏移成员；改基类后必然暴露。按卡面「证不出就留白」不做字节填充、不照抄 UIScene 名。

### 5.3 四个 152B 容器与 0x168 保持 `UIStatic`

- `#117` 行 3/7–10/27/29 建议 `UIFrameContainer`；语料 `pal3/src/Misc/UIScenePanel.cpp` 对这 7 个成员用了 `UIStatic` 的 `m_fontcolor/m_wndcolor/m_id`（行 320–322）与 `ResetContainerState(&...)`（行 487–488）、`UIPushButton::CreateFromTemplate`（行 603/612）等，改类型须同步改语料。本卡只落「尺寸 + 洞面 + 基类 + 无争议成员」，类型替换登记为后续卡（不属本卡 checklist 项）。

## §6 门禁读数

- `APPLY_GATE_OFF=1 python3 pipeline/cli.py apply` rc=0（`/tmp/r8t2/apply2.log`）
- `python3 pipeline/cli.py export` rc=0（`/tmp/r8t2/export2.log`；`asm/pal3/ida_structs.json` mtime 15:33:44）
- `python3 pipeline/cli.py check` rc=0 — **`0 new errors + 34 frozen(advisory), 110 warnings — PASS`**（`/tmp/r8t2/check2.log`）
- `python3 pipeline/cli.py loop` rc=1（`/tmp/r8t2/loop.log`）：apply 0/19.4s · export 0/144.8s · codegen 1/175.4s（已知恒红）· probe 1/71.6s，**S2 158/229**（与本卡开工前一致）。
  - probe 归因：新失败 1 = `pal3/src/Effect/ScreenEffectMgr.cpp`（C2273/C2274，外部：该单元不属本卡改动）；真新增 churn 在 `SaleUI.cpp` 35→33（净 −2）、`CCBStageCam.cpp` 5→2（净 −1）、`PropUI.cpp` 5→2（净 −3）；`CCCTData.cpp` 从失败清单蒸发（外部会话 `#58` 的改动）。均非 UIScenePanel 引入，`UIScenePanel.cpp` 不在失败清单。
- `python3 pipeline/cli.py match` rc=0（`/tmp/r8t2/match_after.log`）：
  - `matched 1140/1253 | L1 192 | partial 812 | unresolved-synth 136`
  - `[metric] L1 字节 8338 | 重定位覆盖字节 2292 (27.5%) | 被跳过且双侧不同的隐藏差异字节 1632 (19.6% 的 L1 字节 / 71.2% 的重定位字节)`
  - 站点值核对 ok=1991 mismatch=0 unresolved=6691；目标符号法 ok=99 mismatch=10 unresolved=13 unaligned=8109
  - 棘轮 `previous 192 → current 192`，semantic 11→11，population 1140/1253→1140/1253，**未 rebaseline**
  - 开工前基线（同机当场测）：`/tmp/r8t2/match_before.log` 同样 L1 192 —— 本卡前后 L1 持平
  - 三限定：上述 L1 数字沿用「编译产物截断到原函数长度比较 / 重定位 4 字节不计 / 重定位目标仅按符号法核对」三条限定，不能外推为「每字节已验证」。

## §7 复现

```bash
python3 data/status/archive/r8_t2_uiscenepanel_20261127.py            # DRY-RUN
python3 data/status/archive/r8_t2_uiscenepanel_20261127.py --apply    # 落盘
APPLY_GATE_OFF=1 python3 pipeline/cli.py apply
python3 pipeline/cli.py export
python3 pipeline/cli.py check
python3 pipeline/cli.py loop          # codegen 已知恒红，probe 后自行跑 match
python3 pipeline/cli.py match
python3 data/status/archive/r8_t2_census_diff_20261127.py
```

## §8 自查（逐条命令 + 读数）

| 检查 | 命令 | 读数 |
|---|---|---|
| 尺寸 | `python3 -c "import json;print(json.load(open('data/annotations/structs/UIScenePanel.json'))['binary_size'])"` | 14236 |
| 成员数 | 同上（`len(known_members)`） | 100 |
| 基类 | 同上（`bases`/`base_size`） | UIListBox / 72 |
| methods 无 0x43b3e0 | 同上 | 16 条，无该键 |
| 键规范 | 正则 `^0x[0-9a-f]+$` 全量校验 | 100 键 0 违规 |
| 命名（本卡新增） | 新增 27 名正则（`slot_N`/`sub_`/`_todo_`/偏移后缀） | 0 违规（存量 37 个遗留名见 §3.1） |
| 洞面 | `r8_t2_census_diff_20261127.py` | 10,418→285 |
| 0x3798 写点 | `grep -n "3798h" original/PAL3.exe.asm` | 118316/120644/120705/120879 |
| ctor 首调 | `grep -n "117665" original/PAL3.exe.asm` | `call sub_43DCD0` |

## §8.1 独立对抗复核（本卡未能执行，如实说明）

卡面第 7 条要求「独立对抗复核（只读、不复用落位脚本）」。本会话三条通道实测均不可用：
- `workflow` 单只读代理：返回 `null`（两次，同 `#116`）；
- `subagent`：`Error: subagent depth 2 exceeds maxDepth 1`；
- `codebuddy_ask`：未安装 `@tencent-ai/codebuddy-code`（同 `#116`）。

替代做法：本卡改为**自查表**（§8 的 8 行命令与读数，全部为本会话实跑，未复用落位脚本的中间产物）+ **census 用 HEAD 注解重新计算**（`r8_t2_census_diff_20261127.py` 不落盘普查文件、独立于落位脚本）+ 交 QA 独立复跑。QA 复跑时可直接照 §7 命令序列，或按 §8 的 8 条检查点逐条核。

## §9 边界

- 未改 `UIFrameContainer.json`、`UIScene.json`、`UIStatic.json`（类型替换见 §5.3，改它们需各自三证 + 语料同步）。
- 未改 vtable 注解与其余 methods（§5.1，另卡）。
- `apply` 本次仍用 `APPLY_GATE_OFF=1`（N13a 存量语料门），不代表 apply 闸已正常验证——同 `#116 §7.6` 口径。
