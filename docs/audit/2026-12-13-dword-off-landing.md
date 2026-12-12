# `dword_`/`off_` 只读伪名 const 化（#705）

- 执行：2026-12-13 05:0x；写域：`data/annotations/globals.json`、本 doc
- 门禁：`S2 cpp: 231/231 ok | own-fail 0`（`/tmp/cg705.log:334`，census `2026-12-13T05:16:50`）、`check` `0 new errors, 8 warnings — PASS`（`/tmp/check705.log:92`）、`cpp=231`、`L1 536 → 536`（population 3485/3877 不变）

## 1. 判定口径

- 扫描 `data/status/_disasm_cache.txt` 的**内存操作数**（`ds:0xVA` / `[0xVA]`）；地址出现在指令**目的操作数**计写（`mov/add/sub/or/and/xor/inc/dec/fst/fstp/stos` 首操作数），其余计读。
- 「读≥1、写=0」的 `dword_`/`off_` 共 **100** 条；排除数组型（type 含 `[`）后 99 条；已带 `const` 的 15 条不重复改；本批取 `int`/`unsigned int`/`void *` 共 **44** 条。
- 正名未做：44 条没有可证语义名（无字符串/调用协议可对应），按卡面允许的 `const` 档交，不硬造名。

## 2. 逐条落地（旧类型 → 新类型 + 写者证据）

