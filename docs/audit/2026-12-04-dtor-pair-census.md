# dtor 伴生对（`??1`/`??_G`）建模率普查与下一批 10 条建议

> 只读普查。数据源：`asm/pal3/function_identity.json`（`rows[].ann_kind/flags/ann_class/va`）、`data/annotations/structs/*.json`（`methods`/`vtables`）。每节数字同段给片段与输出。

## 1. 分母口径

同一类既有 `complete_dtor` 又有 `deleting_dtor` = **78 对**（地址对口径）；类口径 `complete_dtor` **97 类**、`deleting_dtor` **102 类**；单侧 `??1` **19 类**、单侧 `??_G` **24 类**。

```python
import json,collections
rows=json.load(open("asm/pal3/function_identity.json"))["rows"]
by=collections.defaultdict(lambda:{"c":[],"g":[]})
for r in rows:
    k=r.get("ann_kind") or ""
    if k=="complete_dtor": by[r["ann_class"]]["c"].append(r)
    if k=="deleting_dtor": by[r["ann_class"]]["g"].append(r)
pairs={c:v for c,v in by.items() if v["c"] and v["g"]}
onlyc=[c for c,v in by.items() if v["c"] and not v["g"]]
onlyg=[c for c,v in by.items() if v["g"] and not v["c"]]
print(len(rows), len(pairs), len(onlyc), len(onlyg))
```

输出：`3513 78 19 24`（rows / pairs / only??1 / only??_G）。

## 2. 建模率

判据：`methods[va]` 里存在 `product_of`/`declaration_only`/`role` 任一字段即算「显式建模」。

- 78 对两侧 `methods` 条目都在：**78**；显式建模：**0**（0%）；隐式形态（两条目都叫 `~X`、靠 flags 区分）：**78**（100%）。
- `vtables[].slots[0].addr == ??_G VA` 的「slot0 锚点可得」对：**21（26.9%）**。
```python
res={}
for c,v in pairs.items():
    d=json.load(open(f"data/annotations/structs/{c}.json"))
    ms=d.get("methods") or {}; cva=v["c"][0]["va"]; gva=v["g"][0]["va"]
    def st(va):
        m=ms.get(va) or {}
        return any(k in m for k in ("product_of","declaration_only","role"))
    slot0=None
    for t in d.get("vtables",[]):
        ss=t.get("slots") or []
        if ss and str(ss[0].get("addr","")).lower()==gva.lower(): slot0=t.get("addr")
    res[c]=(cva,gva,st(cva) or st(gva),slot0)
print(len(res), sum(1 for v in res.values() if v[2]), sum(1 for v in res.values() if v[3]))
```

输出：`78 0 21`（对 / 显式建模 / slot0 锚点）。

## 3. 缺口清单（78 对，按证据可补性排序）

排序键：slot0 锚点有（0）＞无（1），同类按类名。

