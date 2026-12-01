# CCBStage 671,888B 缺口分段建模（#107）

对象：`CCBStage`，注解 `binary_size=672040=0xA4128`（`push 0A4128h` 全库唯一，`asm:438657`，`CUtil::InitGameSystems`），`bases=[UIListBox@0]`、`base_size=72`。
缺口：`0x48–0x58`（16B）+ `0xA8–0xA4128`（671,872B）= 671,888B，占全库真洞 870,516B 的 77%。
全区间模型（应答复核意见）：`0x0–0xA4128` 拆成 S_base/S0/S1/S2/S3 五段连续覆盖，见 §1.1。

本卡只回答两件事：这 671,888B 拆成几段；注解形态选「数组成员」还是「留白 + note」。**零改注解、零跑管线。**

## 1 结论

| 段 | 区间 | 字节 | 步长 | 索引上限 | 性质 | 置信度 |
|---|---|---|---|---|---|---|
| S_base | `0x0–0x48` | 72 | 4 | 18（vptr + 17 槽） | **UIListBox 基类子对象（不是缺口）** | A |
| S0 | `0x48–0x58` | 16 | 4 | 4 槽 | 派生类头部 4 槽（2 指针 + 2 标量） | B |
| S1 | `0x58–0xA8` | 80 | 4 | 17 已注解员 | **已注解区，不是洞** | A |
| S2 | `0xA8–0xA3E60` | 671,160 | 2632 | 255 组（索引 0..254） | 任务组数组（组内见 §3） | B |
| S3 | `0xA3E60–0xA4128` | 712 | 2632 | 第 256 组（索引 255）截断尾 | 组头 16B + 8 槽 + 56B | A |

区间连续、互不重叠，合计 `0x0–0xA4128` 全覆盖。S1（`0x58–0xA8`）与 S_base 列出只为连续性——它们是既有基类/`known_members`，不是缺口。

**1.1 全区间段的成员锚点**（`data/annotations/structs/CCBStage.json` 实读）：S_base `0x0–0x48` 是 `bases=[{UIListBox,offset:0}]`、`base_size=72` 的基类子对象；S1 覆盖 17 个既有成员，锚点 `m_pShadow@0x58`、`m_pEffect@0x5c`、`m_BFARole@0x60`、`m_BFARound@0x64`、`m_ptMousePos@0x68`（tagPOINT 8B）、`m_nSelectedRole@0x70`、`m_bRoleSelected@0x74`（uchar[11]）、`m_bHideSceneAndRole@0x7f`、`m_fDamageNumPosY@0x80`（float[5]）、`m_nTodo_094@0x94`、`m_nStageStatus@0x98`、`m_nTodo_99/9A/9B@0x99–0x9B`、`m_nTaskCount@0x9c`、`m_nClearRoleAllTask@0xa0`、`m_nRoleSlot@0xa4`；S2/S3 是 §3 的组数组与截断尾。

**为什么 S2 只有 255 组而代码上限是 256**：`0xA8 + 256×2632 = 0xA48A8`，超过对象尾 `0xA4128`；`0xA8 + 255×2632 = 0xA3E60`，余下 `0x2C8=712` 字节正好是第 256 组的截断体。运行期另有护栏：`m_nTaskCount >= 246` 时 `Create` 会走错误 UI（`0x4FC705 cmp DWORD PTR [ebx+0x9c],0xf6`）。

## 2 两个步长的机器码证明

档案：`data/status/_disasm_cache.txt`（objdump，格式 `地址:\t字节\t指令`）。

### 2.1 组步长 2632 = 0xA48

`CCBStage::GetRoleTaskNum`（`0x4FDB10`）体首，编译器把 `2632 * m_nClearRoleAllTask` 强度削弱成 lea/shl 链：

