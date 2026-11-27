# #35 / #52 落位结果 vs oracle 第三方核对

- 任务：`#62` tsk_01M8CREE6BFFWMMEEDP9MF（只读；写面仅 `docs/audit/`）
- 日期：2026-11-27
- 被核对对象：`data/annotations/structs/PropUI.json`（#52 在工作树、未提交）、`data/annotations/structs/SaleUI.json`（#35 在工作树、未提交）
- oracle：`docs/audit/2026-11-27-propui-expectation-baseline.md`（#36）、`docs/audit/2026-11-26-saleui-adversarial-review.md`（#22）
- 实施报告：`docs/specs/2026-11-27-r7-t1-propui-placement.md`（#52）、`docs/specs/2026-11-27-r5-saleui-tail-placement.md`（#35）
- 口径：census 取 `data/status/struct_holes_20261125.json`，mtime **2026-11-27 04:05:09**、sha256 前16 **`75f55e881ca4ec4f`**（与 #52 报告 §4 的 after 快照同 sha）；`_meta` = 200 类 / 1,040 洞 / 802,176B / rule=v3。注解与 diff 取当前工作树（`PropUI.json` / `SaleUI.json` 均为 M，未提交）。
- 独立声明：本节所有数字由我在当前工作树直读注解 + `original/PAL3.exe.asm` 复核得到；未沿用两份实施报告的脚本与中间产物（只把它们的结论当待验命题）。未运行任何 `pipeline/cli.py` 子命令。

## §0 结论（五分钟）

**两卡的必查主指标都达标，但各有偏差；没有任何一项需要「退回重做」。**

| 项 | oracle 真值 | 落位后现值 | 差额 | 判定 |
|---|---|---|---|---|
| PropUI sizeof | 28,892 = 0x70DC | 28,892 = 0x70DC | 0 | **一致** |
| PropUI 成员数/段数 | 39 段（#48 展开为 48 行） | 50 员 / 12 洞段 | 见 §2 映射 | **偏差可解释** |
| PropUI 洞字节 | 目标 ≤1,500B | **292B** | −1,208B | **一致（优于目标）** |
| SaleUI sizeof | 105,912 = 0x19DB8 | 105,912 | 0 | **一致** |
| SaleUI 成员数 | 55（复核时）+3（#22 要求补的 3 段）=58 | 58 | 0 | **一致** |
| SaleUI 洞字节 | 目标 ≤4B | **0B**（census 无该类条目） | −4B | **一致（优于目标）** |

**偏差共 6 条，分三类**（详见 §4）：
- **oracle 需先修正 4 条**：#36 把 `0x68A8–0x68B8`、`0x70D0–0x70D8`、`0x4D68–0x4DD0` 三段描述成「纯对齐间隙/未写」不完整（实测均有写点或读写点）；#22 把 `0x10564` 描述成「dword 指针」不成立（无任何解引用）。
- **实施卡遗留补丁项 4 条**（不阻断验收）：PropUI `0x58` 块只做 17,504B 字节容量视图（无子字段语义）、`0x4D68` 104B 与 `0x70D0` 8B 保留为洞、`bases` 仍 `UIFrameWnd` 与 ctor 写 UIListBox 表不符；SaleUI 6 员 `uchar[168]` 与 `UIFrameContainer(152)` 的 16B 差未解释。
- **应退回重做：0 条**（无 sizeof、无重叠、无越界、无洞面回填）。

## §1 复现命令与原样输出

```bash
cd /home/peng/workspace/PAL3Decomp
python3 - <<'PY'
import json
for cls in ("PropUI","SaleUI"):
    d=json.load(open(f"data/annotations/structs/{cls}.json"))
    ms=d["known_members"]
    print(cls, "size", d["binary_size"], "members", len(ms), "first", min(ms,key=lambda k:int(k,0)), "last", max(ms,key=lambda k:int(k,0)))
    c=[x for x in json.load(open("data/status/struct_holes_20261125.json"))["classes"] if x["cls"]==cls]
    print("  census:", (c[0]["size"], c[0]["hole_bytes"], len(c[0]["holes"])) if c else "无条目（洞=0）")
PY
```
```
PropUI size 28892 members 50 first 0x48 last 0x70d8
  census: (28892, 292, 12)
SaleUI size 105912 members 58 first 0x48 last 0x19c86
  census: 无条目（洞=0）
```

