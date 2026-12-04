# V5 差异定性（UIListBox）：L1 却 diff/reloc_only 逐条归因

## 0. 口径、数据与批次

- 生成侧：`/tmp/fas2/ulb2.asm`（`/FAc`，当前树 `pal3/src/UI/UIListBox.cpp`，65 个 `PROC`，`same=0 reloc_only=4 diff=56 missing=0`，truth_funcs=60）。
- 真值侧：`data/status/asm_truth/UIListBox.json`（61 函数 / 3377 指令 / 4 个尾调排除）。
- L1 列表：`data/status/s4_baseline.json` 中 `file=="pal3/src/UI/UIListBox.cpp"` 且 `match_pct==100.0` 的符号。
- **交集只有 10 个函数**，不是全部 60 个；本表只对交集逐条定性。其余 50 个函数不在 L1，不属“L1 却 diff”。
- **批次告警**：lead 在 #398 seq9 指出 L1 列表来自 07:18 轮，而树在 09:40 被 #394 的 collect 修复重新生成；两者可能不同批。本文按 07:18 L1 列表 + 当前 `/FAc` 生成侧定性；lead 正在跑的新一轮 `loop` 会刷新 `s4_l1_identity_cur.json` 与 `/tmp/pal3_probe/s4_*.obj`，之后应按 #398 seq9 用 **obj 来源**（不带 `--cod`）按新 L1 复跑，才可下最终结论。本文不把 `source_diff` 一律归因到注解或源码缺陷。

## 1. L1 交集命令与输出

```bash
python3 - <<'PY'
import json
b=json.load(open('data/status/s4_baseline.json'))['rows']
want='pal3/src/UI/UIListBox.cpp'
syms=[r['symbol'] for r in b if r.get('file')==want and r.get('match_pct')==100.0]
print(len(syms))
print('\n'.join(syms))
PY
```

输出：`10`，符号为 `??_GUIListBox@@UAEPAXI@Z`、`??1UIListBox@@UAE@XZ`、`?Destroy_thunk_3de90@UIListBox@@QAEXXZ`、`?AddRow@UIListBox@@QAEXXZ`、`?GetSubItemInfo@UIListBox@@QAEPAV1@XZ`、`?Destroy@UIListBox@@QAEXXZ`、`?SetColumnHead@UIListBox@@QAEHHH@Z`、`?SetLockSel@UIListBox@@QAEXH@Z`、`?SetItemOffset@UIListBox@@QAEHHH@Z`、`?ReinitScrollbar@UIListBox@@QAEHXZ`。

## 2. 三分类表（10 条）

| # | 符号 | 状态 | n_truth / n_cg | 分类 | 判定理由 |
|---:|---|---|---:|---|---|
| 1 | `??_GUIListBox@@UAEPAXI@Z` | DIFF | 11 / 13 | source_diff | 生成侧多两条（含 flag/delete 分支），非仅重定位 |
| 2 | `??1UIListBox@@UAE@XZ` | DIFF | 24 / 7 | source_diff | 真值析构展开 24 条，生成侧 7 条，控制流不同 |
| 3 | `?Destroy_thunk_3de90@UIListBox@@QAEXXZ` | SAME | 1 / 1 | exact | 单条 `jmp`，两侧相同 |
| 4 | `?AddRow@UIListBox@@QAEXXZ` | SAME | 1 / 1 | exact | 单条 `jmp`，两侧相同 |
| 5 | `?GetSubItemInfo@UIListBox@@QAEPAV1@XZ` | RELOC | 9 / 9 | norm_gap | 指令序列等价，差异是逗号空格 / `rep stosd` 写法 / `ret` 与 `ret 0` / `0x12` 与 `18` 数值写法 |
| 6 | `?Destroy@UIListBox@@QAEXXZ` | DIFF | 13 / 9 | source_diff | 生成侧少 4 条，真值含生成侧缺失的清理/调用 |
| 7 | `?SetColumnHead@UIListBox@@QAEHHH@Z` | DIFF | 24 / 16 | source_diff | 生成侧少 8 条，循环/写入实现不同 |
| 8 | `?SetLockSel@UIListBox@@QAEXH@Z` | DIFF | 3 / 2 | source_diff | 生成侧缺 `mov dword ptr [ecx+1108],eax` |
| 9 | `?SetItemOffset@UIListBox@@QAEHHH@Z` | DIFF | 5 / 3 | source_diff | 生成侧缺两次 `mov dword ptr [ecx+...]` 存储 |
| 10 | `?ReinitScrollbar@UIListBox@@QAEHXZ` | DIFF | 7 / 6 | source_diff | 生成侧缺 `mov dword ptr [esi+84],@ADDR` |

统计：`source_diff=7`、`norm_gap=1`、`prologue_only=0`、`exact=2`；对照 2 条单列，不计入“L1 却差异”（8 条）。

## 3. 8 条 finding 的前 3 条指令对照

归一化记法：`@ADDR`=符号/绝对地址，`[esp+@ADDR]`=栈槽；行内为“助记符 操作数”。

### 1) `??_GUIListBox@@UAEPAXI@Z`（source_diff，11/13）

- truth：`push esi` / `mov esi,ecx` / `call @ADDR`
- cg：`push esi` / `mov esi, ecx` / `call @ADDR`
- 长度差 2 条；生成侧多 flag/delete 分支，属真实控制流差异。

### 2) `??1UIListBox@@UAE@XZ`（source_diff，24/7）

- truth：`push @ADDR` / `push @ADDR` / `mov eax,0`
- cg：`push esi` / `mov esi, ecx` / `call @ADDR`
- 首三条起就不同：真值是 SEH 风格完整析构，生成侧是短体，非序言差异。

