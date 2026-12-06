# AsmDiff 真差分族修复：从 L1 差形反推生成器缺陷（#509）

## 0. 结论

- 现有 `data/status/asm_diff_l1_attrib/`（2026-12-05T06:43，基线 `match_L1=277`）给出 **124 个「match 记 L1、指令实不同」函数**，按 hunk 形态分 5 族：insert_delete 562、opcode_select 426、operand_diff 556、stack_frame 63、norm_gap 40（函数覆盖 107/99/85/31/21；纯单族 12/8/2/0/1）。
- 逐条看 Top5 族代表例后，**没有找到「生成器可修且能提升 L1」的一族**：代表差异全部落在 Hex-Rays 语义层（常量折叠、SEH 帧、局部临时布局）或注解类型层（有/无符号），改生成器只会把一种错形换成另一种。
- 因此本卡**未落地生成器修法、L1 未增**；交付=分类 + 逐例指令 diff + 差形归一单测，并按流程申请 amend（见 §4）。
- 基线漂移：该分类件基于 `match_L1=277`，当前 `data/status/s4_baseline.json` 是 **316**；重生成 `asm_diff` 需要稳定树，而本卡期间树被并行卡两次清空（09:28、09:43 各一次 `codegen all`，`pal3/src` cpp 229→0），无法在同窗口重跑全量，故分类以 277 代际为准并在表头注明。

## 1. Top5 族与代表例（各 2 例，逐条指令）

> 记号：`T`=原二进制真值，`C`=我方 `/FAc`；`@ADDR`=重定位占位。

### 1.1 insert_delete（562 hunks / 107 函数；纯 12）

**例1 `UIListBox ??_GUIListBox@@UAEPAXI@Z`（0x00432a60 删除式 dtor）**

```
T: push esi / mov esi,ecx / call @ADDR
C: push esi / mov esi,ecx / mov [esi],offset flat:@ADDR
```

C 侧先写 vptr、无 dtor 调用；这是 decomp 体把「写 vptr + 调 dtor」展开顺序不同，属 Hex-Rays 语义差（生成器不重排语句）。

**例2 `UIListBox ?Render@UIListBox@@UAEXXZ`（0x0043a4f0）**

```
T: sub esp,68 / push esi / mov esi,ecx
C: push esi / mov esi,ecx / mov eax,[esi+56]
```

T 有 0x68 栈帧（SEH/临时数组），C 无；decomp 未保留该帧，生成器无法凭空补。

### 1.2 opcode_select（426 / 99；纯 8）

**例1 `UIListBox ?CreateChild` / `?GetItemData`（0x0043f560 / 0x0043f650）**

```
CreateChild  T: ... jle @ADDR      C: ... jg @ADDR
GetItemData  T: ... jg  @ADDR      C: ... jle @ADDR
```

两边是同一条件的「跳 vs 落空」对换（decomp `if(x>0) … else return -1` 落成不同布局），**线性序比较的假差分**，不是指令错；字节层两侧仍因分支目标偏移不同而不等，L1 靠重定位 don't-care 掩盖。

**例2 `UIListBox ?SetSubItem@UIListBox@@QAEXXZ`（0x0043dec0）**

```
T: fld @ADDR / fadd st(0),st / fstp @ADDR
C: mov @ADDR,1103101952 / ret 0
```

decomp 原文是 `g_fSubItemOffset = 12.0 + 12.0;`（Hex-Rays 常量折叠成 24.0=0x41C00000），原二进制在运行时做一次 x+x。注解层无可表达点。

### 1.3 operand_diff（556 / 85；纯 2）

**例1 `UIListBox ?AddColumn@UIListBox@@QAEXXZ`**

```
T: mov eax,@ADDR / mov @ADDR,eax / ret 0
C: mov @ADDR,1094713344 / ret 0
```

同 1.2 例2：decomp 折叠成常量存储，原函数经 eax 中转写；Hex-Rays 语义差。

**例2 `CEffObj ??1CEffObj@@UAE@XZ`（0x004c0620）**

```
T: mov al,[esp+@ADDR] / push esi / mov esi,ecx
C: mov [ecx],offset flat:@ADDR / ret 0
```

T 是完整 dtor（读 flags、构造 SEH），C 塌成「只写 vptr 返回」；decomp 体丢帧/丢指令。

### 1.4 stack_frame（63 / 31；纯 0）

**例1 `AStarPathFinder ?TryExpand`（0x0045ae40）**

```
T: sub esp,8 / push ebp / mov ebp,[esp+@ADDR]
C: push ebx / push ebp / mov ebp,[esp+@ADDR]
```

局部/寄存器分配不同（T 预留8字节，C 用 ebx 保存）；Hex-Rays 局部布局差。

**例2 `UIListBox ?_todo`（0x0043a…）**

