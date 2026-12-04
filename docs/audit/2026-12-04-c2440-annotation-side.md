# C2440 注解侧收口（#430）

复跑（任一命令可直接粘贴）：
```bash
python3 tools/run_apply_export_idalib.py
python3 pipeline/cli.py codegen all
python3 pipeline/cli.py check
python3 - <<'EOF'
import json,re,collections
c=json.load(open('data/status/probe_census.json'))
g=collections.Counter()
for u in c['s2']['results']:
  for e in u.get('errors',[]):
    if e.get('code')=='C2440':
      m=re.search(r"convert from '([^']*)' to '([^']*)'",e.get('msg',''))
      if m:g[(m.group(2),m.group(1))]+=1
print(c['generated_at'],c['s2']['ok'],c['s2']['fail_own'],c['s2']['fail_imported_only'],sum(g.values()))
for k,n in g.most_common(10):print(n,k)
EOF
```

## §1 分族表

开工口径：`probe_census.json` `2026-12-04T22:36:50`，229 单元 / ok185 / C2440 **79** 条。
收口口径：`2026-12-05T00:46:17`，229 单元 / ok **189** / fail_own40 / imported-only **0** / C2440 **67** 条 / 全错误252。

按「目标类型 ← 源表达式」聚合（收口态 67 条 / 44 族；每族给条数、一个代表站点）：

| 条数 | 目标 ← 源 | 代表站点 |
|---:|---|---|
| 8 | `int (__stdcall *)(struct HWND__ *,unsigned int,unsigned int,long)` ← `` | `pal3/src/Combat/CCBRoleState.cpp:2275` |
| 5 | `unsigned long` ← `char *` | `pal3/src/Combat/CCBStageScene.cpp:1684` |
| 4 | `void (__cdecl *)(class GRPinput *,int,int,unsigned long)` ← `struct IDirectInput8A` | `pal3/src/GameBase/GRPinput.cpp:1789` |
| 3 | `char *` ← `int` | `pal3/src/GameBase/PAL3.cpp:3239` |
| 3 | `class UIWnd *` ← `float` | `pal3/src/Role/RoleSystem.cpp:1176` |
| 2 | `char *` ← `float` | `pal3/src/Role/RoleSystem.cpp:1177` |
| 2 | `int` ← `void *` | `pal3/src/GameBase/InputSystem.cpp:36` |
| 2 | `int *` ← `int` | `pal3/src/Misc/SaleUI.cpp:284` |
| 2 | `unsigned long` ← `class gbRenderEffect *` | `pal3/src/Effect/CEffMgr.cpp:623` |
| 2 | `unsigned long` ← `class UIWnd *` | `pal3/src/Role/RoleSystem.cpp:2170` |
| 1 | `char` ← `char *` | `pal3/src/GameBase/PAL3.cpp:2444` |
| 1 | `char *` ← `char` | `pal3/src/Misc/UI3DModelNode.cpp:262` |
| 1 | `class CCBUI *` ← `class UIScenePanel *` | `pal3/src/Misc/UIGameFrm.cpp:549` |
| 1 | `class NPC *` ← `unsigned long` | `pal3/src/Misc/Array.cpp:535` |
| 1 | `class OpenSceneFile` ← `class gbSound3DNode *` | `pal3/src/Misc/UIBigMap.cpp:576` |
| 1 | `class OpenSceneFile` ← `unsigned long *` | `pal3/src/Misc/UIBigMap.cpp:725` |
| 1 | `class PAL3 *` ← `double` | `pal3/src/free_functions.cpp:9365` |
| 1 | `class SoundContext` ← `class PAL_GDB *` | `pal3/src/GameBase/SoundContext.cpp:39` |
| 1 | `class SoundContext` ← `class SkillUI *` | `pal3/src/GameBase/SoundContext.cpp:42` |
| 1 | `float` ← `float *` | `pal3/src/Scene/CameraCtrl.cpp:237` |
| 1 | `float *` ← `float` | `pal3/src/Scene/CameraCtrl.cpp:236` |
| 1 | `int` ← `unsigned int (__thiscall CCBStage::*)(class CCBStage *,int)` | `pal3/src/Combat/CCBStage.cpp:5248` |
| 1 | `int` ← `void` | `pal3/src/Misc/gbBinkVideo.cpp:1420` |
| 1 | `int` ← `union _inline_PalScript_m_pCurrentTask` | `pal3/src/Script/PalScript.cpp:5835` |
| 1 | `int (__thiscall CCBStage::*)(int)` ← `int (__cdecl *)(char *,int)` | `pal3/src/Combat/CCBStage.cpp:8300` |
| 1 | `int *` ← `int ** ` | `pal3/src/Role/RoleSystem.cpp:7178` |
| 1 | `long (__stdcall *)(struct HWND__ *,unsigned int,unsigned int,long)` ← `int (__stdcall *)(struct HWND__ *,unsigned int,unsigned int,long)` | `pal3/src/GameBase/PAL3.cpp:1273` |
| 1 | `struct HWND__ *` ← `unsigned int` | `pal3/src/GameBase/PAL3.cpp:1322` |
| 1 | `struct IDirectInputDevice8A` ← `int` | `pal3/src/GameBase/GRPinput.cpp:830` |
| 1 | `struct gbVec3D *(__cdecl *)(struct gbVec3D *,struct gbOBBox *)` ← `` | `pal3/src/Combat/CCBStage.cpp:7901` |
| 1 | `struct gbVec3D *(__cdecl *)(struct gbVec3D *,struct gbVec3D *)` ← `` | `pal3/src/Misc/UIBigMap.cpp:282` |
| 1 | `unsigned int (__thiscall CCBStage::*)(class CCBStage *,int)` ← `unsigned long` | `pal3/src/Combat/CCBStage.cpp:5246` |
| 1 | `unsigned long` ← `int (__cdecl *)(class CCBStage *,int)` | `pal3/src/Combat/CCBStage.cpp:2249` |
| 1 | `unsigned long` ← `void *` | `pal3/src/Combat/CCBStageScene.cpp:1770` |
| 1 | `unsigned long` ← `class GRPinput *const ` | `pal3/src/GameBase/GRPinput.cpp:801` |
| 1 | `unsigned long` ← `char []` | `pal3/src/GameBase/PAL3.cpp:2430` |
| 1 | `unsigned long` ← `void *[5]` | `pal3/src/GameBase/PAL3.cpp:2431` |
| 1 | `unsigned long *` ← `char *` | `pal3/src/Misc/UIGameFrm.cpp:723` |
| 1 | `unsigned long *` ← `class gbBinkVideo *const ` | `pal3/src/Misc/gbBinkVideo.cpp:2620` |
| 1 | `void (__cdecl ** )(class UIWnd *,unsigned long)` ← `class UIWnd` | `pal3/src/Combat/CCBRoleState.cpp:258` |
| 1 | `void (__cdecl ** )(unsigned long)` ← `void (__cdecl ** )(class RoleAtt *,unsigned long)` | `pal3/src/Misc/RoleAtt.cpp:113` |
| 1 | `void (__cdecl ***  )(unsigned long,int)` ← `void (__cdecl ***  )(int,int)` | `pal3/src/UI/StateUI.cpp:2228` |
| 1 | `void *` ← `class CEffModel` | `pal3/src/Effect/CEffModel.cpp:118` |
| 1 | `void *` ← `float` | `pal3/src/GameBase/PAL3.cpp:1223` |

