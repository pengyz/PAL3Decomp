# vtable 归属普查：一址多类 / 一类多址与 ctor 写表交叉核查（只读）

- 生成时间：2026-12-03；数据源 `data/annotations/structs/*.json`、`data/status/_disasm_cache.txt`、`asm/pal3/function_identity.json`、`asm/pal3/decomp/*.json`。
- 脚本：`/tmp/vt_census_322.py`（可复跑）；本卡未修改任何注解，只新增本文档。

## 1. 总体计数

- 有 `vtables` 的类：111 个（structs 887 个 JSON）；vtable 条目 **135**，唯一地址 **132**。
- 一址多类 claim：**3** 个地址；一类多址：**19** 个类。
- 槽 0 形态：dtor-ish **29**、behavior **100**、空槽/无槽 **5**、非法地址 **1**。
- 只有 1 张表没有任何 ctor 写点（`gbLightObj` 的 `external` 字符串伪地址，来源明确写“外部 vtable 不认领”）。

## 2. 一址多类 claim（应唯一，3 例）

| 地址 | claim 类 | 写点（VA + 原文） | 判定 |
|---|---|---|---|
| `0x0056f674` | CEffBink, EffAudioNode | `0x004c159c` `mov    DWORD PTR [eax],0x56f674`<br>`0x004c166b` `mov    DWORD PTR [ebp+0x0],0x56f674` | CEffBink 的 ctor（0x4c1660）写；EffAudioNode 无自己的写点，CEffBink bases 也没有 EffAudioNode ⇒ EffAudioNode 这条 claim 应撤（疑似旧重复类）。 |
| `0x0056a9bc` | Role, ScriptObj | `0x00411b30` `mov    DWORD PTR [esi],0x56a9bc`<br>`0x00411cc3` `mov    DWORD PTR [esi],0x56a9bc` | 两类的 ctor 都在 `[esi]` 写同一表；Role 另有 0x56a9c0(+0x38)/0x56a9cc(+0x40) 两张子表。倾向：ScriptObj 是 Role 的基类/同布局 ICF，Role 继承该表；若要唯一 claim，归 ScriptObj，Role 条目标“继承”。 |
| `0x0056acb8` | UIFrameWnd, UIScene | `0x0043bb78` `mov    DWORD PTR [esi],0x56acb8`<br>`0x0043bbb0` `mov    DWORD PTR [ecx],0x56acb8` | 只有 UIFrameWnd 的 ctor（0x43bb70）写；UIScene 的 bases 只有 UIWnd，没有 UIFrameWnd，且 UIScene 自己的表是 0x56acd8 ⇒ UIScene 这条 claim 应撤（或补 UIFrameWnd 基类后改成继承）。 |

> 回归样例：`0x570a04`（原误挂 CPK）现在 **0 条 claim**，符合 #303/#307 的撤回结果；它不在本表 135 条内。

## 3. 一类多址（19 个类）

| 类 | 地址列表 | 判定 |
|---|---|---|
| CEffAction | `0x0056f5e4`, `0x0056f5d8` | 合法 MI：主表 + `[reg+0xc]`（CTaskTpl 基@12）两表，写点均在 ctor 内。 |
| CEffBink | `0x0056f674`, `0x0056f668` | 合法 MI：主表 + `[reg+0xc]`（CTaskTpl 基@12）两表，写点均在 ctor 内。 |
| CEffCallBack | `0x0056f71c`, `0x0056f710` | 合法 MI：主表 + `[reg+0xc]`（CTaskTpl 基@12）两表，写点均在 ctor 内。 |
| CEffCylinder | `0x0056f7c8`, `0x0056f7bc` | 合法 MI：主表 + `[reg+0xc]`（CTaskTpl 基@12）两表，写点均在 ctor 内。 |
| CEffExplosive | `0x0056f878`, `0x0056f86c` | 合法 MI：主表 + `[reg+0xc]`（CTaskTpl 基@12）两表，写点均在 ctor 内。 |
| CEffGrid | `0x0056f920`, `0x0056f914` | 合法 MI：主表 + `[reg+0xc]`（CTaskTpl 基@12）两表，写点均在 ctor 内。 |
| CEffMeteor | `0x0056f978`, `0x0056f96c` | 合法 MI：主表 + `[reg+0xc]`（CTaskTpl 基@12）两表，写点均在 ctor 内。 |
| CEffModel | `0x0056f9dc`, `0x0056f9d0` | 合法 MI：主表 + `[reg+0xc]`（CTaskTpl 基@12）两表，写点均在 ctor 内。 |
| CEffQuad | `0x0056fa30`, `0x0056fa24` | 合法 MI：主表 + `[reg+0xc]`（CTaskTpl 基@12）两表，写点均在 ctor 内。 |
| CEffQuake | `0x0056fa88`, `0x0056fa7c` | 合法 MI：主表 + `[reg+0xc]`（CTaskTpl 基@12）两表，写点均在 ctor 内。 |
| CEffSParticle | `0x0056fb34`, `0x0056fb28`, `0x0056fb70` | 主表+0xc（CTaskTpl@12）合法；第三张 0x56fb70 被另一 ctor 在 `[esi]` 写，且本类 writes 混杂 ⇒ 第三张待核。 |
| CEffShock | `0x0056fadc`, `0x0056fad0` | 合法 MI：主表 + `[reg+0xc]`（CTaskTpl 基@12）两表，写点均在 ctor 内。 |
| CEffectSystem | `0x0056f824`, `0x0056f844` | **可疑**：bases 为空却两张表都在偏移 0 被不同函数写，槽 0 一张还空；先定表起点/归属，勿据此改 claim。 |
| CEffgbParticle | `0x0056f8cc`, `0x0056f8c0` | 合法 MI：主表 + `[reg+0xc]`（CTaskTpl 基@12）两表，写点均在 ctor 内。 |
| Role | `0x0056a9c0`, `0x0056a9bc`, `0x0056a9cc` | 合法 MI：0x56a9bc 主表；0x56a9c0 在 `[esi+0x38]`（PalScriptWaitObj@56）、0x56a9cc 在 `[esi+0x40]`（GlowObj@64）写。 |
| UICoverFrm | `0x00570830`, `0x005706ec` | **可疑**：0x5706ec 与 0x570830 都在 `[esi]`（偏移 0）被写，而 bases 只有 UIListBox@0；两表不可能是同一对象的主/子表，需按 ctor 归属拆开。 |
| UIScene | `0x0056acb8`, `0x0056acd8` | **可疑**：0x56acb8 是 UIFrameWnd 的表，见 §2；自有表 0x56acd8。 |
| WeatherEffectNode | `0x0056a66c`, `0x0056a694`, `0x0056a6a8`, `0x0056a6b4` | **可疑**：bases 为空，但表项带 base=gbLightObj/gbRain/gbSnow，且四张都由 `[esi]`/`[edi]` 主表偏移写 ⇒ 像把派生表挂到无 bases 的父类，需补 bases 或撤挂。 |
| gbLightObj | `external`, `0x0056ab28`, `0x0056ab34` | `external` 不是地址（来源注明“外部 vtable 不认领”）；另两张表 0x56ab28/0x56ab34 在 `[esi+8]`/`[esi]` 写，属 DLL 边界，见 §5 [D]。 |

