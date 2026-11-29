# 结构体空洞口径拆分：arena（不写表区）与真洞分账

> 结论（rev4，2026-11-29）：按「洞区间无任何写入证据」的严格口径，`870,516B` 里
> **arena = 0 处 / 0B / 0 类**，**真洞 = 892 处 / 870,516B / 195 类**。
> `CCBStage` 的 671,888B **不是 arena**，而是「按 2632B 步长被使用的对象数组」——成员缺失，不是保留区。
> 本文件是 2026-11-29 #102 的交付说明；工具 `tools/census_struct_holes.py` 与
> 注册表 `data/status/struct_holes_arena_registry_20261129.json` 同批落盘。

## §0 口径与证据边界

- 数据源（全部仓内、可复读）：`data/annotations/structs/*.json`（成员表）+
  `asm/pal3/decomp/*.json`（Hex-Rays 函数体，3587 个）+ `data/status/struct_holes_20261125.json`（11-25 census）。
- 本卡**只拆口径**：不改 `data/annotations/`、不跑 apply/export/codegen/probe/match。
- 所有数字来自 `--split-only`（对冻结的 11-25 census 逐洞分类），命令与输出见 §6。

## §1 三种状态的定义

| 状态 | 定义 | 判据（工具内逐条落 evidence） |
|---|---|---|
| **arena** | 对象尾部被整体零初始化、且**洞区间内没有任何写入证据**的保留区 | A1 该洞是尾洞（`end==class.size`）；A2 该类 decomp 语料存在 `memset(this,0,IMM)` 且 `class_size < IMM <= class_size*1.05`，且覆盖这个尾洞；A3 洞区间内没有任何写入证据 |
| **真洞（true）** | 不在成员表内、也不是保留区的区间（成员缺位/声明不足/被步长数组使用） | 不满足 A2/A3，附 `reason` |
| **证据不足** | 有零填/hold 但不能证明是保留区 | 按**真洞**保守计，`reason` 写明；不冒充 arena |

A3 的「写入证据」在 rev4 扩充为四类形态（全部来自 decomp 原文，不只字面 `this+0xNN`）：

1. `this + 0xNN` 裸偏移写；
2. `(char *)this + K * expr` / `(char *)this + expr`：变量/指针步长（K 为字面量时按索引 0..255 估覆盖区间，供落位；否则按类级证据保守计）；
3. `memset(p + C, …)` / `memset(this + C, …)`：指针派生写；
4. `*((T *)p + k) = …`：间址写。

只要洞区间与上述任一形态的覆盖区间相交，就判真洞并记 `evidence`（文件 + 区间 + 原文片段）；
无法确定落位的按 `class_has_stride_write(保守)` 计——**证据不足不冒充 arena**。

`true` 的 `reason` 分布（注册表逐条标，处数/字节）：
`variable_stride_write` 237/759,387B、`no_object_zero_fill` 166/39,964B、
`class_has_stride_write(保守)` 175/29,363B、`no_decomp_entry` 314/41,802B。

## §2 汇总（`--split-only` 实跑输出原文）

```
[arena split] arena=0处/0B/0类 | true=892处/870516B | 合计=870516B (true+arena==total)
```

- 全库 195 个有洞类 / 892 洞；有尾洞的类 78 个。
- 尾洞 ≥4KB 的只有 5 类：`CCBStage 671,872`、`CG_UI 17,268`、`DealData 17,260`、
  `MainEquipUI 4,940`、`UITitle_QCYM 5,092`；逐条按 A1–A3 分类后**没有一个满足 arena**。

## §3 CCBStage 671,888B：撤回 arena 结论，改判真洞

rev3 曾据 `1ed5219a9` 的 commit body（`sub_4FB9A0 零填、不写表`）与 ctor 的
`memset(this,0,0xA48B0u)` 判为 arena。rev4 复核发现该判断只看了 **ctor 的立即数写**，漏掉了
**以变量步长写整段数组**的函数。直接证据（全部 `asm/pal3/decomp/` 原文）：

- `CCBStage_GetRoleIndexint_void_const_char_004fc700.json`：
  `v8 = (char *)this + 2632 * v5;` 随后 `*((_DWORD *)v8 + 43) = 2; v8[2796] = 1; v8[2797] = a4;`
  —— `v5=0` 时即写 0xAC、0xAEC，落在 `[0xa8,0xa4128)` 内；`v5=255` 时到 673,957B，
  **超出声明尺寸 672,040** ⇒ 该区是按 2632B 步长使用的对象数组（256 个槽），不是空保留区。
- `CCBStage_GetStageRoleByIdxint_004fc940.json`：`*((_DWORD *)v2 + 43) = 3; *((_DWORD *)v2 + 50) = 3;`
  （`v2 = this + 2632*idx`）。
- `CCBStage_GetStageRoleint_004fc8f0.json`：`v2[2796] = 0; memset(v2 + 184, 0, 0xA00u);`。
- `CCBStage_LoadTaskToEditorint_int_int_00508930.json`：`(char *)this + 60 * nVal`；
  `CCBStage_ProcTurnToRoleint_0050bcd0.json` / `CheckAllDonevoid_0050d440.json`：96 步长写。

⇒ 两处洞 `[0x48,0x58)=16B`、`[0xa8,0xa4128)=671,872B`（合计 671,888B）**都判真洞**，
`reason=variable_stride_write`，evidence 带上述文件与覆盖区间。
`1ed5219a9` 的「不写表」结论只在 ctor 语境成立；从全类函数看，该区是被读写的数据区。

## §4 全库扫描（78 个尾洞类逐条）

