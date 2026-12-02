# 重定位目标核对 13 条 mismatch 归因

只读归因卡（#287）。数据源：`data/status/s4_baseline.json` 的 `stats.rsite_mismatch_samples`（10:29 那轮 match，`rsite_mismatch=13`，采样 13/13 全量）。本文只判性质、不落盘；`data/annotations/` 零改动。

## 0. 结论

13 条全部是**同一个结构**：某类的删除式析构（`??_G` 形态的 `??1`/`_scalar_dtor` 条目）在函数 +0x3 处 `call` 本类的**完全析构**（函数 +0x20 处，最后一条因析构排在删除式之前而目标更低）。match 把「我方重定位符号解析出的名字」与「原程序目标 VA 的 IDA/反编译名」相比：我方符号是 `??1<Cls>@@UAE@XZ`（mangler 从注解 dtor 派生，`build_mangled_map` 的 `_from=derived_dtor`），原程序目标 VA 的名称来自 `va_idx`（decomp 语料）。

- **命名错 3 条**（同址同函数、两个名字；其中 1 条无 vtable 槽位、经 lead 书面认可）：`0x4c8950→0x4c8970`、`0x442d20→0x442d40`、`0x43bb90→0x43bbb0`。
- **归属错 10 条**（目标 VA 的 existing 条目挂错类）：`0x4431b0`、`0x4c0540`、`0x4c1640`、`0x4c2870`、`0x4b7310`、`0x4c34b0`、`0x4b6f90`、`0x43d860`、`0x439110`、`0x44be00`。
- **折叠载体 0 条**：13 个目标 VA 在 decomp 语料里各只有一个名字，注解 methods 里也各只有一个条目（见 §4 命令），没有「同址多符号」实证，不判折叠。
- **#10 的例外（已获 lead 书面认可，thread seq4）**：`0x442d20` 在已登记 vtables 里没有槽位记录（`UIFrameWnd.json` vtables 只有 `0x0056acb8`，其 slot5 是 `0x43bb90`），本条按「命名错（无 vtable 槽位，调用链+写 vptr 证据）」记。lead 裁定原文：**「对于 #10 这类『函数体里有 vptr 写、但该 vtable 在 `data/annotations/structs/*.json` 未登记』的条目，允许判为命名错（无 vtable 槽位），条件是三段证据同时具备：①站点原程序的 callee 与该地址一致；②目标体第一条指令是 `mov [ecx], <vtable>`（写 vptr）；③`jmp` 指向的父类 dtor 与该 vtable 所属类一致。」** 本条第①（站点 name_note「callee 0x442D40 UIFrameWnd 析构 overlay」）、②（`442d40 c7 01 f0 ad 56 00`）、③（`jmp 0x442390` 为基类 dtor）三项均满足。

## 1. 13 条原样抄录（VA / off / orig / ours）

