# UIListBox=1288 全库重排规划（#188，零落地）

> 任务：`tsk_01M8NB28K30T9HFSDBZKCZ`。写域只有本文件与 `data/status/uilistbox_1288_impact_20261202.json`。
> 本卡不改 `data/annotations/`、不跑 apply/export/codegen/probe/match。

## §0 现场（2026-11-30T12:53）

- `ps -eo pid,etimes,cmd | grep -E 'cli\.py|idat|codegen|probe'`：**无进程**。
- `git status --porcelain data/annotations/`：`?? data/annotations/archive/gbBinkVideo_retired_20261125.json`（既存，非本卡）。
- `data/annotations/structs/UIListBox.json`：sha256 `a34081a02987d075207a86d81f88e4bbb920d80334ecd47502a8f4b314e238d6`，`binary_size=72`。
- MagicUI 七个成员原文（`known_members` 键原文）：`0x3366c ml_SpeList`、`0x33b74 ml_FengList`、`0x3407c ml_LeiList`、`0x34584 ml_ShuiList`、`0x34a8c ml_HuoList`、`0x34f94 ml_TuList`、`0x3549c ml_SuangList`，类型均为 `UIListBox`。

## §1 结论（口径先写）

- 1288 是 **UIListBox 的类型宽度**：A 级=五条 `lea` 步长（`original/PAL3.exe.asm:198682/198685/198688/198691` 等，`+33C18h/33CB0h/33D48h/33DE0h`）+ PDB `union UIListBox size=1288`；`0x43dfc0` 类 ≥1208 与 `0x43dcd0`(72B) 不同类。
- 1,216 = `0x508 − 0x48`（类首 `0x44`/vtable `0x48`，间距算术，B 级）；「1208」已由 #129 撤回，不作依据。
- 影响面：全库 **16 个成员**含 `UIListBox`；其中 **12 个按值**、4 个指针成员（`UIListBox *`/`UIListBox *[N]`，布局不受宽度影响）。

## §2 影响面全表（实测，非估算）

| 类                      | 成员                   | offset | 当前跨度 | 当前类型 | 值个数 | 需要宽度 | 越界 | 组 |
|---|---|---|---|---|---|---|---|---|
| MagicUI | `ml_SpeList` | 0x3366c | 1288 | `UIListBox` | 1 | 1288 | 0 | A 纯尾部扩展 |
| MagicUI | `ml_FengList` | 0x33b74 | 1288 | `UIListBox` | 1 | 1288 | 0 | A 纯尾部扩展 |
| MagicUI | `ml_LeiList` | 0x3407c | 1288 | `UIListBox` | 1 | 1288 | 0 | A 纯尾部扩展 |
| MagicUI | `ml_ShuiList` | 0x34584 | 1288 | `UIListBox` | 1 | 1288 | 0 | A 纯尾部扩展 |
| MagicUI | `ml_HuoList` | 0x34a8c | 1288 | `UIListBox` | 1 | 1288 | 0 | A 纯尾部扩展 |
| MagicUI | `ml_TuList` | 0x34f94 | 1288 | `UIListBox` | 1 | 1288 | 0 | A 纯尾部扩展 |
| MagicUI | `ml_SuangList` | 0x3549c | 1288 | `UIListBox` | 1 | 1288 | 0 | A 纯尾部扩展 |
| MainEquipUI | `ml_Equiplist` | 0x316b0 | 1288 | `UIListBox` | 1 | 1288 | 0 | A 纯尾部扩展 |
| UIRoleSelectDialog | `m_list` | 0x318 | 1288 | `UIListBox` | 1 | 1288 | 0 | A 纯尾部扩展 |
| PropUI | `ml_ListProp` | 0x6474 | 1244 | `UIListBox` | 1 | 1288 | 44 | B 可解释越界 |
| UIRoleSelect | `m_list` | 0x58 | 1208 | `UIListBox` | 1 | 1288 | 80 | B 可解释越界 |
| SaleUI | `m_ListBoxes` | 0x18384 | 1224 | `UIListBox[17]` | 17 | 21896 | 20672 | C 需改其他成员 |
| CCBItemWindow | `m_pItemList` | 0x50 | 12 | `UIListBox *[3]` | &mdash; | &mdash; | &mdash; | 指针成员（不计布局） |
| CCBMagicWindow | `m_pMagicList` | 0x4c | 24 | `UIListBox *[6]` | &mdash; | &mdash; | &mdash; | 指针成员（不计布局） |
| CCBParabolaWindow | `m_pItemList` | 0x50 | 4 | `UIListBox *` | &mdash; | &mdash; | &mdash; | 指针成员（不计布局） |
| CCBSkillWindow | `m_pSkillList` | 0x50 | 4 | `UIListBox *[1]` | &mdash; | &mdash; | &mdash; | 指针成员（不计布局） |

