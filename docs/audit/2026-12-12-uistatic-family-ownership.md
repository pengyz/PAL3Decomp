# UIStatic 族归属定谳（#688，只读，不改 structs）

生成时间：2026-12-12T19:05（Asia/Shanghai）
口径：只做「vtable → 类 → 尺寸」归属；不改任何 `data/annotations/structs/*.json`。

## 0. 结论摘要

| vtable | 归属 | 尺寸 | 证据等级 | 处置 |
|---|---|---|---|---|
| `0x56ADD0` | `UIFrameContainer`（导出名；见 §2 名字疑点） | 152（0x98） | A（ctor 写域 + 嵌入步长 0x98） | 不动 |
| `0x56ADF0` | 156 字节派生类（`UIStaticFlip` / `UIStaticCB` 二选一，未证） | 156（0x9C） | B（只有 ctor 写域到 0x98） | 不动、留证据缺口 |
| `0x56AE10` | `UIPanel` | 180（0xB4） | A（导出 vtable + 成员 0x98..0xB0 全 A 级命名） | 不动 |

`UIStatic` 维持 **152**：0x90/0x94 是它最后一个写点，0x98/0x9C 的写者分别属于 156 类与 UIPanel（§3），**不是 UIStatic 基类字段**。

## 1. 三张表的 ctor 与写域（反汇编原文）

- `0x56ADD0`：ctor `0x4422E0`（`data/status/_disasm_cache.txt:88387/88436`）——`call 0x445AA0`（UIWnd ctor）后写
  `[esi+0x44]=8`、`[esi+0x48]`、`[esi+0x4c]`、`[esi+0x50]`、`[esi+0x54]`、`[esi+0x58]`、`[esi+0x5c]`、`[esi+0x60]`…`[esi+0x8c]`、`[esi+0x90]=0x114`、`[esi+0x94]=-1`，最后 `mov [esi],0x56ADD0`。
  最大写点 `0x94`（+4B = 0x98 = 152）。嵌入步长实测：`0x44BB08 lea ecx,[esi+0x2900]` 与 `0x44BB18 lea ecx,[esi+0x2998]` ⇒ 相邻子对象间隔 **0x98 = 152**。
- `0x56ADF0`：ctor `0x442D00`——先 `call 0x4422E0`（上面那个 ctor）再 `mov [esi+0x98],1`，`mov [esi],0x56ADF0`（`:89307/89330`）。自身只新增 `0x98` 一个 int ⇒ 尺寸 ≥0x9C=156。
- `0x56AE10`：ctor `0x442E10`——先 `call 0x4422E0`，再写 `[esi+0x98..0xb0]`（含 `0xa4=0.5f`、`0xac` 字节），最后 `mov [esi],0x56AE10`（`:89442/89465`）。最大写点 `0xb0`（+4B = 0xb4 = 180）。

## 2. 归属判定

- **`0x56AE10` = UIPanel**：`asm/pal3/ida_structs.json` 的 `UIPanel.vtables[0].addr = 0x0056ae10`（7 槽，含 `Render 0x442E90/Update 0x442FF0`）；其 `known_members` 0x98..0xB0 与 ctor 写点逐个对应（`m_fRotAngle`/`m_nRotMode`/`m_fRotTargetAngle`/`m_fRotVelocity`/`m_nRotDirection`/`m_bRotTargetReached`/`m_fRotAcceleration`，均为 A 级）。尺寸 180 = 0xB4 由 ctor 最大写点闭合。
- **`0x56ADD0` = 导出名 `UIFrameContainer`**：`ida_structs.json` 的 `UIFrameContainer.vtables[0].addr = 0x0056add0`、`size=152`、`bases=[UIFrameWnd]`；ctor 写域与 152 一致。
  **名字疑点（不改，只记）**：该 ctor 在 `0x4422E4` 直接 `call 0x445AA0`（UIWnd ctor），而 `UIFrameContainer` 声明的基类是 `UIFrameWnd`（其 ctor 应先进 UIFrameWnd）；`bases=[UIFrameWnd]` 与「直调 UIWnd ctor」不一致。可能是导出基类名/类名问题（与 #687 的 identity 结论相同），但本卡只读，不据此改名或改 bases。
