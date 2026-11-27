# 独立复核：#1 R4 归因（L1 189→188 与 RoleStatePanel C2440）

- 复核人：对影（QA，逆向验收）
- 被复核对象：#1 `tsk_01M8BW9PT0DT4XBQ7TMX01` 及其报告 `data/status/match_red_attribution_20261126.md`
- 复核时间：2026-11-26 20:40 前后；仓库 HEAD `e4378a1c4`
- 复核方式：不采信报告自述，独立复跑 match（两次独立进程）、独立直编 MSVC6 复现 C2440、独立逐单元差分、独立核对基线哈希
- 只读约束：本卡未改 `s4_baseline.json`、未改被复核报告、未改生产代码、未跑 `apply/export/codegen`；本文件是唯一新增

## 0. 裁决摘要

| 复核项（#7 resultDefinition） | 结论 | 一句话证据 |
|---|---|---|
| ① 独立复跑确认 L1=188，且 0x4A2150 的 30B 删除析构为「单元未参与比对/未发射」，非内联/partial | **确认** | 两次独立 match 均 `L1 188 / partial 810 / matched 1132 / population 1238`，均打印同一条 `LOST … @4858192 size=30`；该单元在 detail 的 units 表整组消失（17 条 partial 行随单元一起不见） |
| ② `s4_baseline.json` 未被修改、未重锚 | **确认** | 文件 sha256 `f3aa8279…372` 与 `git show HEAD:` 逐字节相同，`git status`/`git diff` 对该文件为空；`rebaseline` 仍是 R2 记录（`at=2026-11-26T14:17:46`） |
| ③ 复现 C2440@777 与 detail 逐单元差分（唯一差异单元 RoleStatePanel.cpp，17 条 partial，148 共有单元 807 行零差异） | **确认（两处口径需修正）** | 直编 rc=2、恰 1 条 C2440@777（文本一致）；only-cur 单元确为 `RoleStatePanel.cpp`（17 行），only-reg 为空，148 共有单元各 807 行。**但「807 行零差异」不严格成立**，见 §3.4 |
| ④ 裁决真退化/渲染 churn/基线错误，能否重锚 | **确认真退化；不可重锚** | 唯一消失单元可定位、行数账严丝合缝（partial −17 / L1 −1 / units −1）；无全库重渲；基线合法且未被改 |

**一句话结论**：报告的核心归因成立并可独立复现（R3 新增 `m_bRtVisible` → cpp:777 C2440 → 单元 S2 fail → match 排除整单元 18 行 → L1 −1）；报告正文的「807 行零差异」与摘要的「保住原始 8 字节清零」两处措辞需修正口径（细节见 §3.4、§5），不影响裁决。另发现一条**既有的布局缺陷**（`m_bRtVisible` 编译期落在 `+0x25E20` 而二进制是 `+0x25B78`），与本次 L1 损失无关，但必须在 #6 之前单独处理，见 §5。

## 1. 对账矩阵

| # | 待证事实 | 报告口径 | 我的独立读数 | 一致？ |
|---|---|---|---|---|
| 1 | 当前 L1 | 188 | 188（两次独立运行） | ✅ |
| 2 | matched / symbols | 1132/1238 | 1132/1238 | ✅ |
| 3 | partial | 810 | 810 | ✅ |
| 4 | LOST 行 | `RoleStatePanel::\`scalar deleting destructor'(uint) @4858192 size=30` | 同一条，两轮逐字相同 | ✅ |
| 5 | population | 1152/1259 → 1132/1238 | 同 | ✅ |
| 6 | coverage | 93 → 91 | 同 | ✅ |
| 7 | L1 身份集差分 | 丢失 1、新增 0 | 丢失 1（即 dtor）、新增 0 | ✅ |
| 8 | 唯一消失单元 | `RoleStatePanel.cpp`，17 条 partial | 同（only-cur 集合就这一个名字） | ✅ |
| 9 | `s_RoleState.cpp` 是否内联 | 两轮都在、各 3 条 partial | 两轮都在、各 3 条 partial | ✅ |
| 10 | 共有 148 单元「807 行零差异」 | 0 行差异 | 147 单元逐行相同；1 行（CCBControlWindow）3 个计量字段不同 | ⚠️ 口径需修正（§3.4） |
| 11 | C2440@777 | census 记 1 条 error / warnings 80 | 直编 rc=2、1 条 error（文本一致）/ warnings 79 | ✅（warnings 计数差 1，不影响 error 判定，§6） |
| 12 | cast 后 dtor 与原始 30B 的关系 | 仅两处 call rel32 + size 外 NOP | 逐字节复算：diff 位点 `[4,5,17,18,19]` 全落在 reloc 窗口 `[4-7]`/`[17-20]` 内，非重定位字节全同，尾部 `9090` | ✅ |
| 13 | 基线未改未重锚 | 未改未重锚 | 文件与 HEAD 同 sha256、git 干净、rebaseline 仍 R2 | ✅ |
| 14 | 「保住原始 8 字节清零」 | 8 字节（两笔 dword） | 形状/宽度成立；**目标偏移是 `+0x25E20`，不是原始 `+0x25B78`** | ⚠️ 需限定（§5） |

