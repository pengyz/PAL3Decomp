# 核对器纳入 StateUI 真尺寸（171,244）与覆盖闭环

- 卡：`tsk_01M8ER4S21T3RMEX4G8JN8`（写面 `tools/r7_check/`、`docs/audit/`）
- 工具：`tools/r7_check/check_class.py`（rev4）、`tools/r7_check/landing_board.py`
- 依据：#158 oracle（StateUI，T6）、#143/#154（UITitle）、#146（rev3 基线）
- 结果：表内类数 **10 → 12**；`--all` 输出 **PASS 4 / 待落位 5 / 偏差需修 3，RC=1**
- 只读：未改 annotation、未跑 apply/export/codegen/probe/match

## §0 相对 #146 的增量

| 项 | #146（rev3） | 本卡（rev4） |
|---|---|---|
| ORACLE 类数 | 10 | **12** |
| 新增 | CCBUIPanel / MainEquipUI（已落位） | **StateUI（待落位）**、**UITitle（已落位、原漏表）** |
| 新增常量 | — | StateUI：`sizeof=171244`、`segments=27`、`ctor=0x482ED0`、`bases=UIListBox@0`、`vtable=0x56BA30`、`landed=False`、`max_holes=None` |
| 新增常量 | — | UITitle：`sizeof=9520`、`segments=24`、`ctor=0x44AB90`、`bases=UIWnd@0`、`vtable=0x56AFD4`、`landed=True`、`max_holes=18` |
| 覆盖闭环名单 | 4 类 | 5 类（`R8_LANDED` 增 UITitle） |
| 判定口径 | 不变 | 未落位且 census 无条目时补 note「census无条目，洞面未核」（不得当 0/PASS） |
| `--all` | 10 类 PASS3/偏差2/待落位5 RC=1 | 12 类 PASS4/偏差3/待落位5 RC=1 |

## §1 StateUI 入表

```python
"StateUI": {"sizeof": 171244, "segments": 27, "landed": False, "max_holes": None,
            "source": "#158 27段 oracle（T6，StateUI，scope 扩展）；注解 162,000 为旧值",
            "ctor": "0x482ED0", "bases": ("UIListBox", 0), "vtable": 0x0056BA30},
```

- 真尺寸 **171,244=0x29CEC**：`original/PAL3.exe.asm:240476 push 29CECh` 全库唯一 → `asm:240485 call sub_482ED0` → `asm:240496 mov [esi+2AFB8h],eax`。
- ctor 27 段（21 构造段 + 6 对齐段）Σ=171,244；写界 `[esi+29CE8h]`，+4=0x29CEC（#158 §2）。
- **旧注解 162,000 没有作为常量**：只出现在 `source` 的说明里。

## §2 未落位判定

- StateUI `landed=False`：尺寸对上也只会判「待落位」，不会 PASS。
- 当前工作树 `StateUI.json` 仍是落位前旧值 **162,000**（mtime 19:49，非本卡所改），因此 `--all` 的 StateUI 行是 **偏差需修（尺寸差 -9,244）**——这是落位前的预期错误，不是落位完成。
- census 无条目时：`待落位` + `notes=["census无条目，洞面未核"]`，不会被当 0 或 PASS。

## §3 自测（实跑）

### 3.1 真尺寸署名（临时副本，注解=171,244）

```
$ cp StateUI.json /tmp/r7state/StateUI.json   # 把 binary_size 改成 171244
$ python3 tools/r7_check/check_class.py StateUI --structs-dir /tmp/r7state
StateUI  171244  171244  +0  66  27  2895  待落位
RC_TRUE=0
```

### 3.2 旧值（临时副本，注解=162,000）

```
$ # 把 binary_size 改回 162000
$ python3 tools/r7_check/check_class.py StateUI --structs-dir /tmp/r7state
StateUI  171244  162000  -9244  66  27  2895  偏差需修 (尺寸差=-9244)
RC_OLD=1
```

### 3.3 无 census 条目

```python
check_one("StateUI", cidx={}, census_mtime=0, structs_dir="/tmp/r7state")
# -> verdict="待落位"
```

三条合起来证明：**尺寸对上是待落位、旧值是偏差、无洞数据不 PASS**。

## §4 `--all` 原样输出

