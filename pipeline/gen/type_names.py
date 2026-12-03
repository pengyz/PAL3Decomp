"""IDA 内建整数类型名 ↔ 标准 C 拼写的**唯一映射点**（#364）。

为什么需要它
------------
Hex-Rays/IDA 类型库里 `__int8/__int16/__int32` 与 `char/short/int` 是**同宽不同名**。
VC6 把 `unsigned __int16 *` 与 `unsigned short *` 当不同类型，实参/形参因此报
C2664——这是**拼写**不一致，不是数据模型不一致。

历史状态是：同一套映射分散在 `emit_headers.TYPE_REMAP`（只覆盖成员声明，且映射成
BYTE/UINT/WORD）、各 stage 的局部替换、`sig_resolve` 的宽度表里，彼此并不一致。
本模块把「生成文本里的整数类型拼写」收敛到一处，供 stage5 函数体、free_functions.h
声明、类头写盘三处共用；`emit_headers` 的 `TYPE_REMAP` 改为从这里别名导入。

映射规则
--------
- `__int8 → char`、`__int16 → short`、`__int32 → int`；
- 带 `signed`/`unsigned` 前缀时保留前缀（`unsigned __int8 → unsigned char`）；
- `__int64` **不动**：无同宽标准类型可替代，改了会引入新的 ABI 问题。
"""

import re

# body(函数体/声明/头) 内允许的替换：词边界 + 可选符号前缀。
BODY_REPLACEMENTS = (
    (re.compile(r'\bunsigned __int8\b'), 'unsigned char'),
    (re.compile(r'\bsigned __int8\b'), 'signed char'),
    (re.compile(r'\b__int8\b'), 'char'),
    (re.compile(r'\bunsigned __int16\b'), 'unsigned short'),
    (re.compile(r'\bsigned __int16\b'), 'signed short'),
    (re.compile(r'\b__int16\b'), 'short'),
    (re.compile(r'\bunsigned __int32\b'), 'unsigned int'),
    (re.compile(r'\bsigned __int32\b'), 'signed int'),
    (re.compile(r'\b__int32\b'), 'int'),
)

# 成员/参数声明用的短名映射（与原 emit_headers.TYPE_REMAP 同值，保持向后兼容）。
HEADER_REMAP = {
    '__int8': 'BYTE',
    'unsigned __int8': 'BYTE',
    '__int16': 'WORD',
    'unsigned __int16': 'WORD',
    '__int32': 'int',
    'unsigned __int32': 'unsigned int',
}


def normalize_ida_int_types(text):
    """把 IDA 内建整数名替换为标准 C 拼写（幂等；`__int64` 不动）。"""
    if not text:
        return text
    out = str(text)
    for rx, repl in BODY_REPLACEMENTS:
        out = rx.sub(repl, out)
    return out


def has_ida_int_type(text):
    """文本里是否残留 `__int8/16/32`（用于 lint / 单测断言）。"""
    return bool(re.search(r'\b(?:unsigned |signed )?__int(?:8|16|32)\b', str(text)))
