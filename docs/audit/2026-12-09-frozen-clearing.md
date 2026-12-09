# check 17 条 frozen：逐条证据与裁决

任务 `#619`。范围：`pipeline/cli.py check` 的 `FROZEN:` advisory，不扩 frozen 基线，不改门禁代码。
基线：`0 new errors + 17 frozen(advisory), 58 warnings — PASS`；处理后：`0 new errors + 8 frozen(advisory), 8 warnings — PASS`。

## 0. 结论

- 已清 9 条：5 条陈旧 `decompile_plan` skip 双注、1 条 C1（覆盖 2 个槽名）、3 条 C9（UIEmote vtable 起点/分层错 + 签名错）。
- 未清 8 条：全部是 C7（CCBPanelSlot 2、RenderTarget 2、gbBinkVideo 4），裁决为“需另卡建 bases/子对象布局”，本卡不硬改。
- 未动 frozen 基线、未动 `check_annotations.py`、未用 `dossier_pending.json` 挂账。
- C7 不是“缺 methods 名字”，而是这 3 个类没有建 `bases`/子对象；直接补基类会让现有绝对偏移成员与基类重叠。
- C9 不是“门禁不支持子表偏移”：原注解把 `0x56b044` 的 3 槽次级表当成主表并拼上 7 槽，属于 vtable 起点/分层建模错；拆成 0x56b050(7)+0x56b044(3) 后 C9 消失。

## 1. 17 条总表

| # | 门禁 | 类/地址 | 裁决 | 证据位置 |
|---|---|---|---|---|
| 1 | skip | `0x411ba0` | 删除陈旧 skip | 同址 `PalScriptBlendTimer::~PalScriptBlendTimer` |
| 2 | skip | `0x4431b0` | 删除陈旧 skip | 同址 `CCBPanelSlot::~CCBPanelSlot`（slot5 deleting） |
| 3 | skip | `0x4c5d70` | 删除陈旧 skip | 同址 `CEffectSystem::~CEffectSystem` |
| 4 | skip | `0x53d3f0` | 删除陈旧 skip | 同址 `CScreenModeNode::~CScreenModeNode` |
| 5 | skip | `0x541e40` | 删除陈旧 skip | 同址 `UICursor::~UICursor` |
| 6 | C1 | `gbBinkVideo` 2 槽 | 补继承名 | `0x445e70=ShowClipped`、`0x445b90=Create` |
| 7 | C7 | `CCBPanelSlot:0x445b90` | 未清，另卡建 bases | ctor/vptr + 成员 +4 起 |
| 8 | C7 | `CCBPanelSlot:0x445d10` | 同上 | 同上 |
| 9 | C7 | `RenderTarget:0x445b90` | 未清，ICF 折叠 | `m_iMode@0` 证明非 UIWnd 派生 |
| 10 | C7 | `RenderTarget:0x445e70` | 同上 | 同上 |
| 11 | C7 | `gbBinkVideo:0x43de40` | 未清，折叠载体 | `UIListBox::HideAll` 同址 |
| 12 | C7 | `gbBinkVideo:0x445b90` | 未清 | UIWnd 继承槽，`bases=None` |
| 13 | C7 | `gbBinkVideo:0x445e70` | 未清 | 同上 |
| 14 | C7 | `gbBinkVideo:0x524970` | 未清，折叠载体 | `CCBRoleState::Render` 同址 |
| 15 | C9 | `UIEmote:0x44ab00` | 已清：表拆分 | 次级表 slot1 GetType |
| 16 | C9 | `UIEmote:0x44e980` | 已清：主表 slot2 + 签名对齐 | `ret 0x8`；BOOL(int,int) |
| 17 | C9 | `UIEmote:0x44eb40` | 已清：次级表 slot0 | `sub ecx,0x44; jmp 0x44e5c0` |

## 2. 已清 9 条

### 2.1 五条 skip 双注

`data/annotations/decompile_plan/entity_decisions.json` 与 `external_exclusions.json` 中，这 5 个地址同时存在于 `skip` payload 和 `structs/*.json` 的 `methods`。门禁 `_PLAN_DECL`/skip 双注规则据此报 frozen；但 5 条 skip 记录都是陈旧重复，方法侧已有真实定义：

- `0x411ba0`：`PalScriptBlendTimer` 的 `~PalScriptBlendTimer`，方法台账已登记。
- `0x4431b0`：`CCBPanelSlot` 的 deleting dtor；`0x4431b0` 体 `call 0x4431d0`，`0x4431d0` 写 `[ecx]=0x56ae2c` 后 `jmp 0x442e80`。
- `0x4c5d70`：`CEffectSystem::~CEffectSystem`，方法台账已登记。
- `0x53d3f0`：`CScreenModeNode::~CScreenModeNode`，方法台账已登记。
- `0x541e40`：`UICursor::~UICursor`，方法台账已登记；`external_exclusions` 的 payload 本身带 `legacy_declaration_only: true`，是更早的“声明收编形”残留，删除不改变方法定义。

