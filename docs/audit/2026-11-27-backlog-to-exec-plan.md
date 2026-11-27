# 挂账四项转执行清单：C2DSpark / CCBStage / CCBRoleState / 402,824B 身份

> 只读盘点卡（#55）。本卡**不改注解、不跑 loop、不重跑 census**；所有读数来自当前工作树注解 JSON、`original/PAL3.exe.asm`（IDA 文本）与现有 census 快照。
> 读数时点：2026-11-27 03:45–03:52（Asia/Shanghai）。写面：`docs/audit/` 仅本文件。
> 前序：`docs/audit/2026-11-27-r6-residual-census.md`（#29 四项事实清册）、`docs/audit/2026-11-27-402824-identity.md`（#49 身份裁决）、`docs/audit/2026-11-27-ccctdata-430k-hole-census.md`（#46 430,256B 归属）。

## 0. 一分钟结论

| # | 项 | 注解现值 | 实测真值 | 证据级 | 能否直接开工 |
|---|----|---------|---------|--------|-------------|
| 1 | C2DSpark 尺寸 | 24,688（0x6070） | **22,640（0x5870）** | A（尺寸）/ **缺口在 tagSpark 44B 内部布局** | **需补一条证据**（tagSpark 的 44B 成员布局） |
| 2 | CCBStage 三数字 | 673,988（0xA48C4） | **673,968（0xA48B0）**；672,040 是另一个对象 | B+ | **可直接开工**（连同 vtable 归属纠正） |
| 3 | CCBRoleState 写界 | 22,224（0x56D0） | ctor 写界 **20,568（0x5058）** | B（已有反证：尾部至少 0x56CC 属 PropUI） | **需补一条证据**（0x5060–0x50A0 的 this 来源） |
| 4 | 402,824B 身份 | SwordUI 388,952 / UIFrameWnd | **402,824 / UIListBox / 表 0x56F29C** | A−（#49） | **可直接开工**（#49 §7 七步） |

依赖与建议顺序：**SwordUI（1）→ CCBStage（2）→ C2DSpark（3，补证后）→ CCBRoleState（4，补证后）**。四项互不阻塞，但同窗口改注解会互相污染 loop 读数，建议一张卡一次 loop。

## 1. 复现命令与公共读数

```bash
# 注解现值（本卡实跑，2026-11-27 03:46）
python3 - <<'PY'
import json
for n in ["C2DSpark","CCBStage","CCBRoleState","SwordUI","CCBSystem","CUtil"]:
    d=json.load(open(f"data/annotations/structs/{n}.json"))
    print(n, d.get("binary_size"), d.get("bases"), len(d.get("known_members") or {}),
          len(d.get("methods") or {}), [v.get("addr") for v in (d.get("vtables") or [])])
PY
# C2DSpark:      24688 None 20 9 []
# CCBStage:      673988 [{'name':'UIListBox','offset':0}] 20 229 ['0x005705d0']
# CCBRoleState:  22224  [{'name':'UIListBox','offset':0}] 89 213 ['0x0056b364']
# SwordUI:       388952 [{'name':'UIFrameWnd','offset':0}] 134 1 []
# CCBSystem:     90840  None 39 101 []
# CUtil:         1772   None 18 14 ['0x005705f4']
```

census 快照（本卡未重跑，仅引用并注明时点）：

- 路径 `data/status/struct_holes_20261125.json`
- mtime **2026-11-27 03:32:00**、大小 82,896B、sha256 前 16 位 **909d84164b34dbb9**
- `_meta`：classes_with_holes **199**、total_holes **1040**、total_hole_bytes **801,950**、unresolved_type_members 6、vptr_exempt 58、overlay_twin_bytes 919,393
- 四项在表值：SwordUI size 388,952 / 46 洞 / 12,700B；CCBRoleState 22,224 / 27 洞 / 6,483B；CCBStage 673,988 / 2 洞 / 36B；**C2DSpark 不在表内**（无洞，其矛盾是「注解尺寸 vs 分配常量」，不是洞）。
- 该文件 `git status` = **M**（并发卡在写，非本卡）。

