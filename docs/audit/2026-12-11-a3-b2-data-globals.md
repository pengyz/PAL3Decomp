# #666 A-3 批2：`.data` 94 条 forced 全局落注解

> 时点：2026-12-11 07:0x（Asia/Shanghai）。口径：`.data` 段 94 行（含 2 条同址别名行），来源 `data/status/a3_forced_worklist.json`。

## 1. 结论

| 项 | 数 | 说明 |
|---|---|---|
| 清单行数 | 94 | dword 38 / unk 20 / byte 12 / flt 12 / off 8 / word 3 / stru 1 |
| **已注解** | **64** | `globals.json` 新增；B-export 硬类型 + C-prefix-only 保文本 |
| 受阻（撤下注解） | 30 | 21 条 check 阻断（20 literal_pool 互斥 + 1 LCID 未解析）+ 9 条既有语义受阻 |
| 文本漂移 | **1/94**（仅类型拼写） | 第 4 轮 diff 为 0；第 5 轮（撤 21 条后）`byte_A01B00` 由 `unsigned char` 变 `unsigned __int8`——`apply` 把旧注解名/型写回 IDB，撤注解后导出层仍回读 `unsigned __int8`（IDB 回写卫生债，见 §5） |
| probe | **231/231 ok** | `/tmp/cg666e.log:335`，census `2026-12-11T06:25:13` |
| check | 第 4 轮 **21 new** → 已定位为注解与 literal_pool 互斥（见 §3），第 5 轮已撤 21 条、在跑 | — |

## 2. 94 条逐条状态