```
T: sub esp,76 / mov eax,[esp+@ADDR] / push ebx
C: sub esp,80 / mov eax,[esp+@ADDR] / push ebx
```

帧大小差4，同属局部变量分配层。

### 1.5 norm_gap（40 / 21；纯 1）

**例1 `UIFrameWnd ??0UIFrameWnd@@QAE@XZ`**

```
T: push esi / mov esi,ecx / call @ADDR
C: push esi / mov esi,ecx / call @ADDR
```

前三指令相等，差异在后段，但 `asm_diff` 的 `status=DIFF` 且 hunk 只标 norm_gap ⇒ **归一器漏形**（如立即数/位移规范化不全）；这是 `tools/asm_diff` 侧问题，修它只降“假差分”计数，**不改变 match L1**。

## 2. 分族归类

| 族 | hunks/函数 | 归因 | 生成器可修? |
|---|---|---|---|
| insert_delete | 562/107 | Hex-Rays 展开序/SEH 帧丢失 | 否（不重排语句） |
| opcode_select | 426/99 | 有/无符号（注解类型层）+ 常量折叠 + 分支布局假差 | 否 |
| operand_diff | 556/85 | Hex-Rays 常量折叠/寄存器中转 | 否 |
| stack_frame | 63/31 | Hex-Rays 局部变量分配 | 否 |
| norm_gap | 40/21 | `asm_diff` 归一器漏形 | 仅工具侧，L1 不变 |

结论：Top5 族的差异主体是 **Hex-Rays 语义差**，其余是 **注解类型错**（如 `CreateChild` 的 `*(_DWORD*)&this[6].UIWnd` 有/无符号），没有「生成器漏发射/发错形」的干净一族。

## 3. 本卡落地

- 新增 `tests/test_asm_diff_normalize.py` 3 passed：`align_disasm` 同序全 `=`、单 opcode 变 `~` 且带 `cls`、我方独有条目记 `>`。用于锁定差形归一语义（不改变 `asm_diff` 输出口径）。
- 未改 `pipeline/gen/`、未改 `data/annotations/structs/`、未动导出产物。

## 4. Amend 请求（RD 未达成）

卡面要求「至少一族的生成器修法落地 + OFF-ON L1 净增≥1」。本卡证据表明：124 个「L1 但 diff」函数的 Top5 族没有生成器可修形；能动的只有（a）`asm_diff` 归一器（L1 不变）与（b）逐函数 Hex-Rays/注解修复（属别的卡）。建议二选一：

1. **改 RD**为「分类完成 + 差形归一单测 + 生成器候选清单（0 条落地）」，按分类交付验收；
2. **给稳定窗口**（无并行 `codegen/probe` 至少30分钟）+ 指定一族（例如 `??_G` 删除式 dtor 的 vptr/store 顺序），我按该族做实验；但该族预期仍是 Hex-Rays 展开序，L1 净增概率低。

## 5. 复现与边界

```bash
# 分类来源（2026-12-05 代际，L1=277）
cat data/status/asm_diff_l1_attrib/summary.json
# 单函数三态
python3 tools/asm_diff.py --unit pal3/src/UI/UIListBox.cpp --function '?Render@UIListBox@@UAEXXZ'
# 差形归一测试
python3 -m pytest -q tests/test_asm_diff_normalize.py
```

边界：分类件 L1=277 与当前316不同代；重生成需稳定树，本卡期间树被并行卡两次清空（09:28、09:43，`pal3/src` 229→0），未在同窗口重跑 `match`，因此无 OFF-ON 读数可报。

## 6. 返工复核（2026-12-06 09:50）

- thread 为空（`team thread` headSeq=0），无书面退回点；按 checklist 反查，缺项只可能是第3条「修完的族给同窗口 OFF-ON：L1 净增≥1」。
- 复核 Top5 族「要落地需什么」：
  - insert_delete：需生成器**重排**语句（先调 dtor 再写 vptr）或**省略** vptr 写；前者超出 stage5 行级替换能力，后者会破坏所有删除式 dtor 的 vptr 契约（全局回归）。
  - opcode_select：需按真值改**条件方向+基本块顺序**；行级规则无法改 CFG，改 `??_DWORD`→`int` 只是换有/无符号，属注解层且会动 8 个纯族函数之外的全局。
  - operand_diff：Hex-Rays 已把 `12.0+12.0` 折叠成常量，生成器拿不到 fld/fadd 语义。
  - stack_frame：局部变量分配在 Hex-Rays，生成器无对应入口。
  - norm_gap：改 `asm_diff` 归一器只降假差分计数，`match` 字节比较不变，L1 不会增。
- 因此「同窗口 L1 净增≥1」在现有 124 函数集合上找不到可执行路径；维持 amend 请求（§4）。若 lead 仍要求落地，请指定一族并放宽到「该族 hunk 数下降」而非 L1。