## 2. C2DSpark：24,688 → 22,640（尺寸 A 级，缺 tagSpark 44B 布局）

### 2.1 现状三列

| 注解值 | 实测值 | 差异 |
|---|---|---|
| binary_size 24,688（0x6070） | 22,640（0x5870） | −2,048（正好 0x800） |
| `m_Spark` = `C2DSpark_tagSpark[512]` @0x0，元素 48B | 512 × **44B** = 0x5800 | 每元素 −4B |
| 尾字段 `m_fDisplayWidth`@0x6000 … `m_Quad`@0x6048 | 实际 @0x5800 … @0x5848 | 全体 −0x800 |

### 2.2 证据（A 级尺寸）

- 分配唯一：`push 5870h` @`original/PAL3.exe.asm:413627`（`grep -c "push    5870h"` = 1）→ `??2` → `call sub_4D5AB0` → 下一块起始处 `mov [esi+34h], eax` @asm:413651（宿主 `sub_5125E0` = CCBSystem ctor，`CCBSystem+0x34` = `m_p2DSpark`）。
- ctor `sub_4D5AB0`（asm:317736 起）最高写 `mov dword ptr [esi+586Ch], 0FFFFFFFFh`；`[esi+5868h]/[esi+5818h]/[esi+5820h]/…` 一片初值都在 0x5818–0x586C，**越过 0x5870 无写点**。
- Render `sub_4D6380`（asm:318566 起）读 `[esi+5800h]`（width）/`[esi+5804h]`（height）/`[esi+5808h]`（current）/`[esi+580Ch]`（bigLum）/`[esi+5818h]`（mouseTrack）——与「尾字段 0x5800 起」逐位对应。
- 算术闭合（两套同时闭合，互为校验）：
  - 现注解：末员 `m_Quad` gbUIQuad@0x6048 + 40 = **0x6070 = 24,688** ✓（注解内部自洽，但整体比分配大 0x800）。
  - 平移后：`m_Quad`@0x5848 + 40 = **0x5870 = 22,640** ✓ = 分配常量。
  - 数组：512 × 44 = 22,528 = 0x5800 ✓（尾 0x70=112B 给尾字段+Quad）。

### 2.3 唯一的缺口：tagSpark 内部 12 员如何从 48B 收到 44B

`C2DSpark_tagSpark.json` 现 binary_size=48、12 员（0x0 pTexture1 … 0x2c pRenderEffect）。若元素变 44B，0x2c 的 `pRenderEffect`（int/指针，4B）末端 = 0x30 > 0x2c，必须重排或有一个成员其实不存在。

**补证动作（一条命令级）**：读 `CreateSingle @0x4D5EC0` / `CreateMore @0x4D6050` 体内对元素指针的写入偏移，确认 0x0–0x2b 各字段真实占用；或 `objdump` 元素步进（`imul …, 2Ch` vs `30h`）。

```bash
sed -n '<sub_4D5EC0 起 120 行>' original/PAL3.exe.asm | grep -E "\\+0x|\\+2[0-9A-F]h"
```

### 2.4 修法选项

| 选项 | 做法 | 代价 | 风险 |
|---|---|---|---|
| **A（推荐）** | size→22,640；`m_Spark` stride→44；尾 18 员全体 −0x800（0x6000→0x5800 … 0x6048→0x5848） | 一文件（+tagSpark 一文件），header 布局大变 | 中：tagSpark 12 员需同步收 44B，须先补 §2.3 |
| B | 只改 size，不动成员 | 0 | **不可行**：尾成员落在 0x6000 > 0x5870，越界 |
| C | 保持不动 + note 说明「实际分配 0x5870」 | 0 | 矛盾留档，但尺寸门禁永远红 |

### 2.5 影响面与门禁

