# R7 四类执行清单「需补证」段补齐

- 卡号：**#57**（tsk_01M8CPSG1FPHC6NTJWKSR4）
- 日期：2026-11-27
- 性质：**只读**（汇编文本 + 现版注解 + 已提交产物），不改注解、不跑 pipeline。
- 输入：`docs/audit/2026-11-27-propui-placement-exec-plan.md`（#48）、`docs/audit/2026-11-27-r7-placement-exec-plans.md`（#51）
- 输出：22 个「需补证」段逐段给出补证结论，并产出补证后的六列清单（§4）。

## 0. 结论摘要

22 段全部给出结论，没有一段悬空：

| 结果 | 段数 | 含义 |
|---|---|---|
| 升级到 A-/A | **8** | 构造器 + vtable + 尺寸三项都证到；其中 1 段另证到用途（属性栏头条框） |
| 升级到 B+ | **2** | 元素 vtable 已写、尺寸已证；宿主类名未在注解登记 |
| 判 B（类型或字段已证、语义名证不出） | **7** | 只写「尺寸 + 表/写点」，不硬安类名 |
| 证不出（零访问 / 零写点 / 归属不成立） | **5** | 写明原因与实施处理（留 gap，不落成员） |

一条实施纪律（贯穿全表）：**等级 B 及以下的行，实施卡不得把「拟用名」当成事实命名**，应按 §4「拟用名」列写占位名并在 struct 里留 `source` 说明；证不出的段直接留 gap，不建成员。

## 1. 复现命令（只读）

```bash
cd /home/peng/workspace/PAL3Decomp
# 段清单来源
sed -n '1,80p' docs/audit/2026-11-27-propui-placement-exec-plan.md
grep -n "需补证" docs/audit/2026-11-27-r7-placement-exec-plans.md

# 构造函数与写表（本节引用的行号均可在此复现）
grep -n "call    sub_4422E0" original/PAL3.exe.asm | head
grep -n "offset off_56AC70" original/PAL3.exe.asm
grep -n "offset off_56ACFC" original/PAL3.exe.asm
grep -n "offset off_56AC4C" original/PAL3.exe.asm
grep -n "offset off_56AC20" original/PAL3.exe.asm
grep -n "ds:off_56B674" original/PAL3.exe.asm
grep -n "\[esi+355FCh\]" original/PAL3.exe.asm
grep -n "\[esi+26764h\]" original/PAL3.exe.asm
grep -n "\[esi+70C8h\]" original/PAL3.exe.asm
```

实跑输出（摘要，原样）：

```
$ grep -n "ds:off_56B674" original/PAL3.exe.asm
164785:                mov     edx, ds:off_56B674[eax*4]
$ grep -n "\[esi+355FCh\]" original/PAL3.exe.asm
212799:                mov     [esi+355FCh], edi
217572:                cmp     eax, [esi+355FCh]
$ grep -n "\[esi+26764h\]" original/PAL3.exe.asm
187966:                lea     ebx, [esi+26764h]
$ grep -n "\[esi+70C8h\]" original/PAL3.exe.asm
163360:                mov     dword ptr [esi+70C8h], 3F800000h
166850:                fmul    dword ptr [esi+70C8h]
```

## 2. 补证前清册（22 段，原等级与缺什么）

