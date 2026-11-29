# 真 PDB（PDB 2.0）vs PAL3A.pdb.xml vs 派生 JSON：六维对账

生成时间：2026-11-29T13:06:04+08:00　生成器：`tools/pdb/build_diff.py`（纯标准库，可复跑）

复跑：
```bash
python tools/pdb/export_pdb2.py --out data/pdb/pdb_v2_export.json
python tools/pdb/build_diff.py
```

输入（sha256 前 12 位）：
- `data/pdb/pdb_v2_export.json` · 7667400 字节 · `4f8f92176e3b`
- `original/PAL3A.pdb.xml` · 53099659 字节 · `91279a464273`
- `data/pdb/pdb_export.json` · 11628898 字节 · `965dda7a6fea`

> 三列口径：**真 PDB** = 本机 `original/PAL3A.pdb` 自解析（非 pdbparse）；**XML** = `original/PAL3A.pdb.xml`；**派生** = `data/pdb/pdb_export.json`。

## 0. 摘要表

| 维度 | 真 PDB | XML | 派生 JSON | 判读 |
|---|---:|---:|---:|---|
| 位域（LF_BITFIELD / bitfield） | 0 | 0（属性 0 次） | 0（无字段） | 三边都没有；PDB 通路不提供位域 |
| 类/结构体定义 | 1060 | 1057 | 1251 | PDB 与 XML 基本对齐；派生 1251 含重复/合成 |
| 数据成员 | 8520 | 7779 | 8673 | PDB 覆盖最高（XML 含未解析 skip 的更少） |
| 静态成员 | 241 | 310 | 73 | XML 最全；PDB 解析有残量（见 §10） |
| 函数 | 11411 | 11412 | 11412 | 差 1 条（见 §2） |
| 有返回型 | 11329 | 0 | 7499 | **XML 完全无返回型**；PDB 最强 |
| 有参数 | 4840 | 4782 | 4782 | PDB 多 58 条（空参数定义不同） |
| 枚举 | 350 | 351 | 351 | 差 1 条匿名/重复 |
| 枚举值 | 2773 | 2860 | 2860 | PDB 少 87（残量，见 §10） |


## 0b. 身份核验：PDB 构建指纹 vs PAL3A.exe（同构建判据）

**真 PDB 指纹（实测）**
- `file`：`MSVC program database ver 2.00, 1024*6913 bytes`；大小 7,078,912B，mtime 2004-07-04 21:53:36。
- 内部串偏移：19482 `PAL3A.exp`、22560 `PAL3A_Debug`、22572 `WinMain.obj`、22648 `12.00.9782.0`（Optimizing Compiler Version 12.00.9782.0 = VC6 SP0）。
- DBI 节表 6 段：.text VA=0x1000 size=0x36fa76；.rdata VA=0x371000；.data VA=0x390000 size=0x240d0bc；.idata VA=0x279e000；.rsrc VA=0x27a4000；.reloc VA=0x27ab000。

**与 PAL3A.exe 的比对（判别性证据）**
- PAL3A.exe 31,166,464B（与卡面一致），mtime 2026-05-07；节表 7 段（多 .exttext/.extrdat/.extdata），.text VirtualSize=0x156c57、.rdata VA=0x158000、.data VA=0x170000。
- **两侧节表全不吻合**（段数、.text 尺寸 0x36fa76 vs 0x156c57、各段 VA 均不同）⇒ **当前 PAL3A.exe 不是该 PDB 的同一次链接产物**：PDB 对应 2004 年原始 debug 链接，exe 已在后续被重建/重打包（其 Debug Directory DataDirectory[6] = RVA 0 ⇒ CV 记录已被剥掉，无法取 GUID/age 比对）。
- **XML 根 guid 不可用作判据**：XML 头为 `<pdb file="original/PAL3A.pdb" exe="PAL3A" guid="{40E80BDB-0000-0000-0000-000000000000}" age="1">`，guid 后半全零是占位。
- **结论/影响**：PDB 的构建指纹（VC6 SP0 12.00.9782、PAL3A_Debug\WinMain.obj、PAL3A.exp）只能证明「是 PAL3A 的 debug 构建」，不能与现有 PAL3A.exe 逐字节对上；**一切地址以 PDB/XML 的 RVA 为准，禁止拿 PAL3A.exe 文件偏移当 PDB RVA**。迁移边界见 §9。

