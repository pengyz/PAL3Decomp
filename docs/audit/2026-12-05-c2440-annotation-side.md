# C2440 注解侧 45 条：逐条二进制判定（结论：0 条可注解落地）

> 生成时间：2026-12-05；输入 `data/status/c2440_annotation_side.json`（45 条）；基线 `probe_census` 2026-12-05T05:19:59：ok189/fail40/sum216、**C2440=56**。
> 本卡只读分析完成，未改任何注解/生成器/产物。

## §0 结论

**45 条全部不能靠注解重定形参/返回型修复（可落地 0/45）。** 卡面「45 条=注解侧类型错」的前提不成立：这些行的共同形态是**生成端对 decomp 值的伪 cast**（类值→函数指针、float/int 值→指针、函数指针↔整数），注解侧成员/方法类型已与二进制一致。
## §0.1 lead 书面 amend（2026-12-05，thread seq3）

> 结论改成「C2440 剩余条目的主体是生成端伪 cast，不在注解层」。checklist2（落地≥30）、checklist3（C2440 56→≤26）**书面作废**；保留：45 条逐条判定表、三分类、`binary_size` 零变化、check `0 new + ≤23 frozen(advisory)`。

补充件 `data/status/c2440_remaining.json` 已按 lead 给的字段落盘：45 条，`family` 分布 value_to_ptr **16** / fnptr **10** / pmf **2** / misc **17**；`suggested_fix` 分布 bitcast_via_ulong **16** / addr_of_member **12** / none **17**；按 value_to_ptr 优先排序。

反证：`pal3/src/Combat/CCBRoleState.cpp:258` 的 `m_SlotWidgets` 注解为 `UIWnd`（值对象）；decomp `CCBRoleState_LayoutSlotPanelAuchar_0046d770.json` 原文 `void (__thiscall **m_SlotWidgets)(UIWnd *, _DWORD); ... (*m_SlotWidgets)(&this->m_SlotWidgets, pData);` 是对值对象 vptr 的二次解释，成员类型本身正确。

