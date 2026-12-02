# varargs 收尾补证：11 条发射原文与计数命令

> 卡：#282（单文件 doc，替代 #279）。代码/测试对齐 `8aebcd1d2`。
> 口径：PAL3.exe 生成树 + `data/annotations`，所有读数 2026-12-02 02:41 现场重跑。

## 0. 结论

`varargs=true` 在注解里共 **11 条 = structs 7 + functions 4**，**11 条全部发射出 `...`**；发射由两通道驱动：`sm_text()`（签名级，含类方法）+ 生成后行级兜底（`_amend_varargs_in_lines` / `free_functions.h` 名字表）。#280 已覆盖 `recover_extern_decls` 与行级兜底两处边界（7 单测）。

## 1. 计数命令（`functions.json` 是扁平 `addr→entry`）

```python
import json, glob
n = 0
for p in glob.glob('data/annotations/structs/*.json'):
    for k, v in (json.load(open(p)).get('methods') or {}).items():
        if (v.get('sig_model') or {}).get('varargs'):
            n += 1
            print(p.split('/')[-1], k, v.get('name'))
print('structs', n)

f = json.load(open('data/annotations/functions.json'))
nf = sum(1 for v in f.values() if (v.get('sig_model') or {}).get('varargs'))
print('functions', nf, 'total', n + nf)
```

实跑：

```
Logger.json 0x0053cef0 FormatException
PAL3.json 0x004070a0 ReadRegistryValue
PAL3.json 0x00437e60 WriteRegistryValue
PAL3.json 0x0044e2b0 WriteRegistryDword
PAL3.json 0x00456590 WriteRegistryKey
PAL3.json 0x004b2840 WriteRegistry
PAL3.json 0x0052f570 WriteRegistryDwordEx
structs 7
functions 4 total 11
```

> 注意：`functions.json` 顶层没有 `functions` 子键，必须 `for k,v in json.load(...).items()` 遍历；用 `d.get('functions')` 会恒得 0。

## 2. 11 条发射原文

### 2.1 free_functions.h（4 条）

```
121: bool Initialize_8190(CHAR *lpSubKey, DWORD dwDisposition, ...);
138: FILE * LogMessage(char *Format, ...);
202: void UIDestorySystem(...);
203: void UIInitSystem(...);
```

### 2.2 类头（7 条）

```
Logger.h:34   char * FormatException(char *msg, ...);  // 0x0053cef0
PAL3.h:94     static bool ReadRegistryValue(CHAR *lpSubKey, DWORD dwDisposition, ...); // 0x004070a0
PAL3.h:108    static bool WriteRegistryValue(CHAR *lpSubKey, DWORD dwDisposition, ...); // 0x00437e60
PAL3.h:109    static bool WriteRegistryDword(CHAR *lpSubKey, DWORD dwDisposition, ...); // 0x0044e2b0
PAL3.h:112    static bool WriteRegistryKey(CHAR *lpSubKey, DWORD dwDisposition, ...); // 0x00456590
PAL3.h:118    static bool WriteRegistry(CHAR *lpSubKey, DWORD dwDisposition, ...); // 0x004b2840
PAL3.h:127    static bool WriteRegistryDwordEx(CHAR *lpSubKey, DWORD dwDisposition, ...); // 0x0052f570
```

说明：`Logger::FormatException` 的 `...` 由注解 `sig_model.varargs=true` 经 `sm_text()` 发射；PAL3 六条来自 decomp 自带签名（不是补丁伪造），两条通道结果一致，正好互为对照。

## 3. 两处边界（#280 已覆盖，7 passed）

```
$ python3 -m pytest -q tests/test_varargs_followup.py -k varargs
.......                                                                  [100%]
7 passed in 0.06s
```

- `recover_extern_decls` 的 `_va_names` 路径：tmp 目录端到端——造 `functions.json` + 裸调用 `foo(char *p)`，断言生成头出现 `foo(char *p, ...);`（修前因 `_decl()` 以 `;` 结尾、判据 `endswith(')')` 永假而是死代码）。
- `_amend_varargs_in_lines` 三边界：行尾 `// 注释` 在 `)` 之后、`(void)` 形态、普通行不变。

## 4. 边界

- 只写本 doc；未改 `data/annotations/`、未跑 codegen/probe/match。
- 不新增名字/地址硬编码表；本卡仅补证。