### 3) `?GetSubItemInfo@UIListBox@@QAEPAV1@XZ`（norm_gap，9/9）

- truth：`mov edx,ecx` / `push edi` / `mov ecx,0x12`
- cg：`mov edx, ecx` / `push edi` / `mov ecx, 18`
- 逐条同助记符、同操作数（忽略逗号空格/rep 写法/ret0），见 §5。

### 4) `?Destroy@UIListBox@@QAEXXZ`（source_diff，13/9）

- truth：`push esi` / `mov esi,ecx` / `call @ADDR`
- cg：`push esi` / `mov esi, ecx` / `call @ADDR`
- 生成侧少 4 条，非纯格式差异。

### 5) `?SetColumnHead@UIListBox@@QAEHHH@Z`（source_diff，24/16）

- truth：`mov eax,dword ptr [esp+4]` / `push esi` / `mov esi,ecx`
- cg：`mov eax, dword ptr [esp+@ADDR]` / `push esi` / `mov esi, ecx`
- 生成长度少 8 条，循环/写入实现不同。

### 6) `?SetLockSel@UIListBox@@QAEXH@Z`（source_diff，3/2）

- truth：`mov eax,dword ptr [esp+4]` / `mov dword ptr [ecx+1108],eax` / `ret 4`
- cg：`mov eax, dword ptr [esp+@ADDR]` / `ret 4`
- 生成侧缺唯一一次写回，是最直接的源码差证据。

### 7) `?SetItemOffset@UIListBox@@QAEHHH@Z`（source_diff，5/3）

- truth：`mov eax,dword ptr [esp+4]` / `mov edx,dword ptr [esp+8]` / `mov dword ptr [ecx+1180],eax`
- cg：`mov eax, dword ptr [esp+@ADDR]` / `mov edx, dword ptr [esp+@ADDR]` / `ret 8`
- 生成侧缺两次写回。

### 8) `?ReinitScrollbar@UIListBox@@QAEHXZ`（source_diff，7/6）

- truth：`push esi` / `mov esi,ecx` / `lea ecx,[esi+88]`
- cg：`push esi` / `mov esi, ecx` / `lea ecx, dword ptr [esi+88]`
- 生成侧缺 `mov dword ptr [esi+84],@ADDR`，不是序言差异。

## 4. prologue_only 测试（0 条）

对 8 条 finding 逐条尝试跳过 truth/cg 的前 `0..5` 条（要求剩余序列完全相等），再试“末尾 2 条忽略”。

```bash
python3 /tmp/classify401.py 2>/dev/null | python3 -c 'import sys,json; rows=[json.loads(l) for l in sys.stdin if l.strip()]; f=[r for r in rows if r["status"]!="SAME"]; print("findings",len(f)); print("prologue_skip_nonnull",sum(1 for r in f if r["skip"] is not None)); print([(r["symbol"],r["skip"]) for r in f])'
```

输出：`findings 8`、`prologue_skip_nonnull 0`；8 条 skip 全为 `None`。结论：**prologue_only=0**，没有函数能仅靠跳过前导序列变相等；差异都在体内。

## 5. norm_gap 的具体缺口与 #398 建议

`?GetSubItemInfo@UIListBox@@QAEPAV1@XZ` 的 9 条指令序列等价，差异只有四类：

1. 生成侧逗号后带空格：`mov edx, ecx` vs `mov edx,ecx`；`tools/asm_v5_diff.py:60-87` 的 `norm_operand()` 目前只压空白，不删逗号后空格。
2. `rep stos dword ptr [edi],eax`（truth）vs `rep stosd`（cg）。
3. `ret`（truth）vs `ret 0`（cg）。
4. **数值写法**：truth 原文 `mov ecx,0x12`（十六进制）vs cg `mov ecx, 18`（十进制）——两者数值相同，属立即数十六进制/十进制归一（#398 seq7 已定“1–4 位立即数统一成十进制再比”），不是语义差。

已在 #398 thread seq10 提交三条归一化建议（不再改 `tools/asm_v5_diff.py`，该文件由 #398 负责）：

> 1. 在 `norm_operand` 末尾统一 `.replace(', ', ',')`（或按逗号切分后 strip 拼接）。
> 2. 把 `rep stosd` 规范成 `rep stos dword ptr [edi],eax`（`rep movsd` 同理）。
> 3. 把 `ret`/`retn` 的缺省操作数统一成 `0`。

并附：#398 lead seq9 已说明新 loop 会刷新 L1/obj，之后用 `python3 pipeline/cli.py asm-diff --unit UI/UIListBox.cpp`（obj 来源）复跑，再比较 `--cod` 与 `--skip-prologue`。

## 6. JSON 与一致性

- 交付 JSON：`data/status/asm_diff_findings_uiListBox.json`，10 行（8 finding + 2 exact 对照），每行含 `symbol/demangled/va/size/status/n_truth/n_cg/category/category_reason`；8 条 finding 另有 `truth_first3/cg_first3`。
- JSON sha256：`da36401fee4745df698b4fdd21f86335579b981056929c7203502a8788ea4ef8`（见运行时 `sha256sum`）。
- 本文表格与 JSON 行由同一批 `/tmp/items401.json`（10:32–10:38 生成）生成；仅对 10 个 L1 交集函数定性，未改注解、未跑 codegen/match。
- 已知边界：`s4_baseline` 是07:18 轮、生成侧是10:03 的 `/FAc`；`??1UIListBox` 等 `source_diff` 可能是批次差（#398 seq9 已指出），不是本卡判成注解缺陷。新 loop 后需按 obj 来源复议。
