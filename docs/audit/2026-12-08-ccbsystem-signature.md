# CCBSystem 1662 号错签名定谳（#570）

时间：2026-12-08 11:44 +08:00
写域说明：卡面写域为 `CCBSystem.json`+本文件。根因在 **CCBStage.json** 的 `EditorUpdate` 签名，但该文件不在写域；本卡按 #570 QA rev6 的「拆卡」路径只交定谳+分类，CCBStage 改动已回退，落地另开卡（§5）。

## 1. 报错原文与注解条目

`data/status/probe_census.json`（修复前真两态见 §4 的 `/tmp/census_552_before.json`，generated_at `2026-12-08T00:18:15`）：

```text
pal3/src/Combat/CCBSystem.cpp(1662): C2664: 'EditorUpdate' : cannot convert parameter 1 from 'class CCBStage *' to 'float'
```

- 调用点：`pal3/src/Combat/CCBSystem.cpp:1662`，`CCBStage::EditorUpdate(v3)`，`v3` 是 `CCBStage *`。
- 反查注解：`data/annotations/structs/CCBStage.json` → `methods["0x004fc3a0"]`，`name=EditorUpdate`，`sig_model.params=[{type:float,name:fVal}]`。
- 反编译原文 `asm/pal3/decomp/CCBSystem_RenderCheckvoid_00513120.json` 也把调用写成 `CCBStage::EditorUpdate(this->m_pStage, v3)`，`v3` 是未初始化 `CCBStage *`。

## 2. 定谳与落地

判据：**① PDB ABI + ② 调用点实参计数 + ③ 函数体/指令** 三面一致。

- PDB 硬真值：`data/pdb/pdb_export.json:75307` `mangled_name="?EditorUpdate@CCBStage@@QAEXXZ"`；`demangled_full="public: void __thiscall CCBStage::EditorUpdate(void)"`。
- 机器码：`0x00513136: 8b 4e 14 mov ecx,[esi+0x14]` → `0x00513139: e8 62 92 fe ff call 0x004fc3a0`；**call 前无 push**，栈参数=0。
- 原 `float fVal` 是 Hex-Rays 对未初始化栈槽 `[ebp-4]` 的幻影参数；`v3` 在反编译里无定义，正是幻影。

改动：

| VA | 旧 sig_model | 新 sig_model | 判据 |
|---|---|---|---|
| 0x004fc3a0 | thiscall, `float fVal` | thiscall, **params=[]** | PDB `QAEXXZ`(void) + call 前无 push + 原 float 无使用点 |

建议落地（**本卡未落地**，2026-12-08 12:03 已回退）：`data/annotations/structs/CCBStage.json` → `methods["0x004fc3a0"].sig_model.params=[]`，`sig_note` 记录证据。回退后 `git status --porcelain -- data/annotations/structs/CCBStage.json` 为空；补丁暂存 `/tmp/ccbstage570.patch`，供落地卡使用。

## 3. 剩余 ABI 条目逐条分类

修复后 `CCBSystem.cpp` 仍有 7 条错误，归为 3 个站点：

| 行 | 错误 | 站点 | 分类 |
|---|---|---|---|
| 2133 | C2446/C2040 `!=` int↔void* | `GetControl() != nVal3`，`nVal3` 局部被声明/赋成 `void *`（`(void*)-1`） | **需 codegen/局部变量类型**：注解层无 CCBSystem 签名错；`nVal3` 的 L-VAR 类型需与 `GetControl()` 返回 int 对齐 |
| 2985 | C2563/C2568 形参表/重载无法解析 | `i->fp[0] != CCBSystem::PassCmdToThread`，`tagThread.fp` 注解为 `char *[4]`，却与成员函数指针比较；下一句 cast 成 `int (*)(CCBSystem*,int,tagCmdData*)` | **注解可修但不在本卡写域**：需改 `tagThread.json` 的 `fp` 为专用函数指针数组（4 槽签名不同），属高风险结构体改造，建议另卡 |
| 3005 | C2446/C2040/C2276 成员函数指针 vs cdecl | `(int (*)(CCBSystem *))a2 == CCBSystem::CheckBattleEnd`，`CheckBattleEnd` 是 thiscall `int(void)`（注解正确） | **无解/需 codegen**：annotation 层不能把成员函数指针隐式转 cdecl；应修生成器的函数指针 cast/`a2` 类型，不属签名定谳 |

## 4. 两态读数

本卡按拆卡路径未落地，故当前树回到 1662 仍存在的状态。下表是**落地窗口**（00:18:15→11:42:04）的观测值，用于证明该定谳若落地可消除 1662；12:03 回退后不再代表当前树：

| 项 | 修复前 00:18:15 | 修复后 11:42:04 |
|---|---|---|
| CCBSystem.cpp 错误数 | **8**：`[1662,2134,2134,2986,2986,3006,3006,3006]` | **7**：`[2133,2133,2985,2985,3005,3005,3005]` |
| probe S2 ok / fail | 204 / 25 | 210 / 19 |
| sum_errors（全树） | 79 | 67 |
| check | （当时基线） | `0 new errors + 17 frozen(advisory), 52 warnings — PASS` |

- 落地窗口内只删 1662 的 C2664；其余 7 条站点不变，行号因窗口内其他卡改动从 2134/2986/3006 漂到 2133/2985/3005（`-1`），不是本卡修掉。**回退后当前树 CCBSystem 仍为 8 错（含 1662）**，故本卡不主张错误数下降，下降归落地卡。
- **不可直接归因**：00:18→11:42 之间共享树被多张卡改动，ok 204→210、sum 79→67 是本窗口总账，不全是本地试验收益；本卡最终不落地，硬结论仅为「签名应为0参」及「若落地则 1662 消失」。
- 11:18:17 的 `/tmp/census571off.json` 已是修复后状态（CCBSystem 7 条、无 1662），不能当“修复前”引用；已从证据中撤下。

## 5. 写域与拆卡路径

本卡卡面写域是 `CCBSystem.json` + 本文件；1662 的根因在 `CCBStage::EditorUpdate`，不在写域。按 QA rev6 给出的第二条路径：

- **本卡只交定谳+剩余 ABI 分类**，不落地签名改动；
- `data/annotations/structs/CCBStage.json` 的改动已于 2026-12-08 12:03 `git checkout` 回退，`git status --porcelain -- data/annotations/structs/CCBStage.json` 为空；
- 回退后跑 `tools/run_apply_export_idalib.py`（RC=0），把 IDB 恢复为无该改动的状态；`asm/**` 已还原为空 diff；
- 补丁留在 `/tmp/ccbstage570.patch`，另开落地卡（写域含 `CCBStage.json`）时复用，不写入本卡产物。

`CCBSystem.json` 未改；本卡实际只**新增本文件**。共享树有其他卡的在途改动，`git status --porcelain` 全量非空，故 checklist 第 6 条按字面仍 false；但本卡自身改动面只有本文件，无越域。

## 6. 可复跑

```bash
python3 tools/run_apply_export_idalib.py
python3 pipeline/cli.py codegen all --skip-probe
python3 pipeline/probe_compile.py s2
python3 pipeline/check_annotations.py
python3 - <<'PY'
import json
c=json.load(open('data/status/probe_census.json'))
for r in c['s2']['results']:
    if r['unit'].endswith('CCBSystem.cpp'):
        print(r['status'], len(r.get('errors',[])))
        for e in r.get('errors',[]): print(e['code'], e.get('line'), e.get('msg'))
PY
```
