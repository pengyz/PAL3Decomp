# annotation_merge ready 7 落地与 blocked 25 前置（#744）

> 任务：`tsk_01M9SH7ZSE7CKP3VXNWJ2E`（#744）。源表=`data/status/partial_batch5_orders.json` 的
> `annotation_merge`（32 行，`ready` 7 / blocked 25：layout 9 / globals 9 / sig 7）。
> 本轮只改 `data/annotations/structs/*.json` 的 `sig_model.params`，不碰代码与其它字段。

## §1 口径

1. 每条按表里的 `file` 与 `suggested` 落地，且与二进制调用形互证（`evidence` 列=#728/#730/#732 的 RET/栈读）。
2. 参数名：语义不可证时沿用仓库既有 `nVal2..nVal4` 约定（`grep -rho '"name": "nVal[0-9]"' data/annotations/structs | wc` 现有 300+ 条），不发明语义。
3. 最小文本补丁：只在 `sig_model.params` 数组尾部插入，`git diff` 合计 **51 行**（5 个 JSON）。
4. 两态：ON=落 7 条；OFF=`git checkout` 回原 params（同一 IDB/树窗口），只改注解、不改代码。

## §2 ready 7 前后

| 类 | 符号 | VA | before（params） | after（params） |
|---|---|---|---|---|
| Array | `?Copy@Array@@SAPAXPAX@Z` | `0x00411240` | `[{"type":"void *","name":"dst"}]` | 追加 `{"type":"void *","name":"src"}` |
| RoleSystem | `?GetActionByIndex@RoleSystem@@QAEHH@Z` | `0x00414e30` | `[{"type":"int","name":"nParam"}]` | 追加 `{"type":"int","name":"nVal2"}` |
| CCBRoleState | `?GetRoleLevel@CCBRoleState@@QAEHH@Z` | `0x004f39a0` | `[{"type":"int","name":"roleIdx"}]` | 追加 `{"type":"int","name":"nVal2"}` |
| CCBRoleState | `?GetRole@CCBRoleState@@QAEPAXH@Z` | `0x004f2c30` | `[{"type":"int","name":"index"}]` | 追加 `{"type":"int","name":"nVal2"}` |
| Actor | `?StoreParam@Actor@@QAEHHH@Z` | `0x00537510` | `[nVal,nVal2]` | 追加 `{"type":"int","name":"nVal3"}`（共 3） |
| CCBRoleState | `?CheckRoleStatus@CCBRoleState@@QAEHH@Z` | `0x004fa540` | `[roleIdx]` | 追加 `nVal2/nVal3/nVal4`（共 4） |
| CCBSystem | `?GetCmdData@CCBSystem@@QAEPADH@Z` | `0x004db750` | `[idx]` | 追加 `nVal2/nVal3/nVal4`（共 4） |


落盘文件：`Array.json`、`RoleSystem.json`、`CCBRoleState.json`（3 条）、`Actor.json`、`CCBSystem.json`。

## §3 ON 态门禁（15:02 窗口）

| 项 | 读数 | 命令/文件 |
|---|---|---|
| codegen | `S2 cpp: 231/231 ok | own-fail 0` | `/tmp/cg744on2.log:324` |
| census | `generated_at=2026-12-14T15:02:47`，`total=231 ok=231 fail_own=0` | `data/status/probe_census.json` |
| check | `0 new errors, 8 warnings — PASS` | `/tmp/check744on2.log`（尾行） |
| 非门禁 advisory | `[Invariants] D FAIL：Role 无 +0x0 vptr`（非门禁，`[ADVISORY] 恒 exit 0`） | 同上 |

## §4 两态读数（同一 IDB，只切注解）

| 态 | census generated_at | total | ok | fail_own | 备注 |
|---|---|---|---|---|---|
| ON（7 条） | `2026-12-14T15:02:47` | 231 | **231** | 0 | check PASS |
| OFF（还原 params） | `2026-12-14T14:49:38` | 231 | **222** | 9 | C2660 净增 40、C2511 +3、C2664 −55 |

