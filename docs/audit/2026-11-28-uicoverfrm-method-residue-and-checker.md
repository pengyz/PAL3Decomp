# #166 UICoverFrm 六个旧类方法残留定谳 + 核对器入表

- 卡：`tsk_01M8EZZJPVG8S3HKVYQ8EW`（rev2，writeScopes=`docs/audit/`、`tools/r7_check/`）
- 对象：`UICoverFrm`（落位提交 `14ba2cd40`；注解 size 12,956 / base_size 72 / 14 员 / holes 2 段 1,064B）
- 只读数据；本报告改的只有核对器与报告/生成器。生成器：`docs/audit/2026-11-28-uicoverfrm-method-residue-gen.py`（md5 `fc91e1cb2d54940be9938c417c1c630b`，EXIT=0）。

## §0 结论表

| 地址 | 方法 | max disp | 定谳 |
|---|---|---|---|
| 0x44C8A0 | UpdateAnimation | 0x3798 | 不删；移出 UICoverFrm，重挂 **UIScenePanel** |
| 0x44C840 | SetDefaultValues | 0x3798 | 不删；重挂 **UIScenePanel** |
| 0x44DB50 | SetCoverTexture | 0x364C | 不删；重挂 **UIScenePanel** |
| 0x44FF20 | FindActiveSlot | 0x3908 | 不删；重挂 **UIGameFrm** |
| 0x527230 | UpdateClouds | 0x3AAC | 不删；重挂 **SkillUI** |
| 0x527370 | ResetStarFrames | 0x3AAA | 不删；重挂 **SkillUI** |

六个方法当前都在 `UICoverFrm.json` 的 `methods` 里、`evidence_level=unverified`、无 vtable 槽；max disp 全部 ≥0x329C，均超出 12,956B（0x329C）对象。**结论：它们是旧 14,952B 模型带进来的错挂方法，但方法体真实存在且属于三个真实类，应重挂而不是删除。**

## §1 判据与扫描口径

- max disp：从 `original/PAL3.exe.asm` 各自 `sub_XXXXXX proc` 到 `endp` 的完整函数体，取 `[reg+NNNh]` 最大位移（脚本断言与实测值一一相等）。
- vtable 槽：读注解 `methods[].vtable_slots`，六个均为空。
- 语料限定引用：`asm/pal3/decomp/**.json` 与 `pal3/src/**` 内精确匹配 `UICoverFrm::<Method>`；计数见 §3。
- 归属证据：调用点 `this` 来源（`mov ecx,esi` / `mov ecx,offset …`）+ 目标类成员偏移/尺寸至少两条。

## §2 逐方法定谳

### 2.1 0x44C8A0 UpdateAnimation → UIScenePanel

- **不删**。调用者 `sub_44DB70`（UIScenePanel::StopAllSounds，表 0x56B004；UIScenePanel.methods 在册）在 `asm:120649` 以 `mov ecx,esi` 调用本方法；`sub_44DB70` 自己的 `esi` 是 UIScenePanel。
- 本方法体访问 0x36E8/0x36EC/0x36F4/0x36F8/0x36FC/0x3700/0x3798；UIScenePanel 有 `m_Static_14080@0x3700`（UIStatic）、`m_unk_0x3798`（uchar），对象尺寸 14,236=0x379C 覆盖全部访问；UICoverFrm 仅 0x329C，装不下。
- **删了撞什么**：`pal3/src/Misc/UIScenePanel.cpp`、`pal3/src/Misc/UICoverFrm.cpp` 里的限定调用会缺定义，链接/编译失败；N13c 也会报限定调用契约断。
- **不删写什么**：从 `UICoverFrm.methods` 删除，写入 `UIScenePanel.methods`（`name=UpdateAnimation`，`evidence_level=A-`，`evidence` 写调用点 `L118749` + 成员 0x3700/0x3798）。

### 2.2 0x44C840 SetDefaultValues → UIScenePanel

