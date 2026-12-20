# PMF / 回调地址 TODO 审计（第一阶段）

- 日期：2026-12-20
- 工作区：独立 worktree（分支 `loss-pmf`，base `cdca514f2`）
- 性质：**只读调查 / 报告**。未修改生产生成器、annotation、主库或其它 worktree；未运行完整 loop/apply/export/codegen；未运行硬编码主库 IDB 的 `tools/probe_*` 脚本。
- 机器可读产物：`data/status/pmf_todo_audit.json`（全量 246 站点与 112 目标；路径相对仓库布局，可跨 worktree 复现）
- 扫描脚本：`tools/audit_pmf_todo.py`（只读扫描；不写生成器/annotations）

> 结论先行：**生成源码里的 246 处 `0 /* TODO: _PmfToInt(...) */` 不是同一种东西，不能“一律统一替换”。** 其中大部分确实是单个 `__thiscall` 成员函数地址被当作 4 字节回调传入；但 `CCBStage::ClearRoleState`、`exception::exception`、`RenderTarget::Init` 三个目标的类归属/构造器身份与二进制行为不符，另有 `CCBSystem::PassCmdToThread` 的重载选择必须逐站点决定。最大利益在修 **stage3/stage5 的 PMF 语义归属与逐站点解析**，而不是再包一层 `_PmfToInt`。

> **关键机制（由两 stage 代码与最终输出对照推断；本阶段未重跑 codegen）：** 246 处的可执行表达式全部是字面量 `0`；`_PmfToInt(...)` 文本只存在于 `/* ... */` 注释里，不是生成代码。stage3 `_fix_mfp` 先把 `(int)Class::Method` 变成 `0 /* TODO: (int)Class::Method */`；stage5 `_fix_line_pmf_int_cast` 的正则没有代码/注释隔离，随后匹配到注释里的 `(int)Class::Method`，把它改写成 `_PmfToInt(&Class::Method)`，于是得到最终看到的 `0 /* TODO: _PmfToInt(...) */`。这意味着：**当前 TODO 注释中的 `_PmfToInt`/签名 cast 不能当作“已经生成但编译失败”的表达式证据**；修复必须让 stage5 在真实代码表达式上工作，而不是继续改注释。

---

## 1. 统计

### 1.1 扫描范围与总量

| 项 | 数值 |
|---|---:|
| 出现次数（`0 /* TODO: _PmfToInt(...) */`） | **246** |
| 涉及生成源文件 | **19** |
| 扫描的 C++ 文件总数 | 249 |
| 唯一 `Class::Method` 目标 | **112**（任务背景写 111；脚本实测 112） |
| 唯一目标地址数 | **113**（仅 `CCBSystem::PassCmdToThread` 一名两址） |
| 带显式 PMF 签名 cast 的出现 | 9（全部是 `CCBSystem::PassCmdToThread` 的 TODO） |
| 无目标匹配/无法解析的出现 | 0 |
| 目标位于已标注 vtable 槽位 | 0 |
| 目标有直接 `E8` 调用 | 0（全部是地址取用类引用） |
| `functions.json` 条目数 | 258 |
| `domain_exclude.json` 排除类 | 116 |

> 111 vs 112：本报告以扫描脚本实测为准。差异只影响“唯一名字”的口径，不影响 246 次/19 文件的站点集合。另注意 113 个地址，因为 `PassCmdToThread` 是 1 参/2 参两个地址。

### 1.2 目标分类（互斥主桶）

| 类别 | 目标数 | 出现数 | 说明 |
|---|---:|---:|---|
| true non-static member（单继承/无基类） | 106 | 230 | 注解均标 `thiscall`；无 vtable 命中；需保留函数地址 4 字节形态 |
| true non-static member（多继承） | 2 | 2 | `CEffSParticle::Attach`、`CEffShock::UpdateSegment`；调用点只 push 4 字节代码地址 |
| overloaded / ambiguous | 1 | 9 | `CCBSystem::PassCmdToThread`（0x514fe0 1 参 / 0x515200 2 参），加 2 个已有非 TODO 站点共 11 调用点 |
| ctor / dtor / excluded class | 1 | 2 | `exception::exception`（`domain_exclude`；实际 body 也不是 C++ ctor） |
| misattributed / mis-named | 2 | 3 | `CCBStage::ClearRoleState`（2 处）、`RenderTarget::Init`（1 处） |
| unresolved / unknown | 0 | 0 | 解析无缺口；但有 3 个目标归属/语义待第二 critic 复核 |

**与任务分类的交叉说明：** 上表是互斥桶。若按二进制行为再切一层，`misattributed_or_misnamed` 的 3 个目标实际都更像 **free/thiscall helper 或记录初始化器**（不是所注解类的成员）；`ctor_dtor_or_excluded` 的 `exception::exception` 实测也是 12 字节记录初始化器，而不是构造器。**没有发现真正的 static member 或普通 free function**；只有在归属纠正之后，这些 helper 才应归入 “static/free/thiscall helper” 表达。

### 1.3 注解证据等级

113 个方法条目中：

| 证据等级 | 目标数 |
|---|---:|
| `A` | 14 |
| `unverified` | 99 |
| 其它/缺失 | 0 |

A 级 14 个目标：`CCBRoleState::CCBRoleState_Func`、`CCBStage::{HandleKeyFriend,HasNormalAttackRole,IsAllSubTaskFinished,IsSubTaskFinished,IsSubTaskValid,IsTaskValid,ProcessStageTask,StartSubTask}`、`CCBSystem::{DelThread,IsRoleWaitForFlee,IsThreadExist,PassCmdToTask}`、`FightItem::ClearModelFlag`。

> 证据等级只表示 annotation 自身的审计等级，不替代本轮二进制复核。例如 `CCBStage::ClearRoleState` 是 `unverified` 且名字来源仅是“从 functions.json 迁移 2026-10-31 双副本清理”。

### 1.4 文件分布（出现次数）

| 文件 | 次数 |
|---|---:|
| `pal3/src/Combat/CCBRoleState.cpp` | 91 |
| `pal3/src/Combat/CCBSystem.cpp` | 73 |
| `pal3/src/Combat/CCBStage.cpp` | 44 |
| `pal3/src/Combat/CCBAI.cpp` | 21 |
| `pal3/src/Combat/CCBUI.cpp` | 2 |
| `pal3/src/Role/Actor.cpp` | 2 |
| 其余 13 文件各 1：`CCBControl.cpp`、`CCBStageRole.cpp`、`CEffSParticle.cpp`、`CEffShock.cpp`、`CEffAction.cpp`、`CEffBink.cpp`、`CEffCallBack.cpp`、`JusticeBookUI.cpp`、`SaleUI.cpp`、`SkillUI.cpp`、`RenderTarget.cpp`、`RenderTarget2.cpp`、`free_functions.cpp` | 13 |
| **合计** | **246** |

高频目标（前 10）：`CCBStage::ProcFiveLienupFadeIn` 16、`ProcFiveLienupFadeOut` 16、`CCBRoleState::InitCombatDialog` 9、`CCBSystem::GetSameThreadNum` 9、`CCBSystem::PassCmdToThread` 9、`CCBStage::ProcessCommand` 8、`CCBStage::ProcMagic` 7、`CCBSystem::GetThreadIndex` 7、`CCBStage::ProcTurnToRole` 6、`CCBStage::ClearRoleAllTask` 5。

### 1.5 每类代表性站点（文件:行号）

| 类别 | 代表站点 |
|---|---|
| true member — 单继承/无基类 | `pal3/src/Combat/CCBRoleState.cpp:1648`（`CCBStage::ProcFiveLienupFadeIn`）；`pal3/src/Combat/CCBStage.cpp:3637`（`CCBStage::ProcessCommand`）；`pal3/src/Combat/CCBAI.cpp:1629`（`CCBSystem::GetSameThreadNum`） |
| true member — 多继承 | `pal3/src/Effect/CEffSParticle.cpp:354`（`CEffSParticle::Attach`）；`pal3/src/Effect/CEffShock.cpp:632`（`CEffShock::UpdateSegment`） |
| overloaded | `pal3/src/Combat/CCBAI.cpp:2069`、`pal3/src/Combat/CCBSystem.cpp:2144`、`pal3/src/Combat/CCBSystem.cpp:2159`、`pal3/src/Combat/CCBRoleState.cpp:6482`；另有两个已有站点 `pal3/src/Combat/CCBAI.cpp:1298`、`:1307` |
| ctor / excluded | `pal3/src/free_functions.cpp:662`、`pal3/src/Misc/SaleUI.cpp:104`（均 `exception::exception`） |
| misattributed / misnamed | `pal3/src/Combat/CCBStageRole.cpp:226`、`pal3/src/Role/Actor.cpp:2310`（`CCBStage::ClearRoleState`）；`pal3/src/Render/RenderTarget.cpp:137`（`RenderTarget::Init`） |
| unresolved / unknown | 0 个解析缺口；归属待复核的 3 个目标见上 |
| 语义名可疑（仍为 true member） | `pal3/src/Role/Actor.cpp:1893`（`FightItem::ClearModelFlag`）；`pal3/src/Misc/JusticeBookUI.cpp:95`、`pal3/src/Misc/SkillUI.cpp:81`（`ArcSceneObject::InitFromConfig`）；`pal3/src/Combat/CCBRoleState.cpp:10034`（`CCBRoleState::CCBRoleState_Func`） |

