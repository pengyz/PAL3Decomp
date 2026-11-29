# SaleUI 语义命名试点（#105）

## 0 结论摘要

- 占位成员 **57** 个，全部给出二态结论：**改名 3 条（均为 B 级）**、**证据不足·保持原名 54 条**、A 级 0 条。
- 改动只涉及 `data/annotations/structs/SaleUI.json` 的 `name` 与 `name_note`：`binary_size` 仍为 **105912**、成员数仍为 **64**，其余 61 个成员的偏移/类型/名零变化。
- `python3 pipeline/check_annotations.py` → `0 new errors + 34 frozen(advisory), 110 warnings — PASS`。
- 单元 probe **在同一生成树下**：对照（还原 3 条改名）39 条 == 改名后 39 条，逐条 `(file,line,code,msg)` 多重集完全相同 ⇒ 本卡未引入新错。`33` 是**旧头文件**时期的读数，不能与 39 直接比；新增的 6 条全在 `UIButton.h:27` / `UIStaticFlex.h:19` 的 `C2146/C2501`（enum 成员类型未声明），属当前注解树生成头文件后暴露的既有问题，见 §6。

## 1 方法

1. 候选来源：`python3 tools/naming/suggest.py --class SaleUI`。该类 `in_pdb=True` 但 `pdb_size=0`，PDB 侧没有可对账的成员偏移，候选只能用偏移+类型相似度，全部按「待核」处理。
2. 二进制取证：以 `asm/pal3/decomp/*SaleUI*.json` 的 28 个函数 `address`/`size_bytes` 建立 VA 区间，在 `data/status/_disasm_cache.txt` 里只保留落在这些区间的指令，再按 `+0x<offset>]` 精确匹配占位成员访问。
3. 判级：A 级要求「指令 VA + 机器码原文 + 宽度闭合算式」；B 级要求能说清「哪条指令、什么形态、为何推出该语义」并写入 `name_note`；说不清的一律「证据不足·保持原名」，写明缺什么。

## 2 逐条结论（57 条）

