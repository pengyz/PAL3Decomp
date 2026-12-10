# 字面量伪全局判据与 11 条定性（#659 / #660）

生成时间：2026-12-10。工具：`tools/fake_literal_globals.py`（只读，扫 `original/PAL3.exe` + `data/annotations/globals.json`）。
产物：`data/status/fake_literal_globals.json`（全量 2419 条：string_head 400 / table_slice 62 / string_slice 19 / standalone 1938）。

## 1. 判据（可复跑）

对每个全局 VA 读 PE 文件 4 字节并分类：

1. **string_head**：VA 就是一条可 GBK/ASCII 解码、以 NUL 收尾的连续串的首字节；
2. **string_slice**：VA 落在这样的串内部（非串首）；
3. **table_slice**：VA 落在连续 dword 表中（0xFFFFFFFF/-1 重复、逐项 +1、浮点常量序列）；
4. **standalone**：以上都不是。

命令：

```
python3 tools/fake_literal_globals.py
python3 -c "d=open('original/PAL3.exe','rb').read();va=0x5d8864;print(d[va-0x400000:va-0x400000+24].decode('gbk','replace'))"
```

## 2. 卡面 11 条逐条定性

| VA | 名字 | 4 字节值 | 段 | 字节原文（前 24 字） | 判定 |
|---|---|---|---|---|---|
| `0x0056ab90` | 未注册 | `0xFFFFFFFF` | .rdata | （float 常量表：-1, 12.0, 12.0, 169.375…） | table_slice |
| `0x005bc6e0` | 未注册 | `0x626D6F43` | .data | `Combat data couldn't found` | string_head |
| `0x005cefa9` | `g_bRoleEquipDirty` | `0x55000001` | .data | （`01 00 00 55 49 5C…`，紧邻 `UI\GameMain…` 的结构前缀） | standalone（真实标志位，decomp 6 处读写） |
| `0x005d87fc` | 未注册 | `0xFFFFFFFF` | .data | （-1,-1,-1,1 的 int 表） | table_slice |
| `0x005d8800` | 未注册 | `0xFFFFFFFF` | .data | （-1,-1,1,'data' 的 int/串混合表） | table_slice |
| `0x005d8848` | `byte_5D8848` | `0xABBDD1D2` | .data | `已将当前镜头参数存盘为%d号` | string_head |
| `0x005d8864` | `ppUI` | `0xABBDD1D2` | .data | `已将人物位置、五灵法阵设置 存盘` | string_head |
| `0x005d8884` | `g_szCCBEditorStatusText` | `0xB7B6BDD5` | .data | `战斗自动` | string_head |
| `0x005d89a4` | `byte_5D89A4` | `0xA7D0DECE` | .data | `无效人物` | string_head |
| `0x005d8b6c` | `byte_5D8B6C` | `0x0000D5BF` | .data | `空` | string_head |
| `0x005de9e4` | `byte_5DE9E4` | `0xB7B6BDD5` | .data | `战斗系统虚拟线程数量超载` | string_head |

**订正卡面**：卡面把 `ppUI`/`g_szCCBEditorStatusText` 说成「串中段」，实测**都是串首**（值 `0xABBDD1D2`/`0xB7B6BDD5` 正是首 4 字节）。真正的「串中段」在本表 11 条里只有 `byte_5DE9E4` 相邻段等少数；全量扫描 string_slice 19 条。

## 3. `.rdata` 非 const 3 条

| VA | 名字 | 4 字节值 | 序列 | 判定 |
|---|---|---|---|---|
| `0x0056b884` | 未注册 | `0xAABC0011` | `0xAABC0011/12/13/14…` 逐项 +1 | table_slice，`.rdata` 只读 |
| `0x0056d5f0` | 未注册 | `0xAB0CAB00` | `0xAB0CAB00/01/02/03…` 逐项 +1 | table_slice，`.rdata` 只读 |
| `0x0056e148` | 未注册 | `0xAB00AB00` | `0xAB00AB00/01/02/03…` 逐项 +1 | table_slice，`.rdata` 只读 |

## 4. 为什么「删 globals 条目」在当前写域内做不到（阻断，需另卡）

管线是**注解 + 导出 + 生成器**三层，`globals.json` 只是注解层：

- `pipeline/gen/stages/emit_headers.py:5496`：注解 `type: skip/exclude` 只在名字**不在 forced 集合**时生效；
- `pipeline/gen/stages/emit_headers.py:5552` 起把 decomp 里出现、导出里缺失的 IDA 名**合成**为全局条目（`byte_C11748`、`off_5D8A3C` 等形），所以只要 `asm/pal3/decomp/*.json` 还引用 `byte_5D8848`，删注解条目后它会被重新合成并照旧发射；
- `.rdata` 初值由 `pipeline/gen/stages/emit_headers.py:5407` 的 `read_init_value()` 直接从 exe 读 4 字节并写成 `int`，与注解 type 无关；注解 type 覆盖又被限制在 `category: ptr_table` 或 `evidence_level: use_site_majority`（同文件 :5521-5538）。