- arena 仍为 **0 类**；78 个尾洞类全部 satisfy「有写入证据/无对象级零填/无 decomp」之一 ⇒ 真洞。
- 典型反例（都不是 arena）：
  - `CCBRoleState`（size 20,568，18 洞，4,486B）：`memset(this,0,0x50A4)` 与 size 仅差 76B，
    但**没有任何尾洞**（最后一个洞止于 `0x4e60`），零填未覆盖到类尾 ⇒ `zero_fill_not_covering_tail` 一类。
  - `Config`（36B，2 洞 32B）：`memset(this,0,0x104u)` 零填 260B ≈ 7.2× size ⇒ 声明尺寸不足，真洞。
  - `CameraCtrl`（4,088B，20 洞 3,664B）：成员相对零填 47,680B ≈ 11.7× size ⇒ 声明不足，真洞。
  - `CCBAI`（3,664B，4 洞 144B）：只有成员级零填（`m_EnemyDemand/m_FriendDemand` 各 0xA0），
    无对象级零填 ⇒ 证据不足，计真洞。

## §5 与 11-27 的 205,775B 如何衔接（不是退化）

- `git show d80ef40fe:data/status/struct_holes_20261125.json`：196 类 / 910 洞 / **205,775B**，
  当时 CCBStage 的 hole_bytes 只有 **36B**（保留区被成员表覆盖着，等于「模型把 arena 当成员算了」）。
- 11-29 `1ed5219a9` 按二进制证据把那段 671,872B 移出成员表 ⇒ 11-25 census 重算后 CCBStage 洞变成
  671,888B，总洞 870,516B。**这不是新缺陷，是把一直存在的成员缺位如实暴露出来。**
- 现在全部 870,516B 都计真洞；与 205,775B 的差额主要来自 CCBStage 的 671,872B 暴露
  （另有 196→194 类的落位变化：`UITitle_YXXX` 已无 ≥4B 洞、`UIScenePanel` 洞 285B→413B 等）。
  **结论：模型更诚实，不是退化。**

## §6 工具改动与复现

- `tools/census_struct_holes.py` 新增/修改：
  - `classify_holes()`：逐洞三态 + evidence（写入形态、覆盖区间、原文片段；memset 原文/imm/class_size/decomp 文件）；
  - `split_and_registry()`：生成注册表并打印 `[arena split]` 行；
  - `--split-only`：只对既有 census 做拆分，**不重算、不改写** `struct_holes_20261125.json`；
  - `-h/--help`：真 help（打印用法后直接退出，**不触发全量重算/覆盖**——rev3 的 help 会误覆盖 census，已修）。
- 复现（拆 11-25 冻结口径，得 0 + 870,516 = 870,516）：
  ```
  python3 tools/census_struct_holes.py --split-only
  ```
- 全量重算（会按当前注解树重算并覆盖 census）：`python3 tools/census_struct_holes.py`。
  **注意现场漂移**：当前注解树重算得 **194 类 / 887 洞 / 868,996B**（`UITitle_YXXX` 已无 ≥4B 洞、
  `UIScenePanel` 洞 285B→413B），故本卡交付统一用 `--split-only` 冻结 11-25 口径，不把漂移混进口径对比。

## §7 checklist 对照

1. **两套汇总相加对得上**：`arena 0 + true 870,516 = 870,516`（工具打印 `true+arena==total`）。
2. **arena 判据可复核、逐条证据**：§1 三条 + A3 四类写入形态；注册表每个洞带 `reason/evidence`
   （arena 需 `memset/imm/class_size/decomp_files`）；不写死类名（扫描全库 195 类，arena=0）。
3. **除 CCBStage 外全库扫三态**：78 个尾洞类逐条分类；reason 计数见 §1；
   `证据不足`（`class_has_stride_write(保守)`、`no_decomp_entry` 等）不算 arena。
4. **两份产物**：本文件 + `data/status/struct_holes_arena_registry_20261129.json`（195 类逐洞 kind/reason/evidence）。
5. **只读边界 + 一次写清**：只改 `tools/census_struct_holes.py`；`struct_holes_20261125.json` 用
   `--split-only` 保持 11-25 冻结内容不变；注册表由同一命令一次写出。未改注解、未跑管线。

## §8 修订记录（rev4，2026-11-29）

| 项 | rev3（被退回） | rev4（本版） |
|---|---|---|
| CCBStage 671,888B | arena | **真洞**（2632B 步长对象数组，成员缺失） |
| arena 合计 | 2 处 / 671,888B / 1 类 | **0 处 / 0B / 0 类** |
| true 合计 | 890 处 / 198,628B | **892 处 / 870,516B** |
| A3 判据 | 只认字面 `this+0xNN` | 增 4 类变量/指针/间址写；覆盖区间相交即真洞 |
| `--help` | 会触发全量重算并覆盖 census | 真 help，仅打印用法 |

退回依据：`team` 的 requestChanges 原文（对影）指出 `(char *)this + 2632 * v5` 等写落在尾区，
且 `GetRoleIndex` 在 `v5=255` 时超出声明 size。本版已按其证据重判；若 lead/Human 认为
「arena 可被游戏按数组写」属于另一种口径，需先改卡面 checklist② 的定义再判，本版按严格口径执行。

## §9 边界

- 未改 `data/annotations/`、`original/`；未跑 apply/export/codegen/probe/match。
- `struct_holes_20261125.json` 未覆盖（`--split-only` 只读它）；全量重算的漂移数字仅作现场记录（§6）。
- arena 判据依赖 decomp 语料里的 `memset(this,...)` 与写入形态；Hex-Rays 若把 `this` 改写为局部变量名，
  该类会落到 `no_object_zero_fill`/`no_decomp_entry`（保守计真洞），不会误判为 arena。