| # | 站点 VA | off | 目标 VA（call 解出） | orig（语料名） | ours（我方符号名） | mangled（rsite_mismatch_samples[*].sym） |
|---|---|---|---|---|---|---|
| 1 | 0x004c8950 | 4 | 0x004c8970 | CEffgbParticle::Destroy__fastcall(void) | CEffgbParticle::~CEffgbParticle | `??1CEffgbParticle@@UAE@XZ` |
| 2 | 0x004431b0 | 4 | 0x004431d0 | UIFrameWnd::DestroyCallingCtor(int) | CCBPanelSlot::~CCBPanelSlot | `??1CCBPanelSlot@@UAE@XZ` |
| 3 | 0x004c0540 | 4 | 0x004c0560 | RenderTarget2::ExecutePasses(void) | CEffAction::~CEffAction | `??1CEffAction@@UAE@XZ` |
| 4 | 0x004c1640 | 4 | 0x004c1660 | RenderTarget2::DestroyEffBase(void) | CEffBink::~CEffBink | `??1CEffBink@@UAE@XZ` |
| 5 | 0x004c2870 | 4 | 0x004c2890 | RenderTarget2::BeginMultiPass(void) | CEffCallBack::~CEffCallBack | `??1CEffCallBack@@UAE@XZ` |
| 6 | 0x004b7310 | 4 | 0x004b7330 | Actor::ProcessChain(int) | CEffGroupNode::~CEffGroupNode | `??1CEffGroupNode@@UAE@XZ` |
| 7 | 0x004c34b0 | 4 | 0x004c34d0 | RenderTarget2::DestroyEffCallBack(void) | EffCallBackNode::~EffCallBackNode | `??1EffCallBackNode@@UAE@XZ` |
| 8 | 0x004b6f90 | 4 | 0x004b6fb0 | gbChain1DNode::Process(void) | PAL3VisNode::~PAL3VisNode | `??1PAL3VisNode@@UAE@XZ` |
| 9 | 0x0043d860 | 4 | 0x0043d880 | UIFrameWnd::__deleting_view(void) | UI3DCtrl::~UI3DCtrl | `??1UI3DCtrl@@UAE@XZ` |
| 10 | 0x00442d20 | 4 | 0x00442d40 | UIFrameWnd::_UIFrameWnd_ovl_00442d40(int) | UIFrameWnd::~UIFrameWnd | `??1UIFrameWnd@@UAE@XZ` |
| 11 | 0x0043bb90 | 4 | 0x0043bbb0 | UIFrameWnd::BBB0(void) | UIFrameWnd::~UIFrameWnd | `??1UIFrameWnd@@UAE@XZ` |
| 12 | 0x00439110 | 4 | 0x00439130 | PalScript::Reset(void) | UIProgressBar::~UIProgressBar | `??1UIProgressBar@@UAE@XZ` |
| 13 | 0x0044be00 | 4 | 0x0044bda0 | UICaption::DestroyAll(void) | UIScenePanel::~UIScenePanel | `??1UIScenePanel@@UAE@XZ` |

`off=4` 是 rel32 操作数字段偏移；指令在 `va+off-1`（`e8`）。13 条中有 12 条指令字节完全相同 `e8 18 00 00 00`，即 `call va+0x20`。

## 2. 结构判据（为什么目标是「本类完全析构」）

删除式析构的 MSVC 6.0 模板（`/O2`）：

```
va+0: 56             push esi
va+1: 8b f1          mov  esi,ecx
va+3: e8 rel32       call 完全析构
va+8: f6 44 24 08 01 test BYTE PTR [esp+8],1
va+d: 74 09          je   +9
va+f: 56             push esi
va+10: e8 <delete>   call operator delete(0x541d10)
va+15: 83 c4 04      add  esp,4
va+18: 8b c6         mov  eax,esi
va+1a: 5e            pop  esi
va+1b: c2 04 00      ret  4
```

13 个站点原样节选（`data/status/_disasm_cache.txt`）：

```
4c8953: e8 18 00 00 00  call 0x4c8970
4431b3: e8 18 00 00 00  call 0x4431d0
4c0543: e8 18 00 00 00  call 0x4c0560
4c1643: e8 18 00 00 00  call 0x4c1660
4c2873: e8 18 00 00 00  call 0x4c2890
4b7313: e8 18 00 00 00  call 0x4b7330
4c34b3: e8 18 00 00 00  call 0x4c34d0
4b6f93: e8 18 00 00 00  call 0x4b6fb0
43d863: e8 18 00 00 00  call 0x43d880
442d23: e8 18 00 00 00  call 0x442d40
43bb93: e8 18 00 00 00  call 0x43bbb0
439113: e8 18 00 00 00  call 0x439130
44be03: e8 98 ff ff ff  call 0x44bda0
```

目标 VA 的实体判据：目标体只做「释放成员 + 把指针/计数清零」、不返回值给调用者（`ExecutePasses` 的 `operator delete` 循环见 §3#3 节选），与「删除式析构调用完全析构」一致。调用点的类归属由站点在 vtable 的槽 0 锁定（§3 逐条给）。

## 3. 逐条结论与要改的注解键（不落盘）

