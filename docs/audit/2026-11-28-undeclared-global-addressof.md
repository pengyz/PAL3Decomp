# 未登记全局取址降级：`off_56F314` 触发 C2109 的定谳与修复

- 任务：#76（tsk_01M8EZ9TGK4JN0FG6TFQJY）
- 日期：2026-11-28
- 结论：**数据侧补登记**（`globals.json` 加 `0x0056f314 / const char *[]`），apply→export 后语料恢复为 `off_56F314[v10]`，生成侧 C2109 消失；codegen 未改。

## 1. 病灶层（三问）

1. **病灶在哪一层？** 在 **codegen 的 skip/未登记全局处理**，不在 Hex-Rays、也不在 IDB 类型本身。
   - 语料侧原文是合法的：`asm/pal3/decomp/UITitle_JDHY_LoadDataint_004b2920.json` → `UIPushButton::CreateFromTemplate((UIPushButton *)v11, (void *)(&off_56F314)[v10], v12);`
   - 生成侧被降级：修复前 `pal3/src/Misc/UITitle_JDHY.cpp` → `CreateFromTemplate((void *)(0x56F314)[v10], v12);` ⇒ `C2109: subscript requires array or pointer type`。
2. **消费者读哪个文件/哪条分支？**
   - `pipeline/gen/stages/stage4_substitution.py:1039/1048`：标识符替换先走 `_try_global_name(name)`（`:144`，查 `store.globals_map`，即 `globals.json` 的登记名）。
   - 查不到 → `_try_literal_replacement(name)`（`:68`）：对 `skip_globals` 里的地址读出 dword 字面量。
   - 再进入 `:1081-1091` 的「unary `&` 必须换成数据地址」分支：`_try_literal_address(name)`（`:49-65`，地址在 `store.skip_globals` 即返回 `0x%X` 地址），并把**整个 `&name` 节点**替换成裸地址。于是 `(&off_56F314)[v10]` → `(0x56F314)[v10]`。
3. **报错缺什么信息？** `C2109 subscript requires array or pointer type` 只说明「下标对象不是数组/指针」，不告诉你这个对象本应是**哪张表、元素多大、为什么被降级成整数常量**。判定必须回到 `globals.json` 的登记面与 `skip_globals` 来源（`asm/pal3/ida_structs.json` 的 `_globals`，`type=skip, skip_reason=rdata:compiler_generated`）。

## 2. 为什么已登记全局不被降级、未登记全局被降级

| 全局 | `globals.json` 条目 | `_try_global_name` | 结果 |
|---|---|---|---|
| `off_56F328` | `0x0056f328 / const char *[]`（既有） | 命中 `globals_map` | 保留名字；`emit_cpp.py:430-448` 发 `extern const char * off_56F328[];` ⇒ `off_56F328[v10]` 合法 |
| `off_56F314` | 修复前**无**条目 | 返回 None | 走 literal→address 分支 ⇒ `(0x56F314)[v10]` |

证据：`asm/pal3/ida_structs.json` `_globals["0x56f314"] = {name:"off_56F314", type:"skip", skip_reason:"rdata:compiler_generated"}`；同一函数下一行 `off_56F328[v10]` 编译正常，是最直接的对照。

## 3. 数据真值（A 级二进制证据）

`0x56F314` 与已登记的 `0x56F328` 是**同一张递减字符串指针表**，起点 `0x56F310`：

```
0x56F310: b4 36 5d 00 6c 0a 5b 00 50 0a 5b 00 34 0a 5b 00   -> 0x5D36B4, 0x5B0A6C, 0x5B0A50, 0x5B0A34
0x56F314: 6c 0a 5b 00 50 0a 5b 00 34 0a 5b 00 18 0a 5b 00   -> 0x5B0A6C, 0x5B0A50, 0x5B0A34, 0x5B0A18
0x56F328: dc 09 5b 00 bc 09 5b 00 9c 09 5b 00 7c 09 5b 00   -> 0x5B09DC, 0x5B09BC, 0x5B099C, 0x5B097C
```

元素均为 `0x5B0xxx` 段字符串指针，步长 4 ⇒ 元素类型 `const char *`。

代码引用点（`data/status/_disasm_cache.txt`）：
- `0x4B2527`：`mov ecx,DWORD PTR [ebp+0x56f314]`（`StateUI::SaveData` 0x4B2470）
- `0x4B26AE`：`mov edx,DWORD PTR [ebp*4+0x56f314]`
- `0x4B2B7B`：`mov ecx,DWORD PTR [edi*4+0x56f314]`（`UITitle_JDHY::LoadData` 0x4B2920）

