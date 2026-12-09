# 链接层 48 条「从未发射」五桶定谳（只读）

- 生成时间：2026-12-10；输入：`data/status/link_unresolved_attribution.json`（`bucket=never_emitted`，48 条，census 230 单元 / 859 unresolved）。
- 结论：**A 可回迁 29 / B 需补条目 11 / C 真无体 6 / D ICF 2 / unknown 0**（和 48）。
- A 桶 Top10 合计预期消 **10** 条 unresolved（每个符号 1 条）；A 的 29 条体**都已在生成树发射**，缺的只是「混淆符号 → 已发射体」的别名/重定向。

## 0. 口径

| 桶 | 判据 | 数量 |
|---|---|---|
| A_relocate（可回迁） | VA 有 PAL3 decomp 体且该 VA 已有方法/函数条目（现命名可能不同）⇒ 可回迁（别名/正名后接回发射） | 29 |
| B_need_entry（需补条目） | VA 有体（decomp）或首字节是函数序言，但注解/plan 无该 VA 条目 ⇒ 先补条目/重导 | 11 |
| C_no_body（真无体） | 无 decomp 且首字节在指令中间（VA 非函数起点）⇒ PAL3 侧无独立体/VA 需重导 | 6 |
| D_icf（ICF/重载同址） | 同一 VA 被 ≥2 个混淆符号引用 ⇒ 重载/ICF 同址 | 2 |
| unknown（证据不足） | 无 VA 或证据不足 | 0 |

## 1. A 桶 Top10（可回迁清单，每条附原文）

| # | VA | 符号 | refs | PAL3 体（decomp 文件名 → 体名） | 现 JSON 原文 | 已发射 file:line | 预计消 |
|---|---|---|---|---|---|---|---|
| 1 | `0x0043bbb0` | `?BBB0@UIFrameWnd@@QAEXXZ` | 5 | `UIFrameWnd_BBB0void_0043bbb0.json` → `UIFrameWnd::BBB0(void)` | structs/UIFrameWnd.json → `{"name": "BBB0"}` | `pal3/src/UI/UIWnd.cpp:229: UIFrameWnd::BBB0(` | 1 |
| 2 | `0x0043f560` | `?Create@UIListBox@@UAEHHPAUtagRECT@@PAVUIWnd@@@Z` | 5 | `UIListBox_CreateChildvoid_0043f560.json` → `UIListBox::CreateChild(void)` | structs/UIListBox.json → `{"name": "CreateChild"}` | `pal3/src/Render/RenderTarget.cpp:790: UIListBox::CreateChild(` | 1 |
| 3 | `0x0043b060` | `?Create@UIScene@@UAEHHPAUtagRECT@@PAVUIWnd@@@Z` | 4 | `UIScene_CreateTextureWidgetint_int_void_char_char_0043b060.json` → `UIScene::CreateTextureWidget(int,int,void *,char,char)` | structs/UIScene.json → `{"name": "CreateTextureWidget"}` | `pal3/src/UI/UIScene.cpp:401: UIScene::CreateTextureWidget(` | 1 |
| 4 | `0x00532d60` | `?Update@UIScene@@UAEHH@Z` | 4 | `UIScene_UpdateAlphavoid_00532d60.json` → `UIScene::UpdateAlpha(void)` | structs/UIScene.json → `{"name": "UpdateAlpha"}` | `pal3/src/UI/UIScene.cpp:2230: UIScene::UpdateAlpha(` | 1 |
| 5 | `0x004c8bf0` | `?Update@CEffgbParticle@@UAEHH@Z` | 2 | `CEffgbParticle_UpdateFramefloat_004c8bf0.json` → `CEffgbParticle::UpdateFrame(float)` | structs/CEffgbParticle.json → `{"name": "UpdateFrame"}` | `pal3/src/Effect/CEffgbParticle.cpp:285: CEffgbParticle::UpdateFrame(` | 1 |
| 6 | `0x00407b50` | `?Update@SceneObj@@UAEHH@Z` | 1 | `SceneObj_UpdateAutoDeleteuint_00407b50.json` → `SceneObj::UpdateAutoDelete(uint)` | structs/SceneObj.json → `{"name": "UpdateAutoDelete"}` | `pal3/src/GameBase/Config.cpp:239: SceneObj::UpdateAutoDelete(` | 1 |
| 7 | `0x00439740` | `?Create@CCBFiveNimbusWindow@@UAEHHPAUtagRECT@@PAVUIWnd@@@Z` | 1 | `CCBFiveNimbusWindow_CreateScriptAndCameraint_int_00439740.json` → `CCBFiveNimbusWindow::CreateScriptAndCamera(int,int)` | structs/CCBFiveNimbusWindow.json → `{"name": "CreateScriptAndCamera"}` | `pal3/src/free_functions.cpp:3946: CCBFiveNimbusWindow::CreateScriptAndCamera(` | 1 |
| 8 | `0x0043b570` | `?Create@UIScenePanel@@UAEHHPAUtagRECT@@PAVUIWnd@@@Z` | 1 | `UIScenePanel_CreateLabelWidgetint_int_void_int_char_0043b570.json` → `UIScenePanel::CreateLabelWidget(int,int,void *,int,char)` | structs/UIScenePanel.json → `{"name": "CreateLabelWidget"}` | `pal3/src/Misc/UIScenePanel.cpp:296: UIScenePanel::CreateLabelWidget(` | 1 |
| 9 | `0x0043d890` | `?Create@UI3DCtrl@@UAEHHPAUtagRECT@@PAVUIWnd@@@Z` | 1 | `UI3DCtrl_CreateWithTextureint_void_int_uint_int_0043d890.json` → `UI3DCtrl::CreateWithTexture(int,void *,int,uint,int)` | structs/UI3DCtrl.json → `{"name": "CreateWithTexture"}` | `pal3/src/Misc/UI3DCtrl.cpp:35: UI3DCtrl::CreateWithTexture(` | 1 |
| 10 | `0x0043de40` | `?HideAll@JusticeBookUI@@UAEXXZ` | 1 | `JusticeBookUI_HideAll_3DE40_0043de40.json` → `JusticeBookUI::HideAll_3DE40` | functions.json → `{"name": "HideAll_3DE40"}` | `pal3/src/Misc/JusticeBookUI.cpp:26: JusticeBookUI::HideAll_3DE40(` | 1 |