---

## 2. 关键归属核查：`0x5220e0` 不是 `CCBStage::ClearRoleState`

### 2.1 函数体（直接指令证据）

`original/PAL3.exe` 的 `.text` 中，`0x5220e0` 共 52 字节（0x34），行为等价于：

```c
void *__thiscall sub_5220E0(void *this)
{
    memset(this, 0, 0x30);   // 12 个 dword = 48 字节
    return this;             // EAX = ECX
}
```

反汇编形态（非逐字节抄录，仅结构）：

```asm
mov  eax, ecx
push esi
xor  ecx, ecx
xor  edx, edx
; 先清 [eax+0x00..+0x08]（3 dword）
; 再以 eax+0x0c 为基清 [0x0c..0x14]
; 再以 eax+0x18 为基清 [0x18..0x20]
; 最后以 eax+0x24 为基清 [0x24..0x2c]
; 返回 this
```

它只把 **ECX 指向的 48 字节（0x30）** 清零并返回 this。没有任何 `CCBStage` 特有字段访问，没有读其他成员，也没有虚函数调用。

### 2.2 全 exe 引用与调用上下文

对 `.text` 的绝对地址扫描（imm32 起点）只找到 2 处 `0x5220e0`：

1. `0x522071`：`push 0x5220e0`，位于 `CCBStageRole::CCBStageRole`（起始 `0x522030`）。
2. `0x538957`（imm32 起点 `0x538958`）：`push 0x5220e0`，位于一个更大的初始化函数（`0x538500`）。

**构造器上下文：** `CCBStageRole::CCBStageRole` 中：

- `esi = this + 0x214`
- 循环 5 次（`ebp=5`），每次以 `esi + 0x18` 为基（即 `this + 0x22c`）：
  - `push 0x5220e0`
  - `push 4`（count）
  - `push 0x30`（stride）
  - `push base`（`lea edi,[esi+0x18]`）
  - `call ArraySort`（`0x401810`）
- 随后 `rep stosd` 把 `edi` 起 0xC0 字节清零（0x30 dword）。
- 下一组：`add esi,0xdc`。

**第二处上下文：** `0x538500` 的局部保存缓冲 `Buffer_1808` 中：

```asm
0x53894c lea edx,[esp+0x74c]
0x538957 push 0x5220e0
push 4
push 0x30
push edx
call 0x401810
```

这不是 CCBStage 对象；`Buffer_1808` 是 40466 dword 的大保存区。源文件 `pal3/src/Role/Actor.cpp` 中把 `Actor*` 设为 `&Buffer_1808[3]`、`FightItem*` 设为 `&Buffer_1808[58]`，而这个回调作用于 `&Buffer_1808[9]` 起 4×48 字节，即 Actor 内部的嵌套记录区。

**ArraySort 调用约定**（已独立核实）：`0x401810` 的回调通过 **ECX=元素指针** 调用，栈上依次为 callback/count/stride/base；每次 `add esi,ebp` 步进，共 count 次。因此 `0x5220e0` 是一个由 ArraySort 每元素调用一次的 thiscall 回调，参数是 48 字节元素地址。

**其它证据：** 不在任何已标注 vtable 中；无直接 `call`；无 CCBStage 对象/成员取证；`CCBStage.json` 的 0x005220e0 条目 `evidence_level=unverified`，`name_source="从 functions.json 迁移 2026-10-31 双副本清理"`，没有 name_note/源码语义依据。

### 2.3 裁决与建议

**裁决：`CCBStage::ClearRoleState` 的归属不成立或至少高度存疑，不应作为事实引用。** 目标更像“48 字节记录清零器 / ArraySort 回调”，不是 CCBStage 的成员方法。第二 critic 复核已返回，建议状态收敛为 **`attribution_unsupported`**（见 §10.0；生产 annotation 暂不改）。

建议（按证据顺序，不直接盲改名）：

1. **先登记问题**：在 annotation/审计层标记 0x5220e0 的归属为“待定/疑似误归”，不要直接改成另一个猜测类名。
2. **找 48 字节记录类型**：用 CCBStageRole 的 5×4 布局、Actor 的 4×48 局部区、以及两组 `stride=0x30` 调用，对 `data/annotations/structs/*.json` 做 48 字节候选比对；若无法唯一确定，先以行为语义命名一个自由 thiscall helper（如“清 48 字节记录”），在 name_note 留下上述调用点/函数体证据，再第二 critic 复核。
3. **移出 `CCBStage.methods`** 之前需要第二 critic；若确认不是 CCBStage 成员，必须从 `CCBStage.json` 移除并从生成器中让该地址以正确 owner/自由 helper 发射，而不是继续生成 `_PmfToInt(&CCBStage::ClearRoleState)` 这种“字节能过、归属错”的代码。
4. **第一阶段不要改生产 PDF/annotation**（本报告只记录）。

> 若只求当前生成代码字节匹配，`_PmfToInt(&CCBStage::ClearRoleState)` 确实能编译并产生 4 字节地址（因为 CCBStage 是单继承、PMF 为 4 字节）；但这只是“字节拟合”，不是语义归属证据。不能以它反过来证明归属。

---

## 3. 其它边界目标

### 3.1 `exception::exception`（0x408930）

- 生成源站点：`pal3/src/free_functions.cpp:662`、`pal3/src/Misc/SaleUI.cpp:104`。
- 函数体（17 字节）实测：

```asm
mov eax, ecx
xor ecx, ecx
mov dword ptr [eax], 0xFFFF   ; 首 dword = 0xFFFF
mov [eax+4], ecx
mov [eax+8], ecx
ret
```

即把 **12 字节记录**的首 dword 设为 `0xFFFF`、其余 8 字节清零；与标准 C++ `exception` 构造器的行为不符（没有 vptr 写入、没有基类构造链）。

- 引用只有 2 处：`0x4088bd`、`0x45a8d9`（imm32 起点），均为 `push 0x408930` 后跟 ArraySort（stride=0x0c，count=2）。
- `data/annotations/structs/exception.json` 仅把 `0x408930` 标为 `ctor`、`evidence_level=unverified`；`domain_exclude.json` 将 `exception` 类排除（理由是其 CRT 域 `??0exception@@QAE@XZ` 链接器复制入 `.text`）。
- PDB 中同名符号的地址不同（参考值约 `0x33dcb0`；PDB 仅作参考且来自不同版本，不能单独作为证据），该地址不是 0x408930。
- **裁决：不是 C++ 构造器，不能使用 `_PmfToInt(&exception::exception)`。** 第二 critic 复核建议状态收敛为 **`attribution_unsupported`**（见 §10.0）。生成侧没有可用的 `exception` 类声明，`&exception::exception` 本身非法（构造器不能取地址）。正确处理应是把它识别为 12 字节记录初始化器/free thiscall helper（或确认真正的记录类型后作为其成员），然后才能决定是直接取地址还是 `_PmfToInt`。
- 这一条属于 **“类型/归属修正后才能解决”**：在归属修正前，不存在合法 C++ 表达式；不要试图靠替换 `_PmfToInt` 参数来“修编译”。

### 3.2 `RenderTarget::Init`（0x486ce0）

- 生成源站点：`pal3/src/Render/RenderTarget.cpp:137`。
- 函数体（21 字节）实测：

```asm
mov eax, ecx
mov edx, eax
xor ecx, ecx
mov [edx], ecx
mov [edx+4], ecx
mov [edx+8], ecx
mov dword ptr [eax], 0xFFFF
ret
```