## 2. ① L1=188 与 0x4A2150 的状态：单元未参与比对（不是内联、不是 partial）

### 2.1 两次独立复跑（不同进程、不同工作副本）

| 运行 | 时间 | 日志 | L1 | partial | matched/symbols | LOST 行 |
|---|---|---|---:|---:|---|---|
| A | 19:29（现网 loop） | `pipeline/_logs/loop_match.log` | 188 | 810 | 1132/1238 | `LOST RoleStatePanel::\`scalar deleting destructor'(uint) @4858192 size=30` |
| B | 20:33（/tmp/qa_repro 独立副本） | `/tmp/qa_repro/match_repro.log` | 188 | 810 | 1132/1238 | 同上，逐字相同 |

运行 A 的关键原文（`pipeline/_logs/loop_match.log:161,194-204`）：

```
matched 1132/1238 symbols | L1 188 | partial 810 | oob 0 (text_end 0 / file_end 0) | unmatched 239 | compile-skip 0 | unresolved-synth 134
[L1 ratchet] previous 189 -> current 188
[L1 ratchet] semantic: previous 12 -> current 12 (L1+sem: 201 -> 200)
[L1 ratchet] population: previous matched=1152/1259 -> current matched=1132/1238
[L1 ratchet] coverage: previous carrier.paired=93 -> current 91
[L1 ratchet] 丢失函数 1 个(身份差分):
[L1 ratchet]   LOST RoleStatePanel::`scalar deleting destructor'(uint) @4858192 size=30
[L1 ratchet] 新增 L1 0 个
[L1 ratchet] baseline+detail pair restored to previous run ... regressed detail → data/status/archive/s4_diff_detail_regressed_20261126T192902.json
[L1 ratchet] REGRESSION: byte-perfect functions lost — investigate before committing
```

运行 B 的读数与 A 完全同口径（`matched 1132/1238 | L1 188 | partial 810`，LOST/population/coverage 同），且 B 结束时把 regressed detail 归档为 `data/status/archive/s4_diff_detail_regressed_20261126T203355.json`。

**两份归档文件严格 JSON 相等**（`json.load` 后 `==` 为 True，均 `l1=188 / partial=810 / units=148 / 807 条 partial 行`）⇒ 该红不是偶发抖动，可复现。

### 2.2 身份集直接对账

```bash
python3 - <<'PY'
import json
b=json.load(open('data/status/s4_baseline.json'))
print('baseline l1_identity', len(b['l1_identity']))
print([e for e in b['l1_identity'] if 'RoleStatePanel' in json.dumps(e)])
c=json.load(open('data/status/s4_l1_identity_cur.json'))
print('cur l1_identity', len(c), 'RS entries', [e for e in c if 'RoleStatePanel' in json.dumps(e)])
PY
```

实测：基线 189 条，含 `["RoleStatePanel::\`scalar deleting destructor'(uint)", 4858192, 30]`；19:29 那轮的当前身份集 188 条，**没有任何 RoleStatePanel 条目**，也**不含 0x4a2150**。

### 2.3 为什么是「单元未参与比对/未发射」，而不是「内联」或「partial」

三条互斥判据，逐条排除：

1. **不在比对域**：match 只比对 S2 通过的单元；`probe_census.json` 里 `pal3/src/Misc/RoleStatePanel.cpp` 为 `status: "fail"`、`errors` 仅 1 条（line 777 / C2440）⇒ 无 obj ⇒ 该单元不进 passing 列表。日志 `population` 从 1152/1259 掉到 1132/1238，与「一个单元整体退出」一致。
2. **不是 partial**：partial 是「比对了、但字节不等」，会留在 detail 的 units 表里（`s_RoleState.cpp` 3 条 partial 就是活样本，两轮都在）。而 RoleStatePanel 在存档 detail 的 units 表里**整组不存在**（only-reg 为空、only-cur 才是它），dv 单元级消失，不可能由 partial 降级产生。
3. **不是内联**：内联是函数级事件，符号若仍在会被配对（或被识别为等价体）；若被折叠，detail 的 units 表不会整单元消失。且我直编同一份源得出的 dtor 体是独立完整函数（§3.3，32B，仅 rel32 占位与尾部 NOP 与原始 30B 不同）⇒ 编译侧根本没有内联掉这个符号。

### 2.4 排除「s_RoleState.cpp 内联」旧归因

`docs/handoff/2026-11-26-struct-hole-campaign-handoff.md:72` 的「s_RoleState.cpp 内联导致 LOST」不成立：存档与当前 detail 里 `pal3/src/Misc/s_RoleState.cpp` **都存在且各 3 条 partial**；真正消失的是 `RoleStatePanel.cpp`。报告 §2.3 的这条反驳我独立复现，**确认成立**。

## 3. ③ 复现 C2440@777 与 detail 逐单元差分

### 3.1 census 侧读数（`data/status/probe_census.json`）

- `generated_at: 2026-11-26T19:14:46`，单元总数 229，S2 ok 157。
- `pal3/src/Misc/RoleStatePanel.cpp`：`status: "fail"`，`errors` 长度 1（`warnings` 是计数 80，不是数组；`secs: 0.72`），`line 777`：
  `'=' : cannot convert from 'char [8]' to 'unsigned long *'`（C2440）。

### 3.2 独立直编复现（不经过 probe）

用 MSVC 6.0 SP0（wine）与同一组旗标直编原始源（未改一个字）：

```
/nologo /TP /c /W3 /O2 /Ob2 /Oi /Ot /Oy /GF /Gy /GX /GR /MT /Gd
INCLUDE: <repo>/include, <repo>/pal3/src, tools/compilers/msvc6.0/Include, tools/vc6/Include
```

结果：**rc=2，无 obj，恰 1 条 error**，文本与 census 完全一致：

```
...\RoleStatePanel.cpp(777) : error C2440: '=' : cannot convert from 'char [8]' to 'unsigned long *'
```

⇒ 报告的根因环（成员 `unsigned char[8]` → 局部 `_DWORD *` 赋值）**独立确认**；该错误不依赖 probe 的编译环境特化。

### 3.3 cast 变体的 dtor 字节对账（报告 §4.2）

只把 777 行改为 `m_bRtVisible = (unsigned long *)this->m_bRtVisible;` 后重编：**rc=0**，obj 生成，`??_GRoleStatePanel@@UAEPAXI@Z` 存在，COMDAT `.text` 节 32 字节。

```
编译 32B : 568bf1e800000000f644240801740956e80000000083c4048bc65ec20400 9090
原始 30B : 568bf1e8f8020000f644240801740956e8abfb090083c4048bc65ec20400
```

逐字节复算：去掉尾部 2 个 NOP 后长度相等；差异位点 `[4,5,17,18,19]`，全部落在两处 `call rel32` 的 4 字节窗口 `[4-7]`、`[17-20]` 内；**非重定位字节 0 差异**。按 CLAUDE.md 的口径（重定位 4 字节 don't-care + 截断到原长），该 dtor 满足 L1 判据。

⇒ 报告「修复后该 dtor 应恢复 L1」**确认**（但注意这只对 dtor 成立，不对整个单元成立，见 §5）。

### 3.4 detail 逐单元差分（决定性证据）

对比 `data/status/s4_diff_detail.json`（当前=基线侧，l1=189/partial=827/units=149）与 `data/status/archive/s4_diff_detail_regressed_20261126T192902.json`（19:29 那轮，l1=188/partial=810/units=148）：

- only-cur 单元：**唯一一个** `pal3/src/Misc/RoleStatePanel.cpp`，带 **17 条 partial 行**；
- only-reg 单元：**0 个**；
- 共有单元 148 个，两侧 partial 行总数各 **807**；
- 逐行严格比较：**147 个单元逐行完全相同**，**1 个单元有 1 行不同**：
  - `pal3/src/Combat/CCBControlWindow.cpp` 第 7 行 `?CreateControls@CCBControlWindow@@QAEDPAHH@Z`，
    仅 3 个计量字段不同：`sem_real 358→356`、`reloc_skipped 132→131`、`n_diff 461→459`（`symbol`/`status` 完全相同，方向是存档侧更少）。

**口径修正 1**：报告 §1.3 写「两边共有的 148 个单元：807 行逐行一致，0 行差异」**不严格成立**，应改为「147 个单元逐行一致；唯一的行级差异是 CCBControlWindow.cpp 第 7 行的 3 个计量字段，符号/状态不变，不影响 L1 与单元计数」。该差异不改变「唯一消失单元 = RoleStatePanel.cpp」这一决定性结论。

行数账（独立复算，严丝合缝）：`partial 810→827 = +17`，`units 148→149 = +1`，`L1 188→189 = +1`，与「17 条 partial + 1 条 L1（删除析构）随单元一起回来」完全对应。

## 4. ② 基线完整性：未修改、未重锚

```bash
sha256sum data/status/s4_baseline.json
# f3aa8279df6d0440dd9e28b85366ad935755415b6f7cf93b8d151c78f659d372
git show HEAD:data/status/s4_baseline.json | sha256sum
# f3aa8279df6d0440dd9e28b85366ad935755415b6f7cf93b8d151c78f659d372  -
git status --porcelain data/status/s4_baseline.json
# （空）
```

内容读数：`match_L1=189`、`matched=1152`、`symbols=1259`、`partial=827`、`l1_identity` 189 条（含 §2.2 所述 dtor 条目）。

`rebaseline` 字段（唯一一次，R2 记录）：

```
at=2026-11-26T14:17:46
prev_match_L1=189  cur_match_L1=189
reason="R2 诚实增益重锚: L1 188→189(matched 1146/1254→1152/1259), UIFrameC…"
```

棘轮日志（`loop_match.log:203`）明示本次**没有**写基线：`baseline+detail pair restored to previous run (ratchet may only advance explicitly)`，退化明细被移入 `data/status/archive/`。两次独立运行（19:29、20:33）都走同一条 restore 路径 ⇒ 「保持红、不重锚」既成事实。

## 5. ④ 裁决与处置建议

### 5.1 裁决：真退化（单元级），非渲染 churn，非基线错误

1. **真退化**：R3（`ac9c67673`）把 `m_bRtVisible` 落为 `verified` 成员后，codegen 产物 `pal3/src/Misc/RoleStatePanel.cpp:777` 出现 `m_bRtVisible = this->m_bRtVisible;`（局部 `_DWORD *`）→ C2440 → 单元 S2 fail → match 整单元退出 → L1 −1。每一环都有独立读数（census / 直编 / detail / 棘轮日志）。
2. **非 churn**：148 个共有单元里 147 个逐行相同、无一个单元/行改变 status；`s_RoleState.cpp` 两轮都在（3 条 partial）。不存在「全库重渲导致大规模配对漂移」。
3. **非基线错误**：`s4_baseline.json` 与 HEAD 同哈希；189 有 R2 的显式重锚记录且当时该 dtor 确为 L1（`l1_identity` 可查）；本轮无新 `--rebaseline`。
4. **不可重锚**：①退化可定位、可修复（#6 已排期）；②重锚会把这条 30B dtor 从保护面移除，等于把真退化登记为常态；③棘轮当前的「拒绝自动对齐 + 归档退化明细」正是 2026-11-26 审计要求的 C1a masking 防护，行为正确。

### 5.2 口径修正 2：「保住原始 8 字节清零」只能按「宽度」读

报告 §2.2 对二进制形态的分析正确（原始 `0x4A6185`：`add esi,0x25b78; xor eax,eax; mov [esi],eax; mov [esi+4],eax` = 两笔 dword = 8 字节；case1003 另有八笔 byte 清零，故成员不能改 `unsigned long[2]`）。但**当前树编译出的清零目标不是原始地址**：

- 我独立编译 cast 变体，在 obj 中检索到 `899e205e0200` / `899e245e0200`（`mov [esi+0x25E20],ebx` / `mov [esi+0x25E24],ebx`），**检索不到任何 `+0x25B78` 的清零指令**；
- 编译期探针 `offsetof(RoleStatePanel, m_bRtVisible) = 155168 = 0x25E20`，注解是 `0x25B78`，**偏移差 `0x2A8`**；`offsetof(m_nRtIndex)=0x25E28`；
- 编译器裁判 `python3 tools/audit_type_layout.py --only RoleStatePanel` 报 `RoleStatePanel 成员=67 ✗ 冲突 68/67`（逐条「声明 +0xNN 但实际不是」）；
- 偏差可完全由两处生成头 gap 解释：首部 `_gap_004[84]`（按 base=4 起算，实际基类 `UIListBox` 为 0x48，+0x44）+ 9 个 `UIFrameContainer`（编译 sizeof 220 vs 注解 152，各 +0x44，合计 +0x264）。
- 独立佐证：#2（玄策）在不知我结论的情况下报出同一组数字（`0x25E20 vs 0x25B78`、`sizeof(UIFrameContainer)=220 vs 152`）。
- **根因链（本次已取证到代码行，不再是线索级）**：同一个「基类」在两个数据源上分叉——
  ① 头文件的基类声明来自**注解**（`pipeline/gen/stages/emit_headers.py:2415-2433`：`_annview.struct_by_class` → `base_names`，`RoleStatePanel` 注解 `bases=[UIListBox@0]`）；
  ② 而成员 gap 的 `base_size` 来自**导出**（`emit_headers.py:2748-2765`：`ann_data = _get_ida_structs()` → `ann_struct.get('bases')`）。
  实测 `asm/pal3/ida_structs.json`：`RoleStatePanel.bases=[]`、`UIFrameContainer.bases=[]`、`UIListBox.bases=[{UIWnd,0}]`、`UIWnd.bases=[]`，各 `size` 分别为 176256/152/72/68。
  ⇒ `base_size` 取到 0，头里却 `: public UIListBox` ⇒ 编译器在 4 字节 vptr 之后再加 0x48 基类，gap 仍按「只有 vptr」补 ⇒ 全体成员 +0x44；`UIFrameContainer` 同型（头继承 UIFrameWnd、base_size=0）⇒ 自身 sizeof 220 而不是注解 152，作为成员又叠加 9×0x44。
  这与仓库已有教训 `docs/knowledge/gotcha_dual_copy_table_divergence.md`（同一概念的多个副本修一漏一）同型：**基类名单与 base 尺寸来自两个源**。

**结论**：C2440 修好后，OnMessage case1000 会写出「两笔 dword / 8 字节」但**落在错误的偏移**上，仍然与原始字节不等。因此：
- 「修复后 S2 恢复、dtor 回 L1」成立；
- 「OnMessage 恢复字节匹配」**不成立**，不能作为 #6 的验收预期；
- 该布局缺陷是**既有**的（不是 R3 引入的 L1 损失成因），需要单独一张卡处理（建议 writeScopes：`data/annotations/structs/RoleStatePanel.json` + `pipeline/gen/stages/emit_headers.py` + `tests/`），并先用 `apply→export→codegen` 确认 `ida_structs.json` 的 bases 投影是否真的为空。

## 6. 局限与未做（供后续复核者）

1. **未跑完整 `loop`（apply→export→probe→match）**：本卡只读且 #7 允许「等价比对」。我用两次独立 match（19:29 现网 + 20:33 独立副本）+ 直编复现替代；两者与 loop 内产物同源（probe_census 19:14:46 → match 19:29 → 棘轮 restore）。若后续需要「从干净状态全链复跑」的读数，应由拥有写权限的卡执行。
2. **warnings 计数差异**：census 记 80，我直编 79。未追根因（多半是 probe 的 include 顺序/预定义宏差异）。它不影响 error 条数与文本，也不影响归因。
3. **CCBControlWindow 那 3 个计量字段漂移**（§3.4）只做了符号/状态级判定（相同），未追到「哪次 codegen 变化让 `sem_real` 少 2」。建议 #6 修复后全链复跑时顺带对比该单元是否回到 358。
4. **布局缺陷的「为什么导出为空」未定谳**：`asm/pal3/ida_structs.json` 里 `RoleStatePanel`/`UIFrameContainer` 的 `bases=[]` 已实测（§5），而 `UIListBox` 有正常基类；但**是 apply_annotations 没写入 IDB、还是 export 没导出**，本卡没有取证（需查 apply 日志/IDB UDT readback）。不得据此直接改 annotation 或改 codegen——先把「注解 bases → IDB → 导出」这条链的断点定位清楚。
5. 未改任何生产文件/基线/被复核报告；本文件为唯一新增。

## 7. 复现命令（只读，供复核者逐条重跑）

```bash
# 1) 基线未动 + 内容
sha256sum data/status/s4_baseline.json
git show HEAD:data/status/s4_baseline.json | sha256sum
git status --porcelain data/status/s4_baseline.json

