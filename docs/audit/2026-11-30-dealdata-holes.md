# DealData 17,260B（1 处）洞的定界与可建模性判定

- 卡片：#113（Task `tsk_01M8KA5GSA20PRTSQYVKXJ`），只读审计，零改注解。
- 数据：`data/status/struct_holes_20261125.json`（DealData 条目）、`data/annotations/structs/DealData.json`、`data/annotations/structs/st_Manager.json`、`data/pdb/pdb_export.json`、`data/status/_disasm_cache.txt`、`asm/pal3/decomp/DealData_*.json`。
- 产出：本文件 + `data/status/dealdata_holes_20261130.json`。
- 结论快照：1 处 17,260B 全部属于 `m_ManagerData st_Manager` 的尾部（不是新成员、不是数组），但成员内部只有 +244..+7864 这 7,620B 有类内指令证据；+7864..+17504 这 9,640B 需要新探针。

## 0. 口径

- 三态定义同 #110/#112。
- DealData 在本仓有 3 个反编译函数（ctor `0x457260`、`LoadStoreConfig` `0x457490`、`CompareString` `0x4573c0`），其中前两个有 `m_ManagerData` 访问，因此本卡能给类内 A 级证据——这与 CG_UI 那类「0 个函数」的情况不同。

## 1. 定界

`m_ManagerData` 基址 = `0xC72DC`，注解 `st_Manager` size = `244`（0xF4），所以
`0xC72DC + 244 = 0xC73D0` 正是洞起点；洞终点 `0xCB73C` 正是 `DealData` 类尾（`binary_size=833340=0xCb73c`）。

```
0xC72DC  m_ManagerData 开始
0xC73D0  ← 洞起点（= 基址 + 注解 244）
0xCB73C  ← 洞终点 = 类尾（= 基址 + PDB 17504 = 0xC72DC + 0x4460）
17260    = 0xCB73C − 0xC73D0 = 17504 − 244
```

洞内没有第二个成员基址：`LoadStoreConfig` 的全部访问都是 `this+0xC72DC+位移`，`DealData.json` 的 7 个成员也止于 `0xC72DC`。

## 2. 子段表（洞内）

| 子段 | 字节 | 相对成员 | 三态 | 依据 |
|---|---:|---|---|---|
| `0xc73d0-0xc837c` | 4,012 | +244..+4256 | modelable_struct | 15 个 256B 字符串槽（+416/+672/.../+4000，间隔恒 256）：0x4577b3 lea eax,[ebp+0xc747c] 等 15 条 lea/lstrcpyA 可查；最后一条在 +4000，下一个被访问位移是 +4256 |
| `0xc837c-0xc927c` | 3,608 | +4256..+7864 | modelable_struct | 计数 int[2]@+4256/+4260（0x457d3b cmp [ebp+0xc8380],0xc8 容量 200）+ 200 项 ID 数组@+4264（1600B）+ 200 项指针数组@+5864（0x640）+ 200×2 标志@+7464（0x190），两段 memset 闭合到 +7864 |
| `0xc927c-0xcb73c` | 9,640 | +7864..+17504 | insufficient | 无类内静态访问；PDB 把 StoreID/StoreData/IsCtrl 放在 +13904/+15504/+17104（比运行时观察统一大 9640），PDB 前缀与运行时布局不符，不能按 PDB 直接补 |

合计 17,260B，闭合到类尾。

## 3. 关键 A 级证据（`_disasm_cache.txt` 原文）

- 最大可证位移 +7464（0x1D28）：
  `4574df: 8d bd 04 90 0c 00  lea edi,[ebp+0xc9004]`，随后 `memset` 长度 `0x190`（400B）。
- 指针数组区 +5864（0x16E8）：
  `4574e7: 8d bd c4 89 0c 00  lea edi,[ebp+0xc89c4]`，随后 `memset` 长度 `0x640`（1600B）。
- 计数/数组起点 +4264（0x10A8）：
  `4574ca: 8d bd 84 83 0c 00  lea edi,[ebp+0xc8384]`。
- 数组容量 200：
  `457d3b: 81 bd 80 83 0c 00 c8  cmp DWORD PTR [ebp+0xc8380],0xc8`（`0xC8380−0xC72DC=0x10A4`），紧接 `+1066`/`+1266` 起 200 项写（decomp：`*((_DWORD *)&this->m_ManagerData + (count++) + 1066)`）。
