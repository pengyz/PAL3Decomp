# C11c 正名准备包复核（#168，复用 #165 报告）

> **正本写面：`docs/audit/`。** 原路径 `docs/ui-inventory/2026-11-28-r8-c11c-rename-pack-review.md` 因 #165 的 in-progress 写面占用而保留为只读副本；后续以本文件为准。结论、证据、行号与本副本逐字一致（复制时 md5 相同）。

- 卡：`tsk_01M8F2NVM8T8JXYY7ZJKTQ`（原写面 `docs/ui-inventory/`，被 #165 锁；本副本落 `docs/audit/`，由 #178 提交）
- 复核对象：`docs/ui-inventory/2026-11-28-r8-c11c-rename-pack.md`
- **首段二选一判定：复用（不重写）**。文件在磁盘，`wc -l`=**133**，`md5sum`=**5b63703ae7dd465f36625fb1ba441c3d**，与 #165 提交说明一致。
- 本报告只做「逐项复核 + 更正清单」，不改原报告正文，不写 annotation、不跑管线。

## §1 复核方法

1. 读 #165 原报告全文（133 行）与生成器 `2026-11-28-r8-c11c-rename-pack-gen.py`。
2. 把生成器复制到 `/tmp`，只改 `ROOT`/`OUT`（写入 `/tmp/c11c-review-rerun.md`），**在仓库外重跑**，避免覆盖 #165 交付；实跑输出 `OK lines=133 rows=5 as=12`，12 条断言全过。
3. 对 5 条逐条回读 `data/annotations/structs/SwordUI.json`、`data/status/struct_holes_20261125.json`，并从 `original/PAL3.exe.asm` 抽 12 条原文核对。
4. 影响面独立用 `grep -rn` 在 `data/annotations/**` 核名，不沿用生成器的递归计数。

## §2 逐项复核表

| # | 原报告条目 | 复核证据 | 判定 |
|---|---|---|---|
| 1 | 0x204 int[2]，A-，6 写 3 读 | asm:245123/245124 `[esi+208h]/[esi+204h]` 清零、asm:253039/253040 置 ebp；RenderSword asm:249681/249734/249735 读 | 一致 |
| 2 | 0x5548 uchar[8]，C，0 命中 | 全库 `grep "5548h"` = 0 次（含 lea）；struct 下一员 0x5550 | 一致 |
| 3 | 0x5551 uchar[3]，A，16 写 10 读 | asm:244806/244807/244808 初值；asm:249792/252486/252988/253011 读 5553 | 一致 |
| 4 | 0x61AA8 uchar[40]，C，仅 ctor call | asm:245090 `lea ecx,[esi+61AA8h]`→asm:245093 `call sub_40CC60`；该函数 asm:18251 起 `[eax]/[+4]/[+8]/…` 纯 POD，无 vtable | 一致 |
| 5 | 0x62585 uchar[3]，C，尾对齐 | 0x62585–0x62587 全库 0 命中；前一员 0x62584 `m_bHasWeapon` 活、对象尺寸 0x62588 | **依据需更正（C2）** |

## §3 需更正的条目（单列，不改原报告）

### C1（§5 影响面表）：`globals` 列不是 globals 引用，且数值已漂移

- 原报告 §5 五行为 `docs 2/2/3/3/3、structs 1、functions 0、globals 1、需复核`；#165 提交说明写「functions/globals 引用全 0」——**正文与提交说明互相矛盾**。
- 生成器实现（`cnt()`，gen.py:97-110）的 `globals` 是对 `data/annotations/` **递归**匹配文件名，包含 `structs/` 与 `archive/`，并不是 `globals.json` 的引用；`structs` 又单独计一次，等于重复。
- 我独立 grep：`data/annotations/**/*.json` 中这 5 个名字只出现在 **SwordUI.json 自身**（5 条定义）与 **archive/placeholder_names_frozen_20261127.json**（5 条历史冻结），`functions/`、`globals.json` 均 **0**。
- 结论：**改名不动函数签名、不动 globals/vtables 发射**；会变的只有 `SwordUI` 头文件里的字段名与注释（源码层），对字节无影响。§5 的「是否动签名/发射」应写「否（仅字段名/注释）」而不是「需复核」。

### C2（第 5 行依据）：0x62588 不是「激活标志字节」

- 原报告写「对象止于 0x62588（激活标志）」「紧随其后的 0x62588 是 #70 判定的激活标志字节」。
- 实际：`push 62588h ; Size` @asm:240548（全库唯一）就是**分配立即数/对象终点**；`SwordUI.binary_size=0x62588=402,824`。0x62588 是对象外，不是「紧随其后的标志」。
- 0x62585–0x62587 仍判「`m_bHasWeapon` 后的对齐 pad」结论不变；只需把「0x62588 激活标志」这一依据改为「对象尺寸 0x62588=402,824，尾部 3B 在对象内且 0 命中；0x62588 是分配终点」。
- 相关旧说法在 `docs/audit/2026-11-27-402824-identity.md:76-77` 也把 0x62588 当尺寸而非标志，本处是 #165 转述时混入。

### C3（§5 结论列）：五行「需复核」应定谳