- **`0x56ADF0` = 156 字节派生类（Flip/CB 未证）**：ctor 调 `0x4422E0` 后仅加 `0x98` int；`UIStaticFlip` 与 `UIStaticCB` 导出 size 都是 156，缺类专属访问证据（#687 的 0x4D156B 间接证据已撤回），**不判 Flip 或 CB**。

## 3. 0x98 / 0x9C 的归属（回答「属基类还是派生」）

- `0x98`：只有 `0x442D08` 的 156 类 ctor 写 `1`（`_disasm_cache.txt:89307`）；UIPanel ctor 在 `0x442E24` 写 `[esi+0x98]=eax`（其 `m_fRotAngle`，A 级）。
- `0x9C`：UIPanel ctor `0x442E2A` 写 `[esi+0x9c]=eax`（`m_nRotMode`，A 级），`UIPanel::Update 0x442FF0` 首条读 `[ecx+0x9C]` 按 0/1/2/3 分支。
- `0x4422E0`（0x56ADD0 的 ctor）写域止于 `0x94`，**不写 0x98/0x9C**。
⇒ 0x98/0x9C **不是 UIStatic 基类字段**；UIStatic 基类维持 **152**，#686 的 160 仍只有 PDB（B 级），本卡不落。

## 4. 尺寸表（只对确定类给）

| 类 | 现 size | A 级闭合点 | 结论 |
|---|---|---|---|
| UIPanel | 180 | ctor 最大写 0xB0 +4 | 已闭合，不动 |
| UIFrameContainer（导出名） | 152 | ctor 最大写 0x94 +4；嵌入步长 0x98 | 已闭合，不动 |
| 156 类（Flip/CB 之一） | 156 | ctor 写 0x98 +4 | 尺寸闭合、**类名未证**，不动 |
| UIStatic | 152 | 无 0x98/0x9c 写点归它；160 仅 PDB | 维持 152 |
| UIStaticEX/RM/Flip/CB | 184/180/156/156 | 本卡未取得类专属 A 级访问 | 全部不动、留缺口 |

## 5. 读法与复跑命令

```bash
# vptr 写点定位
grep -n "56add0\|56adf0\|56ae10" data/status/_disasm_cache.txt | head
# ctor 写域（x86 反汇编段）
python3 - <<'PY'
import re
lines=open('data/status/_disasm_cache.txt',encoding='utf-8',errors='replace').read().splitlines()
for l in lines:
    if re.match(r'\s+442[dD]0[0-9a-f]:|\s+442[eE][0-9a-f][0-9a-f]:',l): print(l.strip())
PY
# 导出侧归属与尺寸
python3 - <<'PY'
import json; ids=json.load(open('asm/pal3/ida_structs.json'))
for c in ('UIFrameContainer','UIPanel','UIStatic','UIStaticFlip','UIStaticCB'):
    d=ids.get(c) or {}; print(c,d.get('size'),[v.get('addr') for v in (d.get('vtables') or [])])
PY
```

## 6. 边界与未决

- 未改任何 `structs/*.json`、未跑 apply/export/codegen；这是**归属定谳**卡，尺寸落地不在本卡（基类不动）。
- 未决：①156 类是 `UIStaticFlip` 还是 `UIStaticCB`（缺类专属访问）；②导出 `UIFrameContainer` 的类名/基类与 ctor 直调 UIWnd 的矛盾；③UIStaticEX/RM 的 184/180 只有 PDB。
- writeScopes 说明：卡面列 `...-family-sizes.md`，本文件按 lead thread seq5 改名为 `...-family-ownership.md`；5 个 struct JSON 未动（因此不触发写域冲突）。