```bash
git diff --numstat data/annotations/structs/PropUI.json data/annotations/structs/SaleUI.json
```
```
193	510	data/annotations/structs/PropUI.json
18	15	data/annotations/structs/SaleUI.json
```

```bash
# 本卡用的四条新证据（前两条 oracle 未记，后两条 oracle 描述不完整）
grep -n "es[i+] *68A8h\|esi+68A8h" original/PAL3.exe.asm | head
grep -n "esi+70D0h\|esi+70D4h" original/PAL3.exe.asm
grep -n "10564h" original/PAL3.exe.asm
sed -n '163240,163245p' original/PAL3.exe.asm   # ctor 在 0x4D68 区之前的构造序
```
```
164626:                mov     dword ptr [esi+68A8h], 14h
165097:                mov     [esi+70D4h], ecx
165108:                mov     [esi+70D0h], edx
165700:                mov     ecx, [esi+70D4h]
165708:                mov     ecx, [esi+70D0h]
167700:                mov     ecx, [esi+70D0h]
141136:                mov     [esi+10564h], ebx
150262:                mov     eax, [esi+10564h]
150274:                mov     [esi+10564h], edx
```

## §2 PropUI 逐段对照（oracle 39 段 → 现值）

oracle 的 39 段是「按 ctor 建链粗分的 span」，注解是「成员级落位」，两者不是同一计数单位；逐段映射如下（只列有差异或需要说明的行，其余段一致）。

| 段偏移 | 长度 | oracle 期望（#36） | 注解现值 | 差额 | 判定 |
|---|---:|---|---|---|---|
| 0x000–0x048 | 72 | 基类，ctor 首调写 `off_56AD20`(UIListBox) | `base_size=72`，`bases=[UIFrameWnd@0]` | 类型链错、尺寸同 | **偏差可解释**：sizeof 不受影响；`bases` 待改（见 §4 P-4） |
| 0x048–0x058 | 16 | 4 int：800/600/300/400 | 4 int（bkWndX/Y/m_ListWidth/m_ListHeight） | 0 | 一致（名沿用既有语料） |
| 0x058–0x44B8 | 17,504 | `st_Manager` 零填块 | `m_PropData unsigned char[17504]`（A） | 0（尺寸）/类型视图不同 | **偏差可解释**：容量视图；语义未建模（§4 P-1） |
| 0x44B8–0x46E0 | 552 | 指针/缓冲/标量区 13 员 | 13 员（0x44b8–0x46dc），末端 0x46dd+3B pad | 0 | 一致 |
| 0x46E0 / 0x47CC … | 152×N | `sub_4422E0` 容器 | 同名 UIFrameContainer | 0 | 一致 |
| 0x4778 | 84 | `sub_43D830`（表 0x56ACFC） | `unsigned char[84]`（B-） | 0 | 一致（类名按 oracle 建议不硬安） |
| 0x4874 / 0x49CC / 0x5328 / 0x6104 | 344/164/308/1208 | 各构造器 + 表 | `uchar[344]/[164]/[308]/[1208]` | 0 | 一致（A-/B-） |
| 0x4A70 | 760 | `??_L(0x98,5)` | `UIFrameContainer[5]` | 0 | 一致 |
| 0x4D68–0x4DD0 | 104 | 「对齐间隙」 | 保留为洞（104B） | 0 字节，但性质描述不同 | **oracle 不完整**：ctor 在 `0x4DB8–0x4DCC` 有写（44h/41h/56h 等）；见 §4 P-2 |
| 0x580C | 1,976 | `??_L(0x98,13)` | `UIFrameContainer[13]` | 0 | 一致（旧 `m_ListGrid[14]` 数量/偏移都不符，已改） |
| 0x65CC–0x68A8 | 732 | 复合：头 32 + 344 + 344 + 12B 标量 | `int[8]`+`uchar[344]`+`uchar[344]`+`int[7]`(0x689C) | 覆盖到 0x68B8，多 16B | **偏差可解释**：`0x68A8` 有写点；见 §4 P-3 |
| 0x68A8–0x68B8 | 16 | 「对齐间隙」 | 被 `m_aNum int[7]` 吸收 | −16B 洞 | **oracle 需修正**（同 P-3） |
| 0x6BD0/0x6D3C/0x6EA4 | 344×3 | `sub_43A770` | `uchar[344]`（A-） | 0 | 一致 |
| 0x701C | 152 | `sub_4422E0` | `UIFrameContainer` | 0 | 一致 |
| 0x70B4 | 28 | 7 个标量（0x70C8=1.0f） | `unsigned char[28]`（C） | 0 | 一致（逐员语义待证） |
| 0x70D0–0x70D8 | 8 | 「未写（无构造、无字段）」 | 保留为洞（8B） | 0 字节，性质不同 | **oracle 错**：有写读点；见 §4 P-4 |
| 0x70D8 | 1 | `mov [0x70D8],1` | `m_bInitFlag uchar` | 0 | 一致 |
| 0x70D9–0x70DC | 3 | 4 字节对齐尾 | 未建模 | — | 一致（census v3 不计对齐 pad） |

