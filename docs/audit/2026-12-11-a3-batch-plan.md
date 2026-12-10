# A-3 分批工单（PMO 版，2026-12-11）

## 0. 前提（Human 已定 A 路线）
废掉 `_forced_global_entries()` 的合成与 `skip` 的静默例外；生成面出现的每个全局符号，都必须在 `data/annotations/globals.json` 有对应条目，否则 `check` 报错。

## 1. 已实测量（每项附生成者与时间，引用时须重取）
| 量 | 值 | 来源 |
|---|---|---|
| `globals.cpp` 定义数 | 2,086（12-10 20:16 树） | `grep`/正则计数 |
| IDA 形伪名定义 | 1,453 → 并发后 1,385/1,907（快照不同） | 同上 |
| 其中 `.rdata` | 84 | PE 段判定 |
| 其中 `.data` | 1,301 | 同上 |
| forced 合成（无注解） | 156 条 / 246 处引用 / 零引用 0 | `data/status/forced_globals_frozen.json` |
| forced 按段 | `.data` 94 / `.rdata` 62 | 同上 |
| 关闭 forced 的 dry-run | 42 单元 / C2065 105（按 asc/dword/off/flt/byte 分桶） | `#663` A-2，隔离树 `/tmp/t663` |

## 2. 批次（每批独立可交、可回退）
| 批 | 范围 | 前置 | 动作 | 门禁 |
|---|---|---|---|---|
| B1 | `.rdata` 84 条 | `#665` 定谳 | vtable→`vtables` 槽；常量表→父表+偏移；串→父串+偏移；杂项常量→`const` | 禁止补成可写变量 |
| B2 | forced `.data` 94 条（对应 C2065 的主要部分） | `#663` 清单 | 逐条给真实类型/初值，补注解条目 | C2065 只降不升；`ok ≥ 231` |
| B3 | `.data` `off_*` 101 条 | B2 | 按「指向对象的真实类型 + 命名」补注；能并进 owner 实例的走 `merged_into` | 同 B2 |
| B4 | `.data` `dword_*` 720 条 | B3 | 每批 40 条：按 `#664` 五分类（variable/table_base_ref/string/...）分别处置 | 每批 `check 0 new` |
| B5 | `.data` `byte/word/flt/unk/stru` ≈ 480 条 | B4 | 同上，先按 8/16 位标志位与浮点常量分形态 | 同 B4 |

## 3. 硬口径
1. `.rdata` 里的条目**不得**补成可写变量；只允许 `const`、父表/父串偏移、`vtables` 归属。
2. `table_base_ref`（`#664` 定名）只表示「被当表基址访问」，**不含步长/上限**；表结构另开取证卡。
3. 每批提交必须带：`check` 尾行、`probe` 的 `generated_at/ok/sum_errors`、`globals.cpp` 定义数前后、`match` L1（带三限定）。
4. 任一批使 `ok` 下降或 `C2065` 上升即回退该批，不连带回退其它批。
5. 命名遵守铁律：`dword_XXXXXX`/`unk_XXXXXX`/`slug_suffix` 等占位形一律不得新增；补注必须给语义名与 `name_note` 证据链。

## 4. 与既有卡的关系
- `#664`（五分类）→ 决定 B4/B5 的处置形态；
- `#665`（`.rdata` 定谳）→ 决定 B1；
- `#661`（函数内 static 发射）→ 与 B3/B4 的「函数局部 static」条目配套，互不阻塞；
- `#659`（字面量伪全局工具）→ 提供 `tools/fake_literal_globals.py`，B4/B5 直接复用其 `string_head/table_slice/string_slice` 判据。
