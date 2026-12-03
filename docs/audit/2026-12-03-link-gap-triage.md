# #379 declared_undefined Top20 链接真缺口取证

- 数据源：`data/status/link_unresolved_buckets.json` 的 `buckets.declared_undefined`（2026-12-03T22:28:13，unique 880）。
- 取样：按 `ref_sites` 降序取前 20，平手保持文件原顺序；本卡只读，不改注解/生成器，不跑管线。
- 输出：`data/status/link_declared_undefined_triage.json` 与本 doc 同源生成，20 条一一对应。

## 1. 三类计数（要求）

| 原因 | 条数 | 说明 |
|---|---:|---|
| annotation_missing（注解缺条目） | 1 | 反编译有函数，`functions.json`/`structs` 无条目，生成器只能发声明 |
| codegen_miss（codegen 漏发） | 12 | 注解有/继承槽被声明，但生成树没有对应符号的定义（含发成错误自由函数） |
| sdk_or_fold（SDK/折叠/纯虚） | 4 | gbengine 外部符号、ICF 折叠桩、纯虚槽；不应在 repo 生成实现 |
| **三类合计** | **17** | |
| unit_compile_fail（单元失败，单列） | 3 | 定义已生成，但所在 `.cpp` 在 `probe_census` 里 fail，链接器看不到定义；不属于三类，但不能漏报 |
| **总计** | **20** | |

## 2. 逐条定谳表

| # | symbol | refs | class::method | 原二进制存在 | 生成树状态 | 原因 | 建议归属卡 |
|---:|---|---:|---|---|---|---|---|
| 1 | `?ResetContainerState@@YAXPAVUIWnd@@@Z` | 23 | `-::ResetContainerState` | 是 | `missing` | codegen_miss（codegen漏发） | pipeline/codegen 全局函数发射卡 |
| 2 | `?AllocObject@@YAPAXPAX@Z` | 16 | `-::AllocObject` | 是 | `unit_fail` | unit_compile_fail（单元失败，单列） | free_functions.cpp 编译修复卡 |
| 3 | `??0UIWnd@@QAE@XZ` | 16 | `UIWnd::UIWnd` | 是 | `wrong_symbol` | codegen_miss（codegen漏发） | pipeline/gen ctor 身份-发射卡 |
| 4 | `?sub_445E50@@YAHH@Z` | 12 | `-::sub_445E50` | 是 | `missing` | codegen_miss（codegen漏发） | pipeline/codegen 全局函数发射卡 |
| 5 | `?HideAll_3DE40@@YIXH@Z` | 12 | `-::HideAll_3DE40` | 是 | `missing` | codegen_miss（codegen漏发） | pipeline/codegen 全局函数发射卡 |
| 6 | `??1UIButton@@UAE@XZ` | 9 | `UIButton::~UIButton` | 是 | `unit_fail` | unit_compile_fail（单元失败，单列） | UIButton.cpp 编译修复卡 |
| 7 | `?Create@UIFrameWnd@@UAEHHPAUtagRECT@@PAVUIWnd@@@Z` | 8 | `UIFrameWnd::Create` | 是 | `missing` | codegen_miss（codegen漏发） | pipeline/gen 继承槽声明卡 |
| 8 | `?sub_445FE0@@YAPAXPAX@Z` | 7 | `-::sub_445FE0` | 是 | `missing` | codegen_miss（codegen漏发） | pipeline/codegen 全局函数发射卡 |
| 9 | `?sub_43FEC0@@YAHPAX@Z` | 6 | `-::sub_43FEC0` | 是 | `missing` | codegen_miss（codegen漏发） | pipeline/codegen 全局函数发射卡 |
| 10 | `?PopMatrixStacks@@YIXPAX@Z` | 6 | `-::PopMatrixStacks` | 是 | `sdk` | sdk_or_fold（SDK/折叠/纯虚） | SDK 边界登记卡（不生成） |
| 11 | `?PushMatrixStacks@@YIXPAX@Z` | 6 | `-::PushMatrixStacks` | 是 | `sdk` | sdk_or_fold（SDK/折叠/纯虚） | SDK 边界登记卡（不生成） |
| 12 | `?AllocEffect@CEffObj@@UAEPAXXZ` | 5 | `CEffObj::AllocEffect` | 否（纯虚） | `missing` | sdk_or_fold（SDK/折叠/纯虚） | CEffObj 纯虚槽登记卡 |
| 13 | `?UpdateFrame@CEffObj@@UAEXM@Z` | 5 | `CEffObj::UpdateFrame` | 是 | `missing` | sdk_or_fold（SDK/折叠/纯虚） | ICF 折叠槽发射卡 |
| 14 | `?DestroyEffect@CEffObj@@UAEXXZ` | 5 | `CEffObj::DestroyEffect` | 是 | `wrong_symbol` | codegen_miss（codegen漏发） | pipeline/gen 成员空体发射卡 |
| 15 | `?NullCallback@@YAXPAX@Z` | 5 | `-::NullCallback` | 是 | `missing` | codegen_miss（codegen漏发） | pipeline/codegen 空函数发射卡 |
| 16 | `??0PalScript@@QAE@XZ` | 5 | `PalScript::PalScript` | 是 | `unit_fail` | unit_compile_fail（单元失败，单列） | PalScript.cpp 编译修复卡 |
| 17 | `?OnMessage@UITextArea@@UAEHHIH@Z` | 5 | `UITextArea::OnMessage` | 是 | `missing` | codegen_miss（codegen漏发） | pipeline/gen 继承槽声明卡 |
| 18 | `?Create@UITextArea@@UAEHHPAUtagRECT@@PAVUIWnd@@@Z` | 5 | `UITextArea::Create` | 是 | `missing` | codegen_miss（codegen漏发） | pipeline/gen 继承槽声明卡 |
| 19 | `?sub_43DFC0@@YAPAVUIListBox@@PAV1@@Z` | 4 | `-::sub_43DFC0` | 是 | `missing` | annotation_missing（注解缺条目） | annotation 补条目卡（functions.json） |
| 20 | `?ShowClipped@UIFrameWnd@@UAEXH@Z` | 4 | `UIFrameWnd::ShowClipped` | 是 | `missing` | codegen_miss（codegen漏发） | pipeline/gen 继承槽声明卡 |

