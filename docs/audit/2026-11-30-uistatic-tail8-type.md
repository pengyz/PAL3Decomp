# UIStatic 尾 8B（+0x98/+0x9C）类型设计与 160 落地

承接 #116 根因（`UIStatic` 尾 8B 标 `unsigned char[8]` 会让成员位移后的表达式换源类型）。
本卡两段：①站点普查与类型裁决；②按 39 类闭包重放 152→160。

## 0 结论先行

- **类型裁决 = 两个 DWORD 标量（`int[2]` 视图），不做 union**：全库 `+0x98/+0x9C` 里没有任何一条函数指针调用落在 UIStatic 实例上（唯一 `call [reg+0x98]` 已排除，见 §2.2），因此 union 里的 `void (*)()` 视图没有证据支撑。
- **落地仍被阻断，且阻断点已从「尾 8B 类型」推进到「相对成员基址的裸算术」**：改用 `int[2]` 后 MainEquipUI 自身错 8→仍为 8（其中 2 条与基线相同、6 条为位移后新增），新错形态是
  `*((_DWORD *)&this->mb_SortDefault + 810)`、`((void (*)(...))m_fonttype[4])` 这类**以已位移成员为基址的裸偏移表达式**，其类型/目标在成员 +8 后不再成立。
- 按 checklist5 的约定「若证明必须动 `pipeline/gen/`，单列阻断交 lead」，本卡提交 §3 的阻断证据，不自行跨层。
- **2026-11-29 22:55 定谳更正（lead 裁定 A）**：本节与 §1–§4 中以 `UIStatic=160` 为前提的内容**已作废**（见 §5 与 §5 前的定谳框）；`UIStatic=152` 是唯一成立尺寸，尾 8B 在 152 下不存在。

## 1 站点普查（全库上界）

数据：`data/status/_disasm_cache.txt`（objdump，`ADDR:\tBYTES\tINSN`），匹配 `[reg+0x98]`/`[reg+0x9c]`。

| 类别 | 条数 | 代表指令 |
|---|---|---|
| 读 / 取址（mov/cmp/lea） | 378 | `0x403189 mov eax,[ecx+0x98]`、`0x4073af cmp eax,[esi+0x9c]` |
| 写（mov [mem],reg） | 177 | `0x40e1fc mov [esi+0x98],eax`、`0x40e204 mov [esi+0x9c],ecx` |
| 浮点 | 86 | `0x41227c fstp [esi+0x98]`、`0x415633 fsub [esi+0x98]` |
| 其他（imul/fild/dec） | 9 | `0x421343 imul eax,[edi+0x98]`、`0x518827 fild [eax+0x9c]` |
| 间接调用 | 1（已排除） | `0x4c650f call [edx+0x98]` |

**归因警示**：按偏移统计不能等同 UIStatic 实例访问。命中最多的是
`CEffMgr::sub_4D22F0`(52 处)、`UIScene::sub_43CDF0`(13)、`CCBPanelSlot::sub_442FF0`(13)，
这些类的 `+0x98` 是各自成员；`UIStatic` 的 8 字节只是同一偏移上的一个实例。
完整表见 `data/status/uistatic_tail8_sites_20261130.json`。

## 2 尾 8B 的实际用法

### 2.1 锚点指令：是 rect 的右下角

```text
46ea67: lea edi,[esi+0x4874]          ; rect 之后的下一个成员
46ea6d: lea eax,[edx-0x32]
46ea70: lea edx,[esi+0x4864]          ; rect.left
46ea76: mov [esi+0x4868],eax          ; rect.top
46ea7f: mov [edx],ecx                 ; rect.left 写入
46ea81: add ecx,0x26
46ea84: mov [esi+0x486c],ecx          ; +0x98
46ea8a: mov cl,[esi+0x70d8]
46ea90: mov [esi+0x4870],eax          ; +0x9C
```

`esi+0x4864/0x4868/0x486C/0x4870` 是**同一块 RECT 的四个 DWORD**（`m_Flag@0x47D4` 的 +0x90/+0x94/+0x98/+0x9C）。这解释了为什么两个值总是成对出现：它们是右下角坐标，不是两个独立标志。

### 2.2 没有函数指针证据

全库唯一一处 `call [reg+0x98]`：

```text
4c64f7: mov ecx,[0xbfda60]
4c6506: mov eax,[ecx+0x718]
4c650d: mov edx,[eax]
4c650f: call [edx+0x98]        ; 虚表槽 +0x98（第 38 槽）
```

位于 `0x4c6460 CEffectSystem::IsVisible`，是管理器接口的虚调用，与 UIStatic 实例无关。

### 2.3 类型裁决

