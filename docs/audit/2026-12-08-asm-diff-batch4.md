# #558 asm diff 第四批：四单元三分类与注解处方

> 范围：`CCBSkillWindow`、`CCBStageEffect`、`CEffCylinder`、`CEffShock`。
> 性质：只读分析。本卡**没有**改 annotation、没有跑 codegen/probe；以下 A 类均为待落地处方，不是已生效结论。
> truth 来源：盘上 `data/status/asm_diff_batch4/<unit>.json`（2026-12-04 V5 批次，沿用旧 truth）；我方 = 本卡用 MSVC6 `/O2 /Ob2 /Oi /Ot /Oy` 复编的 `.cod`。
> 复跑：`python3 data/status/asm_diff_batch4/compile4.py && python3 data/status/asm_diff_batch4/diff4.py`
> 机检明细：`data/status/asm_diff_batch4/diff_detail_20261208.json`（33 个 diff 函数、9 条 A 处方）。

## 1. 四数总表

| 单元 | same | reloc_only | diff | missing | truth 函数数 | diff 函数 |
|---|---:|---:|---:|---:|---:|---:|
| CCBSkillWindow | 0 | 3 | 4 | 0 | 7 | 4 |
| CCBStageEffect | 0 | 0 | 4 | 0 | 4 | 4 |
| CEffCylinder | 0 | 2 | 15 | 0 | 17 | 15 |
| CEffShock | 0 | 2 | 10 | 0 | 12 | 10 |
| **合计** | **0** | **7** | **33** | **0** | **40** | **33** |

diff 对齐差异对共 **1059** 条（`/tmp/asm558/diff_pairs.txt` 1096 行 = 1059 条差异行 + 37 个单元/函数头；JSON 只存逐函数计数与分类，不内嵌 1059 行原文）。

## 2. 三分类口径

- **A 注解可修**：truth 的绝对地址/`this+disp` 访问与 annotation 的 `binary_size`、`bases`、成员偏移/类型直接矛盾，改注解可解释该函数 diff。
- **B 生成器/调度可修**：两侧语义访问相同，差异来自寄存器选择、指令顺序、常量池编码、异常帧展开等；本卡不改注解。
- **C 目标缺失/truth 不符**：truth 函数在目标找不到或 truth 本身不可信；本批 0。

计数：**A 8 个函数 / B 25 个函数 / C 0**；A 处方 9 条（4 个单元均有 diff，A 集中在 CCBSkillWindow 与 CCBStageEffect）。

## 3. 逐单元 diff 明细

### 3.1 CCBSkillWindow（4 个 diff 函数）

| 函数 | diff 对数 | 分类 | 关联处方 |
|---|---:|---|---|
| `?Create@CCBSkillWindow@@QAE_NPAHH@Z` | 73 | A | 1,2,3,4,5 |
| `?HideAll@CCBSkillWindow@@UAEXXZ` | 46 | A | 3,4,5 |
| `?OnMessage@CCBSkillWindow@@UAEHHIH@Z` | 5 | A | 1,2 |
| `??1CCBSkillWindow@@UAE@XZ` | 10 | A | 1,2 |

关键事实：现行 annotation `binary_size=84`、`bases=[UIFrameWnd@0]`、自有成员止于 `+0x50`；truth 在 `Create`/`OnMessage` 访问 `+0x488`（1160），`HideAll` 连续访问 `+0x48/+0x4c/+0x50`。84B 的类不可能承载 `+0x488`，且 `+0x48..0x50` 已在 1208B（0x4B8）的 `UIListBox` 基类区间内。

### 3.2 CCBStageEffect（4 个 diff 函数）

| 函数 | diff 对数 | 分类 | 关联处方 |
|---|---:|---|---|
| `??0CCBStageEffect@@QAE@XZ` | 11 | A | 6,7 |
| `??1CCBStageEffect@@QAE@XZ` | 19 | A | 6,7 |
| `?GetLinkerIndex@CCBStageEffect@@QAEXXZ` | 1 | A | 8,9 |
| `?Destroy@CCBStageEffect@@QAE_NXZ` | 2 | A | 8 |

关键事实：构造/析构 truth 在 `this+0x98c` 处读 `0x5A00` 字节（23040B）；现行 `m_Linker` 仅 `tagEffLinker[4]`（240B），`binary_size=2700` 只够到 `+0xA8C`，与读取范围矛盾。`GetLinkerIndex`/`Destroy` 同时读写全局 `0x56FF84` 与 `tagStageRoleData+4`，全局 RAW 是 float 12.0。

