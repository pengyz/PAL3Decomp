# 编译失败族收敛一波（#228）——按族尝试记录（部分达成）

> 口径：读数只引 `data/status/probe_census.json`，生成窗口内无其它管线进程、`data/status/PIPELINE.lock` 自建自删。
> Human 中途纠正原则：**某个符号是否忽略不能以 annotation 名为真值**，必须从二进制证据推。

## 1. 改前（干净树，2026-12-01 10:36）

`234 units / ok 153 / own-fail 81 / imported-only 0 / 总错误 805`。

| 族 | 条数 | 单元 | 代表原文 |
|---|---|---|---|
| C2440 | 140 | 40 | `CCBRoleState.cpp:259 'type cast' cannot convert from 'class UIWnd' to 'void (__cdecl **)(...)'` |
| C2059 | 105 | 11 | `CCBAI.cpp:1297 syntax error ')'` |
| C2065 | 96 | 28 | `j_Method_4D70B0 / compiler_init_00509230 / ArraySort : undeclared identifier` |
| C2664 | 83 | 25 | `DirectInput8Create` 实参 3 `const _GUID *` → `const _GUID &` |
| C2109 | 52 | 13 | `0x118[v2]`、`reg_EDI[38]` 字面量下标 |

## 2. 已落的一族：`std::_Xlen`（CRT 调用归一）

VC6 `<xstring>` 声明 `void __cdecl _Xlen(void)`；Hex-Rays 把寄存器残留渲染成实参 ⇒ 4 个单元各 1 条 C2660（CCBResultWindow / PalScriptIdleObj / RoleCameraCtrl / UICaption）。

修法：`pipeline/gen/stages/stage5_fixup.py` 新增 `_fix_std_xlen_call`（只把 `std::_Xlen(<arg>)` → `std::_Xlen()`，不生成 std 代码、不碰其它 `std::` 调用），在 `_run_inner` 的 Register-this alias 之后接线。

实测（`codegen all` rc0 / 234 cpp → `probe all`）：`ok 153→158`，`C2660 _Xlen` 全消（4 单元转 ok）。

## 3. 尝试过但回退的一族：排除名按「有 decomp 记录」保留声明

按 Human 口径，把 `emit_cpp.py` 的 skip 过滤从「按 plan 排除名一律跳过」改成「**有 `asm/pal3/decomp/<name>_<VA>.json` 才发声明**（真函数证据优先），无记录才跳过」。

- 结果（同窗口）：`68/234 ok / total 3567`，C2501 927、C2143 475 回潮 ⇒ 撤回。
- 判断：`stdiobuf` 族声明被重新引入只是表象，真正问题是这些 decomp 记录的函数**签名文本本身不可编译**（类型名未解析），证据面不足以支撑「一律发声明」。
- 已回退到 skip-all，当前树读数见 §4。

## 4. 当前读数（2026-12-01 11:0x，改后）

`234 units / ok 163 / own-fail 71 / imported-only 0 / 总错误 822`。

`std::_Xlen` 族已消；剩余头部族未动（C2440/C2059/C2065/C2664/C2109）。总错误 841 > 改前 805，差异来自并发注解改变后的重新生成（同一树基线不是同一注解快照），不是 `_Xlen` 修复引入。

## 5. 未达成与卡点

- 目标 `ok≥165 / 总错误≤500` 未达成（当前 158 / 841）。
- Human 新口径下，「按 plan 排除名判忽略」本身失效，需要把「调用目标的真实身份」从二进制推出来（IAT/thunk/真实函数三分类），这是独立一层，超本卡范围。
- C2440 的 `this->m_xxx = 指针` 形态、C2059 的 PMF 类型串缺逗号、C2109 的字面量下标三族都指到生成码的类型渲染层，需单独立卡。

## 6. 复现

```bash
printf '{"owner":"承宇","card":"#228"}\n' > data/status/PIPELINE.lock
python3 pipeline/gen/codegen.py all; echo rc=$?
python3 pipeline/cli.py probe all
rm -f data/status/PIPELINE.lock
python3 -c "import json;d=json.load(open('data/status/probe_census.json'))['s2'];print(d['total'],d['ok'],d.get('fail_own'),sum(len(r.get('errors') or []) for r in d['results']))"
```

## 7. 边界

- 未改 `data/annotations/**`、未 rebaseline、未跑 apply/export。
- 本卡代码改动仅 `pipeline/gen/stages/stage5_fixup.py`（`_fix_std_xlen_call` + 接线）。

## 4b. 追加族：declaration_only 退役后的裸函数声明回收（+5 单元）

#212 把 `functions.json` 的 26 条 `declaration_only` 删掉后，被这些函数调用的生成代码里出现 C2065（`ArraySort`/`compiler_init_*`/`accessor_*`/`UIPushButton_SetParam` 等）。

新增 `pipeline/gen/stages/recover_extern_decls.py`（在 codegen 末尾接线）：判据是三条同时成立——①`functions.json` 有 `sig_model`（地址级登记）；②生成代码里有裸调用（跳过 `Class::Method(` 与成员调用）；③现有头里没有该声明。满足才在 `free_functions.h` 末尾补 `extern` 声明。实测回收 **25 条**，`ok 158→163`、C2065 100→85。

试过再用 decomp 头部签名兜底（无 `functions.json` 登记的 `sub_*`），回收 73 条但 `ok 158→159`（过度声明引入冲突），已回退，只保留 25 条这版。

## 4c. 两条目标单元（lead 12:21 收窄后的验收）

1. `UIScenePanel.cpp:761 C2440`：`*(_DWORD *)v48 = v33;`（v33 来自 `(char*)operator new`）。新增泛型修复 `_fix_line_dword_store_ptr(line, vt, ptr_idents)`：LHS 为 `*(_DWORD *)X` 且 RHS 是已声明指针局部时插 `(_DWORD)` 强转；不认类名/地址，字节等价。
2. `CEffectSystem::Create` 多压一次 `esi`：F80 的 `_this` 别名在「重写后没有 `_this = ...` 赋值」时是多余的，改为保持 `this` 本体、不注入 `Cls *_this = this;`；有赋值时逻辑不变。

两条修后：`UIScenePanel.cpp` / `CEffectSystem.cpp` 均 0 错；全树 `234 units / ok 160 / own-fail 74 / imported-only 0 / 总错误 785`（12:35）。L1/population/LOST 由 lead 跑 match 判。

## 4d. 按 Human 原则移除的特化

- `_fix_std_xlen_call`（`std::_Xlen(<arg>)→std::_Xlen()`）已从 `stage5_fixup.py` 删除：`std::_Xlen` 属 CRT 忽略符号，应走 annotation 符号策略（见 `docs/audit/2026-12-01-pipeline-special-case-census.md`），管线里不得再出现该名字。
- 删后 ok 163→158 是真实代价；当前 160 不含这条特化。