- **不删**。被 `sub_44DB70`（UIScenePanel::StopAllSounds，`asm:120701`）与 `sub_44DFC0`（表 0x56B004 槽4 OnMessage，`asm:120933`）以 `mov ecx,esi` 调用；两者都是 UIScenePanel 族。
- 体写 0x36E8..0x36FC、0x3700（UIStatic）、0x3798（uchar），并在 0x36F8/0x36FC 写 0x41B570A4/0x44018000 浮点常量；这些成员只在 UIScenePanel 在册。
- 删了撞什么 / 不删写什么：同上；重挂 UIScenePanel，证据两条（两个调用点 + 成员表）。

### 2.3 0x44DB50 SetCoverTexture → UIScenePanel

- **不删**。体只有两条写：`mov byte ptr [ecx+3648h],1`、`mov [ecx+364Ch],eax`；`0x364C` 正是 UIScenePanel 的 `m_pCoverTexture`（int），对象 0x379C 覆盖。
- 调用者 `sub_454590` 在 `asm:131266` 取 `ecx=[esi+14C0]`，`asm:131270` `call sub_44DB50`；`esi` 为 UIScenePanel 宿主，0x14C0 是其持有的子对象/缓存指针。方法语义是设置封面纹理，与 UIScenePanel 的 m_pCoverTexture 一致。
- 删了撞什么 / 不删写什么：同上；重挂 UIScenePanel。0x3648 是 UIScenePanel 0x3646–0x364C 未建模 gap 内的 byte（顺带登记为后续成员细化线索，不在本卡改）。

### 2.4 0x44FF20 FindActiveSlot → UIGameFrm

- **不删**。唯一调用点 `sub_437210+31` 先 `mov ecx, offset dword_DB9FD0`（`g_gamefrm`，UIGameFrm 全局实例）再 `call sub_44FF20`；不是 UICoverFrm 的任何实例。
- 体：`lea edx,[ecx+3908h]`，`cmp dword [edx],0`，`add edx,8E0h`，`cmp eax,6`，返回 `[ecx+38D0h]` 或 `[edx+ecx+38D0h]`；UIGameFrm 有 `UIEmote[6]@0x38D0`（6×0x8E0=13,632），尺寸 28,268，完全吻合。
- 删了撞什么：`pal3/src/Script/PalScript.cpp` 全角色刷新路径会缺 `UICoverFrm::FindActiveSlot` 定义；N13c 断。
- 不删写什么：重挂 UIGameFrm，证据写 `g_gamefrm` 调用点 + UIEmote[6]@0x38D0/stride0x8E0。

### 2.5 0x527230 UpdateClouds → SkillUI

- **不删**。调用者 `sub_526A40` 是 **SkillUI vtable 0x5706CC 槽6 OnMessage**（raw 0x5706E4=0x526A40），入口 `mov esi,ecx`，随后 `mov ecx,esi; call sub_527230`。
- 体访问 0x3AA0/0x3AA4/0x3AA8/0x3AAA/0x3AAC/0x3AB0/0x3AB8；SkillUI 有 `m_nSlotInitialMode@0x3AAC`、`m_nSlotMode@0x3AB8`，尺寸 101,940，覆盖。
- 删了撞什么：`pal3/src/Misc/SkillUI.cpp`（2 处）与 `UICoverFrm.cpp` 调用缺定义；N13c 断。
- 不删写什么：重挂 SkillUI，证据写 vtable 槽 + 成员 0x3AAC/0x3AB8。

### 2.6 0x527370 ResetStarFrames → SkillUI

- **不删**。与 2.5 同一调用者 `sub_526A40`（SkillUI OnMessage），`mov ecx,esi`。
- 体访问 0x3AAA/0x3AAC/0x1820；SkillUI 有 `m_nSlotInitialMode@0x3AAC`、`m_animState[8]@0x1820`。
- 删了撞什么 / 不删写什么：同上；重挂 SkillUI。

### 2.7 若 PMO 不批准重挂时的 name_note 文案（备选，不推荐）