### 3.3 CEffCylinder（15 个 diff 函数）

| 函数 | diff 对数 | 分类 |
|---|---:|---|
| `?UpdateGeometry@CEffCylinder@@QAEHH@Z` | 165 | B |
| `?ProcCommonTask@CEffCylinder@@QAEHH@Z` | 124 | B |
| `?UpdateFrame@CEffCylinder@@UAEXM@Z` | 122 | B |
| `?Create@CEffCylinder@@UAEDPAVtagEffObjType@@@Z` | 101 | B |
| `?RenderEffectPass@CEffCylinder@@UAEXM@Z` | 10 | B |
| `?Destroy@CEffCylinder@@UAEXXZ` | 42 | B |
| `?ResetState@CEffCylinder@@UAEXHHHH@Z` | 35 | B |
| `?ProcessData@CEffCylinder@@QAEXXZ` | 19 | B |
| `?InitDefaultUVSet@CEffCylinder@@QAEXHH@Z` | 34 | B |
| `?GetEditorTaskDescription@CEffCylinder@@UAEPBDH@Z` | 28 | B |
| `?Init@CEffCylinder@@QAEPAPAV1@XZ` | 3 | B |
| `?CheckState@CEffCylinder@@QAEXXZ` | 9 | B |
| `?LoadTexture@CEffCylinder@@QAEPAHPAD@Z` | 20 | B |
| `?GetEditorObjDescription@CEffCylinder@@UAEPBDH@Z` | 17 | B |
| `??1CEffCylinder@@UAE@XZ` | 1 | B |

类型面已核对：`binary_size=4292`，`m_DefaultUVSet tagUV[256]` 起 `0xc4`、止 `0x10c4`，与 truth 最大 `+0x10c0` 一致；本单元没有可直接改注解的偏移矛盾，差异主要是寄存器/顺序/常量编码。`ResetState` 的 `m_dwStartColor` 高位读取是 codegen 宽度差异（truth `mov ecx,[esi+76]; shr ecx,24`，我方 `movsx ecx,byte [esi+79]`），归 B 不冒充 A。

### 3.4 CEffShock（10 个 diff 函数）

| 函数 | diff 对数 | 分类 |
|---|---:|---|
| `?RenderEffectPass@CEffShock@@UAEXM@Z` | 10 | B |
| `?StartShock@CEffShock@@QAEXH@Z` | 42 | B |
| `?LoadTexture@CEffShock@@QAEXHHHPAHHH@Z` | 16 | B |
| `?CreateGeom@CEffShock@@QAEXHH@Z` | 37 | B |
| `?GetEditorTaskDescription@CEffShock@@UAEPBDH@Z` | 28 | B |
| `??0CEffShock@@QAE@XZ` | 3 | B |
| `?UpdateSegment@CEffShock@@QAEHH@Z` | 10 | B |
| `?GetEditorObjDescription@CEffShock@@UAEPBDH@Z` | 11 | B |
| `?GetEditorTaskDescription_3280@CEffShock@@QAEPBDH@Z` | 2 | B |
| `?AllocEffect@CEffShock@@UAEPAXXZ` | 3 | B |

类型面已核对：`binary_size=4272`，最大访问 `+0x10a8`，`m_DefaultUVSet tagUV[256]` 起 `0x30`、止 `0x1030`，均落在界内；本单元无 A 处方。

## 4. 9 条 A 类注解处方

> 全部为“待落地”处方，需要下一张落地卡逐条改 annotation 后跑 check/apply/export/codegen/probe 验证。证据地址均为原 PAL3.exe VA，字节为 `_disasm_cache.txt` 原文。

### 4.1 CCBSkillWindow：基类与尺寸（处方 1–2）

**处方 1｜`data/annotations/structs/CCBSkillWindow.json`｜`bases` → `[{"name":"UIListBox","offset":0}]`**

- `0x51b894: 8b 88 88 04 00 00  mov ecx,DWORD PTR [eax+0x488]`
- `0x51b8f7: 8b 88 88 04 00 00  mov ecx,DWORD PTR [eax+0x488]`

