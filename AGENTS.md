# PAL3 Decompilation Project

**匹配反编译**：目标为 MSVC 6.0 SP0 编译的 PAL3.exe 生成字节匹配的 C/C++ 源码。

## Pipeline Philosophy

### 编译是不可逆的，我们做的是"再创作"

C++ 编译成二进制是一个**不可逆的信息丢失过程**。类型信息、类层次、继承关系、模板实例化——全部坍缩为指令和数据。我们不是在"恢复"源码，而是在**再创作**一个能输出完全相同二进制的 C++ 程序。

这个认知决定了所有设计决策的优先级：**字节匹配 > 代码优雅 > 工具链便利 > 个人偏好**。

### 两阶段管线

```
annotations → apply → IDB → Hex-Rays → decomp JSON → codegen → C++  →  Phase2: 手工fix
↑________________________ Phase 1 ________________________↑    ↕ 字节比对
```

**Phase 1 — 自动化管线**：annotation 为 IDA 提供类型信息，激发 Hex-Rays 输出最好的伪代码。codegen 将 Hex-Rays 的输出转换为可编译的 C++（修补 Hex-Rays 不支持的语法如引用、模板）。目标是在零人工干预下生成质量尽可能高的源码。

**Phase 2 — 手工修正**：当逼近 Hex-Rays 能力上限后，通过字节比对工具定位不匹配处，手工修改源码做字节级别的 fix。

### Phase 1 各层职责

| 层 | 职责 | 红线 |
|----|------|------|
| **annotation** | 为 IDA 提供类型信息（结构体、函数签名、全局变量），让 Hex-Rays 输出尽可能高质量的伪代码 | 不能直接修改 codegen 产物 |
| **apply_annotations** | 将 annotation 写入 IDB，不改变语义 | 不能编造信息 |
| **Hex-Rays** | 基于 IDB 类型信息生成伪代码 | 能力有限（不支持引用、模板） |
| **codegen** | 将 Hex-Rays 输出转换为可编译 C++，修补 Hex-Rays 的语法缺口 | 只能做等价变换，不能编造信息 |
| **check_annotations** | 验证 annotation 内部一致性，防止矛盾信息写入 IDB | 不检查 codegen 产物风格 |

### annotation 质量的投入产出

充分标注函数归属（struct methods）和全局变量能使 Hex-Rays 输出 **`this->member` / `g_GlobalName.field`** 而非 **`*(type*)(this+offset)` / `*(DWORD*)0xADDR`**。Phase 2 的人工编辑量与此直接相关——标注质量越高，Phase 2 工作量越小。投入产出的最优策略是：**在 Phase 1 做所有能做的标注，即使某些信息在 Phase 1 不会立即产生收益**。

### 影响字节匹配的核心困难

1. **CRT 边界**：哪些函数是 CRT 的（编译器链接而来）、哪些是游戏自带的？区分错误导致重复定义或遗漏。
2. **vtable 布局**：虚函数声明顺序、COMDAT 折叠、调整 thunk 必须精确匹配 MSVC 生成规则。
3. **模板特化**：Hex-Rays 不支持模板，`template_bases.json` 做桥接映射。
4. **优化反编译产物**：Hex-Rays 对优化后代码的反编译可能"看起来对但字节不对"。
5. **（2026-09-20 更正：本条已过时，已删除该主张）** 曾经的状态是"无实时字节验证"；
   现在**已有自动对比机制**：`pipeline/cli.py match`（`cmd_match`）+ `pipeline/compare_pal3.py`
   + `data/status/s4_baseline.json`，且 `match` 是**强制检查点**（见下方检查点表）。
   ⚠️ 但需注意：`match EXIT=1` 可能是**编译崩塌的下游现象**（S2 绿单元=0 时无可比对对象），
   且 L1 棘轮会**回写基线**（`pipeline/cli.py` 的 ratchet 分支）⇒ **不能事后查基线文件判断退化**，
   必须在同一管线运行中当场读输出 ✓。

### 设计原则

- **字节匹配是第一优先级**：一切决策以此为准。
- **全局变量不依赖 export _globals**：二进制中存在的全局就应该可标注，不取决于 IDA 是否将其列为 `_globals`。codegen 的就地 extern 机制是合理的 fallback。
- **check_annotations 不强制执行风格规范**：它的角色是发现标注矛盾，不是强制执行组织规范（如"全局必须在 globals.h 中"）。
- **codegen 的注解读取必须经单一读点**：`pipeline/gen/annotation_view.py`。
  历史上这条写作"codegen 不读 annotation（绝对禁止）"，但实测 codegen 侧有 10+ 处注解直读
  （`emit_headers.py` / `ast_transform.py` / `data.py` / `collect.py` / `stage4_substitution.py`），
  属**已声明的例外**（取舍见 `pipeline/ida/export_full.py` 头部 `[t4-DECLARED-EXCEPTION]`）。
  2026-09-20 已把**其中大部分**收敛到该单一读点，并逐处验证产物字节不变。
  2026-12-19 架构阶段5 第二批：`pipeline/gen/**` 剩余 34 处注解路径字面量
  （`emit_headers.py` 16 / `stage4_substitution.py` 4 / `emit_cpp.py` 3 / `collect.py` 2 /
  `ast_transform.py` 2 等）已**全部**改走 `annotation_view`；
  `tests/test_annotation_read_guard.py` 的 `ALLOWED_DIRECT_READ_LITERALS` 配额清零，
  AST 扫描 + 存活测试强制门禁。逐字节对比 `pal3/src` 全树（除 `_manifest.json`
  的 `generated_at` 时间戳外）与改动前完全相同。
  ⇒ **当前措辞为"全部收敛"**（`pipeline/gen/**` 的注解路径字面量直读 = 0）✓。
  规则本身不变且**可检查**：新增注解直读必须走 `annotation_view`（门禁会失败）。
  同型「双副本分叉」风险（逻辑表/映射多处并存、修一漏一）见
  [`docs/knowledge/gotcha_dual_copy_table_divergence.md`](docs/knowledge/gotcha_dual_copy_table_divergence.md)（stage3/stage5 `_GB_REF_PARAM_FUNCS` 分叉实证：stage3 键 30 / stage5 键 34 / 交集 29 / 分叉 6）。
- **编译错误不是问题本身**：C2440/C2664 等是标注错误的**表象**。盯着错误码修是治标不治本。真正的任务是理解原始代码的意图——内存布局、复用模式、生命周期——然后让 annotation 正确表达它。错误自然消失。
- **禁止"试错式修改"**：不理解内存布局之前，不修改 annotation。先用 IDA 查全所有访问点，画出完整的使用图景，确认场景和约束，再动 annotation。

## Project Overview

- **Compiler**: MSVC 6.0 SP0 (`tools/compilers/msvc6.0/`), `/O2 /Ob2 /Oi /Ot /Oy`
- **Toolchain**: `cmake/toolchain-vc6.cmake` — Ninja + wine_cl.sh
- **Graphics**: DirectX 9, D3DX Summer 2003
- **Audio**: Miles Sound System, **Video**: Bink
- **Script**: SCE bytecode VM (~140 opcodes)

## 项目强约束

以下规则**必须严格遵守**，任何违反都将导致代码质量下降或字节不匹配：

### 管线规则
- **编译错误不是 annotation 回退理由**：更精确的类型标注可能暴露 codegen 适配问题，导致更多编译错误——这是正常的，不构成回退标注的理由。
- **export 不读 annotation**：`export_full.py` 只能从 IDB 读取数据，不能直接读 `data/annotations/` JSON 文件。

### annotation 规则
- **每一处 annotation 修改必须有二进制直接证据**。证据等级见 pal3-pipeline skill 的置信度规则表。A 级证据（指令中的 reg+disp32、绝对地址）是偏移修改的最低门槛。
- **禁止猜测性修改**。没有二进制证据不能修改偏移、类型、函数签名。PDB 数据只能作参考（来自 PAL3A，偏移可能与 PAL3 不同），不能单独作为证据。
- **禁止批量修改未验证字段**。每个偏移/类型变更必须逐一验证，不能批量推断。
- **禁止伪语义命名（2026-11-15 收紧）**：`m_nState_4968`、`m_fParam_0A0` 这类用地址后缀伪装的名字没有语义价值；`_todo_` 占位同样**禁止**（旧"不确定时保留 _todo_"条款作废）——不确定语义时走证据卷宗流程人工正名，见下方"命名铁律"。
- **禁止仅凭 Hex-Rays 反编译文本推断偏移**——除非 IDB 已 apply_annotations 且结构体正确。
- **sig/signature 字段已退役（2026-11-17）**：标注层 methods 条目**禁止存在** `signature`/`sig` 字段（不是置 null，是字段不存在）。签名唯一合法形式=`sig_model` 结构化标注（return/cc/params[].type/varargs）。签名判定一律读 sig_model，禁止读已退役字段。
- **禁止仅凭 signature this 修正函数归属**——必须有 decomp member access evidence（函数内 this->member 引用的成员在目标类中存在且不在原类中存在）。

