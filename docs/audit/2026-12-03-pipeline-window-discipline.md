# 管线窗口纪律（2026-12-03 沉淀）

本文记录「多人并行改注解/生成器时，`codegen all` + `probe all` + `match` 这类会改写工作树与 `data/status/` 的命令该怎么排队」。所有条款都来自 12-02～12-03 的真实事故，不是推演。

## 1. 为什么需要窗口

`pipeline/cli.py codegen all` 的 `cmd_clean()` 会先 `rmtree pal3/src` 再生成，`probe all` 会覆盖 `data/status/probe_census.json`，`match` 会回写 `data/status/s4_baseline.json`（棘轮）。因此：

- 两人同时跑 `codegen` ⇒ 一方把另一方的树清空，读数变成 `0 cpp` / `total 0`（12-02 22:00 实证：`31 cpp / total 0`）；
- 一人跑 `match` 时树是别人 codegen 到一半的产物 ⇒ 读数混入对方改动（12-02 18:0x 实证：`221` 与 `225` 交替）；
- 用试验树跑 `match` 会把 `s4_baseline.json` 写成试验值（12-02 15:0x 实证：`L1 221 → 217` 污染，后 `git checkout` 还原）。

## 2. 唯一窗口协议

1. **同一时刻只允许一张卡持有管线**：拿窗口的卡在 `data/status/PIPELINE.lock` 写 `owner=<member id>`、`task=#NNN`、`started_at=<ISO>`；跑完删除。
2. **拿窗口前自检**：`pgrep -af 'run_apply_export_idalib|cli.py (codegen|probe|match)|codegen.py'` 必须为空；若锁存在且 `started_at` 早于 20 分钟，可抢，但必须在 thread 里写明抢锁理由。
3. **窗口内不切树**：A/B 两态必须在同一窗口内完成（例如 `git stash` 前跑一遍、`stash pop` 后跑一遍），中间不让别人插入。
4. **实验读数写 `/tmp`**：任何「关掉某规则看看」的试验跑，`match` 一律用 `--out-dir /tmp/...` 之类的临时路径（或跑完立即 `git checkout -- data/status/s4_baseline.json`），**禁止**让试验值进 `data/status/` 的基线文件。
5. **锁无人遵守时**：由 lead 在 thread 里点名指派窗口（例如「07:55–08:25 归 #342」），其他人该时段只做只读取证或纯文本注解编辑。

## 3. 读数引用纪律

- 引用 `census`/`L1` 必须带 `generated_at`（`probe_census.json` 的字段）与 `HEAD`；同一小时内出现两个不同 `ok` 值时，先判断是不是并发产物，再决定信哪个。
- `s4_baseline.json` 的 `LOST` 是棘轮对上一份基线做集合差算出来的，**不落盘**；引用「LOST N」必须同时给「与哪份基线比」。
- `L1` 必须带三限定：截断到原函数长度、重定位 4 字节 don't care、population 可比性。

## 4. 本次窗口的实际读数（供下次对照）

| 项 | 值 | 来源 |
|---|---|---|
| census `generated_at` | `2026-12-03T07:49:15` | `data/status/probe_census.json` |
| 单元 / ok / fail_own | 229 / 182 / 47 | 同上 |
| sum(errors) | 451 | 同上 |
| gap 声明字节 / 条数 | 140,228 B / 1,161 | `char _gap_X[N]` 声明求和（同口径） |
| L1 | 229（population 1382/1492） | 12-02 19:0x 我跑的 `match`，此后未重跑 |

## 5. 反例（别重犯）

- 把「他人在途改动」的读数当基线：12-03 06:53 的 `163 ok`、06:59 的 `181 ok` 都属于 #341 在途，不能作为 `ok` 的门禁起点。
- 在窗口内回退注解制造 A 态：回退会同时改 decomp 与树，若上一轮 `apply→export` 没跑完，`RuntimeError: Function requires a database` 会打断。
- 用「换单元」的方式把 `ok` 数字凑回去：门禁必须是「同单元集合」比较，不是只看总数。