| # | 类 | 段偏移 | 长度 | 原等级 | 缺什么 |
|---|---|---|---:|---|---|
| 1 | PropUI | 0x4A70 | 760 | C | 用途：5×152 的 5 个元素没有资产/文本证据 |
| 2 | PropUI | 0x545C | 152 | C | 类型？用途？只有构造/析构 |
| 3 | PropUI | 0x56CC | 152 | C | 用途：大量访问但无资产串 |
| 4 | PropUI | 0x605C | 152 | C | 用途：运行时设矩形，资产未绑 |
| 5 | PropUI | 0x6950 | 152 | C | 用途：运行时设矩形，资产未绑 |
| 6 | PropUI | 0x69E8 | 152 | C | 用途：同上 |
| 7 | PropUI | 0x6A80 | 152 | C | 用途：同上 |
| 8 | PropUI | 0x4778 | 84 | B- | 类名：84B 对象，表 0x56ACFC 属 308B 的 UI3DCtrl |
| 9 | PropUI | 0x4874 等 4 处 | 344 | B- | 元素 vtable 未核（0x4874/0x6BD0/0x6D3C/0x6EA4） |
| 10 | PropUI | 0x49CC | 164 | B- | 类名：表 0x56AC4C 属 2,176B 的 PalScript |
| 11 | PropUI | 0x5328 | 308 | B- | 类名：表 0x56AC20 属 244B 的 UIProgressBar |
| 12 | PropUI | 0x70B4 | 28 | C | 字段语义：4 个标量有读写但无名字 |
| 13 | MainPropUI | 0x32180 | 16 | C | 零访问 |
| 14 | MainPropUI | 0x341D4 | 16 | C | 零访问 |
| 15 | MainPropUI | 0x348A0 | 84 | B- | 类名（同 #8 的表） |
| 16 | MainPropUI | 0x355FC | 20 | B- | 语义：dword + 16B 尾 |
| 17 | EquipUI | 0x2C2B4 | 168 | B- | 语义：152B 容器 + 16B 尾 |
| 18 | EquipUI | 0x2D304 | 84 | B- | 类名（同 #8 的表） |
| 19 | EquipUI | 0x2F864 | 96 | C | 零访问 |
| 20 | EquipUI | 0x40FC4 | 80 | C | 类尾，零访问 |
| 21 | LineupUI | 0x25A58 | 128 | C | 归属：ctor 不写，唯一命中在共用构建函数 |
| 22 | LineupUI | 0x26764 | 64 | C | 语义：4×16B 写点，用途未定 |

## 3. 逐段补证

### 3.1 PropUI 0x4A70（760B）→ A-，用途同时证到

- **构造**：`asm:163266` `lea edx,[esi+4A70h]` 后以 `??_L` 建 5 个 `sub_4422E0`（`UIFrameContainer`，vtable `0x56ADD0`，size 152）。
- **用途证据（新增）**：`sub_46DF40` 内 `mov edx, ds:off_56B674[eax*4]`（**asm:164785**），索引来源 `[esi+46D4h]`；`off_56B674`（**asm:536440–536447**）依次为：

  ```
  UI\GameMainUI\Communal\AttFrameHead0
  ...AttFrameHead1 / 2 / 3 / 4
  ```

  逐元素 `sub_4426B0` 载图 + 虚表 `Create`（`call [edx+10h]`）+ `vtable[0]` ⇒ **属性栏头条框，5 档图标**。
- **结论**：类型 A-、用途 A-（形状证据链：索引→资产表→载图）。拟用名 `m_attrFrameHeads[5]`。

### 3.2 其余六个无资产 152B 容器（0x545C/0x56CC/0x605C/0x6950/0x69E8/0x6A80）→ A-（类型）

- **类型 A-**：全部由 `sub_4422E0` 构造（`UIFrameContainer`，size 152，vtable `0x56ADD0`），且析构走 `sub_442390`（deleting 三段式）。构造点分别在 `sub_46D140`（PropUI ctor）与 `sub_46DF40`（初始化）里。
- **运行时配置**：`sub_46DF40` 对它们逐个 `push 0A1h/0x201h` + 矩形（如 0x6950 的 `0xE8/0x184`@asm:164654、0x69E8 的 `0xE8/0x208`@asm:164669、0x6A80 的 `0x270/0x110h`@asm:164709），并调 `sub_4426B0` 载图（0x605C 前的 `ListFrame.tga` 系列、0x69E8 之后的 `Prop_word.tga`）。
- **用途证不出（部分）**：资产串与具体偏移的绑定需逐条核（同一段代码里连续处理多个容器，`edi` 在每条之间切换）；本卡只证到「运行时设矩形 + 载图」。
- **结论**：类型 A-；用途对 0x56CC/0x605C/0x6950/0x69E8/0x6A80 记「容器用途待逐条绑资产」（不写语义名），0x545C 连运行时配置都没有（只有构造/析构）⇒ 用途证不出。拟用名一律 `m_frame<偏移>`（占位）+ `source` 说明。

