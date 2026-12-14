# #759 L1 strict 位移簇普查（60 条抽样 + 全量 top20）

> 只读。数据源 `data/status/s4_diff_detail.json`（mtime **2026-12-14T20:01:18+08:00**，sha256 `dbffe227…`，`units` 展平 **2,697** 条；`s4_baseline.partial=2,704`，7 条未进 detail）。反汇编用 capstone x86-32；双端按 `(mnemonic, operand.type, operand.size)` 对齐，只配 `base/index/scale` 相同的 mem 操作数；忽略 `esp/ebp/eip` 与绝对地址（comp 端重定位清 0，不是布局差）。

## 0. 结论

- 卡面要求“排除 #743/#748/#749 后按 n_diff 升序取 60 条”，已照做：**60 条 n_diff=1..4**。
- 在这 60 条里，**没有一条**满足“同一函数内 ≥2 处 mem-disp 差为同一非零常数”的高置信 strict 簇；只有 3 个函数/4 个 **loose** 配对，全部是指令对齐错误（绝对地址被重定位清 0，或基址不同），不能当簇证据。⇒ **60 条人口内的 top20 不可达**。
- 为完成“top20 簇”这一交付，主表改用 **partial 全量 2,655 条**做补充普查（60 条作为抽样单列，见 §3），并明确这是补充口径，不冒充 60 条结果。全量：**268 个 strict 函数 / 121 个 Δ 簇**；top20 覆盖 **207** 个去重函数（20 行 `functions` 求和 246；同一函数可落多个 Δ 簇，故分子是去重值）。
- 最强信号集中在 **Δ=+4**（77 函数/364 处）、-4（22/58）、+8（20/61）、-8（17/39）；80/121 簇为单例，不能按“单例簇”直接下一批。
- 根因候选：**成员表位移 18 簇**、**常量池连带 1 簇**、**类尺寸 1 簇**（按 top20 计）；下一批建议 **先按 Δ 分组、再在簇内按类拆**，而不是先按类分（+4 跨 34 个类，按类会把同一全局位移切碎）。

## 1. 人口与判据

| 项 | 值 | 命令/说明 |
|---|---|---|
| detail 总数 | 2,697 | `units` 展平；`s4_baseline.partial` 为 2,704，7 条未进 detail |
| 排除 | 51 | #743 40（`partial_batch5_orders.json`）+ #748 5（VAs 0x515df0/0x4d5f20/0x42fdc0/0x512d40/0x4f39f0）+ #749 6 |
| 剩余 | 2,655 | 逐 VA 去重 |
| 60 抽样 | n_diff=1..4 | 按 `(n_diff,symbol)` 升序取 60；high-confidence strict **0**，loose matcher 3 函数/4 簇（§3） |

strict 判据（可直接照做）：同一函数内至少 **2 处** mem 操作数满足 `comp_disp-orig_disp=Δ`，Δ 为同一非零常数；两侧 `base/index/scale` 相同，且不是 `esp/ebp/eip`/绝对目标。

## 2. 全量 top20（补充口径，非 60 条）

> 说明：这是唯一能产出 top20 的口径；卡面 60 条内为 0（§3）。若验收坚持 60 条，只能判“top20 不可达”，不能伪造 20 簇。