**复跑**：见 §8 命令 1；`value_members=12`、`pointer_members=4`、合计 `16`。

## §3 三组与迁移顺序

分组判据（lead 写死）：**A** `offset+1288≤下一成员`；**B** 越界 ≤96B 且有填充证据/下一成员可后移；**C** >96B 或下一成员被绝对偏移访问。

- **A 组 9 个（纯尾部扩展）**：`MagicUI`×7 + `MainEquipUI.ml_Equiplist` + `UIRoleSelectDialog.m_list`。当前跨度已是 1288，宽度改后**偏移一个不动、类尺寸不变**，只把 1,216B/成员的未建模空间填成真实类型（9×1,216=10,944B）。
- **B 组 2 个（可解释越界）**：
  - `UIRoleSelect.m_list@0x58`：span 1208→1288，后移 `m_bk@0x510` 一个成员 +80，类尺寸 1488→**1568**；容器 `Comp_DonateUI.m_SelectDlg@0x6f18` span 已是 1568 ⇒ **容器 0 变化**（+80 由既有 padding 吸收）。
  - `PropUI.ml_ListProp@0x6474`：span 1244→1288，后移 15 个成员 +44，类尺寸 29056→**29100**。
- **C 组 1 个（需改其他成员）**：`SaleUI.m_ListBoxes@0x18384`（`UIListBox[17]`，span 1224→21896，需后移 23 个成员 **+20,672**，类尺寸 105912→126584）。**建议单独卡**：`[0x1884c,0x19c86]` 区间的绝对 offset 访问本卡未逐一审计，必须在落地卡用 match partial diff 当场判。

**每组预计新增 C10 条数（算法：翻宽度后，成员 span 与 `1288×N` 比较；`span<需要宽度` 的每个成员=1 条 C10，未顺延成员时按此算）**：

| 组 | 成员/类 | 翻宽度后的 C10（若本组已按 §3 顺延） | 若本组不顺延直接翻宽度的 C10 |
|---|---|---|---|
| A | 9/8 | **0**（`span==1288`，恰好不越界） | 0 |
| B | 2/2 | **0**（`UIRoleSelect` 后移 1 成员+80、`PropUI` 后移 15 成员+44 后 span=1288） | 2（`UIRoleSelect` 80B、`PropUI` 44B 越界） |
| C | 1/1 | **0**（`SaleUI` 后移 23 成员+20,672 后 span=21896） | 1（`SaleUI` 越界 20,672B） |
| 指针 | 4/4 | 0 | 0 |

**顺序**（批次=改动与复核顺序，不是可停的中间态）：

| 批次 | 内容 | 门禁 |
|---|---|---|
| 0 | 确认无管线进程、登记 §6 的 sha、备份 | 无 |
| 1 | A9：9 个成员类型 `UIListBox`（offset 不动） | check `0 new + 22 frozen` |
| 2 | B1 `UIRoleSelect`（+80，同步 `Comp_DonateUI` 0 变化）+ B2 `PropUI`（+44） | check + probe 相关单元 + match |
| 3 | C `SaleUI`（+20,672）——建议拆出单独卡 | check + probe SaleUI + match partial diff |
| 4 | **翻转 `UIListBox.binary_size 72→1288`**（唯一类型宽度改动） | check `0 new + 22 frozen`、probe ok 不降、match `L1≥207`、population `1273/1389`、`rebaseline null` |

> 为什么宽度翻转放最后：宽度是全局类型；先翻会让未调整的 B/C 成员立刻「跨度>下一成员」报 C10。先调成员（A/B/C 的 offset/size）再翻宽度，任一时刻只存在「gap 变大」而不存在「成员重叠」，check 不红。

## §4 字节影响汇总

| 组 | 类尺寸增量 | 成员后移 | 说明 |
|---|---|---|---|
| A9 | 0 | 0 | 仅填充 10,944B 既有 gap |
| B1 | +80 | 1 个成员 | `Comp_DonateUI` 0 变化 |
| B2 | +44 | 15 个成员 | 自身容器无 |
| C | +20,672 | 23 个成员 | 建议单卡 |
| 合计 | **+20,796** | 39 个成员 | 不含指针 4 |

