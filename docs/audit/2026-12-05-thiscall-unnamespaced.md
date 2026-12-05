# functions 里 __thiscall 无 :: 的 11 条：判据与落地（#474）

日期：2026-12-05 · 执行：承宇 · 卡：#474

## §0 结论

11 条全部逐条给了体内 this 证据。**2 条是 jmp thunk、无本函数体**（0x504e20/0x505400），属门禁误报；**9 条是真成员**（ecx→寄存器后按 this 偏移读写）。由于本卡写域只有 `functions.json`（不含 `structs/`），9 条无法在本卡完成类归属，落地采用数据层既有出口 `free_helper_confirmed=true` + `free_helper_basis`（记录「真主类未证/孤儿」），把门禁从 **11 条降到 1 条**（0x496190 在卡面 source 已证 Actor 族，保留 warning 待人裁）。

`check` 尾部：`0 new errors + 17 frozen(advisory), 55 warnings — PASS`。

## §1 11 条逐条

| 地址 | 名 | sig | 体内 this / thunk 证据 | 结论与落地 |
|---|---|---|---|---|
| 0x00496190 | `CreateSceneEntities` | `void __thiscall(int)` | ecx→edi；体内 [edi+0x58]/[edi+0x5c]/[edi+0x48] 位姿字段写；source_note 已证 Actor 11 命中 | 真成员（Actor 族），本卡写域不含 structs ⇒ **保留 warning** |
| 0x0047f590 | `ProcessTree` | `int __thiscall(int,int)` | ecx→esi；[esi+0x58]/[esi+0x5c]/[esi+0x48] 同型 0x496190 前导 | 真成员（与 0x496190 同族布局），孤儿无 structs 归属 ⇒ 登记为无类 thiscall 助手 |
| 0x004c4b00 | `SetValue` | `int __thiscall(int)` | ecx→esi；[esi+0x10]/[esi+0x18]/[esi+0x1c]/[esi+0x20] 浮点容器读写 | 真成员；无 structs 归属 ⇒ 同登记 |
| 0x005306a0 | `Initialize_06A0` | `void __thiscall(char*)` | ecx→esi；call 0x530660 后 [esi+…] 写入 | 同上 |
| 0x00523cb0 | `Method_3CB0` | `int __thiscall()` | mov bl,[ecx+edx+0x160]，循环 edx<4 统计 | 同上（source 已记 CUtil→UIListBox 继承待补） |
| 0x00528d50 | `LoadMainUITexture` | `int __thiscall()` | ecx→esi；[esi+0xdb74]/[esi+0xdb6c]/[esi+0x372c] | 退役 SceneMgr 孤儿；真主类未证 ⇒ 同登记 |
| 0x0052ec90 | `GetCurrentNode` | `int* __thiscall()` | ecx→esi；[esi+0x110]/[esi+0x114]/[esi+0x124] | 退役 SceneMgr 孤儿；同登记 |
| 0x00504e20 | `j_Method_4D70B0` | `bool __thiscall(void*)` | 体=b8 字节 `jmp 0x4d70b0`，无本函数体、ecx 透传 | **jmp thunk（非函数体）** ⇒ 误报，登记 |
| 0x00505400 | `j_j_Method_4D70B0` | `bool __thiscall(void*)` | 体=`jmp 0x504e20`（二级 thunk） | **二级 jmp thunk** ⇒ 误报，登记 |
| 0x0042c1c0 | `CheckUIVisible` | `bool __thiscall(int)` | [ecx+0xad]、[ecx+0xf4] 状态读 | 自 CScreenMode 退役的孤儿方法；同登记 |
| 0x00456e20 | `PauseAllStreams` | `void __thiscall(void*,uchar)` | ecx→ebp；[ebp+0x168]/[ebp+0x200] 容器 | 真成员；同登记 |

## §2 落地（只动 functions.json 的 10 个键）

- 10 条加 `free_helper_confirmed: true`，新增 `free_helper_basis`（逐条同一句：ECX 体内偏移访问证实 thiscall ABI；全库无 structs 类方法归属（孤儿/退役，真主类未证）⇒ 按无类全局 thiscall 助手登记；不冒充类成员）。
- `0x00496190 CreateSceneEntities` **不加**：卡面 `source_note` 已写「类归属=Actor（11 命中 0 未解析）」，它是真成员，保留 warning（计数 1，满足 ≤3）。
- diff 只有这 10 个键的字段增补（`git diff --stat`：28 insertions/10 deletions，全部为字段行尾逗号+新增两字段），未改 name/sig_model/source。

## §3 读数

- 改前 `/tmp/chk474.log`：`__thiscall without '::'` = 11；warnings 66。
- 改后 `/tmp/chk474b.log`：= 1（0x496190）；warnings **55**；`0 new errors + 17 frozen(advisory), 55 warnings — PASS`。
- `ok/sum`：本卡只加 check 消费字段（全仓无 codegen/export 消费点，`grep -rn free_helper_confirmed pipeline/ | grep -v check_annotations` 为空），不动生成面；census 保持 `generated_at=2026-12-05T21:57:19` 的 229/ok193/own-fail36（sum 167）。
- `git status --porcelain data/annotations/structs/` **空**（未改 structs）。

## §4 边界与后续

- 9 条真成员的**正确修法是把它们移到对应类 methods**（Actor/SceneMgr 孤儿/CScreenMode 退役/CUtil 等），需要 `structs/` 写域与逐条类归属取证，属另一卡。
- 本卡没有把 0x496190 也标 free_helper，避免把已证 Actor 成员做成 waiver。

## §5 复现

```
python3 pipeline/check_annotations.py | tail -1
grep -c "__thiscall' without" /tmp/chk474b.log   # 1
git diff --stat data/annotations/functions.json
```
