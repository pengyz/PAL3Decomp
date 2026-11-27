# R7 收官读数刷新：README + 轮次表 + 洞面两栏口径

- 卡：#100 `tsk_01M8DAWC4ATN17FW9H1Z4S`
- 写面：`README.md`、`docs/audit/`
- 性质：只读实跑；未改 `data/` 下任何 census/基线文件
- 时点：2026-11-27 09:46–09:52（Asia/Shanghai）

## §0 结论

1. **对外读数已从 #53（03:12）口径刷新到 09:50**：S2 159/230（613 错）、L1 锚 189/工作树实跑 193、check 0+34+111 PASS、checker 6 类 PASS 1/待落位 5。
2. **洞面改两栏制**：当前 census **326,900 B / 960 洞 / 197 类**；另有 **interim 430,256 B**（CCCTData，#89）**不计入已建模**。R7 四类落位贡献已建模 **−63,380 B**。R7 前全库洞面 757,156 B = 326,900 + 430,256。
3. **interim 归零 ≠ 布局进展**：CCCTData 只是把 430,256 B 从「洞」改成 `_tail_000 char[430256]` 占位，成员语义未普查。
4. 轮次表补 R7 六行（四类已落 + LineupUI 未落 + EquipUI 尾区前置复核），旧 R7 底稿行保留；#53 旧读数在 README 保留一行并标日期。

## §1 现场读数（原样输出）

### 1.1 git 基线

```text
$ git log -1 --format='%H %ci'
140c59b5d210fe8c351eead4fbbc1615c4d95a9f 2026-11-27 08:23:23 +0800
```

### 1.2 `python3 pipeline/cli.py status`（节选，09:46 实跑）

```text
当前普查（data/status/probe_census.json）：
  S2 159/230 · 总错误 613 · 2026-11-27T08:13:32

compile_baseline.json      S2 159/233  @ 2026-11-24T00:24:38
baselines/latest.json      S2 900/995  @ 2026-11-26T19:16:35
s4_baseline.json           L1 棘轮=193（pipeline/compare_pal3.py）
⇒ ❌ 两份 S2 基线互相矛盾（159/233 vs 900/995）
```

说明：两份 S2 矛盾是陈旧文件集（compile_baseline 停在 11-24），**不是实况退化**；实况读 `probe_census` 的 159/230·613。L1 的 193 是工作树 stats，锚定仍是 189（见 §1.3）。

### 1.3 L1 两栏

```text
$ python3 - <<'PY'
import json; d=json.load(open('data/status/s4_baseline.json'))['stats']
print(d['match_L1'], d['matched'], d['symbols'], d['partial'], d['match_L1_semantic'])
PY
193 1161 1272 830 13
```

- HEAD 版 `s4_baseline.json`：`match_L1=189`、matched 1152/1259 —— **锚定 189**。
- 工作树 stats：193、matched 1161/1272、mtime 2026-11-27 08:29:46 —— 08:29 那次 match 默认写入。
- `rebaseline` 块为 **null**：**本次未 rebaseline**。
- 符号数 1259→1272（+13），工具标「可比总体已变化 ⇒ 两次不可直接比较」；对外写两栏，不把 193 说成锚。

### 1.4 `python3 pipeline/cli.py check`（节选，09:46 实跑）

```text
0 new errors + 34 frozen(advisory), 111 warnings — PASS
...
[Invariants] advisory 模式（只报告计数，不影响退出码）
[A] PASS：没有任何 code 位置的 __vftable
[B] PASS：152 个 sub_ 符号的声明/调用形参数全部一致
```

### 1.5 `python3 tools/r7_check/check_class.py --all`（原样，09:46 实跑）

```text
census: data/status/struct_holes_20261125.json (mtime 2026-11-27 08:57:40)
类       oracle尺寸  注解sizeof  差额      成员数     oracle段数  census洞字节  判定
EquipUI  266260    266260    +0      55      39        -          待落位 (census无条目)
LineupUI 162772    162772    +0      65      48        13928      待落位
MainPropUI 219984  219984    +0      36      30        -          待落位 (census无条目)
PropUI   28892     28892     +0      50      39        292        PASS
SkillUI  101940    101940    +0      53      25        99428      待落位
SwordUI  402824    402824    +0      106     39        536        待落位

汇总: 6 类 · PASS 1，待落位 5
```

判定说明：待落位 = ORACLE `landed=False` 或 census 条目缺失（零洞类不入 census），六类 sizeof 差额全为 +0。

## §2 洞面两栏与逐笔归因

### 2.1 当前 census（原样）

```text
$ python3 - <<'PY'
import json; d=json.load(open('data/status/struct_holes_20261125.json'))
print(d['_meta']); print('sum', sum(e['hole_bytes'] for e in d['classes']))
PY
{'classes_with_holes': 197, 'total_hole_bytes': 326900, 'total_holes': 960, ...}
sum 326900
```

文件 mtime 2026-11-27 08:57:40；`classes` 197 条（有洞类），`total_holes=960`；未改文件。