- 引用：`CCBSystem.m_p2DSpark @+0x34`（1 处类型）；`pal3/src` 涉及 C2DSpark 的文件 **7 个**（`grep -rl C2DSpark pal3/src`）。
- 无 bases、无 vtable、无全局实例 ⇒ 只影响 `C2DSpark.h` 布局与其方法体偏移，**不影响 EquipUI/LineupUI 的段布局**（卡面举例需纠正：这两类的大数组是 `UIParticle`/`pTagPlayerSet` 族，与 C2DSpark 无关）。
- 门禁：`check`（秒级）→ `loop --expect-*`（20–25min，含 apply/export/codegen/probe/match）→ `tools/census_struct_holes.py`（秒级，刷新 census）→ `tools/verify_fix.py --class C2DSpark`。

## 3. CCBStage：673,988 → 673,968，并把 vtable 0x5705D0 归还 672,040 对象

### 3.1 三个数字各自属于谁（本条纠正 #29 的一处 store 偏移）

| 数字 | 归属 | 证据 |
|---|---|---|
| **672,040（0xA4128）** | `CUtil` 的一个子对象，现注解为 `m_pBattleSystem`（char*） | `push 0A4128h`@asm:438657 → `??2` → `call sub_51D710`（写表 `off_5705D0`）→ `mov [esi+6CCh], eax`@asm:438677（`sub_5232B0` = CUtil::InitGameSystems）。**注意：`#29` 记的 `[esi+6C8h]` 是上一笔 0x1578 对象的存储（m_pScreenMode），差一个槽位** |
| **673,968（0xA48B0）** | **CCBStage**（本项要改的真值） | `push 0A48B0h`@asm:413390（CCBSystem ctor `sub_5125E0`）→ `call sub_4FB9A0`（`rep stosd 0x2922C` 全域清零；从 +0xAC0 起 256 段×0xA48、每段清 44B；`[obj]=arg0`、`[obj+4]=arg0->+0x10`；**不写 vtable**）→ `[CCBSystem+0x14]` = `m_pStage`（注解类型 `CCBStage*`） |
| **673,988（0xA48C4）** | 纯注解算术 | `m_TaskGroups@0xa8` 256×0xA48 → 0xa48a8；`m_nTodo_A48A8@0xa48a8`（4B→0xa48ac）+ `m_dwAniFlagOver@0xa48c0`（4B→0xa48c4） |

### 3.2 现状三列

| 注解值 | 实测值 | 差异 |
|---|---|---|
| binary_size 673,988（0xA48C4） | 673,968（0xA48B0） | +20B（两个尾员越出 arena） |
| vtable `0x005705D0` | 该表由 672,040 对象的 ctor 写；CCBStage 的 ctor 不写表 | 表的类归属错挂 |
| 末员 `m_dwAniFlagOver@0xa48c0` | 0xa48c0 起 4B，末端 0xa48c4 > arena 尾 0xa48b0 | **越界 20B，必须删** |
| `m_TaskGroups@0xa8` 256×0xA48 → 0xa48a8 | 落在 arena 内（0xa48a8 < 0xa48b0，余 8B pad） | ✓ 保留；`m_nTodo_A48A8@0xa48a8` 4B 也在内 |

### 3.3 修法选项

| 选项 | 做法 | 代价/风险 |
|---|---|---|
| **A（推荐）** | size→673,968；删 `m_dwAniFlagOver`；`m_nTodo_A48A8` 保留并诚实说明（8B 尾 pad 内）；**删 vtable `0x5705D0` 条目**；同卡在报告里记「表 0x5705D0 主 = 672,040 对象（CUtil.m_pBattleSystem），类名另案」 | 一文件（CCBStage.json）；若同卡想顺手改 CUtil.m_pBattleSystem 类型会扩面，建议只加 note |
| B | 只改 size，不删 vtable/末员 | 0 | 不可行：末员越界造新洞；vtable 仍错挂 |
| C | 保持 + note | 0 | 20B 越界与表归属矛盾长期挂着 |

### 3.4 影响面与门禁

