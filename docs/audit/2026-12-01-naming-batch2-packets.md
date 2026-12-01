# 命名第二批取证包（期望值 21–40，零落地）

## 0. 摘要

本批从 `data/status/naming_candidates_20261201.json` 的 617 行清单取期望值第 21–40 名（members[20:40]，排除 #138 已覆盖的前 20）。逐条给 A 级判据、反例风险、与 Top20 的差异和缺口。

- 共 **20** 条；可进批次 **0**、需补探针 **17**、不进批次 **3**（合计 20）。
- 可进批次为 0 的含义：没有一条已同时具备「类型 + 语义 + 对象来源」的 A 级证据；17 条已过「访问函数 ≥2 且属自身类」门槛，但缺语义/对象来源，列为需补探针；3 条门槛本身不成立。
- 零落地：本卡只写本文件与 JSON，未改注解、未跑 apply/export/codegen/probe/match、未 commit。

## 1. 范围与口径

- 排序键：#137 的 `expected_value` 降序（`members` 已排序，前 20 与 `top20` 逐条一致，已核）。
- 排名：rank21 = `members[20]`，rank40 = `members[39]`；本文件不重排、不补录。
- 与 #134 的 188 上限对齐：20 条中 18 条属 188（T2/T3 且函数数 ≥2），2 条属 46 桶（PropUI 两条，类内无访问点）。188 是卡面上限，脚本口径 187（差 1 条已在 #135 记录）。
- 决定三分：**可进批次**=已能写出 A 级类型+语义+对象来源；**需补探针**=门槛过但缺一项 A；**不进批次**=「访问函数 ≥2 且属自身类」不成立。

## 2. 20 条总表

| rank | 类 | 偏移 | 占位名 | tier | 访问函数 | 归属 | 决定 |
|---|---|---|---|---|---|---|---|
| 21 | RoleStatePanel | `0x1120` | `m_unk_0x1120` | T2 | 2 | own_class_function_hit | 需补探针 |
| 22 | RoleStatePanel | `0x25b94` | `m_unk_0x25b94` | T2 | 2 | own_class_function_hit | 需补探针 |
| 23 | RoleStatePanel | `0x25c2c` | `m_unk_0x25c2c` | T2 | 2 | own_class_function_hit | 需补探针 |
| 24 | RoleStatePanel | `0x25cc4` | `m_unk_0x25cc4` | T2 | 2 | own_class_function_hit | 需补探针 |
| 25 | RoleStatePanel | `0x25d5c` | `m_unk_0x25d5c` | T2 | 2 | own_class_function_hit | 需补探针 |
| 26 | RoleStatePanel | `0x2aa60` | `m_unk_0x2aa60` | T2 | 2 | own_class_function_hit | 需补探针 |
| 27 | RoleStatePanel | `0x2afdc` | `m_unk_0x2afdc` | T2 | 2 | own_class_function_hit | 需补探针 |
| 28 | UITitle_ArcSave | `0x80` | `m_unk_0x80` | T2 | 4 | own_class_function_hit | 需补探针 |
| 29 | UITitle_ArcSave | `0x118` | `m_unk_0x118` | T2 | 5 | own_class_function_hit | 需补探针 |
| 30 | UITitle_ArcSave | `0x378` | `m_unk_0x378` | T2 | 10 | own_class_function_hit | 需补探针 |
| 31 | CCBRoleState | `0x60` | `m_unk_0x60` | T2 | 8 | own_class_function_hit | 需补探针 |
| 32 | PropUI | `0x260` | `m_nTodo_260` | T5 | 0 | own_class_function_hit | 不进批次 |
| 33 | PropUI | `0x2d0` | `m_nTodo_2D0` | T5 | 0 | own_class_function_hit | 不进批次 |
| 34 | CCBUICtrl | `0x4c` | `_todo_4C` | T2 | 10 | own_class_function_hit | 需补探针 |
| 35 | CCBUICtrl | `0x48` | `_todo_48` | T2 | 10 | own_class_function_hit | 需补探针 |
| 36 | CCBUIPanel | `0x48b8` | `m_unk_0x48b8` | T2 | 10 | own_class_function_hit | 需补探针 |
| 37 | ScriptVM | `0x358` | `m_nTodo_358` | T2 | 10 | other_class_only | 不进批次 |
| 38 | ScriptVM | `0x20` | `m_nTodo_20` | T2 | 10 | own_class_function_hit | 需补探针 |
| 39 | SkillUI | `0x1837c` | `m_unk_0x1837c` | T2 | 10 | own_class_function_hit | 需补探针 |
| 40 | UI3DModelNode | `0x68` | `m_nTodo_068` | T2 | 10 | own_class_function_hit | 需补探针 |

