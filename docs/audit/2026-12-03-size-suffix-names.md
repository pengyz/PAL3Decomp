# 尺寸后缀型伪语义名审计（#363）

日期：2026-12-03
范围：`data/annotations/structs/` 活跃注解 + 全库名称扫描；只读二进制证据，不改生成器。
结论：`CCBTaskSlot208` 是**用字节宽度当类名、成员拼自多个无关类**的伪类。按 lead seq4 的 A 裁决，删除该注解文件（`data/annotations/structs/CCBTaskSlot208.json`），不保留审计壳；208B 元素宽度这一**事实**不因删除类名而消失（§2）。`D3DXFLOAT16` / `IMAGE_OPTIONAL_HEADER32` 是 SDK 合法名，白名单排除（§4）。

## §1 全库三面扫描（命令与命中）

```bash
# 类名：annotations/structs 下 name 以 2 位以上数字结尾
python3 - <<'PY'
import json,glob,re
for p in glob.glob('data/annotations/structs/*.json'):
    d=json.load(open(p)); n=d.get('name') or ''
    if re.search(r'\d{2,}$', n): print(n, d.get('binary_size'))
PY
# 改动前输出：
# CCBTaskSlot208 208
# D3DXFLOAT16 2
# IMAGE_OPTIONAL_HEADER32 248
# 改动后输出：
# D3DXFLOAT16 2
# IMAGE_OPTIONAL_HEADER32 248

# 成员名 / 方法名：同正则扫 known_members 与 methods
# 改动前：classes=3, members=544, struct_methods=61
# 改动后：classes=2, members=544, struct_methods=61
```

`members=544` 中绝大多数是 `_tail_000`（94 条）与地址后缀名（`m_unk_0x64` 等），**不是尺寸后缀**；尺寸后缀规则只应作用于**类名**，否则会把地址后缀名误报一大片（§5 误报风险）。方法面 61 条同样以地址后缀为主（`OnMessage_b950`、`Render_3950`），与尺寸无关。

引用面：

```bash
grep -rn 'TaskSlot208' data/annotations --include=*.json
# data/annotations/archive/pseudo_semantic_names_20261118.json:425:  "CCBTaskSlot208": [
grep -rn 'TaskSlot208' pal3/src | wc -l   # 3（生成头/清单，待 lead 窗口 codegen 同步后为 0）
grep -c 'TaskSlot208' data/annotations/structs/*.json 2>/dev/null | awk -F: '$2>0' | wc -l  # 0
```

`archive/pseudo_semantic_names_20261118.json` 是 2026-11-18 冻结的历史清单，按台账纪律**只追加不改写**；本卡不修改它。若要 `grep data/annotations` 字面为 0，需要 lead 对历史台账另下裁定，本卡不自行改历史。

## §2 208B 元素存在：三组 vector 的 size 实参

`0x553549`（vector 批量析构）本体：

```text
mov esi,[ebp+0xc]      ; count
imul eax,[ebp+0x10]    ; size * count
add [ebp+0x8],eax      ; 指针推进
```

⇒ 参数序 `(ptr, size, count)`，size 就是调用点压栈的 `0xD0`。

调用点：

```text
44baa9  push 0xd0                 ; UIScenePanel::ctor 0x44BA60
44baa3  lea eax,[esi+0x200]
44baaf  call 0x553627             ; vector 批量构造, count=0x16 (22)

44c0a1  push 0xd0                 ; UIScenePanel::complete_dtor 0x44BE80
44c09b  lea eax,[esi+0x13e0]
44c0ae  call 0x553549             ; 批量析构, count=0x10 (16)

44c0db  push 0xd0                 ; 同 dtor, 成员 +0x20e0, count=0xa (10)
```

步进（同一 0xD0 元素宽度在多类数组里复用）：

```text
0x44CC18  add esi,0xd0   ; Actor::?? 0x44CB30
0x44CD42  add esi,0xd0   ; UITitle_XJTM 0x44CC60
0x44CEE8  add esi,0xd0   ; RoleSystem 0x44CEC0
0x44D368  add esi,0xd0   ; RoleShadow 0x44D290
```

⇒ 208B 是**多处数组元素宽度**，真实存在；但它不能证明存在一个名为 `CCBTaskSlot208` 的类。

## §3 为什么判伪类：无对象证据 + 成员跨类拼接

对象证据三项全无：

```bash
grep -n 'CCBTaskSlot208' asm/pal3/ida_structs.json        # 仅 data_members，无 methods
grep -n 'CCBTaskSlot208' asm/pal3/function_identity.json  # 0
grep -rn 'CCBTaskSlot208' asm/pal3/decomp | wc -l         # 0
```

- 无 vtable 写表点、无 ctor/dtor、无 `operator new(0xD0)`、无 `identity` 方法行；
- 11 个成员里，6 个 float 的“A 级地址”分属 **Role::UpdateBoundingBox** 与 **UIButton::Render/Update**，不是同一个 208B 对象：

| 偏移 | 现名 | 证据地址 | 实际函数（大小） |
|---|---|---|---|
| 0x60 | m_fVal0 | `41b664 fadds 0x60(%esi)` | Role::UpdateBoundingBox 0x41B640（87B） |
| 0x64 | m_fVal1 | `41b678 fadds 0x64(%esi)` | 同上 |
| 0x68 | m_fVal2 | `41b683 fadds 0x68(%esi)` | 同上 |
| 0x6C | m_fVal3 | `440006 fadds 0x6C(%esi)` | UIButton::Render 0x43FF70（1505B） |
| 0x70 | m_fVal4 | `440595 fmuls 0x70(%esi)` | UIButton::Update 0x440560（362B） |
| 0x74 | m_fVal5 | `440581 fcomps 0x74(%esi)` | 同上 |

