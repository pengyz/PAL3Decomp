# #627 链接未解析真实归属（四桶 + 回迁建议）

> 只读审计。**876 不是当前可复现数**：#615 退役时的全量符号列表没有落盘（`link_census.json` 仍 694，`l615.log` 只有 Top15）；按 lead 2026-12-09 23:52 裁 A，修 `UIEmote.flags=["dtor"]` 恢复生成后，以当前全量链接实际数 **859** 分析。本文所有桶和 Top 表都基于 859，未拿 694/999/858 冒充 876。

## 0. 快照与口径

| 项 | 读数 | 证据 |
|---|---|---|
| 生成 | `codegen all` RC0，230 个 cpp | 2026-12-09T23:2x |
| 链接 | S2 221 单元，220 编译，1 跳过；unresolved **859**（1457 引用）；duplicates 0；lib_override 1 | `/tmp/link_census_627.json` |
| check | `0 new errors + 8 frozen(advisory), 28 warnings — PASS` | 2026-12-09 23:5x |
| 694↔859 | 694 是 `link_census.json` 旧持久化值；current 859 = 旧 694 + 165 个新符号；876 是 #615 日志时点中间值，未落盘，不能用 694+182 反推 | 本文 §6 |

## 1. 四桶总表

| 桶 | 条数 | 占比 | 判据 |
|---|---:|---:|---|
| A 失败单元 | **509** | 59.3% | 定义文件属于当前 S2 fail 单元（9 个） |
| B 从未发射 | **48** | 5.6% | 二进制有真体/PDB VA，源码或生成器没有定义 |
| C CRT/导入 | **22** | 2.6% | RTTI/CRT/`__imp_`/gbengine 导入边界 |
| D 真幻影 | **280** | 32.6% | 无本镜像体、无源码定义；含 PDB 地址越界残留 |
| **合计** | **859** | 100% | |

### A 桶按失败单元

| 单元 | 条数 |
|---|---:|
| `pal3/src/free_functions.cpp` | 342 |
| `pal3/src/Combat/CCBStage.cpp` | 86 |
| `pal3/src/UI/StateUI.cpp` | 23 |
| `pal3/src/Script/PalScriptMgr.cpp` | 22 |
| `pal3/src/Misc/UIBigMap.cpp` | 14 |
| `pal3/src/Misc/MainPropUI.cpp` | 9 |
| `pal3/src/Combat/CCBStageCam.cpp` | 6 |
| `pal3/src/Misc/ScriptVM.cpp` | 5 |
| `pal3/src/UI/UIManager.cpp` | 2 |

> A 桶全量 509 条见附录 A；JSON `rows` 也逐条列 `symbol/refs/unit/body_va/pdb_*`。

## 2. B 桶：48 条有体未发射

| # | 类::方法 | VA | 引用 | 注解缺口 |
|---:|---|---|---:|---|
| 1 | `UIWnd::UIWnd` | `0x004D4A28` | 23 | 构造/析构有体未发射：注解/生成器未写入 cpp |
| 2 | `UICursor::Update` | `0x00535120` | 19 | 有 decomp 体/地址但未发射：注解 methods 缺定义或生成器未覆盖 |
| 3 | `PalScriptWaitObj::~PalScriptWaitObj` | `0x0044DEF0` | 5 | 构造/析构有体未发射：注解/生成器未写入 cpp |
| 4 | `UIFrameWnd::BBB0` | `0x0043bbb0` | 5 | decomp 有体但生成器未发射 |
| 5 | `UIListBox::Create` | `0x0043f560` | 5 | 派生类重复声明基类槽（同址），无自有体；应继承基类槽 |
| 6 | `UIScene::Create` | `0x0043b060` | 4 | 派生类重复声明基类槽（同址），无自有体；应继承基类槽 |
| 7 | `UIScene::Update` | `0x00532d60` | 4 | 派生类重复声明基类槽（同址），无自有体；应继承基类槽 |
| 8 | `UIButton::UIButton` | `0x004B74C4` | 3 | 构造/析构有体未发射：注解/生成器未写入 cpp |
| 9 | `UISceneMap::UISceneMap` | `0x004ED894` | 2 | 构造/析构有体未发射：注解/生成器未写入 cpp |
| 10 | `CEffgbParticle::Update` | `0x004c8bf0` | 2 | 派生类重复声明基类槽（同址），无自有体；应继承基类槽 |
| 11 | `EquipUI::EquipUI` | `0x00507824` | 1 | 构造/析构有体未发射：注解/生成器未写入 cpp |
| 12 | `JusticeBookUI::JusticeBookUI` | `0x005407B4` | 1 | 构造/析构有体未发射：注解/生成器未写入 cpp |
| 13 | `UICoverFrm::UICoverFrm` | `0x004DD004` | 1 | 构造/析构有体未发射：注解/生成器未写入 cpp |
| 14 | `UILoadingFrm::UILoadingFrm` | `0x004E99D4` | 1 | 构造/析构有体未发射：注解/生成器未写入 cpp |
| 15 | `UISceneFrm::UISceneFrm` | `0x004ED514` | 1 | 构造/析构有体未发射：注解/生成器未写入 cpp |
| 16 | `UITitle_ArcSave::UITitle_ArcSave` | `0x004F0644` | 1 | 构造/析构有体未发射：注解/生成器未写入 cpp |
| 17 | `RenderTarget3::~RenderTarget3` | `0x004b6c80` | 1 | 构造/析构有体未发射：注解/生成器未写入 cpp |
| 18 | `CCBFiveNimbusWindow::Create` | `0x00439740` | 1 | 派生类重复声明基类槽（同址），无自有体；应继承基类槽 |
| 19 | `CCBUI::Create` | `0x00517c10` | 1 | 派生类重复声明基类槽（同址），无自有体；应继承基类槽 |
| 20 | `CCBUICtrl::Create` | `0x0051b670` | 1 | 有 decomp 体/地址但未发射：注解 methods 缺定义或生成器未覆盖 |
| 21 | `MainEquipUI::Create` | `0x0047ecb0` | 1 | 派生类重复声明基类槽（同址），无自有体；应继承基类槽 |
| 22 | `SaleUI::Create` | `0x004623a0` | 1 | 派生类重复声明基类槽（同址），无自有体；应继承基类槽 |
| 23 | `SceneObj::Create` | `0x00536260` | 1 | 派生类重复声明基类槽（同址），无自有体；应继承基类槽 |
| 24 | `TaskBookUI::Create` | `0x00454ca0` | 1 | 派生类重复声明基类槽（同址），无自有体；应继承基类槽 |
| 25 | `UI3DCtrl::Create` | `0x0043d890` | 1 | 派生类重复声明基类槽（同址），无自有体；应继承基类槽 |
| 26 | `UIPushButton::Create` | `0x004426b0` | 1 | 有 decomp 体/地址但未发射：注解 methods 缺定义或生成器未覆盖 |
| 27 | `UIRoleSelectDialog::Create` | `0x00451980` | 1 | 派生类重复声明基类槽（同址），无自有体；应继承基类槽 |
| 28 | `UIScenePanel::Create` | `0x0043b570` | 1 | 派生类重复声明基类槽（同址），无自有体；应继承基类槽 |
| 29 | `UITitle_BBTY::Create` | `0x00451e50` | 1 | 派生类重复声明基类槽（同址），无自有体；应继承基类槽 |
| 30 | `gbBinkVideo::Create` | `0x0053c440` | 1 | 有 decomp 体/地址但未发射：注解 methods 缺定义或生成器未覆盖 |
| 31 | `JusticeBookUI::HideAll` | `0x0043de40` | 1 | 派生类重复声明基类槽（同址），无自有体；应继承基类槽 |
| 32 | `RenderTarget::InitChildPanels` | `0x4867f0` | 1 | decomp 有体但生成器未发射 |
| 33 | `TaskBookUI::Render` | `0x005AED9B` | 1 | 派生类重复声明基类槽（同址），无自有体；应继承基类槽 |
| 34 | `UILoadingFrm::Render` | `0x004E9BDD` | 1 | 派生类重复声明基类槽（同址），无自有体；应继承基类槽 |
| 35 | `UITitle_BBTY::Render` | `0x004F200B` | 1 | 派生类重复声明基类槽（同址），无自有体；应继承基类槽 |
| 36 | `UITitle_YXXX::Render` | `0x005001F9` | 1 | 派生类重复声明基类槽（同址），无自有体；应继承基类槽 |
| 37 | `CEffCylinder::Update` | `0x004c45a0` | 1 | 派生类重复声明基类槽（同址），无自有体；应继承基类槽 |
| 38 | `CEffExplosive::Update` | `0x004c7150` | 1 | 派生类重复声明基类槽（同址），无自有体；应继承基类槽 |
| 39 | `CEffGrid::Update` | `0x004c9ed0` | 1 | 派生类重复声明基类槽（同址），无自有体；应继承基类槽 |
| 40 | `CEffMeteor::Update` | `0x004cbfc0` | 1 | 派生类重复声明基类槽（同址），无自有体；应继承基类槽 |
| 41 | `CEffModel::Update` | `0x004d0bd0` | 1 | 有 decomp 体/地址但未发射：注解 methods 缺定义或生成器未覆盖 |
| 42 | `CEffSParticle::Update` | `0x004d4fc0` | 1 | 派生类重复声明基类槽（同址），无自有体；应继承基类槽 |
| 43 | `CEffShock::Update` | `0x004d4570` | 1 | 派生类重复声明基类槽（同址），无自有体；应继承基类槽 |
| 44 | `SceneObj::Update` | `0x00407b50` | 1 | 派生类重复声明基类槽（同址），无自有体；应继承基类槽 |
| 45 | `UI3DCtrl::Update` | `0x0052e8c0` | 1 | 派生类重复声明基类槽（同址），无自有体；应继承基类槽 |
| 46 | `UICursor::Update` | `0x00535120` | 1 | 有 decomp 体/地址但未发射：注解 methods 缺定义或生成器未覆盖 |
| 47 | `SceneObj::_init_4530c0` | `0x4530c0` | 1 | decomp 有体但生成器未发射 |
| 48 | `UITitle_BBTY::_nearby_452570` | `0x452570` | 1 | decomp 有体但生成器未发射 |

### B Top10 的 5 条指令证据（全量见附录 B）

**1. `UIWnd::UIWnd` @ `0x004D4A28`（23 引用）**

```
004d4a28: d95c2410     fstp dword ptr [esp + 0x10]
004d4a2c: 7e75         jle 0x4d4aa3
004d4a2e: 8b54241c     mov edx, dword ptr [esp + 0x1c]
004d4a32: 55           push ebp
004d4a33: 56           push esi
```

**2. `UICursor::Update` @ `0x00535120`（19 引用）**

```
00535120: 6aff         push -1
00535122: 68428a5600   push 0x568a42
00535127: 64a100000000 mov eax, dword ptr fs:[0]
0053512d: 50           push eax
0053512e: 64892500000000 mov dword ptr fs:[0], esp
```

**3. `PalScriptWaitObj::~PalScriptWaitObj` @ `0x0044DEF0`（5 引用）**

```
0044def2: b801000000   mov eax, 1
0044def7: 5f           pop edi
0044def8: 5e           pop esi
0044def9: 5b           pop ebx
0044defa: 83c408       add esp, 8
```

**4. `UIFrameWnd::BBB0` @ `0x0043bbb0`（5 引用）**

```
0043bbb0: c701b8ac5600 mov dword ptr [ecx], 0x56acb8
0043bbb6: e9859f0000   jmp 0x445b40
0043bbbb: 90           nop 
0043bbbc: 90           nop 
0043bbbd: 90           nop 
```

**5. `UIListBox::Create` @ `0x0043f560`（5 引用）**

```
0043f560: 8b81b0010000 mov eax, dword ptr [ecx + 0x1b0]
0043f566: 85c0         test eax, eax
0043f568: 7e14         jle 0x43f57e
0043f56a: 8b9160040000 mov edx, dword ptr [ecx + 0x460]
0043f570: 83faff       cmp edx, -1
```

**6. `UIScene::Create` @ `0x0043b060`（4 引用）**

```
0043b060: 64a100000000 mov eax, dword ptr fs:[0]
0043b066: 6aff         push -1
0043b068: 684bfc5500   push 0x55fc4b
0043b06d: 50           push eax
0043b06e: 64892500000000 mov dword ptr fs:[0], esp
```

**7. `UIScene::Update` @ `0x00532d60`（4 引用）**

```
00532d60: 8a5168       mov dl, byte ptr [ecx + 0x68]
00532d63: 8a4169       mov al, byte ptr [ecx + 0x69]
00532d66: 3ac2         cmp al, dl
00532d68: 743f         je 0x532da9
00532d6a: 8bc2         mov eax, edx
```

**8. `UIButton::UIButton` @ `0x004B74C4`（3 引用）**

```
004b74c4: f3ab         rep stosd dword ptr es:[edi], eax
004b74c6: 89565c       mov dword ptr [esi + 0x5c], edx
004b74c9: 895660       mov dword ptr [esi + 0x60], edx
004b74cc: 8996f0000000 mov dword ptr [esi + 0xf0], edx
004b74d2: 8996ec000000 mov dword ptr [esi + 0xec], edx
```

**9. `UISceneMap::UISceneMap` @ `0x004ED894`（2 引用）**

