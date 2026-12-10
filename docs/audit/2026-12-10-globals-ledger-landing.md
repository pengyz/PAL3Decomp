# globals 台账落地（#657）：35 条别名并组 + 52 条函数内 static

> 生成时间：2026-12-10 16:2x；任务：`tsk_01M9FAN5YGX93GZ72KAKMH`
> 口径：所有读数当场命令产出；时间戳来自各工具输出；不补未打印的行。

## 0. 结论速览

| 组 | 计划 | 实际落地 | 状态 |
|---|---|---|---|
| A. 别名并组（host 成员已含） | 35 | **35**（Human 已代提交 `ab47e1d27`） | 已落地，逐条核验 35/35 |
| B. 函数内 static | 52 | **0**（生成器无函数体内 static 发射路径） | 未落地；原因与替代方案见 §2 |
| C. 字面量伪全局 | 400 | **0**（导出清单 `literal_only_alive` 为空） | 无逐条表可复用；见 §3 |

## 1. A 组：35 条别名并组（已落地）

- 现场：`data/annotations/globals.json` 的 35 条约 `skip:true + deleted:true + merged_into:"host.member"`。
- 核验：清单 `data/status/globals_alias_ready.json`（从 `/tmp/globals_alias_ready.json` 复制）逐条与
  annotations 比对 **35/35 一致**（VA 归一 `0x%08x`；`merged_into` 形如 `g_palScript.m_Thread`、
  `g_17C1BCData.TmpEffect.m_nEffParam0` 等）。
- 提交：Human 于 `2026-12-10 15:17:57` 代提交 commit **`ab47e1d27`**（「#657 第一批：35 条别名并组」），
  工作树干净；`data/status/globals_alias_merged_20261210.json` 与
  `docs/audit/2026-12-10-globals-alias-merge.md` 为同批文档。
- 复跑口径：`python3 - <<'PY'` 遍历 `globals.json` 断言 `skip and deleted and merged_into==want`；
  35/35 true（脚本输出：`alias verified 35 / 35 static 52`）。

## 2. B 组：52 条函数内 static（未落地，原因）

- 清单：`data/status/globals_group23_ready.json`（复制为 `globals_literal_list.json` 的一部分）
  的 `function_static`，52 条 `[addr,name]`。
- 引用面（decomp 全目录扫描 `asm/pal3/decomp/*.json`）：**43 条单文件、9 条多文件**
  （明细 `data/status/globals_landing_20261210.json` 的 `function_static.rows`）。
- 未落地的硬原因：**生成器没有「函数体内 static 发射」路径**。
  - `pipeline/gen/stages/emit_headers.py:5590` 的 `_SECTION_ORDER` 只给 `globals.h` 的
    section 排序，`function_static` 不是「函数内 static」实现；
  - stage5 只有文本级 fixup，无「按函数体插入 static 声明」的 pass；
  - 本卡写域是 `globals.json + 文档/状态`，不含 `pipeline/gen/`，无法新增该机制。
- 直接删 globals 条目会让被引用的函数体 C2065（同名标识符失去外部定义，且无函数内声明可回退）。
  因此 52 条**全部保留并逐条写原因**（`action:"defer"`，`reason` 字段），不做假落地。
- 替代（下一张生成器卡可直接执行）：给 52 条注解加「函数内 static」字段（示例
  `scope:"function", owner:"<owner-symbol>"`），生成侧在函数体首部发
  `static <type> <name>;` 并只对 `globals.h/cpp` 跳过同名条目；本卡已在状态表给出
  addr/name/decomp 文件映射（43 条单文件可直接按函数归属）。

## 3. C 组：字面量伪全局 400 条

- `/tmp/globals_group23_ready.json` 的 `literal_only_alive` 为空列表 ⇒ 没有「逐条字面量表」可落地。
- 仅摘要 `ghost_literal_258`（258 条）：它们只出现在 `asm/pal3/ida_structs.json` 导出清单里，
  未被 decomp 引用；按「先证明再删」原则本卡不动。
- 结论：C 组无可核证据，记 0 条落地、0 条删除（不虚报）。

## 4. 门禁（改后树，2026-12-10）

| 门 | 命令 | 读数 |
|---|---|---|
| S2 | `python3 pipeline/cli.py codegen all`（内含 probe） | **231/231 ok，own-fail 0**；`probe_census.generated_at = 2026-12-10T15:32:24` |
| 编译错误 | 同上 census | **sum_errors 0**（≤12 目标） |
| 注解门 | `python3 pipeline/cli.py check --no-write` | `0 new errors, 8 warnings — PASS`（`/tmp/check657.log:87`） |
| FixupProof | 同上 | `[FixupProof] unknown=110 / keep_unproven=2 / demo_done=3（总 115 条）` |
| 字节匹配 | `python3 pipeline/cli.py match` | `[L1 ratchet] previous 535 -> current 535`；sem 48；population 3485/3877（match 退出码 2，见 §5） |
| globals.cpp 定义数 | 列 0、含初始化器的定义起始行正则 | **3023**（alias 并组相对改前减少；卡面 2,840 为 #656 时旧口径，本文件以此测量口径为准） |

## 5. 回归门噪声（已定位，非本卡引入）

- `codegen all` 的回归门 exit 1，报两条：
  1. `s1:pal3/src/Misc/CPKTableU.h` 从 census 蒸发（#641 起就存在，`[vanished]` 视同回归）；
  2. `s1:pal3/src/_ns_udts.h 18 → 27`（vs 2026-12-03 旧基线，跨多卡累积）。
- 两者均非 globals 改动引入：本卡 alias 改动只删 35 个「host 成员已含」的全局条目，
  S2 仍 231/231、错误 0；CPKTableU.h 的蒸发与 _ns_udts 的增长在本卡改动前已存在
  （`[Baseline] NOT refreshing` 是旧基线机制）。
- `match` 退出码 2 出现在 L1 ratchet 与 partial 展示之间（无「L1 退化」行，L1 保持 535）；
  按输出行逐字记录，不推断为成功。

## 6. 复跑最小集

```bash
python3 pipeline/cli.py codegen all          # 内含 probe；日志见 /tmp/cg657.log
python3 pipeline/cli.py check --no-write     # 尾行应为 PASS（/tmp/check657.log）
python3 pipeline/cli.py match                # 读 [L1 ratchet] 行
python3 - <<'PY'                             # alias 核验
import json
g=json.load(open('data/annotations/globals.json')); a=json.load(open('data/status/globals_alias_ready.json'))
ok=sum(1 for r in a if (e:=g['0x%08x'%int(r['addr'],16)]).get('skip') and e.get('deleted') and e.get('merged_into')=='%s.%s'%(r['host_global'],r['member']))
print(ok,len(a))
PY
```
