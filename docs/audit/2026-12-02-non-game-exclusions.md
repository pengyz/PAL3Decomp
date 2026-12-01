# 非游戏逻辑排除列表（#184 rev7）

零落地：本卡只新增 `tools/sot_exclusions/build_non_game_exclusions.py`、`data/status/non_game_exclusions_20261202.json` 与本文件，未改任何注解或 `pipeline/gen/**`。

复跑：`python3 tools/sot_exclusions/build_non_game_exclusions.py --check`（EXIT=0；不写盘，打印下文所有计数）。

## 1. 三层与条数（rev7 修正后）

| 层 | 判据 | 条数 | 状态分布 |
|---|---|---|---|
| L1 `crt_runtime` | `skip_functions.reason ∈ {crt_runtime, crt_init, crt_builtin, std_library, stl_internal}` | **961**（968 − 7） | 已定性 506 / 待探针 4 / 无法定性 451 |
| L2a `engine_import` | 体形 `jmp ds:[IAT]` 且目标 DLL = `GBENGINE.DLL`（引擎导出虚函数，如 `?Render@gbVisNode@@…`） | **28** | 全部已定性（import） |
| L2b `win32_import` | 同上，目标 DLL 为系统 DLL | **1** | 已定性（KERNEL32） |
| L2c `miles_bink_import` | 同上，目标 DLL ∈ {mss32,binkw32} | **0** | — |
| L3 `third_party_class` | `domain_exclude.classes` | **117** | engine-header 110 已定性 / domain=None 5 待探针 / crt 2 待探针 |
| L2c+ `imported_dll_class` | `imported_dll=true` 的引擎导入类 | **1**（`gbMatrixStack`） | 已定性（只发声明、链接期符号） |
| `free_func_decls` | `functions.json` 中带 `sig_model` 的自由函数声明 | **239** | 有名字已定性，其余待探针 |

**L1 为什么是 961**：原 968 中含 7 条 `SingletonThunk_*`（`0x004044b0/d0/f0`、`0x00404510/570/590/b0`），体首为 `mov ecx,0xbfab60` 等全局地址——这是**游戏自有的单例访问器**，不是 CRT。按反向对照裁定移出 L1，L1 记 961；生成器内置**两层断言**：VA 级 `reverse ∩ (L1∪L2) = ∅`（`rev_vas & layer_vas`，真能失败也真能通过）；类级 `reverse 类名 ∩ L3 类名 = ∅`（`reverse_classes & l3_classes`），并保留 `assert len(third)==117` 防 L3 被清空。**L3 无法做 VA 级交集**：`ida_structs` 911 个类里 **235 个有非空 `methods`**，而 **117 个 L3 类的 `methods` 全为空**——这正好说明 L3 是「只发声明、没有任何函数体归属」的引擎头类型（`function_identity` 里 116 个类零归属）；所以 L3 的 VA 级交集不可做，属语料限制，不是已证明无关。地址面只作覆盖说明：`third_vas=1`（1 个类有归属）、116 个类无归属，类名清单记在 JSON `layers.L3_third_party.va_coverage`，不静默跳过。

**L1 内部再分四档**（`tier` 字段，自动化分子分母只认 `auto`）：

| tier | 条数 | 含义 |
|---|---|---|
| `auto` | **506** | 有库符号形 / `ret` 桩 / IAT thunk / init 段——仅凭字节可定 |
| `probe` | 4 | 体形为成员访问，需库签名比对 |
| `suspect` | **44** | 体首 `mov ecx,<全局>`（51 条中余下的 44 条）——疑单例访问器，单列、不计入自动分子 |
| `no_body` | **8** | cache 中该地址没有任何指令 |
| `unknown` | 399 | 有体但无库符号/库形证据；`evidence` 写真实首指令（`push 0x…`/`mov eax,…` 等） |

自动化上限 = 506 / (961 − 44) = **55.2%**（分母剔除 44 条 suspect）。

## 2. L2：按目标 DLL 拆分（rev7 修正）

29 个 IAT thunk 的 `jmp ds:[IAT]` 目标逐个解析 PE 导入表（脚本内置解析，**368** 个导入符号）：

- **28 条指向 `GBENGINE.DLL`** 的引擎导出（`?Render@gbVisNode@@…` 等）⇒ 归 `engine_import`，**不能叫 Win32/DX**；
- **1 条指向 `KERNEL32`**；
- **0 条**指向 `mss32/binkw32`。

Bink 的真实形态：`BINKW32.DLL` 有 **10** 个 IAT 槽（`0x56a1c8 _BinkOpenMiles@4`、`0x56a1cc _BinkSetSoundSystem@8`、`0x56a1d0 _BinkClose@4`…），调用点直接 `call ds:[IAT]`、无 thunk 体；`mss32.dll` 导入 **0 条** ⇒ Miles 静态链进 `.text`，只能按 L1 的 CRT/lib 桶处理。

## 3. `should_skip_class` 177 行全表

`load_skip_classes()` 直接 import codegen 的 `stages.emit_headers.should_skip_class`（不复制规则），对 911 个 IDA 类判定，命中 **177**（与白砚独立复现一致）。逐行表在 JSON `should_skip_class_177.rows`：

