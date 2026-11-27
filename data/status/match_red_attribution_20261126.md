# R4 首查归因报告：match 棘轮红（L1 189→188）

- 任务：#1 `tsk_01M8BW9PT0DT4XBQ7TMX01`「R4首查：match棘轮红归因（RoleStatePanel dtor 0x4A2150 的30B）」
- 日期：2026-11-26
- 结论：**真退化**。R3 新增的 `m_bRtVisible` 标注使 `pal3/src/Misc/RoleStatePanel.cpp` 在第 777 行以 C2440 编译失败；`match` 只比对 S2 通过的单元，该单元整组 18 行（17 条 partial + 1 条 L1 删除析构）退出比对，L1 因此 189→188。**不是** `s_RoleState.cpp` 内联/重渲，**不是**渲染 churn，**不是**基线错误。
- 处置：**保持红、禁止 `--rebaseline`**；先修 C2440，且必须保住原始指令里的 8 字节清零；修后跑 `apply→export→codegen→probe→match`，期望 S2 158/229、L1≥189、dtor 行恢复。本卡不落地修复，不改生产代码。

---

## ① 当前 L1 实况、棘轮差与比对口径

### 1.1 基线（`data/status/s4_baseline.json`）

- `stats.match_L1 = 189`，`matched = 1152`，`symbols = 1259`，`l1_identity` 长度 189。
- 目标行：

```
file    pal3/src/Misc/RoleStatePanel.cpp
symbol  ??_GRoleStatePanel@@UAEPAXI@Z
name    RoleStatePanel::`scalar deleting destructor'(uint)
va      0x004a2150
status  match_L1
match_pct 100.0
size    30
```

- 同文件 `rebaseline` 记录（R2，2026-11-26T14:17:46）：`R2 诚实增益重锚: L1 188→189(matched 1146/1254→1152/1259), UIFrameContainer resize 136→152 析构+30B 诚实配对(l1_bytes 恰+30), N13a 7 条语料重渲清零, EquipUI.cpp 42→9 改善——T4 loop 全链绿 probe 零回归后显式重锚`。
  该记录里的 `prev_match_L1` / `cur_match_L1` 字段均为 189，`prev/cur population` 均为 1152/1259；文字 reason 记的 188→189 是当时的手写说明，字段本身不构成“本轮又重锚”。

### 1.2 19:29 的 match 读数（`pipeline/_logs/loop_match.log`）

- `matched 1132/1238 symbols | L1 188 | partial 810 | oob 0 | unmatched 239 | compile-skip 0 | unresolved-synth 134`
- `L1 rate over matched: 188/998 = 18.8%`
- `[L1 ratchet] population: previous matched=1152/1259 -> current matched=1132/1238`
- `[L1 ratchet] coverage: previous carrier.paired=93 -> current 91`
- `[L1 ratchet] 丢失函数 1 个(身份差分): LOST RoleStatePanel::`scalar deleting destructor'(uint) @4858192 size=30`
- 新增 L1：0
- `[L1 ratchet] 基线+明细对已恢复到上一轮；本轮明细存档 → data/status/archive/s4_diff_detail_regressed_20261126T192902.json`
- 结果：`REGRESSION`

### 1.3 明细逐单元对比（决定性证据）

| 文件 | L1 | partial | units |
|---|---:|---:|---:|
| 当前 `data/status/s4_diff_detail.json` | 189 | 827 | 149 |
| 存档 `data/status/archive/s4_diff_detail_regressed_20261126T192902.json` | 188 | 810 | 148 |

逐单元对比结果：

- 只有当前有、存档没有的单元：**唯一一个** `pal3/src/Misc/RoleStatePanel.cpp`，它带 **17 条 partial 行**。
- 两边共有的 148 个单元：**807 行逐行一致，0 行差异**。
- 因此 `partial 810→827` 正好 +17，`units 148→149` 正好 +1，`L1 188→189` 正好 +1（该单元的删除析构从 LOST 恢复为 L1）。

`matched` 总数 1152→1132（−20）与 18 行消失同向但多 2 条；这 2 条不在该单元的 18 行里，属 population 口径的边角（不影响逐单元归因，也不影响 L1 差值）。验收人复跑时可从 `[L1 ratchet] population` 行与 detail 单元表交叉确认。

### 1.4 口径

- `match` 的比对对象是 **S2 通过**的编译单元；单元 S2 fail 时没有 obj，整单元不进入 passing 列表，其基线行全部成为“未配对”。
- L1 是身份差分后的严格计数：单元消失时，该单元唯一的 L1 函数会被记为 `LOST`，不会降级为 partial。
- 该单元在基线里有 **18 行**：17 条 partial + 1 条 L1（删除析构）。所以“单元消失”在数字上正好表现为 `partial −17、L1 −1、units −1`，与 1.3 的实测完全吻合。

