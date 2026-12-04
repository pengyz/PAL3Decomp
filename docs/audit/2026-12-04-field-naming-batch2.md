# 字段语义化批2：N28 463 条分桶 + 25 条方法正名

日期：2026-12-04。口径：`pipeline/check_annotations.py` 的 N28（`_N28_RE` + `_n28_has_addr_basis`），统计范围=structs 的 `methods`+`known_members`。

## 0 复跑命令（可直接粘贴）
```bash
cd /home/peng/workspace/PAL3Decomp
python3 pipeline/cli.py check | grep -E "N28|N27|N16|new errors"
```

owner 分桶用同一 N28 判据重算（`/tmp` 脚本可复跑，结果已冻结进 `field_naming_batch2.json`）：

```bash
python3 - <<'PY'
import json,glob,re,os,collections
R=re.compile(r'_[0-9A-Fa-f]{3,}$')
def basis(n,e):
    b=(str(e.get('name_note') or '')+' '+str(e.get('source') or '')).lower()
    suf=n.rsplit('_',1)[-1].lower()
    return ('0x'+suf) in b or (suf in b and ('addr' in b or '地址' in b or 'va' in b))
rows=[]
for p in glob.glob('data/annotations/structs/*.json'):
    cls=os.path.basename(p)[:-5]; d=json.load(open(p))
    for kind in ('methods','known_members'):
        for k,m in (d.get(kind) or {}).items():
            nm=str(m.get('name') or '')
            if R.search(nm) and not basis(nm,m): rows.append((cls,kind,k,nm))
print('total',len(rows)); print(collections.Counter(x[0] for x in rows))
PY
```

实测：N28 `463 → 438`（−25），N27 111 不变，N16 `declaration_only=0 signature=32 sig=0` 不变，尾行 `0 new errors + 17 frozen(advisory), 500 warnings — PASS`。

## 1 owner 分桶（合计 463）

| owner | 条数 |
|---|---:|