### inline union/struct 语法（2026-06-20 新增）

对于内存复用/重叠的字段，annotation JSON 的 `type` 字段可使用 dict 形式定义 inline union/struct：

```json
// 内联 union — 同一偏移的多视图
"offset": {
  "name": "field_name",
  "type": {
    "union": [
      { "type": "BaseType",      "name": "variant1" },
      { "type": { "struct": [    // 嵌套内联 struct
        { "offset": 0, "name": "member1", "type": "int" },
        { "offset": 4, "name": "member2", "type": "float" }
      ]}, "name": "variant2" }
    ]
  },
  "source": "overlay:..."
}
```

生成效果：
```cpp
union { // +0xN
    BaseType variant1;
    struct { int member1; float member2; } variant2;
} field_name;
```

关键约束：
- `struct` 内成员的 `offset` 是**相对于外层 struct 起始**的偏移
- type 可嵌套：`union` 成员可包含 `struct`，`struct` 成员可包含 `union`
- 同一 struct JSON 内允许多个不同偏移的 inline union/struct
- 此语法**只适用于本类 `known_members` 范围内的偏移**（不能跨越继承边界在基类区域内插入成员）
- 跨继承边界的内存复用应在定义该偏移的基类中标注 union
- **`union` 本身即为 overlap 声明**：`check_annotations` 遇到 `type={"union":[...]}` 时会自动跳过该成员与后续成员的 overlap 检测，无需额外在 `source` 中写 `overlap`

**⚠️ overlap 标注语义澄清（2026-10-16 反向审计定谳——「位面复用」≠「偏移冲突」）**：
`source` 带 `overlap` / `type={"union":...}` 标记的实际语义是**位面复用声明**（同一存储的多解释视图），
**不是**「同偏移多成员冲突」的偏移维度标记。历史表述「成员之间偏移重叠⇒冲突⇒其一记 overlap」是偏移维度措辞，
与实际用法（位面维度）脱节——按字面理解会误判「标注面过大」（2026-10-16 反向审计实测：302 员抽样 9/9 全为位面复用，误标≈0）。
**三判据（满足其一即真 overlap）**：
1. **值位面**：同一存储被不同标量型解释（`1.0f 位型写 int`（`m_nEffParam0 = 1065353216`）· `21.0f 位型写 int[2]` · 同 struct 内 `m_nEffParam14 = *(float *)&m_nEffParamBase[2]` 重解释拷贝）；
2. **取址**：`&member` 作 buffer 基走查（`&g_RoleSlotBuf.m_partyActor.m_pParticleData + v22 + 8` ×64 数组步进基 · `(const char *)&m_nEffParam0` 取址转 char*）；
3. **重解释**：`*(float *)&member` / `(Actor *)&member` 等 cast-deref 位面（`*(float *)&this->m_InnerActor = acos(...)` float 写 + `&this->m_InnerActor` 传 Actor* 子对象位面）。
**何时警惕误标**：孤立成员（无同偏移/无 range 成对）**不构成误标证据**——位面复用的多视图可能是**跨 struct**（g_EffMgrData/g_17A7BData/g_17A8Data/g_C10Data/g_CombatTaskData/g_RoleSystemData 同名成员=同一 buffer 六视图）或**异类型**（int/float/指针）。判定必须看**访问形**（& 取址 / cast-deref / 位型赋值），不可只看偏移表。

### 二进制取证工具优先级（idapro MCP 优先，2026-10-15 新增）

**任何二进制裁决/取证场景，优先使用 `idapro` MCP（IDA PRO），效率远高于 objdump 自建索引。**

**为什么优先 idapro**：
| 能力 | idapro MCP | objdump 自建 |
|---|---|---|
| **xref 交叉引用** | ✅ 原生（直接 call/jmp + 虚槽反查）| ⚠️ 需全量反汇编自建索引（471K 行 → 32K 边）|
| **结构体视图** | ✅ 原生（成员偏移/类型/嵌套）| ❌ 无（需人工推断）|
| **反编译伪码** | ✅ Hex-Rays | ❌ 无 |
| **类型传播** | ✅ 原生 | ❌ 无 |
| **符号/命名** | ✅ 原生（含 IDA 重命名）| ⚠️ 仅 symbol table |

**使用方式**（2026-10-15 已恢复常驻）：
```bash
# 服务启动（常驻，端口 13337）
source ~/.local/ida-mcp-venv/bin/activate
export IDADIR=/home/peng/ida-pro-9.1
nohup python -m ida_pro_mcp.idalib_supervisor --host 127.0.0.1 --port 13337 --unsafe &

# 工具调用（DSH 内 mcp__idapro__*）
idb_open(input_path="original/PAL3.exe.i64")   # 返回 session_id
idb_xrefs(database="<session_id>", address="0x401000")
```

**⚠️ 注意事项**：
1. **worker 默认 idle TTL 600s** —— 闲置后第一次调用报 `Worker not reachable`，重新 `idb_open` 即恢复；需常驻传大 `idle_ttl_sec`
2. **辅助查询通道**（反编译/xref/交叉引用只读探索），**不是标注提交的权威来源** —— annotation 数据流和证据分级规则不变
3. **IDA MCP 断连时降级**用 objdump 自建索引（同源同效），但**恢复后须用 IDA 交叉复核关键矛盾**

**强制检查点（二进制裁决前）**：
| 时机 | 动作 |
|---|---|
| **二进制裁决/取证** | ✅ **优先 `mcp__idapro__*`**（xref / 结构体 / 反编译 / 类型传播）|
| **IDA MCP 断连** | 降级 objdump 自建索引 + 标注「待 IDA 复核」|
| **IDA MCP 恢复后** | 对断连期间的结论**交叉复核**（尤其 ctor/dtor 判定、归属、继承链）|

### workaround 规则
- **禁止破坏性 workaround**：不为了编译通过而丢失类型信息或结构体定义。`void*`、`int`、`char[]` 等泛化类型只在确实不知道真实类型时使用。
- **后处理只做等价变换**：codegen pipeline 只做不改变语义的代码转换，不编造信息。
- **IDA 层能解决的问题在 IDA 层解决**：类型标注、结构体导入、函数签名等应该在 IDA 中通过 annotation 完成，不在 codegen 层打补丁。

## AI 工作流纪律

以下工具必须在指定节点自动运行，不可跳过：

### 强制检查点

**先跑一次状态预检**（秒级、只读，不刷新任何基线）：`python pipeline/cli.py status`
—— 它打印一次迭代的**唯一权威顺序**、三份基线的对照、以及**已知恒红门禁**。
⚠️ 已知恒红门禁/陈旧基线以 `python3 pipeline/cli.py status` 的**实时输出**为准（不要凭历史文档断言固定失败；例如 loop 推进后 `compile_baseline.json` 会落后于 `baselines/latest.json`，按 status 提示人工确认后刷新）。

| 时机 | 工具 | 命令 | 失败处理 |
|------|------|------|----------|
| **动手改任何东西之前** | **病灶层检查（必做）** | 见下节 | 答不出"病灶在哪一层 / 消费者实际读哪个文件·哪份声明"就**不许动手** |
⚠️ **验证前强制全链检查（2026-10-19 衰退教训）**：
**任何验证/实效读数前，必须先跑 `apply→export`**（禁止跳过）。
```
正确流程：apply → export → codegen → probe
错误流程：              codegen → probe  ← 缺 apply→export！
```
**原因**：`ida_structs.json` 是 export 产物，不跑 export 则数据陈旧 ⇒ codegen 用旧数据 ⇒ 读数无效。
**教训**：2026-10-19 fixer 陈旧验证致 S2 0/214 误判为改善 ✗✗✗。
**强制规则**：验证前必须检查 `asm/pal3/ida_structs.json` 时间戳（须晚于最近 annotation 改动）。

