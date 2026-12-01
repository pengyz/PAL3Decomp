# C11c 正名准备包复核（#168，复用 #165 报告）

- 卡：`tsk_01M8F2NVM8T8JXYY7ZJKTQ`（rev2，写面 `docs/ui-inventory/`）
- 复核对象：`docs/ui-inventory/2026-11-28-r8-c11c-rename-pack.md`（**#165 rev6**）
- **钉快照**：`docs/audit/2026-11-29-r8-c11c-rename-pack-snapshot.md`（144 行 / md5 `e9ab44b1a98235c45571e5675464f03c`，与原件 14:10:14 版一致）。#165 报告在 14:08–14:10 连续改过两版（138→143→144 行），本复核以该快照为准，避免边审边变。
- **首段二选一判定：复用（不重写）**。文件在磁盘，`wc -l`=**144**，`md5sum`=**e9ab44b1a98235c45571e5675464f03c**（rev4 为 133 行 / `5b63703a…`，rev5 为 138 行 / `bcde28fd…`）。
- 本报告只做「逐项复核 + 更正清单」，不改原报告正文，不写 annotation、不跑管线。

## §0 批次引用（#139 原句，与 #165 rev6 逐字一致）

> | 19 | SwordUI | `0x0204`、`0x5548`、`0x5551`、`0x61AA8`、`0x62585` | m_unk_0x204 …（共 5） | 保留留白 + note | B/C（留白形） | … | 需补证据（见卡） | C11c |
> | C11c | SwordUI 数据/标量留白 5 条 | 5 | `structs/SwordUI.json` | #91 严格口径 S 重取证 | 5 条给步长/循环上界/被调参数之一；否则留白+note |

- 宿主类：`SwordUI`（`binary_size` 402824、`base_size` 72、bases UIListBox、106 员 / 7 方法、vtable `0x56F29C`）。
- 条目数断言：§1 数据行 5 行；偏移集合 `{0x204,0x5548,0x5551,0x61AA8,0x62585}` 与 #139 一致（#165 生成器断言 7/8 覆盖，实跑 PASS）。

## §1 复核方法

1. 读 #165 rev6 快照全文（144 行）与生成器 `2026-11-28-r8-c11c-rename-pack-gen.py`（md5 `8214d03c98897ebfa1949c121e92e44e`）。
2. 把生成器复制到 `/tmp`，只改 `ROOT`/`OUT`（写入 `/tmp/c11c-rerun3.md`），**在仓库外重跑**，避免覆盖 #165 交付；实跑输出 `OK lines=144 rows=5 as=17 md5=946b75a92e04e697aafa26178ac00f29`，17 条断言全过。
3. 对 5 条逐条回读 `data/annotations/structs/SwordUI.json`、`data/status/struct_holes_20261125.json`，并从 `original/PAL3.exe.asm` 抽 12 条原文核对（rev6 抽样仍 12 条）。
4. 影响面独立用 `grep -rn` 在 `data/annotations/**` 核名，不沿用生成器的递归计数。

## §2 逐项复核表

| # | 原报告条目 | 复核证据 | 判定 |
|---|---|---|---|
| 1 | 0x204 int[2]，A-，6 写 3 读 | asm:245123/245124 `[esi+208h]/[esi+204h]` 清零、asm:253039/253040 置 ebp；RenderSword asm:249681/249734/249735 读 | 一致 |
| 2 | 0x5548 uchar[8]，C，0 命中 | 全库 `grep "5548h"` = 0 次（含 lea）；struct 下一员 0x5550 | 一致 |
| 3 | 0x5551 uchar[3]，A，**8 写 6 读**，止点 0x5554、gap 5B | asm:244806/244807/244808 初值；asm:249792/252486/252988/253011 读 5553 | 一致（rev5 已改；见 C4） |
| 4 | 0x61AA8 uchar[40]，C，仅 ctor call | asm:245090 `lea ecx,[esi+61AA8h]`→asm:245093 `call sub_40CC60`；该函数 asm:18251 起 `[eax]/[+4]/[+8]/…` 纯 POD，无 vtable | 一致 |
| 5 | 0x62585 uchar[3]，C，尾对齐 | 0x62585–0x62587 全库 0 命中；前一员 0x62584 `m_bHasWeapon` 活、对象尺寸 0x62588 | **依据需更正（C2）** |

### §2b 六列复核摘要（偏移/现长/现名/写点/消费点/等级）