| # | 族 | 站点 | 生成行（截断） | 判定 |
|---|---|---|---|---|
| 1 | fnptr | `pal3/src/Combat/CCBRoleState.cpp:258` | `m_SlotWidgets = (void (**)(UIWnd *, _DWORD))this->m_SlotWidgets;` | 生成端伪 cast：decomp 把类值当函数指针强转，注解成员类型与二进制一致 |
| 2 | ptr->ulong | `pal3/src/Combat/CCBStage.cpp:2249` | `v9 = *(int (**)(CCBStage *, int))(v8 - 64);` | 生成端伪 cast：从整型/字节槽取函数指针值再赋给整数 |
| 3 | pmf | `pal3/src/Combat/CCBStage.cpp:5248` | `(((CCBStage *)*((CCBStage **)&this->m_rect.right + v19)))->CCBStage::GetProperCurAction((i…` | 生成端 pmf↔cdecl 混用 |
| 4 | fnptr | `pal3/src/Combat/CCBStage.cpp:7901` | `*(gbVec3D *)a2 = *((gbVec3D *(*)(gbVec3D *,  gbOBBox *))gbOBBox::GetCenter)(` | 生成端伪 cast：decomp 把类值当函数指针强转，注解成员类型与二进制一致 |
| 5 | pmf | `pal3/src/Combat/CCBStage.cpp:8300` | `nEffLinker = (int (*)(char *, int))this->m_aTask[0].SubTask[2].nEffLinker;` | 生成端 pmf↔cdecl 混用 |
| 6 | ptr->ulong | `pal3/src/Combat/CCBStageScene.cpp:1684` | `v23[0] = pszRoleDir;` | 生成端伪 cast：从整型/字节槽取函数指针值再赋给整数 |
| 7 | ptr->ulong | `pal3/src/Combat/CCBStageScene.cpp:1770` | `LODWORD(this->m_vecFiveLineup[0].x) = gbLoadLightFile(Buffer);` | 生成端伪 cast：从整型/字节槽取函数指针值再赋给整数 |
| 8 | misc | `pal3/src/Effect/CEffModel.cpp:116` | `return v1->CEffModel::CEffModel();` | 生成端/decomp 伪值（返回值或类值 cast），非注解类型错 |
| 9 | misc | `pal3/src/GameBase/GRPinput.cpp:830` | `*v8 = (IDirectInputDevice8)(*(_BYTE *)&v9 - 1);` | 生成端/decomp 伪值（返回值或类值 cast），非注解类型错 |
| 10 | fnptr | `pal3/src/GameBase/GRPinput.cpp:1789` | `((void (*)(GRPinput *, int, int, _DWORD))this->m_lpDI[24])(this, 1001, 406, 0);` | 生成端伪 cast：decomp 把类值当函数指针强转，注解成员类型与二进制一致 |
| 11 | fnptr | `pal3/src/GameBase/GRPinput.cpp:1804` | `((void (*)(GRPinput *, int, int, _DWORD))this->m_lpDI[24])(this, 1001, 405, 0);` | 生成端伪 cast：decomp 把类值当函数指针强转，注解成员类型与二进制一致 |
| 12 | fnptr | `pal3/src/GameBase/GRPinput.cpp:1839` | `((void (*)(GRPinput *, int, int, _DWORD))this->m_lpDI[24])(this, 1001, 547, 0);` | 生成端伪 cast：decomp 把类值当函数指针强转，注解成员类型与二进制一致 |
| 13 | fnptr | `pal3/src/GameBase/GRPinput.cpp:1854` | `((void (*)(GRPinput *, int, int, _DWORD))this->m_lpDI[24])(this, 1001, 546, 0);` | 生成端伪 cast：decomp 把类值当函数指针强转，注解成员类型与二进制一致 |
| 14 | misc | `pal3/src/GameBase/InputSystem.cpp:36` | `v5 = nIndex - 1;` | 生成端/decomp 伪值（返回值或类值 cast），非注解类型错 |
| 15 | float->ptr | `pal3/src/GameBase/PAL3.cpp:1223` | `COERCE_VOID_THISCALL_DWORD_DWORD_(g_pCameraCtrl->m_pCamera->fov)(g_pCameraCtrl, 1);` | 生成端伪 cast：float 值强转指针 |
| 16 | fnptr | `pal3/src/GameBase/PAL3.cpp:1273` | `WndClass.lpfnWndProc = WinProc;` | 生成端伪 cast：decomp 把类值当函数指针强转，注解成员类型与二进制一致 |
| 17 | unsigned int->ptr | `pal3/src/GameBase/PAL3.cpp:1322` | `g_DrvInfo.hgfxwnd = (unsigned int)Window;` | 生成端伪 cast：整数强转指针 |
| 18 | misc | `pal3/src/GameBase/PAL3.cpp:2444` | `*(v3 - 2) = pNewBuffer;` | 生成端/decomp 伪值（返回值或类值 cast），非注解类型错 |
| 19 | misc | `pal3/src/GameBase/SoundContext.cpp:39` | `this[431] = (SoundContext)v6;` | 生成端/decomp 伪值（返回值或类值 cast），非注解类型错 |
| 20 | misc | `pal3/src/GameBase/SoundContext.cpp:42` | `this[432] = (SoundContext)v8;` | 生成端/decomp 伪值（返回值或类值 cast），非注解类型错 |
| 21 | fnptr | `pal3/src/Misc/RoleAtt.cpp:113` | `v9 = (void (**)(RoleAtt *, _DWORD))this->id;` | 生成端伪 cast：decomp 把类值当函数指针强转，注解成员类型与二进制一致 |
| 22 | int->ptr | `pal3/src/Misc/SaleUI.cpp:284` | `*(int **)((char *)v7 + (_DWORD)arg0a + this->m_inputSlotStates.dword[40]) = (int *)(99 - v…` | 生成端伪 cast：int 值强转指针 |
| 23 | int->ptr | `pal3/src/Misc/SaleUI.cpp:286` | `*(int **)((char *)v7 + (_DWORD)arg0a + this->m_inputSlotStates.dword[40]) = (int *)99;` | 生成端伪 cast：int 值强转指针 |
| 24 | char->ptr | `pal3/src/Misc/UI3DModelNode.cpp:262` | `Format[5] = (char)v8;` | 生成端伪 cast：char 值当指针 |
| 25 | fnptr | `pal3/src/Misc/UIBigMap.cpp:282` | `v46 = ((gbVec3D *(*)(gbVec3D *,  gbVec3D *))gbVec3D::operator-)(` | 生成端伪 cast：decomp 把类值当函数指针强转，注解成员类型与二进制一致 |
| 26 | misc | `pal3/src/Misc/UIBigMap.cpp:576` | `v44 = (OpenSceneFile)v16;` | 生成端/decomp 伪值（返回值或类值 cast），非注解类型错 |
| 27 | misc | `pal3/src/Misc/UIBigMap.cpp:725` | `v44 = (OpenSceneFile)v33;` | 生成端/decomp 伪值（返回值或类值 cast），非注解类型错 |
| 28 | int->ptr | `pal3/src/Misc/UIGameFrm.cpp:125` | `v3 = todo_ctor(v2);` | 生成端伪 cast：int 值强转指针 |
| 29 | ptr->ptr | `pal3/src/Misc/UIGameFrm.cpp:549` | `v10 = (UIScenePanel *)operator new(0x379Cu);` | 生成端伪 cast：值/对象反复 cast |
| 30 | ptr->ptr | `pal3/src/Misc/UIGameFrm.cpp:723` | `for ( i = &this->m_aEmotesBytes[52]; *i; i += 568 )` | 生成端伪 cast：值/对象反复 cast |
| 31 | misc | `pal3/src/Misc/gbBinkVideo.cpp:1420` | `result = BinkClose(this->m_hBink);` | 生成端/decomp 伪值（返回值或类值 cast），非注解类型错 |
| 32 | misc | `pal3/src/Misc/gbBinkVideo.cpp:2620` | `return this;` | 生成端/decomp 伪值（返回值或类值 cast），非注解类型错 |
| 33 | float->ptr | `pal3/src/Role/RoleSystem.cpp:1176` | `this->m_FrameA.m_pfather = ((UIWnd *)(unsigned long)(pTargetPos[1]));` | 生成端伪 cast：float 值强转指针 |
| 34 | float->ptr | `pal3/src/Role/RoleSystem.cpp:1177` | `this->m_FrameA.m_childs.m_pData = ((char *)(unsigned long)(pTargetPos[2]));` | 生成端伪 cast：float 值强转指针 |
| 35 | float->ptr | `pal3/src/Role/RoleSystem.cpp:1277` | `this->m_FrameA.m_pfather = ((UIWnd *)(unsigned long)(pPos[1]));` | 生成端伪 cast：float 值强转指针 |
| 36 | float->ptr | `pal3/src/Role/RoleSystem.cpp:1278` | `this->m_FrameA.m_childs.m_pData = ((char *)(unsigned long)(pPos[2]));` | 生成端伪 cast：float 值强转指针 |
| 37 | float->ptr | `pal3/src/Role/RoleSystem.cpp:1428` | `this->m_FrameA.m_pfather = ((UIWnd *)(unsigned long)(pfVal[1]));` | 生成端伪 cast：float 值强转指针 |
| 38 | misc | `pal3/src/Role/RoleSystem.cpp:7178` | `}` | 生成端/decomp 伪值（返回值或类值 cast），非注解类型错 |
| 39 | float->ptr | `pal3/src/Scene/CameraCtrl.cpp:236` | `v7 = fDelta * 60.0f + this->m_fFOV;` | 生成端伪 cast：float 值强转指针 |
| 40 | misc | `pal3/src/Scene/CameraCtrl.cpp:237` | `this->m_fFOV = v7;` | 生成端/decomp 伪值（返回值或类值 cast），非注解类型错 |
| 41 | misc | `pal3/src/Script/PalScript.cpp:5835` | `v6.m_pCurrentTask = (int)this->m_pCurrentTask;` | 生成端/decomp 伪值（返回值或类值 cast），非注解类型错 |
| 42 | ptr->ulong | `pal3/src/UI/PropUI.cpp:1478` | `(((UICaption *)&this->m_btnGroup.m_btnUp.m_benable))->UICaption::SetEnable((int)&unk_C10D3…` | 生成端伪 cast：从整型/字节槽取函数指针值再赋给整数 |
| 43 | fnptr | `pal3/src/UI/StateUI.cpp:2228` | `v7 = v6 + 39808;` | 生成端伪 cast：decomp 把类值当函数指针强转，注解成员类型与二进制一致 |
| 44 | misc | `pal3/src/free_functions.cpp:1523` | `for ( i = 0; i < (int)nIndex; v8 = nIndex )` | 生成端/decomp 伪值（返回值或类值 cast），非注解类型错 |
| 45 | misc | `pal3/src/free_functions.cpp:9365` | `v10 = *(double *)&g_CurrentTime - dbl_1895070;` | 生成端/decomp 伪值（返回值或类值 cast），非注解类型错 |

