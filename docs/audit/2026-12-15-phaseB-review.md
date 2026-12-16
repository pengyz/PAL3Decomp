# Phase B 独立对抗复核（2026-12-15 四值工作单 B0/B1/B2/B3）

- 复核对象：`docs/superpowers/plans/2026-12-15-loop-gate-and-link-closure-plan.md` Phase B
- 复核者：独立复核员（未参与任何实现）
- 复核时间：2026-12-16（本地时间）
- 被复核产物提交：`72481b258 fix(annotation): B1/B2 四值工作单——4 条 signature_mismatch 修复 + PushMatrixStacks 导出`、`a5d2e484f docs: B3/C1 固化`
- 方法：只读复现 + 6 个证伪用例（全部实测，非代码推断）；所有扰动均已恢复并用 md5 校验

---

## VERDICT：PASS_WITH_CAVEATS

**核心结论成立**：4 个目标符号确实从链接层消失，283→279 的 −4 与四值分桶逐项对得上（−3 条 signature_mismatch、−1 条 declared_undefined），S2 231/231、L1 557 未降，4 条修复各有 ev id 与二进制证据。

**但有两项必须补齐**：
1. **B3 未完成**：`link_known_blockers.json` 仍保留 3 条已修复条目，实测导致门禁对"已修复符号回归"完全无判别力（证伪用例 F2，fail-open）。
2. **B3 文档 schema 与代码不符**：knowledge 文档写 `blockers`，代码读 `entries`；按文档重建账本会被静默忽略（证伪用例 F4）。

---

## 1. 基线复现（只读命令）

```bash
$ python3 pipeline/cli.py status
# 关键行
当前普查（data/status/probe_census.json）：
  S2 231/231 · 总错误 0 · 2026-12-16T00:10:57
compile_baseline.json      S2 231/231  @ 2026-12-15T12:18:57
baselines/latest.json      S2 231/231  @ 2026-12-16T00:19:46
s4_baseline.json           L1 棘轮=557
⇒ 两份 S2 基线一致 ✓
已知恒红门禁（0 条）—— 自动化循环必须先知道它们，否则分不清信号与噪声：
  （无）✓
```

```bash
$ python3 pipeline/cli.py check
# exit 0
0 new errors, 8 warnings — PASS
# advisory：[Invariants] [D] FAIL（Role size=8704 非 vptr 头，存量）、[A] PASS 无 __vftable、
#           [B] PASS 172 个 sub_ 符号形参一致、UnionTriviality 无 landmine、MemberExtent 越界 0
```

```bash
$ python3 -c "import json;d=json.load(open('data/status/link_census.json'));print(len(d['unresolved']))"
279
```

```bash
$ python3 -c "
import json
d=json.load(open('data/status/link_census.json'))
for s in ('?PopMatrixStacks@@YIXPAX@Z','?PushMatrixStacks@@YIXPAX@Z','?FileSysInit@@YAHZZ','?Initialize_8190@@YA_NPADKZZ'):
    print(s, 'PRESENT' if s in d['unresolved'] else 'GONE')
print('sub_515C90', 'PRESENT' if '?sub_515C90@@YAHZZ' in d['unresolved'] else 'GONE')
"
?PopMatrixStacks@@YIXPAX@Z GONE
?PushMatrixStacks@@YIXPAX@Z GONE
?FileSysInit@@YAHZZ GONE
?Initialize_8190@@YA_NPADKZZ GONE
sub_515C90 PRESENT
```

```bash
$ python3 pipeline/cli.py status --strict
exit=0
# 同上 + 三行基线一致、known_red_gates 空
```

```bash
$ python3 -m pytest tests/ -q
# Interrupted: 5 errors during collection（7 deselected）
# tests/codegen/test_header_facts_cache.py / tests/codegen/test_stage5.py /
# tests/test_crt_sub_unskip.py（FileNotFoundError: data/annotations/skip_functions.json）/
# tests/test_explicit_this_call.py（ImportError: cannot import name '_fix_explicit_this_calls'）/
# tests/test_skip_reason_schema.py（同上 FileNotFoundError）
```

