# PAL3 反编译项目

**目标**：从 PAL3.exe（MSVC 6.0 SP0）重建字节一致的 C++ 源码（L1 字节匹配为验收硬线）。

## 管线（唯一真相链）

```
data/annotations/（标注=唯一真相源）
  → pipeline apply   （注入 IDB：命名+类型+结构）
  → export           （Hex-Rays 语料 asm/pal3/decomp/）
  → codegen          （生成 pal3/src/ 生成树，含 include/pal3/gen/ 头镜像）
  → probe            （MSVC6 编译普查，S2 读数）
  → match            （编译产物 vs 原 exe 字节对拍，L1 棘轮）
```

日常入口：`python3 pipeline/cli.py loop`（五阶段全链）；门禁：`python3 pipeline/check_annotations.py`。

## 当前读数（2026-11-27 09:50；⚠️ 历史快照，最新读数以 `python3 pipeline/cli.py status` 与 AGENTS.md 基线行为准）

- 提交基线：`git log -1` = `140c59b5d210fe8c351eead4fbbc1615c4d95a9f`（2026-11-27 08:23:23 +0800）。R7 落位文件仍在工作树未提交，故 L1/洞面按「工作树实跑」口径读。
- S2 编译单元 **159/230** ok（fail 71，总错误 **613**；`probe_census` 2026-11-27T08:13:32）。分母 230 = 229 + R4 拆分新增的 `ScreenEffectRingNode.cpp` 单元（ok）。
- L1 **两栏**：**锚定 189**（HEAD `s4_baseline.json` 的 `stats.match_L1=189`、matched 1152/1259；`rebaseline` 块为 null）；**工作树 stats / 最近干净实跑 193**（2026-11-27 08:29:46 那次 match：matched **1161/1272**、partial 830、semantic 13、compile-skip 0；符号数 +13，工具标「可比总体已变化 ⇒ 两次不可直接比较」）。**本次未 rebaseline**，锚仍是 189。
- check **0 new + 34 frozen（advisory）+ 111 warnings — PASS**（2026-11-27 09:46 实跑）。
- R7 核对器 `python3 tools/r7_check/check_class.py --all`：**6 类 · PASS 1（PropUI）/ 待落位 5**（EquipUI、MainPropUI、SkillUI、SwordUI、LineupUI），rc=0。`待落位` 来自 ORACLE `landed` 标志或 census 条目缺失，**不代表尺寸不符**——六类 sizeof 差额均为 +0。
- 结构体空洞（v3 口径，`data/status/struct_holes_20261125.json`，2026-11-27 08:57:40：**197 类 / 960 洞 / 326,900 B**）必须拆两栏读：
  - **已建模**：R7 四类落位共 **−63,380 B**（PropUI −18,360→292、MainPropUI −16,896→0、SwordUI −12,164→536、EquipUI −15,960→0；逐类见轮次表）。
  - **interim 未普查**：**430,256 B**（`CCCTData` 的 `_tail_000 char[430256]`，#89 标 `interim:true`；**尺寸已知但成员语义一个字都没普查，不计入已建模**）。
  - 两栏关系：R7 落位前全库洞面 **757,156 B** = 当前仍为洞 **326,900 B** + interim **430,256 B**。较 R6 末 **820,536 B** 共降 493,636 B，其中**已建模 63,380 B、interim 430,256 B**。**interim 归零不等于布局进展**——它只是把一个已知尺寸的未普查区从「洞」改成「占位成员」。
- 历史读数（#53 03:12 口径，保留一行）：S2 159/230（622）· L1 棘轮 192 / 锚 189 · check 0 new + 37 frozen + 110 warnings · 洞 200 类 / 1073 洞 / 820,536 B；更早 #4/#19 口径：S2 157/229（633）→158/229（630）· L1 188 · 洞 1,275,908→875,232 B。
- ⚠️ `status` 仍打印两份 S2 基线互相矛盾（`compile_baseline.json` 159/233 vs `baselines/latest.json` 900/995）：前者是 2026-11-24 的陈旧文件集，**不是实况**，勿当退化。
- 读数来源与逐笔归因：[R7 收官读数报告](docs/audit/2026-11-27-r7-final-readout.md)、[本轮状态刷新](docs/audit/2026-11-27-round-status-refresh.md)、[交接对账](docs/audit/2026-11-26-handoff-reconciliation.md)、[R5 后刷新](docs/audit/2026-11-26-readme-refresh-r5.md)

## 轮次状态（R1–R7 收官：R7 四类已落位、LineupUI 未落位、EquipUI 尾区已复核）