- 字符串槽 +416（0x1A0）：
  `4577b3: 8d 85 7c 74 0c 00  lea eax,[ebp+0xc747c]`，目标由 `lstrcpyA((LPSTR)&this->m_ManagerData + 416, ...)` 使用。

## 4. 与 `st_Manager=17504` 的 244B 差落在哪

- **244 不是「17504 与 17260 之间的差额」**，它就是注解声明的 `st_Manager` 前缀长度（历史 IDB 不完整结构体的遗留值，`data/annotations/CHANGE_LOG.md:3188` 记录「st_Manager(244)，IDB 结构体不完整」）。
- 成员级上，244 落在字符串字段内部，不是成员边界：
  - 按 PDB：`m_Name char[256]@4`，244 = `4 + 240`，即切在 `m_Name` 的第 240 字节；
  - 按运行时观察：第一个 `char[256]` 槽起于 `+160`（`457c74: lea edx,[ebp+0xc737c]`），244 = `160 + 84`。
- `0xC72DC + 17504 = 0xCB73C` 与类尾完全吻合，所以「洞 = st_Manager 尾部」在总量上成立；但**不能据此整体移植 PDB 布局**：PDB 把 `m_StoreID/m_StoreData/m_IsCtrl` 放在 `+13904/+15504/+17104`，而运行时把对应三段放在 `+4264/+5864/+7464`，**三处统一差 9,640B**。这说明 PDB 的 `st_Manager` 前缀（四组 `char[256][2][5]` 多视图）与本次运行的 DealData 布局不是同一形状。

## 5. 先动哪 1 处、为什么

**先动的是「探针」，不是注解。**

理由：本卡已把洞收敛到唯一成员 `m_ManagerData`，但可用指令只覆盖到 `+7864`；剩余 9,640B 没有任何类内静态访问，而 PDB 的成员偏移与运行时统一差 9,640B，说明按 PDB 补 9,640B 会补错位。正确顺序是：

1. 对 `0xC72DC..0xCB73C` 做一次运行时布局探针（或补该类缺失函数的反编译语料），确认 `+7864` 之后是否有成员被访问；
2. 再按探针结果补 `st_Manager` 成员并确定尺寸；
3. 最后处理类型复用冲突（见 §6）。

不建议按 PDB 17504 直接改 `st_Manager`。

## 6. 与 `binary_size` 的关系

- **本卡结论不改 `binary_size=833340`**：洞是类尾未建模区，类尺寸已把整个 `m_ManagerData` 算进去（`0xC72DC+17504=0xCB73C`）；补成员不会改类尺寸。
- **改 `st_Manager` 会撞两个复用方**：`PropUI.m_PropData@0x58` 的下一个成员在 `0x164`（span 268），`EquipUI.m_EquipData@0x178` 的下一个成员在 `0x26C`（span 244）。把 `st_Manager` 尺寸改成 17504 会让这两个成员吞掉后续 17KB，必须先拆类型或另立 DealData 专用类型名。
- 因此本卡的「先动」不落在任何注解文件上，落在一次探针卡。

## 7. 复算命令

```bash
cd /home/peng/workspace/PAL3Decomp
python3 - <<'PY'
import json
reg=[c for c in json.load(open('data/status/struct_holes_20261125.json'))['classes'] if c['cls']=='DealData'][0]
d=json.load(open('data/status/dealdata_holes_20261130.json'))
h=d['holes'][0]
assert sum(x['bytes'] for x in d['holes'])==reg['hole_bytes']==17260
assert sum(x['bytes'] for x in h['subsegments'])==17260
assert int(h['end'],16)-int(h['start'],16)==17260
assert int(h['start'],16)-0xC72DC==244
assert 0xC72DC+17504==int(h['end'],16)
print('ok', d['total_bytes'])
PY
```

只读复核：

```bash
git status --porcelain -- data/annotations pal3/src
```

## 8. 没覆盖的

- `+7864..+17504` 的成员归属（需要探针）。
- PDB 与运行时 9,640B 偏移差的具体来源（PDB 前缀四组 `char[256][2][5]` vs 运行时的 256B 槽序列），本卡只记录现象与差额，未定谳。
- `PropUI`/`EquipUI` 侧 `st_Manager` 的 span（268/244）是否也应各自拆类型：属另两张卡。
