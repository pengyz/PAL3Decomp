# unresolved 386 收尾工单：globals 余量 + import_lib 分治

生成时间：2026-12-14T02:05:00+08:00。只读分析，不写 annotations、不跑 codegen/probe。

## 0. 人口与命令

- 源：`data/status/link_census.json`，mtime **2026-12-14T01:35:56**，`generated_at=2026-12-14T01:35:56`，`len(unresolved)=386`。
- 命令：`python3 - <<` 读 JSON 取 `len(census['unresolved'])`；逐符号 VA/长度/引用站点取 `data/status/unresolved_families.json`（#718 504 行）与 `data/status/annotation_entity_orders.json`（#720 280 行），再用 PE 节表、`decomp/*.json`、`_disasm_cache`、PDB/注解补齐。
- 不重复已落 30 条：本人口是当前 386，不含已从 unresolved 消掉的符号。

| 组 | 条数 | 引用站点 | 有 VA | 有长度 | P1 | P2 | P3 | P4 |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| `global.named` | 34 | 160 | 19 | 11 | 0 | 11 | 23 | 0 |
| `data.scalar` | 7 | 38 | 6 | 0 | 0 | 0 | 7 | 0 |
| `ctor_dtor` | 24 | 68 | 20 | 19 | 0 | 15 | 9 | 0 |
| `member.other` | 23 | 59 | 21 | 20 | 0 | 20 | 3 | 0 |
| `global.sub` | 134 | 158 | 134 | 37 | 0 | 37 | 97 | 0 |
| `import.crt` | 22 | 34 | 0 | 0 | 0 | 0 | 0 | 22 |
| `data.string` | 116 | 118 | 116 | 93 | 93 | 0 | 23 | 0 |
| `member.scScriptInstance` | 6 | 6 | 1 | 1 | 0 | 1 | 5 | 0 |
| `member.SceneObj` | 3 | 3 | 3 | 3 | 0 | 3 | 0 | 0 |
| `member.WeatherEffectNode` | 17 | 17 | 17 | 17 | 0 | 0 | 0 | 17 |
| **合计** | **386** | **661** | **337** | **201** | **93** | **87** | **167** | **39** |

globals 族 = 非 import 的 **347** 行；import_lib = `import.crt`22 + `member.WeatherEffectNode`17 = **39** 行。

## 1. globals 族逐条（347 行）

长度 `未证` 的行不填猜测值；`va_source` 给出地址来源。P1/P2 的完整 JSON 片段见 `data/status/unresolved_386_orders.json` 的 `snippets`。

