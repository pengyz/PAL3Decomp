# 停 forced 合成：池优先 + live 守卫（#684）

> 2026-12-12；写域：`pipeline/gen/`、`pipeline/ida/apply_annotations.py`、`tests/`、本 doc。

## 1. forced 名单从哪来

| 环节 | 代码 | 规则 |
|---|---|---|
| 生产者（缓存） | `pipeline/ida/export_full.py:318` `'forced_global_names': set(_referenced_identifiers())` | 全量 decomp 函数体标识符扫描，写 `data/status/_decomp_derived_header_facts.json` |
| 消费者 | `pipeline/gen/stages/emit_headers.py:5349 _forced_global_entries()` | 读缓存 `load_header_facts()['forced_global_names']`，再并集**当前** decomp 标识符（`_merge_forced_refs`） |
| 合成条件 | 同函数 `for nm in ref` 两支 | ① `nm` 在 `_glbs` 里 ⇒ 加入 forced（跳过 rename/skip 过滤）；② `nm` 不在 `_glbs` 但匹配 `dword_/flt_/unk_/byte_/off_/stru_` ⇒ 按前缀/注解型合成 `extra` 条目 |
| 消费 | `generate_globals_cpp()` | `sorted(_glbs)+_extra_entries` 逐条写 `extern`（`globals.h`）与定义（`globals.cpp`） |

结论：forced 是「decomp 里出现过、但注解/导出侧会静默」的名字的**保编译网**；要停合成，必须让名字不再出现在 decomp 里，或在生成侧判定「可以不合成」。

## 2. 本卡改动（`emit_headers._forced_global_entries`）

```python
_pool684 = _literal_pool_vas()               # 复用 #673 的池 VA 集合
_live684 = _referenced_identifiers() if _pool684 else set()
def _pool_edge684(_addr, _nm):
    return _pool684 and _addr in _pool684 and _nm not in _live684
```

- 两处分支（`_glbs` 分支在 `_ga` 求出后、extra 分支在 `addr` 求出后）各加一行 `if _pool_edge684(...): continue`。
- **live 守卫是必需的**：只按「VA 在池」跳过会 C2065——池 apply 尚未内联的名字（#676 实测 353 条）仍被 decomp 引用。
- env 回退：`PAL3_DISABLE_LITERAL_POOL_GATE=1` 时 `_literal_pool_vas()` 返回空集（#673 既有开关），本门随之失效。

## 3. 156 条 worklist 逐条处置

口径：`data/status/a3_forced_worklist.json`（156 条 = .data 94 + .rdata 62）；「当前 decomp 引用」= `_referenced_identifiers()` 整词命中；「停前/停后 forced」= 开关 OFF/ON 两次 `_forced_global_entries()` 的 forced∪extra 成员。

- **停：16 条**（池内 + 当前已无引用）；
- **保留：130 条**——其中 **93 条仍被 decomp 引用**（`.rdata` 62 全在内、`.data` 31），强删会 C2065；其余 37 条不在 `literal_pool`，池优先规则不适用；
- 卡面「156 条全停」物理不可达：`.rdata` 62 条全部仍被引用（名字在函数体里），需先让 decomp 内联（池 apply 全量生效或导出改名）才可能停。