即清 12 字节，再把首 dword 设为 `0xFFFF`；与 `0x408930` 是同一模式（仅一个把首 dword 设 0xFFFF，另一个先全清再设）。

- 唯一引用 `0x4868aa`：`push 0x486ce0`，随后 ArraySort 的 count=99、stride=0x0c、base=`&p_m_nScaleY`（在 `RenderTarget::InitChildPanels` 循环内，每次 base 前进 298*4 字节）。即这是一个 99×12 字节槽位数组的回调。
- 注解 `RenderTarget.json` 中 0x00486ce0 = `Init`，`evidence_level=unverified`，**没有 name_source/name_note**；虽然 decomp 文本里出现 `m_iMode/m_Texture/m_nRenderX`，但那可能是把 12 字节槽解释成 `RenderTarget` 的成员名，不能单独证明对象就是 `RenderTarget`。
- **裁决：归属/语义高度可疑。** 第二 critic 复核建议状态收敛为 **`attribution_unsupported`**（见 §10.0）。与 0x5220e0 一样，当前 `_PmfToInt(&RenderTarget::Init)` 可以因 RenderTarget 单继承而生成 4 字节，但不应据此定论。

### 3.3 语义名可疑但类归属成立的成员

- `FightItem::ClearModelFlag`（0x538260，`pal3/src/Role/Actor.cpp:1893`）：A 级归属证据；体清 name/ModelID/ImageID/desc/type/rolevalue 等并重置 `this[1]` 的 id/name，返回 this；被 200×808 字节 ArraySort 调用。**类归属成立（FightItem 布局与 body 一致），但方法名“ClearModelFlag”不等于“整体重置记录”语义**，是 `initializer_name_suspect`。
- `ArcSceneObject::InitFromConfig`（0x5254c0，`pal3/src/Misc/JusticeBookUI.cpp:95`、`pal3/src/Misc/SkillUI.cpp:81`）：annotation 归属存在；体初始化 name/ctype/rect/param、task/subobj 并返回 this，不读取配置；被 2×800 字节 ArraySort 调用。**名字可疑**，类似记录初始化器。
- `CCBRoleState::CCBRoleState_Func`（0x502000，`pal3/src/Combat/CCBRoleState.cpp:10034` 等 4 处）：A 级、体访问 `this->m_nSelectedTarget/m_nSelectedItem/m_aSkillResultSlots/m_selcolor` 等，**类归属是真正的成员**，但名尾 `_Func` 是命名铁律下应复查的非语义/模板尾缀，列 `name_suffix_suspect`。

这些名字问题与“该用什么 C++ 表达式取地址”可以分离：它们仍然是 true member，当前可用 `_PmfToInt`（需按目标地址验证），但第二阶段应另开命名审计，不应借 PMF 修复强行改名。

### 3.4 多继承边界样本

`CEffSParticle::Attach`（`pal3/src/Effect/CEffSParticle.cpp:354`）与 `CEffShock::UpdateSegment`（`pal3/src/Effect/CEffShock.cpp:632`）：

- annotation 显示二者都是多继承：`CEffSParticle` bases `[CEffObj, CTaskTpl_tagEffTaskParam_CEffSParticle]`；`CEffShock` bases `[CEffObj, CTaskTpl_tagEffTaskParam_CEffShock]`。多继承成员函数指针在 MSVC6 为 **8 字节**（含 this 调整量）。
- 但二进制调用点只把 **4 字节代码地址** push 进参数：0x4d539b `mov eax,0x4d53e0` 后 push eax；0x4d452b 同理 `mov eax,0x4d4570` 后 push eax。随后分别调用 `0x4d56b0` / `0x4d4b50`。
- 因此这里绝不能用“直接传 8 字节 PMF”的方式；必须经 `_PmfToInt` 取低 4 字节。第二 critic 复核确认**调用点只传 4 字节代码地址、无第二调整量、低 4 字节=代码 VA 成立**；但 PDB 同名条目地址不同且 annotation 为 unverified/sig_model 与 sig_note 不一致，**函数名/签名/归属未证实**（见 §10.0）。阶段 A 仅按“地址取位/显式站点”安全处理（当前实现保守 fail-closed、不生成 `_PmfToInt`），不能宣称归属已证实；仍需核对调用方 ECX/对象指针是否指向正确子对象。

---

## 4. `CCBSystem::PassCmdToThread`：全量 11 个调用点（含 2 个非 TODO 站点）

任务要求“不能只按已有 TODO 9 处分组”。独立二进制扫描确认：

- `0x514fe0`（1 参，`bool __thiscall CCBSystem::PassCmdToThread(int)`）：8 个调用点。
- `0x515200`（2 参，`bool __thiscall CCBSystem::PassCmdToThread(int, tagCmdData *)`）：3 个调用点。
- `0x515200` 还有 `CCBSystem.cpp:2968` 的 `cmp ecx,0x515200`（PMF 身份比较，不是调用），故**不计入 11**。

| # | 文件:行 | 调用者函数 | 指令 VA | 目标地址 | 当前源码形 | 正确形 |
|---:|---|---|---|---|---|---|
| 1 | `pal3/src/Combat/CCBAI.cpp:1298` | `0x004d9130` | `0x004d915e` | `0x00515200` | 已有 `_PmfToInt`，2 参 cast（case 0x106） | **保持 2 参** |
| 2 | `pal3/src/Combat/CCBAI.cpp:1307` | `0x004d9130` | `0x004d92fb` | `0x00514fe0` | 已有 `_PmfToInt`，**错用 2 参 cast**（case 0x10B） | **改为 1 参 cast** |
| 3 | `pal3/src/Combat/CCBAI.cpp:2069` | `0x004da4f0` | `0x004da5d1` | `0x00514fe0` | TODO，当前 2 参 cast | 1 参 |
| 4 | `pal3/src/Combat/CCBAI.cpp:2114` | `0x004da640` | `0x004da731` | `0x00514fe0` | TODO，当前 2 参 cast | 1 参 |
| 5 | `pal3/src/Combat/CCBAI.cpp:2170` | `0x004da770` | `0x004da89b` | `0x00514fe0` | TODO，当前 2 参 cast | 1 参 |
| 6 | `pal3/src/Combat/CCBAI.cpp:2217` | `0x004da900` | `0x004da9fa` | `0x00514fe0` | TODO，当前 2 参 cast | 1 参 |
| 7 | `pal3/src/Combat/CCBAI.cpp:2362` | `0x004daca0` | `0x004dad74` | `0x00514fe0` | TODO，当前 2 参 cast | 1 参 |
| 8 | `pal3/src/Combat/CCBAI.cpp:2494` | `0x004db030` | `0x004db101` | `0x00514fe0` | TODO，当前 2 参 cast | 1 参 |
| 9 | `pal3/src/Combat/CCBSystem.cpp:2144` | `0x00513840` | `0x00513d02` | `0x00514fe0` | TODO，当前 2 参 cast（case 262） | 1 参 |
| 10 | `pal3/src/Combat/CCBSystem.cpp:2159` | `0x00513840` | `0x00513d9f` | `0x00515200` | TODO，当前 2 参 cast（case 267） | 2 参 |
| 11 | `pal3/src/Combat/CCBRoleState.cpp:6482` | `0x004f1fa0` | `0x004f20e8` | `0x00515200` | TODO，当前 2 参 cast | 2 参 |

**正确表达式示例：**

```cpp
// 1 参重载
_PmfToInt((bool (__thiscall CCBSystem::*)(int))&CCBSystem::PassCmdToThread)

// 2 参重载
_PmfToInt((bool (__thiscall CCBSystem::*)(int, tagCmdData *))&CCBSystem::PassCmdToThread)
```

> 表中“当前源码形”的“2 参 cast”是 **TODO 注释里的文本**（由 stage5/`_fix_581` 对注释二次改写而来），不是可执行表达式；实际可执行代码仍是 `0`。这也是为什么 9 个 TODO 注释全部显示 2 参 cast，而其中 7 个调用点正确重载是 1 参；不能据注释盲信重载。

**:1307 的修复（必须明确）：** 现有代码是“2 参 cast”，但二进制在 `0x4d92fb` 取的是 `0x514fe0`（1 参重载），因此必须改为 1 参 cast；不能因为源码上两处看起来都是 `_PmfToInt(...)` 就保持不动。`stage5_fixup.py` 的 `_fix_581_overload_and_fnptr`（精确行为见 `stage5_fixup.py:5934`）只把**裸形** `_PmfToInt(&CCBSystem::PassCmdToThread)` 替换成 2 参 cast；它不会识别 1 参/2 参站点。若 resolver 对 7 个 TODO 1 参站点产出裸形，就会被它改错；已有 :1307 因为本来就是显式 2 参 cast 不匹配该替换，但同样的错误仍需单独修正。修复阶段应改成逐站点/逐目标地址解析。

