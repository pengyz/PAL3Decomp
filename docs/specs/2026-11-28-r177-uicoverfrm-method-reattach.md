
## §10 重挂落定（6 删 / 6 挂，按 #166 §3 定谳表上游证据）

### 10.1 上游证据原文（#166，`docs/audit/2026-11-28-uicoverfrm-method-residue-and-checker.md`）
- §3 表 `TABLE_MD5 4775b75c8a6d94b17e2a7553781b56b8`，六行逐条给出 `max disp`、`≥0x329C`、调用点、目标类成员偏移。
- 2.4 原文：`0x44FF20`「调用点 `sub_437210+31` 先 `mov ecx, offset dword_DB9FD0`（`g_gamefrm`）再 `call sub_44FF20`」；体 `lea edx,[ecx+3908h]`、`add edx,8E0h`、`cmp eax,6`、返回 `[ecx+38D0h]`，对应 UIGameFrm `UIEmote[6]@0x38D0`。
- 2.5/2.6 原文：`0x527230`/`0x527370` 调用者 `sub_526A40` = SkillUI vtable `0x5706CC` 槽6（raw `0x5706E4=0x526A40`），入口 `mov esi,ecx` 后 `mov ecx,esi; call`；体访问 `0x3AAC m_nSlotInitialMode`、`0x3AB8 m_nSlotMode`、`0x1820 m_animState[8]`。
- §3 表另给出 `0x44C8A0/0x44C840` caller `0x44DB70`=UIScenePanel::StopAllSounds、`0x44DB50` 体写 `[ecx+3648h]/[ecx+364Ch]`（=UIScenePanel::m_pCoverTexture）。

### 10.2 删除（UICoverFrm 18→12）：每条原本做什么、为什么不能留
| 地址 | 方法 | 原本行为 | 不能留在 UICoverFrm 的判据（实测） |
|---|---|---|---|
| 0x44C8A0 | UpdateAnimation | 按帧推进动画，写 0x36E8–0x3798 一组字段 | max disp 0x3798 > 类尺寸 0x329C（12,956）；caller 0x44DB70 的 this 是 UIScenePanel |
| 0x44C840 | SetDefaultValues | 复位同一组字段 + 0x3700 UIStatic | 同上，且 0x3700 属 UIScenePanel 成员 |
| 0x44DB50 | SetCoverTexture | 写 `[.3648]=1`、`[.364C]=eax` | 0x364C=UIScenePanel::m_pCoverTexture；调用者以 `ecx=[esi+14C0]` 传入 UIScenePanel 持有对象 |
| 0x44FF20 | FindActiveSlot | 从 +0x3908 按 +0x8E0 扫 6 槽，返回 +0x38D0 | this=`g_gamefrm`（UIGameFrm 全局实例），非 UICoverFrm 任何实例 |
| 0x527230 | UpdateClouds | 云层动画，访问 0x3AA0–0x3AB8 | caller 是 SkillUI vtable 槽6 OnMessage，this=SkillUI |
| 0x527370 | ResetStarFrames | 星框复位，访问 0x3AAA/0x3AAC/0x1820 | 同一 caller（SkillUI OnMessage），this=SkillUI |

- 为什么不能「留在原处只改注释」：六条 `max disp` 全部 ≥0x329C，UICoverFrm 的 sizeof 只有 12,956（0x329C），保留即等于声明越界成员访问；且 caller 的 `ecx` 已实测非本类实例（`g_gamefrm` / SkillUI vtable 槽 / UIScenePanel 方法体），保留只会让生成侧继续发 `UICoverFrm::` 限定调用。
- 落盘 commit：`450db46e2`（UICoverFrm18→12、UIScenePanel16→19、UIGameFrm11→12、SkillUI8→10）；其中 UIScenePanel 部分被 `9faa4b848` 剔除 #165 在飞改动后重写（只保留 3 条 methods 增删），UICoverFrm 部分未再变动。

### 10.3 重挂（三处宿主共 6 条，含 provenance）
| 宿主 | 方法 | 重挂 provenance（写进条目 `evidence`） |
|---|---|---|
| UIScenePanel | 0x44C8A0 UpdateAnimation / 0x44C840 SetDefaultValues / 0x44DB50 SetCoverTexture | caller 0x44DB70（StopAllSounds）与 0x44DFC0（表 0x56B004 槽4 OnMessage）均 `mov ecx,esi`；体访问 0x36E8/0x36EC/0x36F4/0x36F8/0x36FC/0x3700/0x3798 全在 UIScenePanel(0x379C) 内；0x364C=m_pCoverTexture |
| UIGameFrm | 0x44FF20 FindActiveSlot | `mov ecx,offset dword_DB9FD0`（g_gamefrm）+ UIEmote[6]@0x38D0、stride0x8E0、6 槽扫描 |
| SkillUI | 0x527230 UpdateClouds / 0x527370 ResetStarFrames | caller sub_526A40 = SkillUI vtable 0x5706CC 槽6（raw 0x5706E4），`mov ecx,esi`；成员 0x3AAC/0x3AB8/0x1820 |

- 落位形式：`data/annotations/functions/` 目录不存在（实测 `ls` 报无此目录），方法归属的唯一载体是 `structs/*.json` 的 `methods`；因此「重挂」= 在宿主类的 `methods` 下新增条目，自身 `evidence`+`sig_note` 记上游证据与旧模型残留说明。
- 未改任何 `known_members` / `binary_size` / `bases`（`git diff` 可核：UIScenePanel 工作树与 HEAD 相同，仅 methods 在 commit 中变化）。

### 10.4 门禁（本轮实跑，逐段原始 rc）
```
apply   rc=0  0 new errors + 34 frozen(advisory), 111 warnings — PASS
export  rc=0
check   rc=0  0 new errors + 34 frozen(advisory), 111 warnings — PASS
codegen all rc=1  (PalScriptWaitObj 恒红，与本次改动无关)
probe all   rc=1  S2 cpp 160/229 ok | own-fail 69；新失败 1、真新增 2（均在他人写面：EquipUI C2440、SaleUI C2107×4+C2102×2）
match       rc=1  matched 1165/1279 | L1 195 | partial 832 | compile-skip 1
                 [metric] L1 字节 8343 / 重定位覆盖 2332(28.0%) / 隐藏差异 1655(19.8%, 71.0%)
                 ratchet 204→195，population 1232/1348→1165/1279，coverage 101→96 ⇒ 工具判定「可比总体已变化」，未 rebaseline
```
- L1 差值归因（9 条 LOST）：2 条属 #184 的 C2DSpark 尺寸修正（`CreateStars` 28B、`~C2DSpark` 250B，已在该卡记为 open）；1 条是本次重挂的改名（`UICoverFrm::SetCoverTexture`→`UIScenePanel::SetCoverTexture`，函数体未变、按名配对丢身份）；6 条在他人在飞单元（`CCBPanelSlot`/`CCBUIPanel`/`UIPushButton` 的 `??_G` 与函数）。新增 L1 = 0。
- `tools/r7_check/check_class.py UICoverFrm` → `PASS (census陈旧(落位后未刷新)，洞面未核)`，oracle 12,956 / 注解 sizeof 12,956 / 差额 +0。
