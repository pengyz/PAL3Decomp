# 链接完备性压测设计（真缺口判据 + 30 条病例 + loop 接入方案）

- 卡片：#387
- 日期：2026-12-04
- 数据快照：`data/status/link_unresolved_buckets.json` `generated_at=2026-12-04T04:14:40`，`total=999`（crt 3 / unit_not_linked 371 / declared_undefined 446 / signature_mismatch 10 / engine_sdk_boundary 169）
- 交付：本文 + `data/status/link_cases_30.json`（30 条病例，逐条带二进制原文）
- 边界：只读设计，不改生成器、不改注解、不跑 apply/export/codegen/probe/match

## 1. 「完备」的可执行判据

### 1.1 数据源与口径

| 数据 | 用途 | 当前产物 |
|---|---|---|
| `data/status/link_census.json` | 每个未解析符号的引用站点、所属桶 | 961 unique unresolved |
| `data/status/link_unresolved_buckets.json` | 一符号一桶的五类分桶 | 999 行；`sum=999` |
| `asm/pal3/function_identity.json` / `ida_structs.json` | 原二进制的函数地址、类方法、vtable 槽 | 用于 A/B 判定的“二进制是否有定义” |
| `data/status/probe_census.json` | 生成单元的 S2 状态与首错 | 判定 owner 单元是否 fail/未链接 |
| `data/status/_disasm_cache.txt` | 原二进制指令原文 | 每条病例给出地址+行号+指令 |

**判定必须用同一快照**：先读 `link_unresolved_buckets.json.meta.generated_at`，再确认 `probe_census.generated_at` 与生成树时间；跨快照的符号/状态不允许混用（#382 的 381 与当前 371 就是两个快照，不能互相对账）。

### 1.2 四类定义（互斥、穷尽）

- **A1 生成缺失**：原二进制在该地址有实现（函数/方法/ctor），生成树里没有对应符号定义，也没有发射出口。
  - 例：`ResetContainerState` 只有 `free_functions.h:176` 声明；`gbBinkVideo::*` 注解有 methods 但生成树无 `pal3/src/Misc/gbBinkVideo.cpp`。
- **A2 单元未链接**：生成树里有定义，但 owner 单元 S2 fail/未产生 obj，链接器看不到该符号。
  - 例：`AllocObject` 定义在 `free_functions.cpp:3607`，该单元 42 条错误；`PalScript` ctor 定义在 `PalScript.cpp:5733`，该单元 24 条错误。
- **B 语义缺口**：符号能被解析，但 owner、vtable 槽位或签名与原二进制不符。
  - 例：`ClearSubArraySlot` 被发成自由函数，而 `0x445aa0` 在二进制是 `UIWnd` ctor；`UIFrameWnd::Create` / `UITextArea::Create` 把继承槽写成派生虚函数，二进制只有 `UIWnd::Create`。
- **C 合法边界**：SDK/CRT/导入符号、纯虚槽、ICF 折叠桩；原二进制没有可归属的 PAL3 实现。
  - 例：`__imp_*`、`gbRefObject::Release` 等 SDK 头声明；`AllocEffect` 指向 `0x55434f _purecall`；`UpdateFrame` 指向 `0x4af760` 的空 `ret 4` 折叠桩；`_TI1_AV_Exception__` 是 CRT/RTTI。

**完备判据**（可写成脚本断言）：

```
material_gap = |A1| + |A2|
semantic_gap = |B|
boundary     = |C|
complete     = (material_gap == 0) and (semantic_gap == 0)
```

C 类不算缺口，但必须逐条给出“为什么合法”的证据（SDK 声明/导入、purecall、折叠地址、CRT 名）。任何一条被判为 C 但没有证据，按 A1 计。

### 1.3 判定步骤（伪代码）

```
for sym in unresolved:
    bucket = buckets[sym]                    # 一符号一桶，先信桶
    if bucket == crt_boundary: C; continue
    bin_def = identity_or_ida_lookup(sym)    # 地址/类方法/vtable 槽
    gen_def = generated_symbol_lookup(sym)   # 生成头/obj 符号表
    owner   = probe_unit(sym)                # 定义所在单元与 S2 状态

    if bin_def is None and is_sdk_or_import(sym):
        C; continue
    if bin_def is not None and gen_def is None:
        A1; continue
    if bin_def is not None and gen_def is not None and owner.fail:
        A2; continue
    if gen_def is not None and owner.ok:
        if signature_or_slot_or_owner_differs(sym, bin_def, gen_def):
            B; continue
        else:
            resolved; continue
    # 兜底：证据不足
    A1_unknown; needs_evidence(sym)
```

