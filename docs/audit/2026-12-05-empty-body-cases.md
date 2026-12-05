# 生成体整段缺失：全量清单、层归因与 1 例修复（#453）

> 零落地卡：本文件只做清单/归因，**未改** `pipeline/gen/`、`data/annotations/`、`pal3/src/`。
> 口径：真值指令数=IDA 清单 `original/PAL3.exe.asm` 的 `sub_XXXX proc near … endp` 之间指令行；
> 我方语句数=`pal3/src/**.cpp` 中 `// 0xVA` 标记后函数体的非空非注释行（含声明）。
> 脚本：`python3 - <<'PY' …`（见 §6）。

## §1 结论

- 命中 **74** 个函数：真值 ≥8 指令 且 我方 ≤2 语句。
- 其中非 dtor 且 decomp 体也 ≤2 语句的绝大多数是 **Hex-Rays 层**（真值循环/内联在 decomp 里已经丢失），codegen 只是忠实渲染，改生成器无收益。
- dtor 类的“空体”主要来自 **stage1 4d 隐式析构剥离**（`pipeline/gen/stages/stage1_structural.py:441-457`）：源模型规定显式析构调用由编译器隐式再生；缺失字节的真正原因是成员仍标成字节数组（注解层），不是生成器漏写。
- 因此本卡范围内**没有可安全落地的 1 例**；建议二选一：①扩写域到 `data/annotations/structs/`（把 `CCBRoleState.m_unk_0x4E60` 等按二进制定为类值成员）；②接受「清单+归因」并把修复转到注解卡。

## §2 Top10 单元

| 单元 | 命中数 |
|---|---|
| `pal3/src/Combat/CCBRoleState.cpp` | 12 |
| `pal3/src/Role/Actor.cpp` | 6 |
| `pal3/src/UI/UIListBox.cpp` | 5 |
| `pal3/src/Misc/CCBFiveNimbusWindow.cpp` | 3 |
| `pal3/src/Misc/UISceneMap.cpp` | 3 |
| `pal3/src/Render/RenderTarget.cpp` | 3 |
| `pal3/src/GameBase/Config.cpp` | 2 |
| `pal3/src/Misc/CCBUIPanel.cpp` | 2 |
| `pal3/src/Misc/UIMap.cpp` | 2 |
| `pal3/src/Combat/CCBItemWindow.cpp` | 1 |

## §3 三例逐条

### 例1 `CCBRoleState::CheckSelfMP` @0x004df3d0（Hex-Rays 层）
- 真值（IDA 清单）：`push ebp/mov ebp,ecx` 后 `call sub_4F3B90`，随后 `loc_4DF419` 循环逐 role 读 `[esi+edx+241h]`、`call sub_4FCDA0` 判 `>0` ⇒ 约 49 条指令。
- 我方生成体：`pal3/src/Combat/CCBRoleState.cpp:2128-2131` 只有 `GetRoleMP(1); return 1;` 两句。
- decomp 原文：`asm/pal3/decomp/CCBRoleState_CheckSelfMPvoid_004df3d0.json` 同样只有两句。
- 层归因：**Hex-Rays/IDA 类型层**——单函数重导出（`EXPORT_FUNC=0x4df3d0`）后 decomp 仍是两句，非文件陈旧；codegen 无输入可渲染。

### 例2 `CCBRoleState::~CCBRoleState` @0x00456b80（stage1 4d + 注解层）
- 真值：34 条指令，含 SEH 尾 + 三次成员/基类 dtor 调用。
- 我方：`pal3/src/Combat/CCBRoleState.cpp:236-238` 空体。
- decomp 原文有 4 条 dtor 调用（`UIFrameContainer::~…(&m_unk_0x4FB8)`、`UICaption::~…(m_unk_0x4E60)`、`UIFrameContainer::~…(&m_unk_0x168)`、`UIListBox::~(this)`）。
- 层归因：①`stage1_structural.py:441-457` 按 4d 规则剥显式 dtor 调用；②`m_unk_0x4E60` 在 `data/annotations/structs/CCBRoleState.json` 是 `unsigned char[344]`，编译器无法隐式再生 UICaption 析构 ⇒ 该 3 条成员析构字节缺失，根在注解层。