| # | 类 | ??1 VA | ??_G VA | ??1 注解 | ??_G 注解 | slot0 锚点 |
|---|---|---|---|---|---|---|
| 1 | `AStarPathFinder` | `0x00401050` | `0x00401030` | 有（~AStarPathFinder） | 有（~AStarPathFinder） | 0x0056a600 |
| 2 | `CCBStageCam` | `0x00504080` | `0x00504060` | 有（~CCBStageCam） | 有（~CCBStageCam） | 0x0056fd78 |
| 3 | `CEffCylinder` | `0x004c3dd0` | `0x004c3db0` | 有（~CEffCylinder） | 有（~CEffCylinder） | 0x0056f7c8 |
| 4 | `CEffGrid` | `0x004c9650` | `0x004c9630` | 有（~CEffGrid） | 有（~CEffGrid） | 0x0056f920 |
| 5 | `CEffMeteor` | `0x004cb4c0` | `0x004cb4a0` | 有（~CEffMeteor） | 有（~CEffMeteor） | 0x0056f978 |
| 6 | `CEffModel` | `0x004cfd40` | `0x004cfd20` | 有（~CEffModel） | 有（~CEffModel） | 0x0056f9dc |
| 7 | `CEffQuad` | `0x004d0db0` | `0x004d0d90` | 有（~CEffQuad） | 有（~CEffQuad） | 0x0056fa30 |
| 8 | `CEffQuake` | `0x004d3300` | `0x004d32e0` | 有（~CEffQuake） | 有（~CEffQuake） | 0x0056fa88 |
| 9 | `CEffSParticle` | `0x004d4f20` | `0x004d4f00` | 有（~CEffSParticle） | 有（~CEffSParticle） | 0x0056fb34 |
| 10 | `CEffectSystem` | `0x004c5d70` | `0x004c5d50` | 有（~CEffectSystem） | 有（~CEffectSystem） | 0x0056f824 |
| 11 | `CEffgbParticle` | `0x004c6980` | `0x004c8950` | 有（~CEffgbParticle） | 有（~CEffgbParticle） | 0x0056f8cc |
| 12 | `CScreenModeNode` | `0x0053d3f0` | `0x0053d3d0` | 有（~CScreenModeNode） | 有（~CScreenModeNode） | 0x00570a24 |
| 13 | `GRPinput` | `0x00402bf0` | `0x00402bd0` | 有（~GRPinput） | 有（~GRPinput） | 0x0056a620 |
| 14 | `PalScriptAnimTimer` | `0x00438eb0` | `0x00438e90` | 有（~PalScriptAnimTimer） | 有（~PalScriptAnimTimer） | 0x0056ac08 |
| 15 | `PalScriptBlendTimer` | `0x00411ba0` | `0x00434d50` | 有（~PalScriptBlendTimer） | 有（~PalScriptBlendTimer） | 0x0056abc4 |
| 16 | `PtrArray` | `0x004341e0` | `0x00432960` | 有（~PtrArray） | 有（~PtrArray） | 0x0056ab9c |
| 17 | `Role` | `0x00411ca0` | `0x00411bd0` | 有（~Role） | 有（~Role） | 0x0056a9bc |
| 18 | `SceneObjParam` | `0x00533da0` | `0x00533d80` | 有（~SceneObjParam） | 有（~SceneObjParam） | 0x005708cc |
| 19 | `ScreenEffectMgr` | `0x004be080` | `0x004be060` | 有（~ScreenEffectMgr） | 有（~ScreenEffectMgr） | 0x0056f508 |
| 20 | `ScreenEffectNode` | `0x004b7ce0` | `0x004b7cc0` | 有（~ScreenEffectNode） | 有（~ScreenEffectNode） | 0x0056f450 |
| 21 | `UI3DModelNode` | `0x004b7510` | `0x004b74f0` | 有（~UI3DModelNode） | 有（~UI3DModelNode） | 0x0056f404 |
| 22 | `Actor` | `0x0041f340` | `0x004083b0` | 有（~Actor） | 有（~Actor） | 无 |
| 23 | `CCBControlWindow` | `0x0051acb0` | `0x0051ac90` | 有（~CCBControlWindow） | 有（~CCBControlWindow） | 无 |
| 24 | `CCBFiveNimbusWindow` | `0x00519b60` | `0x00519b40` | 有（~CCBFiveNimbusWindow） | 有（~CCBFiveNimbusWindow） | 无 |
| 25 | `CCBItemWindow` | `0x0051a3b0` | `0x0051a390` | 有（~CCBItemWindow） | 有（~CCBItemWindow） | 无 |
| 26 | `CCBLineupWindow` | `0x0051b180` | `0x0051b160` | 有（~CCBLineupWindow） | 有（~CCBLineupWindow） | 无 |
| 27 | `CCBParabolaWindow` | `0x0051c280` | `0x0051c260` | 有（~CCBParabolaWindow） | 有（~CCBParabolaWindow） | 无 |
| 28 | `CCBResultWindow` | `0x00444ac0` | `0x00444aa0` | 有（~CCBResultWindow） | 有（~CCBResultWindow） | 无 |
| 29 | `CCBRoleState` | `0x00456b80` | `0x00456b60` | 有（~CCBRoleState） | 有（~CCBRoleState） | 无 |
| 30 | `CCBSkillWindow` | `0x0051bc00` | `0x0051bbe0` | 有（~CCBSkillWindow） | 有（~CCBSkillWindow） | 无 |
| 31 | `CCBStage` | `0x0051dda0` | `0x0051dd80` | 有（~CCBStage） | 有（~CCBStage） | 无 |
| 32 | `CCBUI` | `0x00516120` | `0x00516100` | 有（~CCBUI） | 有（~CCBUI） | 无 |
| 33 | `CCBUICtrl` | `0x00519380` | `0x00519360` | 有（~CCBUICtrl） | 有（~CCBUICtrl） | 无 |
| 34 | `CCBUIPanel` | `0x00446200` | `0x004461d0` | 有（~CCBUIPanel） | 有（~CCBUIPanel） | 无 |
| 35 | `EffCallBackNode` | `0x004c3340` | `0x004c34b0` | 有（~EffCallBackNode） | 有（~EffCallBackNode） | 无 |
| 36 | `EquipUI` | `0x00499030` | `0x00498c70` | 有（~EquipUI） | 有（~EquipUI） | 无 |
| 37 | `JusticeBookUI` | `0x005284e0` | `0x005284c0` | 有（~JusticeBookUI） | 有（~JusticeBookUI） | 无 |
| 38 | `LineupUI` | `0x00470f40` | `0x00470f20` | 有（~LineupUI） | 有（~LineupUI） | 无 |
| 39 | `MainEquipUI` | `0x00479680` | `0x00479660` | 有（~MainEquipUI） | 有（~MainEquipUI） | 无 |
| 40 | `MainPropUI` | `0x004912d0` | `0x00490e70` | 有（~MainPropUI） | 有（~MainPropUI） | 无 |
| 41 | `PalScript` | `0x0043a1f0` | `0x00431760` | 有（~PalScript） | 有（~PalScript） | 无 |
| 42 | `ParticleEffect` | `0x004bc790` | `0x004bd850` | 有（~ParticleEffect） | 有（~ParticleEffect） | 无 |
| 43 | `PropUI` | `0x0046d4e0` | `0x0046d4c0` | 有（~PropUI） | 有（~PropUI） | 无 |
| 44 | `RenderTarget` | `0x004bdac0` | `0x00486d00` | 有（~RenderTarget） | 有（~RenderTarget） | 无 |
| 45 | `RoleAtt` | `0x00450eb0` | `0x00450e90` | 有（~RoleAtt） | 有（~RoleAtt） | 无 |
| 46 | `RoleCameraCtrl` | `0x00450ad0` | `0x00450ab0` | 有（~RoleCameraCtrl） | 有（~RoleCameraCtrl） | 无 |
| 47 | `RoleStatePanel` | `0x004a2450` | `0x004a2150` | 有（~RoleStatePanel） | 有（~RoleStatePanel） | 无 |
| 48 | `SaleUI` | `0x0045ae60` | `0x0045ae40` | 有（~SaleUI） | 有（~SaleUI） | 无 |
| 49 | `SceneObj` | `0x00453030` | `0x00453010` | 有（~SceneObj） | 有（~SceneObj） | 无 |
| 50 | `SkillUI` | `0x00525540` | `0x00525520` | 有（~SkillUI） | 有（~SkillUI） | 无 |
| 51 | `StateUI` | `0x00483380` | `0x00483260` | 有（~StateUI） | 有（~StateUI） | 无 |
| 52 | `SwordUI` | `0x004a7690` | `0x004a7670` | 有（~SwordUI） | 有（~SwordUI） | 无 |
| 53 | `TaskBookUI` | `0x00454ba0` | `0x00454980` | 有（~TaskBookUI） | 有（~TaskBookUI） | 无 |
| 54 | `UIAnimateCtrlEX` | `0x00452850` | `0x00452830` | 有（~UIAnimateCtrlEX） | 有（~UIAnimateCtrlEX） | 无 |
| 55 | `UIButton` | `0x0043f970` | `0x0043f950` | 有（~UIButton） | 有（~UIButton） | 无 |
| 56 | `UICaption` | `0x00450370` | `0x0043a7f0` | 有（~UICaption） | 有（~UICaption） | 无 |
| 57 | `UICoverFrm` | `0x0052bd50` | `0x005279d0` | 有（~UICoverFrm） | 有（~UICoverFrm） | 无 |
| 58 | `UIEmote` | `0x0044e5e0` | `0x0044e5c0` | 有（~UIEmote） | 有（~UIEmote） | 无 |
| 59 | `UIFrameContainer` | `0x00442390` | `0x00442370` | 有（~UIFrameContainer） | 有（~UIFrameContainer） | 无 |
| 60 | `UIFrameWnd` | `0x004433c0` | `0x0043bb90` | 有（~UIFrameWnd） | 有（~UIFrameWnd） | 无 |
| 61 | `UIGameFrm` | `0x0044f050` | `0x0044f030` | 有（~UIGameFrm） | 有（~UIGameFrm） | 无 |
| 62 | `UIListBox` | `0x0043dd10` | `0x0043dcf0` | 有（~UIListBox） | 有（~UIListBox） | 无 |
| 63 | `UILoadingFrm` | `0x00450790` | `0x00450770` | 有（~UILoadingFrm） | 有（~UILoadingFrm） | 无 |
| 64 | `UIMap` | `0x004411d0` | `0x004411b0` | 有（~UIMap） | 有（~UIMap） | 无 |
| 65 | `UIPushButton` | `0x004407c0` | `0x004407a0` | 有（~UIPushButton） | 有（~UIPushButton） | 无 |
| 66 | `UIRoleDialog` | `0x004a1410` | `0x004a13f0` | 有（~UIRoleDialog） | 有（~UIRoleDialog） | 无 |
| 67 | `UIRoleSelectDialog` | `0x00529790` | `0x00529770` | 有（~UIRoleSelectDialog） | 有（~UIRoleSelectDialog） | 无 |
| 68 | `UIScene` | `0x0043be30` | `0x0043be10` | 有（~UIScene） | 有（~UIScene） | 无 |
| 69 | `UISceneFrm` | `0x00459260` | `0x00459240` | 有（~UISceneFrm） | 有（~UISceneFrm） | 无 |
| 70 | `UISceneMap` | `0x00450090` | `0x00450070` | 有（~UISceneMap） | 有（~UISceneMap） | 无 |
| 71 | `UIScenePanel` | `0x0043b4d0` | `0x0043b4b0` | 有（~UIScenePanel） | 有（~UIScenePanel） | 无 |
| 72 | `UITitle` | `0x0044ace0` | `0x0044acc0` | 有（~UITitle） | 有（~UITitle） | 无 |
| 73 | `UITitle_ArcSave` | `0x0047bd20` | `0x0047bd00` | 有（~UITitle_ArcSave） | 有（~UITitle_ArcSave） | 无 |
| 74 | `UITitle_BBTY` | `0x00451da0` | `0x00451d80` | 有（~UITitle_BBTY） | 有（~UITitle_BBTY） | 无 |
| 75 | `UITitle_JDHY` | `0x004b0540` | `0x004b0520` | 有（~UITitle_JDHY） | 有（~UITitle_JDHY） | 无 |
| 76 | `UITitle_YXXX` | `0x0047dd90` | `0x0047dd70` | 有（~UITitle_YXXX） | 有（~UITitle_YXXX） | 无 |
| 77 | `UIWnd` | `0x00445b40` | `0x00445b20` | 有（~UIWnd） | 有（~UIWnd） | 无 |
| 78 | `gbBinkVideo` | `0x00524130` | `0x00524110` | 有（~gbBinkVideo） | 有（~gbBinkVideo） | 无 |