**另：** 0x514fe0 的 PDB 修饰名显示 `AAE`（private），但生成头 `pal3/src/Combat/CCBSystem.h:156-157` 将两个重载声明在 public 段；第二阶段若改访问级别，必须同步处理调用点可见性，否则会出现 C2248/C2309 新错误。当前不改。

---

## 5. 每个类别：“正确类型/归属标注能否解决”

> 下表假设**代码生成器已经保留/发出真实的 PMF 表达式**。当前 stage3/stage5 会把表达式变成字面量 `0`（并把 `_PmfToInt` 写进注释），所以仅改 annotation 不能消除这 246 个 `0`；必须同时修 stage3/stage5 的表达式传递。下表的“能”指消除目标归属/重载解析歧义，不是指在当前生成器下自动生效。

| 类别 | 用正确类型/归属后能否消除解析歧义 | 是否仍必须 union 位转换 | 建议表达式 | 备注 |
|---|---|---|---|---|
| true non-static member，单继承/无基类（106 目标） | **能消除“目标解析”问题，但不能解决 C++ 语法/ABI 转换** | **是**：PMF 是 4 字节，C++ 不允许标准地直接转 `int`；MSVC6 需 `_PmfToInt` | `_PmfToInt(&Class::Method)`；唯一名的非重载无需显式 cast | 若目标是 virtual，则 PMF 可能编码 vtable 槽而非代码 VA（本批目标 vtable 命中=0） |
| true non-static member，多继承（2 目标） | 能解决归属，但**不能**改成直接传 8 字节 PMF | **是，且必须只取低 4 字节**；同时确认低 4 字节=代码 VA、无 this 调整丢失 | `_PmfToInt(&CEffSParticle::Attach)` / `_PmfToInt(&CEffShock::UpdateSegment)` + 逐目标验证 | 不可用 `static_cast<int>(&...)` 替代；不可传 8 字节 |
| overloaded（PassCmd，1 目标/9 TODO+2 已有） | 能，但**必须逐站点选择重载**；仅靠名字/统一 cast 不行 | 是 | 见第 4 节 1 参/2 参表达式 | 需要站点表或基于二进制目标地址的 resolver |
| ctor/dtor/excluded（exception，1 目标/2 处） | **不能**：真实构造器不能取地址；但本目标实测不是构造器，故应先纠正归属 | 归属修正后，若变成 free helper 则**可能不需要**；若变成成员则仍需 | 先识别为 12 字节初始化器；暂不写表达式 | 禁止 `_PmfToInt(&exception::exception)` |
| misattributed/misnamed（ClearRoleState、RenderTarget::Init，2 目标/3 处） | **不能**只靠“正确类型”解决；先纠正 owner，再谈转换 | 纠正后按实际 owner：member 用 `_PmfToInt`；free helper 直接取地址 | 不得直接沿用当前 `&Class::Method` | 当前可编译但语义错误 |
| unresolved/unknown（0 目标） | n/a | n/a | n/a | 本口径下没有解析缺口；归属存疑项见上 |

**不要设计“一律统一替换”：** 统一替换只能处理单继承/非重载的 106 目标；对 exception 会生成非法 `&exception::exception`，对 PassCmd 需要重载信息，对 ClearRoleState/RenderTarget::Init 会固化错误归属，对 MI 需要确认调整量。

**为何不把调用点参数类型改成 PMF 类型：** 这些调用点的二进制只传 4 字节代码地址（如 `push 0x5220e0`、`push imm`）。把调用点/参数注解改成成员函数指针会使 C++ 生成 8 字节（单继承 4 字节但语义/重载转换复杂；多继承 8 字节），在 ctor/overload 处还会触发取地址错误。因此最小方案是继续用 4 字节 int 接口 + `_PmfToInt` 取位，显式 PMF 签名只用于消除重载歧义。

---

## 6. 最小可验证实验方案（只给方案，本阶段未执行编译实验）

> 前提：任何编译实验只在独立 worktree 内使用临时单文件/对象，不改生产生成器、annotation；不跑完整 loop/apply/export/codegen。若 lead 批准，可先做“单 TU 编译 + 对象反汇编”，不动 IDB。

### 6.1 `CCBStageRole` 构造器：验证 `push 0x5220e0` 与 relocation

1. 从当前生成源取 `pal3/src/Combat/CCBStageRole.cpp` 的构造器片段（或最小化 TU），确认包含 `globals.h` 的 `_PmfToInt` 与 `CCBStage`/`CCBStageRole` 声明；保持原生成头 include 路径。
2. 把构造器调用从 `0 /* TODO ... */` 改为（仅实验文件）：
   ```cpp
   _PmfToInt(&CCBStage::ClearRoleState)
   ```
   或待归属修正后改用正确 helper 表达式。
3. 用 MSVC6 的单文件编译包装（`tools/wine_cl.sh`，`/nologo /c /O2 /Ob2 /Oi /Ot /Oy`，include 路径按 `pipeline/probe_compile.py` 的现行方式）生成 `.obj`；不要链接整个程序。
4. 对 `.obj` 执行 `objdump -dr`（或 `ndisasm` + relocation 表解析），检查：
   - 构造器内出现 `68 E0 20 52 00`（`push 0x5220e0`）或等价的 `B8 E0 20 52 00` + `push eax`，且该常量位于 ArraySort 参数序列中；
   - relocation 目标指向 `?ClearRoleState@CCBStage@@...`（实际 mangled 名以生成头为准），linker 重定位后地址应为 `0x5220e0`；
   - `ArraySort` 调用仍为 callback/count/stride/base 四参数，不被误写成 PMF 8 字节参数。
5. **归属验证不能只看字节**：同时做：
   - 对 `0x5220e0` 的全部 exe 引用（0x522071、0x538957）确认无 direct call/无 vtable；
   - 对生成目标函数的 body 做 `.text` 字节比对，确认只依赖 `this` 字节指针、不访问 CCBStage 成员；
   - 在报告/建议中把这个实验标记为“字节兼容性证明”，不是归属证明。

### 6.2 目标函数归属与符号检查

- 对每个实验目标，从 `.obj` 提取函数符号（`nm`/`objdump -t`）与 `.text` 字节，核对：
  - 符号所属类/命名空间与 intent 一致；
  - 目标函数是否为 COMDAT、是否被 `/Gy` 裁剪、是否被 ICF 折叠；
  - 类的 `sizeof`/PMF size（`sizeof(bool (__thiscall Class::*)(int))`）在 MSVC6 下为 4（单继承/无基类）或 8（MI）。
- 对 MI 样本额外确认目标函数在 `.obj` 中是否以代码符号存在，以及调用点取到的是代码地址而非 vtable 槽。

### 6.3 边界样本验收

| 样本 | 实验表达式 | 验收 |
|---|---|---|
| `exception::exception` | 负向：`_PmfToInt(&exception::exception)` | 预期编译失败（构造器不能取地址/类未声明）；不得“修”成可编译表达式。正向需在归属纠正后以 12 字节 helper 形式测试；保存失败诊断作为证据 |
| `RenderTarget::Init` | 当前注解表达式 | `.obj` 中若生成 `0x486ce0` 仅证明字节可拟合；报告必须同时记录对照：调用方是 99×12 字节数组、函数体是 12 字节初始化器，归属未成立 |
| `CEffSParticle::Attach` | `_PmfToInt(&CEffSParticle::Attach)` | 调用点只出现 4 字节 `0x4d53e0`，无第二 dword 调整量；检查使用点 0x4d539b 附近的参数顺序；核对目标体是否可接受调用方 ECX |
| `CEffShock::UpdateSegment` | `_PmfToInt(&CEffShock::UpdateSegment)` | 同上，目标 `0x4d4570`，使用点 0x4d452b |
| `PassCmdToThread` | 1 参/2 参分别编译 | :1307 产生 `0x514fe0`，:1298 产生 `0x515200`；其余 9 TODO 逐站点对照第 4 节表；`0x515200` 的 `cmp`（CCBSystem.cpp:2968）保持比较语义不变 |
| 普通单继承目标（如 `CCBStage::ProcFiveLienupFadeIn`） | `_PmfToInt(&CCBStage::ProcFiveLienupFadeIn)` | 目标常量 `0x4fe550`；确认非 virtual、PMF 4 字节、无额外栈参数 |

