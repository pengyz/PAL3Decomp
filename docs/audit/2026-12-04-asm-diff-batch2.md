# V5 asm-diff 第二批：4 个 ok 单元四数 + 注解修复清单

- 卡：#412 `tsk_01M900A4MM3N8G32QMEQWW`
- 输入：`data/status/asm_truth/*.json`（真值）+ 当前 `pal3/src` 现场 `/FAcs` 编译的 `.cod`
- 生成侧命令：`tools/vc6/CL.EXE /nologo /c /O2 /Ob2 /Oi /Ot /Oy /GF /Gy /GX /GR /MT /Gd /W3 /DNDEBUG /DWIN32 /D_WINDOWS /D_MBCS /I<vc6> /I<tools/vc6/Include> /I<include> /I<pal3/src> /Fo/tmp/asm412/<Unit>.obj /FAcs /Fa/tmp/asm412/ <unit>.cpp`
- 对比：`/tmp/asm_v5_head.py`（`git show HEAD:tools/asm_v5_diff.py`，修 REPO；仓库 `tools/asm_diff.py` 被并发改动，不在本卡写域）
- 比较口径：V5 的 same/reloc_only/diff/missing；`reloc_only`=仅重定位 4 字节差异，**不计真差**。

## 1 四边形与四数

| 单元 | L1 | matched | partial | 选点理由 |
|---|---:|---:|---:|---|
| `Misc/CEffObj.cpp` | 5 | 6 | 1 | 最小单元，先验 V5 流程；含同址 complete/deleting dtor |
| `Effect/CEffgbParticle.cpp` | 3 | 15 | 12 | 真差条数多，成员访问/参数类型候选密集 |
| `Misc/UISceneMap.cpp` | 5 | 16 | 11 | 多处 `[ecx+偏移]` 超出注解类大小，可查宿主归属 |
| `Misc/UIFrameWnd.cpp` | 6 | 18 | 12 | 参数宽度/类大小边界两类问题同时出现 |

`L1`=`s4_baseline.rows` 中 `match_pct==100`；`matched`=有记录行；`partial`=有记录且 `0<match_pct<100`。

```
CEffObj         same=3 reloc_only=1 diff=2  missing=0   truth 6 / cg 8
CEffgbParticle  same=0 reloc_only=1 diff=13 missing=0   truth 14 / cg 17
UISceneMap      same=0 reloc_only=3 diff=13 missing=0   truth 16 / cg 20
UIFrameWnd      same=0 reloc_only=3 diff=12 missing=0   truth 15 / cg 18
```

## 2 diff 指令原文（每例前 6 条，truth vs 生成）

### 2.1 CEffObj

`??1CEffObj@@UAE@XZ`（12 / 1）：
- truth：`mov al,byte ptr [esp+4]` / `push esi` / `mov esi,ecx` / `test al,1` / `mov dword ptr [esi],@ADDR` / `je @ADDR`
- 生成：`ret 0`

`??_GCEffObj@@UAEPAXI@Z`（12 / 11）：
- truth：`mov al,byte ptr [esp+4]` / `push esi` / `mov esi,ecx` / `test al,1` / `mov dword ptr [esi],@ADDR` / `je @ADDR`
- 生成：`mov al,byte ptr [esp+@ADDR]` / `push esi` / `mov esi,ecx` / `test al,1` / `je short $l77832` / `push esi`

归因：**注解/生成器交界**。地址 0x004C0620 同时是 `??1` 与 `??_G` 的入口，注解只保留删除式语义，生成器把 `??1` 发成空体。

### 2.2 CEffgbParticle

`?GetEffect@CEffgbParticle@@UAEXM@Z`（4 / 3）：
- truth：`mov eax,dword ptr [ecx+48]` / `mov ecx,dword ptr [esp+4]` / `mov dword ptr [eax+362768],ecx` / `ret 4`
- 生成：`mov eax,dword ptr [ecx+48]` / `mov ecx,dword ptr [esp+@ADDR]` / `ret 4`

`?SetData@CEffgbParticle@@QAEXHHHPAHHH@Z`（77 / 66）：
- truth：`push ebx` / `mov ebx,ecx` / `push ebp` / `push esi` / `mov ecx,dword ptr [ebx+32]` / `xor esi,esi`
- 生成：`push ebp` / `mov ebp,ecx` / `push esi` / `push edi` / `mov edi,dword ptr [ebp+32]` / `xor ecx,ecx`

归因：**注解**。`GetEffect` 真值把 float 写到 `[m_pEffect+0x58910]`；注解 `m_pEffect` 目标类型 `ParticleEffect` 无 0x58910 成员（IDB 的 `maxfps` 只在 `gbParticleEffect+0xC8`），生成端丢失该 store。`SetData` 是寄存器分配/栈帧差异，纯生成器形，本卡不列修复。

### 2.3 UISceneMap

`?ValidateInput@UISceneMap@@QAEII@Z`（39 / 26）：
- truth：`mov eax,dword ptr [esp+4]` / `cmp eax,38` / `jge @ADDR` / `test eax,eax` / `jl @ADDR` / `lea edx,[eax*8+0]`
- 生成：`mov eax,dword ptr [esp+@ADDR]` / `cmp eax,37` / `ja short $l78448` / `push ebx` / `sub edx,eax` / `push esi`