`"旧 14,952B 模型残留：调用点 this 属 UIScenePanel（0x44DB70 StopAllSounds→esi），本类仅 0x329C 装不下，勿按 UICoverFrm 使用。"`
UIGameFrm/SkillUI 两条同构，把目标类与调用点替换即可。保留而不改归属会让 N13a/N13c 继续把错名写进产物，故**不推荐**。

## §3 语料引用（脚本生成，文件+次数）

```
METHODS 6  ALL_GE_329C True  ALL_NO_SLOT True
| 地址 | 方法 | max disp | ≥0x329C | vtable 槽 | 语料 UICoverFrm:: 次数（decomp / pal3/src） | 定谳 | 目标类证据 |
|---|---|---|---|---|---|---|---|
| 0x44C8A0 | UpdateAnimation | 0x3798 | 是 | 无 | 3 / 2 | 重挂 UIScenePanel | caller 0x44DB70=UIScenePanel::StopAllSounds，`mov ecx,esi` 调用；本类成员 0x36E8/0x36EC/0x36F4/0x36F8/0x36FC/0x3700/0x3798 均在 UIScenePanel(14,236) 内 |
| 0x44C840 | SetDefaultValues | 0x3798 | 是 | 无 | 4 / 3 | 重挂 UIScenePanel | caller 0x44DB70（同上）与 0x44DFC0（表 0x56B004 槽4 OnMessage），均 `mov ecx,esi`；写 0x36E8..0x36FC、0x3700 UIStatic、0x3798 uchar；UIScenePanel 同名成员在册 |
| 0x44DB50 | SetCoverTexture | 0x364C | 是 | 无 | 3 / 2 | 重挂 UIScenePanel | 体写 `[ecx+3648h]=1`、`[ecx+364Ch]=eax`；0x364C=UIScenePanel::m_pCoverTexture；调用者 0x454590 以 `ecx=[esi+14C0]` 传入，宿主为 UIScenePanel 持有对象；max 0x364C < 0x379C |
| 0x44FF20 | FindActiveSlot | 0x3908 | 是 | 无 | 3 / 2 | 重挂 UIGameFrm | 调用点 `mov ecx,offset dword_DB9FD0`（g_gamefrm）；体从 +0x3908 按 +0x8E0 扫 6 槽返回 +0x38D0；UIGameFrm::UIEmote[6]@0x38D0 6×0x8E0=13,632 |
| 0x527230 | UpdateClouds | 0x3AAC | 是 | 无 | 4 / 3 | 重挂 SkillUI | caller 0x526A40=SkillUI vtable 0x5706CC 槽6 OnMessage（raw 0x5706E4=0x526A40），`mov ecx,esi`；体访问 0x3AA0/0x3AA4/0x3AA8/0x3AAA/0x3AAC/0x3AB0/0x3AB8；SkillUI 有 0x3AAC m_nSlotInitialMode、0x3AB8 m_nSlotMode |
| 0x527370 | ResetStarFrames | 0x3AAA | 是 | 无 | 4 / 3 | 重挂 SkillUI | caller 0x526A40（同一 vtable 槽）`mov ecx,esi`；体访问 0x3AAA/0x3AAC/0x1820；SkillUI 有 m_nSlotInitialMode@0x3AAC、m_animState[8]@0x1820 |
TABLE_MD5 4775b75c8a6d94b17e2a7553781b56b8

### 语料文件清单（仅 asm/pal3/decomp 与 pal3/src）

**0x44C8A0 UpdateAnimation**
- `asm/pal3/decomp/StopAllSounds_0044db70.json` × 1
- `asm/pal3/decomp/UICoverFrm_UpdateAnimationfloat_0044c8a0.json` × 2
- `pal3/src/Misc/UICoverFrm.cpp` × 1
- `pal3/src/Misc/UIScenePanel.cpp` × 1

**0x44C840 SetDefaultValues**
- `asm/pal3/decomp/OnMessage_32_0044dfc0.json` × 1
- `asm/pal3/decomp/StopAllSounds_0044db70.json` × 1
- `asm/pal3/decomp/UICoverFrm_SetDefaultValuesvoid_0044c840.json` × 2
- `pal3/src/Misc/UICoverFrm.cpp` × 1
- `pal3/src/Misc/UIScenePanel.cpp` × 1
- `pal3/src/free_functions.cpp` × 1

**0x44DB50 SetCoverTexture**
- `asm/pal3/decomp/OnMessage_4590_00454590.json` × 1
- `asm/pal3/decomp/UICoverFrm_SetCoverTextureint_0044db50.json` × 2
- `pal3/src/Misc/CCBUIPanel.cpp` × 1
- `pal3/src/Misc/UICoverFrm.cpp` × 1

**0x44FF20 FindActiveSlot**
- `asm/pal3/decomp/PalScript_Op_FullRoleAttvoid_00437210.json` × 1
- `asm/pal3/decomp/UICoverFrm_FindActiveSlotvoid_0044ff20.json` × 2
- `pal3/src/Misc/UICoverFrm.cpp` × 1
- `pal3/src/Script/PalScript.cpp` × 1

**0x527230 UpdateClouds**
- `asm/pal3/decomp/SkillUI_OnMessageint_uint_int_00526a40.json` × 2
- `asm/pal3/decomp/UICoverFrm_UpdateCloudsint_int_00527230.json` × 2
- `pal3/src/Misc/SkillUI.cpp` × 2
- `pal3/src/Misc/UICoverFrm.cpp` × 1

**0x527370 ResetStarFrames**
- `asm/pal3/decomp/SkillUI_OnMessageint_uint_int_00526a40.json` × 2
- `asm/pal3/decomp/UICoverFrm_ResetStarFramesint_00527370.json` × 2
- `pal3/src/Misc/SkillUI.cpp` × 2
- `pal3/src/Misc/UICoverFrm.cpp` × 1

```