```python
order=sorted(res.items(), key=lambda kv:(0 if kv[1][3] else 1, kv[0]))
for i,(c,v) in enumerate(order,1):
    print(i, c, v[0], v[1], v[3] or "-")
```

输出（前 5 行，完整 78 行即上表）：
```
1 AStarPathFinder 0x00401050 0x00401030 0x0056a600
2 CCBStageCam 0x00504080 0x00504060 0x0056fd78
3 CEffCylinder 0x004c3dd0 0x004c3db0 0x0056f7c8
4 CEffGrid 0x004c9650 0x004c9630 0x0056f920
5 CEffMeteor 0x004cb4c0 0x004cb4a0 0x0056f978
```

## 4. 单侧清单

- 只有 `??1`（19）：`OpenBaseFile`、`PAL3`、`UILBColumn`、`ChoseCompose`、`UIBigMap`、`ScreenEffectRingNode`、`EffTargetPool`、`CMeteorChain`、`CEffMgr`、`CEffect`、`C2DSpark`、`C3DSpark`、`CCBAI`、`CCBStageEffect`、`CCBStageScene`、`CCBStageShadow`、`CCBMagicWindow`、`UIRenderObj`、`UICursor`

- 只有 `??_G`（24）：`WeatherEffectNode`、`Camera`、`CameraCtrl`、`RoleSystem`、`gbLightObj`、`PalScriptProgressTimer`、`UIProgressBar`、`UI3DCtrl`、`CCBPanelSlot`、`ArraySlots`、`RenderTarget3`、`PAL3VisNode`、`CEffGroupNode`、`CEffAction`、`CEffObj`、`CEffBink`、`EffBinkNode`、`CEffCallBack`、`RenderTarget2`、`CEffExplosive`、`CEffShock`、`CCBSystem`、`CPK`、`TextureLib`

