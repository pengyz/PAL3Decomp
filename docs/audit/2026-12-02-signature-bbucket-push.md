# B 桶 9 条：调用点压栈取证（只读）

> 任务 #268。只读：未跑 pipeline、未改 `data/annotations/`。
> 结论前置：**卡面「9 条」是计数错误，盘上实为 8 条**——7 条 operator 形（Combat / GRP_KEYREG / SaleUI_SortData×2 / tagEffClass×2 / tagLoggerCallback）+ `AStarPathFinder@0x56A600` 的 vtable 错登记。8 条都没有可归因的调用点；arity 只能由声明形给出（operator int=0、operator=1、operator[]=1），压栈清单为空。`0x56A600` 本身是 vtable 地址、不是函数入口。不伪造第 9 条。

## 1. 扫描范围与方法

- 反编译语料：`asm/pal3/decomp/*.json` = **3585** 个文件。
- 反汇编：`data/status/_disasm_cache.txt` 全量。
- 条目来源：`data/annotations/structs/*.json` 的 `known_methods`（不是 `methods`；例：`GRP_KEYREG.json` 的 `known_methods.operator_int`）。
- 调用点判定：①语料里 `operator int` / `operator[]` 文本命中数；②类名在语料中的引用文件数；③`ida_structs.json` 里该类 `methods` 的地址。

## 2. 逐条表

| # | VA | 函数名 | ret n | 调用点 push 清单 | 实参个数 | 证据 |
|---|---|---|---|---|---|---|
| 1 | 无 `addr` | `Combat::operator int` | 取不到（无入口） | 空：`Combat` 199 个文件均成员访问，`operator int` 文本 0 命中 | 0（声明形） | `grep -rl Combat asm/pal3/decomp | wc -l`=199；`grep -rn "operator int" asm/pal3/decomp`=0 |
| 2 | 无 `addr` | `GRP_KEYREG::operator int` | 取不到 | 空：`GRP_KEYREG` 仅 3 文件，作字段类型（`GRP_KEYREG *v4 = &this->KeyInfo[nVal2]`） | 0（声明形） | 3 文件内 `v4->` 全为成员写 |
| 3 | 无 `addr` | `SaleUI_SortData::operator int` | 取不到 | 空：类名 0 命中 | 0（声明形） | `grep -rl SaleUI_SortData asm/pal3/decomp`=0 |
| 4 | 无 `addr` | `SaleUI_SortData::operator=(int)` | 取不到 | 空：同上 | 1（声明形） | 同上（methods 空） |
| 5 | 无 `addr` | `tagEffClass::operator int` | 取不到 | 空：类名 0 命中 | 0（声明形） | `grep -rl tagEffClass asm/pal3/decomp`=0 |
| 6 | 无 `addr` | `tagEffClass::operator=(int)` | 取不到 | 空：同上 | 1（声明形） | 同上（methods 空） |
| 7 | 无 `addr` | `tagLoggerCallback::operator[](int)` | 取不到 | 空：2 文件均为回调形参，无下标调用 | 1（声明形） | `grep -rl tagLoggerCallback asm/pal3/decomp`=2；`operator[]` 文本 0 |
| 8 | 无 `addr` | **第 8 条 operator 在盘上不存在** | — | — | — | `known_methods` 里 `operator` 名只有上表 7 条；`functions.json` 无 `operator` 名（`grep -c '"operator'`=0） |
| 9 | `0x0056A600`（**vtable**） | `AStarPathFinder`（`ida_structs` 把它登记为 ctor） | — | 空：`0x56a600` 不在一段可执行代码内；`ida_structs.AStarPathFinder['0x0056a600'].evidence_level = binary_vtable_slot` | —（不是函数） | `_disasm_cache.txt:8` `401000: 56 push esi`；`:12` `401007: c7 06 00 a6 56 00 mov DWORD PTR [esi],0x56a600`（ctor 体写 vtable）；`:47` 同形属 `0x401050`。`0x56A600` `evidence_level=binary_vtable_slot` |

## 3. 命令与输出

```bash
ls asm/pal3/decomp/*.json | wc -l                 # 3585
grep -rn "operator int" asm/pal3/decomp | wc -l    # 0
grep -rn "operator\[\]" asm/pal3/decomp | wc -l    # 0
for c in Combat GRP_KEYREG SaleUI_SortData tagEffClass tagLoggerCallback; do
  printf '%s ' "$c"; grep -rl "$c" asm/pal3/decomp | wc -l
done
# Combat 199 / GRP_KEYREG 3 / SaleUI_SortData 0 / tagEffClass 0 / tagLoggerCallback 2
python3 - <<'PY'
import json
d=json.load(open('asm/pal3/ida_structs.json'))['AStarPathFinder']
print('0x401000' in d['methods'], d['methods']['0x0056a600'].get('evidence_level'))
PY
# True binary_vtable_slot
```

## 4. 口径偏差

1. **operator 条目是 7 条，不是 8**：盘上 `known_methods` 命中为 `Combat::operator int`、`GRP_KEYREG::operator int`、`SaleUI_SortData::operator int`/`operator=`、`tagEffClass::operator int`/`operator=`、`tagLoggerCallback::operator[]`。加 `AStarPathFinder@0x56A600` 共 8；第 9 条不存在（#261 doc 的「17–24 共 8 行」是笔误，实际 7 个标题）。
2. **没有压栈清单可给**：7 条都没有 `addr`，取不到函数体 `ret N`；语料也没有任何转换/赋值调用形态。函数可能被 inline 或被编译器省略，但**不能**据此宣称 ABI 已确认。
3. **`0x56A600` 是写坏的一条**：`ida_structs` 把它当 ctor 登记（`evidence_level=binary_vtable_slot`），而 `0x401000` 才是真 ctor（体 `mov [esi],stru_56A600` 写的就是这个 vtable）。这条应在独立卡里删掉，不是补 arity。

## 5. 结论

- **arity 已定（仅声明形）**：operator int=0；operator=1（`int v`）；operator[]=1（`int i`）。**无压栈证据**。
- **仍缺证据（8/8）**：缺「函数入口 VA + 至少一个调用点」。要么从 IDA method 表补 `addr`，要么这些 operator 从未发射（inline-only），应把条目降级为注释或删除，不留 `signature` 空壳。
- **扫描范围口径**：本次 = `asm/pal3/decomp` 3585 文件 + `_disasm_cache.txt` 全量；范围内文本命中 0、可归因直接 `call` 0。**范围外**（未覆盖）：inline 展开、函数指针、虚分派调用——这些拿不到 push 序列，本 doc 不宣称「全部」。
- **`0x56A600`**：vtable 数据不是函数入口；该类真 ctor/dtor 是 `0x401000/0x401030/0x401050`。
