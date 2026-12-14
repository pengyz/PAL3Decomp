# #700 `word_/flt_/unk_` 伪名处置（窄写域版）

- 卡号：`tsk_01M9NG92ZBA2FZC1VZC7V3`（#700，接替因写域冲突无法 claim 的 #699）
- 状态说明：#699 已由 lead 书面作废并由 #700 接替；平台无取消能力，2026-12-13 02:18 我按平台流程 claim #699 并以**同一交付**提交关闭（无新增改动），避免僵尸卡占位。
- 写域：`data/annotations/globals.json` + 本文档 + `data/status/`；**未改** `data/annotations/structs/`（3 条 `member_view` 留证，见 §4）
- 回退点：`/tmp/globals_before_700.json`（改动前 2562 条的副本）

## 1. 口径（实读，不手填卡面）

读取时刻：2026-12-13 00:10（改动前）与 01:32（改动后）。
命令：

```bash
python3 - <<'EOF'
import json,collections
g=json.load(open('data/annotations/globals.json'))
c=collections.Counter()
for va,e in g.items():
    if isinstance(e,dict):
        n=e.get('name','')
        for p in ('word_','flt_','unk_'):
            if n.startswith(p): c[p]+=1
print(len(g), dict(c))
EOF
```

| 项 | 改动前 | 改动后 | 卡面 |
|---|---|---|---|
| `globals.json` 总条数 | 2562 | **2527** | — |
| `word_` | 171 | **171** | 169（并发漂移） |
| `flt_` | 51 | **51** | 51 |
| `unk_` | 37 | **2** | 40（并发漂移） |
| 三前缀合计 | 259 | **224** | 260 |

卡面 169/51/40 与实读 171/51/37 的差来自 2026-12-12 全天并发写入，**以本表实读为准**。

## 2. 四档处置总表

分类依据 `data/status/word_flt_unk_triage.json`（#692 只读台账，257 行，来自 `asm` 读写指令统计）：

| 档 | 条数 | 本卡动作 | 结果 |
|---|---|---|---|
| `flt` 只读（`scalar_read_only`） | 49 | 改为 `const float`（名不动） | 49 条已改，`globals.h` 生成 `extern const float flt_*` 实测 49 条 |
| `word` 只写（`scalar_write_only`） | 163 | **留证**：有写者，改 const 不成立；改名缺语义证据 | 0 条改动，见 §4 |
| `word` 串/填充（`string_or_pad`） | 5 | 留证（未逐一证明零整词引用） | 0 条改动 |
| `word` 成员视图 | 1 | 留证（需改 structs，写域外） | 0 条改动 |
| `flt` 只写 | 2 | 留证（有写者） | 0 条改动 |
| `unk` 串/填充 | 35 | **删除** globals 条目（零引用 + 非池） | 35 条已删 |
| `unk` 成员视图 | 2 | 留证（写域外） | 0 条改动（`unk_A01B02`/`unk_A01B03`） |

## 3. 已落地两类（证据）

### 3.1 `flt_` 49 条 → `const float`

- 只读判据（#692 台账，逐条含读指令原文）：49 条均为 `reads>0, writes=0`，例：
  - `flt_17A8E68`：read `0x004DB2A8`（`fld DWORD PTR ds:0x17a8e68` 类），writes=0；
  - 其余 48 条同表同判据，见 `data/status/word_flt_unk_triage.json` 的 `class=scalar_read_only`。
- 改动：`type: "float" → "const float"`，`source` 追加 `[#700] 只读：#692 判 scalar_read_only（reads>0, writes=0），改 const`；名字与偏移不动。
- 生成侧验证：`grep -c 'extern const float flt_' pal3/src/globals.h` = **49**。

### 3.2 `unk_` 35 条删除

- 判据一：decomp 全库整词引用为 0。命令（改动前执行）：

```bash
python3 - <<'EOF'
import json,re,glob
g=json.load(open('data/annotations/globals.json'))
names=[e['name'] for e in g.values() if isinstance(e,dict) and e.get('name','').startswith('unk_')]
text=''.join(open(p,encoding='utf-8',errors='ignore').read() for p in glob.glob('asm/pal3/decomp/*.json'))
for n in names:
    c=len(re.findall(r'\b'+re.escape(n)+r'\b',text))
    if c: print(n,c)
EOF
```
输出：零行（35 条全部 0 次整词引用）。
- 判据二：`literal_pool.json` 无重合（`0x%08x` 键比对，重合 0 条）。
- 改动：删除 35 条条目；删后 `unk_` 仅剩 `unk_A01B02`/`unk_A01B03`（成员视图，见 §4）。
- 生成侧验证：`grep -n 'extern .*unk_' pal3/src/globals.h` 仅 2 行。

## 4. 留证（未落地，含原因）

| 类 | 条数 | 为什么不动 |
|---|---|---|
| `word_` 只写 | 163 | 有写者（#692 每条 `writes≥1`），`const` 与写语义冲突；改名需函数级语义证据，本卡不做 |
| `word_` 串/填充 | 5 | 未逐一证明零整词引用；删条目有 C2065 风险 |
| `word_` 成员视图 | 1 | 需改 `data/annotations/structs/`（写域外，#698 占用） |
| `flt_` 只写 | 2 | 同上，有写者 |
| `unk_` 成员视图 | 2 | `unk_A01B02`(0xa01b02)/`unk_A01B03`(0xa01b03) 是 `.data` 表内成员视图，下沉需改 owner struct（写域外） |

这 173 条不是「已完成」：其中 163+2 条属于「真实标量但只写」，5 条属串/填充待证，3 条属成员视图待 structs 卡；后续要动需另卡扩写域。

## 5. 门禁读数

- `probe_census`：`generated_at 2026-12-13T01:30:59`，**231 单元 / ok 231 / fail_own 0 / sum 0**。
- 我自己的干净跑（01:13:02）同样 **231/231/0**，见 `/tmp/p700_ev/census_0113.json` 与 `/tmp/cg700b.log:722`（`S2 cpp: 231/231 ok | own-fail 0`）。
- `python3 pipeline/cli.py check --no-write`：`/tmp/check700.log:112` **`0 new errors, 8 warnings — PASS`**。
- 过程事故（如实记录）：00:20 的首轮 codegen 与 `#698` 的 `apply` 并发，00:35:37 census 出现全单元同错 `_ns_udts.h:413`（`_inline_PalScript_m_RoleSlotArray` 匿名嵌套未定义），该轮读数**作废**；01:13 与 01:30 两轮干净树读数一致。

## 6. 变更文件

- `data/annotations/globals.json`：99 插入 / 309 删除（49 条 type+source 改写、35 条删除、其余为删除块的行数）。
- 本文档。
- 未改 `structs/`、未改生成器、未改基线。
