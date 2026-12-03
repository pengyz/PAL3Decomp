# 全局语义化第 4 批：地址后缀名按引用次数前 40，落地 27 条

> 卡 #376。按 `decompiled_c` 引用次数排序取地址后缀名前 40；落地 **27** 条语义名（目标 ≥20），
> 每条只改 `name` 并加 `name_note`，`source` 0 改动。地址后缀名计数 **1895 → 1868**（目标 <1880）。
> 前 40 名中 13 条证据不足，列 §5「待证据」，未强改。

## 1. 排序与计数命令

```bash
python3 - <<'PY'
import json,re,glob
g=json.load(open('data/annotations/globals.json'))
pat=re.compile(r'_[0-9A-Fa-f]{5,8}$')
suf={va:r for va,r in g.items() if pat.search(r.get('name',''))}
print('suffix',len(suf))
blob='\n'.join((json.load(open(f)).get('decompiled_c') or '') for f in glob.glob('asm/pal3/decomp/*.json'))
cnt={r['name']:len(re.findall(r'\b'+re.escape(r['name'])+r'\b',blob)) for r in suf.values()}
for n,c in sorted(cnt.items(),key=lambda kv:-kv[1])[:40]: print(c,n)
PY
```

- 开工前计数：`1895`（卡面写 1903；差 8 是卡片生成后其它卡已改的名，见 §4 对账）。
- 落地后：`1868`（`1895-27`）。

## 2. 前 40 名（计数、状态）

| # | 引用 | 旧名 | 状态 |
|---:|---:|---|---|
| 1 | 622 | `dword_17AA450` | 待证据（§5） |
| 2 | 68 | `stru_5D550C` | 落地 `g_effectLogger` |
| 3 | 53 | `stru_1894B78` | 落地 `g_textureLibData` |
| 4 | 35 | `g_todo_BFDA4C` | 待证据（§5） |
| 5 | 26 | `stru_C08160` | 落地 `g_roleStateTable` |
| 6 | 21 | `byte_1010101` | 非全局（常量 0x01010101，§5） |
| 7 | 16 | `g_pCScreenMode_5CF1F4` | 落地 `g_pBgmPathSwordUI_A` |
| 8 | 15 | `g_pCScreenMode_5CF1E8` | 落地 `g_pBgmPathSwordUI_B` |
| 9 | 13 | `dword_DC433C` | 落地 `g_szAttrPercentSuffix` |
| 10 | 12 | `off_5C936C` | 落地 `g_pBgmPathMainPropUI` |
| 11 | 12 | `word_A00552` | 待证据（§5） |
| 12 | 12 | `g_nRenderTarget2State_DE8E24` | 落地 `g_renderTarget2State` |
| 13 | 12 | `g_pRenderEffect_189504C` | 待证据（§5） |
| 14 | 12 | `byte_1895559` | 落地 `g_bEffMgrShutdownRegistered` |
| 15 | 11 | `off_5CADC4` | 落地 `g_pBgmPathEquipUI` |
| 16 | 11 | `g_todo_BFDA50` | 待证据（§5） |
| 17 | 10 | `dword_DE9384` | 待证据（§5） |
| 18 | 10 | `off_5C5EBC` | 落地 `g_pBgmPathStateUI` |
| 19 | 10 | `off_5C775C` | 落地 `g_pBgmPathRenderTarget` |
| 20 | 10 | `g_nRenderTarget2_DE8E0C` | 落地 `g_fRenderTarget2ColorG` |
| 21 | 10 | `byte_17A9924` | 落地 `g_bCCBDisplayInitialized` |
| 22 | 9 | `off_5707D0` | 落地 `g_panelNameTable` |
| 23 | 9 | `g_pCScreenMode_5B46B4` | 落地 `g_pBgmPathSaleUI` |
| 24 | 9 | `g_pCScreenMode_5C7768` | 落地 `g_pBgmPathScriptEvent` |
| 25 | 9 | `off_5D11B8` | 落地 `g_pBgmPathUITitle_A` |
| 26 | 9 | `byte_5DFDEB` | 落地 `g_bDamageScaleTenthEnabled` |
| 27 | 9 | `g_nRenderTarget2_DE8E08` | 落地 `g_fRenderTarget2ColorR` |
| 28 | 9 | `g_nRenderTarget2_DE8E10` | 落地 `g_fRenderTarget2ColorB` |
| 29 | 9 | `g_bCEffCylinderFlag_DE937C` | 落地 `g_bEffCylinderStaticsInited` |
| 30 | 9 | `g_pRenderEffect_1895048` | 待证据（§5） |
| 31 | 9 | `byte_A00602` | 待证据（§5） |
| 32 | 9 | `asc_5B1E74` | 待证据（§5） |
| 33 | 9 | `stru_C0A360` | 待证据（§5） |
| 34 | 9 | `asc_5B74B8` | 待证据（§5） |
| 35 | 8 | `off_5C3EAC` | 落地 `g_pBgmPathLineupUI` |
| 36 | 8 | `off_5C3ED4` | 落地 `g_pBgmPathLineupUI_B` |
| 37 | 8 | `off_5CC7AC` | 落地 `g_pBgmPathRoleStatePanel` |
| 38 | 8 | `g_bRoleSystem_5CEFA9` | 落地 `g_bRoleEquipDirty` |
| 39 | 8 | `off_5D11C0` | 落地 `g_pBgmPathUITitle_B` |
| 40 | 8 | `dword_5D8A58` | 待证据（§5） |

