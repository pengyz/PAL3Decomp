# A-3 批5 前置：`unk_/byte_` 伪名逐条五分类与分批工单

> 只读卡：未修改 `data/annotations/`、未跑 codegen/probe。所有数字均可由 §6 命令复算。

## 0. 人口与快照

- 卡面人口：**1,256**（旧账）；Lead 06:29 更正 **528**。
- 按 Lead seq1 的 `startswith(unk_/byte_)` 口径，06:29 为 **528**；本卡开工首轮按卡面正则 `{4,6}` 实测 **500**——差的 **28** 条是 7 位十六进制地址名（VA ≥ 0x1000000）被 `{4,6}` 排除，不是改名；这 28 条仍在当前 `globals.json` 中，名单见 JSON `meta.regex_excluded_7hex`。500→488 的 12 条才是 06:29–06:53 的并发改名。
- 本卡按卡面正则交 **488** 行；若把正则放宽到 `{4,8}`，人口为 **488+28=516**。放宽人口不在本卡授权内，未自行纳入；JSON `meta.population_if_regex_widened_to_8=516` 备查。
- 复算命令见 §6；`globals.json` 当前 mtime 见该命令输出。

## 1. 口径

- 人口：`data/annotations/globals.json` 中 `name` 完全匹配 `^(unk|byte)_[0-9A-Fa-f]{4,6}$` 的条目；名称内十六进制即 VA（如 `byte_5B1A26` → `0x005B1A26`）。
- 五分类沿用 #664：`variable / table_base_ref / struct_member_view / string / unverifiable`。本批 `struct_member_view=0`（没有一条能给出 owner 类+偏移；不硬造）。
- 证据等级：**a**=直接机器码读/写本站点、串父址+偏移或 owner+偏移；**b**=有解码/表基址访问但缺步长/边界；**c**=只有地址引用或零引用，不能证明语义。
- `variable` 只收「VA 出现在内存操作数 `[...]` 或 `ds:VA`」的读/写指令；只有 `push 0xVA`、`cmp [ebp+x],0xVA`（VA 作立即数）的一律进 `unverifiable`，不冒充变量。
- `string` 给父串首 VA、`VA-parent` 偏移、串原文片段；父串为所在 `\0` 界定的最大可打印串。
- `first8_hex` 是 VA 起 8 字节；BSS/无文件字节为 `0000000000000000` 且 `file_backed=false`。

## 2. 30 条分层随机抽查（seed=668；variable12/string10/table4/unverifiable4）

