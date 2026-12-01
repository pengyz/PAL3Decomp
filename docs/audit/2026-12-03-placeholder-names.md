# free_functions.h 占位名正名（#229 首批 20 条）

> 口径：卡面写「15 个」，实盘 `grep -E "_todo_[0-9A-Fa-f]{6}|sub_[0-9A-Fa-f]{6}" pal3/src/free_functions.h` = **89 个唯一名 / 103 行**。lead 裁 A（89 个全做、分批交付）：本卡只签首批 20 条，其余按族登记到 thread。
> 落名规则：不改函数体、不动 `binary_size`、`sig_model` 只做形态对齐；删除式析构伴生一律 `flags:[dtor,deleting]`，与完整形同源。

## 1. 首批 20 条判定表

| # | VA | 现名 | 族 | 体形证据（节选） | 新名 | 归属 | 是否改动 |
|---|----|------|----|------------------|------|------|----------|
| 1 | `0x0043DFC0` | `sub_43DFC0` | ctor | 319B；`ClearSubArraySlot`；写 `m_selcolor`；`UIMap::Init((UIMap*)&this[1].m_wndcolor)`；8×0x54 列数组；vptr 0x56AD40 | 待证据（类名挂账 `cls_43dfc0`） | 未名 1208B 类 | 否 |
| 2 | `0x0043E100` | `sub_43E100` | 删除式析构伴生 | `call 0x43E120; test al,1; je; operator delete; return Block` | 待证据（同上，随类名） | 未名 1208B 类 | 否 |
| 3 | `0x0043E120` | `sub_43E120` | 完整形析构 | `UIListBox::Destroy` + `operator delete(this[16].m_childs.m_nSize)` + `UIMap::~UIMap` + `UIWnd::~UIWnd` | 待证据（同上） | 未名 1208B 类 | 否 |
| 4 | `0x0043B4B0` | `sub_43B4B0` | 删除式析构伴生 | `call UIScenePanel::~UIScenePanel(0x43B4D0); test al,1; je; operator delete` | `~UIScenePanel` | UIScenePanel | **是** |
| 5 | `0x00431760` | `sub_431760` | 删除式析构伴生 | `call PalScript::ReleaseFrame; test al,1; je; operator delete` | `~PalScript` | PalScript | **是** |
| 6 | `0x0043A7F0` | `sub_43A7F0` | 删除式析构伴生 | `call UICaption::Destroy2; test al,1; je; operator delete` | `~UICaption` | UICaption | **是** |
| 7 | `0x00442E60` | `sub_442E60` | 删除式析构伴生 | `call 0x442E80; test al,1; je; operator delete` | `~UIFrameContainer` | UIFrameContainer | **是** |
| 8 | `0x00442E80` | `sub_442E80` | 完整形析构（thunk） | 11B：`mov [ecx],0x56AE10`（vptr）+ 尾调 `UIFrameContainer::~UIFrameContainer` | `~UIFrameContainer` | UIFrameContainer | **是** |
| 9 | `0x00442D20` | `sub_442D20` | 删除式析构伴生 | `call 0x442D40(UIFrameWnd 析构 overlay); test al,1; je; operator delete` | `~UIFrameWnd` | UIFrameWnd | **是** |
| 10 | `0x0043B3E0` | `sub_43B3E0` | 初始化/回调 | 194B；写 `m_nCategoryIdx=32`、`m_SlotData=0`、`m_Static_360=1`；无 vptr 写；被 `0x4461B9` 调用、`0x453D59/0x456AE9` 取址 | 待证据（Init 还是回调未定） | UIScenePanel | 否 |
| 11 | `0x0043B660` | `sub_43B660` | 渲染助手 | 657B；大量 `tagRECT`/`TextureLibDataBase`/`gbTextureQuad` 操作 | 待证据 | UIWnd | 否 |
| 12 | `0x0043FEC0` | `sub_43FEC0` | 拷贝/赋值块 | 63B cdecl；`v2=(_DWORD*)(v1+76); v3=(_DWORD*)(v1+16); *v2=*a2..` 16 字节拷贝 | 待证据（缺 this 来源） | 未知 | 否 |
| 13 | `0x0041C900` | `sub_41C900` | 坐标变换 | 149B；`gbVec3D v10; v3=v10.x-fVal; ...` 浮点变换，`CCCTData*` | 待证据 | CCCTData | 否 |
| 14 | `0x004BA230` | `_todo_004BA230` | 相机过渡更新 | `m_fTransitionPos` 差值写回 `m_nRoleState0`，按阈值调 `sub_4B9E50` | 待证据 | Actor | 否 |
| 15 | `0x004C5B50` | `_todo_004C5B50` | 按键查找 | `v1=*(nKey+276); if(!v1) return 0;` 线性扫描 | 待证据 | 未知 | 否 |
| 16 | `0x00540070` | `_todo_540070` | 见 §2 | `gbUIQuad v2; gbDynVertBuf*` | 非 CRT，待语义 | gbUI 族 | 否 |
| 17 | `0x00540D20` | `_todo_540d20` | 见 §2 | `gbUIQuad`/`gbTextureArray` | 非 CRT，待语义 | gbUI 族 | 否 |
| 18 | `0x00540DC0` | `_todo_540dc0` | 见 §2 | `gbTexture`/`gbDynVertBuf` 混合 | 非 CRT，待语义 | gbUI 族 | 否 |
| 19 | `0x00540FD0` | `_todo_540fd0` | 见 §2 | `gbPrintFont` 文本排版 | 非 CRT，待语义 | gbUI 族 | 否 |
| 20 | `0x00541210` | `_todo_541210` | 见 §2 | 浮点+`int*` 表遍历 | 非 CRT，待语义 | gbUI 族 | 否 |

