# CCBSystem 剩余 ABI 条目：四档分类与①类落地（#573）

日期：2026-12-08　卡：tsk_01M99XG86KVNF3R6C1577F
写域：`data/annotations/structs/CCBSystem.json`、`data/annotations/structs/CCBStage.json`、本文档。
数据源：单编 `probe_unit('pal3/src/Combat/CCBSystem.cpp')`；全量 `data/status/probe_census.json`
`2026-12-08T12:59:28`；PDB `data/pdb/pdb_export.json`；反汇编
`data/status/_disasm_cache.txt`；decomp `asm/pal3/decomp/CCBSystem_*.json`。

## 0. 结论

CCBSystem.cpp 收尾单编仍 **8 错 / 4 个站点**，但按“改动责任层”可分为：

| 档 | 含义 | 条目数 | 本卡动作 |
|---|---|---:|---|
| ① | 注解签名本身可定谳，改注解即可表达真值 | 3 | **已全部落地** |
| ② | 生成端（codegen / Hex-Rays 泄漏）责任 | 6 | 写清落点，不越权改 pipeline |
| ③ | 结构体成员型责任 | 1 | 复核 `tagThread.fp`，现有布局正确，无需改 |
| ④ | 无解 / 待上游 | 0 | — |

**①类 3 条已落地**：`CCBStage::EditorUpdate` 0 参；`CCBSystem::PassCmdToThread`
两个重载的返回型 `int→bool`。补齐 `apply→export→codegen` 后，`RenderCheck` 调用点按
0 参重建，CCBSystem 由 8 错降到 **7 错**（1662 C2660 消失）；剩余 7 错的直接成因均在②，
见 §4。`check`：`0 new errors + 17 frozen(advisory), 52 warnings — PASS`。

## 1. 条目总表（10 条 / 四档）

| # | 条目 | 证据 | 档 | 状态/责任 |
|---:|---|---|:---:|---|
| 1 | `CCBStage::EditorUpdate` 首参 `float fVal` 为幻影 | PDB `?EditorUpdate@CCBStage@@QAEXXZ`（void/0参）；`0x513136 mov ecx,[esi+0x14]`→`0x513139 call 0x4fc3a0`，call 前无 push；原 float 无使用点 | ① | 已改 `params: []` |
| 2 | `CCBSystem::PassCmdToThread(int)` 返回 `int` | PDB `?PassCmdToThread@CCBSystem@@AAE_NH@Z`（bool/1参） | ① | 已改 `return: bool` |
| 3 | `CCBSystem::PassCmdToThread(int,tagCmdData*)` 返回 `int` | PDB `?PassCmdToThread@CCBSystem@@AAE_NHPAUtagCmdData@@@Z`（bool/2参） | ① | 已改 `return: bool` |
| 4 | `RenderCheck` 调用 `EditorUpdate(v3)` 多传 1 个未初始化实参 | decomp `CCBSystem_RenderCheckvoid_00513120.json:13`：`CCBStage::EditorUpdate(this->m_pStage, v3)`；`v3` 为 Hex-Rays 泄漏局部 | ② | codegen 需按目标签名丢弃多余实参；本卡不改 pipeline |
| 5 | `CheckBattleEnd` 的 PMF 比较 `(int(*)(CCBSystem*))a2 == CCBSystem::CheckBattleEnd` | `CCBSystem.cpp:3006` C2446/C2040/C2276；decomp 将成员指针渲染为普通函数指针 | ② | codegen `_PmfToInt` / PMF 比较转换 |
| 6 | `CreateProtectedObj` 调用点的 `_PmfToInt` TODO | `CCBSystem.cpp:2161/2176` 生成 `0 /* TODO: _PmfToInt(...) */`；call 点 `0x513d9e..0x513dbc` 实际压 4 dword（`0x515200`,0,0,0） | ② | codegen 需把 PMF 拆成4槽 |
| 7 | `CreateRoleStateObj` 的 PMF 比较/重载解析 | `CCBSystem.cpp:2986` C2563/C2568；`0x515ad4` `cmp ecx,0x515200`；`PassCmdToThread` 为两个重载 | ② | codegen 选定重载并做 PMF 转换 |
| 8 | `CheckBattleEnd` 的 `nVal3` 泄漏局部（`int` vs `void*`） | `CCBSystem.cpp:2134` C2446/C2040；decomp `nVal3 = (void*)-1`（:135/194）与 `nVal3=v5`（:72）混用；`local_vars` 无 `nVal3` 声明 | ② | P-A5 泄漏局部目前固定 `int`，需按使用点定 `void*`/指针 |
| 9 | `tagThread.fp` 成员布局 | `0x513d9e..0x513dbc` 构造4 dword；`0x515ad4..0x515af5` 依次检查 `fp[0]==0x515200`、`fp[1..3]==0`；`0x5137f0` 用 `fp[1]` 作 this 偏移调用 `fp[0]` | ③ | 现有 `char *fp[4]` 与二进制4槽一一对应，**布局正确**；PMF 表达式本身归② |
| 10 | `CreateProtectedObj` 首参 ABI 形态 | 同上；函数体 `*((_DWORD*)v10+38..41)=a2,nVal,nVal2,nVal3` 写 fp[0..3] | ② | 首参保持4个 int 槽；PMF→int 转换归 codegen |