理由：当前基类 `UIFrameWnd` 只有 72B，`CCBSkillWindow` 自身 `binary_size=84`，无法覆盖 `+0x488`。`UIListBox` 的 PAL3 尺寸是 **1208B（0x4B8）**（#127/#129/#131 定谳：`0x519d05: 68 b8 04 00 00 push 0x4b8`、`0x519d27: e8 94 42 f2 ff call 0x43dfc0`；`0x486b79`/`0x486b89` 两个 stride 站点相差 0x4B8）。`+0x488` 落在其区间内。处方 1 与 2 必须一起落地，否则派生类成员仍会和 1208B 基类区间重叠。

**前置卡（阻塞落地）**：`data/annotations/structs/UIListBox.json` 当前 `binary_size=72`，且未定义 `+0x48/+0x4c/+0x50` 成员。只改 `CCBSkillWindow.json` 无法把基类切成 1208B；必须先开「UIListBox 尺寸/成员卡」（写域含 `UIListBox.json`），把 `binary_size` 修到 1208 并补齐三个子对象指针，再开「CCBSkillWindow 基类/尺寸卡」。本卡只交处方与顺序，不越写域直接改。

**处方 2｜同文件｜`binary_size` → `1208`**

- `0x51b894: 8b 88 88 04 00 00  mov ecx,DWORD PTR [eax+0x488]`
- `0x51c129: 89 7e 48  mov DWORD PTR [esi+0x48],edi`

理由：`+0x488` 已超过 84；按定谳 `UIListBox=0x4B8=1208` 收敛：基类 1208 ⇒ 派生对象至少 1208，`+0x488` 落在基类内。风险：若后续证明 `+0x488` 是派生类自有大数组而非基类字段，则应改成“基类不变、派生类扩到 ≥1164”，不能机械照抄 1208；下一卡必须先验证基类槽位/布局，并先完成上述 UIListBox 前置卡。

### 4.2 CCBSkillWindow：`+0x48/+0x4c/+0x50` 归基类（处方 3–5）

**处方 3｜`known_members["0x48"]` → 删除（迁 `UIListBox` 基类视图）**

- `0x51c119: 8b 4e 48  mov ecx,DWORD PTR [esi+0x48]`
- `0x51c129: 89 7e 48  mov DWORD PTR [esi+0x48],edi`

**处方 4｜`known_members["0x4c"]` → 删除（迁 `UIListBox` 基类视图）**

- `0x51c12c: 8b 4e 4c  mov ecx,DWORD PTR [esi+0x4c]`
- `0x51c13a: 89 7e 4c  mov DWORD PTR [esi+0x4c],edi`

**处方 5｜`known_members["0x50"]` → 删除（迁 `UIListBox` 基类视图）**

- `0x51c13d: 8b 4e 50  mov ecx,DWORD PTR [esi+0x50]`
- `0x51c14b: 89 7e 50  mov DWORD PTR [esi+0x50],edi`

理由：基类切到 1208B（0x4B8）后，派生类自有成员不能继续占 `+0x48..0x50`；这三个偏移在 `HideAll` 中成组出现（72/76/80），形态就是基类窗口的三个子对象指针。前置：`UIListBox.json` 当前既没有 1208 尺寸，也没有这三个名字；落地顺序必须是先补基类尺寸/成员，再删派生类同名成员，否则源码会 C2039/布局重叠。不能只删派生类。

### 4.3 CCBStageEffect：`m_Linker` 与尺寸（处方 6–7）

**处方 6｜`known_members["0x98c"]` → `tagEffLinker m_Linker[384]`**

- `0x508ed0: 81 c7 8c 09 00 00  add edi,0x98c`
- `0x508ed6: 68 00 5a 00 00  push 0x5a00`
- `0x508edd: 57  push edi`

理由：truth 构造/析构把 `this+0x98c` 作为读缓冲，向文件读 `0x5A00` 字节；`tagEffLinker` 为 60B，`0x5A00/60=384`。现行 4 个元素只覆盖 240B。

**处方 7｜同文件｜`binary_size` → `25484`**

- `0x508ed0: 81 c7 8c 09 00 00  add edi,0x98c`
- `0x508ed6: 68 00 5a 00 00  push 0x5a00`

理由：`0x98C + 0x5A00 = 0x638C = 25484`。风险：384 是把读取长度整除 `sizeof(tagEffLinker)` 的上界；真实数组长度可能是 384 以内且文件尾部有填充。落地卡必须先用 `Read` 调用点/文件长度验证，不能仅凭整除就断言 384 个有效元素。

### 4.4 CCBStageEffect：全局与角色参数类型（处方 8–9）

**处方 8｜`data/annotations/globals.json`｜`0x0056FF84` → `g_fEffectLinkerScale`（float，值 12.0）**

