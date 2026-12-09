# N33 空桩证据表第一版（2026-12-09）

> 判据工具：`tools/n33_empty_stub_judge.py`；单测：`tests/test_n33_empty_stub_judge.py`。产物：`data/status/n33_empty_stub_judge.json`、本文件。

## 1. 口径

- 人口：`pal3/src/_virtual_stubs.cpp` 中由 #587 生成的 **280** 个空桩函数（71 类）；不是 300，文件实际只有 280 个 `Class::method {}` 定义。
- `symbol`：优先取补桩前 `link_census`（`2026-12-08T14:18:38`，unresolved 1014）里的 mangled 名；无匹配时退化为 `Class::method`。
- `va`：`data/status/vtable_slot_naming.json` 的同类同名槽位；无槽位记 `null`。
- `body_window_hex`：从 `original/PAL3.exe` 按 VA 读 16B，hex 原样。
- 三判据（每条给 pass/violation/unknown）：
  - `address_exists`：VA 非空且 PE 能读满 16B；
  - `empty_window`：16B 只能是 `ret`/`ret imm16`/`xor eax,eax;ret`/nop/int3；出现 call/jmp/内存访问即违反；
  - `no_other_impl`：除 `_virtual_stubs.cpp` 外无同一 `Class::Method` 源码定义，且窗口不是 IAT/相对 jmp 跳板。

- 四分类：
  - `empty_stub`：首指令是 `ret`/`ret imm16`/`xor eax,eax;ret`/16B 全 nop/int3，且窗口满 16B；
  - `thunk`：`FF25` IAT 跳转或 `E9/EB` 相对跳转；
  - `has_body`：窗口 16B 内出现 call/内存访问/其它真实指令；
  - `unknown`：无槽地址或窗口不足 16B，逐条在 `reason` 写缺什么证据。

## 2. 计数

| verdict | 数量 | 含义 |
|---|---:|---|
| pass | 17 | 三条全过，可判空桩 |
| violation | 118 | 空体窗口或“无其它实现”不成立 |
| unknown | 145 | 缺地址/窗口证据 |
| 合计 | 280 | 与 `virtual_stubs_total` 一致 |

- 当前 `link_census`：`2026-12-09T02:20:20`，unresolved **717**；这 280 个 stub 已不在其中，故不能与 1014 直接相加。
- 补桩前 `link_census`：`2026-12-08T14:18:38`，unresolved 1014；本表符号取自该快照。

## 3. 三数交叉（必须带快照）

- 表格侧：`pass=17 / violation=118 / unknown=145`；旧四分类为 empty_stub=3、has_body=118、thunk=14、unknown=145；严格三判据把 0x445d10 的 14 个 `xor eax,eax; ret 12` 也判 pass（同一空体），故 pass=3+14=17。
- `bodies_missing = pass = 17`；`violation` 中 14 条 IAT/跳板被明确判“非空桩”，其余是有体或其它实现。
- 当前 unresolved 侧：`总数=717`；本表 280 个补桩已不在 unresolved，不能反推当前 717 里空桩/真解码各多少；引用 717 时必须单列 `(空桩 N / 真解码 M)`，本表不提供这两个数。
- 结论：这张表不能直接减 unresolved；它说明 **#587 的280个补桩里，17个原二进制窗口可判空，118个违反空体/无其它实现，145个缺地址证据**。任何 `unresolved` 报数必须写成 `(空桩 N / 真解码 M)`，N+M=该 unresolved 数；本表只提供候选空桩，不能把 280 直接当空桩从 unresolved 里扣。

## 4. 四分类样例

| 类 | 方法 | va | 窗口 | judge | 依据 |
|---|---|---|---|---|---|
| pass | RenderTargetNode::nullsub | 0x4b7f70 | c2040090909090909090909090909090 | pass | `ret 4`+nop；三行共享同一 nullsub |
| pass | UIEmote::OnMessage | 0x445d10 | 33c0c20c009090909090909090909090 | pass | `xor eax,eax; ret 12`；同类 14 行共享 |
| violation | PAL3VisNode::EnableShadow | 0x5420d8 | ff256ca25600… | violation | FF25 IAT 跳板，不是空桩 |
| violation | CCBControlWindow::ShowClipped | 0x445e70 | 8b413485c0741b8b4424048b51383bd0 | violation | 窗口内有内存访问/真实体 |
| unknown | 145条无槽位 | null | 空 | unknown | 无槽地址，需补 vtable/地址 |

## 5. 校验命令

```bash
python3 - <<'PY'
import json
d=json.load(open('data/status/n33_empty_stub_judge.json'))
print(d['summary'], d['counts'], d['summary']['bodies_missing'])
PY
```

## 6. 工具与单测

```bash
python3 tools/n33_empty_stub_judge.py \
  --json data/status/n33_empty_stub_judge.json \
  --generated-at 2026-12-09T03:20:00+08:00
# 加 --fail-on-violation 时存在 violation 退出 1；默认生成退出 0
python3 -m pytest tests/test_n33_empty_stub_judge.py -q
```

- `--seed` 默认读上一次 JSON 的 rows（保留 class/symbol/va），`--exe` 默认 `original/PAL3.exe`，`--src-root` 默认 `pal3/src`。
- 幂等：同一 `--generated-at` 下连续两跑逐字节一致（已实测 `IDEMPOTENT_ROUNDTRIP_OK`）。
- 单测覆盖：IAT 跳板必须判 violation；`ret imm16` 空体豁免判 pass；无地址判 unknown。
- 当前 `check` 的唯一 new 错误是 `pal3/src/_virtual_stubs.cpp` 的 DBCS-SPLICE（#587 产物），不在本卡写域，未改。