## §4 N13c 影响面与落地步骤（不执行，交落位卡）

- 六个方法在语料里的限定名从 `UICoverFrm::X` 变成 `UIScenePanel::X`/`UIGameFrm::X`/`SkillUI::X`。N13c 比较对象是 `asm/pal3/decomp/*.json` 的 name（由 export 从 IDB 生成），而 apply 的 check 又要求语料已更新 ⇒ **直接 apply 会报 N13c 限定调用契约断**，形成自锁。
- 推荐落地顺序（与 #141/#151 同法）：
  1. 改四个 json：`UICoverFrm` 删 6 条；`UIScenePanel` 加 3 条；`UIGameFrm` 加 1 条；`SkillUI` 加 2 条（name/evidence/sig_model 沿用）。
  2. `APPLY_GATE_OFF=1 python3 pipeline/cli.py apply`（只绕 N13c 自锁，日志如实保留）。
  3. `python3 pipeline/cli.py export` 刷新语料 → decomp 文件名/内容中的限定名更新。
  4. 正常 `apply` 复验（N13c 应消失）→ `codegen all` → `probe` → `match`。
- 影响面：decomp 六个 canonical json + 5 个调用者 json；`pal3/src/Misc/UICoverFrm.cpp` 会少 6 个定义，`UIScenePanel.cpp`/`SkillUI.cpp`/`Script/PalScript.cpp` 增加定义；不改任何成员布局，**字节层面应无变化（纯符号/名字层）**，但仍以 apply→export→codegen→probe→match 实跑为准。
- 不删的理由：删除会让现存限定调用缺定义；且六方法体都是真实逻辑（云层/星框/封面/槽位扫描），删了等于丢代码。

## §5 核对器改动（B）

`tools/r7_check/check_class.py`（288 行，md5 `e4d1d8782780f5cc1326a72e3a8342d0`）：

- ORACLE 新增：
  - `UICoverFrm`: sizeof 12956, segments 17, landed True, max_holes 1064, ctor 0x52BA10, bases UIListBox@0, **base_size 72**, vtable 0x00570830, source `#155 17段 oracle + #164 第三方核对 + 落位提交 14ba2cd40（表 0x570830）`。