统一回迁动作：在发射侧把该符号别名/重定向到「已发射 file:line」的体；体名不同的必须写 `alias_of`/`name_note`，并按 vtable 槽核签名与 this 调整。

## 2. A 桶 Top10 原文片段（命令 + 输出）

### 1. `?BBB0@UIFrameWnd@@QAEXXZ` @ `0x0043bbb0`
```
$ objdump -d original/PAL3.exe --start-address=0x0043bbb0 --stop-address=0x43bbc8 | tail -6
  43bbbf:	90                   	nop
  43bbc0:	83 ec 08             	sub    $0x8,%esp
  43bbc3:	53                   	push   %ebx
  43bbc4:	56                   	push   %esi
  43bbc5:	8b f1                	mov    %ecx,%esi
  43bbc7:	8b                   	.byte 0x8b
$ grep -rn "UIFrameWnd::BBB0(" pal3/src | head -1
pal3/src/UI/UIWnd.cpp:229: UIFrameWnd::BBB0(
```
### 2. `?Create@UIListBox@@UAEHHPAUtagRECT@@PAVUIWnd@@@Z` @ `0x0043f560`
```
$ objdump -d original/PAL3.exe --start-address=0x0043f560 --stop-address=0x43f578 | tail -6
  43f56a:	8b 91 60 04 00 00    	mov    0x460(%ecx),%edx
  43f570:	83 fa ff             	cmp    $0xffffffff,%edx
  43f573:	74 09                	je     0x43f57e
  43f575:	8b                   	.byte 0x8b
  43f576:	81                   	.byte 0x81
  43f577:	5c                   	pop    %esp
$ grep -rn "UIListBox::CreateChild(" pal3/src | head -1
pal3/src/Render/RenderTarget.cpp:790: UIListBox::CreateChild(
```
### 3. `?Create@UIScene@@UAEHHPAUtagRECT@@PAVUIWnd@@@Z` @ `0x0043b060`
```
$ objdump -d original/PAL3.exe --start-address=0x0043b060 --stop-address=0x43b078 | tail -6
  43b068:	68 4b fc 55 00       	push   $0x55fc4b
  43b06d:	50                   	push   %eax
  43b06e:	64 89 25 00 00 00 00 	mov    %esp,%fs:0x0
  43b075:	8b                   	.byte 0x8b
  43b076:	44                   	inc    %esp
  43b077:	24                   	.byte 0x24
$ grep -rn "UIScene::CreateTextureWidget(" pal3/src | head -1
pal3/src/UI/UIScene.cpp:401: UIScene::CreateTextureWidget(
```
### 4. `?Update@UIScene@@UAEHH@Z` @ `0x00532d60`
```
$ objdump -d original/PAL3.exe --start-address=0x00532d60 --stop-address=0x532d78 | tail -6
  532d6a:	8b c2                	mov    %edx,%eax
  532d6c:	25 ff 00 00 00       	and    $0xff,%eax
  532d71:	83 f8 03             	cmp    $0x3,%eax
  532d74:	77 30                	ja     0x532da6
  532d76:	ff                   	.byte 0xff
  532d77:	24                   	.byte 0x24
$ grep -rn "UIScene::UpdateAlpha(" pal3/src | head -1
pal3/src/UI/UIScene.cpp:2230: UIScene::UpdateAlpha(
```
### 5. `?Update@CEffgbParticle@@UAEHH@Z` @ `0x004c8bf0`
```
$ objdump -d original/PAL3.exe --start-address=0x004c8bf0 --stop-address=0x4c8c08 | tail -6
  4c8bf9:	8b f9                	mov    %ecx,%edi
  4c8bfb:	8b 44 24 14          	mov    0x14(%esp),%eax
  4c8bff:	89 7c 24 0c          	mov    %edi,0xc(%esp)
  4c8c03:	d8 67 10             	fsubs  0x10(%edi)
  4c8c06:	8d                   	.byte 0x8d
  4c8c07:	77                   	.byte 0x77
$ grep -rn "CEffgbParticle::UpdateFrame(" pal3/src | head -1
pal3/src/Effect/CEffgbParticle.cpp:285: CEffgbParticle::UpdateFrame(
```
### 6. `?Update@SceneObj@@UAEHH@Z` @ `0x00407b50`
```
$ objdump -d original/PAL3.exe --start-address=0x00407b50 --stop-address=0x407b68 | tail -6
  407b57:	83 ff fd             	cmp    $0xfffffffd,%edi
  407b5a:	8b f1                	mov    %ecx,%esi
  407b5c:	76 05                	jbe    0x407b63
  407b5e:	e8 b8 a1 13 00       	call   0x541d1b
  407b63:	8b 46 04             	mov    0x4(%esi),%eax
  407b66:	33 db                	xor    %ebx,%ebx
$ grep -rn "SceneObj::UpdateAutoDelete(" pal3/src | head -1
pal3/src/GameBase/Config.cpp:239: SceneObj::UpdateAutoDelete(
```
### 7. `?Create@CCBFiveNimbusWindow@@UAEHHPAUtagRECT@@PAVUIWnd@@@Z` @ `0x00439740`
```
$ objdump -d original/PAL3.exe --start-address=0x00439740 --stop-address=0x439758 | tail -6
  439740:	6a ff                	push   $0xffffffff
  439742:	68 2b fb 55 00       	push   $0x55fb2b
  439747:	64 a1 00 00 00 00    	mov    %fs:0x0,%eax
  43974d:	50                   	push   %eax
  43974e:	64 89 25 00 00 00 00 	mov    %esp,%fs:0x0
  439755:	83 ec 10             	sub    $0x10,%esp
$ grep -rn "CCBFiveNimbusWindow::CreateScriptAndCamera(" pal3/src | head -1
pal3/src/free_functions.cpp:3946: CCBFiveNimbusWindow::CreateScriptAndCamera(
```
### 8. `?Create@UIScenePanel@@UAEHHPAUtagRECT@@PAVUIWnd@@@Z` @ `0x0043b570`
```
$ objdump -d original/PAL3.exe --start-address=0x0043b570 --stop-address=0x43b588 | tail -6
  43b57e:	8b 44 24 18          	mov    0x18(%esp),%eax
  43b582:	64                   	fs
  43b583:	89                   	.byte 0x89
  43b584:	25                   	.byte 0x25
  43b585:	00 00                	add    %al,(%eax)
	...
$ grep -rn "UIScenePanel::CreateLabelWidget(" pal3/src | head -1
pal3/src/Misc/UIScenePanel.cpp:296: UIScenePanel::CreateLabelWidget(
```
### 9. `?Create@UI3DCtrl@@UAEHHPAUtagRECT@@PAVUIWnd@@@Z` @ `0x0043d890`
```
$ objdump -d original/PAL3.exe --start-address=0x0043d890 --stop-address=0x43d8a8 | tail -6
  43d898:	68 e8 fc 55 00       	push   $0x55fce8
  43d89d:	8b 54 24 0c          	mov    0xc(%esp),%edx
  43d8a1:	50                   	push   %eax
  43d8a2:	8b 44 24 20          	mov    0x20(%esp),%eax
  43d8a6:	64                   	fs
  43d8a7:	89                   	.byte 0x89
$ grep -rn "UI3DCtrl::CreateWithTexture(" pal3/src | head -1
pal3/src/Misc/UI3DCtrl.cpp:35: UI3DCtrl::CreateWithTexture(
```
### 10. `?HideAll@JusticeBookUI@@UAEXXZ` @ `0x0043de40`
```
$ objdump -d original/PAL3.exe --start-address=0x0043de40 --stop-address=0x43de58 | tail -6
  43de43:	8b 4e 44             	mov    0x44(%esi),%ecx
  43de46:	85 c9                	test   %ecx,%ecx
  43de48:	74 0d                	je     0x43de57
  43de4a:	ff 15 8c a5 56 00    	call   *0x56a58c
  43de50:	c7 46 44 00 00 00 00 	movl   $0x0,0x44(%esi)
  43de57:	8b                   	.byte 0x8b
$ grep -rn "JusticeBookUI::HideAll_3DE40(" pal3/src | head -1
pal3/src/Misc/JusticeBookUI.cpp:26: JusticeBookUI::HideAll_3DE40(
```
## 3. B 桶 11 条