- `CCBSystem.m_pStage` 类型不变（仍 `CCBStage*`），但 672,040 对象的类名未定 ⇒ 若后续给它立类，`CUtil.m_pBattleSystem` 与表 `0x5705D0` 要一起迁（**另卡**）。
- `pal3/src` 涉及 CCBStage 的文件 **64 个**（引用面最大），删 vtable 会改变头文件虚表发射形态 ⇒ 必须先 `check` 看 C10/槽契约告警数量，再决定是否同窗口跑 loop。
- `Scene.json`/`SystemUI` 的 members_note 提到表 0x56F29C（不是本表），与本项无关。
- 门禁：`check`（重点看 C10 布局冲突与 vtable 槽契约）→ `loop` → `census_struct_holes.py` → `verify_fix --class CCBStage`。

## 4. CCBRoleState：22,224 vs 20,568，尾部至少 0x56CC 已证属 PropUI

### 4.1 现状三列

| 注解值 | 实测值 | 差异 |
|---|---|---|
| binary_size 22,224（0x56D0） | ctor 写界/分配常量 **20,568（0x5058）** | +1,656B（0x678） |
| 89 员，末员 `m_BattleFlags@0x56CC`（int→0x56D0） | ctor `sub_456AB0`（asm:118500）最高写 `[esi+5054h]`；分配 `push 5058h`@asm:118489（`sub_44C120`） | 23 个成员 ≥0x5058 在写界之外 |
| 另有 `ClearAndSetGP` 分配 `0x50A4=20,644`@asm:0x51272B → `sub_4EC680`（0x1429 dwords 全域清零、无表） | 是另一个零填类，不是 CCBRoleState 的第二个分配 | 不能拿来解释 22,224 |

### 4.2 新增反证（本卡实测，强于 #29 的「两解待裁」）

- `[esi+56CCh]` 的访问者：`sub_46D140`（**PropUI 的 ctor**，PropUI 28,892B），`lea ecx,[esi+56CCh]`@asm:163289、@asm:163524、`mov edx,[esi+56CCh]`@asm:164858、后续 165290/165535/165796/166217/166237 同族 ⇒ **0x56CC 是 PropUI 域内的偏移**，不是 CCBRoleState 的成员。
- `[esi+5060h]` 的写点：`sub_4EC830`@asm:353702、`sub_4F7910`@asm:373749（函数身份未定，需看调用点 esi 由哪个 alloc 产生）。
- 即：注解锁宣称的「尾部效果参数/滚动/战斗旗」是**把 PropUI 与另一个类的成员/偏移并进了 CCBRoleState**（与 #46 的「两对象方法混装」同型）。

### 4.3 唯一缺口与补证命令

缺口：0x5060–0x50A0 那 15 个效果字段的 this 来源。

```bash
# 1) 看 sub_4EC830 / sub_4F7910 的调用点，esi 来自哪个 new/哪个成员
grep -n "sub_4EC830\|sub_4F7910" original/PAL3.exe.asm | head
# 2) 取最近一次调用点的前 30 行，看 lea/mov ecx, [X+off] 的 X 与该 off 是否对应 CCBRoleState 宿主
```

### 4.4 修法选项

| 选项 | 做法 | 风险 |
|---|---|---|
| **A（补证后）** | size→20,568；删 23 个越界成员（或把已证属 PropUI 的迁回 PropUI） | 中：若其中真有 CCBRoleState 的字段，删了会让生成源码少字段（编译错误/引用失锚） |
| B | 保持 22,224 + note 说明「ctor 只覆盖 0x5058」 | 低，但矛盾不消失；`census` 会把 0x5058–0x56D0 记为洞 |
| C | 只删已证属 PropUI 的 0x55C8–0x56CC（6 员），其余保留待证 | 低-中：可先做一半，尺寸暂留 22,224 |

### 4.5 影响面与门禁

- `pal3/src` 涉及 CCBRoleState 的文件 **40 个**；`RoleStatePanel`/`CCBCamControl` 都有相关成员，改尺寸可能连带布局投影（`base_size` 链）。
- 门禁：`check` → `loop`（**必须**，因改 binary_size 触发 §7 红线）→ `census_struct_holes.py` → `verify_fix --class CCBRoleState`。

