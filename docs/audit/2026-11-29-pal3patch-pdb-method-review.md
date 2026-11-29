# 复核：PAL3patch notes 里的 PDB 利用方案（方法与数据断言逐条对照）

> 范围：`thirdparty/PAL3patch/notes/`（107 文件，索引见 `data/status/pal3patch_notes_index_20261129.json`）。
> 本文件把 notes 里与 PDB 相关的内容按「方法/流程」「工具声明」「数据断言」三类全量摘出（共 **24 条**：8/8/8），
> 与我们 2026-11-29 的实测逐条对照；冲突项写两边数值与出处，并裁谁的证据更强。
> 只读交付：未改注解、未改 `data/pdb/`、未跑管线。

## §0 结论摘要

1. notes 的 PDB 用法大方向正确（PAL3A.PDB 是主线索、IDA 导入/结构体转 C++ 有效），但它写于 2016–2017 年，
   **今天我们的自写 PDB2 解析已经把「读」这一步做到不需要那套二手工具**：TPI 20,205 条逐条走通、
   函数 11,411 条与 XML 1:1、类/成员/枚举/参数/返回型全部有导出。
2. 最需要裁决的一句「PAL3A 与 PAL3 的 GBENGINE 几乎完全相同」——**按整二进制层面不成立**：
   `.text` 0x36fa76 vs 0x1685d0、887 对同名函数仅 14 对同址（1.6%）、两 exe 的 Rich 工具链签名集合也不同。
   但「GBENGINE.dll 这个模块与 PAL3A.exe 里的 GBENGINE 代码是否高度同源」**我们没测过，属待验**，不能一棍子打死。
3. 最值钱的增量不在「再装一个工具」，而在两件我们还没做的小事：
   **① cvdump 作独立 oracle 交叉校验我们的 PDB2 解析（低成本、高收益）；
   ② 解析 DBI module info / `.obj` 映射，把 11,411 个函数按翻译单元分组（notes 的 `.obj` 线索）**。
   `dbh enum` 的能力我们已有等价物（pub 9,433 条）；PDB Explorer 只适合抽样人工核对；BinDiff 导入风险高，建议只做小规模可行性验证。

## §1 三类分桶

### §1.1 方法/流程（8 条）

| # | 位置 | 原文（节选） | 今天的对应物 | 状态 |
|---|---|---|---|---|
| M1 | `pal3/notes20160711.txt:6` | 「PDB Explorer: 可以把 PDB 文件中的数据结构直接以 C/C++ 形式表示。（非常有用）」 | `tools/pdb/export_pdb2.py` 直接输出 class/members/enums（C++ 字段名+偏移） | 等效已做，无需 COM/DIA |
| M2 | `pal3/notes20160711.txt:11` | 「微软官方的 PDB 转储工具 …/cvdump/cvdump.exe」 | 未用；自写解析已能全量导出 | **可作独立 oracle（见 §3-1）** |
| M3 | `pal3/notes20160926.txt:25` | 「直接在 PDB 中查询对应的 `.obj` 文件，很有可能会找到有用的类信息」 | 未做；模块符号流已定位（328 条流含 proc 记录），`.obj` 名未取 | **可做（见 §3-2）** |
| M4 | `pal3/notes20160813.txt:17` | 「IDA Pro 可以通过 File->Load File->PDB File 导入调试符号」 | 未用；我们走自写解析 + XML 对账 | 不必要（等价信息已得） |
| M5 | `pal3/notes20170112.txt:1` | 「DebugInfosViewer：可以导出成 HTML … 处理后只有函数原型」 | 未用；导出件已有 11,411 函数原型（返回型+参数类型） | 等效已做 |
| M6 | `pal3/notes20170112.txt:10` | 「DBH … `dbh -v PAL3A.pdb enum > enum.txt`（看全局变量名与占用大小）」 | 未用 dbh；pub 符号 9,433 条已含全局名+地址，TPI 可给类型宽度 | 等效已有，可补「size→类型」匹配（§3-3） |
| M7 | `pal3a/notes20171013.txt:2` | 「用 File->Load File->Parse C Header 去导入 SDK 中的 d3d9.h」 | 未做（当前任务不涉及 D3D 结构体补全） | 待有需求再做 |
| M8 | `pal3/notes20170720.txt:42` + `pal3a/notes20170929.txt:20` | 「用新编译的 EXE 和 PDB 建立 IDB … 用 BinDiff 进行比较并导入符号」「导入参数 cow:0.90 si:0.90」 | 未做 | 高成本/高风险（§3-4） |

