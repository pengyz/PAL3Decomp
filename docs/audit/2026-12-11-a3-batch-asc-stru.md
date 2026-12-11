# A-3 批1：`asc_` 76 条串伪名 + `stru_` 表起点落地（2026-12-11）

任务：#669 `tsk_01M9H46GA3DP6YYA22617Z`。写域：`data/annotations/globals.json`、`data/annotations/structs/`、本 doc、`data/status/a3_asc_stru_landing.json`。

## §0 前提订正（先说结论）

- **`asc_` 不是「串中段伪名」**：76 条逐条读 `original/PAL3.exe`，VA 前一字节全部是 NUL（前一串的终止符），全部是**独立串首**；卡面「串中段」前提实测不成立。

- **`stru_` 实际 7 条**，不是 8 条：`globals.json` 与导出层均只有 7 条 `stru_`；第 8 条在 `ida_structs._globals` 里找不到，doc §3 说明。

- 76 条 `asc_` 全部被生成源码引用（76/76），**删条目会直接 C2065**；因此落法是「串首建模 `char[N]`」而不是删条目。

- 3 条导出层 `skip` 的串（`asc_5D8B80`="x"、`asc_5E2A38`="*"、`asc_5E2A3C`="&"）原本被 forced 合成复活成 `int 120/42/38`，decomp 却按字符串用；改 `char[N]` 后生成 `char asc_5D8B80[]="x"`，与用法一致。

## §1 方法与证据等级

1. **字节级**：VA−0x400000 直读 `original/PAL3.exe`，读到 NUL 为止，长度 = N（A 级）。
2. **导出层**：`asm/pal3/ida_structs.json._globals` 逐条核对类型（A 级）。
3. **使用点**：改后 `pal3/src/**/*.cpp` 中该名字的引用（B 级：用法一致性）。
4. **结构归属**：`asm/pal3/decomp/*.json` 的 ctor/取址用法原文（B 级；无 IDB UDT readback 的标 `unproven`）。

## §2 `asc_` 76 条逐条表（串首 VA / N / 原文片段 / 使用点 / 处理）