### #1 0x004c8950 → 0x004c8970：命名错
- 站点：`CEffgbParticle` vtable `0x0056f8cc` slot0 = `0x004c8950`（`_scalar_dtor_8950`），站点条目 `CEffgbParticle.json methods["0x004c8950"]` 为 `~CEffgbParticle`、`dtor/deleting`、evidence A。
- 目标：`CEffgbParticle.json methods["0x004c8970"]` 现存名字 `Destroy__fastcall`、evidence `unverified`。
- 判定：同址同函数、两个名字；删除式析构调用的就是完全析构，目标名 `Destroy__fastcall` 与「析构」不符，属命名错。注意 `0x004c6980` 另有一条 `~CEffgbParticle`（decomp 同名），本卡只判本条同名双址现象，不裁两条 dtor 的重复归属（超出本卡只读范围）。
- mangled（本条落条目）：`??1CEffgbParticle@@UAE@XZ`（`rsite_mismatch_samples[0].sym`）。
- 目标体写 vptr 证据（`_disasm_cache.txt`）：`4c8993 c7 45 00 cc f8 56 00 mov DWORD PTR [ebp+0x0],0x56f8cc`、`4c899a c7 07 c0 f8 56 00 mov DWORD PTR [edi],0x56f8c0`、`4c89c2 c7 06 08 f9 56 00 mov DWORD PTR [esi],0x56f908` —— `0x56f8cc` 正是站点所属 `CEffgbParticle` 的 vtable 地址（§3#1 首行），即目标体在析构自己的 vptr 链。
- 要改的键：`data/annotations/structs/CEffgbParticle.json` → `methods["0x004c8970"].name`（`Destroy__fastcall` → `~CEffgbParticle`，或与 `0x004c6980` 合并后统一命名）；无需改地址。

### #2 0x004431b0 → 0x004431d0：归属错
- 站点：`CCBPanelSlot` vtable `0x0056ae2c` slot0 = `0x004431b0`；站点条目 `CCBPanelSlot.json methods["0x004431b0"]` 为 `~CCBPanelSlot`（verified，dtor/deleting）。
- 目标现存：`UIFrameWnd.json methods["0x004431d0"]` 名字 `DestroyCallingCtor`（unverified），类错。
- 判定：删除式析构调本类完全析构，目标应是 `CCBPanelSlot::~CCBPanelSlot`，不是 `UIFrameWnd::DestroyCallingCtor`。
- 要改的键：`UIFrameWnd.json` 删 `methods["0x004431d0"]`；`CCBPanelSlot.json` 增 `methods["0x004431d0"]`（name `~CCBPanelSlot`，flags dtor，source 记「??_G 0x4431b0 的唯一 call 目标」）。

### #3 0x004c0540 → 0x004c0560：归属错
- 站点：`CEffAction` vtable `0x0056f5e4` slot0 = `0x004c0540`；站点条目 `CEffAction.json methods["0x004c0540"]` 为 `~CEffAction`、A、`product_of:"0x004c0560"`（本卡站点的目标已在注解里被声明为它的完全析构）。
- 目标现存：`RenderTarget2.json methods["0x004c0560"]` 名字 `ExecutePasses`（unverified）。
- 目标体是析构形态（`decompiled_c` 节选）：循环 `operator delete(*(v4 + ...))`、随后 `operator delete(*((void **)v1 + 3))` 并清零三个 DWORD——释放+清零，不是「遍历执行 pass」的读操作。
- 目标体写 vptr 证据（`_disasm_cache.txt`）：`4c056b c7 45 00 e4 f5 56 00 mov DWORD PTR [ebp+0x0],0x56f5e4` —— 写入 `0x56f5e4`，正是 §3#3 首行站点 vtable 地址，目标体在析构 `CEffAction` 自己的 vptr 链（另有 `0x56f5d8/0x56f620` 基类 vptr 写）。
- 判定：归属错，目标条目应归 `CEffAction`，`RenderTarget2` 条目是残留。
- 要改的键：`RenderTarget2.json` 删 `methods["0x004c0560"]`；`CEffAction.json` 增 `methods["0x004c0560"]`（name `~CEffAction`，flags dtor，`role:"complete_dtor"`，与 `0x004c0540` 的 product_of 对齐）。