| # | Δ | 函数/出现 | 代表函数（VA） | 两侧指令（原 / 编） | 同 Δ 的其它函数 | 根因候选 | 修哪一类 / 假设 |
|---|---:|---:|---|---|---|---|---|
| 1 | 0x4 | 77 / 364 | `CEffectSystem::ResetEffectPool(void)`<br>`0x004c5d80` | `0x4c5d8f: lea edi, [edx + 0x1c]`<br>`0x4c5d8f: lea edi, [edx + 0x20]` | PalScript::ReleaseFrame(void)<br>RenderTargetNode::Stop(int) | 成员表位移 | 跨类共同基类/公共前缀 +4；按 UDT 读回各 base_size，统一共同基类后全簇应同时消 |
| 2 | -0x4 | 22 / 58 | `RoleSystem::AddVec3ToTarget(int,int)`<br>`0x00418970` | `0x418983: fld dword ptr [eax + 4]`<br>`0x418984: fld dword ptr [eax]` | CCBStageShadow::Destroy(void)<br>CEffCallBack::ResetState(int,int,int,int) | 成员表位移 | 跨类共同基类/公共前缀 -4；按 UDT 读回各 base_size，统一共同基类后全簇应同时消 |
| 3 | 0x8 | 20 / 61 | `Camera::IsTransitioning(void)`<br>`0x0041ee60` | `0x41ee83: fld dword ptr [edi + 4]`<br>`0x41ee83: fld dword ptr [edi + 0xc]` | CEffModel::CEffModel(void)<br>EffCallBackNode::~EffCallBackNode(void) | 成员表位移 | 跨类共同基类/公共前缀 +8；按 UDT 读回各 base_size，统一共同基类后全簇应同时消 |
| 4 | -0x8 | 17 / 39 | `Camera::IsTransitioning(void)`<br>`0x0041ee60` | `0x41ee97: fld dword ptr [edi + 0xc]`<br>`0x41ee97: fld dword ptr [edi + 4]` | CameraCtrl::SmoothTransition(int,int,int,int,int *,int)<br>PalScriptMgr::CmdUpdateRolePath(float *,float *) | 成员表位移 | 跨类共同基类/公共前缀 -8；按 UDT 读回各 base_size，统一共同基类后全簇应同时消 |
| 5 | 0x98 | 13 / 47 | `StateUI::CallSlotMethod(int,uint)`<br>`0x00484140` | `0x48417b: mov edx, dword ptr [edi + 0x27788]`<br>`0x48416d: mov edx, dword ptr [edi + 0x27820]` | UIRoleSelectDialog::DestroyStatics(void)<br>RoleShadow::CreateFromTemplate(uchar) | 成员表位移 | 类内/跨类成员表 +152；需 UDT 读回确认共同基类或数组成员后再修 |
| 6 | -0xc043a0 | 11 / 56 | `RoleSystem::ForceStopRole(int)`<br>`0x0040c9a0` | `0x40c9b1: lea edi, [esi + 0xc05f60]`<br>`0x40c9b7: lea edi, [esi + 0x1bc0]` | NPC::InitAll(void)<br>ScriptSystem::RunEvent(int,int) | 常量池连带 | 不修成员表；先查全局基址/池口径 |
| 7 | 0xb8 | 11 / 46 | `CCBStage::StartSubTask(int)`<br>`0x004fce00` | `0x4fce3c: cmp byte ptr [esi + 0x2b], 1`<br>`0x4fce2e: cmp byte ptr [esi + 0xe3], 1` | CCBStage::ProcessStageTask(void *)<br>CCBStage::TaskShowLevelUp(int) | 类尺寸 | 若 CCBStage.binary_size/数组步长错，先统一 CCBStage 尺寸；否则查 known_members 缺项 |
| 8 | 0x1c | 11 / 40 | `RenderTarget2::RenderFinal(int,int,int,int *,int,int)`<br>`0x004c3ad0` | `0x4c3b7b: mov dword ptr [edx], ecx`<br>`0x4c3b80: mov dword ptr [edx + 0x1c], ecx` | RenderTarget2::RenderOverlay(int,int,int,int *,int,int)<br>RenderTarget2::RenderPostProcess(int,int,int,int *,int,int) | 成员表位移 | 类内/跨类成员表 +28；需 UDT 读回确认共同基类或数组成员后再修 |
| 9 | 0x158 | 10 / 26 | `Scene::ShowPage(void)`<br>`0x004a8150` | `0x4a81cf: lea ecx, [esi + 0x5e98]`<br>`0x4a81c1: lea edx, [esi + 0x5ff0]` | CCBEditor::InvokeItemMethod(void)<br>PalScript::InitMainUIScripts(void) | 成员表位移 | 类内/跨类成员表 +344；需 UDT 读回确认共同基类或数组成员后再修 |
| 10 | -0x98 | 10 / 24 | `UILoadingFrm::DestroyFrames(void)`<br>`0x00483300` | `0x483324: lea eax, [esi + 0x1c8]`<br>`0x483303: lea ecx, [esi + 0x130]` | UISceneFrm::CallFaceMethod(int,uchar)<br>CCBUIPanel::~CCBUIPanel | 成员表位移 | 类内/跨类成员表 -152；需 UDT 读回确认共同基类或数组成员后再修 |
| 11 | 0x10 | 7 / 17 | `CEffCylinder::InitDefaultUVSet(int,int)`<br>`0x004c5210` | `0x4c528a: fst dword ptr [eax - 0x18]`<br>`0x4c529d: fst dword ptr [eax - 8]` | CEffExplosive::InitDefaultUVSet(int,int)<br>CEffShock::CreateGeom(int,int) | 成员表位移 | 类内/跨类成员表 +16；需 UDT 读回确认共同基类或数组成员后再修 |
| 12 | 0x14 | 6 / 22 | `CCBUICtrl::SetItemData(int,int,int,int)`<br>`0x00469d00` | `0x469d1e: mov dword ptr [ecx - 4], edx`<br>`0x469d19: mov dword ptr [ecx + 0x10], edx` | CameraCtrl::SmoothTransition(int,int,int,int,int *,int)<br>CEffectSystem::FillDefaultUVSet(void) | 成员表位移 | 类内/跨类成员表 +20；需 UDT 读回确认共同基类或数组成员后再修 |
| 13 | -0x10 | 5 / 18 | `Actor::ClearArrayEntry(void)`<br>`0x005375b0` | `0x5375cf: mov dword ptr [eax + 0x14], ecx`<br>`0x5375b9: mov dword ptr [eax + 4], edx` | RoleSystem::InitDefaultState(void)<br>gbBinkVideo::SetAudioParam(void) | 成员表位移 | 类内/跨类成员表 -16；需 UDT 读回确认共同基类或数组成员后再修 |
| 14 | 0xc | 4 / 13 | `CCBStageShadow::Destroy(void)`<br>`0x00512240` | `0x512267: mov dword ptr [eax - 4], ecx`<br>`0x512272: mov dword ptr [eax + 8], ecx` | CCBStageScene::InitCameraPositions(void)<br>MUIDialog::SetSlotCaption(int) | 成员表位移 | 类内/跨类成员表 +12；需 UDT 读回确认共同基类或数组成员后再修 |
| 15 | -0x1 | 4 / 13 | `UICaption::RenderContent(void)`<br>`0x00450440` | `0x4504e4: mov cl, byte ptr [esi + 5]`<br>`0x45046b: mov dl, byte ptr [esi + 4]` | CCBStageRole::CCBStageRole(void)<br>gbBinkVideo::InitDisplayState(void) | 成员表位移 | 类内/跨类成员表 -1；需 UDT 读回确认共同基类或数组成员后再修 |
| 16 | 0xac8 | 4 / 11 | `CCBSystem::EndBattle(int)`<br>`0x00500170` | `0x5001c1: mov ecx, dword ptr [edi]`<br>`0x5001bf: mov eax, dword ptr [edi + esi + 0xac8]` | CCBStage::TaskMoveToStart(int)<br>CCBStage::TaskReturnToIdle(int) | 成员表位移 | 类内/跨类成员表 +2760；需 UDT 读回确认共同基类或数组成员后再修 |
| 17 | 0x224 | 4 / 10 | `ChoseCompose::InitCompose(void)`<br>`0x004a2170` | `0x4a2205: lea ecx, [esi + 0x578]`<br>`0x4a21f7: lea ecx, [esi + 0x79c]` | UITitle_XJTM::DestroyStatics(void)<br>UITitle_XJTM::DestroyStaticsEx(void) | 成员表位移 | 类内/跨类成员表 +548；需 UDT 读回确认共同基类或数组成员后再修 |
| 18 | -0x24 | 4 / 10 | `ObjectCamera::Create(void)`<br>`0x0047c590` | `0x47c5b4: mov dword ptr [eax + 0x28], ecx`<br>`0x47c5b6: mov dword ptr [eax + 4], ecx` | SceneInfo::UpdateScaling(float)<br>SceneInfo::CheckHitLeft(float) | 成员表位移 | 类内/跨类成员表 -36；需 UDT 读回确认共同基类或数组成员后再修 |
| 19 | -0x224 | 3 / 10 | `UISceneFace::UpdateFacePosition(void)`<br>`0x0052d0f0` | `0x52d183: mov dword ptr [esi + 0x70], 0x3f800000`<br>`0x52d18c: mov dword ptr [esi - 0x1b4], 0x3f800000` | UIBigMap::UIBigMap(void)<br>RoleStatePanel::SetItemData(int,uint) | 成员表位移 | 类内/跨类成员表 -548；需 UDT 读回确认共同基类或数组成员后再修 |
| 20 | -0x28 | 3 / 8 | `SceneInfo::CheckHitBottom(float)`<br>`0x00444450` | `0x444497: lea eax, [edi + ecx + 0x28]`<br>`0x444496: lea eax, [edi + ecx]` | SceneInfo::CheckHitRight(float)<br>UISceneFace::UpdateFacePosition(void) | 成员表位移 | 类内/跨类成员表 -40；需 UDT 读回确认共同基类或数组成员后再修 |

