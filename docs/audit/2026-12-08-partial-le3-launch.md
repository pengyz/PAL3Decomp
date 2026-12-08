# partial≤3 diff 函数：注解修正冲 L1（#565）

日期：2026-12-08
基线：`match` 2026-12-08T07:19（当前树）`L1=400 / partial=1920`；卡面 `341` 为旧基线。
目标：前 10 个 `diff≤3` 函数逐条归因；有 A 级证据且不破坏调用点的条目落地。
结论：落 **3 条**，`L1 400→403`、`partial 1920→1917`；`L1+sem 430→430`（3 条原为 semantic match，翻成纯 L1 后语义探针少 3，不是语义退化）。

## 1. 前 10 个函数与指令差异

原始指令来自 `data/status/_disasm_cache.txt`，编译指令来自 `/tmp/pal3_probe/*.obj`（同一次 match 产物），偏移为函数内字节偏移。

| # | 单元/函数 | VA | 现归属 | n_diff | off | 原始（归一化） | 当前编译（归一化） | 判定 | 动作 |
|---|---|---|---|---:|---|---|---|---|---|
| 1 | Combat/CCBStageScene::SaveRolePos | 0x00511c90 | CCBStageScene.json | 1 | 0 | `jmp 0x511ca0` | `jmp 0x511c90` | 尾部 jmp 目标差（rel32） | 保留，非注解可修 |
| 2 | Effect/C2DSpark::CreateTrack | 0x004d5f20 | C2DSpark.json | 1 | 21 | `ret 4` | `ret 8` | 尾部 `ny` 未使用，真值仅 1 栈参 | 保留，调用点固定传 2，删参会 C2660 |
| 3 | Effect/CEffect::SetRenderParam | 0x004bb190 | CEffect.json | 1 | 51 | `jl 0x4bb1d7`（7c） | `jb 0x4bb1d7`（72） | 有符号/无符号比较 | 保留，属表达式类型，非签名注解 |
| 4 | GameBase/Config::FormatSectionPath | 0x0042fdc0 | Config.json | 1 | 25 | `ret 4` | `ret 8` | 第二参未用，真值仅 1 栈参 | 保留，3 处调用点固定传 2 |
| 5 | GameBase/Config::ReadINIInt | 0x0042fda0 | Config.json | 1 | 17 | `ret` | `ret 8` | 只用 ecx，真值 0 栈参 | 保留，3 处调用点固定传 2 |
| 6 | Misc/Array::Copy | 0x00411240 | Array.json | 1 | 11 | `mov ecx,[esp+8]` | `mov ecx,[esp+4]` | 真值 cdecl 两参；注解仅 1 参 | 保留，调用点固定传 1 |
| 7 | Misc/CCBUICtrl::CreateButtons | 0x0051b670 | CCBUICtrl.json | 1 | 28 | `ret 4` | `ret 8` | 尾部 `char pData` 从未使用 | **已修**：删 pData |
| 8 | Misc/CCBUICtrl::FormatCombatBuffer | 0x004e53e0 | CCBUICtrl.json | 1 | 43 | `ret` | `ret 8` | 体不读 ecx，真值 cdecl 无 this | **已修**：cc=cdecl+static |
| 9 | Misc/CCBUICtrl::SendWindowMessage | 0x004e53c0 | CCBUICtrl.json | 1 | 20 | `ret` | `ret 8` | 体不读 ecx，真值 cdecl 无 this | **已修**：cc=cdecl+static |
| 10 | Misc/RoleCameraCtrl::OnMessage | 0x00450c60 | RoleCameraCtrl.json | 1 | 12 | `mov [ecx+0x108],0` | `mov [ecx+5],0` | `this[3].m_childs` 受类尺寸影响，写点错位 | 保留，需类布局裁决 |

### 1.1 逐条原始片段（每条 2 行）

