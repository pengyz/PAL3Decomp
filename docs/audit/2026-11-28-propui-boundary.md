# PropUI 对象边界定界（#79）

日期：2026-11-28　范围：`data/annotations/structs/PropUI.json` 的 21 个占位（11,324B）

## 0 结论

1. **21 个占位没有一个落在它自己标注的偏移上。** 逐条回溯寄存器的定值指令后，它们的真实基址分五类：
   - 11 条是 `esi+0x65cc`（= `ml_ListProp` 内部）或 `esi+0x6104`（= `m_ListGrid`/`m_ScrollHB` 一线）的**子对象基址**，被当成 `this` 折算；
   - 2 条是 `esi+0x58`（`m_PropData` 基址）漏加 0x58 的折算值；
   - 2 条落在 `m_Flag`（UIStatic）内部；
   - 1 条是 `m_pBuyListBase[i]` 堆元素的字段（`+0x260`）；
   - 5 条在全部 PropUI 方法跨度内 0 命中（含 1 条把立即数 `0x22c` 当成偏移的历史误配）。
2. 因此本卡**不产生任何正名**：把折算偏移直接改成语义名，等于把「别人对象的内部字段」登记成 PropUI 成员，比留占位更糟。21 条按卡面三态记为 **应留白 5 / 需新探针 1 / 其余 15 条「偏移不成立（基址折算产物）」**，逐条写清缺哪类证据。
3. `[0x6474, 29056)` 区间能用现有注解 + 构造点收口到 16 段（§2），其中 `ml_ListProp` 的真实长度是 **1244B（0x4DC）**，而 `data/annotations/structs/UIListBox.json` 只声明 72B —— 这是本区间无法靠类型尺寸闭合的根因，需要单独一张 UIListBox 布局卡。
4. `PropUI.json` 本次只改 21 条的 `source`/`boundary_note`（记录基址折算证据），**未改偏移、未改类型、未改名、未增删成员**；`binary_size=29056`、95 成员不变。

## 1 方法

对每个占位偏移 `O`：

1. 在 PropUI 的 20 个方法（11 个有 decomp `size_bytes`）的精确跨度 `[VA, VA+size)` 内扫 `[reg+O]`、`lea reg2,[reg+O]`；
2. 对命中指令向前回溯最近一次对 `reg` 的写（`lea reg,[src+imm]` / `mov reg,src`），记录 `src` 与 `imm`；
3. 递归到函数入口寄存器（`ecx`/`esi` = this），得到**真实绝对偏移** `O' = imm 链之和`；
4. `O'` 落在哪个已注解成员区间内，或落在哪个堆元素上，就是该访问的真实归属。

复现命令见 §5。

## 2 边界表 `[0x6474, 0x7180)`

`0x7180 = 29056 = binary_size`。段长由「下一已注解成员偏移」闭合；类型尺寸只作旁证。