> pytest 全量**未能运行任何用例**（5 个 collection error 中断）。这些错误与 B1/B2 无关
> （缺 `skip_functions.json`、stage5 函数改名），属测试套预存破损，但意味着
> 「pytest 相关测试」这一复核项**无法给出通过结论**。

---

## 2. 四值分桶逐项对账（283→279 的归因）

pre-B1（`git show a21b2544d:data/status/link_census.json`，commit `a21b2544d` 2026-12-15 23:17:57）：

| 项 | pre-B1 | post |
|---|---|---|
| unique unresolved | **283** | **279** |
| units_linked | 231 | 231 |
| generated_at | 2026-12-15T21:25:51 | 2026-12-16T00:19:42 |
| crt_boundary | 2 | 2 |
| unit_not_linked | 0 | 0 |
| declared_undefined | **267** | **266** |
| signature_mismatch | **4** | **1** |
| engine_sdk_boundary | 10 | 10 |
| 合计 | 283 | 279 |

4 个目标符号在 pre-B1 census 中均 PRESENT（refs 9 / 9 / 1 / 1），sub_515C90 也 PRESENT（refs 1）；
post 状态 4 个 GONE、sub_515C90 PRESENT。**−4 的归因完全闭合**：

- signature_mismatch 4→1：PopMatrixStacks / FileSysInit / Initialize_8190 三条经 sig_model 修正后消失，sub_515C90 保留；
- declared_undefined 267→266：PushMatrixStacks 原属"有引用无定义"（decision=exclude 未导出），B2 导出后消失。

⇒ **"283→279 = 4 条修复"这一核心主张成立，且是分桶级闭合，不是总数巧合。**

---

## 3. B0 复核（provenance population=290）

**实测结果**：

```bash
$ python3 -c "import json;d=json.load(open('data/status/unresolved_provenance.json'));print(d['population'], d['counts'])"
283 {'exported_and_emitted': 0, 'exported_not_emitted': 46, 'not_exported': 215, 'external': 22}
```

- 计划 B0 写的是 `population == 290`，实际产物是 **283**。
- 产物生成时间 2026-12-15T23:43:17，**晚于**当时 census（283，21:25:51），所以 283 与当时 census 一致。
- 但 B1/B2 后 census 变为 279，provenance **未重生成**；`docs/audit/2026-12-15-unresolved-provenance.md` 仍写
  "人口：link_census.json unresolved **283** 条"，并在全量表中把这 4 个符号列为 not_exported/no_exact_va 未解析。

**结论**：B0 的"与当前 census 一致"在 Phase B 结束时**不成立**（283 ≠ 279，差 4 条）。
产物是 B1/B2 前快照，作为"4 条修复前"的证据仍有效（pre-B1 census 与它同代），
但计划 exit criteria 字面要求 ==290 未达成，且最终一致性未维护。**记为 B-3（中）**。

> 说明：290 是计划期数字（A5 期望 `buckets ... = 290`），而实际 census 当时为 283，
> 属计划陈旧而非实现错误；问题只在"最终 279 未回填"。

---

## 4. B1 复核（4 条 signature_mismatch 逐条取证）

### 4.1 注解现值（复现命令 5）

```bash
$ python3 -c "
import json
d=json.load(open('data/annotations/functions.json'))
for k in ('0x00540f60','0x00540fa0','0x00401c70','0x00528190'):
    v=d.get(k,{}); sm=v.get('sig_model',{})
    print(k, v.get('name'), sm.get('cc'), sm.get('varargs'))
"
0x00540f60 PushMatrixStacks fastcall False
0x00540fa0 PopMatrixStacks fastcall False
0x00401c70 FileSysInit cdecl False
0x00528190 Initialize_8190 None False
```

commit `72481b258` 对 functions.json 的语义改动：新增 0x00540f60/0x00540fa0 两条（void fastcall (void *a1)）、
0x00528190 varargs true→false、0x00401c70 name `?FileSysInit@@YAXXZ`→`FileSysInit`。

