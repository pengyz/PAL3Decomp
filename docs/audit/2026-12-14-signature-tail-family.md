# #736 签名层工单：尾形差异族（ret N vs 尾清栈）

生成时间：2026-12-14T02:45:00+08:00。只读工单，不写 annotations、不跑 codegen/probe。

## 0. 结论

- 人口 **5 条**，来自 `data/status/partial_batch2_orders.json` 中 `fix_detail` 以 `tail_return_mismatch` 开头的全部行。
- `#733` doc `docs/audit/2026-12-14-generator-sib-reg.md:7` 写“4 行”，但源 JSON 实为 **5 行**：第 5 条 `?CheckCurRV@PlayerAtt@@QAEXXZ` @ `0x0043a690`（`n_diff=4`，`compiled_len=32 < size=44`，尾截断子形）. 本卡以 JSON 为准补入，并在 §1/§3 标 `subfamily=tail_truncated`。
- 五条 RET 字节均为 **`c3`（ret，无 imm）**；调用点栈实参均为 **0**；`sig_model.params` 均为 **0**。
- 参数维结论全部 **签名正确属 codegen**：没有 N→N+1 或 N→N−1 的参数变化，不改参数表。
- 差异实际在 **返回物化/返回类型**：`pop ecx` vs `add esp,4`、`pop edi` vs `or eax,-1`、`mov al,1` vs `mov eax,1`；这些属于返回类型/报表层，不是本卡的补参/减参。

## 1. 逐条三数并列

| # | 符号 | VA | n_diff | RET 字节 | 调用点栈实参 | sig_model.params | 原尾形 | 编译尾形 | 结论 |
|---:|---|---|---:|---|---|---:|---|---|---|
| 1 | `?Op_RoleFaceRoleEx@PalScript@@QAEDXZ` | `0x004365c0` | 2 | c3（ret，无 imm） | 0 条直接 call；仅在 0x432ddf 写入函数指针，间接调用；可见栈实参 0 | 0 | `59 c3  (pop ecx; ret)` | `83 c4 04 c3  (add esp,4; ret)` | 签名正确属 codegen |
| 2 | `?Op_RoleTurnFaceAEx@PalScript@@QAEDXZ` | `0x004365d0` | 2 | c3（ret，无 imm） | 0 条直接 call；仅在 0x432df0 写入函数指针，间接调用；可见栈实参 0 | 0 | `59 c3  (pop ecx; ret)` | `83 c4 04 c3  (add esp,4; ret)` | 签名正确属 codegen |
| 3 | `?ResetAllData@CCBStage@@QAEHXZ` | `0x00504e30` | 2 | c3（ret，无 imm） | 1 条直接 call：0x504e0a  `mov ecx,esi; call 0x504e30`；栈实参 0 | 0 | `5f c3  (pop edi; ret)` | `83 c8 ff 5f c3  (or eax,-1; pop edi; ret)` | 签名正确属 codegen |
| 4 | `?Update@CCBStageCam@@QAEHXZ` | `0x005054e0` | 2 | c3（ret，无 imm） | 1 条直接 call：0x4fc02e  `mov ecx,[ebp+0x10]; call 0x5054e0`；栈实参 0 | 0 | `b0 01 c3  (mov al,1; ret)` | `b8 01 00 00 00 c3  (mov eax,1; ret)` | 签名正确属 codegen |
| 5 | `?CheckCurRV@PlayerAtt@@QAEXXZ` | `0x0043a690` | 4 | c3（ret，无 imm） | 0 条直接 call；全库未见直接调用/取址，间接或未调用；可见栈实参 0 | 0 | `59 c3  (pop ecx; ret)` | `59 c3`（编译仅 32B，尾部缺失 12B） | 签名正确属 codegen（`subfamily=tail_truncated`） |

## 2. 逐条证据

### 1. `?Op_RoleFaceRoleEx@PalScript@@QAEDXZ` @ `0x004365c0`

- RET：c3（ret，无 imm）；原尾 `59 c3  (pop ecx; ret)`，编尾 `83 c4 04 c3  (add esp,4; ret)`。
- 调用点：0 条直接 call；仅在 0x432ddf 写入函数指针，间接调用；可见栈实参 0；现有 `sig_model.params=0`。
- return_note：原体丢弃被调函数返回值（void 语义），现 sig_model.return=char；返回类型是 annotation 层另一问题，本卡参数数=0 不改。
- 证据：0x4365c0 首 9B：6a 01 e8 ... 59 c3；diff offset7/8 见 partial_batch2_orders#2；0x432ddf `mov ds:0xd8d198,0x4365c0`；structs/PalScript.json 0x004365c0 sig_model.params=[]。

