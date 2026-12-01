# 整数数组全局初始化截断：只读普查与修复规格

## 1. 结论（先给数）

`pal3/src/globals.cpp`（2026-11-30 18:08 快照，sha256 见 §2）里，**数组声明且初始化列表只含 1 个元素**的条目共 **99 条**：

| 口径 | 条数 |
|---|---|
| 全表：数组声明且初始化只写 1 个元素 | **99** |
| ├ `int` 族（int/DWORD/LONG/UINT/BOOL） | **34** |
| ├ `float` | **2** |
| ├ `char`/`CHAR`/`unsigned __int8`（字符串路径，不走本修复） | **60** |
| └ 指针（`gbSound2DNode*`×2、`void*`×1，不在修复范围） | **3** |
| **本修复口径内（int+float）** | **36** |
| 全表三态：`截断` / `一致` / `无法判定` | **21 / 0 / 78** |
| **口径内三态：`截断` / `一致` / `无法判定`** | **20 / 0 / 16** |

⇒ 口径内 **36 条中已证丢值 20 条（56%）**，16 条不是“没问题”，而是现有输入源读不出；全表的 21 条截断里另有 1 条（`g_pfnUpdateFuncs`）属指针族，已从口径内剔除。

## 2. 判据与复跑

```bash
# 快照（此后 #212 的 codegen 会重写 globals.cpp，必须用快照）
cp pal3/src/globals.cpp /tmp/c209/globals_snapshot_1808.cpp
sha256sum /tmp/c209/globals_snapshot_1808.cpp   # 53a89b30…（见 JSON source.sha256）

# 单元素数组初始化条目
grep -cE '\[[0-9]+\] = \{[^,}]*\};' /tmp/c209/globals_snapshot_1808.cpp
# → 99
```

`.data` 读法：`off = VA - 0x400000`（PE 三节 `PointerToRawData == VirtualAddress` 已实测，三节一致）；`VA >= 0xBF0000` 视为 BSS、不可读。
元素宽度按类型：`int/DWORD/LONG/UINT/BOOL=4`、`short/WORD=2`、`char/BYTE=1`、`float=4`、`double=8`。

逐条数据见 `data/status/array_init_census_20261203.json` 的 `rows[99]`，每行含 `va/name/N/init/width/vals[0..N-1]/status/why`。

## 3. 三态样例（21 条截断里的可复现条目）

| 名称 | VA | N | 生成值 | .data 实读前几个元素 | 证 |
|---|---|---|---|---|---|
| `g_CBUICommandIdTable` | `0x56b220` | 3 | `{194}` | `0xC2, 0xC3, 0xC4` = `194,195,196` | 后 2 个元素非零 |
| `g_fHeuristicScale` | `0x56a5e0` | 8 | `{1.0f}` | `1.0, 1.0, 1.5, 1.25, 1.0, 1.0, …` | 后 6 个元素非零 |
| `g_nStatePanelT` | `0x56fcd8` | 4 | `{491}` | `0x1EB ×4`（全 491） | 后 3 个元素非零 |
| `g_nStatePanelL` | `0x56fcc8` | 4 | `{0}` | `0x0, 0xCF, 0x193, 0x258` = `0,207,403,600` | 首元素 0、后 3 个非零 |
| `g_pfnUpdateFuncs`（指针族，非本修复范围） | `0x58618c` | 5 | `{0}` | `49, 48, 50, 0, 49`（字节串 `"102\0102"` 被当 int[]） | 非零 |

**无法判定 78 条**的原因分布（JSON `rows[].why` 可逐条复算）：

- `BSS/越界` **75** 条：VA 落在 `0x8AC5D8`、`0xA00002`、`0xA00109`… 等 BSS 区（`>= 0xBF0000` 规则之外，`off+N*w > len(exe)` 也会命中），文件里没有初始化字节；
- `no globals.json entry` **3** 条：`a1`、`byte_8AC5D8` 等名字在 `globals.json` 里找不到同名的 VA 条目（生成器给的名字与注解键不同名）。

## 4. 修复规格草案（只写不落代码）