| # | 起点 | 长 | 成员 | 类型 | 证据等级 | 证据 |
|---|---|---|---|---|---|---|
| 1 | 0x6474 | 1244 (0x4DC) | ml_ListProp | UIListBox | B | 下一成员 0x6950 固定；内部被 `esi+0x65cc` 基址访问（0x46d330/0x46e3db/0x47066f）；`m_nCaptionOverlay@0x6950` 由 `SetSelTexture` 之后单独赋值。**注解 UIListBox 仅 72B，须另开布局卡** |
| 2 | 0x6950 | 44 | m_nCaptionOverlay | int | B | 声明 4B，与下一成员 0x697C 之间 40B 未注解（gap） |
| 3 | 0x697C | 16 | ml_ListPropRc | tagRECT | B | 下一成员 0x698C |
| 4 | 0x698C | 740 (0x2E4) | m_btnGroup | BtnGroup | A | 类型 `BtnGroup.binary_size=740`，0x698C+740=0x6C70 精确闭合 |
| 5 | 0x6C70 | 4 | m_ctrlTime | float | B | 下一成员 0x6C74 |
| 6 | 0x6C74 | 1 | m_bCanUpdate1 | unsigned char | B | 下一成员 0x6C75 |
| 7 | 0x6C75 | 3 | m_bCanUpdate2 | unsigned char | B | 下一成员 0x6C78（含 2B 填充） |
| 8 | 0x6C78 | 160 | m_PropRemarkBk | UIStatic | B | 与 #9 起点差 0xA0；注解 UIStatic=152B ⇒ 每对象后 8B 对齐填充 |
| 9 | 0x6D18 | 160 | m_PropRemark | UIStatic | B | 同上 |
| 10 | 0x6DB8 | 160 | m_PropAtt | UIStatic | B | 同上 |
| 11 | 0x6E58 | 160 | m_MoneyRemark | UIStatic | B | 同上 |
| 12 | 0x6EF8 | 16 | m_MoneyRc | tagRECT | B | 下一成员 0x6F08 |
| 13 | 0x6F08 | 160 | m_SumProp | UIStatic | B | 同上（160 步长） |
| 14 | 0x6FA8 | 16 | m_SumRc | tagRECT | B | 下一成员 0x6FB8 |
| 15 | 0x6FB8 | 344 (0x158) | mb_OK | UIButton | A | `UIButton.binary_size=344`，0x6FB8+344=0x7110 精确闭合 |
| 16 | 0x7110 | 112 | mb_OKRc | tagRECT | B | 声明 16B，0x7110+16=0x7120，余 96B 为对象尾（0x7120..0x7180）对齐/保留 |

**可整除闭合抽查（卡面第 1 条）**：
- `0x698C + 740 = 0x6C70`（BtnGroup）
- `0x6FB8 + 344 = 0x7110`（UIButton）
- `0x6474 + 1244 = 0x6950`（ml_ListProp 段）
- 末段 `0x7110 + 112 = 0x7180 = binary_size` ✔

**顺带发现的边界问题（本卡不改，需另开卡）**：
- `UIListBox.json` 只声明 72B，但 PropUI 里 `ml_ListProp` 段实占 1244B，内部在 +0x2D0..+0x438 还有子对象与字节字段；
- `UIStatic.json` 声明 152B，PropUI 里 5 个 UIStatic 以 160B 步长排布（每对象 8B 对齐填充）；两个尺寸哪个是真值，需要一张 UIStatic/UIListBox 布局卡按构造点定谳。

## 3 21 个占位逐条三态

「真实偏移」= 按 §1 回溯得到的绝对偏移；「态」= 可正名 / 需新探针 / 应留白。「偏移不成立」是本卡新增的第 4 类事实：该偏移不是 PropUI 成员，语义名应挂在真实归属对象上（另卡）。

