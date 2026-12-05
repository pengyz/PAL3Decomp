# check 告警清零（一）：name_drift 91 + N20a 4

- 卡：`#463`（`tsk_01M92W7ZVMWTXSCM6TES1P`）
- 结论：`name_drift` 的 **90 条逐条 drift 已清零**；剩余 1 行是「59 个字面量池标识符无条目」汇总（池余部病），`N20a` 4 条为删除式 dtor 的架构性压制（不可补）。两类均需扩写域/另开卡，见 §3/§4。

## 1. 口径与命令

```
python3 pipeline/check_annotations.py > /tmp/chk.log
grep -c 'WARN: name_drift' /tmp/chk.log
grep -c 'N20a\[' /tmp/chk.log
```

| 时点 | name_drift 行 | N20a 行 | warnings | 尾行 |
|---|---|---|---|---|
| 改前（`/tmp/chk463.log`） | 91 | 4（+1 selftest） | 234 | `0 new +17 frozen, 234 warnings — PASS` |
| 改后中间态（`/tmp/chk463e.log`） | 1（汇总行） | 4（+1 selftest） | 144 | `0 new +17 frozen, 144 warnings — PASS` |
| 终态（`/tmp/chk463g.log`，#466/#467 并发收敛后） | 1（汇总行） | 4（+1 selftest） | 117 | `0 new errors + 17 frozen(advisory), 117 warnings — PASS` |

## 2. name_drift 90 条：注解名→IDB 名

- 形态：`globals[0x...] 注解名'unk_DE5F7A' != IDB名'dword_DE5F7A'`，全部是 `unk_*` 对 IDB `dword_*`。
- 处理：只改 `data/annotations/globals.json` 对应地址条目的 `name` 字段为 IDB 名；address/type/evidence 不动。
- 复算：`python3 - <<'PY'` 用正则在 check 输出里抽出 `(addr, 旧名, IDB名)`，逐条写入并断言 `d[e['name']]==旧名`；90/91 命中（第 91 行不是 per-entry，是 §3 汇总行）。
- 效果：`grep -c 'WARN: name_drift'` 91→1；`0 new errors` 不变。

## 3. 剩余 1 行：59 个「池余部病」标识符（越界）

- 原文：`name_drift: 59 个 decomp 引用的地址后缀标识符无 ida/注解条目(池余部病) — 字节直读取证后补 globals.json 条目: byte_A01B00, dword_56AEE8, ...`
- 全量 59 个：`/tmp/orphan463.txt`（`flt_*` 45、`dword_*` 12、`byte_*` 1、`off_*` 1）。
- 试过补 `globals.json` 59 条 → **59 条 `POOL-GLOBAL-MUTEX`**（它们同时是 `literal_pool.json` 条目，字面量与全局互斥）⇒ 全部撤回，check 回到 `0 new errors`。
- 正确修法：`data/annotations/literal_pool.json` 登记 + check 把 literal_pool 名也算「有条目」；两文件都不在本卡 writeScopes。

## 4. N20a 4 条：删除式 dtor 的架构性压制（不可补）

| 类 | 删除式 VA | 完全形 VA | 压制来源 |
|---|---|---|---|
| CCBUI | 0x00516100 | 0x00516120 | plan `entity_decisions` `decision:exclude, reason:declaration_only` |
| SkillUI | 0x00525520 | 0x00525540 | 同上 |
| UIAnimateCtrlEX | 0x00452830 | 0x00452850 | structs methods `type:exclude` |
| UISceneFrm | 0x00459240 | 0x00459260 | structs methods `type:exclude` |

- 四者都是 slot0 `??_G` 删除式伴生：源码只有一个 `~Cls`，VC6 再生 `??1`（完全形）与 `??_G`（删除式）。完全形在 +0x20，是真定义源；删除式是编译器产物。
- 解除压制会让 `??_G` 作为独立定义出现，与源 `~Cls` 再生重复 ⇒ C2084；当前压制是 `dtor_intent` 架构要求（同 `#285` 的结论）。
- 结论：4 条属「不可补」，N20a 对 del 本就是 advisory（coverage 棘轮兜底）；清零需改判据或改 plan/structs（均越界）。