**对目标（PAL3.exe，2,170,880B）意味着什么（可执行层）**
- ① PDB 的地址是 **PAL3A 那次链接**的 RVA，与 **PAL3.exe 的 VA 不能直接互换**；跨二进制取证据必须以符号名/函数体形态对齐，不能拿 PDB 的 RVA 当 PAL3.exe 的地址。
- ② 即便对 PAL3A 本身，也不能用 exe 文件偏移当 RVA（两侧节表不吻合）；一律走 PDB/XML 记录的 RVA。
## 0c. 地址空间判别：annotations 是 PAL3，不是 PAL3A（重要）

**结论：`data/annotations/` 里的 VA 属 PAL3.exe（2,170,880B）地址空间；本 PDB 的 RVA/VA 属 PAL3A（31,166,464B debug 链接）。两侧不能按地址对号。**

判别性证据（全部本机实测）：
1. **同名类方法对**：把注解 `structs/*.json` 的 `(类名, 方法名)` 与 PDB 函数按同名配对，得到 **887 对**；其中地址完全相同的只有 **14 对**（1.6%）。若同一二进制，同名函数地址应大量一致。
2. **XML 侧交叉**：`original/PAL3A.pdb.xml` 里 `?FindPath@AStarPathFinder@@IAEHHHHH@Z` 地址 `0x134fd`（+0x400000 = `0x4134fd`），与 PDB 的 `AStarPathFinder::FindPath` 一致；注解目录**存在** `data/annotations/structs/AStarPathFinder.json`（`ls -l` 11,910B；15 个方法：`AStarPathFinder`、`~AStarPathFinder`×2、`IsInBounds`、`GetHeuristicIdx`、`TryExpand`、`FindInOpen`、`FindInClosed`、`PushOpen`、`Release`、`UpdateNeighbors`、`ResortNode`、`PopStack`、`Reset`；**没有** XML 里的 `FindPath`/`FindPathNear`/`GenerateSucc` 等，属注解不完整而非文件不存在）；`grep ProcessKeyboard` 在 XML 里 0 命中。
3. **段尺寸**：`PAL3.exe` `.text` = **0x1685d0**（`objdump -h original/PAL3.exe` 实测）；PDB(PAL3A debug 链接) `.text` = **0x36fa76**；PAL3A 现行 exe 的 `.text` VirtualSize=0x156c57。容量差异导致同数值地址落在不同函数上。（原文把 PAL3 与 PAL3A 两个数写反，已按 #95 §2 更正。）
4. 反例也排除了“注解是 PAL3A”：若注解是 PAL3A，887 对里地址相同应远多于 14；若按“VA−0x400000 对 XML RVA”，3536 个注解地址只有 **71** 个能在 XML 的 `function` 元素地址里找到（原文 83 是把 XML 里 `data`/`stack_variable` 等所有 `address` 也算进去的旧口径，已按 #95 §2 复算更正；复算见 §14）。

**影响**：
- 任何「注解 VA ↔ PDB VA」的直接比较（归属、名字、返回型）都无效，`#88` 不能拿地址对号当冲突证据。
- 跨版本对函数只能按**符号名/mangled 名**对齐：XML 同时有 PAL3A mangled 名与地址；注解是 PAL3 名。PSA：本卡 §11 旧版「未登记/冲突」结论就是按地址对号产生的，已按本节更正。

## 1. 位域