| VA | 符号 | 依据（命令输出） | 动作 |
|---|---|---|---|
| `0x0044DEF0` | `??1PalScriptWaitObj@@UAE@XZ` | `0044def2: b801000000   mov eax, 1`；无 decomp 文件（需补条目/重导） | 补条目/重导，不凭空命名 |
| `0x004B74C4` | `??0UIButton@@QAE@XZ` | `004b74c4: f3ab         rep stosd dword ptr es:[edi], eax`；无 decomp 文件（需补条目/重导） | 补条目/重导，不凭空命名 |
| `0x004ED894` | `??0UISceneMap@@QAE@XZ` | `004ed894: c70601000000 mov dword ptr [esi], 1`；无 decomp 文件（需补条目/重导） | 补条目/重导，不凭空命名 |
| `0x004DD004` | `??0UICoverFrm@@QAE@XZ` | `004dd004: 10538b       adc byte ptr [ebx - 0x75], dl`；无 decomp 文件（需补条目/重导） | 补条目/重导，不凭空命名 |
| `0x005407B4` | `??0JusticeBookUI@@QAE@XZ` | `005407b4: 3bc2         cmp eax, edx`；无 decomp 文件（需补条目/重导） | 补条目/重导，不凭空命名 |
| `0x452570` | `?_nearby_452570@UITitle_BBTY@@QAEXXZ` | `00452570: d905b8b15600 fld dword ptr [0x56b1b8]`；无 decomp 文件（需补条目/重导） | 补条目/重导，不凭空命名 |
| `0x004E99D4` | `??0UILoadingFrm@@QAE@XZ` | `004e99d4: d38b85841f00 ror dword ptr [ebx + 0x1f8485], cl`；无 decomp 文件（需补条目/重导） | 补条目/重导，不凭空命名 |
| `0x004F0644` | `??0UITitle_ArcSave@@QAE@XZ` | `004f0644: 088b460c85c0 or byte ptr [ebx - 0x3f7af3ba], cl`；无 decomp 文件（需补条目/重导） | 补条目/重导，不凭空命名 |
| `0x004ED514` | `??0UISceneFrm@@QAE@XZ` | `004ed514: 0200         add al, byte ptr [eax]`；无 decomp 文件（需补条目/重导） | 补条目/重导，不凭空命名 |
| `0x4530c0` | `?_init_4530c0@SceneObj@@QAEXPBD@Z` | `004530c0: 51           push ecx`；无 decomp 文件（需补条目/重导） | 补条目/重导，不凭空命名 |
| `0x4867f0` | `?InitChildPanels@RenderTarget@@QAEHXZ` | `004867f0: 6aff         push -1`；无 decomp 文件（需补条目/重导） | 补条目/重导，不凭空命名 |