- 选 **`int[2]`（两个 DWORD 标量视图）**：与 §2.1 的 `mov DWORD` 写、§1 的读/cmp/浮点使用一致；PropUI 侧同名偏移原本就按 `int` 标注（`m_nTodo_486C/4870`），视图一致。
- **不选 union**：union 的 `void (*)()` 视图缺证据（§2.2）；`void *` 视图也没有「指针存值」用例。
- 命名：语义未定（rect 的右下角，但归属字段名未证），按项目规则保留 `m_unk_0x98`（`m_unk_<hex>` 是允许的诚实名；`m_unk_0x98` 不作为 union 成员占位使用）。

## 3 落地复验（阻断证据）

重放脚本：`/tmp/ccct116_shift.py` 的 `int[2]` 变体 + 基类传递补丁（6 类、21 处位移）。

| 步骤 | 结果 |
|---|---|
| `tools/run_apply_export_idalib.py` | RC=0、FATAL=0、`Exported: 3584` |
| `codegen all --skip-probe` | RC=0 |
| scoped probe `MainEquipUI.cpp` | **fail，8 错** |

8 条错（`/tmp/c121_probe.json`）：

```text
90   C2440 '=' : cannot convert from 'const int' to 'enum UIButton::UIBUTTON_STATE'
285  C2664 'void (char *,int,unsigned long *,MainEquipUI *)' : param 1 'unsigned char *' -> 'char *'
1542 C2664 ... 'unsigned char *' -> 'char *'
1685 C2664 ... 'unsigned char *' -> 'char *'
2841 C2664 ... 'unsigned char *' -> 'char *'
3101 C2440 'type cast' : cannot convert from 'class Parent_Data' to function pointer
3184 C2664 ... 'unsigned char *' -> 'char *'
3232 C2664 ... 'unsigned char *' -> 'char *'
```

**不是语料陈旧**：在新布局已 apply 的 IDB 上按类重导出
（`EXPORT_CLASS=MainEquipUI EXPORT_OUTDIR=/tmp/c121_scoped … --export-only`，21 函数、RC=0），
把 21 份 `decompiled_c` 覆盖进 `asm/pal3/decomp/` 后重跑 `codegen cpp MainEquipUI`，
8 条错**逐条相同**（`/tmp/c121_probe2.json`）。

**机理（新错形态）**：生成文本里出现以已位移成员为基址的裸偏移：

```cpp
LOBYTE(v5) = *(_BYTE *)(*((_DWORD *)&this->mb_SortDefault + 810) + 4000);   // L285
((void (*)(Parent_Data **, int, int *, MainEquipUI *))m_fonttype[4])(...);   // L3101
```

`mb_SortDefault`、`m_fonttype` 因 UIStatic 160 各后移 8 字节，而表达式里的 `+810`、`[4]`
是相对旧基址的常量 ⇒ 目标地址与类型都不再等价。**这不是注解层能修的**：注解只能改类型/偏移，
无法改写 Hex-Rays 生成的裸偏移常量（改写等于改 codegen 输出语义）。

## 4 阻断与建议

- 按 checklist5，阻断点为 `pipeline/gen/` 层：需要让 codegen 在成员基址位移时，把
  `(member_base + const)` 的常量按 Δ 调整（或改为按目标地址重解析成员），否则任何
  UIStatic 160 落地都会在同一批裸偏移表达式上炸。
- 本卡可交的部分：§1 站点表（JSON）、§2 类型裁决、§3 复验与阻断证据。
- 树状态：已还原（`UIStatic=152`、`UIParticle=584`、structs `git status` 空），
  IDB 已按基线重新 apply/export（RC=0），`MainEquipUI` 2 条自身错（L1103 C2113、L3029 C2664）
  与 6 条外部头文件错（`UIButton.h:27`/`UIStaticFlex.h:19` 的枚举类型缺失，另一条线引入）。

## 5 反证：`UIStatic=160` 与二进制地址闭合冲突（2026-11-29 夜补）

> **定谳（2026-11-29 22:55，lead 裁定 A）**：`UIStatic=160` 这条线**作废**；本文件 §1–§4 中凡以「160 落地」为前提的结论（尾 8B 存在、段②39 类重放、MainEquipUI≤2 错硬线）**一并作废**，仅保留为实验记录。`UIStatic=152` 是唯一成立的尺寸。

本节回答「尾 8B 是什么类型」之外更前置的问题：**UIStatic 到底是 152 还是 160**。
两条独立证据同时指向 152，160 站不住。

### 5.1 地址闭合：`MainEquipUI` 的 `+0x28290` 访问

`MainEquipUI_InitMainEquipUI`（0x479890）原文（`data/status/_disasm_cache.txt`）：