| **一轮完整迭代** | 一键循环 + 基线断言 | `python pipeline/cli.py loop --expect-s2 247/247 --expect-errors 0 --expect-l1 625` | 断言不满足 ⇒ exit 1；恒红门禁被**显式标 TOLERATED**，不静默吞掉。⚠️ **基线数字须随实况刷新**（2026-10-10 对抗复核实证：原 `76/205 · 2140 · 38` 已陈旧 3 周、恒红 ⇒ 门禁失去判别力；2026-10-12 T6 `101/209 · 1720 · 86`；2026-10-13 T16 `112/209 · 1434 · 104`；2026-10-13 T25 `118/209 · 1383 · 115`；2026-10-13 T29 `121/209 · 1372 · 120`；2026-10-13 T33 `125/209 · 1361 · 129`；2026-10-13 T36 `125/209 · 1353 · 129`；2026-10-13 T39 `127/209 · 1339 · 132`；2026-10-13 T42 `127/209 · 1337 · 132`；2026-10-13 T46 `127/209 · 1337 · 133`；2026-10-13 T49 `127/209 · 1337 · 134`；2026-10-13 T55 `127/209 · 1337 · 134`（迭代 11 保持）；2026-10-13 T58 `127/209 · 1336 · 135`；2026-10-13 T61 `127/209 · 1336 · 135`（迭代 13 保持）；2026-10-13 T64 `127/209 · 1336 · 135`（迭代 14 保持）；2026-10-13 T67 `127/209 · 1336 · 135`（迭代 15 保持）；2026-10-14 T143 `131/209 · 1329 · 162`；2026-10-14 T144 `134/209 · 1317 · 175`；2026-10-14 T145 `135/209 · 1302 · 182`；2026-10-15 T146 `135/209 · 1302 · 184`（partial 快赢 2 个 + 重定位核对 ok 0→967）；2026-12-15 B1/B2 后 `231/231 · 0 · 557`（Phase B 四值工作单：unresolved 283→279，PopMatrixStacks/PushMatrixStacks/FileSysInit/Initialize_8190 符号消失；L1 555→557 +2）；2026-12-17 loop24 后 `231/231 · 0 · 569`（gbLoadLightFile 返型/LogMessage varargs/UI3DCtrl::SetRotate/ResetGameState + 27 globals；link 225→221、declared_undefined 209）；2026-12-17 loop25 后 `231/231 · 0 · 570`（4D4EA0 CEffSParticle ctor / 4B70B0 gbChain1DNode complete dtor / 519BB0 ResetChildControls / 43FEC0 SetWindowRect / 5D8C3C g_szEnemyNameFormat；link 221→216、declared_undefined 209→204；L1 569→570）；2026-12-17 loop26 后 `231/231 · 0 · 570`（#639 默认 ctor 声明判据递归化：`emit_headers._needs_default_ctor_decl` 不再把「基类无 ctor 注解」当「基类无默认 ctor」，44 个生成类误补的无定义 `Cls();` 声明移除；`??0MUIDialog@@QAE@XZ`/`??0UIStaticEX@@QAE@XZ`/`??0UIStaticFlip@@QAE@XZ`/`??0ARC_PlayerAtt@@QAE@XZ` 4 符号消失，link 216→212、declared_undefined 204→200；L1 持平 570；ev_0139）；2026-12-17 loop27 后 `232/232 · 0 · 571`（??0RoleSystem 路径：SceneMap 归属回迁——0x420270/0x420290 从 RoleSystem.json 迁到 SceneMap.json（complete_dtor product_of 0x00420270），解除 0x00420290 plan exclude 使 SceneMap::__dtor 定义发射；`??0RoleSystem@@QAE@XZ` 消失，link 212→211、declared_undefined 200→199、S2 232/232（+1 单元 SceneMap.cpp）、L1 570→571（0x420430/0x420910 deleting dtor 成 L1）；ev_0140）；2026-12-17 loop28 后 `232/232 · 0 · 574`（6 个 excluded ctor（UILoadingFrm/UISceneFrm/UITitle_ArcSave/EquipUI/JusticeBookUI/UICoverFrm）删 plan exclude 解禁定义 + RenderTargetNode 补 complete dtor 0x004bd870 并删 0x0054211a VisUpdate 导入 thunk 条目 + CCBSystem 删 0x408bd0/0x515dd0 dtor 条目（0x408bd0=free NullCallback 共享空体）；移除 9 个未解析符号（6 ??0 + ??1RenderTargetNode + ??1CCBSystem + ?VisUpdate），新增 1 个 ?sub_515DD0 待下批；link 212→203、declared_undefined 199→191；L1 571→574；ev_0141）；2026-12-17 loop29/30 后 `232/232 · 0 · 575`（??0RoleSystem 批次后续：CCBRoleState::OnMessage 0x00457070 删 plan exclude 解禁定义（loop29 先暴露 C2065 stru_56B364：dword_56B294 52 项表终点/CCBRoleState vtable 起始，按 stru_56AF80 先例从 literal_pool 迁回 globals.json char[4]，ev_0143）；0x004f7910/0x004f8480 归 CCBRoleState 方法（UpdateCombatResult/UpdateRoleStateUI）；0x00515dd0 命名 DeleteEmptyObject（functions.json）；移除 ??1CCBSystem/OnMessage/sub_4F7910/sub_4F8480/sub_515DD0 5 符号，新增 dword_DD553C 待下批；link 203→200、declared_undefined 191→188；L1 574→575；ev_0142）；2026-12-17 loop31 后 `232/232 · 0 · 575`（WeatherEffectNode 17 个 import-thunk 虚方法删 methods 条目（先例 loop28 RenderTargetNode）+ 0x004EFD70 归 CCBRoleState::IsRolePairCompatible + 0x00DD553C 补 globals g_szMovieCaptions char[0x3400]；移除 19 符号无新增，link 200→181、declared_undefined 188→169；L1 持平 575；ev_0144）；2026-12-17 loop32 后 `232/232 · 0 · 575`（UIScenePanel 0x0043B3E0→ResetSlotState（体设 m_nCategoryIdx=32/m_SlotData=0/m_nTodo_15C/160=0/m_Static_360 样式，字段 0x158-0x168 全在 UIScenePanel；调用点 0x4461b0 lea 0x60(esi),ecx）+ CCBRoleState 0x004EC830→InitCombat（Destroy/ClearRoleMemory/按 m_pFightInfo 重建/ShuffleSlots/LoadPartyData/RollInitiative/InitSelfAtt/UpdateRolePositions/Create/CheckDeath→sub_4FA760/SetupCombatLayout，调用点 CCBSystem::ProcWeaponSkill）；移除 sub_43B3E0/sub_4EC830 两符号、新露出 sub_4FA760（refs 1），link 181→180、declared_undefined 169→168；L1 持平 575；ev_0145）；2026-12-17 loop33 后 `232/232 · 0 · 575`（并行 worktree 隔离工具落地：OBJ_DIR 按 REPO 哈希 + PROBE_WORKERS + normalize_err_path 按 REPO 前缀 + stage5/export 路径脱硬编码 + evidence_ledger flock 锁 + `pipeline/worktree_setup.py` bootstrapper；主库 loop33 持平无回退 S2 232/232·错误 0·L1 575·link 180/declared 168；ev_0146）；2026-12-17 loop34 后 `232/232 · 0 · 575`（`run_cl` 输出由 pipe 改匿名临时文件（wineserver 继承 pipe ⇒ 并发时每单元 ~2.2s、可卡 180s 超时）；Gate 0 双 worktree 并发 loop 双绿：两树均 S2 232/232·错误 0·L1 575·link 180/declared 168；主库 loop34 apply 66.0s·export 147.7s·codegen 419.7s·probe 156.8s·match 89.6s；ev_0146）；2026-12-18 loop35 后 `232/232 · 0 · 575`（并行 worktree 三分支合并后主库权威 loop：batch-b CEff* 11 条 + batch-a Combat 7 条 + batch-c UI/Role/Scene 7 条 declared_undefined 转正，另加 2 条字符串全局；link 180→155、declared_undefined 168→143（−25）；S2 232/232 · 错误 0 · L1 575 持平；apply 67.6s·export 145.2s·codegen 495.8s·probe 419.2s·match 89.3s；ev_0147–ev_0174、ev_0176）；2026-12-18 loop36 后 `236/236 · 0 · 582`（并行三批注解合并回主库：batch-ui 22 条 + batch-cbt 24+6 条 + batch-eff 25 条 + 2 归属修正 + nullsub 签名；S2 232→236 单元、L1 575→582、declared_undefined 143→90（−53）；link 104 = crt 2 + declared_undefined 90 + signature_mismatch 2 + engine 10；新回归 2：?todo_004C5B50@free_functions.cpp:6398 / ?todo_004BA230@free_functions.cpp:6182；ev_0190–ev_0259）；2026-12-18 loop37 后 `236/236 · 0 · 582`（清除合并并集带回的 _todo_ 旧条目：functions.json 删除 `_todo_004BA230`/`_todo_004C5B50`；signature_mismatch 2→0、link 104→102（crt 2 + declared_undefined 90 + engine 10）；matched 3621/4090；断言全满足）；2026-12-18 loop38 后 `236/236 · 0 · 582`（架构清理阶段2a：cmd_loop 复用 probe 已跑 classifier 的 buckets + 严格 freshness guard，删死代码与不可达重复 body；读数不变 link 102（declared_undefined 90），对抗复核两轮通过，ev_0260）；2026-12-18 loop39 后 `236/236 · 0 · 582`（架构阶段5 第一批合并 d3b1b2275：stage5_fixup 路径解析去 cwd/PROJECT_ROOT + globals/functions 改走 annotation_view 单读点 + 618 惰性加载 + 注解直读 AST 门禁；S2/L1/link 持平 236/236·0·582·link 102/declared 90；ev_0261；reviewer-arch3 对抗复核通过）; 2026-12-18 loop40 后 `236/236 · 0 · 583`（IAT/导入批合并 e34d287cd：Bink 10 stdcall+dllimport 声明 + lib/binkw32.def/.lib（游戏 binkw32.dll 81 导出生成）+ DirectInput8Create WINAPI dllimport + Reg*/D3DX 链接 advapi32/d3dx9 + gbLightObj::LIGHT_TYPE 嵌套枚举恢复 mangle + gbGfxManager GetViewMatrix/GetWorldMatrix 恢复 const gbMatrix4& ABI（stage5 memcpy 源补 &）+ gbColorQuad per-member GBAPI；engine_sdk_boundary 10→0、link 102→81（crt 2 + declared_undefined 79 + engine 0）、L1 582→583（gbBinkVideo::CheckFieldReady 成 L1）、S2 236/236·0 持平；ev_0262–ev_0269；reviewer-linkimp 对抗复核带建议通过）; 2026-12-18 loop41 后 `237/237 · 0 · 586`（batch-link-ab 合并 195b7c570：A 5 条（0x4792d0 InitGlobal_DE44A4 / 0x452550 InitGlobal_DC25BC C-init 表初始化器 + g_szGaugeCaption 256B / g_bChain1DNodeInitialized / g_szCustomShapeMagic "csf"）+ B 16 helper（BillBoardFace Init/Load、Scene::LoadSceneResources+LoadingProgressCallback、SwordUI::InitControls、CEffectSystem DestroyEffectByID/ByIndex、gbChain1DNode ctor、sg_particle/sg_emitter/sg_emission_control helpers、RandChance、D3DXVec4Transform PSGP 槽#2）+ 级联 8 sg_emission_control helper + Emit 2 参 + word_A00552 skip→short + sg_emission_control 0x4b9330 lvars v3 非 const（D3DXVec3Normalize pV 回退 const）；entity_decisions 删 25 条 exclude；link 81→60（declared_undefined 79→58、engine 0 保持、crt 2）、S2 236→237（+BillBoardFace.cpp 单元）、L1 583→586；ev_0270–ev_0279；; 2026-12-19 loop42 后 `242/242 · 0 · 588`（三棵并行 worktree 链接批次合并（eff 2216d1c00→e862d6bbf：5 个 CTaskTpl AddSubTask + String::Clear + lint；UI 32fb29354/d6e84259d/cc5956990→6f28c9f0b：S2 237/237·link 39→恢复 0x53F4F0 exclude 40、UIEmote 次表/V1 递归/ScriptObj/SceneObj/Effect helper 等 23 条；core bddbe614e+cbb154bfa→8f5c7d87a：18 条 Core/Thunk/Scene/Role 符号 + 撤回 0x434470 假解 + 0x41cbc0 正名 ResetRoleVptr）；三批各自 reviewer 复核通过；合并后主库权威 loop：S2 242/242（+5 CTaskTpl 单元）· 错误 0 · L1 588 · link 16 = crt 2 + declared_undefined 14（−44）· matched 3654/4163；apply 67.5s·export 158.0s·codegen 537.2s·probe 454.2s·match 99.2s；ev_0318/0319 resolved）; 2026-12-19 loop43 后 `242/242 · 0 · 588`（架构阶段5第二批合并 477f8e0e8：34 处 codegen 注解路径字面量直读全部收敛到 annotation_view（13 文件），tests/test_annotation_read_guard.py 配额 34→{}，A/B 生成物仅 _manifest.json 时间戳差异；分支 loop S2 242/242·0·L1 588·link 16；合并后主库权威 loop43 持平：S2 242/242·错误 0·L1 588·link 16/declared 14；ev_0326；reviewer-arch3 带建议通过）; 2026-12-19 loop44 后 `243/243 · 0 · 609`（字节缺口首批合并 f60e5a685：11/13 clean 候选修复——PtrArray→OpcodeEntryState 归属修复 4 条 field_missing、CEffectSystem pack:1 + signed __int16 归一化等 4 条 field_offset、GetFontColor FILE* + ShowEffect 第4参 2 条 param_count（UpdateFrame 0x4af760 保留 open ev_0328）、CreatePreview float 字面量算术提升 1 条 field_width、SetRenderParam tagPartical union 1 条 branch_signedness；S2 242→243（+OpcodeEntryState.cpp）、总错误 0、L1 588→609（+21）、link 16 持平；ev_0328–ev_0335；reviewer-byteal 带建议通过；补充 generator 单测与证据文字修正）; 2026-12-19 loop45 后 `244/244 · 0 · 609`（link3-remaining 合并 df2381724：4 条目标 declared_undefined 消除（CEffectSystem::InitDefaultUVSet 0x4c5cd0、tagRoleSlot::Update 0x426eb0、0x580a5c int[11]、0xdc25b8 float）+ tagRoleSlot 单元 3 全局（0x59050c 28B 表/0x590528 int[3]/0x590534 int）+ CreateRenderEffects/CreateUVSetGridEntry/gbSound3DNode sampleHandle + stage5 fix_reg_member_access_from_types（94 处 cast 补全）；B1 修复：_read_init_array 支持 unsigned char 1B 数组，0x59050c 生成完整 28B 表；S2 243→244（+tagRoleSlot.cpp）、总错误 0、L1 609 持平、link 16→12（declared 14→10，crt 2）；ev_0322–0325/0327/0336–0339；reviewer-link2core 两轮复核（B1 解除，带建议通过）；剩余 declared 10（含 cls_43dfc0 债 2 + 暂缓 8）; 2026-12-19 loop46 后 `244/244 · 0 · 609`（arch-ratchet PR2 合并 8aec19335：ratchet 判据纯函数 pipeline/ratchet.py + 6 表驱动测试 + compare_pal3 --no-write-baseline + flags_matrix 输出/不写基线；link 12 持平；reviewer-arch3 通过）; 2026-12-19 loop47 后 `244/244 · 0 · 609`（link4 合并 c36f9f3de：emit_headers 不声明 adjustor thunk 虚槽，消除 4 条 declared_undefined（CEffSParticle/CEffShock/CEffgbParticle 等）；link 12→8（crt 2 + declared_undefined 6）；S2/L1 持平 244/244·609；ev_0340/0341–0345/0366；reviewer-link2core 带建议通过）; 2026-12-19 fresh-IDB/字面量全局批后 `246/246 · 0 · L1 615`（主库/fresh loop8 双绿：113 条缺失 globals 注解 + literal_pool 名两阶段恢复/重名门禁 + 122 条非 item-head 条目清理 + emit_headers extern 定义 + gbLight/ResetLightPositionAndDirection 声明 + 113 globals；link buckets 9 = crt2 + declared_undefined6 + engine1，真缺口6；tests 14 passed；ev_0389–0394）；2026-12-19 byte2-sync/file-globals 后 `246/246 · 0 · 623`（merge byte2 73fa7048f + Logger file 路径 globals f21630d49/991c28cbd/849ee907f/db6efbfeb；S2 243→246，L1 615→623，link buckets 9（真缺口6）；ev_0395–ev_0398；loop log /tmp/main_loop_after_pathglobals4.log）；2026-12-20 link-fixes/byte-match 合并后 `247/247 · 0 · 625`（merge link-fixes 5ecbeb0f8/7a06cbfab 修 InitUIListBox/DestroyUIListBox/gbLight ResetLightPositionAndDirection，declared 6→4、engine 1→0、S2 246→247；byte-match 44de9f734 修 CreateEffBink/CreateEffCallBack 返型指针，L1 623→625、matched 3682/4168；link buckets 6 = crt2 + declared4 + engine0；ev_0377/ev_0399–ev_0401；loop log /tmp/main_loop_after_bytemerge.log）|
| **codegen all 后** | 编译回归检测 | `python tools/compile_regression.py` | 发现退化立即报警，不提交 |
| **apply 后** | annotation diff | `python tools/annotation_diff.py` | 显示变更摘要，确认无意外修改 |
| **probe_compile 后** | 错误分类 | `python tools/error_classifier.py --summary` | 输出根因分布，指导下一步修复方向 |
| **probe_compile 后** | 字节匹配裁判 | `python pipeline/cli.py match` | L1（字节全同函数数）不得回退；partial 的字节 diff 是注解布局/归属错误的直接证据。⚠️「字节全同」的**精确定义**见下方「度量盲区：字节全同 ≠ 全字节相同」；match 输出的 `[metric]` 行须当场读 |
| **修改 struct annotation 后** | 布局验证（**编译器裁判**）| `python tools/audit_type_layout.py --only <Cls>` | 发现布局问题立即修复 |
| **任何"无证据/无冲突"结论** | 语义/类型证据（**三形态**）| `python tools/audit_member_semantics.py --class <Cls>` | 否定结论必须来自**权威批量原始扫描** ✓ |
| **函数归属改动** | 归属证据（**可证**）| `python tools/audit_attribution_evidence.py` | 只看 contradiction 告警，人工裁定 |
| **任何修复提交前** | **证物报告** | `python tools/verify_fix.py --class <Cls>` | 成员偏移+**sizeof**+传递依赖+端到端+基线；有问题 ⇒ 不提交 |
| **任何二进制裁决/审计结论确立时** | **证据台账登记** | `python tools/evidence_ledger.py add|resolve|query` | 结论无 ev id ⇒ 不得被后续 annotation 修改引用；台账只存指针不复制内容 |
| **annotation 批量改动** | **四道门** | ①布局等价 ②`loop --expect-errors`不增 ③`l1`不降 ④证据自校验 | 缺一不可 ⇒ 见 `annotation-audit` skill |
| **probe all 后（自动）** | **链接层盲区探针** | `python pipeline/link_probe.py --check`（已接 `cli.py probe all` 链尾） | 治「S2 只编译不链接」盲区（LNK2005 重复符号 / LNK2001·2019 未解析外部）。棘轮：LNK2005 增长 或 单元未增而 unresolved 增长 ⇒ exit 1 且**不刷新** `data/status/link_census.json`；重锚须 `--rebaseline "<理由>"`。单元增长期 unresolved 增长 = advisory（视野扩大，非退化）|

