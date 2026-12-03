# C2784 族根因：PtrArray 缺 capacity（注解层改名判定，#340 第一段）

日期：2026-12-03　范围：只读判定与方案，零落地
关联：#338（C2784 豁免）、#341（占 `data/annotations/structs/`）、#342（落地）

## 0 结论

**SDK 头正确，注解层成员名错误。** 布局三方一致 16B，差异只在成员名/语义；正确的三行应为
`m_nSize@0x4 / m_nMaxSize@0x8 / m_nGrowBy@0xc`（0x0 `m_pData` 不动），不应把 SDK 头改回 `capacity`。

## 1 三源一致证据

| 来源 | 内容 |
|---|---|
| `include/pal3_structs.h:528` | `struct PtrArray { void **m_pData; int m_nSize; int m_nMaxSize; int m_nGrowBy; }` |
| `thirdparty/PAL3patch/src/PAL3patch/include/PAL3patch/pal3.h:333` | 同上（PAL3 实测头） |
| `thirdparty/PAL3patch/src/PAL3Apatch/include/PAL3Apatch/pal3a.h:45` | 同上（PAL3A 实测头） |
| `data/annotations/structs/PtrArray.json` | `m_pData@0 / capacity@4 / m_nSize@8 / m_needscriptdel@0xc`，`capacity` 条目自带 `audit.level=contradicted`（304 站点 / 5 矛盾） |

## 2 语义判据（为什么 `capacity@4` 是 size）

- 生成树里 `.capacity` 的用途是「追加下标 / 循环上界 / 计数赋值」，例如 `pal3/src/Misc/CCBUICtrl.cpp:128` 把计数赋给 `m_childs.capacity`；这是 **size** 语义，不是 max。
- 标准 CArray 布局即 `pData / nSize / nMaxSize / nGrowBy`；两套第三方实测头独立重建为同形。
- 注解把 `m_nSize` 放到 0x8，等于把 maxSize 位解释成 size；`m_needscriptdel` 落在 growBy 位，名字也是错的。

## 3 `.capacity` 引用面统计（只读，2026-12-03 06:41）

- `asm/pal3/decomp/*.json`：含 `.capacity` 的 **368 次，分布 107 个文件**。
- 最高频接收者：`m_childs.capacity` **246 次**；其余为局部 `v40.capacity`(6)、`m_scriptMain.capacity`(8)、`pResult.capacity`(3)、`items.capacity`(1)。
- `data/annotations/structs/*.json` 中含 `"capacity"` 的只有 `PtrArray.json` 一个文件 ⇒ 改名作用域封闭，不会误改别类。

## 4 两态方案（实测待 #342）

1. 改 `data/annotations/structs/PtrArray.json` 三成员名（保留 0x0；`binary_size` 16 不变；source 引 §1 三证）。
2. `apply→export` 让 decomp 成员名跟上（IDB 写回注解名）。
3. `codegen all` 两态对照：改前/改后各一轮，记录 `ok / sum_errors / 树 sha`。
4. 验收判据：`grep -rho '\.capacity' asm/pal3/decomp/*.json | wc -l` = **0**（预期从 368 归零）、C2784 计数 15→0（若 C2784 全由该成员名驱动）、`ok` 不降、`ok→fail=∅`。
5. 回退：`git checkout data/annotations/structs/PtrArray.json` + 重跑 apply/export/codegen。

**预期读数（非实测）**：C2784 15 条/2 单元应清零；`ok` 不低于当前 229 树上的 180–182 区间；`_manifest` 之外生成文本大面积改名（语义不变，tree sha 必变）。

## 5 边界与未做

- 本卡不做落地、不跑管线（写域被 #341 占用 6 次 `E_CONFLICT`）；实测由 #342（`blockedBy=#341`）在干净窗口执行。
- 06:53 apply/export、06:59 probe181 都是 #341 在途读数，本卡不引用为基线。
- 未改 SDK 头、未保留双名、未动其它 struct。

## 5. 两态读数（#342，独占窗口 07:55–08:25）

| 态 | 时间 | total | ok | fail_own | sum | 说明 |
|---|---|---|---|---|---|---|
| A（`capacity`） | 2026-12-03T07:56:26 | 229 | **182** | 47 | **451** | #343 链结束后的干净树 |
| B（改名后） | 2026-12-03T08:05:52 | 229 | **181** | 48 | **453** | 本卡改名 |
| A 复建 | 2026-12-03T08:13:02 | 229 | 182 | 47 | 451 | 窗口内复测，确认 A 可复现 |
| B 复建 | 2026-12-03T08:19:26 | 229 | 181 | 48 | 453 | 窗口内复测，确认 B 可复现 |

`.capacity` 引用面：`asm/pal3/decomp/*.json` **368 处/107 文件 → 0/0**；改名后 `m_nMaxSize` 出现 303 次、`m_nGrowBy` 223 次。

**B 态不达标**：`ok −1 / sum +2`。差分失败集：`newfail=['pal3/src/Misc/PtrArray.cpp']`，`recovered=[]`；该单元仅两条：

```
pal3/src/Misc/PtrArray.cpp:527: C2440: '=' : cannot convert from 'unsigned long [5]' to 'int *'
pal3/src/Misc/PtrArray.cpp:533: C2440: '=' : cannot convert from 'unsigned long [5]' to 'int *'
```

根因（同窗口对照）：A/B 的 decomp（`PtrArray_ParseStringPairvoid_00411290.json`）除成员名外**文本同形**（`_DWORD v42[5]`、`int *p_m_nSize` vs `int *p_m_nMaxSize`）；但生成码 A 是 `p_m_nSize = (int *)v42;`、B 是 `p_m_nMaxSize = v42;` —— 生成器对「裸标识符赋给指针」的铸型判断随成员名变化（A 有铸、B 无），不是注解/布局问题。此判据在 `pipeline/gen/`，不在本卡写域。

**建议**：①随 #342 一起回滚改名（恢复 `capacity`，B→A）；或②另卡把生成器该铸型判据改为不依赖名字（`pipeline/gen/`，附最小反例）。本卡不硬改注解凑达标。

## 6. 并发与窗口记录

- 07:39/07:45/07:50 连续他卡 apply/export/codegen 与我的 A 态回退撞车（`RuntimeError: Function requires a database`），`PIPELINE.lock` 无人遵守；
- lead 07:52 批窗口 07:55–08:25；窗口内四轮读数如上；08:19 收尾，写域内仅 `PtrArray.json`（B 态）+本 doc，未 commit。