| 偏移 | 原占位名 | 类型 | 该类函数内命中 | 结论 | 新名/理由 |
|---|---|---|---|---|---|
| `0x45d8` | `m_unk_0x45d8` | `int` | 19 | 改名（B级） | → `m_pSkillEntries`（UpdateSkillPanel 0x460ca8/0x460cbb/0x460d02；delete 后 operator new(12*count) 回写） |
| `0x150` | `m_unk_0x150_view` | `unsigned char[40]` | 47 | 证据不足·保持原名 | 仅构造/析构或数据搬运，缺调用点语义锚 |
| `0x178` | `m_unk_0x178` | `unsigned char[17504]` | 16 | 证据不足·保持原名 | 仅构造/析构或数据搬运，缺调用点语义锚 |
| `0x45dc` | `m_unk_0x45dc` | `unsigned char[7040]` | 2 | 证据不足·保持原名 | 仅构造/析构或数据搬运，缺调用点语义锚 |
| `0x616c` | `m_unk_0x616c` | `UIFrameContainer` | 4 | 证据不足·保持原名 | 仅构造/析构或数据搬运，缺调用点语义锚 |
| `0x6204` | `m_unk_0x6204` | `unsigned char[84]` | 4 | 证据不足·保持原名 | 仅构造/析构或数据搬运，缺调用点语义锚 |
| `0x6258` | `m_unk_0x6258` | `UIFrameContainer` | 3 | 证据不足·保持原名 | 仅构造/析构或数据搬运，缺调用点语义锚 |
| `0x6394` | `m_unk_0x6394` | `UIFrameContainer[5]` | 7 | 证据不足·保持原名 | 仅构造/析构或数据搬运，缺调用点语义锚 |
| `0x668c` | `m_unk_0x668c` | `unsigned char[104]` | 0 | 证据不足·保持原名 | 该类方法内无访问 |
| `0xf574` | `m_unk_0xf574` | `unsigned char[3840]` | 17 | 证据不足·保持原名 | 仅构造/析构或数据搬运，缺调用点语义锚 |
| `0x10474` | `m_unk_0x10474` | `unsigned char[240]` | 6 | 证据不足·保持原名 | 仅构造/析构或数据搬运，缺调用点语义锚 |
| `0x10564` | `m_unk_0x10564` | `unsigned int` | 3 | 证据不足·保持原名 | 仅构造/析构或数据搬运，缺调用点语义锚 |
| `0x10568` | `m_unk_0x10568` | `unsigned char[240]` | 9 | 证据不足·保持原名 | 仅构造/析构或数据搬运，缺调用点语义锚 |
| `0x10658` | `m_unk_0x10658` | `unsigned char[3840]` | 3 | 证据不足·保持原名 | 仅构造/析构或数据搬运，缺调用点语义锚 |
| `0x11558` | `m_unk_0x11558_view` | `unsigned char[12480]` | 6 | 证据不足·保持原名 | 仅构造/析构或数据搬运，缺调用点语义锚 |
| `0x16d00` | `m_unk_0x16d00` | `unsigned char[176]` | 11 | 证据不足·保持原名 | 仅构造/析构或数据搬运，缺调用点语义锚 |
| `0x16db0` | `m_unk_0x16db0` | `UIProgressBar` | 7 | 证据不足·保持原名 | 仅构造/析构或数据搬运，缺调用点语义锚 |
| `0x16ea4` | `m_unk_0x16ea4` | `unsigned char[64]` | 0 | 证据不足·保持原名 | 该类方法内无访问 |
| `0x16ee4` | `m_unk_0x16ee4` | `UIRoleDialog` | 5 | 证据不足·保持原名 | 仅构造/析构或数据搬运，缺调用点语义锚 |
| `0x1743c` | `m_unk_0x1743c` | `UIFrameContainer` | 4 | 证据不足·保持原名 | 仅构造/析构或数据搬运，缺调用点语义锚 |
| `0x174d4` | `m_unk_0x174d4` | `UIFrameContainer` | 4 | 证据不足·保持原名 | 仅构造/析构或数据搬运，缺调用点语义锚 |
| `0x1756c` | `m_unk_0x1756c` | `UIFrameContainer` | 4 | 证据不足·保持原名 | 仅构造/析构或数据搬运，缺调用点语义锚 |
| `0x17604` | `m_unk_0x17604` | `UIFrameContainer` | 29 | 证据不足·保持原名 | 仅构造/析构或数据搬运，缺调用点语义锚 |
| `0x1769c` | `m_unk_0x1769C` | `tagRECT` | 3 | 证据不足·保持原名 | 仅构造/析构或数据搬运，缺调用点语义锚 |
| `0x176ac` | `m_unk_0x176ac` | `unsigned char[344]` | 6 | 证据不足·保持原名 | 仅构造/析构或数据搬运，缺调用点语义锚 |
| `0x17804` | `m_unk_0x17804` | `unsigned char[344]` | 5 | 证据不足·保持原名 | 仅构造/析构或数据搬运，缺调用点语义锚 |
| `0x1795c` | `m_unk_0x1795C` | `UIFrameContainer` | 4 | 证据不足·保持原名 | 仅构造/析构或数据搬运，缺调用点语义锚 |
| `0x179f4` | `m_unk_0x179F4` | `tagRECT` | 1 | 证据不足·保持原名 | 仅构造/析构或数据搬运，缺调用点语义锚 |
| `0x17a04` | `m_unk_0x17a04` | `UIFrameContainer` | 4 | 证据不足·保持原名 | 仅构造/析构或数据搬运，缺调用点语义锚 |
| `0x17a9c` | `m_unk_0x17a9c` | `UIFrameContainer[13]` | 5 | 证据不足·保持原名 | 仅构造/析构或数据搬运，缺调用点语义锚 |
| `0x18254` | `m_unk_0x18254` | `UIFrameContainer` | 6 | 证据不足·保持原名 | 仅构造/析构或数据搬运，缺调用点语义锚 |
| `0x182ec` | `m_unk_0x182ec` | `UIFrameContainer` | 4 | 证据不足·保持原名 | 仅构造/析构或数据搬运，缺调用点语义锚 |
| `0x1884c` | `m_unk_0x1884c` | `unsigned char[344]` | 4 | 证据不足·保持原名 | 仅构造/析构或数据搬运，缺调用点语义锚 |
| `0x189a4` | `m_unk_0x189a4` | `unsigned char[404]` | 0 | 证据不足·保持原名 | 该类方法内无访问 |
| `0x18b38` | `m_unk_0x18b38` | `UIFrameContainer` | 4 | 证据不足·保持原名 | 仅构造/析构或数据搬运，缺调用点语义锚 |
| `0x18bd0` | `m_unk_0x18BD0` | `UIFrameContainer` | 10 | 证据不足·保持原名 | 仅构造/析构或数据搬运，缺调用点语义锚 |
| `0x18c68` | `m_unk_0x18C68` | `tagRECT` | 0 | 证据不足·保持原名 | 该类方法内无访问 |
| `0x18c78` | `m_unk_0x18C78` | `UIFrameContainer` | 7 | 证据不足·保持原名 | 仅构造/析构或数据搬运，缺调用点语义锚 |
| `0x18d10` | `m_unk_0x18D10` | `tagRECT` | 0 | 证据不足·保持原名 | 该类方法内无访问 |
| `0x18d20` | `m_unk_0x18D20` | `UIFrameContainer` | 5 | 证据不足·保持原名 | 仅构造/析构或数据搬运，缺调用点语义锚 |
| `0x18db8` | `m_unk_0x18DB8` | `tagRECT` | 1 | 证据不足·保持原名 | 仅构造/析构或数据搬运，缺调用点语义锚 |
| `0x18dc8` | `m_unk_0x18DC8` | `UIFrameContainer` | 11 | 证据不足·保持原名 | 仅构造/析构或数据搬运，缺调用点语义锚 |
| `0x18e60` | `m_unk_0x18E60` | `tagRECT` | 1 | 证据不足·保持原名 | 仅构造/析构或数据搬运，缺调用点语义锚 |
| `0x18e70` | `m_unk_0x18e70` | `unsigned char[364]` | 5 | 证据不足·保持原名 | 仅构造/析构或数据搬运，缺调用点语义锚 |
| `0x18fdc` | `m_unk_0x18fdc` | `unsigned char[360]` | 12 | 证据不足·保持原名 | 仅构造/析构或数据搬运，缺调用点语义锚 |
| `0x19144` | `m_unk_0x19144` | `unsigned char[360]` | 5 | 证据不足·保持原名 | 仅构造/析构或数据搬运，缺调用点语义锚 |
| `0x192ac` | `m_unk_0x192ac` | `unsigned char[360]` | 6 | 证据不足·保持原名 | 仅构造/析构或数据搬运，缺调用点语义锚 |
| `0x19414` | `m_unk_0x19414` | `unsigned char[344]` | 11 | 证据不足·保持原名 | 仅构造/析构或数据搬运，缺调用点语义锚 |
| `0x1956c` | `m_unk_0x1956c` | `unsigned char[344]` | 10 | 证据不足·保持原名 | 仅构造/析构或数据搬运，缺调用点语义锚 |
| `0x196c4` | `m_unk_0x196c4` | `unsigned char[344]` | 9 | 证据不足·保持原名 | 仅构造/析构或数据搬运，缺调用点语义锚 |
| `0x1981c` | `m_unk_0x1981c` | `unsigned char[344]` | 8 | 证据不足·保持原名 | 仅构造/析构或数据搬运，缺调用点语义锚 |
| `0x19974` | `m_unk_0x19974` | `unsigned char[376]` | 7 | 证据不足·保持原名 | 仅构造/析构或数据搬运，缺调用点语义锚 |
| `0x19aec` | `m_unk_0x19aec` | `unsigned char[154]` | 24 | 证据不足·保持原名 | 仅构造/析构或数据搬运，缺调用点语义锚 |
| `0x19b86` | `m_unk_0x19b86` | `unsigned char[256]` | 3 | 证据不足·保持原名 | 仅构造/析构或数据搬运，缺调用点语义锚 |
| `0x19c86` | `m_unk_0x19c86` | `unsigned char[306]` | 1 | 证据不足·保持原名 | 仅构造/析构或数据搬运，缺调用点语义锚 |
| `0x615c` | `m_unk_0x615c` | `unsigned char[16]` | 1 | 改名（B级） | → `m_SelTextureRect`（0x45b99e lea；RECT 四 int 0/0/800/600 后按 bkWidth/bkHeight 写 right/bottom，整体传 UIListBox::SetSelTexture） |
| `0x62f0` | `m_unk_0x62f0` | `unsigned char[164]` | 49 | 改名（B级） | → `m_PageScene`（UIScene 页面对象：0x45e3d8 lea → 0x45e3f4 虚槽 Create → 0x45e3f7 push 0x5a6688 → 0x45e3fe call UIScene::LoadResource） |