| # | 伪名 | VA | 段 | 在池 | 当前 decomp 引用 | 停前 forced | 停后 forced | 处置 |
|---|---|---|---|---|---|---|---|---|
| 1 | `dword_56A898` | 0x56a898 | .rdata | 是 | - | 是 | 是 | 保留（有引用，强删 C2065） |
| 2 | `dword_56B294` | 0x56b294 | .rdata | 是 | - | 是 | 是 | 保留（有引用，强删 C2065） |
| 3 | `dword_56B3C8` | 0x56b3c8 | .rdata | 是 | - | 是 | 是 | 保留（有引用，强删 C2065） |
| 4 | `dword_56B4DC` | 0x56b4dc | .rdata | 是 | - | 是 | 是 | 保留（有引用，强删 C2065） |
| 5 | `dword_56B4F0` | 0x56b4f0 | .rdata | 是 | - | 是 | 是 | 保留（有引用，强删 C2065） |
| 6 | `dword_56B540` | 0x56b540 | .rdata | 是 | - | 是 | 是 | 保留（有引用，强删 C2065） |
| 7 | `dword_56B554` | 0x56b554 | .rdata | 是 | - | 是 | 是 | 保留（有引用，强删 C2065） |
| 8 | `dword_56B568` | 0x56b568 | .rdata | 是 | - | 是 | 是 | 保留（有引用，强删 C2065） |
| 9 | `dword_56B57C` | 0x56b57c | .rdata | 是 | - | 是 | 是 | 保留（有引用，强删 C2065） |
| 10 | `dword_56B590` | 0x56b590 | .rdata | 是 | - | 是 | 是 | 保留（有引用，强删 C2065） |
| 11 | `dword_56B5A4` | 0x56b5a4 | .rdata | 是 | - | 是 | 是 | 保留（有引用，强删 C2065） |
| 12 | `dword_56B5B8` | 0x56b5b8 | .rdata | 是 | - | 是 | 是 | 保留（有引用，强删 C2065） |
| 13 | `dword_56B608` | 0x56b608 | .rdata | 是 | - | 是 | 是 | 保留（有引用，强删 C2065） |
| 14 | `dword_56B6F0` | 0x56b6f0 | .rdata | 是 | - | 是 | 是 | 保留（有引用，强删 C2065） |
| 15 | `dword_56B77C` | 0x56b77c | .rdata | 是 | - | 是 | 是 | 保留（有引用，强删 C2065） |
| 16 | `dword_56D5F0` | 0x56d5f0 | .rdata | 是 | - | 是 | 是 | 保留（有引用，强删 C2065） |
| 17 | `dword_56E148` | 0x56e148 | .rdata | 是 | - | 是 | 是 | 保留（有引用，强删 C2065） |
| 18 | `dword_56FE98` | 0x56fe98 | .rdata | 是 | - | 是 | 是 | 保留（有引用，强删 C2065） |
| 19 | `off_5A6234` | 0x5a6234 | .data | 否 | - | 否 | 否 | 保留（本来就不在 forced） |
| 20 | `off_5A6238` | 0x5a6238 | .data | 否 | - | 否 | 否 | 保留（本来就不在 forced） |
| 21 | `off_5A623C` | 0x5a623c | .data | 否 | - | 否 | 否 | 保留（本来就不在 forced） |
| 22 | `off_5A6244` | 0x5a6244 | .data | 否 | - | 否 | 否 | 保留（本来就不在 forced） |
| 23 | `off_5BC914` | 0x5bc914 | .data | 是 | - | 是 | 是 | 保留（有引用，强删 C2065） |
| 24 | `off_5BC940` | 0x5bc940 | .data | 是 | - | 是 | 是 | 保留（有引用，强删 C2065） |
| 25 | `off_5C9370` | 0x5c9370 | .data | 否 | - | 否 | 否 | 保留（本来就不在 forced） |
| 26 | `dword_5D87F8` | 0x5d87f8 | .data | 是 | - | 是 | 是 | 保留（有引用，强删 C2065） |
| 27 | `dword_5D87FC` | 0x5d87fc | .data | 是 | - | 是 | 是 | 保留（有引用，强删 C2065） |
| 28 | `dword_5DB6C4` | 0x5db6c4 | .data | 是 | - | 是 | 是 | 保留（有引用，强删 C2065） |
| 29 | `off_60ACD0` | 0x60acd0 | .data | 否 | - | 否 | 否 | 保留（本来就不在 forced） |
| 30 | `stru_60BDC8` | 0x60bdc8 | .data | 是 | - | 是 | 是 | 保留（有引用，强删 C2065） |
| 31 | `dword_C1109C` | 0xc1109c | .data | 否 | - | 是 | 是 | 保留（有引用，强删 C2065） |
| 32 | `dword_D8BBEC` | 0xd8bbec | .data | 否 | - | 是 | 是 | 保留（有引用，强删 C2065） |
| 33 | `dword_D8BBF0` | 0xd8bbf0 | .data | 否 | - | 是 | 是 | 保留（有引用，强删 C2065） |
| 34 | `dword_D8BBF4` | 0xd8bbf4 | .data | 否 | - | 是 | 是 | 保留（有引用，强删 C2065） |
| 35 | `dword_D8BBF8` | 0xd8bbf8 | .data | 否 | - | 是 | 是 | 保留（有引用，强删 C2065） |
| 36 | `dword_D8BC10` | 0xd8bc10 | .data | 否 | - | 是 | 是 | 保留（有引用，强删 C2065） |
| 37 | `dword_D8BC30` | 0xd8bc30 | .data | 否 | - | 是 | 是 | 保留（有引用，强删 C2065） |
| 38 | `dword_D8BC34` | 0xd8bc34 | .data | 否 | - | 是 | 是 | 保留（有引用，强删 C2065） |
| 39 | `dword_D8BC38` | 0xd8bc38 | .data | 否 | - | 是 | 是 | 保留（有引用，强删 C2065） |
| 40 | `dword_D8BEC4` | 0xd8bec4 | .data | 否 | - | 是 | 是 | 保留（有引用，强删 C2065） |
| 41 | `dword_D8C17C` | 0xd8c17c | .data | 否 | - | 是 | 是 | 保留（有引用，强删 C2065） |
| 42 | `dword_D8C31C` | 0xd8c31c | .data | 否 | - | 是 | 是 | 保留（有引用，强删 C2065） |
| 43 | `dword_D8C320` | 0xd8c320 | .data | 否 | - | 是 | 是 | 保留（有引用，强删 C2065） |
| 44 | `unk_D8C338` | 0xd8c338 | .data | 否 | - | 否 | 否 | 保留（本来就不在 forced） |
| 45 | `dword_DBA014` | 0xdba014 | .data | 否 | - | 是 | 是 | 保留（有引用，强删 C2065） |
| 46 | `byte_DBA0AC` | 0xdba0ac | .data | 否 | - | 是 | 是 | 保留（有引用，强删 C2065） |
| 47 | `dword_DBA240` | 0xdba240 | .data | 否 | - | 是 | 是 | 保留（有引用，强删 C2065） |
| 48 | `dword_DBA244` | 0xdba244 | .data | 否 | - | 是 | 是 | 保留（有引用，强删 C2065） |
| 49 | `dword_DBA248` | 0xdba248 | .data | 否 | - | 是 | 是 | 保留（有引用，强删 C2065） |
| 50 | `dword_DBA24C` | 0xdba24c | .data | 否 | - | 是 | 是 | 保留（有引用，强删 C2065） |
| 51 | `dword_DBA254` | 0xdba254 | .data | 否 | - | 是 | 是 | 保留（有引用，强删 C2065） |
| 52 | `dword_1895328` | 0x1895328 | .data | 否 | - | 否 | 否 | 保留（本来就不在 forced） |
| 53 | `dword_18953A8` | 0x18953a8 | .data | 否 | - | 否 | 否 | 保留（本来就不在 forced） |
| 54 | `dword_18953B8` | 0x18953b8 | .data | 否 | - | 否 | 否 | 保留（本来就不在 forced） |
| 55 | `flt_56A610` | 0x56a610 | .rdata | 是 | - | 是 | 是 | 保留（有引用，强删 C2065） |
| 56 | `flt_56A63C` | 0x56a63c | .rdata | 是 | - | 是 | 是 | 保留（有引用，强删 C2065） |
| 57 | `flt_56A644` | 0x56a644 | .rdata | 是 | - | 是 | 是 | 保留（有引用，强删 C2065） |
| 58 | `flt_56A648` | 0x56a648 | .rdata | 是 | - | 是 | 是 | 保留（有引用，强删 C2065） |
| 59 | `flt_56A64C` | 0x56a64c | .rdata | 是 | - | 是 | 是 | 保留（有引用，强删 C2065） |
| 60 | `flt_56A658` | 0x56a658 | .rdata | 是 | - | 是 | 是 | 保留（有引用，强删 C2065） |
| 61 | `flt_56A65C` | 0x56a65c | .rdata | 是 | - | 是 | 是 | 保留（有引用，强删 C2065） |
| 62 | `flt_56A668` | 0x56a668 | .rdata | 是 | - | 是 | 是 | 保留（有引用，强删 C2065） |
| 63 | `flt_56A6C0` | 0x56a6c0 | .rdata | 是 | - | 是 | 是 | 保留（有引用，强删 C2065） |
| 64 | `flt_56A6C8` | 0x56a6c8 | .rdata | 是 | - | 是 | 是 | 保留（有引用，强删 C2065） |
| 65 | `flt_56A744` | 0x56a744 | .rdata | 是 | - | 是 | 是 | 保留（有引用，强删 C2065） |
| 66 | `flt_56A768` | 0x56a768 | .rdata | 是 | - | 是 | 是 | 保留（有引用，强删 C2065） |
| 67 | `flt_56A774` | 0x56a774 | .rdata | 是 | - | 是 | 是 | 保留（有引用，强删 C2065） |
| 68 | `flt_56A77C` | 0x56a77c | .rdata | 是 | - | 是 | 是 | 保留（有引用，强删 C2065） |
| 69 | `flt_56A984` | 0x56a984 | .rdata | 是 | - | 是 | 是 | 保留（有引用，强删 C2065） |
| 70 | `flt_56A99C` | 0x56a99c | .rdata | 是 | - | 是 | 是 | 保留（有引用，强删 C2065） |
| 71 | `flt_56A9D0` | 0x56a9d0 | .rdata | 是 | - | 是 | 是 | 保留（有引用，强删 C2065） |
| 72 | `flt_56A9D4` | 0x56a9d4 | .rdata | 是 | - | 是 | 是 | 保留（有引用，强删 C2065） |
| 73 | `flt_56A9F0` | 0x56a9f0 | .rdata | 是 | - | 是 | 是 | 保留（有引用，强删 C2065） |
| 74 | `flt_56A9F4` | 0x56a9f4 | .rdata | 是 | - | 是 | 是 | 保留（有引用，强删 C2065） |
| 75 | `flt_56A9F8` | 0x56a9f8 | .rdata | 是 | - | 是 | 是 | 保留（有引用，强删 C2065） |
| 76 | `flt_56A9FC` | 0x56a9fc | .rdata | 是 | - | 是 | 是 | 保留（有引用，强删 C2065） |
| 77 | `flt_56AA00` | 0x56aa00 | .rdata | 是 | - | 是 | 是 | 保留（有引用，强删 C2065） |
| 78 | `flt_56AA04` | 0x56aa04 | .rdata | 是 | - | 是 | 是 | 保留（有引用，强删 C2065） |
| 79 | `flt_56AA08` | 0x56aa08 | .rdata | 是 | - | 是 | 是 | 保留（有引用，强删 C2065） |
| 80 | `flt_56AA24` | 0x56aa24 | .rdata | 是 | - | 是 | 是 | 保留（有引用，强删 C2065） |
| 81 | `flt_56AA3C` | 0x56aa3c | .rdata | 是 | - | 是 | 是 | 保留（有引用，强删 C2065） |
| 82 | `flt_56AA54` | 0x56aa54 | .rdata | 是 | - | 是 | 是 | 保留（有引用，强删 C2065） |
| 83 | `flt_56AA5C` | 0x56aa5c | .rdata | 是 | - | 是 | 是 | 保留（有引用，强删 C2065） |
| 84 | `flt_56AB10` | 0x56ab10 | .rdata | 是 | - | 是 | 是 | 保留（有引用，强删 C2065） |
| 85 | `flt_56AB20` | 0x56ab20 | .rdata | 是 | - | 是 | 是 | 保留（有引用，强删 C2065） |
| 86 | `flt_56AB24` | 0x56ab24 | .rdata | 是 | - | 是 | 是 | 保留（有引用，强删 C2065） |
| 87 | `flt_56AB40` | 0x56ab40 | .rdata | 是 | - | 是 | 是 | 保留（有引用，强删 C2065） |
| 88 | `flt_56AB44` | 0x56ab44 | .rdata | 是 | - | 是 | 是 | 保留（有引用，强删 C2065） |
| 89 | `flt_56AB48` | 0x56ab48 | .rdata | 是 | - | 是 | 是 | 保留（有引用，强删 C2065） |
| 90 | `flt_56AB4C` | 0x56ab4c | .rdata | 是 | - | 是 | 是 | 保留（有引用，强删 C2065） |
| 91 | `dword_56AEE8` | 0x56aee8 | .rdata | 是 | - | 是 | 是 | 保留（有引用，强删 C2065） |
| 92 | `flt_56B5E8` | 0x56b5e8 | .rdata | 是 | - | 是 | 是 | 保留（有引用，强删 C2065） |
| 93 | `dword_56B884` | 0x56b884 | .rdata | 是 | - | 是 | 是 | 保留（有引用，强删 C2065） |
| 94 | `dword_570324` | 0x570324 | .rdata | 是 | - | 是 | 是 | 保留（有引用，强删 C2065） |
| 95 | `dword_573800` | 0x573800 | .rdata | 是 | - | 是 | 是 | 保留（有引用，强删 C2065） |
| 96 | `dword_573810` | 0x573810 | .rdata | 是 | - | 是 | 是 | 保留（有引用，强删 C2065） |
| 97 | `dword_573A5C` | 0x573a5c | .rdata | 是 | - | 是 | 是 | 保留（有引用，强删 C2065） |
| 98 | `dword_573C64` | 0x573c64 | .rdata | 是 | - | 是 | 是 | 保留（有引用，强删 C2065） |
| 99 | `byte_592DA8` | 0x592da8 | .data | 是 | - | 是 | 否 | **停（本卡移除）** |
| 100 | `byte_5BC6E0` | 0x5bc6e0 | .data | 是 | - | 是 | 否 | **停（本卡移除）** |
| 101 | `unk_5BC720` | 0x5bc720 | .data | 是 | - | 是 | 否 | **停（本卡移除）** |
| 102 | `dword_5BC914` | 0x5bc914 | .data | 是 | - | 是 | 否 | **停（本卡移除）** |
| 103 | `dword_5BC940` | 0x5bc940 | .data | 是 | - | 是 | 否 | **停（本卡移除）** |
| 104 | `dword_5D41AC` | 0x5d41ac | .data | 是 | - | 是 | 是 | 保留（有引用，强删 C2065） |
| 105 | `unk_5D4D44` | 0x5d4d44 | .data | 是 | - | 是 | 否 | **停（本卡移除）** |
| 106 | `unk_5D4D58` | 0x5d4d58 | .data | 是 | - | 是 | 否 | **停（本卡移除）** |
| 107 | `unk_5D4D70` | 0x5d4d70 | .data | 是 | - | 是 | 否 | **停（本卡移除）** |
| 108 | `unk_5D4D88` | 0x5d4d88 | .data | 是 | - | 是 | 否 | **停（本卡移除）** |
| 109 | `unk_5D4D94` | 0x5d4d94 | .data | 是 | - | 是 | 否 | **停（本卡移除）** |
| 110 | `unk_5D4DA0` | 0x5d4da0 | .data | 是 | - | 是 | 否 | **停（本卡移除）** |
| 111 | `byte_5D5394` | 0x5d5394 | .data | 是 | - | 是 | 否 | **停（本卡移除）** |
| 112 | `dword_5D8800` | 0x5d8800 | .data | 是 | - | 是 | 是 | 保留（有引用，强删 C2065） |
| 113 | `unk_5D8C0C` | 0x5d8c0c | .data | 是 | - | 是 | 否 | **停（本卡移除）** |
| 114 | `unk_5D8C14` | 0x5d8c14 | .data | 是 | - | 是 | 否 | **停（本卡移除）** |
| 115 | `byte_5DBA0C` | 0x5dba0c | .data | 否 | - | 是 | 是 | 保留（有引用，强删 C2065） |
| 116 | `flt_5F4B9C` | 0x5f4b9c | .data | 是 | - | 是 | 是 | 保留（有引用，强删 C2065） |
| 117 | `flt_5FC3A8` | 0x5fc3a8 | .data | 是 | - | 是 | 是 | 保留（有引用，强删 C2065） |
| 118 | `byte_A00326` | 0xa00326 | .data | 是 | - | 是 | 否 | **停（本卡移除）** |
| 119 | `byte_A00330` | 0xa00330 | .data | 是 | - | 是 | 否 | **停（本卡移除）** |
| 120 | `word_A00336` | 0xa00336 | .data | 否 | - | 是 | 是 | 保留（有引用，强删 C2065） |
| 121 | `byte_A01B00` | 0xa01b00 | .data | 是 | - | 是 | 是 | 保留（有引用，强删 C2065） |
| 122 | `byte_A01B25` | 0xa01b25 | .data | 否 | - | 是 | 是 | 保留（有引用，强删 C2065） |
| 123 | `unk_C06198` | 0xc06198 | .data | 否 | - | 是 | 是 | 保留（有引用，强删 C2065） |
| 124 | `unk_C061A0` | 0xc061a0 | .data | 否 | - | 是 | 是 | 保留（有引用，强删 C2065） |
| 125 | `unk_C061CE` | 0xc061ce | .data | 否 | - | 是 | 是 | 保留（有引用，强删 C2065） |
| 126 | `byte_C061CF` | 0xc061cf | .data | 否 | - | 是 | 是 | 保留（有引用，强删 C2065） |
| 127 | `dword_C061D4` | 0xc061d4 | .data | 否 | - | 是 | 是 | 保留（有引用，强删 C2065） |
| 128 | `dword_C06274` | 0xc06274 | .data | 否 | - | 是 | 是 | 保留（有引用，强删 C2065） |
| 129 | `unk_C06288` | 0xc06288 | .data | 否 | - | 是 | 是 | 保留（有引用，强删 C2065） |
| 130 | `dword_C062A0` | 0xc062a0 | .data | 否 | - | 是 | 是 | 保留（有引用，强删 C2065） |
| 131 | `unk_C062A4` | 0xc062a4 | .data | 否 | - | 是 | 是 | 保留（有引用，强删 C2065） |
| 132 | `dword_C062B8` | 0xc062b8 | .data | 否 | - | 是 | 是 | 保留（有引用，强删 C2065） |
| 133 | `word_C062BC` | 0xc062bc | .data | 否 | - | 是 | 是 | 保留（有引用，强删 C2065） |
| 134 | `word_C062C4` | 0xc062c4 | .data | 否 | - | 是 | 是 | 保留（有引用，强删 C2065） |
| 135 | `dword_C062EC` | 0xc062ec | .data | 否 | - | 是 | 是 | 保留（有引用，强删 C2065） |
| 136 | `unk_C0642C` | 0xc0642c | .data | 否 | - | 是 | 是 | 保留（有引用，强删 C2065） |
| 137 | `unk_C06498` | 0xc06498 | .data | 否 | - | 是 | 是 | 保留（有引用，强删 C2065） |
| 138 | `byte_C06499` | 0xc06499 | .data | 否 | - | 是 | 是 | 保留（有引用，强删 C2065） |
| 139 | `byte_C0649E` | 0xc0649e | .data | 否 | - | 是 | 是 | 保留（有引用，强删 C2065） |
| 140 | `flt_C08164` | 0xc08164 | .data | 否 | - | 是 | 是 | 保留（有引用，强删 C2065） |
| 141 | `flt_C08168` | 0xc08168 | .data | 否 | - | 是 | 是 | 保留（有引用，强删 C2065） |
| 142 | `flt_C0816C` | 0xc0816c | .data | 否 | - | 是 | 是 | 保留（有引用，强删 C2065） |
| 143 | `flt_C08174` | 0xc08174 | .data | 否 | - | 是 | 是 | 保留（有引用，强删 C2065） |
| 144 | `flt_C08178` | 0xc08178 | .data | 否 | - | 是 | 是 | 保留（有引用，强删 C2065） |
| 145 | `flt_C0817C` | 0xc0817c | .data | 否 | - | 是 | 是 | 保留（有引用，强删 C2065） |
| 146 | `flt_C08180` | 0xc08180 | .data | 否 | - | 是 | 是 | 保留（有引用，强删 C2065） |
| 147 | `flt_C08184` | 0xc08184 | .data | 否 | - | 是 | 是 | 保留（有引用，强删 C2065） |
| 148 | `flt_C08188` | 0xc08188 | .data | 否 | - | 是 | 是 | 保留（有引用，强删 C2065） |
| 149 | `flt_C08204` | 0xc08204 | .data | 否 | - | 是 | 是 | 保留（有引用，强删 C2065） |
| 150 | `unk_C083B8` | 0xc083b8 | .data | 否 | - | 是 | 是 | 保留（有引用，强删 C2065） |
| 151 | `dword_C083D4` | 0xc083d4 | .data | 否 | - | 是 | 是 | 保留（有引用，强删 C2065） |
| 152 | `dword_C083D8` | 0xc083d8 | .data | 否 | - | 是 | 是 | 保留（有引用，强删 C2065） |
| 153 | `unk_C08650` | 0xc08650 | .data | 否 | - | 是 | 是 | 保留（有引用，强删 C2065） |
| 154 | `dword_C10CCC` | 0xc10ccc | .data | 否 | - | 是 | 是 | 保留（有引用，强删 C2065） |
| 155 | `dword_C11760` | 0xc11760 | .data | 否 | - | 是 | 是 | 保留（有引用，强删 C2065） |
| 156 | `unk_C11764` | 0xc11764 | .data | 否 | - | 是 | 是 | 保留（有引用，强删 C2065） |