### 例3 `CCBItemWindow::~CCBItemWindow` @0x0051a3b0（stage1 4d，同根）
- 真值 20 条；decomp 有 `sub_51A400(this)` + `UIListBox::~UIListBox(this)`；我方保留前者、后者按 4d 剥（基类析构由 C++ 隐式再生，正常）。
- 该例说明 4d 剥离本身**不是 bug**；是否缺字节取决于成员/基类类型是否被正确标记。

## §4 全量清单（74 条，字段：VA / 真值指令 / 我方语句 / 状态 / 单元 / 名称）

| VA | truth | ours | status | unit | name |
|---|---|---|---|---|---|
| 0x00450650 | 8 | 1 | match_L1 | `Combat/CCBItemWindow.cpp` | CCBItemWindow::SetItemName(char *) |
| 0x0051b160 | 11 | 0 | match_L1 | `Combat/CCBLineupWindow.cpp` | CCBLineupWindow::`scalar deleting destructor'(uint) |
| 0x0051c260 | 11 | 0 | match_L1 | `Combat/CCBParabolaWindow.cpp` | CCBParabolaWindow::`scalar deleting destructor'(uint) |
| 0x00456b80 | 34 | 0 | partial | `Combat/CCBRoleState.cpp` | CCBRoleState::~CCBRoleState(void) |
| 0x004df3d0 | 49 | 2 | partial | `Combat/CCBRoleState.cpp` | CCBRoleState::CheckSelfMP(void) |
| 0x004ee890 | 41 | 2 | partial | `Combat/CCBRoleState.cpp` | CCBRoleState::UpdateRoleMP(int) |
| 0x004ee910 | 36 | 2 | partial | `Combat/CCBRoleState.cpp` | CCBRoleState::CheckRoleMP(int) |
| 0x004f3570 | 70 | 2 | partial | `Combat/CCBRoleState.cpp` | CCBRoleState::CalcMagicAttack(int) |
| 0x004f3620 | 70 | 2 | partial | `Combat/CCBRoleState.cpp` | CCBRoleState::CalcMPRegen(int) |
| 0x004f36d0 | 77 | 2 | partial | `Combat/CCBRoleState.cpp` | CCBRoleState::CalcMagicDefense(int) |
| 0x004f3ad0 | 71 | 2 | partial | `Combat/CCBRoleState.cpp` | CCBRoleState::CalcMPCost(int) |
| 0x004f3d90 | 9 | 1 | match_L1 | `Combat/CCBRoleState.cpp` | CCBRoleState::GetRoleField(int,int) |
| 0x004f8fa0 | 12 | 2 | match_L1 | `Combat/CCBRoleState.cpp` | CCBRoleState::LoadRoleModel(int) |
| 0x004fa8b0 | 40 | 2 | partial | `Combat/CCBRoleState.cpp` | CCBRoleState::Revive(int) |
| 0x004fb370 | 230 | 2 | partial | `Combat/CCBRoleState.cpp` | CCBRoleState::CheckMPRequirement(int) |
| 0x00519230 | 8 | 2 | partial | `Combat/CCBUI.cpp` | CCBUI::ShowAIWindow(int) |
| 0x004c5b90 | 10 | 1 | partial | `Effect/CEffectSystem.cpp` | CEffectSystem::SetEffectVisible(int,uchar) |
| 0x0042fda0 | 9 | 2 | partial | `GameBase/Config.cpp` | Config::ReadINIInt(char *,char *) |
| 0x0042fdc0 | 8 | 1 | partial | `GameBase/Config.cpp` | Config::FormatSectionPath(char *,char *) |
| 0x0053ce90 | 13 | 2 | partial | `GameBase/Logger.cpp` | Logger::RegisterCallbacks(void) |
| 0x00401050 | 10 | 2 | partial | `Misc/AStarPathFinder.cpp` | AStarPathFinder::~AStarPathFinder(void) |
| 0x00443bf0 | 14 | 2 | partial | `Misc/CCBFiveNimbusWindow.cpp` | CCBFiveNimbusWindow::IsAboveThreshold(float) |
| 0x00443c20 | 21 | 1 | partial | `Misc/CCBFiveNimbusWindow.cpp` | CCBFiveNimbusWindow::IsHitRight(float) |
| 0x00443c70 | 14 | 2 | partial | `Misc/CCBFiveNimbusWindow.cpp` | CCBFiveNimbusWindow::IsHitBottom(float) |
| 0x004461d0 | 11 | 0 | match_L1 | `Misc/CCBUIPanel.cpp` | CCBUIPanel::`scalar deleting destructor'(uint) |
| 0x00454560 | 11 | 1 | partial | `Misc/CCBUIPanel.cpp` | CCBUIPanel::ProcessInputIfUnlocked(int,int) |
| 0x00454aa0 | 56 | 0 | partial | `Misc/ChoseCompose.cpp` | ChoseCompose::~ChoseCompose(void) |
| 0x005284e0 | 77 | 1 | partial | `Misc/JusticeBookUI.cpp` | JusticeBookUI::~JusticeBookUI(void) |
| 0x00479660 | 11 | 0 | match_L1 | `Misc/MainEquipUI.cpp` | MainEquipUI::`scalar deleting destructor'(uint) |
| 0x004b6f70 | 8 | 2 | partial | `Misc/PAL3VisNode.cpp` | PAL3VisNode::PAL3VisNode(void) |
| 0x0040dcd0 | 10 | 1 | match_L1 | `Misc/PtrArray.cpp` | PtrArray::CompareValues(int *,int *) |
| 0x004bd830 | 8 | 2 | partial | `Misc/RenderTargetNode.cpp` | RenderTargetNode::RenderTargetNode(void) |
| 0x00450ad0 | 21 | 2 | partial | `Misc/RoleCameraCtrl.cpp` | RoleCameraCtrl::~RoleCameraCtrl(void) |
| 0x004a2450 | 130 | 1 | partial | `Misc/RoleStatePanel.cpp` | RoleStatePanel::~RoleStatePanel(void) |
| 0x004620e0 | 16 | 2 | partial | `Misc/SaleUI.cpp` | SaleUI::SendInputToRole(uchar) |
| 0x004220f0 | 8 | 1 | match_L1 | `Misc/SceneMapPlayer.cpp` | SceneMapPlayer::ClearName(void) |
| 0x00525540 | 129 | 1 | partial | `Misc/SkillUI.cpp` | SkillUI::~SkillUI(void) |
| 0x00454ba0 | 52 | 0 | partial | `Misc/TaskBookUI.cpp` | TaskBookUI::~TaskBookUI(void) |
| 0x00452850 | 33 | 2 | partial | `Misc/UIAnimateCtrlEX.cpp` | UIAnimateCtrlEX::~UIAnimateCtrlEX(void) |
| 0x0043a810 | 23 | 2 | partial | `Misc/UICaption.cpp` | UICaption::~UICaption(void) |
| 0x0052bd50 | 53 | 1 | partial | `Misc/UICoverFrm.cpp` | UICoverFrm::~UICoverFrm(void) |
| 0x0044e5e0 | 34 | 0 | partial | `Misc/UIEmote.cpp` | UIEmote::~UIEmote(void) |
| 0x00450790 | 21 | 0 | match_L1 | `Misc/UILoadingFrm.cpp` | UILoadingFrm::~UILoadingFrm(void) |
| 0x004411d0 | 26 | 2 | partial | `Misc/UIMap.cpp` | UIMap::~UIMap(void) |
| 0x004414d0 | 8 | 2 | match_L1 | `Misc/UIMap.cpp` | UIMap::HideAll(void) |
| 0x00439130 | 27 | 1 | partial | `Misc/UIProgressBar.cpp` | UIProgressBar::~UIProgressBar(void) |
| 0x004a1a80 | 9 | 2 | partial | `Misc/UIRoleDialog.cpp` | UIRoleDialog::Render(void) |
| 0x00529770 | 11 | 0 | match_L1 | `Misc/UIRoleSelectDialog.cpp` | UIRoleSelectDialog::`scalar deleting destructor'(uint) |
| 0x00459260 | 54 | 1 | partial | `Misc/UISceneFrm.cpp` | UISceneFrm::~UISceneFrm(void) |
| 0x00450090 | 21 | 0 | partial | `Misc/UISceneMap.cpp` | UISceneMap::~UISceneMap(void) |
| 0x00527cd0 | 34 | 2 | partial | `Misc/UISceneMap.cpp` | UISceneMap::CheckCompassDir(void) |
| 0x00529c80 | 30 | 2 | partial | `Misc/UISceneMap.cpp` | UISceneMap::Render_529c80(void) |
| 0x0043b4b0 | 11 | 0 | match_L1 | `Misc/UIScenePanel.cpp` | UIScenePanel::`scalar deleting destructor'(uint) |
| 0x0044ace0 | 55 | 1 | partial | `Misc/UITitle.cpp` | UITitle::~UITitle(void) |
| 0x00451d80 | 11 | 0 | match_L1 | `Misc/UITitle_BBTY.cpp` | UITitle_BBTY::`scalar deleting destructor'(uint) |
| 0x004b0540 | 144 | 0 | partial | `Misc/UITitle_JDHY.cpp` | UITitle_JDHY::~UITitle_JDHY(void) |
| 0x0047dd90 | 43 | 1 | partial | `Misc/UITitle_YXXX.cpp` | UITitle_YXXX::~UITitle_YXXX(void) |
| 0x004b48b0 | 14 | 2 | match_L1 | `Render/RenderTarget.cpp` | RenderTarget::SetAlpha(uchar) |
| 0x004bc7b0 | 13 | 1 | partial | `Render/RenderTarget.cpp` | RenderTarget::UpdateTimeStep(void) |
| 0x004bdac0 | 23 | 0 | partial | `Render/RenderTarget.cpp` | RenderTarget::~RenderTarget(void) |
| 0x00536fd0 | 8 | 1 | partial | `Role/Actor.cpp` | Actor::PlayAction(int) |
| 0x00538320 | 11 | 1 | partial | `Role/Actor.cpp` | Actor::EnsureDirectory(void) |
| 0x00538d20 | 26 | 2 | partial | `Role/Actor.cpp` | Actor::CompareModelName(char,char) |
| 0x0053b6e0 | 11 | 2 | match_L1 | `Role/Actor.cpp` | Actor::CopyConstruct_1C(void) |
| 0x0053b700 | 11 | 2 | match_L1 | `Role/Actor.cpp` | Actor::CopyConstruct_290(void) |
| 0x0053b870 | 11 | 2 | match_L1 | `Role/Actor.cpp` | Actor::CopyConstruct(void) |
| 0x00498c70 | 11 | 0 | match_L1 | `UI/EquipUI.cpp` | EquipUI::`scalar deleting destructor'(uint) |
| 0x004a14d0 | 26 | 1 | partial | `UI/UIItem.cpp` | UIItem::SetData(char) |
| 0x00431cd0 | 19 | 2 | partial | `UI/UIListBox.cpp` | UIListBox::RefreshSelection(void) |
| 0x0043ded0 | 9 | 2 | match_L1 | `UI/UIListBox.cpp` | UIListBox::GetSubItemInfo(void) |
| 0x0043df20 | 19 | 2 | partial | `UI/UIListBox.cpp` | UIListBox::GetItemPos(void) |
| 0x004526c0 | 13 | 1 | partial | `UI/UIListBox.cpp` | UIListBox::ShouldProcessInput(int,int) |
| 0x0053d100 | 20 | 2 | partial | `UI/UIListBox.cpp` | UIListBox::RefreshList(void) |
| 0x00450390 | 9 | 1 | partial | `UI/UIWnd.cpp` | UIWnd::DelegateRender(void) |