## 3. 逐条取证

### 21. RoleStatePanel::m_unk_0x1120（`0x1120`）

- 方向 / 推断类型 / 宽度：`arg:ResetContainerState`；UIFrameContainer（值成员，160B 量级）；未判（洞内跨度未闭合）。
- A 级判据：dtor 调 `UIFrameContainer::~UIFrameContainer(&this->off)`、InitUI 调 `ResetContainerState(&this->off)`，类型方向为 UIFrameContainer；名字语义尚无 A 级。
- 对象来源：ResetContainerState(&this->m_unk_0x1120);
- 反例风险：若按「第 N 个 FrameContainer」命名会造伪语义；反例风险=同族其它偏移可能共用同一模板（须查 InitUI 的 id/rect/贴图分配点确认各自角色）。
- 与 Top20 差异：与 Top20 的 RoleStatePanel 0x2a8/0x11c8/0x1260/0x178/0x210/0x340/0x3d8/0x470 同族：同为 UIFrameContainer 值成员；本条是新偏移，独立性成立，但同族连续命名须先拿到各自语义（不可按序编号命名）。
- 决定：**需补探针**。缺口：InitUI 里该成员的 SetRect/id/贴图赋值点；或 ctor 写 vtable 的具体槽位。
- 访问示例：`asm/pal3/decomp/RoleStatePanel_InitUIvoid_004a1e40.json:27` — `ResetContainerState(&this->m_unk_0x1120);`

### 22. RoleStatePanel::m_unk_0x25b94（`0x25b94`）

- 方向 / 推断类型 / 宽度：`arg:ResetContainerState`；UIFrameContainer（值成员，160B 量级）；未判（洞内跨度未闭合）。
- A 级判据：dtor 调 `UIFrameContainer::~UIFrameContainer(&this->off)`、InitUI 调 `ResetContainerState(&this->off)`，类型方向为 UIFrameContainer；名字语义尚无 A 级。
- 对象来源：ResetContainerState(&this->m_unk_0x25b94);
- 反例风险：若按「第 N 个 FrameContainer」命名会造伪语义；反例风险=同族其它偏移可能共用同一模板（须查 InitUI 的 id/rect/贴图分配点确认各自角色）。
- 与 Top20 差异：与 Top20 的 RoleStatePanel 0x2a8/0x11c8/0x1260/0x178/0x210/0x340/0x3d8/0x470 同族：同为 UIFrameContainer 值成员；本条是新偏移，独立性成立，但同族连续命名须先拿到各自语义（不可按序编号命名）。
- 决定：**需补探针**。缺口：InitUI 里该成员的 SetRect/id/贴图赋值点；或 ctor 写 vtable 的具体槽位。
- 访问示例：`asm/pal3/decomp/RoleStatePanel_InitUIvoid_004a1e40.json:30` — `ResetContainerState(&this->m_unk_0x25b94);`

### 23. RoleStatePanel::m_unk_0x25c2c（`0x25c2c`）