### 2. `?Op_RoleTurnFaceAEx@PalScript@@QAEDXZ` @ `0x004365d0`

- RET：c3（ret，无 imm）；原尾 `59 c3  (pop ecx; ret)`，编尾 `83 c4 04 c3  (add esp,4; ret)`。
- 调用点：0 条直接 call；仅在 0x432df0 写入函数指针，间接调用；可见栈实参 0；现有 `sig_model.params=0`。
- return_note：同 #1：原体丢弃返回值，现 sig_model.return=char；返回类型另判，param 维正确。
- 证据：0x4365d0 首 9B；diff offset7/8 见 partial_batch2_orders#3；0x432df0 `mov ds:0xd8d1a8,0x4365d0`；structs/PalScript.json 0x004365d0 params=[]。

### 3. `?ResetAllData@CCBStage@@QAEHXZ` @ `0x00504e30`

- RET：c3（ret，无 imm）；原尾 `5f c3  (pop edi; ret)`，编尾 `83 c8 ff 5f c3  (or eax,-1; pop edi; ret)`。
- 调用点：1 条直接 call：0x504e0a  `mov ecx,esi; call 0x504e30`；栈实参 0；现有 `sig_model.params=0`。
- return_note：原尾不写 eax（void 语义），现 sig_model.return=int 且编出 `or eax,-1`；返回类型/返回值语义另判；参数=0 正确。
- 证据：0x504e30 size45, diff offset43/44；call 0x504e0a；structs/CCBStage.json 0x00504e30 sig_model.params=[]，return=int。

### 4. `?Update@CCBStageCam@@QAEHXZ` @ `0x005054e0`

- RET：c3（ret，无 imm）；原尾 `b0 01 c3  (mov al,1; ret)`，编尾 `b8 01 00 00 00 c3  (mov eax,1; ret)`。
- 调用点：1 条直接 call：0x4fc02e  `mov ecx,[ebp+0x10]; call 0x5054e0`；栈实参 0；现有 `sig_model.params=0`。
- return_note：原体只写 al（1 字节返回），现写 eax（4 字节）；返回宽度属 annotation/return 层另判；参数=0 正确。
- 证据：0x5054e0 size8, diff offset5/7；call 0x4fc02e；structs/CCBStageCam.json 0x005054e0 sig_model.params=[]，return=BOOL。

### 5. `?CheckCurRV@PlayerAtt@@QAEXXZ` @ `0x0043a690`（`subfamily=tail_truncated`）

- RET：c3（ret，无 imm）；原尾 `59 c3  (pop ecx; ret)`（尾前 `push 0x401800; call 0x553041; pop ecx; ret`），编尾 `59 c3`。
- 编短：`compiled_len=32 < size=44`，尾部缺失 12B（原尾的 `push/call/pop/ret` 未生成）；diffs `[20,25,30,31]`。
- 调用点：全库未见直接 `call 0x43a690` / 取址，间接或未调用；可见栈实参 0；现有 `sig_model.params=0`。
- return_note：原体尾为全局标志设置 + `push 0x401800; call 0x553041; pop ecx; ret`；返回类型/尾调用属 codegen+annotation 另判；参数=0 正确。
- 证据：0x43a690 size44/compiled_len32，PE 尾 `59 c3`；`partial_batch2_orders#40`；structs/PlayerAtt.json 0x0043a690 sig_model.params=[]。

## 3. 族聚合与工单

- `tail_return_mismatch`：**5 条**（其中 `subfamily=tail_truncated` 1 条）；**补参 0 / 减参 0 / 签名正确属 codegen 5**。
- 建议另立一张 **返回类型/返回物化** 卡，按 `#733 §5` 的判据逐条核：`pop reg; ret` 且无返回值赋值⇒void；`mov al,imm; ret`⇒1 字节返回；`mov eax,imm; ret`⇒4 字节。
- 本卡不落库：不修改 `sig_model.params`、不改函数体、不跑 codegen；5 条均保持原签名参数。

## 4. 复跑

```bash
python3 - <<PY
import json
d=json.load(open("data/status/partial_batch2_orders.json"))
rows=[r for r in d["rows"] if r.get("fix_detail","").startswith("tail_return_mismatch")]
print(len(rows), [(r["symbol"],r["va"],r["n_diff"]) for r in rows])
PY
```

- 预期输出：`5 [(...)]`；本 doc 的 5 行与 JSON `rows` 逐条一致。
