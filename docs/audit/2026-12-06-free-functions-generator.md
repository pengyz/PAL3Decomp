# free_functions 生成器侧 17 条：分族、两条通用规则与交接（#494）

## 0. 结论（按 lead 改判：17→15）

`free_functions.cpp` 17 错 → **11 错**（净 −6），census `229 / ok 195 / fail_own 34 / sum 114`，`ok→fail=0`，`check 0 new + 17 frozen, 44 warnings — PASS`。

落地两条通用规则 + 一处 include 修正：

1. **地址取 cast 临时量**（`stage5_fixup._fix_c494_addr_of_ptr_cast`，env `PAL3_DISABLE_494_FAM`）：`&(T *)NAME` → `&NAME`。覆盖 C2102×3。
2. **`X::` 引用缺 include**（`emit_cpp.generate_free_funcs`，env `PAL3_DISABLE_494_INC`）：类名不区分大小写，只要 `pal3/src` 下有该头就 include。覆盖 `scAsmDecoder`×3（C2065/C2059/C2653）。
3. 规则 2 的补充（`_fix_c494_voidpp_assign`）：`void **V` 声明 + `V=(void *)X` → `(void **)X`；本次实测**未命中**（stage5 看到的函数文本不含局部声明、且按用法兜底仍被后置 lvar 覆盖），保留但记 0 收益。

## 1. 17 条分族（改前，`generated_at 06:05`，census `229/195/34/120`）

| 族 | 条数 | 代表行（改前行号） | 命中函数 | 责任层 |
|---|---|---|---|---|
| A 地址取 cast 临时量 | 3 | 6406/6419/6435 `(char *)&(int *)dword_A01B20 + 1` | SetUIPushButtonMenuRect 等 | 生成端·已修 |
| B 小写类 `X::` 缺 include | 3 | 1842 `((scAsmDecoder *)v15)->scAsmDecoder::Execute(0,1)` | 某控制流函数 | 生成端·已修 |
| C 幻影类限定调用（注解无此类） | 4 | 1774 `((VFileSystem *)&g_RoleSystemInstance)->VFileSystem::_auto_4221d0(...)`、5126 `int UISystem::Destroy(int)` | — | 数据/头文件缺口·未修 |
| D 合成锚名未声明 | 4 | 7068 `nearby_5359B0(fVal)`、7343 `atexit(SingletonThunk_00539530)`、9258 `crt_sub_00541490(...)`、9324 `SetWindowsHookExA(13, fn, ...)` | — | plan/命名层·未修 |
| E 调用约定不一致 | 1 | 9183 `void PAL3_LoadUICursor(int self)` vs 头 `void __fastcall ...` | PAL3_LoadUICursor | 生成端·未修（见 §3） |
| F 类型转换族 | 2 | 1558 `v15=(void *)(g_pScriptObjArray)`（v15 为 `void **`）、9366 `(PAL3 *)g_CurrentTime`（double） | NPCAnimUpdate / WinMain | 生成端·未修（E 之外） |

## 2. 两态（同树、同窗口）

| 状态 | codegen 时刻 | census | free_functions | sum | ok |
|---|---|---|---|---|---|
| OFF（`PAL3_DISABLE_494_FAM=1 PAL3_DISABLE_494_INC=1`） | 06:05:37 | 06:05 代 | 17 | 120 | 195 |
| ON（默认） | 06:10:15 / 06:33:54 | 06:38 代 | **11** | **114** | 195 |

`ok→fail=0`：两态 ok 单元集完全一致（229/195 不变）。`check` 两态均 `0 new + 17 frozen PASS`。

## 3. 剩余 6 条交接（不在本卡写域）

- **C 族 4 条**：`VFileSystem`/`UISystem` 在注解/Ida structs 中不存在；`include/pal3/gen/{VFileSystem,UISystem}.h` 是「C2143 shim」，却指向不存在的 `pal3/src/{Misc,UI}/<Cls>.h`。根因在 **`emit_headers.py:4667` 的 shim 发射**（未判断 canonical 是否存在），交接给 **头文件发射卡**（拆骨）。
- **D 族 4 条**：`nearby_5359B0`/`SingletonThunk_00539530`/`crt_sub_00541490`/`fn` 是 plan 锚名/合成名，未在 globals/decl 面声明；交接 **plan/命名层**（拆骨）。
- **E 族 1 条**：头里 `__fastcall`、定义默认 `__cdecl`；属自由函数定义发射的 cc 同步，交接 **emit_cpp/free-func 层**（本卡写域可做但本次未做，见 §4）。
- **F 族 2 条**：`v15` 的 `void**` 与 `(PAL3*)double` 是 decomp 类型丢失；需按用法/声明面规则，交接后续生成端卡。

## 4. 复现命令

```bash
cd /home/peng/workspace/PAL3Decomp
# OFF
PAL3_DISABLE_494_FAM=1 PAL3_DISABLE_494_INC=1 python3 pipeline/cli.py codegen all
# ON
python3 pipeline/cli.py codegen all
python3 -m pipeline.check_annotations 2>&1 | tail -1
python3 - <<'EOF'
import json
d=json.load(open('data/status/probe_census.json'))['s2']
u=[x for x in d['results'] if 'free_functions' in x['unit']][0]
print(d['total'], d['ok'], d['fail_own'], sum(len(x['errors']) for x in d['results']), u['unit'], len(u['errors']))
EOF
```

## 5. 边界

- 只改 `pipeline/gen/stages/stage5_fixup.py`、`pipeline/gen/stages/emit_cpp.py`、新增 `tests/test_free_functions_family.py`（5 passed）、本 doc；`data/annotations/**` 零改动。
- 规则无符号名特判：address-of 规则按 `&(`+类型`*`+标识符`)` 形；include 规则按「类名有头文件」判据。
- 幻影类占位机制试过并**默认关闭**（`PAL3_ENABLE_494_PHANTOM`）：会把 gb* SDK 类误当幻影 → 28 条 C2011 重定义，已回退。