```
004ed894: c70601000000 mov dword ptr [esi], 1
004ed89a: e8415c0000   call 0x4f34e0
004ed89f: 8b06         mov eax, dword ptr [esi]
004ed8a1: 8907         mov dword ptr [edi], eax
004ed8a3: 81c780050000 add edi, 0x580
```

**10. `CEffgbParticle::Update` @ `0x004c8bf0`（2 引用）**

```
004c8bf0: 83ec08       sub esp, 8
004c8bf3: d944240c     fld dword ptr [esp + 0xc]
004c8bf7: 56           push esi
004c8bf8: 57           push edi
004c8bf9: 8bf9         mov edi, ecx
```

> `PalScriptWaitObj::~PalScriptWaitObj` 的 PDB 入口 0x44DEF0 首 2 字节为 `56 00`，线性反汇编错位；取其 0x44DEF2 起的可解码尾部（`mov eax,1; pop edi; pop esi; pop ebx; add esp,8`）。

## 3. C 桶：22 条 CRT/导入边界

| 符号 | 引用 | 边界 |
|---|---:|---|
| `?_TI1_AV_Exception__@@3U_s__ThrowInfo@@A` | 29 | crt_boundary |
| `unresolved external symbol _NtCurrentTeb` | 5 | engine/crt |
| `(__imp_?Init@gbLightObj@@QAEXW4LIGHT_TYPE@@@Z)` | 4 | engine_sdk_boundary |
| `unresolved external symbol __imp__RegSetValueExA@24` | 1 | engine/crt |
| `unresolved external symbol __imp__RegOpenKeyExA@20` | 1 | engine/crt |
| `unresolved external symbol __imp__RegCloseKey@4` | 1 | engine/crt |
| `unresolved external symbol __imp__RegCreateKeyExA@36` | 1 | engine/crt |
| `(__imp_??0gbColorQuad@@QAE@K@Z)` | 1 | engine_sdk_boundary |
| `unresolved external symbol _BinkOpenMiles` | 1 | engine/crt |
| `unresolved external symbol _BinkSetSoundSystem` | 1 | engine/crt |
| `unresolved external symbol _BinkOpenDirectSound` | 1 | engine/crt |
| `unresolved external symbol _BinkClose` | 1 | engine/crt |
| `unresolved external symbol _BinkWait` | 1 | engine/crt |
| `unresolved external symbol _BinkNextFrame` | 1 | engine/crt |
| `unresolved external symbol _BinkCopyToBuffer` | 1 | engine/crt |
| `unresolved external symbol _BinkDoFrame` | 1 | engine/crt |
| `unresolved external symbol _BinkSetVolume` | 1 | engine/crt |
| `unresolved external symbol _BinkOpen` | 1 | engine/crt |
| `unresolved external symbol _D3DXVec3Normalize@8` | 1 | engine/crt |
| `(__imp_?GetViewMatrix@gbGfxManager@@QAEPBUgbMatrix4@@XZ)` | 1 | engine_sdk_boundary |
| `(__imp_?GetWorldMatrix@gbGfxManager@@QAEPBUgbMatrix4@@XZ)` | 1 | engine_sdk_boundary |
| `unresolved external symbol _WinMain@16` | 1 | engine/crt |

> 其中 17 条是链接日志原文（`unresolved external symbol _BinkOpen` 等），按 CRT/导入边界计；`rows` 保留原文，未伪造成 mangled 名。

## 4. D 桶：280 条真幻影，Top20 抽样

| # | 符号 | 引用 | 注解缺口 |
|---:|---|---:|---|
| 1 | `?DestroyEffect@CEffObj@@UAEXXZ` | 13 | 继承槽重复声明，无自有体（D 判据） |
| 2 | `?Create@UIFrameWnd@@UAEHHPAUtagRECT@@PAVUIWnd@@@Z` | 8 | 继承槽重复声明，无自有体（D 判据） |
| 3 | `?ctor@UIProgressBar@@QAEPAHXZ` | 7 | 无本镜像体/无源码定义，仅注解声明（D 判据） |
| 4 | `??0UIFrameContainer@@QAE@XZ` | 6 | 无本镜像体/无源码定义，仅注解声明（D 判据） |
| 5 | `?AllocEffect@CEffObj@@UAEPAXXZ` | 6 | 纯虚槽，无体（D 判据） |
| 6 | `?UpdateFrame@CEffObj@@UAEXM@Z` | 6 | 继承槽重复声明，无自有体（D 判据） |
| 7 | `?Create@UITextArea@@UAEHHPAUtagRECT@@PAVUIWnd@@@Z` | 5 | 继承槽重复声明，无自有体（D 判据） |
| 8 | `?GetType@PalScriptWaitObj@@UAEXXZ` | 5 | 继承槽重复声明，无自有体（D 判据） |
| 9 | `?UpdateFrame@PalScriptWaitObj@@UAEXXZ` | 5 | 继承槽重复声明，无自有体（D 判据） |
| 10 | `?_purevi_1@PAL3VisNode@@UAEXXZ` | 5 | 无本镜像体/无源码定义，仅注解声明（D 判据） |
| 11 | `?HideAll@UIListBox@@UAEXXZ` | 4 | 继承槽重复声明，无自有体（D 判据） |
| 12 | `?HideAll@UIScene@@UAEXXZ` | 4 | 继承槽重复声明，无自有体（D 判据） |
| 13 | `?OnMessage@UIScene@@UAEHHIH@Z` | 4 | 继承槽重复声明，无自有体（D 判据） |
| 14 | `?ShowClipped@UIFrameWnd@@UAEXH@Z` | 4 | 继承槽重复声明，无自有体（D 判据） |
| 15 | `?Create@RoleAtt@@UAEHHPAUtagRECT@@PAVUIWnd@@@Z` | 3 | 继承槽重复声明，无自有体（D 判据） |
| 16 | `?Create@UIProgressBar@@UAEHHPAUtagRECT@@PAVUIWnd@@@Z` | 3 | 继承槽重复声明，无自有体（D 判据） |
| 17 | `?GetBoundSphere@PAL3VisNode@@UAEXXZ` | 3 | 无本镜像体/无源码定义，仅注解声明（D 判据） |
| 18 | `?HideAll@UIFrameWnd@@UAEXXZ` | 3 | 继承槽重复声明，无自有体（D 判据） |
| 19 | `?SetTargetRotation@RoleSystem@@QAEXPAUgbVec3D@@@Z` | 3 | 无本镜像体/无源码定义，仅注解声明（D 判据） |
| 20 | `?ShowClipped@UIProgressBar@@UAEXH@Z` | 3 | 继承槽重复声明，无自有体（D 判据） |

> D 桶全量 280 条见 JSON；Top20 共同点是继承槽重声明/无体/PDB 地址越界，`methods` 只有声明没有实现。

## 5. 回迁建议（按桶）

- **A**：优先修 9 个失败单元（free_functions 342 条最重）；这些不是“缺定义”，是单元编译失败导致 obj 不参与链接。不要为它们建新桩。
- **B**：`UIWnd::UIWnd` 23、`UICursor::Update` 19 是最高收益；先补注解 methods/ctor 发射，再验 `link_probe`。继承槽重声明的走“删派生重复声明+继承基类槽”，不要补空体。
- **C**：22 条，保持边界，不做游戏侧修复。
- **D**：283 条里绝大多数是继承槽重声明/PDB 残留；按 #624 的 c 类结论处理（gen 不支持 `=0`），不要用空体桩掩盖。

## 6. 876 / 694 / 859 换算（禁止混用）

- `link_census.json` = **694**（旧持久化，#615 退役前）。
- `l615.log` = **876**（#615 时点日志，只有 Top15，全量未落盘）。
- 本次全量链接 = **859**（新跑，`/tmp/link_census_627.json`）。
- 换算：`859 - 694 = +165` 是当前相对旧持久化的新增未解析；`876 - 694 = +182` 是 #615 日志相对旧值，两者不是同一时点，**不能相加、不能互相替代**。本文只对 859 分桶。

## 7. 本次修复

- `UIEmote.json` 的 `0x0044eb40` 补 `flags:["dtor"]`（`44eb40: sub ecx,0x44; jmp 0x44e5c0`，GameObject 子对象偏移 0x44 的 deleting dtor）。此前 `generate_header(UIEmote)` 报“名呈dtor形态但flags缺dtor”，221 个源只生成 61 个；修复后 `codegen all` RC0、230 cpp。

## 附录 A：509 条失败单元符号全量清单

