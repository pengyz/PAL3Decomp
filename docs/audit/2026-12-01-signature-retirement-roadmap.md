# signature 退役路线图（#259，只读）

## 0. 口径与校验式（按 lead seq5 定稿）

`grep` 原始命中 **69 行**，按真实层分三类：

| 类 | 含义 | 条数 | 归属 |
|---|---|---|---|
| A | `structs/*.json` 的 `known_methods` 里现役 ABI `signature` 字段 | **32**（A 桶 9 / B 桶 23） | 本卡转换对象 |
| B | `mrect_allowlist.json` 的站点位面标签 `signature:"sig-1"…"sig-28"` | **28** | 已由 #260 立卡改名 `site:`，本卡不处理 |
| C | `structs/*.json` 的 `_attribution_migrations` 迁移记录内嵌的旧签名（`[…][addr].signature`） | **9** | 历史迁移记录，不是本类现役方法字段，不属转换对象 |

校验式：**32 + 28 + 9 = 69**，与 `grep -rc '"signature"'` 的 41 行（structs）+ 28 行（mrect）对齐。

> 口径更正（实测，供 QA 复核）：C 类 9 条不是 `source`/`name_note` 这类文本提及，而是 `_attribution_migrations` 列表项里真实存在的 `"signature"` 字段（如 `RenderTarget2.json` 的 `0x004af760.signature="int __thiscall(int)"`）；它们不计入 A 类 32，是因为描述的是「已迁往别的类」的历史记录，不是本类现役方法。

## 1. 41 行原件清单（逐行归类）

