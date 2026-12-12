# 三处共享子对象尺寸修正工单（#685）

只读取证，不落库：不写 `data/annotations/**`，不跑 `codegen`。机器清单见 `data/status/size_correction_worklist.json`。

## 0. 结论

| 工单 | 类 | 现 size | 拟定 size | 判级 | 结论 | 缺什么 |
|---|---|---|---|---|---|---|
| W1 | `UIStatic` | 152 | **160** | A | **改 160（工单）**；`binary_size`+成员布局另卡落 | 0x54..0xA0 的成员布局重建；0xA0/0xA4 属派生类字段 |
| W2 | `UIListBox` | 72 | 1288 | **A** | **暂不改** | 元素内上界已到 ≥620；整对象 1288 缺成对下界/步长 |
| W3 | `MUIDialog` | 1288 | 1384 | B | **暂不改** | 0x500..0x568 的成员访问对 |

本卡只交工单与证据；表格里的“拟定 size”不是落库值。

## 1. 判据

- **上界指令**：访问末字节 ≥ 当前 size 的指令，说明当前 size 装不下。
- **下界指令**：访问末字节正好落在当前 size 内的指令，说明当前边界至少被用到。
- 两界必须都在同一对象/同一 this 语义下；不同对象、不同类的同名偏移不能拼接。
- **洞计数不能反推尺寸**：`[Holes]` 少 8B 可能只是相邻子对象排布差异；洞只作候选线索，不作出入库依据。
- 元素内部访问只能证明“元素至少多大”，不能证明“整个类多大”；整类 size 还需要对象级步长/构造上界。

## 2. W1 `UIStatic` 152 → 160

### 2.1 成对访问

下界（当前 152 内，末字节 0x98）：

```
0x004CC54F  d8 86 94 00 00 00   fadd DWORD PTR [esi+0x94]     ; UIStatic::Render
```

上界（越过 0x98，末字节到 0xa0）：

```
0x004CC562  d8 86 98 00 00 00   fadd DWORD PTR [esi+0x98]     ; UIStatic::Render
0x004CC568  d9 9e 98 00 00 00   fstp DWORD PTR [esi+0x98]
0x004CC575  d8 86 9c 00 00 00   fadd DWORD PTR [esi+0x9c]
0x004CC57B  d9 9e 9c 00 00 00   fstp DWORD PTR [esi+0x9c]
```

`0x94` 是当前最后一个已声明成员 `m_nTextW` 的起点；`0x98/0x9C` 已是 `152` 之外。三条连续访问同属 `UIStatic::Render`（`esi=this`），所以 **152 装不下，至少 160**。PDB `UIStatic` 也报 `size=160`（最后成员到 `+0x9c`）。

**再往上两对（派生类边界，不是 UIStatic 基类大小）**：

```
0x004CC588  d8 86 a0 00 00 00   fadd DWORD PTR [esi+0xa0]
0x004CC58E  d9 9e a0 00 00 00   fstp DWORD PTR [esi+0xa0]
0x004CC59B  d8 86 a4 00 00 00   fadd DWORD PTR [esi+0xa4]
0x004CC5A1  d9 9e a4 00 00 00   fstp DWORD PTR [esi+0xa4]
```

PDB：`+0xa0/+0xa4` 属 `UIStaticEX(192)`、`UIStaticRM(188)`、`UIStaticFlip(164)`、`UIStaticCB(164)` 的派生字段。因此 W1 仍判 `UIStatic=160`；`0xa0/0xa4` 是 #686 布局重建卡必须接住的边界，不能漏。

### 2.2 影响面

- 直接继承类 4：`UIStaticEX`、`UIStaticFlip`、`UIStaticRM`、`UIStaticCB`。
- 直接把 `UIStatic` 作成员/数组的类 48（值/数组 36）；覆盖 `CG_UI`、`PropUI`、`MagicUI`、`MUIDialog` 等。
- 改 size 前必须同时重建 `0x54..0xA0` 成员；只改 size 会触发成员越界/尾部未覆盖。下一张卡：**UIStatic 布局重建（0x54..0xA0）**。

### 2.3 check 两态

- 当前树：`0 new errors, 8 warnings — PASS`；S2 `231/231 ok`、sum 0。
- 改 size+布局后：**待实测**（本卡只读，不伪造预期）。

## 3. W2 `UIListBox` 72 → 1288

### 3.1 为什么不能直接改，判级为何是 A

PDB 报 `UIListBox=1288`，但 UIListBox 方法体内 `+0x4f8/+0x504` 访问仍是 0 命中；不过 `_disasm_cache.txt` 里有 **元素内部** 的 A 级访问，`0x33d48 = ml_FengList(0x33b74)+0x1d4`：

| 地址 | 指令 | 所属函数/类 |
|---|---|---|
| `0x00486B15` | `8d 8e 48 3d 03 00  lea ecx,[esi+0x33d48]` | `RenderTarget` |
| `0x00487217` | `8d 8e 48 3d 03 00  lea ecx,[esi+0x33d48]` | `RenderTarget` |
| `0x0048B2F4` | `8b 96 48 3d 03 00  mov edx,[esi+0x33d48]` | `MagicUI` |
| `0x0048B2FA` | `8d 8e 48 3d 03 00  lea ecx,[esi+0x33d48]` | `MagicUI` |
| `0x0048B311` | `8d 8e 18 3c 03 00  lea ecx,[esi+0x33c18]` | `MagicUI`（ml_FengList+0xa4） |
| `0x0048B323` | `8d 8e b0 3c 03 00  lea ecx,[esi+0x33cb0]` | `MagicUI`（ml_FengList+0x13c） |
| `0x0048B335` | `8d 8e e0 3d 03 00  lea ecx,[esi+0x33de0]` | `MagicUI`（ml_FengList+0x26c） |
| `0x0048E233` | `8b 96 48 3d 03 00  mov edx,[esi+0x33d48]` | `CameraCtrl` |
| `0x0048E239` | `8d be 48 3d 03 00  lea edi,[esi+0x33d48]` | `CameraCtrl` |
| `0x0056332F` | `81 c1 48 3d 03 00  add ecx,0x33d48` | 未归因函数（附近无 function_identity 行） |
| `0x0056392F` | `81 c1 48 3d 03 00  add ecx,0x33d48` | 未归因函数（附近无 function_identity 行） |

