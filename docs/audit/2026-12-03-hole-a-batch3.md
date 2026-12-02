# A 类洞第 3 批：剔除高风险洞后落 12 处（#334）

> 日期：2026-12-03。写域：`data/annotations/structs/` + 本文件。
> 结论：落地 12 个语义成员（5 个类）+ 2 处同批类型扩展封洞；`binary_size` 全部未改；
> `check_annotations` 0 new errors；probe `229/178/51/0`、sum(errors)=456。

## 1. 候选与筛选（#332 预检后）

高风险剔除（理由见 `docs/audit/2026-12-03-hole-precheck-invariant.md` §2–§3）：有 `reg_EDI/reg_ESI` 基址解引用的取证函数不落——
ScriptVM 0x24/0xac/0x104/0xf8/0x320/0x36c、UIScene 0xd4、PAL3 0x1c8。

按 A 洞站点数排序（#319 表，已排除 #323/#331 落地的成员），取前 20 个**未落地**候选；另列 2 个对照行（#331 已落，不计入 20）：

| # | 类 | 偏移 | 长度(B) | 站点数 | 类型推断 / 缺什么（insufficient） | 本批 |
|---|----|------|---------|--------|-----------------------------------|------|
| 1 | CCBStage | 0xa8 | 24 | 2631 | 推断 int/计数器混合；缺逐槽写点区分（24B 内多字段同函数命中） | 未落 |
| 2 | CEffMgr | 0x0 | 6600 | 620 | 推断子对象/数组混合；缺各段构造/访问边界 | 部分：仅落同函数可证的 0xa920/a924/a928 |
| 3 | UIScene | 0xd4 | 48 | 586 | 推断 int[12]；缺无寄存器基址的读点（取证函数有 reg_EDI） | 剔除（高风险） |
| 4 | ScriptVM | 0x24 | 408 | 408 | 推断命令参数块；缺无 reg_EDI 的访问证据 | 剔除（高风险） |
| 5 | UIRoleSelectDialog | 0x360 | 1216 | 372 | 推断 UI 子对象数组；缺逐槽 ctor/字段名 | 未落 |
| 6 | PropUI | 0x64bc | 1188 | 209 | 推断 CCBResultWindow 子对象；缺子对象边界与首成员 | 未落 |
| 7 | CCBStage | 0x48 | 80 | 166 | 推断 int[20]；缺字段语义分组 | 未落 |
| 8 | RoleSystem | 0x196c | 636 | 134 | 推断 waypoint/路径结构；缺结构首址与字段写点 | 未落 |
| 9 | CCBRoleState | 0x68 | 28 | 118 | 推断对象指针/句柄；缺它指向何物（全函数作基址但类型未定） | 未落 |
| 10 | UIScenePanel | 0x58 | 256 | 117 | 已从同洞拆出 5 个可证字段；剩余子段缺逐槽站点 | **落 5 处** |
| 11 | CCBUIPanel | 0x58 | 272 | 96 | 推断 4×68B 子块；缺 InitPanel 之外的逐字段访问 | 未落 |
| 12 | LineupUI | 0x1118 | 92 | 92 | 仅对照：#331 已落 4 个 RECT 字段，不计入 20 | 对照 |
| 13 | StateUI | 0x11b0 | 86 | 86 | 仅对照：#331 已落 4 个 RECT 字段，不计入 20 | 对照 |
| 14 | UISceneFrm | 0xb30 | 156 | 82 | 推断子对象；缺 ctor/字段写点 | 未落 |
| 15 | ScriptVM | 0xac | 316 | 82 | 推断命令参数；缺无 reg_EDI 证据 | 剔除（高风险） |
| 16 | MainEquipUI | 0x31d24 | 116 | 68 | 推断 int[29]；缺跨函数读点区分 | 未落 |
| 17 | Camera | 0x198 | 136 | 58 | 推断 float/矩阵块；ctor 仅清零+常量，缺用途 | 未落 |
| 18 | ScriptVM | 0x104 | 312 | 54 | 推断命令参数；缺无 reg_EDI 证据 | 剔除（高风险） |
| 19 | SwordUI | 0x2bcfc | 92 | 52 | 推断子对象；缺 ctor/字段写点 | 未落 |
| 20 | UIFrameContainer | 0x7c | 28 | 42 | 已由 m_aSlots 扩展封洞（不计新增成员） | **类型扩展** |
| 21 | CameraCtrl | 0x274 | 60 | 40 | 推断 int/float 事件参数；缺 ctor 初始化与调用语义 | 未落 |
| 22 | RenderTarget | 0x68 | 20 | 36 | 推断 D3D 参数块；缺写点上下文（仅 ValidateDevice 清零） | 未落 |

