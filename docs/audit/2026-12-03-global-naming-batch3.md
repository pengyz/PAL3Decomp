# 全局变量语义化第 3 批（#360）

## 0 读数

- 开工前：地址后缀全局 **1926**；`check` 尾行 `0 new errors + 19 frozen(advisory), 492 warnings — PASS`。
- 改名落盘后首跑：`0 new errors + 19 frozen(advisory), 523 warnings — PASS`（+31 为「注解新名 vs IDB 旧名」name_drift 中间态）。
- `apply→export`（`tools/run_apply_export_idalib.py` EXIT=0；锁 `data/status/.PIPELINE.lock` owner=承宇 card=#360，跑完即删）后：`0 new errors + 19 frozen(advisory), 492 warnings — PASS`。
- 地址后缀全局：**1926 → 1895（−31）**。口径=按 `name` 字段正则统计（直接对整行 `grep -c '_[0-9A-F]\{4,\}$'` 得 0，因为行尾是 `"`，故卡面命令等价改写为 name 字段口径）：
  ```bash
  git show HEAD:data/annotations/globals.json | grep -oE '"name": *"[^"]*"' | grep -cE '_[0-9A-F]{4,}"$'   # 1926
  grep -oE '"name": *"[^"]*"' data/annotations/globals.json | grep -cE '_[0-9A-F]{4,}"$'                   # 1895
  ```
- 格式：`json.dumps(d,ensure_ascii=False,indent=1)` 逐字节复现（exact=True）；diff 只出现 `name`/`name_note` 与追加逗号（外加 #359 遗留 1 处 `source` 文本），`type`/`size`/`addr` 零变化。

## 1 落地 31 条（只改 name/name_note）