## 2. ①类落地明细

### 2.1 `CCBStage::EditorUpdate` 改为 0 参

```diff
-        "params": [
-          {"type": "float", "name": "fVal"}
-        ],
+        "params": [],
```

证据：
```
PDB: ?EditorUpdate@CCBStage@@QAEXXZ  ->  void __thiscall EditorUpdate(void)
0x513136: 8b 4e 14          mov ecx,[esi+0x14]
0x513139: e8 62 92 fe ff    call 0x4fc3a0
```
call 前没有任何 `push`；反编译中的 `v3` 是未初始化局部，不是真实参数。

**落地后的两态**：只改注解时，单编由 `C2664 cannot convert CCBStage* to float`
变为 `C2660`（头已 0 参、源仍 1 参）；补齐 `apply→export→codegen` 后，
`CCBStage.cpp:1861` 重建为 `void CCBStage::EditorUpdate()`，C2511 与 C2660 均消失，
CCBSystem 由 8 错降到 7 错。中间态的 C2511 是“头/源不同步”，不是签名回退理由。

### 2.2 `PassCmdToThread` 两个重载返回型 `int→bool`

```diff
 "0x00514fe0": { "sig_model": { "return": "bool", ... } }
 "0x00515200": { "sig_model": { "return": "bool", ... } }
```

PDB 双证：
```
?PassCmdToThread@CCBSystem@@AAE_NH@Z                 -> bool(int)
?PassCmdToThread@CCBSystem@@AAE_NHPAUtagCmdData@@@Z  -> bool(int, tagCmdData*)
```
`N` 在 MSVC mangling 中即 `bool`；两重载均如此，不是 `int`。

**残留**：C2563/C2568 仍在；它们是“普通函数指针 vs 成员函数指针 + 重载选择”的
生成端问题（条目7，②）。

**证据边界（回应 checklist“ret N 或调用点实参”）**：bool 与 int 在 MSVC6 下同为
`eax` 返回、`ret 4`/`ret 8`，机器码没有可区分的 ret N；本条的 A 级证据是 PDB
mangled 名中的 `_N`（bool）与源码级 `return true/false` 语义，调用点（`0x513d9f`
只把 `0x515200` 当函数地址传入）不消费返回值，故不提供返回值宽度差异。

## 3. ②类责任总表