## 4. 逐表交叉核查（135 行）

列说明：本表只证明“该地址存在主写点”，不证明写表函数属于 claim 的类（函数归属受 identity 未登记区间影响）；归属冲突以 §2/§3/§5 为准。槽 0 形态取槽 0 地址前 8 条指令（含 `operator delete 0x541d10` 或名为 `~`/deleting 记 dtor-ish；`sub ecx;jmp` 记 adjustor；空槽记 none）。主写点取目标为 `[reg]`（不带偏移）的第一条；没有则留空。

| # | 地址 | claim 类 | base | 槽数 | 主写点 VA | 写表原文 | 槽0 形态 | 槽0 名 | 判定 |
|---|---|---|---|---|---|---|---|---|---|
| 1 | `0x0056a600` | AStarPathFinder |  | 3 | 0x00401007 | mov    DWORD PTR [esi],0x56a600 | behavior | AStarPathFinder? | 唯一；有主写点 |
| 2 | `0x0056a620` | GRPinput |  | 1 | 0x00402bb5 | mov    DWORD PTR [eax],0x56a620 | behavior | GRPinput? | 唯一；有主写点 |
| 3 | `0x0056a66c` | WeatherEffectNode |  | 21 | 0x00404c33 | mov    DWORD PTR [esi],0x56a66c | behavior | WeatherEffectNode? | 唯一；有主写点 |
| 4 | `0x0056a694` | WeatherEffectNode | gbLightObj | 11 | 0x0040522a | mov    DWORD PTR [esi],0x56a694 | dtor-ish | WeatherEffectNode::~WeatherEffectNode(void) | 唯一；有主写点 |
| 5 | `0x0056a6a8` | WeatherEffectNode | gbRain | 6 | 0x0040546d | mov    DWORD PTR [esi],0x56a6a8 | behavior | WeatherEffectNode? | 唯一；有主写点 |
| 6 | `0x0056a6b4` | WeatherEffectNode | gbSnow | 3 | 0x00405427 | mov    DWORD PTR [esi],0x56a6b4 | behavior | WeatherEffectNode? | 唯一；有主写点 |
| 7 | `0x0056a784` | ParticleVisNode |  | 10 | 0x00410885 | mov    DWORD PTR [esi],0x56a784 | behavior | ParticleVisNode::ForwardToImport(int) | 唯一；有主写点 |
| 8 | `0x0056a9bc` | Role |  | 5 | 0x00411b30 | mov    DWORD PTR [esi],0x56a9bc | dtor-ish | Role::`scalar deleting destructor'(uint) | 一址多类，见 §2 |
| 9 | `0x0056a9bc` | ScriptObj |  | 5 | 0x00411b30 | mov    DWORD PTR [esi],0x56a9bc | dtor-ish | Role::`scalar deleting destructor'(uint) | 一址多类，见 §2 |
| 10 | `0x0056a9c0` | Role |  | 4 | 0x00411ba0 | mov    DWORD PTR [ecx],0x56a9c0 | behavior | Object? | 唯一；有主写点 |
| 11 | `0x0056a9cc` | Role |  | 1 | 0x00411965 | mov    DWORD PTR [esi],0x56a9cc | behavior | Object? | 唯一；有主写点 |
| 12 | `0x0056aa84` | Camera |  | 1 | 0x0041bf60 | mov    DWORD PTR [esi],0x56aa84 | dtor-ish | Camera::~Camera(void) | 唯一；有主写点 |
| 13 | `0x0056aa90` | CameraCtrl |  | 3 | 0x0041cb76 | mov    DWORD PTR [eax],0x56aa90 | dtor-ish | CameraCtrl::`scalar deleting destructor'(uint) | 唯一；有主写点 |
| 14 | `0x0056aad8` | RoleSystem |  | 9 | 0x00420254 | mov    DWORD PTR [eax],0x56aad8 | behavior | RoleSystem::sub_4202F0 | 唯一；有主写点 |
| 15 | `0x0056ab28` | gbLightObj |  | 6 |  |  | behavior | gbLightObj::GetAABBox(gbAABBox *) | 无主写点/仅子表写点 |
| 16 | `0x0056ab34` | gbLightObj |  | 3 | 0x004237f1 | mov    DWORD PTR [esi],0x56ab34 | dtor-ish | gbLightObj::`scalar deleting destructor'(uint) | 唯一；有主写点 |
| 17 | `0x0056ab9c` | PtrArray |  | 1 | 0x00432952 | mov    DWORD PTR [eax],0x56ab9c | behavior | PtrArray? | 唯一；有主写点 |
| 18 | `0x0056abb8` | PalScriptMgr | PalScriptMgr | 0 | 0x00434ca6 | mov    DWORD PTR [eax],0x56abb8 | none |  | 唯一；有主写点 |
| 19 | `0x0056abc4` | PalScriptBlendTimer |  | 3 | 0x00434cfe | mov    DWORD PTR [eax],0x56abc4 | dtor-ish | PalScriptBlendTimer::`scalar deleting destructor'(uint) | 唯一；有主写点 |
| 20 | `0x0056abd4` | PalScriptProgressTimer |  | 4 | 0x00438097 | mov    DWORD PTR [eax],0x56abd4 | dtor-ish | PalScriptProgressTimer::~PalScriptProgressTimer(void) | 唯一；有主写点 |
| 21 | `0x0056abe0` | PalScriptWaitTimer |  | 3 | 0x00438247 | mov    DWORD PTR [eax],0x56abe0 | dtor-ish | PalScriptBlendTimer::`scalar deleting destructor'(uint) | 唯一；有主写点 |
| 22 | `0x0056abec` | PalScriptFadeOutTimer |  | 4 | 0x004384fc | mov    DWORD PTR [eax],0x56abec | dtor-ish | PalScriptBlendTimer::`scalar deleting destructor'(uint) | 唯一；有主写点 |
| 23 | `0x0056abf8` | PalScriptFadeInTimer |  | 3 | 0x004385fd | mov    DWORD PTR [esi],0x56abf8 | dtor-ish | PalScriptBlendTimer::`scalar deleting destructor'(uint) | 唯一；有主写点 |
| 24 | `0x0056ac08` | PalScriptAnimTimer |  | 3 | 0x00438d62 | mov    DWORD PTR [esi],0x56ac08 | dtor-ish | PalScriptAnimTimer::`scalar deleting destructor'(uint) | 唯一；有主写点 |
| 25 | `0x0056ac20` | UIProgressBar | UIWnd | 7 | 0x0043909d | mov    DWORD PTR [esi],0x56ac20 | behavior | UIWnd::ShowClipped(int) | 唯一；有主写点 |
| 26 | `0x0056ac4c` | PalScript |  | 7 | 0x0043a1a4 | mov    DWORD PTR [esi],0x56ac4c | behavior | UIWnd::ShowClipped(int) | 唯一；有主写点 |
| 27 | `0x0056acb8` | UIFrameWnd |  | 7 | 0x0043bb78 | mov    DWORD PTR [esi],0x56acb8 | behavior | UIWnd::ShowClipped(int) | 一址多类，见 §2 |
| 28 | `0x0056acb8` | UIScene |  | 7 | 0x0043bb78 | mov    DWORD PTR [esi],0x56acb8 | behavior | UIWnd::ShowClipped(int) | 一址多类，见 §2 |
| 29 | `0x0056acd8` | UIScene |  | 8 | 0x0043bd58 | mov    DWORD PTR [esi],0x56acd8 | behavior | UIWnd::ShowClipped(int) | 唯一；有主写点 |
| 30 | `0x0056acfc` | UI3DCtrl | UIWnd | 8 | 0x0043d83a | mov    DWORD PTR [esi],0x56acfc | behavior | UIWnd::ShowClipped(int) | 唯一；有主写点 |
| 31 | `0x0056ad20` | UIListBox | UIWnd | 7 | 0x0043dcd8 | mov    DWORD PTR [esi],0x56ad20 | behavior | UIWnd::ShowClipped(int) | 唯一；有主写点 |
| 32 | `0x0056ad64` | UIButton | UIWnd | 7 | 0x0043f871 | mov    DWORD PTR [esi],0x56ad64 | behavior | UIWnd::ShowClipped(int) | 唯一；有主写点 |
| 33 | `0x0056ad88` | UIPushButton | UIWnd | 8 | 0x0044074b | mov    DWORD PTR [esi],0x56ad88 | behavior | UIWnd::ShowClipped(int) | 唯一；有主写点 |
| 34 | `0x0056adac` | UIMap | UIWnd | 8 | 0x0044113f | mov    DWORD PTR [esi],0x56adac | behavior | UIWnd::ShowClipped(int) | 唯一；有主写点 |
| 35 | `0x0056add0` | UIFrameContainer | UIFrameWnd | 7 | 0x00442332 | mov    DWORD PTR [esi],0x56add0 | behavior | UIWnd::ShowClipped(int) | 唯一；有主写点 |
| 36 | `0x0056ae2c` | CCBPanelSlot |  | 7 | 0x00443198 | mov    DWORD PTR [esi],0x56ae2c | behavior | UIWnd::ShowClipped(int) | 唯一；有主写点 |
| 37 | `0x0056ae84` | CCBResultWindow | UIFrameWnd | 7 | 0x00444a4d | mov    DWORD PTR [esi],0x56ae84 | behavior | UIWnd::ShowClipped(int) | 唯一；有主写点 |
| 38 | `0x0056aea4` | UITextArea | UIWnd | 7 | 0x00444fc0 | mov    DWORD PTR [esi],0x56aea4 | behavior | UITextArea::ShowClipped(int) | 唯一；有主写点 |
| 39 | `0x0056aec8` | UIWnd |  | 7 | 0x00445ab4 | mov    DWORD PTR [esi],0x56aec8 | behavior | UIWnd::ShowClipped(int) | 唯一；有主写点 |
| 40 | `0x0056af80` | CCBUIPanel | UIListBox | 7 | 0x00446175 | mov    DWORD PTR [esi],0x56af80 | behavior | UIWnd::ShowClipped(int) | 唯一；有主写点 |
| 41 | `0x0056afa4` | PalScriptWaitObj |  | 3 | 0x0044a801 | mov    DWORD PTR [edx],0x56afa4 | dtor-ish | ArraySlots::`scalar deleting destructor'(uint) | 唯一；有主写点 |
| 42 | `0x0056afb0` | UICaption |  | 0 | 0x0044a7aa | mov    DWORD PTR [esi],0x56afb0 | none |  | 唯一；有主写点 |
| 43 | `0x0056afd4` | UITitle | UIWnd | 7 | 0x0044ac97 | mov    DWORD PTR [esi],0x56afd4 | behavior | UIWnd::ShowClipped(int) | 唯一；有主写点 |
| 44 | `0x0056b018` | UIScenePanel | UICaption | 6 | 0x0044bb92 | mov    DWORD PTR [edi],0x56b018 | behavior | UIWnd::ShowClipped(int) | 唯一；有主写点 |
| 45 | `0x0056b044` | UIEmote |  | 10 | 0x0044e607 | mov    DWORD PTR [edi],0x56b044 | behavior | UIEmote::Reset(int) | 唯一；有主写点 |
| 46 | `0x0056b050` | scScriptInstance | UIWnd | 7 | 0x0044e58f | mov    DWORD PTR [esi],0x56b050 | behavior | UIWnd::ShowClipped(int) | 唯一；有主写点 |
| 47 | `0x0056b094` | UIGameFrm | UIWnd | 7 | 0x0044efec | mov    DWORD PTR [esi],0x56b094 | behavior | UIWnd::ShowClipped(int) | 唯一；有主写点 |
| 48 | `0x0056b0b4` | UISceneMap | UIWnd | 7 | 0x00450012 | mov    DWORD PTR [esi],0x56b0b4 | behavior | UIWnd::ShowClipped(int) | 唯一；有主写点 |
| 49 | `0x0056b100` | UILoadingFrm | UIWnd | 7 | 0x00450746 | mov    DWORD PTR [esi],0x56b100 | behavior | UIWnd::ShowClipped(int) | 唯一；有主写点 |
| 50 | `0x0056b120` | RoleCameraCtrl | UIWnd | 7 | 0x00450a96 | mov    DWORD PTR [esi],0x56b120 | behavior | RoleCameraCtrl::ShowClipped(int) | 唯一；有主写点 |
| 51 | `0x0056b140` | RoleAtt |  | 10 | 0x00450ed7 | mov    DWORD PTR [edi],0x56b140 | behavior | UISceneMap? | 唯一；有主写点 |
| 52 | `0x0056b19c` | UITitle_BBTY | UIWnd | 7 | 0x00451d5a | mov    DWORD PTR [esi],0x56b19c | behavior | UIWnd::ShowClipped(int) | 唯一；有主写点 |
| 53 | `0x0056b1dc` | UIAnimateCtrlEX | UIWnd | 7 | 0x00452806 | mov    DWORD PTR [esi],0x56b1dc | behavior | UIWnd::ShowClipped(int) | 唯一；有主写点 |
| 54 | `0x0056b200` | SceneObj | UIWnd | 7 | 0x00452ffb | mov    DWORD PTR [esi],0x56b200 | behavior | UIWnd::ShowClipped(int) | 唯一；有主写点 |
| 55 | `0x0056b274` | TaskBookUI | CScreenMode | 7 | 0x0045494b | mov    DWORD PTR [esi],0x56b274 | behavior | UIWnd::ShowClipped(int) | 唯一；有主写点 |
| 56 | `0x0056b364` | CCBRoleState |  | 7 | 0x00456b36 | mov    DWORD PTR [esi],0x56b364 | behavior | UIWnd::ShowClipped(int) | 唯一；有主写点 |
| 57 | `0x0056b394` | UISceneFrm | UIWnd | 7 | 0x004591f0 | mov    DWORD PTR [esi],0x56b394 | behavior | UIWnd::ShowClipped(int) | 唯一；有主写点 |
| 58 | `0x0056b5cc` | SaleUI | UIListBox | 7 | 0x0045acde | mov    DWORD PTR [esi],0x56b5cc | behavior | UIWnd::ShowClipped(int) | 唯一；有主写点 |
| 59 | `0x0056b688` | PropUI | UIWnd | 7 | 0x0046d444 | mov    DWORD PTR [esi],0x56b688 | behavior | UIWnd::ShowClipped(int) | 唯一；有主写点 |
| 60 | `0x0056b820` | MainEquipUI | UIListBox | 7 | 0x004795cb | mov    DWORD PTR [esi],0x56b820 | behavior | UIWnd::ShowClipped(int) | 唯一；有主写点 |
| 61 | `0x0056b850` | UITitle_ArcSave | UIWnd | 7 | 0x0047bc9b | mov    DWORD PTR [esi],0x56b850 | behavior | UIWnd::ShowClipped(int) | 唯一；有主写点 |
| 62 | `0x0056b8a4` | UITitle_YXXX | UIWnd | 7 | 0x0047dd42 | mov    DWORD PTR [esi],0x56b8a4 | behavior | UIWnd::ShowClipped(int) | 唯一；有主写点 |
| 63 | `0x0056b90c` | LineupUI | UIWnd | 7 | 0x0047e8bc | mov    DWORD PTR [esi],0x56b90c | behavior | UIWnd::ShowClipped(int) | 唯一；有主写点 |
| 64 | `0x0056ba30` | StateUI | CScreenMode | 7 | 0x004831e2 | mov    DWORD PTR [esi],0x56ba30 | behavior | UIWnd::ShowClipped(int) | 唯一；有主写点 |
| 65 | `0x0056c590` | RenderTarget | UIWnd | 7 | 0x00486c6f | mov    DWORD PTR [esi],0x56c590 | behavior | UIWnd::ShowClipped(int) | 唯一；有主写点 |
| 66 | `0x0056d618` | MainPropUI | UIListBox | 7 | 0x00490e2a | mov    DWORD PTR [esi],0x56d618 | behavior | UIWnd::ShowClipped(int) | 唯一；有主写点 |
| 67 | `0x0056e170` | EquipUI | UIListBox | 7 | 0x00498c2e | mov    DWORD PTR [esi],0x56e170 | behavior | UIWnd::ShowClipped(int) | 唯一；有主写点 |
| 68 | `0x0056e190` | UIRoleDialog | UIWnd | 7 | 0x004a13c1 | mov    DWORD PTR [esi],0x56e190 | behavior | UIWnd::ShowClipped(int) | 唯一；有主写点 |
| 69 | `0x0056f040` | RoleStatePanel | UIListBox | 7 | 0x004a210c | mov    DWORD PTR [esi],0x56f040 | behavior | UIWnd::ShowClipped(int) | 唯一；有主写点 |
| 70 | `0x0056f29c` | SwordUI | UIListBox | 7 | 0x004a75a7 | mov    DWORD PTR [esi],0x56f29c | behavior | UIWnd::ShowClipped(int) | 唯一；有主写点 |
| 71 | `0x0056f33c` | UITitle_JDHY | UIWnd | 7 | 0x004b04df | mov    DWORD PTR [esi],0x56f33c | behavior | UIWnd::ShowClipped(int) | 唯一；有主写点 |
| 72 | `0x0056f36c` | RenderTarget3 |  | 3 | 0x004b6c5d | mov    DWORD PTR [eax],0x56f36c | behavior |  | 唯一；有主写点 |
| 73 | `0x0056f37c` | PAL3VisNode |  | 12 | 0x004b6f79 | mov    DWORD PTR [esi],0x56f37c | dtor-ish | PAL3VisNode::~PAL3VisNode(void) | 唯一；有主写点 |
| 74 | `0x0056f3b8` | gbChain1DNode |  | 1 | 0x004b7082 | mov    DWORD PTR [eax],0x56f3b8 | behavior | gbChain1DNode::Method(void) | 唯一；有主写点 |
| 75 | `0x0056f3c0` | CEffGroupNode |  | 2 | 0x004b72fc | mov    DWORD PTR [esi],0x56f3c0 | dtor-ish | CEffGroupNode::~CEffGroupNode(void) | 唯一；有主写点 |
| 76 | `0x0056f404` | UI3DModelNode |  | 14 | 0x004b74bb | mov    DWORD PTR [esi],0x56f404 | behavior | UI3DModelNode? | 唯一；有主写点 |
| 77 | `0x0056f450` | ScreenEffectNode |  | 14 | 0x004b7c9e | mov    DWORD PTR [edi],0x56f450 | behavior | ScreenEffectNode? | 唯一；有主写点 |
| 78 | `0x0056f4b0` | RenderTargetNode |  | 14 | 0x004bd838 | mov    DWORD PTR [esi],0x56f4b0 | dtor-ish | ParticleEffect::`scalar deleting destructor'(uint) | 唯一；有主写点 |
| 79 | `0x0056f4f0` | ScreenEffect |  | 0 | 0x004bdf17 | mov    DWORD PTR [eax],0x56f4f0 | none |  | 唯一；有主写点 |
| 80 | `0x0056f508` | ScreenEffectMgr |  | 1 | 0x004be03e | mov    DWORD PTR [esi],0x56f508 | behavior | ScreenEffectMgr? | 唯一；有主写点 |
| 81 | `0x0056f580` | ScreenEffectRingNode | PAL3VisNode | 15 | 0x004bef01 | mov    DWORD PTR [edi],0x56f580 | behavior |  | 唯一；有主写点 |
| 82 | `0x0056f5d8` | CEffAction |  | 3 | 0x004c0576 | mov    DWORD PTR [eax],0x56f5d8 | behavior | RenderTarget2? | 唯一；有主写点 |
| 83 | `0x0056f5e4` | CEffAction |  | 15 | 0x004c04ec | mov    DWORD PTR [eax],0x56f5e4 | dtor-ish | CEffAction::`scalar deleting destructor'(uint) | 唯一；有主写点 |
| 84 | `0x0056f62c` | CEffObj |  | 15 | 0x004c0629 | mov    DWORD PTR [esi],0x56f62c | dtor-ish | CEffObj::~CEffObj(void) | 唯一；有主写点 |
| 85 | `0x0056f668` | CEffBink |  | 3 | 0x004c1676 | mov    DWORD PTR [eax],0x56f668 | behavior | EffMultiPassNode::_adjustor_c(void *) | 唯一；有主写点 |
| 86 | `0x0056f674` | CEffBink |  | 15 | 0x004c159c | mov    DWORD PTR [eax],0x56f674 | dtor-ish | CEffBink::~CEffBink(void) | 一址多类，见 §2 |
| 87 | `0x0056f674` | EffAudioNode |  | 8 | 0x004c159c | mov    DWORD PTR [eax],0x56f674 | dtor-ish | CEffBink::~CEffBink(void) | 一址多类，见 §2 |
| 88 | `0x0056f710` | CEffCallBack |  | 3 | 0x004c28a6 | mov    DWORD PTR [eax],0x56f710 | behavior | EffMultiPassNode::_adjustor_c(void *) | 唯一；有主写点 |
| 89 | `0x0056f71c` | CEffCallBack |  | 15 | 0x004c27fc | mov    DWORD PTR [eax],0x56f71c | dtor-ish | CEffCallBack::~CEffCallBack(void) | 唯一；有主写点 |
| 90 | `0x0056f758` | EffCallBackNode |  | 3 | 0x004c28af | mov    DWORD PTR [esi],0x56f758 | badaddr |  | 唯一；有主写点 |
| 91 | `0x0056f7bc` | CEffCylinder |  | 3 | 0x004c3dfa | mov    DWORD PTR [edi],0x56f7bc | behavior | CEffCylinder::CreateTaskWrapper(void) | 唯一；有主写点 |
| 92 | `0x0056f7c8` | CEffCylinder |  | 15 | 0x004c3cf7 | mov    DWORD PTR [eax],0x56f7c8 | behavior | CEffCylinder? | 唯一；有主写点 |
| 93 | `0x0056f824` | CEffectSystem |  | 8 | 0x004c5d2f | mov    DWORD PTR [ebx],0x56f824 | dtor-ish | CEffectSystem::`scalar deleting destructor'(uint) | 唯一；有主写点 |
| 94 | `0x0056f844` | CEffectSystem | CTaskTpl | 0 | 0x004c624d | mov    DWORD PTR [esi],0x56f844 | none |  | 唯一；有主写点 |
| 95 | `0x0056f86c` | CEffExplosive |  | 3 | 0x004c69a9 | mov    DWORD PTR [edi],0x56f86c | behavior | CEffect? | 唯一；有主写点 |
| 96 | `0x0056f878` | CEffExplosive |  | 15 | 0x004c68e4 | mov    DWORD PTR [eax],0x56f878 | dtor-ish | CEffExplosive::`scalar deleting destructor'(uint) | 唯一；有主写点 |
| 97 | `0x0056f8c0` | CEffgbParticle |  | 3 | 0x004c899a | mov    DWORD PTR [edi],0x56f8c0 | behavior | CEffgbParticle? | 唯一；有主写点 |
| 98 | `0x0056f8cc` | CEffgbParticle |  | 15 | 0x004c88fc | mov    DWORD PTR [eax],0x56f8cc | behavior | CEffgbParticle? | 唯一；有主写点 |
| 99 | `0x0056f914` | CEffGrid |  | 3 | 0x004c9679 | mov    DWORD PTR [edi],0x56f914 | behavior | CEffGrid? | 唯一；有主写点 |
| 100 | `0x0056f920` | CEffGrid |  | 15 | 0x004c95b2 | mov    DWORD PTR [eax],0x56f920 | behavior | CEffGrid? | 唯一；有主写点 |
| 101 | `0x0056f96c` | CEffMeteor |  | 3 | 0x004cb4e9 | mov    DWORD PTR [edi],0x56f96c | behavior | CEffMeteor? | 唯一；有主写点 |
| 102 | `0x0056f978` | CEffMeteor |  | 15 | 0x004cb426 | mov    DWORD PTR [eax],0x56f978 | behavior | CEffMeteor? | 唯一；有主写点 |
| 103 | `0x0056f9d0` | CEffModel |  | 3 | 0x004cfd69 | mov    DWORD PTR [edi],0x56f9d0 | behavior | CEffModel::Method_0C90 | 唯一；有主写点 |
| 104 | `0x0056f9dc` | CEffModel |  | 15 | 0x004cfcb7 | mov    DWORD PTR [eax],0x56f9dc | behavior | CEffModel? | 唯一；有主写点 |
| 105 | `0x0056fa24` | CEffQuad |  | 3 | 0x004d0dd9 | mov    DWORD PTR [edi],0x56fa24 | behavior | CEffModel? | 唯一；有主写点 |
| 106 | `0x0056fa30` | CEffQuad |  | 15 | 0x004d0d1b | mov    DWORD PTR [edx],0x56fa30 | dtor-ish | CEffQuad::`scalar deleting destructor'(uint) | 唯一；有主写点 |
| 107 | `0x0056fa7c` | CEffQuake |  | 3 | 0x004d3316 | mov    DWORD PTR [eax],0x56fa7c | behavior | EffMultiPassNode::_adjustor_c(void *) | 唯一；有主写点 |
| 108 | `0x0056fa88` | CEffQuake |  | 15 | 0x004d32ac | mov    DWORD PTR [eax],0x56fa88 | dtor-ish | CEffQuake::`scalar deleting destructor'(uint) | 唯一；有主写点 |
| 109 | `0x0056fad0` | CEffShock |  | 3 | 0x004d3979 | mov    DWORD PTR [edi],0x56fad0 | behavior | CEffShock? | 唯一；有主写点 |
| 110 | `0x0056fadc` | CEffShock |  | 15 | 0x004d38db | mov    DWORD PTR [edx],0x56fadc | dtor-ish | CEffShock::`scalar deleting destructor'(uint) | 唯一；有主写点 |
| 111 | `0x0056fb28` | CEffSParticle | EffTargetPool | 8 | 0x004d4f36 | mov    DWORD PTR [eax],0x56fb28 | behavior | CEffSParticle? | 唯一；有主写点 |
| 112 | `0x0056fb34` | CEffSParticle | CEffAction | 15 | 0x004d4ecc | mov    DWORD PTR [eax],0x56fb34 | behavior | CEffSParticle? | 唯一；有主写点 |
| 113 | `0x0056fb70` | CEffSParticle | EffObjectPool | 3 | 0x004d4f3f | mov    DWORD PTR [esi],0x56fb70 | behavior | CEffSParticle::UpdateDelta(void) | 唯一；有主写点 |
| 114 | `0x0056fd78` | CCBStageCam |  | 1 | 0x00504025 | mov    DWORD PTR [esi],0x56fd78 | dtor-ish | CCBStageCam::`scalar deleting destructor'(uint) | 唯一；有主写点 |
| 115 | `0x005704a8` | CCBUI | CCBUI | 7 | 0x005160cc | mov    DWORD PTR [esi],0x5704a8 | behavior | UIWnd::ShowClipped(int) | 唯一；有主写点 |
| 116 | `0x005704c8` | CCBUICtrl |  | 7 | 0x0051933c | mov    DWORD PTR [esi],0x5704c8 | behavior | UIWnd::ShowClipped(int) | 唯一；有主写点 |
| 117 | `0x005704e4` | CCBFiveNimbusWindow |  | 8 | 0x00519b1c | mov    DWORD PTR [esi],0x5704e4 | behavior | UIWnd::ShowClipped(int) | 唯一；有主写点 |
| 118 | `0x00570500` | CCBItemWindow |  | 8 | 0x0051a36c | mov    DWORD PTR [esi],0x570500 | behavior | UIWnd::ShowClipped(int) | 唯一；有主写点 |
| 119 | `0x0057051c` | CCBControlWindow |  | 8 | 0x0051ac6c | mov    DWORD PTR [esi],0x57051c | behavior | UIWnd::ShowClipped(int) | 唯一；有主写点 |
| 120 | `0x00570538` | CCBLineupWindow | CCBItemWindow | 7 | 0x0051b13c | mov    DWORD PTR [esi],0x570538 | behavior | CCBControlWindow::CreateWithTextures(int,void *,UIWnd *,char const *,char) | 唯一；有主写点 |
| 121 | `0x00570570` | CCBSkillWindow | UIWnd | 7 | 0x0051bbbc | mov    DWORD PTR [esi],0x570570 | behavior | UIWnd::ShowClipped(int) | 唯一；有主写点 |
| 122 | `0x0057058c` | CCBParabolaWindow | CCBSkillWindow | 7 | 0x0051c23c | mov    DWORD PTR [esi],0x57058c | behavior | CCBParabolaWindow::ShowClipped(int) | 唯一；有主写点 |
| 123 | `0x005705d0` | CCBStage |  | 7 | 0x0051dd43 | mov    DWORD PTR [esi],0x5705d0 | behavior | UIWnd::ShowClipped(int) | 唯一；有主写点 |
| 124 | `0x005705f4` | CUtil |  | 0 | 0x005231a4 | mov    DWORD PTR [esi],0x5705f4 | none |  | 唯一；有主写点 |
| 125 | `0x00570630` | gbBinkVideo | UIWnd | 7 | 0x005240f3 | mov    DWORD PTR [esi],0x570630 | behavior | UIWnd::ShowClipped(int) | 唯一；有主写点 |
| 126 | `0x005706cc` | SkillUI | UIListBox | 7 | 0x0052543b | mov    DWORD PTR [esi],0x5706cc | behavior | UIWnd::ShowClipped(int) | 唯一；有主写点 |
| 127 | `0x005706ec` | UICoverFrm |  | 7 | 0x005279ae | mov    DWORD PTR [esi],0x5706ec | behavior | UIWnd::ShowClipped(int) | 唯一；有主写点 |
| 128 | `0x00570728` | JusticeBookUI | UIWnd | 7 | 0x0052849d | mov    DWORD PTR [esi],0x570728 | behavior | UIWnd::ShowClipped(int) | 唯一；有主写点 |
| 129 | `0x0057076c` | UIRoleSelectDialog | UIWnd | 7 | 0x005296e3 | mov    DWORD PTR [esi],0x57076c | behavior | UIWnd::ShowClipped(int) | 唯一；有主写点 |
| 130 | `0x00570794` | SceneVisNode |  | 8 | 0x0052b781 | mov    DWORD PTR [edi],0x570794 | behavior | SceneVisNode::Remove(int) | 唯一；有主写点 |
| 131 | `0x00570830` | UICoverFrm | UIWnd | 7 | 0x0052bb70 | mov    DWORD PTR [esi],0x570830 | behavior | UIWnd::ShowClipped(int) | 唯一；有主写点 |
| 132 | `0x005708cc` | SceneObjParam |  | 1 | 0x00533d5d | mov    DWORD PTR [esi],0x5708cc | dtor-ish | SceneObjParam::~SceneObjParam(void) | 唯一；有主写点 |
| 133 | `0x00570a24` | CScreenModeNode |  | 10 | 0x0053d3bd | mov    DWORD PTR [esi],0x570a24 | dtor-ish | CScreenModeNode::`scalar deleting destructor'(uint) | 唯一；有主写点 |
| 134 | `0x00570a58` | TextureLib |  | 4 | 0x0053f4c2 | mov    DWORD PTR [eax],0x570a58 | behavior |  | 唯一；有主写点 |
| 135 | `external` | gbLightObj |  | 6 |  |  | behavior | gbLightObj::GetAABBox(gbAABBox *) | 无任何写点 |

## 5. 需修正清单（供后续补登/撤挂）

| # | 现 claim | 证据 | 建议动作 | 是否已被现有门禁覆盖 |
|---|---|---|---|---|
| 1 | `0x570a04` 曾被 CPK 认领 | CPK `vtables` 已为空；二进制写点只在 0x53c28c/0x53c2ee（本地类 ctor/dtor） | 保持撤回；本表 0 条 claim | #303/#307 已覆盖，无需重复 |
| 2 | `0x56a9bc` Role & ScriptObj | 两边 ctor 均 `mov [esi],0x56a9bc`（0x411b30/0x411cc3）；Role 另有 +0x38/+0x40 两张子表 | 归 ScriptObj 为 owner，Role 改“继承该表”；若确认 Role 以 ScriptObj 为基，先补 Role.bases | check 当前不报；属 C7 类语义问题 |
| 3 | `0x56acb8` UIFrameWnd & UIScene | 写点仅 0x43bb70(UIFrameWnd ctor) 与 0x43bbb0；UIScene bases=UIWnd | 撤 UIScene 对该表 claim；或补 UIFrameWnd 基后按继承登记 | check 不报；会进 [D]/C7 邻域 |
| 4 | `0x56f674` CEffBink & EffAudioNode | 写点 0x4c1660(CEffBink ctor)/0x4c1570；EffAudioNode 无自有写点 | 撤 EffAudioNode claim（旧重复类），保留 CEffBink | check 不报；N15/归属卡输入 |
| 5 | `gbLightObj` 的 `external` | 不是 16 进制地址（字符串），来源注明“外部 vtable 槽名表，不认领” | census/消费者应跳过；不要把 external 计入地址唯一性 | [D] FAIL 当前 2 类，根因是生成头缺失，不是此条 |
| 6 | 槽 0 空/非法：`0x56f844` CEffectSystem、`0x5705f4` CUtil、`0x56f758` EffCallBackNode、`0x56abb8` PalScriptMgr、`0x56f4f0` ScreenEffect、`0x56afb0` UICaption | 槽 0 形态 none/badaddr（UICaption slots=0） | 待证：可能是表未补槽/起点偏移；先补槽再判归属，不应据此改 claim | C7/N15 邻域 |
| 7 | `0x56f3b8` gbChain1DNode | 槽 0=0x4b7090（behavior，非 dtor）；写点 0x4b70b0；[D] FAIL 报“未找到生成头” | 表归属本身有写点；失败在头 shim（缺 `pal3/src/Misc/gbChain1DNode.h`），不是表起点 | [D] FAIL 已覆盖，修头不在本卡 |
| 8 | `0x56ab28`/`0x56ab34` gbLightObj | 槽 0=external/behavior；写点在 `[esi+8]`、`[esi]`；[D] FAIL 报手写头 bad | 同 gbChain1DNode：先修生成头/声明，不在表数据上动 | [D] FAIL 已覆盖 |

## 6. 与 [D] FAIL 三类的关系（实测 `pipeline/cli.py check`，RC=0）

```
[D] FAIL（根因前置）：注解有 vtables 但生成头 +0x0 不是 vptr 的类 **2 个**
    gbChain1DNode            size=8        (未找到生成头; 手写头 bad: include/pal3/gen/gbChain1DNode.h)
    gbLightObj               size=216      (未找到生成头; 手写头 bad: include/pal3/gen/gbLightObj.h)
```
结论：这两类的 [D] 根因是**生成头缺失/手写头 bad**，不是 vtable 表地址或 slot 数据；表普查不应把它们重复列为“表错”。CPK 已不在 [D]（0x570a04 无 claim）。

## 7. 复跑命令

```bash
python3 /tmp/vt_census_322.py
python3 pipeline/cli.py check | sed -n '/\[D\] FAIL/,+4p'
```

## 8. 边界

- 只读：未改 `data/annotations/`、`pal3/src/`、`pipeline/`，未跑 apply/export/codegen/probe/match。
- 写入文件只有本 doc（writeScope）。
- 交叉验证以“写完原文字面量”为准；函数归属取 `function_identity.json` 的最近登记起点或 `decomp/*.json` 的精确地址名，个别写点落在 identity 未登记区间时按“VA+原文”报告、不强行归函数。