| # | 地址 | 原名 | 新名 | 档位 | 证据（VA=owner+off 或宽度） | 引用次数 |
|---|---|---|---|---|---|---|
| 1 | `0x00d92785` | `byte_D92785` | `g_bUICoverPending` | B | byte 宽度（decomp LOBYTE 读写）：Actor::DoSceneTransition@0x004…183 从场景缓冲 v92 写入；UIGameFrm::Load@…16 读它决定是否跳过读档、UICoverFrm::OnMessageEx@…12 置1。 | 6 |
| 2 | `0x00bfda40` | `byte_BFDA40` | `g_bRoleFadeInFlag` | B | byte 宽度：PalScript::Op_RoleFadeIn 写脚本参数、Actor::DoSceneTransition 从 v61[19] 灌入；PAL3::Render 在 g_pDropGroup 时读。 | 5 |
| 3 | `0x00c1171c` | `dword_C1171C` | `g_nScriptFadeDistance` | B | int 宽度：PalScript::Op_FadeOut 写入脚本参数；PAL3::CheckViewCollision/Update、RoleSystem::UpdateTransform、CameraCtrl::InitPathState 均置哨兵 0x7FFFFFFF。 | 5 |
| 4 | `0x00bfda41` | `byte_BFDA41` | `g_bSwitch2MenuFlag` | B | byte 宽度：PalScript::Op_Switch2Menu 写脚本参数、Actor::DoSceneTransition 从 v61[18] 灌入；PAL3::Render 读。 | 4 |
| 5 | `0x00d8c2b8` | `byte_D8C2B8` | `g_ScriptMgrStringBuffer` | B | 对象宽度：PalScriptMgr::Update 把该地址当 String 对象（String::_Tidy(byte_D8C2B8,1)、[+4]/[+8]/[+12] 取指针/计数）；注：注解类型 GRPinput 与此用法不符，另案处理。 | 4 |
| 6 | `0x00dba240` | `dword_DBA240` | `g_nArcSaveMoney` | A | UITitle_ArcSave::OnMessage case0x403 以 dword_DBA240 作存档金额判据；同一性 VA 0x00dba240 = g_gamefrm(0x00db9fd0)+0x270，成员 m_nPlayerMoney(int)；PalScript::Op_CEft_Pos 写入脚本参数。 | 3 |
| 7 | `0x0056c548` | `off_56C548` | `g_apsSaveSlotNames` | B | 指针表：CameraCtrl::ProcessSaveSlotNav 以 m_nBlendWeight(0..7) 索引取值作存读档名；RenderTarget::OnRender 同址按元素扫描 ID。 | 2 |
| 8 | `0x0056f1f4` | `off_56F1F4` | `g_apsSwordMenuNames` | B | 指针表基址：SwordUI::OnMessage 取 &off_56F1F4 后按索引遍历菜单项。 | 2 |
| 9 | `0x00bfdb78` | `byte_BFDB78` | `g_bScriptObjArrayInited` | B | byte 延迟初始化标志：InitScriptObjArray 第3行 (byte&1)==0 守卫、第5行置位。 | 2 |
| 10 | `0x00c11424` | `dword_C11424` | `g_fCameraResetParam` | B | int 宽度：CameraCtrl::ResetSceneMgrParams 置0；未发现读取点，暂按复位参数命名。 | 2 |
| 11 | `0x00c11428` | `dword_C11428` | `g_fCameraBoundZ` | B | int 宽度：CameraCtrl::UpdateInternal 第264行 LODWORD(pBounds.z)=dword_C11428；ResetSceneMgrParams 置0。 | 2 |
| 12 | `0x00d8bbf0` | `dword_D8BBF0` | `g_vBigMapRoleAxisX` | A | UIBigMap::RenderRole 置0 后作 gbVec3D.x 参与 SetTwoVector/Rotate；VA= g_ScriptSystemData+0x8d8，成员 m_nTodo_8D8(float)。 | 2 |
| 13 | `0x00dba244` | `dword_DBA244` | `g_nArcSaveMoneyAdd` | A | PalScript::Op_FadeNormal 写入脚本参数；VA= g_gamefrm+0x274，成员 m_nMoneyAdd(int)。 | 2 |
| 14 | `0x00dba24c` | `dword_DBA24C` | `g_nArcSaveStorePriceMod` | A | gbBinkVideo::LoadScreenScene 用它做 PalScriptMgr 销毁参数（类型被误读）；VA= g_gamefrm+0x27c，成员 m_nStorePriceMod(int)。 | 2 |
| 15 | `0x00dba254` | `dword_DBA254` | `g_nArcSaveReputation` | A | PalScript::Op_SetBigMapElement 写入脚本参数、MiniGame2Update 作 PalScriptMgr 销毁参数；VA= g_gamefrm+0x284，成员 m_nReputation(int)。 | 2 |
| 16 | `0x017a7e58` | `stru_17A7E58` | `g_vShockAxisX` | B | gbVec3D 宽度（12B，_QWORD清零后写 z=1.0）：CEffShock::sub_4D4110 作 Rotate 的 x 轴向量。 | 2 |
| 17 | `0x017a7e68` | `stru_17A7E68` | `g_vShockAxisY` | B | gbVec3D 宽度：同上，作 Rotate 的 y 轴向量（y=1.0）。 | 2 |
| 18 | `0x017a7e78` | `stru_17A7E78` | `g_vShockAxisZ` | B | gbVec3D 宽度：同上，作 Rotate 的 z 轴向量（x=1.0）。 | 2 |
| 19 | `0x017aaee0` | `byte_17AAEE0` | `g_bCircleSetInited` | B | byte 延迟初始化标志：CCBCamControl::UpdateCircleSet (byte&1)==0 守卫并置位。 | 2 |
| 20 | `0x017b3ed0` | `byte_17B3ED0` | `g_bSoundListInited` | B | byte 延迟初始化标志：gbBinkVideo::GetSoundList (byte&1)==0 守卫并置位。 | 2 |
| 21 | `0x01895558` | `byte_1895558` | `g_bStageParamInited` | B | byte 延迟初始化标志：CCBStage::SetParam (byte&1)==0 守卫并置位。 | 2 |
| 22 | `0x00d8b314` | `byte_D8B314` | `g_pSceneBufferEnd` | B | 指针/循环上界：Scene::Destroy 以 &byte_D8B314 为遍历终点（v2 按 123289 步进）。 | 1 |
| 23 | `0x00d8bbc0` | `flt_D8BBC0` | `g_fRoleAnimFrameTime` | B | float 宽度：RoleSystem::SetAnimFrame 写 12.0+12.0=24.0。 | 1 |
| 24 | `0x00d8beec` | `dword_D8BEEC` | `g_pBigMapRoleSystem` | A | UIBigMap::RenderRole 在 buf[140]==27 时把该值当 RoleSystem* 传给 RenderRole；VA= g_ScriptSystemData+0xbd4，成员 m_nTodo_D8BEEC(RoleSystem *)。 | 1 |
| 25 | `0x00d8bef0` | `flt_D8BEF0` | `g_fScriptTimerB` | A | PalScriptMgr::ExecuteOpcode 比较脚本相机边界；VA= g_ScriptSystemData(0x00d8b318)+0xbd8，成员 m_fTimerB(float)。旧名 flt_D8BEF0 且 skip 原因标注与存储不符。 | 1 |
| 26 | `0x00d90060` | `flt_D90060` | `g_fUILBFrameTime` | B | float 宽度：UILBColumn::Destroy 写 12.0+12.0=24.0。 | 1 |
| 27 | `0x00d90064` | `dword_D90064` | `g_fMagicConstant` | B | int 宽度存 float 位型：SetMagicConstant 写 1094713344=12.0f；与 g_fMagicAnimSpeed 同值不同址。 | 1 |
| 28 | `0x00dba248` | `dword_DBA248` | `g_nArcSaveMoneySub` | A | PalScript::Op_SwitchRS 写入脚本参数；VA= g_gamefrm+0x278，成员 m_nMoneySub(int)。 | 1 |
| 29 | `0x00de4c94` | `dword_DE4C94` | `g_fMagicAnimSpeed` | B | int 宽度存 float 位型：SetMagicConstant 写 1094713344(0x41400000=12.0f)。 | 1 |
| 30 | `0x00d8bbf4` | `dword_D8BBF4` | `g_vBigMapRoleAxisY` | A | 同上向量 y 分量：UIBigMap::RenderRole 置0；VA= g_ScriptSystemData+0x8dc，成员 m_nTodo_8DC(float)。 | ? |
| 31 | `0x00d8bbf8` | `dword_D8BBF8` | `g_vBigMapRoleAxisZ` | A | 同上向量 z 分量：UIBigMap::RenderRole 置1.0(0x3f800000)；VA= g_ScriptSystemData+0x8e0，成员 m_nTodo_8E0(float)。 | ? |