| 偏移 | 声明类型 | 命中指令（首条） | 基址定义 | 真实偏移 | 归属 | 态 |
|---|---|---|---|---|---|---|
| 0x178 | int | 0x46D347 `lea ecx,[edi+0x178]` | 0x46D330 `lea edi,[esi+0x65cc]` | 0x6744 | ml_ListProp+0x2D0（UIListBox 子对象，`call 0x43A770` 构造） | 偏移不成立 |
| 0x190 | int | — | — | — | — | 应留白（0 命中） |
| 0x1F4 | int | 0x46FC3B `mov ecx,[ebp+0x1f4]` | 0x46FC… `lea ebp,[esi+0x6104]` | 0x62F8 | m_ScrollHB+0x74 | 偏移不成立 |
| 0x1F8 | int | 0x46FC33 `cmp edi,[ebp+0x1f8]` | 同上 | 0x62FC | m_ScrollHB+0x78（与 0x1F4 成对，作上界） | 偏移不成立 |
| 0x22C | int | — | — | — | — | 应留白（历史「1 ref」是立即数 `0x22c`，非内存访问） |
| 0x258 | int | — | — | — | — | 应留白（0 命中） |
| 0x260 | int | 0x46FF1D `fild [eax+0x260]` | `eax=[esi+0x4008]`（m_pBuyListBase 元素） | 堆元素+0x260 | 购买列表元素结构字段 | 偏移不成立 |
| 0x2D0 | int | 0x46D357 `mov [edi+0x2d0],0x20` | `lea edi,[esi+0x65cc]` | 0x689C | ml_ListProp+0x428（布局常量） | 偏移不成立 |
| 0x2D4 | int | 0x46D361 `mov [edi+0x2d4],0x10` | 同上 | 0x68A0 | ml_ListProp+0x42C | 偏移不成立 |
| 0x2D8 | int | 0x46D36B `mov [edi+0x2d8],ebx` | 同上 | 0x68A4 | ml_ListProp+0x430 | 偏移不成立 |
| 0x2DC | int | 0x46D371 `mov [edi+0x2dc],ebx` | 同上 | 0x68A8 | ml_ListProp+0x434 | 偏移不成立 |
| 0x2E0 | int | 0x46E463 `mov BYTE [edi+0x2e0],cl` | 同上 | 0x68AC | ml_ListProp+0x438（字节字段，作 OpenScript 的 pData） | 偏移不成立 |
| 0x320 | int | — | — | — | — | 应留白（0 命中） |
| 0x48C | int | 0x46E217 `mov [edi+0x48c],0xfffffffa` | `lea edi,[esi+0x6104]` | 0x6590 | ml_ListProp+0x11C | 偏移不成立 |
| 0x490 | int | 0x46E221 `mov [edi+0x490],0xa` | 同上 | 0x6594 | ml_ListProp+0x120 | 偏移不成立 |
| 0x1118 | int | — | — | — | — | 应留白（0 命中） |
| 0x3648 | int | 0x46D17A `lea ecx,[ebp+0x3648]` | 0x46D167 `lea ebp,[esi+0x58]` | 0x36A0 | m_nBuyListCap 前 4B（0x36A4 已注解） | 偏移不成立 |
| 0x3650 | int | 0x46D196 `lea edi,[ebp+0x3650]` | 同上 | 0x36A8 | m_nBuyListCap 后 4B | 偏移不成立 |
| 0x3C90 | int | 0x46D1B7 `lea edi,[ebp+0x3c90]` | 同上 | 0x3CE8 | 未注解区（`memset 0x640` 覆盖到 0x4328，与 m_bSelFlags@0x42D0 重叠） | 需新探针 |
| 0x486C | int | 0x46EA84 `mov [esi+0x486c],ecx` | esi=this | 0x486C | m_Flag（UIStatic 0x47D4..0x4874）+0x98 | 偏移不成立 |
| 0x4870 | int | 0x46EA90 `mov [esi+0x4870],eax` | esi=this | 0x4870 | m_Flag+0x9C | 偏移不成立 |

### 3.1 需新探针的唯一一条（0x3C90 → 真实 0x3CE8）

要探什么：
1. `0x46D1B7` 之后 `memset` 的长度参数（`0x640`）与被清区间的真实起点，确认是 `0x3CE8..0x4328`；
2. `0x3CE8` 是否在 `InitUI` 之外还有写入点（`[esi+0x3ce8]` 全局扫）；
3. 0x36A8..0x3CE8、0x3CE8..0x4008 两段是否各是一组同型数组（步长？）。

探到什么就能定：若全局只有这一处 `memset` 且无字段级读写 → 判定为「初始化清零区」，可留白并在 note 记录长度；若存在字段级读写，则会带出新的成员边界，需要另开卡（本卡成员数固定 95，不能新增）。

## 4 写改内容（PropUI.json）

21 条只改 `source`（写入上表的基址链与命中指令）并新增 `boundary_note`；`evidence_level` 全部保持 `unverified`，表示「偏移不成立/未证实」。**未改名、未改类型、未改偏移、未增删成员**，`git diff` 仅这 21 条的 `source`/`boundary_note`。

为什么不做正名：卡面第 3 条要求「按 A/B 级证据把能定的成员直接改名」。经 §1 方法复核，21 个偏移处**没有一个**存在「以 this 为基址的直接访问」，改名只能靠把别人的子对象偏移硬安成 PropUI 成员名——这正是 #75 已经证伪的路径，不做。