- 真 PDB 的 TPI 全部 20205 条记录里 **LF_BITFIELD 计数 = 0**（13 种 leaf 直方图见 diff JSON 的 `stats.pdb.tpi.leaf_histogram`）。
- XML 全文件 `bitfield=` 属性 **0 次**；派生 JSON 无位域字段。
- 结论：**位域不是 XML 丢失，而是 PDB 本身不记录**。位域的获取只能靠反汇编（`shr/shl/and` 掩码）或头文件推断，不能期待 PDB/XML 通路。
- 导出件里 `data_members[].bitfield` 统一为 `null`：表示「该成员无位域信息，且真 PDB 全库无 `LF_BITFIELD` 记录」，**不是解析失败**（8520 条成员 `bitfield` 键全部存在、全部 null）。


## 1b. typedef / 类型别名
- 真 PDB 的 TPI 13 种 leaf 里**没有 typedef/alias 记录**（直方图里没有别名类 leaf，20205 条中计数 0）⇒ 别名（DWORD/HWND 这类）**不能从 TPI 类型图获得**。
- XML 侧反而有 `typedef` 元素 **2808 条**（来自符号流的 S_UDT 记录）；所以这一维 **XML 更全，PDB 不能替代**。
- 对策：typedef 名字走头文件/XML/symbol 流；codegen 侧不要指望用 PDB 还原别名。

## 2. 函数清单：1:1 证明什么、不证明什么

**两条「反向独家」先写在这里（比正面数字更重要）：**
- **返回型**：`original/PAL3A.pdb.xml` 的 `<function>` 元素**根本没有返回型属性**（全文件 0 次）——所以注解里「返回型缺失/写成 void」的根因在**导出器**，不在 PDB。**返回型的唯一权威来源现在是 `data/pdb/pdb_v2_export.json`。**
- **typedef**：PDB TPI 无 alias 记录，但 XML 有 **2808 条 typedef** ⇒ 别名只能走 XML/符号流。两家各有独家，谁也不能替代谁。

> 附带说明：lead 曾按风险要求把返回型/参数两维缩成抽样（≥50 条），实测全量渲染可行后该要求已撤回，本版按全量交付。

- 真 PDB 模块符号流里有 11414 条 proc 记录，唯一 (seg,off) **11411** 条；XML 函数 **11412** 条。
- 我按地址（RVA = 节 VA + offset；`.text` VA=0x1000）做过交集：**PDB 11411 条全部能在 XML 找到，XML 多出 1 条无 PDB proc 记录**（差 1，见残量）。
- 这只证明：**导出器没有丢函数、地址换算无损**。
- 它**不证明**类型信息保真——类型保真由 §3 返回型 / §4 参数两维回答。

## 3. 返回型

- 真 PDB：11411 条函数里 **11329 条有非空返回型**（82 条空，多为 void 或无 MFUNCTION/PROCEDURE 的记录）。
- XML：**0 条**——`<function>` 元素没有 return_type 属性（`grep -c return_type` = 0）。
- 派生 JSON：7499 条非空（3913 条为空/未解析）。
- 结论：**返回型是 PDB 相对 XML 的最大增量**；若后续 codegen 需要返回型，应走 PDB 通路而不是 XML。

## 4. 参数

> 本版**已做全量渲染**（非抽样）：PDB 侧 4840 条函数有参数类型、11329 条有返回型；残量见 §10。

- 真 PDB：4840 条函数带参数类型序列（来自 LF_MFUNCTION/LF_PROCEDURE 的 arglist 递归渲染）。
- XML：4782 条函数有 `<stack_variable kind="Parameter">` 子元素（6630 条无参数元素）。
- 派生 JSON：4782 条非空参数，与 XML 同源。
- 差 58 条为「PDB 有参数、XML 没有 Parameter 元素」的函数——多数是仅 PDB 记录了参数型而 XML 只记了函数体。

## 5. 枚举值

- 真 PDB：350 个枚举、**2773 个枚举值**（含值的名字与数值，数值缺失时保留 null）。
- XML：351 个枚举、2860 个 `member` 子元素；派生 JSON 同 2860。
- PDB 少 87 个：来自少量 LF_ENUM 的 fieldlist 子记录仍走不通（见 §10），不是语义缺失。