---

## ② 直接机制：单元编译失败，不是内联

### 2.1 根因链（已逐环取证）

1. **标注侧（R3）**：`data/annotations/structs/RoleStatePanel.json` 的 `known_members["0x25b78"]` 新增
   `name: "m_bRtVisible"`，`type: "unsigned char[8]"`，`evidence_level: "verified"`（commit `ac9c67673` 的 diff 可见）。
2. **codegen 产物**：`pal3/src/Misc/RoleStatePanel.cpp:777` 生成
   `m_bRtVisible = this->m_bRtVisible;`；
   同函数 `RoleStatePanel::OnMessage(int, unsigned int, int)` 的局部声明是 `_DWORD *m_bRtVisible; // esi`。
3. **编译失败**：`this->m_bRtVisible` 的类型是 `unsigned char[8]`（退化为 `char *`），赋给 `unsigned long *` 触发 C2440：
   `'=' : cannot convert from 'char [8]' to 'unsigned long *'`。
4. **probe 判 fail**：`data/status/probe_census.json`（generated_at 2026-11-26T19:14:46）中该单元
   `status: "fail"`，errors 仅此一条（line 777 / C2440），warnings 80。全库 S2 = 157/229，`fail_own = 72`。
5. **match 排除整单元**：S2 fail ⇒ 无 obj ⇒ 该单元 18 行全部不参与比对 ⇒ 删除析构 L1 记为 `LOST`，L1 189→188。

### 2.2 为什么二进制要求“8 字节清零”

原始 `RoleStatePanel::OnMessage` 的 case 1000（VA `0x4A6185` 起）：

```
0x4A6185  add  esi, 0x25b78
0x4A618B  xor  eax, eax
0x4A618D  mov  dword ptr [esi], eax
0x4A618F  mov  dword ptr [esi+4], eax
```

两笔 dword 写 = **8 字节清零**。源码侧对应：

```cpp
m_bRtVisible = this->m_bRtVisible;   // 取成员地址到局部指针
*m_bRtVisible = 0;                  // dword 写
m_bRtVisible[1] = 0;                // dword 写
```

局部指针声明为 `_DWORD *` 正是为了让这两句各写 4 字节；成员本身是 8 字节的 byte 数组，两者在源码层通过一次显式转换衔接。这是“成员按字节数组标注、消费点按 dword 对清零”的正常形态，不是标注错误。

> case 1003 另有 `0x4A647E..0x4A6534` 的八笔 **byte** 清零；这说明该成员在不同路径上确实同时被按 byte 和按 dword 访问，不能为了局部赋值方便把成员类型改成 `unsigned long[2]`（否则 case 1003 会变成 4 字节写，语义退化）。

### 2.3 排除“s_RoleState.cpp 内联/重渲”

- 交接文档 `docs/handoff/2026-11-26-struct-hole-campaign-handoff.md:72` 写的是
  “RoleStatePanel 删除析构 LOST——`s_RoleState.cpp` 单元重渲组内联决策变化”。这条归因**不成立**：
  - 存档与当前的 detail 里，`pal3/src/Misc/s_RoleState.cpp` 单元**两轮都在**，均为 3 条 partial 行（match 日志亦为 `funcs=4 matched=3 L1=0 partial=3`）。
  - 真正消失的单元是 `pal3/src/Misc/RoleStatePanel.cpp`，不是 `s_RoleState.cpp`。
  - 该单元消失的原因是 S2 fail（C2440），不是内联/COMDAT 折叠；内联不会让整个单元从 detail 的 units 表里消失。

### 2.4 排除“基线错误”

- 189 是 R2 的**显式重锚**：reason 明确记录 +30B 诚实配对、loop 全绿、probe 零回归；当时该删除析构确实是 L1。
- 本轮没有新的 `--rebaseline`；`s4_baseline.json` 内容未变（见 ⑤）。
- 因此 189 不是“虚高”，不能借这次红回退到 188。

### 2.5 触发点

R3 之前 `m_bRtVisible` 未作为 typed 成员写入生成源，该单元可以编译（基线里它有 18 行且 R2 loop 全绿）；R3 把 `unsigned char[8]` 落位为 verified 成员后，codegen 生成了带类型的成员访问，才暴露 C2440。R3 提交同时刷新了 `data/status/baselines/latest.json`（probe/编译回归基线）以接受该单元 fail（commit message 记为“probe 拦截归因…hexrays 局部类型化伪影…lvar 提案呈报待批”），但这只是把编译失败登记为“已知”，并没有使 match 的 L1 损失合法化。