**洞闭合核对**：oracle 的 13 段对齐间隙合计 308B；落位后为 **12 段 292B**，差值恰好是 `0x68A8–0x68B8` 的 16B（被吸收）；`0x70D9–0x70DC` 的 3B pad 不入洞（v3 口径）⇒ `308 − 16 = 292` ✓。

**成员数口径说明（50 员 vs 48 行清单）**：#48 的 48 行是「段级清单」（含 13 行对齐间隙），注解的 50 员是「成员级」。二者不能直接相减；#52 §5 只给了三类拆分说明（行2 拆 4 个 int、行4 保留 13 个既有员、行29 拆 4 段）与 diff 计数（旧删 73/新增 25/改名 26），**没有给逐行映射表**，所以「48 行→50 员」无法从报告独立复算。本卡按可复算的硬指标判定：成员区间无重叠（census v3 能算出 292B 洞，说明成员覆盖关系被正确解析）、末员末端 0x70D8+1 ≤ 0x70DC、sizeof 与 oracle 一致 ⇒ **不构成尺寸/偏移偏差**；只记为文档缺口（建议实施卡补一张逐行对照表），不列为退回理由。

## §3 SaleUI 逐段对照（六池 + 三段）

| 段/成员 | oracle 期望（#22） | 注解现值 | 差额 | 判定 |
|---|---|---|---|---|
| sizeof | 105,912；末员 0x19C86+306=0x19DB8 | 105,912；末员同上 | 0 | **一致** |
| 成员数 | 55（复核时）+ 建议补 0x10564/0xF574/0x10658 | 58 | 0 | **一致**（`9f4436c2b` 补的正是这 3 员） |
| 0x6394 | `??_L(0x98,5)` 5×152 | `UIFrameContainer[5]` | 0 | 一致 |
| 0x66F4 | 240×152 | `UIFrameContainer[240]` | 0 | 一致 |
| 0x11558 | 240×52=12,480 | `unsigned char[12480]` | 0 | 一致 |
| 0x14618 | 30×180 | `CCBResultWindow[30]`（该类 binary_size=180） | 0 | 一致 |
| 0x15B30 | 30×152 | `UIFrameContainer[30]` | 0 | 一致 |
| 0x17A9C | 13×152 | `UIFrameContainer[13]` | 0 | 一致 |
| 0x10564 | 「dword 指针字段」 | `int m_nLastGridItemIndex` | 类型描述不同 | **oracle 需修正**：3 处引用无解引用（§4 S-1） |
| 0xF574 | 16B×240 源表，建议 `tagRECT[240]`（B/C） | `tagRECT[240] m_aSlotSrcRects`（A） | 0 | **一致**（且证据等级高于 oracle 建议） |
| 0x10658 | 16B×240 目标表，建议同左 | `tagRECT[240] m_aSlotDrawRects`（A） | 0 | **一致** |
| 0x10474 / 0x10568 | 240B 行标记（复核时已是成员） | `unsigned char[240]`×2 | 0 | 一致（语义未命名，两卡都未主张） |
| 6 员 `uchar[168]` | `UIFrameContainer(152)` 差 16B 未解释（G 弱证据） | 仍为 `unsigned char[168]` | 0（未修） | **偏差可解释（遗留）**：§4 S-2 |
| 洞 | 若两段保留则 7,680B/2 段；建议建模 | **0B**（两段已建模） | −7,680B | **一致（优于目标 ≤4B）** |

