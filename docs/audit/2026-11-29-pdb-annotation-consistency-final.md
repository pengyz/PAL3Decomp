# PDB ↔ 注解终局对账（2026-11-29）

- 数据：`data/status/pdb_annotation_consistency_20261129.json`（逐类/逐函数行、可复算脚本都在里面）
- 生成命令：见 §8；本次生成时间写入 JSON `generated_at`。
- 口径：**只读**。不改注解、不改 `data/pdb/`、不跑 apply/export/codegen。

## 0. 结论摘要

| 指标 | 数值 |
|---|---|
| 注解类 | 928 |
| PDB 非 fwdref 记录 / 唯一类名 | 1,060 / 1,051（9 条重名：Param0/Param1/localVar* 等） |
| PDB 函数 | 11,411（原始 11,412，唯一地址 11,411；重复 1 条 `_strcmpi`/`_stricmp`） |
| 三态 | 一致 266 / 不一致 435 / PDB不覆盖 227（和 = 928） |
| 成员级差异（一致类以外的 435 类内） | 类型变 969 / 挪位 541 / 增字段 1,448 / 删字段 727 |
| 仅类型变（无增/删/挪位） | **252 类** |
| 类改名（同物异名类） | **0**（无一个注解类被证实为 PDB 类改名） |
| #96 的 54 条函数级差异 | 一致 1 / 不一致 53（同一性仍按 #96 三桶，见 §4） |

**PAL3 vs PAL3A 一句话**：不是“PDB 少了字段”简单一句能概括——435 个不一致类里 278 类主因是类型/宽度（其中 252 类只差类型），72 类主因是注解多出字段，48 类是 PDB 有而注解没有，37 类是同名成员整体挪位；真正可确认的“类改名”为 0。差异的大头在**大对象/容器类**的成员数组长度与字段布局（`gbVFileSystem` 917,972B、`gbBinkVideo` 1,835,912B、`CCBStage` 672,040B 等），不是全库均匀漂移。

## 1. 方法与口径

1. 注解侧：`data/annotations/structs/*.json` 的 `known_members`（offset 是键）与 `methods`。
2. PDB 侧：`data/pdb/pdb_v2_export.json` 的 `classes[]`（排除 `fwdref=true`）与 `functions[]`。
3. 类名直接对齐（本报告不假设任何类改名）；成员按**名字**对齐：
   - `增字段`：注解有、PDB 无；
   - `删字段`：PDB 有、注解无；
   - `挪位`：同名成员偏移不同；
   - `类型变`：同名同偏移但类型归一后不同（宽度不同也计入，即使宽度相同也算）。
4. 每类只取一个**主因**：按该类上述四类成员数取最大；并列时按 `类型变 > 挪位 > 删字段 > 增字段` 取主因，`counts` 原样保留四类计数，因此多因类可从 JSON 看出主次。主因 `equal` 表示四类均 0。
5. 类型归一只用于比对：去 `const/struct/class/enum`、小写、空白折叠；`DWORD/uint/unsigned` 归到 `unsigned int`；指针按末尾 `*` 判为4B。复杂内联/union 不作宽度算术，宽度记 null，不据此下“宽度不等”。
6. 54 条函数级差异：直接读 #96 `data/status/pdb_name_alignment_20261129.json` 的 `discrepancies`（54 条），逐条按返回型+参数类型字段对账；`same_thing/different_thing/insufficient_evidence` 三桶原样保留，不因字段偶然相同就改判同一性。

## 2. 三态与计数闭合

| 状态 | 类数 | 说明 |
|---|---:|---|
| 一致 | 266 | 名字集合中的成员偏移全同、类型归一后全同；无增/删/挪位 |
| 不一致 | 435 | 至少一项成员级差异 |
| PDB不覆盖 | 227 | 注解类名在 PDB 唯一类名集合中无同名类 |
| 合计 | **928** | = 注解类总数，无“对不上”余项 |

成员级差异总计（435 个不一致类内）：类型变 969、挪位 541、增字段 1,448、删字段 727。**说明**：这里的 1,448/727 是“已对齐类内”的名字集合差；census 的 `annotation_member_names_absent_in_pdb=1,152` / `pdb_member_names_absent_in_annotation=1,312` 覆盖全库（含 373 个 PDB-only 类），两套口径不能相加，也不能互换。

## 3. 根因分布（类数 + 注解侧字节）

