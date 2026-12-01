# 三方 vtable 归属裁决：UISceneMap / RoleAtt / 0x450DC0（零落地）

卡：`tsk_01M8N488MZH5SBZQR10F93`（#178）。只读裁决，**未改任何注解、未跑 apply/export/codegen/probe/match**。
数据文件：`data/status/vtable_ownership_3way_20261202.json`。

## 1 现场与对象状态

| 对象 | binary_size | 当前 vtables | bases | methods |
|---|---|---|---|---|
| `UISceneMap`（`structs/UISceneMap.json:3`） | 1108 | `0x0056b0b4`，7 槽 | `UIWnd@0` | 19 |
| `RoleAtt`（`structs/RoleAtt.json:3`） | 852 | `0x0056b140`，10 槽 | 无 | 27 |
| `UIGameOver`（`structs/UIGameOver.json:3`） | 232 | **无 vtables 字段** | `UIFrameWnd@0` | 7 |

- `git status --porcelain data/annotations/` 仅有 #173 遗留的 ` M globals.json`（非本卡写入）。
- 三张表的写入点：`0x44FFE0`（`0x450012 mov [esi],0x56b0b4`）、`0x450090`（`0x4500ad` 同址写入）、
  `0x450DC0`（`0x450e59 mov [esi],0x56b14c` + `0x450e5f mov [esi+0x48],0x56b140`）。

## 2 原始字节：`.rdata` dword 序列

PE 节表映射后直读（脚本内联在会话里，可复跑：读 `original/PAL3.exe`，按节表 section.VirtualAddress/RawAddress 线性映射）：

```
0x56b13c  0x41400000   ← 前一张表的终止哨兵
0x56b140  0x451800     ← 候选表 A[0]
0x56b144  0x450f80     ← 候选表 A[1]
0x56b148  0x4af760     ← 候选表 A[2]
0x56b14c  0x451740     ← 0x56b140 + 0x0C
0x56b150  0x4512f0
0x56b154  0x4515e0
0x56b158  0x451320
0x56b15c  0x445b90
0x56b160  0x450e90
0x56b164  0x4515a0
0x56b168  0x41400000   ← 终止哨兵
```

关键点两条，都必须同时成立：

1. **`0x56b168` 的哨兵证明 `0x56b14c` 起是一张完整 7 槽表**（`0x451740,…,0x4515a0`）。
2. **`0x56b148` 与 `0x56b14c` 之间没有哨兵**。但本仓实测哨兵并不普遍——`0x56abe0` 之后就是代码地址 `0x434d50`，`0x56abd4` 之后是 `0x438100`。所以「无哨兵」不能用来证明两段是同一张表；判定要靠**槽体语义**（下一节）。

## 3 逐槽证据：函数体最大 this 偏移

方法：`function_identity.json` 的 `rows[].size` 取每槽的精确函数长度，在 `_disasm_cache.txt` 里截取
`[va, va+size)` 指令，正则取 `[esi/edi/ecx/edx+0xNN]` 的最大位移并保留指令原文。

### 表 A：`0x56b140`（3 槽候选）

| 槽 | 槽函数 | size | 最大 this 偏移 | 指令原文 |
|---|---|---|---|---|
| 0 | `0x451800` | 8 | 无 | `sub ecx,8; jmp …` 调整 thunk 形态 |
| 1 | `0x450f80` | 11 | 无 | 无成员访问 |
| 2 | `0x4af760` | 3 | 无 | 无成员访问（identity 记 PalScriptWaitObj 共享） |

⇒ **判不了类**（三槽都是 thunk/空体，没有成员访问）。但可以判「它不是 UISceneMap 那张表」：
UISceneMap 的 7 个虚函数在 `0x56b14c`，如果 A 表是同一张表的前 3 槽，主 vptr 就不该写成 `0x56b14c`。

### 表 B：`0x56b0b4`（7 槽，现挂 UISceneMap）