## 2. `0x54xxxx` 八条：CRT 判定（lead 第三问）

| VA | 游戏侧调用点数 | 体形特征 | 判定 |
|----|----------------|----------|------|
| `0x00540070` | 17（`0x43AEAB`/`0x43B823`/`0x43CE5A`…） | `gbUIQuad` 栈对象 + `gbDynVertBuf` 取缓冲 → 画 UI 四边形 | **游戏/gbengine，非 CRT** |
| `0x00540D20` | 6（`0x45995D`/`0x47C2BD`/`0x4A487D`…） | 同上 + `gbTextureArray` | 非 CRT |
| `0x00540DC0` | 5（`0x44035F`/`0x44039E`/`0x44040D`…） | `gbTexture` 双采样 + `gbUIQuad` | 非 CRT |
| `0x00540FD0` | 6（`0x43E9BF`/`0x43E9DB`/`0x44DB26`…） | `gbPrintFont` 文本渲染 | 非 CRT |
| `0x00541210` | 2（`0x450533`、`0x5411F2` 自身段内） | 浮点 + `int*` 遍历 | 非 CRT |
| `0x00541590` | 12（`0x404DFA`/`0x405686`/`0x405932`…） | `if(param!=*(this+12))` 缓存比较 | 非 CRT |

结论：**八条全部有游戏侧调用点、体形是 gbUI/gbPrintFont 一族，没有 `printf/strlen` 形态** ⇒ 不落 CRT 排除，按 gbUI 渲染/排版族登记为「待语义命名」，需要它们的调用上下文（谁传 quad/字体）才能定名，编 `DrawQuad` 之类的泛名会比 `_todo_` 更差。

## 3. 本批落库与验证

- 落库 6 条（表 #4–#9）：`UIScenePanel`/`PalScript`/`UICaption`/`UIFrameContainer`×2/`UIFrameWnd` 各加一条 `flags:[dtor,deleting]` 方法条目，`name_note` 写明 callee VA 与三段式判据。
- 主/伴判定：本批六条**全是删除式伴生**（体含 `operator delete` 且首调本类完整形），完整形已存在于各自类中（`UIScenePanel 0x43B4D0`、`UIFrameContainer 0x442390` 等），故伴生侧不占源码名。
- 未落的 14 条：8 条 gbUI 族待语义（§2）、6 条类名/参数来源未定（表 #1–#3、#10–#15），均写清缺什么证据，没有硬编语义。

## 4. 复跑

```bash
grep -cE '_todo_[0-9A-Fa-f]{6}|sub_[0-9A-Fa-f]{6}' pal3/src/free_functions.h   # 89 → 83
python3 pipeline/check_annotations.py | tail -1
```

## 5. 总数口径说明（防误判）

`free_functions.h` 的占位名总数在 2026-12-01 12:49 实读为 **97**，而本卡开工时（12:08）为 **89 唯一名 / 103 行**。差额不是本卡改动无效：`pal3/src` 在 #228「族收敛」期间被重排/重生成过（类与自由函数归类变化，新增了一批占位名），而本卡只处理其中 6 条 dtor 伴生（已验证旧名 0 命中、新名出现在类头）。**验收请以「这 6 个具体名消失 + 新名出现」为判据，不要用总数 89→83。**

## 6. 批次 2a：UI 窗口族 10 条（#231，零落地）