三处都把元素当 `UIPushButton::CreateFromTemplate` 的模板指针传入，与 `off_56F328` 同用途。

## 4. 修法与取舍

**采用：补登记**（`data/annotations/globals.json` 新增 `0x0056f314`，`type="const char *[]"`，`category="ptr_table"`，source 写 A 级 hexdump 与引用点）。

- apply（`pipeline/ida/apply_annotations.py:3400-3414`）把 IDB 类型从 tombstone `_DWORD` 设为指针数组；export 后 Hex-Rays 自然发 `off_56F314[v10]`（实测：`UITitle_JDHY_LoadDataint_004b2920.json`、`StateUI_SaveDatavoid_004b2470.json` 都变干净）。
- 生成侧：`pal3/src/Misc/UITitle_JDHY.cpp:2092` = `CreateFromTemplate((void *)off_56F314[v10], v12);`；`pal3/src/globals.h:2177` = `extern const char * off_56F314[]; // 0x56f314`。

**不做 codegen 路线**：`&未登记全局 → 地址常量` 对**标量** skip 全局是正确降级（标量没有可发的类型）；要让它在下标上下文可编译，只能猜元素类型（`int*` / `void**` / `char**`）。当前树里该形态的下标点只有本处，而数据侧有确切类型与同表先例；猜类型会对其它 skip 表引入静默错字节（编译过、语义错），与本仓「编译错误是标注错误表象」的原则相反。

## 5. 验证（独占窗口，提交时实测）

- `ps` 起止：无 `cli.py` / `idat` 进程。
- `python3 tools/run_apply_export_idalib.py` → rc=0（apply rc0；export 3584 函数 / 904 结构）。
- `python3 pipeline/cli.py codegen all --skip-probe` → **rc=0**（715 headers / 228 cpp）。
- `python3 pipeline/cli.py probe all` → census `2026-11-28T01:25:25`：**229 单元 / ok 164 / fail_own 65 / 总错误 556**；`pal3/src/Misc/UITitle_JDHY.cpp` = **ok, errors=[]**。
  - 卡面线：≥229 单元 / ok≥160 / 总错误≤584 ⇒ 三项均满足。
  - probe rc=1 来自回归检测口径：`新失败 0`、`[vanished] CCCTData.cpp`（#58 预期变更）、`真新增 2`族 = `SaleUI.cpp` C2107/C2102 与 `PAL3.cpp` `ReadSectionAsInt` C2660×7，均归因到他人未提交改动（`SaleUI.json` 的 `unsigned char[168]` 拆分、`functions.json` 签名），非本卡；同轮 `已修复 6`（含 `StateUI.cpp` 6→4）。
- `python3 pipeline/cli.py match` → rc=0：`L1 202→204`、semantic 12→12、population `1215/1328→1234/1349`、coverage `99→101`；`s4_baseline` 无 `rebaseline` 键。
- `python3 pipeline/cli.py check` → **rc=0**：`0 new errors + 34 frozen(advisory) — PASS`（删除 literal_pool 噪声条后）。

## 6. 写域与残留

- 本卡改动：`data/annotations/globals.json`（+7 行，单条目）；`asm/pal3/{ida_structs.json,decomp/*}` 为 apply/export 产物（`asm/` 被 `.gitignore` 忽略）；`pal3/src` 为生成物（不跟踪）。`pipeline/gen/` 未改。
- **相邻改动（1 条，已单独标注）**：`data/annotations/literal_pool.json` 删除 `0x0056f314` 自动噪声条目（`{ida_name:"al", type:"char[4]", _value_preview:"l\n[", _auto:true}`，把指针表字节 `6c 0a 5b 00` 当 4 字节字符串）；`_meta.total` 6418→6417。理由：该条与 `globals.json` 的 `POOL-GLOBAL-MUTEX`（`pipeline/check_annotations.py:935`）互斥，而它是 `_auto:true` 的错误抽取（同表 0x56F300/0x56F308/0x56F318 全是同类垃圾）。删除后 `cli.py check` = `0 new errors + 34 frozen(advisory) — PASS`（rc=0）。该文件不在卡面写域，属**最小必要相邻改动**，已在本卡 thread 上报备；如需撤销，恢复该条目即可（不影响 globals 侧修复）。
- **残留 2（非本卡）**：`pal3/src/UI/StateUI.cpp` 仍有 4 条既有错误（`RenderObjectScene` 参数个数等），修复前后为 6→4，本卡只减少不新增。