### §1.2 工具声明（8 条）

| # | 位置 | 原文（节选） | 核验结论 |
|---|---|---|---|
| T1 | `pal3/notes20160711.txt:6-9` | PDB Explorer 需 VC2005 运行库 + `regsvr32 msdia80.dll`（32 位） | 声明可用；但我们已有原生解析，**无新增信息**，且 COM 依赖重 |
| T2 | `pal3/notes20160711.txt:11` | 官方 cvdump.exe 仓库链接 | 可用性高（Windows 二进制，需 wine/Windows）；适合做 oracle |
| T3 | `pal3/notes20160813.txt:17` | IDA PDB File 导入 | IDA 版本受限（PDB2 老格式）；PAL3A.PDB 能导入 PAL3A，但要导入 PAL3/GBENGINE 属跨构建 |
| T4 | `pal3/notes20170112.txt:1-4` | DebugInfosViewer 导 functions.html + grep/sed 处理命令 | 声明成立；输出只是函数原型，我们已有 |
| T5 | `pal3/notes20170112.txt:5-11` | DBH＝dbghelp 包装；可看源码路径/行号、全局变量名+大小（**看不到类型**） | 「看不到类型」与我们的观察一致；类型可用 TPI 宽度补 |
| T6 | `pal3/notes20160729.txt:14` | WinAPIOverride：Debug Infos Viewer 看 PDB 函数名+地址 | 声明成立；功能与 T4/T5 重叠 |
| T7 | `pal3/notes20160715.txt:1-3` | IDA 的 bindiff 插件（zynamics 链接） | 插件古老，现代 IDA 需 BinDiff 独立版；可行性待小规模验证 |
| T8 | `pal3a/notes20171013.txt:2` | File→Load File→Parse C Header 导 d3d9.h | 声明成立；只解决 D3D 结构体，不解决 GBENGINE 结构体 |

### §1.3 数据断言（8 条）

| # | 位置 | 原文（节选） | 我们的实测 | 三态 |
|---|---|---|---|---|
| A1 | `pal3/notes20160711.txt:3-4` | 「问情篇附带了 …PAL3A.PDB（哇，一份大礼诶）…很多数据结构的内容可以直接从调试符号中提取」 | 已提取：类 1,060（不含 fwdref 去重后）、数据成员 8,520、枚举 350/值 2,773、函数 11,411 | **一致** |
| A2 | `pal3/notes20160711.txt:5` | 「由于版本不同，可能有些细微的差别，在逆向的时候要小心留意」 | 887 对同名函数仅 14 对同址（1.6%）；`.text` 0x36fa76 vs 0x1685d0 | **印证**（差别不是「细微」，见 A3） |
| A3 | `pal3/notes20160813.txt:18` | 「由于 PAL3A 与 PAL3 的 GBENGINE 几乎完全相同，所以决定把 PAL3A.PDB 导入到 GBENGINE.DLL 的数据库中」 | 整包：`.text` 2.3×；887 对同名仅 14 对同址；Rich 集合三者不同（§2） | **冲突**（整二进制层面）；GBENGINE.dll 模块层面**待验** |
| A4 | `pal3/notes20160924.txt:8` | 「由于 PAL3 到 PAL3A 的游戏内容有变化，从 PDB 中只能得出部分含义」 | 与 A2/A3 同向：跨构建地址不可直接对号；`0x41c710` 在 PDB=PAL3A `vert<float>::texture`、在注解=PAL3 `ProcessKeyboard` | **印证** |
| A5 | `pal3/notes20161115.txt:7` | 「PDB 中有很多函数，在 PAL3 中没有出现，应该是这些函数被实现了但是没有用到，链接时优化掉了」 | PDB 11,411 函数；PAL3 函数总数我们只有 XML 11,412（PAL3A 侧），未直接统计 PAL3 函数集 | **不矛盾 / 待验**（「链接优化」只是一家解释） |
| A6 | `pal3/notes20170116.txt:3` | 「PAL3A 代码中把属于仙三的小游戏的代码删去了，因此 PDB 中没有这两个游戏所涉及到的类」 | `grep -c 'UIEncampment\|UISkee' data/pdb/pdb_v2_export.json` = 0；注解目录同样 0 | **印证** |
| A7 | `pal3/notes20170529.txt:9` | 「当铺代码 … PDB 中没有相关数据结构信息」 | 未单独核（需按「当铺」类名逐个 grep） | **待验** |
| A8 | `pal3a/notes.txt:15` | 「PAL3A.pdb 的中的内容几乎可以拿来直接使用了」 | 同 A3：读结构/函数原型可以，**按地址对号不行**（887/14） | **冲突**（作为「直接使用」的断言） |