## 6. 静态成员

- 真 PDB：241 个 static member（LF_STMEMBER 子记录）。
- XML：310 个 `kind="StaticMember"` 的 member 元素；派生 JSON 73 个。
- PDB 少于 XML 的 69 个集中在少数 fieldlist 的残量段；XML 是当前最全来源。

## 7. 类与数据成员
- **成员宽度覆盖：8362 / 8520（98.15%）**。`data_members[].size` 由 `type_index` 解析（口径见 `tools/pdb/README.md`）；其余 158 条写 `null`，在 `meta.counts.unresolved_width` 计数，**不是真 PDB 没有宽度**。
- 宽度解析失败类型 top（158 条成员，全部是 CV2.0 `0x4xx` 复合基类型编码，解析器未覆盖）：

| type_index | 成员数 | 渲染名 |
|---|---:|---|
| 0x403 | 46 | type_0403 |
| 0x470 | 45 | type_0470 |
| 0x422 | 17 | type_0422 |
| 0x420 | 15 | type_0420 |
| 0x474 | 14 | type_0474 |
| 0x421 | 9 | type_0421 |
| 0x440 | 7 | type_0440 |
| 0x412 | 5 | type_0412 |


- 真 PDB：1060 个类/结构体定义（另有 1124 条 fwdref 前置声明，已按同名校验去重）、8520 个数据成员、11045 个成员函数声明。
- XML：1057 个类、7779 个 `kind="Member"` 成员。
- 派生：1251 条类（唯一名 1078）、8673 成员。派生条数多是因为同一类可能按不同来源重复导出（1251 vs 1078 唯一名）。
- 成员偏移一致性抽查（UIStatic）：PDB `0x44 int m_bordersize / 0x48 int m_align / 0x4c float m_ratiow / 0x50 float m_ratioh / 0x60 std::basic_string<char,...> m_text / 0x70 gbTexture * m_pbk`，与 XML/派生一致。

## 8. 「XML 缺而 PDB 有」样本（24 条，均带返回型+参数）

| 地址(PAL3A) | 函数 | 返回型 | 参数 |
|---|---|---|---|
| `0x0134fd` | `AStarPathFinder::FindPath` | `int` | `int`, `int`, `int`, `int` |
| `0x01389c` | `AStarPathFinder::FindPathNear` | `int` | `int`, `int`, `int`, `int`, `int` |
| `0x013c60` | `AStarPathFinder::GenerateSucc` | `int` | `AStarPathFinder::NODE *`, `int`, `int`, `int`, `int` |
| `0x013f5e` | `AStarPathFinder::CanGoTile` | `int` | `int`, `int` |
| `0x013f6d` | `AStarPathFinder::GetTileValue` | `unsigned char` | `int`, `int` |
| `0x013f7c` | `AStarPathFinder::CheckOPEN` | `AStarPathFinder::NODE *` | `int` |
| `0x013fbc` | `AStarPathFinder::CheckCLOSED` | `AStarPathFinder::NODE *` | `int` |
| `0x013ffc` | `AStarPathFinder::InsertOpen` | `void` | `AStarPathFinder::NODE *` |
| `0x014051` | `AStarPathFinder::DeleteNode` | `void` | `AStarPathFinder::NODE *` |
| `0x014085` | `AStarPathFinder::PropagateDown` | `void` | `AStarPathFinder::NODE *` |
| `0x0142a8` | `AStarPathFinder::Push` | `void` | `AStarPathFinder::NODE *` |
| `0x014770` | `AStarPathFinder::`scalar deleting destructor'` | `type_0403` | `unsigned int` |
| `0x014a5a` | `BillBoardFace::Create` | `void` | `int`, `const gbVec3D *` |
| `0x014f94` | `collision::traceCollision` | `void` | `std::vector<sCollision,std::allocator<sCollision> > *` |
| `0x014f99` | `collision::unitSphereIntersection` | `unsigned char` | `const matrix<3,1,float> *`, `const Collide_Ray<3,float> *`, `float *` |
| `0x015021` | `collision::isEmbedded` | `unsigned char` | `const primitive<3,float> *`, `const matrix<3,1,float> *`, `matrix<3,1,float> *` |
| `0x015105` | `collision::calcColliders` | `std::vector<sCollision,std::allocator<sCollision> >` | `std::vector<primitive<3,float>,std::allocator<primitive<3,float> > > *`, `const Collide_Ray<3,float> *` |
| `0x015f77` | `collision::collideAndStop` | `matrix<3,1,float>` | `const matrix<3,1,float> *`, `std::vector<primitive<3,float>,std::allocator<primitive<3,float> > > *`, `const Collide_Ray<3,float> *` |
| `0x0161ed` | `collision::collideAndSlide` | `matrix<3,1,float>` | `const matrix<3,1,float> *`, `std::vector<primitive<3,float>,std::allocator<primitive<3,float> > > *`, `const Collide_Ray<3,float> *`, `matrix<3,1,float> *`, `unsigned char *`, `const unsigned char` |
| `0x017e90` | `Collide_Ray<3,float>::Collide_Ray<3,float>` | `void` | `const Collide_Ray<3,float> *` |
| `0x017f40` | `Collide_Ray<3,float>::`scalar deleting destructor'` | `type_0403` | `unsigned int` |
| `0x017fd0` | `Collide_Ray<3,float>::Collide_Ray<3,float>` | `void` | `const matrix<3,1,float> *`, `const matrix<3,1,float> *` |
| `0x018060` | `Collide_Ray<3,float>::operator=` | `Collide_Ray<3,float> *` | `const Collide_Ray<3,float> *` |
| `0x018110` | `Collide_Ray<3,float>::distance` | `const float` | `const matrix<3,1,float> *` |

