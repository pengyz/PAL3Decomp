# ScreenEffectMgr 363,820B 洞结构诊断与 R4 削减路线（只读）

> **定版（#13）**：本文件是 ScreenEffectMgr 诊断的**唯一现行版（canonical）**。历史稿与 #11 前缀取证稿的关系见 §7；后续修订只写本文件。

任务：#4（tsk_01M8BWGRZZZQCT9Z1BPSZG）。同内容首版曾以 `docs/specs/screeneffect_diag_20261126.md` 交付（#10 拆分卡，因 `data/status/` 当时被 #8 整目录写域占用）；**本文件为 #4 的正式交付件，后续修订以本文件为准**，两份内容一致、结论相同。

数据源：`data/status/struct_holes_20261125.json`、`asm/pal3/ida_structs.json`、`data/status/_disasm_cache.txt`、`asm/pal3/decomp/*.json`。
全程只读：未改 `data/annotations`、`pal3/src`、pipeline 生产文件与任何基线，未跑 apply/export/codegen/probe/match。

## 0. 结论摘要

1. 「355KB 洞」不是未知结构，是**类尾部一个内联 `ParticleEffect` 子对象**：ctor `0x4bee60` 末尾 `lea ecx,[edi+0x454]; call 0x4bc760`，且 `0x454 + sizeof(ParticleEffect)=362,860 = 363,968 = binary_size`，分毫不差。
2. 洞 100% 可由 ctor 反汇编闭合：`0x90..0x94`（4B 未触碰）+ `0x98..0x454`（956B：三段数组初始化 + 两处未触碰）+ `0x454..0x58DC0`（362,860B = ParticleEffect）。
3. R4 只需补一个成员 `ParticleEffect m_particleEffect; // +0x454`，大洞即从 363,816B 塌缩到 956B；余下 956B 中 4B（0x90）、24B（0x98..0xB0）、68B（0x410..0x454）无 ctor 触碰，先诚实留白；前缀两段 6×68B 记录块需命名证据。
4. 另一处**与洞无关但会挡 R4 落地**的布局疑点：注解 `bases` 为空，但 ctor 首条实语句 `0x4bee7f` 调 `PAL3VisNode::PAL3VisNode`（`0x4b6f70`，size=88），而 `ProcessEffect` 实测把 `this+0x4/0x20/0x38/0x50` 当带 vptr 的 `ScreenFadeIn` 子对象用——二者不能同时成立于同一偏移，需单独取证（§3.4），本卡不动。

## 1. 洞清单（与 census 对账）

`data/status/struct_holes_20261125.json` → `classes[cls=ScreenEffectMgr]`：

| 字段 | 值 |
|---|---|
| size | 363,968（0x58DC0） |
| members | 16 |
| bases | 0 |
| holes | `[0x90,0x94,4]`、`[0x98,0x58DC0,363816]` |
| hole_bytes / total_holes | 363,820 / 2 |
| vptr_slot_exempt | true |

对账：`4 + 363,816 = 363,820`；`0x58DC0 - 0x98 = 363,816`（§5 命令 C1 复算）。

## 2. 前 20 簇（按 ctor 闭合结构细分）

大洞 `0x98..0x58DC0` 按 ctor 反汇编切成 19 簇，加 `0x90` 共 20 簇；簇尺寸合计 363,820 = census `hole_bytes`（§5 C2）。