- 5 条均为已存在成员改名/保留，不新增/删除偏移，不触签名、不触 vtable、不触 globals；唯一影响是 `SwordUI.h` 字段名与引用该字段的源文件（`pal3/src/Misc/SwordUI.cpp` 内 0 处，见 C1）。
- 结论：**改名零签名影响、零字节影响**；若后续真改名，只需同步 docs 与 structs 自身。

## §4 六列与扫描面复核

- 原报告 §2 六列齐全（写点/消费点带 asm 原文+行号），抽 12 条原文核对，**12/12 行号与原文一致**。
- 扫描面：SwordUI `methods` 共 **7** 条，其中 `0x004a7670 ~SwordUI`（declaration_only）与 `0x004a7690 ~SwordUI` 是同一析构的两种形态；`0x4a7690` 在 `original/PAL3.exe.asm` **没有独立 proc**（其字节被 IDA 折叠进 ios_base 析构桩，asm:245153 注释 `[000005A1 BYTES: COLLAPSED FUNCTION std::ios_base::~ios_base(void)]`）。
- 因此原报告扫描 6 个真实函数体（ctor/0x4a7670/RenderSword/Render/Update/OnMessage）**覆盖了全部可扫代码**；0x4a7690 无独立体可扫。这一条原报告没写明，属**补充说明**，不构成错误。

## §5 回读校验复核

| # | 偏移 | 类型长度 | struct 下一员 | 复核 |
|---|---|---|---|---|
| 1 | 0x204 | 8 | 0x20C `m_purgeEquipNum` | 一致 |
| 2 | 0x5548 | 8 | 0x5550 `m_IsMsg` | 一致 |
| 3 | 0x5551 | 3 | 0x5559 `m_IsCreateable` | 一致 |
| 4 | 0x61AA8 | 40 | 0x61AD0 `m_Dlg` | 一致 |
| 5 | 0x62585 | 3 | 无下一员；`binary_size=0x62588` | 一致（依据见 C2） |

- census `SwordUI`：size 402824、members 106、holes 8 段/536B；5 条均**不落在任何洞内**，与原文一致。

## §6 命名铁律与三档结论复核

- 5 条均保留 `m_unk_<offset>`，无 `slot_N`/`sub_XXXXXX`/纯数字后缀/`_todo_`，**通过**。
- 三档：可立即开卡 **0**、需补证 **2**（0x204 单位/总数语义、0x5551 三字节开关语义）、建议保留占位 **3**（0x5548、0x61AA8、0x62585）——与原文一致。
- 原报告给出的两张补证卡草案（S1/S2，写面 `docs/ui-inventory/`）仍然可执行；本复核不新增卡。

## §7 生成器可复现性说明

- 原报告「两遍一致」在**同一时点**内成立（我重跑两次 `/tmp` 输出 md5 相同：`2c21794594f88ca74aafceee44a5fe7e`）。
- 与已提交报告 md5 不同（`5b63703a…` vs `2c217945…`），差异仅两处：
  1. §5 的 docs/globals 计数（期间新增了本复核报告等文档，递归计数变化）；
  2. 末尾 census mtime 从 `2026-11-27 23:24:01` 变为 `2026-11-28 01:49:28`。
- 正文的 5 条六列、回读、三档、卡草案**逐字未变**。这是「文档计数随时间漂移」的固有属性，不是原报告写错；但复核时不能拿旧 md5 当内容指纹，应以正文条目为准。

## §8 结论

- **复用 #165 报告有效**，无需重做；133 行/md5 与提交一致。
- **需更正 3 条**：C1 §5 影响面语义与结论、C2 0x62588 依据、C3 「需复核」定谳。
- **补充 1 条**：扫描面 6/7 的说明（0x4a7690 无独立 proc）。
- 本批可开卡数仍为 **0**；两条补证卡（0x204、0x5551）按原草案开，另 3 条保留占位。

## §9 复核命令

```
wc -l docs/ui-inventory/2026-11-28-r8-c11c-rename-pack.md
md5sum  docs/ui-inventory/2026-11-28-r8-c11c-rename-pack.md
# 临时副本重跑（不覆盖原报告）
sed -e "s#ROOT = .*#ROOT = '/home/peng/workspace/PAL3Decomp'#" \
    -e "s#OUT = .*#OUT = '/tmp/c11c-review-rerun.md'#" \
    docs/ui-inventory/2026-11-28-r8-c11c-rename-pack-gen.py > /tmp/c11c_gen.py
python3 /tmp/c11c_gen.py
diff -u docs/ui-inventory/2026-11-28-r8-c11c-rename-pack.md /tmp/c11c-review-rerun.md
grep -rn "m_unk_0x204\|m_unk_0x5548\|m_unk_0x5551\|m_unk_0x61AA8\|m_unk_0x62585" data/annotations --include='*.json'
```

## §10 只读自证

- 本卡只写复核报告（正本 `docs/audit/2026-11-28-r8-c11c-rename-pack-review.md`，原路径只读副本）；未改 #165 原报告、未改 `data/annotations/`、未跑 apply/export/codegen/probe/match。
- `git status --porcelain pal3/src asm/pal3` = 0 行；`SwordUI.json` sha256 未变。