这些函数在 XML 里只有名字/地址/长度与参数个数，**返回型与参数类型都只能从 PDB 拿到**。

## 9. PAL3A → PAL3 可迁移清单

- **可直接复用**：类名/成员名、成员偏移与类型（结构布局与版本无关）、成员函数签名（返回型/参数型/调用约定）、枚举名与枚举值。
- **必须重做**：函数地址——本 PDB 是 PAL3A，地址对 PAL3 无效；PAL3 侧以 `original/PAL3.exe` 的反汇编/XML 为准重新定位。
- 迁移示例：`AStarPathFinder::FindPath` → `int(int,int,int,int)`（PDB 返回型+4 个 int 参数），签名可迁移，PAL3A 地址 `0x004134fd` 不可迁移。

## 10. 残量与已知缺口（不静默丢弃）
- **「差 1 条」已坐实**：XML 的 351 个 `<enum>` 元素里只有 341 个唯一名（10 个重复），PDB 350 条记录/341 个唯一名；两边唯一名集合**完全相同**（XML 侧差异全是 `&lt;` 实体转义）。故 350 vs 351 是重复计数差，不是缺枚举。
- **`0x0041c710` 不是归属冲突**（更正）：该数值在 PDB(PAL3A) 是 `vert<float>::texture`，在注解(PAL3) 是 `ProcessKeyboard` —— **两个不同二进制的地址碰撞**，不是同一函数的两个名字（见 §0c：887 对同名方法仅 14 个地址相同）。本卡不改注解，也不再把这条列为 #88 的归属冲突候选。