| # | 名字 | VA | refs | 首字节 | 状态 | 类型 | 证据 | 备注 |
|---|---|---|---|---|---|---|---|---|
| 1 | `off_5A6234` | 0x005a6234 | 1 | `4cb7580030b75800` | 已注解 | `LPCSTR` | B-export |  |
| 2 | `off_5A6238` | 0x005a6238 | 1 | `30b7580014b75800` | 已注解 | `LPCSTR` | B-export |  |
| 3 | `off_5A623C` | 0x005a623c | 1 | `14b75800f8b65800` | 已注解 | `LPCSTR` | B-export |  |
| 4 | `off_5A6244` | 0x005a6244 | 1 | `dcb6580050414c33` | 已注解 | `LPCSTR` | B-export |  |
| 5 | `off_5BC914` | 0x005bc914 | 2 | `3c37580034375800` | 受阻 | `-` | - | 同 VA 另有 off_5BC914 条目（注解键唯一，互斥） |
| 6 | `off_5BC940` | 0x005bc940 | 2 | `e4365800dc365800` | 受阻 | `-` | - | 同 VA 另有 off_5BC940 条目（注解键唯一，互斥） |
| 7 | `off_5C9370` | 0x005c9370 | 1 | `443758003c375800` | 已注解 | `void *` | B-export |  |
| 8 | `dword_5D87F8` | 0x005d87f8 | 13 | `ffffffffffffffff` | 受阻 | `-` | - | literal_pool 已有同 VA（字面量池互斥） |
| 9 | `dword_5D87FC` | 0x005d87fc | 10 | `ffffffffffffffff` | 受阻 | `-` | - | literal_pool 已有同 VA（字面量池互斥） |
| 10 | `dword_5DB6C4` | 0x005db6c4 | 2 | `cee8cca8c8cecef1` | 受阻 | `-` | - | literal_pool 已有同 VA（字面量池互斥） |
| 11 | `off_60ACD0` | 0x0060acd0 | 1 | `04335700f4325700` | 已注解 | `char *` | B-export |  |
| 12 | `stru_60BDC8` | 0x0060bdc8 | 3 | `0000000000000000` | 受阻 | `-` | - | literal_pool 已有同 VA（字面量池互斥） |
| 13 | `dword_C1109C` | 0x00c1109c | 1 | `` | 已注解 | `unsigned int` | B-export |  |
| 14 | `dword_D8BBEC` | 0x00d8bbec | 1 | `` | 已注解 | `unsigned int` | B-export |  |
| 15 | `dword_D8BBF0` | 0x00d8bbf0 | 1 | `` | 已注解 | `unsigned int` | B-export |  |
| 16 | `dword_D8BBF4` | 0x00d8bbf4 | 1 | `` | 已注解 | `unsigned int` | B-export |  |
| 17 | `dword_D8BBF8` | 0x00d8bbf8 | 1 | `` | 已注解 | `unsigned int` | B-export |  |
| 18 | `dword_D8BC10` | 0x00d8bc10 | 1 | `` | 已注解 | `unsigned int` | B-export |  |
| 19 | `dword_D8BC30` | 0x00d8bc30 | 1 | `` | 已注解 | `unsigned int` | B-export |  |
| 20 | `dword_D8BC34` | 0x00d8bc34 | 1 | `` | 已注解 | `unsigned int` | B-export |  |
| 21 | `dword_D8BC38` | 0x00d8bc38 | 1 | `` | 已注解 | `unsigned int` | B-export |  |
| 22 | `dword_D8BEC4` | 0x00d8bec4 | 10 | `` | 受阻 | `-` | - | C2371：与 ScriptVM.cpp:36 旧 static 同名冲突 |
| 23 | `dword_D8C17C` | 0x00d8c17c | 1 | `` | 已注解 | `unsigned int` | B-export |  |
| 24 | `dword_D8C31C` | 0x00d8c31c | 1 | `` | 已注解 | `unsigned int` | B-export |  |
| 25 | `dword_D8C320` | 0x00d8c320 | 1 | `` | 已注解 | `unsigned int` | B-export |  |
| 26 | `unk_D8C338` | 0x00d8c338 | 1 | `` | 已注解 | `Iostream_init` | B-export |  |
| 27 | `dword_DBA014` | 0x00dba014 | 1 | `` | 已注解 | `unsigned int` | B-export |  |
| 28 | `byte_DBA0AC` | 0x00dba0ac | 1 | `` | 已注解 | `unsigned __int8 *` | B-export |  |
| 29 | `dword_DBA240` | 0x00dba240 | 1 | `` | 已注解 | `unsigned int` | B-export |  |
| 30 | `dword_DBA244` | 0x00dba244 | 1 | `` | 已注解 | `unsigned int` | B-export |  |
| 31 | `dword_DBA248` | 0x00dba248 | 1 | `` | 已注解 | `unsigned int` | B-export |  |
| 32 | `dword_DBA24C` | 0x00dba24c | 1 | `` | 已注解 | `unsigned int` | B-export |  |
| 33 | `dword_DBA254` | 0x00dba254 | 1 | `` | 已注解 | `unsigned int` | B-export |  |
| 34 | `dword_1895328` | 0x01895328 | 1 | `` | 已注解 | `int` | B-export |  |
| 35 | `dword_18953A8` | 0x018953a8 | 1 | `` | 受阻 | `-` | - | type=LCID 未 resolve（check REF 报错），撤注解待类型别名 |
| 36 | `dword_18953B8` | 0x018953b8 | 1 | `` | 已注解 | `UINT` | B-export |  |
| 37 | `byte_592DA8` | 0x00592da8 | 1 | `4269674d61702073` | 受阻 | `-` | - | 同 VA 导出名 asc_592DA8（串，unsigned __int8）→ 文本改型 |
| 38 | `byte_5BC6E0` | 0x005bc6e0 | 1 | `436f6d6261742064` | 受阻 | `-` | - | 同 VA 导出名 asc_5BC6E0（串）→ 类型漂移 |
| 39 | `unk_5BC720` | 0x005bc720 | 1 | `55495c6173736973` | 受阻 | `-` | - | literal_pool 已有同 VA（字面量池互斥，check POOL-GLOBAL-MUTEX） |
| 40 | `dword_5BC914` | 0x005bc914 | 1 | `3c37580034375800` | 受阻 | `-` | - | 同 VA 另有 off_5BC914 条目（注解键唯一，互斥） |
| 41 | `dword_5BC940` | 0x005bc940 | 1 | `e4365800dc365800` | 受阻 | `-` | - | 同 VA 另有 off_5BC940 条目（注解键唯一，互斥） |
| 42 | `dword_5D41AC` | 0x005d41ac | 2 | `010001000000a041` | 受阻 | `-` | - | literal_pool 已有同 VA（字面量池互斥） |
| 43 | `unk_5D4D44` | 0x005d4d44 | 1 | `cabcd6d5c3e6b3af` | 受阻 | `-` | - | literal_pool 已有同 VA（字面量池互斥） |
| 44 | `unk_5D4D58` | 0x005d4d58 | 1 | `b6afd7f7bef6b6a8` | 受阻 | `-` | - | literal_pool 已有同 VA（字面量池互斥） |
| 45 | `unk_5D4D70` | 0x005d4d70 | 1 | `d7eebaf3b3afcff2` | 受阻 | `-` | - | literal_pool 已有同 VA（字面量池互斥） |
| 46 | `unk_5D4D88` | 0x005d4d88 | 1 | `cab9d3c3c4bfb1ea` | 受阻 | `-` | - | literal_pool 已有同 VA（字面量池互斥） |
| 47 | `unk_5D4D94` | 0x005d4d94 | 1 | `d3d2cad6cee4c6f7` | 受阻 | `-` | - | literal_pool 已有同 VA（字面量池互斥） |
| 48 | `unk_5D4DA0` | 0x005d4da0 | 1 | `d7f3cad6cee4c6f7` | 受阻 | `-` | - | literal_pool 已有同 VA（字面量池互斥） |
| 49 | `byte_5D5394` | 0x005d5394 | 1 | `636f756c64206e6f` | 受阻 | `-` | - | 同 VA 导出名 asc_5D5394（串）→ 类型漂移 |
| 50 | `dword_5D8800` | 0x005d8800 | 2 | `ffffffffffffffff` | 受阻 | `-` | - | literal_pool 已有同 VA（字面量池互斥） |
| 51 | `unk_5D8C0C` | 0x005d8c0c | 1 | `c3fbb3c600000000` | 受阻 | `-` | - | literal_pool 已有同 VA（字面量池互斥） |
| 52 | `unk_5D8C14` | 0x005d8c14 | 1 | `b5dad2bbd7e9bcfe` | 受阻 | `-` | - | literal_pool 已有同 VA（字面量池互斥） |
| 53 | `byte_5DBA0C` | 0x005dba0c | 1 | `436f756c646e2774` | 受阻 | `-` | - | 同 VA 导出名 asc_5DBA0C（串）→ 类型漂移 |
| 54 | `flt_5F4B9C` | 0x005f4b9c | 3 | `52b83a4250414c33` | 受阻 | `-` | - | literal_pool 已有同 VA（字面量池互斥） |
| 55 | `flt_5FC3A8` | 0x005fc3a8 | 2 | `0000704253756247` | 受阻 | `-` | - | literal_pool 已有同 VA（字面量池互斥） |
| 56 | `byte_A00326` | 0x00a00326 | 1 | `` | 受阻 | `-` | - | literal_pool 已有同 VA（字面量池互斥） |
| 57 | `byte_A00330` | 0x00a00330 | 1 | `` | 受阻 | `-` | - | literal_pool 已有同 VA（字面量池互斥） |
| 58 | `word_A00336` | 0x00a00336 | 1 | `` | 已注解 | `unsigned short` | C-prefix-only |  |
| 59 | `byte_A01B00` | 0x00a01b00 | 10 | `` | 受阻 | `-` | - | literal_pool 已有同 VA（字面量池互斥） |
| 60 | `byte_A01B25` | 0x00a01b25 | 1 | `` | 已注解 | `unsigned char` | C-prefix-only |  |
| 61 | `unk_C06198` | 0x00c06198 | 1 | `` | 已注解 | `int` | C-prefix-only |  |
| 62 | `unk_C061A0` | 0x00c061a0 | 1 | `` | 已注解 | `int` | C-prefix-only |  |
| 63 | `unk_C061CE` | 0x00c061ce | 1 | `` | 已注解 | `int` | C-prefix-only |  |
| 64 | `byte_C061CF` | 0x00c061cf | 1 | `` | 已注解 | `unsigned char` | C-prefix-only |  |
| 65 | `dword_C061D4` | 0x00c061d4 | 1 | `` | 已注解 | `int` | C-prefix-only |  |
| 66 | `dword_C06274` | 0x00c06274 | 1 | `` | 已注解 | `int` | C-prefix-only |  |
| 67 | `unk_C06288` | 0x00c06288 | 1 | `` | 已注解 | `int` | C-prefix-only |  |
| 68 | `dword_C062A0` | 0x00c062a0 | 1 | `` | 已注解 | `int` | C-prefix-only |  |
| 69 | `unk_C062A4` | 0x00c062a4 | 1 | `` | 已注解 | `int` | C-prefix-only |  |
| 70 | `dword_C062B8` | 0x00c062b8 | 1 | `` | 已注解 | `int` | C-prefix-only |  |
| 71 | `word_C062BC` | 0x00c062bc | 1 | `` | 已注解 | `unsigned short` | C-prefix-only |  |
| 72 | `word_C062C4` | 0x00c062c4 | 1 | `` | 已注解 | `unsigned short` | C-prefix-only |  |
| 73 | `dword_C062EC` | 0x00c062ec | 1 | `` | 已注解 | `int` | C-prefix-only |  |
| 74 | `unk_C0642C` | 0x00c0642c | 1 | `` | 已注解 | `int` | C-prefix-only |  |
| 75 | `unk_C06498` | 0x00c06498 | 1 | `` | 已注解 | `int` | C-prefix-only |  |
| 76 | `byte_C06499` | 0x00c06499 | 1 | `` | 已注解 | `unsigned char` | C-prefix-only |  |
| 77 | `byte_C0649E` | 0x00c0649e | 1 | `` | 已注解 | `unsigned char` | C-prefix-only |  |
| 78 | `flt_C08164` | 0x00c08164 | 1 | `` | 已注解 | `float` | C-prefix-only |  |
| 79 | `flt_C08168` | 0x00c08168 | 1 | `` | 已注解 | `float` | C-prefix-only |  |
| 80 | `flt_C0816C` | 0x00c0816c | 1 | `` | 已注解 | `float` | C-prefix-only |  |
| 81 | `flt_C08174` | 0x00c08174 | 1 | `` | 已注解 | `float` | C-prefix-only |  |
| 82 | `flt_C08178` | 0x00c08178 | 1 | `` | 已注解 | `float` | C-prefix-only |  |
| 83 | `flt_C0817C` | 0x00c0817c | 1 | `` | 已注解 | `float` | C-prefix-only |  |
| 84 | `flt_C08180` | 0x00c08180 | 1 | `` | 已注解 | `float` | C-prefix-only |  |
| 85 | `flt_C08184` | 0x00c08184 | 1 | `` | 已注解 | `float` | C-prefix-only |  |
| 86 | `flt_C08188` | 0x00c08188 | 1 | `` | 已注解 | `float` | C-prefix-only |  |
| 87 | `flt_C08204` | 0x00c08204 | 1 | `` | 已注解 | `float` | C-prefix-only |  |
| 88 | `unk_C083B8` | 0x00c083b8 | 1 | `` | 已注解 | `int` | C-prefix-only |  |
| 89 | `dword_C083D4` | 0x00c083d4 | 1 | `` | 已注解 | `int` | C-prefix-only |  |
| 90 | `dword_C083D8` | 0x00c083d8 | 1 | `` | 已注解 | `int` | C-prefix-only |  |
| 91 | `unk_C08650` | 0x00c08650 | 1 | `` | 已注解 | `int` | C-prefix-only |  |
| 92 | `dword_C10CCC` | 0x00c10ccc | 1 | `` | 已注解 | `int` | C-prefix-only |  |
| 93 | `dword_C11760` | 0x00c11760 | 1 | `` | 已注解 | `int` | C-prefix-only |  |
| 94 | `unk_C11764` | 0x00c11764 | 1 | `` | 已注解 | `int` | C-prefix-only |  |