## 5. 402,824B 身份：并入 SwordUI（#49 裁决，执行清单在此汇总）

### 5.1 现状三列

| 注解值 | 实测值 | 差异 |
|---|---|---|
| SwordUI 388,952、bases `UIFrameWnd@0`、无 vtable、methods 1 | **402,824（0x62588）**、二进制基类 **UIListBox**（ctor 首调 `sub_43DCD0`）、表 **0x56F29C**（ctor 写 @asm:245101） | +13,872（PAL3 尾部新增 2×UIRoleDialog 等） |
| Scene 493,156、40 methods（含 `0x004ad140`）、members_note 记表 0x56F29C | 493,156 是 Scene 的实际尺寸（g_SceneBuf 0xC21FE8–0xD8B314，步长0x16932C/3 元素） | 表/方法错挂在 Scene |

### 5.2 证据与结论

- `push 62588h` 全库唯一（asm:240548）→ `call sub_4A6F10` → `[RoleStatePanel+0x2AFC8]`（asm:240568）；ctor 最后构造 `[esi+62028h]` UIRoleDialog（span 0x558→0x62580，8B 对齐=0x62588）；OnMessage@253370/253375 写 `[esi+62584h]`。
- 身份四判据（尺寸/ctor 清单 vs PDB/表唯一写者/基类首调）全部指向 SwordUI（#49 §5）。
- 结论：**并入现有类 SwordUI**（不新建、不删）。

### 5.3 执行七步（#49 §7 原文，本卡照录并补门禁）

1. `SwordUI.json`：size 388,952→**402,824**；`bases` `UIFrameWnd@0`→**`UIListBox@0`**。
2. 补尾员：0x61AA8/0x62028 UIRoleDialog、0x5EC40/0x5E520 UIStatic[12]、0x5D9EC UIButton[5] 等；0x5EF58–0x62588 须有 owner。
3. `Scene.json`：把四条方法（Render 0x4AD140 / Update 0x4AD540 / OnMessage 0x4ADC30 / ~Scene 0x4A7670）与表 0x56F29C 迁至 SwordUI。
4. `Scene.json`：保留 Scene 自己的方法（0x410xxx/0x41Fxxx）与尺寸 493,156，删表与四条方法。
5. `RoleStatePanel.json`：`0x2afc8` 由 `void*` → `SwordUI*`（实施卡过 loop）。
6. 更正 #45 报告「SwordUI 不可证为独立类」的结论。
7. `EquipUI.cpp:1837` 的 `(CCCTData*)operator new(0x62588u)` 强转错名 —— 挂账另卡。

### 5.4 影响面与门禁

- 引用：`SwordUI` 4 个 cpp/1 个 global；`Scene` 的方法表与 18 员大区另有双布局冲突（members_note 已记），**迁方法本身不动成员**，风险可控。
- 门禁：`check` → `loop` → `census_struct_holes.py`；SwordUI 有 vtable（迁入后）需看槽契约；#49 报告的 13,872 差额不再作为洞。

## 6. 依赖图与顺序

```
C2DSpark ──(仅 CCBSystem.m_p2DSpark)──┐
CCBStage ──(CCBSystem.m_pStage)───────┤ 四项互不阻塞
SwordUI ──(RoleStatePanel+0x2AFC8 + Scene 表/方法)──┤ 但同窗口改注解会互相污染 loop
CCBRoleState ──(独立)─────────────────┘
```

- **卡面举例纠正**：C2DSpark 尺寸**不影响** EquipUI/LineupUI 段布局（那两类的大数组是 UIParticle/pTagPlayerSet 族）。四项里唯一有跨类类型牵连的是 SwordUI（RoleStatePanel / Scene）。
- 建议顺序（按证据强度与爆炸半径）：
  1. **SwordUI**（A−、引用面 4 cpp；#49 七步现成）
  2. **CCBStage**（B+、64 cpp；先 check 看 vtable 删除的槽契约告警）
  3. **C2DSpark**（尺寸 A、引用面 7 cpp；补 tagSpark 44B 布局后一把改）
  4. **CCBRoleState**（B、40 cpp；补 0x5060–0x50A0 归属后改，且必须过 binary_size 红线）