- TPI 走查：20205 条、`walk_exact=true`（记录帧零漂移）。
- fieldlist 未知子记录：443 条（每个都记录了 leaf/偏移/raw，见 `classes[].fieldlist_unknown`）。
- fieldlist 解析异常：51 次（异常被捕获并计入，不中断导出）。
- 全局 pub 符号：9433 条（流内混入其他符号族，采用锚点+重同步扫描，重同步步数 487937）。
- 这些残量对结论的影响：函数清单/返回型/参数三列已完整；枚举值差 87、静态成员差 69 属残量段，后续可继续收口。
- **成员宽度字段**：`data_members[].size` 已补，8520 条中 **8362 条解析出宽度**（98.15%），158 条写 `null` 并在 `meta.counts.unresolved_width` 计数（`unresolved_width_sample` 给 20 条样本）。158 条全部是 CV2.0 `0x4xx` 复合基类型编码（`0x403`×46、`0x470`×45、`0x422`×17、`0x420`×15、`0x474`×14、`0x421`×9、`0x440`×7、`0x412`×5），属**解析器未覆盖**，不是真 PDB 没有宽度。顶层新增 `types` 表 1198 条（`type_index` → `{leaf,width}`），消费方可直接取宽度而无需再解 TPI。

## 10b. 纪律核对（QA 复跑口径）

- `data/annotations/` 未做任何修改（本任务只新增 `data/pdb/pdb_v2_export.json`、`data/status/pdb_real_vs_xml_20261129.json`、`tools/pdb/*`、本文档）。
- 未运行 apply/export/codegen/probe/match。

## 11. 吸收候选 top 20（**PAL3A 侧清单，跨版本需按名字映射后才能用**）

> ⚠️ **更正（见 §0c）**：下表 VA 是 **PAL3A** 地址，注解是 **PAL3** 地址空间；`当前注解现状` 列的「未登记 / 注解 return=void」是按**地址对号**得出的，跨二进制不成立。本表只能作为「PAL3A 侧已知签名」的素材；要落到注解，必须先用 mangled 名（XML 有 PAL3A mangled+地址）在 PAL3 侧找到同名函数再比对。**#88 不能直接把本表当冲突候选池。**

排序（PAL3A 侧内部）：PDB 返回型非 void 且当前 PAL3 侧同名函数尚未有签名证据 → 值得优先做「按名字映射」的那批。