| # | group | 符号/名 | VA | 长度 | 引用 | 建议 type / 签名 | 证据 | 动作 |
|---:|---|---|---|---:|---:|---|---|---|
| 1 | `global.named` | `?ResetContainerState@@YAXPAVUIWnd@@@Z` | 0x004422E0 | 129 | 37 | function: 待补（0x4422E0 是构造体，非自由函数） | 0x4422E0 写 vtable 0x56ADD0、call UIWnd ctor 0x445AA0；不是自由函数 ResetContainerState | 正名/绑定为 UIFrameContainer 成员（构造体），不按自由函数发；签名待补 |
| 2 | `data.scalar` | `?_TI1_AV_Exception__@@3U_s__ThrowInfo@@A` | 未证 | 未证 | 32 | unknown | no pdb/ida/annotation match; CRT type_info | 先补镜像 VA（名称/PDB 不足以定地址） |
| 3 | `global.named` | `?sub_445E50@@YAHH@Z` | 0x00445E50 | 17 | 26 | function: ?sub_445E50@@YAHH@Z | annotation function; disasm body @0x00445e50 | decomp_plan/methods 增声明（VA+签名） |
| 4 | `ctor_dtor` | `UIWnd::UIWnd` | 0x00445AA0 | 115 | 25 | function: public: __thiscall UIWnd::UIWnd(void) | annotation UIWnd ctor 0x445AA0; PDB 0x4D4A28 is PAL3A reference only | decomp_plan/methods 增声明（VA+签名） |
| 5 | `global.named` | `?HideAll_3DE40@@YIXH@Z` | 0x0043DE40 | 32 | 16 | function: ?HideAll_3DE40@@YIXH@Z | annotation function | decomp_plan/methods 增声明（VA+签名） |
| 6 | `global.named` | `?sub_445FE0@@YAPAXPAX@Z` | 0x00445FE0 | 36 | 12 | function: ?sub_445FE0@@YAPAXPAX@Z | annotation function; disasm body @0x00445fe0 | decomp_plan/methods 增声明（VA+签名） |
| 7 | `member.other` | `CEffObj::DestroyEffect` | 0x00401800 | 1 | 12 | function: CEffObj::DestroyEffect | annotation method name | decomp_plan/methods 增声明（VA+签名） |
| 8 | `global.named` | `?PopMatrixStacks@@YIXPAX@Z` | 未证 | 未证 | 9 | function: ?PopMatrixStacks@@YIXPAX@Z | no pdb/ida/annotation match; external lib name | 先补镜像 VA（名称/PDB 不足以定地址） |
| 9 | `global.named` | `?PushMatrixStacks@@YIXPAX@Z` | 未证 | 未证 | 9 | function: ?PushMatrixStacks@@YIXPAX@Z | no pdb/ida/annotation match; external lib name | 先补镜像 VA（名称/PDB 不足以定地址） |
| 10 | `global.named` | `?NullCallback@@YAXPAX@Z` | 未证 | 未证 | 9 | function: ?NullCallback@@YAXPAX@Z | annotation function | 先补镜像 VA（名称/PDB 不足以定地址） |
| 11 | `global.sub` | `sub_43DFC0` | 0x0043DFC0 | 319 | 8 | function: ?sub_43DFC0@@YAPAVUIListBox@@PAV1@@Z | unresolved_families rows[11] @0x0043dfc0; disasm_cache.txt:82708; decomp:sub_43DFC0_0043df | decomp_plan/methods 增声明（VA+签名） |
| 12 | `global.named` | `?sub_43FEC0@@YAHPAX@Z` | 0x0043FEC0 | 63 | 8 | function: ?sub_43FEC0@@YAHPAX@Z | annotation function; disasm body @0x0043fec0 | decomp_plan/methods 增声明（VA+签名） |
| 13 | `ctor_dtor` | `UIFrameContainer::ctor` | 未证 | 未证 | 8 | function: ??0UIFrameContainer@@QAE@XZ | 0x0056ADD0 是 vtable 首槽 0x445E70/0x442890/...，不是函数地址；真 ctor 见 0x4422E0 | 删行/改用 0x4422E0 成员体；禁止按 vtable 落 plan |
| 14 | `member.other` | `UIProgressBar::ctor` | 0x00439030 | 209 | 8 | function: UIProgressBar::ctor | annotation method name | decomp_plan/methods 增声明（VA+签名） |
| 15 | `member.other` | `PalScriptWaitObj::UpdateFrame` | 0x004AF760 | 3 | 5 | function: PalScriptWaitObj::UpdateFrame | annotation method name | decomp_plan/methods 增声明（VA+签名） |
| 16 | `member.other` | `PalScriptWaitObj::GetType` | 0x0044AB00 | 4 | 5 | function: PalScriptWaitObj::GetType | annotation method name | decomp_plan/methods 增声明（VA+签名） |
| 17 | `ctor_dtor` | `PalScriptWaitObj::~PalScriptWaitObj` | 0x0044DEF0 | 20 | 5 | function: public: virtual __thiscall PalScriptWaitObj::~PalScriptWaitObj(void) | pdb ctor/dtor 0x0044DEF0 | 核镜像体与签名；VA 0x44DEF0 已存在，PDB 仅参考 |
| 18 | `global.sub` | `sub_43E120` | 0x0043E120 | 160 | 5 | function: ?sub_43E120@@YAXPAVUIListBox@@@Z | unresolved_families rows[19] @0x0043e120; disasm_cache.txt:82798; decomp:sub_43E120_0043e1 | decomp_plan/methods 增声明（VA+签名） |
| 19 | `ctor_dtor` | `UIButton::UIButton` | 0x0043F7F0 | 339 | 5 | function: public: __thiscall UIButton::UIButton(void) | annotation UIButton ctor 0x43F7F0; PDB 0x4B74C4 is PAL3A reference only | decomp_plan/methods 增声明（VA+签名） |
| 20 | `member.other` | `UIFrameWnd::BBB0` | 0x0043BBB0 | 11 | 5 | function: UIFrameWnd::BBB0 | annotation method name | decomp_plan/methods 增声明（VA+签名） |
| 21 | `member.other` | `RoleSystem::SetTargetRotation` | 0x00416490 | 77 | 5 | function: RoleSystem::SetTargetRotation | annotation method name | decomp_plan/methods 增声明（VA+签名） |
| 22 | `global.named` | `?sub_445DB0@@YAHPAX@Z` | 0x00445DB0 | 96 | 4 | function: ?sub_445DB0@@YAHPAX@Z | annotation function; disasm body @0x00445db0 | decomp_plan/methods 增声明（VA+签名） |
| 23 | `global.sub` | `sub_4A9870` | 0x004A9870 | 1602 | 3 | function: ?sub_4A9870@@YAHPAVUIListBox@@@Z | unresolved_families rows[26] @0x004a9870; disasm_cache.txt:213582; decomp:sub_4A9870_004a9 | decomp_plan/methods 增声明（VA+签名） |
| 24 | `global.sub` | `sub_5044C0` | 0x005044C0 | 35 | 3 | function: ?sub_5044C0@@YAHPAVCCCTData@@H@Z | unresolved_families rows[27] @0x005044c0; disasm_cache.txt:337518; decomp:sub_5044C0_00504 | decomp_plan/methods 增声明（VA+签名） |
| 25 | `global.sub` | `sub_4CE5C0` | 0x004CE5C0 | 未证 | 3 | function: ?sub_4CE5C0@@YAHZZ | unresolved_families rows[29] @0x004ce5c0; disasm_cache.txt:262998; decomp:缺 | 先补长度证据（decomp/PE/注解），禁猜 |
| 26 | `data.string` | `aUiCombatPointe` | 0x005E62C0 | 未证 | 2 | unknown | unresolved_families rows[31] @0x005e62c0; pdb_global 0x005E62C0 | 先补长度证据（decomp/PE/注解），禁猜 |
| 27 | `global.sub` | `sub_51A400` | 0x0051A400 | 未证 | 2 | function: ?sub_51A400@@YAHZZ | unresolved_families rows[32] @0x0051a400; disasm_cache.txt:366148; decomp:缺 | 先补长度证据（decomp/PE/注解），禁猜 |
| 28 | `global.sub` | `sub_51B6E0` | 0x0051B6E0 | 未证 | 2 | function: ?sub_51B6E0@@YAHZZ | unresolved_families rows[33] @0x0051b6e0; disasm_cache.txt:367854; decomp:缺 | 先补长度证据（decomp/PE/注解），禁猜 |
| 29 | `global.sub` | `sub_51D4A0` | 0x0051D4A0 | 176 | 2 | function: ?sub_51D4A0@@YADPAPAH@Z | unresolved_families rows[34] @0x0051d4a0; disasm_cache.txt:370465; decomp:sub_51D4A0_0051d | decomp_plan/methods 增声明（VA+签名） |
| 30 | `data.string` | `aDatascriptCbca` | 0x005E62F4 | 29 | 2 | char[29] | unresolved_families rows[36] @0x005e62f4; pdb_global 0x005E62F4 | globals.json 增条目（VA+type+source） |
| 31 | `global.sub` | `sub_511630` | 0x00511630 | 未证 | 2 | function: ?sub_511630@@YAHZZ | unresolved_families rows[38] @0x00511630; disasm_cache.txt:353681; decomp:缺 | 先补长度证据（decomp/PE/注解），禁猜 |
| 32 | `global.named` | `?gbLoadLightFile@@YAPAXPBD@Z` | 未证 | 未证 | 2 | function: ?gbLoadLightFile@@YAPAXPBD@Z | no pdb/ida/annotation match; external lib name | 先补镜像 VA（名称/PDB 不足以定地址） |
| 33 | `global.sub` | `sub_4D4EA0` | 0x004D4EA0 | 未证 | 2 | function: ?sub_4D4EA0@@YAHZZ | unresolved_families rows[41] @0x004d4ea0; disasm_cache.txt:272115; decomp:缺 | 先补长度证据（decomp/PE/注解），禁猜 |
| 34 | `global.named` | `?LogMessage@@YAPAU_iobuf@@PADZZ` | 0x004DFD20 | 216 | 2 | function: ?LogMessage@@YAPAU_iobuf@@PADZZ | annotation function | decomp_plan/methods 增声明（VA+签名） |
| 35 | `global.named` | `?sub_519BB0@@YAXPAX@Z` | 0x00519BB0 | 29 | 2 | function: ?sub_519BB0@@YAXPAX@Z | annotation function; disasm body @0x00519bb0 | decomp_plan/methods 增声明（VA+签名） |
| 36 | `ctor_dtor` | `UIPanel::ctor` | 0x00442E10 | 76 | 2 | function: ??0UIPanel@@QAE@XZ | no pdb/ida/annotation match | decomp_plan/methods 增声明（VA+签名） |
| 37 | `ctor_dtor` | `MUIDialog::MUIDialog` | 0x00584B74 | 300 | 2 | function: public: __thiscall MUIDialog::MUIDialog(void) | pdb ctor/dtor 0x00584B74 | 先补镜像 VA（PDB 地址仅 PAL3A 参考，不能直接落） |
| 38 | `global.named` | `?UIPushButton_SetParam@@YAHH@Z` | 未证 | 未证 | 2 | function: ?UIPushButton_SetParam@@YAHH@Z | annotation function | 先补镜像 VA（名称/PDB 不足以定地址） |
| 39 | `ctor_dtor` | `UISceneMap::UISceneMap` | 0x0044FFE0 | 142 | 2 | function: public: __thiscall UISceneMap::UISceneMap(void) | pdb ctor/dtor 0x004ED894 | decomp_plan/methods 增声明（VA+签名） |
| 40 | `global.named` | `?PalScript_Cleanup@@YAHZZ` | 未证 | 未证 | 2 | function: ?PalScript_Cleanup@@YAHZZ | no pdb/ida/annotation match; external lib name | 先补镜像 VA（名称/PDB 不足以定地址） |
| 41 | `member.other` | `UIScene::ctor` | 0x0043BCE0 | 300 | 2 | function: UIScene::ctor | annotation method name | decomp_plan/methods 增声明（VA+签名） |
| 42 | `global.sub` | `sub_4B70B0` | 0x004B70B0 | 未证 | 2 | function: ?sub_4B70B0@@YAHZZ | unresolved_families rows[56] @0x004b70b0; disasm_cache.txt:230794; decomp:缺 | 先补长度证据（decomp/PE/注解），禁猜 |
| 43 | `global.sub` | `sub_4B6CA0` | 0x004B6CA0 | 7 | 2 | function: ?sub_4B6CA0@@YAXPAVRenderTarget3@@PAPAX@Z | unresolved_families rows[57] @0x004b6ca0; disasm_cache.txt:230389; decomp:sub_4B6CA0_004b6 | decomp_plan/methods 增声明（VA+签名） |
| 44 | `ctor_dtor` | `RoleSystem::ctor` | 0x00420290 | 7 | 2 | function: ??0RoleSystem@@QAE@XZ | no pdb/ida/annotation match | decomp_plan/methods 增声明（VA+签名） |
| 45 | `ctor_dtor` | `PalScript::dtor` | 0x00431760 | 30 | 2 | function: ??1PalScript@@UAE@XZ | pdb ctor/dtor 0x0049F3E1 | decomp_plan/methods 增声明（VA+签名） |
| 46 | `ctor_dtor` | `CCBUICtrl::ctor` | 0x00519310 | 73 | 1 | function: ??0CCBUICtrl@@QAE@XZ | no pdb/ida/annotation match | decomp_plan/methods 增声明（VA+签名） |
| 47 | `data.scalar` | `?dword_5D8C3C@@3HA` | 0x005D8C3C | 未证 | 1 | unknown | no pdb/ida/annotation match | 先补长度证据（decomp/PE/注解），禁猜 |
| 48 | `global.sub` | `sub_5061A0` | 0x005061A0 | 185 | 1 | function: ?sub_5061A0@@YAXPAVCCCTData@@@Z | unresolved_families rows[63] @0x005061a0; disasm_cache.txt:339889; decomp:sub_5061A0_00506 | decomp_plan/methods 增声明（VA+签名） |
| 49 | `global.sub` | `sub_506260` | 0x00506260 | 102 | 1 | function: ?sub_506260@@YAPADPAVCCCTData@@H@Z | unresolved_families rows[64] @0x00506260; disasm_cache.txt:339960; decomp:sub_506260_00506 | decomp_plan/methods 增声明（VA+签名） |
| 50 | `global.sub` | `sub_508370` | 0x00508370 | 57 | 1 | function: ?sub_508370@@YAXPAVCCBCamControl@@@Z | unresolved_families rows[66] @0x00508370; disasm_cache.txt:342452; decomp:sub_508370_00508 | decomp_plan/methods 增声明（VA+签名） |
| 51 | `global.sub` | `sub_508660` | 0x00508660 | 23 | 1 | function: ?sub_508660@@YAPAHPAVCCBCamControl@@@Z | unresolved_families rows[67] @0x00508660; disasm_cache.txt:342693; decomp:sub_508660_00508 | decomp_plan/methods 增声明（VA+签名） |
| 52 | `data.string` | `aUiCombatContro_22` | 0x005DEF18 | 43 | 1 | char[43] | unresolved_families rows[68] @0x5def18; pdb_global 0x005EC890; ida_global char[43] | globals.json 增条目（VA+type+source） |
| 53 | `global.sub` | `sub_43B3E0` | 0x0043B3E0 | 194 | 1 | function: ?sub_43B3E0@@YAXPAVUIScenePanel@@@Z | unresolved_families rows[69] @0x0043b3e0; disasm_cache.txt:79080; decomp:sub_43B3E0_0043b3 | decomp_plan/methods 增声明（VA+签名） |
| 54 | `global.sub` | `sub_51D6E0` | 0x0051D6E0 | 11 | 1 | function: ?sub_51D6E0@@YAHXZ | unresolved_families rows[70] @0x0051d6e0; disasm_cache.txt:370715; decomp:sub_51D6E0_0051d | decomp_plan/methods 增声明（VA+签名） |
| 55 | `data.string` | `aUiCombatContro_25` | 0x005DF59C | 29 | 1 | char[29] | unresolved_families rows[71] @0x5df59c; pdb_global 0x005EC798; ida_global char[29] | globals.json 增条目（VA+type+source） |
| 56 | `data.string` | `aUiCombatContro_32` | 0x005DF6AC | 33 | 1 | char[33] | unresolved_families rows[72] @0x5df6ac; pdb_global 0x005EC60C; ida_global char[33] | globals.json 增条目（VA+type+source） |
| 57 | `data.string` | `aUiCombatContro_35` | 0x005DF6D0 | 34 | 1 | char[34] | unresolved_families rows[73] @0x5df6d0; pdb_global 0x005EC5A0; ida_global char[34] | globals.json 增条目（VA+type+source） |
| 58 | `data.string` | `aUiCombatContro_37` | 0x005DF6F4 | 34 | 1 | char[34] | unresolved_families rows[74] @0x5df6f4; pdb_global 0x005EB710; ida_global char[34] | globals.json 增条目（VA+type+source） |
| 59 | `data.string` | `aUiCombatContro_21` | 0x005DF718 | 35 | 1 | char[35] | unresolved_families rows[75] @0x5df718; pdb_global 0x005EC8A8; ida_global char[35] | globals.json 增条目（VA+type+source） |
| 60 | `data.string` | `aUiCombatContro_39` | 0x005DF73C | 34 | 1 | char[34] | unresolved_families rows[76] @0x5df73c; pdb_global 0x005EB64C; ida_global char[34] | globals.json 增条目（VA+type+source） |
| 61 | `member.other` | `CCBRoleState::OnMessage` | 0x00457070 | 421 | 1 | function: CCBRoleState::OnMessage | annotation method name | decomp_plan/methods 增声明（VA+签名） |
| 62 | `member.other` | `CCBRoleState::Render` | 0x00524970 | 未证 | 1 | function: CCBRoleState::Render | annotation method name | 先补长度证据（decomp/PE/注解），禁猜 |
| 63 | `global.named` | `?PauseAllStreams@@YAXPAXE@Z` | 未证 | 未证 | 1 | function: ?PauseAllStreams@@YAXPAXE@Z | annotation function | 先补镜像 VA（名称/PDB 不足以定地址） |
| 64 | `data.string` | `aRole_0` | 0x005D8948 | 5 | 1 | char[5] | unresolved_families rows[80] @0x5d8948; pdb_global 0x0057DC1C; ida_global char[5] | globals.json 增条目（VA+type+source） |
| 65 | `global.sub` | `sub_4F8480` | 0x004F8480 | 1640 | 1 | function: ?sub_4F8480@@YAHPAVCCBRoleState@@@Z | unresolved_families rows[81] @0x004f8480; disasm_cache.txt:321432; decomp:sub_4F8480_004f8 | decomp_plan/methods 增声明（VA+签名） |
| 66 | `global.sub` | `sub_4F7910` | 0x004F7910 | 1697 | 1 | function: ?sub_4F7910@@YAPAXPAVCCBRoleState@@@Z | unresolved_families rows[82] @0x004f7910; disasm_cache.txt:320578; decomp:sub_4F7910_004f7 | decomp_plan/methods 增声明（VA+签名） |
| 67 | `data.string` | `aWd018` | 0x005D8EB0 | 6 | 1 | char[6] | unresolved_families rows[87] @0x5d8eb0; pdb_global 0x005E3358; ida_global char[6] | globals.json 增条目（VA+type+source） |
| 68 | `data.string` | `aWd017` | 0x005D8EB8 | 6 | 1 | char[6] | unresolved_families rows[88] @0x5d8eb8; pdb_global 0x005E3368; ida_global char[6] | globals.json 增条目（VA+type+source） |
| 69 | `data.string` | `aWd019` | 0x005D8EC0 | 6 | 1 | char[6] | unresolved_families rows[89] @0x5d8ec0; pdb_global 0x005E3360; ida_global char[6] | globals.json 增条目（VA+type+source） |
| 70 | `global.sub` | `sub_4EFD70` | 0x004EFD70 | 260 | 1 | function: ?sub_4EFD70@@YA_NPAVCCBRoleState@@HH@Z | unresolved_families rows[90] @0x004efd70; disasm_cache.txt:309105; decomp:sub_4EFD70_004ef | decomp_plan/methods 增声明（VA+签名） |
| 71 | `data.string` | `aWd004` | 0x005D8F30 | 6 | 1 | char[6] | unresolved_families rows[91] @0x5d8f30; pdb_global 0x005E33E8; ida_global char[6] | globals.json 增条目（VA+type+source） |
| 72 | `data.string` | `aWd020` | 0x005D8F28 | 6 | 1 | char[6] | unresolved_families rows[92] @0x5d8f28; pdb_global 0x005E33E0; ida_global char[6] | globals.json 增条目（VA+type+source） |
| 73 | `data.string` | `aWd015` | 0x005D8F38 | 6 | 1 | char[6] | unresolved_families rows[93] @0x5d8f38; pdb_global 0x005E33F0; ida_global char[6] | globals.json 增条目（VA+type+source） |
| 74 | `data.string` | `aWd014` | 0x005D8F40 | 6 | 1 | char[6] | unresolved_families rows[94] @0x5d8f40; pdb_global 0x005E33F8; ida_global char[6] | globals.json 增条目（VA+type+source） |
| 75 | `data.string` | `aWd013` | 0x005D8F48 | 6 | 1 | char[6] | unresolved_families rows[95] @0x5d8f48; pdb_global 0x005E3400; ida_global char[6] | globals.json 增条目（VA+type+source） |
| 76 | `data.string` | `aWd016` | 0x005D8F50 | 6 | 1 | char[6] | unresolved_families rows[96] @0x5d8f50; pdb_global 0x005E3408; ida_global char[6] | globals.json 增条目（VA+type+source） |
| 77 | `data.string` | `aWd011` | 0x005D8F58 | 6 | 1 | char[6] | unresolved_families rows[97] @0x5d8f58; pdb_global 0x005E3410; ida_global char[6] | globals.json 增条目（VA+type+source） |
| 78 | `data.string` | `aWd012` | 0x005D8F60 | 6 | 1 | char[6] | unresolved_families rows[98] @0x5d8f60; pdb_global 0x005E3418; ida_global char[6] | globals.json 增条目（VA+type+source） |
| 79 | `data.string` | `aWd010` | 0x005D8F68 | 6 | 1 | char[6] | unresolved_families rows[99] @0x5d8f68; pdb_global 0x005E3420; ida_global char[6] | globals.json 增条目（VA+type+source） |
| 80 | `data.string` | `aWd009` | 0x005D8F70 | 6 | 1 | char[6] | unresolved_families rows[100] @0x5d8f70; pdb_global 0x005E3428; ida_global char[6] | globals.json 增条目（VA+type+source） |
| 81 | `data.string` | `aWd008` | 0x005D8F78 | 6 | 1 | char[6] | unresolved_families rows[101] @0x5d8f78; pdb_global 0x005E3430; ida_global char[6] | globals.json 增条目（VA+type+source） |
| 82 | `data.string` | `aWd007` | 0x005D8F80 | 6 | 1 | char[6] | unresolved_families rows[102] @0x5d8f80; pdb_global 0x005E3438; ida_global char[6] | globals.json 增条目（VA+type+source） |
| 83 | `data.string` | `aWd022` | 0x005D8F88 | 6 | 1 | char[6] | unresolved_families rows[103] @0x5d8f88; pdb_global 0x005E3440; ida_global char[6] | globals.json 增条目（VA+type+source） |
| 84 | `data.string` | `aWd021` | 0x005D8F90 | 6 | 1 | char[6] | unresolved_families rows[104] @0x5d8f90; pdb_global 0x005E3448; ida_global char[6] | globals.json 增条目（VA+type+source） |
| 85 | `data.string` | `aWd005` | 0x005D8F98 | 6 | 1 | char[6] | unresolved_families rows[105] @0x5d8f98; pdb_global 0x005E3450; ida_global char[6] | globals.json 增条目（VA+type+source） |
| 86 | `data.string` | `aWa014` | 0x005E5C10 | 未证 | 1 | unknown | unresolved_families rows[106] @0x005e5c10; pdb_global 0x005E5C10 | 先补长度证据（decomp/PE/注解），禁猜 |
| 87 | `data.string` | `aWa015` | 0x005E5C4C | 未证 | 1 | unknown | unresolved_families rows[109] @0x005e5c4c; pdb_global 0x005E5C4C | 先补长度证据（decomp/PE/注解），禁猜 |
| 88 | `data.string` | `aUiCombatResult_13` | 0x005DF450 | 35 | 1 | char[35] | unresolved_families rows[111] @0x5df450; pdb_global 0x005EC324; ida_global char[35] | globals.json 增条目（VA+type+source） |
| 89 | `data.string` | `aUiCombatResult` | 0x005EC584 | 未证 | 1 | unknown | unresolved_families rows[112] @0x005ec584; pdb_global 0x005EC584 | 先补长度证据（decomp/PE/注解），禁猜 |
| 90 | `global.sub` | `sub_508460` | 0x00508460 | 未证 | 1 | function: ?sub_508460@@YAHZZ | unresolved_families rows[113] @0x00508460; disasm_cache.txt:342537; decomp:缺 | 先补长度证据（decomp/PE/注解），禁猜 |
| 91 | `global.named` | `?j_Method_4D70B0@@YA_NPAX@Z` | 0x004D70B0 | 3 | 1 | function: ?j_Method_4D70B0@@YA_NPAX@Z | annotation function | decomp_plan/methods 增声明（VA+签名） |
| 92 | `data.string` | `aMiss` | 0x005E59F4 | 37 | 1 | char[37] | unresolved_families rows[116] @0x005e59f4; pdb_global 0x005E59F4 | globals.json 增条目（VA+type+source） |
| 93 | `data.string` | `aWa012` | 0x005E5BE8 | 未证 | 1 | unknown | unresolved_families rows[124] @0x005e5be8; pdb_global 0x005E5BE8 | 先补长度证据（decomp/PE/注解），禁猜 |
| 94 | `data.string` | `aWa013` | 0x005E5BF0 | 未证 | 1 | unknown | unresolved_families rows[125] @0x005e5bf0; pdb_global 0x005E5BF0 | 先补长度证据（decomp/PE/注解），禁猜 |
| 95 | `data.string` | `aFleesuccess` | 0x005DB764 | 12 | 1 | char[12] | unresolved_families rows[127] @0x005db764; disasm_cache.txt:334934; 502530:	68 64 b7 5d 00 | globals.json 增条目（VA+type+source） |
| 96 | `global.named` | `?ProcessKeyboard@@YAXH@Z` | 0x0041C710 | 487 | 1 | function: ?ProcessKeyboard@@YAXH@Z | annotation function | decomp_plan/methods 增声明（VA+签名） |
| 97 | `global.named` | `?compiler_init_00509230@@YAXXZ` | 0x00509230 | 未证 | 1 | function: ?compiler_init_00509230@@YAXXZ | annotation function | 先补长度证据（decomp/PE/注解），禁猜 |
| 98 | `data.string` | `aStore` | 0x005DBE58 | 6 | 1 | char[6] | unresolved_families rows[133] @0x005dbe58; disasm_cache.txt:343820; 5093a5:	68 58 be 5d 00 | globals.json 增条目（VA+type+source） |
| 99 | `data.string` | `aWork1` | 0x005DBE68 | 6 | 1 | char[6] | unresolved_families rows[134] @0x005dbe68; disasm_cache.txt:343814; 50938b:	68 68 be 5d 00 | globals.json 增条目（VA+type+source） |
| 100 | `data.string` | `aWork` | 0x005DBE70 | 5 | 1 | char[5] | unresolved_families rows[135] @0x005dbe70; disasm_cache.txt:343811; 50937e:	68 70 be 5d 00 | globals.json 增条目（VA+type+source） |
| 101 | `data.string` | `aWe014` | 0x005DBECC | 6 | 1 | char[6] | unresolved_families rows[156] @0x5dbecc; pdb_global 0x005E7648; ida_global char[] | globals.json 增条目（VA+type+source） |
| 102 | `data.string` | `aWe013` | 0x005DBED4 | 6 | 1 | char[6] | unresolved_families rows[159] @0x5dbed4; ida_global char[] | globals.json 增条目（VA+type+source） |
| 103 | `data.string` | `aWe012` | 0x005DBEDC | 6 | 1 | char[6] | unresolved_families rows[160] @0x5dbedc; ida_global char[] | globals.json 增条目（VA+type+source） |
| 104 | `data.string` | `aWd029` | 0x005DBEE8 | 6 | 1 | char[6] | unresolved_families rows[174] @0x005dbee8; disasm_cache.txt:350149; 50e7dd:	68 e8 be 5d 00 | globals.json 增条目（VA+type+source） |
| 105 | `data.string` | `aWd026` | 0x005E7690 | 未证 | 1 | unknown | unresolved_families rows[175] @0x005e7690; pdb_global 0x005E7690 | 先补长度证据（decomp/PE/注解），禁猜 |
| 106 | `data.string` | `aWd027` | 0x005E7680 | 未证 | 1 | unknown | unresolved_families rows[176] @0x005e7680; pdb_global 0x005E7680 | 先补长度证据（decomp/PE/注解），禁猜 |
| 107 | `data.string` | `aWd024` | 0x005E7674 | 未证 | 1 | unknown | unresolved_families rows[177] @0x005e7674; pdb_global 0x005E7674 | 先补长度证据（decomp/PE/注解），禁猜 |
| 108 | `data.string` | `aWd030` | 0x005E7698 | 未证 | 1 | unknown | unresolved_families rows[178] @0x005e7698; pdb_global 0x005E7698 | 先补长度证据（decomp/PE/注解），禁猜 |
| 109 | `data.string` | `aWd028` | 0x005E76A8 | 未证 | 1 | unknown | unresolved_families rows[179] @0x005e76a8; pdb_global 0x005E76A8 | 先补长度证据（decomp/PE/注解），禁猜 |
| 110 | `data.string` | `aWd025` | 0x005DBF18 | 6 | 1 | char[6] | unresolved_families rows[180] @0x005dbf18; disasm_cache.txt:350098; 50e70a:	68 18 bf 5d 00 | globals.json 增条目（VA+type+source） |
| 111 | `data.string` | `aWd023` | 0x005E7688 | 未证 | 1 | unknown | unresolved_families rows[181] @0x005e7688; pdb_global 0x005E7688 | 先补长度证据（decomp/PE/注解），禁猜 |
| 112 | `data.string` | `aWe020` | 0x005E76B8 | 未证 | 1 | unknown | unresolved_families rows[182] @0x005e76b8; pdb_global 0x005E76B8 | 先补长度证据（decomp/PE/注解），禁猜 |
| 113 | `data.string` | `aWe033` | 0x005E76D0 | 未证 | 1 | unknown | unresolved_families rows[183] @0x005e76d0; pdb_global 0x005E76D0 | 先补长度证据（decomp/PE/注解），禁猜 |
| 114 | `global.sub` | `sub_5057B0` | 0x005057B0 | 未证 | 1 | function: ?sub_5057B0@@YAHZZ | unresolved_families rows[187] @0x005057b0; disasm_cache.txt:339156; decomp:缺 | 先补长度证据（decomp/PE/注解），禁猜 |
| 115 | `global.sub` | `sub_4E7D70` | 0x004E7D70 | 1746 | 1 | function: ?sub_4E7D70@@YAJPAVCCCTData@@@Z | unresolved_families rows[188] @0x004e7d70; disasm_cache.txt:298269; decomp:sub_4E7D70_004e | decomp_plan/methods 增声明（VA+签名） |
| 116 | `global.sub` | `sub_4CEA40` | 0x004CEA40 | 未证 | 1 | function: ?sub_4CEA40@@YAHZZ | unresolved_families rows[189] @0x004cea40; disasm_cache.txt:263392; decomp:缺 | 先补长度证据（decomp/PE/注解），禁猜 |
| 117 | `global.sub` | `sub_4CE2A0` | 0x004CE2A0 | 153 | 1 | function: ?sub_4CE2A0@@YAXPAVCEffMgr@@@Z | unresolved_families rows[190] @0x004ce2a0; disasm_cache.txt:262723; decomp:sub_4CE2A0_004c | decomp_plan/methods 增声明（VA+签名） |
| 118 | `global.sub` | `sub_4CE970` | 0x004CE970 | 未证 | 1 | function: ?sub_4CE970@@YAHZZ | unresolved_families rows[191] @0x004ce970; disasm_cache.txt:263322; decomp:缺 | 先补长度证据（decomp/PE/注解），禁猜 |
| 119 | `global.sub` | `sub_4CE8A0` | 0x004CE8A0 | 未证 | 1 | function: ?sub_4CE8A0@@YAHZZ | unresolved_families rows[192] @0x004ce8a0; disasm_cache.txt:263254; decomp:缺 | 先补长度证据（decomp/PE/注解），禁猜 |
| 120 | `global.sub` | `sub_4CE7F0` | 0x004CE7F0 | 未证 | 1 | function: ?sub_4CE7F0@@YAHZZ | unresolved_families rows[193] @0x004ce7f0; disasm_cache.txt:263187; decomp:缺 | 先补长度证据（decomp/PE/注解），禁猜 |
| 121 | `ctor_dtor` | `RoleCamera::ctor` | 未证 | 未证 | 1 | function: ??0RoleCamera@@QAE@XZ | pdb ctor/dtor 0x0044F074 | 先补镜像 VA（名称/PDB 不足以定地址） |
| 122 | `data.string` | `aCouldnTOpenEff_0` | 0x005DBC2C | 38 | 1 | char[38] | unresolved_families rows[195] @0x5dbc2c; pdb_global 0x005E6A60; ida_global char[] | globals.json 增条目（VA+type+source） |
| 123 | `data.string` | `aCbdataEfflinke` | 0x005DBC80 | 21 | 1 | char[21] | unresolved_families rows[196] @0x5dbc80; pdb_global 0x005E6AB0; ida_global char[] | globals.json 增条目（VA+type+source） |
| 124 | `data.string` | `aCouldnTOpenCbE_0` | 0x005DBC98 | 33 | 1 | char[33] | unresolved_families rows[197] @0x5dbc98; pdb_global 0x005E6AC8; ida_global char[] | globals.json 增条目（VA+type+source） |
| 125 | `global.named` | `?compiler_init_005090A0@@YAXXZ` | 0x005090A0 | 未证 | 1 | function: ?compiler_init_005090A0@@YAXXZ | annotation function | 先补长度证据（decomp/PE/注解），禁猜 |
| 126 | `global.sub` | `sub_5084C0` | 0x005084C0 | 403 | 1 | function: ?sub_5084C0@@YA_NPAVCCBCamControl@@@Z | unresolved_families rows[199] @0x005084c0; disasm_cache.txt:342568; decomp:sub_5084C0_0050 | decomp_plan/methods 增声明（VA+签名） |
| 127 | `global.sub` | `sub_5083B0` | 0x005083B0 | 161 | 1 | function: ?sub_5083B0@@YAHPAVCCBCamControl@@H@Z | unresolved_families rows[200] @0x005083b0; disasm_cache.txt:342472; decomp:sub_5083B0_0050 | decomp_plan/methods 增声明（VA+签名） |
| 128 | `global.sub` | `sub_511E20` | 0x00511E20 | 未证 | 1 | function: ?sub_511E20@@YAHZZ | unresolved_families rows[201] @0x00511e20; disasm_cache.txt:354359; decomp:缺 | 先补长度证据（decomp/PE/注解），禁猜 |
| 129 | `data.string` | `aCouldnTCreateT` | 0x005DBF54 | 52 | 1 | char[52] | unresolved_families rows[202] @0x5dbf54; ida_global char[] | globals.json 增条目（VA+type+source） |
| 130 | `data.string` | `aCbsceneFivelin` | 0x005DBFB0 | 30 | 1 | char[30] | unresolved_families rows[203] @0x5dbfb0; ida_global char[30] | globals.json 增条目（VA+type+source） |
| 131 | `data.string` | `aCbsceneFivelin_0` | 0x005DBFD0 | 23 | 1 | char[23] | unresolved_families rows[204] @0x5dbfd0; ida_global char[23] | globals.json 增条目（VA+type+source） |
| 132 | `data.string` | `aGfxscriptAddit_1` | 0x005DBFE8 | 28 | 1 | char[28] | unresolved_families rows[205] @0x5dbfe8; ida_global char[] | globals.json 增条目（VA+type+source） |
| 133 | `data.string` | `aCbscene` | 0x005DC05C | 9 | 1 | char[9] | unresolved_families rows[206] @0x005dc05c; disasm_cache.txt:353487; 5113bb:	bf 5c c0 5d 00 | globals.json 增条目（VA+type+source） |
| 134 | `data.string` | `aFivelineup` | 0x005DC088 | 11 | 1 | char[11] | unresolved_families rows[207] @0x5dc088; ida_global char[] | globals.json 增条目（VA+type+source） |
| 135 | `data.string` | `aEnemyfivelineu` | 0x005DC094 | 16 | 1 | char[16] | unresolved_families rows[208] @0x5dc094; ida_global char[] | globals.json 增条目（VA+type+source） |
| 136 | `data.string` | `aRadius` | 0x005DC0A4 | 7 | 1 | char[7] | unresolved_families rows[209] @0x5dc0a4; ida_global char[] | globals.json 增条目（VA+type+source） |
| 137 | `global.named` | `?compiler_init_00511CA0@@YAHXZ` | 0x00511CA0 | 未证 | 1 | function: ?compiler_init_00511CA0@@YAHXZ | annotation function | 先补长度证据（decomp/PE/注解），禁猜 |
| 138 | `ctor_dtor` | `UICoverFrm::UICoverFrm` | 0x0052BA10 | 412 | 1 | function: public: __thiscall UICoverFrm::UICoverFrm(void) | pdb ctor/dtor 0x004DD004 | decomp_plan/methods 增声明（VA+签名） |
| 139 | `data.string` | `aShadowTga_0` | 0x005DC254 | 11 | 1 | char[11] | unresolved_families rows[212] @0x5dc254; ida_global char[11] | globals.json 增条目（VA+type+source） |
| 140 | `global.named` | `?compiler_init_00512420@@YAHXZ` | 0x00512420 | 未证 | 1 | function: ?compiler_init_00512420@@YAHXZ | annotation function | 先补长度证据（decomp/PE/注解），禁猜 |
| 141 | `data.string` | `aEffectCombat10` | 0x005EA9F4 | 9 | 1 | char[9] | unresolved_families rows[214] @0x005ea9f4; pdb_global 0x005EA9F4 | globals.json 增条目（VA+type+source） |
| 142 | `global.sub` | `sub_4C5980` | 0x004C5980 | 未证 | 1 | function: ?sub_4C5980@@YAHZZ | unresolved_families rows[215] @0x004c5980; disasm_cache.txt:250891; decomp:缺 | 先补长度证据（decomp/PE/注解），禁猜 |
| 143 | `global.sub` | `sub_5163D0` | 0x005163D0 | 未证 | 1 | function: ?sub_5163D0@@YAHZZ | unresolved_families rows[216] @0x005163d0; disasm_cache.txt:360618; decomp:缺 | 先补长度证据（decomp/PE/注解），禁猜 |
| 144 | `global.sub` | `sub_51D5C0` | 0x0051D5C0 | 未证 | 1 | function: ?sub_51D5C0@@YAHZZ | unresolved_families rows[217] @0x0051d5c0; disasm_cache.txt:370570; decomp:缺 | 先补长度证据（decomp/PE/注解），禁猜 |
| 145 | `global.sub` | `sub_4EC830` | 0x004EC830 | 209 | 1 | function: ?sub_4EC830@@YADPAVCCBRoleState@@@Z | unresolved_families rows[218] @0x004ec830; disasm_cache.txt:304684; decomp:sub_4EC830_004e | decomp_plan/methods 增声明（VA+签名） |
| 146 | `global.sub` | `sub_4FD290` | 0x004FD290 | 316 | 1 | function: ?sub_4FD290@@YAHPAPAVCEffectSystem@@H@Z | unresolved_families rows[220] @0x004fd290; disasm_cache.txt:328032; decomp:sub_4FD290_004f | decomp_plan/methods 增声明（VA+签名） |
| 147 | `global.sub` | `sub_515C90` | 0x00515C90 | 未证 | 1 | function: ?sub_515C90@@YAHZZ | unresolved_families rows[221] @0x00515c90; disasm_cache.txt:359975; decomp:缺 | 先补长度证据（decomp/PE/注解），禁猜 |
| 148 | `global.sub` | `sub_516170` | 0x00516170 | 未证 | 1 | function: ?sub_516170@@YAHZZ | unresolved_families rows[222] @0x00516170; disasm_cache.txt:360463; decomp:缺 | 先补长度证据（decomp/PE/注解），禁猜 |
| 149 | `data.string` | `aUiCombatResult_15` | 0x005EAF08 | 未证 | 1 | unknown | unresolved_families rows[223] @0x005eaf08; pdb_global 0x005EAF08 | 先补长度证据（decomp/PE/注解），禁猜 |
| 150 | `data.string` | `aUiCombatResult_14` | 0x005EAF28 | 未证 | 1 | unknown | unresolved_families rows[224] @0x005eaf28; pdb_global 0x005EAF28 | 先补长度证据（decomp/PE/注解），禁猜 |
| 151 | `data.string` | `aUiCombatStateS_5` | 0x005DEA3C | 39 | 1 | char[39] | unresolved_families rows[225] @0x5dea3c; pdb_global 0x005EB134; ida_global char[39] | globals.json 增条目（VA+type+source） |
| 152 | `data.string` | `aUiCombatStateS_3` | 0x005DEA64 | 37 | 1 | char[37] | unresolved_families rows[226] @0x5dea64; pdb_global 0x005EB184; ida_global char[37] | globals.json 增条目（VA+type+source） |
| 153 | `data.string` | `aUiCombatStateS_6` | 0x005DEA8C | 36 | 1 | char[36] | unresolved_families rows[227] @0x5dea8c; pdb_global 0x005EB10C; ida_global char[36] | globals.json 增条目（VA+type+source） |
| 154 | `data.string` | `aUiCombatStateS_7` | 0x005DEAB0 | 35 | 1 | char[35] | unresolved_families rows[228] @0x5deab0; pdb_global 0x005EB0E4; ida_global char[35] | globals.json 增条目（VA+type+source） |
| 155 | `data.string` | `aUiCombatStateS_8` | 0x005DEAD4 | 37 | 1 | char[37] | unresolved_families rows[229] @0x5dead4; pdb_global 0x005EB0BC; ida_global char[37] | globals.json 增条目（VA+type+source） |
| 156 | `data.string` | `aUiCombatStateS_9` | 0x005DEAFC | 34 | 1 | char[34] | unresolved_families rows[230] @0x5deafc; pdb_global 0x005EB098; ida_global char[34] | globals.json 增条目（VA+type+source） |
| 157 | `data.string` | `aUiCombatStateS_10` | 0x005DEB20 | 36 | 1 | char[36] | unresolved_families rows[231] @0x5deb20; pdb_global 0x005EB070; ida_global char[36] | globals.json 增条目（VA+type+source） |
| 158 | `data.string` | `aUiCombatStateS_11` | 0x005DEB44 | 36 | 1 | char[36] | unresolved_families rows[232] @0x5deb44; pdb_global 0x005EB04C; ida_global char[36] | globals.json 增条目（VA+type+source） |
| 159 | `data.string` | `aUiCombatStateS_12` | 0x005DEB68 | 37 | 1 | char[37] | unresolved_families rows[233] @0x5deb68; pdb_global 0x005EB028; ida_global char[37] | globals.json 增条目（VA+type+source） |
| 160 | `data.string` | `aUiCombatStateS_13` | 0x005DEB90 | 36 | 1 | char[36] | unresolved_families rows[234] @0x5deb90; pdb_global 0x005EB004; ida_global char[36] | globals.json 增条目（VA+type+source） |
| 161 | `data.string` | `aUiCombatStateS_14` | 0x005DEBB4 | 37 | 1 | char[37] | unresolved_families rows[235] @0x5debb4; pdb_global 0x005EAFDC; ida_global char[37] | globals.json 增条目（VA+type+source） |
| 162 | `data.string` | `aUiCombatStateS_4` | 0x005DEBDC | 38 | 1 | char[38] | unresolved_families rows[236] @0x5debdc; pdb_global 0x005EB15C; ida_global char[38] | globals.json 增条目（VA+type+source） |
| 163 | `data.string` | `aUiCombatStateS_15` | 0x005DEC04 | 38 | 1 | char[38] | unresolved_families rows[237] @0x5dec04; pdb_global 0x005EAFB8; ida_global char[38] | globals.json 增条目（VA+type+source） |
| 164 | `data.string` | `aUiCombatStateS_16` | 0x005DEC2C | 39 | 1 | char[39] | unresolved_families rows[238] @0x5dec2c; pdb_global 0x005EAF94; ida_global char[39] | globals.json 增条目（VA+type+source） |
| 165 | `data.string` | `aUiCombatStateS_17` | 0x005DEC54 | 39 | 1 | char[39] | unresolved_families rows[239] @0x5dec54; pdb_global 0x005EAF6C; ida_global char[39] | globals.json 增条目（VA+type+source） |
| 166 | `data.string` | `aUiCombatStateS_18` | 0x005DEC7C | 41 | 1 | char[41] | unresolved_families rows[240] @0x5dec7c; pdb_global 0x005EAF44; ida_global char[41] | globals.json 增条目（VA+type+source） |
| 167 | `data.string` | `aUiCombatStateS_19` | 0x005DECA8 | 41 | 1 | char[41] | unresolved_families rows[241] @0x5deca8; ida_global char[41] | globals.json 增条目（VA+type+source） |
| 168 | `data.string` | `aUiCombatStateS_20` | 0x005DECD4 | 40 | 1 | char[40] | unresolved_families rows[242] @0x5decd4; ida_global char[40] | globals.json 增条目（VA+type+source） |
| 169 | `data.string` | `aUiCombatStateS_21` | 0x005DECFC | 40 | 1 | char[40] | unresolved_families rows[243] @0x5decfc; ida_global char[40] | globals.json 增条目（VA+type+source） |
| 170 | `data.string` | `aUiCombatStateS` | 0x005EB894 | 未证 | 1 | unknown | unresolved_families rows[244] @0x005eb894; pdb_global 0x005EB894 | 先补长度证据（decomp/PE/注解），禁猜 |
| 171 | `data.string` | `aUiCombatStateS_0` | 0x005EB204 | 未证 | 1 | unknown | unresolved_families rows[245] @0x005eb204; pdb_global 0x005EB204 | 先补长度证据（decomp/PE/注解），禁猜 |
| 172 | `data.string` | `aUiCombatDialog` | 0x00571FE4 | 未证 | 1 | unknown | unresolved_families rows[246] @0x00571fe4; pdb_global 0x00571FE4 | 先补长度证据（decomp/PE/注解），禁猜 |
| 173 | `data.string` | `aUiCombatTrickn_0` | 0x005EB430 | 未证 | 1 | unknown | unresolved_families rows[247] @0x005eb430; pdb_global 0x005EB430 | 先补长度证据（decomp/PE/注解），禁猜 |
| 174 | `data.string` | `aUiCombatTrickn` | 0x005EB450 | 未证 | 1 | unknown | unresolved_families rows[248] @0x005eb450; pdb_global 0x005EB450 | 先补长度证据（decomp/PE/注解），禁猜 |
| 175 | `data.string` | `aUiCombatResult_11` | 0x005DF408 | 35 | 1 | char[35] | unresolved_families rows[249] @0x5df408; pdb_global 0x005EC374; ida_global char[35] | globals.json 增条目（VA+type+source） |
| 176 | `data.string` | `aUiCombatResult_7` | 0x005DF320 | 38 | 1 | char[38] | unresolved_families rows[250] @0x5df320; pdb_global 0x005EC40C; ida_global char[38] | globals.json 增条目（VA+type+source） |
| 177 | `data.string` | `aUiCombatResult_8` | 0x005DF348 | 37 | 1 | char[37] | unresolved_families rows[251] @0x5df348; pdb_global 0x005EC3E8; ida_global char[37] | globals.json 增条目（VA+type+source） |
| 178 | `data.string` | `aUiCombatResult_5` | 0x005DF370 | 36 | 1 | char[36] | unresolved_families rows[252] @0x5df370; pdb_global 0x005EC454; ida_global char[36] | globals.json 增条目（VA+type+source） |
| 179 | `data.string` | `aUiCombatResult_9` | 0x005DF394 | 37 | 1 | char[37] | unresolved_families rows[253] @0x5df394; pdb_global 0x005EC3C0; ida_global char[37] | globals.json 增条目（VA+type+source） |
| 180 | `data.string` | `aUiCombatResult_6` | 0x005DF3BC | 39 | 1 | char[39] | unresolved_families rows[254] @0x5df3bc; pdb_global 0x005EC430; ida_global char[39] | globals.json 增条目（VA+type+source） |
| 181 | `data.string` | `aUiCombatResult_10` | 0x005DF3E4 | 36 | 1 | char[36] | unresolved_families rows[255] @0x5df3e4; pdb_global 0x005EC398; ida_global char[36] | globals.json 增条目（VA+type+source） |
| 182 | `data.string` | `aUiCombatResult_12` | 0x005DF42C | 35 | 1 | char[35] | unresolved_families rows[256] @0x5df42c; pdb_global 0x005EC34C; ida_global char[35] | globals.json 增条目（VA+type+source） |
| 183 | `global.sub` | `sub_519180` | 0x00519180 | 未证 | 1 | function: ?sub_519180@@YAHZZ | unresolved_families rows[257] @0x00519180; disasm_cache.txt:364530; decomp:缺 | 先补长度证据（decomp/PE/注解），禁猜 |
| 184 | `global.named` | `?accessor_004792D0@@YAHXZ` | 0x004792D0 | 未证 | 1 | function: ?accessor_004792D0@@YAHXZ | annotation function | 先补长度证据（decomp/PE/注解），禁猜 |
| 185 | `global.sub` | `sub_4C55F0` | 0x004C55F0 | 未证 | 1 | function: ?sub_4C55F0@@YAHZZ | unresolved_families rows[262] @0x004c55f0; disasm_cache.txt:250507; decomp:缺 | 先补长度证据（decomp/PE/注解），禁猜 |
| 186 | `global.sub` | `sub_4CAD10` | 0x004CAD10 | 未证 | 1 | function: ?sub_4CAD10@@YAHZZ | unresolved_families rows[263] @0x004cad10; disasm_cache.txt:258100; decomp:缺 | 先补长度证据（decomp/PE/注解），禁猜 |
| 187 | `global.sub` | `sub_4CB0C0` | 0x004CB0C0 | 未证 | 1 | function: ?sub_4CB0C0@@YAHZZ | unresolved_families rows[264] @0x004cb0c0; disasm_cache.txt:258431; decomp:缺 | 先补长度证据（decomp/PE/注解），禁猜 |
| 188 | `global.sub` | `sub_4CB000` | 0x004CB000 | 未证 | 1 | function: ?sub_4CB000@@YAHZZ | unresolved_families rows[265] @0x004cb000; disasm_cache.txt:258357; decomp:缺 | 先补长度证据（decomp/PE/注解），禁猜 |
| 189 | `global.sub` | `sub_4CAC70` | 0x004CAC70 | 未证 | 1 | function: ?sub_4CAC70@@YAHZZ | unresolved_families rows[269] @0x004cac70; disasm_cache.txt:258035; decomp:缺 | 先补长度证据（decomp/PE/注解），禁猜 |
| 190 | `global.sub` | `sub_4CABE0` | 0x004CABE0 | 未证 | 1 | function: ?sub_4CABE0@@YAHZZ | unresolved_families rows[270] @0x004cabe0; disasm_cache.txt:257991; decomp:缺 | 先补长度证据（decomp/PE/注解），禁猜 |
| 191 | `global.sub` | `sub_4CAB30` | 0x004CAB30 | 未证 | 1 | function: ?sub_4CAB30@@YAHZZ | unresolved_families rows[271] @0x004cab30; disasm_cache.txt:257925; decomp:缺 | 先补长度证据（decomp/PE/注解），禁猜 |
| 192 | `global.sub` | `sub_4CB130` | 0x004CB130 | 未证 | 1 | function: ?sub_4CB130@@YAHZZ | unresolved_families rows[275] @0x004cb130; disasm_cache.txt:258488; decomp:缺 | 先补长度证据（decomp/PE/注解），禁猜 |
| 193 | `global.sub` | `sub_4CCD10` | 0x004CCD10 | 未证 | 1 | function: ?sub_4CCD10@@YAHZZ | unresolved_families rows[276] @0x004ccd10; disasm_cache.txt:260800; decomp:缺 | 先补长度证据（decomp/PE/注解），禁猜 |
| 194 | `global.sub` | `sub_4CCC60` | 0x004CCC60 | 未证 | 1 | function: ?sub_4CCC60@@YAHZZ | unresolved_families rows[277] @0x004ccc60; disasm_cache.txt:260734; decomp:缺 | 先补长度证据（decomp/PE/注解），禁猜 |
| 195 | `global.sub` | `sub_4CD500` | 0x004CD500 | 未证 | 1 | function: ?sub_4CD500@@YAHZZ | unresolved_families rows[278] @0x004cd500; disasm_cache.txt:261469; decomp:缺 | 先补长度证据（decomp/PE/注解），禁猜 |
| 196 | `global.sub` | `sub_4CD3D0` | 0x004CD3D0 | 未证 | 1 | function: ?sub_4CD3D0@@YAHZZ | unresolved_families rows[282] @0x004cd3d0; disasm_cache.txt:261365; decomp:缺 | 先补长度证据（decomp/PE/注解），禁猜 |
| 197 | `global.sub` | `sub_4CD340` | 0x004CD340 | 未证 | 1 | function: ?sub_4CD340@@YAHZZ | unresolved_families rows[283] @0x004cd340; disasm_cache.txt:261297; decomp:缺 | 先补长度证据（decomp/PE/注解），禁猜 |
| 198 | `member.other` | `CEffMgr::InitEffClass` | 0x004CDED0 | 245 | 1 | function: CEffMgr::InitEffClass | annotation method name | decomp_plan/methods 增声明（VA+签名） |
| 199 | `global.sub` | `sub_4D5A00` | 0x004D5A00 | 未证 | 1 | function: ?sub_4D5A00@@YAHZZ | unresolved_families rows[285] @0x004d5a00; disasm_cache.txt:273210; decomp:缺 | 先补长度证据（decomp/PE/注解），禁猜 |
| 200 | `global.sub` | `sub_4D1FD0` | 0x004D1FD0 | 未证 | 1 | function: ?sub_4D1FD0@@YAHZZ | unresolved_families rows[289] @0x004d1fd0; disasm_cache.txt:268143; decomp:缺 | 先补长度证据（decomp/PE/注解），禁猜 |
| 201 | `global.sub` | `sub_4D3010` | 0x004D3010 | 未证 | 1 | function: ?sub_4D3010@@YAHZZ | unresolved_families rows[293] @0x004d3010; PAL3.exe:0xd3010 first=53 8b d9 55 56 8b 4b 20  | 先补长度证据（decomp/PE/注解），禁猜 |
| 202 | `global.sub` | `sub_4D36C0` | 0x004D36C0 | 未证 | 1 | function: ?sub_4D36C0@@YAHZZ | unresolved_families rows[294] @0x004d36c0; PAL3.exe:0xd36c0 first=53 8b d9 55 56 8b 4b 20  | 先补长度证据（decomp/PE/注解），禁猜 |
| 203 | `global.sub` | `sub_4D35E0` | 0x004D35E0 | 未证 | 1 | function: ?sub_4D35E0@@YAHZZ | unresolved_families rows[295] @0x004d35e0; disasm_cache.txt:269977; decomp:缺 | 先补长度证据（decomp/PE/注解），禁猜 |
| 204 | `member.other` | `CEffSParticle::CreateTask` | 0x004D5860 | 8 | 1 | function: CEffSParticle::CreateTask | annotation method name; pdb member 0x00605CC6 | decomp_plan/methods 增声明（VA+签名） |
| 205 | `member.other` | `CEffSParticle::UpdateFrame_4d4fc0` | 0x004D4FC0 | 488 | 1 | function: CEffSParticle::UpdateFrame_4d4fc0 | annotation method name | decomp_plan/methods 增声明（VA+签名） |
| 206 | `member.other` | `CEffShock::UpdateTasks` | 0x004D4DE0 | 8 | 1 | function: CEffShock::UpdateTasks | annotation method name | decomp_plan/methods 增声明（VA+签名） |
| 207 | `global.sub` | `sub_4D48B0` | 0x004D48B0 | 未证 | 1 | function: ?sub_4D48B0@@YAHZZ | unresolved_families rows[299] @0x004d48b0; disasm_cache.txt:271534; decomp:缺 | 先补长度证据（decomp/PE/注解），禁猜 |
| 208 | `global.sub` | `sub_4D4AB0` | 0x004D4AB0 | 未证 | 1 | function: ?sub_4D4AB0@@YAHZZ | unresolved_families rows[300] @0x004d4ab0; disasm_cache.txt:271694; decomp:缺 | 先补长度证据（decomp/PE/注解），禁猜 |
| 209 | `global.sub` | `sub_4C5910` | 0x004C5910 | 未证 | 1 | function: ?sub_4C5910@@YAHZZ | unresolved_families rows[304] @0x004c5910; disasm_cache.txt:250840; decomp:缺 | 先补长度证据（decomp/PE/注解），禁猜 |
| 210 | `global.sub` | `sub_4C5940` | 0x004C5940 | 未证 | 1 | function: ?sub_4C5940@@YAHZZ | unresolved_families rows[305] @0x004c5940; disasm_cache.txt:250862; decomp:缺 | 先补长度证据（decomp/PE/注解），禁猜 |
| 211 | `global.sub` | `sub_4C5DE0` | 0x004C5DE0 | 60 | 1 | function: ?sub_4C5DE0@@YAHZZ | unresolved_families rows[306] @0x004c5de0; disasm_cache.txt:251352; decomp:CEffectSystem_s | decomp_plan/methods 增声明（VA+签名） |
| 212 | `global.sub` | `sub_4C60E0` | 0x004C60E0 | 未证 | 1 | function: ?sub_4C60E0@@YAHZZ | unresolved_families rows[307] @0x004c60e0; disasm_cache.txt:251620; decomp:缺 | 先补长度证据（decomp/PE/注解），禁猜 |
| 213 | `global.sub` | `sub_4C5D00` | 0x004C5D00 | 未证 | 1 | function: ?sub_4C5D00@@YAHZZ | unresolved_families rows[308] @0x004c5d00; disasm_cache.txt:251257; decomp:缺 | 先补长度证据（decomp/PE/注解），禁猜 |
| 214 | `member.other` | `CEffgbParticle::UpdateFrame_4c8bf0` | 0x004C8BF0 | 533 | 1 | function: CEffgbParticle::UpdateFrame_4c8bf0 | annotation method name | decomp_plan/methods 增声明（VA+签名） |
| 215 | `global.sub` | `sub_4C9320` | 0x004C9320 | 未证 | 1 | function: ?sub_4C9320@@YAHZZ | unresolved_families rows[311] @0x004c9320; PAL3.exe:0xc9320 first=53 8b d9 55 56 8b 4b 20  | 先补长度证据（decomp/PE/注解），禁猜 |
| 216 | `global.sub` | `sub_4C90C0` | 0x004C90C0 | 未证 | 1 | function: ?sub_4C90C0@@YAHZZ | unresolved_families rows[312] @0x004c90c0; disasm_cache.txt:255750; decomp:缺 | 先补长度证据（decomp/PE/注解），禁猜 |
| 217 | `global.named` | `?DirectInput8Create@@YAHZZ` | 未证 | 未证 | 1 | function: ?DirectInput8Create@@YAHZZ | no pdb/ida/annotation match; external lib name | 先补镜像 VA（名称/PDB 不足以定地址） |
| 218 | `global.sub` | `sub_404380` | 0x00404380 | 未证 | 1 | function: ?sub_404380@@YAHZZ | unresolved_families rows[314] @0x00404380; disasm_cache.txt:4912; decomp:缺 | 先补长度证据（decomp/PE/注解），禁猜 |
| 219 | `global.sub` | `sub_404350` | 0x00404350 | 未证 | 1 | function: ?sub_404350@@YAHZZ | unresolved_families rows[315] @0x00404350; disasm_cache.txt:4890; decomp:缺 | 先补长度证据（decomp/PE/注解），禁猜 |
| 220 | `global.named` | `?FileSysInit@@YAHZZ` | 未证 | 未证 | 1 | function: ?FileSysInit@@YAHZZ | no pdb/ida/annotation match; external lib name | 先补镜像 VA（名称/PDB 不足以定地址） |
| 221 | `global.sub` | `sub_44F4C0` | 0x0044F4C0 | 231 | 1 | function: ?sub_44F4C0@@YAHZZ | unresolved_families rows[317] @0x0044f4c0; disasm_cache.txt:105203; decomp:UIGameFrm_sub_4 | decomp_plan/methods 增声明（VA+签名） |
| 222 | `global.sub` | `sub_4C5CD0` | 0x004C5CD0 | 未证 | 1 | function: ?sub_4C5CD0@@YAHZZ | unresolved_families rows[318] @0x004c5cd0; disasm_cache.txt:251224; decomp:缺 | 先补长度证据（decomp/PE/注解），禁猜 |
| 223 | `global.sub` | `sub_53D1D0` | 0x0053D1D0 | 未证 | 1 | function: ?sub_53D1D0@@YAHZZ | unresolved_families rows[319] @0x0053d1d0; disasm_cache.txt:411351; decomp:缺 | 先补长度证据（decomp/PE/注解），禁猜 |
| 224 | `ctor_dtor` | `JusticeBookUI::JusticeBookUI` | 0x005282E0 | 474 | 1 | function: public: __thiscall JusticeBookUI::JusticeBookUI(void) | pdb ctor/dtor 0x005407B4 | decomp_plan/methods 增声明（VA+签名） |
| 225 | `member.other` | `CCBUICtrl::CloseCommandDialog` | 0x004E4D50 | 30 | 1 | function: CCBUICtrl::CloseCommandDialog | annotation method name | decomp_plan/methods 增声明（VA+签名） |
| 226 | `global.sub` | `sub_4CE030` | 0x004CE030 | 未证 | 1 | function: ?sub_4CE030@@YAHZZ | unresolved_families rows[322] @0x004ce030; disasm_cache.txt:262519; decomp:缺 | 先补长度证据（decomp/PE/注解），禁猜 |
| 227 | `global.named` | `?GetEditBoxText@@YAPADPAUHWND__@@@Z` | 未证 | 未证 | 1 | function: ?GetEditBoxText@@YAPADPAUHWND__@@@Z | annotation function | 先补镜像 VA（名称/PDB 不足以定地址） |
| 228 | `data.string` | `aUiCombatContro_33` | 0x005EC5E4 | 未证 | 1 | unknown | unresolved_families rows[326] @0x005ec5e4; pdb_global 0x005EC5E4 | 先补长度证据（decomp/PE/注解），禁猜 |
| 229 | `data.string` | `aUiCombatContro_7_0` | 0x005DF094 | 31 | 1 | char[31] | unresolved_families rows[327] @0x005df094; disasm_cache.txt:365293; call=0x00519a04; mov e | globals.json 增条目（VA+type+source） |
| 230 | `data.string` | `aUiCombatContro_6_0` | 0x005DEFF0 | 31 | 1 | char[31] | unresolved_families rows[328] @0x005deff0; disasm_cache.txt:365267; call=0x005199b0; mov e | globals.json 增条目（VA+type+source） |
| 231 | `data.string` | `aUiCombatContro_5_0` | 0x005DF02C | 28 | 1 | char[28] | unresolved_families rows[329] @0x005df02c; disasm_cache.txt:365241; call=0x0051995d; mov e | globals.json 增条目（VA+type+source） |
| 232 | `data.string` | `aUiCombatContro_4_0` | 0x005DF060 | 26 | 1 | char[26] | unresolved_families rows[330] @0x005df060; disasm_cache.txt:365215; call=0x00519909; mov e | globals.json 增条目（VA+type+source） |
| 233 | `data.string` | `aUiCombatContro_3_0` | 0x005DF0D0 | 30 | 1 | char[30] | unresolved_families rows[331] @0x005df0d0; disasm_cache.txt:365189; call=0x005198b6; mov e | globals.json 增条目（VA+type+source） |
| 234 | `data.string` | `aUiCombatContro_2_0` | 0x005DF124 | 28 | 1 | char[28] | unresolved_families rows[332] @0x005df124; disasm_cache.txt:365163; call=0x00519862; mov e | globals.json 增条目（VA+type+source） |
| 235 | `data.string` | `aUiCombatContro_1_0` | 0x005DF158 | 29 | 1 | char[29] | unresolved_families rows[333] @0x005df158; disasm_cache.txt:365137; call=0x0051980f; mov e | globals.json 增条目（VA+type+source） |
| 236 | `data.string` | `aUiCombatContro_0_0` | 0x005DF190 | 29 | 1 | char[29] | unresolved_families rows[334] @0x005df190; disasm_cache.txt:365111; call=0x005197bb; mov e | globals.json 增条目（VA+type+source） |
| 237 | `data.string` | `aUiCombatContro_8_0` | 0x005DF1C8 | 30 | 1 | char[30] | unresolved_families rows[335] @0x005df1c8; disasm_cache.txt:365085; call=0x00519768; mov e | globals.json 增条目（VA+type+source） |
| 238 | `data.string` | `aUiCombatContro` | 0x005ECC40 | 未证 | 1 | unknown | unresolved_families rows[336] @0x005ecc40; pdb_global 0x005ECC40 | 先补长度证据（decomp/PE/注解），禁猜 |
| 239 | `data.string` | `aUiCombatContro_24` | 0x005DEF70 | 41 | 1 | char[41] | unresolved_families rows[337] @0x5def70; pdb_global 0x005EC84C; ida_global char[41] | globals.json 增条目（VA+type+source） |
| 240 | `data.string` | `aUiCombatContro_23` | 0x005DEF44 | 43 | 1 | char[43] | unresolved_families rows[338] @0x5def44; pdb_global 0x005EC870; ida_global char[43] | globals.json 增条目（VA+type+source） |
| 241 | `global.sub` | `sub_44A2E0` | 0x0044A2E0 | 228 | 1 | function: ?sub_44A2E0@@YAXPAVCCBRoleState@@@Z | unresolved_families rows[340] @0x0044a2e0; disasm_cache.txt:98605; decomp:sub_44A2E0_0044a | decomp_plan/methods 增声明（VA+签名） |
| 242 | `global.sub` | `sub_44A3D0` | 0x0044A3D0 | 285 | 1 | function: ?sub_44A3D0@@YAHPAVCCBRoleState@@@Z | unresolved_families rows[341] @0x0044a3d0; disasm_cache.txt:98684; decomp:sub_44A3D0_0044a | decomp_plan/methods 增声明（VA+签名） |
| 243 | `member.other` | `CEffGroupNode::nullsub` | 0x004B7F70 | 3 | 2 | function: CEffGroupNode::nullsub | annotation method name | decomp_plan/methods 增声明（VA+签名） |
| 244 | `global.sub` | `sub_4B70C0` | 0x004B70C0 | 未证 | 1 | function: ?sub_4B70C0@@YAHZZ | unresolved_families rows[348] @0x004b70c0; disasm_cache.txt:230805; decomp:缺 | 先补长度证据（decomp/PE/注解），禁猜 |
| 245 | `global.sub` | `sub_4B7220` | 0x004B7220 | 未证 | 1 | function: ?sub_4B7220@@YAHZZ | unresolved_families rows[349] @0x004b7220; PAL3.exe:0xb7220 first=8a 0d 74 6f de 00 b0 01  | 先补长度证据（decomp/PE/注解），禁猜 |
| 246 | `member.other` | `JusticeBookUI::HideAll` | 未证 | 未证 | 1 | function: JusticeBookUI::HideAll | no pdb/ida/annotation match | 先补镜像 VA（名称/PDB 不足以定地址） |
| 247 | `global.sub` | `sub_494880` | 0x00494880 | 未证 | 1 | function: ?sub_494880@@YAHZZ | unresolved_families rows[351] @0x00494880; disasm_cache.txt:187665; decomp:缺 | 先补长度证据（decomp/PE/注解），禁猜 |
| 248 | `global.sub` | `sub_4947E0` | 0x004947E0 | 未证 | 1 | function: ?sub_4947E0@@YAHZZ | unresolved_families rows[352] @0x004947e0; disasm_cache.txt:187607; decomp:缺 | 先补长度证据（decomp/PE/注解），禁猜 |
| 249 | `global.named` | `?accessor_00452550@@YAHXZ` | 0x00452550 | 未证 | 1 | function: ?accessor_00452550@@YAHXZ | annotation function | 先补长度证据（decomp/PE/注解），禁猜 |
| 250 | `member.other` | `UITitle_BBTY::_nearby_452570` | 0x00452570 | 15 | 1 | function: UITitle_BBTY::_nearby_452570 | annotation method name | decomp_plan/methods 增声明（VA+签名） |
| 251 | `global.sub` | `sub_4BACA0` | 0x004BACA0 | 未证 | 1 | function: ?sub_4BACA0@@YAHZZ | unresolved_families rows[357] @0x004baca0; disasm_cache.txt:235881; decomp:缺 | 先补长度证据（decomp/PE/注解），禁猜 |
| 252 | `global.sub` | `sub_4BA3D0` | 0x004BA3D0 | 未证 | 1 | function: ?sub_4BA3D0@@YAHZZ | unresolved_families rows[358] @0x004ba3d0; disasm_cache.txt:235166; decomp:缺 | 先补长度证据（decomp/PE/注解），禁猜 |
| 253 | `global.sub` | `sub_4BA270` | 0x004BA270 | 未证 | 1 | function: ?sub_4BA270@@YAHZZ | unresolved_families rows[359] @0x004ba270; disasm_cache.txt:235073; decomp:缺 | 先补长度证据（decomp/PE/注解），禁猜 |
| 254 | `global.sub` | `sub_4BA150` | 0x004BA150 | 未证 | 1 | function: ?sub_4BA150@@YAHZZ | unresolved_families rows[360] @0x004ba150; disasm_cache.txt:234965; decomp:缺 | 先补长度证据（decomp/PE/注解），禁猜 |
| 255 | `global.sub` | `sub_4BA770` | 0x004BA770 | 未证 | 1 | function: ?sub_4BA770@@YAHZZ | unresolved_families rows[361] @0x004ba770; disasm_cache.txt:235469; decomp:缺 | 先补长度证据（decomp/PE/注解），禁猜 |
| 256 | `global.sub` | `sub_434760` | 0x00434760 | 未证 | 1 | function: ?sub_434760@@YAHZZ | unresolved_families rows[362] @0x00434760; disasm_cache.txt:68590; decomp:缺 | 先补长度证据（decomp/PE/注解），禁猜 |
| 257 | `member.other` | `RenderTargetNode::VisUpdate` | 0x0054211A | 6 | 1 | function: RenderTargetNode::VisUpdate | annotation method name | decomp_plan/methods 增声明（VA+签名） |
| 258 | `ctor_dtor` | `RenderTargetNode::dtor` | 未证 | 未证 | 1 | function: ??1RenderTargetNode@@UAE@XZ | no pdb/ida/annotation match | 先补镜像 VA（名称/PDB 不足以定地址） |
| 259 | `global.named` | `?sub_4A4820@@YAXPAX@Z` | 0x004A4820 | 105 | 1 | function: ?sub_4A4820@@YAXPAX@Z | annotation function; disasm body @0x004a4820 | decomp_plan/methods 增声明（VA+签名） |
| 260 | `global.sub` | `sub_420250` | 0x00420250 | 未证 | 1 | function: ?sub_420250@@YAHZZ | unresolved_families rows[366] @0x00420250; disasm_cache.txt:41410; decomp:缺 | 先补长度证据（decomp/PE/注解），禁猜 |
| 261 | `global.sub` | `sub_4A6730` | 0x004A6730 | 120 | 1 | function: ?sub_4A6730@@YAPAVCCCTData@@PAV1@@Z | unresolved_families rows[367] @0x004a6730; disasm_cache.txt:210042; decomp:sub_4A6730_004a | decomp_plan/methods 增声明（VA+签名） |
| 262 | `global.sub` | `sub_4A67B0` | 0x004A67B0 | 283 | 1 | function: ?sub_4A67B0@@YAXPAVCCCTData@@@Z | unresolved_families rows[368] @0x004a67b0; disasm_cache.txt:210084; decomp:sub_4A67B0_004a | decomp_plan/methods 增声明（VA+签名） |
| 263 | `global.sub` | `sub_4B7AF0` | 0x004B7AF0 | 103 | 1 | function: ?sub_4B7AF0@@YAHZZ | unresolved_families rows[369] @0x004b7af0; disasm_cache.txt:231691; decomp:UI3DModelNode_s | decomp_plan/methods 增声明（VA+签名） |
| 264 | `member.scScriptInstance` | `scScriptInstance::OnMessage` | 未证 | 未证 | 1 | function: scScriptInstance::OnMessage | no pdb/ida/annotation match | 先补镜像 VA（名称/PDB 不足以定地址） |
| 265 | `member.scScriptInstance` | `scScriptInstance::Create` | 未证 | 未证 | 1 | function: scScriptInstance::Create | no pdb/ida/annotation match | 先补镜像 VA（名称/PDB 不足以定地址） |
| 266 | `member.scScriptInstance` | `scScriptInstance::HideAll` | 未证 | 未证 | 1 | function: scScriptInstance::HideAll | no pdb/ida/annotation match | 先补镜像 VA（名称/PDB 不足以定地址） |
| 267 | `member.other` | `UIEmote::Update` | 未证 | 未证 | 1 | function: UIEmote::Update | pdb member 0x004E6163 | 先补镜像 VA（名称/PDB 不足以定地址） |
| 268 | `member.scScriptInstance` | `scScriptInstance::ShowClipped` | 未证 | 未证 | 1 | function: scScriptInstance::ShowClipped | no pdb/ida/annotation match | 先补镜像 VA（名称/PDB 不足以定地址） |
| 269 | `ctor_dtor` | `GameObject::ctor` | 0x0056A9C0 | 未证 | 1 | function: ??0GameObject@@QAE@XZ | no pdb/ida/annotation match | 先补长度证据（decomp/PE/注解），禁猜 |
| 270 | `member.scScriptInstance` | `scScriptInstance::Update` | 0x0044E980 | 97 | 1 | function: scScriptInstance::Update | annotation method name | decomp_plan/methods 增声明（VA+签名） |
| 271 | `member.scScriptInstance` | `scScriptInstance::Render` | 未证 | 未证 | 1 | function: scScriptInstance::Render | no pdb/ida/annotation match | 先补镜像 VA（名称/PDB 不足以定地址） |
| 272 | `ctor_dtor` | `scScriptInstance::dtor` | 未证 | 未证 | 1 | function: ??1scScriptInstance@@UAE@XZ | no pdb/ida/annotation match | 先补镜像 VA（名称/PDB 不足以定地址） |
| 273 | `ctor_dtor` | `UILoadingFrm::UILoadingFrm` | 0x00450710 | 84 | 1 | function: public: __thiscall UILoadingFrm::UILoadingFrm(void) | pdb ctor/dtor 0x004E99D4 | decomp_plan/methods 增声明（VA+签名） |
| 274 | `member.other` | `UIListBox::ctor` | 0x00527950 | 122 | 1 | function: UIListBox::ctor | annotation method name | decomp_plan/methods 增声明（VA+签名） |
| 275 | `global.sub` | `sub_523DC0` | 0x00523DC0 | 未证 | 1 | function: ?sub_523DC0@@YAHZZ | unresolved_families rows[387] @0x00523dc0; disasm_cache.txt:378100; decomp:缺 | 先补长度证据（decomp/PE/注解），禁猜 |
| 276 | `global.sub` | `sub_523E10` | 0x00523E10 | 未证 | 1 | function: ?sub_523E10@@YAHZZ | unresolved_families rows[388] @0x00523e10; disasm_cache.txt:378127; decomp:缺 | 先补长度证据（decomp/PE/注解），禁猜 |
| 277 | `global.sub` | `sub_523D70` | 0x00523D70 | 未证 | 1 | function: ?sub_523D70@@YAHZZ | unresolved_families rows[389] @0x00523d70; disasm_cache.txt:378073; decomp:缺 | 先补长度证据（decomp/PE/注解），禁猜 |
| 278 | `global.sub` | `sub_523D20` | 0x00523D20 | 未证 | 1 | function: ?sub_523D20@@YAHZZ | unresolved_families rows[390] @0x00523d20; disasm_cache.txt:378046; decomp:缺 | 先补长度证据（decomp/PE/注解），禁猜 |
| 279 | `global.sub` | `sub_523CD0` | 0x00523CD0 | 未证 | 1 | function: ?sub_523CD0@@YAHZZ | unresolved_families rows[391] @0x00523cd0; disasm_cache.txt:378019; decomp:缺 | 先补长度证据（decomp/PE/注解），禁猜 |
| 280 | `ctor_dtor` | `UITitle_ArcSave::UITitle_ArcSave` | 0x0047BBF0 | 257 | 1 | function: public: __thiscall UITitle_ArcSave::UITitle_ArcSave(void) | pdb ctor/dtor 0x004F0644 | decomp_plan/methods 增声明（VA+签名） |
| 281 | `ctor_dtor` | `UISceneFrm::UISceneFrm` | 0x004590D0 | 363 | 1 | function: public: __thiscall UISceneFrm::UISceneFrm(void) | pdb ctor/dtor 0x004ED514 | decomp_plan/methods 增声明（VA+签名） |
| 282 | `ctor_dtor` | `UIStaticFlip::UIStaticFlip` | 0x004CD9AF | 31 | 1 | function: public: __thiscall UIStaticFlip::UIStaticFlip(void) | pdb ctor/dtor 0x004CD9AF | 先补镜像 VA（PDB 地址仅 PAL3A 参考，不能直接落） |
| 283 | `member.SceneObj` | `SceneObj::ctor` | 0x00452FD0 | 58 | 1 | function: SceneObj::ctor | annotation method name | decomp_plan/methods 增声明（VA+签名） |
| 284 | `member.SceneObj` | `SceneObj::_init_4530c0` | 0x004530C0 | 289 | 1 | function: SceneObj::_init_4530c0 | annotation method name | decomp_plan/methods 增声明（VA+签名） |
| 285 | `global.sub` | `sub_454830` | 0x00454830 | 324 | 1 | function: ?sub_454830@@YAHH@Z | unresolved_families rows[397] @0x00454830; disasm_cache.txt:112796; decomp:sub_454830_0045 | decomp_plan/methods 增声明（VA+签名） |
| 286 | `global.sub` | `sub_456C20` | 0x00456C20 | 509 | 1 | function: ?sub_456C20@@YAHPAVUIListBox@@H@Z | unresolved_families rows[398] @0x00456c20; disasm_cache.txt:115643; decomp:sub_456C20_0045 | decomp_plan/methods 增声明（VA+签名） |
| 287 | `global.named` | `?HandleDllEntryUITitle@@YGHHHH@Z` | 未证 | 未证 | 1 | function: ?HandleDllEntryUITitle@@YGHHHH@Z | annotation function | 先补镜像 VA（名称/PDB 不足以定地址） |
| 288 | `global.named` | `?Initialize_8190@@YA_NPADKZZ` | 未证 | 未证 | 1 | function: ?Initialize_8190@@YA_NPADKZZ | annotation function | 先补镜像 VA（名称/PDB 不足以定地址） |
| 289 | `global.named` | `?CheckUIVisible@@YA_NH@Z` | 未证 | 未证 | 1 | function: ?CheckUIVisible@@YA_NH@Z | annotation function | 先补镜像 VA（名称/PDB 不足以定地址） |
| 290 | `global.sub` | `sub_4B8570` | 0x004B8570 | 未证 | 1 | function: ?sub_4B8570@@YAHZZ | unresolved_families rows[429] @0x004b8570; disasm_cache.txt:232683; decomp:缺 | 先补长度证据（decomp/PE/注解），禁猜 |
| 291 | `global.sub` | `sub_4B8290` | 0x004B8290 | 未证 | 1 | function: ?sub_4B8290@@YAHZZ | unresolved_families rows[430] @0x004b8290; disasm_cache.txt:232404; decomp:缺 | 先补长度证据（decomp/PE/注解），禁猜 |
| 292 | `global.sub` | `sub_4B8300` | 0x004B8300 | 未证 | 1 | function: ?sub_4B8300@@YAHZZ | unresolved_families rows[432] @0x004b8300; disasm_cache.txt:232465; decomp:缺 | 先补长度证据（decomp/PE/注解），禁猜 |
| 293 | `data.scalar` | `?unk_5D3C6C@@3MA` | 0x005D3C6C | 未证 | 1 | unknown | ida_global float | 先补长度证据（decomp/PE/注解），禁猜 |
| 294 | `global.sub` | `sub_5427A5` | 0x005427A5 | 未证 | 1 | function: ?sub_5427A5@@YAHZZ | unresolved_families rows[434] @0x005427a5; disasm_cache.txt:419088; decomp:缺 | 先补长度证据（decomp/PE/注解），禁猜 |
| 295 | `global.sub` | `sub_543C42` | 0x00543C42 | 未证 | 1 | function: ?sub_543C42@@YAHZZ | unresolved_families rows[435] @0x00543c42; disasm_cache.txt:421095; decomp:缺 | 先补长度证据（decomp/PE/注解），禁猜 |
| 296 | `global.sub` | `sub_53F570` | 0x0053F570 | 未证 | 1 | function: ?sub_53F570@@YAHZZ | unresolved_families rows[442] @0x0053f570; disasm_cache.txt:414697; decomp:缺 | 先补长度证据（decomp/PE/注解），禁猜 |
| 297 | `member.SceneObj` | `SceneObj::ProcessNearby` | 0x0053F4F0 | 7 | 1 | function: SceneObj::ProcessNearby | annotation method name | decomp_plan/methods 增声明（VA+签名） |
| 298 | `global.sub` | `sub_407790` | 0x00407790 | 未证 | 1 | function: ?sub_407790@@YAHZZ | unresolved_families rows[446] @0x00407790; disasm_cache.txt:9105; decomp:缺 | 先补长度证据（decomp/PE/注解），禁猜 |
| 299 | `global.sub` | `sub_4B7020` | 0x004B7020 | 未证 | 1 | function: ?sub_4B7020@@YAHZZ | unresolved_families rows[447] @0x004b7020; disasm_cache.txt:230721; decomp:缺 | 先补长度证据（decomp/PE/注解），禁猜 |
| 300 | `global.sub` | `sub_401070` | 0x00401070 | 未证 | 1 | function: ?sub_401070@@YAHZZ | unresolved_families rows[448] @0x00401070; disasm_cache.txt:59; decomp:缺 | 先补长度证据（decomp/PE/注解），禁猜 |
| 301 | `global.sub` | `sub_4080F0` | 0x004080F0 | 未证 | 1 | function: ?sub_4080F0@@YAHZZ | unresolved_families rows[451] @0x004080f0; disasm_cache.txt:10011; decomp:缺 | 先补长度证据（decomp/PE/注解），禁猜 |
| 302 | `global.sub` | `sub_408010` | 0x00408010 | 未证 | 1 | function: ?sub_408010@@YAHZZ | unresolved_families rows[452] @0x00408010; disasm_cache.txt:9936; decomp:缺 | 先补长度证据（decomp/PE/注解），禁猜 |
| 303 | `global.sub` | `sub_407EC0` | 0x00407EC0 | 未证 | 1 | function: ?sub_407EC0@@YAHZZ | unresolved_families rows[453] @0x00407ec0; disasm_cache.txt:9830; decomp:缺 | 先补长度证据（decomp/PE/注解），禁猜 |
| 304 | `global.sub` | `sub_420380` | 0x00420380 | 未证 | 1 | function: ?sub_420380@@YAHZZ | unresolved_families rows[455] @0x00420380; disasm_cache.txt:41568; decomp:缺 | 先补长度证据（decomp/PE/注解），禁猜 |
| 305 | `global.sub` | `sub_4202A0` | 0x004202A0 | 78 | 1 | function: ?sub_4202A0@@YAHPAVRoleSystem@@@Z | unresolved_families rows[456] @0x004202a0; disasm_cache.txt:41453; decomp:sub_4202A0_00420 | decomp_plan/methods 增声明（VA+签名） |
| 306 | `global.sub` | `sub_4202F0` | 0x004202F0 | 34 | 1 | function: ?sub_4202F0@@YAHPAVRoleSystem@@@Z | unresolved_families rows[457] @0x004202f0; disasm_cache.txt:41487; decomp:sub_4202F0_00420 | decomp_plan/methods 增声明（VA+签名） |
| 307 | `global.sub` | `sub_4204B0` | 0x004204B0 | 未证 | 1 | function: ?sub_4204B0@@YAHZZ | unresolved_families rows[458] @0x004204b0; disasm_cache.txt:41682; decomp:缺 | 先补长度证据（decomp/PE/注解），禁猜 |
| 308 | `global.named` | `?HandleDllEntryRoleSystem@@YGHHHH@Z` | 未证 | 未证 | 1 | function: ?HandleDllEntryRoleSystem@@YGHHHH@Z | annotation function | 先补镜像 VA（名称/PDB 不足以定地址） |
| 309 | `member.other` | `CameraCtrl::_nearby_41cbc0` | 0x0041CBC0 | 7 | 1 | function: CameraCtrl::_nearby_41cbc0 | annotation method name | decomp_plan/methods 增声明（VA+签名） |
| 310 | `global.sub` | `sub_41F8C0` | 0x0041F8C0 | 未证 | 1 | function: ?sub_41F8C0@@YAHZZ | unresolved_families rows[462] @0x0041f8c0; disasm_cache.txt:40615; decomp:缺 | 先补长度证据（decomp/PE/注解），禁猜 |
| 311 | `global.sub` | `sub_426EB0` | 0x00426EB0 | 未证 | 1 | function: ?sub_426EB0@@YAHZZ | unresolved_families rows[463] @0x00426eb0; disasm_cache.txt:50806; decomp:缺 | 先补长度证据（decomp/PE/注解），禁猜 |
| 312 | `data.string` | `aUiGamemainuiPa` | 0x005D0FA8 | 34 | 1 | char[34] | unresolved_families rows[464] @0x5d0fa8; pdb_global 0x005C8374; ida_global char[34] | globals.json 增条目（VA+type+source） |
| 313 | `global.sub` | `sub_4533F0` | 0x004533F0 | 1193 | 1 | function: ?sub_4533F0@@YAHPAVCCCTData@@H@Z | unresolved_families rows[465] @0x004533f0; disasm_cache.txt:111042; decomp:sub_4533F0_0045 | decomp_plan/methods 增声明（VA+签名） |
| 314 | `global.sub` | `sub_53D2F0` | 0x0053D2F0 | 未证 | 1 | function: ?sub_53D2F0@@YAHZZ | unresolved_families rows[466] @0x0053d2f0; disasm_cache.txt:411490; decomp:缺 | 先补长度证据（decomp/PE/注解），禁猜 |
| 315 | `global.named` | `?SingletonThunk_00431E70@@YAPAVPtrArray@@XZ` | 0x00431E70 | 未证 | 1 | function: ?SingletonThunk_00431E70@@YAPAVPtrArray@@XZ | annotation function; disasm body @0x00431e70 | 先补长度证据（decomp/PE/注解），禁猜 |
| 316 | `global.named` | `?SingletonThunk_00431EC0@@YAPAVPtrArray@@XZ` | 0x00431EC0 | 未证 | 1 | function: ?SingletonThunk_00431EC0@@YAPAVPtrArray@@XZ | annotation function; disasm body @0x00431ec0 | 先补长度证据（decomp/PE/注解），禁猜 |
| 317 | `global.sub` | `sub_4341E0` | 0x004341E0 | 87 | 1 | function: ?sub_4341E0@@YAXPAVPtrArray@@@Z | unresolved_families rows[471] @0x004341e0; disasm_cache.txt:68017; decomp:sub_4341E0_00434 | decomp_plan/methods 增声明（VA+签名） |
| 318 | `global.sub` | `sub_4AB6B0` | 0x004AB6B0 | 4604 | 1 | function: ?sub_4AB6B0@@YAHPAVEquipUI@@H@Z | unresolved_families rows[472] @0x004ab6b0; disasm_cache.txt:216010; decomp:sub_4AB6B0_004a | decomp_plan/methods 增声明（VA+签名） |
| 319 | `ctor_dtor` | `EquipUI::EquipUI` | 0x00498820 | 1104 | 1 | function: public: __thiscall EquipUI::EquipUI(void) | pdb ctor/dtor 0x00507824 | decomp_plan/methods 增声明（VA+签名） |
| 320 | `member.other` | `RenderTarget::InitChildPanels` | 0x004867F0 | 1262 | 1 | function: RenderTarget::InitChildPanels | annotation method name | decomp_plan/methods 增声明（VA+签名） |
| 321 | `data.scalar` | `?unk_DE54EC@@3HA` | 0x00DE54EC | 未证 | 1 | unknown | ida_global int | 先补长度证据（decomp/PE/注解），禁猜 |
| 322 | `global.sub` | `sub_46F390` | 0x0046F390 | 49 | 1 | function: ?sub_46F390@@YAHPAVCCBRoleState@@E@Z | unresolved_families rows[476] @0x0046f390; disasm_cache.txt:142738; decomp:sub_46F390_0046 | decomp_plan/methods 增声明（VA+签名） |
| 323 | `global.sub` | `sub_484D20` | 0x00484D20 | 229 | 1 | function: ?sub_484D20@@YAHPAVEquipUI@@@Z | unresolved_families rows[477] @0x00484d20; disasm_cache.txt:168872; decomp:sub_484D20_0048 | decomp_plan/methods 增声明（VA+签名） |
| 324 | `global.sub` | `sub_429A90` | 0x00429A90 | 未证 | 1 | function: ?sub_429A90@@YAHZZ | unresolved_families rows[478] @0x00429a90; PAL3.exe:0x29a90 first=83 ec 4c 56 8b f1 8a 86  | 先补长度证据（decomp/PE/注解），禁猜 |
| 325 | `global.named` | `?UIDestorySystem@@YAXZZ` | 未证 | 未证 | 1 | function: ?UIDestorySystem@@YAXZZ | annotation function | 先补镜像 VA（名称/PDB 不足以定地址） |
| 326 | `global.sub` | `sub_541470` | 0x00541470 | 未证 | 1 | function: ?sub_541470@@YAHZZ | unresolved_families rows[481] @0x00541470; disasm_cache.txt:417285; decomp:缺 | 先补长度证据（decomp/PE/注解），禁猜 |
| 327 | `global.sub` | `sub_4019F0` | 0x004019F0 | 未证 | 1 | function: ?sub_4019F0@@YAHZZ | unresolved_families rows[482] @0x004019f0; disasm_cache.txt:1087; decomp:缺 | 先补长度证据（decomp/PE/注解），禁猜 |
| 328 | `global.sub` | `sub_53D460` | 0x0053D460 | 未证 | 1 | function: ?sub_53D460@@YAHZZ | unresolved_families rows[483] @0x0053d460; disasm_cache.txt:411649; decomp:缺 | 先补长度证据（decomp/PE/注解），禁猜 |
| 329 | `global.sub` | `sub_53DAD0` | 0x0053DAD0 | 未证 | 1 | function: ?sub_53DAD0@@YAHZZ | unresolved_families rows[484] @0x0053dad0; disasm_cache.txt:412164; decomp:缺 | 先补长度证据（decomp/PE/注解），禁猜 |
| 330 | `global.sub` | `sub_4206F0` | 0x004206F0 | 未证 | 1 | function: ?sub_4206F0@@YAHZZ | unresolved_families rows[485] @0x004206f0; disasm_cache.txt:41853; decomp:缺 | 先补长度证据（decomp/PE/注解），禁猜 |
| 331 | `global.sub` | `sub_41FA90` | 0x0041FA90 | 未证 | 1 | function: ?sub_41FA90@@YAHZZ | unresolved_families rows[486] @0x0041fa90; disasm_cache.txt:40775; decomp:缺 | 先补长度证据（decomp/PE/注解），禁猜 |
| 332 | `global.sub` | `sub_420730` | 0x00420730 | 未证 | 1 | function: ?sub_420730@@YAHZZ | unresolved_families rows[487] @0x00420730; disasm_cache.txt:41878; decomp:缺 | 先补长度证据（decomp/PE/注解），禁猜 |
| 333 | `global.sub` | `sub_420200` | 0x00420200 | 未证 | 1 | function: ?sub_420200@@YAHZZ | unresolved_families rows[488] @0x00420200; disasm_cache.txt:41377; decomp:缺 | 先补长度证据（decomp/PE/注解），禁猜 |
| 334 | `global.sub` | `sub_495CA0` | 0x00495CA0 | 未证 | 1 | function: ?sub_495CA0@@YAHZZ | unresolved_families rows[490] @0x00495ca0; disasm_cache.txt:189232; decomp:缺 | 先补长度证据（decomp/PE/注解），禁猜 |
| 335 | `data.scalar` | `?unk_A00320@@3HA` | 0x00A00320 | 未证 | 1 | unknown | ida_global int | 先补长度证据（decomp/PE/注解），禁猜 |
| 336 | `global.sub` | `sub_4B9E50` | 0x004B9E50 | 未证 | 1 | function: ?sub_4B9E50@@YAHZZ | unresolved_families rows[492] @0x004b9e50; disasm_cache.txt:234683; decomp:缺 | 先补长度证据（decomp/PE/注解），禁猜 |
| 337 | `global.sub` | `sub_4C5FA0` | 0x004C5FA0 | 未证 | 1 | function: ?sub_4C5FA0@@YAHZZ | unresolved_families rows[493] @0x004c5fa0; disasm_cache.txt:251516; decomp:缺 | 先补长度证据（decomp/PE/注解），禁猜 |
| 338 | `global.sub` | `sub_4CD3A0` | 0x004CD3A0 | 未证 | 1 | function: ?sub_4CD3A0@@YAHZZ | unresolved_families rows[494] @0x004cd3a0; disasm_cache.txt:261339; decomp:缺 | 先补长度证据（decomp/PE/注解），禁猜 |
| 339 | `global.sub` | `sub_4CCDA0` | 0x004CCDA0 | 未证 | 1 | function: ?sub_4CCDA0@@YAHZZ | unresolved_families rows[495] @0x004ccda0; disasm_cache.txt:260844; decomp:缺 | 先补长度证据（decomp/PE/注解），禁猜 |
| 340 | `data.string` | `aType` | 0x005D89F0 | 5 | 1 | char[5] | unresolved_families rows[496] @0x5d89f0; ida_global char[5] | globals.json 增条目（VA+type+source） |
| 341 | `data.string` | `aBoss` | 0x005D89F8 | 5 | 1 | char[5] | unresolved_families rows[497] @0x5d89f8; ida_global char[5] | globals.json 增条目（VA+type+source） |
| 342 | `data.string` | `aCbdataFlexcamD` | 0x005DBA58 | 28 | 1 | char[28] | unresolved_families rows[498] @0x005dba58; disasm_cache.txt:338358; 504e7f:	68 58 ba 5d 00 | globals.json 增条目（VA+type+source） |
| 343 | `data.scalar` | `?dword_A01B08@@3HA` | 0x00A01B08 | 未证 | 1 | unknown | ida_global int | 先补长度证据（decomp/PE/注解），禁猜 |
| 344 | `data.scalar` | `?dword_A01B04@@3HA` | 0x00A01B04 | 未证 | 1 | unknown | ida_global int | 先补长度证据（decomp/PE/注解），禁猜 |
| 345 | `ctor_dtor` | `PAL3::~PAL3` | 0x004047F0 | 11 | 1 | function: public: __thiscall PAL3::~PAL3(void) | pdb ctor/dtor 0x0042712A | decomp_plan/methods 增声明（VA+签名） |
| 346 | `ctor_dtor` | `ARC_PlayerAtt::ARC_PlayerAtt` | 0x006F64A0 | 120 | 1 | function: public: __thiscall ARC_PlayerAtt::ARC_PlayerAtt(void) | pdb ctor/dtor 0x006F64A0 | 先补镜像 VA（PDB 地址仅 PAL3A 参考，不能直接落） |
| 347 | `ctor_dtor` | `RenderTarget3::dtor` | 0x004B6C80 | 30 | 1 | function: ??1RenderTarget3@@UAE@XZ | no pdb/ida/annotation match | decomp_plan/methods 增声明（VA+签名） |