| # | 偏移 | 现长 | 现名 | 写点 asm（首条+行号） | 消费点 asm（首条+行号） | 等级 |
|---|---|---|---|---|---|---|
| 1 | `0x000204` | 8 B | `m_unk_0x204` | ctor L245124 `mov [esi+204h], ebx`（共 6 写） | RenderSword L249735 `mov ecx, [esi+204h]`（共 3 读） | A- |
| 2 | `0x005548` | 8 B | `m_unk_0x5548` | —（本类 0） | —（本类 0） | C |
| 3 | `0x005551` | 3 B | `m_unk_0x5551` | ctor L244806 `mov [esi+5551h], bl`（共 8 写） | Update L252988 `mov al, [esi+5553h]`（共 6 读） | A |
| 4 | `0x061AA8` | 40 B | `m_unk_0x61AA8` | ctor L245090 `lea ecx, [esi+61AA8h]`（取址，不计写） | —（本类 0） | C |
| 5 | `0x062585` | 3 B | `m_unk_0x62585` | —（本类 0） | —（本类 0） | C |

### §2c 影响面逐条 grep 计数（`data/annotations/**`，与本复核 §3 C1 口径一致）

| # | 现名 | docs（文件数） | structs 文件 | functions 命中 | globals 命中 | 头文件 | 判定 |
|---|---|---|---|---|---|---|---|
| 1 | `m_unk_0x204` | 8 | 1 | 0 | 0 | 1 | 仅字段名/注释 |
| 2 | `m_unk_0x5548` | 8 | 1 | 0 | 0 | 1 | 仅字段名/注释 |
| 3 | `m_unk_0x5551` | 9 | 1 | 0 | 0 | 1 | 仅字段名/注释 |
| 4 | `m_unk_0x61AA8` | 9 | 1 | 0 | 0 | 1 | 仅字段名/注释 |
| 5 | `m_unk_0x62585` | 9 | 1 | 0 | 0 | 1 | 仅字段名/注释 |

- 计数命令：`grep -rlF <name> docs --include='*.md' | wc -l`、`grep -rlF <name> data/annotations/structs --include='*.json' | wc -l`、`grep -roF <name> data/annotations/functions | wc -l`（该目录不存在⇒0）、`grep -oF <name> data/annotations/globals.json | wc -l`、`grep -rlF <name> pal3/src --include='*.h' | wc -l`。
- `annot_any_files=2`：`structs/SwordUI.json` 自身 5 条定义 + `archive/placeholder_names_frozen_20261127.json` 历史冻结档；无其它注解引用。

## §3 需更正的条目（单列，不改原报告）

### C1（§5 影响面表）：rev6 已采纳修正（已解决）

- rev4/rev5 原文的 §5 五行为 `docs 2/2/3/3/3、structs 1、functions 0、globals 1、需复核`，把 `data/annotations/` 整目录命中文件数当成 globals 命中；正文与「functions/globals 引用全 0」的提交说明互相矛盾。
- rev6 已重写 §5：`globals` 改为 `globals.json` 的 `str.count`、`methods` 改为 `functions` 文件数、新增「头文件」列，五行均为 `globals 0 / methods 0 / 头文件 1`，结论列改为「不动签名/发射」；并新增断言 13–16 自校验。
- 我独立 grep 复核（排除本报告自身）：`structs=1`、`functions=0`（该目录不存在）、`globals.json=0`、`pal3/src/**/*.h=1`（仅 `SwordUI.h` 成员声明）；另 `annot_any_files=2` = SwordUI.json 自身 + archive 冻结档。
- 结论：**改名不动函数签名、不动 globals/vtables 发射、不动字节**；rev6 已把该结论写进表内，本项不再需要作者修改。

### C2（第 5 行依据）：0x62588 不是「激活标志字节」

- 原报告写「对象止于 0x62588（激活标志）」「紧随其后的 0x62588 是 #70 判定的激活标志字节」。
- 实际：`push 62588h ; Size` @asm:240548（全库唯一）就是**分配立即数/对象终点**；`SwordUI.binary_size=0x62588=402,824`。0x62588 是对象外，不是「紧随其后的标志」。
- 0x62585–0x62587 仍判「`m_bHasWeapon` 后的对齐 pad」结论不变；只需把「0x62588 激活标志」这一依据改为「对象尺寸 0x62588=402,824，尾部 3B 在对象内且 0 命中；0x62588 是分配终点」。
- 相关旧说法在 `docs/audit/2026-11-27-402824-identity.md:76-77` 也把 0x62588 当尺寸而非标志，本处是 #165 转述时混入。