| # | 符号 | 引用 | 所属失败单元 |
|---:|---|---:|---|
| 1 | `?ResetContainerState@@YAXPAVUIWnd@@@Z` | 33 | `pal3/src/free_functions.cpp` |
| 2 | `?AllocObject@@YAPAXPAX@Z` | 27 | `pal3/src/free_functions.cpp` |
| 3 | `?sub_445E50@@YAHH@Z` | 23 | `pal3/src/free_functions.cpp` |
| 4 | `?DestroyEffect@@YAXXZ` | 18 | `pal3/src/free_functions.cpp` |
| 5 | `?HideAll_3DE40@@YIXH@Z` | 16 | `pal3/src/free_functions.cpp` |
| 6 | `?UISceneUpdate@@YAPAVScene@@XZ` | 14 | `pal3/src/free_functions.cpp` |
| 7 | `?ClearSubArraySlot@@YAHXZ` | 14 | `pal3/src/free_functions.cpp` |
| 8 | `?sub_445FE0@@YAPAXPAX@Z` | 11 | `pal3/src/free_functions.cpp` |
| 9 | `?PassCmd@CCBStage@@QAEHPAX@Z` | 11 | `pal3/src/Combat/CCBStage.cpp` |
| 10 | `?GetAlive@CCBStage@@QAEPADPAH@Z` | 11 | `pal3/src/Combat/CCBStage.cpp` |
| 11 | `?GetByIndex@CCBStage@@QAEPAHPAH@Z` | 10 | `pal3/src/Combat/CCBStage.cpp` |
| 12 | `?gbUIQuad_RenderTextured@@YAHXZ` | 9 | `pal3/src/free_functions.cpp` |
| 13 | `?Destroy@PalScriptMgr@@QAEXXZ` | 9 | `pal3/src/Script/PalScriptMgr.cpp` |
| 14 | `?NullCallback@@YAXPAX@Z` | 8 | `pal3/src/free_functions.cpp` |
| 15 | `?NormalizeAngle@@YAXHM@Z` | 8 | `pal3/src/free_functions.cpp` |
| 16 | `?UITextArea_Destroy@@YAXXZ` | 8 | `pal3/src/free_functions.cpp` |
| 17 | `?sub_43DFC0@@YAPAVUIListBox@@PAV1@@Z` | 7 | `pal3/src/free_functions.cpp` |
| 18 | `?sub_43FEC0@@YAHPAX@Z` | 7 | `pal3/src/free_functions.cpp` |
| 19 | `?PopMatrixStacks@@YIXPAX@Z` | 7 | `pal3/src/free_functions.cpp` |
| 20 | `?PushMatrixStacks@@YIXPAX@Z` | 7 | `pal3/src/free_functions.cpp` |
| 21 | `?nullsub_2@@YAXZZ` | 7 | `pal3/src/free_functions.cpp` |
| 22 | `?GetTableEntry16@@YAHI@Z` | 7 | `pal3/src/free_functions.cpp` |
| 23 | `?StopSceneScripts@@YAXXZ` | 6 | `pal3/src/free_functions.cpp` |
| 24 | `?SetTaskState@CCBStage@@QAEDH@Z` | 6 | `pal3/src/Combat/CCBStage.cpp` |
| 25 | `?GetTaskParam@CCBStage@@QAEHHH@Z` | 6 | `pal3/src/Combat/CCBStage.cpp` |
| 26 | `?ProcessString@@YAPADPBDHPAD@Z` | 6 | `pal3/src/free_functions.cpp` |
| 27 | `?EditBoxSetReadOnly@@YAJPAUHWND__@@H@Z` | 5 | `pal3/src/free_functions.cpp` |
| 28 | `?UIRenderPar@@YAHHHHHPAUgbColorQuad@@PAUgbTextureArray@@PAV_PlugInfo@@@Z` | 5 | `pal3/src/free_functions.cpp` |
| 29 | `?CheckValid@CCBStage@@QAEHH@Z` | 5 | `pal3/src/Combat/CCBStage.cpp` |
| 30 | `?ReadRegistryString@@YAHPBD0PAD@Z` | 5 | `pal3/src/free_functions.cpp` |
| 31 | `?GetSaveDataManager@@YAPAXXZ` | 5 | `pal3/src/free_functions.cpp` |
| 32 | `?ZeroInitSelf68@@YAPAXXZ` | 5 | `pal3/src/free_functions.cpp` |
| 33 | `?EditBoxIsModified@@YAHPAUHWND__@@@Z` | 4 | `pal3/src/free_functions.cpp` |
| 34 | `?ArraySort@@YGHHHHH@Z` | 4 | `pal3/src/free_functions.cpp` |
| 35 | `?gbUIQuad_RenderOffsetQuad@@YAHXZ` | 4 | `pal3/src/free_functions.cpp` |
| 36 | `?LoadUISceneTexture@@YAHHH@Z` | 4 | `pal3/src/free_functions.cpp` |
| 37 | `?sub_43E120@@YAXPAVUIListBox@@@Z` | 4 | `pal3/src/free_functions.cpp` |
| 38 | `?sub_4A9870@@YAHPAVUIListBox@@@Z` | 3 | `pal3/src/free_functions.cpp` |
| 39 | `?EditBoxSetInt@@YAJPAUHWND__@@H@Z` | 3 | `pal3/src/free_functions.cpp` |
| 40 | `?EditBoxGetFloat@@YANPAUHWND__@@@Z` | 3 | `pal3/src/free_functions.cpp` |
| 41 | `?UpdateScrollValues@StateUI@@QAEHXZ` | 3 | `pal3/src/UI/StateUI.cpp` |
| 42 | `?GetActorMgr@@YAPAVgbActorMgr@@XZ` | 3 | `pal3/src/free_functions.cpp` |
| 43 | `?PtrVec_Insert_dword@@YAPAHPAHIPBH@Z` | 3 | `pal3/src/free_functions.cpp` |
| 44 | `?UpdateAnimState@@YA_ND@Z` | 3 | `pal3/src/free_functions.cpp` |
| 45 | `?Get_result@PalScriptMgr@@QAEPAHXZ` | 3 | `pal3/src/Script/PalScriptMgr.cpp` |
| 46 | `?SyncUIRoleDialogMembers@@YAHXZ` | 3 | `pal3/src/free_functions.cpp` |
| 47 | `?UpdateWindowPos@UIBigMap@@QAEHHH@Z` | 3 | `pal3/src/Misc/UIBigMap.cpp` |
| 48 | `?PlaySoundA@CCBStage@@QAEXPADH@Z` | 3 | `pal3/src/Combat/CCBStage.cpp` |
| 49 | `?sub_445DB0@@YAHPAX@Z` | 3 | `pal3/src/free_functions.cpp` |
| 50 | `?ClearAllScript@PalScriptMgr@@SAXXZ` | 3 | `pal3/src/Script/PalScriptMgr.cpp` |
| 51 | `?RenderRole@UIBigMap@@QAEXPAVgbMatrixStack@@H@Z` | 3 | `pal3/src/Misc/UIBigMap.cpp` |
| 52 | `?SetPage@MainPropUI@@QAEHE@Z` | 3 | `pal3/src/Misc/MainPropUI.cpp` |
| 53 | `?ExecuteBlock@ScriptVM@@QAEXXZ` | 3 | `pal3/src/Misc/ScriptVM.cpp` |
| 54 | `?ForceEndTaskByPFN@CCBStage@@QAE_NXZ` | 2 | `pal3/src/Combat/CCBStage.cpp` |
| 55 | `?EditBoxSetFloat@@YAJPAUHWND__@@M@Z` | 2 | `pal3/src/free_functions.cpp` |
| 56 | `?EditBoxGetInt@@YAHPAUHWND__@@@Z` | 2 | `pal3/src/free_functions.cpp` |
| 57 | `?aUiCombatPointe@@3PADA` | 2 | `pal3/src/free_functions.cpp` |
| 58 | `?sub_51A400@@YAHZZ` | 2 | `pal3/src/free_functions.cpp` |
| 59 | `?sub_51B6E0@@YAHZZ` | 2 | `pal3/src/free_functions.cpp` |
| 60 | `?sub_51D4A0@@YADPAPAH@Z` | 2 | `pal3/src/free_functions.cpp` |
| 61 | `?gbUIQuad_RenderRectQuad@@YAHXZ` | 2 | `pal3/src/free_functions.cpp` |
| 62 | `?GetStageRoleByIdx@CCBStage@@QAEDH@Z` | 2 | `pal3/src/Combat/CCBStage.cpp` |
| 63 | `?GetRoleName@CCBStage@@QAEHHHHHHPAHHH@Z` | 2 | `pal3/src/Combat/CCBStage.cpp` |
| 64 | `?GetRoleIndex@CCBStage@@QAEHHPBXD@Z` | 2 | `pal3/src/Combat/CCBStage.cpp` |
| 65 | `?GetStageRole@CCBStage@@QAEDH@Z` | 2 | `pal3/src/Combat/CCBStage.cpp` |
| 66 | `?DelTask@CCBStage@@QAEPADHPADPAH@Z` | 2 | `pal3/src/Combat/CCBStage.cpp` |
| 67 | `?ForceDelTaskByPFN@CCBStage@@QAE_NXZ` | 2 | `pal3/src/Combat/CCBStage.cpp` |
| 68 | `?DangerForceRelease@CCBStage@@QAEXD@Z` | 2 | `pal3/src/Combat/CCBStage.cpp` |
| 69 | `?IsTaskValidButNotFinish@CCBStage@@SGPAEPAEHH@Z` | 2 | `pal3/src/Combat/CCBStage.cpp` |
| 70 | `?Method_4D70B0@@YA_NPAX@Z` | 2 | `pal3/src/free_functions.cpp` |
| 71 | `?sub_511630@@YAHZZ` | 2 | `pal3/src/free_functions.cpp` |
| 72 | `?gbLoadLightFile@@YAPAXPBD@Z` | 2 | `pal3/src/free_functions.cpp` |
| 73 | `?ClearAniMsg@CCBStage@@QAEXDM@Z` | 2 | `pal3/src/Combat/CCBStage.cpp` |
| 74 | `?sub_4D4EA0@@YAHZZ` | 2 | `pal3/src/free_functions.cpp` |
| 75 | `?gbFont_MakeGlyphQuads@@YAHXZ` | 2 | `pal3/src/free_functions.cpp` |
| 76 | `?CombatEnter@@YAPAVgbGfxManager@@XZ` | 2 | `pal3/src/free_functions.cpp` |
| 77 | `?gbUIObject_SetCurrentIndex@@YAHH@Z` | 2 | `pal3/src/free_functions.cpp` |
| 78 | `?_CON_ReLoadScript@PalScriptMgr@@QAEXXZ` | 2 | `pal3/src/Script/PalScriptMgr.cpp` |
| 79 | `?PointInRect@@YAHPAH0@Z` | 2 | `pal3/src/free_functions.cpp` |
| 80 | `?Reset@CCBStage@@QAEXXZ` | 2 | `pal3/src/Combat/CCBStage.cpp` |
| 81 | `?sub_4CE5C0@@YAHZZ` | 2 | `pal3/src/free_functions.cpp` |
| 82 | `?Method_B560@@YA_NHH@Z` | 2 | `pal3/src/free_functions.cpp` |
| 83 | `?DisplayCaption@StateUI@@QAEXH@Z` | 2 | `pal3/src/UI/StateUI.cpp` |
| 84 | `?RefreshPartyRoleData@@YAHXZ` | 2 | `pal3/src/free_functions.cpp` |
| 85 | `?sub_519BB0@@YAXPAX@Z` | 2 | `pal3/src/free_functions.cpp` |
| 86 | `?ClampToRange@@YAIIH@Z` | 2 | `pal3/src/free_functions.cpp` |
| 87 | `?LayoutBinkVideo@UIBigMap@@QAEHHH@Z` | 2 | `pal3/src/Misc/UIBigMap.cpp` |
| 88 | `?DispatchSlotMethod@StateUI@@QAEHHI@Z` | 2 | `pal3/src/UI/StateUI.cpp` |
| 89 | `?SetEntryVisible@UIBigMap@@QAEHHE@Z` | 2 | `pal3/src/Misc/UIBigMap.cpp` |
| 90 | `?fill@@YAXPAVPlayerItem@@00@Z` | 2 | `pal3/src/free_functions.cpp` |
| 91 | `?GetRoleDataOffset@@YAHH@Z` | 2 | `pal3/src/free_functions.cpp` |
| 92 | `?CalcWeightedOffset@@YAHXZ` | 2 | `pal3/src/free_functions.cpp` |
| 93 | `?PalScript_Cleanup@@YAHZZ` | 2 | `pal3/src/free_functions.cpp` |
| 94 | `?GetTableEntry@@YAHH@Z` | 2 | `pal3/src/free_functions.cpp` |
| 95 | `?MiniGame2_ClearState@@YGXXZ` | 2 | `pal3/src/free_functions.cpp` |
| 96 | `?sub_4B70B0@@YAHZZ` | 2 | `pal3/src/free_functions.cpp` |
| 97 | `?sub_4B6CA0@@YAXPAVRenderTarget3@@PAPAX@Z` | 2 | `pal3/src/free_functions.cpp` |
| 98 | `?DisplayCaption@MainPropUI@@QAEXH@Z` | 2 | `pal3/src/Misc/MainPropUI.cpp` |
| 99 | `?FindValidSaveSlot@MainPropUI@@QAEHXZ` | 2 | `pal3/src/Misc/MainPropUI.cpp` |
| 100 | `?Vec3CopyStruct@@YGPAUgbVec3D@@PAU1@00@Z` | 2 | `pal3/src/free_functions.cpp` |
| 101 | `?LoadScene@@YAXPAD0D@Z` | 2 | `pal3/src/free_functions.cpp` |
| 102 | `?AssignInt@@YAPAHPAH0@Z` | 2 | `pal3/src/free_functions.cpp` |
| 103 | `?BuildCmdTransform@PalScriptMgr@@QAEXPAUgbMatrix4@@@Z` | 2 | `pal3/src/Script/PalScriptMgr.cpp` |
| 104 | `?Vec3Lerp@@YAPAMPAM0MM@Z` | 2 | `pal3/src/free_functions.cpp` |
| 105 | `?ShowTextBox@PalScriptMgr@@QAEHPBD@Z` | 2 | `pal3/src/Script/PalScriptMgr.cpp` |
| 106 | `?ShowSubPanels@MainPropUI@@QAEHH@Z` | 2 | `pal3/src/Misc/MainPropUI.cpp` |
| 107 | `?dword_5D8C3C@@3HA` | 1 | `pal3/src/free_functions.cpp` |
| 108 | `?ResetViewport@CCBStageCam@@QAEPAVCCBStage@@XZ` | 1 | `pal3/src/Combat/CCBStageCam.cpp` |
| 109 | `?sub_5044C0@@YAHPAVCCCTData@@H@Z` | 1 | `pal3/src/free_functions.cpp` |
| 110 | `?sub_5061A0@@YAXPAVCCCTData@@@Z` | 1 | `pal3/src/free_functions.cpp` |
| 111 | `?sub_506260@@YAPADPAVCCCTData@@H@Z` | 1 | `pal3/src/free_functions.cpp` |
| 112 | `?IsEditorCamValid@CCBStageCam@@QAE_NH@Z` | 1 | `pal3/src/Combat/CCBStageCam.cpp` |
| 113 | `?nullsub_31@@YAXXZ` | 1 | `pal3/src/free_functions.cpp` |
| 114 | `?CCBCamControl_Init@@YAHXZ` | 1 | `pal3/src/free_functions.cpp` |
| 115 | `?sub_508370@@YAXPAVCCBCamControl@@@Z` | 1 | `pal3/src/free_functions.cpp` |
| 116 | `?sub_508660@@YAPAHPAVCCBCamControl@@@Z` | 1 | `pal3/src/free_functions.cpp` |
| 117 | `?sub_43B3E0@@YAXPAVUIScenePanel@@@Z` | 1 | `pal3/src/free_functions.cpp` |
| 118 | `?sub_51D6E0@@YAHXZ` | 1 | `pal3/src/free_functions.cpp` |
| 119 | `?AddTextLabel@CCBStage@@QAEHHH@Z` | 1 | `pal3/src/Combat/CCBStage.cpp` |
| 120 | `?PauseAllStreams@@YAXPAXE@Z` | 1 | `pal3/src/free_functions.cpp` |
| 121 | `?FormatChineseNumber@@YAPADHPAD@Z` | 1 | `pal3/src/free_functions.cpp` |
| 122 | `?CCBParabolaWindow_Update@@YAHHH@Z` | 1 | `pal3/src/free_functions.cpp` |
| 123 | `?TryRelease@CCBStage@@QAEXXZ` | 1 | `pal3/src/Combat/CCBStage.cpp` |
| 124 | `?GetCurrentTask@CCBStage@@QAEDH@Z` | 1 | `pal3/src/Combat/CCBStage.cpp` |
| 125 | `?EndTurnAndAdvance@CCBStage@@QAEHHHHHH@Z` | 1 | `pal3/src/Combat/CCBStage.cpp` |
| 126 | `?EndTask@CCBStage@@QAE_NH@Z` | 1 | `pal3/src/Combat/CCBStage.cpp` |
| 127 | `?DelAllTask@CCBStage@@QAE_NHD@Z` | 1 | `pal3/src/Combat/CCBStage.cpp` |
| 128 | `?GetCurrentTaskIndex@CCBStage@@QAEHXZ` | 1 | `pal3/src/Combat/CCBStage.cpp` |
| 129 | `?SetActionVisible@CCBStage@@QAEHD@Z` | 1 | `pal3/src/Combat/CCBStage.cpp` |
| 130 | `?Procced@CCBStage@@QAEXH@Z` | 1 | `pal3/src/Combat/CCBStage.cpp` |
| 131 | `?IsDoTask@CCBStage@@QAE_NH@Z` | 1 | `pal3/src/Combat/CCBStage.cpp` |
| 132 | `?DestroyPreviewWindow@CCBStage@@QAEHXZ` | 1 | `pal3/src/Combat/CCBStage.cpp` |
| 133 | `?Release@CCBStage@@QAEXD@Z` | 1 | `pal3/src/Combat/CCBStage.cpp` |
| 134 | `?sub_4F8480@@YAHPAVCCBRoleState@@@Z` | 1 | `pal3/src/free_functions.cpp` |
| 135 | `?sub_4F7910@@YAPAXPAVCCBRoleState@@@Z` | 1 | `pal3/src/free_functions.cpp` |
| 136 | `?ForceDelTask@CCBStage@@QAE_NH@Z` | 1 | `pal3/src/Combat/CCBStage.cpp` |
| 137 | `?MoveToAbsolute@CCBStage@@QAE_NHH@Z` | 1 | `pal3/src/Combat/CCBStage.cpp` |
| 138 | `?sub_4EFD70@@YA_NPAVCCBRoleState@@HH@Z` | 1 | `pal3/src/free_functions.cpp` |
| 139 | `?SelectRole@CCBStage@@QAEXH@Z` | 1 | `pal3/src/Combat/CCBStage.cpp` |
| 140 | `?GetRoleTaskNum@CCBStage@@QAEHH@Z` | 1 | `pal3/src/Combat/CCBStage.cpp` |
| 141 | `?CCBRoleState_CheckBoss@@YAHPAHH@Z` | 1 | `pal3/src/free_functions.cpp` |
| 142 | `?IsTaskExist@CCBStage@@QAE_NI@Z` | 1 | `pal3/src/Combat/CCBStage.cpp` |
| 143 | `?ForceRelease@CCBStage@@QAEXD@Z` | 1 | `pal3/src/Combat/CCBStage.cpp` |
| 144 | `?GetRole@CCBStage@@QAEPAVCCBStageRole@@H@Z` | 1 | `pal3/src/Combat/CCBStage.cpp` |
| 145 | `?CheckGDBTypeCompat@CCBStage@@QAEDPAI@Z` | 1 | `pal3/src/Combat/CCBStage.cpp` |
| 146 | `?IsAtProtectPos@CCBStage@@QAE_NHHH@Z` | 1 | `pal3/src/Combat/CCBStage.cpp` |
| 147 | `?CalculateTurnOrder@CCBStage@@QAE_JMH@Z` | 1 | `pal3/src/Combat/CCBStage.cpp` |
| 148 | `?aWa014@@3PADA` | 1 | `pal3/src/free_functions.cpp` |
| 149 | `?aWa015@@3PADA` | 1 | `pal3/src/free_functions.cpp` |
| 150 | `?aUiCombatResult@@3PADA` | 1 | `pal3/src/free_functions.cpp` |
| 151 | `?compiler_init_005090A0@@YAXXZ` | 1 | `pal3/src/free_functions.cpp` |
| 152 | `?Proceed@CCBStage@@QAEXXZ` | 1 | `pal3/src/Combat/CCBStage.cpp` |
| 153 | `?sub_5084C0@@YA_NPAVCCBCamControl@@@Z` | 1 | `pal3/src/free_functions.cpp` |
| 154 | `?sub_5083B0@@YAHPAVCCBCamControl@@H@Z` | 1 | `pal3/src/free_functions.cpp` |
| 155 | `?sub_511E20@@YAHZZ` | 1 | `pal3/src/free_functions.cpp` |
| 156 | `?InitStage@CCBStage@@QAEPAHH@Z` | 1 | `pal3/src/Combat/CCBStage.cpp` |
| 157 | `?Destroy@CCBStageCam@@QAE_NXZ` | 1 | `pal3/src/Combat/CCBStageCam.cpp` |
| 158 | `?ResetTurnData@CCBStage@@QAEHPAPAHPAVgbGfxManager@@@Z` | 1 | `pal3/src/Combat/CCBStage.cpp` |
| 159 | `?IsIdle@CCBStage@@QAE_NI@Z` | 1 | `pal3/src/Combat/CCBStage.cpp` |
| 160 | `?GetOBBox@CCBStage@@QAEHH@Z` | 1 | `pal3/src/Combat/CCBStage.cpp` |
| 161 | `?UpdateTurnFlags@CCBStage@@QAEHPBDMMM@Z` | 1 | `pal3/src/Combat/CCBStage.cpp` |
| 162 | `?aCbscene@@3PADA` | 1 | `pal3/src/free_functions.cpp` |
| 163 | `?compiler_init_00511CA0@@YAHXZ` | 1 | `pal3/src/free_functions.cpp` |
| 164 | `?GetWorldPos@CCBStage@@QAEPAMXZ` | 1 | `pal3/src/Combat/CCBStage.cpp` |
| 165 | `?GetCurrentState@CCBStage@@QAEDXZ` | 1 | `pal3/src/Combat/CCBStage.cpp` |
| 166 | `?IsReady@CCBStage@@QAE_NH@Z` | 1 | `pal3/src/Combat/CCBStage.cpp` |
| 167 | `?EnqueueCommand@CCBStage@@QAEDHHHHHMPBX0@Z` | 1 | `pal3/src/Combat/CCBStage.cpp` |
| 168 | `?compiler_init_00512420@@YAHXZ` | 1 | `pal3/src/free_functions.cpp` |
| 169 | `?aEffectCombat10@@3PADA` | 1 | `pal3/src/free_functions.cpp` |
| 170 | `?sub_4C5980@@YAHZZ` | 1 | `pal3/src/free_functions.cpp` |
| 171 | `?InitFromDescriptor@CCBStage@@QAEHH@Z` | 1 | `pal3/src/Combat/CCBStage.cpp` |
| 172 | `?sub_5163D0@@YAHZZ` | 1 | `pal3/src/free_functions.cpp` |
| 173 | `?sub_51D5C0@@YAHZZ` | 1 | `pal3/src/free_functions.cpp` |
| 174 | `?DestroyDialog@CCBStage@@QAEDXZ` | 1 | `pal3/src/Combat/CCBStage.cpp` |
| 175 | `?Create@CCBStage@@QAE_NXZ` | 1 | `pal3/src/Combat/CCBStage.cpp` |
| 176 | `?CreatePreviewDialog@CCBStage@@QAEDXZ` | 1 | `pal3/src/Combat/CCBStage.cpp` |
| 177 | `?Destroy@CCBStage@@QAE_NXZ` | 1 | `pal3/src/Combat/CCBStage.cpp` |
| 178 | `?sub_4EC830@@YADPAVCCBRoleState@@@Z` | 1 | `pal3/src/free_functions.cpp` |
| 179 | `?UpdateTaskSequence@CCBStage@@QAEXXZ` | 1 | `pal3/src/Combat/CCBStage.cpp` |
| 180 | `?EditorUpdate@CCBStage@@QAEXXZ` | 1 | `pal3/src/Combat/CCBStage.cpp` |
| 181 | `?DoTask@CCBStage@@QAEXH@Z` | 1 | `pal3/src/Combat/CCBStage.cpp` |
| 182 | `?CheckViewTarget@CCBStage@@QAE_NXZ` | 1 | `pal3/src/Combat/CCBStage.cpp` |
| 183 | `?ProcessAction@CCBStage@@QAE_NPAUHWND__@@@Z` | 1 | `pal3/src/Combat/CCBStage.cpp` |
| 184 | `?nullsub_68@@YAXXZ` | 1 | `pal3/src/free_functions.cpp` |
| 185 | `?CreatePreview@CCBStage@@SAXM@Z` | 1 | `pal3/src/Combat/CCBStage.cpp` |
| 186 | `?sub_4FD290@@YAHPAPAVCEffectSystem@@H@Z` | 1 | `pal3/src/free_functions.cpp` |
| 187 | `?DelTask@CCBStage@@QAE_NH@Z` | 1 | `pal3/src/Combat/CCBStage.cpp` |
| 188 | `?IsSubTaskFinished@CCBStage@@QAE_NHH@Z` | 1 | `pal3/src/Combat/CCBStage.cpp` |
| 189 | `?IsAllSubTaskFinished@CCBStage@@QAE_NH@Z` | 1 | `pal3/src/Combat/CCBStage.cpp` |
| 190 | `?sub_515C90@@YAHZZ` | 1 | `pal3/src/free_functions.cpp` |
| 191 | `?SyncTimeScale@CCBStage@@QAEDXZ` | 1 | `pal3/src/Combat/CCBStage.cpp` |
| 192 | `?ResetAndSetSystem@CCBStage@@QAEPAHH@Z` | 1 | `pal3/src/Combat/CCBStage.cpp` |
| 193 | `?ClearAll@CCBStage@@QAEHXZ` | 1 | `pal3/src/Combat/CCBStage.cpp` |
| 194 | `?sub_516170@@YAHZZ` | 1 | `pal3/src/free_functions.cpp` |
| 195 | `?aUiCombatResult_15@@3PADA` | 1 | `pal3/src/free_functions.cpp` |
| 196 | `?aUiCombatResult_14@@3PADA` | 1 | `pal3/src/free_functions.cpp` |
| 197 | `?Method_CC20@@YGDPAPAH@Z` | 1 | `pal3/src/free_functions.cpp` |
| 198 | `?aUiCombatStateS@@3PADA` | 1 | `pal3/src/free_functions.cpp` |
| 199 | `?aUiCombatStateS_0@@3PADA` | 1 | `pal3/src/free_functions.cpp` |
| 200 | `?aUiCombatDialog@@3PADA` | 1 | `pal3/src/free_functions.cpp` |
| 201 | `?aUiCombatTrickn_0@@3PADA` | 1 | `pal3/src/free_functions.cpp` |
| 202 | `?aUiCombatTrickn@@3PADA` | 1 | `pal3/src/free_functions.cpp` |
| 203 | `?sub_519180@@YAHZZ` | 1 | `pal3/src/free_functions.cpp` |
| 204 | `?UpdateWeaponSlots@CCBStage@@QAEHXZ` | 1 | `pal3/src/Combat/CCBStage.cpp` |
| 205 | `?SetWeaponSlotA@CCBStage@@QAEHXZ` | 1 | `pal3/src/Combat/CCBStage.cpp` |
| 206 | `?SetWeaponSlotB@CCBStage@@QAEHXZ` | 1 | `pal3/src/Combat/CCBStage.cpp` |
| 207 | `?Update@@YAXH@Z` | 1 | `pal3/src/free_functions.cpp` |
| 208 | `??0CCBStage@@QAE@XZ` | 1 | `pal3/src/Combat/CCBStage.cpp` |
| 209 | `?accessor_004792D0@@YAHXZ` | 1 | `pal3/src/free_functions.cpp` |
| 210 | `?UpdateEditorState@CCBStageCam@@QAEHXZ` | 1 | `pal3/src/Combat/CCBStageCam.cpp` |
| 211 | `?nullsub_76@@YAXXZ` | 1 | `pal3/src/free_functions.cpp` |
| 212 | `?nullsub_77@@YAXXZ` | 1 | `pal3/src/free_functions.cpp` |
| 213 | `?nullsub_78@@YAXXZ` | 1 | `pal3/src/free_functions.cpp` |
| 214 | `?sub_4C55F0@@YAHZZ` | 1 | `pal3/src/free_functions.cpp` |
| 215 | `?SetValue@@YAHH@Z` | 1 | `pal3/src/free_functions.cpp` |
| 216 | `?sub_4CAD10@@YAHZZ` | 1 | `pal3/src/free_functions.cpp` |
| 217 | `?sub_4CB0C0@@YAHZZ` | 1 | `pal3/src/free_functions.cpp` |
| 218 | `?sub_4CB000@@YAHZZ` | 1 | `pal3/src/free_functions.cpp` |
| 219 | `?nullsub_80@@YAXXZ` | 1 | `pal3/src/free_functions.cpp` |
| 220 | `?nullsub_81@@YAXXZ` | 1 | `pal3/src/free_functions.cpp` |
| 221 | `?nullsub_82@@YAXXZ` | 1 | `pal3/src/free_functions.cpp` |
| 222 | `?sub_4CAC70@@YAHZZ` | 1 | `pal3/src/free_functions.cpp` |
| 223 | `?sub_4CABE0@@YAHZZ` | 1 | `pal3/src/free_functions.cpp` |
| 224 | `?sub_4CAB30@@YAHZZ` | 1 | `pal3/src/free_functions.cpp` |
| 225 | `?nullsub_83@@YAXXZ` | 1 | `pal3/src/free_functions.cpp` |
| 226 | `?nullsub_84@@YAXXZ` | 1 | `pal3/src/free_functions.cpp` |
| 227 | `?nullsub_85@@YAXXZ` | 1 | `pal3/src/free_functions.cpp` |
| 228 | `?sub_4CB130@@YAHZZ` | 1 | `pal3/src/free_functions.cpp` |
| 229 | `?LogCreateFailureReport@@YAXHHHH@Z` | 1 | `pal3/src/free_functions.cpp` |
| 230 | `?sub_4CCD10@@YAHZZ` | 1 | `pal3/src/free_functions.cpp` |
| 231 | `?sub_4CCC60@@YAHZZ` | 1 | `pal3/src/free_functions.cpp` |
| 232 | `?sub_4CD500@@YAHZZ` | 1 | `pal3/src/free_functions.cpp` |
| 233 | `?nullsub_17@@YAXXZ` | 1 | `pal3/src/free_functions.cpp` |
| 234 | `?nullsub_18@@YAXXZ` | 1 | `pal3/src/free_functions.cpp` |
| 235 | `?nullsub_19@@YAXXZ` | 1 | `pal3/src/free_functions.cpp` |
| 236 | `?sub_4CD3D0@@YAHZZ` | 1 | `pal3/src/free_functions.cpp` |
| 237 | `?CEffCylinder_Update@@YAHH@Z` | 1 | `pal3/src/free_functions.cpp` |
| 238 | `?sub_4CD340@@YAHZZ` | 1 | `pal3/src/free_functions.cpp` |
| 239 | `?sub_4D5A00@@YAHZZ` | 1 | `pal3/src/free_functions.cpp` |
| 240 | `?nullsub_86@@YAXXZ` | 1 | `pal3/src/free_functions.cpp` |
| 241 | `?nullsub_87@@YAXXZ` | 1 | `pal3/src/free_functions.cpp` |
| 242 | `?nullsub_88@@YAXXZ` | 1 | `pal3/src/free_functions.cpp` |
| 243 | `?GetActiveTaskCount@CCBStage@@QAEHXZ` | 1 | `pal3/src/Combat/CCBStage.cpp` |
| 244 | `?sub_4D1FD0@@YAHZZ` | 1 | `pal3/src/free_functions.cpp` |
| 245 | `?nullsub_89@@YAXXZ` | 1 | `pal3/src/free_functions.cpp` |
| 246 | `?nullsub_90@@YAXXZ` | 1 | `pal3/src/free_functions.cpp` |
| 247 | `?nullsub_91@@YAXXZ` | 1 | `pal3/src/free_functions.cpp` |
| 248 | `?sub_4D3010@@YAHZZ` | 1 | `pal3/src/free_functions.cpp` |
| 249 | `?sub_4D36C0@@YAHZZ` | 1 | `pal3/src/free_functions.cpp` |
| 250 | `?sub_4D35E0@@YAHZZ` | 1 | `pal3/src/free_functions.cpp` |
| 251 | `?sub_4D48B0@@YAHZZ` | 1 | `pal3/src/free_functions.cpp` |
| 252 | `?sub_4D4AB0@@YAHZZ` | 1 | `pal3/src/free_functions.cpp` |
| 253 | `?nullsub_92@@YAXXZ` | 1 | `pal3/src/free_functions.cpp` |
| 254 | `?nullsub_93@@YAXXZ` | 1 | `pal3/src/free_functions.cpp` |
| 255 | `?nullsub_94@@YAXXZ` | 1 | `pal3/src/free_functions.cpp` |
| 256 | `?sub_4C5910@@YAHZZ` | 1 | `pal3/src/free_functions.cpp` |
| 257 | `?sub_4C5940@@YAHZZ` | 1 | `pal3/src/free_functions.cpp` |
| 258 | `?sub_4C5DE0@@YAHZZ` | 1 | `pal3/src/free_functions.cpp` |
| 259 | `?sub_4C60E0@@YAHZZ` | 1 | `pal3/src/free_functions.cpp` |
| 260 | `?sub_4C5D00@@YAHZZ` | 1 | `pal3/src/free_functions.cpp` |
| 261 | `?PostDestroyAllEffects@@YAXXZ` | 1 | `pal3/src/free_functions.cpp` |
| 262 | `?CEffectSystem_DestroyEffect@@YAPAVCEffectSystem@@XZ` | 1 | `pal3/src/free_functions.cpp` |
| 263 | `?nullsub_16@@YAXXZ` | 1 | `pal3/src/free_functions.cpp` |
| 264 | `?sub_4C9320@@YAHZZ` | 1 | `pal3/src/free_functions.cpp` |
| 265 | `?sub_4C90C0@@YAHZZ` | 1 | `pal3/src/free_functions.cpp` |
| 266 | `?DestroyScreenEffectSingleton@@YAXXZ` | 1 | `pal3/src/free_functions.cpp` |
| 267 | `?DirectInput8Create@@YAHZZ` | 1 | `pal3/src/free_functions.cpp` |
| 268 | `?EnumJoystick@@YGHXZ` | 1 | `pal3/src/free_functions.cpp` |
| 269 | `?sub_404380@@YAHZZ` | 1 | `pal3/src/free_functions.cpp` |
| 270 | `?sub_404350@@YAHZZ` | 1 | `pal3/src/free_functions.cpp` |
| 271 | `?StrCopyRange@@YGPADPAD00@Z` | 1 | `pal3/src/free_functions.cpp` |
| 272 | `?ClearInactiveRoles@@YAPAVScene@@XZ` | 1 | `pal3/src/free_functions.cpp` |
| 273 | `?LogMessage@@YAPAU_iobuf@@PADZZ` | 1 | `pal3/src/free_functions.cpp` |
| 274 | `?Load@@YA_NPBD@Z` | 1 | `pal3/src/free_functions.cpp` |
| 275 | `?LoadShadowTexture@UIManager@@QAEPAXXZ` | 1 | `pal3/src/UI/UIManager.cpp` |
| 276 | `?PAL3_LoadUICursor@@YIXH@Z` | 1 | `pal3/src/free_functions.cpp` |
| 277 | `?FileSysInit@@YAHZZ` | 1 | `pal3/src/free_functions.cpp` |
| 278 | `?InitLogFiles@@YAPAU_iobuf@@XZ` | 1 | `pal3/src/free_functions.cpp` |
| 279 | `?_CON_CloseScript@PalScriptMgr@@QAEHXZ` | 1 | `pal3/src/Script/PalScriptMgr.cpp` |
| 280 | `?NPCAnimUpdate@@YAHM@Z` | 1 | `pal3/src/free_functions.cpp` |
| 281 | `?MiniGame3Update@@YGHM@Z` | 1 | `pal3/src/free_functions.cpp` |
| 282 | `?MiniGame2Update@@YAXM@Z` | 1 | `pal3/src/free_functions.cpp` |
| 283 | `?MiniGame1Update@@YGHN@Z` | 1 | `pal3/src/free_functions.cpp` |
| 284 | `?IfHaveScript@PalScriptMgr@@QAEXXZ` | 1 | `pal3/src/Script/PalScriptMgr.cpp` |
| 285 | `?CombatEffectUpdate@@YGHN@Z` | 1 | `pal3/src/free_functions.cpp` |
| 286 | `?EffectUpdate@@YAXM@Z` | 1 | `pal3/src/free_functions.cpp` |
| 287 | `?ScriptUpdate@@YAPADH@Z` | 1 | `pal3/src/free_functions.cpp` |
| 288 | `?InputUpdate@@YGHM@Z` | 1 | `pal3/src/free_functions.cpp` |
| 289 | `?sub_44F4C0@@YAHZZ` | 1 | `pal3/src/free_functions.cpp` |
| 290 | `?Render@UIManager@@QAEXXZ` | 1 | `pal3/src/UI/UIManager.cpp` |
| 291 | `?FileSysDestory@@YAXXZ` | 1 | `pal3/src/free_functions.cpp` |
| 292 | `?WinProc@@YGHPAUHWND__@@IIJ@Z` | 1 | `pal3/src/free_functions.cpp` |
| 293 | `?ShowMessageBox@@YAHPBD0@Z` | 1 | `pal3/src/free_functions.cpp` |
| 294 | `?HandleGetItem@PalScriptMgr@@SAXH@Z` | 1 | `pal3/src/Script/PalScriptMgr.cpp` |
| 295 | `?InitPal3Singleton@@YAXXZ` | 1 | `pal3/src/free_functions.cpp` |
| 296 | `?sub_4C5CD0@@YAHZZ` | 1 | `pal3/src/free_functions.cpp` |
| 297 | `?sub_53D1D0@@YAHZZ` | 1 | `pal3/src/free_functions.cpp` |
| 298 | `?FindScriptEventByID@@YADH@Z` | 1 | `pal3/src/free_functions.cpp` |
| 299 | `?LoadYlfScript@PalScriptMgr@@QAEPAHXZ` | 1 | `pal3/src/Script/PalScriptMgr.cpp` |
| 300 | `?InitControlBlock@PalScriptMgr@@QAEHXZ` | 1 | `pal3/src/Script/PalScriptMgr.cpp` |
| 301 | `?SortTripletsByField@@YAPAHPAH0H@Z` | 1 | `pal3/src/free_functions.cpp` |
| 302 | `?LoadFullConfig@CCBStage@@QAEHXZ` | 1 | `pal3/src/Combat/CCBStage.cpp` |
| 303 | `?CCBStageScene_Update@@YADXZ` | 1 | `pal3/src/free_functions.cpp` |
| 304 | `?InitUIByName@CCBStage@@QAEXXZ` | 1 | `pal3/src/Combat/CCBStage.cpp` |
| 305 | `?Update@CCBStageCam@@QAEHPAUHWND__@@@Z` | 1 | `pal3/src/Combat/CCBStageCam.cpp` |
| 306 | `?StoreCurrentView@CCBStageCam@@QAEHPAUHWND__@@IIJ@Z` | 1 | `pal3/src/Combat/CCBStageCam.cpp` |
| 307 | `?CloseDialog@@YAHPAUHWND__@@IIJ@Z` | 1 | `pal3/src/free_functions.cpp` |
| 308 | `?sub_4CE030@@YAHZZ` | 1 | `pal3/src/free_functions.cpp` |
| 309 | `?GetEditBoxText@@YAPADPAUHWND__@@@Z` | 1 | `pal3/src/free_functions.cpp` |
| 310 | `?dword_5D8C0C@@3HA` | 1 | `pal3/src/free_functions.cpp` |
| 311 | `?dword_5D8C14@@3HA` | 1 | `pal3/src/free_functions.cpp` |
| 312 | `?aUiCombatContro_33@@3PADA` | 1 | `pal3/src/free_functions.cpp` |
| 313 | `?aUiCombatContro_7_0@@3PADA` | 1 | `pal3/src/free_functions.cpp` |
| 314 | `?aUiCombatContro_6_0@@3PADA` | 1 | `pal3/src/free_functions.cpp` |
| 315 | `?aUiCombatContro_5_0@@3PADA` | 1 | `pal3/src/free_functions.cpp` |
| 316 | `?aUiCombatContro_4_0@@3PADA` | 1 | `pal3/src/free_functions.cpp` |
| 317 | `?aUiCombatContro_3_0@@3PADA` | 1 | `pal3/src/free_functions.cpp` |
| 318 | `?aUiCombatContro_2_0@@3PADA` | 1 | `pal3/src/free_functions.cpp` |
| 319 | `?aUiCombatContro_1_0@@3PADA` | 1 | `pal3/src/free_functions.cpp` |
| 320 | `?aUiCombatContro_0_0@@3PADA` | 1 | `pal3/src/free_functions.cpp` |
| 321 | `?aUiCombatContro_8_0@@3PADA` | 1 | `pal3/src/free_functions.cpp` |
| 322 | `?aUiCombatContro@@3PADA` | 1 | `pal3/src/free_functions.cpp` |
| 323 | `?sub_44A2E0@@YAXPAVCCBRoleState@@@Z` | 1 | `pal3/src/free_functions.cpp` |
| 324 | `?sub_44A3D0@@YAHPAVCCBRoleState@@@Z` | 1 | `pal3/src/free_functions.cpp` |
| 325 | `?dword_5D4D44@@3HA` | 1 | `pal3/src/free_functions.cpp` |
| 326 | `?dword_5D4D58@@3HA` | 1 | `pal3/src/free_functions.cpp` |
| 327 | `?dword_5D4D70@@3HA` | 1 | `pal3/src/free_functions.cpp` |
| 328 | `?dword_5D4D88@@3HA` | 1 | `pal3/src/free_functions.cpp` |
| 329 | `?dword_5D4D94@@3HA` | 1 | `pal3/src/free_functions.cpp` |
| 330 | `?dword_5D4DA0@@3HA` | 1 | `pal3/src/free_functions.cpp` |
| 331 | `?aDatascriptCbca@@3PADA` | 1 | `pal3/src/free_functions.cpp` |
| 332 | `?UpdateNPCAnimations@UIBigMap@@QAEHHH@Z` | 1 | `pal3/src/Misc/UIBigMap.cpp` |
| 333 | `?sub_4B70C0@@YAHZZ` | 1 | `pal3/src/free_functions.cpp` |
| 334 | `?sub_4B7220@@YAHZZ` | 1 | `pal3/src/free_functions.cpp` |
| 335 | `?LoadMainUITexture@@YAHH@Z` | 1 | `pal3/src/free_functions.cpp` |
| 336 | `?ReleaseResource@StateUI@@QAEHXZ` | 1 | `pal3/src/UI/StateUI.cpp` |
| 337 | `?CategorizeRoles@StateUI@@QAEHXZ` | 1 | `pal3/src/UI/StateUI.cpp` |
| 338 | `?nullsub_69@@YAXXZ` | 1 | `pal3/src/free_functions.cpp` |
| 339 | `?nullsub_70@@YAXXZ` | 1 | `pal3/src/free_functions.cpp` |
| 340 | `?accessor_00452550@@YAHXZ` | 1 | `pal3/src/free_functions.cpp` |
| 341 | `?sub_4BACA0@@YAHZZ` | 1 | `pal3/src/free_functions.cpp` |
| 342 | `?sub_4BA3D0@@YAHZZ` | 1 | `pal3/src/free_functions.cpp` |
| 343 | `?sub_4BA270@@YAHZZ` | 1 | `pal3/src/free_functions.cpp` |
| 344 | `?sub_4BA150@@YAHZZ` | 1 | `pal3/src/free_functions.cpp` |
| 345 | `?sub_4BA770@@YAHZZ` | 1 | `pal3/src/free_functions.cpp` |
| 346 | `?sub_434760@@YAHZZ` | 1 | `pal3/src/free_functions.cpp` |
| 347 | `?Initialize_06A0@@YAXPAD@Z` | 1 | `pal3/src/free_functions.cpp` |
| 348 | `?SetSelectedTab@StateUI@@QAEHE@Z` | 1 | `pal3/src/UI/StateUI.cpp` |
| 349 | `?SetSelectedTab@UIBigMap@@QAEHE@Z` | 1 | `pal3/src/Misc/UIBigMap.cpp` |
| 350 | `?SelectTab1@StateUI@@QAEHE@Z` | 1 | `pal3/src/UI/StateUI.cpp` |
| 351 | `?SelectXJTMTab1@StateUI@@QAEHE@Z` | 1 | `pal3/src/UI/StateUI.cpp` |
| 352 | `?ForwardToBigMap@StateUI@@QAEHD@Z` | 1 | `pal3/src/UI/StateUI.cpp` |
| 353 | `?SelectSubTab1@StateUI@@QAEHE@Z` | 1 | `pal3/src/UI/StateUI.cpp` |
| 354 | `?SelectTab2@StateUI@@QAEHE@Z` | 1 | `pal3/src/UI/StateUI.cpp` |
| 355 | `?SelectXJTMTab2@StateUI@@QAEHE@Z` | 1 | `pal3/src/UI/StateUI.cpp` |
| 356 | `?SelectBigMapTab2@StateUI@@QAEHD@Z` | 1 | `pal3/src/UI/StateUI.cpp` |
| 357 | `?SelectSubTab2@StateUI@@QAEHE@Z` | 1 | `pal3/src/UI/StateUI.cpp` |
| 358 | `?sub_4A4820@@YAXPAX@Z` | 1 | `pal3/src/free_functions.cpp` |
| 359 | `?LoadGameFrmRenderTarget@@YAHH@Z` | 1 | `pal3/src/free_functions.cpp` |
| 360 | `?sub_420250@@YAHZZ` | 1 | `pal3/src/free_functions.cpp` |
| 361 | `?CreateDigitPair@@YAXHPAPAVUIWnd@@0PBDD@Z` | 1 | `pal3/src/free_functions.cpp` |
| 362 | `?sub_4A6730@@YAPAVCCCTData@@PAV1@@Z` | 1 | `pal3/src/free_functions.cpp` |
| 363 | `?sub_4A67B0@@YAXPAVCCCTData@@@Z` | 1 | `pal3/src/free_functions.cpp` |
| 364 | `?Init@CCBStage@@QAEXH@Z` | 1 | `pal3/src/Combat/CCBStage.cpp` |
| 365 | `?UIPushButton_SetParam@@YAHH@Z` | 1 | `pal3/src/free_functions.cpp` |
| 366 | `?sub_4B7AF0@@YAHZZ` | 1 | `pal3/src/free_functions.cpp` |
| 367 | `?nullsub_74@@YAXXZ` | 1 | `pal3/src/free_functions.cpp` |
| 368 | `?LoadRoleData@@YGXPAHH@Z` | 1 | `pal3/src/free_functions.cpp` |
| 369 | `?gbFont_RenderString@@YAHXZ` | 1 | `pal3/src/free_functions.cpp` |
| 370 | `?DestroyFrames@UIBigMap@@QAEXXZ` | 1 | `pal3/src/Misc/UIBigMap.cpp` |
| 371 | `?ProjectWorldToScreen@@YAHXZ` | 1 | `pal3/src/free_functions.cpp` |
| 372 | `?GetCurrentNode@@YAPADPAD@Z` | 1 | `pal3/src/free_functions.cpp` |
| 373 | `?sub_523DC0@@YAHZZ` | 1 | `pal3/src/free_functions.cpp` |
| 374 | `?sub_523E10@@YAHZZ` | 1 | `pal3/src/free_functions.cpp` |
| 375 | `?sub_523D70@@YAHZZ` | 1 | `pal3/src/free_functions.cpp` |
| 376 | `?sub_523D20@@YAHZZ` | 1 | `pal3/src/free_functions.cpp` |
| 377 | `?sub_523CD0@@YAHZZ` | 1 | `pal3/src/free_functions.cpp` |
| 378 | `?ShowSlotPage3@CCBStage@@QAEDHE@Z` | 1 | `pal3/src/Combat/CCBStage.cpp` |
| 379 | `?ShowSlotPage4@CCBStage@@QAEDHE@Z` | 1 | `pal3/src/Combat/CCBStage.cpp` |
| 380 | `?ShowSlotPage2@CCBStage@@QAEDHE@Z` | 1 | `pal3/src/Combat/CCBStage.cpp` |
| 381 | `?ShowSlotPage1@CCBStage@@QAEDHE@Z` | 1 | `pal3/src/Combat/CCBStage.cpp` |
| 382 | `?ShowSlotPage0@CCBStage@@QAEDHE@Z` | 1 | `pal3/src/Combat/CCBStage.cpp` |
| 383 | `?SyncState@@YAHXZ` | 1 | `pal3/src/free_functions.cpp` |
| 384 | `?sub_454830@@YAHH@Z` | 1 | `pal3/src/free_functions.cpp` |
| 385 | `?sub_456C20@@YAHPAVUIListBox@@H@Z` | 1 | `pal3/src/free_functions.cpp` |
| 386 | `?SetViewParams@UIBigMap@@QAEHHH@Z` | 1 | `pal3/src/Misc/UIBigMap.cpp` |
| 387 | `?SaveData@StateUI@@QAEHXZ` | 1 | `pal3/src/UI/StateUI.cpp` |
| 388 | `?RandomizePositions@CCBStage@@QAEHXZ` | 1 | `pal3/src/Combat/CCBStage.cpp` |
| 389 | `?HandleDllEntryUITitle@@YGHHHH@Z` | 1 | `pal3/src/free_functions.cpp` |
| 390 | `?CopyRoleData@@YAXHH@Z` | 1 | `pal3/src/free_functions.cpp` |
| 391 | `?TextureInfoFormatException@@YAPADPADPBD11H@Z` | 1 | `pal3/src/free_functions.cpp` |
| 392 | `?CleanupScript@CCBStage@@QAEXXZ` | 1 | `pal3/src/Combat/CCBStage.cpp` |
| 393 | `?Initialize_8190@@YA_NPADKZZ` | 1 | `pal3/src/free_functions.cpp` |
| 394 | `?ZeroInitPair@@YAPAXXZ` | 1 | `pal3/src/free_functions.cpp` |
| 395 | `?CalcAngleBetweenVectors@@YAOHHHHMM@Z` | 1 | `pal3/src/free_functions.cpp` |
| 396 | `?RefreshSoundListBox@@YAXXZ` | 1 | `pal3/src/free_functions.cpp` |
| 397 | `?CheckUIVisible@@YA_NH@Z` | 1 | `pal3/src/free_functions.cpp` |
| 398 | `?Method_EDD0@@YGHH@Z` | 1 | `pal3/src/free_functions.cpp` |
| 399 | `?sub_4B8570@@YAHZZ` | 1 | `pal3/src/free_functions.cpp` |
| 400 | `?RandLerpF@@YANMM@Z` | 1 | `pal3/src/free_functions.cpp` |
| 401 | `?sub_4B8290@@YAHZZ` | 1 | `pal3/src/free_functions.cpp` |
| 402 | `?sub_4B8300@@YAHZZ` | 1 | `pal3/src/free_functions.cpp` |
| 403 | `?SetCaption@MainPropUI@@QAEXHHH@Z` | 1 | `pal3/src/Misc/MainPropUI.cpp` |
| 404 | `?sub_5427A5@@YAHZZ` | 1 | `pal3/src/free_functions.cpp` |
| 405 | `?sub_543C42@@YAHZZ` | 1 | `pal3/src/free_functions.cpp` |
| 406 | `?PushBackAllTask@CCBStage@@QAENXZ` | 1 | `pal3/src/Combat/CCBStage.cpp` |
| 407 | `?nullsub_12@@YAXXZ` | 1 | `pal3/src/free_functions.cpp` |
| 408 | `?nullsub_13@@YAXXZ` | 1 | `pal3/src/free_functions.cpp` |
| 409 | `?ClearBadPushTask@CCBStage@@QAEXM@Z` | 1 | `pal3/src/Combat/CCBStage.cpp` |
| 410 | `?SetParam@CCBStage@@QAEXHD@Z` | 1 | `pal3/src/Combat/CCBStage.cpp` |
| 411 | `?nullsub_14@@YAXXZ` | 1 | `pal3/src/free_functions.cpp` |
| 412 | `?nullsub_15@@YAXXZ` | 1 | `pal3/src/free_functions.cpp` |
| 413 | `?InitRenderTarget3Singleton@@YAXXZ` | 1 | `pal3/src/free_functions.cpp` |
| 414 | `?sub_53F570@@YAHZZ` | 1 | `pal3/src/free_functions.cpp` |
| 415 | `?IsWithinBoundRadius@@YA_NPAVActor@@@Z` | 1 | `pal3/src/free_functions.cpp` |
| 416 | `?SetBounds@UIBigMap@@QAEHHHH@Z` | 1 | `pal3/src/Misc/UIBigMap.cpp` |
| 417 | `?nullsub_71@@YAXXZ` | 1 | `pal3/src/free_functions.cpp` |
| 418 | `?nullsub_72@@YAXXZ` | 1 | `pal3/src/free_functions.cpp` |
| 419 | `?PtrVec_InsertN_0@@YAPADPAXIPBX@Z` | 1 | `pal3/src/free_functions.cpp` |
| 420 | `?SetElementVisible@UIBigMap@@QAEXU_iobuf@@0@Z` | 1 | `pal3/src/Misc/UIBigMap.cpp` |
| 421 | `?PtrVec_InsertN_elem@@YAPADPAXIPBD@Z` | 1 | `pal3/src/free_functions.cpp` |
| 422 | `?ActVecUninitCopy@@YAPAPADHPAI0PAPAD@Z` | 1 | `pal3/src/free_functions.cpp` |
| 423 | `?ClearModelFlag@@YAPADPAD@Z` | 1 | `pal3/src/free_functions.cpp` |
| 424 | `?LoadGameState@@YAPAHPAU_iobuf@@@Z` | 1 | `pal3/src/free_functions.cpp` |
| 425 | `?sub_407790@@YAHZZ` | 1 | `pal3/src/free_functions.cpp` |
| 426 | `?CheckDirectoryExists@@YAHPBD@Z` | 1 | `pal3/src/free_functions.cpp` |
| 427 | `?LoadAudioFromFile@@YAHPAKPAU_iobuf@@0@Z` | 1 | `pal3/src/free_functions.cpp` |
| 428 | `?SaveGameState@@YAXPAU_iobuf@@@Z` | 1 | `pal3/src/free_functions.cpp` |
| 429 | `?PtrVec_Insert_word@@YAPAGPAXIPBG@Z` | 1 | `pal3/src/free_functions.cpp` |
| 430 | `?PtrVec_InsertN@@YAPADPAXIPBD@Z` | 1 | `pal3/src/free_functions.cpp` |
| 431 | `?IsInputBlocked@PalScriptMgr@@QAE_NXZ` | 1 | `pal3/src/Script/PalScriptMgr.cpp` |
| 432 | `?ActVecReallocate@@YAPADHPAD00H@Z` | 1 | `pal3/src/free_functions.cpp` |
| 433 | `?Vec_InsertEntry@@YAPAHPAHPBH@Z` | 1 | `pal3/src/free_functions.cpp` |
| 434 | `?sub_4B7020@@YAHZZ` | 1 | `pal3/src/free_functions.cpp` |
| 435 | `?sub_401070@@YAHZZ` | 1 | `pal3/src/free_functions.cpp` |
| 436 | `?nullsub_4@@YAXXZ` | 1 | `pal3/src/free_functions.cpp` |
| 437 | `?nullsub_5@@YAXXZ` | 1 | `pal3/src/free_functions.cpp` |
| 438 | `?sub_4080F0@@YAHZZ` | 1 | `pal3/src/free_functions.cpp` |
| 439 | `?Vec3Cross@@YAPAUgbVec3D@@PAU1@00@Z` | 1 | `pal3/src/free_functions.cpp` |
| 440 | `?sub_408010@@YAHZZ` | 1 | `pal3/src/free_functions.cpp` |
| 441 | `?sub_407EC0@@YAHZZ` | 1 | `pal3/src/free_functions.cpp` |
| 442 | `?nullsub_6@@YAXXZ` | 1 | `pal3/src/free_functions.cpp` |
| 443 | `?SetActionByName@@YAXPBD00@Z` | 1 | `pal3/src/free_functions.cpp` |
| 444 | `?CheckTileScript@PalScriptMgr@@QAEHPAXMD@Z` | 1 | `pal3/src/Script/PalScriptMgr.cpp` |
| 445 | `?sub_420380@@YAHZZ` | 1 | `pal3/src/free_functions.cpp` |
| 446 | `?sub_4202A0@@YAHPAVRoleSystem@@@Z` | 1 | `pal3/src/free_functions.cpp` |
| 447 | `?sub_4202F0@@YAHPAVRoleSystem@@@Z` | 1 | `pal3/src/free_functions.cpp` |
| 448 | `?sub_4204B0@@YAHZZ` | 1 | `pal3/src/free_functions.cpp` |
| 449 | `?CheckTileCollision@PalScriptMgr@@QAEHPAHHPAUgbVec3D@@@Z` | 1 | `pal3/src/Script/PalScriptMgr.cpp` |
| 450 | `?LoadSceneGeometry@PalScriptMgr@@QAEPAVgbVFileSystem@@D@Z` | 1 | `pal3/src/Script/PalScriptMgr.cpp` |
| 451 | `?GetString@ScriptVM@@QAEPADXZ` | 1 | `pal3/src/Misc/ScriptVM.cpp` |
| 452 | `?HandleDllEntryRoleSystem@@YGHHHH@Z` | 1 | `pal3/src/free_functions.cpp` |
| 453 | `?AnimUpdate@@YAHXZ` | 1 | `pal3/src/free_functions.cpp` |
| 454 | `?CreateCoverTemplate@MainPropUI@@QAEHXZ` | 1 | `pal3/src/Misc/MainPropUI.cpp` |
| 455 | `?sub_41F8C0@@YAHZZ` | 1 | `pal3/src/free_functions.cpp` |
| 456 | `?sub_426EB0@@YAHZZ` | 1 | `pal3/src/free_functions.cpp` |
| 457 | `?sub_4533F0@@YAHPAVCCCTData@@H@Z` | 1 | `pal3/src/free_functions.cpp` |
| 458 | `?Find@CCBStage@@QAEHD@Z` | 1 | `pal3/src/Combat/CCBStage.cpp` |
| 459 | `?FreeScriptInstance@@YAXPAH@Z` | 1 | `pal3/src/free_functions.cpp` |
| 460 | `?ClearAllCamObj@@YAXXZ` | 1 | `pal3/src/free_functions.cpp` |
| 461 | `?LoadScriptFile@@YAHPBD@Z` | 1 | `pal3/src/free_functions.cpp` |
| 462 | `?NotifyEvent@PalScriptMgr@@SAXXZ` | 1 | `pal3/src/Script/PalScriptMgr.cpp` |
| 463 | `?GetSceneObject@@YAPAXG@Z` | 1 | `pal3/src/free_functions.cpp` |
| 464 | `?ConvertDirection@@YAHH@Z` | 1 | `pal3/src/free_functions.cpp` |
| 465 | `?ProcessGameMode@@YAXHH@Z` | 1 | `pal3/src/free_functions.cpp` |
| 466 | `?_CON_State@PalScriptMgr@@SAHH@Z` | 1 | `pal3/src/Script/PalScriptMgr.cpp` |
| 467 | `?MovePartyFollowers@@YAPADPAD@Z` | 1 | `pal3/src/free_functions.cpp` |
| 468 | `?RestorePartyFollowMode@@YAXH@Z` | 1 | `pal3/src/free_functions.cpp` |
| 469 | `?SetupPartyFormation@@YADH@Z` | 1 | `pal3/src/free_functions.cpp` |
| 470 | `?SetupPartyFormationWide@@YADH@Z` | 1 | `pal3/src/free_functions.cpp` |
| 471 | `?GetObjectByID@ScriptVM@@SAHH@Z` | 1 | `pal3/src/Misc/ScriptVM.cpp` |
| 472 | `?InitVtable@PalScriptMgr@@QAEXH@Z` | 1 | `pal3/src/Script/PalScriptMgr.cpp` |
| 473 | `?sub_53D2F0@@YAHZZ` | 1 | `pal3/src/free_functions.cpp` |
| 474 | `?SetUIWndFlag@@YGEE@Z` | 1 | `pal3/src/free_functions.cpp` |
| 475 | `?UpdateLoadProgress@PalScriptMgr@@SAPAXXZ` | 1 | `pal3/src/Script/PalScriptMgr.cpp` |
| 476 | `?AddNPCToPartySlot@@YAPAHHH@Z` | 1 | `pal3/src/free_functions.cpp` |
| 477 | `?AddMoney@@YAXH@Z` | 1 | `pal3/src/free_functions.cpp` |
| 478 | `?ExecuteOpcode@PalScriptMgr@@QAEHXZ` | 1 | `pal3/src/Script/PalScriptMgr.cpp` |
| 479 | `?ExecuteOpcode@ScriptVM@@QAEHPAXEHH@Z` | 1 | `pal3/src/Misc/ScriptVM.cpp` |
| 480 | `?GetRolePosition@ScriptVM@@QAEHE@Z` | 1 | `pal3/src/Misc/ScriptVM.cpp` |
| 481 | `?OnAnimFinish@PalScriptMgr@@QAEXXZ` | 1 | `pal3/src/Script/PalScriptMgr.cpp` |
| 482 | `?SetGameSwitch@@YAXH@Z` | 1 | `pal3/src/free_functions.cpp` |
| 483 | `?FindOpcodeByName@@YAHPAD@Z` | 1 | `pal3/src/free_functions.cpp` |
| 484 | `?SetRoleLevelAndRefresh@@YAPADHH@Z` | 1 | `pal3/src/free_functions.cpp` |
| 485 | `?UpdateScriptRoles@PalScriptMgr@@QAENNHH@Z` | 1 | `pal3/src/Script/PalScriptMgr.cpp` |
| 486 | `?UpdateElement@UIBigMap@@QAEXHH@Z` | 1 | `pal3/src/Misc/UIBigMap.cpp` |
| 487 | `?CalcBarWidth@MainPropUI@@QAEHHM@Z` | 1 | `pal3/src/Misc/MainPropUI.cpp` |
| 488 | `?InitNPCs@MainPropUI@@QAEPAHHHH@Z` | 1 | `pal3/src/Misc/MainPropUI.cpp` |
| 489 | `?ShowPage@StateUI@@QAEHXZ` | 1 | `pal3/src/UI/StateUI.cpp` |
| 490 | `?ProcessTree@@YAHHH@Z` | 1 | `pal3/src/free_functions.cpp` |
| 491 | `?sub_4AB6B0@@YAHPAVEquipUI@@H@Z` | 1 | `pal3/src/free_functions.cpp` |
| 492 | `?CreateSceneEntities@@YAXH@Z` | 1 | `pal3/src/free_functions.cpp` |
| 493 | `?CreatePreviewScene@StateUI@@QAEXPAVRoleStatePanel@@@Z` | 1 | `pal3/src/UI/StateUI.cpp` |
| 494 | `??0MainPropUI@@QAE@XZ` | 1 | `pal3/src/Misc/MainPropUI.cpp` |
| 495 | `??0StateUI@@QAE@XZ` | 1 | `pal3/src/UI/StateUI.cpp` |
| 496 | `?FindChild@StateUI@@QAEPAVUIWnd@@H@Z` | 1 | `pal3/src/UI/StateUI.cpp` |
| 497 | `?GetChildPtr@StateUI@@QAEPAVUIWnd@@H@Z` | 1 | `pal3/src/UI/StateUI.cpp` |
| 498 | `?UpdateRoleTooltip@StateUI@@QAEXH@Z` | 1 | `pal3/src/UI/StateUI.cpp` |
| 499 | `?UpdateScrollBars@StateUI@@QAEXXZ` | 1 | `pal3/src/UI/StateUI.cpp` |
| 500 | `?ProcessChildItem@UIBigMap@@QAEHHPAH@Z` | 1 | `pal3/src/Misc/UIBigMap.cpp` |
| 501 | `?InitUI@UIBigMap@@QAEHHH@Z` | 1 | `pal3/src/Misc/UIBigMap.cpp` |
| 502 | `?sub_46F390@@YAHPAVCCBRoleState@@E@Z` | 1 | `pal3/src/free_functions.cpp` |
| 503 | `?sub_429A90@@YAHZZ` | 1 | `pal3/src/free_functions.cpp` |
| 504 | `?UIDestorySystem@@YAXZZ` | 1 | `pal3/src/free_functions.cpp` |
| 505 | `?SetScrollRange@UIBigMap@@QAEHHH@Z` | 1 | `pal3/src/Misc/UIBigMap.cpp` |
| 506 | `?InitUIQuadManagerSingleton@@YAXXZ` | 1 | `pal3/src/free_functions.cpp` |
| 507 | `?sub_541470@@YAHZZ` | 1 | `pal3/src/free_functions.cpp` |
| 508 | `?sub_4019F0@@YAHZZ` | 1 | `pal3/src/free_functions.cpp` |
| 509 | `?UpdateAttributeDisplay@StateUI@@QAEXHPADM@Z` | 1 | `pal3/src/UI/StateUI.cpp` |