`?SetCurrentMapID@UISceneMap@@QAEHH@Z`（3 / 2）：
- truth：`mov eax,dword ptr [esp+4]` / `mov dword ptr [ecx+2208],eax` / `ret 4`
- 生成：`mov eax,dword ptr [esp+@ADDR]` / `ret 4`

归因：**注解**。`ValidateInput` 首参注解 `unsigned int`，真值是有符号 `jge/jl`；`SetCurrentMapID` 的 `[ecx+0x8a0]` 超出 `UISceneMap` 注解 1108B 和 PDB 1208B，说明该方法被挂到错误宿主类（decomp 退化成 `this[1].m_state[23]`）。

### 2.4 UIFrameWnd

`?ProcessTimer@UIFrameWnd@@QAEHHHHH@Z`（331 / 314）：
- truth：`mov al,byte ptr [esp+4]` / `push esi` / `test al,al` / `mov esi,ecx` / `je @ADDR` / `mov al,byte ptr [esi+48]`
- 生成：`mov eax,dword ptr [esp+@ADDR]` / `push ebx` / `push ebp` / `push esi` / `test eax,eax` / `push edi`

`?SetFrameParam@UIFrameWnd@@QAEHH@Z`（3 / 2）：
- truth：`mov eax,dword ptr [esp+4]` / `mov dword ptr [ecx+148],eax` / `ret 4`
- 生成：`mov eax,dword ptr [esp+@ADDR]` / `ret 4`

归因：`ProcessTimer` 首参真值按 **1 字节**读，注解是 4 字节 `BOOL`；`SetFrameParam` 的 `[ecx+0x94]` 超出 `UIFrameWnd` 注解 72B，仍是宿主/类大小问题。

## 3 可执行注解修复条目

| # | 类 | 偏移/字段 | 现类型/身份 | 应有类型/身份 | 首个不同指令 | 判据 |
|---|---|---|---|---|---|---|
| 1 | `UIFrameWnd` | `method 0x00478880 param0` | `BOOL bEnable`（4B 读） | `char bEnable`（1B 读） | truth `mov al,byte ptr [esp+4]`；生成 `mov eax,dword ptr [esp+@ADDR]` | 6 条前缀中 truth 全程 `al`/`byte ptr`，生成 `eax`；ABI 栈槽仍 4B，mangle `HHHHH` 不变 |
| 2 | `UISceneMap` | `method 0x00449f70 param0` | `unsigned int dwVal` | `int dwVal` | truth `cmp eax,38` / `jge`；生成 `cmp eax,37` / `ja` | truth 用有符号 `jge/jl`；`unsigned` 被生成成无符号上界比较，语义等价但编码不同，改 `int` 让 Hex-Rays 发有符号比较 |
| 3 | `UISceneMap` | `0x8A0` | 无成员；decomp `this[1].m_state[23]` | 真宿主类的 `int` 成员（宿主待定，先移出 UISceneMap） | truth `mov dword ptr [ecx+0x8a0],eax`；生成缺 store | `0x8a0=2208` > 注解 `binary_size=1108`、> PDB `UISceneMap=1208`；`0x8a0` 不可能是 UISceneMap 成员 ⇒ 方法 0x0052fba0 挂错类 |
| 4 | `UIFrameWnd` | `0x94` | 无成员；decomp `this[2].m_fontcolor.Color` | 真宿主类的 `int` 成员（宿主待定，先移出 UIFrameWnd） | truth `mov dword ptr [ecx+0x94],eax`；生成缺 store | `0x94=148` > 注解 72B、PDB `UIFrameWnd=72`；0x00442c80 不可能是 UIFrameWnd 成员方法 |
| 5 | `CEffObj` | `0x4C0620` | flags `["dtor","deleting"]`，无 role | `role="complete_dtor"`，删除式另走 product_of | truth 12 条；生成 `??1` 仅 `ret 0` | 同址同时被 `??1`/`??_G` 引用；complete 入口必须发完整 vptr 写 + 条件 delete 体，当前被删除式语义吞掉 |

> 落在“下一张注解卡”的动作：1、2 直接改 `sig_model.params[0].type`；3、4 是**减错**（从当前类 `methods` 删除 + 另立宿主卡），不要往已超界类里硬塞成员；5 拆分 complete/deleting 身份。

## 4 与 #406 已修三条的去重

- #406 已落地：`UIListBox::ReleaseVtable`（返回 int→void）、`UIListBox::GetLockedSel`（`_DWORD` 无符号比较→有符号）、`UIListBox::GetItemData` follow-up。
- 本批四单元是 **CEffObj / CEffgbParticle / UISceneMap / UIFrameWnd**，与 UIListBox 不重叠；本批 5 条修复均不在 #406 三条范围内，无需去重。
- #406 的 `GetItemData` 仍是 follow-up，本批未重复列。

## 5 复跑

```bash
# 真值
python3 tools/verify_asm_truth.py --unit CEffObj --unit CEffgbParticle --unit UISceneMap --unit UIFrameWnd
# 生成侧 COD（命令见文件头）
# 四数
for u in CEffObj CEffgbParticle UISceneMap UIFrameWnd; do
  python3 /tmp/asm_v5_head.py --unit "$u" --cod "/tmp/asm412/$u.cod" --json
done
```

## 6 边界

- 本卡只写本 doc 与 `data/status/asm_truth/`；未改注解、未跑 codegen/probe/match。
- 生成侧 `.cod/.obj` 全在 `/tmp/asm412`，不进仓库。
- 3、4 两条“移出当前类”需要下一张卡先定真宿主，本卡给判据不硬填成员。