| # | 偏移区间 | 大小 | 形态判定 | 证据等级 | 证据路径 |
|---|---|---|---|---|---|
| 1 | 0x90..0x94 | 4 | 未映射标量/对齐填充（`m_pEffect@0x8c` 与 `m_nEffectCount@0x94` 之间） | B | ctor 与 ProcessEffect 均未触碰 [0x90,0x94) |
| 2 | 0x98..0xB0 | 24 | ctor 只写 `[edi+0xa4]=0`、收尾 `[edi+0xa8]=0`，其余未触碰 ⇒ 未映射头区/填充 | B | `_disasm_cache.txt` 4bee8c、4bef07 |
| 3 | 0xB0..0xF4 | 68 | 记录块：`ArraySort(esi,0xc,4,gbVec3D::ctor)` 在块首构造 4×12B `gbVec3D`（48B），余 20B 未解释 | A | 4bee96–4beeb5：`lea esi,[edi+0xb0]`、`push 0xc/0x4`、`call 0x401810`、`add esi,0x44` |
| 4 | 0xF4..0x138 | 68 | 同上（第 2 块） | A | 同上循环 |
| 5 | 0x138..0x17C | 68 | 同上（第 3 块） | A | 同上循环 |
| 6 | 0x17C..0x1C0 | 68 | 同上（第 4 块） | A | 同上循环 |
| 7 | 0x1C0..0x204 | 68 | 同上（第 5 块） | A | 同上循环 |
| 8 | 0x204..0x248 | 68 | 同上（第 6 块；终点 0xB0+6×0x44=0x248） | A | 同上循环 |
| 9 | 0x248..0x28C | 68 | 第二组记录块，同 4×gbVec3D+20B 结构 | A | 4beeb7–4beed7：`lea esi,[edi+0x248]`、`add esi,0x44`、6 次 |
| 10 | 0x28C..0x2D0 | 68 | 同上（第 2 块） | A | 同上循环 |
| 11 | 0x2D0..0x314 | 68 | 同上（第 3 块） | A | 同上循环 |
| 12 | 0x314..0x358 | 68 | 同上（第 4 块） | A | 同上循环 |
| 13 | 0x358..0x39C | 68 | 同上（第 5 块） | A | 同上循环 |
| 14 | 0x39C..0x3E0 | 68 | 同上（第 6 块；终点 0x248+6×0x44=0x3E0） | A | 同上循环 |
| 15 | 0x3E0..0x3EC | 12 | `gbVec3D` 单元素（经 `[0x56a56c]` 闭包直接构造） | A | 4beed9–4beef0：`lea esi,[edi+0x3e0]`、`call [0x56a56c]`、`add esi,0xc`、4 次 |
| 16 | 0x3EC..0x3F8 | 12 | 同上（第 2 个） | A | 同上循环 |
| 17 | 0x3F8..0x404 | 12 | 同上（第 3 个） | A | 同上循环 |
| 18 | 0x404..0x410 | 12 | 同上（第 4 个；终点 0x3E0+4×0xC=0x410） | A | 同上循环 |
| 19 | 0x410..0x454 | 68 | ctor 未触碰；尺寸恰为一个记录块（0x44），疑似第 7 块或尾部填充 | B | 4beef2 直接 `lea ecx,[edi+0x454]`，跳过本区间 |
| 20 | 0x454..0x58DC0 | 362,860 | **内联 `ParticleEffect` 子对象** | A | 4beef2–4beef8：`lea ecx,[edi+0x454]; call 0x4bc760`；归属见 §3.1；`0x454+362860=0x58DC0` |

关键闭合算式（§5 C3）：`0x454 + 362,860 = 363,968 = ScreenEffectMgr.size`。

## 3. 形态判定与证据

### 3.1 簇 20：内联 ParticleEffect（A 级，确定）

- `asm/pal3/ida_structs.json`：`ParticleEffect.size=362,860`，`bases=[{sg_particle_scene,0}]`。
- `0x4bc760` 的归属：`ParticleEffect.methods["0x004bc760"]` = `ParticleEffect`（ctor），`evidence_level=A`；`source` 记录 new-ctor 三元组 `push 0x5896C; call 0x55353B(new); mov ecx,eax; call 0x4BC760` @site `0x4C8B05`，SIZE=362860 与 PDB 双源独立一致。**该函数没有对应 decomp JSON**（`asm/pal3/decomp/` 下无 `*_004bc760.json`），故本条只引 IDB methods 表 + 反汇编调用点。
- 反汇编双重印证：`0x4beef2 lea ecx,[edi+0x454]` / `0x4beef8 call 0x4bc760`（本类内联构造）；`0x4c8b03 mov ecx,eax` / `0x4c8b05 call 0x4bc760`（独立于本类，`operator new(0x5896C)` 之后）。两处同一函数，且 `0x5896C = 362,860` 与类尺寸相同。
- 影响面：ScreenEffectMgr sizeof 不变（363,968）；新成员落在所有现有成员之后（当前最大成员 0x94），无 overlap；风险仅在头包含（§3.5）。

