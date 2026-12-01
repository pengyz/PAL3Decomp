# L1 读数「5 条 LOST」定量归因（只读）

> 任务：#265。只读分析，未跑 pipeline、未改 `data/annotations/`。
> 结论前置：**盘上可复现的 LOST 是 1 条，不是 5 条**。全部现有快照都指向同一次 match（2026-12-01 19:50:10）。「5 条」对应的那一轮 `match` 输出/身份快照不在盘上；本 doc 给出可复现的 1 条定量归因，另 4 条列出复现所需的输入，不臆测。


## 0. 口径更正（lead 2026-12-01 22:59 授权按此交）

- `data/status/s4_baseline.json` **没有** `lost`/`lost_functions` 键（键集只有 `generated_by/flags/stats/rows/l1_identity`）；`s4_diff_detail.json` 也没有 `lost`/`LOST` 字串。
- 因此盘上 LOST 集合只能由 `l1_identity` 差分得到：`baseline 220` vs `cur 219` ⇒ **1 条**（`0x0055434F`）。"5 条"系 #250 文案未与落盘对象同步（或来自未落盘的临时 match 日志），**不是本卡遗漏的数据**。
- 另记：`stats.match_L1=221` 而 `l1_identity` 行数=220，说明基线文件自身有 1 行未写入 identity（历史写入差异），故以 identity 差分为准。


### 0.1 历史提交差分（白砚 seq5 口径，复跑命令与输出）

```bash
python3 - <<'PY'
import json,subprocess
def rows(rev=None):
    if rev: return json.loads(subprocess.check_output(['git','show',f'{rev}:data/status/s4_baseline.json']))['l1_identity']
    return json.load(open('data/status/s4_baseline.json'))['l1_identity']
def k(rs): return {(x[0],x[1]) for x in rs}
for rev in ('af8b6a8be','e59d38816'):
    print(rev,'-> baseline lost',len(k(rows(rev))-k(rows())))
print('baseline -> cur lost',len(k(rows())-k(json.load(open('data/status/s4_l1_identity_cur.json')))))
PY
```

输出（实读）：

```
af8b6a8be -> baseline lost 0
e59d38816 -> baseline lost 0
baseline -> cur lost 1
```

含义：`af8b6a8be` 与 HEAD 的 identity 集合与当前 baseline 相同（220 条、LOST 0）；唯一 1 条 LOST 出现在 baseline→cur 这一步（`0x55434f`）。更早提交（`b49bcf79b`/`cf70c0b48`/`c6a56696f`）虽有 2/3/5 条差集，但属 11 月下旬旧基线，不是 #250 那一轮，不能拿来归因。

## 1. 复现口径与数据源

```bash
stat -c '%y %n' data/status/s4_baseline.json data/status/s4_l1_identity_cur.json data/status/s4_diff_detail.json
python3 - <<'PY'
import json
b=json.load(open('data/status/s4_baseline.json'))['l1_identity']
cur=json.load(open('data/status/s4_l1_identity_cur.json'))
bs={x[1]:x for x in b}; cs={x[1]:x for x in cur}
lost=[bs[v] for v in bs if v not in cs]
print(len(bs), len(cs), [(hex(x[1]),x[0],x[2]) for x in lost])
PY
```

输出（实读）：

```
baseline identity=220  current identity=219  lost=1
[('0x55434f', 'CEffObj::Object_FatalExit', 7)]
```

`/tmp/c250b_match.log:205-211`（同一次 match）原文：

```
[L1 ratchet] previous 221 -> current 220
[L1 ratchet] semantic: previous 12 -> current 11 (L1+sem: 233 -> 231)
[L1 ratchet] population: previous matched=1343/1452 -> current matched=1347/1461
[L1 ratchet]   LOST CEffObj::Object_FatalExit @5587791 size=7
[L1 ratchet] baseline+detail pair restored to previous run ...
```

## 2. 逐条表

| # | VA | 现名（基线） | 改前写法 | 现在写法 | 归类 | 同源证据 |
|---|---|---|---|---|---|---|
| 1 | `0x0055434F` | `CEffObj::Object_FatalExit`（7B） | 基线 L1（`s4_baseline.json` `l1_identity` 有该 VA） | 不在 `s4_l1_identity_cur.json`，也不在当前 `s4_diff_detail` 任何单元行 | **C1/C3（符号消失）** | `_disasm_cache.txt:441960-441964`：`55434f: 6a 19 push 0x19` / `554351: e8 1c 0e 00 00 call 0x555172` / `554356: 59 pop ecx` / `554357: c3 ret`；`grep -rl 55434f asm/pal3/decomp/` 0 命中 |
| 2 | — | — | 无法复现 | 无法复现 | **N/A（缺输入）** | 需「5 条」那一轮的 `cli.py match` 输出或 `s4_l1_identity` 快照；盘上只有 19:50 这一组（见 §1 stat） |
| 3 | — | — | 同上 | 同上 | N/A | 同上 |
| 4 | — | — | 同上 | 同上 | N/A | 同上 |
| 5 | — | — | 同上 | 同上 | N/A | 同上 |

## 3. 0x55434F 的定量归因

- 该地址是 **CRT `_purecall` 形 7 字节体**：`push 0x19; call 0x555172; pop ecx; ret`（0x555172 为 19 号消息的报错函数）。`asm/pal3/decomp/` 无该地址 → 它不是 codegen 从 `pal3/src` 发射的游戏函数。
- 基线里的名字来自注解层：`data/annotations/structs/EffCallBackNode.json:94` 把 vtable `0x0056F758` 的 slot1 命名为 `Object_FatalExit`（纯虚槽）。也就是说「CEffObj::Object_FatalExit」是**纯虚槽的语义名**，被 IDA 侧写进了 `_purecall` 的地址。
- 因此这条 LOST 属于 **符号级身份差分**：函数体是 CRT `_purecall`，不是被删掉的游戏逻辑；当前树不再把该 VA 归入 L1，是身份集合变化（C1/C3），**不是字节退化**。
- 处置建议（只写建议，不建卡）：下一次 match 前把 `s4_baseline.json` 的 `l1_identity` 里这条 CRT `_purecall` 身份剔除（或把它固定为 `_purecall` 常量名），避免每轮都报 1 条假 LOST；**不要**为它改任何 structs 注解。

## 4. 「5 条」缺口说明

- 现有可核对产物只有一组同刻快照：`s4_baseline.json` / `s4_l1_identity_cur.json` / `s4_diff_detail.json` 均 `2026-12-01 19:50:10`，LOST=1。
- 若「5 条」来自 19:50 之后的某轮 match，请提供该轮日志（或 `s4_l1_identity` 快照）；拿到后我按同一脚本输出 5 行，并把第 2–5 行的归类比照 #1 的 C1–C5 口径补全。
- 在此之前给 4 条编 VA/名字等于造数据，不做。

## 5. 复跑命令汇总

```bash
sed -n '441960,441964p' data/status/_disasm_cache.txt
grep -rl "55434f" asm/pal3/decomp/ | wc -l          # 0
sed -n '90,100p' data/annotations/structs/EffCallBackNode.json
grep -n "55434f" /tmp/c250b_match.log
```