```
$ python3 tools/r7_check/check_class.py --all
census: data/status/struct_holes_20261125.json (mtime 2026-11-27 21:40:30)
类       oracle尺寸  注解sizeof  差额      成员数     oracle段数  census洞字节  判定
CCBRoleState  20568   20568     +0     69    21      4486     PASS
CCBUIPanel    22112   22112     +0     11    11      284      PASS
EquipUI       266260  266260    +0     55    39      -        待落位 (census无条目，洞面未核)
LineupUI      162772  162772    +0     60    48      210      待落位
MainEquipUI   209008  209008    +0     76    40      10148    PASS
MainPropUI    219984  219984    +0     36    30      -        待落位 (census无条目，洞面未核)
PropUI        28892   29056    +164    95    39      18652    偏差需修 (尺寸差=+164,struct多算164B... )
SkillUI       101940  101940    +0     39    25      -        待落位 (census无条目，洞面未核)
StateUI       171244  162000   -9244   66    27      2895     偏差需修 (尺寸差=-9244)
SwordUI       402824  402824    +0    106    39      536      待落位
UIScenePanel  14236   14236     +0    100    28      285      偏差需修 (vtable≠0x56AFFC)
UITitle       9520    9520      +0     35    24      18       PASS
汇总: 12 类 · PASS 4，偏差需修 3，待落位 5
RC=1
```

- 三档计数 **4+5+3=12**，与表内类数一致。
- RC=1 由 **PropUI(+164)**、**UIScenePanel(vtable≠0x56AFFC)**、**StateUI(-9244)** 三条既有/预期偏差驱动，不是本卡引入的新红。

## §5 覆盖闭环

### 5.1 已落位但不在表内（逐类结论）

检查面：`git log --since="2026-11-27 19:00" -- data/annotations/structs/` + 工作树文件实测。

| 类 | 落位事实 | 本卡结论 |
|---|---|---|
| **UITitle** | commit `d80ef40fe`（R8-T5 洞区落位，24→35 成员，洞 8,223B→18B）；工作树 35 员/9,520/UIWnd@0/表0x56AFD4 | **需追加入表 → 已入表**（landed=True, max_holes=18） |
| UICoverFrm | 工作树仍 14,952/51 员/UIFrameWnd（#156 落位 in_progress，未提交） | **未落位，暂不入表**；落位后按同样格式追加 |
| StateUI | 工作树仍 162,000/66 员旧值（#151 未开工） | 已入表，`landed=False`，当前偏差 -9,244 |
| CCBRoleState / UIScenePanel / CCBUIPanel / MainEquipUI | #116/#120/#128/#133/#134 已落位 | 已在表（#146 完成） |
| MainPropUI / EquipUI / LineupUI / SkillUI / SwordUI | 属 R7 落位类，已在表；`landed=False` 是 #126/#146 的既有口径 | 不在「漏表」范围；是否改 landed 需另卡，不在本卡写面 |

### 5.2 缺类自检

`--all` 入口保留 `R8_LANDED` 缺类即 `SystemExit`；本卡把 UITitle 加进名单后，名单 5 类全部在 ORACLE：

```
R8_LANDED = ("CCBRoleState", "UIScenePanel", "CCBUIPanel", "MainEquipUI", "UITitle")
```

## §6 本卡为 StateUI 落位提供的闸

1. **尺寸闸**：落位后 `binary_size` 必须=171,244；差 1B 即「偏差需修」，不会因“洞数据缺失”被放过。
2. **结构闸**：`bases` 必须 UIListBox@0、`vtables` 含 0x56BA30（ctor 写表点）；不符即偏差。
3. **洞面闸**：`max_holes=None` 现在只判尺寸/结构；落位卡完成后把 `landed=True` 并写入实测洞上限（真布局 297B/6 段），由本表统一执法。
4. **回归闸**：`--all` 中 StateUI 从「偏差」变「待落位」= 尺寸已改对但尚未验收；从「待落位」变「PASS」= 落位验收通过且 census 新鲜。落位卡可直接用这两个状态变化做验收信号。

## §7 只读自证

- 修改：`tools/r7_check/check_class.py`（rev4，mtime 22:59:01，sha256 `5c1f4619…`）；`landing_board.py` 未改（15:50:54，sha256 `ed128ef9…`），自动显示 12 行 7 列。
- `tools/r7_check/` 整体仍是 **untracked（??）**（#146 已知事实），所以 `git diff` 无输出；本卡只改上述一个文件。
- `StateUI.json` 的 `M` 是 19:49 他人既有改动（内容仍是旧值 162,000），非本卡所改。
- 未改 `data/annotations/`、`pal3/src/`、`data/status/`；未跑管线。