### 3.2 簇 3–18：两段 6×68B 记录 + 4×12B 尾部（A 级结构，B 级命名）

- ctor 用 `ArraySort(base, count=0xc, elemSize=4, ctor)`：`ArraySort`（0x401810，`int __stdcall(int base,int count,int elemSize,int compareFunc)`）实现为 `for i<elemSize: ctor(base); base += count`，即步长 12B、构造 4 个 12B 对象（`gbVec3D`，ctor 闭包 `[0x56a56c]`）。
- 每记录块实占 68B（`add esi,0x44`）：块首 48B 为 4×`gbVec3D`，块尾 20B 无 ctor 触碰。
- 两段各 6 块：`0xB0..0x248`、`0x248..0x3E0`；第三段 4×12B：`0x3E0..0x410`。
- 结构可确定，**语义名不可从 ctor 得出**：需 `ProcessEffect`/`RenderFade*` 的读写语义证据。按命名铁律不得用 `slot_N`/位置名，R4 只给建模方案、不落名。

### 3.3 簇 1/2/19：未触碰区（B 级，先诚实留白）

- `0x90..0x94`（4B）：`m_pEffect@0x8c`(char*,4B) 之后、`m_nEffectCount@0x94` 之前；均未触碰 ⇒ 对齐填充或未使用。
- `0x98..0xB0`（24B）：ctor 仅写 `0xa4`、`0xa8` 两个 dword 为 0。
- `0x410..0x454`（68B）：ctor 直接跳到 0x454；尺寸恰为一个记录块，存在「少构造一块」与「尾部填充」两种解释，需新证据。
- 三处只能 `m_unk_<offset>` 留白。

### 3.4 布局疑点（与洞无关，但挡 R4 落地）

- ctor 首条实语句 `0x4bee7f call 0x4b6f70`（SEH 序言之后）= `PAL3VisNode::PAL3VisNode`，`PAL3VisNode.size=88`。
- 但 `ProcessEffect`（0x4be1a0）实测 `lea ebp,[esi+0x4]` / `[esi+0x20]` / `[esi+0x38]` / `[esi+0x50]` 后 `mov edx,[ebp]; call [edx+0xc]`（虚调用），即这四处是**自带 vptr 的 ScreenFadeIn 子对象**（与注解 `m_fadeIn@0x4`、`m_fadeOut@0x20`、`m_fadeWhite@0x38`、`m_fadeWhite2@0x50` 一致）。
- 若真以 PAL3VisNode(88B) 为基类，这四个子对象就落在基类区间内，矛盾 ⇒ 要么 `0x4b6f70` 不是基类构造（复用 ctor 设 vptr 后又被 `[edi]=0x56f580` 覆盖），要么该类无 PAL3VisNode 基类。**单独取证**（vtable 0x56f580 槽位、`[0x56a3b0]` 目标、`0x56f37c` 归属），本卡不下结论、不改 `bases`。
- 风险：若套用 #8 的 bases 修复路线给本类补 bases，可能把现有 16 个成员整体推后、制造新 offset 漂移 ⇒ 必须独立取证。

### 3.5 落地前置检查（给后续实现卡）

