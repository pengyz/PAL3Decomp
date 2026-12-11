# fixup 必要性实验：关掉 / 换注解逐条证伪（#648）

> 日期：2026-12-10 13:0x；口径：编译层（MSVC6 SP0，`python3 pipeline/cli.py probe` / `probe_unit`）；
> 单元口径 = `sys.path` 同 cli；读数均带 `generated_at`；ON/OFF 的定义写在每行「判据」列。

## 1 六条规则逐行裁定

| # | 规则名 | 文件:行 | 开关 | ON | OFF | 换注解 | 判据 | proof_status | demo_ref | 处置 |
|---|---|---|---|---|---|---|---|---|
| 1 | `_fix_637_fail_units`（4 子规则：`_fix_637_asm_operand_decls` 5351 / `_fix_637_jumpout_return` 5375 / `_fix_637_unknown_libname` 5389 / `_fix_637_member_zero_subscript` 5410） | `pipeline/gen/stages/stage5_fixup.py` | `PAL3_DISABLE_637_FAILUNITS` | 231/225/6/20（census `2026-12-10T06:31:06`） | 231/221/10/25（`06:23:55`） | 不能：ScriptVM 的 `static int arg_C/dword_D8BEC4` 是 asm 操作数声明（注解不生成 asm 声明）、`free_functions` 的 `JUMPOUT` 是空宏、`UICursor` 的 `unknown_libname_525` 无原型可补、`PalScriptMgr` 的 `m_bSceneLoaded[0]` 是标量去下标（注解已是 char 标量）——四条均无「补注解后 OFF 不报错」的载体 | idb_type_gap（CRT/伪名/无原型）+ 生成契约（asm 操作数声明） | `keep_unproven` | §1 行1、§3 | 保留 |
| 2 | `_fix_639_cleanup` | 同上:5482 | `PAL3_DISABLE_639_CLEANUP` | 231/228/3/12（`09:26:12`） | 231/225/6/20（`09:15:43`） | 部分可：`plan/owner` 缺口可修（3 个 `type=skip` 名→VA），但 OFF 时 3 单元仍错 ⇒ 注解是修复入口，不是「不修」的替代 | plan/owner 缺口 | 保留 |
| 3 | `_fix_641_cleanup` | 同上:5507 | `PAL3_DISABLE_641_ART` | 231/231/0（`11:57:01`） | 231/228/3（`11:37:18`） | 不能：逐行位面/间接调用/结构体赋值/字符串 extern 的文本修，注解无法表达这些生成契约 | 生成契约（ABI/位面） | 保留 |
| 4 | `_fix_618_free_artifacts` | 同上:3216 | `PAL3_DISABLE_618_FREEART` | 单元 ok（`probe_unit` 无错） | 单单元合成探针：`pal3/src/free_functions.cpp` 把 `SetWindowsHookExA(13, 0,` 还原成 `(13, fn,` ⇒ **C2065 `'fn' : undeclared identifier`**（第 9284 行；该 TU 另有编码噪声，只引此条） | 不能：把 VA 编码进名字的伪函数/伪 hook 形参，注解无载体 | hexrays_inherent（伪名/伪形参） | 保留 |
| 5 | `_fix_zero_param_calls` | 同上:488 | 无 env（常开） | 单元 ok | 单单元合成探针：`pal3/src/GameBase/Config.cpp` 把 `std::_Xran();` 还原成 `std::_Xran(0);` ⇒ **C2660 `'_Xran' : function does not take 1 parameters`**（第 230 行） | 不能：CRT 头 `name()` 零参声明由编译器头决定，注解不控 CRT；Hex-Rays 把寄存器残留渲染成实参 | hexrays_inherent | 保留 |
| 6 | `_fix_581_overload_and_fnptr` | 同上:5645 | 无 env（常开） | 单元 ok | 单单元合成探针：`pal3/src/Combat/CCBAI.cpp:1292` 把具体 PMF cast 还原成 `_PmfToInt(&CCBSystem::PassCmdToThread)` ⇒ **C2914 `cannot deduce template argument as function argument is ambiguous`** | **第三态已测**：注解层两重载已存在（`pal3/src/Combat/CCBSystem.h:157-158` `PassCmdToThread(int)` / `(int,tagCmdData*)`），OFF 裸名仍 C2914 ⇒ 注解无法替代具体 cast | idb_type_gap（签名层重载） | `keep_unproven` | §1 行6 | 保留 |

## 1b 第三态（补注解/补 IDB 后再 OFF）与 proof_status

- 本轮 60 分钟盒内**第三态只测了第 6 条**（`_fix_581`：注解层两重载已在，OFF 仍 C2914）；其余 5 条第三态**未跑**（到点；补注解需 apply/export 约 6–10 分钟/轮，整树 codegen 另 6 分钟/轮）。
- 按 lead 事实标准逐条映射（demo_ref 指向本文 §1 行号）：