> **Phase 2 overlay 体系已退役**（2026-11-23·用户裁定）：34/34 overlay 条目全漂移、从未在现役树生效（纯态运行）——`phase2/` 目录+retain/stub/mock_link 工具链整体删除。`pal3/src` 纯态即现役态，修复走 annotation 层（annotation-completeness 律）。

## 并行 worktree 隔离（2026-12-17 新增）

`cli.py loop` 独占主库 IDB（`original/PAL3.exe.i64`）并写共享临时/状态目录，**主库同一时刻只能跑一个 loop**。
要并行走 annotation 批次，只能在 **主库目录树外的 git worktree** 里跑，并用 bootstrap 脚本准备环境：

```bash
python3 pipeline/worktree_setup.py /tmp/pal3_wt_<name>    # 建 worktree + 本地 pipeline.toml + 隔离校验 + export/codegen/s1+s2
cd /tmp/pal3_wt_<name> && python3 pipeline/cli.py loop --expect-s2 <base> --expect-errors <base> --expect-l1 <base>
```

bootstrap（`pipeline/worktree_setup.py`，不要手工挑步骤）：
1. 拒绝目标在主库目录树内（`pipeline/config.py:_find_project_root` 向上找 `pipeline.toml`，会拾到主库绝对路径配置，codegen 写回主库）；
2. `git worktree add`（默认 `--detach`，可 `--branch`）；
3. 写 worktree 本地 `pipeline.toml`：`[binary]`/`[paths]` 全相对（`original/PAL3.exe`、`original/PAL3.exe.raw.i64`、`original/PAL3.exe.i64`、`data/annotations`、`data/pdb`、`asm/pal3/decomp`、`pal3/src`），`[ida].path` 沿用主库；
4. 先从主库复制 `original/PAL3.exe.raw.i64`（pristine raw），再**默认克隆主库 work IDB** `original/PAL3.exe.i64` 作为起点（fresh-IDB(raw+annotations) ≠ 主库累积 work IDB：Gate 0 实测 fresh 读 S2 81/232 / ~1012 errors、decomp 字段名 off_5B0DA4 vs aWa001；`--from-raw` 才走 `cli.py init`，仅作可复现性试验）；同时 seed `build/gbengine/gbengine.lib`（worktree 子模块未 init 时 link_probe 会 407 vs 180 未解析）；
5. 子进程断言 `pipeline.config.PROJECT_ROOT` 及全部配置路径都在 worktree 内、不在主库内；
6. 跑 `cli.py export`、`cli.py codegen all --skip-probe --no-snapshot`、再 `cli.py probe s1` + `cli.py probe s2`（生成头 source 与 `probe_census.json` 都 gitignored：缺 codegen 时 apply 前置 check 报 vtable 未解析回归 329 vs 168；缺 S1 census 时 codegen 内建 probe s2 会触发 regression_detector「21 S1 units vanished」；`--no-snapshot` 必带——snapshot.py 需要 gitignored 的 `data/status/probe_census.json`，新鲜 worktree 上不带它跑 `codegen all --skip-probe` 会以「snapshot capture failed (exit 1)」中止（2026-12-18 bootstrap 三树实测）；不要用 `probe all`——其 link probe 在并发 bootstrap 的内存紧张机上被 OOM 杀；可选 `--no-codegen` 跳过）；
7. 列出硬编码主库 IDB 路径的 `tools/probe_*_2026*.py` 等脚本——**不要在 worktree 跑它们**（并发锁主库 IDB，apply/export 会 EXIT=4 静默失败）。