## 3. 逐条证据（原二进制 / 生成树）

| # | 原二进制证据 | 生成树证据 |
|---:|---|---|
| 1 | data/status/_disasm_cache.txt:88363 (0x4422e0 push ecx); data/annotations/functions.json 0x004422e0 | pal3/src/free_functions.h:176 只有声明；全树无 ResetContainerState 定义 |
| 2 | asm/pal3/decomp/AllocObject_00446010.json; data/status/_disasm_cache.txt:94254; functions.json 0x00446010 | pal3/src/free_functions.cpp:3607 有定义；probe_census free_functions.cpp=fail，errors=42（首个 C2446 line1511） |
| 3 | asm/pal3/decomp/ClearSubArraySlot_00445aa0.json; _disasm_cache.txt:93573; UIWnd.json 0x00445aa0 flags=[ctor] | pal3/src/free_functions.cpp:3527 发射成自由函数 ClearSubArraySlot；pal3/src/UI/UIWnd.h:34 仅声明 UIWnd() |
| 4 | asm/pal3/decomp/sub_445E50_00445e50.json; _disasm_cache.txt:94013; functions.json 0x00445e50 | pal3/src/free_functions.h:244 只有声明；无定义 |
| 5 | asm/pal3/decomp/JusticeBookUI_HideAll_3DE40_0043de40.json; _disasm_cache.txt:82523; functions.json 0x0043de40 | pal3/src/free_functions.h:110 只有声明；无定义 |
| 6 | asm/pal3/decomp/UIButton_~UIButtonvoid_0043f970.json; _disasm_cache.txt:84838; UIButton.json 0x0043f970 flags=[dtor] | pal3/src/Misc/UIButton.cpp:67 有定义；probe_census UIButton.cpp=fail，errors=5 |
| 7 | UIWnd::Create 0x00445b90（UIWnd.json method + vtable slot4）；_disasm_cache.txt:93660 | pal3/src/Misc/UIFrameWnd.h:24 声明 virtual int Create(...)；无 UIFrameWnd::Create 定义（继承槽被写成派生虚函数） |
| 8 | asm/pal3/decomp/sub_445FE0_00445fe0.json; _disasm_cache.txt:94228; functions.json 0x00445fe0 | pal3/src/free_functions.h:245 只有声明；无定义 |
| 9 | asm/pal3/decomp/sub_43FEC0_0043fec0.json; _disasm_cache.txt:85263; functions.json 0x0043fec0 | pal3/src/free_functions.h:237 只有声明；无定义 |
| 10 | include/pal3/ida_defs.h:191 声明 __fastcall PopMatrixStacks(void*)；无 repo 实现（SDK/外部） | pal3/src 无定义；生成树按外部符号引用 |
| 11 | include/pal3/ida_defs.h:190 声明 __fastcall PushMatrixStacks(void*)；无 repo 实现（SDK/外部） | pal3/src 无定义；生成树按外部符号引用 |
| 12 | CEffObj.json vtable 0x56f62c slot7=0x55434f _purecall（_disasm_cache.txt:441960）；原二进制无实现 | pal3/src/Misc/CEffObj.h:24 声明 pure 槽 virtual void* AllocEffect()；无定义 |
| 13 | CEffObj.json vtable slot5=0x4af760；_disasm_cache.txt:220913 ret 0x4（ICF 折叠桩） | pal3/src/Misc/CEffObj.h:23 声明；无 CEffObj::UpdateFrame 定义 |
| 14 | CEffObj.json method 0x00401800；_disasm_cache.txt:858 ret（空实现） | pal3/src/free_functions.cpp:9696 void __cdecl DestroyEffect(void) {} // folded empty: CEffObj::DestroyEffect（丢类作用域） |
| 15 | functions.json 0x00408bd0；_disasm_cache.txt:11110 ret（空实现） | pal3/src/free_functions.h:153 只有声明；无定义 |
| 16 | asm/pal3/decomp/PalScript_PalScriptvoid_0043a160.json; _disasm_cache.txt:77424; PalScript.json 0x0043a160 flags=[ctor] | pal3/src/Script/PalScript.cpp:5733 有定义；probe_census PalScript.cpp=fail，errors=24 |
| 17 | UIWnd::OnMessage 0x00445d10（UIWnd.json method + vtable slot6）；_disasm_cache.txt:93856 | pal3/src/Misc/UITextArea.h:36 声明 virtual int OnMessage(...)；无定义（继承槽被写成派生虚函数） |
| 18 | UIWnd::Create 0x00445b90（UIWnd.json method + vtable slot4）；_disasm_cache.txt:93660 | pal3/src/Misc/UITextArea.h:34 声明 virtual int Create(...)；无定义（继承槽被写成派生虚函数） |
| 19 | asm/pal3/decomp/sub_43DFC0_0043dfc0.json; _disasm_cache.txt:82708 | pal3/src/free_functions.h:234 只有声明；functions.json/structs 无条目 |
| 20 | UIWnd::ShowClipped 0x00445e70（UIWnd.json method + vtable slot0）；_disasm_cache.txt:94034 | pal3/src/Misc/UIFrameWnd.h:20 声明 virtual void ShowClipped(int)；无定义（继承槽被写成派生虚函数） |