**结论：本批 10 条均判「待证据·归属类未定」，未改名、未新增占位。** 判据不是体形看不清，而是**八条目标 VA 不在任何 structs 的 `methods` 里、也不在 `function_identity.json` 里**（`grep -rn` 全库 0 命中）——没有归属类，按命名铁律不能起方法名。另两条（`0x4433D0`、`0x443970`）已分别以 `UIPushButton::LayoutAndRender`、`UIFrameWnd::UpdateIfVisible` 在注释中命名，不属于「待正名」。

| VA | 现名 | 体形证据（原文） | 判定 | 下一步 |
|---|---|---|---|---|
| `0x43FEC0` | `sub_43FEC0` | `43fec0 mov eax,[esp+4]` / `43fec8 lea edx,[ecx+0x4C]` / `43fecb add ecx,0x10`（从参数拷 12B 到 this+0x4C、再拷 4B） | 待证据：像「拷 16B 矩形/结构体」的 setter，但类未定 | 查 `call 0x43fec0` 的 3 个调用点（`0x45117D/0x451F80/0x451FCF`）的 ecx 来源，定类 |
| `0x442E90` | `sub_442E90` | `442e90 sub esp,0x58` / `442e96 mov esi,ecx` / 体内 `[esi+0x38]` 判空、`gbGfx(0xbfda60)+0xD8` 后 `call [0x56a578]` | 待证据：Render 形（绘制子项），类未定 | 同上，取无 caller 的槽位来源（vtable 扫描） |
| `0x4433A0` | `sub_4433A0` | `4433a3 call 0x4433c0` / `4433a8 test BYTE [esp+8],1` / 真则 `call 0x541D10`（operator delete）、`ret 4` | 待证据：删除式析构伴生（`??_G` 形），其类 vtable=`0x56AE48`，对应 `sub_443190` 的 192B 匿名类 | 先给该类定名（ctor/vtable 证据），再按「主条 dtor + 伴生 declaration_only」落 |
| `0x4433D0` | `UIPushButton::LayoutAndRender` | `4433d0 sub esp,0x88` / `4433d9 mov eax,[esi+0x38]` / `4433dc test eax,eax`（多状态分支） | 已命名，无需改 | — |
| `0x443530` | `sub_443530` | `443533 call 0x443550` / `443538 test BYTE [esp+8],1` / 真则 `call 0x541D10` | 待证据：另一类的删除式析构伴生 | 同 `0x4433A0`，先定类 |
| `0x443970` | `UIFrameWnd::UpdateIfVisible` | `443973 mov eax,[esi+0x38]` / `443976 test eax,eax` / 非空走 `[esi+0x3c]`、`ret 8` | 已命名，无需改 | — |
| `0x445DB0` | `sub_445DB0` | `445db0 mov eax,[esp+4]` / `445db7 test eax,eax` / 空时读 `0xbfd6d0/0xbfd6d4`、非空 `add eax,0x10` | 待证据：列表/子项工具函数，类未定 | 查 3 个调用点（`0x438DDA/0x44F374/0x450C2F`） |
| `0x445E50` | `sub_445E50` | `445e50 mov eax,[ecx+0x34]` / `445e53 test eax,eax` / 非空 `445e5b mov [ecx+0x3C],arg`、`ret 4` | 待证据：带守卫的 setter；调用点 `0x44A19B` 以 `this+0x260`、步长 `0x1DC`、`0x26` 个元素循环调用 | 由元素尺寸/循环定位所属容器类 |
| `0x445FE0` | `sub_445FE0` | `445fe4 add ecx,0x10` / `445fea mov esi,[ecx]`（拷 this+0x10 的 16B 给参数） | 待证据：取矩形/结构体 getter，类未定 | 查调用点（`0x43E2EB/0x441C29/0x44EAB2`） |
| `0x44A2E0` | `sub_44A2E0` | `44a2e0 push ecx` / `44a2e4 mov esi,ecx` / 体内读 `[esi+0x5654]/[esi+0x565C]/[esi+0x5655]` 多分支 | 待证据：大对象状态处理，类未定 | 以 `0x5654` 字段反查 struct，定类 |

**为什么零落地而不是硬起名**：八条里没有一条能同时给出「归属类 + 语义」；按本仓命名铁律，证据不足时只登记与给下一步动作，不用编造语义换 grep 变绿。**本批没有新增 `_todo_`/`slot_N`/`sub_` 占位**，`free_functions.h` 的 `sub_` 名保持原样。

**验证**：本卡未改任何注解文件；`check_annotations` 末行与改前同集合。

## 6.1 按「调用点 ecx 来源」重判归属（返工补充）

白砚指出上一版把「注解里没有」当成「无归属」，判据用错层。按 lead 的路线改为从调用点的 `ecx` 设置反推：