## 5. 门禁（改后）

- `python3 pipeline/check_annotations.py`：中间态 `0 new errors + 17 frozen(advisory), 144 warnings — PASS`；终态（#466 修 C10、PalScript 键小写化后）`0 new errors + 17 frozen(advisory), 117 warnings — PASS`。144→117 的 27 条 = C10 10 + PalScript N11s 21 − 4 条其它收敛（按 check 原文逐项对账）。
- apply→export→codegen→probe：见提交证据（ok/sum/L1 与改前同；仅全局名文本变化）
- 写域：`data/annotations/globals.json`（90 个 name 字段）、本文档

## 6. 现场漂移（必须与结论一起看）

改名后按 checklist 跑 `apply→export→codegen→probe`（`/tmp/ae463.log` AE=0、`/tmp/cg463.log`、`/tmp/pr463.log`）：

- `ida_structs.json` 刷新为 2026-12-05 18:45，`codegen rc1 / probe rc1`，但 `S2 cpp: 193/229 ok | own-fail 36 | 0`（与改前同），无 ok→fail 的单元损失。
- **apply/export 后 `check` 曾从 PASS 变为 `31 new errors`**：`CANON:C10` 10 条 + `DATA:N11s:PalScript` 21 条。终态：PalScript 键小写化后 N11s=0（本卡），C10 由 `#466` 收敛，31 条不再出现。
- 归因：`git status` 显示 `PalScript.json`、`ScriptSystemData.json` 有他卡在途 M；`RoleSystem.json` 未 M。31 条是 **apply/export 刷新 ida_structs 后暴露的布局/键形存量债**，不是本卡 90 条改名引入（改名只动 `name` 字段）。
- 处理（lead thread seq4 裁）：C10 归 `#466`；PalScript 21 条本卡核对归零；59 池余部病归 `#467`；N20a4 本卡给不可补证据。

## 7. 按 lead thread seq4 的裁定收口

- 21 条 `PalScript` 键形：**本卡已核对并确认 `known_members` 键全部小写 hex**，`DATA:N11s:PalScript=0`（`/tmp/chk463g.log` 原文见 §8）；文件终态由本卡复核与 `#466` 并发写入共同收敛，`PalScript.json` 的 M 包含 `#466` 新增的 `0xb4/0xb8` 两条，本卡未改其类型/偏移。
- C10 10 条：lead 转 `#466`（同属注解自身重叠），本卡不入账。
- 59 池余部病：lead 另开 #467（literal_pool 登记 + check 认可），本卡不入账。
- N20a 4 条「不可补」逐类证据（压制来源/解除撞错）：
  - **CCBUI 0x00516100**：plan `entity_decisions` `decision=exclude, reason=declaration_only, rule_fired=[compiler_product]`；完全形 `0x00516120`。解除压制会把 `??_G` 当独立定义导出，与源 `~CCBUI()` 再生的完全形同名同签 → C2084。
  - **SkillUI 0x00525520**：plan 同上（`declaration_only/compiler_product`）；完全形 `0x00525540`。同上 C2084。
  - **UIAnimateCtrlEX 0x00452830**：structs methods `type="exclude"`（`flags=[dtor,deleting]`）；完全形 `0x00452850`。解除 `type=exclude` 即把 slot0 `??_G` 当成员定义发射，与 `~UIAnimateCtrlEX()` 再生的删除式重复 → C2084。
  - **UISceneFrm 0x00459240**：structs methods `type="exclude"`；完全形 `0x00459260`。同上 C2084。
- 当前 check（`/tmp/chk463g.log`）：`0 new errors + 17 frozen(advisory), 117 warnings — PASS`；`name_drift` 1 行（59 池余部病汇总，归 #467）、`N20a` 4（本卡证明不可补）。

## 8. 终态 check 原文（`/tmp/chk463g.log`）

