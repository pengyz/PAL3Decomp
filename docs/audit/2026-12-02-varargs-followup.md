# varargs 收尾：#270 三处发射点的验证与单测

任务 #280。窄写域：`tests/`、`recover_extern_decls.py`、`emit_headers.py`、本 doc。

## 1. 复核：11 条 varargs 现在 11/11 带 `...`

计数命令（`functions.json` 是**扁平 dict**，键直接是 VA，没有 `functions` 子键——上一版 doc 写成 `d.get('functions')` 恒空，已修正）：

```python
import json, glob
rows = []
for f in glob.glob('data/annotations/structs/*.json'):
    d = json.load(open(f))
    for a, m in d.get('methods', {}).items():
        if isinstance(m, dict) and (m.get('sig_model') or {}).get('varargs'):
            rows.append((d['name'], a, m.get('name')))
d = json.load(open('data/annotations/functions.json'))
fn = [(a, v.get('name')) for a, v in d.items()
      if isinstance(v, dict) and (v.get('sig_model') or {}).get('varargs')]
print('structs', len(rows), 'functions', len(fn), 'total', len(rows) + len(fn))
```

实测：`structs 7 functions 4 total 11`。

发射原文（`grep -n` 实读）：

```
pal3/src/GameBase/Logger.h:34:    char * FormatException(char *msg, ...);  // 0x0053cef0
pal3/src/GameBase/PAL3.h:94:    static bool ReadRegistryValue(CHAR *lpSubKey, DWORD dwDisposition, ...); // 0x004070a0
pal3/src/GameBase/PAL3.h:108:    static bool WriteRegistryValue(CHAR *lpSubKey, DWORD dwDisposition, ...); // 0x00437e60
pal3/src/GameBase/PAL3.h:109:    static bool WriteRegistryDword(CHAR *lpSubKey, DWORD dwDisposition, ...); // 0x0044e2b0
pal3/src/GameBase/PAL3.h:112:    static bool WriteRegistryKey(CHAR *lpSubKey, DWORD dwDisposition, ...); // 0x00456590
pal3/src/GameBase/PAL3.h:118:    static bool WriteRegistry(CHAR *lpSubKey, DWORD dwDisposition, ...); // 0x004b2840
pal3/src/GameBase/PAL3.h:127:    static bool WriteRegistryDwordEx(CHAR *lpSubKey, DWORD dwDisposition, ...); // 0x0052f570
pal3/src/free_functions.h:121: bool Initialize_8190(CHAR *lpSubKey, DWORD dwDisposition, ...);
pal3/src/free_functions.h:138: FILE * LogMessage(char *Format, ...);
pal3/src/free_functions.h:202: void UIDestorySystem(...);
pal3/src/free_functions.h:203: void UIInitSystem(...);
```

⇒ 类头（7）+ 自由函数（4）共 11/11 全部带 `...`，「类头行级兜底」「PAL3.h 样本」「自由函数发射」三点均已实证。

## 2. 发现并修掉的真 bug：`recover_extern_decls` 的 varargs 分支此前是死代码

原 `run_recover_extern_decls()` 里：
```python
_d = _decl(n, by_name[n])          # 形如 'extern void __cdecl foo(char *fmt);'
if n in _va_names and _d.endswith(')'):
```
`_decl()` 产出以 `;` 结尾，`_d.endswith(')')` **永远为假** ⇒ 这条分支从未命中，回收的裸声明从未补过 `...`（#270 的「未验证」实为「未生效」）。

修法：抽出纯函数 `_with_varargs(decl, name, va_names)`（保留尾分号；`(void)`/`()` → `(...)`；其余 `p, ...)`），`run_recover_extern_decls()` 改一行调用它。

## 3. 单测

新增 `tests/test_varargs_followup.py` **7 条**：
- `_with_varargs`：普通形补 `..., ...`；`(void)`→`(...)`；`()`→`(...)`；名字不在表/空表不变（3 条）。
- `run_recover_extern_decls(va_names=...)` 端到端：`tmp` 目录造 `functions.json` + 裸调用 `foo(1)` + 空 HDR，注入 `va_names={'foo'}`，断言生成的 `free_functions.h` 里有 `foo(char *, ...);`（1 条，覆盖 `_va_names` 真实调用路径）。
- `_amend_varargs_in_lines(lines, va_set=...)`：行尾注释在 `)` 之后（`char * FormatException(char *msg); // 0x0053cef0`）；`(void)` 形态；非 varargs 址不变（3 条，前两条是本卡 checklist 要求的边界）。

```
$ python3 -m pytest -q tests/test_varargs_followup.py -k varargs
.......                                                                  [100%]
7 passed in 0.08s
```
（仓库级 `pytest -q -k varargs` 会被 6 个与本卡无关的收集错误打断：`pipeline/ida/test_lvar_apply.py`、`pipeline/ida/test_settype_thiscall.py`、`tests/test_crt_sub_unskip.py`、`tests/test_skip_reason_schema.py`、`tools/test_scan_misattribution.py`、`tools/test_t1b.py`；本卡只对 `tests/test_varargs_followup.py` 负责，未动这些文件。）

## 4. 门禁与边界

- `python3 pipeline/check_annotations.py` 尾行：`0 new errors + 22 frozen(advisory), 114 warnings — PASS`。
  （113→114 是并发卡 `#273/#278` 期间注解状态变化；本卡没有改 `data/annotations/`，`git status` 里 annotations 的改动都属于他卡。）
- 未新增名字/地址硬编码表；没有跑 codegen（本卡不改发射结果，只把死代码分支接上并补测）。
- 已知边界：`recover_extern_decls` 的 varargs 分支现在有单测，但当前生成树里没有「被回收且名字在 varargs 表」的样本，属于「单测覆盖、生产未命中」。