说明：命中数只统计 SaleUI 自己 28 个函数区间内的访问，不含其他类同偏移的噪声；「仅构造/析构或数据搬运」指该偏移只出现在 ctor/dtor 的 `lea`/清零、或整体 memcpy/虚槽转发上，没有能锚定业务语义的调用点（例如把该块传给某个具名 API）。

## 3 三条 B 级改名的证据链

### 3.1 `0x62f0 → m_PageScene`（164B）

```
45e3d8: 8d be f0 62 00 00   lea    edi,[esi+0x62f0]        ; this 的 0x62f0
45e3ec: 8b 07               mov    eax,DWORD PTR [edi]      ; vptr
45e3f4: ff 50 10            call   DWORD PTR [eax+0x10]     ; 虚槽 +0x10（Create）
45e3f7: 68 88 66 5a 00      push   0x5a6688                 ; aUiScenePage
45e3fe: e8 bd c0 fd ff      call   0x43a4c0                 ; UIScene::LoadResource
```

`0x43a4c0` 是 `UIScene::LoadResource(void *)`（`asm/pal3/decomp/UIScene_LoadResource*.json` 的 `address`）。同一段还紧随 `UIScene::SetController(..., 0x40000000)`，且 `esi` 就是 SaleUI 的 this。⇒ 该块承载页面场景对象，改名 `m_PageScene`。