判定 A/B 必须给出原二进制地址或槽位；只给“桶名”不算证据。

## 2. 30 条病例

### 2.1 选取与分布

从当前 999 条里按桶分层抽 30 条，覆盖四类与三类失败模式：

| 类别 | 条数 | 选取意图 |
|---|---:|---|
| A1 生成缺失 | 19 | 9 条自由函数 codegen_miss（含 Push/PopMatrixStacks）+ 10 条 gbBinkVideo 无发射出口 |
| A2 单元未链接 | 3 | 3 个不同 owner 单元（free_functions / PalScript / UIButton） |
| B 语义缺口 | 5 | 1 条 ctor 误发自由函数 + 4 条继承槽误声明为派生虚函数 |
| C 合法边界 | 3 | purecall 1 + ICF 折叠 1 + CRT 1 |
| **合计** | **30** | A1+A2+B+C=30（19+3+5+3） |

### 2.2 全表（机器可读版见 `data/status/link_cases_30.json`）

| # | 符号 | 桶 | 类别 | refs | 二进制定义 | 原文依据 |
|---:|---|---|---|---:|---|---|
| 1 | `?ResetContainerState@@YAXPAVUIWnd@@@Z` | declared_undefined | A1 | 23 | 0x004422e0 | data/status/_disasm_cache.txt:88363 4422e0:	51                   	push   ecx |
| 2 | `?sub_445E50@@YAHH@Z` | declared_undefined | A1 | 12 | 0x00445e50 | data/status/_disasm_cache.txt:94013 445e50:	8b 41 34             	mov    eax,DWORD PTR [ecx+0x34] |
| 3 | `?HideAll_3DE40@@YIXH@Z` | declared_undefined | A1 | 12 | 0x0043de40 | data/status/_disasm_cache.txt:82523 43de40:	56                   	push   esi |
| 4 | `?sub_445FE0@@YAPAXPAX@Z` | declared_undefined | A1 | 7 | 0x00445fe0 | data/status/_disasm_cache.txt:94228 445fe0:	8b 44 24 04          	mov    eax,DWORD PTR [esp+0x4] |
| 5 | `?sub_43FEC0@@YAHPAX@Z` | declared_undefined | A1 | 6 | 0x0043fec0 | data/status/_disasm_cache.txt:85263 43fec0:	8b 44 24 04          	mov    eax,DWORD PTR [esp+0x4] |
| 6 | `?DestroyEffect@@YAXXZ` | unit_not_linked | A1 | 15 | 0x00401800 | data/status/_disasm_cache.txt:858 401800:	c3                   	ret |
| 7 | `?NullCallback@@YAXPAX@Z` | declared_undefined | A1 | 5 | 0x00408bd0 | data/status/_disasm_cache.txt:11110 408bd0:	c3                   	ret |
| 8 | `?GetInstance@gbBinkVideo@@SAPAVCScreenMode@@XZ` | engine_sdk_boundary | A1 | 26 | 0x0053df70 | data/status/_disasm_cache.txt:412588 53df70:	b8 e8 41 7b 01       	mov    eax,0x17b41e8 |
| 9 | `?AudioSetPosition@gbBinkVideo@@QAEXPBXH@Z` | engine_sdk_boundary | A1 | 20 | 0x0053e2e0 | data/status/_disasm_cache.txt:412875 53e2e0:	f6 05 bc 33 58 00 01 	test   BYTE PTR ds:0x5833bc,0x1 |
| 10 | `?GetAudioManager@gbBinkVideo@@QAEHXZ` | engine_sdk_boundary | A1 | 9 | 0x0053e500 | data/status/_disasm_cache.txt:413067 53e500:	8b 81 28 03 00 00    	mov    eax,DWORD PTR [ecx+0x328] |
| 11 | `?PlayCPKStream@gbBinkVideo@@QAEHH@Z` | engine_sdk_boundary | A1 | 4 | 0x0053ea80 | data/status/_disasm_cache.txt:413603 53ea80:	81 ec 04 01 00 00    	sub    esp,0x104 |
| 12 | `?AudioFadeOut@gbBinkVideo@@QAEXXZ` | engine_sdk_boundary | A1 | 3 | 0x0053ea60 | data/status/_disasm_cache.txt:413589 53ea60:	8b 41 10             	mov    eax,DWORD PTR [ecx+0x10] |
| 13 | `?AudioStopAll@gbBinkVideo@@QAEXXZ` | engine_sdk_boundary | A1 | 3 | 0x0053e950 | data/status/_disasm_cache.txt:413472 53e950:	56                   	push   esi |
| 14 | `?InitSceneAudio@gbBinkVideo@@QAEHH@Z` | engine_sdk_boundary | A1 | 3 | 0x00527f50 | data/status/_disasm_cache.txt:383065 527f50:	8b 44 24 04          	mov    eax,DWORD PTR [esp+0x4] |
| 15 | `?CreateDevice@gbBinkVideo@@QAEHHHHH@Z` | engine_sdk_boundary | A1 | 1 | 0x0053c440 | data/status/_disasm_cache.txt:409875 53c440:	8b 44 24 10          	mov    eax,DWORD PTR [esp+0x10] |
| 16 | `?InitPlayerData@gbBinkVideo@@QAEDXZ` | engine_sdk_boundary | A1 | 1 | 0x0052d230 | data/status/_disasm_cache.txt:389452 52d230:	81 ec 04 01 00 00    	sub    esp,0x104 |
| 17 | `?PlayVideo@gbBinkVideo@@QAEHH@Z` | engine_sdk_boundary | A1 | 1 | 0x0053c5a0 | data/status/_disasm_cache.txt:410017 53c5a0:	83 ec 1c             	sub    esp,0x1c |
| 18 | `?AllocObject@@YAPAXPAX@Z` | declared_undefined | A2 | 16 | 0x00446010 | data/status/_disasm_cache.txt:94254 446010:	8b 44 24 04          	mov    eax,DWORD PTR [esp+0x4] |
| 19 | `??0PalScript@@QAE@XZ` | declared_undefined | A2 | 5 | 0x0043a160 | data/status/_disasm_cache.txt:77424 43a160:	6a ff                	push   0xffffffff |
| 20 | `??1UIButton@@UAE@XZ` | declared_undefined | A2 | 9 | 0x0043f970 | data/status/_disasm_cache.txt:84838 43f970:	6a ff                	push   0xffffffff |
| 21 | `?ClearSubArraySlot@@YAHXZ` | unit_not_linked | B | 10 | 0x00445aa0 | data/status/_disasm_cache.txt:93573 445aa0:	51                   	push   ecx |
| 22 | `?Create@UIFrameWnd@@UAEHHPAUtagRECT@@PAVUIWnd@@@Z` | declared_undefined | B | 8 | 0x00445b90 | data/status/_disasm_cache.txt:93660 445b90:	8b 44 24 04          	mov    eax,DWORD PTR [esp+0x4] |
| 23 | `?Create@UITextArea@@UAEHHPAUtagRECT@@PAVUIWnd@@@Z` | declared_undefined | B | 5 | 0x00445b90 | data/status/_disasm_cache.txt:93660 445b90:	8b 44 24 04          	mov    eax,DWORD PTR [esp+0x4] |
| 24 | `?OnMessage@UITextArea@@UAEHHIH@Z` | declared_undefined | B | 5 | 0x00445d10 | data/status/_disasm_cache.txt:93856 445d10:	33 c0                	xor    eax,eax |
| 25 | `?ShowClipped@UIFrameWnd@@UAEXH@Z` | declared_undefined | B | 4 | 0x00445e70 | data/status/_disasm_cache.txt:94034 445e70:	8b 41 34             	mov    eax,DWORD PTR [ecx+0x34] |
| 26 | `?PushMatrixStacks@@YIXPAX@Z` | declared_undefined | A1 | 6 | 0x00540f60 | data/status/_disasm_cache.txt:416821 540f60:	a1 60 da bf 00       	mov    eax,ds:0xbfda60 |
| 27 | `?PopMatrixStacks@@YIXPAX@Z` | declared_undefined | A1 | 6 | 0x00540fa0 | data/status/_disasm_cache.txt:416851 540fa0:	a1 60 da bf 00       	mov    eax,ds:0xbfda60 |
| 28 | `?AllocEffect@CEffObj@@UAEPAXXZ` | declared_undefined | C | 5 | 无 | data/status/_disasm_cache.txt:441960 55434f:	6a 19                	push   0x19  （_purecall 槽；CEffObj vtable slot7=0x55434f，无实现） |
| 29 | `?UpdateFrame@CEffObj@@UAEXM@Z` | declared_undefined | C | 5 | 无 | data/status/_disasm_cache.txt:220913 4af760:	c2 04 00             	ret    0x4  （CEffObj vtable slot5=0x4af760，折叠桩无独立实现） |
| 30 | `?_TI1_AV_Exception__@@3U_s__ThrowInfo@@A` | crt_boundary | C | 20 | 无 | CRT/RTTI 运行时符号；PAL3 无 repo 实现（边界：CRT） |