处理：按 `"va"` 块删除 5 条记录（4 条在 entity_decisions，1 条在 external_exclusions），JSON 解析通过。未改 `skip_functions.json`（该文件本就不存在，`[PLAN]` 视图从 plan 读，不读旧文件）。

### 2.2 C1 gbBinkVideo 两槽

`gbBinkVideo` 主表 `0x570630` 的 slot0/slot4 原只有地址、没有 `name`；补 `ShowClipped`/`Create`，名字来自基类 `UIWnd` 的同槽函数：
`0x445e70`（`UIWnd::ShowClipped`）与 `0x445b90`（`UIWnd::Create`）。
补名后 C1 消失；同时 C7 暴露出 gbBinkVideo 的 4 个自有槽（见 4.3），这是同一数据缺失的另一面，未用改名绕过。

### 2.3 C9 三条：UIEmote 表起点/分层错

返工复核确认：`UIEmote` ctor 的两个写表点（`_disasm_cache.txt:103932-103933`）是

```
44e58f: c7 06 50 b0 56 00    mov DWORD PTR [esi],0x56b050       ; 主表 7 槽
44e595: c7 46 44 44 b0 56 00 mov DWORD PTR [esi+0x44],0x56b044  ; GameObject +0x44 次级表 3 槽
```

原注解把 `vtables[0].addr` 记成 `0x56b044`，并把 3 槽次级表 + 7 槽主表拼成一张 10 槽表；C9 因此按同槽序拿“本类槽名”和基类槽名比较，报出 3 条错位。正确模型：

- `vtables[0] = 0x56b050`，7 槽，与 `scScriptInstance.json` 的 `0x56b050` 同址（`base=scScriptInstance`）；UIEmote 无自有覆盖，按继承表记录。
- `vtables[1] = 0x56b044`，3 槽，`base=GameObject`；这是 GameObject 基址 +0x44 的次级表。
- 次级表 slot0 `0x44eb40` 的真实体是 `44eb40: sub ecx,0x44` → `jmp 0x44e5c0`，即 GameObject +0x44 子对象到 UIEmote deleting dtor 的 **adjustor thunk**，不是空体 `Reset`；已把槽名/方法名改为 `_sdtor_adj_thunk` 并在 `name_note` 留证。
- `0x44e980` 的 `ret 0x8` 是 2 个栈参硬证；主表 slot2 与 `scScriptInstance::Update` 同址，签名对齐为 `BOOL __thiscall(int,int)`，不再与基类 `BOOL(int,int)` 冲突。

处理后 C9 三条全部消失；`check` 从 `0 new + 11 frozen` 变为 `0 new + 8 frozen`。这不是“门禁增加支持”，而是注解模型纠正。

## 3. C7 的共性判据

`check_annotations.py` 的 C7 逻辑：主表槽地址若不在 `bases` 链祖先槽集合中，就视为“本类自有槽”，要求本类 `methods` 有对应条目；否则报 C2039 定义路由断链。当前 8 条涉及的 3 个类都没有建 `bases`（`CCBPanelSlot.bases=[]`、`RenderTarget.bases=[]`、`gbBinkVideo.bases=None`），所以 UIWnd 的继承槽被当成自有槽。

不能直接补 `bases` 的原因（逐类给证据）：

- 补 `bases` 会改变生成头的继承与成员相对偏移；这 3 个类的 `known_members` 都是**绝对偏移、从 +0/+4 起**，一加基类就会与基类区域重叠（`check` 的 C10 布局门会拦，codegen 也会生成错误布局）。
- 这些类里还有 ICF 折叠造成的共享函数地址，不是继承；把共享函数当地址证据补基类会引入假继承。

因此裁决：C7 保留为 advisory，另开“bases/子对象布局建模”卡处理；本卡不硬改。

## 4. C7 逐条

### 4.1 CCBPanelSlot `0x445b90`、`0x445d10`

