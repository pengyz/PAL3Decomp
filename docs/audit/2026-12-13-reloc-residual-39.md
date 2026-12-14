# reloc target-aware 真残差 39 条：逐条定谳与落地工单
> 只读分析。数据源 `data/status/s4_baseline.json` 的 `stats.rsite_unresolved_samples`（39 条），不是旧口径 31,335；基线文件无 `generated_at` 字段，mtime **2026-12-13 20:16:00**。
## 0. 结论

39 条都不是“函数体缺失”。按动作分：**6 条改既有 annotation 字段**、**8 条修 `vtables.json` 的导出归属/边界**、**1 条自由名/成员同址需归属裁定**、**24 条无安全修复（已有注解/纯数据目标/表起点未定界）**。逐条结论见 §2；字段级工单见 §3–§5；三类不可由 struct annotation 修的判据见 §6。
## 1. 人口与口径

- `target-aware rsite_unresolved = 39`（`stats.rsite_unresolved_samples` 长度 39；旧口径 `reloc_unresolved=31,335` 不混用）。
- 站点所在节：`.text 25` / `.rdata 13` / `.data 1`。
- COFF 重定位符号：`dtor(??1) 24` / `vtable(??_7) 13` / 全局数据 1 / 自由函数 1。
- 站点函数名、行号取自 `data/status/_disasm_cache.txt`；目标身份取自 `asm/pal3/function_identity.json`、`data/annotations/structs/*.json`、`asm/pal3/vtables.json`。
- 39 行样本含 **1 组重复**：第 34/39 行是同一 UIGameFrm dtor 站点（`0x0044F030`→`0x0044F050`）；按样本原样保留，去重后唯一站点 38，不改变 39 条分类计数。
## 2. 39 条逐条表

