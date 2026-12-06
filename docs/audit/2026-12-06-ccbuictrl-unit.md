# CCBUICtrl.cpp 8 条归因与 1 条注解落地（#486）

## 0. 结论

- 开工 `probe_census` `2026-12-06T03:36:51`：229/ok194/fail_own35/imported0，`sum=144`；CCBUICtrl.cpp **8** 条。
- 唯一注解层可修：`CCBUICtrl 0x004e1160` 的 5 参对话框过程 `DlgProcEffect` → `DlgProcEffectDialog`，消除 922 行 `&CCBUICtrl::DlgProcEffect` 的重载歧义（C2914），并避免 2319 行 2 参调用被 5 参重载抢匹配（C2660）。
- 落地后 CCBUICtrl **8→7**；最终 `probe_census` `2026-12-06T04:10:01`：229/**ok195**/fail_own34/imported0，**sum 132**。
- **lead 2026-12-06 04:21 正式改判（同 #484）**：本卡口径 = `CCBUICtrl.cpp` **8→7** + 剩余 7 条逐条归因 + 交接对象；**不追 8→≤2**，不动 `pipeline/gen/**`、不扩写域。
- 其余 7 条为生成器括号形 5、Hex-Rays 伪变量 1、globals 类型 1；7 条均有归因与交接对象（§4）。

## 1. 8 条逐条表

| # | 行 | code | 生成源码/标识符 | 层 | 判据/去向 |
|---|---|---|---|---|---|
| 1 | 922 | C2914 | `(DLGPROC)_PmfToInt(&CCBUICtrl::DlgProcEffect)` | 注解（重载命名） | **已落**：0x4E1160→`DlgProcEffectDialog`，只剩 0x4EA6D0 的 2 参 `DlgProcEffect` |
| 2 | 625 | C2059 | `(((CCBSystem *)*(CCBSystem **)(...)))->CCBSystem::CreateUIObj(...)` | 生成器表达式重写 | 类/方法已声明（`CCBSystem.h:163`），括号形由 codegen 产出 |
| 3 | 636 | C2059 | 同 625，`CreateUIObj((CCBUI **)Buffer,0,0x40)` | 生成器 | 同上 |
| 4 | 984 | C2059 | `(((CCBUI *)*(CCBUI **)(...)))->CCBUI::CreateResultWindow(1)` | 生成器 | `CCBUI.h:121` 已声明 |
| 5 | 1060 | C2059 | `(((CEffectSystem *)pfVal))->CEffectSystem::CreateEffectChain(...)` | 生成器 + globals `pfVal` void* | `CEffectSystem.h:63` 已声明；强转 void* 是生成器/globals |
| 6 | 1437 | C2065 | `index_0 = *(_DWORD *)(nVal3 + 12);` | Hex-Rays 伪变量 | decomp 产物，非注解成员 |
| 7 | 1789 | C2664 | `v7(DlgItem,0xC,0,(LPARAM)lParam)`，`DlgItem` 由 `g_todo_BFDA4C` 转 HWND | globals 类型 | `globals.json g_todo_BFDA4C` 当前 int/void*；不在本卡写域 |
| 8 | 2226 | C2059 | `(((CCBUI *)*(CCBUI **)(...)))->CCBUI::CreateMagicWindow()` | 生成器 | `CCBUI.h:116` 已声明 |

首轮把 0x4EA6D0 改名时，2319 行 2 参调用曾出现 C2660；改回保留 0x4EA6D0、只改 0x4E1160 后该条未出现，最终 8 条如下不计它。

## 2. 落地 diff（唯一）

```diff
- "0x004e1160": { "name": "DlgProcEffect", ... }
+ "0x004e1160": { "name": "DlgProcEffectDialog", "name_note": "#486 ... 5参 DLGPROC，直接 CreateEffectChain；与 0x004ea6d0 编辑器2参过程区分" }
```

语义证据：`asm/pal3/decomp/CCBUICtrl_DlgProcEffect_004e1160.json` 体直接调用 `CEffectSystem::CreateEffectChain`；`CCBUICtrl_DlgProcEffectint_int_004ea6d0.json` 体为 33 次 `GetDlgItem(1200..1248)` + `EditBoxSet*` + `CCBUICtrl::DlgProcEditor`。两个过程职责不同，重名导致 `&CCBUICtrl::DlgProcEffect` 歧义。

## 3. 两态读数

| 时点 | generated_at | total | ok | fail_own | imported | sum | CCBUICtrl |
|---|---|---|---|---|---|---|---|
| 开工 | 2026-12-06T03:36:51 | 229 | 194 | 35 | 0 | 144 | 8 |
| 落地后 | 2026-12-06T04:10:01 | 229 | 195 | 34 | 0 | 132 | 7 |

归因边界：本卡直接效果是 CCBUICtrl 8→7（922 消失）；`sum 144→132` 的其余 11 条来自 03:56–04:00 期间并发 `codegen` 同步的其它树变化，不记本卡。`ok→fail` 无新增。

## 3.1 `check` 前后原文（补 checklist2）

```text
BEFORE (0x004e1160 仍名 DlgProcEffect):
0 new errors + 17 frozen(advisory), 45 warnings — PASS

AFTER (改 DlgProcEffectDialog):
0 new errors + 17 frozen(advisory), 45 warnings — PASS
```

## 4. 未落地与交接

- 5 条 C2059（625/636/984/1060/2226）：生成器把 `(类*)ptr->类::方法()` 写成多余括号/强转形，类与方法本身已声明；归 `pipeline/gen`，本卡写域不含。
- 1437 `index_0`：Hex-Rays 产物，生成器线。
- 1789 `g_todo_BFDA4C`：globals 类型应 `HWND`，本卡写域不含 `globals.json`。

## 5. 门禁

- `check`：`0 new errors + 17 frozen(advisory)`，PASS；未改检查器、未 waive。
- `git status --porcelain` 本卡改动：`data/annotations/structs/CCBUICtrl.json`（1 个方法名）与本文档；未改 `pipeline/gen/**`。

## 6. 复跑

```bash
python3 pipeline/cli.py check 2>&1 | grep 'new errors'
python3 pipeline/cli.py codegen all --skip-probe
python3 pipeline/probe_compile.py s2
python3 - <<'PY'
import json; c=json.load(open('data/status/probe_census.json')); s=c['s2']
print(c['generated_at'], s['ok'], sum(len(r['errors']) for r in s['results']))
for r in s['results']:
    if r['unit'].endswith('CCBUICtrl.cpp'):
        print([(e['line'], e['code']) for e in r['errors']])
PY
```