### 4.2 生成产物（apply→export→codegen 全链后）

`pal3/src/free_functions.cpp`（gitignored 生成物）：

```
:134  int FileSysInit()
:7828 bool Initialize_8190(CHAR *lpSubKey, DWORD dwDisposition)
:10207 void __fastcall PushMatrixStacks(void *a1)
:10221 void __fastcall PopMatrixStacks(void *a1)
```

`asm/pal3/decomp/*.json` signature：

```
PopMatrixStacks_00540fa0.json   void __fastcall(void *a1)
PushMatrixStacks_00540f60.json  void __fastcall(void *a1)
FileSysInit_00401c70.json       int __cdecl()
Initialize_8190_00528190.json   bool(CHAR *lpSubKey, DWORD dwDisposition)
```

⇒ 生成定义与 mangled 名（YIXPAX / YAHZZ / YA_NPADKZZ）逐一对应。

### 4.3 二进制证据（独立于 decomp JSON）

`data/status/_disasm_cache.txt`：

- `call.*0x540fa0` 命中 **11** 处、`call.*0x540f60` 命中 **11** 处。
- 典型：`4061b7 lea ecx,[esp+0x8]` → `4061c6 call 0x540fa0`；`4b6e77 lea ecx,[esp+0x4]` 后至 `4b6ecb call 0x540f60`
  之间只有浮点 `mov DWORD PTR [esp+...], imm32`，未 clobber ecx。
- PopMatrixStacks 体（`540fa0`–`540fc1`）：`mov eax,ds:0xbfda60` → 两次 `call edi`（ecx 取自 `[eax+0xd4]`/`[eax+0xd8]`）→ `ret`，
  **全程不读入参 ecx**。
- PushMatrixStacks 体（`540f60`–`540f99`）：`540f74 mov ebx,ecx` … `540f95 mov eax,ebx` → `ret`，
  即**把 ecx 实参返回到 eax**。
- 11 个 PushMatrixStacks 调用点后 2 条指令无一消费 eax（4 处出现 eax 指令均为重新 `lea/mov` 加载，非消费）。

⇒ fastcall 原型（调用点 ecx 传参 + mangled `YIXPAX`）有二进制直接证据，**不是注解自我声明的循环自洽**。
⇒ PushMatrixStacks 的"体返回 eax 但 mangled 名为 void 返回"记为观察项 B-6（不影响 ABI，见下）。

### 4.4 证据台账（复现命令 7）

```bash
$ python3 tools/evidence_ledger.py query --id ev_0107
[ev_0107] A/resolved PopMatrixStacks 0x540fa0 :: 补 fastcall void(void*) 原型后定义与调用点符号一致，unresolved 消失；二进制体 cdecl 不读 ecx，但调用点 11 处 lea ecx,[esp+8] 传局部地址
[ev_0108] A/resolved PushMatrixStacks 0x540f60 :: 补 fastcall void(void*) 原型+decompile 后导出定义，unresolved 消失；二进制体 mov ebx,ecx/mov eax,ebx/ret 返回实参，调用点 11 处 lea ecx,[esp+8]
[ev_0109] A/resolved FileSysInit 0x401c70 :: 注解名 mangled ?FileSysInit@@YAXXZ 改纯名 FileSysInit 后 codegen free_func_sigs 命中，前向声明 int FileSysInit(void) 与定义 int FileSysInit() 一致，unresolved 消失
[ev_0110] A/resolved Initialize_8190 0x528190 :: sig_model.varargs true 改 false 后前向声明 bool Initialize_8190(CHAR*, DWORD) 与定义一致，unresolved 消失；二进制 ret(c3) 调用方清 8B=2 栈参
```

四条均 A/resolved，ref 指向 decomp JSON 与 `_disasm_cache.txt` 区间。
`sub_515C90` **无 ev 条目**，仍留在 `link_known_blockers.json`（evidence 指向 provenance 文档），
对应计划 B1 step 4"无证据 → 保持账本豁免"；但**未见显式"待证"文字记录**（仅表格行 not_exported/no_body_in_idb）。