| # | 文件:行号 | 类型 | 归属/字段路径 | signature 原文 |
|---|---|---|---|---|
| 1 | `AStarPathFinder.json:417` | field（known_methods） | key=`AStarPathFinder` | `void __thiscall ()` |
| 2 | `CCBResultWindow.json:118` | field（known_methods） | key=`ctor` | `void __thiscall ()` |
| 3 | `CCBUICtrl.json:33` | field（known_methods） | key=`CCBUI` | `void __thiscall ()` |
| 4 | `CCBUICtrl.json:39` | field（known_methods） | key=`CloseCommandDialog` | `BOOL __thiscall ()` |
| 5 | `CEffGroupNode.json:145` | field（known_methods） | key=`nullsub` | `int __thiscall ()` |
| 6 | `CEffMgr.json:704` | field（known_methods） | key=`InitEffClass` | `int __thiscall ()` |
| 7 | `CameraCtrl.json:1498` | field（known_methods） | key=`_nearby_41cbc0` | `void __thiscall ()` |
| 8 | `Combat.json:75` | field（known_methods） | key=`operator_int` | `int __thiscall operator int(Combat *this)` |
| 9 | `EquipUI.json:356` | field（known_methods） | key=`EquipUI` | `void __thiscall ()` |
| 10 | `GRP_KEYREG.json:33` | field（known_methods） | key=`operator_int` | `int __thiscall operator int(GRP_KEYREG *this)` |
| 11 | `JusticeBookUI.json:334` | field（known_methods） | key=`JusticeBookUI` | `void __thiscall ()` |
| 12 | `RenderTarget.json:246` | field（known_methods） | key=`InitChildPanels` | `int __thiscall ()` |
| 13 | `RoleSystem.json:4142` | field（known_methods） | key=`SetTargetRotation` | `void __thiscall (gbVec3D *)` |
| 14 | `SaleUI_SortData.json:16` | field（known_methods） | key=`operator_int` | `int __thiscall operator int(SaleUI_SortData *this)` |
| 15 | `SaleUI_SortData.json:21` | field（known_methods） | key=`operator_assign_int` | `void __thiscall operator=(SaleUI_SortData *this, int v)` |
| 16 | `SceneObj.json:292` | field（known_methods） | key=`_init_4530c0` | `void __thiscall (const char *)` |
| 17 | `SceneObj.json:298` | field（known_methods） | key=`ctor` | `int __thiscall ()` |
| 18 | `ScreenEffectMgr.json:387` | field（known_methods） | key=`_UIWnd` | `void __thiscall ()` |
| 19 | `UICoverFrm.json:107` | field（known_methods） | key=`UICoverFrm` | `void __thiscall ()` |
| 20 | `UIListBox.json:33` | field（known_methods） | key=`ctor` | `int __thiscall ()` |
| 21 | `UILoadingFrm.json:46` | field（known_methods） | key=`UILoadingFrm` | `void __thiscall ()` |
| 22 | `UIProgressBar.json:244` | field（known_methods） | key=`ctor` | `int * __thiscall ()` |
| 23 | `UIScene.json:239` | field（known_methods） | key=`ctor` | `int * __thiscall ()` |
| 24 | `UISceneFrm.json:28` | field（known_methods） | key=`UISceneFrm` | `void __thiscall ()` |
| 25 | `UISceneMap.json:53` | field（known_methods） | key=`UISceneMap` | `void __thiscall ()` |
| 26 | `UITitle_ArcSave.json:113` | field（known_methods） | key=`UITitle_ArcSave` | `void __thiscall ()` |
| 27 | `UITitle_BBTY.json:118` | field（known_methods） | key=`_nearby_452570` | `void __thiscall ()` |
| 28 | `UIWnd.json:504` | field（known_methods） | key=`6` | `int __thiscall OnMessage(int nMsg, int wParam, int lParam)` |
| 29 | `gbVertPoolMgr.json:101` | field（known_methods） | key=`GetDynVertBuf` | `gbDynVertBuf * __thiscall (unsigned int)` |
| 30 | `tagEffClass.json:15` | field（known_methods） | key=`operator_int` | `int __thiscall operator int(tagEffClass *this)` |
| 31 | `tagEffClass.json:20` | field（known_methods） | key=`operator_assign_int` | `void __thiscall operator=(tagEffClass *this, int v)` |
| 32 | `tagLoggerCallback.json:28` | field（known_methods） | key=`operator_subscript` | `int& __thiscall operator[](tagLoggerCallback *this, int i)` |
| 33 | `CCBItemWindow.json:285` | 迁移记录内嵌 | `_attribution_migrations[CCBItemWindow→UIWnd][0x00445b90].signature` | `int __thiscall(int id, tagRECT *pRect, int parent)` |
| 34 | `CCBSkillWindow.json:235` | 迁移记录内嵌 | `_attribution_migrations[CCBSkillWindow→CCBMagicWindow][0x0051c110].signature` | `void __thiscall()` |
| 35 | `CEffQuake.json:251` | 迁移记录内嵌 | `_attribution_migrations[CEffQuake→Object][0x004af760].signature` | `int __thiscall(int)` |
| 36 | `CEffSParticle.json:524` | 迁移记录内嵌 | `_attribution_migrations[CEffSParticle→Object][0x004af760].signature` | `int __thiscall(int)` |
| 37 | `RenderTarget2.json:651` | 迁移记录内嵌 | `_attribution_migrations[RenderTarget2→Object][0x004af760].signature` | `int __thiscall(int)` |
| 38 | `RenderTarget2.json:660` | 迁移记录内嵌 | `_attribution_migrations[RenderTarget2→CEffCylinder][0x004c3ec0].signature` | `int __thiscall(float *pType, float fx, float fy, float fz)` |
| 39 | `RenderTarget2.json:669` | 迁移记录内嵌 | `_attribution_migrations[RenderTarget2→CEffAction][0x004c0540].signature` | `char *__thiscall(char a2)` |
| 40 | `RenderTarget2.json:678` | 迁移记录内嵌 | `_attribution_migrations[RenderTarget2→CEffAction][0x004c09e0].signature` | `void __thiscall(int)` |
| 41 | `UIListBox.json:6` | 迁移记录内嵌 | `_attribution_migrations[UIListBox→SaleUI][0x0046b4b0].signature` | `int __thiscall(int nVal, char *pszBuf, int nVal2)` |

合计 **41 行** = field 32 + 迁移内嵌 9；§5 的 28 行 mrect 与此相加 = **69 行原始 grep 命中**。

## 2. A 类 32 条：`address(VA) | name | signature 原文`