## 3. 卡面 60 条抽样（strict 结果）

| 函数 | VA | Δ | 出现 | 原 / 编指令 | 判定 |
|---|---:|---:|---:|---|---|
| `CCBStage::CreatePreview(float)` | 0x004e05b0 | -0x17a95f8 | 4 | `0x4e05b0: fld dword ptr [0x17a95f8]`<br>`0x4e05b0: fld dword ptr [0]` | loose，不采用 |
| `CCBStage::CreatePreview(float)` | 0x004e05b0 | -0xbfda50 | 2 | `0x4e05c1: mov ecx, dword ptr [0xbfda50]`<br>`0x4e05c1: mov ecx, dword ptr [0]` | loose，不采用 |
| `RenderTarget3::EndSceneGraph(void)` | 0x004b67b0 | -0xbfda60 | 2 | `0x4b67b0: mov eax, dword ptr [0xbfda60]`<br>`0x4b67b0: mov eax, dword ptr [0]` | loose，不采用 |
| `PalScript::ResetAll(void)` | 0x00535010 | -0x24 | 2 | `0x535023: mov byte ptr [ecx + 0x26], al`<br>`0x535023: mov byte ptr [2], al` | loose，不采用 |

这些 loose 对的共同问题：comp 端绝对地址显示为 `[0]`（重定位占位），或两侧基址不同（`[ecx+...]` vs `[2]`）；它们不是同一成员的位移差。故 **60 条 high-confidence strict = 0**。

