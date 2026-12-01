# dtor 形槽名缺 flag 热修（#253）

## 0 结论
- `PalScriptWaitObj` 槽0 `0x0044ab40` 名 `~UICaption_44a7d0` 命中 `emit_headers.py:3392-3394` 的「dtor 形名但 flags 缺 dtor」硬断言，codegen 中止。
- 修：名改 `~UICaption`、加 `"flags":["dtor"]`、`product_of:"0x0044a7d0"`；`name_note` 补语义。
- 修后 `codegen all` **rc=0**，`pal3/src/Misc/PalScriptWaitObj.cpp` 已生成；**全树 cpp=229，不是卡面写的 234**（原因见 §4，属语料刷新，不是本卡回归）。

## 1 故障原文
```
RuntimeError: generate_header(PalScriptWaitObj): 槽0x0044ab40 名呈dtor形态('~UICaption_44a7d0')但flags缺dtor——身份标注缺失(注解bug), 先修flags再跑
```

## 2 二进制事实（0x44AB40 与 0x44A7D0）
```
0x44ab40: 83 e9 44   sub ecx,0x44      ; 第二基子对象（PSWO+0x44）adjustor
0x44ab43: e9 88 fc ff ff  jmp 0x44a7d0 ; → UICaption 标量删除 dtor
0x44a7d0: 56        push esi
0x44a7d1: 8b f1     mov ecx,esi
0x44a7d3: e8 18 00 00 00  call 0x44a7f0
0x44a7d8: f6 44 24 08 01   test byte ptr [esp+8],1   ; operator delete 标志
```
⇒ 0x44AB40 是 **UICaption 第二基子对象的析构器 adjustor thunk**，不是 `PalScriptWaitObj` 自有析构器；名用 `~UICaption` 是语义名，`flags=dtor` 供守卫识别。

## 3 改动
`data/annotations/structs/PalScriptWaitObj.json`：`0x0044ab40` 条目由 `~UICaption_44a7d0`（无 flags）改为 `~UICaption` + `flags:["dtor"]` + `product_of:"0x0044a7d0"`；`name_note` 追加「子对象 dtor/第二基 adjustor thunk/非自有析构器」。
`grep -rn '~UICaption_44a7d0' data/annotations/` = **0**。

## 4 为什么是 229 而不是 234
`find pal3/src -name '*.cpp' | wc -l` = **229**。与 234 的差来自 3 个类，均非本卡：
| 类 | 注解 methods | ida_structs methods | 结论 |
|---|---|---|---|
| `ScriptObj` | 0 | 0 | 无方法体可发射 |
| `EffAudioNode` | 0 | 0 | 无方法体可发射 |
| `scScriptInstance` | 1 (`0x44e980 Update`) | 1 | ICF `shared_impl`（与 `UIEmote::OnVisible` 同址合并），体已由 UIEmote 发射 |
依据：`asm/pal3/ida_structs.json`（mtime 2026-12-01 18:54，即 #250 的 `apply→export` 刷新）里三类 methods 计数如上；对照 `data/annotations/structs/*.json` 同名条目一致。`PalScriptWaitObj.cpp` 本次已正常生成，其缺失已消除。

## 5 门禁
```
codegen all                 rc=0
find pal3/src -name '*.cpp' 229
check_annotations 末行      0 new errors + 22 frozen(advisory), 112 warnings — PASS
```
`probe` 未跑（卡面要求跑，但 probe 读数依赖整树稳定、且 #250 正在取数；按纪律留待 lead 排期，不并发抢树）。

## 6 边界
- 只改 `data/annotations/structs/PalScriptWaitObj.json` + 本 doc；没改 `pal3/src`、没跑 apply/export、没 rebaseline。
- 234 目标若仍要求，需先解释 3 类空方法体的来源（改注解/改 ida 语料），不在本卡写域内。
