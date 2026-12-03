# 全局≡结构体成员：地址重叠检测与分解（#357）

## 0. 结论

- **A（`#define 别名 (Owner.member)`）否决**：那只是把第二个名字偷偷定义出来，存储仍有两个 C++ 对象、引用面仍可经别名走；用户裁定改为**检测+分解**：同一地址只保留一个 C++ 对象，引用直接改写成 `owner.member`。
- 机制建立在既有 `struct_instances` 范围表与 `_resolve_offset` 之上，新增唯一读点 `pipeline/gen/global_overlap.py`；`g_apSceneScriptPtrs` 一例落地。

### 0.1 A/B 取舍（VC6 链接与初始化风险）

| 方案 | 做法 | 链接风险 | 初始化顺序风险 | 结论 |
|---|---|---|---|---|
| A：`#define 别名 (Owner.member)` | 预处理期文本替换 | 不产生第二对象，但宏名会污染所有同名标识符，`&别名`/函数重载/模板实参处易被不必要地展开；被展开成 `(a,b)` 形时在逗号表达式上下文会改变语义 | 宏不创建对象，初始化顺序不变 | **用户否决**：只是把第二个名字藏起来，存储语义仍是别名而非分解 |
| B：引用期分解（本卡） | 代码生成期把 `Y` 改写为 `Owner.member`，`globals.cpp/h` 不再定义/声明 Y | 不产生第二个对象 ⇒ 无重复符号；`extern` 删除后仅剩 owner 一份定义 | owner 的构造/零初始化仍按原顺序发生；视图地址不再有独立初始化 | **采用**：同一地址只有一个 C++ 对象，未命中/指针/类型不兼容一律不动（返回 None 保持原样） |

B 的未命中处理：`resolve_named_global` 对「自身是实例起点 / 偏移未命中成员 / 类型不兼容」三种情况返回 None，发射层不跳过定义、引用不改写 ⇒ 不会出现悬空引用。

## 1. 机制（现状与缺口）

既有分解链：

- `pipeline/gen/data.py:502-525`：`struct_instances=[(base,end,name,type)]`，由 ida `_globals` 的 struct/数组全局按 sizeof 生成；
- `pipeline/gen/stages/stage4_substitution.py:150-182`：`_try_global_name` 对 `dword_/stru_` 与具名全局做「地址落 owner 范围 → `_resolve_offset(gtype,offset)`」；
- `pipeline/gen/stages/stage5_fixup.py:2044-2058`：`_resolve_stru_overlap` 把 `stru_X.m` 文本改写为 `((T*)&global)->m`。

缺口：没有统一的「全局 Y 落 owner 范围且偏移**精确命中成员**」检测表；`overlaps_with` 只是 check 的静默白名单（见 #359），发射层不消费。

新增 `pipeline/gen/global_overlap.py`（120 行）：

- `member_at_offset(store,type,offset)`：成员精确命中，支持数组/嵌套（`.m`、`.arr[1]`）；
- `build_overlap_table(store)`：枚举 `alias/owner/offset/path/member_type`，跳过 owner 自身起点，**要求类型兼容**（文本等价或 32 位整型族；指针按基底）；
- `resolve_named_global(name,addr,store)`：具名全局 → `owner.path`，自身实例/未命中返回 None。

接线：

- `stage4_substitution.py` 具名全局分支改为调 `resolve_named_global`（行为不变，删掉原内联实现，避免双副本）；
- `emit_headers.py:5844` 起 `_should_skip_global()` 对分解视图返回 True；globals.h 同集合跳过 extern；开关 `PAL3_NO_GLOBAL_OVERLAP=1` 仅用于两态对照。

## 2. 地址同一性（二进制证据）

- `g_ScriptSystemData` @ `0xd8b318`，`ScriptSystemData` sizeof `4128=0x1020`；
- `0xd8b318 + 0x1010 = 0xd8c328 (g_apSceneScriptPtrs)`；
- `ida_structs['ScriptSystemData'].data_members` 在 `0x1010` 有 `m_CmdObjArray0: PtrArray`（16B），`PtrArray` 成员 `m_nSize/m_nMaxSize/m_nGrowBy/m_pData`；
- **读指令原文**（`objdump -d -M intel original/PAL3.exe`）：`0004323e2: a1 28 c3 d8 00  mov eax,ds:0xd8c328`（位于 `StopSceneScripts` 0x4323c0 内）；同函数另有 `00043226e: 8b 15 28 c3 d8 00  mov edx,DWORD PTR ds:0xd8c328`、`00043241e: 8b 15 28 c3 d8 00`。这三个绝对地址读 = `m_CmdObjArray0` 起点 = `m_pData`（PtrArray @0），与「`g_ScriptSystemData 0xd8b318 +0x1010`」逐字节对齐。
- 另有一处取址指令：`00076263: b9 28 c3 d8 00  mov ecx,0xd8c328`（把 `PtrArray *` 作 this 传入）。
- 扫描 `_globals`（51 个 struct 实例）全库：语义名全局落范围且偏移精确命中成员 **14 条**；按类型兼容过滤后分解集 **8 条**：