工具级隔离点：
- `pipeline/probe_compile.py`：`OBJ_DIR` 默认 `/tmp/pal3_probe_<sha1(abspath(REPO))[:8]>`（`PAL3_OBJ_DIR` 可覆盖）；`PROBE_WORKERS`（默认 6；非法值回落 6，最小 1）控制 probe 线程数；`PROBE_TIMEOUT`（默认 90s，`run_cl` 单次 cl.exe 超时；内存紧张机上并发跑 loop 时上调到 180）；`PROBE_RETRIES`（默认 1：cl.exe 超时后删残留 .obj 重试一次，超时用 `killpg` 杀整会话，防 CL.EXE 子进程残留；并发内存压力下的偶发卡顿不再记为 `harness_error`）；`run_cl` 输出重定向到匿名临时文件而非 pipe（wine 启动的 wineserver/winedevice 会继承子进程 stdout/stderr，用 pipe 时 `communicate()` 要等这些 daemon 退出：并发双 worktree 共用 wineserver 时每单元 ~2.2s、可卡到 180s 超时；改临时文件后并发双 s2 census 各 85s/232 ok）；`normalize_err_path` 按 `abspath(REPO)` 前缀剥离（含 `z:` 与大小写），不再依赖目录名 `PAL3Decomp/`。
- `tools/asm_diff.py` 复用 `probe_compile.OBJ_DIR`；`compare_pal3.py`、`link_probe.py` 本就复用 `pc.OBJ_DIR`。
- `pipeline/ida/export_full.py` 诊断日志写 `<worktree>/pipeline/_logs/s1_diag.log`（不再写 `/tmp/s1_diag.log`）。
- `pipeline/gen/stages/stage5_fixup.py` 的 `PROJECT_ROOT` 默认取脚本上四级目录（不再硬编码主库路径）。
- `tools/evidence_ledger.py`：多 worktree 共享主库唯一台账时设 `PAL3_EVIDENCE_LEDGER=<main>/data/status/evidence_ledger.json`；`add`/`resolve` 用 `flock` 串行化读改写（`_locked()`），并行不再撞 ev id。

读数归属与提交纪律（并行正确性）：
- **分支 loop 读数是候选**。分支里 loop 自动写的 `data/status/*`（`s4_baseline.json`、`s4_diff_detail.json`、`s4_l1_identity_cur.json`、`link_census.json`、`link_unresolved_buckets.json`、`link_buckets_baseline.json`、`baselines/latest.json`、`match_objs/*`、`n22_pair_closure.json`、`synth_globals_freeze.json`、`pal3_registry.jsonl`、`_loop_last.json`）与 `pipeline/_logs/loop_*.log` **不要提交，也不要带回主库**。
- 合并前只提交 annotation/源码/测试/CLAUDE.md 等语义改动；合并后**在主库重跑一次权威 `loop --expect-*`**（唯一权威读数），再用当轮读数更新 AGENTS.md 的基线行与证据台账；**分支里不改 AGENTS.md 的 loop 基线行**。
- 分支证据条目只写主库台账（`PAL3_EVIDENCE_LEDGER` 指向主库文件），避免两个 worktree 从同一 base 各自发同号 `ev_XXXX`。
- 并发上限与 Gate 0 实测（2026-12-17，HEAD 2e69d4e95）：2 个 worktree × `PROBE_WORKERS=1` + `PROBE_TIMEOUT=180` 并发 loop 双绿——gate0 `apply 68.6s · export 153.7s · codegen 502.6s · probe 420.3s · match 147.3s`、gate0c `apply 68.8s · export 152.0s · codegen 504.4s · probe 419.9s · match 147.1s`；两树均 S2 232/232 · 错误 0 · L1 575 · link 180（declared_undefined 168），断言全满足；并发期间主库 `original/PAL3.exe.i64` 与 `pal3/src/globals.h` mtime 未变、git status 仅 thirdparty dirty。早期超时（90/180s harness_error）根因=`run_cl` 用 pipe 捕获输出、wine 启动的 wineserver/winedevice 继承子进程 stdout/stderr，两树共用 wineserver 时 `communicate()` 等 daemon 退出（每单元 ~2.2s、可卡到超时）→ 已改匿名临时文件 + `proc.wait()`（2e69d4e95；并发双 s2 census 各 85s/232 ok）。fresh-IDB（raw+annotations）与主库累积 work IDB 不等价（Gate 0 实测 fresh S2 81/232、~1012 errors、decomp 字段名 off_5B0DA4 vs aWa001）⇒ bootstrap 默认克隆主库 work IDB，`--from-raw` 仅作可复现性测试。