| 优先级 | PAL3A VA | PAL3A 符号 | PDB 返回型原文 | 跨版本状态（不可用地址判） | 收益（需先按名字映射） |
|---|---|---|---|---|---|
| **冲突** | `0x0041c710` | `ProcessKeyboard`(PDB: 见注) | `const matrix<2,1,float> *` | 待按名字映射（原地址判无效） | 修正 `sig_model.return`，或裁定归属错误 |
| **冲突** | `0x00422df0` | `Destroy`(PDB: 见注) | `std::bitset<48>::reference` | 待按名字映射（原地址判无效） | 修正 `sig_model.return`，或裁定归属错误 |
| **冲突** | `0x00422e40` | `EffectUpdate`(PDB: 见注) | `std::bitset<48> *` | 待按名字映射（原地址判无效） | 修正 `sig_model.return`，或裁定归属错误 |
| **冲突** | `0x0043c550` | `SetProgress`(PDB: 见注) | `PlayerSkill *` | 待按名字映射（原地址判无效） | 修正 `sig_model.return`，或裁定归属错误 |
| **冲突** | `0x0044e8b0` | `HideUIBars`(PDB: 见注) | `Role::ScriptCmd *` | 待按名字映射（原地址判无效） | 修正 `sig_model.return`，或裁定归属错误 |
| **冲突** | `0x004c5b90` | `SetEffectVisible`(PDB: 见注) | `_Texture_uv *` | 待按名字映射（原地址判无效） | 修正 `sig_model.return`，或裁定归属错误 |
| 【作废】 未登记 | `0x004134fd` | `AStarPathFinder::FindPath` | `int` | 跨二进制按地址对号必判未登记（§0c；887 对同名仅 14 对同址） | 可直接补 `sig_model.return` 与参数型 |
| 【作废】 未登记 | `0x0041388c` | `TileNum` | `int` | 跨二进制按地址对号必判未登记（§0c；887 对同名仅 14 对同址） | 可直接补 `sig_model.return` 与参数型 |
| 【作废】 未登记 | `0x0041389c` | `AStarPathFinder::FindPathNear` | `int` | 跨二进制按地址对号必判未登记（§0c；887 对同名仅 14 对同址） | 可直接补 `sig_model.return` 与参数型 |
| 【作废】 未登记 | `0x00413c60` | `AStarPathFinder::GenerateSucc` | `int` | 跨二进制按地址对号必判未登记（§0c；887 对同名仅 14 对同址） | 可直接补 `sig_model.return` 与参数型 |
| 【作废】 未登记 | `0x00413f0e` | `AStarPathFinder::ReturnBestNode` | `AStarPathFinder::NODE *` | 跨二进制按地址对号必判未登记（§0c；887 对同名仅 14 对同址） | 可直接补 `sig_model.return` 与参数型 |
| 【作废】 未登记 | `0x00413f5e` | `AStarPathFinder::CanGoTile` | `int` | 跨二进制按地址对号必判未登记（§0c；887 对同名仅 14 对同址） | 可直接补 `sig_model.return` 与参数型 |
| 【作废】 未登记 | `0x00413f6d` | `AStarPathFinder::GetTileValue` | `unsigned char` | 跨二进制按地址对号必判未登记（§0c；887 对同名仅 14 对同址） | 可直接补 `sig_model.return` 与参数型 |
| 【作废】 未登记 | `0x00413f7c` | `AStarPathFinder::CheckOPEN` | `AStarPathFinder::NODE *` | 跨二进制按地址对号必判未登记（§0c；887 对同名仅 14 对同址） | 可直接补 `sig_model.return` 与参数型 |
| 【作废】 未登记 | `0x00413fbc` | `AStarPathFinder::CheckCLOSED` | `AStarPathFinder::NODE *` | 跨二进制按地址对号必判未登记（§0c；887 对同名仅 14 对同址） | 可直接补 `sig_model.return` 与参数型 |
| 【作废】 未登记 | `0x004142f5` | `AStarPathFinder::Pop` | `AStarPathFinder::NODE *` | 跨二进制按地址对号必判未登记（§0c；887 对同名仅 14 对同址） | 可直接补 `sig_model.return` 与参数型 |
| 【作废】 未登记 | `0x004147f0` | `sqrtf` | `float` | 跨二进制按地址对号必判未登记（§0c；887 对同名仅 14 对同址） | 可直接补 `sig_model.return` 与参数型 |
| 【作废】 未登记 | `0x00414850` | `g_eGetSameBFA` | `enum ECBBattleFieldAttr` | 跨二进制按地址对号必判未登记（§0c；887 对同名仅 14 对同址） | 可直接补 `sig_model.return` 与参数型 |
| 【作废】 未登记 | `0x00414eb0` | `gbVfsearch` | `int` | 跨二进制按地址对号必判未登记（§0c；887 对同名仅 14 对同址） | 可直接补 `sig_model.return` 与参数型 |
| 【作废】 未登记 | `0x00414f99` | `collision::unitSphereIntersection` | `unsigned char` | 跨二进制按地址对号必判未登记（§0c；887 对同名仅 14 对同址） | 可直接补 `sig_model.return` 与参数型 |
| 【作废】 未登记 | `0x00415021` | `collision::isEmbedded` | `unsigned char` | 跨二进制按地址对号必判未登记（§0c；887 对同名仅 14 对同址） | 可直接补 `sig_model.return` 与参数型 |
| 【作废】 未登记 | `0x00415105` | `collision::calcColliders` | `std::vector<sCollision,std::allocator<sCollision> >` | 跨二进制按地址对号必判未登记（§0c；887 对同名仅 14 对同址） | 可直接补 `sig_model.return` 与参数型 |
| 【作废】 未登记 | `0x00415f77` | `collision::collideAndStop` | `matrix<3,1,float>` | 跨二进制按地址对号必判未登记（§0c；887 对同名仅 14 对同址） | 可直接补 `sig_model.return` 与参数型 |
| 【作废】 未登记 | `0x004161ed` | `collision::collideAndSlide` | `matrix<3,1,float>` | 跨二进制按地址对号必判未登记（§0c；887 对同名仅 14 对同址） | 可直接补 `sig_model.return` 与参数型 |
| 【作废】 未登记 | `0x00416aa1` | `frand` | `float` | 跨二进制按地址对号必判未登记（§0c；887 对同名仅 14 对同址） | 可直接补 `sig_model.return` 与参数型 |
| 【作废】 未登记 | `0x00416aba` | `closestPointOnLineSegment` | `matrix<3,1,float>` | 跨二进制按地址对号必判未登记（§0c；887 对同名仅 14 对同址） | 可直接补 `sig_model.return` 与参数型 |