```
4798e0: 8b 96 90 82 02 00   mov edx,[esi+0x28290]
4798ec: 8d ae 90 82 02 00   lea ebp,[esi+0x28290]
479923: ff 52 10            call [edx+0x10]
```

按 152 布局（注解原文：`me_Role@0x22148`、`me_RoleState` 9372、`m_RoleAttEqual@0x1604`、
`UIStatic[10]` 元素 152、`pDebugTex@0x44`）：

```
0x22148 + 2*0x249C + 0x1604 + 3*0x98 + 0x44 = 0x28290   ✓ 精确命中
```

按 160 布局（`me_Role@0x22150`、`me_RoleState` 9612、`m_RoleAttEqual@0x16A4`、元素 160）：

```
0x22150 + 2*0x258C + 0x16A4 + 3*0xA0 + 0x44 = 0x28530   ✗ 差 0x2A0（0x28530−0x28290）
```

⇒ 160 布局下这条指令差 0x2A0、访问的字段换了对象，Hex-Rays 因此解成 `m_RoleAttCng[6].m_mouseoff`
（uchar），直接产生 6 条 C2664（`unsigned char *` 收 `char *`）。这是**布局前提错误**，
不是注解链需要修。

### 5.2 #80 的两条「+0x98/+0x9C 写入」实为下一个成员

写入点 `0x46ea84`/`0x46ea90` 位于 `0x0046df40 PropUI::InitPlayerList(int)`。**152 布局下**
的反编译原文（`asm/pal3/decomp/PropUI_InitPlayerListint_0046df40.json`，该文件 mtime 22:15、
对应基线 152）逐行是：

```
471     v49 += 38;
472     this->m_nTodo_486C = v49;        ← 0x46ea84 mov [esi+0x486C],ecx
473     LOBYTE(v49) = this->mb_OK.m_caption[96];
474     this->m_nTodo_4870 = v50 + 48;   ← 0x46ea90 mov [esi+0x4870],eax
```

同文件 469/470 行是 `m_Flag.m_nTextW`（`m_nTextW@0x94` ⇒ `0x47D4+0x94=0x4868`，对应
`0x46ea76 mov [esi+0x4868],eax`）与 `m_Flag.m_FVF`（`@0x90` ⇒ `0x4864`，对应
`0x46ea7f mov [edx],ecx`，edx=esi+0x4864）。四条写点与四个成员一一对齐，**不再有「哪两行是
160 实验态」的歧义**。而 `PropUI.json` 里：

```
0x47d4  m_Flag          UIStatic     ← 0x47D4 + 0x98 = 0x486C，正好是它的末尾
0x486c  m_nTodo_486C    int
0x4870  m_nTodo_4870    int
0x4874  m_OutFrameT     UIStatic
```

⇒ `[esi+0x486c]`/`[esi+0x4870]` 是 PropUI 自己的两个 int 成员，不是 `UIStatic+0x98`；
`m_Flag` 以 152 字节零间隙结束。160 会让 `m_Flag` 压住 `m_nTodo_486C`。

### 5.3 PDB 说 160 为什么不作数

`data/pdb/pdb_export.json` 对 UIStatic 记录 160B，但 PDB 来自 **PAL3A** 构建，不是 PAL3.exe。
#92 的对账已证：887 对同名函数中仅 14 对同址 ⇒ 两个构建的类布局不可互相反推。
因此「PDB 160 / PAL3 实测 152」= 跨构建差异，**禁止**按 PDB 重开 160 线路。

### 5.4 结论

- `UIStatic=152` 由「地址闭合 + 成员表零间隙」双重确认；`UIStatic=160` 的两条所谓直接证据
  都是把**下一个成员的偏移**误读成 UIStatic 的尾巴。
- 因此本卡的原始目标（尾 8B 类型设计）**前提不成立**：152 布局下尾 8B 不存在。
  建议本卡收口为「152 定谳 + 160 反证」，`MainEquipUI.cpp` 回到基线 2 条自身错；
  `m_fonttype[4]`（C2440）与 `const int→UIBUTTON_STATE`（C2440）另开小修。
- 复跑（两行，152 命中 / 160 差 0x2A0）：
  ```bash
  python3 -c "print(hex(0x22148 + 2*0x249C + 0x1604 + 3*0x98 + 0x44))"   # 0x28290 命中
  python3 -c "print(hex(0x22150 + 2*0x258C + 0x16A4 + 3*0xA0 + 0x44))"   # 0x28530 差 0x2A0
  ```
- 5.2 复跑：`python3 -c "import json;c=json.load(open('asm/pal3/decomp/PropUI_InitPlayerListint_0046df40.json'))['decompiled_c'].splitlines();print(c[471]);print(c[473])"`
  应打印 `this->m_nTodo_486C = v49;` 与 `this->m_nTodo_4870 = v50 + 48;`。