### ⚠️ 衰退纪律：衰退 ≠ 必然回撤（2026-10-16 新增）

**过程中可能会存在波动，衰退不意味着必然回撤，可能是阵痛/其他问题暴露，先分析定位。**

**规则**：检测到指标衰退（S2/L1/总错误变差）时，**禁止立即回退**——必须先：
1. **分析衰退原因**（病灶层三问：哪一层？消费者读哪个？报错缺什么？）
2. **定位病灶**（具体机制，如「签名层占位垃圾」）
3. **评估修复成本**（修复 vs 回退的成本/收益）
4. **决策**：修复（推荐）or 回退（最后手段）

**为什么必须**：本仓实测——**MXTransport 大迁移**（2026-10-16）：S2 141→135 立即回退，
但事后分析发现 C2555 +11 的机理是「签名层占位垃圾 `void __thiscall(int nVal)`」，
**修复成本中等**（36 条签名按 PDB 形/ret-N 逐条正名）⇒ **应先试修复再回退**。
同类教训：T56 当场读抓误伤（sig-3 L1 202→190）已正确分析根因后修正，而非直接回退。

**决策路径**：
```
衰退检测（S2/L1/总错误变差）
  ↓
❌ 不是立即回退
  ↓
✅ 分析原因（病灶层三问）
  ↓
定位病灶（具体机制）
  ↓
评估修复成本（修复 vs 回退）
  ↓
决策：修复（推荐）or 回退（最后手段）
```

**例外**（可直接回退）：
- **T56 误伤实锤**（当场读抓获机械判据误伤，如 sig-3 int** 形 L1 −12）
- **回退成本极低**（纯 source 注记，零渲染影响）
- **修复成本极高**（需重写核心机制）

### 病灶层检查（动手前的第一件事）

**规则**：在修改任何"跨层"代码（annotation / apply / export / codegen / stage1–5 / 宏头）之前，
必须先**只读地**回答三个问题，并把答案写进 commit message：

1. **病灶在哪一层？**（例：是 Hex-Rays 的原始输出就错，还是 codegen 某 stage 改坏的？）
2. **消费者实际读的是哪个文件/哪份声明？**（`#include` 链、`/I` 顺序、同名声明谁先被找到）
3. **报错还缺什么信息？**（例：`does not take N parameters` 只给个数、**不给类型** ⇒ 不能据此推断重载）

**为什么必须**：本仓实测——**11 次**在没有这个验证时直接动手，**全部零效果或净回归** ✗；
而每次只读验证（`grep` 声明 / 临时 `#error` 探 `#include` 链 / `sys.settrace` 行级追踪 +
代理该模块的 `re`）都能**一步定位** ✓。详见
`docs/knowledge/gotcha_verify_the_layer_before_patching.md` 与 `docs/knowledge/debug_two_layer_localization.md`。

**配套**：定位完成后把**实测数字**写进被改代码旁的注释（例：`stage3_cleanup.py` 那个 `re.sub` 上方
记录了 `C2227 −41 / C2039 +22 / S2 ok 75→74 / L1 35→34`），下一个会话不必重新测量。

### ⚠️ 度量盲区：C1003 截断单元（评估改动前必看）

MSVC 在单个编译单元错误数超过 ~100 时以 **C1003** 停住（**2026-12-18 复核：当前 C1003 截断单元 0 个**
（S2 236/236 全通过）；历史上有过 2 个 `Combat/CCBStage.cpp`、`free_functions.cpp`——该盲区原理不变，排查截断时以 `python3 pipeline/cli.py status` 的实时表为准）。
后果：**在这些单元里修掉早期错误，列表会立刻被原本隐藏的后续错误填满** ⇒
`总错误` 与 `(code,msg)` 多重集**都可能完全不变** ✗。

> 实测（2026-09-21，`::ShowWindow` 补限定）：消失 **9** 条 `C2660 'ShowWindow' : does not take 2 parameters`，
> 同时露出 **9** 条**无关族**错误（成员函数指针 `C2296`/`C2440`、`__vftable` `C2039`）⇒ 总数 2150→2150。
> 那 9 条"新增"可**证明**是旧隐藏错误（改动只 touching `ShowWindow(`，不可能产生成员函数指针错误 ✓）。

⇒ 评估任何改动时，除 `总错误`/逐码净增减外，**必须同时看**：

* `python pipeline/cli.py status` 打印的 **C1003 截断单元表**（含"列表内最大行号"）；
* **最大行号变大 = 有真实进展**（上例 `CCBUI.cpp` 3389 → **3787**、`CCBStage.cpp` 3823 → **3855**）✓。

⇒ 发布门禁"改善 ≥ 新增"在**截断单元**上会**误判为中性**；此时以"新增错误是否与改动**同族**"+
"截断进度是否前进"作为判据，并在 commit message 里写明理由。

### ⚠️ 度量盲区：「字节全同」≠ 全字节相同（T146 度量校正，2026-10-15）

`match` 报的 **L1（match_L1，字节全同函数数）** 的精确判据是
（`pipeline/compare_pal3.py`（`compiled = info['bytes'][:size]` 处）+
`tools/gbengine_compare.py:compare_bytes`）：

1. **截断**：编译产物先**截到原函数长度 `size`** 再比较 ⇒ 编译多出来的尾部**完全不可见**。
   实测 L1 182 例里 **179 例**编译字节长于 `size`（合计 1903 尾字节），抽样均是
   **0x90 NOP 对齐填充**（`/Gy` COMDAT 段）⇒ 目前无害；但「我方多编出真实指令」会被
   **掩盖成 L1**（已知盲区，判据不变）。
2. **长度相等**：截断后两侧长度必须相等（编译**短**于原函数 ⇒ 直接 partial）。
3. **重定位 4 字节 = don't care**：每处重定位覆盖的 4 字节**即使双侧不同也计 match**。
   实测（L1 182 函数 / 7089 字节）：重定位覆盖 **27.65%** 的字节；其中双侧**真的不同**
   （被跳过的隐藏差异）= **全部 L1 字节的 19.24% / 重定位字节的 69.6%**。
   ⇒ 引用"L1 = 字节全同"时必须带上这三条限定，禁止外推为"每字节已验证"。

**核对出口**（`match` 输出 `[metric]` 行，须当场读）：L1 字节/重定位覆盖/隐藏差异三分账 +
重定位**站点值核对**（ok/mismatch/unresolved）+ 重定位**目标核对（符号法）**
（我方 reloc 符号 ↔ 原函数站点目标 VA 的名字，REL32/DIR32 双路解析）。
纯计量，**不改变 perfect 判据**（回归锁：`tests/test_gbengine_reloc_sites.py`）。
**引用规则（三限定随数字走）**：凡引用 L1 数字/宣称"字节全同"，必须带三限定或指向
[`docs/knowledge/gotcha_l1_reloc_dontcare_three_qualifications.md`](docs/knowledge/gotcha_l1_reloc_dontcare_three_qualifications.md)。

### 纪律编号现状（⚠️ 阅读前必看）

本仓历史文档里的 **`R1`–`R16` 不是一套统一编号**，同一个标签**至少有两种含义**：

| 标签 | 含义 A | 含义 B（同仓另一处） |
|---|---|---|
| `R1` | 编排者不得在子代理 running 期间编辑同一文件（`_d1_ledger.md:12`）| 规格评审意见编号（`_d1_ledger.md:1103`）|
| `R3`/`R4`/`R5` | 并行推进 / 预检前置 / parity corpus | 同上：规格评审意见编号（`1089`/`1105`/`1108`）|
| `R10` | 台账里是**问题标签** `Q3 R10`（`:261`）| 纪律定义在**另一个文件** `data/status/_batch_uistatic_reverted_20260920.md:29`；另在 `docs/specs/2026-09-15-plan-1to5-landing-design.md:555` 又是步骤号 |
| `R16` | 病灶层检查（`_d1_ledger.md:1343`）| `docs/specs/2026-09-15-cv-layout-design.md` 的**理由编号** R13/R15/R16 |
| `R9` | **不存在**（全台账 0 命中）| — |