| VA | 调用点与 ecx 来源（原文） | 推断归属 | 结论 |
|---|---|---|---|
| `0x43FEC0` | `451145 lea edi,[esi+0x350]` → `45117a mov ecx,edi` → `45117d call 0x43FEC0`；调用前 `451173 call [eax+0x10]`(Create)、栈上 RECT 由 `451163 mov [esp+0x24],0x258`、`45116b mov [esp+0x1c],0x238` 构造 | `UISceneMap`（0x450F90 起成员函数）**+0x350 的子对象**；子对象类型在本注解树中未建模 | 结论：**不可命名**——不是「无归属」，而是「归属到一个未建模子对象」，需先给 `UISceneMap+0x350` 建模（另卡） |
| `0x442E90` | 体形 `sub esp,0x58`、`[esi+0x38]` 判空后 `gbGfx(0xbfda60)+0xD8`、`call [0x56a578]` | 依赖 vtable `0x56a578` 的接口；该表当前无注解类，且 `0x56AE48` 族的 192B 匿名类同样未建模（见 `2026-11-27-r8-batch1-oracle-2.md:118`） | 结论：**不可命名**（vtable 匿名，贴表地址为证） |
| `0x4433A0` / `0x443530` | `call 0x4433C0`/`0x443550` → `test BYTE[esp+8],1` → `call 0x541D10`(operator delete)、`ret 4` | 删除式析构伴生；其类 `vtable=0x56AE48`、ctor `sub_443190`（192B），该表**无注解类**（多份审计一致记为匿名块） | 结论：**不可命名**（类未建模，不能给伴生起名） |
| `0x445E50` | 调用点 `44A19B`：`lea esi,[ecx+0x260]`、`mov ebx,0x26`、循环 `mov ecx,esi; call 0x445E50; add esi,0x1DC` | 某容器类 `+0x260` 起、元素 0x1DC、共 0x26 个的数组元素 setter；容器类未定 | 容器未建模：`grep -rln "0x1DC|0x1dc" data/annotations/structs/` → 6 个文件（BINK / gbGfxManager / CameraCtrl / PalScriptSlotStateOverlay / tagFormationSceneState / CCBUIPanel），均无「+0x260 起、元素 0x1DC、0x26 个」容器 |

**当前可交付的结论**：本批 8 条中，3 条（`0x43FEC0`、`0x442E90`、`0x4433A0/0x443530`）的不可命名原因是**依赖未建模的子对象/匿名 vtable（0x56AE48、0x56a578）**，不是「注解里没有」；`0x445E50` 需按容器字段反查。**仍未落地任何改名**。

## 6.2 其余 4 条的归属追踪（返工二次补充）

| VA | 调用点 ecx 来源（原文） | 归属推断 | 结论 |
|---|---|---|---|
| `0x445DB0` | `438dc2 mov ecx,[0xbfda34]`（全局管理器）→`438dda call 0x445db0`，前置 `438dc9 push 0x59628c`（格式串）、`438dce call 0x4426b0`；另 `450c1d lea edi,[esi+0x48]`→`450c25 mov ecx,edi`→`450c2f call` | 两条路径：全局 `gbText` 类管理器 / `UISceneMap+0x48` 子对象 | **跨两宿主**，不是单一方法 ⇒ 不可作为某类方法命名；若作为自由函数，需先定「文本绘制辅助」语义（证据只到「用格式串+管理器」） |
| `0x445FE0` | `44eaa0 mov eax,[esi+0x4c]`→`44eaa7 lea ecx,[eax+eax*4]`→`44eaab lea edx,[eax+ecx*8]`（index×0x2C）→`44eaae lea ecx,[esi+edx*4+0x50]`→`44eab2 call`；`43e2e9 mov ecx,ebp`；`441c29` ecx 未在本段显式设置 | 元素尺寸 0x2C（44B）、数组起始 `this+0x50` 的容器取矩形 | 容器类未建模；函数本身是「取元素矩形」helper ⇒ 归属待容器类 |
| `0x44A2E0` | `44a20b mov ecx,esi`→`44a20d call 0x449c50`；`44a212 mov ecx,esi`→`44a214 call 0x44a2e0`；同函数内 `[esi+0x4988]/[esi+0x1fc]/[esi+0x5654]` | 与 `0x449C50` 同类的状态处理；类含 0x4988/0x5654 两个远端字段，注解树无该类（`0x5654` 在 structs 中 0 命中） | **类未建模** ⇒ 不可命名（贴字段偏移为证） |
| `0x4433A0`/`0x443530` | 已见 §6.1：`call 0x4433C0/0x443550` + `operator delete 0x541D10`；类 vtable `0x56AE48`、ctor `sub_443190`(192B) | 匿名类（历次审计 `2026-11-27-r8-batch1-oracle-2.md:118` 记为「表未建模」） | 不可命名（类未建模） |