## §5 门禁预期（可验证形式）

- **check**：`python3 pipeline/check_annotations.py` → 末三行 `0 new errors + 22 frozen(advisory), 113 warnings — PASS`。frozen **不许涨**。
- **probe**：`python3 pipeline/cli.py probe all --only <受影响单元>` → ok 不降。**现场基线 ok=166/fail=63；卡面写 `ok≥167`，差 1**——#185 只把 RoleSystem 错误 44→30、未新增 ok 单元，现场仍是 166。该差需 lead 确认「≥167」是笔误还是要求先补一个单元。
- **match**：`python3 pipeline/cli.py match` → `L1≥207`、`population 1273/1389` 不缩、`rebaseline: null`、`LOST (0)`。
- **dashboard**：`python3 tools/gates/baseline_dashboard.py` 读 s2/s4 原文，四个时点分开写，不混快照。

## §6 回退点（每批前登记；失败只退本批）

| 文件 | 当前 sha256 | 用途 |
|---|---|---|
| `UIListBox.json` | `a34081a02987d075207a86d81f88e4bbb920d80334ecd47502a8f4b314e238d6` |
| `MagicUI.json` | `7ac9de7046850c27e0c4416de0c28fd6f9e150cad90e61ba32e218c0f228be1e` |
| `UIRoleSelectDialog.json` | `f79877c962ade465304046153c2db61a1df31402731d2db334da4950fbb8a58c` |
| `MainEquipUI.json` | `8b9a01fcb6f0a0ffdac4f4b3ee35e05ca02ca5287b5460a5b6866e3dad0f5320` |
| `UIRoleSelect.json` | `55de86fca52595d9a354c38e9f252f013592807a1f3bf4a6de6334721faa73d6` |
| `PropUI.json` | `2017e25c9193f220ca33ced525bc8054ca161752134dcb6f5ea1693cb65b3bdd` |
| `SaleUI.json` | `e16cc5381f09e2fc9acaf7388b7f43e352db79816697b3d7a227e28138c8a35d` |
| `Comp_DonateUI.json` | `1c8787a588cdcfe1588c89f8f0781dc13f04e937bcac64129ab47a50de57e8b4` |

- 回退顺序：先 `UIListBox.binary_size` 翻回 72，再退本批成员 offset/size；A9 只退类型。整卡回退=8 文件全部回 git 版本，重跑 check 证明回到 `0 new + 22 frozen`。

## §7 边界（未覆盖事项）

1. **零落地**：未改注解、未跑管线；本卡只给规划。
2. **probe ok 167 vs 166**：见 §5，单列交 lead 拍板（不凑数）。
3. **SaleUI 绝对 offset 访问**：未逐一审计，C 组单列单卡；落地时以 match partial diff 判别。
4. 本卡不裁 `UIListBox` 宽度本身（1288 的证据来自 lead 给的 A 级五条 lea + PDB；我复核了 asm 四行存在，函数归属 `0x48a390–0x48b34a` 未逐字节复核）。

## §8 复现命令

```bash
# 1) 影响面全表（16 成员/12 按值）
python3 - <<'PY'
import json,glob,os,re
for f in glob.glob('data/annotations/structs/*.json'):
    d=json.load(open(f)); cls=os.path.basename(f)[:-5]
    for k,v in (d.get('known_members') or {}).items():
        if 'UIListBox' in str(v.get('type')): print(cls,k,v.get('type'))
PY
# 2) 1288 步长证据
grep -n '33C18h\|33CB0h\|33D48h\|33DE0h' original/PAL3.exe.asm
# 3) 门禁（落地卡执行）
python3 pipeline/check_annotations.py
python3 pipeline/cli.py probe all --only <units>
python3 pipeline/cli.py match
```

## §9 回执（QA checklist 对照）

- [x] 开工现场：ps/git status/UIListBox sha+binary_size/MagicUI 七 offset 原文（§0）。
- [x] 影响面实测全表 + 扫描命令（§2/§8）。
- [x] 三组齐全 + 每批顺序与理由（§3）。
- [x] 门禁预期 + 回退点（§5/§6）；probe 167 vs 166 已单列阻断。
- [x] 零落地：`git status --porcelain data/annotations/` 仅既存 archive `??`；未跑管线。

> JSON 数据源：`data/status/uilistbox_1288_impact_20261202.json`（sha256 见提交说明）。
