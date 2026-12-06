# gbBinkVideo 单单元：7 条逐条归因（A 口径，2026-12-06）

## 0. 口径

- lead 2026-12-06 05:40 thread seq4/5 裁定按 **A** 收：不追 7→≤3，不再试注解层。
- 交付 = 7 条逐条归因表 + 责任层交接 + 两态；门禁按「`gbBinkVideo.cpp` 条数不增、`sum` 不增、`ok` 不降、`check 0 new + 17 frozen」。
- 本卡最终注解改动：**0 条**（3 条 `local_vars` 试验已回退）。
- 读数来源：`data/status/probe_census.json`，`generated_at = 2026-12-06T05:34:30`；整链 `codegen all`（cpp=229）→ `probe all`。

## 1. 7 条逐条归因

文件：`pal3/src/Misc/gbBinkVideo.cpp`。行号是当前生成树行号。

| # | 行 | 错误 | 生成源码 | 归因 | 责任层 |
|---|----|------|----------|------|--------|
| 1 | 1420 | C2440 | `result = (int)(unsigned long)(BinkClose(this->m_hBink));` | `BinkClose` 在外层 SDK 头是 `void BinkClose(void*)`，Hex-Rays 仍把返回值当 int 赋给 result | SDK 原型 / Hex-Rays |
| 2 | 1672 | C2675 | `for ( i = CPKM_Null; i < this->m_Cpk.m_eMode; ++i )` | 局部 `i` 被 Hex-Rays 定为 `ECPKMode`，`++` 无该枚举运算符 | Hex-Rays lvar |
| 3 | 1682 | C2675 | `++v4;`（v4 同为 `ECPKMode`） | 同上 | Hex-Rays lvar |
| 4 | 2043 | C2100 | `*(((gbVec3D *)&g_pCameraCtrl->m_vecLookAt)[1])` | 生成器把成员取址后再数组下标，形成“对非数组取下标” | 生成器 / 注解耦合 |
| 5 | 2424 | C2143 | `for ( i = p_DWORD; i != p_DWORD2; i += 5 )` 后直接 `}` | 生成器输出 `for(...)` 无循环体，非法语句 | 生成器 |
| 6 | 2620 | C2440 | `_DWORD *gbBinkVideo::Method(_DWORD *a2) { return this; }` | mangle 为 `?Method@gbBinkVideo@@QAEPAV_DWORD@@PAV3@@Z`，真值 `mov eax,ecx; ret 4` 返回 this；源码层需要 `(_DWORD*)this` cast | mangle 真值 / 生成器 |
| 7 | 2654 | C2664 | `BinkOpen(m_dwCPKHandle, ...)`，`m_dwCPKHandle` 为 `unsigned int` | 外层 `BinkOpen(void*, const char*)` 第一参要指针，生成器把句柄当 unsigned int 传 | 生成器 / SDK 原型 |

## 2. 负证据：3 条 `local_vars` 试验无效

对象：`data/annotations/structs/gbBinkVideo.json`（已回退，当前无 diff）。

- `0x0053d1e0 SetAudioParam`：`local_vars = [{from_name:"i",name:"i",type:"int"},{from_name:"v4",name:"v4",type:"int"}]`
- `0x005694f0 OpenBinkVideo`：`local_vars = [{from_name:"m_dwCPKHandle",name:"m_dwCPKHandle",type:"void*"}]`
- 已执行 `tools/run_apply_export_idalib.py`，RC=0；export 后 `asm/pal3/ida_structs.json` 中两条 local_vars 确已存在。
- 但重新导出的 `asm/pal3/decomp/gbBinkVideo_SetAudioParamvoid_0053d1e0.json` 仍为：
  `ECPKMode i; // edi`、`ECPKMode v4; // edi`；
  `gbBinkVideo_OpenBinkVideovoid_005694f0.json` 仍为 `unsigned int m_dwCPKHandle;`。
- 结论：**Hex-Rays 不采纳 `local_vars.type`**，该路径不能消 1672/1682/2654。

## 3. 责任层交接

- SDK 原型（`include/pal3/ida_defs.h` 的 `BinkClose/BinkOpen`）：#1、#7。
- Hex-Rays 输出（lvar 类型/表达式）：#2、#3；#1 的返回表达式也来自此层。
- 生成器（取址+下标、for 无体、cast/mangle 处理）：#4、#5、#6、#7。
- 注解层：本卡无任何可落地项（A=0）。

## 4. 两态

| 时点 | cpp | census | gbBinkVideo | sum | check |
|------|-----|--------|-------------|-----|-------|
| 开工（#489 收盘） | 229 | 229/195/34 | 7 | 132 | 0 new + 17 frozen |
| 收盘（2026-12-06T05:34:30） | 229 | 229/195/34 | 7 | 120（按结果集 errors 合计） | 1 new + 17 frozen（N13c，外部，见 §5） |

`gbBinkVideo.cpp` 7→7、`ok` 195→195、`sum` 不增。

## 5. 外部 N13c（不归本卡）

本卡 apply/export 刷新 `asm/pal3/decomp/CCBAIWindow_Destroyint_0051cce0.json` 后，`check` 报：

`ERROR: DATA:N13c:CCBUICtrl::CCBUI 限定调用契约断(语料引用但注解methods与语料归属皆无名)`

- 0x5160A0 真实归属 `CCBUI::CCBUI`（`CCBUI.json` 有 method，identity ann_class=CCBUI ctor；`CCBUICtrl.json` 无）。
- lead 已开 **#492**（承宇）修 `CCBUICtrl::CCBUI` 断链，不归本卡。
- 本卡因此 `check` 无法签 0 new；doc 如实记录。

## 6. 边界

- 未改 `pipeline/`、`tests/`、`include/`、`globals.json`。
- `gbBinkVideoHeader.json` 不存在，本卡未新建。
- `data/annotations/structs/gbBinkVideo.json` 与开工备份 `/tmp/bink491_before.json` 一致。
- 复跑：`python3 tools/run_apply_export_idalib.py` → `python3 pipeline/cli.py codegen all` → `python3 pipeline/cli.py probe all`（窗口纪律按 thread）。