### 6.4 实验产物

- 临时 `.obj`、反汇编、relocation 记录保存在临时目录，不提交；
- 只把实验**方法、命令、预期/实际结果**写回报告/后续 commit 说明；若后续执行通过，再进入生产修复审批。

---

## 7. MSVC6 下 `_PmfToInt` 的已知限制

定义（`pal3/src/globals.h:2654` 起）：模板接收任意 `_PmfT`，放入 `union { _PmfT _q; unsigned long _u; }`，返回 `unsigned long`（只取前 4 字节）。结论与限制：

1. **只取低 4 字节**：单继承/无基类且非虚的 PMF 为 4 字节，OK；多继承 PMF 通常 8 字节，返回丢了 this 调整量。对 MI 目标只有在调用点本来就只传代码 VA、且被调函数不依赖调整量时才可能正确（见第 3.4 节待复核）。
2. **virtual 成员函数**：取 `&Class::VirtualMethod` 得到的 PMF 可能是 vtable 槽索引/调整量，不是可直接调用的代码 VA；`_PmfToInt` 会取到槽值而非函数地址。本批目标 vtable 命中 0，但不能把该结论泛化到未来。
3. **构造器/析构器**：C++ 不允许取构造器/析构器地址；`_PmfToInt(&Class::Ctor)` 无法编译。异常类/排除类也不会出现在生成头中。
4. **重载必须显式签名 cast**：`_PmfToInt(&CCBSystem::PassCmdToThread)` 无法区分 1 参/2 参；必须 `_PmfToInt((bool (__thiscall CCBSystem::*)(int))&...)`。C-style cast 在 MSVC6 可用，但签名要精确匹配返回/调用约定/参数。
5. **访问控制**：若目标成员在类中为 private/protected，类外取 `&Class::Member` 编译失败。`PassCmdToThread` 的 PDB 名显示 private，但生成头目前放在 public；若第二阶段按 PDB 改访问级别，需要同步调整调用点/friend，否则会产生新错误。
6. **类必须可见/完整**：目标类只有前向声明时不能取 PMF 地址；生成头/重载声明必须被包含。
7. **返回整数而非指针**：遇到 `void **`/`int *` 参数时需要显式转换（现有站点 `v4 = (void **)_PmfToInt(...)`），否则 MSVC6 可能报指针/整数转换警告或错误。不要为了方便把 `_PmfToInt` 改成返回 `void*`（会掩盖多继承/类型语义）。
8. **free/static 函数**：`&FreeFunc` 是普通函数指针，不是 PMF；`_PmfToInt` 虽也能取4字节，但应优先直接取地址，减少非标准转换。若归属纠正后确认是 free thiscall helper，不要继续套 PMF 语义。
9. **union 类型双关是 MSVC6/实现定义行为**：非标准 C++，但这是本项目的 MSVC6 字节匹配工具，可以接受；需保证目标 ABI 是 MSVC6、PMF 布局符合预期。
10. **不要把它当“万能 4 字节提取器”**：PMF 指针为 0、纯虚、调整 thunk、多继承等都会改变表示；必须逐目标确认。

---

## 8. 对 stage3 / stage5 的诊断与建议的最小修复

（本阶段不改生产代码，只列建议；以下位置基于 worktree 当前 `cdca514f2`。）

### 8.1 病灶层

- **stage3 `_fix_mfp`（`pipeline/gen/stages/stage3_cleanup.py:2317` 起）**：
  - 它只从“方法名尾部 `_HEX`”恢复地址，否则写 `0 /* TODO: (int)Class::Method */`。
  - 命名铁律明确禁止 hex 后缀名，因此绝大多数目标必然落 TODO；更糟的是，在 stage3 就已经把原表达式（`(int)Class::Method` / 可能带 `&`）丢掉，stage5 失去上下文。
  - 正确方向：**stage3 不应拥有 PMF 语义**；保留原始表达式或输出结构化占位（附目标符号，不写 0），由 stage5 的统一 resolver 决定重载/归属/最后的 `_PmfToInt`。不能靠维护 `_HEX` 名单来补。
- **stage5 `_fix_line_pmf_int_cast`（`pipeline/gen/stages/stage5_fixup.py:1806` 起）**：
  - 只按 `(int)/(unsigned long)/... + Class::Member` 文本模式替换，**不区分代码/注释**。由代码与最终输出对照推断，当前 246 处的 `_PmfToInt` 文本正是它匹配 stage3 留下的注释文本 `(int)Class::Method`、把注释改写成 `_PmfToInt(...)` 后的结果；**可执行代码仍是 `0`**。它没有把 `0` 变成任何表达式。
  - 应该先把注释/字符串与代码分开，或只在 token/语法层处理；并且必须由真实表达式触发，而不是注释文本。
  - 目前无法知道 overload：`PassCmdToThread` 需要按目标站点选择1参/2参，不能只看名字。
- **stage5 `_fix_581_overload_and_fnptr`（`pipeline/gen/stages/stage5_fixup.py:5934` 起）**：
  - 精确行为：若代码含**裸形** `_PmfToInt(&CCBSystem::PassCmdToThread)`，就替换成 2 参 cast；它不看调用点、不看二进制目标地址，且同样作用于注释文本（当前 9 个 TODO 注释因此显示 2 参 cast）。若 resolver 给 7 个 TODO 1 参站点产出裸形，会被它统一改错。已有 :1307 是显式 2 参 cast（不匹配该文本替换），但二进制要求 1 参，必须单独改。
  - **这是当前最直接、必须优先处理的错误点**：应改成逐站点/目标地址解析，或先移除这个全局二次改写，交给统一 resolver。
- **`_PMF_HELPER`（`stage5_fixup.py:1711`）**：是 dead copy；实际 helper 由 `emit_headers` 写入 `globals.h`。不要误以为改它就会影响生成头。

### 8.2 建议的最小修复（分阶段，先不执行）

**阶段 A（先做，最小、不碰归属）：**
1. 修复 `_fix_581` 的全局 2 参改写：改为按调用点/目标地址选择重载；至少先把 11 站点表纳入测试用例（含 :1298/:1307 已有站点），确保 :1307 改为1参、:1298 保持2参。
2. stage5 `_fix_line_pmf_int_cast` 增加注释/字符串隔离，避免改写注释里的 `(int)`。
3. 为 11 个 PassCmd 站点加字面量/对象级回归测试（先静态检查生成源，再做单文件编译）。

**阶段 B（归属修正，需第二 critic）：**
1. 对 `CCBStage::ClearRoleState`、`exception::exception`、`RenderTarget::Init` 做归属复核，先移出错误的类/构造器身份；确定是“记录初始化器/free thiscall helper”还是某个真实记录类型的成员后，再决定是否使用 `_PmfToInt`。
2. `CCBStage::ClearRoleState` 的 48 字节记录类型需要结合 CCBStageRole 的 5×4 布局和 Actor 的 4×48 局部区确认；无法确认时按行为语义命名 free helper，不猜类名。
3. 通过后，对 106 个单继承目标统一使用 `_PmfToInt(&Class::Method)`（保留重载 cast 规则）；对 MI 2 目标单独验证低4字节；对 `FightItem::ClearModelFlag` / `ArcSceneObject::InitFromConfig` / `CCBRoleState::CCBRoleState_Func` 另开命名审计。
4. stage3 不再把 PMF 表达式变成 0；保留原始符号/带结构化标记，交给 stage5 统一 resolver；resolver 的 class/owner/overload 数据必须经 `pipeline/gen/annotation_view.py` 读取，并 fail-closed（不能静默回退写0）。

### 8.3 不要做的

- 不要“把 246 处全部包上 `_PmfToInt`”或全部改成相同签名。
- 不要用 `(int)&Class::Method` 直接取成员函数地址（MSVC6 C2440）。
- 不要为了通过编译把 `exception::exception` 改成某个假构造器/假类。
- 不要未经证据把 0x5220e0 改名为另一个猜测类名。
- 不要改生产生成器/annotations/IDB，直到 lead 审议并指定第二阶段。

---

## 9. 与 `pmf-codegen-critic` 的差异及裁决