| alias | owner | offset | path | member type |
|---|---|---|---|---|
| g_apSceneScriptPtrs | g_ScriptSystemData | 0x1010 | `.m_CmdObjArray0` | PtrArray |
| KEEP_dword_0205C | g_ScriptCounters[0] | — | `.nResourceID` | int |
| dword_17AA450 | g_RoleSystemCombat | — | `.dword_17AA450` | int |
| dword_DBA134 | g_gamefrm | — | `.m_nSaveSlot` | int |
| flt_D8BBC0 | g_ScriptSystemData | — | `.m_fTimerA` | float |
| flt_D8BEF0 | g_ScriptSystemData | — | `.m_fTimerB` | float |
| unk_D8B628 | g_ScriptSystemData | — | `.m_mapPlayer[2]` | SceneMapPlayer |
| unk_D8B7B0 | g_ScriptSystemData | — | `.m_mapPlayer[3]` | SceneMapPlayer |

其余 6 条（`g_vRotateAxis`→int 成员、`g_UIListBoxDlg`/`g_UISceneMapDlg`/`g_CCBEditorInst` 等）成员类型与全局类型不兼容（视图/字节 blob），按「不冒充」原则不分解，留给「视图待分解」清单（#359）。

## 3. 落地一例：g_apSceneScriptPtrs

两态（同注解，仅开关）：

- A（`PAL3_NO_GLOBAL_OVERLAP=1`）：`globals.cpp` 有 `PtrArray g_apSceneScriptPtrs;`，`globals.h` 有 `extern PtrArray g_apSceneScriptPtrs;`
- B（默认）：两处均无；`globals.cpp` 定义数 `3004 → 2996`（−8：上表 8 条），`globals.h` 同 8 条 extern 消失、`#include "Misc/SceneMapPlayer.h"` 随之消失。

引用侧（B）：`pal3/src/Script/PalScriptMgr.cpp:3245` 等为

```
for ( i = g_ScriptSystemData.m_CmdObjArray0.m_pData; ; i += 4 )
```

全树 `g_apSceneScriptPtrs` 引用 0 处（`grep -rn`）。

## 4. 读数（2026-12-03 16:0x）

- `tree_sha` 差异逐文件归因（A→B，三文件）：
  - `globals.cpp`：8 条分解视图（g_apSceneScriptPtrs、KEEP_dword_0205C、dword_17AA450、dword_DBA134、flt_D8BBC0、flt_D8BEF0、unk_D8B628、unk_D8B7B0）的定义被 `_should_skip_global()` 跳过，定义数 3004→2996；
  - `globals.h`：同 8 条 `extern` 被跳过，`#include "Misc/SceneMapPlayer.h"` 因不再有任何该类型视图引用而一并消失；
  - `_manifest.json`：仅 `generated_at` 时间戳与清单随重生成变化，非语义差异。


- `python3 pipeline/cli.py probe all`：**A = B = 229 单元 / ok 180 / sum 408 / C2784 0**；
- 逐单元 diff（A vs B）：**0 条差异**；
- `python3 pipeline/check_annotations.py` 尾行：`0 new errors + 19 frozen(advisory), 110 warnings — PASS`；
- `tests/test_global_overlap.py`：**6 passed**（同址命中/自身实例/范围外/未命中/表只列命中/嵌套数组）；
- `tree_sha`（`/tmp/tree_sha.py`，排除 `_manifest.json`）：A `0e4e0df6a984a07717645d57fa519267fa16dce305f344f3ac8021a57545cb9e`，B `32c65e6878d241953fc7208795c2269e637c6a1813f558beac7d1adc57dc1df2`；
- `diff -rq /tmp/treeA357 pal3/src`：仅 `_manifest.json`、`globals.cpp`、`globals.h` 三处——即本机制的全部产物面。

## 5. C2784 与本卡的关系

`C2784` 在本树已为 **0**，来源是注解层把 `g_apSceneScriptPtrs` 类型改为成员真型 `PtrArray`（decomp 原生给成员数组访问 `m_pData[i]`），不是新文本规则；本卡不新增任何 C2784 文本规则。

## 6. 未完成 / 边界

- `overlaps_with` 的退役（schema banned、check 结构判据、数据清理）按 lead 拆分进 **#359**；本卡已把 check 的旧白名单分支替换为结构判据（成员命中=合法、未命中静默），#359 再补「视图待分解」WARN 与数据清理收口。
- 未分解的 6 条（类型不兼容视图）需要各自的成员建模/字节 blob 建模，逐卡处理。
- 注解 `g_apSceneScriptPtrs.type` 改为 `PtrArray` 是「全局视图的类型跟随成员」，与分解机制配套；`globals.cpp` 不再定义它。