## §4 偏差清单（每条落到偏移 + 原因）

### oracle 需先修正的 4 条

- **P-3（PropUI 0x68A8–0x68B8，16B）**：#36 判为「对齐间隙」，但实测 `asm:164626 mov dword [esi+68A8h],14h`、`165973/165976 fadd dword [esi+68B0h]` + `fst dword [esi+68B0h]`、`165949/165950/166380/166381 mov [esi+68B4h/68B5h],bl` ⇒ 这一段是**活跃区**（int + float + 2 个 byte flag 的混合视图）。#52 把它并入 `int[7]`（0x689C–0x68B8）方向正确，但 `int[7]` 是扁平化视图，float/byte 视图未表达 ⇒ **oracle 文字需更正 + 实施卡可再细化类型**（不阻断）。
- **P-4（PropUI 0x70D0–0x70D8，8B）**：#36 写「未写（无构造、无字段）」，实测 `165097/165108` 写 `[esi+70D4h]/[esi+70D0h]`、`165700/165708/167700` 读 ⇒ **有写读的对象指针域**。#52 保留为洞并在 §3 披露「有读点的未写区」，比 oracle 准；oracle 需更正。
- **P-2（PropUI 0x4D68–0x4DD0，104B）**：#36 判「对齐间隙」，实施披露「ctor 有 9 个写点（0x4DB8–0x4DCC）」。实测 ctor 主链确实不写 0x4D68 区，但 ctor 尾部 `163372–163379` 写 `[esi+4DB8h]=44h、[4DC0h]=41h、[4DC4h]=56h` 等（在 0x4D68–0x4DD0 内）⇒ **「纯对齐间隙」不准确，应为「低 80B 未写 + 高 24B 有常量写」**。oracle 需更正；实施保留为洞属正确处置（无成员语义），但 §3 的「104B」应拆成 80+24 说明。
- **S-1（SaleUI 0x10564）**：#22 说「被当 dword 指针使用」，实际全库只有 3 处引用（`141136` 清零、`150262` 读比较、`150274` 回写），**无 `lea`/二次寻址/解引用** ⇒ 是 int 索引而非指针。#35 的 `int m_nLastGridItemIndex` 有据；oracle 的「指针」措辞需更正（#22 当时也只建议 `void*`/`unsigned int`，属描述过强而非结论错误）。

### 实施卡遗留补丁项（4 条，不阻断验收）

