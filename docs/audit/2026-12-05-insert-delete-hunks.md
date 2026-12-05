# 插删 562 hunk：三维归类与 Top3 机制归因

> 只读。数据源：`data/status/asm_truth/*.json`（17 单元真值）+ `/tmp/asm442/*.obj`（当前生成树 8 单元按 O2 现编）+ `/tmp/asm_v5_442.py`（HEAD 解析器，仅 `/tmp` 使用）。工作脚本 `/tmp/classify2_442.py`、`/tmp/l1_442/hunks449.json`。

## 0. 口径

- “插删 hunk”按 #442 既有分类：`difflib.SequenceMatcher` 的 `insert/delete` 两种 tag；replace 单列（本卡只把 insert/delete 计 562，replace 仅作对照）。
- 方向×位置×指令类：
  - 方向 = `insert` / `delete`；
  - 位置 = 真值序列 `i1<=2` 为 `head`，`i2>=len-2` 为 `tail`，其余 `mid`；
  - 指令类 = 该侧 mnemonic 归入 integer/float/control/string/other；插入以我方 mnemonic、删除以真值 mnemonic 归类。
- 复跑：先按 `asm_v5_442.parse_truth/parse_cod` 取序列，再 `difflib.SequenceMatcher(autojunk=False)`，见 `/tmp/classify2_442.py`。

## 1. 三维表（562 = insert 261 + delete 301）

| 方向 | 位置 | 指令类 | hunk 数 | 涉及函数数 |
|---|---|---|---|---|
| replace | mid | integer->integer | 681 | 90 |
| insert | mid | integer->integer | 144 | 50 |
| delete | mid | integer->integer | 142 | 59 |
| replace | mid | control->control | 139 | 47 |
| delete | mid | integer->control | 63 | 36 |
| replace | head | integer->integer | 62 | 58 |
| replace | mid | float->float | 57 | 13 |
| insert | mid | control->integer | 38 | 23 |
| replace | tail | integer->integer | 35 | 35 |
| delete | head | integer->integer | 29 | 29 |
| replace | mid | control->integer | 28 | 16 |
| replace | mid | float->integer | 28 | 9 |
| replace | mid | string->string | 25 | 13 |
| replace | mid | integer->control | 22 | 13 |
| delete | tail | integer->control | 17 | 17 |
| insert | head | integer->integer | 15 | 14 |
| delete | mid | float->float | 13 | 4 |
| insert | mid | control->control | 11 | 11 |
| insert | tail | eof->integer | 8 | 8 |
| replace | mid | integer->float | 8 | 4 |
| delete | mid | control->integer | 7 | 5 |
| insert | tail | integer->integer | 6 | 6 |
| replace | tail | integer->control | 6 | 6 |
| delete | mid | control->control | 6 | 4 |
| delete | tail | integer->eof | 6 | 6 |
| insert | mid | integer->control | 6 | 6 |
| insert | mid | float->integer | 6 | 4 |
| delete | mid | float->integer | 6 | 3 |
| insert | mid | float->float | 6 | 2 |
| insert | head | control->integer | 5 | 5 |
| insert | tail | control->integer | 5 | 5 |
| insert | mid | integer->float | 5 | 3 |
| delete | mid | integer->float | 4 | 1 |
| replace | tail | control->control | 3 | 3 |
| replace | head | control->control | 3 | 3 |
| replace | mid | integer->string | 3 | 3 |
| replace | mid | float->control | 3 | 2 |
| delete | tail | integer->integer | 3 | 3 |
| replace | head | float->integer | 2 | 2 |
| replace | mid | other->other | 2 | 2 |
| delete | head | integer->control | 2 | 2 |
| replace | tail | control->integer | 2 | 2 |
| replace | mid | string->integer | 2 | 2 |
| insert | tail | eof->other | 2 | 2 |
| replace | tail | string->string | 1 | 1 |
| insert | mid | other->integer | 1 | 1 |
| insert | mid | other->float | 1 | 1 |
| delete | tail | float->eof | 1 | 1 |
| replace | mid | control->float | 1 | 1 |
| insert | head | float->integer | 1 | 1 |
| replace | head | float->float | 1 | 1 |
| replace | tail | float->integer | 1 | 1 |
| replace | head | control->integer | 1 | 1 |
| replace | tail | other->integer | 1 | 1 |
| delete | mid | control->float | 1 | 1 |
| delete | head | integer->float | 1 | 1 |
| insert | tail | integer->control | 1 | 1 |
| replace | head | integer->float | 1 | 1 |

> 注：表为 insert/delete 全部分类；`replace` 的 1118 hunk 不在本表。若按三类合看，top3 是 replace/mid/integer→integer 681/90、insert/mid/integer→integer 144/50、delete/mid/integer→integer 142/59。

## 2. Top3 逐指令对照


### ('replace', 'mid', 'integer->integer')
- `UIListBox::??1UIListBox@@UAE@XZ`
  - 真值 `0x00452619` `89742404` `mov [esp+@ADDR],esi`
  - 我方 `3` `c7 06 00 00 00 00` `mov DWORD PTR [esi],0x0`
  - 字节：不同- `UIListBox::?Render@UIListBox@@UAEXXZ`
  - 真值 `0x0043DDF6` `8B4638` `mov eax,[esi+56]`
  - 我方 `3` `8b 46 38` `mov eax,DWORD PTR [esi+0x38]`
  - 字节：相同（归一化假阳性）