## 4. 关键结构性发现

1. **继承虚槽被写成派生虚函数**：`UIFrameWnd.h:20/24/26`、`UITextArea.h:30/34/36` 把基类 `UIWnd::ShowClipped/Create/OnMessage` 重新声明成派生类虚函数，生成器随后按派生作用域取符号，链接期缺 `UIFrameWnd::Create`、`UITextArea::OnMessage` 等定义。原始二进制只有 `UIWnd::Create/OnMessage/ShowClipped`（0x445b90/0x445d10/0x445e70），这是生成器声明策略问题，不是原二进制缺函数。
2. **全局函数“有注解、无定义”**：`ResetContainerState`（0x4422e0）、`sub_445E50`（0x445e50）、`HideAll_3DE40`（0x43de40）、`sub_445FE0`（0x445fe0）、`sub_43FEC0`（0x43fec0）、`NullCallback`（0x408bd0）都在 `functions.json` 有条目，`free_functions.h` 有声明，但 `free_functions.cpp` 没有定义。其中 `AllocObject`（0x446010）有定义（`free_functions.cpp:3607`），只是单元 fail。
3. **ctor 身份未驱动发射**：`UIWnd` ctor 注解在 0x445aa0（flags=[ctor]），但生成树把它发成自由函数 `ClearSubArraySlot`（`free_functions.cpp:3527`），构造函数符号 `??0UIWnd` 无定义。
4. **成员空体被折成自由函数**：`CEffObj::DestroyEffect`（0x401800，ret）在 `free_functions.cpp:9696` 发成 `void __cdecl DestroyEffect(void) {}`，丢了 `CEffObj::` 作用域，成员符号仍缺失。
5. **纯虚/折叠槽不应硬造实现**：`CEffObj` vtable `0x56f62c` slot7=0x55434f `_purecall`（AllocEffect），slot5=0x4af760（ret 0x4，UpdateFrame 折叠桩）；`PopMatrixStacks/PushMatrixStacks` 只有 `include/pal3/ida_defs.h:190-191` 的 SDK 声明。把它们按 repo 定义补会破坏“原二进制无实现”的事实。