⇒ **引用 `Rn` 时必须带文件路径**；`R1–R16` 这个说法是**事后聚合的异质标签**，不是 16 条可检查的规则 ✗。
可逐字验证的**通用纪律**只有：`R7`（确定性下游工具必须重跑）、`R11`（改工具必须跑其测试）、
`R12`（中止必须杀整条进程链并复核 census/baseline）、`R13`（补丁落地必须 grep 核实）、
`R14`（管线持有 IDB 期间不得并发 `idat`）、`R15`（新渲染/字符串逻辑先写纯函数单测）、
**病灶层检查**（`R16`）——原文见 `data/status/_d1_ledger.md`。

### 防旁路三纪律（2026-11-03 复盘 review_bypass_drift_20261103.md）

1. **生产路径对表制**：任何生产组件建/改前对照设计 spec 的 surface 清单（如
   `docs/specs/2026-11-02-ghidra-dual-track-impl-design.md` §导入面）——偏离须书面豁免入 commit。
2. **复用范围核**：复用现件前核其原范围——**fixture/测试件禁升格生产通路**（TOS 复用纪律的边界）。
3. **纠偏信号规则**：用户同一主题纠偏 ≥2 次 ⇒ 停手回设计层（与「3+ 修不好质疑架构」同构）。
   实证：B 导入旁路补丁轮 3 次拉回才换轨（ok 8139→6126 恶化）。

### Rn 统一引用格式（2026-10-07 文档债修）
引用 Rn 时必须带文件路径（例：R7（data/status/_d1_ledger.md））——异质标签不可裸引。

### 工具使用规范

1. **编译回归检测**（`compile_regression.py`）：
   - 每次 `codegen all` 后必须运行
   - 发现退化时：立即 `git diff` 检查变更，回退有问题的修改
   - 基线更新：只有确认无退化后才运行 `--update-baseline`

2. **错误分类**（`error_classifier.py`）：
   - 每次 `probe_compile` 后运行
   - 根据分类结果优先修复 `annotation_fix` 类（投入产出比最高）
   - `hexlimits` 类不修，`manual_idb` 类记录待办

3. **布局验证**（`audit_type_layout.py`，**编译器裁判**；旧 `audit_layout.py` 为同源比较、恒等、无判别力，已随 2026-10-16 归档定谳删除）：
   - 修改 struct annotation 后必须运行
   - 检测到类型大小不匹配时：对比 IDA 导出，修正 annotation 类型
   - 典型案例：`CEffMgr.m_EffTable` 从 `tagEffObj[2048]` 改回 `_BYTE[584]`

4b. **两个回归门禁的分工（勿混用/勿误删）**：
   - `tools/compile_regression.py` = **`codegen all` 之后的即时快照闸**（基线
     `data/status/compile_baseline.json`，只比 ok/fail）。它读**缓存** `probe_census.json`，
     故**未跑 `probe` 时其结论无意义**。
   - `tools/regression_detector.py` = **`probe` 之后的正式对账闸**（基线
     `data/status/baselines/latest.json`，`(code,msg)` 多重集 + 剔除 C1003 + churn 识别 +
     `--before/--after`/`--self-test`）。
   - **检查点表缺了一步**：`codegen all` 与 `compile_regression` 之间**必须先跑 `probe`**，
     否则门禁验的是陈旧快照（见 `docs/knowledge/gotcha_compile_regression_reads_cached_census.md`）。
   - ⚠️ **S2/probe 只编译不链接**：LNK 族（LNK2005 重复符号/LNK2001·2019 未解析外部）是
     **编译层全盲区**——「S2 上升/错误下降」不可外推为「更接近可运行」；链接层计量用
     `pipeline/link_probe.py`（见 [`docs/knowledge/gotcha_s2_compiles_but_does_not_link.md`](docs/knowledge/gotcha_s2_compiles_but_does_not_link.md)）。
4. **annotation diff**（`annotation_diff.py`）：
   - `apply` 后运行，显示本次变更摘要
   - 确认无意外修改（如指针级别变化、类型大小变化）

### 修复优先级

（历史口径：146 个失败文件；当前 S2 236/236 全通过、总错误 0——以 `cli.py status` 实时读数为准）
1. **annotation_fix**（49 文件，33.6%）— 最高优先级，投入产出比最高
2. **codegen_fix**（33 文件，22.6%）— 次优先级，需要 codegen 层修改
3. **manual_idb**（2 文件，1.4%）— 需要手动 IDB 调查
4. **hexrays_limit**（62 文件，42.5%）— 不修，记录为已知限制

## 项目共享记忆

[`docs/knowledge/`](docs/knowledge/)：跨会话的项目级共享知识（6 类 type：architecture/gotcha/pattern/debug/decision/reference）。引用前必须验证文件/字段仍存在（见该目录 README 的"引用前验证"）。单字段证据仍归 `data/annotations/CHANGE_LOG.md`，不进这里——这里只记通用规律和管线级坑。

会话中遇到平台坑、门禁失效、被纠正的方法、确认有效的取舍时，按 `docs/knowledge/README.md` 判断是否写入。

## Skill Routing

管线、annotation、IDA 查询、编译错误分析 → 加载 `pal3-pipeline` skill
annotation 的**布局/类型/名字/归属审计**（DAG 序、三形态证据、四道基线门、盲区与反模式）→ 加载 `annotation-audit` skill

## 任务路由表（2026-11-09 新增）

**借鉴 REA「Route the target first + Evidence 账本」**：接到任务先按类型查表选路径，再动手；
每行末列是**证据义务**——不登记等于没做。证据统一登记 `tools/evidence_ledger.py`
（账本 `data/status/evidence_ledger.json`，只存指针不复制内容——防双副本分叉，
同 `docs/knowledge/gotcha_dual_copy_table_divergence.md` 的教训）。

**三条台账纪律**：
1. **引用结论必须带 ev id**（进 commit message / 代码注释 / 报告）——与「Rn 引用必须带文件路径」同构；
2. **复用优先**：二进制裁决前先 `python tools/evidence_ledger.py query --subject <名>`，已有结论不重复考古；
3. **summary-first**：query 默认只回 id+等级+状态+一句话结论，`--full` 才展开证据指针。

| 任务类型 | 入口动作 | 工具链 | 证据义务 |
|---|---|---|---|
| 查函数行为/归属/xref（二进制裁决） | 先查台账，再开 IDA | idapro MCP 优先（断连降级 objdump，恢复后交叉复核） | 结论 `add`（authority 按上方证据等级表） |
| 修改 annotation | 先查台账 + `cli.py status` 预检 | 四道门 → `verify_fix` 证物报告 | 所依据结论须有 ev id；完成后 `resolve` 相应 open 项 |
| 修编译错误 | 病灶层三问（答不出不许动手） | `error_classifier --summary` | 优先 annotation_fix 桶；定位实测数字写进被改代码旁注释 |
| match 退化 / 字节差异分析 | `match` 输出 `[metric]` 行当场读（三限定） | `compare_pal3.py` partial diff | 走「衰退纪律」：先分析定位再决策，禁立即回退 |
| 「无证据/无冲突」类否定结论 | `audit_member_semantics --class <Cls>` 权威批量扫描 | `audit_attribution_evidence.py`（只看 contradiction） | 否定结论 `add`（authority=B，3+ 交叉确认） |
| 函数语义命名 / 改名 | `tools/misattribution_ledger.py` A/B/C 分桶 | 伪语义命名禁令（`_todo_` 保底） | 桶内逐条裁决，禁止批量跳过 C 桶 |
| 新会话冷启动 | `cli.py status` + `query --status open` | 复用优先，禁止重复考古 | — |

## 签名修正判据（2026-11-13 定谳，逐条执行，不可批量；落点=sig_model，signature字段已退役）

C2660（元数）/ C2671（static this）/ C2511（重载冲突）错误的修法流程：
**先查函数体（decomp JSON 的 `decompiled_c`），再改 sig_model。** 不可跳过函数体分析直接改；禁止写 signature/sig 字段。

### 七类判据（按优先级排序，命中即定谳）

| 判据 | 证据来源 | 案例锚点 |
|---|---|---|
| ① binary_size 边界 | 参数偏移落在类 binary_size 内 ⇒ 参数=ECX(this) | Logger::Write: fmt+6356 落在 size=6360 内 |
| ② 调用点实参计数 | 全部调用点传 N 参 ⇒ 实际栈参数= N | SetVisible/CreateTrack/BringWindowToTop |
| ③ 函数体 this 引用 | `this->X()` 存在 ⇒ __thiscall 成员 | WriteRoleNames |
| ④ Windows API 原型 | Win32 API 是 0 参 ⇒ 注解多余参数=IDA 推断错 | BringWindowToTop(HWND) |
| ⑤ operator new 尺寸 ↔ 类尺寸 | `operator new(0xF8)` = 248B = 类 binary_size ⇒ 参数类型铁证 | CCBControlWindow Create(UIButton**) |
| ⑥ IDB UDT readback | `ida_typeinf.udt_type_data_t` 读回真实偏移/类型 | m_ComSkill @72 ≠ 注解 @114 |
| ⑦ 反汇编 vptr 写入 | `mov [esi], offset stru_XXXX` = vptr 存储标准形态 | CCBStage/GRPinput/Actor |

