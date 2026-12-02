# 补洞预检：哪些 A 类洞补成员会改寄存器分配

日期：2026-12-03
范围：只读取证（未改任何注解/源码），写域仅本文。
起点：#331 落地 `ScriptVM 0x38 m_vCmdPathStart` 后 `codegen_invariant_lint` 报 I1（reg_EDI 被解引用），撤该条后恢复 OK。

## 1 invariant lint 判据原文

工具：`tools/codegen_invariant_lint.py`（纯函数 + 棘轮）。

`tools/codegen_invariant_lint.py:24`：

> I1. `reg_XXX` 若声明为标量（`unsigned long reg_X = 0;`），则不得被当指针使用
> （`reg_X->member` / `*reg_X`）。寄存器伪值可以是整数或地址，声明成标量后
> 指针用法必然非法 ⇒ C2227 / C2100。

实现（`tools/codegen_invariant_lint.py:51-56,134-156`）：

```python
_RE_REG_SCALAR_DECL = re.compile(
    r'\b(?:unsigned\s+long|int|_DWORD|unsigned\s+int)\s+(reg_[A-Z]\w*)\s*=\s*0\s*;')
_RE_REG_ARROW = re.compile(r'\b(reg_[A-Z]\w*)\s*->')
_RE_REG_DEREF = re.compile(r'\*\s*(reg_[A-Z]\w*)\b')

def find_reg_ptr_use_violations(src):
    scalar = set(_RE_REG_SCALAR_DECL.findall(masked))
    ...
    for m in _RE_REG_DEREF.finditer(masked):
        if not is_deref_context(masked, m.start()): continue
```

判据精确表述：**只有在 C 源码里出现“标量声明 `unsigned long reg_X = 0;`”且同一文件出现 `reg_X->` 或 `*reg_X`（星号后紧跟 `reg_X`）时才报 I1**；`reg_X[i]` 与 `*(reg_X - k)` 不匹配该正则。

当场验证（2026-12-03 02:36，当前树）：

```
$ python3 tools/codegen_invariant_lint.py | head -6
[I1] reg_ 标量声明被当指针用: 0
[I2] 类型名出现在成员位: 0
[I3] 成员名无限定调用（实参=声明+1，receiver 疑未解析）: 0
[I4] 占位型进入字符串/缓冲区消费位: 534
```

纯函数反例（同一判据函数直接喂字符串）：

```
find_reg_ptr_use_violations('unsigned long reg_EDI = 0;\nvoid f(){ v72 = *(reg_EDI - 1); }')       -> []
find_reg_ptr_use_violations('unsigned long reg_EDI = 0;\nvoid f(){ v72 = *((_DWORD *)reg_EDI - 1); }') -> []
find_reg_ptr_use_violations('unsigned long reg_EDI = 0;\nvoid f(){ v72 = *reg_EDI; }')             -> [(2,'deref','reg_EDI')]
find_reg_ptr_use_violations('unsigned long reg_EDI = 0;\nvoid f(){ v72 = reg_EDI[2]; }')           -> []
```

⇒ 该 lint 目前**只覆盖裸解引用与箭头**；`*(reg_X - k)`、`reg_X[i]` 两类寄存器基址形态全部漏检。

## 2 触发机理（#331 ScriptVM 0x38 复盘）

1. Hex-Rays 反编译把被复用寄存器渲染成 `_EDI/_ESI/_EBX` 伪名，并在函数内多次赋值（`ScriptVM::ExecuteBlock` 内 `_EDI = &this->m_vCmdPathEnd`、`_EDI = &v201.xz` 等）。
2. codegen F83（`pipeline/gen/stages/stage5_fixup.py:145-160`）只要见到 `_E?? =` 赋值，就把该伪名提升为 `unsigned long reg_X = 0;`。
3. `fix_reg_deref_forms` 只修 `*(float *)` 的两种固定形态，不处理“指针算术 + 解引用”（`pipeline/gen/stages/stage5_fixup.py:2654-2669`）。
4. 补成员会改变成员替换文本，使原有显式铸形（`*((_DWORD *)reg_EDI - 1)`）退化成不带铸的 `*(reg_EDI - k)`，从而产生非法 C++（C2100/C2227 族）。

