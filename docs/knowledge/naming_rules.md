# 命名规则（六类场景 · 证据等级 · 迁移顺序）

> 2026-12-04 · 承宇 · 状态：规则草案（#388），check 侧尚未落地（草案见 §5）
> 适用范围：`data/annotations/structs/*.json` 的 `name` / `known_members[].name` / `methods[].name`，以及由此发射的 C++ 标识符。

## 0 一句话原则

**名字必须能被二进制证据或明确的产品/编译器语义解释。** 不能解释时，允许的诚实表达是「保留语义根名 + 消歧后缀」，而不是占位、地址、尺寸或人造序号。

## 1 六类场景

### 1.1 地址后缀（`_4510`、`_C0A360` 等十六进制后缀）

- **允许**：同一类内两个不同地址的函数/成员同根名时，用于消歧（例：`Update_4510` 与 `Update_C0A360` 是两个不同的 `Update` 实现）。
- **禁止**：给新名字主动加地址后缀；禁止把地址后缀当作「还没想好」的兜底；禁止在同一对象上地址后缀与尺寸/序号后缀混用。
- **判定方法**：根名（去掉 `_[0-9A-Fa-f]{3,}$`）必须能独立解释其语义；后缀必须对应真实地址的低位（可用 `hex(va & 0xFFFFF)` 或完整 VA 核对）。
- **反例**：`Func_???`；把 `0x4510` 写成 `_9999`（对不上地址）。
- **合法示例**：`Actor::Update_4510`、`UIScene::Render_C0A360`。

### 1.2 尺寸序号 / 编译器产物序号（`~Cls_1234`、`~Cls_0`）

- **禁止**：析构器或任何成员用「地址/尺寸序号」命名，例如 `~CEffObj_1234`、`~UIFrameWnd_0`。
- **为什么**：这类后缀不提供语义，且会把「完全形析构体」与「删除式桩」混成两个看起来独立的函数，破坏 `product_of` / `role` 关系。
- **实测事故（N22）**：把 `~CEffObj_1234` 形当作独立名落地后，`ok 182→161`、`C2039 +262`；回退后恢复。
- **判定方法**：名字匹配 `~[A-Za-z_]\w*_\d+$` 即违规；析构器必须写成 `~Cls` 并带 `flags:["dtor"]` + `product_of`（见 §1.4）。
- **合法示例**：`CEffObj::~CEffObj`（完全形）、`product_of: "0x004c0620"`（删除式桩）。

### 1.3 占位名（todo / slot / unknown / 裸 sub_ 地址）

- **禁止新增**：todo 下划线包夹前缀、slot 加数字序号、unknown 下划线包夹前缀、`sub_[0-9A-F]{6,}` 直接作为注解名。
- **存量过渡**：历史占位按 `data/annotations/archive/pseudo_semantic_names_20261118.json` 登记，逐类正名，不再扩面。
- **判定方法**：正则 `(^|_)(todo|unknown)(_|$)`、`^slot_\d+$`、`^sub_[0-9A-F]{6,}$` 命中即违规。
- **替代**：没证据时用「语义根名 + 消歧后缀」（§1.1），并把证据缺口写进 `name_note`。

### 1.4 编译器产物（构造/析构对、删除式桩、完全形体）

- **规则**：同一源析构器编译为两个入口——删除式桩（`??_G`）与完全形体（`??1`）；两者都用 `~Cls` 起名，靠字段区分：
  - 删除式桩：`name="~Cls"`、`flags:["dtor","deleting"]`（或 `role:"deleting_dtor"`）；
  - 完全形体：`name="~Cls"`、`flags:["dtor"]`、`product_of:"<删除式桩地址>"`（或 `role:"complete_dtor"`）。
- **禁止**：为伴生侧发明第二个名字（`~Cls_2`、`DeleteX`、`Reset` 等），也禁止把删除式桩标成普通成员。
- **判定方法**：`name` 以 `~` 开头 ⇒ 必须同时有 `dtor` flag 和（`product_of` 或 `role` 含 dtor）；反之 `product_of` 指向的地址必须是删除式桩形态（`mov ecx,esi; call complete; test byte[esp+8],1; ...; call operator delete`）。
- **合法示例**：`UIProgressBar::~UIProgressBar`（`flags:["dtor"]`, `product_of:"0x00439030"`）。

### 1.5 证据等级与允许动作