## 2 档位口径

- **A 档（10 条）**：`VA = owner + offset` 等式 + owner 成员名/类型（`asm/pal3/ida_structs.json` 实例/成员表）。实例基址：`g_gamefrm=0x00db9fd0`（size 28268）、`g_ScriptSystemData=0x00d8b318`（size 0x1020）。例：`0x00dba240 = 0x00db9fd0 + 0x270 = g_gamefrm.m_nPlayerMoney(int)`；`0x00d8bef0 = 0x00d8b318 + 0xbd8 = g_ScriptSystemData.m_fTimerB(float)`。
- **B 档（21 条）**：无实例成员命中，证据为宽度/对象用法（decomp 首个读写形态 + 指令宽度）：byte 标志 `LOBYTE`/`(byte&1)`、String 对象 `String::_Tidy`、指针表 `(&table)[idx]`。
- **C 档（未落地，1895 条）**：地址后缀但无稳定语义证据，保留 `_hex` 名等后续批次。

## 3 复现命令

```bash
# 前后计数
python3 - <<'EOF'
import json,re
d=json.load(open("data/annotations/globals.json",encoding="utf-8"))
pat=re.compile(r"_[0-9A-F]{4,}$")
print(len([a for a,i in d.items() if isinstance(i,dict) and pat.search(str(i.get("name") or ""))]))
EOF

# check 尾行
python3 pipeline/check_annotations.py 2>&1 | tail -1
# apply→export（需锁）
printf 'owner=承宇 card=#360\n' > data/status/.PIPELINE.lock
PAL3_PROJ=$PWD python3 tools/run_apply_export_idalib.py
rm -f data/status/.PIPELINE.lock
```

## 4 边界

- 只改 `data/annotations/globals.json` 的 `name`/`name_note`；未跑 codegen/match，`pal3/src` 未动；census 由 lead 窗口内跑。
- export 把 31 个新名写进 IDB（`_globals["0xdba240"].name == "g_nArcSaveMoney"`），warning 回到 492；export 期间未提交 `structs/`。
- 引用热度来自 `data/status/global_name_evidence.json`（sites=decomp 引用次数），非本卡新测。
