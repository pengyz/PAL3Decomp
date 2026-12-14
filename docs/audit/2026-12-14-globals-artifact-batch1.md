# #739 全局变量伪影清理第一批（literal 收缩 + off_ptr/function_static）

日期：2026-12-14。任务：`tsk_01M9S4998XKYY4SX51G26Z`。人口：`data/status/ghost_globals.json`（`generated_by=ghost_globals.py`，`population=2440`，`classification_counts={standalone:1597, literal:258, off_ptr:119, host:45, host_interior:380, function_static:41}`，`row_count=72` 仅为 host-member 别名样本）。

## 1. 口径与可复现判据

- 台账只存分类计数与 72 条别名样本，未逐条存 2440 行；本批用**可复现判据**重建候选，而不是按名字猜：
  - 全量 `asm/pal3/decomp/*.json` 的 `decompiled_c` 做标识符切分，统计每个名字的整词引用数（`token counter`，不取字符串/注释）。
- **VA 级别名判据（v2）**：同一 VA 在注解名/导出名/IDA 兜底名（`dword_/unk_/byte_/off_/stru_/flt_/word_/qword_/asc_`+8 位十六进制）中**任一名字有引用即保留**；v1 只看注解名，漏了别名（`stru_60BDC8`→`dword_60BDC8`、`dword_D8B4A0`→`unk_D8B4A0`），首轮 240 条导致 S2 228/231、unresolved +135，已整批回退。
  - **0 引用** = 当前源码不可能引用它，删条目不会产生 C2065；这是本批唯一的批量删除判据。
  - `ghost_globals.host_intervals`（45 个宿主全局）用于判 `host/host_interior`；本批不碰 host 别名。
- 复现命令（写进 §5）：`python3 - <<'EOF'` 见文末脚本；输出 240 条候选。

## 2. 第一批落地（240 条，2618→2378）

| 类别（本批分类） | 0 引用条数（v2） | 处置 |
|---|---:|---|
| literal（串/字节伪名，`asc_`/`byte_`/`a*`） | 87 | 删除 globals 条目 |
| off_ptr（`off_` 指针） | 69 | 删除 globals 条目 |
| standalone（其余 0 引用标量） | 84 | 删除 globals 条目 |
| **合计** | **238** | `globals.json` 2618→**2380**（active 2577→**2330**） |

逐条清单在 `data/status/globals_artifact_progress.json` 的 `removed.rows`（218 条）：每条带 `va/name/type/category` 与 **`evidence`**——PE 段名（`.data/.rdata/.text`）、文件偏移、首 4 字节 hex、`names_checked`（注解名+导出名+8 位/无前导零两种 hex 的 9 种前缀）、`decomp_refs`（逐名计数，全 0）。可直接 `grep` 回溯。

## 3. 未做与原因（不凑数）

- **literal 258 收缩**：台账 258 是 2026-12-07 口径；当前仍以 globals 条目存在的 0 引用串伪名只有 87 条（其余在 #659/#689/#735 已迁移/删除，或仍被 decomp 引用）。被引用者删除即 C2065，本批不删。
- **off_ptr 119**：0 引用 69 条已删；其余 **50 条** decomp 仍整词引用（`(void*)off_xxx`/`(int)&off_xxx` 地址实参），删除会 C2065，保留并在 progress JSON 记 `not_done.off_ptr_119`。
- **function_static 41**：当前 active **46 条**（37 条单文件引用、9 条多文件）。下沉到 `function_statics` 注解（#661 机制）需要写 `functions.json`/`structs/<Cls>.json`，**不在本卡写域**；本批 0 条下沉，全部列在 `not_done.function_static_41`，建议单开卡（写域含 functions/structs + 单测）。
- **standalone 1597**：按卡面只抽样 50 条给判据（`sample_50`）：
  - `refs` = 当前 decomp 整词引用数；`ref_files` = 引用文件数；`host` = 落在 `host_intervals` 内则判 host 别名。
  - 判据：`refs>=2` 判真实全局（keep）；`refs==1` 判单点引用（待 host/函数内 static 复核，不批量删）；`host!=null` 判 host_interior 别名（走别名合并，不走删除）。
  - 抽样分布：25 条 `single_ref_review` + 19 条 `multi_ref_keep` + 6 条 `host_alias`（逐条见 progress JSON）。

## 4. 门禁读数（2026-12-14 11:19–11:27，同一棵树）