| 主题 | critic 结论 | 本轮独立核验 | 裁决 |
|---|---|---|---|
| stage3 `_fix_mfp` | 不能按 `_HEX` 猜地址/静默写0；反对“只改 fallback 为通用 `_PmfToInt` 覆盖246处” | 代码实读一致：末尾 `_HEX` 才恢复，否则写0；命名铁律禁 hex | **同意**；stage3 不应拥有 PMF 语义，保留原符号交 stage5 统一 resolver |
| `exception::exception` | 2处，生成侧无声明，原版 push 0x408930；函数体12字节重置回调非 C++ ctor，`&ctor` 非法 | 独立确认 17字节 `[eax]=0xFFFF,[+4]=0,[+8]=0`；2处 push refs；非 ctor；同 PDB 名地址不同 | **同意并可补充**：这是 12 字节记录初始化器，标注/归属应降级 |
| `PassCmdToThread` | 9处 TODO + 2处已有，原版 1参7/2参2；`_fix_581` 会把裸形统一改2参，1参站点会被改错 | 独立确认全量 11 调用点：1参8/2参3；:1307 当前源码2参 cast 但二进制是 1参；`_fix_581` 只匹配裸形，不会改已有显式 cast | **同意并扩展**：不只是9 TODO，必须按11站点表修；:1307 明改1参；修复 resolver 时不能依赖 `_fix_581` 的全局替换 |
| `_fix_572` | `(void (__thiscall *)(void *))` cast 错误且默认关闭 | 本轮未展开验证；不将其作为本报告结论 | **记录为待复核**；保持默认关闭，不纳入本阶段修复 |
| 其余235处 | 可作唯一非构造/非重载目标走 generic helper，需编译对象验收 | 按注解/扫描，除 PassCmd/exception 外为 106 个单继承 + 2 个 MI 目标（230/2 次出现）；其中 `CCBStage::ClearRoleState`、`RenderTarget::Init` 归属存疑需排除 | **部分同意**：单继承唯一成员可用 generic `_PmfToInt`；不能覆盖 3 个归属存疑目标（含 exception）；MI 需单独验低4字节 |
| CEffSParticle::Attach / CEffShock::UpdateSegment | MI 8字节 PMF 取前4字节；单4字节 imm+dir32 | 独立确认引用点0x4d539b/0x4d452b；调用点 `mov eax,imm; push eax`；现有生成物为4字节 | **同意**；但保留“低4字节是否代码VA/无调整量”的第二 critic 验收 |
| `_fix_line_pmf_int_cast` | 会匹配注释里的 `(int)` | 代码实读确认正则无注释隔离；只要文本匹配就替换 | **同意**；需语法/注释隔离 |
| stage3 不拥有 PMF 语义 | 建议 stage3 保留原表达式交 stage5 统一 resolver（经 `annotation_view`、fail-closed） | 架构上合理；当前 stage3 写0导致 stage5 无上下文 | **同意作为第二阶段方向** |
| `_PMF_HELPER` | stage5 里是 dead copy，实际由 `emit_headers` 写 `globals.h` | 本轮未追 emit_headers，但 helper 确实在生成 `pal3/src/globals.h` 可见；按 critic 记录 | **记录，不作为本次修改点** |

---

## 10. 未解决 / 需第二 critic 复核的点

### 10.0 第二 critic 复核结果（2026-12-20；仅报告收敛，不修改 annotation）

- **0x5220e0 / `CCBStage::ClearRoleState` → `attribution_unsupported`。** 只清 48 字节并返回 ECX；除 `CCBStageRole::CCBStageRole` 与 `Actor::LoadActorModel` 两处 ArraySort 外无引用；不在 vtable、无直接 call。不得在测试/验收里把它当正常样本，也不得默认生成 `_PmfToInt(&CCBStage::ClearRoleState)`；阶段 A 只能安全保留/显式报错，不改归属。
- **0x408930 / `exception::exception` → `attribution_unsupported`。** 12 字节记录初始化器，不是 C++ 构造器；不得生成 `&exception::exception`。
- **0x486ce0 / `RenderTarget::Init` → `attribution_unsupported`。** 12 字节记录初始化器，不是 `RenderTarget::Init`；不得生成 `&RenderTarget::Init`。
- **`CEffSParticle::Attach` / `CEffShock::UpdateSegment`：地址取位成立，名称/签名/归属未证实。** 调用点只传 4 字节代码地址、无第二调整量，低 4 字节=代码 VA 成立；但 PDB 同名条目地址不同、annotation unverified、sig_model 与 sig_note 不一致。阶段 A 实现保守 fail-closed（不生成 `_PmfToInt`），待显式站点/归属确认后再按“地址取位/显式站点”处理；不能宣称归属已证实。
- **PassCmdToThread 11 站点映射全部确认**（1 参 8 / 2 参 3；0x515ad8 是 cmp 不计；`CCBAI.cpp:1307` 必须改 1 参）。验收不应使用旧 mangled 符号作为归属通过依据；应断言地址/重定位与 resolver 分类。

1. **0x5220e0 的真实 owner/记录类型未定。** 48 字节记录的类型名、是否属于 `CCBStageRole`/`Actor` 内部子结构、正确自由 helper 名都未确定；报告只证明“不是 CCBStage::ClearRoleState 的充分证据”，不建议未经证据直接改名。
2. **0x408930、0x486ce0 的 12 字节记录类型未定。** 只知道它们是 ArraySort 的12字节初始化回调（0x408930 首 dword=0xFFFF，0x486ce0 先清后=0xFFFF）；不能仅凭 `exception`/`RenderTarget` 注解命名。
3. **MI 目标低4字节语义**：需要确认 `CEffSParticle::Attach`/`CEffShock::UpdateSegment` 的 this 调整是否为0、调用方 ECX 是否指向正确子对象；现有反汇编只证明 `mov eax,imm; push eax`。
4. **0x486ce0 的 99×12 槽位对象类型** `p_m_nScaleY` 的真实结构未定；`RenderTarget::Init` 只是 unverified 名称。
5. **stage5 `_fix_572`** 未展开验证，仍待复核。
6. **`_fix_581` 的完整影响面**：除已知 11 站点外，是否还有其它 `PassCmdToThread` 文本/未来重载需全局扫描；建议第二阶段以“目标地址表”而不是文本名单来驱动。
7. **11 站点表中的行号会随修复漂移**：JSON 记录本轮快照（2026-12-20），修复后需重新生成/更新；不要把它当长期稳定行号。
8. **访问控制**：`PassCmdToThread` 的 PDB 私有性与生成头 public 声明不一致；是否属于 annotation 修正范围、是否影响调用点可见性，待 lead 决定。

---

## 11. 复现方式与产物

在 worktree 根目录运行（本 worktree 的 `pal3/src` 是 gitignored、默认不存在；扫描时用 `--src` 指向主库生成源，或用任一具有同布局生成源的根）：

```bash
# <main-repo> 为含生成源/反编译 JSON 的主检出
python3 tools/audit_pmf_todo.py \
  --root . \
  --src <main-repo>/pal3/src \
  --decomp <main-repo>/asm/pal3/decomp \
  --out-json data/status/pmf_todo_audit.json
```

若当前根已有生成源（例如 bootstrap/已 probe 的 worktree），把 `--src` 换成 `pal3/src`、`--decomp` 换成 `asm/pal3/decomp` 即可。JSON 中保存的是语义仓库路径（`pal3/src/...` 等），不保存 worktree 绝对前缀。

- 脚本只读扫描生成源、`data/annotations`、`asm/pal3/decomp`（若存在）与 `original/PAL3.exe`。
- JSON 中：
  - `summary`：总量/分类计数/明确 cast 数/PassCmd 11站点统计，以及 `todo_executable_expression="0 (literal zero)"`、`todo_pmf_text_location="inside /* TODO: ... */ comment only"`；
  - `targets`：112 目标（class/method/addresses/occurrences/annotation/binary refs/vtable）/分类/备注；
  - `occurrences`：246 站点（文件、行号、目标、上下文片段、是否显式 cast）；
  - `special_cases.CCBSystem::PassCmdToThread.sites`：11 站点全表（含 caller/site VA/target/current/correct/status）。
- 路径均为仓库相对路径（`pal3/src/...`、`data/...`、`original/PAL3.exe`），因此可在其它 worktree 复现；实际 `--src` 可指向主库生成源。