**宽度闭合算式**：`0x6394（下一成员 m_unk_0x6394 的偏移）− 0x62f0 = 0xA4 = 164 B`，与注解声明的 `unsigned char[164]`/`span_bytes=164` 及 ctor 里的相邻构造点一致；本卡不改类型与跨度。

### 3.2 `0x615c → m_SelTextureRect`（16B）

```
45b99e: 8d be 5c 61 00 00   lea    edi,[esi+0x615c]
45b9a4: 55                  push   ebp
45b9a5: 89 ae 60 61 00 00   mov    DWORD PTR [esi+0x6160],ebp      ; top = 0
45b9ab: bb 20 03 00 00      mov    ebx,0x320
45b9b0: 89 2f               mov    DWORD PTR [edi],ebp             ; left = 0
45b9b2: 83 ec 10            sub    esp,0x10
45b9b5: 8b c7               mov    eax,edi
45b9b7: 89 9e 64 61 00 00   mov    DWORD PTR [esi+0x6164],ebx      ; right = 0x320 = 800
45b9bd: c7 86 68 61 00 00 58 02 00 00  mov DWORD PTR [esi+0x6168],0x258 ; bottom = 600
45b9c7: 8b cc               mov    ecx,esp
45b9c9: 8b 10               mov    edx,DWORD PTR [eax]
45b9cb: 6a ff               push   0xffffffff
45b9cd: 89 11               mov    DWORD PTR [ecx],edx
45b9cf: 8b 50 04            mov    edx,DWORD PTR [eax+0x4]
45b9d2: 89 51 04            mov    DWORD PTR [ecx+0x4],edx
45b9d5: 8b 50 08            mov    edx,DWORD PTR [eax+0x8]
45b9d8: 89 51 08            mov    DWORD PTR [ecx+0x8],edx
45b9db: 8b 40 0c            mov    eax,DWORD PTR [eax+0xc]
45b9de: 89 41 0c            mov    DWORD PTR [ecx+0xc],eax
45b9e1: 8b ce               mov    ecx,esi
45b9e3: e8 78 23 fe ff      call   0x43dd60
```

`0x43dd60` = `UIListBox::SetSelTexture(int,void *,int,int,int)`（`asm/pal3/decomp/UIListBox_SetSelTexture*.json` 的 `address`）。四个 dword 从 `[eax]`/`[eax+4]`/`[eax+8]`/`[eax+0xc]` 原样拷到栈上作为第 3–6 个参数 ⇒ 按 left/top/right/bottom 使用 ⇒ 改名 `m_SelTextureRect`。

**宽度闭合算式**：`0x616c（下一成员 m_unk_0x616c 的偏移）− 0x615c = 0x10 = 16 B = 4 × sizeof(int)`，即四个 int 恰好吃满 16B，与 `unsigned char[16]`/`span_bytes=16` 一致。

### 3.3 `0x45d8 → m_pSkillEntries`（4B 指针）

```
460ca8: 8b 86 d8 45 00 00   mov    eax,[esi+0x45d8]
460cbb: c7 86 d8 45 00 00 00 mov    [esi+0x45d8],0        ; operator delete 前置零
460d02: 89 86 d8 45 00 00   mov    [esi+0x45d8],eax
```

