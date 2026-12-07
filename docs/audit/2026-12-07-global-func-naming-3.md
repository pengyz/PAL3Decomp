# 全局/函数语义化第 5 批（#541）

## §0 口径

- 写域：`data/annotations/globals.json`、`data/annotations/functions.json`、本 doc。
- 开工 check：`0 new errors + 17 frozen(advisory), 85 warnings — PASS`；N28=169。
- 收工 check：`0 new errors + 17 frozen(advisory), 106 warnings — PASS`；N28=169（持平）。
- warning +21 全部是 `name_drift`：globals 改名后未重跑 codegen，`pal3/src` 仍引用旧名；本卡写域不含生成树。

## §1 globals 40 条表

| # | 地址 | 现名 | 落地名 | 证据 | 结果 |
|---|---|---|---|---|---|
| 1 | 0x00dc413c | dword_DC413C | g_szAttrValuePrimaryFormat | RoleAtt::FormatAttributeText 两处 sprintf 用 `(const char*)&dword_DC413C` 作主值格式 | landed |
| 2 | 0x00dc423c | dword_DC423C | g_szAttrValueSecondaryFormat | 同函数 &v46[20] 两处 sprintf 用 dword_DC423C 作次值格式 | landed |
| 3 | 0x00dd533c | dword_DD533C | g_szAttrSuffixPrimary | ArcSceneObject::FormatDescription 两处 "%s%s " 主后缀 | landed |
| 4 | 0x00dd543c | dword_DD543C | g_szAttrSuffixSecondary | 同上两处次后缀 | landed |
| 5 | 0x00dcaf3c | dword_DCAF3C | g_szSkillNamePrefix | MagicUI::InitUILayout sprintf "%s%s" 首参 | landed |
| 6 | 0x00dcb13c | dword_DCB13C | g_szSkillElementPrefix | MagicUI::InitUILayout 元素名前缀 | landed |
| 7 | 0x00dc6b3c | dword_DC6B3C | g_szSkillElementSuffix | 同 sprintf 第二参 | landed |
| 8 | 0x00dcb03c | dword_DCB03C | g_szSkillDescriptionFormat | MagicUI::InitUILayout "%s" 两处 | landed |
| 9 | 0x00dc643c | dword_DC643C | g_szPlayTimeFormat | StateUI::SaveData 两种时长格式 | landed |
| 10 | 0x00dc353c | dword_DC353C | g_szCombatSlotNameBuffer | SaleUI::InitCombatUI + PropUI::InitPlayerList | landed |
| 11 | 0x00dc363c | dword_DC363C | g_szCombatSlotLabelBuffer | 同上 | landed |
| 12 | 0x00dcdd3c | dword_DCDD3C | g_szTooltipTextBuffer | CCBUICtrl::SetTooltip 两处 | landed |
| 13 | 0x00dcd13c | dword_DCD13C | g_szBlendWeightTextBuffer | MainEquipUI::Update / CameraCtrl::UpdateBlendWeight lstrcat | landed |
| 14 | 0x00dd4b3c | dword_DD4B3C | g_szItemPageTextBuffer | Array::HandleItemPage 两处 | landed |
| 15 | 0x00dd443c | dword_DD443C | g_szItemPageHintBuffer | Array::HandleItemPage 两处 | landed |
| 16 | 0x00dc6a3c | dword_DC6A3C | g_szRoleCaptionBuffer | lstrcatA(m_szCaptionBuffer,&dword_DC6A3C) 两处 | landed |
| 17 | 0x017a95e4 | dword_17A95E4 | g_szPreviewSpeedText | CCBStage::CreatePreview "Speed%1.2f" 两处 | landed |
| 18 | 0x005b74b4 | asc_5B74B4 | g_szPlayerInfoFormat | SaleUI::SetupPlayerDisplay 两处 | landed |
| 19 | 0x005b1e74 | asc_5B1E74 | g_szConfigEndToken | PalScript::LoadSceneConfig lstrcmp 两处 | landed |
| 20 | 0x017a7b84 | g_bgbMatrixStackFlag_17A7B84 | g_bRenderPassMatrixStackFlags | CEffModel::RenderScenePass 位测试 1/2/4 + |= 两处 | landed |
| 21 | 0x017aa450 | dword_17AA450 | — | RoleSystem 槽位视图的别名地址，非独立标量；改名会与角色槽成员重复表达 | no |
| 22 | 0x01010101 | byte_1010101 | — | 0x01010101 是常量字节填充值，不是真实全局地址 | no |
| 23 | 0x00a00552 | word_A00552 | — | .data 内 16 位值，缺写入点与唯一调用语义 | no |
| 24 | 0x00c0a360 | stru_C0A360 | — | 类型 RoleSystem 的实例区，归角色系统实例；独立全局名会与实例字段分叉 | no |
| 25 | 0x00a00602 | byte_A00602 | — | 仅作参数传入，无字段/长度证据 | no |
| 26 | 0x00de9a1c | byte_DE9A1C | — | 仅注册/注销标志，缺唯一绑定对象 | no |
| 27 | 0x00de99e4 | byte_DE99E4 | — | 同上，缺对象证据 | no |
| 28 | 0x017a9938 | byte_17A9938 | — | CCBUICtrl::UpdateAnimation 一次性清零，缺稳定语义 | no |
| 29 | 0x017a9927 | byte_17A9927 | — | 日志/编辑器共用开关，跨两域 | no |
| 30 | 0x017ac6dc | byte_17AC6DC | — | 无写点/无调用者 | no |
| 31 | 0x008ac5d8 | byte_8AC5D8 | — | 与邻近 arena 重叠，缺边界 | no |
| 32 | 0x017a7e84 | byte_17A7E84 | — | 仅初始化清零 | no |
| 33 | 0x017a7bbc | byte_17A7BBC | — | 仅初始化清零 | no |
| 34 | 0x00ffffff | byte_FFFFFF | — | 0xFFFFFF 假地址/常量，建议后续删除 | no |
| 35 | 0x00d8c324 | byte_D8C324 | — | 仅作 bool 参数，缺唯一对象 | no |
| 36 | 0x00aabef7 | dword_AABEF7 | — | 键名残留，非结构体字段 | no |
| 37 | 0x005c9190 | asc_5C9190 | — | INI 节名常量，归配置读取 | no |
| 38 | 0x005cf1f0 | off_5CF1F0 | — | 仅传址给 SetColumnHead，目标对象未证 | no |
| 39 | 0x005c91c8 | off_5C91C8 | — | 仅传址，目标未证 | no |
| 40 | 0x01895980 | g_nCEffect_1895980 | — | 初始化计数器，已有语义前缀但地址后缀未去；需先证唯一用途 | no |