- 方向 / 推断类型 / 宽度：`arg:ResetContainerState`；UIFrameContainer（值成员，160B 量级）；未判（洞内跨度未闭合）。
- A 级判据：dtor 调 `UIFrameContainer::~UIFrameContainer(&this->off)`、InitUI 调 `ResetContainerState(&this->off)`，类型方向为 UIFrameContainer；名字语义尚无 A 级。
- 对象来源：ResetContainerState(&this->m_unk_0x25c2c);
- 反例风险：若按「第 N 个 FrameContainer」命名会造伪语义；反例风险=同族其它偏移可能共用同一模板（须查 InitUI 的 id/rect/贴图分配点确认各自角色）。
- 与 Top20 差异：与 Top20 的 RoleStatePanel 0x2a8/0x11c8/0x1260/0x178/0x210/0x340/0x3d8/0x470 同族：同为 UIFrameContainer 值成员；本条是新偏移，独立性成立，但同族连续命名须先拿到各自语义（不可按序编号命名）。
- 决定：**需补探针**。缺口：InitUI 里该成员的 SetRect/id/贴图赋值点；或 ctor 写 vtable 的具体槽位。
- 访问示例：`asm/pal3/decomp/RoleStatePanel_InitUIvoid_004a1e40.json:31` — `ResetContainerState(&this->m_unk_0x25c2c);`

### 24. RoleStatePanel::m_unk_0x25cc4（`0x25cc4`）

- 方向 / 推断类型 / 宽度：`arg:ResetContainerState`；UIFrameContainer（值成员，160B 量级）；未判（洞内跨度未闭合）。
- A 级判据：dtor 调 `UIFrameContainer::~UIFrameContainer(&this->off)`、InitUI 调 `ResetContainerState(&this->off)`，类型方向为 UIFrameContainer；名字语义尚无 A 级。
- 对象来源：ResetContainerState(&this->m_unk_0x25cc4);
- 反例风险：若按「第 N 个 FrameContainer」命名会造伪语义；反例风险=同族其它偏移可能共用同一模板（须查 InitUI 的 id/rect/贴图分配点确认各自角色）。
- 与 Top20 差异：与 Top20 的 RoleStatePanel 0x2a8/0x11c8/0x1260/0x178/0x210/0x340/0x3d8/0x470 同族：同为 UIFrameContainer 值成员；本条是新偏移，独立性成立，但同族连续命名须先拿到各自语义（不可按序编号命名）。
- 决定：**需补探针**。缺口：InitUI 里该成员的 SetRect/id/贴图赋值点；或 ctor 写 vtable 的具体槽位。
- 访问示例：`asm/pal3/decomp/RoleStatePanel_InitUIvoid_004a1e40.json:32` — `ResetContainerState(&this->m_unk_0x25cc4);`

### 25. RoleStatePanel::m_unk_0x25d5c（`0x25d5c`）

- 方向 / 推断类型 / 宽度：`arg:ResetContainerState`；UIFrameContainer（值成员，160B 量级）；未判（洞内跨度未闭合）。
- A 级判据：dtor 调 `UIFrameContainer::~UIFrameContainer(&this->off)`、InitUI 调 `ResetContainerState(&this->off)`，类型方向为 UIFrameContainer；名字语义尚无 A 级。
- 对象来源：ResetContainerState(&this->m_unk_0x25d5c);
- 反例风险：若按「第 N 个 FrameContainer」命名会造伪语义；反例风险=同族其它偏移可能共用同一模板（须查 InitUI 的 id/rect/贴图分配点确认各自角色）。
- 与 Top20 差异：与 Top20 的 RoleStatePanel 0x2a8/0x11c8/0x1260/0x178/0x210/0x340/0x3d8/0x470 同族：同为 UIFrameContainer 值成员；本条是新偏移，独立性成立，但同族连续命名须先拿到各自语义（不可按序编号命名）。
- 决定：**需补探针**。缺口：InitUI 里该成员的 SetRect/id/贴图赋值点；或 ctor 写 vtable 的具体槽位。
- 访问示例：`asm/pal3/decomp/RoleStatePanel_InitUIvoid_004a1e40.json:33` — `ResetContainerState(&this->m_unk_0x25d5c);`

### 26. RoleStatePanel::m_unk_0x2aa60（`0x2aa60`）