```python
print(len(onlyc), onlyc)
print(len(onlyg), onlyg)
```

输出：`19 OpenBaseFile, PAL3, UILBColumn, ChoseCompose, UIBigMap, ScreenEffectRingNode, EffTargetPool, CMeteorChain, CEffMgr, CEffect, C2DSpark, C3DSpark, CCBAI, CCBStageEffect, CCBStageScene, CCBStageShadow, CCBMagicWindow, UIRenderObj, UICursor` 与 `24 WeatherEffectNode, Camera, CameraCtrl, RoleSystem, gbLightObj, PalScriptProgressTimer, UIProgressBar, UI3DCtrl, CCBPanelSlot, ArraySlots, RenderTarget3, PAL3VisNode, CEffGroupNode, CEffAction, CEffObj, CEffBink, EffBinkNode, CEffCallBack, RenderTarget2, CEffExplosive, CEffShock, CCBSystem, CPK, TextureLib`（与上两行一一对应）。

## 5. 下一批 10 条建议（按证据强度）

| # | 类 | ??1 / ??_G | slot0 锚点 | 理由 |
|---|---|---|---|---|
| 1 | `AStarPathFinder` | `0x00401050` / `0x00401030` | `0x0056a600` | 类小（24B）、slot0 明确、无基类歧义 |
| 2 | `GRPinput` | `0x00402bf0` / `0x00402bd0` | `0x0056a620` | 类小、slot0 明确、已在 vtable 族 |
| 3 | `PalScriptBlendTimer` | `0x00411ba0` / `0x00434d50` | `0x0056abc4` | #242 已改过其 ??1，source 有记录，关系只差字段 |
| 4 | `PtrArray` | `0x004341e0` / `0x00432960` | `0x0056ab9c` | 单类、slot0 明确、无继承 |
| 5 | `PalScriptAnimTimer` | `0x00438eb0` / `0x00438e90` | `0x0056ac08` | 与 BlendTimer 同族，可复用口径 |
| 6 | `UI3DModelNode` | `0x004b7510` / `0x004b74f0` | `0x0056f404` | 类文件已有 vtable 段 |
| 7 | `ScreenEffectNode` | `0x004b7ce0` / `0x004b7cc0` | `0x0056f450` | 类小、slot0 明确 |
| 8 | `ScreenEffectMgr` | `0x004be080` / `0x004be060` | `0x0056f508` | #63 已修过基类子对象，类结构稳定 |
| 9 | `CEffCylinder` | `0x004c3dd0` / `0x004c3db0` | `0x0056f7c8` | #247 已处理其 size 证据，类结构清楚 |
| 10 | `CEffgbParticle` | `0x004c6980` / `0x004c8950` | `0x0056f8cc` | #242 已改名 UpdateFrame_4c8bf0，同族口径可复用 |