| 槽 | 槽函数 | size | 最大偏移 | 指令原文 |
|---|---|---|---|---|
| 0 | `0x445e70` | 37 | `0x38` | `0x445e7b mov edx,[ecx+0x38]` |
| 1 | `0x450230` | 114 | **`0xE4`** | `0x450234 fld [esi+0xe4]` |
| 2 | `0x4501a0` | 136 | **`0xE4`** | `0x4501f0 fld [esi+0xe4]` |
| 3 | `0x408bd0` | 1 | 无 | `ret` 形态 |
| 4 | `0x445b90` | 87 | `0x3c` | `0x445be0 mov [esi+0x3c],eax` |
| 5 | `0x450070` | 30 | 无 | 无成员访问 |
| 6 | `0x445d10` | 5 | 无 | 无成员访问 |

⇒ 最大偏移 `0xE4` ⇒ 类尺寸 ≥ `0xE8` = **232**，与 `UIGameOver.binary_size=232` **精确对齐**；
与 `UISceneMap(1108)` 不符（UISceneMap 的成员在 `0x444/0x448/0x450` 一带，见 #139）。

### 表 C：`0x56b14c`（7 槽，哨兵定界）

| 槽 | 槽函数 | size | 最大偏移 | 指令原文 |
|---|---|---|---|---|
| 0 | `0x451740` | 95 | `0x388` | `0x45175e mov ebp,[esi+0x388]` |
| 1 | `0x4512f0` | 37 | `0xFC` | `0x451303 cmp [esi+0xfc],0x2` |
| 2 | `0x4515e0` | 327 | **`0x450`** | `0x451685 mov [esi+0x450],0x1` |
| 3 | `0x451320` | 51 | `0x250` | `0x45133b mov eax,[esi+0x250]` |
| 4 | `0x445b90` | 87 | `0x3C` | `0x445be0 mov [esi+0x3c],eax` |
| 5 | `0x450e90` | 30 | 无 | 无成员访问 |
| 6 | `0x4515a0` | 52 | 无 | 无成员访问 |

⇒ 最大偏移 `0x450` ⇒ 类尺寸 ≥ `0x454` = **1108**，与 `UISceneMap.binary_size=1108` **精确对齐**；
`RoleAtt(852)` 装不下 `[esi+0x450]`。

## 4 三问逐条回答

### ① `0x450E59 mov [esi],0x56b14c` 写的是表起点还是 slot3？

**表起点。** 判据不靠注释，靠两条：

- `.rdata` 对齐：`0x56b14c = 0x56b140 + 0x0C`，且 `0x56b168` 有哨兵，`0x56b14c..0x56b164` 恰是 7 个 dword；
- 槽体语义：这 7 槽最大访问 `[esi+0x450]`，只有 `binary_size=1108` 的 `UISceneMap` 放得下。

同时 `0x450e5f mov [esi+0x48],0x56b140` 写的是**次基类子对象（+0x48）的 vptr**，指向另一张 3 槽表。
两条写入是对的：主表 7 槽 + 次表 3 槽，两张表在 `.rdata` 里紧挨（无哨兵）是完全正常的布局。

### ② `RoleAtt.json:732/775` 的「真表 0x56B140、0x56B14C=slot3 错切」是否成立？

**不成立。** 该注记把两张相邻表连读了：`0x56b140` 后 3 个 dword 是次基类表，`0x56b14c` 起 7 个 dword 是
UISceneMap 的主表。`RoleAtt(852)` 容不下 `[esi+0x450]`，所以 10 槽读法在语义上也站不住。
（`RoleAtt` 自身究竟该挂哪张表，本卡不下结论；只能确定「不是这 10 槽连读」。）

### ③ `0x44FFE0` / `0x450DC0` 与两张表的关系

| ctor | 写入 | 归属 |
|---|---|---|
| `0x44FFE0`（size 142） | `0x450012 mov [esi],0x56b0b4` | **UIGameOver ctor**（#174 已定 232B；槽体最大 `0xE4` 与 232 精确对齐） |
| `0x450090` | `0x4500ad mov [esi],0x56b0b4` | 同表写入点（与 UIGameOver 同面） |
| `0x450DC0`（size 197） | `0x450e59 [esi]=0x56b14c`、`0x450e5f [esi+0x48]=0x56b140`、`0x450e66 [esi+0x44]=1`、`0x450e6d [esi+0x448]=0` | **UISceneMap ctor**（`UIGameFrm+0xF40` 的子对象，调用点 `0x44EFB1`） |
| `0x450EB0` | `0x450ED1/0x450ED7` 同两表写入 | UISceneMap dtor |