### 2.3 四条代表病例与一次改判
> **改判记录（QA rev3→rev4）**：病例 26/27 `PushMatrixStacks`/`PopMatrixStacks` 原记 C，复核发现二进制有实现：`_disasm_cache.txt:240930 4be940 call 0x540f60`（Push）、`:240964 4be99b call 0x540fa0`（Pop），0x540f60/0x540fa0 体均为 `mov eax,ds:0xbfda60` 的真实代码；全库 `call 0x540f60` 11 处。`ida_defs.h` 是本项目手写声明，不是 SDK 证据 ⇒ 两条改 A1，计数由 A1=17/A2=3/B=5/C=5 改为 **A1=19/A2=3/B=5/C=3**。C28/29 也补了 `_disasm_cache` 行号：`55434f: push 0x19`、`4af760: ret 0x4`。


1. **A1 / gbBinkVideo::GetInstance（#1 影响面）**：`?GetInstance@gbBinkVideo@@SAPAVCScreenMode@@XZ`，refs 26；二进制 `0x53df70` 首指令 `mov eax,0x17b41e8`（`_disasm_cache.txt:412588`）。注解 `gbBinkVideo.json` 已有该方法，但生成树没有 `pal3/src/Misc/gbBinkVideo.cpp` 出口 ⇒ A1，不是“注解缺方法”。修法应是生成器域/发射清单，不是补 methods。
2. **A2 / AllocObject**：`?AllocObject@@YAPAXPAX@Z`，refs 16；二进制 `0x446010`（`_disasm_cache.txt:94254`）；生成树 `free_functions.cpp:3607` 有定义，但该单元 42 条错误（首错 C2446 line1511）⇒ A2；先把单元修到 ok，链接自然出现，不需要新符号。
3. **B / UIWnd ctor 误发自由函数**：`?ClearSubArraySlot@@YAHXZ`，refs 10；二进制 `0x445aa0` 是 `UIWnd` ctor（`UIWnd.json` 0x00445aa0 flags=[ctor]），生成树却发成 `free_functions.cpp:3527` 自由函数 ⇒ B；名字存在但 owner 错，按 A 计会误导“补定义”。
4. **B / 继承槽误声明**：`?Create@UIFrameWnd@@...`，refs 8；二进制 `0x445b90` 是 `UIWnd::Create`（vtable slot4），`UIFrameWnd.h:24` 把继承槽重新声明为派生虚函数但没有定义 ⇒ B；`UITextArea` 的 Create/OnMessage、`UIFrameWnd::ShowClipped` 同型。修法是头声明回到继承槽，不是给派生类补空定义。

