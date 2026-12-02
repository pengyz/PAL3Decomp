# A 类洞第 4 批（#335）：同口径前置基线 + 12 处语义成员

任务：`tsk_01M8W3MKWNH2R9NFM65ST8`。写域：`data/annotations/structs/`、本文件。

## 0. 口径钉死（开工前实测）

| 指标 | 命令 | 本卡基线 | 本卡终态 |
|---|---|---|---|
| gap 声明 | `python3 - <<'PY'` 扫 `pal3/src/**/*.h` 的 `char _gap_OFFSET[N]` 求和（与 #331 同脚本） | 1158 条 / 139392 B | 1159 条 / **139357 B**（−35 B；条数 +1 为切分裂） |
| census | `python3 pipeline/probe_compile.py all`（读 `data/status/probe_census.json` 标量） | 229/178/51/0，sum(errors)=456（03:27:22） | 229/180/49/0，sum=467（04:17:37，外部 #330 修复后重跑；两态见 §4） |
| HEAD | `git rev-parse HEAD` | `4c8994398a14bd477e213bfb75d7aca78c18280a` | 同 HEAD |
| 生成树 | 排除 `_manifest.json` 的内容 sha256 | — | `ce018d3e248c18bf3e8fd235bd301206e429e71784579eb7d82a7a84d5d2e866` |

同脚本（原样复跑）：

```bash
cd /home/peng/workspace/PAL3Decomp
python3 - <<'PY'
import glob,re
n=b=0
for hp in glob.glob('pal3/src/**/*.h',recursive=True):
    for line in open(hp,errors='ignore'):
        m=re.search(r'char _gap_([0-9A-Fa-f]+)\[(\d+)\]',line)
        if m: n+=1; b+=int(m.group(2))
print(n,b)
PY
```

本卡窗口内 gap 变化：

| 时点 | 条目 | 字节 |
|---|---|---|
| 开工（03:27） | 1158 | 139392 |
| 落 12 处后（04:01） | 1159 | 139357 |
| 两态回退（04:08） | 1158 | 139392 |
| 恢复（04:15） | 1159 | 139357 |

## 1. 高风险剔除

按 #332 预检（`docs/audit/2026-12-03-hole-precheck-invariant.md`）剔除：ScriptVM 全部剩余洞（0x24/0xac/0x104/0xf8/0x320/0x36c）、UIScene 0xd4、PAL3 0x1c8——取证函数含 `reg_EDI/reg_ESI` 基址解引用，写成员可能触发 I1 lint 或改变寄存器分配。

## 2. 候选清单（20 未落 + 2 对照）