| # | name | class | grade | VA | first8 | xref | 证据/结论 |
|---:|---|---|---|---|---|---:|---|
| 1 | `byte_D8D13D` | variable | a | `0x00D8D13D` | `0000000000000000` | 1 | `0x00432d45: a2 3d d1 d8 00` `mov    ds:0xd8d13d,al` |
| 2 | `byte_D8C68D` | variable | a | `0x00D8C68D` | `0000000000000000` | 1 | `0x00432ee0: 88 0d 8d c6 d8 00` `mov    BYTE PTR ds:0xd8c68d,cl` |
| 3 | `byte_D8C4EC` | variable | a | `0x00D8C4EC` | `0000000000000000` | 1 | `0x00432a8f: a2 ec c4 d8 00` `mov    ds:0xd8c4ec,al` |
| 4 | `byte_D8CDDC` | variable | a | `0x00D8CDDC` | `0000000000000000` | 1 | `0x00433944: a2 dc cd d8 00` `mov    ds:0xd8cddc,al` |
| 5 | `byte_D8C71D` | variable | a | `0x00D8C71D` | `0000000000000000` | 1 | `0x0043305f: a2 1d c7 d8 00` `mov    ds:0xd8c71d,al` |
| 6 | `byte_D8C52C` | variable | a | `0x00D8C52C` | `0000000000000000` | 1 | `0x00432afb: 88 1d 2c c5 d8 00` `mov    BYTE PTR ds:0xd8c52c,bl` |
| 7 | `byte_D8C78C` | variable | a | `0x00D8C78C` | `0000000000000000` | 1 | `0x0043310a: a2 8c c7 d8 00` `mov    ds:0xd8c78c,al` |
| 8 | `byte_D8C4FD` | variable | a | `0x00D8C4FD` | `0000000000000000` | 1 | `0x00432aaf: a2 fd c4 d8 00` `mov    ds:0xd8c4fd,al` |
| 9 | `byte_D8C69F` | variable | a | `0x00D8C69F` | `0000000000000000` | 1 | `0x00432f1c: a2 9f c6 d8 00` `mov    ds:0xd8c69f,al` |
| 10 | `byte_D8CE0C` | variable | a | `0x00D8CE0C` | `0000000000000000` | 1 | `0x00433978: a2 0c ce d8 00` `mov    ds:0xd8ce0c,al` |
| 11 | `byte_D8CC5C` | variable | a | `0x00D8CC5C` | `0000000000000000` | 1 | `0x004336f7: a2 5c cc d8 00` `mov    ds:0xd8cc5c,al` |
| 12 | `byte_D8C6EE` | variable | a | `0x00D8C6EE` | `0000000000000000` | 1 | `0x0043300f: a2 ee c6 d8 00` `mov    ds:0xd8c6ee,al` |
| 13 | `byte_5D8A90` | string | a | `0x005D8A90` | `c8b7b6a8c9beb3fd` | 1 | 父串 `0x005D8A90` +0x0：'确定删除本列表所有任务吗？' |
| 14 | `byte_5D897C` | string | a | `0x005D897C` | `b3a4c7e425640000` | 1 | 父串 `0x005D897C` +0x0：'长卿%d' |
| 15 | `byte_5D8B88` | string | a | `0x005D8B88` | `b2fac9fad0c2c1a3` | 1 | 父串 `0x005D8B88` +0x0：'产生新粒子的时间间隔太短,将会导致在不同速度机器上的视觉差异,建议调整时间间隔到0.03秒以' |
| 16 | `byte_5D8ABC` | string | a | `0x005D8ABC` | `d4b2d6dc00000000` | 1 | 父串 `0x005D8ABC` +0x0：'圆周' |
| 17 | `byte_5D8974` | string | a | `0x005D8974` | `b5d0256400000000` | 1 | 父串 `0x005D8974` +0x0：'敌%d' |
| 18 | `byte_5D8AD4` | string | a | `0x005D8AD4` | `cab1bce4a1a2c4bf` | 1 | 父串 `0x005D8AD4` +0x0：'时间、目标点、初速度全部已知' |
| 19 | `byte_5D8994` | string | a | `0x005D8994` | `d1a9bcfb25640000` | 1 | 父串 `0x005D8994` +0x0：'雪见%d' |
| 20 | `byte_5D8AC4` | string | a | `0x005D8AC4` | `d6b1cfdf00000000` | 1 | 父串 `0x005D8AC4` +0x0：'直线' |
| 21 | `byte_5D8AB4` | string | a | `0x005D8AB4` | `c1a6d1a700000000` | 1 | 父串 `0x005D8AB4` +0x0：'力学' |
| 22 | `byte_5D8B44` | string | a | `0x005D8B44` | `c3bbd3d0d6b8b6a8` | 1 | 父串 `0x005D8B44` +0x0：'没有指定特效组或特效组内元件或特效任务!' |
| 23 | `byte_DBA0AC` | table_base_ref | b | `0x00DBA0AC` | `0000000000000000` | 6 | `0x00436bf7: mov    BYTE PTR [ecx+0xdba0ac],al` |
| 24 | `unk_5D3C6C` | table_base_ref | b | `0x005D3C6C` | `0000004300007f43` | 1 | `0x004b48ca: fld    DWORD PTR [edx+0x5d3c6c]` |
| 25 | `byte_A00321` | table_base_ref | b | `0x00A00321` | `0000000000000000` | 2 | 仅地址表/未证步长 |
| 26 | `byte_A00324` | table_base_ref | b | `0x00A00324` | `0000000000000000` | 8 | 仅地址表/未证步长 |
| 27 | `byte_A00217` | unverifiable | c | `0x00A00217` | `0000000000000000` | 1 | 注解分类=const_data |
| 28 | `byte_A00529` | unverifiable | c | `0x00A00529` | `0000000000000000` | 1 | 注解分类=const_data |
| 29 | `byte_DE5A46` | unverifiable | c | `0x00DE5A46` | `0000000000000000` | 1 | 注解分类=game_state |
| 30 | `byte_A00556` | unverifiable | c | `0x00A00556` | `0000000000000000` | 1 | 注解分类=const_data |