> 原「冲突 6 条」作废：`0x0041c710` 是跨二进制地址碰撞（PDB=PAL3A `vert<float>::texture`，注解=PAL3 `ProcessKeyboard`），其余 5 条同理（按地址对号得到，无效）。本表只保留 PAL3A 侧签名素材；#88 若要做冲突裁决，须另建「PAL3 名字 ↔ PAL3A 名字」映射。


## 12. 复跑纪律（diff JSON 是派生物；#94）

`data/status/pdb_real_vs_xml_20261129.json` **不是证据原件**，它可由 `tools/pdb/export_pdb2.py` + `tools/pdb/build_diff.py` 从 `original/PAL3A.pdb` 重算；它的 sha 随 `generated_at` 变，**复跑后 sha 变化属正常**，不代表交付被污染。原始证据是 `original/PAL3A.pdb`（及其 XML）。

复跑命令一律写 `/tmp`：

```bash
python3 tools/pdb/export_pdb2.py --out /tmp/pdb_v2_export.json
python3 tools/pdb/build_diff.py --pdb /tmp/pdb_v2_export.json   # 默认即写 /tmp/pdb_diff.json
```

`build_diff.py` 自 2026-11-29 起**默认只写 `/tmp/pdb_diff.json`**（不碰仓库内文件）；写回库内必须显式 `--write`，且 `--out` 指向仓库内路径时会被拒绝。原因：当天两次事故——**seq18**（我复跑刷新了 `generated_at`，使先前贴出的 sha 锚点失效）、**seq21**（对影复跑直接覆盖了库内文件）——都是“工具默认写回库”造成的，所以把写库改成必须显式 `--write`，且 `--out` 与 `--write` 互斥。
## 14. 更正记录（#95 → #101）

| # | 原文 | 现文 | 依据 |
|---:|---|---|---|
| 1 | §0c：「注解目录里没有 `AStarPathFinder.json`」 | §0c：「注解目录存在 `data/annotations/structs/AStarPathFinder.json`（11,910B，15 个方法；缺 `FindPath`/`FindPathNear`/`GenerateSucc` 等，是不完整不是不存在）」 | 对影 #95 报告 §B1；本卡复跑 `ls -l data/annotations/structs/AStarPathFinder.json` 与 `python3 -c "import json;d=json.load(open(...));print(len(d['methods']))"` → 11,910B / 15 |
| 2 | §0c 第 3 条：PDB/PAL3A `.text=0x36fa76` vs PAL3 `.text≈0x156c57` | §0c 第 3 条：`PAL3.exe .text=0x1685d0`、PDB(PAL3A) `.text=0x36fa76`、PAL3A 现 exe `.text VirtualSize=0x156c57` | 对影 #95 报告 §B2；本卡 `objdump -h original/PAL3.exe` → `.text 001685d0` |
| 3 | §0c 第 4 条：3536 个注解地址只有 83 个能在 XML 找到 | 83 → **71**（XML `function` 元素地址集合；83 是包含 data/stack_variable 的旧口径） | 对影 #95 报告 §B3；本卡复算：`ElementTree` 取 `tag=='function'` 的 unique address=11,411，注解地址 3,536 个按 `VA−0x400000` 命中 71；若取所有 `address` 属性则命中 83（旧口径错因） |
| 4 | §11 top20 表中「未登记」20 行只在文末说明作废 | §11 每行就地标「【作废】」，状态列写理由 | 对影 #95 报告 §B4；本卡 checklist 第 2 条 |