1. **落点**：`pipeline/gen/stages/emit_headers.py: _read_init_value`（实测 `:5502`，调用点 `:5770`）。当前 int 族命中「4-byte integer types」分支，只 `unpack_from('<I')` 一次 ⇒ 只写首元素。
2. **按 [N] 逐元素读**：从类型尾部解析 `[N]`，按元素宽度连续读 N 个；输出 `{v0, v1, …}`。
3. **尾部连续 0 不补**：去掉末尾连续的 0 元素（`{194,195,196}` 原样；`{491,491,491,491}` → `{491}`；`{0,207,403,600}` 首元素 0 但尾部非零 ⇒ 原样全写，**不能**因为首元素 0 就输出 `{}`）。
4. **全 0 数组**：输出 `{0}`（C 语法需要至少一个初始化项），不得输出 `{}`。
5. **char/uchar 数组不走此路径**：保持现有字符串读取（`char[256]` 是字符串，不是整数数组）；`unsigned char[N]` 目前按“1 字节标量”处理，属另一族问题，不在本规格。
6. **边界**：`N > 256` 拒绝（返回 None，保持现状）；越界/BSS 返回 None（现状）。
7. **单测**（由 #209 落地时新增）：`int[3]={194,195,196}`、`int[4]={7,0,0,0}`→`{7}`、`int[3]` 全 0→`{0}`、`short[4]={1,2,0,0}`→`{1,2}`、`char[8]="abc"` 仍返回 `"abc"`。

## 5. 与旧口径的关系

- 旧“97 处”是把「99 − float 2」当成了 int 族；按真实类型只有 **int 34**，99 里还含 char 60、指针 3。本修复口径 = int+float = **36**。
- 旧“34/136”是 `globals.json` 的数组型统计（不同分母：按注解而非按生成文件），本表分母是 `globals.cpp` 实际单元素初始化条目，两者不可直接相加/替换。
- 旧“截断 0 / 无法判定 34”是只抽 int 且未做 `.data` 逐元素比对时的结果；本次逐条读 `.data` 后 **截断 21** 才是实测值。

## 6. 零落地声明

本卡只写两份文件（本 doc + `data/status/array_init_census_20261203.json`）；未改 `pipeline/gen/**`、未改 `pal3/src`、未跑 `apply/export/codegen/probe/match`、未动任何 baseline。代码修复由 #209 落地。

## 7. #217 落地记录（代码步）

- **改动**：`pipeline/gen/stages/emit_headers.py` 新增 `_read_init_array(addr, base_type, n, exe_data)`（`:5506`），并在数组分支（`:5841`）接入：
  - 元素宽度按类型：`int/DWORD` 4B、`float` `<f>`、`short` 2B、`double` 8B；
  - 尾部连续 0 裁掉；全 0 返回 `None`（上层保留 `{0}`）；`char`/`unsigned char`/指针族不命中，走原路径。
- **单测**：`tests/test_emit_headers_array_init.py` 9 条，`pytest -q` → `9 passed`。
- **生成 diff**：`codegen all --skip-probe` RC=0 后，`pal3/src/globals.cpp` 改前/改后 **恰好 20 行**（全部 in-scope），例如：
  ```
  float g_fHeuristicScale[8] = {1.0f,1.0f,1.5f,1.25f,1.0f,1.0f,1.0f,1.0f};
  int   g_CBUICommandIdTable[3] = {194,195,196};
  int   g_nStatePanelL[4] = {0,207,403,600};
  ```
  `char` 60 条与指针 3 条零变化。
- **check**：`0 new errors + 22 frozen(advisory), 113 warnings — PASS`。


### 7.1 in-scope 20 条清单（`#216` census 的 `int`/`float` × `截断`）