## 3. 受阻分类与原因

### 3.1 `literal_pool.json` 互斥（20 条，check `POOL-GLOBAL-MUTEX`）

`pipeline/check_annotations.py` 规定「同一 VA 不能同时在 `literal_pool.json` 与 `globals.json`」：字面量（字符串/表）归 literal_pool，不能当全局变量注解。这 20 个 VA 已在 literal_pool 中，故撤下 globals 侧注解（不改变生成文本——forced 合成仍按原前缀出定义）。

### 3.2 `type=LCID` 未 resolve（1 条）

`dword_18953A8` 的 IDA 导出类型是 `LCID`（`unsigned long` typedef），`check_annotations` 的 REF 解析表没有该类型 → `REF:globals:0x018953a8:type type='LCID' 未resolve`。撤注解，待类型别名表补 `LCID` 后再落。

### 3.3 既有语义受阻（9 行）

- `dword_D8BEC4`：注解使 header 发 `extern unsigned int`，与 `pal3/src/Misc/ScriptVM.cpp:36 static int dword_D8BEC4;`（#637 asm 声明规则产出）冲突 → `C2371`。需生成器先抑制旧通道（另卡）。
- `dword/off_5BC914`、`dword/off_5BC940`（2 VA / 4 行）：同 VA 已有 `off_*` 条目，注解键唯一，任一名字条目会致另一名字定义消失。
- `byte_592DA8/5BC6E0/5D5394/5DBA0C`：同 VA 导出条目名是 `asc_*`（字符串、type `unsigned __int8`），注解 non-skip 使该条目脱离字符串过滤链 → 定义类型由 `unsigned char` 变 `unsigned __int8`（文本漂移）。撤注解恢复。