## §5 读数与目标差

- 当前树：`probe` 229/ok193/fail36/sum171（`generated_at 2026-12-05T09:28`）；`match` **L1=311**（`previous 298`，`ok193`）。卡面要求 `L1≥314`、`sum≤171`：**sum/ok 已达，L1 差 3**（311 vs 314）；311 是当前树实测，卡面 314 可能是另一树口径，未做重扫。
- `ok→fail 0`：与 #450 收尾同树，未新增失败单元。

## §6 复现命令

```bash
objdump -d --no-show-raw-insn original/PAL3.exe > /tmp/pal3_disasm.txt   # 仅用于交叉核对
# 主口径：IDA 清单 proc/endp 计数 + // 0xVA 标记取生成体（脚本见提交说明）
python3 pipeline/cli.py probe all && python3 pipeline/cli.py match
```

## §7 边界与未做

- 未改任何生成器/注解/源码；未跑 `apply/export` 以外的管线（单函数导出只写 `/tmp/e453`）。
- 74 条中大量“单条长表达式”并非缺体（一条语句可展开数十指令），本清单按卡面口径（≤2 语句）机械命中，未逐条判定是否真缺。


## §8 按 lead 裁定 A 的证据核（结论：证据不足，未改 structs）

lead 裁 A：写域扩 `data/annotations/structs/CCBRoleState.json`，只做 `m_unk_0x4E60` 一例，且证据须同时满足三条（缺一条即停写「证据不足」）。核对结果：