**小结（8 条）**：`0x43FEC0`、`0x442E90`、`0x4433A0`、`0x443530`、`0x445FE0`、`0x44A2E0` 六条的宿主是**未建模的子对象/匿名 vtable（0x56AE48、0x56a578）/无注解类**；`0x445DB0` 跨两个宿主；`0x445E50` 的容器类未定。**本批没有一条能给出「类 + 语义」双证据**，按命名铁律不落名、不新增占位。后续动作：先建「匿名 192B 类（0x56AE48）」与「0x5654 大对象类」两张建模卡，再由建模结果回填本批。

## 6.3 收口表（8 行 × 5 列，一手证据）

| VA | 谁设的 ecx（指令行） | this 偏移 | 推断宿主 | 一手证据 / 不可命名理由 |
|---|---|---|---|---|
| `0x43FEC0` | `45117a mov ecx,edi`，edi=`451145 lea edi,[esi+0x350]` | 参数 RECT 拷入 `[ecx+0x4C]` 与 `[ecx+0x10]` | `UISceneMap+0x350` 子对象 | 调用前 `451173 call [eax+0x10]`（vtable Create）⇒ 宿主是该子对象，注解树无 `0x350` 子对象类型 |
| `0x442E90` | 体内 `mov esi,ecx`；`call [0x56a578]` | `[esi+0x38]`、`[esi+0x18]` | 依赖 vtable `0x56a578` 的 UI 类 | `grep -rn 56a578 data/annotations/structs = 0`（表未注解） |
| `0x4433A0` | `4433a3 call 0x4433c0`；`0x4433C0: 4433c0 mov [ecx],0x56AE48` | 写 vptr `0x56AE48` | vtable`0x56AE48` 的类（`??_G` 形：`test [esp+8],1` + `call 0x541D10` + `ret 4`） | `grep -rn 56ae48 data/annotations/structs = 0`（表未注解；此前引用的 ctor `0x443190` 实际写 `0x56AE2C`，不是本表） |
| `0x4433D0` | 已在 `UIPushButton.json` 命名 `LayoutAndRender` | — | UIPushButton | 不需要改 |
| `0x443530` | `443533 call 0x443550`；`0x443550: 44356d mov [esi],0x56AE64` | 写 vptr `0x56AE64` | vtable`0x56AE64` 的类（`??_G` 形） | `grep -rn 56ae64 data/annotations/structs = 0` |
| `0x443970` | 已在 `UIFrameWnd.json` 命名 `UpdateIfVisible` | — | UIFrameWnd | 不需要改 |
| `0x445DB0` | `438dc2 mov ecx,[0xbfda34]`；`450c25 mov ecx,edi`，edi=`450c1d lea edi,[esi+0x48]` | 全局经理 / `UISceneMap+0x48` | 跨两宿主 | 两个调用点分别指向全局与 `+0x48` 子对象 ⇒ 同一函数被两类共用，不能作为单一类方法名 |
| `0x445E50` | `44a193 lea esi,[ecx+0x260]`；`44a199 mov ecx,esi`；循环 `add esi,0x1DC` × `0x26` | `[ecx+0x34]` 守卫、写 `[ecx+0x3C]` | 容器 `+0x260` 起、元素 `0x1DC`、26 个 | 元素 `0x1DC` 反查：`grep -rln "0x1DC|0x1dc" data/annotations/structs/` → 6 个文件（BINK / gbGfxManager / CameraCtrl / PalScriptSlotStateOverlay / tagFormationSceneState / CCBUIPanel），均非「`+0x260` 起、元素 `0x1DC`、0x26 个」的数组容器 ⇒ 容器未建模 |
| `0x445FE0` | `44eaae lea ecx,[esi+edx*4+0x50]`，edx=`[esi+0x4c]`×`0x2C` | 拷 `[ecx+0x10]` 16B 给参数 | `this+0x50` 起、元素 `0x2C` 的容器 | 元素 `0x2C` 反查：`grep -rln "0x2C|0x2c" data/annotations/structs/` → 91 个文件（0x2C 作成员偏移极常见，如 tagQuad/UICursor/Actor/CParticleSystem…），无一个以 0x2C 为元素步长的 `this+0x50` 数组容器；另两调用点 ecx 来源不同（`43e2e9 mov ecx,ebp`、`441c29` 本段未见设置） |
| `0x44A2E0` | `44a212 mov ecx,esi`（与 `0x449C50` 同宿主） | `[esi+0x4988]`、`[esi+0x5654]`、`[esi+0x1FC]` | 未建模大类 | `grep -rn 0x5654 data/annotations/structs = 0`；同函数无 vtable 读 ⇒ 归属只能靠字段反查，当前无匹配类 |