| # | 重定位符号 | 站点函数@VA:行 | 目标 VA/节 | IDB | 目标注解/表 | 类候选 | 结论 |
|---:|---|---|---|---|---|---|---|
| 1 | `??1CCBLineupWindow@@UAE@XZ` | `CCBLineupWindow::deleting_dtor` @`0x0051b160:367333` | `0x0051b180`/.text | 函数 | CCBLineupWindow::~CCBLineupWindow(exclude) | CCBLineupWindow | 已有注解/不新增 |
| 2 | `??1CCBParabolaWindow@@UAE@XZ` | `CCBParabolaWindow::deleting_dtor` @`0x0051c260:368991` | `0x0051c280`/.text | 函数 | CCBParabolaWindow::~CCBParabolaWindow(exclude) | CCBParabolaWindow | 已有注解/不新增 |
| 3 | `??_7CCBResultWindow@@6B@` | `CCBResultWindow::complete_dtor` @`0x00444ac0:92114` | `0x0056ae84`/.rdata | 数据(vtable) | CCBResultWindow vtable(annotation_vtable) | CCBResultWindow | vtables 导出修正 |
| 4 | `??_7CCBSkillWindow@@6B@` | `CCBSkillWindow::complete_dtor` @`0x0051bc00:368434` | `0x00570570`/.rdata | 数据(vtable) | CCBSkillWindow::CCBSkillWindow() | CCBSkillWindow | vtables 导出修正 |
| 5 | `??_7AStarPathFinder@@6B@` | `AStarPathFinder::ctor` @`0x00401000:12` | `0x0056a600`/.rdata | 数据(vtable) | AStarPathFinder::AStarPathFinder() | AStarPathFinder | 数据目标/无需修 |
| 6 | `??1CCBUIPanel@@UAE@XZ` | `CCBUIPanel::deleting_dtor` @`0x004461d0:94435` | `0x00446200`/.text | 函数 | CCBUIPanel::~CCBUIPanel() | CCBUIPanel | 已有注解/不新增 |
| 7 | `??1CEffBink@@UAE@XZ` | `CEffBink::deleting_dtor` @`0x004c1640:244917` | `0x004c1660`/.text | 函数 | CEffBink::~CEffBink(complete_dtor) | CEffBink | 已有注解/不新增 |
| 8 | `??1CEffCallBack@@UAE@XZ` | `CEffCallBack::deleting_dtor` @`0x004c2870:246645` | `0x004c2890`/.text | 函数 | CEffCallBack::~CEffCallBack(complete_dtor) | CEffCallBack | 已有注解/不新增 |
| 9 | `??_7CEffGroupNode@@6B@` | `CEffGroupNode::complete_dtor` @`0x004b7330:231028` | `0x0056f3c0`/.rdata | 数据(vtable) | CEffGroupNode vtable(annotation_vtable) | CEffGroupNode | 数据目标/无需修 |
| 10 | `??_7CEffObj@@6B@` | `CEffObj::deleting_dtor` @`0x004c0620:243518` | `0x0056f62c`/.rdata | 数据(vtable) | CEffObj vtable(annotation_vtable) | CEffObj | vtables 导出修正 |
| 11 | `??1EffCallBackNode@@UAE@XZ` | `EffCallBackNode::deleting_dtor` @`0x004c34b0:247753` | `0x004c34d0`/.text | 函数 | EffCallBackNode::DestroyEffCallBack(complete_dtor) | EffCallBackNode | 可改注解字段 |
| 12 | `??1LineupUI@@UAE@XZ` | `LineupUI::deleting_dtor` @`0x0047e8f0:161572` | `0x0047e910`/.text | 函数 | LineupUI::~LineupUI(exclude) | LineupUI | 已有注解/不新增 |
| 13 | `??1MainEquipUI@@UAE@XZ` | `MainEquipUI::deleting_dtor` @`0x00479660:155020` | `0x00479680`/.text | 函数 | MainEquipUI::~MainEquipUI(exclude) | MainEquipUI | 已有注解/不新增 |
| 14 | `??_7PalScriptBlendTimer@@6B@` | `PalScriptBlendTimer::complete_dtor` @`0x00411ba0:23417` | `0x0056a9c0`/.rdata | 数据(vtable) | GameObject::GameObject() | Role | 表起点待定 |
| 15 | `??_7PtrArray@@6B@` | `PtrArray::complete_dtor` @`0x00432980:66479` | `0x0056ab9c`/.rdata | 数据(vtable) | PtrArray vtable(annotation_vtable) | PtrArray | vtables 导出修正 |
| 16 | `??_7ScreenEffectNode@@6B@` | `ScreenEffectNode::complete_dtor` @`0x004b7ce0:231921` | `0x0056f450`/.rdata | 数据(vtable) | ScreenEffectNode vtable(annotation_vtable) | ScreenEffectNode | 数据目标/无需修 |
| 17 | `??_7UI3DCtrl@@6B@` | `UI3DCtrl::complete_dtor` @`0x0043d880:81982` | `0x0056acfc`/.rdata | 数据(vtable) | UI3DCtrl vtable(annotation_vtable) | UI3DCtrl | vtables 导出修正 |
| 18 | `??1UIScenePanel@@UAE@XZ` | `UICaption::method` @`0x004461f0:94447` | `0x0043b4d0`/.text | 函数 | UIScenePanel::~UIScenePanel() | UIScenePanel | 已有注解/不新增 |
| 19 | `??1UICoverFrm@@UAE@XZ` | `UICoverFrm::deleting_dtor` @`0x005279d0:382591` | `0x005279f0`/.text | 函数 | UICoverFrm::Destroy(complete_dtor) | UICoverFrm | 可改注解字段 |
| 20 | `??1UIFrameWnd@@UAE@XZ` | `UIFrameWnd::deleting_dtor` @`0x0043bb90:79782` | `0x0043bbb0`/.text | 函数 | UIFrameWnd::BBB0(complete_dtor) | UIFrameWnd | 可改注解字段 |
| 21 | `??1UIFrameWnd@@UAE@XZ` | `UIFrameWnd::deleting_dtor` @`0x00442d20:89319` | `0x00442d40`/.text | 函数 | UIFrameWnd::_UIFrameWnd_completeDtor() | UIFrameWnd | 可改注解字段 |
| 22 | `??_7UIFrameWnd@@6B@` | `UIFrameWnd::complete_dtor` @`0x004433c0:89925` | `0x0056ae48`/.rdata | 数据(vtable) | none | ? | 表起点待定 |
| 23 | `??1UIGameFrm@@UAE@XZ` | `UIGameFrm::deleting_dtor` @`0x0044f030:104868` | `0x0044f050`/.text | 函数 | UIGameFrm::~UIGameFrm(exclude) | UIGameFrm | 已有注解/不新增 |
| 24 | `??_7UILoadingFrm@@6B@` | `UILoadingFrm::complete_dtor` @`0x00450790:106928` | `0x0056b100`/.rdata | 数据(vtable) | UILoadingFrm vtable(annotation_vtable) | UILoadingFrm | vtables 导出修正 |
| 25 | `??_7UIPanel@@6B@` | `UIPanel::complete_dtor` @`0x00442e80:89465` | `0x0056ae10`/.rdata | 数据(vtable) | UIPanel vtable(annotation_vtable) | UIPanel | vtables 导出修正 |
| 26 | `??1UIRoleSelectDialog@@UAE@XZ` | `UIRoleSelectDialog::deleting_dtor` @`0x00529770:384954` | `0x00529790`/.text | 函数 | UIRoleSelectDialog::~UIRoleSelectDialog(exclude) | UIRoleSelectDialog | 已有注解/不新增 |
| 27 | `??1UIScenePanel@@UAE@XZ` | `UIScenePanel::deleting_dtor` @`0x0044be00:100808` | `0x0044bda0`/.text | 函数 | UIScenePanel::DestroyAll(complete_dtor) | UIScenePanel | 可改注解字段 |
| 28 | `??1UIScenePanel@@UAE@XZ` | `UIScenePanel::deleting_dtor` @`0x0043b4b0:79150` | `0x0043b4d0`/.text | 函数 | UIScenePanel::~UIScenePanel() | UIScenePanel | 已有注解/不新增 |
| 29 | `??1UITitle_BBTY@@UAE@XZ` | `UITitle_BBTY::deleting_dtor` @`0x00451d80:108991` | `0x00451da0`/.text | 函数 | UITitle_BBTY::~UITitle_BBTY(exclude) | UITitle_BBTY | 已有注解/不新增 |
| 30 | `??1RoleSystem@@UAE@XZ` | `RoleSystem::deleting_dtor` @`0x00420270:41431` | `0x00420290`/.text | 函数 | RoleSystem::RoleSystem() | RoleSystem / UIWnd | 归属待定 |
| 31 | `??1RoleSystem@@UAE@XZ` | `RoleSystem::deleting_dtor` @`0x00420910:42062` | `0x00420930`/.text | 函数 | RoleSystem::InitInternal(complete_dtor) | RoleSystem | 可改注解字段 |
| 32 | `??1PalScript@@UAE@XZ` | `PalScript::deleting_dtor` @`0x0043a1d0:77461` | `0x0043a1f0`/.text | 函数 | PalScript::~PalScript(exclude) | PalScript | 已有注解/不新增 |
| 33 | `?m_pData@PtrArray@@2PADA` | `PalScriptMgr::method` @`0x00432550:65992` | `0x00d8c328`/.data | 数据 | none | PtrArray | 数据目标/无需修 |
| 34 | `??1EquipUI@@UAE@XZ` | `EquipUI::deleting_dtor` @`0x00498c70:192943` | `0x00499030`/.text | 函数 | EquipUI::~EquipUI(exclude) | EquipUI | 已有注解/不新增 |
| 35 | `??1PropUI@@UAE@XZ` | `PropUI::deleting_dtor` @`0x0046d4c0:140543` | `0x0046d4e0`/.text | 函数 | PropUI::~PropUI(exclude) | PropUI | 已有注解/不新增 |
| 36 | `??1StateUI@@UAE@XZ` | `StateUI::deleting_dtor` @`0x00483260:166930` | `0x00483380`/.text | 函数 | StateUI::~StateUI(exclude) | StateUI | 已有注解/不新增 |
| 37 | `??_7UIListBox@@6B@` | `UIListBox::complete_dtor` @`0x0043dd10:82423` | `0x0056ad20`/.rdata | 数据(vtable) | UIListBox vtable(annotation_vtable) | UIListBox | vtables 导出修正 |
| 38 | `?HideAll_3DE40@@YIXH@Z` | `UIListBox::complete_dtor` @`0x0043dd10:82426` | `0x0043de40`/.text | 函数 | UIListBox::HideAll() | UIListBox / JusticeBookUI | 自由名/成员同址 |
| 39 | `??1UIGameFrm@@UAE@XZ` | `UIGameFrm::deleting_dtor` @`0x0044f030:104868` | `0x0044f050`/.text | 函数 | UIGameFrm::~UIGameFrm(exclude) | UIGameFrm | 已有注解/不新增 |
## 3. 可补/可改 annotation 的 6 条（字段级）