## 4. C 桶 6 条（VA 非函数起点）

| VA | 符号 | 首条指令（PAL3 反汇编原文） | 判据 |
|---|---|---|---|
| `0x004D4A28` | `??0UIWnd@@QAE@XZ` | `004d4a28: d95c2410     fstp dword ptr [esp + 0x10]` | 首字节不在序言（push/55/56/53/83ec/81ec/6aff/64a1），是函数中段 ⇒ 无独立体 |
| `0x005AED9B` | `?Render@TaskBookUI@@UAEXXZ` | `005aed9b: 0000         add byte ptr [eax], al` | 首字节不在序言（push/55/56/53/83ec/81ec/6aff/64a1），是函数中段 ⇒ 无独立体 |
| `0x004E9BDD` | `?Render@UILoadingFrm@@UAEXXZ` | `004e9bdd: 1f           pop ds` | 首字节不在序言（push/55/56/53/83ec/81ec/6aff/64a1），是函数中段 ⇒ 无独立体 |
| `0x004F200B` | `?Render@UITitle_BBTY@@UAEXXZ` | `004f200b: 2454         and al, 0x54` | 首字节不在序言（push/55/56/53/83ec/81ec/6aff/64a1），是函数中段 ⇒ 无独立体 |
| `0x005001F9` | `?Render@UITitle_YXXX@@UAEXXZ` | `005001f9: 8b4c9618     mov ecx, dword ptr [esi + edx*4 + 0x18]` | 首字节不在序言（push/55/56/53/83ec/81ec/6aff/64a1），是函数中段 ⇒ 无独立体 |
| `0x00507824` | `??0EquipUI@@QAE@XZ` | `00507824: 0000         add byte ptr [eax], al` | 首字节不在序言（push/55/56/53/83ec/81ec/6aff/64a1），是函数中段 ⇒ 无独立体 |

