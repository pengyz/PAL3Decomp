# 语义定名标准化流程 v1（可执行规范）

状态：v1.1（2026-11-29 返工：类型必须参与判定；对账 diff_types 与 #106 口径对齐）
范围：把 `data/annotations/structs/*.json` 的字段名从占位/旧名推进到 A/B/缺证三级。本规范**不改任何注解**，只定义流程与工具。
工具：`tools/naming/suggest.py`（只读，候选生成）；`pipeline/cli.py check|probe|match`（验证）。
前提纪律：PDB 是 **PAL3A.exe** 的参考，不是 PAL3 的证据；PDB 只提供候选，A 级判定必须给 PAL3 侧指令证据。

## 1. 五步闭环

### 第 1 步：选类 / 选字段
- 输入：目标类名，或 `data/status/` 缺口清单里的占位字段（`m_nTodo_*` / `m_unk_*`）。
- 命令（只读确认）：
  ```
  ls -l data/annotations/structs/UIStatic.json
  python3 -c "import json;d=json.load(open('data/annotations/structs/UIStatic.json'));print(d.get('binary_size'),len(d.get('known_members') or {}))"
  ```
  预期：`152 18`（示例）；文件不存在 → 回清单换类，不新建文件。
- 失败分支：类文件不存在或 `known_members` 为空 → 记入缺口清单，不进入下一步。

### 第 2 步：脚本查 PDB 出候选
- 命令：
  ```
  python3 tools/naming/suggest.py --class UIStatic
  python3 tools/naming/suggest.py --class UIStatic --json
  ```
- 输出列（固定顺序）：`offset / current / pdb_candidate / mangled / clues（同偏移·序号）/ anno_type / pdb_type / type_eq / width（注解/PDB）/ level / evid / reason`。
  - `type_eq` 三值：`是` / `否` / `?`（不可比）。类型不同 ⇒ **一律缺证**，不许靠 4B 宽度相同冒充 B。
  - `mangled`：数据成员在 PDB 里没有 mangled 名，固定 `-`；方法级 mangled 核对走 `pdb_v2_export.json` 的 functions 表，不在本表。
  - `evid`：A 级「指令 VA + 指令原文」的预留列；候选阶段固定 `-`，写注解时回填。
- 输出样例（真实运行，节选）：
  ```
  class: UIStatic | in_pdb=True | annotation_binary_size=152 | pdb_size=160
  offset   current        pdb_candidate  mangled clues   anno_type    pdb_type type_eq width level    evid reason
  0x44     pDebugTex      m_bordersize   -       同偏移  gbTexture *  int      否     4/4   缺证     -    同偏移但类型不同（注解 gbTexture * / PDB int），不得定 B
  0x48     m_align        m_align        -       同偏移  int          int      是     4/4   B(待核)  -    同偏移、类型一致、宽度一致；B 级需写 name_note
  reconciliation: 不一致 删字段,类型变
  ```
- 失败分支：
  - `in_pdb=False`（如 `ScriptSystemData`）→ 候选名 `-`，等级一律缺证，对账 `PDB不覆盖`。
  - PDB 只有前向声明或只有静态成员（如 `CUtil`：实例成员 0、静态成员 8）→ 按 `in_pdb=False` 处理；静态名要吸收须单独同名核对，不按偏移套。
  - `type_eq=否` 或 `width=-/-` → 不能升 B，先转第 3 步取证。

### 第 3 步：二进制取证（PAL3 侧）
- 先打印取证项清单（A 级缺任一即降级）：
  ```
  python3 tools/naming/suggest.py --verify --class UIStatic
  ```
  预期：四行「访问形态 / 宽度闭合 / 访问者方法 / 反证排除」。
- 必做动作（IDA 优先，断连降级 objdump，恢复后交叉复核；对象是 `original/PAL3.exe`）：
  1. 该偏移的读/写形态（`mov [ecx+off],…` / `lea ecx,[esi+off]`），记函数 VA；
  2. 宽度闭合（4B 指针 / 数组步进 / 嵌套 sizeof）；
  3. 数组/嵌入对象给容量与步长（如 `2632*v5`），否则不得按单成员处理；
  4. 反证：同偏移无第二种类型写入。
- 命令（降级示例）：
  ```
  objdump -d -M intel original/PAL3.exe | grep -n "ecx+0x44\|esi+0x44" | head
  ```
  预期：至少一行 `mov DWORD PTR [ecx+0x44],…`，记录所在函数 VA。
- 失败分支：找不到访问点或与候选语义矛盾 → 停缺证，登记「缺什么证据」；禁止用 PDB 名字直接覆盖。

### 第 4 步：A/B/缺证三级定名
- A：改名并 `evidence_level:"A"`，`source` 含「指令 VA + 指令原文 + 访问者方法」；
- B：改名并写 `name_note`（模板见 §2），`evidence_level:"B"`；
- 缺证：名字保持 `m_nTodo_*` / `m_unk_*` 原样，只登记缺什么证据。

### 第 5 步：验证与结案
```
python3 pipeline/cli.py check      # 预期末行 PASS，无新增 error
python3 pipeline/cli.py probe s2   # 预期 S2 ok 不减少
python3 pipeline/cli.py match      # 预期 L1 不减少；退化按「衰退纪律」先分析再决策
```
失败分支：`check` 报错 → 修 JSON；S2 ok 下降 → 回退该字段并记录；L1 下降 → 定位病灶，禁止整批回退。

## 2. 三级判定表（写死可判）