⇒ `0x56B0B4` 与 UISceneMap **没有任何写入关系**；当前 `UISceneMap.json` 挂 `0x56B0B4` 是错挂。

## 5 裁决：三半拆开——UISceneMap=A、UIGameOver=A、RoleAtt=C

### 5.1 UISceneMap → A（挂错表，需换）

- `UISceneMap.json` 的 `vtables[0].addr` 应为 **`0x0056b14c`**，7 槽依次
  `0x451740, 0x4512f0, 0x4515e0, 0x451320, 0x445b90, 0x450e90, 0x4515a0`。
- 依据：表 C 最大 `[esi+0x450]` ⇒ 类 ≥1108，与 `UISceneMap.binary_size=1108` 对齐；且 `0x450DC0` 是该对象 ctor。

### 5.2 UIGameOver → A（需补表）

- `0x56B0B4` 属 **UIGameOver**（7 槽体最大 `[esi+0xE4]` ⇒ 232 精确对齐；`0x44FFE0`/`0x450090` 写它）。
- 但 `UIGameOver.json` 目前**没有 vitables 字段**，换表落地后必须补，否则 `0x56B0B4` 变成无主表。
- 连带：`UISceneMap.json` 的 `Render`/`Update` 两方法名附着在 `0x450230`/`0x4501a0`（最大访问 `0xE4`），属 232B 类
  ⇒ 方法归属应移到 UIGameOver；本卡只指出、不落地。

### 5.3 RoleAtt → C（证据不足）

- 只能判「`0x56B14C` 起的 7 槽属 UISceneMap」，**不能**由此反推 `0x56B140` 三槽属于谁：
  三槽函数体（`0x451800` size 8、`0x450f80` size 11、`0x4af760` size 3）全是 thunk/空体，**没有任何成员访问**，
  按「最大偏移 ≤ 类尺寸」判据是**判不了类**。
- 因此**不写**「RoleAtt.json slots 10→3」：那等于把一张判不了类的表按位置判给 RoleAtt(852B)，与证据冲突。
- 可做的最小动作只有「删除/停用 10 槽连读」这一读法本身（改 note 说明其后 7 槽属 UISceneMap），
  **不改 RoleAtt.json 的槽归属**。`0x56B140` 三槽的归属留作待裁，缺的探针见 §6。

## 6 最小下一步与给 lead 的裁量请求

**落地卡（只做 5.1 + 5.2）**，每步 `card_gate`：

1. `UISceneMap.json`：`vtables[0].addr 0x0056b0b4 → 0x0056b14c`，slots 换成表 C 的 7 个 VA。
2. `UIGameOver.json`：补 `vtables: [{addr: 0x0056b0b4, slots: 表 B 7 个 VA}]`。
3. （可选、同卡）把 `UISceneMap.json` 的 `Render`/`Update` 方法移交 UIGameOver。

**RoleAtt（C 态）的探针缺口**，要开卡时写清这三条：

- `0x56B140` 三槽的函数体特征：`0x451800`/`0x450f80`/`0x4af760` 各自是否是 `sub ecx,N; jmp` 形 thunk，N 是多少；
- RoleAtt 的 vtable 写入点：全库找 `mov [reg],0x56b140` 或 `0x56b14c` 之外的写入，确认是否有第三个类复用该表；
- RoleAtt 的构造序列：谁 `operator new` 852B 后调用哪个 ctor，ctor 里写的是哪张表。

**给 lead 的一句话**：本卡最终是 **A/A/C 拆分**——UISceneMap 要换表（`0x56b14c`）、UIGameOver 要补表（`0x56b0b4`），
RoleAtt 只能确认「10 槽是连读、其后 7 槽属 UISceneMap」，不能确认那张 3 槽表归谁。落地卡请把前两件放一起，
否则中间态会出现「一张有函数体的表没人挂」；RoleAtt 的 3 槽归属另开探针卡。