### 2.4 C 类为什么不算缺口

- `AllocEffect`：`CEffObj` vtable slot7 = `0x55434f _purecall`，原二进制没有实现；补定义反而会造出不存在的虚函数。
- `UpdateFrame`：slot5 = `0x4af760`，体是 `ret 4` 的空折叠桩，不能据此声称有独立语义实现。
- `_TI1_AV_Exception__`：CRT/RTTI 运行时符号，PAL3 不提供实现。

## 3. 压测脚本设计

### 3.1 输入 / 输出

**脚本**：`tools/link_completeness_probe.py`（本卡不写实现，只给设计）

输入：

- `data/status/link_unresolved_buckets.json`（999 行、`meta.generated_at`）
- `data/status/link_census.json`（961 unique、引用站点）
- `asm/pal3/function_identity.json`、`asm/pal3/ida_structs.json`（二进制定义/槽位）
- `data/status/probe_census.json`（owner 单元状态）
- `data/status/_disasm_cache.txt`（原文核对；地址不存在即工具错误）
- `data/annotations/structs/*.json`（vtable 槽与 methods，用于 B 判定）

输出：`data/status/link_completeness.json`

```json
{
  "generated_at": "...",
  "inputs": {"buckets": "...", "probe_census": "...", "identity": "..."},
  "counts": {"total": 999, "A1": 0, "A2": 0, "B": 0, "C": 0, "resolved": 0},
  "cases": [{"symbol": "...", "category": "A1", "binary_va": "0x...", "evidence": "...", "owner_unit": "...", "owner_status": "fail"}],
  "failures": [{"mode": "stale_census", "detail": "..."}]
}
```