- `check_one` 新增 `base_size` 常量核对（仅对声明了 base_size 的类）：注解 base_size 与常量不符 ⇒ `偏差需修 (base_size=…≠72)`。
- `R8_LANDED` 增加 `UICoverFrm`（6 类）；缺类 `--all` 仍 SystemExit。
- `landing_board.py` 未改，自动 13 行。

### 5.1 `--all` 原样（census mtime 2026-11-28 00:40:56）

```
census: data/status/struct_holes_20261125.json (mtime 2026-11-28 00:40:56)
类       oracle尺寸  注解sizeof  差额      成员数     oracle段数  census洞字节  判定    
------  --------  --------  ------  ------  --------  ---------  ------
CCBRoleState  20568     20568     +0      69      21        4486       PASS  
CCBUIPanel  22112     22112     +0      11      11        284        PASS  
EquipUI  266260    266260    +0      55      39        -          待落位 (census无条目，洞面未核)
LineupUI  162772    162772    +0      60      48        210        待落位   
MainEquipUI  209008    209008    +0      76      40        10148      PASS  
MainPropUI  219984    219984    +0      36      30        -          待落位 (census无条目，洞面未核)
PropUI  28892     29056     +164    95      39        18652      偏差需修 (尺寸差=+164,struct多算164B(mb_OKRc@0x7110越界+尾界0x7180)，待annotation修正卡恢复50员A池/292B)
SkillUI  101940    101940    +0      39      25        -          待落位 (census无条目，洞面未核)
StateUI  171244    171244    +0      66      27        12139      待落位   
SwordUI  402824    402824    +0      106     39        536        待落位   
UICoverFrm  12956     12956     +0      14      17        1064       PASS  
UIScenePanel  14236     14236     +0      100     28        285        偏差需修 (vtable≠0x56AFFC)
UITitle  9520      9520      +0      35      24        18         PASS  

汇总: 13 类 · PASS 5，偏差需修 2，待落位 6
  CCBRoleState oracle=20568 段数=21 出处=#115 21段 oracle + #116 落位（表 0x56B364）；#122 第三方核对
  CCBUIPanel oracle=22112 段数=11 出处=#124 11段 oracle + #128 落位 + #136 第三方核对（表 0x56AF80）
  EquipUI    oracle=266260 段数=39 出处=#41 oracle + #51 清单
  LineupUI   oracle=162772 段数=48 出处=#42 oracle + #51 清单（48 对象+尾块）
  MainEquipUI oracle=209008 段数=40 出处=#132 40段 oracle + #133/#134 落位 + #140 双卡核对（表 0x56B820）
  MainPropUI oracle=219984 段数=30 出处=#39 oracle + #51 清单
  PropUI     oracle=28892 段数=39 出处=#36 oracle + #48 清单；#52 落位（洞≤1,500B）
  SkillUI    oracle=101940 段数=25 出处=#56 分区底稿
  StateUI    oracle=171244 段数=27 ctor=0x482ED0 出处=#158 27段 oracle（T6，StateUI，scope 扩展）；注解 162,000 为旧值
  SwordUI    oracle=402824 段数=39 出处=#69 SwordUI oracle + #60 定名（表 0x56F29C）；#75 落位卡
  UICoverFrm oracle=12956 段数=17 ctor=0x52BA10 出处=#155 17段 oracle + #164 第三方核对 + 落位提交 14ba2cd40（表 0x570830）
  UIScenePanel oracle=14236 段数=28 出处=#117 28段 oracle + #120 落位（表 0x56AFFC，QA rev10 修正）；#131 残洞285/7
  UITitle    oracle=9520 段数=24 ctor=0x44AB90 出处=#143 24段 oracle + #145 落位 + #154 第三方核对（表 0x56AFD4）

```

### 5.2 自测（临时 structs 副本，实跑）