## §2 与四条硬结论的逐条裁决

| 我们的定谳 | notes 对应说法（原文） | 裁决 | 谁的证据更强 |
|---|---|---|---|
| 函数 **11,411** 条与 XML 11,411 地址 1:1 | 「PDB 中有很多函数」（`notes20161115.txt:7`）；「几乎可以拿来直接使用」（`pal3a/notes.txt:15`） | 「有很多函数」=**印证**；「直接使用」=**冲突** | 我们的：可复现（proc 记录 11,414→唯一 11,411，双向差集 0）；notes 是经验判断 |
| `LF_BITFIELD` 计数 **0**（TPI 20,205 条） | notes 未提位域 | **不矛盾**（notes 没声称有位域） | 我们：TPI 直方图可复跑 |
| TPI **无 typedef/alias** | notes 未提 typedef | **不矛盾**（notes 的 typedef 来自头文件而非 PDB） | 我们：13 种 leaf 直方图，无 alias leaf |
| **887 对同名仅 14 对同址（1.6%）** | 「GBENGINE 几乎完全相同」（`notes20160813.txt:18`）；「只能得出部分含义」（`notes20160924.txt:8`） | 「几乎完全相同」=**冲突**（整包）；「只能部分」=**印证** | 我们：`.text` 尺寸、同址率、Rich 集合三路实测；notes 只有一句判断 |

**裁决（不和稀泥）**：两句 notes 说的不是同一层——「几乎完全相同」指 **GBENGINE 这个引擎模块**（当年把 PDB 导入 GBENGINE.DLL），
「只能部分」指**游戏内容/地址空间**。按我们能测的整二进制层面，我们的证据（尺寸差 2.3×、同址率 1.6%、工具链签名不同）更强，
**不能把 PAL3A 的符号按地址直接搬到 PAL3**；GBENGINE.dll 模块级同源率仍待一次函数级抽样验证（§3-5）。

## §3 可执行增量（notes 提到、我们没做）