## 附录 B：B 桶 48 条逐条 VA + 指令原文

> `UITitle_BBTY::_nearby_452570` 是最短体（3 条有效指令 + ret），按实际列 4 条，不凑 5 条。

**B1. `UIWnd::UIWnd` @ `0x004D4A28`（23 引用）**

```
004d4a28: d95c2410     fstp dword ptr [esp + 0x10]
004d4a2c: 7e75         jle 0x4d4aa3
004d4a2e: 8b54241c     mov edx, dword ptr [esp + 0x1c]
004d4a32: 55           push ebp
004d4a33: 56           push esi
```

**B2. `UICursor::Update` @ `0x00535120`（19 引用）**

```
00535120: 6aff         push -1
00535122: 68428a5600   push 0x568a42
00535127: 64a100000000 mov eax, dword ptr fs:[0]
0053512d: 50           push eax
0053512e: 64892500000000 mov dword ptr fs:[0], esp
```

**B3. `PalScriptWaitObj::~PalScriptWaitObj` @ `0x0044DEF0`（5 引用）**

```
0044def2: b801000000   mov eax, 1
0044def7: 5f           pop edi
0044def8: 5e           pop esi
0044def9: 5b           pop ebx
0044defa: 83c408       add esp, 8
```

**B4. `UIFrameWnd::BBB0` @ `0x0043bbb0`（5 引用）**

