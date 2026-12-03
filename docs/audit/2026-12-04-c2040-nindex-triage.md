# C2040 `nIndex` 7 条：类型/归属根因取证（#385）

- 日期：2026-12-04
- 卡：#385（`tsk_01M8YHEWKQAJHFAEYWP01Y`），只读
- 写域：`data/status/c2040_nindex_triage.json`、本文件
- 结论：7 处同一个全局 `0x00BFDB84` 被按 `int` 使用，但注解是墓碑 `skip/object_interior`、IDA `_globals` 也是 `type=skip`，生成器回退为 `void * nIndex` ⇒ 全部 C2040。**一处修复（把该地址落成 `int`）可消全部 7 条**；根因分类为「全局缺失」（不是 decomp 变量类型错，也不是某个成员类型错）。

## 1. 7 条清单

当前 `probe_census.json` 的 C2040 里含 `nIndex` 的是 6 条；第 7 条 `free_functions.cpp:1476` 是同一根因但当前**不报 C2040**（`nIndex <= 0` 与整数 `0` 比较是合法的空指针常量比较），按卡面 7 条一并列出并标注。

| # | unit:line | 函数 | 当前错误 | 判定 |
|---|---|---|---|---|
| 1 | `pal3/src/Scene/Scene.cpp:65` | `Scene::Render2(void)` | `'<' : 'int' differs in levels of indirection from 'void *'` | C2040 |
| 2 | `pal3/src/Script/ScriptSystem.cpp:101` | `ScriptSystem::Cleanup(void)` | 同上 | C2040 |
| 3 | `pal3/src/free_functions.cpp:1476` | `NPCAnimUpdate(float)` | **无 C2040**（0 为空指针常量，比较合法） | 同根，非错误 |
| 4 | `pal3/src/free_functions.cpp:1511` | `NPCAnimUpdate(float)` | `'<' : 'int' differs ... 'void *'` | C2040 |
| 5 | `pal3/src/free_functions.cpp:1518` | `NPCAnimUpdate(float)` | 同上 | C2040 |
| 6 | `pal3/src/free_functions.cpp:1521` | `NPCAnimUpdate(float)` | 同上 | C2040 |
| 7 | `pal3/src/free_functions.cpp:1543` | `NPCAnimUpdate(float)` | 同上 | C2040 |

源码形：

```cpp
// Scene.cpp:65 / ScriptSystem.cpp:101
for ( i = 0; i < nIndex; ++i )
// free_functions.cpp:1511/1518/1521/1543
if ( v2 >= 0 && v2 < nIndex )      // 1511
while ( v2 < nIndex );             // 1518
for ( i = 0; i < nIndex; ... )     // 1521
while ( v10 < nIndex );            // 1543
```

## 2. 注解键路径与当前类型

| 键 | 当前值 | 证据 |
|---|---|---|
| `asm/pal3/ida_structs.json:_globals["0xbfdb84"]` | `{"name":"nIndex","type":"skip","skip_reason":"annotation"}` | IDA 导出 |
| `data/annotations/globals.json["0x00bfdb84"]` | `{"type":"skip","category":"object_interior","deleted":"归属对象 ctor-anchor@0xBFDB80 承接…","orig_type":"void *"}` | 墓碑条目 |
| `data/annotations/globals.json["0x00bfdb80"]` | `{"name":"g_pScriptObjArray","type":"void **"}` | 锚对象 |
| 生成结果 | `pal3/src/globals.cpp:1224`：`void * nIndex = {0};` | skip 回退 `void *` |

所以不是「decomp 局部变量类型错」——`nIndex` 是全局；也不是某个结构成员类型错——它没有落在任何 `known_members` 偏移上；是 **global 缺失**（墓碑抑制了 int 条目）。

## 3. 二进制用法：全树都按 32 位整数读

`data/status/_disasm_cache.txt` 中 `0x00BFDB84` 的全部引用（共 13 处）都是 `mov reg,ds:0xbfdb84` / `cmp reg,ds:0xbfdb84`：

```asm
0040c790  a1 84 db bf 00   mov eax,ds:0xbfdb84      ; ScriptSystem::Cleanup 循环上界
0040c7ae  a1 84 db bf 00   mov eax,ds:0xbfdb84
0040c7e1  a1 84 db bf 00   mov eax,ds:0xbfdb84      ; Scene::Render2 循环上界
0040c7f9  a1 84 db bf 00   mov eax,ds:0xbfdb84
00410172  8b 15 84 db bf00 mov edx,ds:0xbfdb84      ; InputSystem::ProcessFrame
004102e2  a1 84 db bf 00   mov eax,ds:0xbfdb84
004103c8  8b 0d 84 db bf00 mov ecx,ds:0xbfdb84
0041040a  8b 0d 84 db bf00 mov ecx,ds:0xbfdb84
004105b3  a1 84 db bf 00   mov eax,ds:0xbfdb84      ; NPCAnimUpdate nIndex<=0
004105ff  3b 3d 84 db bf00 cmp edi,ds:0xbfdb84      ; i<nIndex
004106d6  8b 15 84 db bf00 mov edx,ds:0xbfdb84
00410713  8b 15 84 db bf00 mov edx,ds:0xbfdb84
00410740  8b 15 84 db bf00 mov edx,ds:0xbfdb84
```