## 2. import_lib 分治（39 行）

判据：`__imp_`/`_Bink`/`_D3DX`/`_Reg`/`_NtCurrentTeb` 是 DLL/CRT 导入；`WeatherEffectNode` 的槽体是 `jmp DWORD PTR ds:IAT`（#715 已逐槽核），没有本地 C++ 体。`pal3/CMakeLists.txt:14` `target_link_libraries(PAL3 PRIVATE gbengine)` 证明 `gbengine` 是独立 DLL，`__imp_?Init@gbLightObj` 等 4 条是 gbengine 导入，不是本地定义。故 **true_import=35（import.crt 18 + Weather 17）、local_definition=4（gbengine 游戏符号，定义在 modules/gbengine/src）**。后者 PAL3 当前以 `__imp_` 导入，正确做法是先确认 gbengine 导入库/`.def` 链接；若决定把定义移入 PAL3 才需要本地化，本卡不改链接。

| # | group | 符号 | 引用 | 判定 | 判据 |
|---:|---|---|---:|---|---|
| 1 | `import.crt` | `unresolved external symbol _NtCurrentTeb` | 6 | true_import | CRT/D3DX/Bink/registry/NT import |
| 2 | `import.crt` | `(__imp_?Init@gbLightObj@@QAEXW4LIGHT_TYPE@@@Z)` | 4 | local_definition | definition exists at modules/gbengine/src/gbLightObj.cpp:123 |
| 3 | `import.crt` | `unresolved external symbol __imp__RegSetValueExA@24` | 2 | true_import | CRT/D3DX/Bink/registry/NT import |
| 4 | `import.crt` | `unresolved external symbol __imp__RegOpenKeyExA@20` | 2 | true_import | CRT/D3DX/Bink/registry/NT import |
| 5 | `import.crt` | `unresolved external symbol __imp__RegCloseKey@4` | 2 | true_import | CRT/D3DX/Bink/registry/NT import |
| 6 | `import.crt` | `unresolved external symbol __imp__RegCreateKeyExA@36` | 2 | true_import | CRT/D3DX/Bink/registry/NT import |
| 7 | `import.crt` | `(__imp_??0gbColorQuad@@QAE@K@Z)` | 1 | local_definition | definition exists at modules/gbengine/src/gbMisc.cpp:1283（默认 ctor；导入名 K 待构建核） |
| 8 | `member.WeatherEffectNode` | `WeatherEffectNode::SnowDraw` | 1 | true_import | vtable slot body is jmp DWORD PTR ds:IAT; external import thunk, no local C++ body |
| 9 | `member.WeatherEffectNode` | `WeatherEffectNode::Update_5420c6` | 1 | true_import | vtable slot body is jmp DWORD PTR ds:IAT; external import thunk, no local C++ body |
| 10 | `member.WeatherEffectNode` | `WeatherEffectNode::Draw` | 1 | true_import | vtable slot body is jmp DWORD PTR ds:IAT; external import thunk, no local C++ body |
| 11 | `member.WeatherEffectNode` | `WeatherEffectNode::RainUpdate` | 1 | true_import | vtable slot body is jmp DWORD PTR ds:IAT; external import thunk, no local C++ body |
| 12 | `member.WeatherEffectNode` | `WeatherEffectNode::Compute` | 1 | true_import | vtable slot body is jmp DWORD PTR ds:IAT; external import thunk, no local C++ body |
| 13 | `member.WeatherEffectNode` | `WeatherEffectNode::GetEffectOnPoint` | 1 | true_import | vtable slot body is jmp DWORD PTR ds:IAT; external import thunk, no local C++ body |
| 14 | `member.WeatherEffectNode` | `WeatherEffectNode::GetBoundSphere_5420b4` | 1 | true_import | vtable slot body is jmp DWORD PTR ds:IAT; external import thunk, no local C++ body |
| 15 | `member.WeatherEffectNode` | `WeatherEffectNode::GetType` | 1 | true_import | vtable slot body is jmp DWORD PTR ds:IAT; external import thunk, no local C++ body |
| 16 | `member.WeatherEffectNode` | `WeatherEffectNode::EnableShadow` | 1 | true_import | vtable slot body is jmp DWORD PTR ds:IAT; external import thunk, no local C++ body |
| 17 | `member.WeatherEffectNode` | `WeatherEffectNode::GetAABBox` | 1 | true_import | vtable slot body is jmp DWORD PTR ds:IAT; external import thunk, no local C++ body |
| 18 | `member.WeatherEffectNode` | `WeatherEffectNode::GetBoundSphere` | 1 | true_import | vtable slot body is jmp DWORD PTR ds:IAT; external import thunk, no local C++ body |
| 19 | `member.WeatherEffectNode` | `WeatherEffectNode::Reset` | 1 | true_import | vtable slot body is jmp DWORD PTR ds:IAT; external import thunk, no local C++ body |
| 20 | `member.WeatherEffectNode` | `WeatherEffectNode::Update` | 1 | true_import | vtable slot body is jmp DWORD PTR ds:IAT; external import thunk, no local C++ body |
| 21 | `member.WeatherEffectNode` | `WeatherEffectNode::Attach` | 1 | true_import | vtable slot body is jmp DWORD PTR ds:IAT; external import thunk, no local C++ body |
| 22 | `member.WeatherEffectNode` | `WeatherEffectNode::AttachSelf` | 1 | true_import | vtable slot body is jmp DWORD PTR ds:IAT; external import thunk, no local C++ body |
| 23 | `member.WeatherEffectNode` | `WeatherEffectNode::RenderShadowVolume` | 1 | true_import | vtable slot body is jmp DWORD PTR ds:IAT; external import thunk, no local C++ body |
| 24 | `member.WeatherEffectNode` | `WeatherEffectNode::Render` | 1 | true_import | vtable slot body is jmp DWORD PTR ds:IAT; external import thunk, no local C++ body |
| 25 | `import.crt` | `unresolved external symbol _BinkOpenMiles` | 1 | true_import | CRT/D3DX/Bink/registry/NT import |
| 26 | `import.crt` | `unresolved external symbol _BinkSetSoundSystem` | 1 | true_import | CRT/D3DX/Bink/registry/NT import |
| 27 | `import.crt` | `unresolved external symbol _BinkOpenDirectSound` | 1 | true_import | CRT/D3DX/Bink/registry/NT import |
| 28 | `import.crt` | `unresolved external symbol _BinkClose` | 1 | true_import | CRT/D3DX/Bink/registry/NT import |
| 29 | `import.crt` | `unresolved external symbol _BinkWait` | 1 | true_import | CRT/D3DX/Bink/registry/NT import |
| 30 | `import.crt` | `unresolved external symbol _BinkNextFrame` | 1 | true_import | CRT/D3DX/Bink/registry/NT import |
| 31 | `import.crt` | `unresolved external symbol _BinkCopyToBuffer` | 1 | true_import | CRT/D3DX/Bink/registry/NT import |
| 32 | `import.crt` | `unresolved external symbol _BinkDoFrame` | 1 | true_import | CRT/D3DX/Bink/registry/NT import |
| 33 | `import.crt` | `unresolved external symbol _BinkSetVolume` | 1 | true_import | CRT/D3DX/Bink/registry/NT import |
| 34 | `import.crt` | `unresolved external symbol _BinkOpen` | 1 | true_import | CRT/D3DX/Bink/registry/NT import |
| 35 | `import.crt` | `unresolved external symbol _D3DXVec3Normalize@8` | 1 | true_import | CRT/D3DX/Bink/registry/NT import |
| 36 | `import.crt` | `(__imp_?GetViewMatrix@gbGfxManager@@QAEPBUgbMatrix4@@XZ)` | 1 | local_definition | definition exists at modules/gbengine/src/gbGfxManager.cpp:341 |
| 37 | `import.crt` | `(__imp_?GetWorldMatrix@gbGfxManager@@QAEPBUgbMatrix4@@XZ)` | 1 | local_definition | definition exists at modules/gbengine/src/gbGfxManager.cpp:332 |
| 38 | `import.crt` | `unresolved external symbol _unknown_libname_525` | 1 | true_import | CRT/D3DX/Bink/registry/NT import |
| 39 | `import.crt` | `unresolved external symbol __imp__RegQueryValueExA@24` | 1 | true_import | CRT/D3DX/Bink/registry/NT import |

