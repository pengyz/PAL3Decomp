# #126 落位核对器与看板 rev2：纳入 R8 新落位类

> 写面：`tools/r7_check/` + `docs/audit/`。只读数据（annotation/census），不改 `data/`，不跑管线。
> 时点：2026-11-27 15:50–16:05（+08:00）。

## 0. 结论摘要

| 项 | 结果 |
|---|---|
| ORACLE 类数 | 6 → **8**（新增 `CCBRoleState`、`UIScenePanel`） |
| 新增真值 | CCBRoleState **20,568**（21段，表0x56B364，#116落位）；UIScenePanel **14,236**（28段，表0x56B018，#120落位） |
| 判定规则 | 新增两条：①**census 无条目不判 PASS**（判「待落位」+洞面未核）；②落位后 census 仍为落位前快照时，只判尺寸/结构，洞面标「未核」 |
| 看板 | 表头收敛为 **类 / 真尺寸 / struct尺寸 / census洞字节 / 成员数 / 判定 / 出处**（五列数据+类+出处），数字全部脚本生成 |
| `--all` 实跑 | 8 类：PASS 2、待落位 5、偏差需修 1；**RC=1**（PropUI +164，既有偏差） |
| 自测 | 坏真值（+4）→RC=1；修正临时副本→RC=0；无 census 条目 →「待落位，洞面未核」（不 PASS） |
| 未落位类 | MainPropUI/EquipUI/LineupUI/SkillUI/SwordUI 仍「待落位」，未因尺寸对上而 PASS |

## 1. 相对 #68 的增量

| 项 | #68（rev1） | 本卡（rev2） |
|---|---|---|
| 类数 | 6（PropUI/MainPropUI/EquipUI/LineupUI/SkillUI/SwordUI） | **8**（+CCBRoleState、UIScenePanel） |
| 结构身份字段 | 仅 SwordUI 有 bases/vtable | CCBRoleState、UIScenePanel 也校验 bases+vtable（SwordUI 保留） |
| 无 census 条目 | 只附注「census无条目」，已落位类仍可 PASS | **判「待落位」**，洞面未核，不冒充 PASS |
| 落位后 census 陈旧 | 仍按旧洞字节判（可能误报超限） | 只判尺寸/结构，洞面标「未核」 |
| 看板列 | 10 列（含差额/struct文件/洞出处/真值出处） | **7 列**（五列数据+类+出处） |
| `--all` 判定计数 | 6 类 | 8 类（PASS2/待落位5/偏差1） |

原 6 类本次判定**没有变化**：PropUI 仍「偏差需修」（+164 既有），MainPropUI/EquipUI/LineupUI/SkillUI/SwordUI 仍「待落位」。本卡的判定变化只来自新增两类，以及「无 census 条目 / census 陈旧」两条规则。

## 2. ORACLE 新增常量与出处

`tools/r7_check/check_class.py`：

```python
"CCBRoleState": {"sizeof": 20568, "segments": 21, "landed": True, "max_holes": 4486,
                 "source": "#115 21段 oracle + #116 落位（表 0x56B364）；#122 第三方核对",
                 "bases": ("UIListBox", 0), "vtable": 0x0056B364},
"UIScenePanel": {"sizeof": 14236, "segments": 28, "landed": True, "max_holes": 0,
                 "source": "#117 28段 oracle + #120 落位（表 0x56B018）",
                 "bases": ("UIListBox", 0), "vtable": 0x0056B018},
```

出处链：
- CCBRoleState：尺寸 20,568 ← #115（`docs/audit/2026-11-27-r8-batch1-oracle.md`）+ #76（真尺寸/写界）；落位 #116（`data/status/r116_r8t1_ccbrolestate_20261127.md`）；第三方核对 #122（`docs/audit/2026-11-27-r8-t1-landing-review.md`，残留洞 4,486B）。表 0x56B364 来自 ctor 写表点。
- UIScenePanel：尺寸 14,236 ← #117（`docs/audit/2026-11-27-r8-batch1-oracle-2.md`，注解 14,232 少 4B）；落位 #120（注解 2026-11-27 15:11 已为 14,236/100 员/UIListBox@0/表 0x56B018）。若 #120 后续验收改动尺寸或表地址，按卡更新本常量并将 `landed` 置回 False。

## 3. 判定规则（改了什么）

原逻辑：

```
diff!=0 → 偏差
elif not landed → 待落位
elif max_holes 且 (hole_bytes None 或 >上限) → 偏差
else → PASS
```

问题：`landed=True` 但 census 无条目时 `hole_bytes=None`，原逻辑只在 `max_holes` 非空时偏差；`max_holes=None` 的类会直接 PASS——把「洞面未知」当成 0。

