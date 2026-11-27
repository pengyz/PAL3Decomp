# R7 落位回归看板（#68）

> 任务：tsk_01M8CTZ19B7ZKPDHAR349F。只读：不改注解、不跑 codegen/probe/match。
> 脚本：`tools/r7_check/landing_board.py`（单文件、零依赖、只读）。
> 真值源：`tools/r7_check/check_class.py` 的 `ORACLE`（#65 已与 `docs/audit/2026-11-27-r7-oracle-errata.md` 真值表逐项对齐；#80 起 SwordUI 采用 #69 oracle 真值 402,824）。
> #80 同步：核对器已扩到 6 类；本表由 `landing_board.py` 重新生成，数字不手改。

## §0 一屏看板（脚本原样输出，未手改）

`python3 tools/r7_check/landing_board.py`：

```
census: data/status/struct_holes_20261125.json (mtime 2026-11-27 05:15:52)
类           真尺寸     struct尺寸  差额  洞字节    成员数  判定                            struct文件                                  洞出处                         真值出处                                           
----------  ------  --------  --  -----  ---  ----------------------------  ----------------------------------------  --------------------------  -----------------------------------------------
PropUI      28892   28892     +0  292    50   PASS                          data/annotations/structs/PropUI.json      struct_holes_20261125.json  #36 oracle + #48 清单；#52 落位（洞≤1,500B）           
MainPropUI  219984  219984    +0  无条目    36   待落位 (census无条目)               data/annotations/structs/MainPropUI.json  struct_holes_20261125.json  #39 oracle + #51 清单                            
EquipUI     266260  266260    +0  15960  23   待落位                           data/annotations/structs/EquipUI.json     struct_holes_20261125.json  #41 oracle + #51 清单                            
LineupUI    162772  162772    +0  13928  65   待落位                           data/annotations/structs/LineupUI.json    struct_holes_20261125.json  #42 oracle + #51 清单（48 对象+尾块）                  
SkillUI     101940  101940    +0  99428  53   待落位                           data/annotations/structs/SkillUI.json     struct_holes_20261125.json  #56 分区底稿                                       
SwordUI     402824  402824    +0  12700  104  待落位 (census可能陈旧(注解晚于census))  data/annotations/structs/SwordUI.json     struct_holes_20261125.json  #69 SwordUI oracle + #60 定名（表 0x56F29C）；#75 落位卡

汇总: 6 类 · PASS 1，待落位 5，偏差需修 0
```

读法：**真尺寸**是 #65 定义的真值；**struct尺寸**是当前工作树 `binary_size`；**差额**=struct−真值；**洞字节**来自最新 census（该类无条目时显示「无条目」，不显示 0）；**判定**由 `check_class.py` 的同一套规则给出（PASS / 待落位 / 偏差需修）。

## §1 用法与退出码

```bash
python3 tools/r7_check/landing_board.py              # 人读表
python3 tools/r7_check/landing_board.py --json       # 机器读（含每行出处字段）
python3 tools/r7_check/landing_board.py --structs-dir /tmp/copy  # 自测/演练
```

退出码契约：

| rc | 含义 |
|----|------|
| 0 | 没有任何「偏差需修」。未落位类显示「待落位」，census 无条目显示「无条目」——**都不会被算成 PASS** |
| 1 | 至少一类「偏差需修」（尺寸与真值不符；或该类已落位但洞字节缺失/超过上限） |
| 2 | 运行错误（struct 目录不存在等） |

注意 rc=0 **不等于六类都已落位**：当前 rc=0 是因为 5 类处于「待落位」，不是它们已经对齐验收。

## §2 每列与出处