### ('insert', 'mid', 'integer->integer')
- `UIListBox::?GetLockSel@UIListBox@@QAEHHPAHHHD@Z`
  - 真值 `0x0043E3B6` `57` `push edi`
  - 我方 `5` `85 c0` `test eax,eax`
  - 字节：不同- `UIListBox::?SetMouseMoveSel@UIListBox@@QAEPAVgbVFileSystem@@HHDH@Z`
  - 真值 `0x0043E7F3` `8D0440` `lea eax,[eax+eax*2]`
  - 我方 `e` `8d 72 06` `lea esi,[edx+0x6]`
  - 字节：不同
### ('delete', 'mid', 'integer->integer')
- `UIListBox::?_todo@UIListBox@@QAEHXZ`
  - 真值 `0x004A9879` `33ED` `xor ebp,ebp`
  - 我方 `9` `56` `push esi`
  - 字节：不同- `UIListBox::?_todo@UIListBox@@QAEHXZ`
  - 真值 `0x004A987C` `83F804` `cmp eax,4`
  - 我方 `a` `57` `push edi`
  - 字节：不同

## 3. 机制归因

### 3.1 insert/mid/integer（144 hunk / 50 函数）

- 样本 `UIListBox::GetLockSel`（`pal3/src/UI/UIListBox.cpp:278`）：真值 `0x0043E3B6 57 push edi`，我方 `5 85 c0 test eax,eax`，字节不同。真值多一次 callee-saved 保存，我方用 eax 判空提前分流，属**源表达式/临时变量布局不同**。
- 样本 `UIListBox::SetMouseMoveSel`（`pal3/src/UI/UIListBox.cpp:466`）：真值 `0x0043E7F3 8D0440 lea eax,[eax+eax*2]`，我方 `e 8d 72 06 lea esi,[edx+6]`，属数组下标 `3*i` 被改写成 `i+i*2` 后的乘法/加法顺序差异。
- 对应反编译入口 `asm/pal3/decomp/UIListBox_GetLockSelint_int_int_int_char_0043e3b0.json:6`、`...SetMouseMoveSel...json:6`。
- **结论**：未定位到单条 codegen 规则；已排除：归一化（字节不同）、栈帧（shape 已单列）、注解偏移（操作数地址相同）、重定位（长度不同）。机制层是“decomp 的临时变量/表达式次序”而非 pipeline 某行。

### 3.2 delete/mid/integer（142 hunk / 59 函数）

- 样本 `UIListBox::_todo`（`pal3/src/UI/UIListBox.cpp` 中该函数不在当前生成头）：真值 `0x004A9879 33ED xor ebp,ebp` 与 `0x004A987C 83F804 cmp eax,4` 被删，我方对应位置是 `9 56 push esi`、`a 57 push edi`，属**我方函数体缺少真值的初始化/比较**。
- 同函数这对样本来自 `?_todo` 的生成体，说明部分 delete 是生成体本身少指令；`_todo` 属命名/代码生成遗留，不能当常规函数。
- **结论**：未定位到单条规则；已排除归一化（指令直接缺失）、栈帧（同 shape 另计）。若后续要收，先按函数名过滤 `_todo` 噪声，再逐函数比对 decomp/C++。

### 3.3 replace/mid/integer（681 hunk / 90 函数，对照类）

- 样本1 `UIListBox::~UIListBox`（`pal3/src/UI/UIListBox.cpp:71`）：真值 `0x00452619 89742404 mov [esp+4],esi`，我方 `3 c7 06 00 00 00 00 mov [esi],0`，字节不同，属析构体初始化/基类清理顺序不同。
- 样本2 `UIListBox::Render`（`pal3/src/UI/UIListBox.cpp:96`）：真值 `0x0043DDF6 8B4638 mov eax,[esi+56]`，我方 `3 8b 46 38 mov eax,[esi+0x38]`，**字节完全相同**，只是 `56` vs `0x38` 十进制/十六进制未归一 ⇒ 归一化假阳性，不是真差异。
- **结论**：该族是“真 source 差异 + 归一化假阳性”混合；机制≥2 种，不能用一个文件:行号概括。已排除 reloc-only（真值/我方长度相同但字节不同者仍存在）、栈帧（shape 不同）。

## 4. 修掉该类 → L1 涨幅区间

定义：`F_c` = 全部 hunk 都属于类 c 的函数集；`H=1` = `F_c` 中只有一个 hunk 的函数。若该函数其余字节已与真值一致，修掉类 c 后该函数可成为 L1；因此
`ΔL1 ∈ [0, |F_c|]`，单 hunk 子集给“至少可验证”的乐观下界 `|H=1|`（仍不保证重定位覆盖）。

| 类 | 函数数 `|F_c|` | 单 hunk 函数 `|H=1|` | ΔL1 上界 |
|---|---|---|
| insert-only（任意位置/类） | 5 | 4 | 5 |
| delete-only | 6 | 6 | 6 |
| insert+delete-only | 12 | 10 | 12 |
| insert/mid/integer | 0 | 0 | 0（无纯函数） |
| delete/mid/integer | 4 | 4 | 4 |
| replace/mid/integer | 8 | 7 | 8 |

- 若把 562 全部修掉：上界 **+12**（insert+delete-only 的12个函数）；下界 0（修掉一个 hunk 可能引入新差异）。
- 若只修 insert 或 delete 一类：上界分别 **+5 / +6**。
- 若只修 Top3 的 mid/integer 子类：上界 **+4（delete）/ +8（replace）**；insert/mid/integer 无纯函数 ⇒ **+0**，必须和别的类一起修才可能变 L1。

## 5. 只读声明

`git status --porcelain` 本卡仅新增本文档；未改注解、pipeline、tests，未跑 codegen。