- **100 行在 L3**（`in_l3=true`，附 domain）；
- **117 个 L3 类里 100 个在 `ida_structs`、17 个不在**：`CD3DEnumeration`/`CD3DSettings`/`Concurrency`/`D3DAdapterInfo`/`D3DDeviceCombo`/`D3DDeviceInfo`/`D3DDriverBug`/`GBAPI`/`GetActorMgr`/`PalScript_Cleanup`/`exception`/`filebuf`/`j_std`/`nullsub_103`/`std`/`stdiobuf`/`type_info`。原因是它们是 D3D 引擎类型、CRT/STL 类型或自由函数名，IDA 导出里没有对应类记录，不是名字拼错。`should_skip_class_177` 的 `in_l3=100` 与这 100 个**是同一批**（实算 `l3∩in_l3 == l3∩ida_structs`，差集为空）。
- **77 行不在 L3**：46 条 `_inline_` 编译器展开符号 + **31 条非 `_inline_`，其中 `gbMatrixStack` 1 条走 `L2c_imported_dll_class`**；
- 30 条非 `_inline_` 明确标为「游戏/引擎自有管理器或值类型，`should_skip_class` 命中疑似误命中」：`CIniFile`、`CPK`、`gbActorMgr`、`gbAudioMgrDesc`、`gbCamera`、`gbChain1D`、`gbChain1DNode`、`gbColorQuad`、`gbEffectMgr`、`gbGeomNode`、`gbGfxManager`、`gbGfxManager_D3D`、`gbImage2D`、`gbLightObj`、`gbMatrixStack`、`gbOBBox`、`gbPartEmitter`、`gbRain`、`gbRay`、`gbRefObject`、`gbSnow`、`gbSound2DNode`、`gbTexture`、`gbTexture_D3D`、`gbVFileSystem`、`gbVec3D`、`gbVertPoolMgr`、`tagCpkAudioOvl`、`gbOctreeNode`、`gbVisNodeBase_vtbl`、`gbTexture_D3D_vtbl`。

**`gbMatrixStack` 单独一行**：JSON `imported_dll_class` 记录——`pipeline/gen/stages/emit_headers.py:77` 的证据链是 `gbengine.dll` 导出 `?Push@gbMatrixStack@@QAEXXZ`（`QAEX`=成员 `__thiscall`），`imported_dll=true` ⇒ 只发声明、链接期符号。它既不是 CRT，也不是第三方库，归 `imported_dll_class`；#180 把它记作 `imported_dll=1` 成立，本表与之对齐。

**domain 条目不命中的 5 条**（`domain_entries_not_skip`）：`GBAPI`、`GetActorMgr`、`PalScript_Cleanup`、`j_std`、`nullsub_103`——有 domain 条目但 `should_skip_class` 不命中，属口径差，未计入 177。

## 4. 反向对照组（12 条，必须反编译）

| # | 名称 | 理由 |
|---|---|---|
| 1–5 | `GRPinput::SetMouseLimits_2b80`、`GRPinput::GetMousePos_3140`、`MagicUI::InitComItem`、`UIPushButton_SetParam`、`SceneMgr_FormatStatusCaption` | 游戏类方法；`MagicUI::InitComItem` 的 skip 原因是 `vc6_unsupported_intrinsic`（编译限制，不是非游戏逻辑） |
| 6–12 | `SingletonThunk_*` 7 条 | 体为 `mov ecx,<全局>`，是引擎单例访问器（随后进单例 ctor），游戏自有 |

生成器断言：`reverse ∩ (L1∪L2) = ∅`（rev7 起 `--check` 时强制）；7 条 Singleton 已从 L1 移出。

## 5. 字段契约

- L1/L2 每条含 `{va, category, evidence_kind, evidence, status, tier, probe_cmd, decided_at}`；
- L3 是**类级**条目，键为 `{class, …}`（无 `va`），`decided_at` 在每条上；
- `free_func_decls` 是**声明级**条目，键为 `{va, …}`，`decided_at` 在每条上；
- 顶层 `decided_at` 只表示本表生成日，不代替 per-entry 字段。

## 6. 与 #180 对账

| 项 | #180 | 本表 | 说明 |
|---|---|---|---|
| CRT/lib | 968（919+42+1+4+2 合计） | **961** | 968 中 7 条 Singleton 移出；移除后 961 的分布以 JSON `layers[0]` 为准 |
| `imported_dll` | 1（gbMatrixStack） | **1** | `imported_dll_class` 单列 |
| `free_func_sigs` | 239 | **239** | — |
| `should_skip_class` | 177 | **177** | 逐行表 100 in L3 / 77 out（46 `_inline_` + 31 非 inline，其中 `gbMatrixStack` 1 条走 `L2c_imported_dll_class`）。JSON 另有两个不同口径的键：`should_skip_class_177_in_l3=100`（177 全表落在 L3 的数）与 `domain_class_should_skip_hits=112`（117 个 domain 类里 `should_skip_class` 命中的数） |

## 7. 永久不可自动判的类别

1. PDB 缺失的 VC6 SP 静态库私有函数（无导出名、无库标记）；
2. ICF 折叠体（多类共享同一 body，地址不指向唯一库函数）；
3. 被链接器复制进 `.text` 的 CRT 函数（名字/地址都不指向库）。

## 8. 已知残留（不进本轮验收，留给后续）

44 条 `tier=suspect` 的 `mov ecx,<全局>` 单例访问器：它们体形上像 CRT 的静态初始化桩，但全局地址是游戏数据，本质是**游戏代码被归进了 CRT 层**。本表把它们排除出自动分子（分母 961−44=917），数字上不再受污染，但层次归属上的正确修法是**把这一族从 CRT 层移回游戏层**，需要逐条看全局类型；本轮只记录，不做。
