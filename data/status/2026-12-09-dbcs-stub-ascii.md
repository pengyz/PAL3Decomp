# #596 `_virtual_stubs.cpp` DBCS 毒行修复

## 1. 原因

`pipeline/gen/stages/emit_cpp.py::_emit_virtual_stubs` 把中文注释写进生成产物：

```python
out.append('... // [#587] 空桩：c 类有声明无定义')
f.write('// [#587] 自动生成：unresolved 中 c 类虚函数空桩\n')
```

产物按 UTF-8 写出，MSVC6 以 DBCS 读取时把中文尾字节当成行内码点，`check` 判 1 条 new（DBCS 毒行）。

## 2. 修复（仅 emit_cpp.py，2 行）

- 桩体注释 → `// [#587] empty stub: declared but not defined`
- 文件头注释 → `// [#587] auto-generated: empty stubs for unresolved virtual methods`

`grep -nP '[\x{4e00}-\x{9fff}]' pal3/src/_virtual_stubs.cpp` = **0**；`grep -c 'empty stub'` = 60（60 条桩）。

## 3. 验证（原文）

```
$ python3 pipeline/cli.py codegen all --skip-probe   # CG=0
$ python3 pipeline/check_annotations.py              # CK=0
0 new errors + 17 frozen(advisory), 58 warnings — PASS
```

幂等（两次 codegen，排除 `_manifest.json`）：

```
TREE1 d07a54c016dc7b8191b64f9013352b5917cdb996d99a475a21f63a6cdf6efb66
TREE2 d07a54c016dc7b8191b64f9013352b5917cdb996d99a475a21f63a6cdf6efb66
```

## 4. 边界

- `git diff pipeline/gen/stages/emit_cpp.py` 显示 93 行插入：其中 91 行为 #587 在途的 `_emit_virtual_stubs` 本体（他卡未提交），本卡实际改动为 2 行注释字符串。
- 未改任何生成产物（重跑生成）、未改 annotations/asm。