结论：**要真正删掉/改 const，必须改生成器（`pipeline/gen/`）或改 decomp 引用形**，两者都不在 #659 写域。本卡写域内能做的是「判据工具化 + 逐条定性 + 注解证据留痕」。

## 5. 本卡已落（写域内）

- `tools/fake_literal_globals.py` + `data/status/fake_literal_globals.json`（判据可复跑，含全量结果）；
- `data/annotations/globals.json`：7 条已注解条目补 `fake_literal` 证据（5 条 skip + `g_szCCBEditorStatusText`/`g_bRoleEquipDirty`），不改 type、不改发射；
- 本 doc。

## 6. 门禁

- `python3 pipeline/cli.py check --no-write`：尾行 `0 new errors, 8 warnings — PASS`（注解仅加证据字段，未改语义）；
- `probe` 复用当日整树读数 `231/231 ok`（`generated_at 2026-12-10T15:32:24`），本卡不改生成树；
- `globals.cpp` 定义数未变（本卡未删条目；原因见 §4）。

## 7. 建议（不属本卡）

1. 生成器侧：`read_init_value` 对 `.rdata` 常量表按「表基址 + 元素类型/长度」建模为 `const int[]`/`const float[]`，对串首按 `char[]`/`const char[]`，对串中段直接不发全局、引用处改 `((char*)0xADDR)+off`；
2. decomp 侧：对这类引用做一次「串地址→父串+偏移」改写（可脚本化，需改 `asm/pal3/decomp` 或 stage4 转换）。

## 8. 返工实验（2026-12-10 20:0x，按 #659 thread seq5 改判）

lead seq5 订正判据：真实形态是**字符串起点被声明成数值标量**（非「串中段」）；`char[]`/`const char*` 是正确形态不在打击面。

### 8.1 起点判据与分桶（可复跑）

判据：`VA` 前一字节 = `0x00`，从 `VA` 起连续 GBK/ASCII 解码 ≥4 字节（`original/PAL3.exe`，VA−0x400000）。

命中 157 条，按注解上类型分桶：`char[N]/char[]` 32+ 条=正确数组（不动）；`char` 68、`unsigned int` 13、`int` 5 ⇒ **86 条「串首被当数值标量」**（与 seq5 的 77 条同量级）。

### 8.2 实验：批量 tombstone（已回滚，**不采用**）

做法：86 条 `globals.json` 改 `type:"skip"` + `deleted`（父串承接）+ `fake_literal.dish="string_head"`。

实测（`/tmp/cg659b.log`）：

```
S2 cpp: 230/231 ok | own-fail 1
pal3/src/Combat/CCBStageCam.cpp:2019 C2664
  'fopen' : cannot convert parameter 1 from 'int' to 'const char *'
```

根因：`skip` 删注解后，生成器对 forced 名从 IDA/复活路径合成 **`int` 形**（原为 `char` 标量），`fopen(byte_5Dxxxx)` 变成整型实参 ⇒ C2664。

### 8.3 结论与回滚

- 数据层批量 tombstone 在**无生成器支持**时会把 `char` 标量退化成 `int`，破坏编译（实测 231→230）⇒ 已**整批回滚**（`globals.json` 恢复 2409 条），保留本条作为「为什么不能只改数据」的证据。
- 真正删除/下沉需 #662 的三件事：`skip` 对 forced 生效（不再合成复活定义）、`parent_ref`（引用处发声前串+偏移，而非独立标量）、`.rdata` 强制 const（`emit_headers.py:5407` 直读初值写 `int` 的旁路）。
- 本卡交付保持：判据工具 + 11 条逐条定性（含订正）+ 7 条证据字段 + `.rdata` 3 条表；门禁回绿后重交。

### 8.4 回滚后门禁（实测）

- `apply→export`：`/tmp/ae659c.log` 末行 `export done`；
- `codegen all`：`/tmp/cg659c.log:334` `S2 cpp: 231/231 ok | own-fail 0`（probe_census `generated_at 2026-12-10T20:59:39`）；
- `check --no-write`：`/tmp/check659c.log:87` `0 new errors, 8 warnings — PASS`；
- 回归门 exit 1 的既有两条基线漂移（`CPKTableU.h` 蒸发、`_ns_udts.h 18→27`）与 20:08 前一致，非本卡引入。