当时代码现场（当前树 `pal3/src/Misc/ScriptVM.cpp:717-719`）：

```c
717  v72 = *((_DWORD *)reg_EDI - 1);
718  v73 = *(_DWORD *)reg_EDI;
719  *((float *)&this->m_vCmdMovePos + 4) = *(reg_EDI - 2);
```

注意：第 719 行正是 `*(reg_EDI - 2)`，而当前 lint 仍报 I1=0（因为正则要求 `*` 后直接跟 `reg_`）。这说明**“lint 绿”不能证明该形态安全**，#331 的 I1 报错是当时的另一生成形态，本卡把它作为“补洞确实可能改寄存器分配”的实证，而不是可复现的门禁。

## 3 高风险候选（A 类剩余洞里，取证函数含被调用者保存寄存器）

判据：A 表该洞的取证函数体里，存在 `_EDI/_ESI/_EBX/_EBP` 赋值，且生成源同函数出现 `reg_X[...]` 或 `*(reg_X ± k)`（寄存器活区间与洞替换文本重叠）。按证据强度排序。

| # | 类 | 洞（偏移/长度） | 取证函数 | 生成源寄存器站点 | 风险 |
|---|----|----------------|----------|------------------|------|
| 1 | ScriptVM | 0x24 / 124B（剩 0x38） | `ExecuteBlock@0x00424c20` | `ScriptVM.cpp:332 reg_EDI[38]`、`:717 *((_DWORD*)reg_EDI-1)`、`:719 *(reg_EDI-2)` | **已实证**（#331 撤条） |
| 2 | ScriptVM | 0xac / 48B | `ExecuteBlock@0x00424c20` | 同函数 `reg_EDI[38]` / `*(reg_EDI-2)`；`_EDI=&this->m_vCmdPathEnd` 活跃 | 高 |
| 3 | ScriptVM | 0x104 / 536B | `ExecuteBlock@0x00424c20` | 同函数 `reg_EDI[38/39/40]`、`*(reg_EDI-2)` | 高 |
| 4 | ScriptVM | 0xf8 / 8B | `ExecuteBlock@0x00424c20` | 同函数；`reg_EAX[38]`（`:1907`） | 中高 |
| 5 | UIScene | 0xd4 / 132B | `sub_0043BCE0@0x0043bce0` | `UIScene.cpp:145 *(&reg_EDI[1].m_hTexture + 19)`、`:187` 同形 | 高 |
| 6 | PAL3 | 0x1c8 / 1240B | `PAL3::Update@0x004055d0` | `PAL3.cpp:799 if (reg_ESI[155])`（`_ESI=&stru_C08160+3` 数组走查） | 中高 |
| 7 | RoleSystem | 0x196c / 2184B | `UpdatePosition@0x004122c0` | `RoleSystem.cpp:705/1651-1653/1948-1949` 声明 `reg_EAX/EBX/EDI`，当前未解引用 | 中 |
| 8 | RoleSystem | 0x1304 / 1636B | `SetData@0x00531d20` | 同上（reg 声明存在，函数内无基址解引用） | 中 |
| 9 | CCBStage | 0xa8 / 671872B | `CheckValid@0x0040d010` | `CCBStage.cpp:5434` 仅 `unsigned long reg_EDI=0;` | 中低 |
| 10 | ScriptSystem | 0x2c / 60B | `UpdateTimers@0x00411f60` | `ScriptSystem.cpp:317` 仅 `reg_ESI` 声明；`_ESI` 实为 RoleSystem* | 低 |
| 11 | CCBSystem | （A 表无行） | — | `CCBSystem.cpp:656` 仅声明 | 低（无洞） |
| 12 | PAL3 | 0xfa0 / 936B、0x10/16B 等 | decomp-only / InitGame | 同 PAL3.cpp 寄存器区；无直接解引用证据 | 低 |

> 说明：ScriptVM 0x18/0x320/0x36c 等小洞同属 `ExecuteBlock` 高风险函数，按同函数规则一并视为“补前必须实测”，本表只列代表性条目。

## 4 预检流程（当前能做到的 1 分钟版）

**第 1 分钟（静态，必做）**