### C3（§5 结论列）：rev6 已定谳（已解决）

- rev6 五行结论列均为「不动签名/发射（该名只出现在成员声明、宿主头文件与文档中，改名随声明自动更新）」；5 条均为已存在成员改名/保留，不新增/删除偏移，不触签名、不触 vtable、不触 globals。
- 结论：**改名零签名影响、零字节影响**；rev6 已落表，本项不再需要作者修改。

### C4（0x5551 的 span/读计数；本复核上一版沿用了旧错，已更正）

- rev4 原文把 `0x5551` 的止点写成「下一员 0x5559」，span 8、无洞，并把读写计成 16 写 10 读（把 `lea` 与跨 gap 命中算入）。
- rev5 已改为：类型 `unsigned char[3]`，止点 **0x5554**（span 3），其后 **0x5554–0x5559 的 5B 是既有 census 洞**（census 实测该洞 `["0x5554","0x5559",5]`），读写 **8 写 6 读**。
- 本复核上一版 §5 也曾用「下一员 0x5559」作对照，属同一错误；本版改为按「offset+len==止点」判定，并显式记录 5B gap，见 §5 第 3 行。

## §4 六列与扫描面复核

- 原报告 §2 六列齐全（写点/消费点带 asm 原文+行号），抽 12 条原文核对，**12/12 行号与原文一致**。
- 扫描面：SwordUI `methods` 共 **7** 条，其中 `0x004a7670 ~SwordUI`（declaration_only）与 `0x004a7690 ~SwordUI` 是同一析构的两种形态；`0x4a7690` 在 `original/PAL3.exe.asm` **没有独立 proc**（其字节被 IDA 折叠进 ios_base 析构桩，asm:245153 注释 `[000005A1 BYTES: COLLAPSED FUNCTION std::ios_base::~ios_base(void)]`）。
- 因此原报告扫描 6 个真实函数体（ctor/0x4a7670/RenderSword/Render/Update/OnMessage）**覆盖了全部可扫代码**；0x4a7690 无独立体可扫。这一条原报告没写明，属**补充说明**，不构成错误。

### §4b 同族偏移成组扫复核

| 组 | 偏移 | 原报告结论 | 本复核 |
|---|---|---|---|
| A | `0x204/0x208` + `0x20C–0x220` 六员 | 八 int 同置 0/同置 ebp/同清 0；0x208 当除数 | 一致（ctor L245123–130、Update L253039–046、OnMessage L253326–333 行号未变） |
| B | `0x5548` + `0x5550/0x5551` + `0x5559–0x555B` | 布尔/状态字节区；仅 0x5551 有读写双证 | 一致（0x5551 8 写 6 读，其余 0 命中或单写） |
| C | `0x61AA8` 40B | 夹在两个 UIRoleDialog 之间的 POD 数据块 | 一致（`sub_40CC60` 无 vtable 写入） |
| D | `0x62585` 尾 3B | `m_bHasWeapon` 后对齐 pad | 结论一致；**依据仍错**（见 C2：0x62588 是分配终点，不是激活标志） |

## §5 回读校验复核

| # | 偏移 | 类型长度 | struct 下一员 | 复核 |
|---|---|---|---|---|
| 1 | 0x204 | 8 | 0x20C `m_purgeEquipNum` | 一致 |
| 2 | 0x5548 | 8 | 0x5550 `m_IsMsg` | 一致 |
| 3 | 0x5551 | 3 | 止点 0x5554；下一员 0x5559（gap 5B=既有 census 洞） | 一致（按止点判定，见 C4） |
| 4 | 0x61AA8 | 40 | 0x61AD0 `m_Dlg` | 一致 |
| 5 | 0x62585 | 3 | 无下一员；`binary_size=0x62588` | 一致（依据见 C2） |

- census `SwordUI`：size 402824、members 106、holes 8 段/536B；5 条均**不落在任何洞内**，与原文一致。

## §6 命名铁律与三档结论复核

