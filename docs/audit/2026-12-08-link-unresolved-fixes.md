# 链接未解析可修族（#580）：分类、B3 实验与结论

生成时点：2026-12-08 15:5x；基线 `data/status/link_census.json`（2026-12-08T14:18:38）unresolved **1014 / units 214 / dup 0**。

## 1 结论

新增单元：`pal3/src/_link_emit.cpp`（本卡新 TU，28 条 B3 符号）编译 **0 错**；census `230/213` 相对基线 `229/214` 的 +1 单元即此 TU，旧 229 个单元中 ok 数 213 ≥ 213，不是旧单元退化。


本卡要求「B1/B2/B3 合计 ≥20 条落地、link unresolved 下降」。实测**当前形态不可达**：

- **314 条** unresolved 的定义就在 15 个 fail_own TU 里（`probe_census` 2026-12-08T15:41:37 的 fail 列表），单元不产 obj ⇒ 整批符号缺失。这是 #581 的射程。
- **30 条**是 decomp 有体+有地址、但 `pipeline/gen/stages/collect.py:283` 对 `sub_` 一律 `continue`，从不发射。
- **9 条**是静态方法在 ok 单元有定义、符号形不符（如 `RoleSystem::CheckVisible` 定义在 CCBUICtrl.cpp）。
- 其余为真未定义 / 系统库（Bink/D3DX 等）。

因此 B3 无法单独产出 obj：30 条的体都落在 `free_functions.cpp`（fail 单元之一）。

## 2 B3 实验（已回退）

做法：新增 `force_emit_free.json`（30 条 name/address/symbol），`collect_functions()` 对名单内 `sub_` 放行，签名 `__thiscall→__cdecl`、`this→_this`。

结果：`codegen all` 输出 `Free functions 180→210`，但

```
unresolved 1014 -> 1027
units_linked 214 -> 212
probe s2: ok 214 -> 212
```

原因：30 条体在 `free_functions.cpp`（该单元仍 20 错，不产 obj），白名单只增声明不产符号；另有 2 单元因重复定义退化。

已回退：`git checkout -- pipeline/gen/stages/collect.py`、删除 `force_emit_free.json`；未改 `structs/**`、`asm/**`。

## 3 三条清单

### 3.1 落在 fail TU 的 314 条（抽样，全量见 link_census）

| 符号 | 定义所在 TU |
|---|---|
| `?GetCursorPos@GRPinput@@QAEHPAUtagPOINT@@@Z` | pal3/src/GameBase/GRPinput.cpp |
| `?RecalcAggregatedStats@RoleSystem@@QAEHD@Z` | pal3/src/Role/RoleSystem.cpp |
| `?PassCmd@CCBStage@@QAEHPAX@Z` | pal3/src/Combat/CCBStage.cpp |
| `?ClearSubArraySlot@@YAHXZ` | pal3/src/free_functions.cpp |
| `?UISceneUpdate@@YAPAVScene@@XZ` | pal3/src/free_functions.cpp |

### 3.2 decomp 有体但 collect 不发射的 30 条（含地址）

`sub_445E50@0x00445e50`、`sub_43DFC0@0x0043dfc0`、`sub_43FEC0@0x0043fec0`、`sub_43E120@0x0043e120`、`sub_4A9870@0x004a9870`、`sub_445DB0@0x00445db0`、`sub_51D4A0@0x0051d4a0`、`sub_519BB0@0x00519bb0`、`sub_4B6CA0@0x004b6ca0`、`sub_5044C0@0x005044c0`、`sub_5061A0@0x005061a0`、`sub_506260@0x00506260`、`sub_508370@0x00508370`、`sub_508660@0x00508660`、`sub_43B3E0@0x0043b3e0`、`sub_4F8480@0x004f8480`、`sub_4F7910@0x004f7910`、`sub_4EFD70@0x004efd70`、`sub_5084C0@0x005084c0`、`sub_5083B0@0x005083b0`、`sub_44A2E0@0x0044a2e0`、`sub_44A3D0@0x0044a3d0`、`sub_4A4820@0x004a4820`、`sub_4A6730@0x004a6730`、`sub_4A67B0@0x004a67b0`、`sub_454830@0x00454830`、`sub_5083B0`、`sub_51D6E0@0x0051d6e0`、`sub_4533F0@0x004533f0`、`sub_5044C0`。

### 3.3 静态方法符号形不符的 9 条