```
4fdb43: 8d 0c 80              lea    ecx,[eax+eax*4]      ; 5x
4fdb46: 8d 14 c8              lea    edx,[eax+ecx*8]      ; 41x
4fdb4f: 8d 04 d0              lea    eax,[eax+edx*8]      ; 329x
4fdb55: c1 e0 03              shl    eax,0x3              ; 329x*8 = 2632x
```

直接步长指令在 `CCBStage::GetRoleIndex`（`0x4FC700`）扫描循环里：

```
4fc725: 8d 83 ec 0a 00 00     lea    eax,[ebx+0xaec]      ; 组基+2632+0x44（下一组的 inUse）
4fc731: 05 48 0a 00 00        add    eax,0xa48            ; 每组 +2632
4fc736: 81 fd 00 01 00 00     cmp    ebp,0x100            ; 上限 256 组
```

### 2.2 槽/记录步长 60 = 0x3C

`CCBStage::TaskExecSkill`（`0x500220`）体：

```
500414: 8d 04 40              lea    eax,[eax+eax*2]      ; 3x
500417: 8d 0c 80              lea    ecx,[eax+eax*4]      ; 15x
50041a: d8 9c 8a a8 09 00 00  fcomp  DWORD PTR [edx+ecx*4+0x9a8]  ; 15x*4=60x，+2472
```

同一形态在 `0x500668` 复现（`+0x98C=2444` 变体），对应 decomp 里 `*((float *)&v10->m_nRoleSlot + 15 * v9 + 576)` 与 `+ 60 * ... + 2472` 两种写法（60B 记录 = 15 个 dword）。

### 2.3 复算

```bash
grep -rho '2632 \*' asm/pal3/decomp | wc -l                                  # 49
grep -rl  '2632 \*' asm/pal3/decomp | wc -l                                  # 45
grep -rho '60 \*'   asm/pal3/decomp/CCBStage_*.json | wc -l                  # 5
grep -c   'add *eax,0xa48' data/status/_disasm_cache.txt                     # 3
```

前两项是 decomp 语料命中数（**只作交叉，不作证据**）；后两项是机器码。2632 的其余生成形态不是 `add` 而是 lea/shl 链（§2.1），所以第 4 项只有 3 是正常的。

## 3 组内布局（S2 的内部偏移，相对组基址 `B = 0xA8 + 2632*g`）

| 组内偏移 | 字节 | 内容 | 证据 |
|---|---|---|---|
| `+0x00–0x10` | 16 | id@0 / state@4 / curSlot@8 / 保留@C | `0x4FC75B mov DWORD PTR [edi+0xac],0x2`（组内 +0x04 = state=2）；id/curSlot 见 `members_note` 组视图 |
| `+0x10–0xA10` | 2560 | `slot[32]`，每槽 80B | 80 = 5x<<4 的强度削弱（`0x4FDB52 lea ecx,[ecx+ecx*4]` + `0x4FDB58 shl ecx,0x4`） |
| `+0xA10–0xA14` | 4 | endFlag | `members_note`：endFlag@2576 |
| `+0xA14–0xA18` | 4 | delResult | `members_note`：delResult@2580 |
| `+0xA18–0xA44` | 44 | 组尾 overlay（cursor@+224 / token@208 / roleIndex@284 / 队列 96B×26 @248+96i） | `0x5003A0 lea eax,[edx+edx*2]` + `0x5003A3 lea eax,[eax+eax*4]` + `0x5003A6 lea ebx,[ecx+eax*4+0x98c]`（60B 记录） |
| `+0xA44–0xA48` | 4 | inUse | `0x4FC725 lea eax,[ebx+0xaec]`（组基+0xA44，经 +2632 偏移访问下一组） |

组 0 是**多态复用区**：运行时被实例上下文（cursor/token/roleIndex + 96B×26 队列）叠印，槽视图的 `slot[2..31]` 与它同字节不同解释。其余组的 `0xA18–0xA44` 无访问样本，只能按同布局推定。

## 4 S0：`0x48–0x58` 的四个写/读点