| 主因 | 类数 | 注解侧字节 | 典型类（类名：计数） |
|---|---:|---:|---|
| 类型变（width/type） | 278 | 1,743,852 | CCBUI: type28 / BINK: type22 / ObjectInfo: type18 |
| 增字段（注解有、PDB 无） | 72 | 7,923,420 | Actor: add112 / CCBStageScene: add66 / UIGameFrm: add36 |
| 挪位（同名偏移不同） | 37 | 2,237,556 | UIChatRest: move37 / UIProgressBar: move37 / UIDragBar: move32 |
| 删字段（PDB 有、注解无） | 48 | 1,242,506 | tagRoleState: delete47 / UICoverFrm: delete42 / ARC_RoleAtt: delete32 |
| 类改名 | 0 | 0 | 无确认条目 |
| 一致（主因 equal） | 266 | 133,985 | — |
| PDB不覆盖（不取主因） | 227 | — | 无同名 PDB 类，单列于三态表 |

> 主因分布只覆盖 701 个“PDB 有同名类”的类（266+278+72+37+48=701）；其余 227 个 PDB不覆盖类不参与主因分类，三态表合计 928。

> 字节数按注解 `binary_size` 汇总，只用于排序，不作为“同物/异物”判据；`gbBinkVideo`（1,835,912B，move1）等大对象会主导字节列，已被单独登记。

### 3.1 每类根因抽样（≥3 类/因，字段级）

**类型变**
- `CCBUI`（anno 2632 / PDB 3552，type28）：`m_pAttackSequenFace @0x68` 注解 `UIStatic *[11]` vs PDB `UIStatic *[44]`；`m_pRoleStatePanel @0x94` 注解 `UIStatic *[4]` vs `UIStatic *[16]`。
- `BINK`（932/932，type22）：`FrameRects @0x34` 注解 `BINKRECT[8]` vs PDB `BINKRECT[128]`；`YPlane @0xbc` 注解 `char *[2]` vs PDB `type_0403[8]`。
- `tagCCT`（204/204，type21）：`bValid @0x14` 注解 `BYTE` vs PDB `unsigned char`（同宽别名）；`fp @0x0` 注解 `char *[4]` vs PDB `member function of CCBCamControl *`。

**挪位**
- `UIChatRest`（9516/9824，move37）：`m_startX @0x58` 注解 vs PDB `@0x6c`；`bkrc @0x48` 注解 vs PDB `@0x5c`（后者 PDB 宽度记为0，仅证明挪位）。
- `UIProgressBar`（244/244，move37）：`m_progress @0x58` 注解 `int` vs PDB `@0x6c float`；`m_speed @0x5c` 注解 `int` vs PDB `@0x70 float`。
- `UIDragBar`（272/272，move32）：同名成员整体后移 0x14（PDB 比注解多一个 `tagRECT` 窗口前导），逐条见 JSON `diff_members`。

**删字段**
- `tagRoleState`（600/1040，delete47）：PDB `byUIIndex/bValid/bAlive` 等注解无；PDB 多出的 47 个成员与 20 个类型变并存，主因取数量最大的 delete。
- `UICoverFrm`（12956/15080，delete42）：PDB `rc @0x48`、`buf @0x58 char[256]`、`m_background @0x158 UIStatic` 注解无。
- `ARC_RoleAtt`（852/852，delete32）：PDB 多 32 个同前缀字段，注解侧缺失；type1 为辅。

**增字段**
- `Actor`（820/596，add112）：注解 `m_name@0x14 char[8]` vs PDB `char[260]`；PDB 只有 596B，多出的 112 个名字是 PAL3 侧扩展或 PAL3A 未收录。
- `CCBStageScene`（1012/1012，add66）：注解多 66 个字段，PDB 同名类缺；type10 为辅。
- `UIGameFrm`（28268/31364，add36/delete32）：增删接近，主因取 add36；两侧不是简单改名，而是字段集分叉。

## 4. #96 的 54 条函数级差异：字段级对账

- 三桶：`same_thing_diff_name` 1 / `different_thing` 38 / `insufficient_evidence` 15。
- 字段级：**一致 1 / 不一致 53 / PDB不覆盖 0**；其中“返回型与参数个数一致、仅参数类型不同”3 条，但这 3 条的 #96 桶均为 `different_thing/insufficient_evidence`，**不能据此升格为同物**。
- 唯一一致：`UIWnd::SetRect_589c` ↔ `?SetRect@UIWnd@@QAEXABUtagRECT@@@Z`，返回 `void`、参数 `tagRECT*`（归一后与 PDB `const tagRECT*` 同型同数），VA `0x004d589c`。
- 其余 53 条是“地址碰撞集里两侧并非同一函数”的字段对账结果，例如：
  - `UIAnimate::~UIAnimate`（PDB void）vs 注解 `CUtil::InitGameSystems`（int）→ 参数0/0、返回不同；
  - `PlayerMgr::SetRoleValue`（PDB 3参）vs 注解 `PalScriptMgr::_CON_ReLoadScript`（0参）→ 条数不同；
  - `BtnGroup::SetDisablePicDw`（PDB 1参 const char*）vs 注解 `CUtil::RenderFrameY`（2参 int,int）。
