# V5 真值扩展第三批：SaleUI / RoleSystem / PalScript / CCBStage（2026-12-04）

## 0 范围与口径（lead 裁定 C）

本卡只落盘 V5 原二进制侧指令真值，不改注解、不跑 codegen。

- `fail_own` 的单元编不出 `.obj`，asm-diff 三数在物理上不存在；本卡不追 obj、不追三数，三数留给后续“四单元可编译”卡。
- 真值来源：`original/PAL3.exe`，用 `objdump -d` 生成 `/tmp/pal3_truth_disasm.txt`（471,544 行），复用 `tools/verify_asm_truth.py` 的区间/末指令口径。
- 函数选择：`asm/pal3/decomp/*.json` 中 `name` 以 `SaleUI::` / `RoleSystem::` / `PalScript::` / `CCBStage::` 开头的函数；按类聚合，不等同于整个 .cpp 文件。
- 地址/指令：`address=0x%08X`，`bytes` 大写十六进制；切片严格 `[VA, VA+size)`，剔除尾部 NOP/INT3。
- 归一化：`retn→ret`、绝对代码地址 `ADDR_XXXX`、去段前缀/尖括号、DWORD/WORD/BYTE PTR 小写、逗号后不留空格。
- 符号：`symbol` 取 `asm/pal3/function_identity.json` 的 mangled；缺失时回退 decomp 名。`demangled` 为 decomp 名。
- 末指令不是 `ret*` 的进入 `excluded_functions`，不放入 `functions`。

## 1 落盘文件与规模

| 单元 | truth 函数 | 指令 | 排除 | 已导出 decomp |
|---|---:|---:|---:|---:|
| `SaleUI` | 28 | 16,953 | 0 | 28 |
| `RoleSystem` | 142 | 13,990 | 2 | 144 |
| `PalScript` | 211 | 8,867 | 9 | 220 |
| `CCBStage` | 223 | 22,075 | 7 | 230 |
| 合计 | 604 | 61,885 | 18 | 622 |

一致性：每单元 `truth + excluded = decomp`（28+0=28、142+2=144、211+9=220、223+7=230）；同一 VA 多符号按 `(VA, symbol)` 去重。

排除函数（`tail_call_jmp` / `last_*`）：

- RoleSystem：`0x00420430`、`0x00420440`（尾 jmp）。
- PalScript：`0x004304E0`、`0x00430500`、`0x00430740`、`0x004307D0`、`0x004307F0`、`0x00430800`、`0x00430810`、`0x00430820`、`0x00430A10`。
- CCBStage：`0x0045A0F0`、`0x0045A270`、`0x0045A4C0`、`0x0045A600`、`0x0045B2E0`、`0x0045B360`、`0x0045B460`。

`size_note`：函数 size 来自 decomp JSON 的 `size_bytes`；与 PDB/identity 不一致时不改，保持 decomp 值。

## 2 校验（checklist3 口径）

```
$ python3 tools/verify_asm_truth.py data/status/asm_truth/SaleUI.json data/status/asm_truth/RoleSystem.json data/status/asm_truth/PalScript.json data/status/asm_truth/CCBStage.json
data/status/asm_truth/SaleUI.json: functions=28 excluded=0 instructions=16953
data/status/asm_truth/RoleSystem.json: functions=142 excluded=2 instructions=13990
data/status/asm_truth/PalScript.json: functions=211 excluded=9 instructions=8867
data/status/asm_truth/CCBStage.json: functions=223 excluded=7 instructions=22075
TOTAL functions=604 instructions=61885 errors=0
RESULT: PASS
```

truth 文件 sha256：

| 文件 | sha256 |
|---|---|
| `data/status/asm_truth/SaleUI.json` | `3eeda8bf2a48862d…` |
| `data/status/asm_truth/RoleSystem.json` | `2157a9382549a1da…` |
| `data/status/asm_truth/PalScript.json` | `16570bc48ccba588…` |
| `data/status/asm_truth/CCBStage.json` | `c5e034540df7446e…` |

## 3 为什么 asm-diff 暂不可用（checklist4 口径）

`data/status/probe_census.json`（generated_at `2026-12-04T14:55:13`，229 单元 / ok184）：

| 单元 | status | 错误数 | 首错 |
|---|---|---:|---|
| `pal3/src/Misc/SaleUI.cpp` | fail | 35 | `SaleUI.cpp:284 C2440 '=' cannot convert from 'int' to 'int *'` |
| `pal3/src/Role/RoleSystem.cpp` | fail | 31 | `RoleSystem.cpp:1139 C2679 '=' const double` |
| `pal3/src/Script/PalScript.cpp` | fail | 23 | `PalScript.cpp:635 C2664 CopyFrom 参数2 char[5] → unsigned long*` |
| `pal3/src/Combat/CCBStage.cpp` | fail | 16 | `CCBStage.cpp:2254 C2440 int(__cdecl*)(CCBStage*,int) → unsigned long` |

四单元均 `fail_own`：`/tmp/pal3_probe` 183 个 `s4_*.obj` 中没有这四类的定义符号，按 `md5(unit)` 也没有对应对象文件；`asm-diff --unit` 取不到生成侧，所以三数/Top3 当前无法计算。这是编译状态事实，不是 truth 的缺陷。

## 4 follow-up

- 四单元 own obj 由后续“让四单元可编译”卡在 lead 窗口内生成后，用 `asm-diff --unit <unit> --json` 补三数与 diff Top3；本卡不追赔。
- `tools/asm_diff.py` 当前缺 `import hashlib`（`NameError`），影响后续三数取数，需由该工具维护卡修复；本卡只读未改。

## 5 复跑命令

```bash
python3 tools/verify_asm_truth.py data/status/asm_truth/SaleUI.json \
  data/status/asm_truth/RoleSystem.json \
  data/status/asm_truth/PalScript.json \
  data/status/asm_truth/CCBStage.json

python3 - <<'PY'
import json
c=json.load(open('data/status/probe_census.json'))
res={r['unit']:r for r in (c.get('s2') or c)['results']}
for u in ['pal3/src/Misc/SaleUI.cpp','pal3/src/Role/RoleSystem.cpp',
          'pal3/src/Script/PalScript.cpp','pal3/src/Combat/CCBStage.cpp']:
    r=res.get(u,{})
    print(u, r.get('status'), len(r.get('errors') or []), (r.get('errors') or [{}])[0])
PY

python3 - <<'PY'
import hashlib, os
for u in ['pal3/src/Misc/SaleUI.cpp','pal3/src/Role/RoleSystem.cpp',
          'pal3/src/Script/PalScript.cpp','pal3/src/Combat/CCBStage.cpp']:
    p='/tmp/pal3_probe/s4_%s.obj'%hashlib.md5(u.encode()).hexdigest()[:8]
    print(u, os.path.exists(p))
PY
```