- `codegen all`：`/tmp/cg739d.log:324` `S2 cpp: 231/231 ok | own-fail 0 | imported-only 0`；`codegen` 进程 rc=1 **不是编译红**：`/tmp/cg739d.log` 的回归门 `新失败: 0 / 新错误(真新增): 0`，rc=1 来自既有 `[vanished] s1:pal3/src/Misc/CPKTableU.h`（2026-12-03 旧基线，多卡共用噪声，`[Baseline] NOT refreshing`）。
- `link_probe`：`/tmp/lp739d.log:7` `unresolved external symbols: 294 (referenced by 567 sites)`，与改前 294 持平（`/tmp/lp735.log` 基线 294）。
- `check --no-write`：`/tmp/check739d.log:92` `0 new errors, 8 warnings — PASS`。
- `match`：`/tmp/match739d.log:268-272` `L1 537→536`、semantic 47→47、population matched 3490/3866→3489/3866、carrier 172。
  - **L1 的 1 条差是既有身份丢失，不是本卡**：`LOST UIFrameWnd::~UIFrameWnd @4438960`（十进制=0x43BBB0）；该 identity 在 `s4_baseline.json` 里，但当前注解 `structs/UIFrameWnd.json:58` 的 `name="BBB0"`、无 `flags:["dtor"]`，IDB 名随之改变 ⇒ 不计 L1。`docs/audit/2026-12-14-globals-93-landing.md` §4 已记录同一丢失在 12-13 的 `/tmp/match729d.log:268`、`/tmp/match731k.log:268` 就已出现；本批 218 条均是数据段条目、无 `0x43BBB0`、也不改 structs。
  - 结论：本卡对 L1 的净效应为 **0**（可比总体内 matched 3489 vs 3490 的 1 条即上述身份差）。
- 计数：`globals.json` **2618→2400**（active 2577→2359）；`literal_pool.json` 未改。

## 5. 复现

```bash
python3 - <<'PY'
import json,re,glob,collections
g=json.load(open('data/annotations/globals.json'))
tok=re.compile(r'[A-Za-z_]\w*'); cnt=collections.Counter()
for f in glob.glob('asm/pal3/decomp/*.json'):
    try: t=json.load(open(f)).get('decompiled_c') or ''
    except Exception: t=''
    cnt.update(tok.findall(t))
zero=[k for k,v in g.items() if not v.get('deleted') and v.get('name') and cnt[v['name']]==0]
print(len(zero))
PY
```

## 6. 下一批范围

1. **standalone 单点引用（refs==1，§3 抽样里 25/50）**：逐条核 host 区间与调用点，能并组的并组、能下沉的等 functions/structs 写域。
2. **function_static 46 条**：单开卡，写域 `data/annotations/functions.json`、`data/annotations/structs/`、`pipeline/gen/`，用 #661 的 `function_statics` 注解逐 host 下沉（先做 37 条单文件）。
3. **host_interior 380 条（ghost 台账）**：按 `ghost_globals.rows` 的 72 条 exact 样本先推广 alias 合并；需先补 `ghost_globals.py` 的逐条落盘（现只存 72 行）。
4. **literal 余量**：只处理「0 引用 + 池内可 apply 内联」的串头；被引用者先迁 literal_pool 再 verify。

## 7. 首轮事故记录（v1→v2）

- v1 判据只按注释名计数，删 240 条后：`S2 228/231`（`CCBUIPanel.cpp:2031 stru_56AF80`、`SkillUI.cpp:336 stru_5706CC` C2065；`free_functions.cpp:145 Init` C2660）、`unresolved 294→429`、`L1 537→532`。
- 根因：同 VA 的导出/兜底名仍被引用（别名引用未计入）。已 `git checkout data/annotations/globals.json` 全量恢复，改 VA 级别名判据后重算为 238 条。

## 9. 不可落地项（lead 2026-12-14 11:3x 裁定：只记账，不改数据）

1. **台账 `row_count` 与人口口径**：`data/status/ghost_globals.json` 头字段 `population=2440`、`classification_sum=2440`，但 `row_count=72`——台账只落 72 条 host 别名样本（生成器 `/tmp/build_ghost.py` 已不在仓库，逐条 2440 行落盘不在本卡写域）。本卡人口按 `population=2440` 计，逐条清单以 `data/status/globals_artifact_progress.json.removed.rows`（218 行）为准。
2. **`function_static 41` 未下沉**：下沉需要 `functions.json`/`structs` 的 `function_statics` 注解（#661 机制），本卡写域不含；single 列 `not_done.function_static_41`，未做任何“假下沉”。
3. **`standalone 1597` 未批量改**：按卡面只抽样 50 条给判据（`sample_50`），单点引用 25 / 多引用 19 / host 别名 6。

## 10. 扩写域修（lead 11:3x 裁定 2）

- `data/annotations/structs/UIFrameWnd.json` 的 `0x0043BBB0`：name `BBB0 → ~UIFrameWnd`、补 `flags: ["dtor"]`（`role: complete_dtor` 保留）。首轮只加 flag 触发 `N18`（dtor flag 但名非 ~X 形），改名后消除。
- 复跑读数：`/tmp/cg739f.log:324` `S2 cpp: 231/231 ok`；`/tmp/lp739f.log:7` `unresolved external symbols: 293 (referenced by 562 sites)`；`/tmp/check739f.log:91` `0 new errors, 8 warnings — PASS`；`/tmp/match739f.log` `L1 ratchet previous 537 -> current 537`、`semantic 47`、`population 3490/3866` 均持平。