- 全部 54 行（含 mangled/VA/两侧返回/参数类型/桶/是否仅类型）在 JSON `signatures.rows`，逐条可查。
- **口径更正**：54 条是**函数级 discrepancy**，不是“54 个类改名/同物异名类”。类改名经全库类名对齐为 **0**。

## 5. 五个重点签名逐条核对

| 类::方法 | PDB | 注解 | 结论 |
|---|---|---|---|
| `UIButton::SetLockedUpdate` | `void(unsigned char) @0x006de320` | UIButton 注解无同名方法 | PDB不覆盖；未复现“两参 unsigned long” |
| `C3DSpark::Render` | `void() @0x0061c43a` | `Render @0x4d6bc0`，`void(int nVal)` | 名字同、地址/元数不同，不能按同名判同一函数；属“同名不同函数” |
| `TressPass::Update` | PDB 无该类/函数 | 注解无该类 | PDB不覆盖，无法核对 |
| `C3DSpark::GetStageRoleIdx` | PDB 无同名函数 | 注解无同名方法 | PDB不覆盖，无法核对 |
| `UIStatic::GetStyleHeight` | PDB 无同名函数 | 注解无同名方法 | PDB不覆盖，无法核对 |

> 这五条是“按名字找得到”的核对结果；找不到的不能写成“差异存在”，只能记 PDB不覆盖/待补证据。

## 6. 未验证函数与 PDB 缺函数

- 注解 `methods` 中 `evidence_level` 为空/`unverified` 或 `source=pdb` 的共 **2,922** 条（全量清单在 JSON `unverified_functions.rows`），其中与 PDB 同类同名的 566 条。
- 卡面提到的“71 条未验证注解函数”**无法从现有产物复现**：按“同类同名且未验证”筛得 566，按“全部未验证”筛得 2,922，都不是 71。为避免把错数写进长期结论，本报告给全量清单与筛选字段，不硬报 71。
- PDB 缺函数：注解方法名在同类 PDB 函数集合中不存在的共 **2,632** 条（JSON `pdb_missing_functions.rows`），逐条可查；这张表用于后续补签名，不参与三态类计数。

## 7. 别名与冲突口径说明

- 函数级别名记录 **11 条**，去重后唯一 PDB 目标 **10** 条：`?SetRect@UIWnd@@QAEXABUtagRECT@@@Z` 同时对应 `UIWnd::SetRect_589c` 与裸 `SetRect_589c`（重复记录，不是新映射）。所有 PDB 目标均唯一，无一对多到不同 PDB 函数的冲突。
- 类级别名 **0**：没有任何注解类被定为 PDB 类改名；`54` 不能当“54 个类改名”使用。
- **54 冲突类**：census `conflict_classes=54 / conflict_members=641` 是“同名成员偏移不同”口径的聚合数；census 没有公开 54 个类名清单。本报告按注解成员逐名重建得 **58 类**（同名多实例/继承成员在注解侧折叠导致 4 类差异），逐类字段明细在 JSON `conflict_classes.rows`；这不是把 54 改成 58，而是把“能复现的 58”和“census 的 54”并列，避免伪造清单。

## 8. 复算命令

```bash
cd /home/peng/workspace/PAL3Decomp
python3 -c "import json;print(json.load(open('data/status/pdb_annotation_consistency_20261129.json'))['recompute']['script'])" > /tmp/pdb_reconcile.py
python3 /tmp/pdb_reconcile.py
```

预期摘要（我本次实跑）：

```text
states {'一致': 266, '不一致': 435, 'PDB不覆盖': 227} sum 928
prim Counter({'type': 278, 'equal': 266, 'add': 72, 'delete': 48, 'move': 37})
sig 54 Counter({'不一致': 53, '一致': 1}) type_only 3
aliases 11 unv 2922 miss 2632
```

脚本只读 `pdb_v2_export.json`、`annotations/structs/*.json`、`pdb_name_alignment_20261129.json`，输出 `/tmp/recon_out.json`；`generated_at` 每次不同，其余计数应对同一输入稳定。

## 9. 限制与建议

1. PDB 来自 `original/PAL3A.pdb`，注解目标为 `PAL3.exe`：本报告只做**名字/成员/签名层**对账，不把 PAL3A 地址当 PAL3 VA，也不据地址相同判同物。
2. 同名不同函数（如 `C3DSpark::Render`）不能合并；后续签名修复须先按 #96/#91 的地址/函数体证据定身份。
3. 252 个“仅类型变”类是最适合先做 PDB 类型吸收的批次；`Actor/CCBUI/BINK` 的数组长度差异要逐类用二进制指令宽度闭合后再改。
4. census 的 54 与本地 58 的 4 类差异、以及 11 条别名中的 1 条重复，建议由 #104 命名工具后续统一“唯一映射”输出，不在本卡强行抹平。
