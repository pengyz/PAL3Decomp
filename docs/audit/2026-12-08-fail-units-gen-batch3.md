# 失败单元生成器侧第三批（#572）：默认开启 #571 两规则 + 剩余单元不可解归因

结论：默认态 `ok 210→212`（#571 两条规则转默认开），本批新规则命中重载 PMF 但**不翻单元**（负结果），`ok≥213` 在写域内不可达；剩余 17 单元逐条给不可解原因。check PASS、link 无回归。

## 1. 三分类表（17 个 fail_own，首错）

| 单元 | 条数 | 首错 | 类别 | 不可解原因 |
|---|---|---|---|---|
| Combat/CCBAI | 2 | C2914 `_PmfToInt(&CCBSystem::PassCmdToThread)` 歧义 | 生成器(需调用点地址) | 重载 `0x514fe0/int(int)` 与 `0x515200/int(int,tagCmdData*)`；decomp 文本丢失目标地址；二进制 CCBAI:4da9fa `mov eax,514fe0` 可定，但 ctx 无函数地址、生成期不可读 asm |
| Combat/CCBStage | 10 | PMF↔ulong/int、aWd/aWe、UISystem | 注解/decomp | `aWd/aWe`/`UISystem` 为 decomp/IDA 名缺失；PMF 强转需逐点类型 |
| Combat/CCBStageCam | 1 | C2512 RoleCamera 无默认 ctor | 注解 | 类缺默认 ctor，需改 RoleCamera 注解（写域外） |
| Combat/CCBSystem | 8 | C2446 int vs void*、PMF 比较 | 注解/签名 | `EditorUpdate` 首参注解 float 与二进制 0 参不符（CCBStage.json 写域外）；PMF 比较需按地址级签名 |
| Effect/CEffMgr | 2 | `_E68` 未声明、sizeof(g_EffTable) | decomp/注解 | `_E68` 不在 decomp 出口（Hex-Rays 内建名）；`g_EffTable` 无 size 的 extern 数组 |
| Misc/GRPinput | 5 | IDirectInputDevice8A 抽象类按值 | 注解/decomp | DirectInput COM 句柄应为指针，decomp 局部类型错 |
| Misc/MainPropUI | 1 | SceneMgr_FormatStatusCaption 未声明 | plan | 该符号在 plan 为 exclude（已按 lead 摘出） |
| Misc/RoleAtt | 2 | PMF 数组声明与赋值签名不符 | decomp | 局部 `v9` 声明取到的签名与 RHS cast 不同，需局部类型重述（不在写域） |
| Misc/ScriptVM | 3 | `_ftol()` 0 参、C2100 | 生成器/注解 | `_ftol` 与现有声明冲突；C2100 为局部类型 |
| Misc/UIBigMap | 5 | C2833 `operator )` | decomp | decomp 语法残渣（`operator )` 名） |
| Misc/UITabCtrl | 3 | `MEMORY[0x44]` 未声明 | decomp | `MEMORY` 是 Hex-Rays 伪全局，无 IDA 地址 |
| Misc/UIManager | 1 | gbFogParam.type 无成员 | 注解 | 注解缺字段（写域外） |
| Scene/CameraCtrl | 3 | float↔float*、sin(float*) | decomp | 局部 `double m_fLerpPosX` 遮蔽 + `v7` 局部变为 float*，需局部类型重述 |
| Script/PalScriptMgr | 1 | C2109 下标 | 注解 | `g_gamefrm` 视图缺 `m_bSceneLoaded` 数组成员 |
| Script/RoleSystem | 3 | C2679 结构体赋值 | decomp | 局部声明与赋值类型不符 |
| Scene/StateUI | 3 | C2664 函数指针参 | decomp | 实参为局部 fnptr，签名不匹配 |
| free_functions | 11 | void*→void**、6 未声明、重定义 | decomp/plan | decomp/IDA 名缺失与 plan exclude |

## 2. 本批生成器改动

1. **#571 两规则转默认开**（`PAL3_DISABLE_571_LVARDEDUPE/DISABLE_571_SIGMODEL` 可关）：lvar 重复声明取末条类型；头槽占位签回落 decomp sig。默认树由此 210→212（OFF 见 `/tmp/census571off.json` 2026-12-08T11:19 = 210/67）。
2. **新增 `_fix_572_overloaded_pmf`（默认关，`PAL3_ENABLE_572_PMF=1`）**：重载 PMF 进 `_PmfToInt` 先显式 cast。实测把 C2914 换成 C2440（MSVC6 不接受 `__thiscall` 函数指针 cast），**不翻单元**，故默认关；doc 记负结果。

## 3. 读数

- 默认态 `2026-12-08T12:44:13`：229 单元 / **ok 212** / fail_own 17 / sum **65**。
- 默认关 #571（`PAL3_DISABLE_571_*`）读数：`11:19` 229/210/19/sum67（同规则、同树系）。
- `check`：`0 new errors + 17 frozen(advisory), 52 warnings — PASS`（12:4x 的瞬时 1 new 归因他卡改 tagThread，复跑即 PASS）。
- `link_probe --check`：无链接层回归（duplicates 0；unresolved 属 units 正常暴露）。
- 单测 `tests/test_572_overloaded_pmf.py` 3 + `tests/test_571_rules.py` 3，共 6 passed。

## 4. 建议

- 若要 `ok≥213`，需要 **ctx 暴露函数地址**（供生成期扫 asm 定重载目标）或允许 annotation 侧标注 `PassCmdToThread` 调用点真值；两者都不在本卡写域。
- 其余 16 条按上表归属：注解卡/plan 卡/decomp 重导卡。