- 方向 / 推断类型 / 宽度：`arg:ResetContainerState`；UIFrameContainer（值成员，160B 量级）；未判（洞内跨度未闭合）。
- A 级判据：dtor 调 `UIFrameContainer::~UIFrameContainer(&this->off)`、InitUI 调 `ResetContainerState(&this->off)`，类型方向为 UIFrameContainer；名字语义尚无 A 级。
- 对象来源：ResetContainerState(&this->m_unk_0x2aa60);
- 反例风险：若按「第 N 个 FrameContainer」命名会造伪语义；反例风险=同族其它偏移可能共用同一模板（须查 InitUI 的 id/rect/贴图分配点确认各自角色）。
- 与 Top20 差异：与 Top20 的 RoleStatePanel 0x2a8/0x11c8/0x1260/0x178/0x210/0x340/0x3d8/0x470 同族：同为 UIFrameContainer 值成员；本条是新偏移，独立性成立，但同族连续命名须先拿到各自语义（不可按序编号命名）。
- 决定：**需补探针**。缺口：InitUI 里该成员的 SetRect/id/贴图赋值点；或 ctor 写 vtable 的具体槽位。
- 访问示例：`asm/pal3/decomp/RoleStatePanel_InitUIvoid_004a1e40.json:34` — `ResetContainerState(&this->m_unk_0x2aa60);`

### 27. RoleStatePanel::m_unk_0x2afdc（`0x2afdc`）

- 方向 / 推断类型 / 宽度：`arg:ResetContainerState`；UIFrameContainer（值成员，160B 量级）；未判（洞内跨度未闭合）。
- A 级判据：dtor 调 `UIFrameContainer::~UIFrameContainer(&this->off)`、InitUI 调 `ResetContainerState(&this->off)`，类型方向为 UIFrameContainer；名字语义尚无 A 级。
- 对象来源：ResetContainerState(&this->m_unk_0x2afdc);
- 反例风险：若按「第 N 个 FrameContainer」命名会造伪语义；反例风险=同族其它偏移可能共用同一模板（须查 InitUI 的 id/rect/贴图分配点确认各自角色）。
- 与 Top20 差异：与 Top20 的 RoleStatePanel 0x2a8/0x11c8/0x1260/0x178/0x210/0x340/0x3d8/0x470 同族：同为 UIFrameContainer 值成员；本条是新偏移，独立性成立，但同族连续命名须先拿到各自语义（不可按序编号命名）。
- 决定：**需补探针**。缺口：InitUI 里该成员的 SetRect/id/贴图赋值点；或 ctor 写 vtable 的具体槽位。
- 访问示例：`asm/pal3/decomp/RoleStatePanel_InitUIvoid_004a1e40.json:44` — `ResetContainerState(&this->m_unk_0x2afdc);`

### 28. UITitle_ArcSave::m_unk_0x80（`0x80`）

- 方向 / 推断类型 / 宽度：`arg:UIFrameContainer`；UIPushButton*（CreateFromTemplate）/ UIFrameContainer（dtor）— 两说不一致；未判（4B 或 152/160B 值）。
- A 级判据：`UIPushButton::CreateFromTemplate(&this->m_unk_0x80, aUiAssistantDea)` 显示按钮对象，但 dtor 又调 UIFrameContainer 析构 ⇒ 访问形态不足 A。
- 对象来源：&this->m_unk_0x80,
- 反例风险：两说不一致，若按 UIPushButton* 落地则 4B 指针、若按 UIFrameContainer 则值成员，宽度差 150+B；不可择一硬上。
- 与 Top20 差异：Top20 无 UITitle_ArcSave；与同批 0x118 是同一类里两个相连的 UI 控件（模板 aUiAssistantDea / aUiAssistantDea_0 成对），须一起命名且互相区分。
- 决定：**需补探针**。缺口：该字段的存表写点（vtable 写入）或 CreateFromTemplate 返回值写入的机器码，以及 sizeof 旁证。
- 访问示例：`asm/pal3/decomp/UITitle_ArcSave_InitEquipScreenvoid_0047be20.json:41` — `v2 = (int)this->m_unk_0x80.UIWnd;`

### 29. UITitle_ArcSave::m_unk_0x118（`0x118`）