```
0043bbb0: c701b8ac5600 mov dword ptr [ecx], 0x56acb8
0043bbb6: e9859f0000   jmp 0x445b40
0043bbbb: 90           nop 
0043bbbc: 90           nop 
0043bbbd: 90           nop 
```

**B5. `UIListBox::Create` @ `0x0043f560`（5 引用）**

```
0043f560: 8b81b0010000 mov eax, dword ptr [ecx + 0x1b0]
0043f566: 85c0         test eax, eax
0043f568: 7e14         jle 0x43f57e
0043f56a: 8b9160040000 mov edx, dword ptr [ecx + 0x460]
0043f570: 83faff       cmp edx, -1
```

**B6. `UIScene::Create` @ `0x0043b060`（4 引用）**

```
0043b060: 64a100000000 mov eax, dword ptr fs:[0]
0043b066: 6aff         push -1
0043b068: 684bfc5500   push 0x55fc4b
0043b06d: 50           push eax
0043b06e: 64892500000000 mov dword ptr fs:[0], esp
```

**B7. `UIScene::Update` @ `0x00532d60`（4 引用）**

```
00532d60: 8a5168       mov dl, byte ptr [ecx + 0x68]
00532d63: 8a4169       mov al, byte ptr [ecx + 0x69]
00532d66: 3ac2         cmp al, dl
00532d68: 743f         je 0x532da9
00532d6a: 8bc2         mov eax, edx
```