## 3. 落地 27 条（新名 + 证据）

统一证据形态：`name_note` 写 decomp 函数 + 该地址在函数中的用法；`source` 原样保留。

### 3.1 BGM/语音路径（13）
`g_pBgmPathSwordUI_A`/`_B`（SwordUI_OnMessage 两分支，char* 传 `gbBinkVideo::AudioSetPosition`）、`g_pBgmPathSaleUI`（SaleUI_sub_46B4B0）、`g_pBgmPathScriptEvent`（ScriptSystem_ProcessScriptEvent / RenderTarget_OnRender）、`g_pBgmPathMainPropUI`（MainPropUI_OnMessage）、`g_pBgmPathEquipUI`（EquipUI_OnMessage）、`g_pBgmPathStateUI`（StateUI_OnMessage）、`g_pBgmPathRenderTarget`（RenderTarget_OnRender）、`g_pBgmPathUITitle_A`/`_B`（UITitle_JDHY_OnMessage 两分支）、`g_pBgmPathLineupUI`/`_B`（LineupUI_OnMessage 两分支）、`g_pBgmPathRoleStatePanel`（RoleStatePanel_OnMessage case 0xA00103/0xA00104）。

### 3.2 RenderTarget2 状态与 RGB（4）
`g_renderTarget2State`：`RenderTarget2_SceneRoleCallback` 的 bit0/bit1 一次性守卫；`g_fRenderTarget2ColorR/G/B`：同函数 `v8[0..2]` 三连拷贝，float、初值 0.0。

### 3.3 初始化标志与状态（5）
`g_bEffCylinderStaticsInited`（CEffCylinder_Destroy `(flag&1)==0` + atexit）、`g_bEffMgrShutdownRegistered`（CCBUICtrl_DlgProcInput 同形 + atexit(CEffMgr::Reset)）、`g_bRoleEquipDirty`（RoleStatePanel_SetEquipSlotData 置1后 HandleMessage(7)）、`g_bDamageScaleTenthEnabled`（ApplyItemEffect/CalcCombatDamage 为真时 `*0.1`）、`g_bCCBDisplayInitialized`（CCBUICtrl_UpdateDisplay `if(!flag){flag=1;sprintf(g_CCBStageCamBuffer)}`）。