**阶段 A 实施补充（2026-12-20）：** stage3 已改为保留非 hex 的 `(int)Class::Method`（hex 分支仅 legacy，本轮 0 命中）；stage5 已加入基于 annotation 元数据的 fail-closed 分类器（`attribution_unsupported`/unknown/MI/ctor 不生成 `_PmfToInt`）、注释/字符串隔离、以及 PassCmdToThread 逐站点表解析（`_fix_581` 按 `(cls,method)` 与源码顺序映射，数量/未知站点 fail-closed；`CCBAI.cpp:1307` 为 1 参）。新增/更新单测见 `tests/test_pmf_stage_a.py` 与 `pipeline/gen/test_pmf_cast.py`。阶段 A 未修改生产 annotation/IDB，未跑完整 loop/apply/export/codegen。

**阶段 B 实施补充（2026-12-20）：** 三个 attribution_unsupported 目标已从旧 owner methods 迁移到 `functions.json` 的自由 thiscall helper（`0x005220e0`→`ZeroRecord48`、`0x00408930`→`InitSentinelRecord12`、`0x00486ce0`→`ClearThenInitSentinelRecord12`；均带 `free_helper_confirmed`、行为语义 `name_note` 与 A 级证据，旧类 methods 条目已删除）。stage5 对旧限定名逐符号映射到新 free helper（输出 `(int)&<helper>`），对 MI 两目标 `CEffSParticle::Attach`/`CEffShock::UpdateSegment` 仅按已确认的低 4 字节代码地址契约走 `_PmfToInt`；Unknown/NoSuchMethod 仍 fail-closed。定向测试（本 worktree `tests/test_pmf_stage_a.py` 等 7 个测试文件）56 passed；`pipeline/check_annotations.py` 在缺 `asm/pal3/ida_structs.json` 的 worktree 上仍报既有环境错误，未产生与本次迁移相关的 annotation 错误。**未跑 apply/export/codegen**，因此新 helper 名在 IDB/decomp/生成头中的实际发射及编译/字节匹配未在本 worktree 验证；该验证需下一次主库权威 loop 完成。本 JSON 仍为阶段 A 快照（旧目标名），阶段 B 迁移以本段及 `functions.json` 为准。

**审计阶段未做：** 阶段 A 审计未跑编译实验、未改生产 annotation/IDB；审计阶段只提交审计脚本、报告与 JSON 产物。

---

## 附录 A：112 个唯一目标及主分类（全量）

> 目标表按主分类分组、组内按出现次数降序。完整文件/行号/上下文见 `data/status/pmf_todo_audit.json` 的 `occurrences`。


### A. misattributed / misnamed（2 目标 / 3 出现）

| 目标 | 次数 | 地址 | 注解证据 | 备注 |
|---|---:|---|---|---|
| `CCBStage::ClearRoleState` | 2 | 0x005220e0 | unverified | attribution_unsupported |
| `RenderTarget::Init` | 1 | 0x00486ce0 | unverified | attribution_unsupported |

### B. ctor / dtor / excluded（1 目标 / 2 出现）

| 目标 | 次数 | 地址 | 注解证据 | 备注 |
|---|---:|---|---|---|
| `exception::exception` | 2 | 0x00408930 | unverified | attribution_unsupported |

### C. overloaded / ambiguous（1 目标 / 9 出现）

| 目标 | 次数 | 地址 | 注解证据 | 备注 |
|---|---:|---|---|---|
| `CCBSystem::PassCmdToThread` | 9 | 0x00514fe0, 0x00515200 | unverified | overload_sites_verified |

### D. true non-static member — 多继承（2 目标 / 2 出现）

| 目标 | 次数 | 地址 | 注解证据 | 备注 |
|---|---:|---|---|---|
| `CEffSParticle::Attach` | 1 | 0x004d53e0 | unverified | address_low4_verified_attribution_unverified |
| `CEffShock::UpdateSegment` | 1 | 0x004d4570 | unverified | address_low4_verified_attribution_unverified |

### E. true non-static member — 单继承/无基类（106 目标 / 230 出现）

