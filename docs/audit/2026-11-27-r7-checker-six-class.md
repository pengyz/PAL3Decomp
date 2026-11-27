# R7 核对器扩到 6 类（SwordUI 入表）与看板同步（#80）

日期：2026-11-27　｜　只读：未改 annotation、未跑 codegen/probe/match

## 0. 结论

- `tools/r7_check/check_class.py` 的 `ORACLE` 从 5 类扩到 **6 类**，新增：
  `SwordUI = {sizeof: 402824, segments: 39, landed: False, source: "#69 SwordUI oracle + #60 定名（表 0x56F29C）；#75 落位卡", bases: ("UIListBox",0), vtable: 0x56F29C}`。
- **未落位 → 判「待落位」，不是 PASS**：`landed=False` 时不看尺寸是否相等（`check_one` 的第二分支），rc 不受影响。
- 新增**结构身份核对**：对声明了 `bases`/`vtable` 期望值的类（目前只有 SwordUI），比对注解的 `bases` 与 `vtables`；不符即「偏差需修」并 rc=1。其他类不受影响。
- 看板 `docs/audit/2026-11-27-r7-landing-board.md` §0 已用脚本重新生成 **6 行**，数字不手改；表头「真尺寸(#65)」改为「真尺寸」（SwordUI 真值来自 #69，不是 #65 errata）。
- 当前实跑：**6 类 · PASS 1，待落位 5，偏差需修 0，rc=0**。

## 1. 实跑输出（`python3 tools/r7_check/check_class.py --all`，原样）

```
census: data/status/struct_holes_20261125.json (mtime 2026-11-27 05:15:52)
类       oracle尺寸  注解sizeof  差额      成员数     oracle段数  census洞字节  判定
------  --------  --------  ------  ------  --------  ---------  ------
EquipUI  266260    266260    +0      23      39        15960      待落位
LineupUI 162772    162772    +0      65      48        13928      待落位
MainPropUI 219984  219984    +0      36      30        -          待落位 (census无条目)
PropUI   28892     28892     +0      50      39        292        PASS
SkillUI  101940    101940    +0      53      25        99428      待落位
SwordUI  402824    402824    +0      104     39        12700      待落位 (census可能陈旧(注解晚于census))

汇总: 6 类 · PASS 1，待落位 5
RC=0
```

`SwordUI` 的「census 可能陈旧」是既有启发式：注解 mtime 晚于 census 快照（2026-11-27 05:15），不是数据错误；census 里 SwordUI 仍是旧尺寸 388,952/134 员（PAL3A 旧值，见 #60），所以洞字节 12,700 只能作参考。

## 2. 自测（要求③：真值改成 400,000 必须被拦住）

```
$ cp tools/r7_check/check_class.py tools/r7_check/_selftest_check.py
$ sed -i 's/"sizeof": 402824/"sizeof": 400000/' tools/r7_check/_selftest_check.py
$ python3 tools/r7_check/_selftest_check.py SwordUI
类       oracle尺寸  注解sizeof  差额      成员数     oracle段数  census洞字节  判定
------  --------  --------  ------  ------  --------  ---------  ------
SwordUI  400000    402824    +2824   104     39        12700      偏差需修 (尺寸差=+2824,census可能陈旧(注解晚于census))
汇总: 1 类 · 偏差需修 1
SELFTEST_RC=1
$ rm tools/r7_check/_selftest_check.py
```

## 3. 看清判定逻辑（为什么未落位不是 PASS）

`check_one()` 的分支顺序（未改动）：

1. `diff != 0` → 偏差需修；
2. `elif not landed` → **待落位**（尺寸对也不给 PASS）；
3. `elif max_holes is not None and 洞超上限` → 偏差需修；
4. else → PASS。

SwordUI 目前 `binary_size=402824`（尺寸对）、`landed=False` ⇒ 第 2 支命中，判「待落位」。落位卡 #75 验收后把 `landed` 改 True 并给 `max_holes`，同一行才会变 PASS/偏差。

## 4. 看板同步（要求②）

`docs/audit/2026-11-27-r7-landing-board.md` §0：

- 6 行：PropUI / MainPropUI / EquipUI / LineupUI / SkillUI / SwordUI；
- 列：类 / 真尺寸 / struct尺寸 / 差额 / 洞字节 / 成员数 / 判定 / struct文件 / 洞出处 / 真值出处；
- 数字全部由 `landing_board.py` 调 `check_class` 生成；真值出处列直接取 `ORACLE[cls]["source"]`，不复制数字；
- §3 增补 SwordUI「尺寸已对但因未落位判待落位」；
- §4.1 增补本卡自测；
- §5 增补「bases/vtable 期望值核对」与仍查不出的项。

## 5. 改动清单与只读自证

- `tools/r7_check/check_class.py`：+SwordUI ORACLE 条目；+结构身份核对（约 20 行）；无其他行为改动，退出码契约不变（0 无偏差 / 1 有偏差 / 2 运行错误）。
- `tools/r7_check/landing_board.py`：docstring「五类→六类」、表头「真尺寸(#65)→真尺寸」；逻辑未改。
- `docs/audit/2026-11-27-r7-landing-board.md`：§0 重生成、§3/§4.1/§5 增补、六类措辞。
- 本报告新增。
- 未改 `data/annotations/`、`pal3/src`、census、基线；未跑 `pipeline/cli.py`；临时自测脚本已删，`__pycache__` 已清。

## 6. 复现

```bash
cd /home/peng/workspace/PAL3Decomp
python3 tools/r7_check/check_class.py --all; echo rc=$?
python3 tools/r7_check/landing_board.py; echo rc=$?
python3 -m py_compile tools/r7_check/check_class.py tools/r7_check/landing_board.py
```