rev2 逻辑（`check_class.py`）：

```
diff!=0 → 偏差
elif not landed → 待落位
elif census 无条目 → 待落位 + "census无条目，洞面未核"   # 不再 PASS
elif census 陈旧（注解 mtime > census mtime）→ PASS + "census陈旧(落位后未刷新)，洞面未核"
elif max_holes 且洞字节>上限 → 偏差
else → PASS
```

说明：
- 「陈旧」只对 **landed 且尺寸对** 的类生效；未落位类在前面已判待落位。
- 陈旧时**不做**洞字节上限判断（旧数字是落位前快照，拿它判超限会误报）；同时在 notes 明写「洞面未核」，不把旧值当 0。
- 当前 census（`data/status/struct_holes_20261125.json`，mtime 12:08:13）早于两类落位（13:52 / 15:11），所以两类的洞字节 6,483 / 10,418 是**落位前**值，本卡不据此判 PASS 洞面，只判尺寸与结构身份。

## 4. 看板 rev2

`tools/r7_check/landing_board.py` 表头改为：

```
类 | 真尺寸 | struct尺寸 | census洞字节 | 成员数 | 判定 | 出处
```

- 真尺寸/出处：`check_class.ORACLE` 单一真值源（带出处卡号）。
- struct尺寸/成员数：`data/annotations/structs/<Cls>.json`。
- census洞字节：`data/status/struct_holes*.json` 中 mtime 最新一份；无条目显示「无条目」，不显示 0。
- 判定：复用 `check_one`，与核对器同口径。
- 出处列：`ORACLE.source` + struct 文件路径；数字全部脚本生成，无手录。

原样输出（2026-11-27 15:58 实跑）：

```
census: data/status/struct_holes_20261125.json (mtime 2026-11-27 12:08:13)
类             真尺寸     struct尺寸  census洞字节  成员数  判定                            出处                                                                                         
------------  ------  --------  ---------  ---  ----------------------------  -------------------------------------------------------------------------------------------
PropUI        28892   29056     292        100  偏差需修 (尺寸差=+164)               #36 oracle + #48 清单；#52 落位（洞≤1,500B）；data/annotations/structs/PropUI.json                  
MainPropUI    219984  219984    无条目        36   待落位                           #39 oracle + #51 清单；data/annotations/structs/MainPropUI.json                               
EquipUI       266260  266260    无条目        55   待落位                           #41 oracle + #51 清单；data/annotations/structs/EquipUI.json                                  
LineupUI      162772  162772    210        60   待落位                           #42 oracle + #51 清单（48 对象+尾块）；data/annotations/structs/LineupUI.json                       
SkillUI       101940  101940    无条目        39   待落位                           #56 分区底稿；data/annotations/structs/SkillUI.json                                             
SwordUI       402824  402824    536        106  待落位                           #69 SwordUI oracle + #60 定名（表 0x56F29C）；#75 落位卡；data/annotations/structs/SwordUI.json      
CCBRoleState  20568   20568     6483       69   PASS (census陈旧(落位后未刷新)，洞面未核)  #115 21段 oracle + #116 落位（表 0x56B364）；#122 第三方核对；data/annotations/structs/CCBRoleState.json
UIScenePanel  14236   14236     10418      100  PASS (census陈旧(落位后未刷新)，洞面未核)  #117 28段 oracle + #120 落位（表 0x56B018）；data/annotations/structs/UIScenePanel.json           

汇总: 8 类 · PASS 2，待落位 5，偏差需修 1
偏差需修: PropUI (rc=1)
RC=1
```

## 5. `--all` 原样输出（含退出码）