### 2.2 逐笔归因（R6 末 → 当前）

| 步骤 | 字节 | 依据 |
|---|---:|---|
| R6 末全库洞面（#53 03:12） | 820,536 | README #53 行；200 类 / 1073 洞 |
| R7-T1 PropUI 落位 | −18,360 | 18,652→292（#52 done） |
| R7-T2 MainPropUI 落位 | −16,896 | 16,896→0（#61 done） |
| R7-T3 SwordUI 落位 | −12,164 | 12,700→536（#75 done） |
| R7-T4 EquipUI 落位 | −15,960 | 15,960→0（#82 done） |
| R7 小计（已建模） | **−63,380** | 四类合计 |
| R7 后、interim 前洞面 | 757,156 | 820,536 − 63,380 |
| #89 CCCTData interim | −430,256 | `_tail_000 char[430256]`，`interim:true` |
| 当前仍为洞 | **326,900** | 757,156 − 430,256（census 实测同值） |

### 2.3 两栏定义

- **已建模字节**：有成员名/类型/证据的字节（R7 四类 63,380 B 属此栏）。
- **interim 未普查字节**：尺寸已知、但成员语义未普查的占位（CCCTData 430,256 B）。
- **仍为洞**：找不到成员解释的字节（326,900 B）。

**口径警示**：interim 归零不是布局进展。若只报「洞 326,900」，读者会以为 R7 消掉 493,636 B；实际只有 63,380 B 是建模，430,256 B 是占位搬家。

### 2.4 LineupUI

13,928 B 保持（65 员 / 48 段 / 22 洞）；oracle #42 已 done，落位未开，不计入 R7 已建模增量。

## §3 R7 六类轮次表（写入 README）

| 类 | 真 sizeof | 洞前 | 洞后 | 增量 | 卡号 / 状态 |
|---|---:|---:|---:|---:|---|
| PropUI | 28,892 | 18,652 | 292 | −18,360 | oracle #36；落位 #52 done |
| MainPropUI | 219,984 | 16,896 | 0 | −16,896 | oracle #39；落位 #61 done |
| SwordUI | 402,824 | 12,700 | 536（8 段） | −12,164 | oracle #69；落位 #75 done |
| EquipUI | 266,260 | 15,960 | 0 | −15,960 | oracle #41；落位 #82 done |
| EquipUI 尾区前置 | — | 80（0x40FC4–0x41014） | `tagRECT[5]`，非留白 | 0（属上一行） | #96 核对：写 `sub_49A6E0`、读 `sub_49FBE0` |
| LineupUI | 162,772 | 13,928 | 13,928 | 0（未落位） | oracle #42 done |
| **合计** | — | — | — | **−63,380** | — |

## §4 README 改动点

1. 标题日期 2026-11-27 → 2026-11-27 09:50；读数全部换 09:46 实跑值。
2. L1 改为「锚定 189 / 工作树实跑 193」两栏，注明未 rebaseline、符号 +13 不可直接比较。
3. 洞面改「已建模 −63,380 / interim 430,256 / 仍为洞 326,900」三段，写明 757,156=326,900+430,256 与「interim 归零≠布局进展」。
4. 轮次表补 R7 六行 + 合计行；删「PropUI 落位待开」旧行；R7 底稿、R7 灰区历史保留在底稿/SwordUI 行。
5. 保留 #53 旧读数一行（标 03:12）与 #4/#19 更早口径。
6. 加一条 status 两套 S2 基线矛盾的说明（陈旧基线，非退化）。

## §5 差异与未决

1. 卡面「洞面约 326,900」与实测 326,900 一致；卡面「757,156」实测为 interim 前口径（326,900+430,256），已写明。
2. 卡面六类含「EquipUI 前置」，本报告按「EquipUI 尾区 80 B 前置复核」落一行（#96），若指其他对象需指名。
3. SkillUI 99,428 B 未落位、LineupUI 13,928 B 未落位，仍计入当前 326,900 B。
4. L1 193 未 rebaseline（需 Human 批准）；锚 189 不变。

## §6 只读自证

```text
$ git status --short README.md docs/audit/2026-11-27-r7-final-readout.md
 M README.md
?? docs/audit/2026-11-27-r7-final-readout.md
```

- `data/status/struct_holes_20261125.json` mtime 08:57:40（早于本卡 09:45 开工），未改。
- `data/status/s4_baseline.json` 工作树 M 为 08:29 match 写入（早于本卡），本卡未跑 match。
- 未跑 apply/export/codegen/probe/match/loop。

## §7 复现命令

```bash
python3 pipeline/cli.py status
python3 pipeline/cli.py check
git log -1 --format='%H %ci'
python3 tools/r7_check/check_class.py --all
python3 - <<'PY'
import json
d=json.load(open('data/status/struct_holes_20261125.json'))
print(d['_meta']); print(sum(e['hole_bytes'] for e in d['classes']))
PY
```