### 4.5 全链验证读数

`data/status/_loop_last.json`（2026-12-16 00:29）：

```json
{"stages":{"apply":{"rc":0,"secs":62.0},"export":{"rc":0,"secs":140.8},
 "codegen":{"rc":0,"secs":412.9,"s2_ok":231,"s2_total":231},
 "probe":{"rc":0,"secs":612.6,"s2_ok":231,"s2_total":231},
 "match":{"rc":0,"secs":570.1,"matched":3492,"symbols":3887,"L1":557,"L1_prev":557,"L1_cur":557}},
 "expect":{"s2":[231,231],"errors":0},"tolerated":[],"failed":[]}
```

⇒ apply→export→codegen→probe→match 全链 rc=0，S2 231/231，L1 557。
`pipeline/_logs/loop_probe.log` 链接段：

```
linking 231 objs ...
linker errors by code: {'LNK2001': 495, 'LNK2005': 1, 'LNK1120': 1}
unresolved external symbols: 279 (referenced by 495 sites)
[link-gate] ✓ 无链接层回归（duplicates/unresolved 均未恶化）
[Link] buckets: crt_boundary 2 | unit_not_linked 0 | declared_undefined 266 | signature_mismatch 1 | engine_sdk_boundary 10 = 279
```

> 注：`LNK2005: 1` 与 `LNK1120: 1` 在 errors_by_code 中，但 `duplicates` 为空、
> `units_linked=231`、`units_skipped=0`。LNK2005 计数 1 未在 census.duplicates 中体现，
> 与"无链接层回归"文案存在口径差（可能是 obj 级重复而非符号级），记为待查项。

---

## 5. B2 复核（not_exported 首批导出）

### 5.1 decision 改动（复现命令 6）

```bash
$ python3 -c "
import json
e=json.load(open('data/annotations/decompile_plan/external_exclusions.json'))
for ent in (e if isinstance(e,list) else e.get('entries',e.get('exclusions',[]))):
    if isinstance(ent,dict) and ent.get('va') in ('0x00540f60','0x00540fa0'):
        print(ent['va'], ent['decision'], ent['reason'])
"
0x00540f60 decompile not_exported_pilot_reviewed
0x00540fa0 decompile not_exported_pilot_reviewed
```

### 5.2 语义 diff（逐条比对新旧文件）

- 新旧均为 **962** 条，键集合完全相同（无增删）；
- decision 分布：961 exclude / 1 decompile → **960 exclude / 2 decompile**；
- skip_payload 计数：961 → 959；
- 仅 2 条内容变化：0x00540f60（decision exclude→decompile、reason crt_runtime→not_exported_pilot_reviewed、删 skip_payload）、
  0x00540fa0（仅删 skip_payload）；
- 两条仍保留 `rule_fired: ["crt"]` 与 basis `reason:CRT_RUNTIME（间接判据，imported_dll.json 为空）`，
  与 decision=decompile 语义矛盾（消费方以 decision 为准，无功能影响，记为 B-7 同类的文档债）。

⇒ **改动精确、无 collateral**，满足 B2 "至少 1 条成功落地"（PushMatrixStacks 导出后 unresolved 消失，
declared_undefined 267→266，分母 3886→3887）。

> 机制差异：计划 B2 写的是"annotation 补 methods 条目（owner 判定）"，实际是
> `decompile_plan/external_exclusions.json` 的 decision 翻转 + functions.json 补 sig_model。
> 对自由函数而言实际机制更正确，但计划文字与实际路径不一致，记为 B-7（低）。

---

## 6. B3 复核（固化判据）

### 6.1 已完成

- `docs/knowledge/pattern_unresolved_provenance_workflow.md` 已创建：四值判据表、
  signature_mismatch 判定序（ABI→调用点→体 this→decomp signature）、修法优先级表（引 ev_0107–0110）、
  回滚清 export 残留（`ls asm/pal3/decomp | grep -c <VA> == 0`）、skip_payload 双注检测、fail-closed 原则。