### 3.4 数据/字符串/表（5）
`g_effectLogger`：type=`Logger`(6360B)，`CEffQuad_GetEditorTaskDescription`/`UIWnd_BringWindowToTop` 用 `.m_callbacks[].szName/szDesc` 作字符串源；`g_roleStateTable`：ScriptSystem_UpdateObjects `*(&g+321)` 与 actor+1284 比较回写；`g_szAttrPercentSuffix`：RoleAtt_FormatAttributeText `sprintf("%s%d%%",(char*)&g,…)`；`g_textureLibData`：UIPushButton_LoadResource 以 `TextureLibDataBase*`/`_Texture_Info*` 传 CreateParentData/CalculateUV；`g_panelNameTable`：UIScenePanel_ActivatePanel `(&g)[id]` 传面板虚函数。

## 4. 改动面与对账

```bash
git diff --numstat data/annotations/globals.json        # 见下；含并发卡的既存改动
python3 pipeline/cli.py check | tail -3
```

- 与本卡开工前备份 `/tmp/globals_376_before.json` 逐行 diff：**仅 54 行 `"name"`（27 减 + 27 增）+ 27 行 `"name_note"`**，`"source"` 0 行改动。
- 卡面「1903→<1880」：开工实测 1895（卡片生成后已有 8 条被其它卡改）；落地 27 后 1868，满足 <1880。
- `check` 尾行：`0 new errors + 19 frozen(advisory), 519 warnings — PASS`。warning 数 519（高于 492）来自并发 `pipeline/gen` 改动，本卡只改 globals 名字/说明，未新增 error；若 QA 要求 clean 读数，按 §6 复跑。

## 5. 待证据附录（13 条，不硬改名）

| 旧名 | 为什么待证据 |
|---|---|
| `dword_17AA450` | 622 次全部是 `&g_RoleSlotBuf.dword_17AA450 + N` 的偏移视图，疑似角色槽结构内字段而非独立全局；需先定 g_RoleSlotBuf 布局，改全局名会掩盖成员归属。 |
| `g_todo_BFDA4C` | 作 `MessageBoxA` 父窗口 HWND；main/dialog 身份未定，缺创建点。 |
| `byte_1010101` | 地址是常量 0x01010101，非真实全局；CRT init 误收，需清理而非命名。 |
| `word_A00552` | 作虚函数第2参 `__int16*` 传入，语义（矩形/UV/坐标）缺调用者契约。 |
| `g_pRenderEffect_189504C` / `_1895048` | 仅见 `gbDynVertBuf::RenderUIQuad(...,effect,...)` 两个相邻指针，additive/alpha 角色未定；需写点或资源名证据。 |
| `g_todo_BFDA50` | 战斗对话框 HWND（DestroyWindow 后清0，与 g_hMainWnd 配对），名称需与 UI 创建点一致，暂留。 |
| `dword_DE9384` | 作为 `**` 取虚表+对象指针（CEffectSystem_CEffectSystem），是被间接引用的全局对象槽，真实类型/归属待证。 |
| `byte_A00602` | 作 UIScene::SetShow 参数传入，含义（显示/隐藏初值）缺上下文。 |
| `asc_5B1E74` | `lstrcmpA(...,asc_5B1E74)` 的比较串；内容/用途未在文件内解析（.data 运行时填充）。 |
| `stru_C0A360` | type=`RoleSystem` 的全局实例，但 `g_RoleSystemArray` 家族与单例身份未区分；改名需先定数组边界。 |
| `asc_5B74B8` | `ProcessString(...,(int)asc_5B74B8,...)` 的格式/资源串，内容未证。 |
| `dword_5D8A58` | 作 `SendMessageA(...,0x101B,(LPARAM)&g)` 的参数块，结构未证。 |

## 6. 复跑命令

```bash
cp data/annotations/globals.json /tmp/g.json
python3 - <<'PY'   # 后缀计数
import json,re
g=json.load(open('data/annotations/globals.json'))
print(sum(1 for r in g.values() if re.search(r'_[0-9A-Fa-f]{5,8}$', r.get('name',''))))
PY
python3 pipeline/cli.py check | tail -3
```

边界：本卡未跑 apply/export/codegen/probe/match；写域外零改动；`globals.json` 中并发卡的既存改动未动。
