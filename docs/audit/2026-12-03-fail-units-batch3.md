# 失败单元第三批：整数槽/指针互转两形（#324）

生成时间：2026-12-03 00:20（Asia/Shanghai）。树：拆骨 #323 提交后的快照。

## 0. 结论
- 交付一条通用修：整数槽（`*(_DWORD*)X`）← 指针表达式时补 `(unsigned long)`；
- 第二条「指针 LHS ← 整数 RHS 补 `(T*)`」经 A/B 证明有害，已回退（见 §2.4）；
- 第三条「对象取整型位」被 `N12` 非语义名门禁挡，未交付；
- 最终读数（修关态）：**229 单元 / ok 174 / fail 55 / sum 489**，`ok→fail=0`；check `0 new + 19 frozen, 110 warnings PASS`。

## 1. 分桶（当前 census）
| 单元 | 错数 | 主要错误码 |
|---|---|---|
| `free_functions.cpp` | 59 | C2784×18, C2664×9, C2065×8 |
| `Misc/SaleUI.cpp` | 33 | C2109×9, C2107×7, C2440×6 |
| `Misc/ScriptVM.cpp` | 28 | C2109×11, C2440×7, C2660×4 |
| `GameBase/PAL3.cpp` | 28 | C2440×11, C2660×7, C2065×2 |
| `Role/RoleSystem.cpp` | 26 | C2440×12, C2094×4, C2664×3 |
| `Script/PalScript.cpp` | 25 | C2446×8, C2040×8, C2440×4 |
| `Script/PalScriptMgr.cpp` | 23 | C2784×12, C2664×3, C2440×2 |
| `Scene/Scene.cpp` | 22 | C2664×20, C2446×1, C2040×1 |
| `Misc/CCBUICtrl.cpp` | 18 | C2664×6, C2440×6, C2059×4 |
| `Misc/UIBigMap.cpp` | 17 | C2109×9, C2106×4, C2440×3 |
| `GameBase/GRPinput.cpp` | 15 | C2440×6, C2664×5, C2259×3 |
| `Combat/CCBStage.cpp` | 14 | C2440×7, C2065×2, C2227×1 |

## 2. 实现
### 2.1 整数槽 ← 指针（保留）
`pipeline/gen/stages/stage5_fixup.py::_fix_line_deref_slot_ptr_assign`：
`*(_DWORD *)X = <指针表达式>;` → `*(_DWORD *)X = (unsigned long)(<指针表达式>);`；VC6 允许指针→整型显式 cast，字节等价。
命中示例：`Render/RenderTarget3.cpp:131`（`NewRenderEffect` 返回值写入 `*(_DWORD*)_this`）。

### 2.2 指针 ← 整数（已回退，保留实现不接线）
`_fix_line_int_to_ptr_assign` 仍在文件里作参考实现，但 stage5 不再调用；对应两条单测已删。

### 2.3 对象取整型位（未交付）
`(int)this[N]` / `(int)this->SDK成员` 形触发 `N12 非语义名` 新错 5 条，按卡面纪律不引入新门禁错误，已回退。

## 2.4 A/B：指针←整数 有害，已回退
同树两态（锁 `data/status/PIPELINE.lock`，拆骨 #323 之后的树）：

| 态 | ok | fail | sum_errors |
|----|----|------|-----------|
| 修开（两修全开） | 172 | 57 | 566 |
| 修关（只留整数槽修） | **174** | 55 | **489** |

判据「ok 不降、sum 不降」两态都不满足 ⇒ 回退。根因判断：`dword_XXXX` 有时作弱符号/数组基址，补 `(T*)` 会把合法整型算术变指针算术，放大下游错误；不能仅凭「LHS 声明是指针」单条件触发。

## 3. 复现
```bash
pgrep -f 'cli.py codegen|cli.py probe|cli.py match'   # 必须为空
touch data/status/PIPELINE.lock
python3 pipeline/cli.py codegen all --skip-probe       # 当前默认=只开整数槽修
python3 pipeline/cli.py probe all
python3 -c "import json;d=json.load(open('data/status/probe_census.json'));s=d['s2'];print(d['generated_at'],s['ok'],len([r for r in s['results'] if r['status']=='fail']),sum(len(v['errors']) for v in s['results'] if v['status']=='fail'))"
rm -f data/status/PIPELINE.lock
```

## 4. 单测
`python3 -m pytest pipeline/gen/test_c2440_batch3.py -q` → **4 passed**（整数槽、`this[N]`、SDK 成员、普通 int 不动）。

## 5. 未修族（下一批候选）
- `C2109 下标`（13 单元）仍最大族；
- `C2664` 自由函数/成员 ABI 混用；
- `C2440 'type cast'` 其余形（如 `struct gbMatrix4→int`）需与 `N12` 一起设计。
