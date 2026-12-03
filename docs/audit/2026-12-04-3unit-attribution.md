# 179→182：三个「182 时 ok、现在 fail」单元归因

生成时间：2026-12-04T07:33（probe_census）/ 07:36（check/link）
写域：`pipeline/gen/stages/collect.py`、`tests/`、本文。未改注解。

## 0. 结论

- 三个回退单元 = `PalScriptWaitObj.cpp`、`RenderTargetNode.cpp`、`gbLightObj.cpp`，共同根因同一类：
  **collect 把「编译器产物/IDA 消歧名」当成员函数体发射，但类头没有声明（SDK 类无生成头；注解无条目）⇒ C2039**。
- 生成器侧一处修（`pipeline/gen/stages/collect.py`，+16/−1）：无注解身份且名形为 `_Cls_N`/`Adjustor*`，或身份 `role∈{adjustor_thunk,complete_dtor,deleting_dtor}` 而名非 `~` ⇒ 不发射体（计数 `synthetic_skip`）。
- 读数（最终，`probe_census 2026-12-04T07:49:08`）：**229 单元 / ok 182 / fail 47 / 错误 372**；`check` 尾行 `0 new errors + 18 frozen(advisory), 493 warnings — PASS`；`link_probe --check`：`duplicate definitions: 0`、`[link-gate] ✓ 无链接层回归`。
- 对照：修复前 `probe_census 2026-12-04T07:18:30` = 179/229、错误 411。ok +3；sum −39（本卡 3 单元共 −9：2+4+3；其余 −30 为并发卡的注解/生成变化，见 §4）。
- 单测：`tests/test_collect_synthetic_products.py` **6 passed**。文件 sha256：collect.py `0ef052e9…`、tests `99d16358…`、本文 `460df246…`（写入后若再改 doc 以卡面最新 sha 为准）。

## 1. 清单怎么得出（非推测点名）

```
python3 - <<'PY'
import json
def load(p):
    d=json.load(open(p)); s=d.get('s2',d)
    return {r['unit'] for r in s['results'] if r.get('status')=='ok'},
           {r['unit']:r.get('errors') or [] for r in s['results']}
ok0,f0=load('/tmp/census_window_base.json')   # lead clean-window 182 快照
ok1,f1=load('data/status/probe_census.json')  # 修复前 179
reg=sorted(ok0 & set(f1) - ok1)
print(len(reg)); [print(u,[(e['code'],e['msg'][:60]) for e in f1[u][:2]]) for u in reg]
PY
```

输出（修复前）5 条：`PalScriptWaitObj.cpp`、`RenderTargetNode.cpp`、`UIScenePanel.cpp`、`UITitle.cpp`、`gbLightObj.cpp`。
其中 3 条是**同一根因**（本条 §2，可一次修）；`UIScenePanel.cpp`（double→TaskBookUI*）、`UITitle.cpp`（UIFrameContainer* 实参）是另外两个独立根因，不属本批，未动。
**卡面点名的 `CCBStageCam`/`CCBSystem` 在 182 快照里已是 fail（各 1/8 错）**，不是回退单元；它们的归因见 §3（供后续卡）。

## 2. 三个回退单元：首错/生成码/注解/归因