## 4. Δ 分布与覆盖

| 指标 | 值 |
|---|---:|
| strict 函数 / remaining | 268 / 2,655（10.1%） |
| strict 簇 / 其中单例 | 121 / 80（66.1%） |
| top20 覆盖函数（去重 / 行求和） | **207 / 246**（去重 7.8%；行求和仅作对照） |
| Δ top5 | +4:77, -4:22, +8:20, -8:17, +0x98:13 |
| matcher 口径 | **268 strict / 121 簇**（QA 全操作数=285/194、仅 mem=551/363 是不同口径） |

## 5. 根因候选与下一批建议

- **Δ=+4（77 函数/34 类）**：典型 `lea edi,[edx+0x1c]` vs `[edx+0x20]`；跨类同号，优先怀疑**共同基类/公共前缀少 4B**，不是某一个类的成员。先按 Δ=+4 取代表类读回 UDT，统一共同基类后再落类内补丁。
- **Δ=-4/-8/+8**：同样是成员表小位移，多集中在 Camera/RoleSystem/RenderTarget2；修共同基类或首个成员前 gap，需防牵动同基类其它函数。
- **Δ=0xb8（CCBStage 11 函数）**：类内单簇；`CCBStage` 的成员表/尺寸差 184，优先按 `class_size` 候选查 `binary_size` 与尾部成员，再决定成员表。
- **Δ=-0xc043a0（11 函数）**：`lea edi,[esi+0xc05f60]` vs `[esi+0x1bc0]`，是**全局基址/常量池**口径，不是成员表；不要按成员补丁修。
- 其余 Δ 簇多为类内成员表位移；无法定类时标“需 UDT 读回”，不硬给字段名。

**下一批顺序**：先取 Δ top（+4、-4、+8、-8）中跨类最多的簇，按 Δ 分组；每组内再按类读 UDT/最近成员，给出“改哪个类哪个 gap”；单例簇（80/121）暂不进批量落地，只登记。

## 6. 复现（matcher 钉死）

完整 matcher 已内嵌在 JSON 的 `matcher.script`（4476 字符），可直接落盘执行；这里给精确伪代码与两个计数命令。

```text
align: capstone x86-32 detail=True
sig(insn) = (insn.mnemonic, tuple((op.type, op.size) for op in insn.operands))
sequence match sig lists (difflib.SequenceMatcher, autojunk=False)
for each matched block, zip instructions:
  only if both sides have exactly one mem operand
  require same base, same index, same scale
  drop base in {esp, ebp, eip}
  drop absolute (base=="" and index=="")
  delta = comp_disp - orig_disp
within one function: group by delta; keep delta != 0 and group size >= 2
= strict function; clusters = group globally by delta
```

关键点：**不要求“其余操作数完全相同”**，但要求 mem 操作数的 base/index/scale 相同；所以 QA 的 285/194（其余操作数全同）与 551/363（只比 mem、不校验 base）都不是本表口径。本表口径是 **268 strict 函数 / 121 簇**；60 条子集（同样判据）为 0 strict。

```bash
# 人口/锚点
python3 - <<'INNER'
import json,hashlib
p="data/status/s4_diff_detail.json"; d=json.load(open(p))
print(len(sum(d["units"].values(),[])), d.get("partial"), hashlib.sha256(open(p,"rb").read()).hexdigest())
INNER
# 输出 2697 2704 dbffe227…

# 覆盖率：行求和 246 / 去重 207
python3 - <<'INNER2'
import json
d=json.load(open("data/status/layout_shift_clusters.json"))
rows=d["top20"]
print(sum(r["functions"] for r in rows), len({n for r in rows for n in r["members_all"]}))
INNER2
# 输出 246 207
```

JSON：`data/status/layout_shift_clusters.json`；本文只读，未改注释/生成器/源码。
