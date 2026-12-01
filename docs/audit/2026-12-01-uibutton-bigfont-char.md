# UIButton::m_bBigFont BYTE→char 落地（#157）

## 0. 背景
#123 已授权单点修正（#123 thread seq15）：`UIButton+0x5c` 的类型由 `BYTE` 改为 `char`，以消除
`pal3/src/Misc/MainEquipUI.cpp:3029` 的
`C2664: cannot convert parameter 1 from 'unsigned char *' to 'char *'`。
本卡只做落地与验证，不重复论证。

## 1. 落地前状态
- `git status --porcelain data/annotations/structs`：
  - ` M data/annotations/structs/UIButton.json`（本卡目标，改动来自 #123 的落地尝试）
  - ` M data/annotations/structs/ScriptSystemData.json`（他卡遗留，未触碰）
- `sha256sum data/annotations/structs/UIButton.json` = `ceb7b2f08865c80945edf27c8d03ad4dda12c0e5664b96b00f788a59b9afe866`
- `0x5c` 成员原文（改前）：`{"name":"m_bBigFont","type":"BYTE","source":"gen_headers_9.2"}`
- `ps`：无别的 `cli.py`/`compare_pal3`/`probe_compile`/`codegen` 进程。

## 2. diff
```
@@ -46,8 +46,8 @@
   "0x5c": {
    "name": "m_bBigFont",
-   "type": "BYTE",
-   "source": "gen_headers_9.2",
+   "type": "char",
+   "source": "B:call_site_char_ptr_contract(MainEquipUI.cpp:3029 <= 0x49e8e0 ?(int (**)(char*,...))(v33+28) &m_Ctrlbtn[0].m_bBigFont);原 gen_headers_9.2",
    "evidence_level": "unverified"
   },
```
- `binary_size` 344 未变；`0x48/0x4c/0x50/0x54/0x58/0x60` 等相邻成员偏移未变（`git diff` 只有上述 2 行）。

## 3. 为什么是 char 而不是 unsigned char
- 判据：调用点原型。`MainEquipUI.cpp:3029` 的实参是 `&m_Ctrlbtn[0].m_bBigFont`，被赋给
  `?(int (**)(char*,...))(v33+28)` 形式的函数指针表，编译器报 `C2664 ... 'char *'`（原文见 §4 改前读数）。
- 符号性指令：`grep -c "movsx.*\+0x5c\]" data/status/_disasm_cache.txt` = **0**。
  即**未观测到区分符号性的指令**（无 `movsx`/`idiv` 等依赖符号扩展的读）；判据仅为调用点原型，
  这一点如实记录，不做额外推断。

## 4. 门禁三段（`tools/gates/card_gate.py`）
### check
```
RC=0
0 new errors + 34 frozen(advisory), 198 warnings — PASS
```
### scoped probe（改前→改后）
- 改前（#123 记录）：该单元 2 错 = L1103 `C2113` + L3029 `C2664 ... 'unsigned char *' to 'char *'`。
- 改后：
```
RC=0  cmd=PROBE_ONLY=pal3/src/Misc/MainEquipUI.cpp pipeline/probe_compile.py s2 --out /tmp/card_gate_probe_r0wqyg2r.json
probe units=1 total_errors=1
pal3/src/Misc/MainEquipUI.cpp   fail errors=1
    pal3/src/Misc/MainEquipUI.cpp(1103) : error C2113: pointer can only be subtracted from another pointer
```
⇒ L3029 的 C2664 消失，该单元 2→1（仅剩 L1103 C2113）。

### match（第一次读数被并发重生成污染，已重跑）
- 污染读数（03:20:47）：`previous 206 -> current 66`、population `1249/1364 -> 403/564`、
  140 LOST。原因：`pal3/src` 在 03:15–03:17 被另一路 `codegen all` 整体重写（`find pal3/src -name '*.cpp' -newermt '2026-11-30 03:10' | wc -l` = 229），
  match 期间编译的是半成品树；该读数不采用。
- 重跑（树稳定后，03:21–03:27）：
```
RC=0
[L1 ratchet] previous 206 -> current 206
[L1 ratchet] semantic: previous 12 -> current 12 (L1+sem: 218 -> 218)
[L1 ratchet] population: previous matched=1249/1364 -> current matched=1249/1364
[L1 ratchet] coverage: previous carrier.paired=103 -> current 103
rebaseline: null
LOST (0)
```
⇒ L1 不降、population 不缩、无 rebaseline。

## 5. 复跑命令
```
python3 tools/gates/card_gate.py check
python3 tools/gates/card_gate.py probe --only pal3/src/Misc/MainEquipUI.cpp
python3 tools/gates/card_gate.py match
```