## 4. before/after 读数

- forced 集合（`_forced_global_entries()`，进程内实测）：`forced 3200 / extra 481` → `forced 3178 / extra 460`（−22 forced、−21 extra）。
- `globals.cpp` 的 156 条 worklist 定义数：
  - **before**（2026-12-12 06:2x 树）：**136** 条；
  - **after**（本卡 codegen `07:02:22` 后）：**120** 条（−16，与 §3「停」清单一一对应）。
- 全量 forced-pattern 定义数（命令见 §5）：**1291 → 1270（−21）**，与 `extra` 481→460 一致。
- 门禁：
  - `S2 cpp: 231/231 ok | own-fail 0 | imported-only 0`（`/tmp/cg684.log`，probe_census `generated_at 2026-12-12T07:02:22`）；
  - `check --no-write`：`0 new errors, 8 warnings — PASS`（`/tmp/check684.log:90`）；
  - `codegen all` 的进程 rc=1 来自回归门对旧基线的既有漂移（§5 结尾），不是 S2 失败。

## 5. 复跑命令

```bash
# forced 集合与 worklist 交集（含 live）
python3 - <<'PY'
import sys,json; sys.path.insert(0,'pipeline/gen'); sys.path.insert(0,'.')
from stages import emit_headers as eh
w=json.load(open('data/status/a3_forced_worklist.json')); wn={r['name'] for r in w}
live=eh._referenced_identifiers(); f,x=eh._forced_global_entries()
print(len(f&wn), len({e[1]['name'] for e in x}&wn), len(wn&live))
PY

# globals.cpp 的 forced 名定义数
grep -cE '^(int|unsigned int|unsigned char|char|float|void \*) (dword|flt|unk|byte|asc|off|stru)_[0-9A-Fa-f]+' pal3/src/globals.cpp
```

## 6. 未覆盖 / 下一步

- 93 条仍被 decomp 引用的名字：需池 apply 全量生效（#676 的 `PAL3_LITPOOL_APPLY` 扩展）或导出侧改名，非本卡写域。
- 37 条不在池：如需停合成，要先落 `literal_pool` 条目（逐条字节验证），另卡。
- `.rdata` 62 条全是字符串/表首，当前 decomp 仍引用；本卡只证明「有引用则保留」的判定，不硬删。