| # | address（VA） | name | signature 原文 | 桶 | 原因 |
|---|---|---|---|---|---|
| 1 | `0x0056a600` | `AStarPathFinder` | `void __thiscall ()` | **B** | void-ret |
| 2 | `0x00442e10` | `ctor` | `void __thiscall ()` | **B** | void-ret |
| 3 | `0x00519310` | `CCBUI` | `void __thiscall ()` | **B** | void-ret |
| 4 | `0x004e4d50` | `CloseCommandDialog` | `BOOL __thiscall ()` | **A** | — |
| 5 | `0x004b7f70` | `nullsub` | `int __thiscall ()` | **A** | — |
| 6 | `0x004cded0` | `InitEffClass` | `int __thiscall ()` | **A** | — |
| 7 | `0x0041cbc0` | `_nearby_41cbc0` | `void __thiscall ()` | **B** | void-ret |
| 8 | `（条目无 address，VA 待定）` | `operator int` | `int __thiscall operator int(Combat *this)` | **B** | operator/this-in-params |
| 9 | `0x00498820` | `EquipUI` | `void __thiscall ()` | **B** | void-ret |
| 10 | `（条目无 address，VA 待定）` | `operator int` | `int __thiscall operator int(GRP_KEYREG *this)` | **B** | operator/this-in-params |
| 11 | `0x005282e0` | `JusticeBookUI` | `void __thiscall ()` | **B** | void-ret |
| 12 | `0x004867f0` | `InitChildPanels` | `int __thiscall ()` | **A** | — |
| 13 | `0x00416490` | `SetTargetRotation` | `void __thiscall (gbVec3D *)` | **B** | void-ret |
| 14 | `（条目无 address，VA 待定）` | `operator int` | `int __thiscall operator int(SaleUI_SortData *this)` | **B** | operator/this-in-params |
| 15 | `（条目无 address，VA 待定）` | `operator=` | `void __thiscall operator=(SaleUI_SortData *this, int v)` | **B** | operator/this-in-params |
| 16 | `0x004530c0` | `_init_4530c0` | `void __thiscall (const char *)` | **B** | void-ret |
| 17 | `0x00452fd0` | `ctor` | `int __thiscall ()` | **A** | — |
| 18 | `0x004bef50` | `_UIWnd` | `void __thiscall ()` | **B** | void-ret |
| 19 | `0x0052ba10` | `UICoverFrm` | `void __thiscall ()` | **B** | void-ret |
| 20 | `0x00527950` | `ctor` | `int __thiscall ()` | **A** | — |
| 21 | `0x00450710` | `UILoadingFrm` | `void __thiscall ()` | **B** | void-ret |
| 22 | `0x00439030` | `ctor` | `int * __thiscall ()` | **A** | — |
| 23 | `0x0043bce0` | `ctor` | `int * __thiscall ()` | **A** | — |
| 24 | `0x004590d0` | `UISceneFrm` | `void __thiscall ()` | **B** | void-ret |
| 25 | `0x0044ffe0` | `UISceneMap` | `void __thiscall ()` | **B** | void-ret |
| 26 | `0x0047bbf0` | `UITitle_ArcSave` | `void __thiscall ()` | **B** | void-ret |
| 27 | `0x00452570` | `_nearby_452570` | `void __thiscall ()` | **B** | void-ret |
| 28 | `0x00445d10` | `OnMessage` | `int __thiscall OnMessage(int nMsg, int wParam, int lParam)` | **B** | operator/this-in-params |
| 29 | `0x10021680` | `GetDynVertBuf` | `gbDynVertBuf * __thiscall (unsigned int)` | **A** | — |
| 30 | `（条目无 address，VA 待定）` | `operator int` | `int __thiscall operator int(tagEffClass *this)` | **B** | operator/this-in-params |
| 31 | `（条目无 address，VA 待定）` | `operator=` | `void __thiscall operator=(tagEffClass *this, int v)` | **B** | operator/this-in-params |
| 32 | `（条目无 address，VA 待定）` | `operator[]` | `int& __thiscall operator[](tagLoggerCallback *this, int i)` | **B** | operator/this-in-params |

A 桶 **9**、B 桶 **23**（`void` 返回 15、operator 把 `this` 写进参数 8；varargs 0、IDA 泛型 0）。7 条 operator 形条目没有 `address` 字段，VA 列如实写「待定」，不猜。

## 3. A 桶 9 条与转换样例