| 等级 | 证据形态 | 允许动作 |
|---|---|---|
| **A** | 指令级直接证据：`[reg+disp]` 访问、`push imm` 分配、vptr 写点、调用点实参/A BI | 可正名、可改类型/尺寸、可拆/合结构 |
| **B** | 间接一致：跨函数同偏移同类型、跨二进制 PDB 同名、常量串/调试串、数组步长推算 | 可给候选名并标注 `B(待核)`；可改**不改布局**的类型（等价宽度），不可改尺寸 |
| **C** | 纯行为/叙述、无地址锚点、单点弱证 | 只能写 `name_note` 候选，不得落名/落类型 |

- A 级证据必须能「单独成立」：贴 VA + 指令原文 + 前后文；B 级不得冒充 A 级。
- 反驳一个名字必须给「否证」（例如目标偏移落在未建模字节/对象类型不符），只有正面证据不足不算否证。

### 1.6 迁移顺序

1. **先修读音（无字节影响）**：地址后缀消歧合并、占位名正名（A/B 级证据齐的）——不动布局。
2. **再修产物关系**：dtor 对、`product_of`、`declaration_only`、C8/N20/N22 相关；每步跑 `check` 与 `codegen` 同树对比。
3. **最后动布局**：尺寸/类型/内联点（必须 A 级 + 两态 `tree_sha`/`ok`/`sum` 证据），并与拆骨写域协调。
4. 每批 ≤10 条或 ≤2 个文件（沿用 #140 门禁），单批失败整批回滚到批前 sha。

## 2 合法示例清单（全部通过 §1 判据）

- `CCBStage::Render`、`CEffObj::~CEffObj`、`CEffGroupNode::~CEffGroupNode`
- `UI3DModelNode::m_pAdditiveBlend`（A 级：`gfxscript\AdditiveBlend.gbf` + `NewRenderEffect` 返回写 `[ebx+64h]`）
- `Actor::Update_4510`（地址后缀消歧，根名 `Update` 可解释）
- `PtrArray::m_nSize` / `m_nMaxSize` / `m_nGrowBy`（#342 落地，`.capacity` 误读已收口）

## 3 与现有门禁的关系

- `check_annotations` 现有 N12（禁 `sub_`/伪语义）、N16（退役字段）、N20（dtor 形）、N22（伴生侧）、C8（同名同签）已覆盖一部分；本文件是**统一口径**，不是替代。
- 新规则先以 WARN 进 check（草案 §5），存量清零后再升 hard error。

## 4 反例汇总（每条对应 §1 的禁令）

| 反例 | 违反 | 正确形态 |
|---|---|---|
| `~CEffObj_1234` | §1.2 尺寸序号禁令 | `~CEffObj` + `dtor` + `product_of` |
| `CEffObj::Reset`（实为完全形析构体） | §1.4 产物命名 | `~CEffObj` + `dtor` |
| `m_unk_0x4C` 新增 | §1.3 占位禁令 | 语义名或 `m_<根>_4C` 消歧 + name_note |
| `Func` 与 `Func` 两个不同地址同名无后缀 | §1.1 消歧 | `Func_4510` / `Func_C0A360` |

## 5 三条可加的 check 规则草案（伪代码，未改 check 代码）

```python
# R1：析构器名 = ~Cls，禁止任何下划线数字后缀
DtorNameSuffix = re.compile(r'^~[A-Za-z_]\w*_\d+$')
def r1_dtor_bad_suffix(method):
    return bool(DtorNameSuffix.match(method.get('name','')))

# R2：dtor 形守卫：name 以 ~ 开头 ⇒ 必须有 dtor flag 且（product_of 或 role 含 dtor）
def r2_dtor_shape(method):
    if not method.get('name','').startswith('~'): return False
    has_flag = 'dtor' in (method.get('flags') or [])
    has_link = bool(method.get('product_of')) or 'dtor' in (method.get('role') or '')
    return not (has_flag and has_link)

# R3：占位名黑名单（用于新增条目；存量走 archive 白名单）
Placeholder = re.compile(r'(^|_)(todo|unknown)(_|$)|^slot_\d+$|^sub_[0-9A-F]{6,}$')
def r3_placeholder(member_or_method):
    return bool(Placeholder.search(member_or_method.get('name','')))
```

落地建议：R1/R2 先 WARN 于 `check_annotations` 的 dtor 段（与 N20/N22 同处）；R3 仅对新条目（`source` 含 `new_` 或无历史 sha）WARN；清零后分别升 hard error。

## 6 复现与边界

- 本文件不改代码/注解；规则落地另开卡。
- 引用读数：N22 事故 `ok 182→161`、`C2039 +262`（#387 记录）；C8/N20/N22 当前由 `check_annotations` 负责。
- 迁移批大小与回滚：沿用 #140《naming_batch_protocol》门禁。