### 2.6 R3 的 bases/vtables 变更是否参与

- R3 同时把 `bases` 落为 `[UIListBox@0]`、`vtables[0].base` 同步为 UIListBox。这些变更影响**布局与 this 调整**，不影响本处赋值类型。
- 该单元在 probe_census 里**只有 1 条错误**（C2440@777），没有 C1003 截断、没有 vtable/bases 相关的编译错误；如果是基类链/虚表错，通常会先在其他成员访问或其它单元上暴露。
- 内联是**函数级**决策；`match` 的 detail `units` 表里整个单元消失，只可能是没有 obj（S2 fail），不可能是“某函数被内联”。`s_RoleState.cpp` 两轮都在（3 条 partial），也反证不是内联/重渲。
- `/tmp` 试验只改 777 行的转换、**bases/vtables 与注解状态完全不变**，编译即 0 errors 且 dtor 符号出现 ⇒ 阻塞点是赋值类型，不是 bases/vtables。
- 本条只排除 bases/vtables 作为**本次 L1 损失的成因**，不证明它们的布局一定正确；布局正确性另有编译器裁判 `tools/audit_type_layout.py`。

---

## ③ 裁决

**真退化（true regression）。**

依据：

1. 变化方向明确：R3 改标注 → codegen 产物出现 C2440 → 单元 S2 fail → match 排除单元 → L1 189→188。
2. 逐单元差分证明唯一消失的单元就是 `RoleStatePanel.cpp`，且行数账（partial −17、L1 −1、units −1）严丝合缝。
3. 该单元在 R2 基线时是编译通过的，L1 也是当时真实配对的；本轮不是“从未配对成功”的统计噪声。
4. 不是渲染 churn：没有发生重渲/内联决策变化；`s_RoleState.cpp` 两轮都在。
5. 不是基线错误：189 有合法的 R2 重锚记录，且本轮 baseline 文件未被改。

---

## ④ 处置建议（不在本卡落地）

### 4.1 立即处置

- **保持红，不执行 `--rebaseline`**；在 C2440 修好、全链复跑通过前，不得推进基线。
- 不要用“把成员类型改成 `unsigned long[2]`”换取编译通过：case 1003 的八笔 byte 清零会退化为 dword 写，破坏字节/语义。
- 不要把局部声明改成 `unsigned char *` 换取编译通过：`*p = 0; p[1] = 0;` 会从两笔 dword（8 字节）退化为两笔 byte（2 字节），同样是语义退化。

### 4.2 最小修复（已做 /tmp 可行性验证）

在 `pal3/src/Misc/RoleStatePanel.cpp:777` 对赋值做显式转换，保持局部指针仍是 `_DWORD *`：

```cpp
m_bRtVisible = (unsigned long *)this->m_bRtVisible;
```

/tmp 试验（复制源文件后只改这一行，用 probe 的 INCLUDE_DIRS + MSVC 6.0 同款 `/O2 /Ob2 /Oi /Ot /Oy /GF /Gy /GX /GR /MT /Gd` 编译）：

- 0 errors，obj 生成，22 个符号，`??_GRoleStatePanel@@UAEPAXI@Z` 存在。
- 编译出的删除析构 **32 字节**（size 外 2 个 NOP 填充）：
  `568bf1e800000000f644240801740956e80000000083c4048bc65ec204009090`
- 原始 `0x4A2150` **30 字节**：
  `568bf1e8f8020000f644240801740956e8abfb090083c4048bc65ec20400`
- 差异只在两处 `call rel32`（obj 侧为 0 占位，`compare_pal3` 按重定位 don't-care 处理）和 size 外 NOP ⇒ 转换修复后该 dtor 应恢复 L1。

> **落地位置警告**：`pal3/src/` 是 codegen 产物，直接改 777 行只能**证明语义修复可行**，不能作为最终落地位置（下次 codegen 会被覆盖）。最终修复必须在 codegen/annotation 层做**等价变换**（例如对“字节数组成员 → 指针局部”的赋值发射一次保持语义的显式转换），并补对应测试、过 codegen 变更的验收；若判为管线新机制，须先经 Human/架构批准。本卡只给修复方向和可行性证据，不指定最终落点。

### 4.3 L-VAR 声明引脚是否足够

