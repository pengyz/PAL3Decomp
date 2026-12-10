# 失败单元收尾（#641）：CCBStage / UIBigMap / StateUI 三单元转 ok

日期：2026-12-10
卡：`tsk_01M9ETMFWED3N24T6Y6YS4`
基线（开工时）：census `2026-12-10T09:26:12` = 231 单元 / ok 228 / fail_own 3 / 总错 12
终态：census `2026-12-10T11:57:01` = 231 单元 / **ok 231** / fail_own 0 / **总错 0**；check `0 new errors, 8 warnings — PASS`

## 1. 逐单元根因

| 单元 | 首错 | 类别 | 根因 | 修法 |
|---|---|---|---|---|
| `pal3/src/Combat/CCBStage.cpp` | L3174 C2440 `gbVec3D`→`float` | 产物文本 | 结构体赋值 `v20 = *(gbVec3D *)...` 被 `_fix_597` 的 `ASSIGN_RX` 当 4 字节槽写改成 `*(float *)&v20 = (float)(...)` | `struct_types` 表（判据同 `_fix_393_lemma2_2`）——结构体类型赋值跳过 |
| 同上 | L5248 C2440 `ulong`→pmf | 产物文本 | Hex-Rays 以 int cast 给 pmf 实参（`(int)v30`），MSVC6 不许把 int 当 pmf 位型传 | `*(void **)&v30 = *(void **)&v21;`（复制位型）；`g((int)v30)`→`g(*(int *)&v30)` |
| 同上 | L5250 C2440 pmf→int | 同上 | 同上 | 同上 |
| 同上 | L6561 C2227 `->ProcessKeyboard` | 产物文本 | 基址被强转成 int（`((int)this)->ProcessKeyboard`），Hex-Rays 未定型 | `void (__cdecl *)(...)` 形 → cdecl 函数指针强转 `((void (__cdecl *)(...))ProcessKeyboard)(this, ...)` |
| 同上 | L8303 C2440 cdecl fnptr→pmf | 产物文本 | `fp = (int (*)(char*,int))(unsigned long)&member;` 位型赋给 pmf | `*(void **)&fp = (void *)&member;`（**去重入**成 `void*`，不去属性） |
| 同上 | L8581 C2064 `term does not evaluate to a function`（行 `return (**v44)((v44)(v44), (0)(0));`） | 产物文本 | 间接调用实参被 Hex-Rays 渲染成 `(v44)(v44)`、`(0)(0)` 两个「调用」（未定型函数指针） | `(v44)(v44)`→`(_DWORD)(v44)`、`(0)(0)`→`0` |
| 同上 | L10069/L10258 C2065 `aWd`/`aWe` | 注解缺口 | 字符串字面量在 .rdata（`aWd db 'wd',0` @0x5DBEE4、`aWe db 'we',0` @0x5DBF30），Hex-Rays 以裸名引用，无 extern | `data/annotations/globals.json` 加 `aWd`/`aWe`（type `char[3]`，source 记 asm 行与 push 指令） |
| `pal3/src/Misc/UIBigMap.cpp` | L282/L284 C2833/C2664 | 产物文本 | ①`_PmfToInt(gbVec3D::operator)-`（pmf 名字组只吃 `operator`，`-` 落在括号外）；②`operator-` 调用第 2 实参多一个 `*`（decomp 原文无） | ①运算符名扩名 `operator[-+*/<>=!]=?`；②该调用形参含 `gbVec3D *` 时，`*((gbVec3D *)&X)`→`((gbVec3D *)&X)`（多行整体判据） |
| `pal3/src/UI/StateUI.cpp` | L2191/L2213 C2664 | 产物文本 | 间接调用 `(**(v - 380))(v - 380, 0)` 把指针表达式直接当 `unsigned long` 实参 | 实参补 `(unsigned long)(v - 380)` |
| 同上 | L2209 C2440 | 产物文本 | `v7 = v6 + 39808;` 两个三级函数指针变量类型不同 | 按声明类型强转：`(void(__thiscall ***)(_DWORD,int))(v6 + 39808)` |

## 2. 生成侧实现

- `pipeline/gen/stages/stage5_fixup.py::_fix_641_cleanup`（`run()` 内调用；环境变量 `PAL3_DISABLE_641_ART=1` 关闭）：
  - 声明表（pmf / 三级 fnptr）只在**同函数体内**收集，只作用于同体变量，不跨函数；
  - `_fix_597_dword_slots` 增加 `struct_types` 判据（复用 `_fix_393_lemma2_2` 的结构体表来源）；
  - 运算符 pmf 名字组扩名（`operator-`/`operator--`/`operator>>=` 等，`operator bool` 用 `\b` 收尾）。
- `data/annotations/globals.json`：`aWd`/`aWe` 两个字符串字面量（唯一 annotation 改动）。
- 测试：`tests/test_641_cleanup.py`（7 条：pmf 传参/位型赋/`->ProcessKeyboard`/三元间接调用/pmf 调用参数/三级指针类型不一致/env 开关）。

## 3. 两态与证据

- ON（`codegen all` 默认）：census `2026-12-10T11:46:24` = 231/231/0；排除 `_manifest.json` 的 tree_sha（996 文件）`81d16b30105acdda47f35bd665f74830e383456995567e516453bc324484573c`（两次 ON 一致）。
- OFF（`PAL3_DISABLE_641_ART=1`）：census `2026-12-10T11:37:18` = 228/231 ok、own-fail 3（正是三个目标单元）。
- ON vs #639 归档 diff 仅：`Combat/CCBStage.cpp`、`Misc/UIBigMap.cpp`、`UI/StateUI.cpp`、`free_functions.cpp`（pmf int cast 副作用，语义等价）、`globals.cpp/globals.h`（aWd/aWe）、`_manifest.json`。
- `codegen all` EXIT=1 **不是编译失败**：`S2 cpp 231/231 ok`，退出码来自回归门的「失败单元 CPKTableU.h 蒸发（回归门视同回归）」s1 检查——s1 头文件单元不计入 s2 目标。

## 4. 复现命令

```bash
python3 tools/run_apply_export_idalib.py       # 本次改了 globals.json，必须先 apply→export
rm -f data/status/.PIPELINE.lock
python3 pipeline/cli.py codegen all            # 含 probe（~5 分钟）
python3 pipeline/cli.py check
PAL3_DISABLE_641_ART=1 python3 pipeline/cli.py codegen all   # OFF 两态
```

## 5. 边界与未覆盖

- 本卡只修这三单元的首错（8+1+3=12）；`free_functions.cpp` 的文本变化来自 pmf 位型规则，属语义等价副作用。
- 同形规则全部带「结构体表/声明表」判据，避免误伤非目标；无新增语义约束，不改二进制布局。