附加落点（不在前20但站点最直接）：CCBRoleState 0x48a8–0x48b4 弹簧 RECT（4 处）、UISceneMap
m_state 类型扩展（96B 洞一次封）。

## 2. 12 处落地证据（A 级）

### 2.1 CCBRoleState（`binary_size`=20568 未改）

| 偏移 | 名字 | 类型 | 证据 |
|------|------|------|------|
| 0x48a8 | m_nSpringRectLeft | int | `0x44a11e lea ecx,[esi+0x48a8]`；`0x44a133 mov [ecx],edi`（x）；四值写满后 `call 0x445fa0`（UIWnd::SetRect） |
| 0x48ac | m_nSpringRectTop | int | `0x44a12a mov [esi+0x48ac],eax`（y）；同 RECT |
| 0x48b0 | m_nSpringRectRight | int | `0x44a135 add edi,0x40`；`0x44a13f mov [esi+0x48b0],edi` ⇒ right=x+64 |
| 0x48b4 | m_nSpringRectBottom | int | `0x44a130 add eax,0x40`；`0x44a145 mov [esi+0x48b4],eax` ⇒ bottom=y+64 |

生成源 `pal3/src/Combat/CCBRoleState.cpp:206-210` 已按语义名展开：
`m_nSpringRectTop = (__int64)m_fSpringPosY; ... UIWnd::SetRect(&this->m_nSpringRectLeft);`

### 2.2 CEffMgr（`binary_size` 未改）

| 偏移 | 名字 | 类型 | 证据 |
|------|------|------|------|
| 0xa920 | m_fLastSceneTime | float | `0x4cdb74 fsub [ecx+0xa920]`；`0x4cdb81 mov [ecx+0xa920],eax` 保存上一帧 fVal |
| 0xa924 | m_fSceneDelta | float | `0x4cdb8d fstp [ecx+0xa924]` 帧差 |
| 0xa928 | m_fSceneTimeAccum | float | `fld [ecx+0xa928]; fadd; fstp [ecx+0xa928]` 时间累计 |

函数：`CEffMgr::SceneMgrUpdate(float)`（decomp v1[10824/10825/10826] ↔ 0xa920/0xa924/0xa928）。

### 2.3 UIScenePanel（`binary_size` 未改）

| 偏移 | 名字 | 类型 | 证据 |
|------|------|------|------|
| 0x60 | m_nRenderState | int | `0x43aded/0x43ae05 mov eax,[esi+0x60]`；ProcessMessage/Update 写 0/1/2 |
| 0xb8 | m_aStateTextureIndices | int[3] | `0x43ae0b mov edx,[esi+ecx*4+0xb8]`（ecx=state 0..2）；Render 用 GetTableEntry16 取表项 |
| 0xc4 | m_pStateTexture | gbTexture * | `0x43ae43 mov eax,[esi+0xc4]`；非空时 `0x43ae63` 交 gbTextureArray |
| 0xc8 | m_nStateTextureColor | unsigned int | `0x43ae4d mov ecx,[esi+0xc8]`，作 gbColorQuad 颜色 |
| 0xd0 | m_nStateParamColor | unsigned int | `0x43af66 mov edx,[esi+0xd0]`，UIRenderPar 第5参 |

生成源 `pal3/src/Misc/UIScenePanel.cpp:116`：`m_nStateTextureColor = this->m_aStateTextureIndices[m_nRenderState];`。

### 2.4 类型扩展封洞（不计新增成员）

| 类 | 成员 | 旧类型 | 新类型 | 证据 |
|----|------|--------|--------|------|
| UISceneMap | m_state(0x3f0) | int | int[25] | LoadCompass `*(&m_state+22..24)`；`0x45122b mov [esi+0x448],ecx`、`0x451235 [0x44c]`、`0x45123f [0x450]` ⇒ 0x3f0..0x453，洞 0x3f4–0x453 全封 |
| UIFrameContainer | m_aSlots(0x64) | int[6] | int[13] | Render 用 m_aSlots[7..12]；ctor `0x442306-0x442348` 清 0x7c/80/84/88；0x64..0x97，洞 0x7c–0x97 封 |

`binary_size`：UISceneMap 1108、UIFrameContainer 152，均未改。

## 3. 改名前后反编译对照（2 例）

### 3.1 CCBRoleState::UpdateSpringAnim