- `CCBUICtrl.json` `0x004e4d50` `CloseCommandDialog`：`BOOL __thiscall ()`
- `CEffGroupNode.json` `0x004b7f70` `nullsub`：`int __thiscall ()`
- `CEffMgr.json` `0x004cded0` `InitEffClass`：`int __thiscall ()`
- `RenderTarget.json` `0x004867f0` `InitChildPanels`：`int __thiscall ()`
- `SceneObj.json` `0x00452fd0` `ctor`：`int __thiscall ()`
- `UIListBox.json` `0x00527950` `ctor`：`int __thiscall ()`
- `UIProgressBar.json` `0x00439030` `ctor`：`int * __thiscall ()`
- `UIScene.json` `0x0043bce0` `ctor`：`int * __thiscall ()`
- `gbVertPoolMgr.json` `0x10021680` `GetDynVertBuf`：`gbDynVertBuf * __thiscall (unsigned int)`

样例 1（thiscall，无 this）：
```text
原文: "gbDynVertBuf * __thiscall (unsigned int)"
字段: {"return":"gbDynVertBuf *","cc":"__thiscall","params":[{"type":"unsigned int"}]}
```

样例 2（thiscall，BOOL 返回，空参数）：
```text
原文: "BOOL __thiscall ()"
字段: {"return":"BOOL","cc":"__thiscall","params":[]}
```

样例 3（cdecl；现役 41 行里没有 `__cdecl`，以下取自存档件，仅作转换器语法样例）：
```text
来源: data/annotations/archive/functions_class_entries_20261117.json   ← 存档件，非现役，仅作语法样例
原文: "int __cdecl(int nVal)"
字段: {"return":"int","cc":"__cdecl","params":[{"type":"int"}],"varargs":false}
```

转换规则：①`__thiscall` 的 this 不进 `params`；②`int *` 星号紧贴类型；③`const char *` 保留 const；④`void` 参数表=空 `params`；⑤只有 `...` 才 `varargs:true`；⑥引用 `&` 属类型；⑦返回 `void` 也要写 `return:"void"`。

## 4. B 桶 23 条要什么证据

**4.1 `void` 返回 15 条**：取体尾 8 字节（`data/status/_disasm_cache.txt`）：`8b c1 c3` 或 `mov eax,ecx; ret` ⇒ 真返回 `Cls *`；裸 `c3` / `ret N` 前无 `mov eax` ⇒ `void` 成立；`mov al,1` ⇒ `BOOL`。

**4.2 operator 形 8 条**：剥 `Cls *this` 后按剩余参数转；返回 `int&` 查 `lea eax,[ecx+off]`（真引用）vs `mov eax,[ecx+off]`（值返回）；`operator=` 按体尾 `mov eax,ecx` 核对返回 `Cls &`。

**4.3 取数处**：`data/status/_disasm_cache.txt`、`asm/pal3/decomp/*.json`、调用点 `push` 次数。**不重跑 apply/export。**

## 5. B 类 28 条 mrect 站点标签（与 §1 相加 = 69 行原始命中）