| 站点 | 行 | 直接错误 | codegen 落点 |
|---|---:|---|---|
| RenderCheck→EditorUpdate | 1662 | C2660 | **待建卡**：调用实参裁剪——目标 `sig_model.params=[]` 时丢弃 decomp 多余实参 |
| CheckBattleEnd 的 nVal3 | 2134 | C2446/C2040 | **待建卡**：P-A5 泄漏局部类型推导——`nVal3=(void*)-1` 与 int 混用时不能固定 `int` |
| CreateRoleStateObj PMF | 2986 | C2563/C2568 | **待建卡**：PMF 比较——按 `sig_model` 选重载，再 `_PmfToInt` 两侧同型 |
| CreateProtectedObj PMF | 3006 | C2446/C2040/C2276 | **待建卡**：`_PmfToInt`——把成员指针拆成 `{code,delta,0,0}` 4 dword |
| CreateProtectedObj 调用点 | 2161/2176 | TODO | **待建卡**（同上）：生成真实 `0x515200` 而非 `0` |

以上均需改 `pipeline/gen/**`，不在本卡写域；**②类 6 条 / 6 个站点均标“待建卡”**，本卡只交分类与证据，不代改。

## 4. ③类复核：`tagThread.fp`

当前注解：
```
0x0 "fp" type "char *[4]"   // sizeof=16
```
二进制证据：
- `0x513d9e` 起 `mov eax,0x515200; sub esp,0x10; ... mov [edi],eax; [edi+4]=0; [edi+8]=0; [edi+0xc]=0`；
- `0x515ad4` `mov ecx,[eax]; cmp ecx,0x515200`，随后 `test [eax+4]/[eax+8]/[eax+0xc]`；
- `0x513809` `mov ecx,[esi+4]; add ecx,edi; call [esi]`（`esi=this+0x98`，即用 `fp[1]` 作 this 偏移）。

⇒ 结构是 **4 个 32-bit 槽**，首槽为函数入口、其余3槽清零；`char *[4]` 的
16 字节布局与访问点完全一致。把整个 `fp` 改成一个 PMF 类型会破坏 `fp[0..3]`
的下标语义，故③类结论是“布局正确，不改”；比较表达式的类型归②。

## 5. ④类

无。没有出现“无解/待上游”的条目；所有站点都能定位到①/②/③责任层。

## 6. 两态读数

| 态 | 时间 | ok | own-fail | sum_errors | CCBSystem |
|---|---|---:|---:|---:|---|
| 本卡开工前（共享树） | 2026-12-08T11:42:04 | 210 | 19 | 67 | 8 错 |
| 本卡注解后、同步前 | 2026-12-08T12:59:28 | 212 | 17 | 65 | 8 错 |
| 补 apply→export→codegen 后 | 2026-12-08T13:47:52 | 212 | 17 | 71 | **7 错** |

说明：
- 13:47:52 行是本卡最终态：`CCBStage` 由 11 错（含 C2511）回到 **10 错**，CCBSystem 8→**7 错**，1662/C2511 均消失；
- sum 65→71 是同窗口共享树其它卡改动，**不归因本卡**；ok 保持 212；
- `check`：`0 new errors + 17 frozen(advisory), 52 warnings — PASS`；
- 本卡跑了 `apply→export→codegen` 以消除头/源分叉；`asm/pal3/ida_structs.json` 是生成物，`git status -- asm/` 为空，未写注解 JSON 之外的持久文件。

## 7. 复现

```bash
python3 pipeline/cli.py codegen all --skip-probe
python3 - <<'PY'
import sys;sys.path.insert(0,'pipeline');import probe_compile as pc
r=pc.probe_unit('pal3/src/Combat/CCBSystem.cpp',None,'x')
print(r['status'],len(r['errors']))
for e in r['errors']: print(e['line'],e['code'],e['msg'])
PY
python3 pipeline/check_annotations.py | tail -1
```

## 8. 边界

- 只改两个 annotation JSON 与本 doc；未改 `pipeline/gen/**`、`tagThread.json`（复核后保持原样）、`globals.json`。
- ①类落地是“签名真值落地”，不是“8错清零”；剩余 8 错的②类落点已写清，供后续 codegen 卡接手。
- 共享树开工/收尾均有其它卡未提交改动，`git status` 不可能只有本卡文件；本卡只对上述3个路径负责。
- 已在 13:12 跑 `tools/run_apply_export_idalib.py`、13:19/13:47 由共享管线完成 codegen；这一步是为消 C2511 的必要同步，不是改 pipeline。