## 5. 建议归属卡（按类）

- **pipeline/gen 继承槽声明卡**：#7/#17/#18/#20 共 4 条（`UIFrameWnd.Create/ShowClipped`、`UITextArea.Create/OnMessage`）。修法：派生类不重复声明继承槽，vtable 填充用基类符号；或生成 `using UIWnd::Create;`。
- **pipeline/codegen 全局函数/空函数/成员空体发射卡**：#1/#4/#5/#8/#9/#15（全局有注解无定义）、#14（成员空体发成自由函数）、#3（ctor 发成自由函数）共 8 条。
- **annotation 补条目卡**：#19 `sub_43DFC0`（反编译文件 `sub_43DFC0_0043dfc0.json` 已存在，`functions.json` 无条目）。
- **单元编译修复卡**：#2 `free_functions.cpp`（42 errors）、#6 `UIButton.cpp`（5）、#16 `PalScript.cpp`（24）共 3 条；这类不是“原二进制漏发”，而是定义所在单元 fail。
- **SDK/折叠登记卡（不生成）**：#10/#11 SDK 外部符号、#12 纯虚槽、#13 折叠桩，共 4 条。

## 6. JSON 与 doc 一致性

- JSON `items` 恰 20 条，`n` 1..20；字段 `symbol/refs/cls/method/orig/orig_ev/gen/gen_ev/cause/card` 与本 doc §2/§3 同源生成。
- 计数：`annotation_missing=1`, `codegen_miss=12`, `sdk_or_fold=4`, `unit_compile_fail=3`，三项主要计数合计 17，加单列 3 条 = 20。

## 7. 复跑命令

```bash
cd /home/peng/workspace/PAL3Decomp
python3 -c "import json; b=json.load(open('data/status/link_unresolved_buckets.json'))['buckets']['declared_undefined']; print([(x['symbol'],x['ref_sites']) for x in sorted(b,key=lambda x:-x['ref_sites'])[:20]])"
python3 -c "import json; d=json.load(open('data/status/link_declared_undefined_triage.json')); print(len(d['items']), d['meta']['counts'])"
grep -n 'Create\|ShowClipped\|OnMessage' pal3/src/Misc/UIFrameWnd.h pal3/src/Misc/UITextArea.h
grep -n 'ResetContainerState\|AllocObject\|HideAll_3DE40\|sub_445E50\|sub_445FE0\|sub_43FEC0\|NullCallback\|sub_43DFC0' pal3/src/free_functions.cpp pal3/src/free_functions.h
```

## 8. 未覆盖 / 边界

- 只判 Top20；`declared_undefined` 其余 424 条未逐条取证。
- “原二进制存在”用反编译文件名/函数地址/反汇编起点/PDB 记录判定；未做逐函数字节级重编验证。
- `unit_compile_fail` 3 条的修复涉及编译错误，不在本只读卡范围。