这 6 条不是新增目标，而是**已有 methods 条目的 name/role/flags 与 `??1` 符号不符**；改完仍需 `apply→export` 才会进入 IDB 名。

| # | 目标 | structs 键 | 字段写法 |
|---:|---|---|---|
| 11 | `0x004c34d0` | EffCallBackNode.json methods["0x004c34d0"] | name=~EffCallBackNode, role=complete_dtor, flags=[dtor] |
| 19 | `0x005279f0` | UICoverFrm.json methods["0x005279f0"] | name=~UICoverFrm, role=complete_dtor, flags=[dtor] |
| 20 | `0x0043bbb0` | UIFrameWnd.json methods["0x0043bbb0"] | 先确认与 0x442D40 是否同一源 dtor 的两个入口；保留一个 `~UIFrameWnd`，另一个标 declaration_only/后缀，不双命名 |
| 21 | `0x00442d40` | UIFrameWnd.json methods["0x00442d40"] | 先确认与 0x43BBB0 是否同一源 dtor 的两个入口；保留一个 `~UIFrameWnd`，另一个标 declaration_only/后缀，不双命名 |
| 27 | `0x0044bda0` | UIScenePanel.json methods["0x0044bda0"] | name=~UIScenePanel, role=complete_dtor, flags=[dtor] |
| 31 | `0x00420930` | RoleSystem.json methods["0x00420930"] | name=~RoleSystem, role=complete_dtor, flags=[dtor] |

