# PropUI 占位成员复核（#75，2026-11-28）

## 0. 结论（先说结果）

按「PropUI 有体方法精确跨度」逐条复核 21 个占位成员后，**没有一条能给出语义名**：
- 唯一宽度异常是 `0x2e0` 的三处 `mov BYTE PTR [edi+0x2e0]`，但其基址是 `esi+0x65cc` 子对象（不是 `this`）；
- 卡面另外两条证据（`0x22c` float 数组、`0x178` 子对象锚点）在 PropUI 方法内分别 0 次命中、9 次仅取址，见 §3；
- `0x486c`/`0x4870` 是唯一以 `this` 为基址的写入，但全文无任何读取点，语义无法从使用方反推。

因此本卡**不改 PropUI.json**：改类型/改名都会把「子对象内偏移」或「无使用者的写点」登记成 PropUI 成员语义，属于新错归属。PropUI.json 当前也不含新增占位名（核对见 §5）。

## 1. 方法

1) 从 `data/annotations/structs/PropUI.json` 取 21 个占位成员（形态 `m_unk_*`/`m_nTodo_*`/`m_todo_*`/`_tail_*`/纯地址后缀）；
2) 从 `asm/pal3/decomp/PropUI_*.json` 取每个方法的 `va` 与 `size_bytes`，得到精确地址区间（共 20 个有体方法）；
3) 在 `data/status/_disasm_cache.txt` 中只统计落在这些区间内的 `+0xOFF]` 访问，记录命中数、访问宽度（BYTE/WORD/DWORD/QWORD/fp）与例证指令；
4) 对每个命中点再判基址寄存器是否等于 `this`（同函数内用已注解成员校准，例如 `[esi+0x48]`=`bkWndX`）。

## 2. 21 个占位成员逐条