| # | VA | name | N | 现 init | .data 逐元素 |
|---|---|---|---|---|---|
| 1 | `0x56A5E0` | `g_fHeuristicScale` | 8 | `1.0f` | 1.0, 1.0, 1.5, 1.25, 1.0, 1.0, 1.0, 1.0 |
| 2 | `0x56B220` | `g_CBUICommandIdTable` | 3 | `194` | 0xc2, 0xc3, 0xc4 |
| 3 | `0x56FCC8` | `g_nStatePanelL` | 4 | `0` | 0x0, 0xcf, 0x193, 0x258 |
| 4 | `0x56FCD8` | `g_nStatePanelT` | 4 | `491` | 0x1eb, 0x1eb, 0x1eb, 0x1eb |
| 5 | `0x570080` | `g_nItemTypeBase` | 4 | `16` | 0x10, 0x11, 0x12, 0x13 |
| 6 | `0x570090` | `g_nSkillTabIDs` | 4 | `32` | 0x20, 0x21, 0x22, 0x23 |
| 7 | `0x5700A0` | `g_nMagicTabIDs` | 4 | `48` | 0x30, 0x31, 0x32, 0x33 |
| 8 | `0x5700B0` | `g_nItemTabIDs` | 4 | `64` | 0x40, 0x41, 0x42, 0x43 |
| 9 | `0x5700C0` | `g_nItemIDs_69` | 5 | `69` | 0x45, 0x46, 0x47, 0x48, 0x49 |
| 10 | `0x5700D4` | `g_nSkillItemIDTable` | 25 | `74` | 0x4a, 0x4b, 0x4c, 0x4d, 0x4e, 0x50, 0x51, 0x52, 0x53, 0x54, 0x55, 0x56, 0x57, 0x58, 0x59, 0x80, 0x81, 0x82, 0x90, 0x91, 0x92, 0x93, 0x94, 0x95, 0xa0 |
| 11 | `0x570138` | `g_nPropIDs_208` | 5 | `208` | 0xd0, 0xd1, 0xd2, 0xd3, 0xd4 |
| 12 | `0x57014C` | `g_nPropIDs_241` | 11 | `241` | 0xf1, 0xf2, 0xf3, 0xf4, 0xf5, 0x111, 0x112, 0x113, 0x114, 0x115, 0x116 |
| 13 | `0x570178` | `g_nStatePanelL_dup` | 4 | `0` | 0x0, 0xcf, 0x193, 0x258 |
| 14 | `0x570188` | `g_nStatePanelT_dup` | 4 | `491` | 0x1eb, 0x1eb, 0x1eb, 0x1eb |
| 15 | `0x570198` | `g_nSpriteSize_64` | 5 | `64` | 0x40, 0x40, 0x40, 0x40, 0x40 |
| 16 | `0x5701AC` | `g_nSpriteSize_82` | 5 | `82` | 0x52, 0x52, 0x52, 0x52, 0x52 |
| 17 | `0x5701C0` | `g_nSpriteSize_20` | 5 | `20` | 0x14, 0x14, 0x14, 0x14, 0x14 |
| 18 | `0x5701D4` | `g_nUnkDataTable` | 30 | `32` | 0x20, 0x20, 0x20, 0x20, 0x20, 0x5dfbc8, 0x5dfba4, 0x5dfb80, 0x5dfb5c, 0x5dfbc8, 0x5dfb38, 0x5dfb14, 0x5dfaf0, 0x5dfacc, 0x5dfaa8, 0x5dfa84, 0x5dfbc8, 0x5dfa60, 0x5dfa3c, 0x5dfa18, 0x5df9f8, 0x5df9d4, 0x5df9b8, 0x5df99c, 0x5df980, 0x5df964, 0x5df940, 0x5df928, 0x5df910, 0x5df8f0 |
| 19 | `0x57024C` | `g_nUnkTable_24C` | 7 | `0` | 0x0, 0x68, 0x2e, 0x88, 0x41, 0x9c, 0x68 |
| 20 | `0x570268` | `g_nUnkTable_268` | 7 | `0` | 0x0, 0xbc, 0x94, 0x57, 0x57, 0x94, 0x83 |

取数命令：`python3 -c "from pathlib import Path;b=Path('original/PAL3.exe').read_bytes();print(b[0x56b220-0x400000:0x56b220-0x400000+12].hex(' '))"`（file_off = VA − 0x400000）。
## 8. 本轮树 P0（阻断 census/match 读数）

`codegen` 产出的 `pal3/src/free_functions.h` 中，有 **439** 条形如 `void <类名>(<类名> *_this);` 的自由函数声明：

```
grep -cE '^void [A-Za-z_0-9]+\([A-Za-z_0-9]+ \*_this' pal3/src/free_functions.h  -> 439
:69   class IID;      :179 class __m64;      :208 void AStarPathFinder(AStarPathFinder *_this);
```

根因：类自有方法被路由到自由函数通道。例：`AStarPathFinder` 在 `asm/pal3/ida_structs.json` 中是类（size 24），其真 ctor `0x00401000`（体 `push esi; mov esi,ecx; mov [esi],stru_56A600`）却被发成自由函数。

这是**删副本之后暴露出来的既有错误路由**，不是 #212 引入的退化，也不是本卡 20 行数组初值改动造成的。修好之前 `probe` 的 `ok 10/202`、`fail_imported_only 188` 没有判别力，故 census/match 两道门暂缺，等 #223 关闭后一次补齐。

## 9. 当前状态

- 补丁与单测已落，生成 diff 与 `check` 已有；
- `census ok 不降 / 总错误不增 / match L1 不低于改前 / rebaseline null` **待 #223 修树后补测**；
- 快照存 `/tmp/c217/`：`emit_headers_patched.py`、`globals_before.cpp`、`globals_after.cpp`、`globals.diff`、`probe.log`、测试文件。