## 5 复跑命令

```bash
# 1) 边界表（本文件 §2）
python3 - <<'PY'
import json
d=json.load(open('data/annotations/structs/PropUI.json'))
ms=sorted(((int(k,16),v.get('name'),v.get('type')) for k,v in d['known_members'].items()))
lo=[x for x in ms if x[0]>=0x6474]; size=d['binary_size']
for i,(o,n,t) in enumerate(lo):
    end=lo[i+1][0] if i+1<len(lo) else size
    print(hex(o),end-o,n,t)
PY

# 2) 基址回溯（§1 方法的最小实现）
grep -n 'lea    edi,\[esi+0x65cc\]\|lea    ebp,\[esi+0x58\]\|lea    edi,\[esi+0x6104\]' data/status/_disasm_cache.txt | head

# 3) 单条证据原文
grep -n '46d330:\|46d347:\|46e463:\|46e217:\|46fc3b:\|46ff1d:\|46ea84:\|46d17a:' data/status/_disasm_cache.txt

# 4) 注解一致性
python3 pipeline/check_annotations.py
```

## 6 读数（提交时实测）

独立性先交代：本卡只改 `PropUI.json` 的 21 条 `source` / `boundary_note`（元数据），未改偏移/类型/成员名/成员数，也不触碰 codegen 输入的结构布局。

| 项 | 读数 | 说明 |
|---|---|---|
| `check_annotations` | `0 new errors + 34 frozen(advisory), 111 warnings — PASS` | 本卡落库后实跑 |
| `probe all` census | `generated_at=2026-11-28T03:28:08`，`total 229 / ok 161 / fail_own 68 / 错误合计 582` | `PropUI.cpp` 仍 fail 4（`C2109@762`、`C2440@864`、`C2664@873`、`C2440@1546`），与卡前一致 |
| `match` 单跑（独占窗口，前后 `ps` 无管线进程） | **L1 204 → 193**，`semantic 12 → 11`，`population 1234/1348 → 1176/1291`，`coverage 101 → 96`，`MATCH_RC=1`，ratchet 拒绝并还原基线 | 11 条 LOST 全在**本卡写域外**：`CCBPanelSlot::??_G`、`CCBUIPanel::FocusCurrentRole/SetUserData/??_G`、`CEffExplosive::AllocEffect/GetEditorObjDescription/GetEditorTaskDescription/??_G`、`UICoverFrm::SetCoverTexture`、`UIPushButton::IsHidden/??_G`；这些单元当前 `status=ok`，说明是**代码生成变化**（别人的注解/goal 改动）而非编译失败 |

L1 的三限定（按项目口径）：只统计「截断到原函数长度 + 长度相等 + 重定位 4 字节 don't care」的比较；本次 `[metric]` 为 L1 字节 8288 / 重定位覆盖 2212(26.7%) / 隐藏差异 1566(18.9% / 70.8%)，站点值核对 `ok=2074 mismatch=0`。

结论：本卡的元数据改动不可能造成 L1 位移；204→193 的 11 条丢失全部落在别卡的代码面上（`CCBUIPanel`/`UIPushButton`/`CEffExplosive`/`UICoverFrm`/`CCBPanelSlot`），需要 lead 裁决要么按「本卡只做定界、读数只作记录」验收，要么先让相应修复卡把 11 条拿回来再复跑。**不申请 rebaseline**。


## 7 后续待开卡（不在本卡写域）

1. **UIListBox / UIStatic 布局卡**：`ml_ListProp` 段 1244B vs 注解 UIListBox 72B；UIStatic 152B vs 160B 步长。定谳后才能把本次发现的 `ml_ListProp+0x2D0..+0x438`、`m_Flag+0x98/0x9C`、`m_ScrollHB+0x74/0x78` 正式落到对应类里。
2. **0x3CE8 清零区探针**（§3.1），决定是留白还是新增成员组。
3. 21 条占位真正删除/重排（会改成员数，需单独立项）。