| 目标 | 次数 | 地址 | 注解证据 | 备注 |
|---|---:|---|---|---|
| `CCBStage::ProcFiveLienupFadeIn` | 16 | 0x004fe550 | unverified |  |
| `CCBStage::ProcFiveLienupFadeOut` | 16 | 0x004fe600 | unverified |  |
| `CCBRoleState::InitCombatDialog` | 9 | 0x004dc7a0 | unverified |  |
| `CCBSystem::GetSameThreadNum` | 9 | 0x00514870 | unverified |  |
| `CCBStage::ProcessCommand` | 8 | 0x0050e0d0 | unverified |  |
| `CCBStage::ProcMagic` | 7 | 0x0050c970 | unverified |  |
| `CCBSystem::GetThreadIndex` | 7 | 0x00514d60 | unverified |  |
| `CCBStage::ProcTurnToRole` | 6 | 0x0050bcd0 | unverified |  |
| `CCBStage::ClearRoleAllTask` | 5 | 0x004fd880 | unverified |  |
| `CCBRoleState::CCBRoleState_Func` | 4 | 0x00502000 | A | name_suffix_suspect |
| `CCBRoleState::DispatchCombatAction` | 4 | 0x004dee80 | unverified |  |
| `CCBRoleState::HandleMagicMenu` | 4 | 0x004dcf80 | unverified |  |
| `CCBRoleState::HandleTargetMenu` | 4 | 0x004dd300 | unverified |  |
| `CCBStage::GetRoleTaskNum` | 4 | 0x004fdb10 | unverified |  |
| `CCBStage::ProcShowItemName` | 4 | 0x004ff1b0 | unverified |  |
| `CCBStage::SelectRole` | 4 | 0x004fdd90 | unverified |  |
| `CCBRoleState::FormatItemResultText` | 3 | 0x00502950 | unverified |  |
| `CCBRoleState::HandleItemMenu` | 3 | 0x004dcd00 | unverified |  |
| `CCBRoleState::InitSelectionUI` | 3 | 0x004de8c0 | unverified |  |
| `CCBRoleState::StartLineupPhase` | 3 | 0x004dd650 | unverified |  |
| `CCBStage::ProcUseRecoverItem` | 3 | 0x0050cde0 | unverified |  |
| `CCBStage::ProcessRoleEffect` | 3 | 0x005024d0 | unverified |  |
| `CCBSystem::AddThread` | 3 | 0x00514220 | unverified |  |
| `ArcSceneObject::InitFromConfig` | 2 | 0x005254c0 | unverified | initializer_name_suspect |
| `CCBRoleState::CalcTurnDelay` | 2 | 0x005020d0 | unverified |  |
| `CCBRoleState::EndRoundTasks` | 2 | 0x004ddc90 | unverified |  |
| `CCBRoleState::FadeMusicIn` | 2 | 0x005021c0 | unverified |  |
| `CCBRoleState::FadeMusicOut` | 2 | 0x00502300 | unverified |  |
| `CCBRoleState::FormatAttackResultText` | 2 | 0x005027e0 | unverified |  |
| `CCBRoleState::GetCombatDialogEntry` | 2 | 0x00502430 | unverified |  |
| `CCBStage::HandleKeyFriend` | 2 | 0x004fee60 | A |  |
| `CCBStage::IsSubTaskValid` | 2 | 0x004fd1a0 | A |  |
| `CCBStage::ProcTaskSlot` | 2 | 0x004ff560 | unverified |  |
| `CCBStage::ProcWait` | 2 | 0x004fdfc0 | unverified |  |
| `CCBStage::StartSubTask` | 2 | 0x004fce00 | A |  |
| `CCBSystem::CheckBattleEnd` | 2 | 0x00513840 | unverified |  |
| `CCBSystem::EndBattle` | 2 | 0x00500170 | unverified |  |
| `CCBSystem::IsRoleWaitForFlee` | 2 | 0x00513fd0 | A |  |
| `CCBCamControl::ProcessCamMove` | 1 | 0x004ff360 | unverified |  |
| `CCBRoleState::ExecuteCombatCommand` | 1 | 0x004df2f0 | unverified |  |
| `CCBRoleState::FormatMagicResultText` | 1 | 0x00502cc0 | unverified |  |
| `CCBRoleState::FormatSkillResultText` | 1 | 0x005025c0 | unverified |  |
| `CCBStage::AnimCallback_Attack` | 1 | 0x0050f080 | unverified |  |
| `CCBStage::AnimCallback_CastMagic` | 1 | 0x0050f410 | unverified |  |
| `CCBStage::AnimCallback_MoveTo` | 1 | 0x0050f590 | unverified |  |
| `CCBStage::AnimCallback_Throw` | 1 | 0x0050f310 | unverified |  |
| `CCBStage::AnimCallback_UseItem` | 1 | 0x0050f150 | unverified |  |
| `CCBStage::AnimCallback_WaitCmd` | 1 | 0x0050f4c0 | unverified |  |
| `CCBStage::CalcFacingAngle` | 1 | 0x0050e360 | unverified |  |
| `CCBStage::CheckAllDone` | 1 | 0x0050d440 | unverified |  |
| `CCBStage::CheckPushState` | 1 | 0x0050eda0 | unverified |  |
| `CCBStage::ClearTaskForRole` | 1 | 0x005009c0 | unverified |  |
| `CCBStage::ClearTaskForRoleAll` | 1 | 0x00500ad0 | unverified |  |
| `CCBStage::ClearTaskIfMatch` | 1 | 0x0050fa20 | unverified |  |
| `CCBStage::EndRoleAllTask` | 1 | 0x004fda10 | unverified |  |
| `CCBStage::ExecuteRoleTask` | 1 | 0x00500840 | unverified |  |
| `CCBStage::HandleKeyCtrl` | 1 | 0x004fece0 | unverified |  |
| `CCBStage::HasNormalAttackRole` | 1 | 0x004fd3d0 | A |  |
| `CCBStage::IsAllSubTaskFinished` | 1 | 0x004fcfb0 | A |  |
| `CCBStage::IsSubTaskFinished` | 1 | 0x004fce70 | A |  |
| `CCBStage::IsTaskValid` | 1 | 0x004fd0b0 | A |  |
| `CCBStage::OnMagicHit` | 1 | 0x0050f200 | unverified |  |
| `CCBStage::ProcGrabStageRole` | 1 | 0x004ff840 | unverified |  |
| `CCBStage::ProcShowCombatDialog` | 1 | 0x004ff740 | unverified |  |
| `CCBStage::ProcShowCost` | 1 | 0x004ff5c0 | unverified |  |
| `CCBStage::ProcShowDamage` | 1 | 0x004ff3d0 | unverified |  |
| `CCBStage::ProcShowFiveLineup` | 1 | 0x004fe290 | unverified |  |
| `CCBStage::ProcShowName` | 1 | 0x004fefb0 | unverified |  |
| `CCBStage::ProcShowSneakAttackState` | 1 | 0x004fe660 | unverified |  |
| `CCBStage::ProcessQueuedCommand` | 1 | 0x00504c50 | unverified |  |
| `CCBStage::ProcessStageTask` | 1 | 0x004feef0 | A |  |
| `CCBStage::ResolveActionEffect` | 1 | 0x0050e550 | unverified |  |
| `CCBStage::SetupCombatAction` | 1 | 0x005015c0 | unverified |  |
| `CCBStage::TaskBlendToEnd` | 1 | 0x00501410 | unverified |  |
| `CCBStage::TaskBlendToReady` | 1 | 0x00501330 | unverified |  |
| `CCBStage::TaskEnterGuard` | 1 | 0x005014e0 | unverified |  |
| `CCBStage::TaskExecAction` | 1 | 0x00500c20 | unverified |  |
| `CCBStage::TaskExecAttack` | 1 | 0x004ffa90 | unverified |  |
| `CCBStage::TaskExecCommand` | 1 | 0x004ffcb0 | unverified |  |
| `CCBStage::TaskExecItem` | 1 | 0x00500550 | unverified |  |
| `CCBStage::TaskExecMagicEffect` | 1 | 0x004fff60 | unverified |  |
| `CCBStage::TaskExecSkill` | 1 | 0x00500220 | unverified |  |
| `CCBStage::TaskForceEnd` | 1 | 0x005007a0 | unverified |  |
| `CCBStage::TaskMoveToStart` | 1 | 0x005011b0 | unverified |  |
| `CCBStage::TaskResetToIdle` | 1 | 0x004ffed0 | unverified |  |
| `CCBStage::TaskResolveAction` | 1 | 0x00500d50 | unverified |  |
| `CCBStage::TaskReturnToIdle` | 1 | 0x00501cf0 | unverified |  |
| `CCBStage::TaskShowLevelUp` | 1 | 0x00501e60 | unverified |  |
| `CCBStage::TaskShowSkillLearned` | 1 | 0x00501f30 | unverified |  |
| `CCBStage::TaskWaitIdle` | 1 | 0x005004b0 | unverified |  |
| `CCBStage::UpdateActionTimers` | 1 | 0x0050ef60 | unverified |  |
| `CCBStage::UpdateSlotTimer` | 1 | 0x0050da90 | unverified |  |
| `CCBSystem::AllocThread` | 1 | 0x005158f0 | unverified |  |
| `CCBSystem::CreateThreadObj` | 1 | 0x00515940 | unverified |  |
| `CCBSystem::DelThread` | 1 | 0x00514610 | A |  |
| `CCBSystem::IsThreadExist` | 1 | 0x00514ae0 | A |  |
| `CCBSystem::Message` | 1 | 0x00513eb0 | unverified |  |
| `CCBSystem::PassCmdToTask` | 1 | 0x005155d0 | A |  |
| `CCBSystem::PassCmdViaThread` | 1 | 0x00515760 | unverified |  |
| `CCBUI::ShowBattleFieldAttr` | 1 | 0x00518fe0 | unverified |  |
| `CCBUI::ShowControlWindow` | 1 | 0x00519080 | unverified |  |
| `CEffMgr::ProcessEffectPass` | 1 | 0x004c2f30 | unverified |  |
| `FightItem::ClearModelFlag` | 1 | 0x00538260 | A | initializer_name_suspect |
| `RenderTarget2::ProcessCameraPass` | 1 | 0x004c39a0 | unverified |  |
| `RenderTarget2::ProcessSoundPass` | 1 | 0x004c1b00 | unverified |  |
| `RenderTarget2::SceneRoleCallback` | 1 | 0x004c0c10 | unverified |  |

---

## 附录 B：分类边界与证据口径

- **owner_verdict**：脚本默认 `supported_by_annotation_only` 表示仅由 annotation 支持、未经本轮二进制归属证明；`attribution_unsupported` = 二进制证据不支持当前归属；`owner_suspected_unresolved` = 归属可疑且未定。
- **semantic_flag**：`initializer_name_suspect`（体行为是记录初始化/重置，名字语义不符）；`name_suffix_suspect`（`_Func` 尾缀，命名铁律下待复查）。
- **vtable_slot_hits=[]**：全部 113 地址在已标注 vtable 中无命中；不代表未来所有 PMF 目标都非虚。
- **binary refs**：统计的是 `.text` 中绝对地址 imm32 引用，不包含 `E8` 直接调用（本批 0 个直接调用）；`push_imm` 等分类来自 `prev_opcode`。

---

## 修复后验证（2026-12-20 深夜；ev_0462）

- `loss-pmf` 阶段 A（`f368cb97b`）+ 阶段 B（`3e0e8de78`）+ 四 Effect 括号形/低4位 cast（`dd5d6b4d7`，merge `f0e07a376`）已合入主库；`tests/test_pmf_stage_a.py` 等定向测试已扩到 28 条。
- 主库权威 loop（`/home/peng/workspace/main_loop_after_pmf.log`）：**S2 249/249、errors 0、L1 643、link buckets 0**。
- 生成源核验：`0 /* TODO: _PmfToInt(...) */` = **0**；`_ftol(0.0)` = **0**；`_ftol()` = 8；`SetWindowsHookExA(13, (HOOKPROC)0x005417C0, ...)`；`CEffGrid.cpp:770` 已为 `_PmfToInt(&CEffGrid::ProcCommonTask)`。
- 严格链接（无 `/FORCE`）：249 objs 链接 **errors{} / unresolved 0 / duplicates 0 / lib_overrides 0**；产出 `/home/peng/workspace/pal3_exe_smoke/pal3_after_pmf.exe`（1,638,400 B）。
- 启动差分 smoke：wine 运行新 exe 不再空指针崩溃，3–8 秒内显示与原版 `PAL3_orig.exe` **完全相同的 232×82 对话框**“Please Insert Disc4 to Driver I:”（`startup_after_pmf.png` 与 `orig_startup.png` sha256 相同），说明 PMF 启动前后事故链已越过；后续阻塞是缺原版光盘数据，不是 PMF。
- 注意：本报告结论“三个目标归属不成立”仍有效；修复采用行为证据的 free-helper 命名，不恢复旧的 `CCBStage::ClearRoleState`/`exception::exception`/`RenderTarget::Init` 归属。旧 `ev_0460` 已按新证据 resolve。