**B8. `UIButton::UIButton` @ `0x004B74C4`（3 引用）**

```
004b74c4: f3ab         rep stosd dword ptr es:[edi], eax
004b74c6: 89565c       mov dword ptr [esi + 0x5c], edx
004b74c9: 895660       mov dword ptr [esi + 0x60], edx
004b74cc: 8996f0000000 mov dword ptr [esi + 0xf0], edx
004b74d2: 8996ec000000 mov dword ptr [esi + 0xec], edx
```

**B9. `UISceneMap::UISceneMap` @ `0x004ED894`（2 引用）**

```
004ed894: c70601000000 mov dword ptr [esi], 1
004ed89a: e8415c0000   call 0x4f34e0
004ed89f: 8b06         mov eax, dword ptr [esi]
004ed8a1: 8907         mov dword ptr [edi], eax
004ed8a3: 81c780050000 add edi, 0x580
```

**B10. `CEffgbParticle::Update` @ `0x004c8bf0`（2 引用）**

```
004c8bf0: 83ec08       sub esp, 8
004c8bf3: d944240c     fld dword ptr [esp + 0xc]
004c8bf7: 56           push esi
004c8bf8: 57           push edi
004c8bf9: 8bf9         mov edi, ecx
```

**B11. `EquipUI::EquipUI` @ `0x00507824`（1 引用）**