改前（无成员名，Hex-Rays 以 `&m_RoleXor[11].sModel` 偏移表达）：
```c
*(_DWORD *)&this->m_RoleXor[11].sModel... = ...
```
改后（`CCBRoleState.cpp:205-210`）：
```c
this->m_nSpringRectTop = (__int64)m_fSpringPosY;
*(float *)&this->m_nSpringRectLeft = v12;
this->m_nSpringRectRight = LODWORD(v12) + 64;
this->m_nSpringRectBottom = (__int64)m_fSpringPosY + 64;
(((UIWnd *)&this->m_SlotUIWnd))->UIWnd::SetRect(&this->m_nSpringRectLeft);
```

### 3.2 UIScenePanel::Render

改前：`v11 = *(&this->m_nWndHeight + 3); v26 = *(&this->m_nWndHeight + v11 + 25);`
改后（`UIScenePanel.cpp:116`）：`m_nStateTextureColor = this->m_aStateTextureIndices[m_nRenderState];`

## 4. 读数（同一管线运行内）

- `python3 pipeline/cli.py check`：`0 new errors + 19 frozen(advisory), 110 warnings — PASS`。
  首轮 1 new（`duplicate member 'm_nPanelState' 0x3634/0x60`）改名 m_nRenderState 后归零。
- `run_apply_export_idalib.py`：RC=0，Exported 3589，907 structs / 67 enums。
- `python3 pipeline/cli.py codegen all --skip-probe`：RC=1，仅链尾 `compile_regression.py` 旧基线（已知）；cpp=229。
- `python3 -m pipeline.probe_compile all`：RC=0，census `2026-12-03T03:18:05`
  `total 229 / ok 178 / fail_own 51 / imported 0 / sum(errors)=456`。
  门禁：ok 178 ≥ 174；sum 456 ≤ 496；目标 5 类单元：UIScenePanel/UISceneMap/UIFrameContainer = ok，
  CCBRoleState fail 12、CEffMgr fail 4（均为既有类型/寄存器族，非本批新增名）。
- `tools/codegen_invariant_lint.py`：`OK（无新增不变量破坏）`。
- 12 处均未改 `binary_size`；两个扩展类尺寸亦未改。

## 5. gap 计数（同口径前后）

按 QA 复算的**同口径**（#331 §5 的 `char _gap_X[N]` 声明求和脚本）：

| 口径 | #331 后 | 本批后 | 变化 |
|------|---------|--------|------|
| 声明条目 | 1155 | 1158 | +3（洞被成员切开） |
| 声明字节 | 139448 | 139392 | **−56B（下降，达标）** |

另一口径 `grep -rh '_gap_' pal3/src --include=*.h | wc -l`：1165→1168（+3，含注释/引用，方向与声明条目一致）。

目标类明细：#UISceneMap 0 条（96B 洞归零）；UIFrameContainer 2 条 / 27B；UIScenePanel 15 条 / 389B；
CCBRoleState 23 条 / 4475B；CEffMgr 2 条 / 2336B。

结论：声明字节下降 56B，条目 +3 是「一条洞被新成员切成多条」的预期噪声，不是洞变大；不再使用 140408
（那是「所有 `_gap_` 出现」口径，与 139448 不同尺）。

## 6. 未落地原因（前20中）

见 §1 表「本批」列。归纳四类：
1. **高风险寄存器**：ScriptVM 全部、UIScene 0xd4、PAL3 0x1c8 —— #332 预检判据命中，剔除；
2. **无逐槽站点**：UIRoleSelectDialog 0x360、UISceneFrm 0xb30、SwordUI 0x2bcfc（大段仅整体 memset）；
3. **子对象边界未定**：PropUI 0x64bc、LineupUI/StateUI 余量；
4. **用途不可区分**：Camera 0x198（ctor 只清零/写常量）、CCBStage 0xa8/0x48（混合计数器）、CCBRoleState 0x68（函数内全作对象指针，字段语义待定）。

## 7. 复跑命令

```bash
python3 pipeline/cli.py check
python3 tools/run_apply_export_idalib.py
python3 pipeline/cli.py codegen all --skip-probe
python3 -m pipeline.probe_compile all
python3 tools/codegen_invariant_lint.py
python3 - <<'PY'  # gap 目标类
import glob,re
for cls in ['UISceneMap','UIFrameContainer','UIScenePanel','CCBRoleState','CEffMgr']:
    f=glob.glob(f'pal3/src/**/{cls}.h',recursive=True)[0]
    ls=[l for l in open(f) if '_gap_' in l]
    print(cls,len(ls),sum(int(re.search(r'\[(\d+)\]',l).group(1)) if '[' in l else 0 for l in ls))
PY
```