## §1 为什么改注解不改变这 45 行

- fnptr（9）：生成行把 `this->X`（类值）强转成 `void(**)(...)`；`X` 注解类型正确，C++ 不允许类→函数指针 C cast。
- ptr/float/int→指针（16）：从 `pTargetPos[i]`、`v8-64`、`m_aTask[..].nEffLinker` 等值强转指针；对应成员（`m_fFOV`=float、`id`=DWORD、`m_lpDI`=IDirectInput8*、`m_aEmotesBytes`=uchar[13628]）与二进制一致，改指针会改布局。
- pmf（2）：`CCBStage::GetProperCurAction` 注解 `char __thiscall(8参)` 与 decomp 签名逐字一致，错误来自成员函数地址当 cdecl 指针。
- misc（22）：SDK 返回型（`BinkClose` void）、类值 cast（`(SoundContext)v6`）、`*(double*)&g_CurrentTime` 等。

## §2 读数与边界

- 未跑 codegen/match；改注解 0 条，产物不变。基线 `probe_census` 2026-12-05T05:19:59 C2440=56。
- `binary_size`、注解、`stage5_fixup.py` 均未改；本卡只新增本 doc。

## §3 lead 裁定（①，2026-12-05）

lead 选 ①：按「0 落地、45 全判生成端伪 cast」验收；不扩写域到 stage5；C2440 目标转生成端卡（输入=`data/status/c2440_remaining.json`）。原三选项如下（存档）：

1. 改判：本卡按「45 条全判生成端伪 cast、0 落地」验收；C2440 另开生成端卡（去类值→fnptr C cast，改取 vptr）。
2. 扩写域：允许改 `stage5_fixup.py` 做位型中转（类似 #436 第 7 族），估计消 20–30 条。
3. 缩小口径：只保留可注解项；本卡实测 0 条。