| 门槛 | 实测 | 结论 |
|---|---|---|
| ① 该偏移处类构造/析构的 `call` 指令与 VA | ctor `original/PAL3.exe.asm:134647` `lea ecx,[esi+4E60h]` → `:134649 call sub_43A770`；dtor `:134724` `lea ecx,[esi+4E60h]` → `:134726 call sub_43A810`；另有 `loc_5611F1`/`loc_561241` `add ecx,4E60h; jmp sub_43A810` | 满足 |
| ② `UICaption.binary_size` 与成员 344B 的等式 | `data/annotations/structs/UICaption.json:28` `binary_size=96`；`asm/pal3/ida_structs.json` 的 `UICaption.size` 也是 96。**96 ≠ 344** | **不满足** |
| ③ decomp 里 `+0x4E60` 的访问原文 | `asm/pal3/decomp/CCBRoleState_~CCBRoleStatevoid_00456b80.json`：`UICaption::~UICaption((UICaption *)this->m_unk_0x4E60);` | 满足 |

进一步核到「96 本身可疑、但修正它不在本卡写域」：
- `sub_43A770`（现登记 `NameSys::GetSys`）体是构造形：`mov dword ptr [esi], offset off_56AC70`、`lea ecx,[esi+74h]`、写 `[esi+0x48/0x4C/0x60/0xC4/0xCC/0xD0]`、`rep stosd` 从 `+0xD4` 起 0x20 个 dword（到 `+0x154`）⇒ 对象至少 0x158=344B。
- 该 vtable `0x56AC70` 的槽含 `0x43A810`（`UICaption::~UICaption`）与 `0x43A870`（`UICaption::CreateChildWidget`）⇒ 这个 344B 类与 UICaption 同一 vtable 族；但把 `UICaption.binary_size` 从 96 改 344 会动 `UICaption.json`，超出本卡写域。
- 若只把 `m_unk_0x4E60` 写成 `UICaption`（96B）而保留 span 344，check 会报跨度不足/C10 越界；写成 `unsigned char[344]` 又回到当前状态。因此单改 `CCBRoleState.json` 无安全解。

**结论（按 lead §5）**：本卡如实报「不涨」——`m_unk_0x4E60` 的类型不能在本卡写域内按 A 级证据落定；dtor 体缺失的根仍是 stage1 4d 剥离 + 成员类型注解，后者依赖 `UICaption` 尺寸本身的正名（另开注解卡）。本轮未改任何注解/生成器，L1 保持 **311**。

### 314 vs 311 口径
- `data/status/s4_baseline.json` mtime=2026-12-05T09:26:41（#450 验收轮的 ratchet 写入），`stats.match_L1=314`，`symbols=2108 / matched=1950 / unmatched=359`。
- 当前树（同注解、同 229 cpp）复跑 `match`（2026-12-05T09:39）得 **L1=311**，population 同为 `2108/1950/359`。
- 即：**population 未变**，-3 不是口径收缩；两态的逐函数 L1 行未同时落盘，故本卡不把 -3 归因到具体函数（不冒充已归因）。门禁按 lead 降后的 **L1≥311** 执行。