```
4fbf4e: 89 5e 48              mov    DWORD PTR [esi+0x48],ebx   ; Create 写入新建对象
4fbf74: 89 5e 4c              mov    DWORD PTR [esi+0x4c],ebx   ; Create 写入新建对象
4fc1f7: 8b 46 50              mov    eax,DWORD PTR [esi+0x50]   ; Update 读
4fc2b8: 8b 46 58              mov    eax,DWORD PTR [esi+0x58]   ; Update 读
```

形态：`+0x48/+0x4C` 是两个对象指针（`Create_be50` 里 new 后立即回写，`Destroy` 里逐个释放），`+0x50/+0x54` 是一对标量（`Update` 读、`SetData` 里被清零：`v2=(_DWORD*)((char*)&this->UIListBox+80)` 写 `v2[0]=v2[1]=0`），`+0x58` 是句柄/指针槽（`SetData` 写、`Update` 读两次）。四槽语义未定，只给形态。

**模型冲突（必须记录）**：#80 定谳 `UIListBox` 真实尺寸 1288B（`0x508`），而本类注解 `base_size=72`。若按 1288B 基类建模，`0x48–0x58` 落在**基类子对象内部**，根本不是派生类缺口；按 72B 建模才成为缺口。两模型互斥，本卡只记录、不改。

## 5 建议注解形态：留白 + `name_note`（不选数组成员）

两个理由都是结构性的，不是工程量：

1. **组数不闭合**：256 组需要 `0xA8+256×2632=0xA48A8`，比对象尾多 1,984B。声明 `[256]` 会越过 `binary_size`，`sizeof/迭代` 直接读越界；声明 `[255]` 又丢掉第 256 组的 712B（含 8 个真实槽）。唯一诚实写法是「255 组 + 显式截断尾」，这已经不是单一数组成员能表达的。
2. **组 0 是 overlay**：`slot[2..31]` 的字节同时是 cursor/token/roleIndex/96B 队列，同一存储两种解释。数组声明会把 overlay 钉死成槽视图，后续再想标队列就得改布局。

因此建议：

```cpp
// data/annotations/structs/CCBStage.json
"0xa8": {
  "name": "m_TaskGroups",
  "type": "unsigned char[671160]",   // 255 × 2632，仅占位
  "span_bytes": 671160,
  "source": "overlay_pending: #107 分段建模；组=2632B×255（0xA8..0xA3E60）+712B 截断尾(0xA3E60..0xA4128)；组0 与实例上下文 overlay",
  "name_note": "步长 2632 证据 0x4FDB43/46/4F/55 + 0x4FC731 add eax,0xa48；槽 80B 证据 0x4FDB52/58；上限 256 证据 0x4FC736 cmp ebp,0x100；对象尺寸只容 255 完整组。完整建模需独立结构体 CCBStageTaskGroup(2632B) + 截断尾成员 + 组0 union，见 docs/audit/2026-11-30-ccbstage-arena-model.md"
}
```

`0xA3E60` 另起一条 `unsigned char[712]`（截断尾），`0x48–0x58` 另起四条按 §4 形态标注（或按 1288B 基类模型并入 `UIListBox`，二选一需先裁基类尺寸）。**本卡不落地**，以上只是建议形态。

## 6 只读自证

```bash
git status --porcelain -- data/annotations pal3/src   # 空
```
本卡产物只有两个文件：`docs/audit/2026-11-30-ccbstage-arena-model.md`、`data/status/ccbstage_segments_20261130.json`。未运行 `apply/export/codegen/probe/match`，未改任何注解。

## 7 未覆盖

- 组内 `0xA18–0xA44` 只有组 0 样本，其余组按同布局推定（B 级）。
- S0 四槽语义未定；基类尺寸 72 vs 1288 的冲突未裁。
- 其余大步长（19998/13332/79992/40400/202/280/96/70）出现在 `OnMessage`/`AssignSlotData` 等函数里，属组 0 overlay 与 UI 子对象的另一层视图，本卡未逐条闭合。