- 5 条均保留 `m_unk_<offset>`，无 `slot_N`/`sub_XXXXXX`/纯数字后缀/`_todo_`，**通过**。
- 三档：可立即开卡 **0**、需补证 **2**（0x204 单位/总数语义、0x5551 三字节开关语义）、建议保留占位 **3**（0x5548、0x61AA8、0x62585）——与原文一致。
- 原报告给出的两张补证卡草案（S1/S2，写面 `docs/ui-inventory/`）仍然可执行；本复核不新增卡。

## §7 生成器可复现性说明

- 原报告「两遍一致」在**同一时点**内成立（我重跑两次 `/tmp` 输出 md5 相同：`946b75a92e04e697aafa26178ac00f29`）。
- 与已提交快照 md5 不同（`e9ab44b1…` vs `946b75a9…`），差异仅一处：
  1. §5 的 docs 计数（期间新增了本复核报告、快照等文档，五行从 6/6/7/7/7 变为 8/8/9/9/9）；`structs/methods/globals/头文件` 与全部结论不变。
- 正文的 5 条六列、回读、三档、卡草案**逐字未变**。这是「文档计数随时间漂移」的固有属性，不是原报告写错；但复核时不能拿旧 md5 当内容指纹，应以正文条目为准。

## §7b 复核数字校验脚本（两遍一致）

- 脚本：`docs/ui-inventory/2026-11-28-r8-c11c-rename-pack-review-check.py`（只读，37 条断言）。
- 覆盖：pack 行数/md5 与快照、生成器重跑（lines=144/rows=5/as=17）、5 条边界与 gap、census 洞、逐条影响面计数、复核报告自身关键数字。
- 实跑：`python3 …-review-check.py` 两次均 `EXIT=0`、`OK all checks passed`；输出 md5 两次相同 `1ca4fcbf07dd3e7245f82f332e77c3b2`（37 条 PASS）。
- 断言失败会非零退出（脚本内 `fail` 列表 + `return 1`），不静默通过。

## §8 结论

- **复用 #165 rev6 报告有效**，无需重做；144 行 / md5 `e9ab44b1a98235c45571e5675464f03c`（快照同 md5）。
- **仍需作者更正 1 条**：C2 `0x62588` 的「激活标志字节」依据（rev6 两处仍保留，见 §3、§6 组 D）。
- **已解决 3 条**：C1（rev6 重写 §5 影响面）、C3（rev6 已定谳「不动签名/发射」）、C4（rev6 已改 span 3 / 8 写 6 读）。
- **补充 1 条**：扫描面 6/7 的说明（0x4a7690 无独立 proc）。
- 本批可开卡数仍为 **0**；两条补证卡（0x204、0x5551）按原草案开，另 3 条保留占位。

## §9 复核命令

```
wc -l docs/ui-inventory/2026-11-28-r8-c11c-rename-pack.md
md5sum  docs/ui-inventory/2026-11-28-r8-c11c-rename-pack.md
# 临时副本重跑（不覆盖原报告）
sed -e "s#ROOT = .*#ROOT = '/home/peng/workspace/PAL3Decomp'#" \
    -e "s#OUT = .*#OUT = '/tmp/c11c-rerun3.md'#" \
    docs/ui-inventory/2026-11-28-r8-c11c-rename-pack-gen.py > /tmp/c11c_gen3.py
python3 /tmp/c11c_gen3.py
diff -u docs/ui-inventory/2026-11-28-r8-c11c-rename-pack.md /tmp/c11c-rerun3.md
grep -rn "m_unk_0x204\|m_unk_0x5548\|m_unk_0x5551\|m_unk_0x61AA8\|m_unk_0x62585" data/annotations --include='*.json'
```

## §10 只读自证

- 本卡在 `docs/ui-inventory/` 只新增 `2026-11-28-r8-c11c-rename-pack-review.md` 与校验脚本 `2026-11-28-r8-c11c-rename-pack-review-check.py`；未改 #165 原报告、未改 `data/annotations/`、未跑 apply/export/codegen/probe/match。
- 钉快照 `docs/audit/2026-11-29-r8-c11c-rename-pack-snapshot.md` 是 #165 rev6 原件的只读副本（md5 相同），用于防止复核期间原件继续变动。
- 辅助草案 `docs/audit/2026-11-29-r8-c11c-open-card-draft.md` 属 #168 预置件（写面外），本版仅把 `0x5551` 的 span/读写数与 rev5 对齐，不改结论。
- `git status --porcelain pal3/src asm/pal3` = 0 行；`SwordUI.json` sha256 未变。