```bash
# 1) 找到该洞的取证函数与寄存器足迹
grep -n "reg_EDI\|reg_ESI\|reg_EBX\|reg_EBP" pal3/src/Misc/ScriptVM.cpp | head
# 2) 看是否有“寄存器基址 + 偏移/下标”形态
grep -nE 'reg_[A-Z]+\[|\*\s*\(?\s*(\([^)]*\))?\s*reg_[A-Z]+\s*[-+]' pal3/src/Misc/ScriptVM.cpp
# 3) 若命中，禁止直接批量补洞；该洞必须先小批试
```

**第 2 步（改前实测，3–5 分钟）**

```bash
python3 pipeline/cli.py check                       # 先过互斥门（0 new + 19 frozen）
cp data/annotations/structs/<Cls>.json /tmp/<Cls>.bak
# 只补目标洞一条，再：
python3 tools/run_apply_export_idalib.py            # RC=0
python3 pipeline/cli.py codegen all --skip-probe    # 生成
python3 tools/codegen_invariant_lint.py             # 看 I1/I2/I3
# I1 增 ⇒ 立即回退该条，并记录破坏形态
```

**判读字段**：`[I1] reg_ 标量声明被当指针用` 的计数（棘轮基线 `data/status/codegen_invariant_baseline.json` 当前 `reg_ptr_use=0`）；`codegen_invariant_lint` 末尾 `OK/FAIL`；`pal3/build` 的 C2100/C2227 计数。

## 5 能力缺口（后续工具卡输入）

| # | 缺口 | 证据 | 需要的能力 |
|---|------|------|-----------|
| G1 | I1 漏检算术解引用 `*(reg_X ± k)` | `find_reg_ptr_use_violations('*(reg_EDI - 1)') -> []`；当前 `ScriptVM.cpp:719` 存在但 I1=0 | 正则扩为 `\*\s*\(?\s*(?:\([^)]*\)\s*)?reg_X\s*[-+]`，并区分二元乘法 |
| G2 | 无“类+偏移”过滤，只能全树扫 | `codegen_invariant_lint.py` 只收 `--baseline/--advisory` | `--class X --offset 0xNN` 或 `--hole-file` |
| G3 | 无 类/偏移 → 函数 的映射 | A 表是人工 doc 表；decomp JSON 有 address，但无成员偏移索引 | 建 `(class,offset)→[decomp fn]` 索引（扫描 `[[esi+off]]`/成员名） |
| G4 | 全量 codegen 3–5 分钟，做不到 1 分钟 | 本卡实测 codegen 229 文件 + probe 约 2–4 分钟 | stage5 单函数/单类 dry-run（输入注解补丁，输出该文件的 reg_ 差异） |
| G5 | 基线只存总数，丢失站点身份 | `codegen_invariant_baseline.json` 只有 counts | 存 `(file,line,reg)` 集合，支持“新增站点” diff |
| G6 | 无“补洞前” dry-run：必须先改注解→apply→codegen | 本卡只能事后 lint | `pipeline precheck --class --offset`：在内存里模拟成员替换并检查 reg 形态 |

## 6 结论

- **已实证会破的洞**：`ScriptVM 0x38`（仅此 1 例），补 `m_vCmdPathStart` 后 `reg_EDI` 被当标量解引用；撤条恢复。
- **高风险候选**：ScriptVM 其余洞（0xac/0x104/0xf8/0x320/0x36c）、UIScene 0xd4、PAL3 0x1c8；这些类的取证函数已有 `reg_*` 下标/算术解引用，补洞前必须按 §4 第 2 步实测。
- **中低风险**：RoleSystem 大洞、CCBStage 0xa8/0x48、ScriptSystem 0x2c、CCBSystem（仅声明，无洞）。
- **门禁现状不可依赖**：当前 lint 对算术解引用漏检（G1），不能把 I1=0 当成安全证明；1 分钟纯静态只能做“有/无寄存器足迹”的粗筛，真正裁决仍需小批 codegen + lint（G4），这也是后续工具卡的核心输入。

## 7 复跑命令

```bash
python3 tools/codegen_invariant_lint.py | head -6
sed -n '45,60p;134,156p' tools/codegen_invariant_lint.py
sed -n '715,722p' pal3/src/Misc/ScriptVM.cpp
grep -n 'reg_EDI\|reg_ESI' pal3/src/Misc/ScriptVM.cpp | head
```