## 3. 可执行清单

- `snippets` 总数 **291**：`data/annotations/globals.json` **93** 条、`data/annotations/decompile_plan/entity_decisions.json` **194** 条、`link/import_lib` **4** 条。
- 每条片段含 `order`/`target`/`va`/`snippet`/`action`；P1 片段可直接合并到 `globals.json`（键=VA，字段=name/type/source），P2 片段是 `entity_decisions.json` 的真实行（va/decision/reason/rule_fired/evidence_level/basis），直接合并不带 signature；签名另列 `signature_status`，只有 ready 的签名可直接用；`signature_missing` 须先补签名，不能按“可直接落库”处理，4 条 `link/import_lib` 是 gbengine 导入库/`.def` 核对项，不是源码补体。片段签名状态：`ready` 54、`signature_missing` 140、`n/a` 97（globals/link）；只有 ready 的 plan 片段可直接进 plan。
- apply 通道：本卡只读，不重跑；`union offset` 语义已在 #700 修复，落地时按 `apply → export → codegen → probe` 顺序跑，不能只跑 codegen。
- 不能落地的行已在 §1 标 P3/P4：VA 未证 48 行 = import.crt 22（P4）+ 非 import 26（P3）；长度未证 185 行 = P3 163 + import.crt 22（P4），P4 Weather17 有 IAT 槽地址与长度。上述行不生成 P1/P2 片段，避免“长度靠猜/地址靠猜”。