- 主表 `0x56ae2c` 的 slot0=`0x445e70`、slot4=`0x445b90`、slot6=`0x445d10`；slot4/6 当前无 `name`，但地址分别等于 `UIWnd::Create`、`UIWnd::OnMessage`。
- 二进制写点：`0x443190` 先 `call 0x442e10`，再 `mov DWORD PTR [esi],0x56ae2c`；`0x4431d0` 同样写 `[ecx]=0x56ae2c` 后 `jmp 0x442e80`（deleting dtor 路径）。
- 成员证据：`CCBPanelSlot.json` 的成员从 `+0x4` 起（`m_nDimH@0x4`…`m_Widget@0x5c`），`binary_size=476`。若补 `CCBResultWindow`（180B）为基类，`+0x4` 起的成员全部落进基类区，布局必错。
- 影响：`0x443190` 当前在 `function_identity.json` 标为 `CCBResultWindow`，但写的是 `0x56ae2c`（CCBPanelSlot 表）；这是另一个归属待核项，不能作为补 bases 的依据。
- 补充口径：`CCBPanelSlot` 的 `0x445e70` 不在本次 8 条内，其免检来自 `data/status/dossier_pending.json` 的在册挂账，不是 `bases` 链；本次未改该文件。
- 裁决：保留 2 条 C7；建议另卡先定 `0x443190` 归属与 CCBPanelSlot 基类布局，再清。

### 4.2 RenderTarget `0x445b90`、`0x445e70`

- 主表 `0x56c590`，`base` 字段写 `UIWnd`，但 slot0=`0x445e70`、slot4=`0x445b90`；`RenderTarget.json` 的 `known_members` 明确 `m_iMode@0x0`、`m_Texture@0x4`、`m_nRenderX@0x8`。
- 若 RenderTarget 在 +0 有 UIWnd 基类，`m_iMode@0` 与基类 vptr/字段冲突；因此它**不是** UIWnd 派生，`base: UIWnd` 本身可疑。slot0/4 与 UIWnd 同址，最合理解释是空体/同形函数的 ICF 折叠，而不是继承。
- 裁决：保留 2 条；应先核 `0x56c590` 是否真属于 RenderTarget（或 `RenderTargetNode`），以及 `base` 字段来源；不在本卡改表/改基类。

### 4.3 gbBinkVideo `0x43de40`、`0x445b90`、`0x445e70`、`0x524970`

- 主表 `0x570630`，`base: UIWnd`；但 `gbBinkVideo.json` 的 **`bases=None`**（本卡未改），即注解并没有声明 UIWnd 继承，C7 因此把这些槽当自有。
- ctor 候选 `0x523f30`：`call 0x43dcd0`（`UIListBox::UIListBox`），随后在 `+0x168/+0x200/+0x298` 等偏移构造子对象。
- 成员：`m_pos@0x4`、`m_hBink@0xc`、`m_Cpk@0x10`；`binary_size=1835912`。若补 `UIListBox`（72B）基类，`m_pos@0x4`/`m_hBink@0xc` 落进基类区，布局冲突。
- 同址归属：`0x43de40`=`UIListBox::HideAll`，`0x524970`=`CCBRoleState::Render`（方法台账各有 owner）；这是 ICF 共享载体，不是 gbBinkVideo 的自有实现。
- 裁决：保留 4 条；需要“折叠载体多认领”或“子对象布局”的另卡设计，不能在本卡靠补 methods 绕过（N17 会拦多类认领，且 `multi_claim_ledger` 不在本卡写域）。

## 5. 改动与验证

改动文件（只在这 4 个文件 + 本文件）：

- `data/annotations/decompile_plan/entity_decisions.json`：删 4 条陈旧 skip。
- `data/annotations/decompile_plan/external_exclusions.json`：删 1 条陈旧 skip。
- `data/annotations/structs/gbBinkVideo.json`：补 2 个槽名。
- `data/annotations/structs/UIEmote.json`：vtable 拆成 `0x56b050`(7)+`0x56b044`(3)、`0x44eb40` 改名 `_sdtor_adj_thunk`、`0x44e980` 签名对齐 `BOOL(int,int)`。
- 本文件。

未改：`data/status/*baseline*`、`pipeline/check_annotations.py`、`dossier_pending.json`、`skip_functions.json`（不存在）。

复跑：

```bash
python pipeline/cli.py check
# 当前：0 new errors + 8 frozen(advisory), 8 warnings — PASS
```

probe 读数（`python pipeline/cli.py probe all`，2026-12-09 19:05 起）：

- `S2 cpp: 221/230 ok | own-fail 9`；满足本卡 `ok≥221`。
- probe 进程因**链接层门禁** exit 1：`unresolved externs 694 -> 857（units_linked 225 -> 221 未增）`。这是 `pal3/src` 的既有状态，不由本卡的注解/plan 文件产生——本卡无 `.cpp/.h` 改动，probe 只编译现有 cpp，不读 `decompile_plan` 或 vtable 槽名；链接层另卡处理，本卡不刷新 `link_census.json`。
- `UIEmote` 的签名/vtable 改动未跑 codegen，故当前 `pal3/src` 还是旧生成物；它不影响本次 `check` 读数，若后续重生成需再跑 probe。

C7 剩余 8 条如需清零，建议开一张独立卡：bases/子对象布局（含 `0x443190` 归属复核、RenderTarget 表归属、gbBinkVideo 折叠载体）。
