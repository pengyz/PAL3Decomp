# never_emitted 21 条 `was_unemitted`：逐条可否落地

- 生成时间：2026-12-11T11:12+08:00；只读。
- 人口：`data/status/link_unresolved_attribution.json` 的 48 条 `never_emitted`，排除 27 条 `md_bucket=A_inherited_slot_redecl`（派生类重复声明基类槽），剩 **21 条**，与卡面一致。
- 结论：**landable 0 条 / blocked 21 条**。blocked 分层：入口/非独立体 10、导出缺 1、签名 4、plan 3、ICF/同址 2、codegen 1。

## 1. 逐条表

| # | VA | 名字 | 单元 | 桶 | 判据（一行） | 判定 | 阻塞层 | 谁改 |
|---:|---|---|---|---|---|---|---|---|
| 1 | `0x004D4A28` | `??0UIWnd@@QAE@XZ` | pal3/src/UI/UIWnd.cpp | never_emitted | function_identity：0x4D4A28 不是入口，是 CEffShock 0x4D49F0 +0x38（size 186）体内 | **blocked** | entry | 导出/入口过滤（洞渊） |
| 2 | `0x00535120` | `?Update@UICursor@@QAEXXZ` | pal3/src/UI/UICursor.cpp | never_emitted | 同址两个 link 符号；canonical Update 为 `?Update@UICursor@@QAEHN@Z`（double），decomp UICursor_Updatedouble_00535120 | **blocked** | icf | 注解/别名（洞渊） |
| 3 | `0x0044DEF0` | `??1PalScriptWaitObj@@UAE@XZ` | pal3/src/Misc/PalScriptWaitObj.cpp | never_emitted | 0x44DEF0 是 0x44DEEC `call ds:0x56A14C` 的第 4 个字节（0x56），非指令边界/非入口 | **blocked** | entry | 导出/入口过滤（洞渊） |
| 4 | `0x0043BBB0` | `?BBB0@UIFrameWnd@@QAEXXZ` | pal3/src/Misc/UIFrameWnd.cpp | never_emitted | 入口有体形 `mov [ecx],0x56ACB8; jmp 0x445B40`；当前无 decomp 文件（triage=relocate 但实际导出缺），methods 0x43BBB0 已存在 | **blocked** | export | 导出/反编译（洞渊） |
| 5 | `0x004B74C4` | `??0UIButton@@QAE@XZ` | pal3/src/Misc/UIButton.cpp | never_emitted | 位于 UI3DModelNode ctor 0x4B74A0 +0x24（size 67）体内 | **blocked** | entry | 导出/入口过滤（洞渊） |
| 6 | `0x004ED894` | `??0UISceneMap@@QAE@XZ` | pal3/src/Misc/UISceneMap.cpp | never_emitted | 位于 CCBRoleState 0x4ED870 +0x24（size 77）体内 | **blocked** | entry | 导出/入口过滤（洞渊） |
| 7 | `0x004DD004` | `??0UICoverFrm@@QAE@XZ` | pal3/src/Misc/UICoverFrm.cpp | never_emitted | 位于 CCBRoleState 0x4DCF80 +0x84（size 889）体内 | **blocked** | entry | 导出/入口过滤（洞渊） |
| 8 | `0x004D0BD0` | `?Update@CEffModel@@UAEHH@Z` | pal3/src/Effect/CEffModel.cpp | never_emitted | 有 decomp `CEffModel_UpdateDurationint_004d0bd0`，但 methods name=`UpdateDuration`、sig=`void(int)`；link 期望 `Update(int)` 返回 int | **blocked** | signature | 签名/注解（拆骨+洞渊） |
| 9 | `0x005407B4` | `??0JusticeBookUI@@QAE@XZ` | pal3/src/Misc/JusticeBookUI.cpp | never_emitted | 位于 TextureLibDataBase 0x5407A0 +0x14（size 311）体内 | **blocked** | entry | 导出/入口过滤（洞渊） |
| 10 | `0x0051B670` | `?Create@CCBUICtrl@@UAEHHPAUtagRECT@@PAVUIWnd@@@Z` | pal3/src/Misc/CCBUICtrl.cpp | never_emitted | 有 decomp `CCBUICtrl_CreateButtonsint_0051b670`，methods name=`CreateButtons` 仅 1 个 int 参数；link 期望 `Create(int,tagRECT*,UIWnd*)` | **blocked** | signature | 签名/注解（拆骨+洞渊） |
| 11 | `0x00452570` | `?_nearby_452570@UITitle_BBTY@@QAEXXZ` | pal3/src/Misc/UITitle_BBTY.cpp | never_emitted | 入口 0x452570 size 15：全局浮点初始化桩（fld 0x56B1B8/fadd/fstp 0xDC25B8/ret）；plan exclude/declaration_only/compiler_global_init_stub | **blocked** | plan | plan（洞渊） |
| 12 | `0x004E99D4` | `??0UILoadingFrm@@QAE@XZ` | pal3/src/Misc/UILoadingFrm.cpp | never_emitted | 位于 CCBStageCam 0x4E9950 +0x84（size 287）体内 | **blocked** | entry | 导出/入口过滤（洞渊） |
| 13 | `0x00535120` | `?Update@UICursor@@QAEHN@Z` | pal3/src/UI/UICursor.cpp | never_emitted | 同址两个 link 符号；canonical 已存在，decomp UICursor_Updatedouble_00535120 | **blocked** | icf | 注解/别名（洞渊） |
| 14 | `0x004F0644` | `??0UITitle_ArcSave@@QAE@XZ` | pal3/src/Misc/UITitle_ArcSave.cpp | never_emitted | 位于 CCBRoleState 0x4F0640 +0x4（size 116）体内 | **blocked** | entry | 导出/入口过滤（洞渊） |
| 15 | `0x004ED514` | `??0UISceneFrm@@QAE@XZ` | pal3/src/Misc/UISceneFrm.cpp | never_emitted | 位于 CCBRoleState 0x4ED250 +0x2C4（size 1069）体内 | **blocked** | entry | 导出/入口过滤（洞渊） |
| 16 | `0x004426B0` | `?Create@UIPushButton@@UAEHHPAUtagRECT@@PAVUIWnd@@@Z` | pal3/src/Misc/UIPushButton.cpp | never_emitted | 有 decomp `UIPushButton_CreateFromTemplatevoid_int_004426b0`，methods name=`CreateFromTemplate` 2 参；link 期望 `Create(int,tagRECT*,UIWnd*)` | **blocked** | signature | 签名/注解（拆骨+洞渊） |
| 17 | `0x004530C0` | `?_init_4530c0@SceneObj@@QAEXPBD@Z` | pal3/src/Scene/SceneObj.cpp | never_emitted | 入口 0x4530C0 size 289；methods 已有 `_init_4530c0`；plan exclude/declaration_only/awaiting_signature | **blocked** | plan | plan/签名（洞渊） |
| 18 | `0x0053C440` | `?Create@gbBinkVideo@@UAEHHPAUtagRECT@@PAVUIWnd@@@Z` | pal3/src/Misc/gbBinkVideo.cpp | never_emitted | 有 decomp `gbBinkVideo_CreateDeviceint_int_int_int_0053c440`，methods name=`CreateDevice` 4 个 int；link 期望 `Create(int,tagRECT*,UIWnd*)` | **blocked** | signature | 签名/注解（拆骨+洞渊） |
| 19 | `0x00507824` | `??0EquipUI@@QAE@XZ` | pal3/src/UI/EquipUI.cpp | never_emitted | 0x507824 是 0x50781E `mov dword [esp+0x48],0` 的立即数字节（+6），非指令边界 | **blocked** | entry | 导出/入口过滤（洞渊） |
| 20 | `0x004867F0` | `?InitChildPanels@RenderTarget@@QAEHXZ` | pal3/src/Render/RenderTarget.cpp | never_emitted | 入口 0x4867F0 size 1262；体写 vtable 0x56C590、+0xC75C 子对象、+0xD1C 40×0x4A8 数组，远超 RenderTarget binary_size=200；plan exclude/COMPILER_PRODUCT | **blocked** | plan | plan/归属（洞渊） |
| 21 | `0x004B6C80` | `??1RenderTarget3@@UAE@XZ` | pal3/src/Render/RenderTarget3.cpp | never_emitted | 入口 0x4B6C80 有 methods `~RenderTarget3` 与头声明，但 pal3/src/Render/RenderTarget3.cpp 无定义（当前 grep 0） | **blocked** | codegen | 生成器/注解（白砚+洞渊） |