结论：

- **判级 A**：元素内最高访问到 `0x33de0`（+0x26c），读/lea 至少覆盖 `+0x270=624`，所以 72B 的元素装不下；这是 A 级上界。
- **结论仍“暂不改”**：上界 ≥620 只能说明元素至少 620B，不能证明整对象就是 1288；缺同一 `UIListBox` 对象的成对下界/数组步长。PDB 1288 仍只作 B 级线索。

### 3.2 拆分形态与“只给 A 级步长”的类

- 现有 72B 类型改名 `UIListBoxBase`；
- 新建 `UIListBox`（1288）只给 A 级步长；
- 19 个当前直接继承类 base 不动（卡面历史 21 含 2 个已解除 bases 的类；不考古、不凑）。
- **只给 A 级步长、不给整对象 1288 的三类**：`MagicUI`、`CameraCtrl`、`RenderTarget`。它们访问的是 `0x33c18/0x33cb0/0x33d48/0x33de0` 这些元素内部偏移；元素步长 `0x508` 可作 A 级数组步长，整对象 size 仍是未定。

### 3.3 继承类清单（当前树 19）

`SaleUI`、`EquipUI`、`LineupUI`、`CCBStage`、`SkillUI`、`CCBUICtrl`、`MainPropUI`、`StateUI`、`UIScenePanel`、`MainEquipUI`、`UICoverFrm`、`RoleStatePanel`、`CScreenMode`、`CCBUIPanel`、`CCBRoleState`、`CCBUI`、`UITitle_ArcSave`、`UITitle_YXXX`、`SwordUI`。

### 3.4 7 个 `ml_*List` 的 A 级步长线索

| 名称 | 所在类/偏移 | 步长 | 来源 |
|---|---|---|---|
| `ml_SpeList` | `MagicUI 0x3366c` | `0x508` | MagicUI `known_members` + #683 洞表相邻项 |
| `ml_FengList` | `MagicUI 0x33b74` | `0x508` | 同上 |
| `ml_LeiList` | `MagicUI 0x3407c` | `0x508` | 同上 |
| `ml_ShuiList` | `MagicUI 0x34584` | `0x508` | 同上 |
| `ml_HuoList` | `MagicUI 0x34a8c` | `0x508` | 同上 |
| `ml_TuList` | `MagicUI 0x34f94` | `0x508` | 同上 |
| `ml_SuangList` | `MagicUI 0x3549c` | `0x508` | 同上 |

另：`MainEquipUI ml_Equiplist@0x316b0`、`PropUI ml_ListProp@0x6474`，单列不混 7。

### 3.5 check 两态

- 当前：`0 new errors, 8 warnings — PASS`；S2 231/231、sum0。
- Base 拆分后：**待实测**（不直接改 `binary_size`）。

## 4. W3 `MUIDialog` 1288 → 1384

### 4.1 证据状态

- PDB 报 `MUIDialog=1384`，但 MUIDialog 方法内访问 `0x500..0x568` 的指令 **0 命中**；7 个 96B 尾洞只是候选线索。
- 没有同一 this 的上/下界成对访问 ⇒ **结论：暂不改**；缺“0x500..0x568 的成员访问对”。

### 4.2 影响面

- 直接继承类 **0**（`bases=[]`；明确写“无继承类”）。
- 直接把 `MUIDialog` 当成员类型的槽 **22** 个，分布于 `UIBigMap`、`MagicUI`、`Comp_DonateUI`、`MainEquipUI`、`CG_UI`、`UIChatRest`、`TaskBookUI`、`PropUI`。
- 若将来改 size，这 22 个值成员/数组的步长全部受影响。

### 4.3 方法说明：洞计数为什么不能反推尺寸

MUIDialog 的 7 个 96B 尾洞只说明“候选区域约 96B”，但既没有 `+0x568` 的访问，也没有数组步长；`1288+96=1384` 只是 PDB 的 B 级线索引出的算术，不能证明真实对象到 1384。故本卡判暂不改，不用洞计数凑 size。

### 4.4 check 两态

- 当前：`0 new errors, 8 warnings — PASS`；S2 231/231、sum0。
- 改后：**待实测**（本卡未改）。

## 5. 复现与边界

```bash
python3 pipeline/cli.py check --no-write
```

- 指令原文：`data/status/_disasm_cache.txt`，地址 `0x004CC54F/0x004CC562/0x004CC575/0x004CC588/0x004CC59B`，以及 `0x0048B2F4/0x0048E233/0x0056332F` 等。
- PDB 布局：`data/pdb/pdb_export.json` 的 `classes` 中 `UIStatic/UIListBox/MUIDialog`。
- 只读：本卡未写 `data/annotations/**`，未跑 `codegen`；共享树其他人的改动不在本卡范围。