| PalScriptMgr | 45 |
| UIScenePanel | 34 |
| PAL3 | 28 |
| WeatherEffectNode | 16 |
| ScriptSystem | 15 |
| tagRoleActionState | 14 |
| ARC_RoleAtt | 13 |
| RoleSystem | 13 |
| ParticleVisNode | 10 |
| ScriptSystemData | 9 |
| PalScript | 7 |
| tagCombatTimerState | 7 |
| Actor | 6 |
| CCBStage | 6 |
| PropUI | 6 |
| ScriptVM | 6 |
| CCBSystem | 5 |
| CEffGroupNode | 5 |
| Scene | 5 |
| UI3DModelNode | 5 |
| UIItem | 5 |
| UIListBox | 5 |
| CCBStageRole | 4 |
| CUtil | 4 |
| PalScriptSlotStateOverlay | 4 |
| SceneVisNode | 4 |
| tagFormationSceneState | 4 |
| CCBLineupWindow | 3 |
| CCBRoleState | 3 |
| CCBUICtrl | 3 |
| CLoad3DS | 3 |
| CScreenMode | 3 |
| PlayerAtts | 3 |
| UICursor | 3 |
| UIFrameWnd | 3 |
| CCBCamControl | 2 |
| CEffect | 2 |
| Camera | 2 |
| CameraCtrl | 2 |
| NPC | 2 |
| Object | 2 |
| PAL_GDB | 2 |
| PathObj | 2 |
| RenderTarget2 | 2 |
| RenderTargetNode | 2 |
| SceneMgrCamBlock | 2 |
| ScreenEffectNode | 2 |
| UIGameFrm | 2 |
| UIScene | 2 |
| C3DSpark_tagSpark | 1 |
| CAccelCentripetalPolicy | 1 |
| CCBAI | 1 |
| CCBPanelSlot | 1 |
| CCBParabolaWindow | 1 |
| CCBStageCam | 1 |
| CCBStageScene | 1 |
| CCBUIPanel | 1 |
| CCentripetalPolicy | 1 |
| CDamplyCentripetalPolicy | 1 |
| CEffGrid | 1 |
| CEffMeteor | 1 |
| CEffModel | 1 |
| CEffSParticle | 1 |
| CEffShock | 1 |
| CEffectBubble | 1 |
| CEffectSimple | 1 |
| CEffectSystem | 1 |
| CEffgbParticle | 1 |
| CFadeInAlphaPolicy | 1 |
| CFadeOutAlphaPolicy | 1 |
| CG_Scene_ArrayErase | 1 |
| CParticleSystem_ParticleAttribute | 1 |
| CParticleSystem_ParticleUnit | 1 |
| CRandomColorPolicy | 1 |
| CRenderTarget | 1 |
| CRenderTarget2 | 1 |
| CSimpleDirPolicy | 1 |
| CSimplePosPolicy | 1 |
| CameraSystem | 1 |
| Combat | 1 |
| DPINFO___unnamed | 1 |
| ECBRoleSpecState | 1 |
| EffAudioNode | 1 |
| EffBinkNode | 1 |
| EffCallBackNode | 1 |
| EffMultiPassNode | 1 |
| EffectInfo | 1 |
| ExternalStatistics | 1 |
| GeomNode | 1 |
| InputSystem | 1 |
| Iostream_init | 1 |
| LineupUI | 1 |
| Logger | 1 |
| Math | 1 |
| MatrixStack | 1 |
| MeshFxCreator | 1 |
| MiniGame1 | 1 |
| MiniGame2Scene | 1 |
| MvcController | 1 |
| MvcViewport | 1 |
| NameSys_NAMEFLAG | 1 |
| OpenSceneFile | 1 |
| PAL3VisNode | 1 |
| PalScriptIdleObj | 1 |
| ParabolaCalculator_PRBL_STATE | 1 |
| Parent_Data | 1 |
| RenderTarget | 1 |
| RenderTarget4 | 1 |
| RoleCamera | 1 |
| Role_SPECIAL_ACTION | 1 |
| SPECIAL_ACTION | 1 |
| SaleUI_SortData | 1 |
| SceneObj | 1 |
| SceneObj_Common_State | 1 |
| SceneObj_SubObj | 1 |
| ScriptHelper | 1 |
| ScriptObj | 1 |
| SoundContext | 1 |
| SoundSystem | 1 |
| String | 1 |
| TaskMgr_SceneObjParam_SceneObj | 1 |
| TextureLib_Data | 1 |
| TileMap | 1 |
| UIAnimCtrl | 1 |
| UIBase | 1 |
| UIBigDialog | 1 |
| UIButton_UIBUTTON_STATE | 1 |
| UICamera | 1 |
| UICaption | 1 |
| UIInventory | 1 |
| UIListView | 1 |
| UIManager | 1 |
| UIObj | 1 |
| UIParabolaCtrl | 1 |
| UIParticle | 1 |
| UIQuadManager | 1 |
| UIRenderObj | 1 |
| UIRoleDialog | 1 |
| UIRoleSelectDialog | 1 |
| UISceneFace | 1 |
| UISceneFrm | 1 |
| UISceneMap | 1 |
| UISceneObj | 1 |
| UIScrollBar_SB_AREA | 1 |
| UISelectDialog | 1 |
| UISlider | 1 |
| UIStaticFlex_State | 1 |
| UITitle_BBTY | 1 |
| UIWnd | 1 |
| VertPoolMgr | 1 |
| VideoPlayer | 1 |
| _CLOUD | 1 |
| _Console__ConCmd | 1 |
| collision | 1 |
| direction_emitter_graph | 1 |
| elelife_emitter_graph | 1 |
| elerandvec_emitter_graph | 1 |
| emissionrate_emitter_graph | 1 |
| filebuf | 1 |
| gbFileStream | 1 |
| gbGfxManager | 1 |
| gbMeshData | 1 |
| gbRenderEffect_D3D | 1 |
| gbSceneNode | 1 |
| gbVolumeModifier | 1 |
| rgbcolor_particle_graph | 1 |
| rotation_particle_graph | 1 |
| rotmulti_emitter_graph | 1 |
| size_particle_graph | 1 |
| sizemulti_emitter_graph | 1 |
| std | 1 |
| tagEffClass | 1 |
| tagEffMgrData | 1 |
| tagPartyInitView | 1 |
| vertexalpha_particle_graph | 1 |

合计 **463** 条 / 175 个 owner。逐条原始行：`data/status/field_naming_batch2.json` 的 `owner_buckets`（本卡落盘）。

## 2 落地 25 条（只改 name/name_note；vtable slot 同名同步）