### #4 0x004c1640 → 0x004c1660：归属错
- 站点：`CEffBink` vtable `0x0056f674` slot0 = `0x004c1640`（同 vtable 也被 `EffAudioNode` 引用，属 vtable 级共享/折叠旁证，但不改变站点“CEffBink 的删除式析构”这一归属）。
- 目标现存：`RenderTarget2.json methods["0x004c1660"]` 名字 `DestroyEffBase`（unverified）。
- 判定：归属错；目标是 `CEffBink::~CEffBink`（完全析构）。
- 要改的键：`RenderTarget2.json` 删 `methods["0x004c1660"]`；`CEffBink.json` 增 `methods["0x004c1660"]`（`~CEffBink`，dtor，`product_of` 对应 `0x004c1640`）。

### #5 0x004c2870 → 0x004c2890：归属错
- 站点：`CEffCallBack` vtable `0x0056f71c` slot0 = `0x004c2870`；站点条目 `CEffCallBack.json methods["0x004c2870"]` 为 `~CEffCallBack`（A，dtor）。
- 目标现存：`RenderTarget2.json methods["0x004c2890"]` 名字 `BeginMultiPass`（unverified）。
- 判定：归属错；目标应是 `CEffCallBack::~CEffCallBack`。
- 要改的键：删 `RenderTarget2.json methods["0x004c2890"]`；`CEffCallBack.json` 增 `methods["0x004c2890"]`（`~CEffCallBack`，dtor）。

### #6 0x004b7310 → 0x004b7330：归属错
- 站点：`CEffGroupNode` vtable `0x0056f3c0` slot0 = `0x004b7310`；站点条目 `CEffGroupNode.json methods["0x004b7310"]` 为 `~CEffGroupNode`（A，dtor）。
- 目标现存：`Actor.json methods["0x004b7330"]` 名字 `ProcessChain`（无 evidence_level）。
- 判定：归属错；目标应是 `CEffGroupNode::~CEffGroupNode`。
- 要改的键：删 `Actor.json methods["0x004b7330"]`；`CEffGroupNode.json` 增 `methods["0x004b7330"]`（`~CEffGroupNode`，dtor）。

### #7 0x004c34b0 → 0x004c34d0：归属错
- 站点：`EffCallBackNode.json methods["0x004c34b0"]` 为 `~EffCallBackNode`（A，dtor/deleting）；该站点未出现在已登记 vtable 槽位中（`EffCallBackNode` 的 vtable 未在注解里 walk），归属以站点条目+删除式析构模板为准。
- 目标现存：`RenderTarget2.json methods["0x004c34d0"]` 名字 `DestroyEffCallBack`（unverified）。
- 判定：归属错；目标应是 `EffCallBackNode::~EffCallBackNode`。
- 要改的键：删 `RenderTarget2.json methods["0x004c34d0"]`；`EffCallBackNode.json` 增 `methods["0x004c34d0"]`（`~EffCallBackNode`，dtor）。

### #8 0x004b6f90 → 0x004b6fb0：归属错
- 站点：`PAL3VisNode` vtable `0x0056f37c` slot0 = `0x004b6f90`；站点条目 `PAL3VisNode.json methods["0x004b6f90"]` 为 `~PAL3VisNode`（A，dtor）。
- 目标现存：`gbChain1DNode.json methods["0x004b6fb0"]` 名字 `Process`（unverified）。`gbChain1DNode` 是链节点基类名，但删除式析构调的是本类完全析构。
- 判定：归属错；目标应是 `PAL3VisNode::~PAL3VisNode`。
- 要改的键：删 `gbChain1DNode.json methods["0x004b6fb0"]`；`PAL3VisNode.json` 增 `methods["0x004b6fb0"]`（`~PAL3VisNode`，dtor）。

### #9 0x0043d860 → 0x0043d880：归属错
- 站点：`UI3DCtrl` vtable `0x0056acfc` slot0 = `0x0043d860`（`_scalar_dtor_D860`）；站点条目 `UI3DCtrl.json methods["0x0043d860"]` 为 `~UI3DCtrl`（A，dtor）。
- 目标现存：`UIFrameWnd.json methods["0x0043d880"]` 名字 `__deleting_view`（无 evidence）。
- 判定：归属错；目标应是 `UI3DCtrl::~UI3DCtrl`。
- 要改的键：删 `UIFrameWnd.json methods["0x0043d880"]`；`UI3DCtrl.json` 增 `methods["0x0043d880"]`（`~UI3DCtrl`，dtor）。