## 4. 优先级

- **P1 (93)**：globals 数据条目，VA+长度+引用齐全，先落（93 条 data.string 为主）。
- **P2 (87)**：函数体，VA+长度齐全，补 plan/methods（global.sub 37、ctor_dtor 15、member.other 20、global.named 11、SceneObj 3、scrip 1）。
- **P3 (167)**：VA 或长度缺证据，先补证；禁止猜长度。
- **P4 (39)**：import_lib 39 条，保持导入/IAT，不补本地声明。

## 5. 风险与边界

- 4 条 `__imp_` 游戏符号判 `local_definition`，逐符号位置：`gbLightObj::Init`=`gbLightObj.cpp:123`、`gbColorQuad::gbColorQuad`=`gbMisc.cpp:1283`（默认 ctor；导入名 K 待构建核）、`gbGfxManager::GetWorldMatrix`=`gbGfxManager.cpp:332`、`gbGfxManager::GetViewMatrix`=`gbGfxManager.cpp:341`。PAL3 目前应通过 gbengine 导入库链接，是否改为本地定义另立主卡，本卡不偷改。
- 116 条 data.string 的 VA 全部由引用指令/IDA globals 定；23 条无 NUL/非打印串，长度标未证，不生成片段。
- 97 条 global.sub 无 decomp 体，长度标未证；这不是“长度=猜测值”，需补 decomp 再落。
- 386 是当前 `link_census` 人口；若运行中有人重跑 probe，doc 的 mtime 与 386 需重新对账。