其余 `0x0 m_nBase / 0x14 m_nSize / 0x18 m_nId / 0x50 m_nCounter / 0x90 m_ptrC` 只有 mov imm/计数形，无地址归属；即使有，也分别落在不同类对象上。⇒ 现成员表是把不同类同偏移字段拼成的视图，`binary_size=208` 只是元素宽度的复制值。

## §4 与 CCBTaskSlot 家族的关系

`CCBTaskSlot`（真实类）`binary_size=80`，13 成员，有 A 级分派/参数证据：

- `0x0 m_nTaskFn`：`0x4fcb95 call [edi+0x40]`（dispatcher==3 派发）
- `0x4 m_nTaskArg0`：`0x4fcb8e mov ecx,[edi+0x44]`
- `0x8/0xc`：`0x4fcb29/30` 零检三元

`CCBTaskSlot208` 与它**不是同一家族**：尺寸 80 vs 208、字段名/数量不同、无共同 vtable/ctor/identity；唯一关系是共享 `CCBTaskSlot` 前缀。删除伪类不会影响 `CCBTaskSlot`/`tagTaskSlotHeader`/`tagRoleTaskSlotsView` 三张真实表。

## §5 SDK 假阳性判据

| 名字 | 数字含义 | 判据 |
|---|---|---|
| `D3DXFLOAT16` | 半精度 16 **bit** | D3DX SDK 位宽类型，`binary_size=2`（不是 16 字节）；数字是位宽不是尺寸后缀 |
| `IMAGE_OPTIONAL_HEADER32` | PE32 **架构** | WinNT 结构名，32=架构；`binary_size=248`，32 不是字节数 |

白名单判据：数字属于 SDK 已知位宽/架构集合 `{16,32,64,128}` 且前缀是 `D3DX*/IMAGE_*/HEADER*` 等 SDK 前缀 ⇒ 不报。

## §6 lint 规则建议（只给判据，不实现）

**N38（建议编号）尺寸后缀类名**

1. **判据**：类名匹配 `[A-Za-z_]\w*(\d{2,5})$`，且捕获数字 `== binary_size`，且该类无任何对象证据（identity 方法/ctor 写表/new 分配/被其它注解按类型引用） ⇒ 报“尺寸后缀伪类名”。
2. **降级**：有对象证据但数字仍大于 1 ⇒ 报“名字含尺寸，待正名”，不报伪类。
3. **误报风险**：
   - SDK 位宽/架构名（§5 白名单）；
   - 数字是版本/序号而非尺寸（如 `D3DXCOLOR` 无尾数、`HEADER32` 架构）——必须要求 `数字 == binary_size` 才报；
   - 成员/函数名面**不套用**本规则：544 条成员与 61 条方法里绝大多数是地址后缀，套用会产生大量误报；
   - 元素宽度复用（本卡 208B）不等于类存在：`push size + vector 批量 helper + add reg,size` 只证明“元素宽度”，不能反推类名。
4. **与既有 N 系关系**：N16 管文件名与类名一致、N20b 管编译器产物对、N22 管 dtor 对；N38 只新增“类名数字 == 尺寸且无对象证据”这一条，不与前三者重叠。实现时应只对 `structs/*.json` 的 `name` 生效，输出 advisory，不阻断。
5. **不实现**：本卡只交判据，实现另开卡。

## §7 落地与读数

```text
删除：data/annotations/structs/CCBTaskSlot208.json
  （11 成员；无其它注解按类型引用；archive 历史清单保留一行，见 §1）
check：python3 pipeline/cli.py check
  0 new errors + 19 frozen(advisory), 491 warnings — PASS
```

- 删除前该文件已由 #362 删除 `_ovl_0B8` 成员（本卡不重复处理；`_ovl_0B8` 的最终处置=删除，与 #362 一致，无并存名）。
- 生成树同步（本卡实测完成）：仅删注解不够——`export` 的 `ida_structs.json` 仍带该 UDT，codegen 会照旧生成头。用 idalib 在 IDB 删除该类型（`get_type_ordinal=349` → `del_numbered_type=True` → `get_type_ordinal=0`）并跑 `--export-only`；随后 `codegen all --skip-probe`：`Generated 714 header files`、`Generated 228 .cpp`（磁盘 `find` 229，与既有基线集合逐文件相同），`pal3/src/Misc/CCBTaskSlot208.h` 已消失，`grep -rn TaskSlot208 pal3/src` = **0**。
- warning 数 491 低于本轮开工前 522（同期他人注解改动所致，非本卡单独效果）；本卡只声明 check 的 `new errors=0`。

## §8 复跑命令

```bash
cd /home/peng/workspace/PAL3Decomp
python3 - <<'PY'
import json,glob,re
for p in glob.glob('data/annotations/structs/*.json'):
    d=json.load(open(p)); n=d.get('name') or ''
    if re.search(r'\d{2,}$', n): print(n, d.get('binary_size'))
PY
grep -rn 'TaskSlot208' data/annotations --include=*.json
grep -rn 'TaskSlot208' pal3/src
python3 pipeline/cli.py check | tail -20
```

## §9 缺口

- archive 历史清单仍含 `CCBTaskSlot208` 键（冻结台账，只追加不改写）；若要求 `grep data/annotations` 字面 0，需 lead 单独裁定。
- 208B 元素的真实类型/字段语义尚未证（只知道宽度与三组 vector 的 count）；删除伪类后不追认任何字段名，记为 insufficient。
- lint 未实现，仅建议。