| # | 类 | 偏移 | 现名/类型 | 缺口 | 本批处置 |
|---|---|---|---|---|---|
| 1 | CCBRoleState | 0x68 | 无（gap28） | — | **落** `m_szCaptionBuffer` |
| 2 | UIScenePanel | 0x68 | 无（gap84 内） | — | **落** `m_nStateTextOffsetY` |
| 3 | UIScenePanel | 0x6c | 无 | — | **落** `m_nStateTextOffsetX` |
| 4 | UIScenePanel | 0x70 | 无 | — | **落** `m_bStateTextUseStateColor` |
| 5 | UIScenePanel | 0xd4 | 无（gap132 内） | — | **落** `m_bStateTextParamEnabled` |
| 6 | UIScenePanel | 0x48 | `m_unk_0x48` int | 浮点语义 | **落** `m_fScaleX` |
| 7 | UIScenePanel | 0x4c | `m_unk_0x4c` int | 浮点语义 | **落** `m_fScaleY` |
| 8 | UIScenePanel | 0x3798 | `m_unk_0x3798` byte | — | **落** `m_bSettingsUIActive` |
| 9 | CCBRoleState | 0x50 | `m_unk_0x50` int | ctor=800 | **落** `m_nBaseScreenWidth` |
| 10 | CCBRoleState | 0x54 | `m_unk_0x54` int | ctor=600 | **落** `m_nBaseScreenHeight` |
| 11 | CCBRoleState | 0x60 | `m_unk_0x60` int | 只写字节 | **落** `m_bCombatDialogActive` |
| 12 | CCBRoleState | 0x120 | `m_unk_0x120` int[18] | 事件位 | **落** `m_aEventFlags` |
| 13 | LineupUI | 0x1128 | uchar[152] | 强转 UICaption/UIPushButton 尺寸冲突 | insufficient：需先证真实子对象类 |
| 14 | LineupUI | 0x11c0 | uchar[152] | 同上 | insufficient |
| 15 | CCBUIPanel | 0x48b8 | uchar[224] | 被 PalScript ctor 构造但 224≠344 | insufficient：元素类/尺寸待证 |
| 16 | UITitle_YXXX | 0x2e0 | uchar[1720] | 5×344 未登记类 | insufficient：类名无证 |
| 17 | StateUI | 0x27048 | UIFrameContainer[5] | 792≠5×152 | insufficient：步长/元素类型待证 |
| 18 | SaleUI | 0x10568 | uchar[240] | 仅 ctor 清零+数组索引 | insufficient：缺语义访问 |
| 19 | StateUI | 0x25C37 | gap17 | 0 访问 | insufficient：无访问点 |
| 20 | ArcSceneMonster | 0x8 | gap156 | 仅裸偏移访问 | insufficient：无结构证据 |
| 21 | UIScenePanel | 0x60 | `m_nRenderState` int | #334 已落 | 对照（不计） |
| 22 | UIScenePanel | 0xb8 | `m_aStateTextureIndices` int[3] | #334 已落 | 对照（不计） |

## 3. 落地 12 处（A 级，binary_size 均未改）

| 类 | 偏移 | 新名 | 类型 | 证据函数/指令 |
|---|---|---|---|---|
| CCBRoleState | 0x68 | `m_szCaptionBuffer` | unsigned char[28] | `RoleStatePanel::Update` 三处 `sprintf((char *const)&m_unk_0x68,"%d/%d")` + `UICaption::SetEnable(...,(int)&m_unk_0x68,0)`；计时分支 `sprintf(&m_unk_0x68,"%02d:%02d:%02d")` |
| UIScenePanel | 0x68 | `m_nStateTextOffsetY` | int | `Render` `*(&m_nRenderState + 2)`（0x60+8）记 v18，与 v20 组成文字 Y |
| UIScenePanel | 0x6c | `m_nStateTextOffsetX` | int | `Render` `*(&m_nRenderState + 3)`（0x60+0xC）记 v20，与 v19 相加 |
| UIScenePanel | 0x70 | `m_bStateTextUseStateColor` | unsigned char | `Render` `if (*((_BYTE *)&m_nRenderState + 16))`（0x60+0x10）选状态色参数 |
| UIScenePanel | 0xd4 | `m_bStateTextParamEnabled` | unsigned char | `Render` `if (*((_BYTE *)&m_nStateParamColor + 4))`（0xd0+4）才走 UIRenderPar |
| UIScenePanel | 0x48 | `m_fScaleX` | float | `Render` `1.0 - *(float *)&m_unk_0x48`、`v29 * *(float *)&m_unk_0x48` |
| UIScenePanel | 0x4c | `m_fScaleY` | float | `Render` 与 0x48 成对参与同一文字坐标缩放；UIScene 同偏移名 `m_fScaleY` |
| UIScenePanel | 0x3798 | `m_bSettingsUIActive` | unsigned char | CreateSettingsUI 写1；UpdateAnimation/StopAllSounds 写0；OnMessage 读 |
| CCBRoleState | 0x50 | `m_nBaseScreenWidth` | int | ctor `mov [esi+50h],320h`（800） |
| CCBRoleState | 0x54 | `m_nBaseScreenHeight` | int | ctor `mov [esi+54h],258h`（600） |
| CCBRoleState | 0x60 | `m_bCombatDialogActive` | unsigned char | InitCombatDialog 置1；DispatchCombatAction 0/1；StartLineupPhase 置1 |
| CCBRoleState | 0x120 | `m_aEventFlags` | int[18]（类型不变） | HandleEvent `LOBYTE/BYTE1(m_unk_0x120[11]/[14]/[16]/[17])` 读作事件状态位，[14] BYTE1 置1 |