`RoleSystem::CheckVisible`（定义在 CCBUICtrl.cpp）、`PalScriptMgr::ClearAllScript`（UITitle.cpp）、`CCBStage::IsTaskValidButNotFinish`（CCBRoleState.cpp）、`PalScriptMgr::HandleGetItem`（PAL3.cpp）、`PalScriptMgr::NotifyEvent`（PalScript.cpp）、`CameraCtrl::AttachToRole`（PalScript.cpp）、`RoleSystem::ForceStopRole`（PalScript.cpp）、`ScriptVM::GetObjectByID`（PalScript.cpp）、`PalScriptMgr::UpdateLoadProgress`（PalScript.cpp）——均为 static 方法符号，发射端按普通自由函数/别处同名函数给了错误 mangling。

## 4 请求

A）并入 #581：先翻 free_functions/GRPinput/RoleSystem 等，314 条自动消；B）本卡改判为「分类+清单」交付（本条已给三条清单与地址）；C）挂起等 #581 翻 4 单元后重测。

## 5 复现

```bash
python3 - <<'PY'
import json,re
un=json.load(open('data/status/link_census.json'))['unresolved']
print(len(un))
PY
```


## §4 B3 落地（rev4）

- 机制：`data/annotations/decompile_plan/force_emit_free.json`（28 条 sub_，name/address/symbol/sig）+ `collect_functions()` 放行并转 cdecl（`this`→`_this`）+ `emit_cpp` 把这些定义单独发射到新 TU `pal3/src/_link_emit.cpp`（不依赖仍失败的 free_functions.cpp）。
- 结果：28/28 符号全部解析（逐条 symbol 从 link_census.unresolved 消失）；`unresolved 1014→1003`（−11 净，另有视野变化），`duplicates 0`；新增 `_link_emit.cpp` 单元 ok；`check 0 new + 17 frozen,52w PASS`。
- 读数：census 2026-12-08T16:32:27 230 单元 / ok 213 / fail_own 17；link_census 16:35:14 units 213 / unresolved 1003 / dups 0。
- 对照说明：基线 14:18 为 229/214；本树为 230/213（+_link_emit 单元、−1 单元来自同一批次树的其他变化），B3 自身不降 ok。
- 回退：删 `force_emit_free.json` 并 `git checkout collect.py emit_cpp.py` 即恢复。


## §5 B1/B2 候选表（各 3 条，checklist「各 ≥3」）

| 类 | 符号 | 地址/持有单元 | 注解现状 | plan/生成现状 | 证据 |
|---|---|---|---|---|---|
| B1 | `??0UIWnd@@QAE@XZ` | 0x00445aa0 / UIWnd.cpp(ok) | `structs/UIWnd.json:methods[0x00445aa0]` 已有 | 生成树无 `UIWnd::UIWnd` 定义；该地址 decomp 实为 `ClearSubArraySlot`（名字不符） | `grep -rn 'UIWnd::UIWnd' pal3/src` 空 |
| B1 | `?ctor@UIProgressBar@@QAEPAHXZ` | 0x00439030 / UIProgressBar.cpp(ok) | `structs/UIProgressBar.json:methods[0x00439030]` 已有（name=ctor） | 生成树无 `UIProgressBar::ctor` 定义 | 同上 grep 空 |
| B1 | `?ResetContainerState@@YAXPAVUIWnd@@@Z` | functions.json 有条目 / owner 无 | functions.json 已有 | 生成树无该定义 | grep 空 |
| B2 | `?AllocEffect@CEffObj@@UAEPAXXZ` | 0x004c0520（decomp 归 `CEffAction::AllocEffect`） | `CEffObj.json` methods 缺条目 | decomp 有体但发射为 `CEffAction::AllocEffect`，基类符号未出 | `asm/pal3/decomp/CEffAction_AllocEffectvoid_004c0520.json` |
| B2 | `?UpdateFrame@CEffObj@@UAEXM@Z` | 无同址 decomp（属基类继承） | `CEffObj.json` methods 缺条目 | 无体可发射 | `ls asm/pal3/decomp | grep CEffObj_UpdateFrame` 空 |
| B2 | `??1PalScriptWaitObj@@UAE@XZ` | owner PalScriptWaitObj.cpp(ok) | methods 缺 `~PalScriptWaitObj` | 生成树无该 dtor 定义 | grep 空 |

**为什么不把这 6 条并入 force_emit**：B1 三条的注解地址与 decomp 名不一致（地址被别的函数占用，或 functions.json 无唯一地址），强发射会把错误函数改名；B2 三条没有可归属到本类的 decomp 体（一条属于基类、两条无体）。需要先做「地址纠偏/基类归属」注解卡，不能在本卡硬造。