| 列 | 来源 | 是否脚本读取 |
|----|------|--------------|
| 真尺寸(#65) | `check_class.ORACLE[cls]["sizeof"]`（#65 errata 表） | 是 |
| struct尺寸 | `data/annotations/structs/<Cls>.json` 的 `binary_size` | 是 |
| 差额 | 上两列相减 | 是 |
| 洞字节 | 最新 `data/status/struct_holes*.json` 的 `hole_bytes`（无则「无条目」） | 是 |
| 成员数 | struct 的 `len(known_members)` | 是 |
| 判定 | `check_class.check_one()` 的三档规则 | 是 |
| struct文件 / 洞出处 | 实际读取路径（相对仓库根） | 是 |
| 真值出处 | `ORACLE[cls]["source"]`（卡号） | 是 |

脚本本身不含任何一个类的尺寸/洞数/成员数常量：**唯一真值常量仍在 `check_class.ORACLE`**（#65 errata + #69 SwordUI oracle），避免两处真值分叉。

## §3 未落位类的表现（要求⑤）

- MainPropUI 当前 census 无条目：表里「洞字节=无条目」，判定「待落位 (census无条目)」，**不是 0、不是 PASS**。
- EquipUI / LineupUI / SkillUI / SwordUI：尺寸已对（差额 +0），但因为落位卡未验收（`ORACLE.landed=False`），判定仍是「待落位」，避免「尺寸正好」被误读成完成。
- 若某类的 struct 文件缺失（例如 `--structs-dir` 指到空目录），该行会显式记「偏差需修 (缺少 struct 文件: …)」并让 rc=1，不会静默跳过。

## §4 自测：把尺寸改错，看板必须标出来并 rc=1

做法：复制六类的 struct 到临时目录，把 `PropUI.binary_size` 从 28892 改成 28900，然后指向临时目录跑（下面为关键行摘录，`...` 表示省略列）：

```
patched PropUI binary_size 28892 -> 28900
类           真尺寸(#65)  struct尺寸  差额  洞字节    成员数  判定                                     ...
PropUI      28892     28900     +8  292    50   偏差需修 (尺寸差=+8; census可能陈旧(注解晚于census))
...
汇总: 6 类 · PASS 0，待落位 5，偏差需修 1
偏差需修: PropUI (rc=1)
```

命令：

```bash
rm -rf /tmp/r7board_selftest && mkdir -p /tmp/r7board_selftest
cp data/annotations/structs/{PropUI,MainPropUI,EquipUI,LineupUI,SkillUI,SwordUI}.json /tmp/r7board_selftest/
python3 - <<'PY'
import json
p='/tmp/r7board_selftest/PropUI.json'
d=json.load(open(p,encoding='utf-8')); d['binary_size']=28900
open(p,'w',encoding='utf-8').write(json.dumps(d,ensure_ascii=False,indent=2))
PY
python3 tools/r7_check/landing_board.py --structs-dir /tmp/r7board_selftest; echo "rc=$?"   # 期望 rc=1 且 PropUI 偏差需修
rm -rf /tmp/r7board_selftest
```

### §4.1 #80 自测：把 SwordUI 真值改成 400,000（核对器必须拦住）

做法：复制 `check_class.py` 为临时副本，只改 `ORACLE["SwordUI"]["sizeof"]` 为 400000，跑单类：

```
$ cp tools/r7_check/check_class.py tools/r7_check/_selftest_check.py
$ sed -i 's/"sizeof": 402824/"sizeof": 400000/' tools/r7_check/_selftest_check.py
$ python3 tools/r7_check/_selftest_check.py SwordUI
类       oracle尺寸  注解sizeof  差额      成员数     oracle段数  census洞字节  判定
------  --------  --------  ------  ------  --------  ---------  ------
SwordUI  400000    402824    +2824   104     39        12700      偏差需修 (尺寸差=+2824,census可能陈旧(注解晚于census))
汇总: 1 类 · 偏差需修 1
SELFTEST_RC=1
```

结论：真值与注解不符时 rc=1，且「差额 +2824」直接指到偏差；临时副本跑完即删。

附注：自测中其他类会出现「census可能陈旧(注解晚于census)」——因为副本的 mtime 晚于 census，这是 #64 已声明的启发式，不是数据错误。

## §5 这张表能查 / 查不出

**能查**：真尺寸与当前 size 是否一致；已落位类的洞是否仍超上限；成员数（只展示，不判对错）；census 是否缺该类；struct 文件是否缺失；偏差标红与退出码。

**查不出**：字段语义/类型是否正确（如 `unsigned char[]` 是否该拆成对象）、成员是否撞名、oracle 段数本身是否可信、洞字节的「性质」是缺成员还是对齐间隙。

**#80 新增**：对声明了 `bases`/`vtable` 期望值的类（当前只有 SwordUI：`bases=UIListBox@0`、`vtable=0x56F29C`）会核注解的 bases 与 vtables；不符即「偏差需修」并 rc=1。其他未声明期望值的类不做这项核对。这些仍要 oracle/实施卡/核对报告来定。

## §6 复现命令

```bash
cd /home/peng/workspace/PAL3Decomp
python3 tools/r7_check/landing_board.py                 # 看板
python3 tools/r7_check/landing_board.py --json          # JSON（含出处字段）
python3 -m py_compile tools/r7_check/landing_board.py   # 语法
grep -n "census\|verdict" tools/r7_check/landing_board.py | head   # 见判定口径
```

## §7 只读自证

- 本卡写入：`tools/r7_check/landing_board.py`（新增）+ 本报告。
- 未改 `data/annotations/`、`pal3/src`、census、基线；未运行 `pipeline/cli.py`（只跑 `landing_board.py` 与 `py_compile`）。
- 临时自测目录 `/tmp/r7board_selftest` 已删除；`__pycache__` 已清理。
- `git status --short tools/r7_check/ docs/audit/2026-11-27-r7-landing-board.md` 预期：`?? tools/r7_check/`（#64 起就未提交）与 `?? 本报告`。
