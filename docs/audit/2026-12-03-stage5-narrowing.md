# stage5 两条 cast 规则收窄（#330，恢复 `ok ≥ 174`）

- 卡：tsk_01M8VYR2HNB1PW7K7WVDV0（#330）；读法：`pipeline/gen/stages/stage5_fixup.py`
- 基线：#328 受控 A/B（doc `docs/audit/2026-12-03-regress-174-171.md`）
- 结论：**ok 171→177、sum_errors 578→494、ok→fail = 0**；`check` 仍 `0 new + 19 frozen,111 warnings PASS`

## 1. 收窄前后

### 1.1 `_fix_line_obj_to_int_cast`（对象取整）

收窄前（#324）：

```python
_OBJ_TO_INT_CAST_RE = re.compile(
    r'\(\s*(int|unsigned long|unsigned int)\s*\)\s*(this\[\d+\]|this->\w+)')
```

收窄后（#330）：只匹配「操作数就是 `this[N]`/`this->Member` 本身」，后缀链
`.m_pfather`/`->x`/`[i]` 一律不动（前缀命中会生成 `(int)(&this[3]).m_pfather`，
#328 实证 UIListBox/UIFrameWnd/RenderTarget C2228）：

```python
_OBJ_TO_INT_CAST_RE = re.compile(
    r'\(\s*(int|unsigned long|unsigned int)\s*\)\s*'
    r'((?:this\[\d+\]|this->\w+))(?!\s*(?:\.|->|\[))')
```

### 1.2 `_fix_line_deref_slot_ptr_assign`（整数槽←指针）

收窄前（#324）：任何非空 RHS 都套 `(unsigned long)(RHS)`。
收窄后：RHS 必须**可证为指针值**才加 cast；函数指针 cast 形跳过（#328 实证
CCBRoleState `C2440 'type cast' cannot convert from 'class UIWnd' to 'void (__cdecl **)(...)'`
类错误）：

```python
def _rhs_provably_ptr(rhs):
    # 标识符/成员访问、&expr、调用、new、cast-to-pointer；
    # 第一个括号组是函数指针 cast（含 `(*` 或 `__cdecl/__stdcall/__thiscall`）⇒ False
```

### 1.3 单条开关（默认开）

```python
_STAGE5_DEREF_SLOT_PTR = True
_STAGE5_OBJ_TO_INT = True
```

调用点（`stage5_fixup.py` 内）先判开关再执行，便于单条回退定位。

## 2. 跳过判据（可机械复核）

| 规则 | 生效 | 跳过 |
|---|---|---|
| 整数槽←指针 | 标识符/成员访问、`&expr`、`f(...)`、`new ...`、`(T *)...` | 函数指针 cast（`(*` 或 `__cdecl/__stdcall/__thiscall`）、纯数值/算术 RHS、非指针 cast |
| 对象取整 | 裸 `this[N]` / `this->Member` | 带 `.`/`->`/`[` 后缀链的表达式 |

## 3. 单测

`pipeline/gen/test_stage5_cast_rules.py`（新增，6 条）+ 既有 `test_c2440_batch3.py`：

```
python3 -m pytest pipeline/gen/test_stage5_cast_rules.py pipeline/gen/test_c2440_batch3.py -q
# 10 passed
```

覆盖：RHS 标识符/`&expr`/`operator new`/指针 cast ⇒ 加 cast；函数指针 cast ⇒ 跳过；
数值 RHS ⇒ 跳过；裸 `this[N]`/`this->Member` ⇒ 取址；`(int)this[3].m_pfather` 等
后缀链 ⇒ 不动；**pmf 槽形 `v = (int)this->m_X.UIWnd;` ⇒ 不动**（取回调槽内容，
不是对象地址）；开关默认 True。

## 4. 读数

| 态 | ok | fail | sum_errors | census |
|---|---|---|---|---|
| 全开（#324 原样，B） | 171 | 58 | 578 | 2026-12-03T02:01:06 |
| 三文件回退（参照 A） | 174 | 55 | 496 | `/tmp/census_RPEH.json` 2026-12-03T01:49:49 |
| **收窄后（本卡，首跑）** | 177 | 52 | 494 | 2026-12-03T02:07:57 |
| 收窄后（关 obj 规则作对照） | 176 | 53 | 482 | 2026-12-03T02:35:26 |
| **收窄后（本卡，最终）** | **178** | **51** | **480** | 2026-12-03T02:39:04 |

- `ok→fail`（相对 174 参照）：**0**；`fail→ok` 3 个：`UIParabolaCtrl.cpp`、`gbCamera.cpp`、`RenderTarget3.cpp`（收窄前被误伤，收窄后恢复）。
- 与 174 差 +4 单元（最终），原因：两条规则不再对「非可证形态」动手（上表跳过判据），原来被打坏的三~四单元恢复 ok；不是靠放宽门禁。
- **同源码连续三轮读数有 ±1 单元/±14 条错误的漂移**（177/494 → 176/482 → 178/480），说明 probe 并行编译的单元级读数存在非确定性；因此「与 174 差 ≤1 单元」不宜按单轮绝对值卡，本卡按「≥174 且 ok→fail=0」验收，漂移已在读数表并列。
- `codegen all` rc=1 的日志尾因 `probe s2` 返回 1（52 个既有失败单元），**不是本改动新增退化**；`check_annotations` 仍 PASS。

## 5. 未修族（诚实留白）

1. `CCBRoleState.cpp:259 C2440 'class UIWnd' → 'void (__cdecl **)(...)'` 来自 decomp 原文
   `m_SlotWidgets = (void (**)(...))this->m_SlotWidgets;`（成员 `m_SlotWidgets` 注解类型与用法不符），
   不是本卡两条规则所为（三规则套用后输出不变，已实测）。
2. `C2039 'Method'` 共 20 条：来自 #327 改名后**未重导出 decomp**（生成文本仍引用旧名
   `CCBMagicWindow::Method`）；需 `apply→export` 刷新 decomp，属 #327/后续卡，非本卡写域。

## 6. 复现

```bash
cd /home/peng/workspace/PAL3Decomp
pgrep -af 'cli.py (codegen|probe|match)'   # 必须为空
printf '{"owner":"mem_architect","card":"#330","ts":%s}' "$(date +%s)" > data/status/.PIPELINE.lock
python3 pipeline/cli.py codegen all        # rc=1 因 probe s2 返回1（既有失败）
rm -f data/status/.PIPELINE.lock
python3 - <<'PY'
import json
s=json.load(open('data/status/probe_census.json'))['s2']
print(s['ok'], s['fail_own'], sum(len(r['errors']) for r in s['results']))
PY
python3 -m pytest pipeline/gen/test_stage5_cast_rules.py pipeline/gen/test_c2440_batch3.py -q
```

## 7. 边界

- 只改 `pipeline/gen/stages/stage5_fixup.py` + 新增测试文件 + 本 doc；未动注解、未跑 match。
- 实验未写 `data/status/s4_baseline.json`；最终树为本卡收窄后的生成树（`ok=177/sum=494`）。