没有一处把它当指针解引用/取地址；13 处全是 32 位标量读。这是 A 级类型证据：`int`（或 `unsigned int`），不可能是 `void *`。

## 4. 归属：与 `g_pScriptObjArray` 相邻，但不是指针

- `0x00BFDB80` = `g_pScriptObjArray`（`void **`），`0x00BFDB84` 紧随其后 4 字节，`0x00BFDB88` 之后还有 `g_bScriptObjArrayInited` 等独立全局（见 `globals.cpp:1221-1226`）。
- `InitScriptObjArray`（`0x00408B60`）只把 `0x00BFDB80` 作为 `ecx` 传给 `0x00432680`，后者只释放/清零 `[esi]`（`mov eax,[esi]; … mov [esi],0`，不触碰 `+4`）；不能据此证明 `+4` 是对象字段。
- 反向证据：`PtrArray::SetAt/RemoveAt` 以 `(PtrArray *)&g_pScriptObjArray` 调用时会把 `+4` 当 `m_nSize` 写；若 `0xBFDB84` 是独立脚本变量，二者会共享同一槽位——这是需要下一张卡定谳的**布局冲突**，本卡只对「类型」定谳：无论叫 `nIndex` 还是 `g_pScriptObjArray.m_nSize`，它都是 `int`，不是指针。
- 当前 `object_interior` 墓碑把「类型」也一起 skip 掉了，这是 C2040 的直接机制；墓碑可以保留归属说明，但不能把整条 global 的类型置为 skip。

## 5. 建议修复（一处消 7 条）

最小修复：把 `data/annotations/globals.json["0x00bfdb84"]` 从 `type:"skip"` 改为：

```json
"0x00bfdb84": {
  "name": "g_nScriptObjCount",
  "type": "int",
  "category": "game_state",
  "name_note": "0xBFDB84 紧随 g_pScriptObjArray(0xBFDB80)；13 处引用全为 32 位标量读（0x40c790/40c7e1/4105b3/4105ff…），无指针解引用；PtrArray::SetAt/RemoveAt 以 +4 作 m_nSize 写，布局待后续卡定谳。",
  "evidence_level": "A"
}
```

并把 `asm/pal3/ida_structs.json` 侧的 `skip` 同步去掉（apply/export 由后续落地卡负责，本卡只读）。

- 影响面：7/7 条同一符号；预计 `C2040 −7`（当前 26→19；若只算 6 条实际错误则 26→20，第 7 条 1476 本来不报错）。
- 不建议：把 `0x00BFDB80` 直接改成 `PtrArray` 对象——所有 `g_pScriptObjArray[i]` 使用点要改成 `.m_pData[i]`，blast radius 远大于 7 行，且与 `void **` 锚的既有 100+ 使用冲突。
- 未落地：本卡只读，未改注解/生成器，未跑 codegen/match。

## 6. 聚合表

| 字段/类 | 条数 | 修复 | 预计消除 |
|---|---|---|---|
| global `0x00BFDB84`（`nIndex`） | 7（6 C2040 + 1 同根非错误） | 注解 `skip`→`int` | 6 C2040（第 7 条本无错误） |

## 7. 复跑

```bash
python3 - <<'PY'
import json
c=json.load(open('data/status/probe_census.json'))['s2']
rows=[e for r in c['results'] for e in r['errors'] if e['code']=='C2040']
print(c['ok'], c['total'], len(rows))
for e in rows:
    if 'nIndex' in open(e['unit']).read().splitlines()[e['line']-1]:
        print(e['unit'], e['line'], e['msg'])
PY
grep -n '84 db bf 00' data/status/_disasm_cache.txt
```

## 8. 边界

- 7 条按卡面列；当前 census 实际 6 条 C2040 含 `nIndex`，第 7 条 `free_functions.cpp:1476` 已在 §1 标「同根、非错误」，未虚报成 C2040。
- `0xBFDB84` 是独立计数还是 `PtrArray.m_nSize` 的归属冲突未定谳；本卡只定类型 `int`，归属留给后续布局卡。