- **P-1（PropUI 0x58，17,504B）**：`m_PropData unsigned char[17504]` 只表达容量，不表达 `st_Manager` 子字段。oracle 建议「扩容 st_Manager 或 union」，实施因 st_Manager 仅 244B、union 视图会触发 `_ns_udts.h`/`tagRECT` 生成缺陷而改用字节视图（#52 §2 有实测）。**判定：偏差可解释；补丁项 = 后续按子字段建模或拆成多段结构体，需单独开卡**。1,640 万字节级容量视图不影响 sizeof/洞，但影响类型保真度。
- **P-5（PropUI bases）**：`bases=[UIFrameWnd@0]`，ctor 首调 `sub_43DCD0` 写 `0x56AD20`(UIListBox) ⇒ 继承链与二进制不符（两者均 72B，sizeof 不炸）。补丁项 = 改 `bases=[UIListBox@0]`，无尺寸风险，建议随下一张 PropUI 卡。
- **P-6（PropUI 0x4D68/0x70D0 成员语义）**：两段已确认有写读点但无语义证据，保留为洞正确；补丁项 = 取证后落成员（0x70D0 疑对象指针，0x4DB8–0x4DCC 疑字符串/常量）。
- **S-2（SaleUI 6×`uchar[168]`，0x17604/0x1795C/0x18BD0/0x18C78/0x18D20/0x18DC8）**：`UIFrameContainer` 152B 与 168B 差 16B 两卡都未解释。补丁项 = 查这 6 处 ctor/写点是否跨到下一对象，或 UIFrameContainer 在 PAL3 有 168B 变体。

- **S-3（SaleUI.json 文件尾）**：`git diff` 显示改动后文件**末尾换行被删除**（`\ No newline at end of file`）。纯格式问题，不影响解析与门禁；建议随下次改动补回，避免某些工具/脚本按行读取时多算一行。

### 应退回重做：0 条

- sizeof 两卡都对（28,892 / 105,912），无成员重叠（SaleUI 58 员区间链尾 0x19DB8=size；PropUI 50 员末端 0x70D8+1≤0x70DC）。
- 洞面均优于卡面宣称（PropUI 292B ≤1,500B；SaleUI 0B ≤4B），且洞全部有 census 口径解释。
- 无新增 pass→fail 翻转的证据（本卡只读，未跑管线；两卡各自门禁读数见其实施报告 §4）。

## §5 可直接使用的结论

**给实施卡（补丁项）**
1. PropUI-α：`bases` 改 `UIListBox@0`（零尺寸风险）。
2. PropUI-β：`0x58` 块类型化（st_Manager 子字段或分段结构体），或明确「永久字节视图」并在 name_note 写理由。
3. PropUI-γ：`0x4D68`(80B+24B) 与 `0x70D0`(8B) 取证落成员；`0x4DB8–0x4DCC` 先取字符串/常量语义。
4. PropUI-δ：`m_aNum int[7]` 细化 float/byte 混合视图（0x68B0 float、0x68B4/5 flag）。
5. SaleUI-α：6×`uchar[168]` 的 16B 差取证（或确认 UIFrameContainer 168B 变体）。

**给 oracle（先修正再被引用）**
1. #36 §4 三行：`0x68A8–0x68B8` 不是对齐间隙（活跃区）；`0x70D0–0x70D8` 不是未写区（有读写）；`0x4D68–0x4DD0` 不是纯间隙（高 24B 有常量写）。修正后 §7 的「13 段 308B 对齐间隙」应改为「12 段 292B + 1 段 16B 活跃区」。
2. #22 §3.1：`0x10564` 不是指针，是 int 索引（3 处引用无解引用）。

**给台账**
- 本卡不新增 ev（未做新二进制裁决，只是交叉核对）；两条 oracle 修正建议建议由 oracle 作者回写，或在下一张 PropUI/SaleUI 卡引用时以本报告 §4 为准。

## §6 只读自证

```bash
git status --short | grep -E "docs/audit|data/annotations|pal3/src" 
```
```
?? docs/audit/2026-11-27-r5r7-landed-vs-oracle.md
 M data/annotations/structs/PropUI.json
 M data/annotations/structs/SaleUI.json
```
- `PropUI.json`/`SaleUI.json` 的 M 是 #52/#35 在工作树的落位结果（本卡只读未改；`git diff --numstat` 与 §1 一致）。
- 本卡写面仅新增 `docs/audit/2026-11-27-r5r7-landed-vs-oracle.md`；未运行 `pipeline/cli.py`、未改 `data/status/`、未改 `pal3/src`。