### #10 0x00442d20 → 0x00442d40：命名错（无 vtable 槽位，调用链 + 写 vptr 证据）
- 站点：`UIFrameWnd.json methods["0x00442d20"]` 为 `~UIFrameWnd`（chain_unified，dtor/deleting），其 `name_note` 原文已记「体形 call <callee>; test al,1; je; operator delete; ret 4 … callee 0x442D40 UIFrameWnd 析构 overlay 后 delete」。
- mangled：`??1UIFrameWnd@@UAE@XZ`（`samples[9].sym`）。
- 目标体现存：`UIFrameWnd.json methods["0x00442d40"]` 名字 `_UIFrameWnd_ovl_00442d40`（unverified，位置占位名）。
- 目标体证据（`_disasm_cache.txt`）：`442d40 c7 01 f0 ad 56 00 mov DWORD PTR [ecx],0x56adf0` 后 `442d46 e9 45 f6 ff ff jmp 0x442390` —— 先写 vptr `0x56ADF0`、再尾调基类析构，是「完全析构」体形；`0x56ADF0` 在 `data/annotations/structs/*.json` 的 vtables 里无登记（`grep -rl '0x0056adf0' data/annotations/structs/` 为空），所以本条**补不到 vtable 槽位**。
- 判定：删除式析构只调本类完全析构（站点 `name_note` 也明写 callee 是它的 dtor overlay），目标名 `_UIFrameWnd_ovl_*` 是占位名 ⇒ 归「命名错」，但**必须标注为无 vtable 槽位的例外**（reviewer seq2 要求 lead 书面认可；见 §0）。
- 要改的键：`UIFrameWnd.json` → `methods["0x00442d40"].name`（`~UIFrameWnd`；该类多条 `~UIFrameWnd` 需在落地时按 vtable 槽成对归并，本卡只点名本条）。

### #11 0x0043bb90 → 0x0043bbb0：命名错
- 站点：`UIFrameWnd.json methods["0x0043bb90"]` 为 `~UIFrameWnd`（chain_unified，dtor/deleting）；该地址同时出现在 `UIFrameWnd` 与 `UIScene` 的 vtable `0x0056acb8` slot0（基类 vtable 共享）。
- 目标现存：`UIFrameWnd.json methods["0x0043bbb0"]` 名字 `BBB0`（占位名，无 evidence）。
- 判定：同址同函数、两个名字；`BBB0` 是无语义占位 ⇒ 命名错。
- mangled：`??1UIFrameWnd@@UAE@XZ`（`samples[10].sym`）。
- 目标体写 vptr 证据（`_disasm_cache.txt`）：`43bbb0 c7 01 b8 ac 56 00 mov DWORD PTR [ecx],0x56acb8` 后 `43bbb6 e9 85 9f 00 00 jmp 0x445b40` —— 写入 `0x56ACB8`（即 `UIFrameWnd.json` 登记的 vtable，slot0/5 均属 UIFrameWnd）并尾调基类析构。
- 要改的键：`UIFrameWnd.json` → `methods["0x0043bbb0"].name`（`~UIFrameWnd`；与 `0x00442d40` 同类多址问题一并归并）。

### #12 0x00439110 → 0x00439130：归属错
- 站点：`UIProgressBar` vtable `0x0056ac20` slot0 = `0x00439110`；站点条目 `UIProgressBar.json methods["0x00439110"]` 为 `~UIProgressBar`（A，dtor），`product_of:"0x00439130"`。
- 目标现存：`PalScript.json methods["0x00439130"]` 名字 `Reset`（unverified）。
- 判定：归属错；目标应是 `UIProgressBar::~UIProgressBar`（站点的 product_of 已指向它）。
- 要改的键：删 `PalScript.json methods["0x00439130"]`；`UIProgressBar.json` 增 `methods["0x00439130"]`（`~UIProgressBar`，dtor）。