| # | 类 | 偏移 | 旧名 | 新名 | 证据1（入口指令原文） | 证据2（独立来源） | 等级 |
|---:|---|---|---|---|---|---|
| 1 | CCBParabolaWindow | 0x0051b950 | `OnMessage_b950` | `OnMessage` | `8b 54 24 04          	mov    edx,DWORD PTR [esp+0x4]` | 直接调用 51b9c0:	e8 8b ff ff ff       	call   0x51b950 | A |
| 2 | UIFrameWnd | 0x00443950 | `Render_3950` | `Render` | `56                   	push   esi` | decomp 函数名 UIFrameWnd::Render_3950(void)（size 24） | B |
| 3 | RenderTargetNode | 0x0054210e | `GetBoundSphere_54210e` | `GetBoundSphere` | `ff 25 a4 a3 56 00    	jmp    DWORD PTR ds:0x56a3a4` | IAT 0x56a3a4 -> ?GetBoundSphere@gbVisNode@@UAEXPAUgbSphere@@@Z!GBENGINE.DLL | B |
| 4 | WeatherEffectNode | 0x00542072 | `EnableShadow_542072` | `EnableShadow` | `ff 25 18 a5 56 00    	jmp    DWORD PTR ds:0x56a518` | IAT 0x56a518 -> ?EnableShadow@gbGeomNode@@UAEXH@Z!GBENGINE.DLL | B |
| 5 | WeatherEffectNode | 0x00542078 | `GetAABBox_542078` | `GetAABBox` | `ff 25 14 a5 56 00    	jmp    DWORD PTR ds:0x56a514` | IAT 0x56a514 -> ?GetAABBox@gbGeomNode@@UAEHPAUgbAABBox@@@Z!GBENGINE.DLL | B |
| 6 | WeatherEffectNode | 0x0054207e | `GetBoundSphere_54207e` | `GetBoundSphere` | `ff 25 10 a5 56 00    	jmp    DWORD PTR ds:0x56a510` | IAT 0x56a510 -> ?GetBoundSphere@gbGeomNode@@UAEXPAUgbSphere@@@Z!GBENGINE.DLL | B |
| 7 | WeatherEffectNode | 0x00542084 | `Reset_542084` | `Reset` | `ff 25 0c a5 56 00    	jmp    DWORD PTR ds:0x56a50c` | IAT 0x56a50c -> ?Reset@gbGeomNode@@UAEXM@Z!GBENGINE.DLL | B |
| 8 | WeatherEffectNode | 0x0054208a | `Update_54208a` | `Update` | `ff 25 1c a3 56 00    	jmp    DWORD PTR ds:0x56a31c` | IAT 0x56a31c -> ?Update@gbGeomNode@@UAEXXZ!GBENGINE.DLL | B |
| 9 | WeatherEffectNode | 0x00542090 | `Attach_542090` | `Attach` | `ff 25 e8 a2 56 00    	jmp    DWORD PTR ds:0x56a2e8` | IAT 0x56a2e8 -> ?Attach@gbGeomNode@@UAEHPAVgbRenderEffect@@@Z!GBENGINE.DLL | B |
| 10 | WeatherEffectNode | 0x00542096 | `AttachSelf_542096` | `AttachSelf` | `ff 25 e4 a2 56 00    	jmp    DWORD PTR ds:0x56a2e4` | IAT 0x56a2e4 -> ?AttachSelf@gbGeomNode@@UAEXPAVgbRenderEffect@@@Z!GBENGINE.DLL | B |
| 11 | WeatherEffectNode | 0x0054209c | `RenderShadowVolume_54209c` | `RenderShadowVolume` | `ff 25 c8 a5 56 00    	jmp    DWORD PTR ds:0x56a5c8` | IAT 0x56a5c8 -> ?RenderShadowVolume@gbGeomNode@@UAEXPAUgbRenderInfoObj@@@Z!GBENGINE.DLL | B |
| 12 | WeatherEffectNode | 0x005420a2 | `Render_5420a2` | `Render` | `ff 25 08 a5 56 00    	jmp    DWORD PTR ds:0x56a508` | IAT 0x56a508 -> ?Render@gbGeomNode@@UAEXPAUgbRenderInfoObj@@@Z!GBENGINE.DLL | B |
| 13 | WeatherEffectNode | 0x005420a8 | `Compute_5420a8` | `Compute` | `ff 25 b8 a5 56 00    	jmp    DWORD PTR ds:0x56a5b8` | IAT 0x56a5b8 -> ?Compute@gbLightObj@@UAEXPAVgbVolModNode@@@Z!GBENGINE.DLL | B |
| 14 | WeatherEffectNode | 0x005420ae | `GetEffectOnPoint_5420ae` | `GetEffectOnPoint` | `ff 25 b4 a5 56 00    	jmp    DWORD PTR ds:0x56a5b4` | IAT 0x56a5b4 -> ?GetEffectOnPoint@gbLightObj@@UAEMABUgbVec3D@@H@Z!GBENGINE.DLL | B |
| 15 | WeatherEffectNode | 0x005420ba | `GetType_5420ba` | `GetType` | `ff 25 ac a5 56 00    	jmp    DWORD PTR ds:0x56a5ac` | IAT 0x56a5ac -> ?GetType@gbLightObj@@UAEHXZ!GBENGINE.DLL | B |
| 16 | WeatherEffectNode | 0x005420cc | `Draw_5420cc` | `Draw` | `ff 25 0c a2 56 00    	jmp    DWORD PTR ds:0x56a20c` | IAT 0x56a20c -> ?Draw@gbRain@@EAEXXZ!GBENGINE.DLL | B |
| 17 | CCBPanelSlot | 0x00442ff0 | `Update_2ff0` | `Update` | `8b 81 9c 00 00 00    	mov    eax,DWORD PTR [ecx+0x9c]` | decomp 函数名 CCBPanelSlot::Update_2ff0(int,int)（size 404） | B |
| 18 | CCBStage | 0x004fbe50 | `Create_be50` | `Create` | `53                   	push   ebx` | 直接调用 512bb2:	e8 99 92 fe ff       	call   0x4fbe50 | A |
| 19 | CEffect | 0x004c88b0 | `UpdateFrame_4c7150` | `UpdateFrame` | `83 e9 0c             	sub    ecx,0xc` | vtable CEffExplosive@None slot0 值=0x004c88b0（原始表项，不以本次slot名为证） | B |
| 20 | ParticleVisNode | 0x00542108 | `Render_542108` | `Render` | `ff 25 8c a2 56 00    	jmp    DWORD PTR ds:0x56a28c` | IAT 0x56a28c -> ?Render@gbParticleEffect@@UAEXPAUgbRenderInfoObj@@@Z!GBENGINE.DLL | B |
| 21 | ParticleVisNode | 0x005420f6 | `Attach_5420f6` | `Attach` | `ff 25 80 a2 56 00    	jmp    DWORD PTR ds:0x56a280` | IAT 0x56a280 -> ?Attach@gbParticleEffect@@UAEHPAVgbRenderEffect@@@Z!GBENGINE.DLL | B |
| 22 | ParticleVisNode | 0x005420f0 | `Update_5420f0` | `Update` | `ff 25 7c a2 56 00    	jmp    DWORD PTR ds:0x56a27c` | IAT 0x56a27c -> ?Update@gbParticleEffect@@UAEXXZ!GBENGINE.DLL | B |
| 23 | ParticleVisNode | 0x005420e4 | `GetBoundSphere_5420e4` | `GetBoundSphere` | `ff 25 74 a2 56 00    	jmp    DWORD PTR ds:0x56a274` | IAT 0x56a274 -> ?GetBoundSphere@gbParticleEffect@@UAEXPAUgbSphere@@@Z!GBENGINE.DLL | B |
| 24 | ParticleVisNode | 0x005420ea | `Reset_5420ea` | `Reset` | `ff 25 78 a2 56 00    	jmp    DWORD PTR ds:0x56a278` | IAT 0x56a278 -> ?Reset@gbParticleEffect@@UAEXM@Z!GBENGINE.DLL | B |
| 25 | ParticleVisNode | 0x005420fc | `AttachSelf_5420fc` | `AttachSelf` | `ff 25 84 a2 56 00    	jmp    DWORD PTR ds:0x56a284` | IAT 0x56a284 -> ?AttachSelf@gbVisNode@@UAEXPAVgbRenderEffect@@@Z!GBENGINE.DLL | B |

> 等级统计：A=2（直接调用）/ B=23（IAT导入名、decomp名、二进制vtable表项）/ C=0。证据2不使用本次同步改出的 slot 名；IAT 名来自 PE 导入表 `original/PAL3.exe`，vtable 仅引原始表项地址。

## 3 改动范围
- 只改 `name`/`name_note`；`type`/`offset`/`binary_size` 未动。
- vtable `slots[].name` 同步为同名（仍是 name 字段），避免槽名与 methods 不一致。
- 未改 globals/pipeline；未跑 codegen/probe。

## 4 未落地与边界
- 剩余 438 条以 `_todo_`/`m_nField_`/`m_nTodo_` 为主，多数是结构体字段，需逐条读写点才能给语义名；本批不批量猜。
- 同名冲突的候选（如 RoleSystem `UpdateTransform`、CCBStage `Update` 已有同名方法）未强改，留待用参数/调用点消歧。

## 5 复跑
```bash
python3 pipeline/cli.py check | grep -E "N28 地址后缀名|N27 占位名|new errors"
```