## §2 落地 20 条证据（每条≥2 原文）

- `dword_DC413C`→`g_szAttrValuePrimaryFormat`：RoleAtt::FormatAttributeText 两处 sprintf 用 `(const char*)&dword_DC413C` 作主值格式。
- `dword_DC423C`→`g_szAttrValueSecondaryFormat`：同函数 &v46[20] 两处 sprintf 用 dword_DC423C 作次值格式。
- `dword_DD533C`→`g_szAttrSuffixPrimary`：ArcSceneObject::FormatDescription 两处 "%s%s " 主后缀。
- `dword_DD543C`→`g_szAttrSuffixSecondary`：同上两处次后缀。
- `dword_DCAF3C`→`g_szSkillNamePrefix`：MagicUI::InitUILayout sprintf "%s%s" 首参。
- `dword_DCB13C`→`g_szSkillElementPrefix`：MagicUI::InitUILayout 元素名前缀。
- `dword_DC6B3C`→`g_szSkillElementSuffix`：同 sprintf 第二参。
- `dword_DCB03C`→`g_szSkillDescriptionFormat`：MagicUI::InitUILayout "%s" 两处。
- `dword_DC643C`→`g_szPlayTimeFormat`：StateUI::SaveData 两种时长格式。
- `dword_DC353C`→`g_szCombatSlotNameBuffer`：SaleUI::InitCombatUI + PropUI::InitPlayerList。
- `dword_DC363C`→`g_szCombatSlotLabelBuffer`：同上。
- `dword_DCDD3C`→`g_szTooltipTextBuffer`：CCBUICtrl::SetTooltip 两处。
- `dword_DCD13C`→`g_szBlendWeightTextBuffer`：MainEquipUI::Update / CameraCtrl::UpdateBlendWeight lstrcat。
- `dword_DD4B3C`→`g_szItemPageTextBuffer`：Array::HandleItemPage 两处。
- `dword_DD443C`→`g_szItemPageHintBuffer`：Array::HandleItemPage 两处。
- `dword_DC6A3C`→`g_szRoleCaptionBuffer`：lstrcatA(m_szCaptionBuffer,&dword_DC6A3C) 两处。
- `dword_17A95E4`→`g_szPreviewSpeedText`：CCBStage::CreatePreview "Speed%1.2f" 两处。
- `asc_5B74B4`→`g_szPlayerInfoFormat`：SaleUI::SetupPlayerDisplay 两处。
- `asc_5B1E74`→`g_szConfigEndToken`：PalScript::LoadSceneConfig lstrcmp 两处。
- `g_bgbMatrixStackFlag_17A7B84`→`g_bRenderPassMatrixStackFlags`：CEffModel::RenderScenePass 位测试 1/2/4 + |= 两处。