| 偏移 | 当前名 | 当前类型 | 命中 | 访问宽度 | 例证（前两条） | 结论 |
|---|---|---|---|---|---|---|
| 0x178 | m_nTodo_178 | int | 9 | dword/word | 0x46d347 lea    ecx,[edi+0x178]; 0x46e447 lea    ecx,[edi+0x178] | 仅 DWORD 访问，宽度无矛盾；语义无锚点 ⇒ 不改 |
| 0x190 | m_nTodo_190 | int | 0 | — | — | 本类方法内无访问 ⇒ 缺证据，不改 |
| 0x1f4 | m_nTodo_1F4 | int | 4 | dword/word | 0x46f20c mov    ecx,DWORD PTR [edi+0x1f4]; 0x46fc3b mov    ecx,DWORD PTR [ebp+0x1f4] | 仅 DWORD 访问，宽度无矛盾；语义无锚点 ⇒ 不改 |
| 0x1f8 | m_nTodo_1F8 | int | 4 | dword/word | 0x46f204 cmp    eax,DWORD PTR [edi+0x1f8]; 0x46fc33 cmp    edi,DWORD PTR [ebp+0x1f8] | 仅 DWORD 访问，宽度无矛盾；语义无锚点 ⇒ 不改 |
| 0x22c | m_nTodo_22C | int | 0 | — | — | 本类方法内无访问 ⇒ 缺证据，不改 |
| 0x258 | m_nTodo_258 | int | 0 | — | — | 本类方法内无访问 ⇒ 缺证据，不改 |
| 0x260 | m_nTodo_260 | int | 10 | dword/fp/word | 0x46de84 fild   DWORD PTR [edx+0x260]; 0x46de9a mov    ecx,DWORD PTR [eax+0x260] | 仅 DWORD 访问，宽度无矛盾；语义无锚点 ⇒ 不改 |
| 0x2d0 | m_nTodo_2D0 | int | 5 | dword/word | 0x46d357 mov    DWORD PTR [edi+0x2d0],0x20; 0x46e3f5 mov    DWORD PTR [edi+0x2d0],0x18 | 仅 DWORD 访问，宽度无矛盾；语义无锚点 ⇒ 不改 |
| 0x2d4 | m_nTodo_2D4 | int | 6 | dword/word | 0x46d361 mov    DWORD PTR [edi+0x2d4],0x10; 0x46e3ff mov    DWORD PTR [edi+0x2d4],0x28 | 仅 DWORD 访问，宽度无矛盾；语义无锚点 ⇒ 不改 |
| 0x2d8 | m_nTodo_2D8 | int | 1 | dword/word | 0x46d36b mov    DWORD PTR [edi+0x2d8],ebx | 仅 DWORD 访问，宽度无矛盾；语义无锚点 ⇒ 不改 |
| 0x2dc | m_nTodo_2DC | int | 3 | dword/word | 0x46d371 mov    DWORD PTR [edi+0x2dc],ebx; 0x4706b7 mov    edx,DWORD PTR [edi+0x2dc] | 仅 DWORD 访问，宽度无矛盾；语义无锚点 ⇒ 不改 |
| 0x2e0 | m_nTodo_2E0 | int | 3 | byte | 0x46e463 mov    BYTE PTR [edi+0x2e0],cl; 0x46e473 mov    dl,BYTE PTR [edi+0x2e0] | 宽度=1 字节，但基址为 `esi+0x65cc` 子对象，非本类成员 ⇒ 不改 |
| 0x320 | m_nTodo_320 | int | 0 | — | — | 本类方法内无访问 ⇒ 缺证据，不改 |
| 0x48c | m_nTodo_48C | int | 1 | dword/word | 0x46e217 mov    DWORD PTR [edi+0x48c],0xfffffffa | 仅 DWORD 访问，宽度无矛盾；语义无锚点 ⇒ 不改 |
| 0x490 | m_nTodo_490 | int | 1 | dword/word | 0x46e221 mov    DWORD PTR [edi+0x490],0xa | 仅 DWORD 访问，宽度无矛盾；语义无锚点 ⇒ 不改 |
| 0x1118 | m_nTodo_1118 | int | 0 | — | — | 本类方法内无访问 ⇒ 缺证据，不改 |
| 0x3648 | m_nTodo_3648 | int | 1 | — | 0x46d17a lea    ecx,[ebp+0x3648] | 仅取址（子对象/数组基座）⇒ 非标量成员，不改 |
| 0x3650 | m_nTodo_3650 | int | 1 | — | 0x46d196 lea    edi,[ebp+0x3650] | 仅取址（子对象/数组基座）⇒ 非标量成员，不改 |
| 0x3c90 | m_nTodo_3C90 | int | 1 | — | 0x46d1b7 lea    edi,[ebp+0x3c90] | 仅取址（子对象/数组基座）⇒ 非标量成员，不改 |
| 0x486c | m_nTodo_486C | int | 1 | dword/word | 0x46ea84 mov    DWORD PTR [esi+0x486c],ecx | 以 this 写入，但无读取点 ⇒ 语义未证，不改 |
| 0x4870 | m_nTodo_4870 | int | 1 | dword/word | 0x46ea90 mov    DWORD PTR [esi+0x4870],eax | 以 this 写入，但无读取点 ⇒ 语义未证，不改 |

## 3. 卡面三条证据的复核

1. **`0x22c`（卡面称 float 数组步长 4）**：卡面引 `lea edi,[ebx+edx*4+0x22c]`/`fstp DWORD PTR [ebx+edx*4+0x22c]`，但 `grep -n "0x22c\]" data/status/_disasm_cache.txt` 的 20 行全部落在别人的方法段（0x426xxx/0x429xxx/0x451xxx/0x452xxx 与 `[esp+0x22c]` 栈槽）；按精确跨度扫 PropUI 方法段命中 **0**。⇒ 不成立。
2. **`0x2e0`（卡面称按字节）**：字节宽度成立（3 处 `mov BYTE PTR [edi+0x2e0]`，`0x46e463/0x46e473/0x46e488`），但 `0x46e3db` 有 `lea edi,[esi+0x65cc]`，其后所有 `[edi+0xN]` 都是该子对象的偏移；反编译同源写作 `*((_BYTE *)&this->ml_ListProp + 1080)`（OpenScript 的 pData）。⇒ 宽度对，归属错，不改 PropUI 成员。
3. **`0x178`（卡面称 164 处取址/取值）**：9 处均为 `lea ecx,[edi+0x178]`（InitUI `0x46d347`、InitPlayerList `0x46e447/0x46e496`、OnMessage `0x4706a6/0x470727/0x470745`），反编译对应 `PalScript::OpenScript((PalScript*)((char*)&this->ml_ListProp + 376), …)` ⇒ 子对象基座，不是本类第 0x178 号成员。