- 方向 / 推断类型 / 宽度：`arg:UIWnd::SetRect`；UIWnd*（SetRect）/ UIPushButton*（CreateFromTemplate）— 基类方向一致但具体类未定；未判。
- A 级判据：`UIWnd::SetRect((UIWnd*)&this->m_unk_0x118, ...)` + `UIPushButton::CreateFromTemplate(..., aUiAssistantDea_0)` 只给 UIWnd 家族方向。
- 对象来源：(*(void (__thiscall **)(UIFrameContainer *, int, int *, UITitle_ArcSave *))(*(_DWORD *)&this->m_unk_0x118.UIWnd + 16))(
- 反例风险：按钮是「指针」还是「内嵌值」尚不能区分；若误判为指针会把 152B 值压缩成4B。
- 与 Top20 差异：与同批 0x80 成对（两个 assistant 按钮），与 Top20 无同偏移先例。
- 决定：**需补探针**。缺口：CreateFromTemplate 的返回是否存入本字段（4B）或本字段作 this 的取址（内嵌值）。
- 访问示例：`asm/pal3/decomp/UITitle_ArcSave_InitEquipScreenvoid_0047be20.json:53` — `(*(void (__thiscall **)(UIFrameContainer *, int, int *, UITitle_ArcSave *))(*(_DWORD *)&this->m_unk_0x118.UIWnd + 16))(`

### 30. UITitle_ArcSave::m_unk_0x378（`0x378`）

- 方向 / 推断类型 / 宽度：`arg:AllocObject`；UIScene*/对象数组（`m_unk_0x378[344]` 索引 + AllocObject）；未判（数组元素跨度未闭合）。
- A 级判据：`UIScene::SetTooltipText((UIScene*)this->m_unk_0x378, ...)`、`[344]` 索引、`AllocObject` 通过；类型方向 UIScene 家族但元素宽度未证。
- 对象来源：(*(void (__thiscall **)(_BYTE *, int, int *, UITitle_ArcSave *, char *, _DWORD, int))(*(_DWORD *)&this->m_unk_0x378[344]
- 反例风险：`m_unk_0x378[344]` 也可能是另一个大对象的字节偏移（不是数组），按数组落地会改类型/宽度。
- 与 Top20 差异：Top20 无 UITitle_ArcSave；本条是全类中唯一被当数组用（`[344]` 次索引）的偏移，与 0x80/0x118 不同物。
- 决定：**需补探针**。缺口：`m_unk_0x378[k]` 的步长（4B vs 任意）与下界；AllocObject 的返回存储点。
- 访问示例：`asm/pal3/decomp/UITitle_ArcSave_InitEquipScreenvoid_0047be20.json:82` — `(*(void (__thiscall **)(_BYTE *, int, int *, UITitle_ArcSave *, char *, _DWORD, int))(*(_DWORD *)&this->m_unk_0x378[344]`

### 31. CCBRoleState::m_unk_0x60（`0x60`）

- 方向 / 推断类型 / 宽度：`arg:LOBYTE`；bool/byte（1B 标志）；1B（width_match=True）。
- A 级判据：全类访问均为 `LOBYTE(this->m_unk_0x60)=0/1`，1B 宽度有跨函数一致证据；语义（哪个开关）尚无 A 级。
- 对象来源：无取址行（仅值访问；对象来源未证）
- 反例风险：1B 标志可能被同字节内其它位复用（位域/位面），若按独立 bool 命名会掩盖共享。
- 与 Top20 差异：Top20 的 CCBRoleState 0x4fb8 是 UIFrameContainer（帧容器），本条是 1B 布尔标志，不同物；与先例无冲突。
- 决定：**需补探针**。缺口：该字节的位级访问（and/or 掩码）与置位上下文（哪个状态机分支）。
- 访问示例：`asm/pal3/decomp/CCBRoleState_DispatchCombatActionint_004dee80.json:144` — `LOBYTE(this->m_unk_0x60) = 0;`

### 32. PropUI::m_nTodo_260（`0x260`）

- 方向 / 推断类型 / 宽度：`None`；未判（无访问点）；未判（PDB 宽度匹配但无 PAL3 访问）。
- A 级判据：类内 decomp 访问函数 0 个；仅反汇编里出现 +0x260 但无归属（不构成 A）。
- 对象来源：无取址行（仅值访问；对象来源未证）
- 反例风险：反汇编命中可能是别的类的同偏移，或编译器把结构体拆分访问；无访问点时命名必为猜测。
- 与 Top20 差异：Top20 无 PropUI；本条属 #134 的「b46 反汇编偏移形」桶，不是 decomp 可验证成员。
- 决定：**不进批次**。缺口：该类实例化点/访问函数（当前 0）；若类未被实例化则整类排除。

### 33. PropUI::m_nTodo_2D0（`0x2d0`）

- 方向 / 推断类型 / 宽度：`None`；未判（无访问点）；未判。
- A 级判据：类内 decomp 访问函数 0 个；不满足「访问函数≥2 且属自身类」。
- 对象来源：无取址行（仅值访问；对象来源未证）
- 反例风险：同 0x260：无访问点命名即猜测。
- 与 Top20 差异：同 PropUI 0x260：b46 桶；Top20 无 PropUI。
- 决定：**不进批次**。缺口：该类实例化点/访问函数（当前 0）。

### 34. CCBUICtrl::_todo_4C（`0x4c`）

- 方向 / 推断类型 / 宽度：`arg:void`；UIWnd* 数组/指针组（索引 [0..6] 用作 UIWnd*）；未判（元素数未定）。
- A 级判据：`((UIWnd**)this->_todo_4C)[4..6]->vtable...`、`ClearAttackSequence` 把 [0..2] 置 0 ⇒ 元素是 UIWnd 家族指针；元素个数与语义未证。
- 对象来源：v2 = &this->_todo_4C[4];
- 反例风险：把「指针数组」误当「单个指针」会只覆盖第一个元素；索引上限 7 不代表只有 7 个元素。
- 与 Top20 差异：Top20 无 CCBUICtrl；与同批 0x48 同族（CreateButton/AddTask 链），须一起命名且区分「按钮」与「按钮组」。
- 决定：**需补探针**。缺口：数组上界（ClearAttackSequence 清零范围 vs 索引范围）与每个槽的角色（攻击序列/展示序列）。
- 访问示例：`asm/pal3/decomp/CCBUICtrl_AddTasktagUITask_int_0051a430.json:48` — `todo_4C = (UIListBox **)this->_todo_4C;`

### 35. CCBUICtrl::_todo_48（`0x48`）

- 方向 / 推断类型 / 宽度：`arg:void`；UIPushButton*（CreateFromTemplate/SetPosition/AllocObject 一致）；4B（指针方向强）。
- A 级判据：`UIPushButton::CreateFromTemplate(this->_todo_48, aUiAssistantDea)`、`SetPosition`、`AllocObject` 三处一致指向 UIPushButton*；但该按钮的语义（创建/确认？）未证。
- 对象来源：无取址行（仅值访问；对象来源未证）
- 反例风险：若同一槽在不同状态下指向不同按钮（复用），单一语义名会错；反例=CreateButton/AddTask 两模板都用它。
- 与 Top20 差异：Top20 无 CCBUICtrl；与同批 0x4c 构成「单按钮 + 按钮组」，独立性成立。
- 决定：**需补探针**。缺口：该指针的赋值点（哪个模板字符串、哪个 UI 模式）与是否被复用指向不同按钮。
- 访问示例：`asm/pal3/decomp/CCBUICtrl_AddTasktagUITask_int_0051a430.json:24` — `this->_todo_48 = v5;`

### 36. CCBUIPanel::m_unk_0x48b8（`0x48b8`）

- 方向 / 推断类型 / 宽度：`cmp`；PalScript（ctor）vs UIWnd（SetRect）— 冲突，疑 union/误 cast；未判。
- A 级判据：ctor `PalScript::PalScript((PalScript*)this->m_unk_0x48b8)`、CenterSlot 又 `UIWnd::SetRect((UIWnd*)this->m_unk_0x48b8,...)`、`*(float*)&...[164]` 取 float ⇒ 访问形态自相矛盾，不构成 A。
- 对象来源：*(_DWORD *)&this->m_unk_0x48b8[220] = -1;
- 反例风险：极可能是 PalScript 与 UIWnd 的内存重叠（union/位面），按任一单类型落地都会破坏另一视图；也可能是 Hex-Rays cast 误读。
- 与 Top20 差异：Top20 的 CCBUIPanel 0x168 是共享面板（UIFrameWnd::InitSharedPanel），本条被两种类型使用，不能沿用先例。
- 决定：**需补探针**。缺口：该偏移的真实 sizeof/分配点；两视图各自的 vtable 写点；哪个是真对象、哪个是 cast。
- 访问示例：`asm/pal3/decomp/CCBUIPanel_ActivateSlotuint_0044a4f0.json:11` — `*(_DWORD *)&this->m_unk_0x48b8[220] = -1;`

### 37. ScriptVM::m_nTodo_358（`0x358`）

- 方向 / 推断类型 / 宽度：`arg:LODWORD`；未判（仅作 char* 游标 +76 / qmemcpy）；未判。
- A 级判据：类内 decomp 访问为 0；不满足「访问函数≥2 且属自身类」。
- 对象来源：无取址行（仅值访问；对象来源未证）
- 反例风险：把别的类的 +0x358 当成 ScriptVM 成员会伪造布局；反例=指针算术 `m_nTodo_358+76` 说明它更像被外部持有的缓冲区。
- 与 Top20 差异：Top20 无 ScriptVM；本条归属为 other_class_only（访问函数不属于 ScriptVM），与同批 0x20 同族但归属不同。
- 决定：**不进批次**。缺口：ScriptVM 自身对该偏移的访问点（当前 0）。
- 访问示例：`asm/pal3/decomp/ScriptVM_CallFunctionuchar_int_0042cd90.json:5` — `char *m_nTodo_358; // edi`

### 38. ScriptVM::m_nTodo_20（`0x20`）

- 方向 / 推断类型 / 宽度：`arg:void`；疑 gbVisNode/gbGeomNode 嵌入或指针（cast 使用）；未判。
- A 级判据：`(gbVisNode*)&m_nTodo_20+15`、`gbGeomNode` 调用、`*((_BYTE*)&m_nTodo_20+48)` 标志 ⇒ 至少两种视图，类型未定。
- 对象来源：if ( *((_BYTE *)&this->m_nTodo_20 + 48) )
- 反例风险：节点对象与「+48 字节标志」若不在同一对象内，则本偏移可能只是 buffer 基址；按对象落地会改宽度。
- 与 Top20 差异：Top20 无 ScriptVM；与同批 0x358 不同物（0x20 被当节点/几何对象）。
- 决定：**需补探针**。缺口：该偏移处的 vtable 写点/构造点（谁 new/构造了 gbVisNode），以及 +0x20 的分配大小。
- 访问示例：`asm/pal3/decomp/ScriptVM_ExecuteBlockvoid_00424c20.json:158` — `if ( *((_BYTE *)&this->m_nTodo_20 + 48) )`

### 39. SkillUI::m_unk_0x1837c（`0x1837c`）

- 方向 / 推断类型 / 宽度：`arg:LOBYTE`；指针/指针数组（`m_unk_0x1837c[1]` 再 +1756 读字节）；未判。
- A 级判据：`m_unk_0x1837c[1]` 被当指针再取 `+1756`，至少 2 个访问函数；元素类型/数组长度未证。
- 对象来源：无取址行（仅值访问；对象来源未证）
- 反例风险：`[1]` 可能是指针数组第二个元素，也可能是结构体数组的第一个字段；按前者要 4B、按后者宽度差很多。
- 与 Top20 差异：Top20 无 SkillUI；本条是全库唯一把该偏移当「指针数组 + 大偏移」用的成员。
- 决定：**需补探针**。缺口：该偏移的分配点/元素步长与数组上界。
- 访问示例：`asm/pal3/decomp/SkillUI_InitSkillUIint_005257b0.json:93` — `this->m_unk_0x1837c[1] = a2;`

### 40. UI3DModelNode::m_nTodo_068（`0x68`）

- 方向 / 推断类型 / 宽度：`arg:memset`；gbTexture*[16]（16 个指针，64B）；但 0xA8 起另有 gbTextureArray 视图；64B（16×4B 循环写入已证）。
- A 级判据：`lea edi,[ebx+68h]` 循环 `mov [edi],eax`、`add edi,4`、`cmp eax,10h` ⇒ 16×4B 写入；值来自 gbTexture::LoadTexture（EffectScn 火焰/蜡烛贴图格式串）；Render 把 `&array[16]` 当 gbTextureArray*。
- 对象来源：v3 = &this->m_nTodo_068[16];
- 反例风险：0x68..0xA7 是 16 指针，但 0xA8 起的 gbTextureArray 视图可能说明成员其实是「16 个 id + 1 个容器」的复合；若按单一数组命名/改类型，0xA8 重叠会被吞。
- 与 Top20 差异：同属 UI3DModelNode：Top20 #5 0x64 是 m_pAdditiveBlend（gbRenderEffect*）、#7 0xec 是 gbTexture* 单贴图；本条是 16 格贴图数组，独立性成立。
- 决定：**需补探针**。缺口：0xA8 起的 gbTextureArray 边界与 sizeof、下个成员；确认 0x68 是否只能声明为独立 16 指针数组。
- 访问示例：`asm/pal3/decomp/UI3DModelNode_LoadActorVisualint_004b7980.json:5` — `int *m_nTodo_068; // edi`

## 4. 可行性统计

| 决定 | 条数 | 说明 |
|---|---|---|
| 可进批次 | 0 | 已同时具备类型/语义/对象来源的 A 级，本批无 |
| 需补探针 | 17 | 已过访问函数数与归属门槛，缺语义、对象来源或宽度边界 |
| 不进批次 | 3 | 两条 PropUI 类内访问为 0；一条 ScriptVM 只有 other_class_only |
| 合计 | 20 | — |

188 口径对账：18 条在 188 内（17 条需补探针 + 1 条 ScriptVM other_class_only 不进批次）；2 条在 46 桶（PropUI 0x260/0x2d0，均不进批次）。与 #134 的「188 上限」一致（脚本 187，差 1 条见 #135 §4.3）。

## 5. 与 Top20 的独立性

- RoleStatePanel 0x1120/0x25b94/0x25c2c/0x25cc4/0x25d5c/0x2aa60/0x2afdc：与 Top20 的 8 个 RoleStatePanel 偏移同族（UIFrameContainer），但偏移不同；同族命名必须先拿到各自语义，禁止按序编号。
- UITitle_ArcSave 0x80/0x118：Top20 无此类；二者是同一类的成对按钮（模板 aUiAssistantDea / aUiAssistantDea_0），须一起命名并互相区分；0x378 是数组型，独立。
- CCBRoleState 0x60：与 Top20 的 0x4fb8（UIFrameContainer）不同物（1B 标志），独立。
- CCBUICtrl 0x48/0x4c：同类成对（按钮 + 按钮组），Top20 无此类，独立。
- CCBUIPanel 0x48b8：与 Top20 的 0x168（共享面板）不同物；本条 PalScript/UIWnd 双视图，不能沿用先例。
- ScriptVM 0x20/0x358：Top20 无此类；0x358 为 other_class_only，0x20 被当节点对象，两者不同物。
- SkillUI 0x1837c、UI3DModelNode 0x68：Top20 无同偏移；0x68 与 Top20 的 0x64/0xec 虽同类但物不同（16 格贴图数组 vs 单贴图）。

## 6. 复现命令

```bash
python3 - <<'PY'
import json
d=json.load(open("data/status/naming_candidates_20261201.json"))
for i,r in enumerate(d["members"][20:40],21): print(i,r["cls"],r["offset"],r["tier"],r["function_count"],r["attribution"])
PY
wc -l data/status/naming_batch2_packets_20261201.json docs/audit/2026-12-01-naming-batch2-packets.md
sha256sum data/status/naming_batch2_packets_20261201.json docs/audit/2026-12-01-naming-batch2-packets.md
```

## 7. 边界

- 只读：`data/annotations/structs` 唯一的 `M UIButton.json` 属 #123 遗留（`m_bBigFont` BYTE→char），非本卡。
- 未跑管线；本卡不产出可执行批次（可进批次 0），落地需另开卡先补探针。