## §3 functions 21–40 判定

口径：同判据候选 41 个，前 20 已在 #538 判定；剩余 21 个，剔除二级跳板 `j_j_Method_4D70B0` 后取 20。

| # | 地址 | 现名 | 判定 | 证据/原因 |
|---|---|---|---|---|
| 21 | 0x0043fec0 | sub_43FEC0 | 保留 | 23 调用站，跨类文件/布局共享工具 |
| 22 | 0x00445db0 | sub_445DB0 | 保留 | a2 尺寸结构 + 后续 EBX/EBP 运算，尺寸/布局共享函数 |
| 23 | 0x00445e50 | sub_445E50 | 保留 | 直接 call 357 处、73 个调用者，CCBUIPanel 可见性谓词 |
| 24 | 0x00445fe0 | sub_445FE0 | 保留 | 21 站，滚动/命中/罗盘共享工具 |
| 25 | 0x00452580 | _todo_ctor→ctor | 改名 | SEH ctor，组装 UIListBox/UIAnimateCtrlEX/UITitle_BBTY |
| 26 | 0x004a4820 | sub_4A4820 | 保留 | 三窗口 this 调用，void* 泛参 |
| 27 | 0x004ab560 | Method_B560 | 保留 | 栈描述符比较器，非业务对象 |
| 28 | 0x004c5b50 | _todo_004C5B50 | 保留 | 仅有 signature 回填，体/调用待证 |
| 29 | 0x004c9540 | sub_4C9540 | 保留 | 8B adjustor thunk→~CEffgbParticle |
| 30 | 0x004d0c90 | Method_0C90 | 保留 | +0xC adjustor thunk→CEffModel::UpdateFrame |
| 31 | 0x004d70b0 | Method_4D70B0 | 保留 | 3B 常量 true，ICF 折叠副产物 |
| 32 | 0x00504e20 | j_Method_4D70B0 | 保留 | jmp thunk→0x4d70b0 |
| 33 | 0x00519bb0 | sub_519BB0 | 保留 | 三窗口 this 调用，void* 泛参 |
| 34 | 0x0051cc20 | Method_CC20 | 保留 | 仅有 signature 回填，待证 |
| 35 | 0x00521eb0 | CCBStageRole_DispatchUpdate_1eb0 | 保留 | 名含分发表语义，归属待证 |
| 36 | 0x00521ef0 | CCBStageRole_DispatchUpdate_1ef0 | 保留 | 同上 |
| 37 | 0x00521f70 | CCBStageRole_DispatchUpdate_1f70 | 保留 | 同上 |
| 38 | 0x00523cb0 | Method_3CB0 | 保留 | CUtil 继承 UIListBox；非零恒0，无真语义 |
| 39 | 0x005306a0 | Initialize_06A0 | 保留 | 仅有 signature 回填，待证 |
| 40 | 0x0053edd0 | Method_EDD0 | 保留 | mov eax,[esp+4]; dec eax; ret 4 |

## §4 门禁

- check 开工/收工原文见 §0；两次均 `0 new errors + 17 frozen`。
- `git diff --stat`: globals 61 行、functions 22 行；无 structs/pipeline/tests 改动。
- globals 旧名逐条 `grep -c ""name": "<old>""` 均为 0；`off_59DC84` 例外：type=skip 不进 globals_map，改名会触发 name_drift，保留原名并在 name_note 记候选。
- N28 169→169 持平（N28 统计不在本卡 globals 口径内，如实记录）。

## §5 未落地原因

20 条 no 行逐条见表：假地址/常量、类型实例区、无写点、无唯一对象、重叠 arena、仅传址；不写 unk/后缀凑数。

## §6 复跑

```bash
python3 pipeline/cli.py check
python3 - <<PY
import json; g=json.load(open("data/annotations/globals.json")); print(len(g))
PY
git diff --stat -- data/annotations/globals.json data/annotations/functions.json
```