1. `data/annotations/structs/ParticleEffect.json` 存在且 `ida_structs.json` 有其 size。
2. 头包含方向：`ScreenEffectMgr` 头需能见到 `ParticleEffect` 定义（避免 incomplete type）。
3. `check_annotations` 的 union/overlap：新成员 0x454 与现有成员无交集，预期通过。
4. codegen 后 `audit_type_layout --only ScreenEffectMgr`：sizeof 保持 363,968，`offsetof(m_particleEffect)==0x454`。

## 4. R4 削减路线

### 4.1 先补（A 级，可直接落 annotation）

| 动作 | 预计收益 | 风险 |
|---|---|---|
| 补 `ParticleEffect m_particleEffect; // +0x454` | 洞 363,816B → 956B（−99.74%） | 低：无 overlap、sizeof 不变；需确认头包含 |

### 4.2 需命名证据后再补（结构已明，名字未定）

| 区间 | 建模建议 | 缺什么 |
|---|---|---|
| 0xB0..0x248 | `struct m_recA[6]`（每项 4×gbVec3D + 20B 保留） | `ProcessEffect`/`RenderFade*` 的语义读写证据 |
| 0x248..0x3E0 | `struct m_recB[6]`（同上） | 同上 |
| 0x3E0..0x410 | `gbVec3D m_vecC[4]` | 同上（4 个是否同一数组） |

### 4.3 诚实留白（B 级，暂不命名）

`0x90..0x94`(4B)、`0x98..0xB0`(24B)、`0x410..0x454`(68B) → `m_unk_0x90` / `m_unk_0x98` / `m_unk_0x410`。

### 4.4 需新二进制探针（C 级）

1. `0x410..0x454` 的 68B：全量 grep `_disasm_cache.txt` 的 `+0x410`/`+0x41` 访问点。
2. 每块尾部 20B：查 `0xB0+0x30` 起的字段读写。
3. 布局疑点 §3.4：`0x56f580` vtable 槽位、`[0x56a3b0]` 目标、`0x56f37c` 归属。

### 4.5 建议拆卡

- **卡 A（低风险，先做）**：补 `ParticleEffect m_particleEffect` + `m_unk_*` 三处留白；验收：洞 363,820 → 956B，sizeof 不变，`audit_type_layout` 通过。
- **卡 B（命名）**：两段 6×68B + 4×gbVec3D 的语义取证与命名；验收：每条命名带 decomp/汇编证据链。
- **卡 C（布局疑点）**：本类 bases/PAL3VisNode 关系定谳；验收：给出 ctor 首调与 +0x4 子对象共存的解释或修正方案。

## 5. 复现命令

```bash
# C1 洞清单与总数
python - <<'PY'
import json
d=json.load(open('data/status/struct_holes_20261125.json'))
e=[x for x in d['classes'] if x['cls']=='ScreenEffectMgr'][0]
print(e)                      # holes [[0x90,0x94,4],[0x98,0x58dc0,363816]] size 363968
print(hex(e['size']), e['hole_bytes'], 0x58dc0-0x98)
PY

# C2 20 簇尺寸合计 = hole_bytes（实测输出 363820 0x58d2c True）
python - <<'PY'
import json
e=[x for x in json.load(open('data/status/struct_holes_20261125.json'))['classes']
   if x['cls']=='ScreenEffectMgr'][0]
clusters=[0x4,0x18]+[0x44]*6+[0x44]*6+[0xc]*4+[0x44]+[0x5896c]
print(sum(clusters), hex(sum(clusters)), sum(clusters)==e['hole_bytes'])
PY

# C3 内联 ParticleEffect 闭合
python - <<'PY'
print(hex(0x454+362860), 0x454+362860==363968)   # 0x58dc0 True
PY

# C4 ctor 证据
sed -n '/^  4bee60:/,/^  4bef20:/p' data/status/_disasm_cache.txt | tail -40

# C5 ParticleEffect ctor 归属（IDB methods 表 + 两处调用点；该函数无 decomp JSON）
python - <<'PY'
import json
s=json.load(open('asm/pal3/ida_structs.json'))
m=s['ParticleEffect']['methods']['0x004bc760']
print(m['name'], m['flags'], m['evidence_level'])
print(m['source'][:60])
print(s['ParticleEffect']['size'], s['ParticleEffect']['bases'], s['ScreenEffectMgr']['size'])
PY
grep -n -B4 "call   0x4bc760" data/status/_disasm_cache.txt | head -12
```