# 2) match 侧 LOST / population / coverage
grep -nE "LOST RoleStatePanel|L1 ratchet|REGRESSION" pipeline/_logs/loop_match.log | tail

# 3) probe 侧 C2440@777（结构：d['s2']['results'] 是 229 条列表）
python3 -c "import json;d=json.load(open('data/status/probe_census.json'));\
e=[x for x in d['s2']['results'] if 'RoleStatePanel.cpp' in x['unit']][0];\
print(e['status'], e['warnings'], e['errors'])"

# 4) 逐单元差分（only-cur 单元 / 共有 807 行 / 147 单元严格相同 / 1 行计量漂移）
python3 - <<'PY'
import json
cur=json.load(open('data/status/s4_diff_detail.json'))
reg=json.load(open('data/status/archive/s4_diff_detail_regressed_20261126T192902.json'))
uc,ur=cur['units'],reg['units']
print('only-cur',sorted(set(uc)-set(ur)),'only-reg',sorted(set(ur)-set(uc)))
sh=sorted(set(uc)&set(ur))
print('shared',len(sh),sum(len(uc[u]) for u in sh),sum(len(ur[u]) for u in sh))
print('differing units',[u for u in sh if uc[u]!=ur[u]])
PY

# 5) 源码现场 + 注解
sed -n '735,785p' pal3/src/Misc/RoleStatePanel.cpp
python3 -c "import json;d=json.load(open('data/annotations/structs/RoleStatePanel.json'));\
print(d['known_members']['0x25b78'])"