decomp 原文（`SaleUI_UpdateSkillPanelvoid_00460a90.json`）：

```c
if ( this->m_unk_0x45d8 ) { operator delete((void *)this->m_unk_0x45d8); this->m_unk_0x45d8 = 0; }
v16 = *(_DWORD *)&this->m_unk_0x19c86[286];
v17 = (char *)operator new(12 * v16);
```

⇒ 技能面板按条目数重建的 12B/条堆数组指针，改名 `m_pSkillEntries`。

**宽度闭合算式**：本成员存的是指针，`4 B = 1 × sizeof(void*)`（32 位目标，指针宽度 4），与注解 `type=int`/`span_bytes=4` 及 `0x45dc − 0x45d8 = 4` 的相邻偏移一致；`operator new(12 * v16)` 里的 12 是**堆元素**宽度，不是本成员宽度，二者不可混算。

## 4 不该变的数

| 项 | 改前 | 改后 |
|---|---|---|
| `binary_size` | 105912 | 105912 |
| `known_members` 数 | 64 | 64 |
| 变更成员数 | — | 3（`0x45d8/0x615c/0x62f0` 的 `name` + 新增 `name_note`） |
| `git diff --stat` | — | 1 file changed, 9 insertions(+), 6 deletions(-) |
| `git diff -w --stat` | — | 1 file changed, 8 insertions(+), 5 deletions(-) |

`git diff` 逐行确认：只有这三个成员的 `name` 行与三条 `name_note` 新增，没有偏移、类型、`span_bytes`、`evidence_level` 变动。

## 5 PDB 对账

| 项 | 值 |
|---|---|
| PDB 是否覆盖该类 | 覆盖（`suggest.py` 报 `in_pdb=True`） |
| PDB 类尺寸 | **0**（`pdb_size=0`） |
| 一致 / 不一致 / PDB 不覆盖（按偏移） | 无法判定：PDB 侧 size=0，没有可对齐的成员偏移 |
| 增/删/挪/类型变 | 本卡全部不动结构，只改名，故四项均为 0 |

结论行：`SaleUI：PDB 覆盖但 class size=0，成员级对账不可用；本卡 3 改名不改结构，PDB 侧增益为 0 条偏移/类型修正`。

## 6 验证与对照实验

1. 改名后 `check_annotations.py` 先报 3 条 `N13a 字段契约断`（decomp 语料仍引用旧名）。按 #78 先例执行 `python3 tools/run_apply_export_idalib.py`（RC=0，`Exported: 3584 (167.4s)`）+ `python3 pipeline/gen/codegen.py headers`，语料与头文件改用新名后 check 变 `0 new errors + 34 frozen(advisory), 110 warnings — PASS`。
2. 单元 probe：`PROBE_ONLY=pal3/src/Misc/SaleUI.cpp python3 pipeline/probe_compile.py s2 --out /tmp/probe_saleui_final.json` → `0/1 ok`、39 条错。
3. 对照实验（排除改名因果）：临时把 3 条 `name` 还原为 `m_unk_*`、重新 `codegen headers` + `codegen cpp SaleUI`、同样 scoped probe → **仍是 39 条**，逐条 `(file,line,code,msg)` 多重集完全相同。⇒ 这 6 条来自当前注解树生成的头文件（enum 成员类型未声明），与本卡无关。
   口径澄清：`33` 是**旧头文件**（14:27 版本）下的读数，与当前生成树不可直接比较；能与「改名后」同条件比较的是对照实验的 **39**，二者相等即证明本卡没有引入新错（checklist 4 的字面判据应以同生成树的对照为准）。
4. 生成侧确认：`grep -c "m_PageScene\|m_SelTextureRect\|m_pSkillEntries" pal3/src/Misc/SaleUI.h` → 3。

## 7 复跑命令

```bash
python3 tools/naming/suggest.py --class SaleUI
python3 pipeline/check_annotations.py
python3 tools/run_apply_export_idalib.py          # 语料同步（约 3 分钟）
python3 pipeline/gen/codegen.py headers
python3 pipeline/gen/codegen.py cpp SaleUI
PROBE_ONLY=pal3/src/Misc/SaleUI.cpp python3 pipeline/probe_compile.py s2 --out /tmp/probe_saleui.json
git diff --stat -- data/annotations/structs/SaleUI.json
```