| 单元 | 修复前首错 | 生成码原文（修复前） | 注解 | 归因 |
|---|---|---|---|---|
| `PalScriptWaitObj.cpp` | C2039 `'_ArraySlots' : is not a member`（2 错，C2673 连带） | `pal3/src/Misc/PalScriptWaitObj.cpp:14 int PalScriptWaitObj::_ArraySlots(int a2)`（验收时 decomp 名已被并发导出改回 `sub_44AB40`，同判据覆盖） | `PalScriptWaitObj.json` methods **无 0x0044ab40** | 生成器错发（decomp `PalScriptWaitObj::_ArraySlots`，`_` 前缀=IDA 消歧；体是 adjustor thunk：`return (CCBAIWindow *)sub_44A7D0((char *)&this[-1] + 28, a2);`） |
| `RenderTargetNode.cpp` | C2039 `'_ParticleEffect_0' : is not a member`（4 错） | `pal3/src/Misc/RenderTargetNode.cpp:17 int RenderTargetNode::_ParticleEffect_0(int a2)` | methods **无 0x004bd850** | 同上（体=`ParticleEffect::GetManagedTexture` + `operator delete(this)`，delete 伴生体） |
| `gbLightObj.cpp` | C2039 `'gbLightObj_dtorAdjustorThunk' : is not a member`（3 错） | `pal3/src/Misc/gbLightObj.cpp:91 int gbLightObj::gbLightObj_dtorAdjustorThunk(char a2)` | methods **有 0x0042c8d0**，`role=adjustor_thunk`、`product_of=0x00423860` | 生成器错发（身份是 adjustor thunk 不是源码成员；gbLightObj 是 SDK 类，无生成头） |

四分类法：三条均=**生成器错发**（不是注解缺条目/错类型，也不是真新增）；注解侧无需补条目——这些名字本来就不该出现在源码里。

## 3. 卡面点名但非回退的两单元（归因，供后续卡）

- `CCBStageCam.cpp` C2512 `RoleCamera : no appropriate default constructor`：`CCBStageCam : public RoleCamera`，`gbCamera` SDK 头只有 `gbCamera(gbGfxManager*)`（`include/gbengine/gbCamera.h:116`），`RoleCamera.json` **methods 里无构造函数**，PAL3 decomp 也无 `RoleCamera::RoleCamera` 记录 ⇒ 注解缺条目（需先有 PAL3 侧 ctor VA 探针）。后卡草稿：`RoleCamera | ctor | RoleCamera(gbGfxManager*) | 证据=CCBStageCam ctor 内联体/vtable 初始化点，待探针`
- `CCBSystem.cpp` C2664 `EditorUpdate`：生成码 `pal3/src/Combat/CCBSystem.cpp:1668 (((CCBStage *)this->m_pStage))->CCBStage::EditorUpdate(v3);`，实参 `v3` 在 decomp 里是 float 形，注解 `CCBStage::EditorUpdate` 首参是 `CCBStage *` ⇒ 注解错类型/decomp 载荷形，属独立根因（8 错，非本批）。

## 4. 中途漂移（如实记录）

- 07:33 首轮修完三个单元已 ok；07:40 期间并发 `apply→export` 把这两个函数在 IDA 里的名字从 `_ArraySlots/_ParticleEffect_0` 改回 `sub_44AB40/sub_4BD850`（`asm/pal3/decomp` 文件名同步变），原 `_` 前缀判据失效 ⇒ 07:42 读数回落 ok180。把判据扩到「注解无条目且名形 `sub_`」后恢复 ok182（`tests` 补 1 条）。判据仍是「无身份 + IDA 未命名/消歧名 ⇒ 不是源码成员」，不按类硬编码。

## 5. 修复与读数

- 改动：`pipeline/gen/stages/collect.py` 在 `_e` 解析后、dtor 路由前加判据（§0），并给 `_census` 加 `synthetic_skip`。
- 判据为什么不会误伤普通成员：注解层方法名无 `_` 前缀（命名规则 §1）；`~Cls` 不受第二支影响；dtor 伴生体仍先走 `should_route_dtor`（本判据只拦「名非 `~` 的 role」）。
- 三个单元 2/4/3 错 → **ok**；`ok→fail=0`（同窗口 before/after 逐单元 diff，另两单元 `UIScenePanel`/`UITitle` 保持原状）。
- sum 411→375 的差额：本卡 −9；其余 −27 来自并发卡的注解/生成变化（#393 等），未在本卡声称。

## 6. 边界

- 未改任何 `data/annotations/`；未跑 match（本卡不涉及字节门）；`git status pipeline/gen` 仅 `M stages/collect.py`。
- 下卡建议（见 §3）：RoleCamera ctor 探针、CCBStage::EditorUpdate 签名核。