## 7. 挂账转执行清单（可直接照单建卡）

| 建议卡标题 | 写面路径 | 前置依赖 | 验收要点 | 门禁成本 |
|---|---|---|---|---|
| R8-T1 SwordUI 重铸（402,824 + UIListBox 基类 + Scene 表/方法迁入） | `data/annotations/structs/SwordUI.json`、`Scene.json`、`RoleStatePanel.json`、（可选 `EquipUI.cpp` 仅注释） | #49 报告；Scene.members_note 的双布局冲突不阻塞方法迁移 | size=402,824；bases=UIListBox@0；0x56F29C 表与四条方法只在 SwordUI；RoleStatePanel 0x2afc8 类型为 SwordUI*；`check` 0 new；loop L1 不降 | check 秒级 + loop 20–25min + census 秒级 |
| R8-T2 CCBStage 尺寸与表归属纠正（673,968 / 删 0x5705D0 / 删 1 越界员） | `data/annotations/structs/CCBStage.json`（CUtil.json 仅 note） | 无（672,040 类名另案） | size=673,968；m_TaskGroups 止 0xa48a8；m_dwAniFlagOver 删除；vtable 条目不指向 672,040 的表；`check` C10 不增；loop 不降 | check + loop + census |
| R8-T3 C2DSpark 尺寸重算（22,640 / stride 44 / 尾段 −0x800） | `C2DSpark.json`、`C2DSpark_tagSpark.json` | **先补 tagSpark 44B 布局**（CreateSingle/CreateMore 体偏移） | size=22,640；末员 Quad@0x5848 止 0x5870；尾字段偏移全体 −0x800；`check` 布局无越界；loop 不降 | check + loop + census |
| R8-T4 CCBRoleState 写界裁定（20,568 / 清尾部混入成员） | `CCBRoleState.json` | **先补 0x5060–0x50A0 的 this 来源**；已证 0x56CC 属 PropUI 可直接迁回 | size 与 ctor 写界一致（20,568）；尾部无越界成员；0x56CC 归属 PropUI；`check` 0 new；loop 不降（binary_size 红线） | check + loop + census + verify_fix |

## 8. 未决（本卡不解决，留给执行卡）

1. **672,040 对象的类名**：现挂 `CUtil.m_pBattleSystem`（char*），表 0x5705D0 主人。需要一条独立取证（ctor 清单/PDB 对照）才能立类；在立类前，CCBStage 删表后该表会处于「无类登记」状态，建议 T2 卡在 CUtil.json 加 note 记账。
2. **CCBRoleState 0x5060–0x50A0 的宿主**：15 个效果字段的 this 来源未定（PropUI 已排除 0x56CC；其余可能属 RoleStatePanel 或第三个类）。
3. **tagSpark 44B 布局**：12 员如何在 44B 内排布（0x2c 的 pRenderEffect 是否真实存在）。
4. **Scene/SystemUI 双布局冲突**：members_note 记「m_NoteItem[99]@0x22A0C 与 m_roles Role[50]@0xE0E4 争夺 350KB 区，双方都有语料」——SwordUI 只迁方法不动成员，但跑 loop 时 Scene 的 C10 告警可能被放大，需在 T1 卡记录基线。
5. **C2DSpark 是否还有第二个分配**：`grep -c "push    5870h"` = 1 已确认唯一；若后续发现动态尺寸则本结论需复核。

## 9. 只读自证

```text
$ git status --short docs/audit/ data/annotations/structs/C2DSpark.json \
    data/annotations/structs/CCBStage.json data/annotations/structs/CCBRoleState.json \
    data/annotations/structs/SwordUI.json pal3/src
?? docs/audit/            （仅新增本报告，其余并发卡的 M/?? 与本卡无关）
# 本卡未执行：pipeline/cli.py loop / apply / export / codegen / match
# 本卡未执行：tools/census_struct_holes.py（census 只引用 03:32 快照）
```