- `0x509060: a1 84 ff 56 00  mov eax,ds:0x56ff84`
- `0x509080: d9 05 84 ff 56 00  fld DWORD PTR ds:0x56ff84`
- 佐证：`0x509086: dc c0  fadd st(0),st`（12+12=24）

理由：`0x56FF84` 的 4 字节 RAW 是 `0x41400000`，即 12.0f；`Destroy` 将它按 dword 拷贝，`GetLinkerIndex` 用 `fld` 读取并 `fadd st(0),st`。当前 globals 没有该符号。命名是语义推导（“效果 linker 比例”），落地时若找不到调用方语义证据应保留为地址型全局，不要硬造业务名。

**处方 9｜`data/annotations/structs/tagStageRoleData.json`｜`known_members["0x4"]` → `float`（原名保留）**

- `0x509065: a3 64 bc 7a 01  mov ds:0x17abc64,eax`（`0x17abc64 = tagStageRoleData+4`）
- `0x509088: d9 1d 60 bc 7a 01  fstp DWORD PTR ds:0x17abc60`（`+0` 写 float）
- 佐证：`0x509080` 的 `fld` 来源是 float 全局

理由：`tagStageRoleData+4` 被写入的是 float 全局的位型，`+0` 也被 `fstp` 写成 float；现行 `m_nEffParamBase4` 是 int，宽度相同但类型语义错，会令 codegen 用整数路径。名字是历史占位名，本卡只改类型，不借机改业务名。

## 5. 同一函数覆盖 ≥2 处 diff 的处方组（卡面硬要求 ≥3 条）

| 函数（VA） | diff 对数 | 覆盖处方 | 覆盖的差异点（举例） |
|---|---:|---|---|
| `CCBSkillWindow::Create`（0x51c330） | 73 | 1,2,3,4,5 | `+0x48/+0x4c/+0x50/+0xa4/+0x488` 的基址/尺寸 |
| `CCBSkillWindow::HideAll`（0x51c110） | 46 | 3,4,5 | `+0x48/+0x4c/+0x50` 三连 |
| `CCBSkillWindow::OnMessage`（0x51b860） | 5 | 1,2 | `+0x488` 读与后续 vcall 基址 |
| `CCBStageEffect::CCBStageEffect`（0x508e30） | 11 | 6,7 | `+0x98c` 读缓冲基址与对象尺寸 |
| `CCBStageEffect::Destroy`（0x509060） | 2 | 8 | 全局 `0x56FF84` 读 + 角色参数写 |
| `CCBStageEffect::GetLinkerIndex`（0x509080） | 1 | 8,9 | 全局 float 读 + `tagStageRoleData+4` 写 |

满足“≥3 条处方说明同函数覆盖 ≥2 处 diff”的是前四行（Create/HideAll/OnMessage/ctor）。

## 6. B 类为什么不进 A

- CEffCylinder/CEffShock 共 25 个 diff 函数，逐函数最大 `this+disp` 都落在已标注 `binary_size` 内；差异对的分类是 `register choice`、`operand shape`、`immediate/const`、异常帧展开等，改注解不会让它们变成 same。
- 典型：`CEffCylinder::ResetState` 的 `HIBYTE(m_dwStartColor)`，truth 是 `mov ecx,[esi+76]; shr ecx,24`，我方是 `movsx ecx,byte [esi+79]`。这是 codegen 对宏/类型的展开差异，不是成员偏移错；归 B。
- 典型：`CEffCylinder::??1` 只有 2 对 diff，truth 86 条、我方 2 条，属于 COMDAT/异常清理代码折叠差异，归 B。
- C 类为 0：本批 truth 的 40 个函数全部在目标找到，没有 missing。

## 7. 复跑与验收边界

1. `python3 data/status/asm_diff_batch4/compile4.py`：四单元复编到 `/tmp/asm558/`（依赖本机 wine + MSVC6；若 `/tmp` 被清，先跑这一步）。
2. `python3 data/status/asm_diff_batch4/diff4.py`：输出四数 + 每单元 DIFF 函数名（应与本文 §1/§3 一致）。
3. JSON 校验：`python3 -m json.tool data/status/asm_diff_batch4/diff_detail_20261208.json >/dev/null`。
4. 本卡只读：`git status` 只应有本 doc、`data/status/asm_diff_batch4/compile4.py`、`diff4.py`、`diff_detail_20261208.json` 四个新增文件；不改 annotation、不跑 codegen/probe。