## 5. D 桶 2 条

- `0x00535120` `?Update@UICursor@@QAEXXZ`：同址还有 `?Update@UICursor@@QAEHN@Z`
- `0x00535120` `?Update@UICursor@@QAEHN@Z`：同址还有 `?Update@UICursor@@QAEXXZ`

## 6. 48 条逐行证据表（每条：VA / decomp / 注解 / 首指令）

| # | 桶 | VA | 符号 | decomp | 注解条目 | 首指令（PAL3） |
|---|---|---|---|---|---|---|
| 1 | C | `0x004D4A28` | `??0UIWnd@@QAE@XZ` | — | — | `004d4a28: d95c2410     fstp dword ptr [esp + 0x10]` |
| 2 | D | `0x00535120` | `?Update@UICursor@@QAEXXZ` | UICursor_Updatedouble_00535120.json | structs/UICursor.json → "name": "Update" | `00535120: 6aff         push -1` |
| 3 | A | `0x0043f560` | `?Create@UIListBox@@UAEHHPAUtagRECT@@PAVUIWnd@@@Z` | UIListBox_CreateChildvoid_0043f560.json | structs/UIListBox.json → "name": "CreateChild" | `0043f560: 8b81b0010000 mov eax, dword ptr [ecx + 0x1b0]` |
| 4 | B | `0x0044DEF0` | `??1PalScriptWaitObj@@UAE@XZ` | — | — | `0044def2: b801000000   mov eax, 1` |
| 5 | A | `0x0043bbb0` | `?BBB0@UIFrameWnd@@QAEXXZ` | UIFrameWnd_BBB0void_0043bbb0.json | structs/UIFrameWnd.json → "name": "BBB0" | `0043bbb0: c701b8ac5600 mov dword ptr [ecx], 0x56acb8` |
| 6 | A | `0x00532d60` | `?Update@UIScene@@UAEHH@Z` | UIScene_UpdateAlphavoid_00532d60.json | structs/UIScene.json → "name": "UpdateAlpha" | `00532d60: 8a5168       mov dl, byte ptr [ecx + 0x68]` |
| 7 | A | `0x0043b060` | `?Create@UIScene@@UAEHHPAUtagRECT@@PAVUIWnd@@@Z` | UIScene_CreateTextureWidgetint_int_void_char_char_0043b060.json | structs/UIScene.json → "name": "CreateTextureWidget" | `0043b060: 64a100000000 mov eax, dword ptr fs:[0]` |
| 8 | B | `0x004B74C4` | `??0UIButton@@QAE@XZ` | — | — | `004b74c4: f3ab         rep stosd dword ptr es:[edi], eax` |
| 9 | A | `0x004c8bf0` | `?Update@CEffgbParticle@@UAEHH@Z` | CEffgbParticle_UpdateFramefloat_004c8bf0.json | structs/CEffgbParticle.json → "name": "UpdateFrame" | `004c8bf0: 83ec08       sub esp, 8` |
| 10 | B | `0x004ED894` | `??0UISceneMap@@QAE@XZ` | — | — | `004ed894: c70601000000 mov dword ptr [esi], 1` |
| 11 | B | `0x004DD004` | `??0UICoverFrm@@QAE@XZ` | — | — | `004dd004: 10538b       adc byte ptr [ebx - 0x75], dl` |
| 12 | A | `0x00517c10` | `?Create@CCBUI@@UAEHHPAUtagRECT@@PAVUIWnd@@@Z` | CCBUI_CreateAttackSequenvoid_00517c10.json | structs/CCBUI.json → "name": "CreateAttackSequen" | `00517c10: 83ec10       sub esp, 0x10` |
| 13 | A | `0x004c45a0` | `?Update@CEffCylinder@@UAEHH@Z` | CEffCylinder_UpdateFramefloat_004c45a0.json | structs/CEffCylinder.json → "name": "UpdateFrame" | `004c45a0: 55           push ebp` |
| 14 | A | `0x004c7150` | `?Update@CEffExplosive@@UAEHH@Z` | CEffExplosive_UpdateFramefloat_004c7150.json | structs/CEffExplosive.json → "name": "UpdateFrame" | `004c7150: 55           push ebp` |
| 15 | A | `0x004c9ed0` | `?Update@CEffGrid@@UAEHH@Z` | CEffGrid_UpdateFramefloat_004c9ed0.json | structs/CEffGrid.json → "name": "UpdateFrame" | `004c9ed0: 55           push ebp` |
| 16 | A | `0x004cbfc0` | `?Update@CEffMeteor@@UAEHH@Z` | CEffMeteor_UpdateFramefloat_004cbfc0.json | structs/CEffMeteor.json → "name": "UpdateFrame" | `004cbfc0: 55           push ebp` |
| 17 | A | `0x004d0bd0` | `?Update@CEffModel@@UAEHH@Z` | CEffModel_UpdateDurationint_004d0bd0.json | structs/CEffModel.json → "name": "UpdateDuration" | `004d0bd0: 56           push esi` |
| 18 | A | `0x004d4fc0` | `?Update@CEffSParticle@@UAEHH@Z` | CEffSParticle_UpdateFramefloat_004d4fc0.json | structs/CEffSParticle.json → "name": "UpdateFrame" | `004d4fc0: 83ec08       sub esp, 8` |
| 19 | A | `0x004d4570` | `?Update@CEffShock@@UAEHH@Z` | CEffShock_UpdateSegmentint_004d4570.json | structs/CEffShock.json → "name": "UpdateSegment" | `004d4570: 56           push esi` |
| 20 | B | `0x005407B4` | `??0JusticeBookUI@@QAE@XZ` | — | — | `005407b4: 3bc2         cmp eax, edx` |
| 21 | A | `0x00439740` | `?Create@CCBFiveNimbusWindow@@UAEHHPAUtagRECT@@PAVUIWnd@@@Z` | CCBFiveNimbusWindow_CreateScriptAndCameraint_int_00439740.json | structs/CCBFiveNimbusWindow.json → "name": "CreateScriptAndCamera" | `00439740: 6aff         push -1` |
| 22 | A | `0x0051b670` | `?Create@CCBUICtrl@@UAEHHPAUtagRECT@@PAVUIWnd@@@Z` | CCBUICtrl_CreateButtonsint_0051b670.json | structs/CCBUICtrl.json → "name": "CreateButtons" | `0051b670: 56           push esi` |
| 23 | A | `0x0043de40` | `?HideAll@JusticeBookUI@@UAEXXZ` | JusticeBookUI_HideAll_3DE40_0043de40.json | functions.json → "name": "HideAll_3DE40" | `0043de40: 56           push esi` |
| 24 | A | `0x0047ecb0` | `?Create@MainEquipUI@@UAEHHPAUtagRECT@@PAVUIWnd@@@Z` | MainEquipUI_CreateUIvoid_0047ecb0.json | structs/MainEquipUI.json → "name": "CreateUI" | `0047ecb0: 83ec44       sub esp, 0x44` |
| 25 | B | `0x452570` | `?_nearby_452570@UITitle_BBTY@@QAEXXZ` | — | structs/UITitle_BBTY.json → "name": "_nearby_452570" | `00452570: d905b8b15600 fld dword ptr [0x56b1b8]` |
| 26 | A | `0x004623a0` | `?Create@SaleUI@@UAEHHPAUtagRECT@@PAVUIWnd@@@Z` | SaleUI_CreatePanelElementsCCBUIPanel_004623a0.json | structs/SaleUI.json → "name": "CreatePanelElements" | `004623a0: 81ec440d0000 sub esp, 0xd44` |
| 27 | A | `0x00454ca0` | `?Create@TaskBookUI@@UAEHHPAUtagRECT@@PAVUIWnd@@@Z` | TaskBookUI_CreateEntryint_int_int_int_00454ca0.json | structs/TaskBookUI.json → "name": "CreateEntry" | `00454ca0: 83ec40       sub esp, 0x40` |
| 28 | C | `0x005AED9B` | `?Render@TaskBookUI@@UAEXXZ` | — | — | `005aed9b: 0000         add byte ptr [eax], al` |
| 29 | A | `0x0052e8c0` | `?Update@UI3DCtrl@@UAEHH@Z` | UI3DCtrl_UpdateRotationvoid_0052e8c0.json | structs/UI3DCtrl.json → "name": "UpdateRotation" | `0052e8c0: 8a8121010000 mov al, byte ptr [ecx + 0x121]` |
| 30 | A | `0x0043d890` | `?Create@UI3DCtrl@@UAEHHPAUtagRECT@@PAVUIWnd@@@Z` | UI3DCtrl_CreateWithTextureint_void_int_uint_int_0043d890.json | structs/UI3DCtrl.json → "name": "CreateWithTexture" | `0043d890: 64a100000000 mov eax, dword ptr fs:[0]` |
| 31 | B | `0x004E99D4` | `??0UILoadingFrm@@QAE@XZ` | — | — | `004e99d4: d38b85841f00 ror dword ptr [ebx + 0x1f8485], cl` |
| 32 | D | `0x00535120` | `?Update@UICursor@@QAEHN@Z` | UICursor_Updatedouble_00535120.json | structs/UICursor.json → "name": "Update" | `00535120: 6aff         push -1` |
| 33 | B | `0x004F0644` | `??0UITitle_ArcSave@@QAE@XZ` | — | — | `004f0644: 088b460c85c0 or byte ptr [ebx - 0x3f7af3ba], cl` |
| 34 | B | `0x004ED514` | `??0UISceneFrm@@QAE@XZ` | — | — | `004ed514: 0200         add al, byte ptr [eax]` |
| 35 | C | `0x004E9BDD` | `?Render@UILoadingFrm@@UAEXXZ` | — | — | `004e9bdd: 1f           pop ds` |
| 36 | A | `0x004426b0` | `?Create@UIPushButton@@UAEHHPAUtagRECT@@PAVUIWnd@@@Z` | UIPushButton_CreateFromTemplatevoid_int_004426b0.json | structs/UIPushButton.json → "name": "CreateFromTemplate" | `004426b0: 64a100000000 mov eax, dword ptr fs:[0]` |
| 37 | A | `0x00451980` | `?Create@UIRoleSelectDialog@@UAEHHPAUtagRECT@@PAVUIWnd@@@Z` | UIRoleSelectDialog_CreateDialogint_void_int_char_00451980.json | structs/UIRoleSelectDialog.json → "name": "CreateDialog" | `00451980: 83ec10       sub esp, 0x10` |
| 38 | B | `0x4530c0` | `?_init_4530c0@SceneObj@@QAEXPBD@Z` | — | structs/SceneObj.json → "name": "_init_4530c0" | `004530c0: 51           push ecx` |
| 39 | A | `0x0043b570` | `?Create@UIScenePanel@@UAEHHPAUtagRECT@@PAVUIWnd@@@Z` | UIScenePanel_CreateLabelWidgetint_int_void_int_char_0043b570.json | structs/UIScenePanel.json → "name": "CreateLabelWidget" | `0043b570: 64a100000000 mov eax, dword ptr fs:[0]` |
| 40 | A | `0x00451e50` | `?Create@UITitle_BBTY@@UAEHHPAUtagRECT@@PAVUIWnd@@@Z` | UITitle_BBTY_CreateFromScriptvoid_00451e50.json | structs/UITitle_BBTY.json → "name": "CreateFromScript" | `00451e50: 83ec20       sub esp, 0x20` |
| 41 | C | `0x004F200B` | `?Render@UITitle_BBTY@@UAEXXZ` | — | — | `004f200b: 2454         and al, 0x54` |
| 42 | C | `0x005001F9` | `?Render@UITitle_YXXX@@UAEXXZ` | — | — | `005001f9: 8b4c9618     mov ecx, dword ptr [esi + edx*4 + 0x18]` |
| 43 | A | `0x0053c440` | `?Create@gbBinkVideo@@UAEHHPAUtagRECT@@PAVUIWnd@@@Z` | gbBinkVideo_CreateDeviceint_int_int_int_0053c440.json | structs/gbBinkVideo.json → "name": "CreateDevice" | `0053c440: 8b442410     mov eax, dword ptr [esp + 0x10]` |
| 44 | A | `0x00407b50` | `?Update@SceneObj@@UAEHH@Z` | SceneObj_UpdateAutoDeleteuint_00407b50.json | structs/SceneObj.json → "name": "UpdateAutoDelete" | `00407b50: 53           push ebx` |
| 45 | A | `0x00536260` | `?Create@SceneObj@@UAEHHPAUtagRECT@@PAVUIWnd@@@Z` | SceneObj_CreateUIvoid_00536260.json | structs/SceneObj.json → "name": "CreateUI" | `00536260: 6aff         push -1` |
| 46 | C | `0x00507824` | `??0EquipUI@@QAE@XZ` | — | — | `00507824: 0000         add byte ptr [eax], al` |
| 47 | B | `0x4867f0` | `?InitChildPanels@RenderTarget@@QAEHXZ` | — | structs/RenderTarget.json → "name": "InitChildPanels" | `004867f0: 6aff         push -1` |
| 48 | A | `0x004b6c80` | `??1RenderTarget3@@UAE@XZ` | RenderTarget3_~RenderTarget3void_004b6c80.json | structs/RenderTarget3.json → "name": "~RenderTarget3" | `004b6c80: 56           push esi` |

## 7. 复现命令

```bash
python3 -c "import json;d=json.load(open('data/status/link_unresolved_attribution.json'));print(len([r for r in d['rows'] if r['bucket']=='never_emitted']))"   # 48
python3 -c "import json;d=json.load(open('data/status/never_emitted_triage.json'));print(d['bucket_counts'])"  # A29/B11/C6/D2
grep -rn "UIListBox::CreateChild(" pal3/src | head -1   # 已在树发射的体
objdump -d original/PAL3.exe --start-address=0x5aed9b --stop-address=0x5aedaf | tail -4  # C 桶 VA 中段证据
```

## 8. 边界

- 只读：未改 `data/annotations/**`、`decompile_plan/**`、`asm/**`，未跑 codegen/apply/export；`git status` 仅两个 `??`。
- A 的「可回迁」只判「体已在树里、名字不同」，**签名兼容与 this 调整未逐条验**，落实现按 vtable 槽复核（另卡）。
- B/C 的补条目/重导需要 decomp/注解写入，本轮按卡面只给 VA+证据，不给凭空名字。