## 6. 边界与未覆盖

- 未改任何生产文件/基线；本次只新增本文件（`docs/specs/` 版为 #10 首版，内容一致，后续修订以本文件为准）。
- 未做：前缀数组语义命名（缺证据）、`0x410` 区新探针（本卡只读现有 census/decomp/汇编缓存）、§3.4 布局疑点定谳。
- 未跑 apply/export/codegen/probe/match。

## 7. 文档关系与定版说明（#13）

**本文件是唯一现行版（canonical）。** 后续修订只写本文件；其余三份只读，保留作历史首版或专项取证。

| 文档 | 定位 | 验收卡 | 处置 |
|---|---|---|---|
| [`data/status/screeneffect_diag_20261126.md`](screeneffect_diag_20261126.md)（本文件） | **canonical**：#4 正式交付件 | #4 `tsk_01M8BWGRZZZQCT9Z1BPSZG` | 后续修订唯一落点 |
| [`docs/specs/screeneffect_diag_20261126.md`](../../docs/specs/screeneffect_diag_20261126.md) | #10 首版迁移件，内容与本文件一致 | #10 `tsk_01M8C019RQ8RPG1JR8MVPD` | 顶部加 superseded 指针；正文保留 |
| [`docs/specs/2026-11-26-r4-screen-effect-mgr-hole-diagnosis.md`](../../docs/specs/2026-11-26-r4-screen-effect-mgr-hole-diagnosis.md) | 玄策同题立案稿，补充 census 稳定性与 940B 环/四边形/动画结构 | `tsk_01M8BVF4T62R0V707HJ7BY` | 顶部加 superseded 指针；独有事实对账见 §7.1/§7.2 |
| [`docs/specs/2026-11-26-screeneffect-prefix-evidence.md`](../../docs/specs/2026-11-26-screeneffect-prefix-evidence.md) | #11 的 956B 前缀取证包（段级证据、0x454 边界与 §3.4 定谳） | #11 `tsk_01M8C198JA2KAB61Z1D5A3` | **不改**；前缀取证细节以它为准，本文件只留摘要链接 |

定版卡：#13 `tsk_01M8C276K2KNQM49F1WR92`。

**前缀取证以 #11 为准**：`0x98..0x454` 的逐段指令证据、`0x454` 边界、§3.4 两类合并定谳，均见 #11 文档。本文件 §2/§3.3 的段级划分较粗，凡与 #11 冲突处（例如 `0x410..0x454` 在 `LoadResources` 有写点、`0x90` 的唯一零写来自单例 ctor `0x4BDFB0` 而非本类 ctor `0x4BEE60`）以 #11 为准；引用时以 #11 的最终验收版为准。

### 7.1 census 稳定性与已并入的补充事实

census v3 当前产物 `data/status/struct_holes_20261125.json` 的 sha256 为 `512505fab67962a506d729491810437f534b9a1ccb3f0ab89ad0835e885e4026`（全库 1,122 洞 / 1,239,032B）；其中 `ScreenEffectMgr` 条目与 §1 逐字段一致，本类条目未变，其他类的并发变化不影响本文结论。以下事实从玄策稿并入，均按仓库内产物/指令复核，且不改 §1 的洞数字：