```python
for c in ["AStarPathFinder", "GRPinput", "PalScriptBlendTimer", "PtrArray", "PalScriptAnimTimer", "UI3DModelNode", "ScreenEffectNode", "ScreenEffectMgr", "CEffCylinder", "CEffgbParticle"]:
    v=res[c]; print(c, v[0], v[1], v[3])
```

输出（10 行，逐条与上表 slot0 对齐）：
```
AStarPathFinder 0x00401050 0x00401030 0x0056a600
GRPinput 0x00402bf0 0x00402bd0 0x0056a620
PalScriptBlendTimer 0x00411ba0 0x00434d50 0x0056abc4
PtrArray 0x004341e0 0x00432960 0x0056ab9c
PalScriptAnimTimer 0x00438eb0 0x00438e90 0x0056ac08
UI3DModelNode 0x004b7510 0x004b74f0 0x0056f404
ScreenEffectNode 0x004b7ce0 0x004b7cc0 0x0056f450
ScreenEffectMgr 0x004be080 0x004be060 0x0056f508
CEffCylinder 0x004c3dd0 0x004c3db0 0x0056f7c8
CEffgbParticle 0x004c6980 0x004c8950 0x0056f8cc
```


**做法**：每类在两个条目上写 `role=complete_dtor|scalar_deleting_dtor` + `product_of=<对端 VA>`，`name_note` 记 slot0 表地址与 `??_G` 体 `call ??1 + operator delete + ret 4`；每类一条 apply 后 `check`。

## 6. 不覆盖范围

- `RoleAtt`、`CCBUI`：已有 #239/#247 裁决与压制态，不在本批重开。
- `CScreenModeNode`、`UIGameOver` 等 vtable 归属未定类：先等「一址一归属」卡。
- 单侧 19/24 类：缺对端二进制入口，须先找 `??_G` 或 `??1`，不在「建模」范围。
- 折叠载体（空体不同返回型）：一个地址多签名，不按对建模。
- 措辞澄清（P2）：`#242/#247` 的 `UICaption`、`Role` 等只把关系写在 `source`/`name_note` 叙述里，**未写 `product_of` 字段**——所以 §2 的显式建模仍为 0。