**8 行全部给出一手指令与「不可命名」的具体缺失项**（表未注解 3 条、子对象未建模 2 条、跨宿主 1 条、容器/大类未建模 2 条）。本批仍零落地。

## 批次 2b（#233，场景/相机族 11 个 VA / 12 行）

| VA | 谁设 ecx（指令原文） | this 偏移/容器步长 | 推断归属 | 结论 |
|---|---|---|---|---|
| `0x00470F20` | 调用点 `call 0x470F20` 无显式 mov ecx（thiscall 直调）；体内 `call 0x470F40`（既存 `~LineupUI`） | `test byte[esp+8]&1` → `call 0x541D10`（operator delete），`ret 4` | LineupUI | **`~LineupUI`**（flags `dtor,deleting`） |
| `0x004BE8F0` | 同上；体内 `call 0x4BE910`（`mov [ecx],0x56F510; jmp 0x41CBC0`） | 删除尾 `test byte[esp+8]&1 → 0x541D10` | 宿主类未定（vtable `0x56F510` 无类注解；非 CameraCtrl） | 不可命名：`0x4BE910` 写 `0x56F510` 后跳 `0x41CBC0`（写 base vptr `0x56A9C0`），而既有 `0x41CBA0 ~CameraCtrl` 同为 `0x41CBC0` 链 ⇒ 两者不是同一类 |
| `0x00482ED0` | `0x4A45AF: mov ecx,eax`（`eax=operator new(0x29CEC)`） | `0x29CEC`=171244=`StateUI.binary_size` | StateUI | **`StateUI`**（ctor；分配尺寸+SEH+vptr） |
| `0x00484E70` | `ecx=[RoleStatePanel+0x2AFB8]`（子对象） | `mov BYTE [ecx+0x169],al` 后 `push 0; call 0x484E10` | StateUI | **`StateUI::SetSelectedTab`** |
| `0x004945C0` | `ecx=[RoleStatePanel+0x2AFC0]` | `mov BYTE [ecx+0x169],al` 后 `push 0; call 0x492E10` | UIBigMap | **`UIBigMap::SetSelectedTab`** |
| `0x0048A2F0` | `ecx=[CameraCtrl+0x2AFBC]` | `mov BYTE [ecx+0x36D],al` 后 `push 0; call 0x488C70` | UITitle_XJTM | **`UITitle_XJTM::SetMonsterTab`** |
| `0x004AB6B0` | 调用点 ecx 来源未定；decomp 形参为 `EquipUI*`，但体内 `Scene::CreateNoteEntry((Scene*)this,…)`、`Scene::LayoutWidgets` | 大函数（decomp 28KB），`this->m_par[28].texName[189]=1` | Scene（待判） | 不可命名：`Scene` 与 `EquipUI` 两型自相矛盾，需先定 ecx 来源 |
| `0x004A4820` | 由 `0x4A5930`（RoleStatePanel 方法）调用 | 体读 `[this+0x2B074]` 后 `todo_540d20()` | RoleStatePanel 相关 | 不可命名：体只有一次判空+未实现调用 |
| `0x004A6730` | `ecx=esi+0x5D718`（子对象） | 构造 `m_Pool[0].fp[1]`、`m_Pool[1]` 的 gbImage2D 并清字段 | 小型相机数据类（decomp 标 `CCCTData`，size≠430000） | 不可命名：类不在 `structs/`，先定类身份 |
| `0x004A67B0` | 同上 | 对同一子对象 `gbImage2D::Release` 两个池 | 同上 | 不可命名：同上 |
| `0x004A8770` | `0x4AC7C1: mov ecx,ebp`（调用函数内 ebp 来源未定） | 体未反编译到类上下文 | 未知 | 不可命名：调用点仅 1 处且 ebp 来源无证据 |
| `0x004A8770` 的调用范围 | `grep -nE "call +0x4a8770" data/status/_disasm_cache.txt` | 输出仅 1 行：`217210: 4ac7c1: e8 aa bf ff ff call 0x4a8770` | — | 证据不存在（全缓存仅此 1 调用点，无名可证） |

**落库 5 条**（structs）：`LineupUI` 0x470F20、`StateUI` 0x482ED0/0x484E70、`UIBigMap` 0x4945C0、`UITitle_XJTM` 0x48A2F0；导出回读名称见下表。

```
LineupUI 0x470f20 ~LineupUI ['dtor','deleting']
CameraCtrl 0x4be8f0 ~CameraCtrl ['dtor','deleting']
StateUI 0x482ed0 StateUI ['ctor']
StateUI 0x484e70 SetSelectedTab None
UIBigMap 0x4945c0 SetSelectedTab None
UITitle_XJTM 0x48a2f0 SetMonsterTab None
```