| # | 名字 | VA | 旧 → 新 | 读/写 | 读指令样本 |
|---|---|---|---|---|---|
| 1 | `off_59DC84` | `0x59dc84` | `void *` → `void * const` | 6/0 | `44e038:	8b 0d 84 dc 59 00    	mov    ecx,DWORD PTR ds:0x59dc84` |
| 2 | `off_59DD10` | `0x59dd10` | `unsigned int` → `const unsigned int` | 1/0 | `44c201:	a1 10 dd 59 00       	mov    eax,ds:0x59dd10` |
| 3 | `off_59DD14` | `0x59dd14` | `unsigned int` → `const unsigned int` | 1/0 | `44c254:	8b 15 14 dd 59 00    	mov    edx,DWORD PTR ds:0x59dd14` |
| 4 | `off_59DDB4` | `0x59ddb4` | `int` → `const int` | 1/0 | `44c469:	a1 b4 dd 59 00       	mov    eax,ds:0x59ddb4` |
| 5 | `off_59DDB8` | `0x59ddb8` | `int` → `const int` | 1/0 | `44c4ab:	a1 b8 dd 59 00       	mov    eax,ds:0x59ddb8` |
| 6 | `off_59DDBC` | `0x59ddbc` | `int` → `const int` | 1/0 | `44c4f1:	a1 bc dd 59 00       	mov    eax,ds:0x59ddbc` |
| 7 | `off_59DDC0` | `0x59ddc0` | `int` → `const int` | 1/0 | `44c545:	a1 c0 dd 59 00       	mov    eax,ds:0x59ddc0` |
| 8 | `off_59DDC4` | `0x59ddc4` | `int` → `const int` | 1/0 | `44c577:	a1 c4 dd 59 00       	mov    eax,ds:0x59ddc4` |
| 9 | `off_59DDC8` | `0x59ddc8` | `int` → `const int` | 1/0 | `44c5bd:	a1 c8 dd 59 00       	mov    eax,ds:0x59ddc8` |
| 10 | `off_59DDCC` | `0x59ddcc` | `unsigned int` → `const unsigned int` | 1/0 | `44c361:	8b 15 cc dd 59 00    	mov    edx,DWORD PTR ds:0x59ddcc` |
| 11 | `off_59DDD0` | `0x59ddd0` | `unsigned int` → `const unsigned int` | 1/0 | `44c3ec:	a1 d0 dd 59 00       	mov    eax,ds:0x59ddd0` |
| 12 | `off_59DDD4` | `0x59ddd4` | `unsigned int` → `const unsigned int` | 1/0 | `44c315:	a1 d4 dd 59 00       	mov    eax,ds:0x59ddd4` |
| 13 | `off_59DDDC` | `0x59dddc` | `unsigned int` → `const unsigned int` | 1/0 | `44c2bc:	a1 dc dd 59 00       	mov    eax,ds:0x59dddc` |
| 14 | `off_5AC080` | `0x5ac080` | `unsigned int` → `const unsigned int` | 1/0 | `453ff7:	8b 0d 80 c0 5a 00    	mov    ecx,DWORD PTR ds:0x5ac080` |
| 15 | `off_5AC084` | `0x5ac084` | `int` → `const int` | 1/0 | `4540a8:	a1 84 c0 5a 00       	mov    eax,ds:0x5ac084` |
| 16 | `off_5AC09C` | `0x5ac09c` | `unsigned int` → `const unsigned int` | 1/0 | `45447b:	a1 9c c0 5a 00       	mov    eax,ds:0x5ac09c` |
| 17 | `off_5AE380` | `0x5ae380` | `void *` → `void * const` | 2/0 | `455e3d:	8b 0d 80 e3 5a 00    	mov    ecx,DWORD PTR ds:0x5ae380` |
| 18 | `off_5AE38C` | `0x5ae38c` | `void *` → `void * const` | 2/0 | `455a9a:	8b 0d 8c e3 5a 00    	mov    ecx,DWORD PTR ds:0x5ae38c` |
| 19 | `off_5AE3A8` | `0x5ae3a8` | `void *` → `void * const` | 2/0 | `455b0f:	a1 a8 e3 5a 00       	mov    eax,ds:0x5ae3a8` |
| 20 | `off_5AE3C4` | `0x5ae3c4` | `void *` → `void * const` | 1/0 | `45655d:	8b 0d c4 e3 5a 00    	mov    ecx,DWORD PTR ds:0x5ae3c4` |
| 21 | `off_5B0DA4` | `0x5b0da4` | `int` → `const int` | 1/0 | `4570d9:	a1 a4 0d 5b 00       	mov    eax,ds:0x5b0da4` |
| 22 | `off_5B0E28` | `0x5b0e28` | `unsigned int` → `const unsigned int` | 1/0 | `456c78:	8b 0d 28 0e 5b 00    	mov    ecx,DWORD PTR ds:0x5b0e28` |
| 23 | `off_5B1604` | `0x5b1604` | `int` → `const int` | 1/0 | `456dd7:	a1 04 16 5b 00       	mov    eax,ds:0x5b1604` |
| 24 | `off_5B46C0` | `0x5b46c0` | `void *` → `void * const` | 2/0 | `46bd9f:	8b 15 c0 46 5b 00    	mov    edx,DWORD PTR ds:0x5b46c0` |
| 25 | `off_5B765C` | `0x5b765c` | `void *` → `void * const` | 2/0 | `46fe2a:	a1 5c 76 5b 00       	mov    eax,ds:0x5b765c` |
| 26 | `off_5B9DF0` | `0x5b9df0` | `void *` → `void * const` | 2/0 | `476673:	a1 f0 9d 5b 00       	mov    eax,ds:0x5b9df0` |
| 27 | `off_5B9DF4` | `0x5b9df4` | `void *` → `void * const` | 2/0 | `476697:	8b 0d f4 9d 5b 00    	mov    ecx,DWORD PTR ds:0x5b9df4` |
| 28 | `off_5C5EC4` | `0x5c5ec4` | `void *` → `void * const` | 1/0 | `4860fe:	8b 0d c4 5e 5c 00    	mov    ecx,DWORD PTR ds:0x5c5ec4` |
| 29 | `off_5C641C` | `0x5c641c` | `unsigned int` → `const unsigned int` | 1/0 | `4838eb:	8b 0d 1c 64 5c 00    	mov    ecx,DWORD PTR ds:0x5c641c` |
| 30 | `off_5C6420` | `0x5c6420` | `unsigned int` → `const unsigned int` | 1/0 | `4839e2:	8b 15 20 64 5c 00    	mov    edx,DWORD PTR ds:0x5c6420` |
| 31 | `off_5C7764` | `0x5c7764` | `void *` → `void * const` | 1/0 | `48c6c7:	8b 15 64 77 5c 00    	mov    edx,DWORD PTR ds:0x5c7764` |
| 32 | `off_5C7770` | `0x5c7770` | `int` → `const int` | 1/0 | `48f2c9:	a1 70 77 5c 00       	mov    eax,ds:0x5c7770` |
| 33 | `off_5C7774` | `0x5c7774` | `int` → `const int` | 1/0 | `48f300:	8b 0d 74 77 5c 00    	mov    ecx,DWORD PTR ds:0x5c7774` |
| 34 | `off_5C9370` | `0x5c9370` | `void *` → `void * const` | 1/0 | `4948aa:	a1 70 93 5c 00       	mov    eax,ds:0x5c9370` |
| 35 | `off_5C9378` | `0x5c9378` | `void *` → `void * const` | 1/0 | `498653:	a1 78 93 5c 00       	mov    eax,ds:0x5c9378` |
| 36 | `off_5D11C4` | `0x5d11c4` | `void *` → `void * const` | 2/0 | `4b1f1a:	8b 0d c4 11 5d 00    	mov    ecx,DWORD PTR ds:0x5d11c4` |
| 37 | `off_5E2BC4` | `0x5e2bc4` | `unsigned int` → `const unsigned int` | 1/0 | `523c3f:	a1 c4 2b 5e 00       	mov    eax,ds:0x5e2bc4` |
| 38 | `off_5E525C` | `0x5e525c` | `int` → `const int` | 1/0 | `524ab1:	a1 5c 52 5e 00       	mov    eax,ds:0x5e525c` |
| 39 | `off_5E7ECC` | `0x5e7ecc` | `void *` → `void * const` | 4/0 | `526b22:	a1 cc 7e 5e 00       	mov    eax,ds:0x5e7ecc` |
| 40 | `off_5E7ED8` | `0x5e7ed8` | `void *` → `void * const` | 2/0 | `526c23:	8b 15 d8 7e 5e 00    	mov    edx,DWORD PTR ds:0x5e7ed8` |
| 41 | `off_5E7F20` | `0x5e7f20` | `void *` → `void * const` | 1/0 | `5274ef:	a1 20 7f 5e 00       	mov    eax,ds:0x5e7f20` |
| 42 | `off_5E7F24` | `0x5e7f24` | `void *` → `void * const` | 1/0 | `5275e1:	8b 0d 24 7f 5e 00    	mov    ecx,DWORD PTR ds:0x5e7f24` |
| 43 | `off_5EFAB4` | `0x5efab4` | `void *` → `void * const` | 1/0 | `52b817:	8b 0d b4 fa 5e 00    	mov    ecx,DWORD PTR ds:0x5efab4` |
| 44 | `off_5EFF90` | `0x5eff90` | `int` → `const int` | 1/0 | `52d492:	8b 15 90 ff 5e 00    	mov    edx,DWORD PTR ds:0x5eff90` |
- 写者证据：44 条在 `_disasm_cache.txt` 中**无任何目的操作数命中**（写=0）；写盘后 `check`/S2 复核。

## 3. 门禁原文

```
S2 cpp: 231/231 ok | own-fail 0 | imported-only 0
0 new errors, 8 warnings — PASS
[L1 ratchet] previous 536 -> current 536
[L1 ratchet] population: previous matched=3485/3877 -> current matched=3485/3877
```

## 4. 回退

- `git checkout -- data/annotations/globals.json` 后重跑 `apply→export→codegen`；本批只改 type/source 两字段，无结构体改动。