```
$ grep -c "N11s:PalScript" /tmp/chk463g.log
0
$ grep -c "^ERROR" /tmp/chk463g.log
0
$ tail -1 /tmp/chk463g.log
0 new errors + 17 frozen(advisory), 117 warnings — PASS
```

---

## §9 #468 收口读数（替代 #463 的按实际口径）

日期：2026-12-05 · 执行：承宇 · 卡：#468

### §9.1 name_drift per-entry 归零

- #463 已把 90 条 per-entry `unk_X` 注解名对齐为 IDB 的 `dword_X/byte_X`（`data/annotations/globals.json` 90 行改名，本卡不重复）。
- 当前 `python3 pipeline/check_annotations.py`：`grep -c 'name_drift' /tmp/chk468.log` = **0**（含汇总行）；尾行 `0 new errors + 17 frozen(advisory), 66 warnings — PASS`。
- 59 个「池余部病」已由 #467 按 `literal_pool` **精确条目地址**归零（区间判据废弃），本卡不再处理。

### §9.2 N20a 4 条逐类

`grep 'N20a' /tmp/chk468.log` 共 4 条 WARN（第 5 行是 `[N20 selftest]` 自检行，不是告警）：

| 类 | VA | 压制来源 | 解除会撞的错 | 不可补理由 |
|---|---|---|---|---|
| CCBUI | 0x00516100 | `entity_decisions.json` 该 VA `decision=exclude, reason=declaration_only`（provenance=`structs.methods:CCBUI#0x00516100`） | C2084（函数有体但无声明） | 该地址是 slot0 删除式产物；移除 exclude 后 emit 需同时有声明且与删除式 shape 配对，属 dtor 族重建（#470 转出） |
| SkillUI | 0x00525520 | 同上（`structs.methods:SkillUI#0x00525520`） | C2084 | 同上 |
| UIAnimateCtrlEX | 0x00452830 | `structs/UIAnimateCtrlEX.json` methods[0x00452830] `type=exclude`（`~UIAnimateCtrlEX`，flags dtor+deleting） | C2084 | 删除式 dtor 体，立为定义源违反「删除式不得立为定义源」；需 dtor 族重建 |
| UISceneFrm | 0x00459240 | `structs/UISceneFrm.json` methods[0x00459240] `type=exclude`（`~UISceneFrm`，dtor+deleting） | C2084 | 同上 |

四条均为 **del 压制态 L1 载体**（`match_L1` 已字节匹配），按 #463 结论保持 advisory，不动。

### §9.3 PalScript 21 键形

- `data/annotations/structs/PalScript.json` `known_members` 大写 hex 键：**0 个**（脚本统计 `upper_keys=0`）。
- `grep -c 'N11s' /tmp/chk468.log` = **0**；`DATA:N11s` 不再出现。

### §9.4 分流去向

- C10 10 条 → **#466**（已在 #473 轮确认 `CANON:C10` 三处 errors 分支无 diff，改前改后 0 条）。
- 59 池余部病 → **#467**（已验收，literal_pool 精确地址判据）。

### §9.5 读数（带 generated_at）

- `probe_census.json`：`generated_at=2026-12-05T21:57:19`，`229` units、`ok=193`、`own-fail=36`（含 imported-only 0、错误总和 167）。
- `check_annotations.py`：`0 new errors + 17 frozen(advisory), 66 warnings — PASS`（`/tmp/chk468.log`）。
- 本卡未改 `data/annotations/**`（PalScript 键形在 #463 已降写；本卡只读校验）。

### §9.6 复现

```
python3 pipeline/check_annotations.py > /tmp/chk468.log 2>&1
grep -c name_drift /tmp/chk468.log   # 0
grep -c N11s /tmp/chk468.log         # 0
grep -c N20a /tmp/chk468.log         # 4 WARN + 1 selftest
tail -1 /tmp/chk468.log              # 0 new errors + 17 frozen(advisory), 66 warnings — PASS
python3 - <<'PY'
import json
d=json.load(open('data/annotations/structs/PalScript.json'))
print(sum(1 for k in d['known_members'] if any(c.isupper() for c in k)))
PY
```
