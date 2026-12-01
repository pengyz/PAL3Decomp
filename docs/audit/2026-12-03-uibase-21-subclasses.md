# UIListBox 基类改名 `UIListBoxBase` 影响面清单（只读）

> 本卡是 C 方案的「改名前置清单」，不是 1288 落地。零落地：不改任何 JSON、不新建类型、不碰 PropUI/UIRoleSelect/SaleUI。
> 现场时间 2026-11-30 14:0x；快照见 §5。

## 1 名单口径与实测类集

```bash
python3 - <<'PY'
import json,glob
S={}
for f in glob.glob('data/annotations/structs/*.json'):
    d=json.load(open(f)); S[d['name']]=d
names=sorted(n for n in S if any(isinstance(b,dict) and b.get('name')=='UIListBox'
        for b in (S[n].get('bases') or [])))
print(len(names), names)
PY
```

输出 **19 类**（`bases` 里 `name == "UIListBox"`、偏移全为 0）：

| # | 类 | binary_size | UIListBox 位置 | 改指目标 | 尺寸变化 |
|---|---|---|---|---|---|
| 1 | CCBRoleState | 20568 | `{"name":"UIListBox","offset":0}` | `{"name":"UIListBoxBase","offset":0}` | 不变 20568 |
| 2 | CCBStage | 672040 | 同上 | 同上 | 不变 672040 |
| 3 | CCBUI | 2632 | 同上 | 同上 | 不变 2632 |
| 4 | CCBUICtrl | 116 | 同上 | 同上 | 不变 116 |
| 5 | CCBUIPanel | 22112 | 同上 | 同上 | 不变 22112 |
| 6 | CScreenMode | 5496 | 同上 | 同上 | 不变 5496 |
| 7 | EquipUI | 266260 | 同上 | 同上 | 不变 266260 |
| 8 | LineupUI | 162772 | 同上 | 同上 | 不变 162772 |
| 9 | MainEquipUI | 209008 | 同上 | 同上 | 不变 209008 |
| 10 | MainPropUI | 219984 | 同上 | 同上 | 不变 219984 |
| 11 | RoleStatePanel | 176256 | 同上 | 同上 | 不变 176256 |
| 12 | SaleUI | 105912 | 同上 | 同上 | 不变 105912 |
| 13 | SkillUI | 101940 | 同上 | 同上 | 不变 101940 |
| 14 | StateUI | 171244 | 同上 | 同上 | 不变 171244 |
| 15 | SwordUI | 402824 | 同上 | 同上 | 不变 402824 |
| 16 | UICoverFrm | 12956 | 同上 | 同上 | 不变 12956 |
| 17 | UIScenePanel | 14236 | 同上 | 同上 | 不变 14236 |
| 18 | UITitle_ArcSave | 4004 | 同上 | 同上 | 不变 4004 |
| 19 | UITitle_YXXX | 3832 | 同上 | 同上 | 不变 3832 |

（`bases` 原文均为 `{"name": "UIListBox", "offset": 0}`，唯一的额外字段是 `UIScenePanel` 的 `source` 证据行，改指时原样保留。）

## 2 与 #194 “21 类”的差异（必须说明）

- #194 的实验目录 `/tmp/c193/errclasses.txt` 共 **21 行**，但其中 **19 行是类名**，另 2 行是 SaleUI 的结构错（`member overlap: m_ListBoxes(UIListBox[17]…)` 与 `gap=-15188`）。
- 因此「21 类」是**把 2 行 ERROR 当成类名计数的结果**；实际被基类宽度变更波及的类是 **19 类**，与本文 `bases` 扫描逐一对上，无多无少。
- 另：`UIListBox` 自身不计入继承类；其 `bases` 为 `UIWnd@0`，改名为 `UIListBoxBase` 后自身 `binary_size` 仍 72。

## 3 关键判据：只改名，尺寸一个都不许变

- 基类改名不改变任何结构体宽度：`UIListBox` 当前 `binary_size=72`，改名后 `UIListBoxBase` 仍 72。
- 19 个类的 `binary_size` 均只由字段布局决定，与基类**名字**无关；上表「尺寸变化」列全部为「不变」，无风险项。
- 对照 #194（把基类宽度改成 1288）：`318 new errors / 19 类`、SaleUI 越界 15,188B。本卡不触发这一组错误，`check` 预期为 **0 new errors**。

## 4 sizeof 前后对照（3 类）

| 类 | 改前 binary_size | 改后 binary_size | 说明 |
|---|---|---|---|
| CCBUI | 2632 | 2632 | 基类子对象仍 72B（0x48），派生字段偏移不变 |
| EquipUI | 266260 | 266260 | 同上 |
| UIScenePanel | 14236 | 14236 | 同上；`bases` 的 `source` 行保留 |

`sizeof` 由 `UIListBoxBase` 的 72B 宽度决定，与类型名无关；这也是 A9 九处 span=1288 不能用同一个 72B 类型承载的原因（见 #202 决策表）。

## 5 现场快照（零落地）

```
$ python3 pipeline/check_annotations.py | tail -3
FROZEN: CANON:C10:RoleCamera:m_nStackSize:a RoleCamera.m_nStackSize@+32 落入基类gbCamera子对象区[0,376) — 布局冲突

0 new errors + 22 frozen(advisory), 113 warnings — PASS
```

```
$ git status --porcelain data/annotations/
?? data/annotations/archive/gbBinkVideo_retired_20261125.json
?? data/annotations/decompile_plan.json
```

- 两条 `??` 均为他人未跟踪文件（归档与解压计划），**不属于本卡写域**；本卡只新增本文档。
- `data/annotations/structs/` 无任何改动，`UIListBox.json` 仍 `binary_size=72`。

## 6 改指后的落地提示（供 C 方案实施卡，不在本卡执行）

1. `UIListBox.json` 的 `name` 改 `UIListBoxBase`（`binary_size` 72、vtable 0x56AD20 均不动）。
2. 19 个类的 `bases` 把 `UIListBox` 改 `UIListBoxBase`，偏移全 0、`source` 原样。
3. 新建 `UIListBox`（1288）只挂 A9 九处；PropUI 1244 / UIRoleSelect 1208 各自专名类型。
4. 落地门禁：check 0 new、census ok 不降、L1 ≥207、population 不缩、`rebaseline=null`。