```
00507824: 0000         add byte ptr [eax], al
00507826: c744244400000000 mov dword ptr [esp + 0x44], 0
0050782e: c744244000000000 mov dword ptr [esp + 0x40], 0
00507836: c744244c0000803f mov dword ptr [esp + 0x4c], 0x3f800000
0050783e: dec9         fmulp st(1)
```

**B12. `JusticeBookUI::JusticeBookUI` @ `0x005407B4`（1 引用）**

```
005407b4: 3bc2         cmp eax, edx
005407b6: c744242c00000000 mov dword ptr [esp + 0x2c], 0
005407be: 894c2430     mov dword ptr [esp + 0x30], ecx
005407c2: 742a         je 0x5407ee
005407c4: 8b8818040000 mov ecx, dword ptr [eax + 0x418]
```

**B13. `UICoverFrm::UICoverFrm` @ `0x004DD004`（1 引用）**

```
004dd004: 10538b       adc byte ptr [ebx - 0x75], dl
004dd007: 88640400     mov byte ptr [esp + eax], ah
004dd00b: 008b11ff128b add byte ptr [ebx - 0x74ed00ef], cl
004dd011: 45           inc ebp
004dd012: 6853c1e006   push 0x6e0c153
```

**B14. `UILoadingFrm::UILoadingFrm` @ `0x004E99D4`（1 引用）**