# 6) 直编复现（wine MSVC6，/tmp 副本，不改仓库文件）
#    rc=2、1 条 C2440@777；把 777 行改为
#    m_bRtVisible = (unsigned long *)this->m_bRtVisible;
#    后 rc=0，dtor 32B，diff 位点 [4,5,17,18,19] 全在 reloc 窗口内，尾部 9090

# 7) 布局偏移（当前树 vs 注解）
python3 tools/audit_type_layout.py --only RoleStatePanel
```

---

## 8. 2026-11-27 追加复核（后续树已修复两处）

> 本节只更新“当前树状态”，不改变 §5.1 对 #1 的裁决（真退化、不可重锚；该判断针对 2026-11-26 19:29 那次运行）。

复核时间 2026-11-27 08:58，HEAD `140c59b5d`（工作区有并发未提交改动）。

1. **C2440 已修**：`pal3/src/Misc/RoleStatePanel.cpp:778` 现为 `m_bRtVisible = (_DWORD *)this->m_bRtVisible;`；`probe_census.json`（生成于 2026-11-27T08:13:32）中该单元 `status=ok`、`errors=0`、`warnings=91`，S2 总数 230 / ok 159 / fail_own 71。删除析构已回到 `l1_identity`，当前 `data/status/s4_baseline.json` 的 `match_L1=193`（含该 30B 条目）；本轮 `rebaseline` 字段为 `None`（后续任务的自动推进，不是本卡动作），文件 sha256 已由 `f3aa8279…` 变为 `d3d3a96f…`，`git status` 为 `M`——**这是 #1 提交之后的其他任务写入，不推翻 §4 的“提交时未改未重锚”**。
2. **§5 修正 2 的布局缺陷已修**：编译期探针（MSVC6 直编，`/tmp/qa_offset_probe*.cpp`）实测
   - `offsetof(RoleStatePanel, m_bRtVisible)=0x25B78`（与注解一致，此前为 0x25E20）；
   - `offsetof(RoleStatePanel, m_nRtIndex)=0x25B80`；
   - `sizeof(UIFrameContainer)=0x98=152`（此前 220）；
   - `sizeof(RoleStatePanel)=0x2B080=176256`，与 `binary_size` 完全一致；
   - `python3 tools/audit_type_layout.py --only RoleStatePanel` 现报 `成员=67 ✗ 冲突 1/67`，唯一一条是工具合成的 `__tail_drift__` 标记（非真实成员；对称 sizeof 已对账），此前为 68/67。
   ⇒ 当前 `m_bRtVisible = (_DWORD *)this->m_bRtVisible; *m_bRtVisible = 0; m_bRtVisible[1] = 0;` 写入的正是原始 `+0x25B78..+0x25B7F` 八个字节。**§5 结论「OnMessage 会落在错误偏移、不能作为 #6 验收」对当前树已不成立**；OnMessage 仍是 partial（当前 detail `n_diff=822`，size=1082），但原因不再是该偏移。
3. 未重跑全链 `apply→export→codegen`，上述读数来自当前工作区已有产物 + 直编探针；若要把“OnMessage 恢复字节匹配”作为 #6 验收项，仍需一次干净全链复跑后再判定。