OFF 侧失败点（`/tmp/cg744off.log:364-382`）：`StoreParam`（3 参调用）、`GetRole`/`GetRoleLevel`（2 参）、
`CheckRoleStatus`（4 参）、`GetCmdData`（4 参）等。结论：这 7 条不是美化，是**编译必需**——decomp 调用点已经按 2/3/4 参写。

> 注意：OFF 态是在 IDB 已 apply 过 ON 签名的树上跑 `codegen`；若连 apply/export 一起回退，OFF 应回到 231/231。
> 本卡两态只用于证明「签名与调用形一致」这一因果，不作为长期基线。

## §5 blocked 25 条前置（逐条可转卡）

来源与完整测量（每条：缺什么前置 / 二进制证据 / 处置）见
`docs/audit/2026-12-14-annotation-blocked-prereqs.md` §2；此处嵌入原表，编号一致。

| 1 | `UIGameFrm`<br>`?GetMode@UIGameFrm@@QAEHXZ` | `0x0044ff60` | layout | size=28268；`0x44ff60 mov eax,[ecx+0x38cc]`；`0x38cc=m_nSceneTransition(int)`，编译目标 `0x390c` 落在 `m_aEmotesBytes`@0x38d4..0x6e10（+0x38） | **本卡可给出定谳** | 目标不是独立成员；开「拆 m_aEmotesBytes / 核 0x38cc 前0x40」卡，不直接改 0x38cc |
| 2 | `PalScript`<br>`?GetScriptBufferAddr@PalScript@@QAEHXZ` | `0x00523e70` | layout | size=2176；`0x523e70 mov eax,[ecx+0x6cc]`；0x6cc/0x70c 均在 `m_szDialog2 char[256]`@0x614..0x714（+0xb8/+0xf8），无0x706键 | **本卡可给出定谳** | 开「拆 m_szDialog2 或改 owner」卡；不建0x706/0x70c |
| 3 | `PalScript`<br>`?SaveLoadState@PalScript@@QAEHXZ` | `0x00431c00` | layout | size=2176；`0x431c00 mov eax,[ecx+0x204]`；0x204/0x208 落在 `m_RoleSlotArray`@0x18c..0x510（union，+0x78/+0x7c） | **本卡可给出定谳** | 归 #698 role-slot 元素视图卡；不另建0x204/0x208 |
| 4 | `RoleStatePanel`<br>`?SetEquipSlotData@RoleStatePanel@@QAEHXZ` | `0x004a4fc0` | layout | size=176256；`0x4a4fda mov byte [ecx+0x4b2c],0`；0x4b2c/0x4df9 均落在 `m_par UIParticle[128]`@0x12f8..0x136f8 数组体内 | **本卡可给出定谳** | 开「拆 m_par / 改 owner」卡；不直接改0x4b2c |
| 5 | `PalScript`<br>`?StopSound3D@PalScript@@QAEXXZ` | `0x0042c700` | layout | size=2176；`0x42c700 cmp byte [ecx+0xf4],0x2b`；0xf4=m_bSoundType(uchar)，0x36c 落在 m_RoleSlotArray@0x18c..0x510 | **本卡可给出定谳** | 0xf4保留；0x36c归 role-slot 元素视图卡 |
| 6 | `CCBStageCam`<br>`?LerpToTarget@CCBStageCam@@QAEDXZ` | `0x004e7b50` | layout | size=6272；`0x4e7b50 mov edx,[ecx+0x1f74]`；0x1f74=8052，超出6272（+1780），最后成员0x1280 m_EditorCam[64] | **本卡可给出定谳** | 开「base/尺寸或0x1f74 owner」卡；当前size挡不住目标 |
| 7 | `UIListBox`<br>`?SetItemData@UIListBox@@QAEHH@Z` | `0x0043f690` | layout | size=72；`0x43f694 mov [ecx+0x4a4],eax`；0x4a4=1188，超出72（+1116），最后成员0x44 m_selcolor | **本卡可给出定谳** | 按#685 W2开 UIListBoxBase+派生1288卡；不在72B类上加0x4a4 |
| 8 | `CEffectSystem`<br>`?ResetEffectPool@CEffectSystem@@UAEHXZ` | `0x004c5d80` | layout | size=360；`0x4c5d8f lea edi,[edx+0x1c]`；0x1c/0x20 落在 `m_DefaultUVSet tagUVSet[16]`@0x14..0x114 内 | **本卡可给出定谳** | 开「拆 m_DefaultUVSet/元素步长」卡；不直接加0x1c/0x20 |
| 9 | `Actor`<br>`?GetInnerAnimDuration@Actor@@QAEIH@Z` | `0x0041b9f0` | layout | size=820；`0x41b9f4 add ecx,0x2a8`；0x2a8=m_InnerActor(void*)，0x2b8 在0x2b0..0x2d4洞内（gap 0x24），无键 | **需 IDB UDT 读回** | 读Actor UDT 0x2a8..0x2d4成员；确认m_InnerActor布局后再开卡 |
| 10 | `Actor`<br>`?SetDefaultFOV2@Actor@@QAEHXZ` | `0x00536a50` | globals | 0x5709f0：`00 00 40 41`=12.0f；`mov eax,[0x5709f0]`；精确globals表无此VA，对象=无（.rdata常量池） | **本卡可给出定谳** | 开「源码/生成器用12.0f字面量」卡；不补globals实体 |
| 11 | `Actor`<br>`?SetDefaultFOV@Actor@@QAEHXZ` | `0x00536230` | globals | 0x5708e4：`00 00 40 41`=12.0f；`mov eax,[0x5708e4]`；对象=无（.rdata常量池） | **本卡可给出定谳** | 同一张12.0f常量卡 |
| 12 | `CCBLineupWindow`<br>`?Update_51d590@CCBLineupWindow@@QAEHXZ` | `0x0051d590` | globals | 0x5705a8：`00 00 40 41`=12.0f；`mov eax,[0x5705a8]`；对象=无（.rdata常量池） | **本卡可给出定谳** | 同一张12.0f常量卡 |
| 13 | `Parent_Data`<br>`?_CheckStr@Parent_Data@@QAEHXZ` | `0x0053fe90` | globals | 0x570a68：`00 00 40 41`=12.0f；`mov eax,[0x570a68]`；对象=无（.rdata常量池） | **本卡可给出定谳** | 同一张12.0f常量卡 |
| 14 | `CCBStageShadow`<br>`?Render@CCBStageShadow@@QAEXXZ` | `0x005122f0` | globals | 0x57004c：`00 00 40 41`=12.0f；`mov eax,[0x57004c]`；对象=无（.rdata常量池） | **本卡可给出定谳** | 同一张12.0f常量卡 |
| 15 | `CCBAI`<br>`?CastCureSpecStateSkill@CCBAI@@QAE_NXZ` | `0x004db280` | globals | 0x56fbb0：`00 00 40 41`=12.0f；`mov eax,[0x56fbb0]`；对象=无（.rdata常量池） | **本卡可给出定谳** | 同一张12.0f常量卡 |
| 16 | `Object3D`<br>`?CheckMousePressed@Object3D@@QAE_NXZ` | `0x0047dc70` | globals | 0x56b880：`00 00 40 41`=12.0f；`mov eax,[0x56b880]`；对象=无（.rdata常量池） | **本卡可给出定谳** | 同一张12.0f常量卡 |
| 17 | `CUtil`<br>`?Create@CUtil@@QAE_NXZ` | `0x00523100` | globals | 0x5705f0：`00 00 40 41`=12.0f；`mov eax,[0x5705f0]`；对象=无（.rdata常量池） | **本卡可给出定谳** | 同一张12.0f常量卡 |
| 18 | `CCBStageScene`<br>`?IsFiveLineupUnderMouse@CCBStageScene@@QAE_NXZ` | `0x00511c10` | globals | 0x570028：`00 00 40 41`=12.0f；`mov eax,[0x570028]`；对象=无（.rdata常量池） | **本卡可给出定谳** | 同一张12.0f常量卡 |
| 19 | `PalScriptBlendTimer`<br>`?AccumulateTime@PalScriptBlendTimer@@UAEHHH@Z` | `0x00434d40` | sig | size=13；`fld [esp+4]; fadd [ecx+0xc]; fstp [ecx+0xc]; ret 4`；栈只读1参，函数体无eax返回写；当前sig 2参/BOOL | **需 IDB UDT 读回** | 先读PDB/UDT确认返回型；参数按ret4/1栈参开卡（删1参） |
| 20 | `UITabCtrl`<br>`?SetItemParam@UITabCtrl@@QAEHH@Z` | `0x0046d0a0` | sig | size=47；`mov edx,[esp+8]` + `ret 8`；栈参=2；当前sig 1参 | **本卡可给出定谳** | 开「补第2参」卡；无需IDB |
| 21 | `CCBUICtrl`<br>`?ShowEffect@CCBUICtrl@@QAEHHHH@Z` | `0x00441380` | sig | size=54；`mov edx,[esp+0x18]` + `ret 0x10`；栈参=4；当前sig 3参 | **本卡可给出定谳** | 开「补1参」卡；mangle HHHH=4参数 |
| 22 | `PAL_GDB`<br>`?DlgProcCamera@PAL_GDB@@QAEHPAUHWND__@@IIJ@Z` | `0x004e5ff0` | sig | size=35；`[esp+0x10]/[esp+0xc]/[esp+8]` + `ret 0x10`；栈参=4；当前sig 4参(hDlg/msg/wParam/lParam) | **本卡可给出定谳** | sig无缺；移出blocked_sig，转body/调用形检查 |
| 23 | `CCBSystem`<br>`?HandleMagicCommand@CCBSystem@@QAEDH@Z` | `0x004f70a0` | sig | size=127；`ret 4`；栈参=1；当前sig 1参/char | **本卡可给出定谳** | sig无缺；差异是signedness/体，转generator/类型复核 |
| 24 | `Actor`<br>`?IsAlwaysVisible@Actor@@QAEXH@Z` | `0x004b73e0` | sig | size=8；`mov eax,1; ret 4`；栈参=1；当前sig void(int) | **本卡可给出定谳** | sig参数正确；补mov eax,1体/返回语义，移出blocked_sig |
| 25 | `gbBinkVideo`<br>`?Method@gbBinkVideo@@QAEPAV1@PAK@Z` | `0x0053f4c0` | sig | size=9；`mov eax,ecx; mov [eax],0x570a58; ret`（c3无立即数）；当前sig thiscall/1参；无栈参读取 | **需 Human 裁决** | 确认cdecl vs thiscall与PAK未用参数；不按ret立即数补参 |

分档口径（同文 §3/§4）：**22 条**可直接转卡（layout 9 / globals 9 / sig 4）；
**3 条**需 IDB 或 Human 裁决（`PAL_GDB::DlgProcCamera` 回调形、`gbBinkVideo::Method` cdecl/thiscall、`CCBStageCam` 的返回浮点判别）。

## §6 复现

```bash
# ON
git stash list >/dev/null 2>&1 || true
python3 tools/run_apply_export_idalib.py
python3 pipeline/cli.py codegen all
python3 pipeline/cli.py check --no-write | tail -3
python3 - <<'PY'
import json; d=json.load(open('data/status/probe_census.json'))
print(d['generated_at'], d['s2']['total'], d['s2']['ok'], d['s2']['fail_own'])
PY
# OFF：cp /tmp/t744_bak/*.json data/annotations/structs/ && python3 pipeline/cli.py codegen all
```