## 4. 要真正正名，还缺什么

- `ml_ListProp@0x6474` 只标了 72B（`UIListBox`），但方法把它当大块 blob 基址用（`+0x428`、`+0x438`、`+0x1080`、`+0x1092`），这些地址目前没有任何成员承载；
- 需要一张布局审计卡：以 `0x65cc`/`0x689c` 等真实基址为锚，查清 `0x6474` 之后到 0x6xxx 的对象边界（各自 ctor 调用点、vtable、尺寸），再由绑定关系决定 PropUI 是否真的拥有这些占位成员；
- 完成后本卡的 21 行表可直接复用，只需把「归属哪个对象」一列填上。

## 5. 核对与复跑

```bash
# 1) PropUI 当前占位名（应为 21 个，且与 #74 白名单一致）
python3 - <<'PY'
import json,re
d=json.load(open('data/annotations/structs/PropUI.json'))
F=re.compile(r'^(m_unk_|m_nTodo_|m_todo_|_tail_)|_0x[0-9A-Fa-f]+$')
print(sum(1 for k,v in d['known_members'].items() if F.search(v.get('name',''))))
PY
# 2) 本卡未改 PropUI.json
git status --porcelain data/annotations/structs/PropUI.json   # 期望：空
# 3) 重新生成 §2 表（方法跨度 + 缓存扫描）
python3 /tmp/ccct75/scan_table.py   # 脚本与 /tmp/ccct75/table.tsv 同源
```

> 说明：`binary_size` 与成员数未变（29056 / 全部成员数不变），未改任何类型，未跑 apply/export/codegen。probe/match 的补跑读数见 §6。

## 6. 管线读数（返工轮补跑，2026-11-28 02:34–02:43）

本卡零注解改动、零生成面改动（唯一交付是本文档），读数的作用是**证明外部环境状态**，不是本卡产物。

| 命令 | 结果 | 关键数 |
|---|---|---|
| `python3 pipeline/cli.py probe all` | `PROBE_RC=1` | census `2026-11-28T02:34:20`：`s2={total:229, ok:161, fail_own:68, fail_imported_only:0}`，错误 581 |
| `python3 pipeline/cli.py match`（单跑，前后 `ps` 无管线进程） | `MATCH_RC=1` | `L1 204→198`、population `1234/1349→1180/1293`、coverage `101→96` |

`match` 丢失的 6 个函数与 #60 审计完全一致：`CCBPanelSlot::scalar deleting destructor @0x4431b0`、`CCBUIPanel::FocusCurrentRole @0x449b90`、`CCBUIPanel::SetUserData @0x449980`、`CCBUIPanel::scalar deleting destructor @0x4461d0`、`UIPushButton::IsHidden @0x4538d0`、`UIPushButton::scalar deleting destructor @0x4407a0`。它们所在单元 `CCBUIPanel.cpp`、`UIPushButton.cpp` 当前编译失败，属存量债，与本卡写域无关。

同一读数在两条独立线上复现（QA 02:24 与我 02:34），说明是稳定环境值；因此本卡原文第 3 条「读数达标」在本卡写域内不可满足，需按口径 A（无注解改动卡不要求 probe/match，另开六条 L1 归因卡）裁。
