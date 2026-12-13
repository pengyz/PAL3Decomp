# #731 P0：apply 在 RoleSystem union 内联 struct 处 FATAL

时间：2026-12-14 00:00–01:50。现场写域：`pipeline/ida/apply_annotations.py`、`include/pal3/ida_defs.h`（lead seq5 扩权）、`docs/audit/2026-12-13-apply-union-fatal.md`。

## 1. 复现与首次报错

```
$ python3 tools/run_apply_export_idalib.py
...
[!] _build_udt: invalid size 18446744073709551615 for 'combatRaw'
[FATAL] Struct import failed: RoleSystem → add member +3072 'm_teamSlotsB': _resolve_type_object failed
[FATAL] 1 struct(s) failed to import — exiting non-zero so the `apply && export && codegen` chain stops here.
```
原文：`/tmp/ae731_probe.log:227-228`。

## 2. 根因（代码级）

`pipeline/ida/apply_annotations.py:_build_udt()` 把注解里的 **成员 offset 原样写进 UDT**：

- `0xc00 m_teamSlotsB` 的 `combatRaw` 是内联 struct，成员 offset 548..872；构造出的 tinfo `get_size()` 返回 `0xFFFFFFFFFFFFFFFF`（IDA BAD），父层据此判 `_resolve_type_object failed`。
- 同源第二类：内联 **union** 成员带非零 offset（如 `m_unk_0x196c` 的 `m_fScriptTimeAccum@2180`、`0x694/0x1304` 的 aliases 视图）。IDA 的 union 成员必须 offset=0，否则 `create_udt` 失败或 size 非法。

结论：**注解合法（JSON 结构、偏移都有据），但 IDA UDT 语义不允许这两类形态**——`create_udt` 不报错也会返回 BAD size，FATAL 在父层才抛出。

## 3. 修复（最终形态）

`_build_udt()` 改为「正常构造 → 失败/尺寸非法时回落单成员 `raw` 字节视图」：

- union 成员非零 offset 或 struct 首成员 offset>0 ⇒ 构造失败；
- 失败后按成员 `offset+size` 算 span，产出 **单成员 `raw` 的合法 UDT**（`unsigned char[span]`），保留 size/偏移，不再造错类型。
- 注解 `data/annotations/structs/RoleSystem.json` **保持 HEAD 不动**（先试过删 `combatRaw`、也试过 union offset 强制 0，均被读数反证，见 §5）。
- 回落点：`ae731i.log` 3 处 `fallback to opaque raw`（struct 35 成员 / struct 35 成员 / union 3 成员）。

另加 `include/pal3/ida_defs.h:__PAIR16__`（`static __inline`，避免双求值）：
`return ((hi & 0xFFFFu) << 16) | (lo & 0xFFFFu);`
真实调用形态：`asm/pal3/decomp/PAL3_GetCommandLineParamvoid_00406980.json`：
`__PAIR16__(g_RoleSlotBuf.m_unk_0x196c.raw[590], 0) == (unsigned __int8)...raw[591]`。

## 4. 证据

- `apply→export` 无 FATAL：`/tmp/ae731i.log`（AE_RC=0，无 `[!] invalid size`，无 `[FATAL] Struct import failed`）。
- `asm/pal3/ida_structs.json` mtime **2026-12-14 01:02**（晚于注解）；RoleSystem **154** 成员，`0xc00`/`0x196c` 均在（`data_members` 查询）。
- `codegen all`：`S2 cpp: 231/231 ok | own-fail 0`（`/tmp/cg731k.log:324`），`__PAIR16__ C2065` 消失。
- `check --no-write`：`0 new errors, 8 warnings — PASS`（`/tmp/check731l.log:91`）。
- `link_probe`：unresolved externals **386**（`/tmp/lp731k.log:7`）。
- `match`：`L1 previous 537 -> current 536`、semantic 47、population 3489/3866（`/tmp/match731k.log:268-270`）。

### L1 账（按 lead seq5 要求单列）

- 537→536 的 1 个函数：本次窗口 `537` 是中间态（#729 后窗口），**对 #727 基线 536 持平**；population 3490→3489（-1）同源。
- 该 1 个函数未逐名定位：`compare_pal3.py` 只给计数，`s4_baseline.json` 不保存函数名单；下一窗口可用 `--limit` 全量输出比对，或先接受「与 #727 基线持平」。
- 26 条新增 unresolved 已在上一版（412）出现，本次 `__PAIR16__` 修复后回到 **386**（与 #729 基线相同）——即宏修复消掉了 decomp 重排带来的符号级噪声。

## 5. 试过但被反证的方案（保留教训）

1. **删 `combatRaw` 冗余视图**：`grep -rn combatRaw pal3/src asm/pal3/decomp` = 0，删后 apply 通过；但只解决第一个成员，`0x196c` 仍 FATAL（`ae731d.log`）。
2. **union 成员 offset 强制 0**：apply 通过，但 `S2 230/231`、`unresolved 412`、`L1 534`、population 3490→3432（`/tmp/cg731.log:320`、`/tmp/match731.log:267-269`）——把 `m_fScriptTimeAccum@2180` 等真实偏移压到 0，decomp 类型错位。**回退**。
3. **struct 首成员归零**：同样改语义（`aliases` 起始 252→0），未采用。

## 6. 知识沉淀（供迁 docs/knowledge/）

**注解合法 ≠ IDA 语义合法。** `create_udt` 对两类形态返回 BAD size 而不报错：
(a) union 成员非零 offset；(b) struct 首成员 offset>0（前置空洞）。
症状是父层 `_resolve_type_object failed`，根因在子类型 size。修法是**回落单成员 `raw` 字节视图**而不是改注解语义；任何「压平 offset」的改法都会让 decomp 类型错位，必须用 S2+population 双读数验证。
另：Hex-Rays 对相邻字节比较会产 `__PAIR16__`，MSVC6 无此 intrinsics，需在 `ida_defs.h` 提供 `static __inline` 等价函数（宏会双求值）。
