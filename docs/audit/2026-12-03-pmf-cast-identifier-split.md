# pmf cast 规则截断标识符 + 「&成员调用取整」通用翻译（#345）

日期：2026-12-03。口径：PAL3 树（PAL3A PDB 仅参考）。写域：`pipeline/gen/stages/stage5_fixup.py`、`pipeline/gen/test_pmf_cast.py`、本 doc；未动注解。

## 0. 结论

- 截断根因已由 lead 修：`_RX` 的 `\w+` 会回退到标识符中间；加 `(?!\w)(?!\s*\()` 后不再命中 `X::GetInstance()`。
- `(unsigned long)&X::Call()->member` 的正确语义是**取该成员的字节值**，不是取函数地址。新增 `_fix_line_addr_of_member_call()`：`&` 作用于「调用结果的成员访问」时去掉 `&`、保留整数 cast。
- 读数：`C2039 'GetInstanc'` **2→0**；`PAL3.cpp` 错误 **28→22**，减少的 6 条全部来自 699 行；全局 `ok 182→182`（229 单元 / own-fail 47），`sum_errors 451→431`。

## 1. 现象

`pal3/src/GameBase/PAL3.cpp:699`（旧树）：

```cpp
LOBYTE(v9) = _PmfToInt(&gbBinkVideo::GetInstanc)e()->m_fontcolor.Color;
```

`probe_census` 报 `C2039 'GetInstanc' : is not a member of 'gbBinkVideo'`，并连带 C2065/C2146/C2227/C2228 共 6 条。

对应 decomp（`asm/pal3/decomp/PAL3_Updatefloat_004055d0.json`）原文：

```c
LOBYTE(v9) = gbBinkVideo::GetInstance()->m_fontcolor.Color;
```

## 2. 根因（截断）

`_fix_line_pmf_int_cast()` 的 `_RX` 第三组为 `([A-Za-z_]\w*::\w+)`，末尾原为 `(?!\s*\()`：

- 对 `&gbBinkVideo::GetInstance()`，`\w+` 先吞 `GetInstance`，`(?!\s*\()` 因后随 `(` 失败；
- 正则回退到 `GetInstanc`（少一个 `e`），此时下一字符是 `e`，旧断言不拦 ⇒ 命中并把 `X::GetInstanc` 当成员函数指针；
- 产出 `_PmfToInt(&X::GetInstanc)`，剩余 `e()->...` 原样拼接 ⇒ 裁断。

修法（lead 已落）：`(?!\w)(?!\s*\()` 两道断言，`\w+` 不再允许在标识符中间停下。

## 3. 正确翻译（本卡新增）

形：`(整数类型)&<调用表达式的成员访问>`，例如 `(unsigned long)&X::GetInstance()->m_fontcolor.Color`。
Hex-Rays 原意是该成员的值（`LOBYTE(...)` 前缀也是截字节线索），不是函数地址。通用规则：

1. `&` 的右操作数是「`Cls::Call()`/`Call()` 之后紧跟 `->`/`.` 的成员访问」⇒ 去掉 `&`；
2. 外层整数 cast 保留（此时 cast 作用于成员值，而不是指针）；
3. 普通 `&global`、或 `&...->member` 用来赋指针（如 `Actor.cpp:1971`）不动。

实现（`stage5_fixup.py`，接在 `_fix_line_pmf_int_cast` 之后）：

- `_ADDR_OF_MEMBER_CALL_CAST_RE`：`(INT)&` + `Cls::Call()/Call()` + `->/.` ⇒ `(INT)`；
- `_ADDR_OF_MEMBER_CALL_BARE_RE`：`=/(/,` 后的裸 `&` 同形 ⇒ 去 `&`；
- 不改名字、不改单元名，纯按形判定。

## 4. 读数（同窗口两态）

| 时点 | census | 单元 | ok | own-fail | sum_errors | PAL3.cpp | GetInstanc |
|---|---|---|---|---|---|---|---|
| 改前 `/tmp/p342_A.json` | 2026-12-03T07:56:26 | 229 | 182 | 47 | 451 | 28 | 2 |
| 改后 `data/status/probe_census.json` | 2026-12-03T08:44:46 | 229 | 182 | 47 | **431** | **22** | **0** |

