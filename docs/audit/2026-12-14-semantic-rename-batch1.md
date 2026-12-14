# #741 语义化第一批：落地记录（5 条）+ 候选/缺口账

## 0. 结论

- 按 Lead seq5/seq8 口径：**有直接证据的全交，不硬凑 30**；本批实际落地 **5 条 globals**，12 条候选未落、21 条缺口已分类。
- 证据来源改成两类可核证据：**历史语义名恢复**（commit `43a8ad063`、`037af554f`）+ **调用点行为**（逐条给 VA/指令/片段）。**不使用“PDB 名”**——本仓 `data/pdb/pdb_export.json` 只有 functions/classes/enums，没有 global 表。
- `global_reality_report.json` 中这 5 条只有 `aCouldnTOpenCbC` 的 `src=ida`，其余 4 条 `src=annotation`（该脚本对来自 globals.json 的名字一律标 annotation），不能当独立来源。
- `decomp` 文件生成于改名之后，**只作调用点行为证据，不作命名来源**；命名来源以历史提交与行为为准。
- 5 条已 `apply→export→codegen`，`ida_structs.json` 与 `globals.cpp` 均出现新名；`globals.json` mtime **13:04:26**，`ida_structs.json` mtime **13:07:36**，`globals.cpp` mtime **13:08:25**，满足“export 晚于最后一次注解编辑”。
- 四门：`probe_census 2026-12-14T13:14:28` **231/231 ok / own-fail 0**；`check 0 new errors, 8 warnings PASS`；`match L1 537→537`；`codegen` 生成树与 `probe` 均无新增失败。

## 1. 落地 5 条

| # | VA | 旧名 | 新名 | 类型（未改） | 证据（历史 + 调用点行为） | 生成名 |
|---|----|------|------|------|------|--------|
| 1 | 0x00d8bc2c | byte_D8BC2C | `g_bMapRenderFlags` | unsigned char | 43a8ad063/037af554f；`UIBigMap_RenderRole` 0x00424570 以 `&1/&2/&4/&8` 读 | `globals.cpp:1062` |
| 2 | 0x00d8c17c | dword_D8C17C | `g_fScriptTileSize2` | const unsigned int | 43a8ad063/037af554f；`PalScriptMgr_ExecuteFrame` 0x0042f460 以 `*(float*)&` 读 | `globals.cpp:1069` |
| 3 | 0x00dba014 | dword_DBA014 | `g_sceneTransitionBlockBegin` | const unsigned int | 43a8ad063/037af554f；`Actor_DoSceneTransition` 0x00537a90 以 `&Begin` 作 **0x98 字节块基址** | `globals.cpp:1712` |
| 4 | 0x00dba0ac | byte_DBA0AC | `g_sceneTransitionBlockEnd` | unsigned __int8 * | 43a8ad063/037af554f；同函数以 `&End` 作 **0x98 字节块上界**，不是指针变量 | `globals.cpp:1713` |
| 5 | 0x005dba0c | byte_5DBA0C | `aCouldnTOpenCbC` | char[2] | 43a8ad063/037af554f；字符串 `Couldn't open cb cct cam data file` | `globals.cpp:460` |

> 第 3/4 条按 QA/Lead seq11 改名 `g_sceneTransitionBlockBegin/End`：`0xdba0ac-0xdba014=0x98`，`00537a90` 是 152B 块搬运，`p_` 前缀与实体不符；类型现状保持不变，改块数组另开卡。
> 第 2 条类型仍 `const unsigned int`（历史名是 float 语义），本卡只改名不改类型；类型修复另开卡，避免收尾期重跑全链。

每条 `globals.json` 的 `name_note` 写旧名→新名、历史提交、调用点与“非 PDB”说明；`data/status/rename_batch1.json` 保留逐条 JSON。

## 2. 未落候选（12）

| 候选 | 原因 |
|------|------|
| `0x00c10d50 dword_C10D50→pfVal` | `pfVal` 已存在（重名） |
| `0x00d8bec4 dword_D8BEC4→g_fScriptTileSize` | asm 旧 static 触发 `C2094`，已回滚；单独登记生成器卡 |
| 10 个 `naming_debt.next_batch` dtor（`~CEffgbParticle` 等） | 缺对端入口/调用点，未硬落 |

## 3. 缺口账

| 类别 | 条数 | 代表 |
|------|------|------|
| 缺对端入口 | 9 | `~CEffgbParticle`/`~CEffSParticle`/`~CEffCallBack` |
| 缺对象归属 | 11 | `naming_top20_packets` 里 RoleStatePanel 的 `ResetContainerState` 参数 |
| 需二进制取证 | 1 | `OpenSceneFile` 缺 callee/调用点 |
| 只能结构位名 | 0 | 本批不做 |

## 4. 复跑

```bash
python3 tools/run_apply_export_idalib.py
python3 pipeline/cli.py check
python3 pipeline/cli.py codegen all
python3 pipeline/cli.py probe s2
python3 pipeline/cli.py match
```

实测顺序：`globals.json` 13:04:26 → `apply/export` 后 `ida_structs.json` 13:07:36 → `codegen` 后 `globals.cpp` 13:08:25 → `probe_census` 13:14:28 231/231 → `match` L1 537（未重锚 `s4_baseline`）。

## 5. 未覆盖

- 原任务 ≥30 条目标按 Lead seq5/seq8 改为“直接证据全交+缺口账”，本批 5 条；剩余候选需补对端/对象/callee 证据后另批。
- `g_fScriptTileSize` 的 `C2094` 已按 Lead seq11 单独登记生成器卡，本卡不再试。
- `g_fScriptTileSize2` / `g_sceneTransitionBlockBegin/End` 类型语义另开卡，本卡类型零改动。