**说明**：第 30 条 `0x00420290` 现注为 `RoleSystem` ctor，但体只 `mov [ecx],0x56AAD8; ret`，且 `0x00420930` 写 `0x56AAF0` 后 `jmp 0x00420290`，像 dtor 链；先确认它是 `RoleSystem` 还是 `UIWnd`/基类 dtor，**不直接改名**（见 §6 第 2 类）。

## 4. 8 条 `vtables.json` 导出归属/边界修正

根因不是 struct 注解缺失：这些 struct 的 `vtables` 地址正确，但 `asm/pal3/vtables.json` 的 owner/父表边界错了——6 条挂在 CCBPanelSlot 的父表（其中 2 条起点恰好是子表、owner 仍写 CCBPanelSlot）、1 条挂在 CEffAction、1 条 PtrArray 完全缺条目。修复对象是 **`vtables.json` 导出器/表清单**，不是 `structs/*.json`。

| # | 目标 | 应归 owner | `vtables.json` 现状/机器判据 |
|---:|---|---|---|
| 3 | `0x0056ae84` | CCBResultWindow | vtables.json：0x56AE84 新增 owner=CCBResultWindow；父表 CCBPanelSlot 起点0x56AE10/36槽，需截到7槽 |
| 4 | `0x00570570` | CCBSkillWindow | vtables.json：0x570570 新增 owner=CCBSkillWindow；父表 CCBPanelSlot 起点0x5704C8/56槽，需截 |
| 10 | `0x0056f62c` | CEffObj | vtables.json：0x56F62C 新增 owner=CEffObj；父表 CEffAction 起点0x56F5D8/99槽，需截 |
| 15 | `0x0056ab9c` | PtrArray | vtables.json：新增 PtrArray 0x56AB9C 条目（当前不存在） |
| 17 | `0x0056acfc` | UI3DCtrl | vtables.json：0x56ACFC 条目 owner CCBPanelSlot→UI3DCtrl（当前起点0x56ACFC/8槽） |
| 24 | `0x0056b100` | UILoadingFrm | vtables.json：0x56B100 条目 owner CCBPanelSlot→UILoadingFrm（当前7槽） |
| 25 | `0x0056ae10` | UIPanel | vtables.json：0x56AE10 当前36槽归 CCBPanelSlot；拆出 UIPanel owner |
| 37 | `0x0056ad20` | UIListBox | vtables.json：0x56AD20 条目 owner CCBPanelSlot→UIListBox（当前7槽） |

**注意**：不能把这 8 条统一说成“CCBPanelSlot 36 槽”：第4条父表是 CCBPanelSlot 起点0x5704C8/56槽，第10条父表是 CEffAction/99槽，第15条 PtrArray 根本缺条目；第17/24/37条起点恰好是子表但 owner 仍错。第14、22条的表起点与 struct vtables 地址不一致，单列 §6，不在这 8 条里硬改。