| # | file:line | 标签 | 现值 | 目标 |
|---|---|---|---|---|
| 1 | `pal3/src/UI/UIScene.cpp:640` | `sig-1` | `(TextureLibDataBase *)this->m_rect.top` | `*((TextureLibDataBase **)this + 5)` |
| 2 | `pal3/src/UI/UIScene.cpp:667` | `sig-1` | `(TextureLibDataBase *)this->m_rect.right` | `*((TextureLibDataBase **)this + 6)` |
| 3 | `pal3/src/Combat/CCBUI.cpp:3611` | `sig-1` | `(CCBRoleState *)m_pSkillWindow->m_rect.left` | `*((CCBRoleState **)m_pSkillWindow + 4)` |
| 4 | `pal3/src/Combat/CCBResultWindow.cpp:899` | `sig-1` | `(void *)v10->m_rect.left` | `*((void **)v10 + 4)` |
| 5 | `pal3/src/Combat/CCBRoleState.cpp:935` | `sig-1` | `(CCBUI *)this->m_rect.left` | `*((CCBUI **)this + 4)` |
| 6 | `pal3/src/Combat/CCBRoleState.cpp:939` | `sig-1` | `(CCBUI *)this->m_rect.left` | `*((CCBUI **)this + 4)` |
| 7 | `pal3/src/Combat/CCBRoleState.cpp:1542` | `sig-1` | `(CCBUI *)this->m_rect.left` | `*((CCBUI **)this + 4)` |
| 8 | `pal3/src/Combat/CCBRoleState.cpp:1563` | `sig-1` | `(CCBUI *)this->m_rect.left` | `*((CCBUI **)this + 4)` |
| 9 | `pal3/src/Combat/CCBRoleState.cpp:1701` | `sig-1` | `(CCBUI *)this->m_rect.left` | `*((CCBUI **)this + 4)` |
| 10 | `pal3/src/Combat/CCBRoleState.cpp:1733` | `sig-1` | `(CCBUI *)this->m_rect.left` | `*((CCBUI **)this + 4)` |
| 11 | `pal3/src/Combat/CCBRoleState.cpp:1856` | `sig-1` | `(CCBUI *)this->m_rect.left` | `*((CCBUI **)this + 4)` |
| 12 | `pal3/src/Combat/CCBRoleState.cpp:1894` | `sig-1` | `(CCBUI *)this->m_rect.left` | `*((CCBUI **)this + 4)` |
| 13 | `pal3/src/Combat/CCBRoleState.cpp:2130` | `sig-1` | `(CCBUI *)this->m_rect.left` | `*((CCBUI **)this + 4)` |
| 14 | `pal3/src/Combat/CCBRoleState.cpp:2272` | `sig-1` | `(CCBStage *)this->m_rect.left` | `*((CCBStage **)this + 4)` |
| 15 | `pal3/src/Combat/CCBRoleState.cpp:2300` | `sig-1` | `(CCBStage *)this->m_rect.left` | `*((CCBStage **)this + 4)` |
| 16 | `pal3/src/Combat/CCBRoleState.cpp:2324` | `sig-1` | `(CCBStage *)this->m_rect.left` | `*((CCBStage **)this + 4)` |
| 17 | `pal3/src/Combat/CCBRoleState.cpp:2386` | `sig-1` | `(CCBStage *)this->m_rect.left` | `*((CCBStage **)this + 4)` |
| 18 | `pal3/src/Role/RoleSystem.cpp:79` | `sig-1` | `(int *)this->m_rect.bottom` | `*((int **)this + 7)` |
| 19 | `pal3/src/Role/RoleSystem.cpp:134` | `sig-1` | `(int *)this->m_rect.bottom` | `*((int **)this + 7)` |
| 20 | `pal3/src/Role/RoleSystem.cpp:4333` | `sig-1` | `(gbTexture *)this->m_rect.bottom` | `*((gbTexture **)this + 7)` |
| 21 | `pal3/src/Role/RoleSystem.cpp:6702` | `sig-1` | `(gbColorQuad *)this->m_rect.left` | `*((gbColorQuad **)this + 4)` |
| 22 | `pal3/src/Misc/ScriptVM.cpp:1935` | `sig-1` | `(RoleSystem *)m_pCmdList->m_rect.left` | `*((RoleSystem **)m_pCmdList + 4)` |
| 23 | `pal3/src/Misc/ScriptVM.cpp:1972` | `sig-1` | `(Scene *)v172->m_rect.left` | `*((Scene **)v172 + 4)` |
| 24 | `pal3/src/Misc/UIFrameWnd.cpp:272` | `sig-1` | `(TextureLibDataBase *)this->m_rect.left` | `*((TextureLibDataBase **)this + 4)` |
| 25 | `pal3/src/Misc/UIFrameWnd.cpp:784` | `sig-1` | `(TextureLibDataBase *)this->m_rect.right` | `*((TextureLibDataBase **)this + 6)` |
| 26 | `pal3/src/Misc/UIFrameWnd.cpp:785` | `sig-1` | `(char *)this->m_rect.left` | `*((char **)this + 4)` |
| 27 | `pal3/src/Misc/UIFrameWnd.cpp:792` | `sig-1` | `(TextureLibDataBase *)this->m_rect.left` | `*((TextureLibDataBase **)this + 4)` |
| 28 | `pal3/src/Misc/UIMap.cpp:71` | `sig-1` | `(char *)this->m_rect.left` | `*((char **)this + 4)` |

结论一句：**同名不同义——站点位面标签占用了 `signature` 字段名，建议改名 `site:`，单独立卡（#260）**；本卡不动，也不给转换样例。

## 6. 本卡不落地

只写这份 doc；`data/annotations/**.json` 零改动（那 10 个 ` M` 是 #251/#254/#255/#257 已验收未提交件）。落地拆两张：A 类 A 桶 9 条 + B 桶中体尾证据齐者 → `sig_model`；B 类 28 条 → #260 改名卡。

