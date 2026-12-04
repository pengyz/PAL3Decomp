# SaleUI.cpp 34 错分族 + union 双视图落地（#408）

日期：2026-12-04（Asia/Shanghai）。基线 census `2026-12-04T10:0x`（#396 后 184/229 ok，SaleUI 34 错）。

## 0. 结论

- **SaleUI 34→3 错**（≤10 达标），ok `184/229` 不降、ok→fail 0；L1 `266→266`、semantic `13→13`、population `1602/1737` 不缩；check PASS。
- 34 条不是「代码写错」，是**同一块字节被两种视图读**：注解按 `unsigned char[]` 声明、Hex-Rays 按 dword 访问后把局部变量判成整数指针（`_DWORD *`），生成端忠实输出非法 C。
- 落地分两层：①注解层：三成员改 inline union 双视图（lead 裁 B，写域扩到 `structs/SaleUI.json`）；②生成层：只对「单赋值来自 `.dword[N]` 且无指针用法」的 `_DWORD*vN` 声明做 `unsigned int` 还原（Hex-Rays lvar 类型残留，不是按名/按函数特判）。

## 1. 分族（生成端，规则关快照 `PAL3_DISABLE_408_STALE_LVAR=1`，SaleUI 35 条）

| 族 | 条数 | 代表原文（`pal3/src/Misc/SaleUI.cpp:line`） | 根因层 |
|---|---:|---|---|
| A 值→指针 | 2 | `:284 *(int **)(...)= (int)(int *)(99 - v11[1]);`、`:286 ...= (int)(int *)99;` | 生成端 cast 链（`(int)(int *)` 外层去整型），本批未修 |
| E 整数→整数指针 | 3（带出 12 条连锁） | `:740 v36 = this->m_unk_0x150_view.dword[5];`（`_DWORD *v36`）、`:8887 v36 = ...dword[5] + 1;`、`:9196 v65 = ...dword[5];` | Hex-Rays 在 union 双视图后仍把局部判成 `_DWORD *`（lvar 类型残留），本卡 `_fix_stale_pointer_lvar` 修 |
| G 指针算术 | 8（C2107/C2110，随 E 连锁） | `:743 ...m_unk_0x6394[v36]...`、`:9197 ...`、`:9203 ...` | E 族的下游症状，E 修后消失 |
| H const char** | 6（C2446/C2040） | `:9207 (const char *)a3 == (&off_56B504)[v65]`、`:9211`、`:9215` | 同 G，E 修后消失 |
| I 调用实参 | 1（C2664） | `:1025 ...->UIPushButton::CreateFromTemplate("UI\\Assistant\\Equip\\S_up.tga", v65);` | `v65` 为 E 族 lvar 残留，E 修后消失 |

- 规则关共 35 条；规则开剩 3 条（`:284/:286/:1025`）。`1025` 的实参 `v65` 在规则关快照里是 `:9196` 的 lvar 残留，规则开后 `9196` 消失但 `:1025` 仍报，因为该调用点实参是 `LOBYTE(v65)=` 赋值形、不在本规则「单赋值 .dword」判据内 ⇒ follow-up。
- 原 34 条里还有 `unsigned char*→char*`（6）、`void*→int`（3）、`char*→unsigned long`（8）等族，已在 union 落地或 #396 A/B/C/F 规则覆盖；本表只列规则关快照里仍可复现的族。

## 2. 注解 union 双视图（`data/annotations/structs/SaleUI.json`）

| offset | 原名/类型 | 新类型 | 证据 |
|---|---|---|---|
| 0x150 | `m_unk_0x150_view` `unsigned char[40]` | `union { unsigned char raw[40]; unsigned int dword[10]; }` | dword 读 `*(_DWORD*)&[20]`；byte 访问 `asm:410712 mov al,[esi+158h]`、`asm:466778 mov dl,[esi+153h]` |
| 0x668c | `m_unk_0x668c` `unsigned char[104]` | `union { unsigned char raw[104]; unsigned int dword[26]; }` | `asm:141696 mov [eax+esi+668Ch],ecx`、`asm:141701 mov edx,[edx+esi+668Ch]`；按 16B 步长记录块 |
| 0x16d00 | `m_inputSlotStates` `unsigned char[176]` | `union { unsigned char raw[176]; unsigned int dword[44]; }` | byte 写 `asm:141156 mov [esi+16D00h],bl`；dword 读 `asm:141464 mov eax,[esi+16D9Ch]`、`asm:141482 mov eax,[esi+16DA0h]` |

- `binary_size` 105912 不动；`check` 无新增 `[UnionTriviality]`；尾行 **当时（15:03）`0 new + 18 frozen(advisory), 493 warnings — PASS`；当前（15:1x #406 后）`0 new + 17 frozen(advisory), 493 warnings — PASS`**。
- `apply→export` 后 `asm/pal3/ida_structs.json` 时间戳 `2026-12-04T14:5x`（晚于改动），inline union 成员读回 `unsigned int[10]/[26]/[44]`。

## 3. 生成层 lvar 还原（`pipeline/gen/stages/stage5_fixup.py:2072`）

`_fix_stale_pointer_lvar(code)`（开关 `PAL3_DISABLE_408_STALE_LVAR`，调用点 `:2856`）：对每个 `unsigned long/_DWORD/ULONG *vN;` 声明，
- 全函数内**唯一**赋值且右值含 `.dword[`；
- 无解引用 `*vN`、无 `vN->`、无 `&vN`；
- ⇒ 声明改为 `unsigned int vN;`。
只按代码形态判定，无类名/函数名/变量名白名单。

**规则级 before/after（同一 union 注解，仅切开关）**：
- 关：SaleUI **35**，首错 `:284 (A 族)`；本规则覆盖的 E 族首错 `:740 '=' cannot convert from 'unsigned int' to 'unsigned long *'`。
- 开：SaleUI **3**，`:740/:743/:1025` 消失，首错仍 `:284`（A 族，不在本规则）。
## 4. 读数（census `2026-12-04T15:0x`，`/tmp/cg408e.log`）

- `S2 cpp: 184/229 ok | own-fail 45`；`SaleUI.cpp` **fail 3**。
- `check`：`0 new errors + 18 frozen(advisory), 493 warnings — PASS`。
- `match`：`L1 ratchet previous 266 -> current 266`、`semantic 13->13`、`population matched 1602/1737`、`coverage 130`。
- `git diff --stat`：`structs/SaleUI.json 39+/6−`、`stage5_fixup.py 51+`（无其它注解/生成器改动）。

## 5. 复现

```bash
python3 pipeline/cli.py codegen all
python3 - <<'PY'
import json;d=json.load(open('data/status/probe_census.json'))['s2']
print(d['ok'],d['total'],d['fail_own'])
print([ (u['unit'],len(u['errors'])) for u in d['results'] if u['unit'].endswith('SaleUI.cpp')])
PY
python3 pipeline/cli.py check | tail -2
python3 pipeline/cli.py match | grep "L1 ratchet"
```

## 6. 边界与残留

- 未改 `data/annotations/` 之外任何注解；未动 `tools/`、`cli.py`；生成层只加一条形态判据。
- 残留 3 条（§1）与「34 条中 A 族 cast 链」列 follow-up 卡，不在本卡继续扩。
- `m_unk_0x668c` 无独立 byte 形访问，`raw` 视图保留但当前未被使用；不影响 union 大小与 `binary_size`。
