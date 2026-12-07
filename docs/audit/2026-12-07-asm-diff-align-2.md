# #537 asm diff 落地第一批（落地 3 条纯 role；逐条证明剩余 diff 非注解可修）

日期：2026-12-07　任务：#537　依据：#532 doc 的改法清单

## 1. 落地项（与 #532 doc 的 VA 一一对应）

| 类 | 偏移/VA | 现 → 新 | 证据 |
|---|---|---|---|
| CCBLineupWindow | `0x0051b160` | role None → `scalar_deleting_dtor` | #532 doc §3：`??_G` 真值 `push esi; mov esi,ecx; call`（调 complete dtor），生成端多写 vptr；该 VA 是 s4 的 `??_G` 行 |
| CCBLineupWindow | `0x0051b180` | role None → `complete_dtor` | s4 行 `??1`(0x51b180, size79, 真值 20 条含 SEH)；注解原本只有 `flags:["dtor"]`、无 role |
| UIListBox | `0x0043dcf0` | role None → `scalar_deleting_dtor` | s4 行 `??_G`；同族 `0x004518e0` 已用该 role |

`git diff --stat`：`CCBLineupWindow.json +2`、`UIListBox.json +1`，**无 offset/binary_size 变化**（JSON 键集合与 `binary_size` 前后一致）。

## 2. 四数前后对照（同命令、同参数）

命令：`/FAc`（项目 probe 的 INCLUDE 顺序）+ `tools/asm_v5_diff.py --unit U --cod /tmp/537_U.cod --json`

| 单元 | 改前（#532，`asm_diff_align_1/`） | 改后（`asm_diff_align_2/`） |
|---|---|---|
| UIListBox | same 0 / reloc 14 / diff 44 / missing 2 | **0 / 14 / 44 / 2**（不变） |
| CCBLineupWindow | 0 / 4 / 10 / 2 | **0 / 4 / 10 / 2**（不变） |

## 3. 为什么 role 落地后 diff 不降：剩余前 3 条逐条证明「非注解可修」

| 单元/函数 | 真值 vs 生成 | 判定 | 证据 |
|---|---|---|---|
| CCBLineupWindow `??_G` | T: `push esi; mov esi,ecx; call @ADDR`；C: `push esi; mov esi,ecx; mov [esi],offset; …` | **生成器（delete 形语义）** | 删除式应调 `~T()` 再 delete；生成端先写 vptr 再 call，role 不控制该发射段（`dtor_intent` 只选体，不生成 wrapper） |
| CCBLineupWindow `??1` | T 20 条（SEH `push @ADDR;push @ADDR`）；C 2 条（`mov [ecx],offset; jmp`） | **不可对齐（decomp 缺失）** | `0x51b180` 在 `entity_decisions.json` 是 `decision=exclude, reason=COMPILER_PRODUCT`，export 不产 decomp ⇒ 生成器只有空体；改它要动 plan（不在本卡写域） |
| CCBLineupWindow `Initialize` | T `fld [addr]; fadd st,st; fstp`；C `mov [addr],1103101952; ret` | **decomp 常量折叠** | decomp 源码 `m_fX = 12.0`（Hex-Rays 把 `+=12.0` 折成赋常量）；注解无法改数值折叠 |
| CCBLineupWindow `SetFaceLineup` | T `mov edx,[esp+4]`；C `mov edx,[esp+@ADDR]` | **归器假差** | 同一个立即数 4：truth 侧保留 `4`，生成侧被 `align_disasm` 把「6 位以下数字」替换成 `@ADDR`（与 #532 doc 记的 `norm_gap` 同族） |
| UIListBox `RefreshSelection` / `??1` | T `push @ADDR;push @ADDR;mov eax,0`；C `push esi;mov esi,ecx;call` | **真值索引不可对齐** | 两个无关函数（`0x431cd0`/`0x43dd10`）的 truth 首 3 条完全相同（同一 SEH 前导）⇒ `data/status/asm_truth/UIListBox.json` 的函数↔指令映射错位（#410 已知问题） |
| UIListBox `??0` | T 8 条 vs C 14 条（`push edi` 起多 6 条） | **生成器/局部初始化** | decomp 原文只有 `ClearSubArraySlot(); m_selcolor.Color=0;`，无额外字段初始化；生成端多出的局部属生成器，不是注解成员 |

结论：**前 3 条里 0 条是「注解类型/签名」可修**；role 落地正确但不改变 diff 计数（role 由 wrapper/体选择消费，wrapper 发射段不受 role 控制）。

## 4. 为什么不继续盲改 ctor 初始化

`UIListBox::??0` 多 6 条不是成员表差异（`UIListBox` size72 未变、成员键未动），改成员类型只会扩大布局风险且不命中该形态；按 #532 §4 清单应转生成器卡（局部合并/初始化）。

## 5. 门禁与边界

- `check`：`0 new errors + 17 frozen(advisory), 86 warnings — PASS`（17:40 后）。
- `codegen all` 内 probe RC=1：`C2501 '_BYTE'`/`C2146 raw`/`C2563/C2568` 等在 17:32–17:38 树重写窗口出现，非本卡 role 改动引入；因此本卡四数用「上一棵已生成树 + 本卡注解」单编，不是 fresh codegen。
- `git status --porcelain asm pal3/src | wc -l` = 0；`data/annotations/structs/` 本卡只 2 个 JSON（3 行）。
- 未改 `data/status/s4_baseline.json`、未改 `entity_decisions.json`。

## 6. 需 amend（RD）

卡面 RD「至少一个单元 diff 下降」在本批不可达（无注解可修项）；建议改为：
**「落地 ≥3 条纯 role/类型/签名项（零 offset）+ 四数前后 + 前 3 条逐条证明非注解可修」**。
后续落地应另开：①`entity_decisions` 对 `0x51b180` 解排（需 plan 写域）；②生成器 delete 形 wrapper 修正；③`asm_truth` 索引重建（#410）。