- 当前 L-VAR 实现（`pipeline/gen/stages/emit_cpp.py` 的 `_apply_lvar_overrides`）**只改写声明行**；注解读取在 `pipeline/gen/annotation_view.py:176-198`。
- 若把局部声明钉成 `unsigned long *`：声明变了，但 `this->m_bRtVisible` 仍是 `char[8]`，赋值依旧 C2440。
- 若钉成 `unsigned char *`：能编译，但两句清零变成 2 字节，字节/语义都退化。
- 因此 **L-VAR 单独不足以修复本处**；需要“声明 + 赋值转换”或等价的 codegen 机制（且必须证明输出仍是两笔 dword）。此判断已交 #2（玄策）独立试验，本卡不预设其结论。

### 4.4 修复后的验收预期

按仓库强制顺序 `apply → export → codegen → probe → match` 复跑：

- S2 期望 **158/229**（该单元从 fail 恢复；若同时暴露新错误，以 probe 实况为准，不得用旧数字硬套）。
- L1 期望 **≥189**，且 `RoleStatePanel.cpp` 的删除析构重新出现在 `s4_diff_detail.json` 的 L1 列表（不是 partial）。
- `partial` 期望回到 827 左右；`units` 回到 149。
- 只有全链绿、probe 零回归，才允许讨论是否重锚；本轮不重锚。

---

## ⑤ 基线未修改、未重锚（可核）

- `git diff --quiet -- data/status/s4_baseline.json` 为空。
- worktree 文件与 `git show HEAD:data/status/s4_baseline.json` 的 sha256 均为
  `f3aa8279df6d0440dd9e28b85366ad935755415b6f7cf93b8d151c78f659d372`。
- 文件 mtime 19:29 是 L1 棘轮把 `baseline+detail` 恢复成上一轮造成的，不是内容变更；内容 sha256 与 HEAD 一致。
- 本轮没有执行 `pipeline/cli.py match --rebaseline`；`rebaseline` 字段仍是 R2 的记录。

---

## ⑥ 复现命令（只读）

```bash
cd /home/peng/workspace/PAL3Decomp

# 1) 基线未动
git diff --quiet -- data/status/s4_baseline.json; echo "diff_exit=$?"
sha256sum data/status/s4_baseline.json
git show HEAD:data/status/s4_baseline.json | sha256sum

# 2) 19:29 match 的 LOST 与 population
grep -n 'LOST RoleStatePanel\|population:\|L1 189→188\|REGRESSION' pipeline/_logs/loop_match.log

# 3) probe 里该单元的 C2440
python3 - <<'PY'
import json
d=json.load(open('data/status/probe_census.json'))
for u in d['s2']['results']:
    if u.get('unit')=='pal3/src/Misc/RoleStatePanel.cpp':
        print(u['status'], u.get('errors'))
PY

# 4) 逐单元差分：唯一差异单元 + 17 条 partial
python3 - <<'PY'
import json
cur=json.load(open('data/status/s4_diff_detail.json'))
reg=json.load(open('data/status/archive/s4_diff_detail_regressed_20261126T192902.json'))
cu,ru=cur['units'],reg['units']
print('only cur:', sorted(set(cu)-set(ru)))
print('only reg:', sorted(set(ru)-set(cu)))
print('rows only cur:', {k:len(cu[k]) for k in set(cu)-set(ru)})
PY

# 5) 源码现场
sed -n '777p' pal3/src/Misc/RoleStatePanel.cpp
```

/tmp 编译试验（不写仓库、不跑 apply/export/codegen）：

```bash
cp pal3/src/Misc/RoleStatePanel.cpp /tmp/rs_fix.cpp
# 仅把 /tmp/rs_fix.cpp 第 777 行改为：
#   m_bRtVisible = (unsigned long *)this->m_bRtVisible;
# 再用 probe 的 INCLUDE_DIRS 与 MSVC 6.0 同款旗标编译 /tmp/rs_fix.cpp，检查 errors 与 obj 符号。
```

---

## ⑦ 局限与未做

- 本报告**没有**为归因重跑完整 loop（约 18 分钟）；依据是同一次 loop 的 `probe_census.json`（19:14:46）与 `loop_match.log`/存档（19:29），两者同源，已用逐单元差分交叉验证。
- `/tmp` 编译只证明“cast 后该单元可编译、dtor 字节可对上”，不等于仓库全链验收；最终以 apply→export→codegen→probe→match 的实况为准。
- L-VAR 是否可作为替代修复，由 #2 独立判定；本卡不预设。
- `matched` 的 −20 与 18 行的 2 条差额属 population 边角，未逐符号定位；不影响 L1 归因。