```
$ python3 tools/r7_check/check_class.py --all; echo RC=$?
census: data/status/struct_holes_20261125.json (mtime 2026-11-27 12:08:13)
类       oracle尺寸  注解sizeof  差额      成员数     oracle段数  census洞字节  判定    
------  --------  --------  ------  ------  --------  ---------  ------
CCBRoleState  20568     20568     +0      69      21        6483       PASS (census陈旧(落位后未刷新)，洞面未核)
EquipUI  266260    266260    +0      55      39        -          待落位   
LineupUI  162772    162772    +0      60      48        210        待落位   
MainPropUI  219984    219984    +0      36      30        -          待落位   
PropUI  28892     29056     +164    100     39        292        偏差需修 (尺寸差=+164)
SkillUI  101940    101940    +0      39      25        -          待落位   
SwordUI  402824    402824    +0      106     39        536        待落位   
UIScenePanel  14236     14236     +0      100     28        10418      PASS (census陈旧(落位后未刷新)，洞面未核)

汇总: 8 类 · PASS 2，偏差需修 1，待落位 5
  CCBRoleState oracle=20568 段数=21 出处=#115 21段 oracle + #116 落位（表 0x56B364）；#122 第三方核对
  EquipUI    oracle=266260 段数=39 出处=#41 oracle + #51 清单
  LineupUI   oracle=162772 段数=48 出处=#42 oracle + #51 清单（48 对象+尾块）
  MainPropUI oracle=219984 段数=30 出处=#39 oracle + #51 清单
  PropUI     oracle=28892 段数=39 出处=#36 oracle + #48 清单；#52 落位（洞≤1,500B）
  SkillUI    oracle=101940 段数=25 出处=#56 分区底稿
  SwordUI    oracle=402824 段数=39 出处=#69 SwordUI oracle + #60 定名（表 0x56F29C）；#75 落位卡
  UIScenePanel oracle=14236 段数=28 出处=#117 28段 oracle + #120 落位（表 0x56B018）
RC=1
```

计数自洽：PASS 2 + 待落位 5 + 偏差 1 = **8** 类。

## 6. 自测

### 6.1 坏真值必须 rc1

在进程内把 `CCBRoleState` 真值 +4（20,572），跑单类：

```
CCBRoleState  20572     20568     -4      69      21        6483       偏差需修 (尺寸差=-4)
RC_WRONG= 1
```

恢复真值后：

```
CCBRoleState  20568     20568     +0      69      21        6483       PASS (census陈旧(落位后未刷新)，洞面未核)
RC_RESTORED= 0
```

### 6.2 全齐必须 rc0

复制 8 个 struct 到 `/tmp/r7rev2`，仅把 PropUI 的 `binary_size` 从 29,056 改为 28,892（既有偏差清零），跑 `--all --structs-dir /tmp/r7rev2`：

```
汇总: 8 类 · PASS 3，待落位 5
RC=0
```

### 6.3 无 census 条目不得 PASS

在内存 census 索引中删除 `CCBRoleState` 后调用 `check_one`：

```
待落位 ['census无条目，洞面未核']
```

### 6.4 落位后 census 陈旧的处理

同一调用（真实 census）返回：

```
PASS ['census陈旧(落位后未刷新)，洞面未核']
```

即：尺寸/结构已对；洞面因 census 未刷新而**不判、不当 0**，notes 明示。

## 7. 退出码契约

| 场景 | rc |
|---|---|
| 全齐（所有 landed 类尺寸/bases/vtable 对，landed 类无偏差） | 0（6.2 实测） |
| 任一「偏差需修」（尺寸不符、bases/vtable 不符、洞超上限） | 1（6.1 实测；当前 `--all` 因 PropUI +164 为 1） |
| 运行错误（缺 struct 文件/缺 census） | 2（landing_board 对缺文件记偏差，check_class 缺文件 SystemExit） |

## 8. 只读与写面自证

```
$ git status --short -- tools/r7_check docs/audit/2026-11-27-r7-landing-board-rev2.md
?? tools/r7_check/
?? docs/audit/2026-11-27-r7-landing-board-rev2.md
```

- `tools/r7_check/` 整个目录在仓库里仍是 **untracked**（#80 起如此，PMO 已知），因此显示 `??` 而不是 `M`；本卡只改其中的 `check_class.py`、`landing_board.py` 两个文件（`python3 -m py_compile` 通过）。
- 未改 `data/annotations/**`、`data/status/**`；未跑 apply/export/codegen/probe/match。工作树里 `data/**` 的既有 `M` 是其他卡/他人改动，不是本卡产生。
- 未改任何真值来源的原始底稿；ORACLE 常量只追加/引用，不改既有 6 类数值。

## 9. 未决

1. **census 待刷新**：`struct_holes_20261125.json` 仍是落位前快照（CCBRoleState 22,224/89/6,483；UIScenePanel 14,232/71/10,418）。刷新后本表两类洞字节应更新，`landed` 类才会进入真实洞上限判断。
2. **#120 验收状态**：本卡按注解实况（14,236/100/表0x56B018）将 UIScenePanel 记 `landed=True`；若 #120 后续退回或改表，改回 `landed=False` 即自动判「待落位」。
3. **PropUI +164 为既有偏差**（29,056 vs 28,892），不在本卡写面；`--all` 因此保持 rc1。
4. 看板 rev2 只保留五列数据+出处；`#68` 的差额/struct文件/洞出处列已并入「出处」或由判定 notes 表达，若需要可加 `--detail`（本卡未实现）。