- `python3 pipeline/cli.py status --strict` → exit 0。

### 6.2 未完成（计划 step 2）

计划 B3 step 2 明确写"更新账本（**已修复条目移除**，剩余条目保留 evidence）"。
实际 `data/status/link_known_blockers.json` 仍含 **4 条**：

```bash
$ python3 -c "import json;d=json.load(open('data/status/link_known_blockers.json'));print([e['symbol'] for e in d['entries']])"
['?FileSysInit@@YAHZZ', '?Initialize_8190@@YA_NPADKZZ', '?PopMatrixStacks@@YIXPAX@Z', '?sub_515C90@@YAHZZ']
```

实测该文件最后写于 2026-12-15T12:26:10（Phase A 时期），B1/B2/B3 均未触碰。
其直接后果见证伪用例 **F2（fail-open）**。

### 6.3 文档 schema 与代码不符

- 文档 §账本 schema 写：`{"blockers":[{"name","reason","evidence","owner"}]}`；
- 代码 `pipeline/link_check.py:76` `_load_known_blockers` 读的是 `d.get('entries') or []`；
- 实证（证伪用例 F4）：按文档 schema 构造的文件返回 `keys=[]`、`invalid=[]`——
  **静默忽略，连 invalid 都不报**。若有人照文档重建账本，所有豁免会失效。

---

## 7. 证伪用例（全部实测）

| # | 扰动 | 预期 | 实测输出 | 判定 |
|---|---|---|---|---|
| **F1** | 向 `link_census.json` 注入伪造符号 `?PhaseReviewFake@@YAXXZ`（unique 279→280） | 门禁应报红 | `{"ok": false, "reason": "gap_growth:266->267", "counts": {... "declared_undefined": 267 ...}}` | ✅ 门禁有判别力（正对照） |
| **F2** | 把**已修复**的 `?PopMatrixStacks@@YIXPAX@Z` 重新注入 census（unique 279→280） | 应报红（回归） | `{"ok": true, "reason": "", ...}`；buckets 中该符号落 `signature_mismatch`，但 `sig_known=[('?sub_515C90@@YAHZZ', ...), ('?PopMatrixStacks@@YIXPAX@Z', 'pal3/src/free_functions.cpp:10222')]` | ❌ **fail-open**：B3 未移除的陈旧账本条目把回归静默豁免（行号不参与匹配） |
| **F3** | 删掉 `link_known_blockers.json` 中 sub_515C90 条目的 `evidence` | 应报红（fail-closed） | `{"ok": false, "reason": "signature_mismatch:1(new:1)"}`；`known_invalid=[{'entry':'?sub_515C90@@YAHZZ','why':'missing_evidence'}]` | ✅ 账本条目缺 evidence 时确实 fail-closed |
| **F4** | 按 knowledge 文档 schema 造 `{"blockers":[...]}` 文件，调 `_load_known_blockers` | 应能读出键或至少报 invalid | `keys=[] invalid=[]`（静默忽略）；真实文件读出 4 键 | ❌ **文档 schema 不可用**（静默失效） |
| **F5** | `functions.json` 0x00540fa0 的 `cc` 改回 `null` | check 应报错或读数变化 | `check exit=0`；完整日志与基线**仅差一条 REF:gen 陈旧告警 + advisory 38→39**（由 cp 恢复文件导致的 mtime 变化，与 cc 值无关）；`0 new errors, 8 warnings — PASS` | ❌ **check 对 cc 篡改无判别力**；"check 通过"不能证明签名正确 |
| **F6** | 删除 `evidence_ledger.json` 的 ev_0107 | check 应报错 | `check exit=0`；与基线日志无差异；grep 显示 pipeline/tools 中除 `evidence_ledger.py` 自身与 `status_prune_20261123.py` 外**无任何消费者** | ❌ **台账无门禁消费**，删除 ev 不影响任何 check |

F1 与 F2 构成关键对照：门禁能抓**新符号**（F1 报红），却抓不住**已修复符号回归**（F2 放行）——
这正是计划 B3 step 2 要求移除已修复条目的原因。