### 3.2 退出码语义

| rc | 含义 | 使用 |
|---:|---|---|
| 0 | `material_gap=0` 且 `semantic_gap=0`（C 只允许白名单） | 压测通过 |
| 1 | 存在 A1/A2/B（真缺口） | 默认只报红，不阻断现有门禁 |
| 2 | 输入缺失/JSON 非法/证据地址找不到 | 工具故障，不能当“通过” |

`--strict` 只影响 rc（0/1），不影响写文件；默认模式永远写 JSON、rc=0，避免改变当前 loop 语义。

### 3.3 接进 `cli.py loop` 的位置（不改现有门禁）

- 现有顺序定义在 `pipeline/cli.py:1190`（`LOOP_ORDER = ['apply','export','codegen','probe','match']`），阶段执行在 `pipeline/cli.py:1280-1305`。
- **不把 `link` 加进 `LOOP_ORDER`**。在 `cmd_probe` 的 `[Link]` 摘要段之后（`pipeline/cli.py:1000-1040` 现位置）调用一次 `link_completeness_probe.py`：
  - 默认 `advisory`：打印一行 `[LinkCompleteness] A1=.. A2=.. B=.. C=..`，rc 不传给 probe；
  - `--strict-link-completeness` 才把脚本 rc 并入 probe rc（opt-in）。
- 因为 `loop` 的 `probe` 阶段会调用 `cmd_probe`，压测自动随 loop 跑；`LOOP_ORDER`、现有 `regression_detector`/`link_probe` 门禁不动。

## 4. 失败模式清单（≥5）

| # | 失败模式 | 压测里如何识别 | 误判后果 |
|---:|---|---|---|
| 1 | 快照陈旧：buckets 是历史 999/381，census 已是 371/961 | 比较 `meta.generated_at`、`probe_census.generated_at`、生成树 mtime；任一早于本次 codegen 即标 `stale_census`，rc=2 | 把旧符号当新缺口/把已修当未修 |
| 2 | owner 单元编译失败被误判成 codegen 缺符号 | 查 `probe_census.results[owner].status`；fail ⇒ A2，不归 A1 | 重复补定义，实际只需修单元 |
| 3 | 继承槽被写成派生虚函数 | 符号不在 identity/IDA 方法表，但基类同槽地址存在（UIWnd 0x445b90/0x445d10/0x445e70） ⇒ B | 给派生类补空定义，字节/语义双错 |
| 4 | ICF/折叠/纯虚桩被当成真实现 | 地址在 identity 中对应多个符号、或指令只有 `ret`/`_purecall`、或 vtable 槽是 0x55434f ⇒ C | 为不存在实现造符号 |
| 5 | SDK/`__imp_` 导入被误判 A1 | 头文件有声明 + 二进制无 PAL3 实现 + 符号带 `__imp_`/DLL 导入 ⇒ C | 生成器被迫伪造 SDK 实现 |
| 6 | 签名/mangled 不匹配被当成“已解析” | 同类同方法但参数表/返回型与二进制 identity 不同，或 vtable 槽 owner 不符 ⇒ B（signature_mismatch 10 条优先） | 链接通过但调用约定错，运行期崩 |
| 7 | 一符号多桶/计数不闭合 | 校验 `sum(counts)==total`、`symbol` 唯一、每行有 `census_ref`；不满足 rc=2 | 统计层面漏项/重复 |
| 8 | 证据地址悬空 | 每条 A/B 必须有 `binary_va` 且能在 `_disasm_cache` 找到该地址行；找不到 rc=2 | 结论无法复跑，验收空转 |

## 5. 复跑命令

```bash
python3 - <<'PY'
import json
d=json.load(open('data/status/link_cases_30.json'))
assert d['meta']['total']==30
assert sum(d['meta']['counts'].values())==30
print(d['meta']['counts'])
PY
wc -l docs/audit/2026-12-04-link-completeness-design.md
sha256sum data/status/link_cases_30.json docs/audit/2026-12-04-link-completeness-design.md
```

## 6. 边界与后续卡

- 本卡只读：未改生成器/注解，未跑 apply/export/codegen/probe/match；`link_cases_30.json` 仅为设计样本。
- 真正压测脚本、`cli.py` 接线、`advisory→strict` 切换应另开实现卡；本卡不写 `tools/` 生产代码。
- 30 条不是“全部缺口”，是从当前 999 条分层的压测样本；完备率要等脚本对 961/999 全量跑出。