## §2 落地注解类型修正（6 条，binary_size 全未变）

| # | 键 | 改前 → 改后 | 访问指令/二进制证据 | 依据 |
|---|---|---|---|---|
| 1 | `PalScript.methods["0x00430c10"].sig_model.return` | `_BYTE *` → `PalScript *` | `0x430c10 8b c1 mov eax,ecx` … `0x430c23 c2 08 00 ret 8` | 返回 this；调用点赋 PalScript* 字段（A） |
| 2 | `tagStageSubTask.known_members["0x10"].type` | `ECBStageTaskState` → `int` | `0x5093b7 89 83 04 1a 00 00 mov [ebx+0x1a04],eax`（存 gbCrc32Compute 返回值），前四槽 0x19f4..0x1a00 为 fp[0..3] | 该槽被整型 CRC 与 nVal5 直接写，enum 强类型不成立（A） |
| 3 | `tagStageSubTask.known_members["0x0"].type` | `char *[4]` → `unsigned int[4]` | `0x509383/0x509390/0x50939d/0x5093aa` 依次 `89 83 f4/f8/fc/00 1a 00 00` 存 gbCrc32 结果 | fp 四槽是 32 位哈希，不是 char*（A） |
| 4 | `tagStageTask.known_members["0x4"].type` | `ECBStageTaskState` → `int` | 同构记录 +0x4 由 `eStats=(ECBStageTaskState)(4)`/CRC 路径按 32 位写；0x18 起 SubTask 步长 0x50 | 槽宽 4B 整数，枚举常量仍可比较（A） |
| 5 | `CCBStageScene.known_members["0x264"].type` | `gbVisNode *` → `void *` | `0x5115c5 89 86 64 02 00 00 mov [esi+0x264],eax`，eax=gbLoadLightFile 返回值；SDK `include/gbengine_api.h:1378` 原型即 `void *` | 成员本身无类型信息，使用点显式转 gbVisNode*（B） |
| 6 | `UIButton.known_members["0x4c"].type` | `UIButton::UIBUTTON_STATE` → `int` | +0x4C 只按 32 位整数读写（生成侧 5 条 C2440 为 long/__int64/uint→enum）；全库无对 enum 的取址/成员指针依赖，枚举常量仍用于比较 | 二进制是整数槽，不丢值（B） |