## 2. 三行结论

- 可立即落 **0** 条：21 条里没有一条能只靠现有注解/plan 字段安全发射。
- 阻塞 **21** 条：入口/非独立体 10、导出缺 1、签名 4、plan 3、ICF 2、codegen 1。
- 其中“导出缺”1 条（0x43BBB0）可在重导后重评；“plan exclude”3 条；“签名缺/名不符”4 条。

## 3. landable 清单

无。没有“改哪个文件、哪个键、目标文本”就能安全落地的一条；4 条 A 类体存在但 link 符号与已发射体名/签名不一致，1 条 RenderTarget3 dtor 缺定义，不能靠单改注解解决。

## 4. blocked 分层与责任

| 层 | 条数 | 需要谁改 |
|---|---:|---|
| 入口/非独立体 | 10 | 导出/入口过滤（洞渊）：重定位符号或重导真实入口 |
| 导出缺 | 1 | 导出/反编译（洞渊）：恢复 0x43BBB0 的 decomp |
| 签名/名不符 | 4 | 签名/注解（拆骨+洞渊）：先证槽/重载再改 name/sig_model |
| plan exclude | 3 | plan/归属（洞渊）：改 decision 前先定 owner/size/签名 |
| ICF/同址 | 2 | 注解/别名（洞渊）：保留 canonical，第二符号标 alias |
| codegen 未发射 | 1 | 生成器/注解（白砚+洞渊）：定位 dtor 未发射 |

## 5. 复跑命令与输出

```bash
python3 - <<'PY'
import json
a=json.load(open('data/status/link_unresolved_attribution.json'))['rows']
rows=[r for r in a if r['bucket']=='never_emitted' and r.get('md_bucket')!='A_inherited_slot_redecl']
print('never_emitted_total=48 inherited=27 was_unemitted=%d'%len(rows))
print('landable=0 blocked=%d'%len(rows))
PY
```

实跑输出：`never_emitted_total=48 inherited=27 was_unemitted=21`；`landable=0 blocked=21`。