---

## 8. 问题清单

| 编号 | 严重度 | 问题 | 证据 | 建议 |
|---|---|---|---|---|
| B-1 | **高** | B3 未完成：3 条已修复账本未移除 → 门禁对"已修复符号回归"fail-open | F2 实测 `ok:true`；账本仍 4 条 | 立即移除 PopMatrixStacks/FileSysInit/Initialize_8190 三条（保留 sub_515C90），并重跑 F2 确认报红 |
| B-2 | **高** | knowledge 文档账本 schema `blockers` 与代码 `entries` 不符，且静默失效 | F4 `keys=[] invalid=[]` | 文档改为 `entries`，或代码兼容两种键并告警 |
| B-3 | 中 | B0 provenance 未随 B1/B2 重生成：283 vs 最终 census 279，audit 文档仍列 4 符号未解析 | provenance population=283；doc §1 写 283；census 279 | 重跑 `tools/unresolved_provenance.py`，把 4 条标为已修复并更新文档 |
| B-4 | 中 | `check` 对 sig_model.cc 篡改无判别力（check 通过 ≠ 签名正确） | F5 exit 0 | 在复核清单中明确：签名正确性只能由 decomp/生成定义/二进制三方对账，不得引用 check 通过作证据 |
| B-5 | 低 | 证据台账 ev_0107–0110 无任何门禁消费 | F6 + grep | 要么接入 link/annotation 门禁，要么在 CLAUDE.md 注明"台账是文档纪律非机器门禁" |
| B-6 | 观察 | PushMatrixStacks 二进制体把 ecx 实参返回到 eax（`540f74 mov ebx,ecx` → `540f95 mov eax,ebx`），mangled 名却是 void 返回（`YIXPAX`） | 反汇编 + 11 个调用点无一消费 eax | 无需改动（ABI 无差异）；Phase 2 若做字节级优化需留意该返回痕迹 |
| B-7 | 低 | B2 实际机制（decision 翻转 + functions.json）与计划文字（"annotation 补 methods 条目"）不同；两条条目仍带 `rule_fired:["crt"]` | external_exclusions 逐条 diff | 在计划/文档中记录实际机制；清理 rule_fired 与 decision 的语义矛盾 |

---

## 9. 恢复验证

所有扰动文件均已恢复，md5 与会话开始时一致：

```
2f39f4d2d849846c568f74ab4adfd5fd  data/status/evidence_ledger.json
a157a96a6c1900cbce6f086797645f28  data/annotations/functions.json
a4a38b8c97735f214bae9868978a3728  data/status/link_census.json
3911785964e4b10ef5af44e5c9c8003d  data/status/link_unresolved_buckets.json
e7e5694e8b190be00b64e082b8e60fa0  data/status/link_known_blockers.json
f1cf3024c713b1669bb23afb101a8128  data/status/link_buckets_baseline.json
```

`git status --short` 仅剩**本次复核前就存在**的管线运行残留（match_objs manifest 变更、
`pipeline/_logs/loop_*.log` 修改、untracked `_loop_last.json`），复核涉及的数据/注解文件全部 clean。
`functions.json` 的 mtime 在恢复后晚于 gen 树，触发了一条陈旧 gen 树 advisory，
已用 `touch -d @1797350000` 恢复为 gen 树之前，复跑 `check` 回到 `0 new errors, 8 warnings — PASS`。

---

## 10. 结论

Phase B 的**主线工作（B1 4 条取证 + B2 导出）经独立复现成立**：283→279 与四值分桶逐项闭合，
生成定义与 mangled 名一致，二进制调用点证据独立于 decomp JSON，全链 rc=0、S2 231/231、L1 557 未降，
4 条均有 A/resolved ev 条目。

但 **B3 没有完成**（已修复账本条目未移除 + 文档 schema 错误），且用实测证明它已经造成
"已修复符号回归不被门禁捕获"的 fail-open。**必须先补 B-1/B-2，再宣布 Phase B 收口。**