试过又回退：`CEffModel.methods["0x004cfd00"].sig_model.return: void*→CEffModel*` 引出 `CEffQuad.cpp:1 C2555 AllocEffect overriding virtual function differs from CEffObj::AllocEffect`（基类仍 void*，派生不能换返回型），导致 imported-only 1 个单元 ok→fail；已回退，故不计入 6 条。`CEffMgr` 0x8/0xc/0x10/0x14 新增 `gbRenderEffect*` 同理会引出 CCBCamControl `float←gbRenderEffect*`，也回退。

`binary_size` 对照（HEAD→当前）：PalScript 2176、tagStageSubTask 80、tagStageTask 2632、CCBStageScene 1012、UIButton 84，全部相同。

## §3 判为生成器缺口（归 #429，不在本卡改 pipeline）

| # | 族 | 条数 | 机制 |
|---|---|---:|---|
| 1 | `HWND 回调指针 ← 空` | 8 | 生成器把空函数指针常量发成空字符串再强转，源表达式丢失 |
| 2 | `unsigned long ← char*` | 5 | 生成器对 LODWORD/指针转 DWORD 不发显式 cast |
| 3 | `DI 回调 ← IDirectInput8A` | 4 | 退化结构体值被当函数指针，缺 `(void*)`/回调 cast |
| 4 | `char* ← int` | 3 | 指针算术结果未回写指针类型，直接赋 char* |
| 5 | `class UIWnd* ← float` / `char* ← float` | 5 | 重叠 union 视图与指针槽混用，生成器缺 cast |
| 6 | `unsigned long ← gbRenderEffect*` / `int* ← int` | 4 | 可修但需先有语义证据，暂不硬改 |
| 7 | 其余合并类型 | 余量 | 局部变量类型来自 decomp，非注解类型 |

## §4 读数与门禁

- C2440：79 → **67**（−12）。
- ok：185 → **189**（+4，进口错误 0）；fail_own 40。
- `check`：`0 new errors + 17 frozen(advisory), 500 warnings — PASS`。
- 目标 `C2440 ≤ 60` 仍未达成，差 7 条；剩余大部分为 §3 生成器 cast 族，必须由 #429/后续卡修，注解侧继续硬改会引入类型/覆盖错误（CEffModel、CEffMgr 两次试改已撤回）。
- ok→fail 点名：`pal3/src/Effect/CEffQuad.cpp` 曾因 CEffModel `AllocEffect` 返回型改为 `CEffModel*` 触发 C2555 覆盖冲突（1 条，imported-only），已回退；当前 imported-only=0。

## §5 Lead 正式 amend（2026-12-05 00:53）

#430 按 rev5 收口：认 6 条注解类型修正 + C2440 **79→67**、`ok 189`、`fail_own 40`、`imported 0`；`binary_size` 六个全部未变；`check 0 new errors + 17 frozen(advisory)`。「C2440 ≤60」移交 #429/后续卡，本卡不判该项。

理由：剩余 12 条（67−55 之外）经双方复核均为生成器 cast 族——`HWND` 空回调、`ulong ← char*`、DI 回调、`UIWnd* ← float`；硬改注解会重演 CEffModel（C2555 复合）与 CEffMgr（连带覆盖错误）两次反面教训。本卡职责边界=「注解侧该改的改对」，生成器缺口归 #429；卡面 ≤60 是把两条线目标混写，责任在派卡侧。

## §6 边界

只改 `data/annotations/structs/` 下 5 个文件（PalScript/tagStageSubTask/tagStageTask/CCBStageScene/UIButton），CEffModel 已恢复 HEAD；未改 globals.json/functions.json/pipeline/tests。`git status --porcelain` 本卡新增仅这 5 个 M 与 doc 本身。
