# #687 归属重审：UIStatic 派生布局（只读，rev4）

> 本版按 QA rev4 重写：先做名称裁决，不用错误归属推尺寸。未改 annotations/pipeline/pal3/src，未跑 codegen/probe。

## 0. 结论
- **`UIStatic` 的 152/160 本卡不能定谳。** `0x56ADD0` 的 identity 是 `UIFrameContainer::ResetContainerState`，structs 里也是 `UIFrameContainer`，不是 UIStatic；上一版据它推“UIStatic 倾向 152”撤回。
- **`0x98/0x9c` 不是 UIStatic 基类字段的已有证据不成立**：`0x98` 的写点在 `0x56ADF0` 类（identity 标 `UIPushButton`，待证），`0x9c` 的写点在 `UIPanel`（`0x56AE10`）。
- **`0xa0/0xa4` 也不是 UIStaticEX**：写指令 `0x442E30`/`0x442E1A` 在 `UIPanel` ctor `0x442E10` 体内；上一版归属错误。
- `UIStatic` 当前只有 PDB `union size=160`；本卡没有找到 UIStatic 类归属的 ctor/vtable/字段访问。**#686 在找到真实 UIStatic ctor 前不要据本卡改 `UIStatic.json`。**

## 1. 名称裁决（QA 第1项）
| 地址 | identity 类/方法 | 写表 | structs 归属 | 关键调用/字节 | 裁决 |
|---|---|---|---|---|---|
| `0x4422E0` | `UIFrameContainer::ResetContainerState` | `0x56ADD0` | `UIFrameContainer` | `4422E4 call 0x445AA0`（UIWnd ctor，不是 0x43BB70 UIFrameWnd ctor）；`442332 mov [esi],0x56ADD0` | **UIFrameContainer，直承 UIWnd**；structs `bases=[UIFrameWnd]` 与调用链矛盾 |
| `0x442D00` | `UIPushButton::CtorWithFlag` | `0x56ADF0` | 无 owner | `442D03 call 0x4422E0`；`442D08 mov [esi],0x56ADF0`；`442D0E mov [esi+0x98],1` | 0x56ADF0 类待证；只能确认它不是 UIFrameContainer 表 |
| `0x442E10` | `UIPanel::UIPanel` | `0x56AE10` | `UIPanel` | `442E13 call 0x4422E0`；`442E48 mov [esi],0x56AE10`；`442E1A [esi+0xa4]=0x3f000000`、`442E30 [esi+0xa0]` | **UIPanel**，不是 UIStaticEX |

PDB 里没有 `UIFrameContainer`/`UIPanel` 类名（QA 已核）；它们是 structs 的注解名，不能反向当 PDB 证据。

## 2. 0x98 / 0x9c / 0xa0 / 0xa4 归属（QA 第2项）
| 偏移 | 写指令 | 实际类 | 说明 |
|---|---|---|---|
| `0x98` | `442D0E c7 86 98 00 00 00 01 00 00 00` `mov [esi+0x98],1` | 0x56ADF0 类（identity: UIPushButton，待证） | 不是 UIStatic；上一版误判 UIStaticCB |
| `0x9c` | `442E2A 89 86 9c 00 00 00` `mov [esi+0x9c],eax` | UIPanel（0x56AE10） | 不是 UIStatic；上一版误判 UIStaticEX |
| `0xa0` | `442E30 89 86 a0 00 00 00` `mov [esi+0xa0],eax` | UIPanel（0x56AE10） | 不是 UIStaticEX |
| `0xa4` | `442E1A c7 86 a4 00 00 00 00 00 00 3f` `mov [esi+0xa4],0x3f000000` | UIPanel（0x56AE10） | 不是 UIStaticEX |

`0x98/0x9c` 是否属某个 UIStatic 派生类，本卡没有类归属证据；只能确认它们先出现在 UIFrameContainer 的派生 ctor 中，不能把它们写回 UIStatic 基类。

## 3. 四类尺寸（PDB only）
| 类 | PDB union | 现注解 | A 级尺寸/访问 | 状态 |
|---|---|---|---|---|
| UIStaticEX | 192 | 184 | 无 | 未证 / PDB only |
| UIStaticRM | 188 | 180 | 无 | 未证 / PDB only |
| UIStaticFlip | 164 | 156 | 无 | 未证 / PDB only |
| UIStaticCB | 164 | 156 | 无 | 未证 / PDB only |

`UIStaticEX 192 / RM 188 / Flip 164 / CB 164` 的 PDB 原文保留，但本卡没有找到可归属这四类的 ctor/operator-new/字段访问；**不把 UIPanel/UIPushButton 的字节冒充它们**。

## 4. 未建模区间（advisory，归属未证）
| 类 | `[0x54, PDB size)` 未覆盖 | 说明 |
|---|---|---|
| UIStaticEX | 0x8d..0x90, 0xad..0xb0, 0xb8..0xc0 | 按现有注解成员+PDB size 计算；因类归属未证，仅供 #686 参考，不可直接落库 |
| UIStaticRM | 0x8d..0x90, 0xaf..0xb0, 0xb4..0xbc | 按现有注解成员+PDB size 计算；因类归属未证，仅供 #686 参考，不可直接落库 |
| UIStaticFlip | 0x8d..0x90, 0x9c..0xa4 | 按现有注解成员+PDB size 计算；因类归属未证，仅供 #686 参考，不可直接落库 |
| UIStaticCB | 0x8d..0x90, 0x9c..0xa4 | 按现有注解成员+PDB size 计算；因类归属未证，仅供 #686 参考，不可直接落库 |

## 5. 撤回清单（QA 三项）
- 撤回“UIStatic 倾向 152”及其 `UIMap size=152` 旁证。
- 撤回“0xa0/0xa4 归 UIStaticEX”；改判 UIPanel。
- 撤回“Flip 0x4D156B 为 A 级”；identity 无宿主，标未证。
- 上一版把 `UIStaticCB/EX` 与 0x56ADF0/0x56AE10 绑定的文字全部删除。

## 6. 复跑
```bash
python3 - <<'PY'
import json
r=json.load(open('asm/pal3/function_identity.json'))['rows']
for x in r:
 if x.get('va') in ('0x004422e0','0x00442d00','0x00442e10'): print(x.get('va'),x.get('owners'),x.get('ann_class'))
PY
```