抽查结论：30/30 与 JSON 同行字段一致；`variable` 12 条均有直接内存读/写站点，`string` 10 条均有父串+偏移，`table_base_ref` 4 条均只证基址未证步长，`unverifiable` 4 条均无直接读/写。

## 3. 前 10 批工单（每批 ≤120）

| 批 | 条数 | unk | byte | 类分布 | a/b/c | ready | 可立刻落注解 |
|---:|---:|---:|---:|---|---:|---:|---|
| 1 | 50 | 0 | 50 | variable:50 | 50/0/0 | 50 | 是 |
| 2 | 50 | 0 | 50 | variable:50 | 50/0/0 | 50 | 是 |
| 3 | 50 | 0 | 50 | variable:50 | 50/0/0 | 50 | 是 |
| 4 | 50 | 0 | 50 | variable:50 | 50/0/0 | 50 | 是 |
| 5 | 50 | 0 | 50 | variable:50 | 50/0/0 | 50 | 是 |
| 6 | 50 | 1 | 49 | string:25,table_base_ref:4,unverifiable:5,variable:16 | 41/4/5 | 41 | 否 |
| 7 | 50 | 1 | 49 | unverifiable:50 | 0/0/50 | 0 | 否 |
| 8 | 50 | 0 | 50 | unverifiable:50 | 0/0/50 | 0 | 否 |
| 9 | 50 | 21 | 29 | unverifiable:50 | 0/0/50 | 0 | 否 |
| 10 | 38 | 15 | 23 | unverifiable:38 | 0/0/38 | 0 | 否 |

**可立刻落注解**：第 1–5 批共 250 条（全部为 `variable` 且 a 级、有直接读/写站点）。第 6 批含 25 `string`+4 `table`+5 `unverifiable`，只有 41 条 ready；第 7–10 批为地址引用/零引用，不能凭名落注解。

## 4. 分类与证据分布

- 五分类：`variable 266` / `string 25` / `table_base_ref 4` / `struct_member_view 0` / `unverifiable 193`。
- 证据等级：a 291 / b 4 / c 193。
- `unverifiable` 193 条（39.5%）是本批主要待证池：它们只有地址引用（push/lea/立即数比较）或零引用，按卡面规则不硬升 `variable`。
- `table_base_ref` 4 条均为基址访问；本卡不写 stride/limit，留到有边界证据的后续批。

## 5. 建议

- 第 1–5 批可按 `variable` 进 A-3a：补 owner 语义/写点后改名；本卡只交证据，不直接改注解。
- 第 6 批拆两半：25 条 string 先并串（父串+偏移已在 JSON），4 条 table 进 stride 取证，5 条 unverifiable 进待证。
- 第 7–10 批全部回待证池；先补 xref/宿主/串边界证据，不从名字猜义。

## 6. 复现命令

```bash
# 人口（JSON 行数应等于输出最后一行）
python3 -c "import json,re; g=json.load(open('data/annotations/globals.json')); n=[str(v.get('name')) for v in g.values() if re.fullmatch(r'(unk|byte)_[0-9A-Fa-f]{4,6}',str(v.get('name')))]; print(len(n)); print(len(set(n)))"

# 五分类/等级计数
python3 -c "import json,collections; d=json.load(open('data/status/unky_byte_globals_evidence.json')); print(len(d['rows'])); print(collections.Counter(r['class'] for r in d['rows'])); print(collections.Counter(r['evidence_grade'] for r in d['rows']))"
```

本次实际输出：

```text
488
488
Counter({'variable': 266, 'unverifiable': 193, 'string': 25, 'table_base_ref': 4})
Counter({'a': 291, 'c': 193, 'b': 4})
```

`data/status/unky_byte_globals_evidence.json` 的 `rows` 是**卡面正则 `{4,6}` 口径**下的 488 条全集；`batches` 为本次 10 批工单，`meta.population_history` 记录 1256/528/500/488 的来源，`meta.regex_excluded_7hex` 单列被 `{4,6}` 排除的 28 条 7hex 名，`meta.population_if_regex_widened_to_8=516` 备查。若把口径改成 Lead 的 `startswith`，需另加这 28 条后重新分类，不等于本 JSON 漏行。