| 轮次 | 内容 | 提交 | 结果（洞面） | 验收卡 / 真 sizeof |
|---|---|---|---|---|
| R1 | CCBCamControl 池区全域闭合（+SkillUI 退赔） | `ed73fd85e` | 357,092→12 B | 430,256 / 历史轮 |
| R2 | EquipUI 尾区九数组落位（+RoleStatePanel 七模块指针） | `cf70c0b48` | 168,244→15,960 B | 266,260 / #41 oracle |
| R3 | RoleStatePanel 40 员落位 | `ac9c67673` | 156,433→556 B；代价：单元 C2440 → L1 189→188（R4 归因） | 176,256 / 历史轮 |
| R3.5 | 语义清理：`m_unk_<offset>` 统一形 42 员 | `22417d35d` | 实迁 2 类（RSP 40 + EquipUI 2） | — |
| R4 | 0x4A2150 丢失归因 + ScreenEffectMgr 重建与拆分 | `e4378a1c4` / `ac3799b43` | Mgr 363,820→4 B；新类 ScreenEffectRingNode 64 B | Mgr 152 / #19 |
| R5 | SaleUI 池证据落位（首版） | `7f9d6a636`/`b6f6b9385`/`e5cd8a187`/`9f4436c2b` | 44,560→0 B | 105,912 / #9、#22 复核 |
| **R6-T1** | UITitle_JDHY 落位（Note_Item[36]@0x262C8、6×152 容器） | 工作树（未提交） | **19,396→8 B** | **290,488** / **#23 done** |
| **R6-T2** | UIGameFrm 子对象链落位（37 段） | 工作树（未提交） | **27,916→256 B** | 28,268（注解值；无分配点，下界 0x6E1C）/ **#31 done** |
| R6 oracle | SkillUI 99,428 B 全洞裁定（未落位） | — | 99,428 B 保持 | 101,940 / #28 done；落位在 #50（in_progress） |
| **R7 底稿** | PropUI/MainPropUI/EquipUI/LineupUI 四类 oracle + 语义 + 共用层 + 命名 + 执行清单 | — | 四类洞未动：18,652 / 16,896 / 15,960 / 13,928 B | **28,892 / 219,984 / 266,260 / 162,772**；#36/#39/#41/#42、#37/#40/#43/#44、#38、#47、#48/#51 全 done |
| **R7-T1** | PropUI 落位（50 员 / 39 段） | 工作树 | **18,652→292 B** | **28,892** / **#52 done**（oracle #36） |
| **R7-T2** | MainPropUI 落位（36 员 / 30 段） | 工作树 | **16,896→0 B**（216 B 原间隙并入不透明成员） | **219,984** / **#61 done**（oracle #39） |
| **R7-T3** | SwordUI 落位（106 员 / 39 段） | 工作树 | **12,700→536 B / 8 段** | **402,824** / **#75 done**（oracle #69） |
| **R7-T4** | EquipUI 落位（55 员 / 39 段） | 工作树 | **15,960→0 B**（7 段全覆盖） | **266,260** / **#82 done**（oracle #41） |
| **R7-T4 前置** | EquipUI 尾区 80 B 复核（0x40FC4–0x41014） | 工作树 | 80 B→`tagRECT[5]`，**非留白** | **#96 核对**：写 `sub_49A6E0`、读 `sub_49FBE0` |
| **R7-T5** | LineupUI（65 员 / 48 段，oracle 已定） | — | **13,928 B 保持（未落位）** | 162,772 / #42 oracle done |
| **R7 合计** | 四类已建模增量 | — | **−63,380 B**；另有 interim 430,256 B 不计已建模 | — |

## 模块导览

| 目录 | 用途 | 版控 |
|---|---|---|
| `pipeline/` | 管线代码（check/apply/export/codegen/probe/match + 门禁） | tracked |
| `data/annotations/` | **标注真值层**（structs/functions/globals/skip + schema/allowlist 族） | tracked |
| `data/status/` | 运行状态对账层（棘轮基线+裁决台账+pending 队列） | tracked(latest) |
| `asm/` | IDB 工作区+Hex-Rays 语料（管线工作数据） | gitignored |
| `pal3/` | 生成树 src/（codegen 覆盖，gitignored）+ CMake | src gitignored |
| `include/` | pal3/gen 头镜像（生成）+ gbengine 头 | 混合 |
| `modules/` | PAL3 姊妹 DLL 模块（topo/gbengine 手动维护源码+def） | tracked |
| `lib/` `cmake/` | 构建辅助（ijl15 链接件 / 工具链配置） | tracked |
| `original/` | 原始游戏输入（PAL3.exe 等，只读） | 部分跟踪 |
| `thirdparty/` | 外部子模块（ghidra-mcp/ghidra-reconstruct/pal3-redivivus B面研究线/PAL3patch 参考） | submodule |
| `tools/` | 工具箱（审计/取证/构建辅助脚本 + MSVC6/Ghidra 工具链） | 脚本 tracked |
| `experiments/` | 实验线（ghidra_track 双轨验证——VERIFICATION-ONLY） | tracked |
| `tests/` `docs/` | 测试与知识库 | tracked |
| `build/` | CMake 产物 | gitignored |

## 纪律（2026-11-23 目录治理后）

- **平行手写层已全部退役**（phase2 overlay / manual / src_fake / src_error / stubs）——修复只走 annotation 层，禁直改 pal3/src（codegen 覆盖）
- **KEYCASE 门**：在用 JSON 十六进制字面量一律小写规范形（check 强制）
- **status 生命周期**：活基线/台账入白名单跟踪；运行输出→`pipeline/_logs/`；一次性调查→`data/status/archive/`
- `*.obj` 与编译实验残物不入库（.gitignore 在册）