类型变化：0x48/0x4c `int→float`（同尺寸）；0x60 `int→unsigned char`（后续字节归 gap，见 §4）；0x68 新增28B。其余名称/类型不变，三处 `binary_size`（CCBRoleState/ UIScenePanel）未改。

## 4. 读数与两态对照

- 带本批改动：`check` = `0 new errors + 19 frozen(advisory), 111 warnings — PASS`（补 4 条 name_note 后）；`probe all` 04:01:36 = 229/177/52/0，sum=464；外部 #330 修复后 04:17:37 = 229/**180**/49/0，sum=**467**。
- 两态（只回退本批 12 处，apply/export+codegen+probe 全链重跑）04:08:17 = **229/177/52/0，sum=464**，与带改动逐项相同 ⇒ 本批对 ok/sum 零影响。
- 退化来源（并发改动，不在本卡写域）：`pal3/src/Misc/UIButton.cpp` fail5（C2440 enum 转换）、`pal3/src/Misc/UIPushButton.cpp` fail1（C2511 LoadResource 重载）；这两单元不引用本批成员，`grep` 新名在 `_errors.jsonl` 0 命中。
- 结论：gap 字节 −35 B 达标；ok 180（≥178 已达标）；sum 467 仍 >456（差 11），如实记 false；两态相同证明本批 12 处零影响，差额来自外部在途改动。
- 复核补记：`CCBRoleState 0x50/0x54` 的 `name_note` 已补 `ctor sub_456AB0 asm:134658/134659`；`UIScenePanel 0x6c` 补 `Render v20 = *(&m_nRenderState + 3)`。

### 4.1 owner 书面豁免（thread seq7，2026-12-03 04:39）

lead 洞渊原文：「`sum_errors ≤ 456` 不作为本卡门禁，改为『两态相同』」；判定四项：①check 0 new + 19 frozen；②两态（回退 12 处）逐项相同 ⇒ 本批零影响；③12 处 `binary_size` 未变；④gap 同脚本 −35B。`+ =`（16 处全树）属 `pipeline/gen` 生成器缺陷，由 lead 另开卡修，不计入本卡。

## 5. 未落地原因汇总

- LineupUI 0x1128/0x11c0：同址被强转 `UIPushButton *` 与 `UICaption *`，与 152/248/96B 尺寸冲突，不能拿强转当类型证据。
- CCBUIPanel 0x48b8：`PalScript::PalScript` 被调，但 224B≠PalScript 344B，元素类未证。
- UITitle_YXXX 0x2e0：5×344 元素类 `0x56AC70` 未登记，名称不可发明。
- StateUI 0x27048：792B 非 5×152，UIFrameContainer[5] 步长不成立。
- SaleUI 0x10568/StateUI 0x25C37/ArcSceneMonster 0x8：只有清零/裸偏移，无字段语义。

## 6. 复跑命令

```bash
cd /home/peng/workspace/PAL3Decomp
python3 tools/run_apply_export_idalib.py
python3 pipeline/cli.py codegen all --skip-probe
python3 pipeline/probe_compile.py all          # 读 census: 229/177/52/0, sum 464
python3 pipeline/cli.py check                  # 0 new + 19 frozen, 110 warnings
# gap 求和脚本见 §0
```

## 7. 遗留

- 0x70/0xd4 门控与状态色参数的具体取值域（是否还有 2/4 以外的值）未枚举。
- CCBRoleState 0x120 的 18 个 int 中仅 4 个索引有读点，其余语义未证。
- 0x68 缓冲剩余 28B 内是否有第二字段（`%d/%d` 与 `%02d:%02d:%02d` 共用）未拆。
