# N12 裸 `Method` 漏判：6 条逐条裁决与判据补充

- 卡：#327（`tsk_01M8VV7DFMQYYY3V41AZZC`），零生成树改动、零 census 变化。
- 写域：`pipeline/check_annotations.py`、`pipeline/test_n12_names.py`、`data/annotations/structs/`（仅这 6 条）、本 doc。
- **写域现场口径**：`git status --porcelain data/annotations/structs` 当时有 **24 个 M**；其中**本卡只改 6 个文件**（`CUtil`/`CEffSParticle`/`CCBMagicWindow`/`gbBinkVideo`/`gbChain1DNode`/`CCBLineupWindow`），其余 **18 个 M 是在途并发卡的写盘状态**（如 #303 等），不是本卡改动。

## 0. 复现

```
grep -rn '"name": "Method"' data/annotations/structs/*.json | wc -l   # 6
python3 pipeline/check_annotations.py | grep -c 'N12.*Method'          # 0（漏判）
```
6 条分别落在 `CUtil`、`CEffSParticle`、`CCBMagicWindow`、`gbBinkVideo`、`gbChain1DNode`、`CCBLineupWindow`。

## 1. 裁决表

| 类@地址 | 现名 | 对应生成文本（改前 pal3/src） | 证据（asm/decomp） | 裁决 | 处置 |
|---|---|---|---|---|---|
| `CUtil@0x005231f0` | Method | `Combat/CUtil.cpp:88 void CUtil::Method()` | `sub_5231F0` 释放 m_pScreenMode/m_pBattleSystem/m_pListView 等；`sub_5231D0`（vtable `.rdata:00570608`）调它后 `operator delete` | 占位（删除式析构伴生） | 改名 `~CUtil` + `flags:["dtor"]` |
| `CEffSParticle@0x004c2850` | Method | `Effect/CEffSParticle.cpp:32 int CEffSParticle::Method()` | 3 指令：`mov edx,[esp+arg_4]` / `lea ecx,[edx+ecx-0Ch]` / `call [esp+arg_0]`，被 `.rdata:0056F5DC/0056F66C` 引用 | 非源码方法（adjustor/转发 thunk） | 改名 `ForwardToCallee`（不改结构） |
| `CCBMagicWindow@0x0051bab0` | Method | `Combat/CCBMagicWindow.cpp:56 void CCBMagicWindow::Method(int nVal)`（调用点 `CCBRoleState.cpp:1639/1641/1650/1655`） | `for i=1..6: sub_51B9F0(this,i,nVal,&out)`，取 out 最大者返回 index | 占位（真实方法，语义可证） | 改名 `FindMaxMagicSlot` |
| `gbBinkVideo@0x0053f4c0` | Method | `Misc/gbBinkVideo.cpp:2624 _DWORD *gbBinkVideo::Method(_DWORD *a2)`；调用 `TextureLib.cpp:434` | `mov eax,ecx; mov [eax],off_570A58; retn`；mangle `?Method@gbBinkVideo@@QAEPAV_DWORD@@PAV3@@Z` | **合法**：真实符号名就叫 `Method` | 保留 `Method`，补 `mangled_name` 证据，N12 豁免 |
| `gbChain1DNode@0x004b7090` | Method | `Misc/gbChain1DNode.cpp:11 void gbChain1DNode::Method()` | `sub_4B70B0` 写 vtable `off_56F3B8`；本函数调它后 `operator delete`、`retn 4` | 占位（删除式析构） | 改名 `~gbChain1DNode` + `flags:["dtor"]` |
| `CCBLineupWindow@0x0051d590` | Method | `Combat/CCBLineupWindow.cpp:302 int CCBLineupWindow::Method()`（调用点 `:296`） | 3 指令：把 `dword_5705A8`(0x41400000=12.0f) 拷到 `byte_17ACF80+0x38C` | 占位（setter 型，语义不足） | 改名 `Update_51d590`（消歧后缀，不冒充语义） |

结论：5 条占位 + 1 条合法（`gbBinkVideo::Method` 有 mangle 直接证据）。
另同步两处 **vtable 槽名**（`CEffSParticle` 槽 `0x4c2850`、`gbChain1DNode` 槽 `0x4b7090`），避免「methods 改名、槽名仍叫 Method」；改后 `grep -rn '"name": "Method"'` 全库只剩 `gbBinkVideo` 1 条（合法）。

## 2. 判据/代码改动

- `pipeline/check_annotations.py::is_nonsemantic_name(name, mangled=None)`：新增裸 `Method`/`method` 命中（大小写不敏感）；若条目带 `mangled_name` 且能匹配 `?Method@`，判为合法、不命中。
- 调用点只多传 `methods[*].mangled_name`，其余逻辑不变。
- `pipeline/test_n12_names.py`：3 条 fixture——
  - 命中：`_todo_004B72C0` / `Method_DB10` / `sub_523B90` / `slot_1` / `Method` / `method`；
  - 合法：`Method` + `?Method@gbBinkVideo@@...` 不命中；
  - 不误报：`GetCellStateByte` / `Update_2ff0` / `Reset` / `GetMethod` / `MethodId`。

## 3. 读数

- `python3 pipeline/check_annotations.py` 末行：`0 new errors + 19 frozen(advisory), 111 warnings — PASS`。
- `python3 -m pytest pipeline/test_n12_names.py -q` → **3 passed**。
- `python3 -m pytest pipeline -q -k n12 --ignore=pipeline/ida/test_settype_thiscall.py` → **3 passed, 333 deselected**（整目录收集下本卡 fixture 全绿）。
- 不加 `--ignore` 时仅剩 `pipeline/ida/test_settype_thiscall.py` 的收集错误（`NameError: ida_nalt`，该文件直接依赖 IDA 模块、基线即失败），与本卡无关；本卡 fixture 的收集问题（`test_rdata_skip_override.py` 往 `sys.modules` 注入 `pipeline.gen.annotation_view` 桩模块导致 `sm_text` 缺失）已在测试文件里先 `pop` 再导入真模块修掉。
- 未跑 codegen/probe/match：本卡只改判据与注解名，不改变生成逻辑；census 不受影响。

## 4. 已知缺口

- `ForwardToCallee` 是「非源码方法」的诚实命名，未新建 thunk 角色字段；若要把它彻底移出 methods，需要单独设计（会影响 R91 路由候选），本卡不做。
- `Update_51d590` 只证「写全局到临时缓冲区」，未定位 g_TempBuffer 的消费方；语义名待后续卡。