| # | 名字 | 串首 VA | N（含 NUL） | 原文片段 | 使用点（文件:行，次数） | 处理 |
|---|---|---|---|---|---|---|
| 1 | asc_5C9190 | 0x5c9190 | 5 | `    ` | 6（CameraCtrl.cpp:2246） | char[5] |
| 2 | asc_5D41EC | 0x5d41ec | 2 | `\` | 3（TextureLib.cpp:548） | char[2] |
| 3 | asc_5D8938 | 0x5d8938 | 3 | `MP` | 2（CCBRoleState.cpp:2204） | char[3] |
| 4 | asc_5D893C | 0x5d893c | 3 | `GP` | 2（CCBRoleState.cpp:2202） | char[3] |
| 5 | asc_5D8940 | 0x5d8940 | 3 | `HP` | 2（CCBRoleState.cpp:2200） | char[3] |
| 6 | asc_5D8944 | 0x5d8944 | 2 | `V` | 1（CCBRoleState.cpp:2197） | char[2] |
| 7 | asc_5D8948 | 0x5d8948 | 5 | `ROLE` | 1（CCBRoleState.cpp:2193） | char[5] |
| 8 | asc_5D89F0 | 0x5d89f0 | 5 | `Type` | 1（free_functions.cpp:5752） | char[5] |
| 9 | asc_5D89F8 | 0x5d89f8 | 5 | `Boss` | 2（free_functions.cpp:5748） | char[5] |
| 10 | asc_5D8B80 | 0x5d8b80 | 2 | `x` | 7（CCBStage.cpp:6203） | char[2] |
| 11 | asc_5D8E20 | 0x5d8e20 | 14 | `??????/??????` | 2（CCBRoleState.cpp:3447） | char[14] |
| 12 | asc_5D8E30 | 0x5d8e30 | 12 | `?????/?????` | 2（CCBRoleState.cpp:3449） | char[12] |
| 13 | asc_5D8E3C | 0x5d8e3c | 10 | `????/????` | 2（CCBRoleState.cpp:3453） | char[10] |
| 14 | asc_5D8E48 | 0x5d8e48 | 8 | `???/???` | 2（CCBRoleState.cpp:3458） | char[8] |
| 15 | asc_5D8EB0 | 0x5d8eb0 | 6 | `wd018` | 3（CCBRoleState.cpp:4773） | char[6] |
| 16 | asc_5D8EB8 | 0x5d8eb8 | 6 | `wd017` | 3（CCBRoleState.cpp:4758） | char[6] |
| 17 | asc_5D8EC0 | 0x5d8ec0 | 6 | `wd019` | 1（CCBRoleState.cpp:4754） | char[6] |
| 18 | asc_5D8F28 | 0x5d8f28 | 6 | `wd020` | 1（CCBRoleState.cpp:7639） | char[6] |
| 19 | asc_5D8F30 | 0x5d8f30 | 6 | `wd004` | 1（CCBRoleState.cpp:7682） | char[6] |
| 20 | asc_5D8F38 | 0x5d8f38 | 6 | `wd015` | 1（CCBRoleState.cpp:7576） | char[6] |
| 21 | asc_5D8F40 | 0x5d8f40 | 6 | `wd014` | 1（CCBRoleState.cpp:7558） | char[6] |
| 22 | asc_5D8F48 | 0x5d8f48 | 6 | `wd013` | 1（CCBRoleState.cpp:7551） | char[6] |
| 23 | asc_5D8F50 | 0x5d8f50 | 6 | `wd016` | 1（CCBRoleState.cpp:7544） | char[6] |
| 24 | asc_5D8F58 | 0x5d8f58 | 6 | `wd011` | 1（CCBRoleState.cpp:7534） | char[6] |
| 25 | asc_5D8F60 | 0x5d8f60 | 6 | `wd012` | 1（CCBRoleState.cpp:7526） | char[6] |
| 26 | asc_5D8F68 | 0x5d8f68 | 6 | `wd010` | 1（CCBRoleState.cpp:7517） | char[6] |
| 27 | asc_5D8F70 | 0x5d8f70 | 6 | `wd009` | 1（CCBRoleState.cpp:7506） | char[6] |
| 28 | asc_5D8F78 | 0x5d8f78 | 6 | `wd008` | 1（CCBRoleState.cpp:7499） | char[6] |
| 29 | asc_5D8F80 | 0x5d8f80 | 6 | `wd007` | 1（CCBRoleState.cpp:7492） | char[6] |
| 30 | asc_5D8F88 | 0x5d8f88 | 6 | `wd022` | 1（CCBRoleState.cpp:7484） | char[6] |
| 31 | asc_5D8F90 | 0x5d8f90 | 6 | `wd021` | 1（CCBRoleState.cpp:7472） | char[6] |
| 32 | asc_5D8F98 | 0x5d8f98 | 6 | `wd005` | 1（CCBRoleState.cpp:7424） | char[6] |
| 33 | asc_5DBFB0 | 0x5dbfb0 | 30 | `cbscene\fivelineup_cente` | 1（CCBStageScene.cpp:395） | char[30] |
| 34 | asc_5DBFD0 | 0x5dbfd0 | 23 | `cbscene\fivelineup.tga` | 1（CCBStageScene.cpp:380） | char[23] |
| 35 | asc_5DC254 | 0x5dc254 | 11 | `Shadow.tga` | 1（CCBStageShadow.cpp:56） | char[11] |
| 36 | asc_5DEA3C | 0x5dea3c | 39 | `ui\combat\state\specstat` | 1（CCBUI.cpp:933） | char[39] |
| 37 | asc_5DEA64 | 0x5dea64 | 37 | `ui\combat\state\specstat` | 1（CCBUI.cpp:918） | char[37] |
| 38 | asc_5DEA8C | 0x5dea8c | 36 | `ui\combat\state\specstat` | 1（CCBUI.cpp:903） | char[36] |
| 39 | asc_5DEAB0 | 0x5deab0 | 35 | `ui\combat\state\specstat` | 1（CCBUI.cpp:888） | char[35] |
| 40 | asc_5DEAD4 | 0x5dead4 | 37 | `ui\combat\state\specstat` | 1（CCBUI.cpp:873） | char[37] |
| 41 | asc_5DEAFC | 0x5deafc | 34 | `ui\combat\state\specstat` | 1（CCBUI.cpp:858） | char[34] |
| 42 | asc_5DEB20 | 0x5deb20 | 36 | `ui\combat\state\specstat` | 1（CCBUI.cpp:856） | char[36] |
| 43 | asc_5DEB44 | 0x5deb44 | 36 | `ui\combat\state\specstat` | 1（CCBUI.cpp:854） | char[36] |
| 44 | asc_5DEB68 | 0x5deb68 | 37 | `ui\combat\state\specstat` | 1（CCBUI.cpp:852） | char[37] |
| 45 | asc_5DEB90 | 0x5deb90 | 36 | `ui\combat\state\specstat` | 1（CCBUI.cpp:850） | char[36] |
| 46 | asc_5DEBB4 | 0x5debb4 | 37 | `ui\combat\state\specstat` | 1（CCBUI.cpp:848） | char[37] |
| 47 | asc_5DEBDC | 0x5debdc | 38 | `ui\combat\state\specstat` | 1（CCBUI.cpp:833） | char[38] |
| 48 | asc_5DEC04 | 0x5dec04 | 38 | `ui\combat\state\specstat` | 1（CCBUI.cpp:831） | char[38] |
| 49 | asc_5DEC2C | 0x5dec2c | 39 | `ui\combat\state\specstat` | 1（CCBUI.cpp:816） | char[39] |
| 50 | asc_5DEC54 | 0x5dec54 | 39 | `ui\combat\state\specstat` | 1（CCBUI.cpp:814） | char[39] |
| 51 | asc_5DEC7C | 0x5dec7c | 41 | `ui\combat\state\specstat` | 1（CCBUI.cpp:799） | char[41] |
| 52 | asc_5DECA8 | 0x5deca8 | 41 | `ui\combat\state\specstat` | 1（CCBUI.cpp:797） | char[41] |
| 53 | asc_5DECD4 | 0x5decd4 | 40 | `ui\combat\state\specstat` | 1（CCBUI.cpp:782） | char[40] |
| 54 | asc_5DECFC | 0x5decfc | 40 | `ui\combat\state\specstat` | 1（CCBUI.cpp:780） | char[40] |
| 55 | asc_5DEF18 | 0x5def18 | 43 | `ui\combat\control\SkillL` | 1（CCBControlWindow.cpp:246） | char[43] |
| 56 | asc_5DEF44 | 0x5def44 | 43 | `ui\combat\control\MagicL` | 1（CCBUICtrl.cpp:3370） | char[43] |
| 57 | asc_5DEF70 | 0x5def70 | 41 | `ui\combat\control\ItemLi` | 1（CCBUICtrl.cpp:3162） | char[41] |
| 58 | asc_5DF320 | 0x5df320 | 38 | `ui\combat\result\panel\d` | 1（CCBUI.cpp:1276） | char[38] |
| 59 | asc_5DF348 | 0x5df348 | 37 | `ui\combat\result\panel\e` | 1（CCBUI.cpp:1262） | char[37] |
| 60 | asc_5DF370 | 0x5df370 | 36 | `ui\combat\result\panel\f` | 1（CCBUI.cpp:1248） | char[36] |
| 61 | asc_5DF394 | 0x5df394 | 37 | `ui\combat\result\panel\w` | 1（CCBUI.cpp:1234） | char[37] |
| 62 | asc_5DF3BC | 0x5df3bc | 39 | `ui\combat\result\panel\t` | 1（CCBUI.cpp:1220） | char[39] |
| 63 | asc_5DF3E4 | 0x5df3e4 | 36 | `ui\combat\result\panel\w` | 1（CCBUI.cpp:1206） | char[36] |
| 64 | asc_5DF408 | 0x5df408 | 35 | `ui\combat\result\panel\g` | 1（CCBUI.cpp:1290） | char[35] |
| 65 | asc_5DF42C | 0x5df42c | 35 | `ui\combat\result\panel\l` | 1（CCBUI.cpp:1192） | char[35] |
| 66 | asc_5DF450 | 0x5df450 | 35 | `ui\combat\result\face\HP` | 1（CCBSkillWindow.cpp:246） | char[35] |
| 67 | asc_5DF59C | 0x5df59c | 29 | `ui\combat\control\Protec` | 1（CCBMagicWindow.cpp:283） | char[29] |
| 68 | asc_5DF6AC | 0x5df6ac | 33 | `ui\combat\control\Protec` | 1（CCBMagicWindow.cpp:273） | char[33] |
| 69 | asc_5DF6D0 | 0x5df6d0 | 34 | `ui\combat\control\Protec` | 1（CCBMagicWindow.cpp:262） | char[34] |
| 70 | asc_5DF6F4 | 0x5df6f4 | 34 | `ui\combat\control\Protec` | 1（CCBMagicWindow.cpp:251） | char[34] |
| 71 | asc_5DF718 | 0x5df718 | 35 | `ui\combat\control\Protec` | 1（CCBMagicWindow.cpp:166） | char[35] |
| 72 | asc_5DF73C | 0x5df73c | 34 | `ui\combat\control\lineup` | 1（CCBParabolaWindow.cpp:91） | char[34] |
| 73 | asc_5E2A38 | 0x5e2a38 | 2 | `*` | 4（PalScript.cpp:6299） | char[2] |
| 74 | asc_5E2A3C | 0x5e2a3c | 2 | `&` | 4（PalScript.cpp:6122） | char[2] |
| 75 | asc_5E9090 | 0x5e9090 | 9 | `        ` | 1（CCBUICtrl.cpp:3627） | char[9] |
| 76 | asc_5F9D04 | 0x5f9d04 | 8 | `       ` | 1（RoleSystem.cpp:9213） | char[8] |

**处理统一为**：`globals.json` 对应条目 `type=char[N]`（N=串长+NUL），`source` 追加 `[#669 A-3 批1]` 证据；未删除条目（见 §0 第三条）。

## §3 `stru_` 逐条表（7 条；卡面第 8 条缺失）

| # | 名字 | 表首 VA | 原类型 | 证据原文（decomp） | 处理 | 元素数/步长 |
|---|---|---|---|---|---|---|
| 1 | stru_C0A360 | 0x00c0a360 | RoleSystem（anchor_object） | 已正确（9 处 `stru_C0A360.m_animStateU...`） | 不动 | — |
| 2 | stru_17A7B90 | 0x0017a7b90 | gbVec3D | `*(&stru_17A7B90+2)=1065353216;`、`gbVec3D` 旋转调用 `(gbVec3D*)&stru_17A7B90` | 父对象 gbVec3D | 16B（无显式数组，标 unproven） |
| 3 | stru_17A7BA0 | 0x0017a7ba0 | gbVec3D | `*(_QWORD*)&stru_17A7BA0=0x3F80000000000000LL;`、`(gbVec3D*)&stru_17A7BA0` | 父对象 gbVec3D | 16B unproven |
| 4 | stru_17A7BB0 | 0x0017a7bb0 | gbVec3D | `*(_QWORD*)&stru_17A7BB0=1065353216;`、`(gbVec3D*)&stru_17A7BB0` | 父对象 gbVec3D | 16B unproven |
| 5 | stru_17AB828 | 0x0017ab828 | gbMatrix4 | `gbMatrix4::gbMatrix4((gbMatrix4*)&stru_17AB828)` | 父对象 gbMatrix4 | unproven |
| 6 | stru_17B3EB0 | 0x0017b3eb0 | PtrArray | `Array::ClearBoth((PtrArray*)&stru_17B3EB0)`、`return (PtrArray*)&stru_17B3EB0` | 父对象 PtrArray | unproven |
| 7 | stru_17B3ED8 | 0x0017b3ed8 | CScreenModeNode | `CScreenModeNode((CScreenModeNode*)&stru_17B3ED8)` | 父对象 CScreenModeNode | unproven |
| 8 | （卡面第 8 条） | — | — | `globals.json` 与 `ida_structs._globals` 均无第 8 条 | 未落地（不存在，unproven） | — |

**第 8 条**：`globals.json` 只找到 7 条 `stru_*`（`stru_C0A360`、`stru_17A7B90/BA0/BB0`、`stru_17AB828`、`stru_17B3EB0/ED8`）；`asm/pal3/ida_structs.json._globals` 同样 7 条。卡面所指第 8 条不在两处数据里，按 `unproven` 记，未硬造。

## §4 门禁读数（ON）

- `python3 pipeline/cli.py codegen all`：`/tmp/cg669a.log:335` → `S2 cpp: 231/231 ok | own-fail 0 | imported-only 0`；生成 229 `.cpp` / 3441 函数。

- `probe_census.json`：`generated_at 2026-12-11T08:12:21`；`ok 231/231`、`own-fail 0`、`sum_errors 0`。

- `python3 pipeline/cli.py check --no-write`：`/tmp/check669.log:166` → `0 new errors, 8 warnings — PASS`。

- `globals.cpp`：`Globals: 3089 in globals.cpp`（codegen 计数；改前 `/tmp/cg666f.log:301` 同值 3089，改动前后同值——见 §5 第 1 条）；`wc -l pal3/src/globals.cpp` = 3112；python 判定定义行 = 3025；`globals.json` 2467 条（改前 2467，本卡只改 82 条条目的 type/source，0 增删）。

- 生成文本样本：`pal3/src/globals.cpp:885 char asc_5D8B80[] = "x";`、`:1054 char asc_5E2A38[] = "*";`、`:1055 char asc_5E2A3C[] = "&";`、`:2694 gbVec3D stru_17A7B90;`、`:2838 gbMatrix4 stru_17AB828;`、`:2900 PtrArray stru_17B3EB0;`。

## §5 阻断与未处理

1. **`globals.cpp` 定义数不下降**：76 条里 73 条的定义由**导出层** `char[]` 产生，3 条由 forced 合成产生；删 `globals.json` 条目定义仍在，故「定义数下降」这一验收项**达不到**。真正下沉需要把 76 条 VA 写进 `literal_pool.json`（decomp 内联），该文件不在本卡写域，已提 Human 决定卡另开。

2. **OFF 两态**：隔离树 `/tmp/t663`（`PYTHONPATH=/tmp/t663`，`pipeline.toml` 的 annotations/decomp 指自身）跑 `PAL3_NO_FORCED_GLOBALS=1`：`/tmp/t663_off669.log:336` → `S2 cpp: 190/231 ok | own-fail 0 | imported-only 41`；`C2065 134` 条全部是**其他** forced 全局（`off_5706AC`/`dword_56B884` 等），本卡 76 条 `asc_` 与 7 条 `stru_` **零未声明**（grep 0 命中）——说明 76 条定义由导出层提供、改注解只修正类型。ON 树为 §4 读数（231/231）。

3. **未处理**：0 条（76 全部落地；7 stru 全部落地；卡面第 8 条不存在）。