- PAL3.cpp 消失 6 条（L699）：C2039/C2065×2/C2146/C2227/C2228；**新增 0 条**。
- 全树扫描：`(unsigned long)&X::Call()->` 形 **0** 条；裸 `&X::Call()->member` 只剩 `Actor.cpp:1971`（赋 `gbColorQuad *`，取址语义正确，保留）。
- `check_annotations`：`0 new errors + 19 frozen(advisory), 110 warnings — PASS`。
- 单测：`test_pmf_cast.py` **10 passed**（新增 3 条）；`test_c2440_batch5.py` 7 passed；`test_c2440_batch3.py` 4 passed。
- `probe all`（08:52–08:56，锁内）：`S2 cpp 182/229 ok, own-fail 47`；`rc=1` 来自 regression_detector 对旧 baseline，逐单元对照见 §5。

## 5. 回归告警归因（codegen 退出 1）

`regression_detector` 用的是旧 baseline，报「净增码 C2094/C2102/C2107/C2110」等；逐单元对照 08:44 与 07:56 两代 census：

| 单元 | 07:56 | 该卡最终 09:07 | 归属 |
|---|---|---|---|
| SaleUI.cpp | 34 | 34 | 同（C2107/C2102/C2110 为既有码，非本卡引入） |
| PalScript.cpp | 24 | 24 | 同（C2039 为 ProcessKeyboard_2，既有） |
| CCBStage.cpp | 14 | 14 | 同 |
| RoleSystem.cpp | 26 | 26 | 同（C2094 label 为既有） |
| PtrArray.cpp | 0 | 2 | #342 B 态（`unsigned long[5]`→`int*`，L527/533），非本卡 |
| CCBUIPanel.cpp | 6 | 0 | 他卡收益（#343 全局改名等），非本卡 |
| Actor.cpp | 11 | 1 | 他卡收益（同上），非本卡 |

**差额账**：`sum 451→431 = 本卡 −6（PAL3.cpp L699）+ 他卡 −16（CCBUIPanel −6、Actor −10）+ #342 +2（PtrArray）`。

⇒ 本卡净效应 = `PAL3.cpp −6、新增 0`；相对上一代 census 有 `+2` 但归 #342，本卡无新引入错误；退出 1 来自旧 baseline 与在途未提交改动（#338/#342/#343 等）的差异。

## 6. 剩余风险

- 该规则按「调用结果成员访问」的形匹配；若某处 `&Call()->member` 确为取址意图，会被误去 `&`。当前全树该形只剩 1 处（Actor.cpp:1971，未命中），扫 0 残留。
- `codegen all` 退出 1 不等于本卡回归：两代 census 逐单元对比为证据；baseline 刷新需 lead 裁决。

## 7. 复现

```bash
cd /home/peng/workspace/PAL3Decomp
grep -c "GetInstanc" data/status/probe_census.json
python3 - <<'PY'
import json
s=json.load(open('data/status/probe_census.json'))['s2']
pal=[r for r in s['results'] if r['unit'].endswith('GameBase/PAL3.cpp')][0]
print(len(pal.get('errors') or []))
PY
cd pipeline/gen && python3 -m pytest test_pmf_cast.py -q
```

## 7. 第二次返工：cast 也必须删净（2026-12-03 09:0x）

- 第一次落地后生成行仍是 `LOBYTE(v9) = (unsigned long)gbBinkVideo::GetInstance()->m_fontcolor.Color;`——`&` 已去但整数 cast 仍在：cast 是 `_fix_line_dword_slots` 先按「LOBYTE 槽 + 指针型 RHS」补的，我的 `_ADDR_OF_MEMBER_CALL_CAST_RE` 当时只认「cast 后有 `&`」的形，接不住「无 &」的形。
- 修：`_ADDR_OF_MEMBER_CALL_CAST_RE` 的 `\s*&\s*` 改为 `\s*(?:&\s*)?`；新增单测 `test_cast_without_ampersand_before_member_call_is_stripped`，`test_pmf_cast.py` **11 passed**。
- 全库受影响站点（cast+调用成员访问）共 4 处：`PAL3.cpp:699`、`Actor.cpp:2314/2315`（`m_fontcolor.Color`/`m_rect.right`）、`CCBUIPanel.cpp:2270`；成员均为 DWORD/LONG，删恒等 cast 字节中性。
- 重生成读数：`codegen all` 内部 probe `2026-12-03T09:07:25` = **229 / ok182 / fail47 / sum431**（与改前同）；`PAL3.cpp:699` 现为 `LOBYTE(v9) = gbBinkVideo::GetInstance()->m_fontcolor.Color;`（与 Hex-Rays 原文同形）；`check` PASS。
- 文件 sha256：`stage5_fixup.py a9227e42…`、`test_pmf_cast.py 63a855c5…`、本 doc 见末次提交。