| 事实 | 仓库内证据 | 并入位置与限定 |
|---|---|---|
| 363,968B 对象的堆分配：`sub_4B70C0` 在 `0x4b7126` 分配并调 `??0ScreenEffectMgr`；362,860B 的 `ParticleEffect` 由 `CEffgbParticle::Create` 在 `0x4c8aef` 分配 | `data/status/probe_heap_alloc_census_20261126.json` 两条 alloc 记录 | §3.1/§4.1 的旁证；不改变洞数/字节 |
| 工厂分配点：`0x4B7121 push 0x58dc0` → `0x4B7126 call 0x55353b`（operator new）→ `0x4B7144 call 0x4bee60`（new 后立即 ctor） | `data/status/_disasm_cache.txt:230829-230838` | §3.1 旁证 |
| `0xA4/0xA8` 是已用字段，不是纯空白：`0xA4` ctor 置 0（`0x4BEE8C`）、`LoadResources` 成功后置 1（`0x4BF11B`）；`0xA8` ctor 置 0（`0x4BEF07`）、`LoadResources` 存入对象（`0x4BF0ED`），另有 7 个读点（`0x4BF2A2/2B0/2FF/320/37E/45E/4CE`） | `data/status/_disasm_cache.txt:241478,241513,241648,241660,241812-241961` | §3.3/§4.2 由 B 级升为 A 级；两字段共 8B，不改变 956B 总数 |
| 两段 6×68B 是环网格四边形池：`LoadResources` 调 `0x4B63C0` 时参数含 `41.0/28.0/50.0/6`（ptr=`+0xB0`）与 `34.0/18.0/68.0/6`（ptr=`+0x248`），另含 `3.0`（`push 0x40400000`，两次调用同一常量）；stride `0x44`=68 | `data/status/_disasm_cache.txt:241586-241608`；ctor `0x4BEE96/0x4BEEB7` | §3.2 的类型解释补为 `gbGeomQuad[6]`（B 级，命名仍不落）；环参数入摘要 |
| 940B 账目：`0xA4/0xA8`(8) + 两段 408+408 + 单 quad 68（`0x3E0..0x424`）+ 动画块 48（`0x424..0x454`）= 940；与 §1 的 956B 差 16B，正是 `0x98..0xA4`(12)+`0xAC`(4) 两段无证据区 | 段级指令证据见 #11 §5/§6；账目见玄策稿 §3 | 仅作 940B 口径摘要，逐段指令不在本文件复述，避免双副本 |

### 7.2 未合并清单（不编造、不静默丢弃）

| 玄策稿内容 | 不并入原因 |
|---|---|
| 20:39 历史 census sha256 `8aa80d4d…` 与 19:06 同值 | 该历史版本未留存，本次未复跑；本文件只并入当前可复核的 sha `512505fa…` 与单类条目稳定性，不复述历史全库数 |
| T1/T2/T3 施工切分与 940B 批量表 | 与本文件 §4.5 的卡 A/B/C 重叠；保留本文件拆卡，避免两份施工表分叉 |
| `MXTransport` 同为 363,968B 且 `0x454` 已标 `ParticleEffect` | 本次未核该类的 bases/成员，不并入；如成立可另开旁证卡 |
| `ScreenEffect` 单例 `binary_size=24` 与 `0x4BDFB0` 构造体写 `0x90/0x94` 的矛盾 | 属 #11 §7.4 的连带发现，交另卡定谳；本文件不裁决 |
| 玄策稿引用的生成源行号（`pal3/src/Effect/ScreenEffectMgr.cpp:647` 等） | 生成物可能被 codegen 覆盖，不作为 canonical 的独立证据；本文件只引二进制地址与 data/status 产物 |

### 7.3 维护规则

1. 新事实先写本文件 §0–§6；`0x98..0x454` 的前缀细节只改 #11，并回来更新 §7 的链接摘要。
2. 两份历史稿不再更新；引用旧结论前先对照 §7.2，避免把未合并项当现行结论。
3. 本定版只改三份文档（本文件 + 两份历史稿顶部指针），未改 #11、代码、`data/annotations` 或任何基线，未跑 apply/export/codegen。