- UICoverFrm size 改 14,000 → `偏差需修 (尺寸差=+1044)`，`RC_BAD=1`。
- 恢复到 12,956 → `12956/12956 +0 14 17 1064 PASS`，`RC_GOOD=0`。
- base_size 改 68 → `偏差需修 (census陈旧…,base_size=68≠72)`，`RC_BASE=1`。

### 5.3 其余已落位未入表类（git log + census 双查）

- `git log --since=2026-11-27 19:00 -- data/annotations/structs/` 改动：CCBStage、PalScriptWaitObj、UICaption、UICoverFrm、UITitle。
- UITitle、UICoverFrm 已入表；**CCBStage 无落位提交**（最近 `3e3bdfcb2` 是 #66 方法归位；注解 673,988/20 员，属 #78 未执行）；`UICaption` 仅类型注册 96B、`PalScriptWaitObj` 小联合，均非 R8 落位类。
- ⇒ 除 UICoverFrm 外，无其他 R8 已落位漏表类；未入表的 StateUI 是待落位（已在上表）。

## §6 与 #164 口径冲突逐条点名

1. **#164 写“12 成员 = 10 A/A- + 2 B”有误**：实际 10 个 A/A- + 2 个 B 中，两处 A 行被截短 4B（0x46C int[6] 应 28B、0x27C8 int[5] 应 24B）；`14ba2cd40` 已补 0x484/0x27DC 两个 4B 成员，当前 14 员。
2. **#164 报 holes 1,072B 是补证前**：`14ba2cd40` 后 holes 2 段/1,064B（0x48–0x46C 1,060 + 0x5D4–0x5D8 4）。
3. **#164 报 base_size 68 是补证前**：当前 72，本卡已把 72 写成核对器常量并加 branch。
4. #164 说“六个方法为旧 14,952B 类残留”方向对，但未给出目标类；本卡按调用点 this 定到 UIScenePanel×3、UIGameFrm×1、SkillUI×2。

## §7 验收检查点（≥5）

- [x] 六个方法逐条给地址/名/max disp/≥0x329C/vtable 槽/语料文件与次数。
- [x] 每条给“重挂/保留/删除”三选一结论 + 两条归属证据；并回答删不删、删了撞什么、不删写什么。
- [x] N13c 影响面与可执行落地顺序（gate-off apply→export→apply→codegen→probe→match）。
- [x] checker 常量（12956/17/UIListBox@0/72/vtable0x570830）带出处；`--all` 原样。
- [x] 自测：坏尺寸 rc1、恢复 rc0、坏 base_size rc1（三例实跑）。
- [x] 其余已落位未入表类双查并点名（无其他 R8 漏项）。
- [x] 报告数字由生成器产出；与 #164 冲突四条逐条点名。
- [x] 只读 data：`git status --short` 仅 `??` 报告/生成器，`tools/r7_check/` 整个目录仍 untracked（`?? tools/r7_check/check_class.py`）；`UICoverFrm.json` 无 diff（14ba2cd40 已提交）。

## §8 复现

```
python3 docs/audit/2026-11-28-uicoverfrm-method-residue-gen.py
python3 tools/r7_check/check_class.py --all
python3 tools/r7_check/check_class.py UICoverFrm
# 自测（临时副本）
cp -a data/annotations/structs /tmp/r166structs
python3 - <<'EOF'
import json
p='/tmp/r166structs/UICoverFrm.json'; d=json.load(open(p)); d['binary_size']=14000
json.dump(d,open(p,'w'),ensure_ascii=False,indent=2)
EOF
python3 tools/r7_check/check_class.py UICoverFrm --structs-dir /tmp/r166structs; echo $?  # 1
```

## §9 只读自证

- 本卡仅新增 `docs/audit/2026-11-28-uicoverfrm-method-residue-and-checker.md`、`docs/audit/2026-11-28-uicoverfrm-method-residue-gen.py`，并修改 `tools/r7_check/check_class.py`（在写面内；该目录整体 untracked，属既有入库待办）。
- 未改 `data/annotations/**`、未跑 apply/export/codegen/probe/match；`git status --short` 中 data/ 的 M 均为他人既有。