| 级别 | 判定条件（全部满足） | 必须携带 | 允许动作 |
|---|---|---|---|
| A | ①PAL3 指令命中该偏移/对象 ②类型与宽度闭合 ③访问者方法讲得通 ④无同偏移异型写 | `指令 VA + 指令原文`（填 `evid` 列/`source`） | 改名 |
| B | ①PDB 同偏移 ②**类型一致（指针性+规范化类型名）** ③宽度一致/可比 ④无 PAL3 反证 | `name_note` | 改名标 B |
| 缺证 | 类型不同、宽度不可比、或任一侧无候选 | 缺什么证据（查哪个函数/哪种指令形态） | **保持原名不动** |

类型比较口径：先归一（去 `const/struct/class`、小写、`DWORD/uint`→`unsigned int` 等别名），再比「是否指针 + 基础类型名」；归一后不同即 `type_eq=否`。类型不可比（复杂模板/容器）记 `?`，不得因此升 B。

`name_note` 模板（B 级）：
```
B 级证据链：偏移 0x48 同偏移命中 PDB 成员 m_align；类型 注解=int / PDB=int；宽度 4/4；
形态与语义推断：<写形态与用途>；仍需补：<VA+指令原文>
```

## 3. 与 PDB 终局对账（供 #106 汇总）
每类结案落**一行**，口径与 #106 卡面一致：
```json
{"class":"UIStatic","status":"不一致","diff_types":["删字段","类型变"],"annotation_size":152,"pdb_size":160,
 "note":"PDB 20 成员 vs 注解 18（多 2 个）；0x44/0x54/0x58 同偏移类型不同"}
```
- `status` 三态：`一致` / `不一致` / `PDB不覆盖`。
- `diff_types`（与 #106 一致）：
  - `增字段` = **注解有、PDB 无**；
  - `删字段` = **PDB 有、注解无**；
  - `挪位` = 成员数相同但偏移集合不同；
  - `类型变` = 同偏移类型不同（宽度相同也算）；
  - `PDB不覆盖` = PDB 无该类有效定义。
- PDB 是 PAL3A 参考：`不一致` 不等于注解错，须按第 3 步取证后再定。

## 4. 四个实跑样本（2026-11-29 本机输出）

### 4.1 UIStatic（PDB 有；18 行：13 B(待核) / 5 缺证）
```
class: UIStatic | in_pdb=True | annotation_binary_size=152 | pdb_size=160
0x44 pDebugTex  m_bordersize - 同偏移 gbTexture * int 否 4/4 缺证 - 类型不同
0x48 m_align    m_align      - 同偏移 int int 是 4/4 B(待核) - 类型/宽度一致
reconciliation: 不一致 删字段,类型变
```
缺证行：0x44（`gbTexture *` vs `int`）、0x54/0x58（`void *` vs `int`）、0x5c（`Parent_Data *` vs `enum gbFontType`）、0x60（`char[16]` vs `std::basic_string<…>`）——宽度同 4B 也不得升 B。

### 4.2 CCBStage（PDB 有；17 行：7 B(待核) / 10 缺证）
```
class: CCBStage | in_pdb=True | annotation_binary_size=672040 | pdb_size=0
0x58 m_pShadow           m_pShadow           - 同偏移+序号 CCBStageShadow * CCBStageShadow * 是 4/4 B(待核) -
0x80 m_fDamageNumPosY    m_fDamageNumPosY    - 同偏移+序号 float[5] float[44] 否 20/44 缺证 - 类型不同
0x94 m_nTodo_094         -                   - 序号 int Actor * ? 4/- 缺证 - 仅序号对齐
reconciliation: 不一致 删字段,增字段,类型变
```
`pdb_size=0`：PDB 该类 size 未解出（见 §5），对账以成员集合为准。

### 4.3 ScriptSystemData（NOT_IN_PDB；109 行全缺证）
```
class: ScriptSystemData | in_pdb=False | annotation_binary_size=4128 | pdb_size=None
0x0 m_mapPlayer - - - SceneMapPlayer[4] - ? -/- 缺证 - PDB 不含该类，候选名不可得
reconciliation: PDB不覆盖 -
```

### 4.4 CUtil（附加：PDB 只有静态成员）
```
class: CUtil | in_pdb=False | annotation_binary_size=1772 | pdb_size=None
0x0 m_bCanWarp - - - unsigned char - ? 1/- 缺证 - PDB 不含该类，候选名不可得
reconciliation: PDB不覆盖 -
```
PDB 的 `CUtil` 有 8 个静态成员、0 个实例成员 → 工具按 NOT_IN_PDB 处理，静态名不按偏移套。

## 5. 工具已知限制（不掩盖）
- 宽度是启发式：能算指针/基本类型/`T[n]`；复杂类型（`std::string`、嵌套模板）算不出 → `-/-`，按缺证。
- 类型归一表是有限别名集（`DWORD/uint/ULONG` 等）；未收录的 typedef 会落到 `?`（不可比），不会误判「一致」。
- PDB 类 size 可能为 0（前向声明外的定义也未解出 size）→ 对账用成员集合。
- 数据成员没有 mangled 名，`mangled` 列固定 `-`；A 级证据填 `evid` 列。
- 本工具只生成候选，**不写注解**；PDB 是 PAL3A 参考，不是 PAL3 证据。

## 6. 复现与边界
```
python3 tools/naming/suggest.py --help
python3 tools/naming/suggest.py --class UIStatic
python3 tools/naming/suggest.py --class CCBStage --json
python3 tools/naming/suggest.py --class ScriptSystemData
python3 tools/naming/suggest.py --verify --class UIStatic
git status --porcelain
```
边界：本卡只新增 `tools/naming/` 与本文件；`data/annotations/`、`pal3/src`、`data/pdb/pdb_v2_export.json` 零改动；未跑 apply/export/codegen。