## 4. 证据与命令

```bash
# 全链（本卡）
python3 tools/run_apply_export_idalib.py          # APPLY_RC=0 EXPORT_RC=0
python3 pipeline/cli.py codegen all               # 内部 probe：S2 cpp 231/231 ok
python3 pipeline/cli.py check --no-write          # 第 4 轮：21 new errors（例：POOL-GLOBAL-MUTEX）
```

- 第 4 轮 codegen 日志 `/tmp/cg666e.log`：`Globals: 3080 in globals.cpp`、`S2 cpp: 231/231 ok`。
- 逐名 diff：对 94 条名单 grep `globals.cpp`，改前快照 `/tmp/globals_before_666.cpp` 与当前逐行比较 → **0 条文本变化**；header 出现数 74→93（19 条新增声明，其余 75 条此前已有）。
- 第 5 轮（`/tmp/cg666f.log`）在撤下 21 条后运行，用于复核 `check 0 new` 与文本仍 0 漂移。

## 5. IDB 回写卫生

`apply_annotations` 会把注解名/类型写回 IDB：本批 `byte_A01B00` 等曾被写回，导致导出层条目名/类型变化（`asc_*`→`byte_*`、`char`→`unsigned __int8`）。为保持生成文本逐字一致，其中 `byte_A01B00` 以 `evidence_level=use_site_majority` 钉住前缀型 `unsigned char`；其余 4 条撤注解后由导出层原样恢复。记录为 IDB 卫生债，建议后续卡的 apply 增加「注解→IDB」回滚清单。