### 纪律

- **不可批量改**：pilot 签名批量(-2绿)、vptr 批量(-38绿) 两轮实证——ecx-leak 单证据假阳性（Actor::CopyConstruct 反例）
- **三方一致才落**：泄漏参数 ↔ decomp 参数 ↔ 体内用点全部一致才改 sig
- **写回后必须文件真值复核**：内存改 sd 未 dump = 假成功（19 条首轮空转教训）
- **回退后必须补 IDA 轮**：checkout 标注不撤销已落库 IDB 型/名——漏跑=读数假持平

### 常见陷阱速查

| 陷阱 | 教训 |
|---|---|
| known_members 键 `'0x72'` | `int(x,0)` 解析为 114 ≠ IDB 真偏移 72——修前必读 IDB UDT |
| 注解改名链毒化审计 | `Cls::Cls_M`→短名后 mangled 正则判据失效——工具必须跟随改名链更新 |
| functions.json 旧条目占坑 | structs merge 被 owner 门静默丢弃——归属修复必须 owner+删旧条目双管 |
| DWORD vs unsigned int | VC6 严格失配 `long*`≠`int*`——tick 字段等标 unsigned int |
| 构造器/析构器 skip+methods 共存 | 必须标 `declaration_only: true` |
| 标注回退 ≠ IDB 回退 | git checkout 不撤销已落库 IDB 型/名——需显式钉回 |

### IDA 通路

**唯一可用**：`tools/run_apply_export_idalib.py`（idalib 库模式直跑，apply+export ~6 分钟）
**不可用**：idat 直跑（TVision 崩）、IDA MCP HTTP（90s 看门狗断连）
**MCP 短查询可用**：idb_open/py_eval(xrefs_to/UDT检查)——关会话后才能跑 idalib（文件锁互斥）


## 签名冲突/hiding 判据（2026-11-17 定谳，C2511 65 条战役沉淀，最高优先级）

### 三层判定序（缺一不可，顺序固定）

1. **ABI 对账（硬证据）**：`data/status/ret_param_census_20261116.json` 的 RET 字节=参数个数真值。
   派生函数 ABI vs 基类虚函数 ABI：不同=非覆盖。
2. **vtable 槽位验证**：派生类表对应槽的值——仍=基类函数地址 ⇒ 未覆盖（hiding/新函数）；
   =派生自有地址 ⇒ 真覆盖。
3. **调用点+体语义**：被"隐藏"的函数应少人调用；调用点多+体尾调基类 ⇒ 覆盖链真（覆写+基调铁模式）。

### 三族分治（C2511 65 条战役结论）

| 族 | 判据 | 修法 |
|---|---|---|
| 污染残留族 | cpp 定义签名含 hexrays 污染形（`CCBUI**` 等）+ABI 与头声明一致 | cpp 定义侧发射取头声明形（"签名归一"仅此族合法） |
| 真 hiding 族 | ABI 不同 + 槽位未覆盖（仍=基类值）+ 调用点少 | **头声明恢复各自真签名**（hiding=合法源码形态，原程序如此） |
| 覆盖链族 | ABI 同 + 槽位=派生地址 + 尾调基类 | 无需修（链统一已正确） |

### 折叠载体签名例外（sig 退役裁定的边界条款）

ICF 可折叠**空体不同返回型**（`void f(int){}`≡`int g(int){}`≡裸 ret 4）→
"一地址一签名"在折叠载体上不成立。边界处理=发射器派生规则（族投票按(家族,槽名)键，
三档加权：真体票>unverified>桩位禁票），**不恢复 slot.sig 数据字段**。

### 判据优先级总序（全战役沉淀）

```
机器码位移直方图 > RET 字节(census ABI) > 基构造直调+存表律 > 尺寸算术 > 体读数名 > vtable骨架推定(最弱)
```

### 守卫纪律（"没找到≠不存在"）

条件守卫不匹配必须显式记录跳过原因（脚本输出/orphan台账），禁止静默 continue——
rebuild 守卫 `name=='CCBRoleState'` 未匹配实际 `'ctor'` 静默跳过归正 = 教训实证。

### 族隔离纪律

槽位偏移不识别虚函数，**家族才识别**（UIWnd 族 slot1=Render / CEffObj 族 slot1=Create，
同为 +4 偏移）。链统一/投票/调用点分析必须先做家族归群（bases 连通分量），禁止跨族套签名。

### 语料名≠真值（错名循环）

census/decomp 成员名与真实访问脱钩（hexrays 循环产物）：Logger m_szCmdBuf2 实际映射
0x1224 访问、CCBPanelSlot m_nDimH 等为中间类字段——**名字不作为归属证据**，
机器码位移/ABI/存表律才是。


## 命名铁律（2026-11-15 用户裁定，最高优先级，覆盖此前一切占位名条款）

**严格禁止无语义函数名/变量名，禁止任何形式的语义退化。**

- `slot_N` 位置占位名、`sub_XXXXXX`、`_todo_`、`v1_` 前缀等一切无语义名 **全禁**（含注解 methods/slots.name、头文件发射、IDB 名）
- 只接受**语义名**，来源优先级：decomp/registry 证据名 > 体语义推导名（须在 name_note 留证据链）> PDB 参考
- 此前 canonical-slot-names 律中"无语义证据则 slot_{位置} 诚实占位"条款**作废**
- 证据链上确实无语义的地址：用体语义推导命名（如 0x43de40 = ReleaseTempStorage），并留 name_note 说明推导依据；不得占位、不得编造无关语义
- C8 同类同名双址冲突：走语义保形消歧（`Update_2ff0` 形），消歧后缀不算语义退化
- 管线槽名回退链中 `slot_%d` 占位分支同样违规——数据必须自带头槽语义名，回退分支命中即视为数据缺陷
- **存量伪语义名过渡条款（2026-11-18 R1-T5）**：台账 `data/annotations/archive/pseudo_semantic_names_20261118.json` 已登记的历史序号后缀名（CachedA/B、RoleParam0-3 等 58 类）为**合法过渡态**——禁止新增此形态，存量正名逐类走取证战役（每名 name_note 留语料/汇编证据链），禁止 _todo_ 降级规避

## 编译器产物命名规约（2026-11-16 理解修正）

源码级一个 `~X()` 声明，MSVC 编译为**两个二进制入口**：slot0 删除式（??_G）+ complete 直调式（??1）。
- **它们不是两个独立命名对象**——同一源函数的两个产物，C8 同名双地址对 dtor 族豁免（伴生侧必带 `declaration_only: true`）
- slot0 正主由 **vtables[0].slots[0] 地址**唯一确定（槽位律），不靠"选择"
- 伴生产物**不参与源码方法命名竞争**，发射路径已排除（G1b 反引号规则同类）
- 若 slot0 地址与 dtor 体形态矛盾（如 RoleAtt slot0=ShowWindow 体）= **表本身疑似假表**，移交表定谳（G2），不得强行命名
- **推广律**：同一语义的两个二进制实体并存时，先查"是否编译器产物对"——是则建模为产物关系，而不是发明两个名字

## G2 表归属定谳纪律（2026-11-16 沉淀）

**三步式表修复**（每张 C7 违规表）:
1. raw .rdata 直读定界（7/8 槽农场周期识别；slot 值变 float/非代码=表尾；禁信注解槽长）
2. 截断越读 + 删邻表误挂 claim（farm 连续表序列=每类一张，写者 imm32 归属）
3. 自有槽体证据补名（继承槽免条目由 bases 链推导；purecall 0x55434f=纯虚豁免；0x5420xx-21xx=thunk 域挂账）

**签名裁决协议**:
- 函数体=核心证据（出口 eax 是否语义值），调用点上下文=补充，冲突时大概率语义名错
- 类型名（int/uint/ulong）不可观测=分析层声称，name_note 留证；门禁只执法可观测契约（参数字节数+返回存在性）
- 两侧都可疑时找独立证据：**异常产物先验上游**（decomp 文件实况），史前导出仅作分析一致性参考非真值

**bases 字段纪律**:
- bases=None 的多态类：表槽含祖先表地址（≥2 重合+码区归属）= 继承证据，恢复 bases；槽重合仅证明家族聚类，**不是 bases 授权**
- 每个 bases 恢复须结构实证（如 slot 函数落祖先码区、dtor 链），禁止为了过门禁伪造祖先

**已知形态库**:
- 0x570xxx=7 槽表农场（CCB/CCB 窗口族，周期 [dtor,Render,独有×2,Create,独有×2]）
- 0x55434f=_purecall 纯虚槽；0x5420xx-21xx=adjustor thunk 链域（B5 挂账）
- 表起点偏移类错误：slot0 非 dtor 体=表地址错，向前考古真起点