## 5. 1 条自由函数/成员同址（0x43DE40）

- 站点：`?HideAll_3DE40@@YIXH@Z` → `0x0043DE40`；`data/annotations/functions.json:2522` 有自由名 `HideAll_3DE40`，同时 `data/annotations/structs/UIListBox.json methods["0x0043de40"].name=HideAll`；decomp 名为 `JusticeBookUI::HideAll_3DE40`。
- 机器判据：同一 VA 有两个发射载体（自由名 + 成员名），`mangled_map` 取到自由符号，目标注解是成员；不能靠再补一个 struct 字段解决。
- 工单：先裁定归属（UIListBox 成员 / JusticeBookUI 自由载体），保留一个，另一个标 `alias`/`declaration_only`；**不要双发**。改后必须重跑 `match` 看 L1/partial。

## 6. 不可由 struct annotation 修的 3 类判据

| 类 | 条数 | 判据（机器可查） | 允许的下一步 |
|---|---:|---|---|
| 数据目标 | 14（13 `.rdata` vtable +1 `.data`） | `target_va` 落在 `.rdata`/`.data`，`rsite` 期望可执行符号；`methods` 只能描述代码，不能把数据目标变成代码 | 8 条修 `vtables.json` 导出归属；3 条 owner 已正确、2 条表起点未定界、1 条 `PtrArray::m_pData` 指针内存：归 metric/data_target，不补字段 |
| 已有 dtor 注解/目标匿名 | 18（17 已注解 +1 归属待定） | `target` 是 `??1` 体且 methods 已有条目（含 `type=exclude`）；`exp` 仍是 `sub_`，再加 method 会重复 | 17 条走 apply/export 或 rsite“目标有注解名”回退；第 30 条先裁归属；不新增字段 |
| 自由名/成员同址 | 1 | 同一 VA 被 `functions.json` 与 `structs` 同时声明；COFF 符号取自由名、目标注解取成员名 | 归属裁定后保留一个载体；不新增 struct 字段 |

**动作计数**：6 条 annotation 字段修正 + 8 条 vtable 导出 + 1 条自由名归属 + 24 条无安全修复 = 39。

## 7. L1 / partial 联动预期（机制，不承诺数字）

- **6 条 annotation 字段修正**：只改名字/角色，不新增函数体；若目标函数本来字节匹配，`mangled_map` 配对改善后可能让 partial→L1，否则 L1 不动。必须重跑 `match`，不能只看 `rsite`。
- **8 条 vtable 导出修正**：改的是数据表名/归属，不改变任何函数字节；L1 预期不变，收益仅在 `rsite`/表 owner/生成头一致性。
- **1 条自由名归属**：会改变符号发射和配对，可能影响 L1/partial；先只改一个 owner，`match` 前后对账。
- **24 条无安全修复**：不产生 L1 变化；其中 18 条 dtor 是 IDB/度量问题，6 条是纯数据目标/未定界表。

## 8. 三张工单

1. **A：6 条 dtor 字段**（§3）——改 `structs/<Cls>.json` 的 `methods[VA].name/role/flags`；`apply→export→codegen`；若 6 条字段全部生效，target-aware 机制上减少 6（33）；**不以该数字作为验收判据**，以逐条符号/证据为准。
2. **B：8 条 vtable 导出**（§4）——修 `asm/pal3/vtables.json` 的 owner/边界，按 struct `vtables` 建 per-class 表；预期 8 条归 data_target，不影响 L1。
3. **C：1 条自由名归属 + 2 条表起点**（§5/§6）——先裁 0x43DE40 与 0x56A9C0/0x56AE48 的表/载体归属；不硬写字段。

## 9. 复跑

```bash
python3 - <<'PY'
import json
s=json.load(open("data/status/s4_baseline.json"))["stats"]
print("rsite_unresolved", s["rsite_unresolved"])
print("samples", len(s["rsite_unresolved_samples"]))
PY
```

**验收时**：重新读 `s4_baseline` 的 `stats.rsite_unresolved` 与 samples；若基线被并发刷新，先冻结副本（同 #722 做法），不能拿旧快照冒充当前。