### 3.3 84B 控件（0x4778 / 0x348A0 / 0x2D304）→ B

- ctor `sub_43D830` 写表 `off_56ACFC`（**asm:96066 / 96111**）。
- 该表在注解里属于 `UI3DCtrl`（**size 308、19 员、max 0x128**）⇒ 同表不同尺寸。两种可能：表被 ICF 折叠，或注解尺寸有误；**两种情况下「表→类名」都不成立**。
- 结论：B（「84B 控件，表 0x56ACFC，类名证不出」）。拟用名 `m_ctrl84_<偏移>`；实施时若需真名，补做：该对象的方法归属（找以它为 this 的调用）或 IDA UDT readback。

### 3.4 344B 控件（PropUI 0x4874/0x6BD0/0x6D3C/0x6EA4）→ B+

- ctor `sub_43A770` 写表 `off_56AC70`（**asm:91334 / 91403**，`mov dword ptr [esi], offset off_56AC70`）。
- `0x56AC70` 在 `data/annotations/structs/*.json` 里只出现在 `EquipUI.json` / `RoleStatePanel.json` 的 note/引用中，**没有任何类登记该表** ⇒ 元素 vtable 已写（B+），但类名未登记。
- 结论：B+（「344B vtable 类，表 0x56AC70，类名未登记」）。拟用名 `m_button<偏移>`。

### 3.5 164B（0x49CC）→ B、308B（0x5328）→ B

- 164B：ctor `sub_43A160` 写表 `off_56AC4C`（**asm:90665 / 90729**）；该表注解属 `PalScript`（size 2,176、44 员、max 0x768）⇒ 不符。候选 `UIAnimateCtrl`（164B，无 vtable 注解）只是尺寸巧合，不能作证。
- 308B：ctor `sub_439030` 写表 `off_56AC20`（**asm:88890 / 88965**）；该表注解属 `UIProgressBar`（size 244、38 员、max 0xdc）⇒ 不符。
- 结论：均 B（「尺寸 + 表地址已证、类名证不出」）。

### 3.6 PropUI 尾标量 0x70B4–0x70D0（28B）→ B

- 写点（ctor `sub_46D140`，**asm:163354–163361**）：0x70B4/0x70B8/0x70BC/0x70C0/0x70C1/0x70C4/0x70C8=1.0f/0x70CC。
- 消费点：0x70B4 在 `sub_46ECC0` 换入换出（**asm:165217 / 165223 / 165230**）；0x70C0 在 `sub_46F650` 置 0/1（**asm:166475 / 166485**）；0x70C8 在 OnMessage `fmul [esi+70C8h]`（**asm:166850 / 166865 / 167028**）；0x70CC 读于 **asm:165090 / 163468**。
- 结论：字段真实且活跃，语义（计时/缩放/状态标志）证不出 ⇒ B。拟用名 `m_nState70B4` / `m_bFlag70C0` / `m_fScale70C8` / `m_nState70CC`（占位 + note）。

### 3.7 MainPropUI 0x355FC（20B）→ B

- ctor `sub_4909F0` 写 `[esi+355FCh] = -1`（**asm:212799**）；`sub_4947E0` 读 `cmp eax, [esi+355FCh]`（**asm:217572**）⇒ 选择索引/哨兵。
- 同段后 16B（0x35600 起）`[esi+35600h]` **零访问** ⇒ gap。
- 结论：B（`m_nSelectedIndex` 候选），16B 尾留 gap。

### 3.8 EquipUI 0x2C2B4（168B）→ A-（类型）

- 152B 容器由 `sub_4422E0` 构造（**asm:223766**），dtor（**asm:224246**）、`sub_49AEA0`（**asm:226522**）、`sub_49C9F0`（**asm:229276**）都以 `lea ecx,[esi+2C2B4h]` 作 this ⇒ 容器活跃。
- 后 16B（0x2C34C 起）零访问 ⇒ gap。
- 结论：A-（UIFrameContainer 152 + 16B 对齐），语义名证不出。

### 3.9 LineupUI 0x26764（64B）→ B+