```
#1 SaveRolePos 511c90
  511c90: e9 0b 00 00 00    jmp 0x511ca0
  511c95: 90                nop
#2 CreateTrack 4d5f20
  4d5f34: c2 04 00          ret 4
  4d5f37: 90                nop
#3 SetRenderParam 4bb190
  4bb1ee: 7c e7             jl 0x4bb1d7
  4bb1f0: 5f                pop edi
#4 FormatSectionPath 42fdc0
  42fdd5: 83 c4 10          add esp,0x10
  42fdd8: c2 04 00          ret 4
#5 ReadINIInt 42fda0
  42fdb0: 5f                pop edi
  42fdb1: c3                ret
#6 Array::Copy 411240
  411248: 8b 4c 24 08       mov ecx,[esp+8]
  41124c: 8b 11             mov edx,[ecx]
#7 CreateButtons 51b670
  51b68a: 5e                pop esi
  51b68b: c2 04 00          ret 4
#8 FormatCombatBuffer 4e53e0
  4e53f4: 8b 4c 24 10       mov ecx,[esp+0x10]
  4e540b: c3                ret
#9 SendWindowMessage 4e53c0
  4e53d4: c3                ret
  4e53d5: 90                nop
#10 RoleCameraCtrl 450c60
  450c6b: c7 81 08 01 00 00 00 00 00  mov dword [ecx+0x108],0
  450c75: 8b 54 24 0c       mov edx,[esp+0xc]
```

## 2. 三条落地的 A 级证据

### 2.1 SendWindowMessage `0x004E53C0`
原始体：
```
4e53c0: 8b 44 24 08    mov eax,[esp+8]     ; lParam
4e53c4: 8b 4c 24 04    mov ecx,[esp+4]     ; hWnd
...
4e53d4: c3             ret                 ; 0 栈参清理
```
不读 `ecx`，实参从 `[esp+4]/[esp+8]` 取 → `__cdecl` + `static`（无隐式 this）。旧注解 `thiscall` 产 `ret 8`。
修改：`sig_model.cc: thiscall→cdecl`，`flags:["static"]`；`name_note` 记录 20261123 thiscall 裁决与体证据冲突。

### 2.2 FormatCombatBuffer `0x004E53E0`
原始体：
```
4e53e0: 8b 44 24 08    mov eax,[esp+8]
4e53ef: e8 8e dc 06 00 call 0x553082      ; sprintf
4e53f4: 8b 4c 24 10    mov ecx,[esp+0x10]
4e540b: c3             ret
```
同样不读 `ecx`、`ret` 0 → `__cdecl` + `static`。

### 2.3 CreateButtons `0x0051B670`
原始体：
```
51b670: 56             push esi
51b671: 8b f1          mov esi,ecx
51b678: f6 44 24 08 01 test byte [esp+8],1
...
51b68b: c2 04 00       ret 4
```
`[esp+8]` 是唯一栈参（push esi 后），`pData` 未引用；删第二参。

## 3. 窗口四步与读数

| 步骤 | 命令 | RC | 关键读数 |
|---|---|---|---|
| apply→export | `python3 tools/run_apply_export_idalib.py` | 0 | `ida_structs.json` 07:49:06；960 structs/67 enums |
| codegen | `python3 pipeline/cli.py codegen all` | **1** | 本卡 `CCBUICtrl.cpp` ok；RC1 来自全局 `s1:_ns_udts.h` 18→27（C2501/C2146，`_BYTE`/`raw`）与既有单元，非本卡 |
| probe | `python3 pipeline/probe_compile.py s2` | 0 | `2026-12-08T07:56:50` 229 / ok **209** / fail_own 20 / sum **70**（开工 06:57:46 同 209/20/70） |
| match | `python3 pipeline/cli.py match` | 0 | `L1 400→403`、`partial 1920→1917`、`L1+sem 430→430`、matched 2528/2702 不变 |

check（落地后）：`0 new errors + 17 frozen(advisory), 51 warnings — PASS`。

## 4. 翻 L1 的核对

| 函数 | before n_diff | after |
|---|---:|---|
| CCBUICtrl::SendWindowMessage | 1 | 不在 partial 列表（L1） |
| CCBUICtrl::FormatCombatBuffer | 1 | 不在 partial 列表（L1） |
| CCBUICtrl::CreateButtons | 1 | 不在 partial 列表（L1） |

其余 7 条在落地后仍为 partial，未用无效修改凑数。

## 5. 回退与边界

- 无回退：3 条均使目标函数从 partial 消失；`check` 无新增。
- `semantic_match` 30→27：这 3 条原先带 semantic 标记，翻成 L1 后语义探针不再计入；`L1+sem` 保持 430，不能读成语义退化。
- 写域：本卡只改 `data/annotations/structs/CCBUICtrl.json` 与本 doc；`data/status/`、`pipeline/` 未改。共享树其他 `M` 文件为并行卡在途，未替其回滚。
- 未覆盖面：其余 42 个 `diff≤3` 函数未改；`binary_size`/类布局类（#10）另卡处理。
