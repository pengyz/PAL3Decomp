# tagStageSubTask 三个「函数指针槽」复核：注解落地 0

- census `2026-12-06T07:47:52`：229/195/34/0，sum=114；`CCBStage.cpp` 17 条。
- check：`0 new errors + 17 frozen(advisory), 44 warnings — PASS`。
- 本卡实验已回退：`git diff data/annotations/structs/tagStageSubTask.json` 空；binary_size 80 未变。

## 1. 三条错误的对象不是「三个成员槽」

| 行 | code | decomp 事实 | 对象 |
|---|---|---|---|
| 5247 | C2440 | `unsigned int v21;` / `unsigned int (__thiscall *v30)(CCBStage *__hidden, int);` | **局部变量** v30/v21 |
| 5249 | C2440 | 同上，`v21` 被强转成 `v30` 类型 | **局部变量** v21 |
| 8302 | C2440 | `int (__thiscall *nEffLinker)(char *, int);`，`nEffLinker = (int (__thiscall *)(char *, int))this->...nEffLinker;` | **局部变量** nEffLinker |

`SetupCombatAction`（decomp `CCBStage_SetupCombatActionint_005015c0.json`）第 30 行把 v30 声明为独立函数指针，第 193/218/263 行从 `CCBStage::ProcTurnToRole`/`ProcUseRecoverItem` 取方法地址赋给它；第 267 行再作为参数传 `GetProperCurAction`。整个过程不读写 `tagStageSubTask` 的三个成员。

`FindFreeSlot`（decomp `CCBStage_FindFreeSlotint_0050b430.json`）第 15 行声明局部 `int (__thiscall *nEffLinker)(char *, int)`，第 44 行从 `m_aTask[0].SubTask[2].nEffLinker` 取值，第 46 行直接 `nEffLinker((char*)this+..., a2)`。

## 2. 唯一的真函数指针槽：`nEffLinker@0x38`

二进制 `CCBStage::FindFreeSlot 0x0050B430`（`data/status/_disasm_cache.txt`）：

```
50b4a5: 8b 01                 mov eax,DWORD PTR [ecx]        ; ecx = esi+0x190
50b4a7: 85 c0                 test eax,eax
50b4a9: 74 c3                 je 0x50b46e
50b4ab: 8b 4c 24 08           mov ecx,DWORD PTR [esp+0x8]    ; a2
50b4af: 51                    push ecx
50b4b0: 8b 8e 94 01 00 00     mov ecx,DWORD PTR [esi+0x194]
50b4b6: 03 ce                 add ecx,esi
50b4b8: ff d0                 call eax                       ; 调 nEffLinker
```

- `[esi+0x190]` 是 `tagStageSubTask` 的 `nEffLinker`（SubTask[2]，基址 +0x38）；
- `[esi+0x194]` 是紧邻的 `bEff1Started`，被当作对象偏移加到 `this` 后作 `ecx` 传入；
- `ff d0 call eax` 证明该槽存的是可调用地址，类型不是 `int`。

## 3. 为什么改成函数指针仍不消错

实验：`nEffLinker` 的 `type` 从 `int` 改为 `int (__thiscall *)(char *, int)`，apply/export + codegen 后：

- 生成头 `pal3/src/Misc/tagStageSubTask.h:21` 变成 `int (*nEffLinker)(char *, int);`（`__thiscall` 被丢掉，普通函数指针）；
- 生成 cpp 8303 行变成 `nEffLinker = this->...nEffLinker;`（不再加 `&`）；
- 但局部 `nEffLinker` 被生成器声明成 **成员函数指针** `int (CCBStage::*)(int)`（同函数体里的 `->*nEffLinker` 调用形），于是 8302 仍报：
  `C2440 '=' cannot convert from 'int (__cdecl *)(char *,int)' to 'int (__thiscall CCBStage::*)(int)'`。

- 17 条完全不变（census 07:19:25 与 07:47:52 均 17）。
- 因此不是成员类型单点问题；修法在生成器：独立函数指针局部（`__thiscall *` 带显式对象首参）不应被转成成员函数指针。5247/5249 同理。

## 4. 结论

- 卡面「三个函数指针槽」不成立：三条错误对应 **v30/v21/nEffLinker 三个局部变量**，不是 `tagStageSubTask` 的三个成员。
- `tagStageSubTask` 只有一个真函数指针槽 `nEffLinker@0x38`，且改其类型无法消错（生成器局部类型转换）。
- 注解落地 0；17→≤14 不可达。去向：三条全部转生成器读形/局部类型规则（与 #436/#429 同类）。

## 5. 复跑

```
python3 pipeline/cli.py check
python3 pipeline/probe_compile.py all
python3 -c "import json;c=json.load(open('data/status/probe_census.json'));print(c['generated_at'],c['s2']['total'],c['s2']['ok'],sum(len(r['errors']) for r in c['s2']['results']))"
git diff --stat data/annotations/structs/tagStageSubTask.json
```

## 6. 边界

- `git diff data/annotations/structs/tagStageSubTask.json` 空（实验已还原）；binary_size 80。
- 未改 `pipeline/gen/**`，未 waive。
- 生成树已按还原后的注解重新 apply/export + codegen + probe（07:47:52），非旧快照。