| # | 增量 | 前置条件 | 预期收益 | 风险 | 建议 |
|---|---|---|---|---|---|
| 1 | **cvdump 作 oracle**：对同一 PAL3A.PDB 跑官方 cvdump，抽取 TPI 记录数/类数/函数数/枚举值，与我们的导出件比对 | Windows 或 wine（cvdump.exe 来自 microsoft-pdb 仓库） | 独立验证 PDB2 解析无系统性错读（我们现在只有 XML 一个对照源，而 XML 是派生件） | 低（只读、脱机） | **做**（半天量级，最高性价比） |
| 2 | **`.obj` 模块映射**：解析 DBI module info/filinf，把 11,411 函数按翻译单元分组，输出 `obj → 函数列表` | 需补 DBI module list/filinf 解析（我们已会读 module 符号流，缺模块名帧；今天扫 S_OBJNAME 记录 0 命中，说明 PDB2 的模块名在 DBI 段而非符号流） | 类归属线索（同一 `.obj` 内的类通常同源）、逆向分组、补「同名不同类」的判据 | 低（只读） | **做**（低成本试一次；拿不到就止损） |
| 3 | **全局名+尺寸→类型匹配**：用我们的 pub 9,433 条（名+地址）+ TPI 类型宽度，做「符号大小 ↔ 类型大小」匹配，猜全局变量类型 | 需要全局符号的大小（pub 只有地址；PDB2 的 data 记录可试） | 补注解里无类型的全局变量、给命名提供类型约束 | 中（尺寸匹配可能多解，必须标 B 级证据） | **做小范围试点**（不必装 dbh） |
| 4 | **PDB Explorer 结构化视图**：用 DIA/COM 把类导出成 C++ 头文件，人工对读 | VC2005 运行库 + msdia80 注册（32 位） | 交叉核对成员顺序/数量（我们 8,520 vs XML 7,779 差 741） | 中（COM 注册/位数坑；只适合人工） | **只做抽样核对，不纳入自动链路** |
| 5 | **BinDiff 符号导入**：按 notes 用「同编译器同选项重编 PAL3 → 建 IDB → BinDiff → 导入符号」 | 需确认 PAL3 编译器（notes 称 VC6 SP6（`pal3a/notes20170929.txt:2`），我们用 SP0；需先验证）+ 脱壳 IDB + BinDiff 许可 | 能给出跨构建函数对应关系（比 887/14 更全） | 高（跨构建、IDB 污染、不可复现；相似度 notes 自报 0.66/0.42） | **先做 1 个模块的可行性验证**，不作为注解证据来源 |

## §4 notes 结论偏差清单（使用时注意）

1. **「几乎完全相同」不可外推**：它成立（如果成立）的范围是 GBENGINE 模块，不是整 exe；我们的数字是整包口径。
2. **「PDB 内容几乎可直接用」不成立**：结构/函数原型可以，地址/成员偏移必须按 PAL3 侧重新取证（887/14）。
3. **「VC6 SP6」未经我们证实**：`original/PAL3.exe`、`PAL3A.exe`、`gbengine.dll`、我方 `build/gbengine/gbengine.dll` 的 Rich 集合互不相同（§5），
   但不能仅凭 raw product/build id 断言 SP 版本，需要映射表或编译对照实验。
4. **旧工具链（DIA/DBH/BinDiff）只作交叉校验**：今天的导出链路已经自包含，引入旧工具的收益主要是「独立 oracle」，不是「补数据」。

## §5 Rich header 实测（工具链签名，原始 PE 直读）

| 文件 | Rich 条目数 | product/build（去重后） |
|---|---|---|
| `original/PAL3.exe` | 12 | product 54582：45233/45339/45489/45506/45511/45520/45524/45531/45532/45535 |
| `original/PAL3A.exe` | 13 | product 52190：43607/43805/43862/43983/43984/43985/43988/43991/43997/44030 |
| `original/gbengine.dll` | 14 | product 54866：23854/23855/23938/23956/23987/23988/23993/23994/23998/24015/24046 |
| `build/gbengine/gbengine.dll`（我方重建） | 15 | product 40852：17186/17258/17286/17302/17317/17318/17319/17322/17325/17326/17373 |

⇒ 四个 PE 的编译器/库签名集合**没有两两相同**；「PAL3 与 PAL3A 同工具链」不能用 Rich 直接证明（也不足以否定），需映射表或对照编译。

## §6 复现与边界

- 复核命令（只读）：
  ```
  grep -rniE "pdb|cvdump|dbh|binDiff|\.obj" thirdparty/PAL3patch/notes
  python3 -c "import json;d=json.load(open('data/status/pdb_real_vs_xml_20261129.json'));print(d['dims'])"
  grep -c 'UIEncampment\|UISkee' data/pdb/pdb_v2_export.json
  ```
- 本卡不改 `data/annotations/`、`original/`、`data/pdb/pdb_v2_export.json`、`tools/pdb/`；不跑管线。
- 抽样回读：§1 各条均可按 `文件:行` 回原文逐字核对；A6 的 grep 结果为 0。

## §7 git status 交集

见提交说明（本卡只新增本文件；工作树其他 M/?? 属其他卡）。