- `sub_47ECB0`：`lea ebx, [esi+26764h]`（**asm:187966**），循环 4 次、每次按 16B 步长写 `[ebp+0]/[ebp+4]/[ebp+8]/[ebp+0Ch]`（**asm:187977–187984**，循环计数 `var_44 = 4`）。
- 结论：**4×16B 矩形**（写点 A、语义 B+）。拟用名 `m_rcTail[4]`。

### 3.10 证不出的 5 段

| 段 | 查过的消费面 | 结论与处理 |
|---|---|---|
| MainPropUI 0x32180 16B | `[esi+32180h]` 全 asm **0 命中**；ctor/dtor 无写 | 证不出（未使用的对齐/保留）⇒ 留 gap，不建成员 |
| MainPropUI 0x341D4 16B | `[esi+341D4h]` **0 命中**；ctor/dtor 无写 | 同上 |
| EquipUI 0x2F864 96B | `[esi+2F864h]` **0 命中**；ctor 只写前一个 152B 容器 | 证不出（对齐）⇒ gap |
| EquipUI 0x40FC4 80B | `[esi+40FC4h]` **0 命中**；类尾，ctor 最后写点止于 0x40FC4 之前 | 证不出（类尾保留）⇒ gap |
| LineupUI 0x25A58 128B | ctor/dtor 无写；唯一命中 `mov [esi+25A58h], edx` 在 **共用构建函数 `sub_4826A0`（asm:192945）**，而 LineupUI ctor 不调用该组函数 | 归属不成立 ⇒ 不能据此给 LineupUI 落成员；留 gap |

## 4. 补证后六列清单（22 行）