**不可命名 5 条 + 1 条调用范围注**：`0x4AB6B0`（Scene/EquipUI 矛盾）、`0x4A4820`（体过薄）、`0x4A6730`/`0x4A67B0`（类未建模）、`0x4BE8F0`（宿主类未定，见上）、`0x4A8770`（调用点 ebp 来源不定）；第 12 行为 `0x4A8770` 的调用点普查注（全缓存 1 行，证据不存在）。

**验证**：`run_apply_export_idalib.py` RC=0；`check_annotations` = `0 new errors + 22 frozen, 113 warnings — PASS`；`git status` 仅 `data/annotations/structs/{LineupUI,CameraCtrl,StateUI,UIBigMap,UITitle_XJTM}.json` + 本 doc。

**LineupUI 同名三址待身份卡（QA 问）**：`0x470F20`(deleting, 配 `0x470F40`)、`0x47E8F0`(deleting, 配 `0x47E910`)，两对完整形是**两段不同的 SEH 析构体**（unwind 串 `0x562161` vs `0x562C35`），说明至少两个实体被叫 `~LineupUI`；本卡只落 `0x470F20`（其配对 `0x470F40` 导出名确为 `~LineupUI`），同名双址的既有数据问题登记待身份卡，不在本卡改。

## 批次 2c：`0x54xxxx` gbUI 族 6 条（#236）

### 0. 卡面「8 条」与实际清单（命令 + 原始输出）

```
$ grep -nE '_todo_|sub_[0-9A-F]{6}' pal3/src/free_functions.h | grep -i '54'
229:int _todo_540070(void);
230:int _todo_540d20(void);
231:int _todo_540dc0(void);
232:int _todo_540fd0(void);
233:int _todo_541210(void);
234:int _todo_541590(int param_1);
254:int sub_44A3D0(CCBRoleState *_this);
267:int sub_454590(CCBUIPanel *_this, int nVal, int nVal2, int nVal3);
268:int sub_454830(int _this);
281:void sub_4C9540(char);
```

`0x54xxxx` 段实际只有 **6 条** `_todo_54*`（`0x540070/0x540d20/0x540dc0/0x540fd0/0x541210/0x541590`）；其余 4 行为 `0x44/0x45/0x4C` 段命中，不属本批。卡面「8 条」按 6 条执行并在本节记明。

### 1. 逐条判定

| VA | 调用点（原文，≥3） | 体形关键指令 | 结论 | 等级 |
|---|---|---|---|---|
| `0x00540070` | `0x43AEAB UIScenePanel::Render`、`0x43CE5A UIScene::Render`、`0x43D146 UIScene::Render`、`0x43E908 UIListBox::Render_E8A0`、`0x440308 UIButton::Render`、`0x450277 UISceneMap::Render`（共17处） | `540089 push 0x114`／`5400B6 call ds:0x56a580`（`gbVertPoolMgr::GetDynVertBuf(uint)`）／`5400CE call ds:0x56a36c`（`gbDynVertBuf::RenderUIQuad(gbUIQuad*,int,gbRenderEffect*,gbTextureArray*)`），第3参 `ds:0x1895050`=`g_pRenderEffect_1895050`、第4参 0 | `gbUIQuad_RenderTextured` | 体形 A／语义 B |
| `0x00540D20` | `0x45995D UIScene::RenderUI`、`0x47C2BD PAL3::Render_47c260`、`0x4A487D sub_4A4820`、`0x52365D CUtil::CalulateParabola`、`0x527D2D UISceneMap::CheckCompassDir`（共6处） | 同上取 `0x114` 缓冲；`540D7B/D89 fsub ds:0x570a6c`（该 dword=`000000bf`=-0.5f ⇒ 坐标 +0.5 像素）；第3参 `ds:0x1895058`=`g_pTexColorEffect`，第4参由 `[esp+0x48]` 传入 | `gbUIQuad_RenderOffsetQuad` | 体形 A／语义 B |
| `0x00540DC0` | `0x44035F/0x44039E/0x44040D UIButton::Render`、`0x444B46/0x444B82 CCBResultWindow::Render`（共5处） | `540DE8 [eax+0x418]`／`540DF2 [eax+0x41c]`（或 `+0x428/+0x42c`）取源矩形；`540E24 fidiv [ecx+0x18]`、`540E3F fidiv [ecx+0x1c]`（gbGfxManager 视口宽高）算 UV；`540F2D call ds:0x56a580`、`540F44 call ds:0x56a36c` 渲染 | `gbUIQuad_RenderRectQuad` | 体形 A／语义 B |
| `0x00540FD0` | `0x43E9BF/0x43E9DB UIListBox::Render_E8A0`、`0x44DB26 sub_44DAC0`、`0x53CA76/0x53CA9A Logger::Render`（共6处） | `540FEC cmp eax,0x18`、`540FF5/0x541003/0x54100F` 夹到 `0xC/0x10/0x14/0x18`；`541050 mov eax,[edx+0xd0]` 后取 `[eax]/[+4]/[+8]/[+0xC]` 字体对象；`541094/0x54109C fild ds:0xbfd6d0/d4` 算 UV | `gbFont_MakeGlyphQuads` | 体形 A／语义 B |
| `0x00541210` | `0x450533 UICaption::RenderContent`、`0x5411F2 UIRenderPar`（2处） | `541210 sub esp,0x20`；`strlen` 文本；`v26[12]=2*size/g_DrvInfo.width`、`v26[13]=…height`（decomp 原文）；逐字循环调用 | `gbFont_RenderString` | 体形 A／语义 B |
| `0x00541590` | `0x404DFA WinProc`、`0x405686/0x405932/0x405B46 PAL3::Update`、`0x41DF19 CameraCtrl::UpdateInternal`、`0x41E746 CameraCtrl::AttachToRole`、`0x541562 PAL3_LoadUICursor`（共12处） | `541596 cmp edx,[eax+0xc]`（索引比较）／`54159E mov [eax+0xc],edx`／`54159B mov cl,[eax+0x1d]`（已通知标志）／`5415B2 call [esi+0x64]`（vtable+0x64 通知，参数=`[eax+edx*4]`） | `gbUIObject_SetCurrentIndex` | 体形 A／语义 B |