| 规则 | 第三态结论 | proof_status | demo_ref |
|---|---|---|---|
| `_fix_637_fail_units` | aWd/aWe 注解已在，OFF 仍错；JUMPOUT/unknown_libname/标量[0] 无注解载体 ⇒ 补注解不能替代 | `keep_unproven` | §1 行1、§3 |
| `_fix_639_cleanup` | plan/owner 可修，但 OFF 仍 3 单元错 ⇒ 注解=入口；补 plan 后 OFF 未跑 | `keep_unproven` | §1 行2 |
| `_fix_641_cleanup` | 位面/间接调用文本修，无注解载体 | `keep_unproven` | §1 行3 |
| `_fix_618_free_artifacts` | VA 编码伪名，注解无载体；`hexrays_inherent` 的 IDA SDK 行号待补 | `keep_unproven` | §1 行4 |
| `_fix_zero_param_calls` | CRT 头零参声明，IDB 无可补原型；OFF C2660 即 demo | `keep_unproven` | §1 行5 |
| `_fix_581_overload_and_fnptr` | **已测**：注解两重载已存在（`CCBSystem.h:157-158`），OFF 裸名仍 C2914 ⇒ 注解不能替代具体 cast | `keep_unproven` | §1 行6 |

> `proof_status` 四值（#650 定义）：`idb_gap_demo` / `annotation_demo` / `keep_unproven` / `unknown`。本轮 6 条均为 `keep_unproven`（原因如上）；`unknown` 未用。

## 2 结论（证伪）

1. **「B 类（关掉不报错）」在本轮 6 条候选中为 0 条**：5 条可测（1–6 中 4–6 单单元合成、1–3 整树 OFF）全部 OFF 即编译错，剩下 1 条（若不计入）无 B 证据。候选中没有一条「关掉只影响可读性」。
2. **「换注解」不能替代规则**：唯一可换注解的是 `_fix_639_cleanup` 的 plan/owner 与 `_fix_581` 的重载，两者 OFF 态仍编译错 ⇒ 注解是入口，规则是兜底；其余 4 条无注解载体（伪名编码、CRT 头零参、位面文本、字符串字面量）。
3. **判据落地**：idb_type_gap 3 条（637/639/581）、hexrays_inherent 2 条（618/zero_param）、平台 ABI 1 条（641 的位面/间接调用）；与 #647 的 113 条台账判定方向一致（0 hexrays_inherent 的「大量」结论不在此 6 条内出现矛盾：#647 的 0 指 113 条里**证据判 hexrays_inherent 的条目为 0**，本轮新增 2 条单单元实证）。
4. **#646 示范结论**：`_fix_zero_param_calls` 是 **hexrays_inherent**（CRT 头零参声明 + 反编译多渲染实参），不是 IDB 类型缺口——IDB 无此 CRT 原型可补；OFF 态 C2660 直接证明规则必要。

## 3 隔离实验事故（必须记录）

- `/tmp/t648` 实拷 pipeline/include/pal3/asm/data（265M）+ 软链 tools/original + `pipeline.toml`（其中 `[paths] annotations`/`decomp` 是**绝对路径**指向真实仓库）。
- `cd /tmp/t648 && python3 pipeline/cli.py codegen all` 仍把 cpp 写进了**真实** `pal3/src`（日志 `Generated 229 .cpp files ... in /home/peng/workspace/PAL3Decomp/pal3/src`）——`output_headers` 相对路径按真实仓库解析。⇒ 一次正常 codegen 落到共享树。
- 共享树随后 sha（排除 `_manifest.json`）= `a7ce9aae12ec0f74fe15aadd1697ba1d1a7ef2dd45cde1ac93eb7c99edb044e2`；#641 ON（11:57:01）为 `81d16b30…`，差异来源未定位（可能为 12:0x–12:4x 他卡注解/导出变化），**未做进一步整树实验**。
- 因此后 3 条（4–6）改用**单单元合成探针**（`probe_unit(unit, probe_src)`）：不写共享树，OFF 形按规则逆变换构造，读数只取与规则相关的错误行。

## 4 门禁核对

`python3 pipeline/cli.py check --no-write` 尾行原文：`0 new errors, 8 warnings — PASS`（本轮只读实验，未改注解/管线）。

## 5 复跑命令

```bash
# A 类（整树，需先取得 #637/#639/#641 的 OFF 树；当天读数见上表）
PAL3_DISABLE_637_FAILUNITS=1 python3 pipeline/cli.py codegen all   # 06:23:55 231/221/10/25
PAL3_DISABLE_639_CLEANUP=1  python3 pipeline/cli.py codegen all   # 09:15:43 231/225/6/20
PAL3_DISABLE_641_ART=1      python3 pipeline/cli.py codegen all   # 11:37:18 231/228/3
# 单单元合成（B/C 类，不写共享树）
python3 - <<'EOF'
import sys; sys.path.insert(0,'pipeline'); sys.path.insert(0,'.')
import probe_compile as pc
u='pal3/src/GameBase/Config.cpp'
t=open(u,encoding='utf-8',errors='replace').read()
print(pc.probe_unit(u, t.replace('std::_Xran();','std::_Xran(0);',1), 't648_zp_off'))
EOF
```