```
004e99d4: d38b85841f00 ror dword ptr [ebx + 0x1f8485], cl
004e99da: 00c7         add bh, al
004e99dc: 44           inc esp
004e99dd: 2418         and al, 0x18
004e99df: 0100         add dword ptr [eax], eax
```

**B15. `UISceneFrm::UISceneFrm` @ `0x004ED514`（1 引用）**

```
004ed514: 0200         add al, byte ptr [eax]
004ed516: 00894dbc8b96 add byte ptr [ecx - 0x697443b3], cl
004ed51c: 90           nop 
004ed51d: 0200         add al, byte ptr [eax]
004ed51f: 008955c08b86 add byte ptr [ecx - 0x79743fab], cl
```

**B16. `UITitle_ArcSave::UITitle_ArcSave` @ `0x004F0644`（1 引用）**

```
004f0644: 088b460c85c0 or byte ptr [ebx - 0x3f7af3ba], cl
004f064a: 7c31         jl 0x4f067d
004f064c: 83f80b       cmp eax, 0xb
004f064f: 7d2c         jge 0x4f067d
004f0651: 8d14c500000000 lea edx, [eax*8]
```

**B17. `RenderTarget3::~RenderTarget3` @ `0x004b6c80`（1 引用）**

```
004b6c80: 56           push esi
004b6c81: 8bf1         mov esi, ecx
004b6c83: e818000000   call 0x4b6ca0
004b6c88: f644240801   test byte ptr [esp + 8], 1
004b6c8d: 7409         je 0x4b6c98
```

**B18. `CCBFiveNimbusWindow::Create` @ `0x00439740`（1 引用）**

```
00439740: 6aff         push -1
00439742: 682bfb5500   push 0x55fb2b
00439747: 64a100000000 mov eax, dword ptr fs:[0]
0043974d: 50           push eax
0043974e: 64892500000000 mov dword ptr fs:[0], esp
```

**B19. `CCBUI::Create` @ `0x00517c10`（1 引用）**

```
00517c10: 83ec10       sub esp, 0x10
00517c13: 56           push esi
00517c14: 57           push edi
00517c15: 8bf9         mov edi, ecx
00517c17: 8db76c040000 lea esi, [edi + 0x46c]
```

**B20. `CCBUICtrl::Create` @ `0x0051b670`（1 引用）**

```
0051b670: 56           push esi
0051b671: 8bf1         mov esi, ecx
0051b673: e818000000   call 0x51b690
0051b678: f644240801   test byte ptr [esp + 8], 1
0051b67d: 7409         je 0x51b688
```

**B21. `MainEquipUI::Create` @ `0x0047ecb0`（1 引用）**

```
0047ecb0: 83ec44       sub esp, 0x44
0047ecb3: 53           push ebx
0047ecb4: 55           push ebp
0047ecb5: 56           push esi
0047ecb6: 8bf1         mov esi, ecx
```

**B22. `SaleUI::Create` @ `0x004623a0`（1 引用）**

```
004623a0: 81ec440d0000 sub esp, 0xd44
004623a6: 8b9424480d0000 mov edx, dword ptr [esp + 0xd48]
004623ad: 53           push ebx
004623ae: 55           push ebp
004623af: 56           push esi
```

**B23. `SceneObj::Create` @ `0x00536260`（1 引用）**

```
00536260: 6aff         push -1
00536262: 68008b5600   push 0x568b00
00536267: 64a100000000 mov eax, dword ptr fs:[0]
0053626d: 50           push eax
0053626e: 64892500000000 mov dword ptr fs:[0], esp
```

**B24. `TaskBookUI::Create` @ `0x00454ca0`（1 引用）**

```
00454ca0: 83ec40       sub esp, 0x40
00454ca3: 53           push ebx
00454ca4: 55           push ebp
00454ca5: 56           push esi
00454ca6: 8bf1         mov esi, ecx
```

**B25. `UI3DCtrl::Create` @ `0x0043d890`（1 引用）**

```
0043d890: 64a100000000 mov eax, dword ptr fs:[0]
0043d896: 6aff         push -1
0043d898: 68e8fc5500   push 0x55fce8
0043d89d: 8b54240c     mov edx, dword ptr [esp + 0xc]
0043d8a1: 50           push eax
```

**B26. `UIPushButton::Create` @ `0x004426b0`（1 引用）**

```
004426b0: 64a100000000 mov eax, dword ptr fs:[0]
004426b6: 6aff         push -1
004426b8: 68a8005600   push 0x5600a8
004426bd: 50           push eax
004426be: 64892500000000 mov dword ptr fs:[0], esp
```

**B27. `UIRoleSelectDialog::Create` @ `0x00451980`（1 引用）**

```
00451980: 83ec10       sub esp, 0x10
00451983: 8b44241c     mov eax, dword ptr [esp + 0x1c]
00451987: 53           push ebx
00451988: 56           push esi
00451989: 57           push edi
```

**B28. `UIScenePanel::Create` @ `0x0043b570`（1 引用）**

```
0043b570: 64a100000000 mov eax, dword ptr fs:[0]
0043b576: 6aff         push -1
0043b578: 6868fc5500   push 0x55fc68
0043b57d: 50           push eax
0043b57e: 8b442418     mov eax, dword ptr [esp + 0x18]
```

**B29. `UITitle_BBTY::Create` @ `0x00451e50`（1 引用）**

```
00451e50: 83ec20       sub esp, 0x20
00451e53: a1d0d6bf00   mov eax, dword ptr [0xbfd6d0]
00451e58: 53           push ebx
00451e59: 8944240c     mov dword ptr [esp + 0xc], eax
00451e5d: 55           push ebp
```

**B30. `gbBinkVideo::Create` @ `0x0053c440`（1 引用）**

```
0053c440: 8b442410     mov eax, dword ptr [esp + 0x10]
0053c444: 8b54240c     mov edx, dword ptr [esp + 0xc]
0053c448: 50           push eax
0053c449: 8b44240c     mov eax, dword ptr [esp + 0xc]
0053c44d: 52           push edx
```

**B31. `JusticeBookUI::HideAll` @ `0x0043de40`（1 引用）**

```
0043de40: 56           push esi
0043de41: 8bf1         mov esi, ecx
0043de43: 8b4e44       mov ecx, dword ptr [esi + 0x44]
0043de46: 85c9         test ecx, ecx
0043de48: 740d         je 0x43de57
```

**B32. `RenderTarget::InitChildPanels` @ `0x4867f0`（1 引用）**

```
004867f0: 6aff         push -1
004867f2: 6832345600   push 0x563432
004867f7: 64a100000000 mov eax, dword ptr fs:[0]
004867fd: 50           push eax
004867fe: 64892500000000 mov dword ptr fs:[0], esp
```

**B33. `TaskBookUI::Render` @ `0x005AED9B`（1 引用）**

```
005aed9b: 0000         add byte ptr [eax], al
005aed9d: 0000         add byte ptr [eax], al
005aed9f: 0000         add byte ptr [eax], al
005aeda1: 0000         add byte ptr [eax], al
005aeda3: 0000         add byte ptr [eax], al
```

**B34. `UILoadingFrm::Render` @ `0x004E9BDD`（1 引用）**

```
004e9bdd: 1f           pop ds
004e9bde: 0000         add byte ptr [eax], al
004e9be0: 83ec08       sub esp, 8
004e9be3: c744242003000000 mov dword ptr [esp + 0x20], 3
004e9beb: 8d04d6       lea eax, [esi + edx*8]
```

**B35. `UITitle_BBTY::Render` @ `0x004F200B`（1 引用）**

```
004f200b: 2454         and al, 0x54
004f200d: f3ab         rep stosd dword ptr es:[edi], eax
004f200f: 8b8c2484000000 mov ecx, dword ptr [esp + 0x84]
004f2016: 6a01         push 1
004f2018: 894c2460     mov dword ptr [esp + 0x60], ecx
```

**B36. `UITitle_YXXX::Render` @ `0x005001F9`（1 引用）**

```
005001f9: 8b4c9618     mov ecx, dword ptr [esi + edx*4 + 0x18]
005001fd: e8eea40000   call 0x50a6f0
00500202: 3c01         cmp al, 1
00500204: 7507         jne 0x50020d
00500206: c7451004000000 mov dword ptr [ebp + 0x10], 4
```

**B37. `CEffCylinder::Update` @ `0x004c45a0`（1 引用）**

```
004c45a0: 55           push ebp
004c45a1: 8bec         mov ebp, esp
004c45a3: 83ec10       sub esp, 0x10
004c45a6: d94508       fld dword ptr [ebp + 8]
004c45a9: 53           push ebx
```

**B38. `CEffExplosive::Update` @ `0x004c7150`（1 引用）**

```
004c7150: 55           push ebp
004c7151: 8bec         mov ebp, esp
004c7153: 83ec18       sub esp, 0x18
004c7156: d94508       fld dword ptr [ebp + 8]
004c7159: 53           push ebx
```

**B39. `CEffGrid::Update` @ `0x004c9ed0`（1 引用）**

```
004c9ed0: 55           push ebp
004c9ed1: 8bec         mov ebp, esp
004c9ed3: 83ec14       sub esp, 0x14
004c9ed6: d94508       fld dword ptr [ebp + 8]
004c9ed9: 53           push ebx
```

**B40. `CEffMeteor::Update` @ `0x004cbfc0`（1 引用）**

```
004cbfc0: 55           push ebp
004cbfc1: 8bec         mov ebp, esp
004cbfc3: 83ec10       sub esp, 0x10
004cbfc6: d94508       fld dword ptr [ebp + 8]
004cbfc9: 53           push ebx
```

**B41. `CEffModel::Update` @ `0x004d0bd0`（1 引用）**

```
004d0bd0: 56           push esi
004d0bd1: 8bf1         mov esi, ecx
004d0bd3: 8b461c       mov eax, dword ptr [esi + 0x1c]
004d0bd6: c70618fa5600 mov dword ptr [esi], 0x56fa18
004d0bdc: 85c0         test eax, eax
```

**B42. `CEffSParticle::Update` @ `0x004d4fc0`（1 引用）**

```
004d4fc0: 83ec08       sub esp, 8
004d4fc3: d944240c     fld dword ptr [esp + 0xc]
004d4fc7: d86110       fsub dword ptr [ecx + 0x10]
004d4fca: 53           push ebx
004d4fcb: 8b442410     mov eax, dword ptr [esp + 0x10]
```

**B43. `CEffShock::Update` @ `0x004d4570`（1 引用）**

```
004d4570: 56           push esi
004d4571: 8bf1         mov esi, ecx
004d4573: 57           push edi
004d4574: 8b461c       mov eax, dword ptr [esi + 0x1c]
004d4577: 8d0cc0       lea ecx, [eax + eax*8]
```

**B44. `SceneObj::Update` @ `0x00407b50`（1 引用）**

```
00407b50: 53           push ebx
00407b51: 56           push esi
00407b52: 57           push edi
00407b53: 8b7c2410     mov edi, dword ptr [esp + 0x10]
00407b57: 83fffd       cmp edi, -3
```

**B45. `UI3DCtrl::Update` @ `0x0052e8c0`（1 引用）**

```
0052e8c0: 8a8121010000 mov al, byte ptr [ecx + 0x121]
0052e8c6: 33d2         xor edx, edx
0052e8c8: 3ac2         cmp al, dl
0052e8ca: 7436         je 0x52e902
0052e8cc: d98108010000 fld dword ptr [ecx + 0x108]
```

**B46. `UICursor::Update` @ `0x00535120`（1 引用）**

```
00535120: 6aff         push -1
00535122: 68428a5600   push 0x568a42
00535127: 64a100000000 mov eax, dword ptr fs:[0]
0053512d: 50           push eax
0053512e: 64892500000000 mov dword ptr fs:[0], esp
```

**B47. `SceneObj::_init_4530c0` @ `0x4530c0`（1 引用）**

```
004530c0: 51           push ecx
004530c1: 53           push ebx
004530c2: 55           push ebp
004530c3: 56           push esi
004530c4: 8b742414     mov esi, dword ptr [esp + 0x14]
```

**B48. `UITitle_BBTY::_nearby_452570` @ `0x452570`（1 引用）**

```
00452570: d905b8b15600 fld dword ptr [0x56b1b8]
00452576: dcc0         fadd st(0), st(0)
00452578: d91db825dc00 fstp dword ptr [0xdc25b8]
0045257e: c3           ret 
0045257f: 90           nop 
```