### #13 0x0044be00 → 0x0044bda0：归属错
- 站点：`UIScenePanel` vtable `0x0056b018` slot0 = `0x0044be00`（`_sdtor_24`）；站点条目 `UIScenePanel.json methods["0x0044be00"]` 为 `~UIScenePanel`（unverified，dtor/deleting）。
- 目标现存：`UICaption.json methods["0x0044bda0"]` 名字 `DestroyAll`（unverified）。
- 旁证：`pal3/src/Misc/UICaption.cpp:103` 生成代码里有 `(((UIScenePanel *)&this[1]))->UIScenePanel::~UIScenePanel();` —— 反编译语料把 `0x44bda0` 当作 UIScenePanel 的析构在调用，与「目标是 UIScenePanel 完全析构」一致。
- 目标体写 vptr 证据（`_disasm_cache.txt`）：`44bdbd c7 06 18 b0 56 00 mov DWORD PTR [esi],0x56b018` —— 写入 `0x56b018`，正是 `UIScenePanel` 的 vtable（同节首行），目标体在析构 UIScenePanel 的 vptr。
- 判定：归属错；目标应是 `UIScenePanel::~UIScenePanel`，`UICaption::DestroyAll` 应另有实体。
- 要改的键：删 `UICaption.json methods["0x0044bda0"]`；`UIScenePanel.json` 增 `methods["0x0044bda0"]`（`~UIScenePanel`，dtor）。

## 4. 「目标只有单一名字」的核查命令（判折叠/命名错用）

```bash
# ① 13 个目标 VA 在 decomp 语料里的名字（各只 1 个 ⇒ 无折叠）
python3 - <<'EOF'
import sys,collections
sys.path.insert(0,'pipeline'); import compare_pal3 as cp
di=cp.load_decomp_index(); by=collections.defaultdict(list)
for n,e in di.items():
    if isinstance(e,dict) and 'va' in e: by[e['va']].append(n)
for va in [0x4c8970,0x4431d0,0x4c0560,0x4c1660,0x4c2890,0x4b7330,0x4c34d0,0x4b6fb0,0x43d880,0x442d40,0x43bbb0,0x439130,0x44bda0]:
    print(hex(va), by.get(va))
EOF
# ② 13 个站点/目标在注解 methods 里的条目（逐条一名；#3/#4/#5/#12 的站点带 product_of）
grep -rn '"0x004c0560"\|"0x004c8970"\|"0x004431d0"\|"0x004c1660"\|"0x004c2890"\|"0x004b7330"\|"0x004c34d0"\|"0x004b6fb0"\|"0x0043d880"\|"0x00442d40"\|"0x0043bbb0"\|"0x00439130"\|"0x0044bda0"' data/annotations/structs/*.json
# ③ PDB（PAL3A）对这 13 个目标 VA 也没有符号 ⇒ 不能拿 PDB 反证
python3 - <<'EOF'
import json
f=json.load(open('data/pdb/pdb_v2_export.json'))['functions']
s={x['va'].lower() for x in f}
print([v for v in ['0x004c8970','0x004431d0','0x004c0560','0x004c1660','0x004c2890','0x004b7330','0x004c34d0','0x004b6fb0','0x0043d880','0x00442d40','0x0043bbb0','0x00439130','0x0044bda0'] if v in s])
EOF
```

## 4.1 待办（不改计数，登记欠账）

- 补登 `0x56ADF0` vtable（UIFrameWnd）：当前在 `data/annotations/structs/*.json` 的 vtables 里 grep 为空，仅由 §3#10 的「目标体写 vptr」证据间接确认；这是注解面的真实缺口，需后续落地卡补登（与 #10 的命名落同一批）。

## 5. 边界与后续

- 本卡只读：`git status data/annotations/` 为空；未跑 `cli.py`/`codegen`/`probe`/`match`；未改任何注解文件。
- 「要改的键」只是清单，留给落地卡一次性执行；落地时按 3 命名错（改名）+10 归属错（删旧类条目、在站点类新增完全析构条目）走同一张卡，改后需 `check_annotations` PASS + 两态 codegen 树 sha 与 `probe s2` 读数复核。
- 未覆盖：`0x004c6980`/`0x004c8970` 两条 `~CEffgbParticle` 的重复归属（#1 只判同名双址）；
- `0x00442d20`/`0x00443bb90` 等多条 `~UIFrameWnd` 的成对归并（#10/#11 只点名各自目标键）。