| # | 类 | 段偏移 | 长度 | 类型（补证后） | 拟用名 | 等级 | 证据指针 |
|---|---|---|---:|---|---|---|---|
| 1 | PropUI | 0x4A70 | 760 | UIFrameContainer[5]（属性栏头条框 5 档） | `m_attrFrameHeads[5]` | A- | 构造 asm:163266（`lea edx,[esi+4A70h]` + `??_L` 5×`sub_4422E0`）；索引 asm:164785 `off_56B674[eax*4]`；资产表 asm:536440（AttFrameHead0..4） |
| 2 | PropUI | 0x545C | 152 | UIFrameContainer | `m_frame545C`（占位） | A- | ctor `sub_46D140` / dtor `sub_46D4E0` 的 `sub_4422E0` / `sub_442390` |
| 3 | PropUI | 0x56CC | 152 | UIFrameContainer | `m_frame56CC`（占位） | A- | 构造 asm:163289；访问 asm:164858/165290/166217/166237/166291 |
| 4 | PropUI | 0x605C | 152 | UIFrameContainer | `m_frame605C`（占位） | A- | 构造 asm:163306；配置 asm:164384 起 |
| 5 | PropUI | 0x6950 | 152 | UIFrameContainer | `m_frame6950`（占位） | A- | 构造 asm:163327；矩形 asm:164654（0xE8/0x184，msg 0xA1） |
| 6 | PropUI | 0x69E8 | 152 | UIFrameContainer | `m_frame69E8`（占位） | A- | 构造 asm:163330；矩形 asm:164669（0xE8/0x208） |
| 7 | PropUI | 0x6A80 | 152 | UIFrameContainer | `m_frame6A80`（占位） | A- | 构造 asm:163333；配置 asm:164709（0x270/0x110，msg 0x110） |
| 8 | PropUI | 0x4778 | 84 | 84B 控件（表 0x56ACFC） | `m_ctrl84_4778` | B | ctor `sub_43D830` 写表 asm:96066/96111；表属 UI3DCtrl(308) |
| 9 | PropUI | 0x4874 等 4 处 | 344 | 344B vtable 类（表 0x56AC70） | `m_button<偏移>` | B+ | ctor `sub_43A770` 写表 asm:91334/91403；表无注解类登记 |
| 10 | PropUI | 0x49CC | 164 | 164B 控件（表 0x56AC4C） | `m_animCtrl`（占位） | B | ctor `sub_43A160` 写表 asm:90665/90729；表属 PalScript(2176) |
| 11 | PropUI | 0x5328 | 308 | 308B 控件（表 0x56AC20） | `m_modelView`（占位） | B | ctor `sub_439030` 写表 asm:88890/88965；表属 UIProgressBar(244) |
| 12 | PropUI | 0x70B4 | 28 | 4 个活跃标量 | `m_nState70B4/m_bFlag70C0/m_fScale70C8/m_nState70CC` | B | 写 asm:163354–163361；读 asm:165217/166475/166850/165090 |
| 13 | MainPropUI | 0x32180 | 16 | —— | （不建成员） | 证不出 | `[esi+32180h]` 0 命中；ctor/dtor 无写 |
| 14 | MainPropUI | 0x341D4 | 16 | —— | （不建成员） | 证不出 | `[esi+341D4h]` 0 命中 |
| 15 | MainPropUI | 0x348A0 | 84 | 84B 控件（表 0x56ACFC） | `m_ctrl84_348A0` | B | ctor `sub_43D830` 写表 asm:96066；表属 UI3DCtrl(308) |
| 16 | MainPropUI | 0x355FC | 20 | dword（选择索引/哨兵）+16B gap | `m_nSelectedIndex` | B | 写 asm:212799(-1)；读 asm:217572 `cmp eax,[esi+355FCh]` |
| 17 | EquipUI | 0x2C2B4 | 168 | UIFrameContainer(152)+16B gap | `m_frame2C2B4`（占位） | A- | 构造 asm:223766；dtor asm:224246；this 用法 asm:226522/229276 |
| 18 | EquipUI | 0x2D304 | 84 | 84B 控件（表 0x56ACFC） | `m_ctrl84_2D304` | B | ctor `sub_43D830` 写表 asm:96066/96111；表属 UI3DCtrl(308) |
| 19 | EquipUI | 0x2F864 | 96 | —— | （不建成员） | 证不出 | `[esi+2F864h]` 0 命中 |
| 20 | EquipUI | 0x40FC4 | 80 | —— | （不建成员） | 证不出 | `[esi+40FC4h]` 0 命中；类尾保留 |
| 21 | LineupUI | 0x25A58 | 128 | —— | （不建成员） | 证不出 | ctor/dtor 无写；唯一命中在 `sub_4826A0` asm:192945（共用构建层） |
| 22 | LineupUI | 0x26764 | 64 | 4×16B 矩形 | `m_rcTail[4]` | B+ | asm:187966 `lea ebx,[esi+26764h]`；循环 4×16B 写 asm:187977–187984 |

## 5. 给实施卡的三条规则

1. **A-/A 行**可按 §4 类型与拟用名直接落 struct；第 1 行的用途名可直接用（证据链完整）。
2. **B/B+ 行**只能落「尺寸 + 表地址/写点」事实，拟用名列是占位名，必须在 `source` 里写明「语义未证，占位」；不得把 `m_animCtrl`、`m_modelView` 这类猜测当已证语义。
3. **证不出行**一律留 gap（不建成员），在 struct 的 `note` 里记「0x…–0x… 未闭合：零访问/归属不成立」，避免下一轮再被当洞重查。

## 6. 未决（2 条）

1. 84B 控件（3 处）与 164B/308B 的**表地址共享**未裁：需 IDA UDT readback 或「以它为 this 的方法归属」才能定类名；本卡只到 B。
2. 六个 152B 容器的**资产串↔偏移绑定**未逐条核（同一代码块连续处理多个容器）；实施卡若需要语义名，按 §1 的 `sub_4426B0` 调用点逐条回溯。

## 7. 只读自证

- 本卡写面仅 `docs/audit/`：新增本报告；未修改任何 struct JSON、`pal3/src/`、基线或生成树。
- `git status --short` 中本卡相关只有 `?? docs/audit/2026-11-27-r7-backfill-evidence.md`；其余 M/?? 均为此前并发卡产物（ScreenEffect*/UITitle_JDHY/README/data/status 等）。
- 未运行 `python3 pipeline/cli.py` 的任何子命令；ASM 只做 `grep/sed` 读取。