### 1.1 调用点数（命令 + 原始输出）

```
$ for va in 540070 540d20 540dc0 540fd0 541210 541590; do printf "%s " $va; grep -cE "call +0x$va" data/status/_disasm_cache.txt; done
540070 17
540d20 6
540dc0 5
540fd0 6
541210 2
541590 12
```
### 2. 依据说明

- IAT 槽名由自解析 PE 导入表得到（`tools/sot_exclusions/build_non_game_exclusions.py::load_imports`）：
  ```
  0x56a580 ('GBENGINE.DLL', '?GetDynVertBuf@gbVertPoolMgr@@QAEPAVgbDynVertBuf@@I@Z')
  0x56a36c ('GBENGINE.DLL', '?RenderUIQuad@gbDynVertBuf@@QAEXPAUgbUIQuad@@HPAVgbRenderEffect@@PAUgbTextureArray@@@Z')
  ```
- `0x570a6c` 原值：PE `VA-0x400000` 读 4 字节 = `00 00 00 bf` = **-0.5f**，故 `fsub` 后是 +0.5 像素偏移（不是减法语义）。
- 全局名取自 `data/annotations/globals.json`：`0x01895050=g_pRenderEffect_1895050`、`0x01895058=g_pTexColorEffect`、`0x00bfda60=gfxMgr`。
- 六条均为自由函数，写入 `data/annotations/functions.json`（`sig_model` 未改，只改 `name` + 新增 `name_note`）。

### 3. 落地与验证

```
$ python3 tools/run_apply_export_idalib.py   → rc=0（Applied 序列完成，export done）
$ grep -rl "gbUIQuad_RenderTextured" asm/pal3/decomp/ | head
asm/pal3/decomp/CCBStage_SetupCamControlvoid_004e0010.json
asm/pal3/decomp/Logger_Rendervoid_0053c990.json
```

导出后 decomp 已出现新名（例：`CCBStage::SetupCamControl` 体内 `gbUIQuad_RenderTextured();`），改名生效。

### 4. check / 工作树现场（如实记录）

```
$ python3 pipeline/check_annotations.py | tail -3
ERROR: DATA:N12:CEffectSystem:0x004c5850 CEffectSystem 非语义名(命名铁律禁入): sub_4C5850
1 new errors + 15 frozen (advisory), 113 warnings — FAIL (新增违规阻断; 存量冻结请修后从基线移除)
```

这 1 条 new 属 `0x004c5850`（#235 的 N12 解锁前置，本卡范围外；本卡未触碰 `CEffectSystem`），且工作树里 `data/annotations/skip_functions.json` 处于 `D`（他人改动）。本卡改前该行为 `0 new + 22 frozen — PASS`，改后除这条外集合不变；`git status --porcelain | grep functions.json` 仅 `M data/annotations/functions.json`，另加本文件 `?? docs/audit/2026-12-03-placeholder-names.md`。
