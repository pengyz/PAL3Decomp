# `word_*`/`flt_*`/`unk_*` 四分类（按 lead 裁定拆类，只读）

## §0 结论

当前 `globals.h` 唯一 `word_*`/`flt_*`/`unk_*` 符号 **257** 条（word169/flt51/unk37；命令见 §1）。按 lead #692 thread seq4 裁定 (a) 拆为四档：
- `scalar_write_only`（只有直接写）：**165**
- `scalar_read_only`（只有直接读）：**49**
- `member_view`（父对象成员/数组元素）：**3**
- `string_or_pad`（串/填充/待证）：**40**

> 裁定原文：`word_*` 只有初始化写、`flt_*` 只有读，是两类不同的真实现象；不把 `scalar_real` 合并成“必须读写”逼人编造另一侧。`string_or_pad` 保留“待证”，不并入 scalar。

## §1 人口与判据
```bash
grep -oE '\b(?:word|flt|unk)_[A-Za-z0-9_]+' pal3/src/globals.h | sort -u | wc -l   # 257
```
- `scalar_write_only`：至少一条直接绝对写、无直接读；`scalar_read_only`：至少一条直接读、无直接写。
- `member_view`：VA 落在 `annotations/globals` 的字符数组区间内，父对象+offset；父对象可只存在于注解（如 `byte_A01B00 char[4]` 已不在 globals.h）。
- `string_or_pad`：无直接绝对访问，按串/填充/表基址待证处理，不冒充标量。
- `fstp/fst/fistp/fist` 是写（store+pop）；本卡首版把 `fstp` 当读，已修正。

## §2 四档计数
| 分类 | 条数 | 说明 |
|---|---:|---|
| scalar_write_only | 165 | 只有直接写 |
| scalar_read_only | 49 | 只有直接读 |
| member_view | 3 | 父对象+offset（父可取自注解） |
| string_or_pad | 40 | 无直接访问，待证 |

## §3 前 100 条明细
| # | VA | name | prefix | class | evidence |
|---:|---|---|---|---|---|
| 1 | 0x017A8E68 | `flt_17A8E68` | `flt` | `scalar_write_only` | read=0 无；write=1 0x004DB2A8: `d9 1d 68 8e 7a 01` `fstp   DWORD PTR ds:0x17a8e68` — CCBAI (unnamed) @0x004DB2A0 |
| 2 | 0x017AD598 | `flt_17AD598` | `flt` | `scalar_write_only` | read=0 无；write=1 0x0051D708: `d9 1d 98 d5 7a 01` `fstp   DWORD PTR ds:0x17ad598` — identity 无行 |
| 3 | 0x0056A610 | `flt_56A610` | `flt` | `scalar_read_only` | read=226 0x00401A63: `d8 0d 10 a6 56 00` `fmul   DWORD PTR ds:0x56a610` — identity 无行；write=0 无 |
| 4 | 0x0056A63C | `flt_56A63C` | `flt` | `scalar_read_only` | read=279 0x00402DB4: `d8 2d 3c a6 56 00` `fsubr  DWORD PTR ds:0x56a63c` — GRPinput (unnamed) @0x00402D20；write=0 无 |
| 5 | 0x0056A644 | `flt_56A644` | `flt` | `scalar_read_only` | read=390 0x00402D97: `d9 05 44 a6 56 00` `fld    DWORD PTR ds:0x56a644` — GRPinput (unnamed) @0x00402D20；write=0 无 |
| 6 | 0x0056A648 | `flt_56A648` | `flt` | `scalar_read_only` | read=13 0x00402D91: `d8 25 48 a6 56 00` `fsub   DWORD PTR ds:0x56a648` — GRPinput (unnamed) @0x00402D20；write=0 无 |
| 7 | 0x0056A64C | `flt_56A64C` | `flt` | `scalar_read_only` | read=20 0x00402D5B: `d8 3d 4c a6 56 00` `fdivr  DWORD PTR ds:0x56a64c` — GRPinput (unnamed) @0x00402D20；write=0 无 |
| 8 | 0x0056A658 | `flt_56A658` | `flt` | `scalar_read_only` | read=20 0x00403C9F: `d8 0d 58 a6 56 00` `fmul   DWORD PTR ds:0x56a658` — GRPinput (unnamed) @0x00403B80；write=0 无 |
| 9 | 0x0056A65C | `flt_56A65C` | `flt` | `scalar_read_only` | read=3 0x00404470: `a1 5c a6 56 00` `mov    eax,ds:0x56a65c` — identity 无行；write=0 无 |
| 10 | 0x0056A668 | `flt_56A668` | `flt` | `scalar_read_only` | read=2 0x004057F9: `d8 1d 68 a6 56 00` `fcomp  DWORD PTR ds:0x56a668` — PAL3 (unnamed) @0x004055D0；write=0 无 |
| 11 | 0x0056A6C0 | `flt_56A6C0` | `flt` | `scalar_read_only` | read=13 0x004056AF: `d8 1d c0 a6 56 00` `fcomp  DWORD PTR ds:0x56a6c0` — PAL3 (unnamed) @0x004055D0；write=0 无 |
| 12 | 0x0056A6C8 | `flt_56A6C8` | `flt` | `scalar_read_only` | read=21 0x00406047: `d8 0d c8 a6 56 00` `fmul   DWORD PTR ds:0x56a6c8` — PAL3 (unnamed) @0x00405C00；write=0 无 |
| 13 | 0x0056A744 | `flt_56A744` | `flt` | `scalar_read_only` | read=20 0x00408EF7: `d8 0d 44 a7 56 00` `fmul   DWORD PTR ds:0x56a744` — Role (unnamed) @0x00408E90；write=0 无 |
| 14 | 0x0056A768 | `flt_56A768` | `flt` | `scalar_read_only` | read=16 0x00408F64: `d8 0d 68 a7 56 00` `fmul   DWORD PTR ds:0x56a768` — Role (unnamed) @0x00408F30；write=0 无 |
| 15 | 0x0056A774 | `flt_56A774` | `flt` | `scalar_read_only` | read=23 0x0040C523: `d8 0d 74 a7 56 00` `fmul   DWORD PTR ds:0x56a774` — identity 无行；write=0 无 |
| 16 | 0x0056A77C | `flt_56A77C` | `flt` | `scalar_read_only` | read=15 0x0040C2FF: `d8 05 7c a7 56 00` `fadd   DWORD PTR ds:0x56a77c` — identity 无行；write=0 无 |
| 17 | 0x0056A984 | `flt_56A984` | `flt` | `scalar_read_only` | read=31 0x00411760: `a1 84 a9 56 00` `mov    eax,ds:0x56a984` — identity 无行；write=0 无 |
| 18 | 0x0056A99C | `flt_56A99C` | `flt` | `scalar_read_only` | read=9 0x00419C63: `d9 05 9c a9 56 00` `fld    DWORD PTR ds:0x56a99c` — UIScene (unnamed) @0x00419C20；write=0 无 |
| 19 | 0x0056A9D0 | `flt_56A9D0` | `flt` | `scalar_read_only` | read=1 0x0041217C: `d8 1d d0 a9 56 00` `fcomp  DWORD PTR ds:0x56a9d0` — ScriptSystem (unnamed) @0x00411F60；write=0 无 |
| 20 | 0x0056A9D4 | `flt_56A9D4` | `flt` | `scalar_read_only` | read=3 0x004120E0: `d8 1d d4 a9 56 00` `fcomp  DWORD PTR ds:0x56a9d4` — ScriptSystem (unnamed) @0x00411F60；write=0 无 |
| 21 | 0x0056A9F0 | `flt_56A9F0` | `flt` | `scalar_read_only` | read=27 0x00412C39: `d8 0d f0 a9 56 00` `fmul   DWORD PTR ds:0x56a9f0` — RoleSystem (unnamed) @0x00412C30；write=0 无 |
| 22 | 0x0056A9F4 | `flt_56A9F4` | `flt` | `scalar_read_only` | read=7 0x0041365E: `d8 1d f4 a9 56 00` `fcomp  DWORD PTR ds:0x56a9f4` — RoleSystem (unnamed) @0x00413420；write=0 无 |
| 23 | 0x0056A9F8 | `flt_56A9F8` | `flt` | `scalar_read_only` | read=7 0x0041362D: `d8 1d f8 a9 56 00` `fcomp  DWORD PTR ds:0x56a9f8` — RoleSystem (unnamed) @0x00413420；write=0 无 |
| 24 | 0x0056A9FC | `flt_56A9FC` | `flt` | `scalar_read_only` | read=5 0x004141FC: `d8 0d fc a9 56 00` `fmul   DWORD PTR ds:0x56a9fc` — RoleSystem (unnamed) @0x00413CD0；write=0 无 |
| 25 | 0x0056AA00 | `flt_56AA00` | `flt` | `scalar_read_only` | read=1 0x004141C0: `d8 0d 00 aa 56 00` `fmul   DWORD PTR ds:0x56aa00` — RoleSystem (unnamed) @0x00413CD0；write=0 无 |
| 26 | 0x0056AA04 | `flt_56AA04` | `flt` | `scalar_read_only` | read=3 0x00414020: `d8 0d 04 aa 56 00` `fmul   DWORD PTR ds:0x56aa04` — RoleSystem (unnamed) @0x00413CD0；write=0 无 |
| 27 | 0x0056AA08 | `flt_56AA08` | `flt` | `scalar_read_only` | read=10 0x00414009: `d8 0d 08 aa 56 00` `fmul   DWORD PTR ds:0x56aa08` — RoleSystem (unnamed) @0x00413CD0；write=0 无 |
| 28 | 0x0056AA24 | `flt_56AA24` | `flt` | `scalar_read_only` | read=5 0x004151F8: `d8 0d 24 aa 56 00` `fmul   DWORD PTR ds:0x56aa24` — RoleSystem (unnamed) @0x004150C0；write=0 无 |
| 29 | 0x0056AA3C | `flt_56AA3C` | `flt` | `scalar_read_only` | read=19 0x00416B6A: `d8 25 3c aa 56 00` `fsub   DWORD PTR ds:0x56aa3c` — RoleSystem (unnamed) @0x00416790；write=0 无 |
| 30 | 0x0056AA54 | `flt_56AA54` | `flt` | `scalar_read_only` | read=14 0x00418DF0: `d8 05 54 aa 56 00` `fadd   DWORD PTR ds:0x56aa54` — RoleSystem (unnamed) @0x00418DC0；write=0 无 |
| 31 | 0x0056AA5C | `flt_56AA5C` | `flt` | `scalar_read_only` | read=28 0x0041946F: `d8 1d 5c aa 56 00` `fcomp  DWORD PTR ds:0x56aa5c` — ScriptSystem (unnamed) @0x00419200；write=0 无 |
| 32 | 0x0056AB10 | `flt_56AB10` | `flt` | `scalar_read_only` | read=14 0x00423670: `a1 10 ab 56 00` `mov    eax,ds:0x56ab10` — identity 无行；write=0 无 |
| 33 | 0x0056AB20 | `flt_56AB20` | `flt` | `scalar_read_only` | read=4 0x00424D4C: `d8 1d 20 ab 56 00` `fcomp  DWORD PTR ds:0x56ab20` — ScriptVM (unnamed) @0x00424C20；write=0 无 |
| 34 | 0x0056AB24 | `flt_56AB24` | `flt` | `scalar_read_only` | read=6 0x004254CC: `d8 1d 24 ab 56 00` `fcomp  DWORD PTR ds:0x56ab24` — ScriptVM (unnamed) @0x00424C20；write=0 无 |
| 35 | 0x0056AB40 | `flt_56AB40` | `flt` | `scalar_read_only` | read=10 0x0042412D: `d8 0d 40 ab 56 00` `fmul   DWORD PTR ds:0x56ab40` — UIBigMap (unnamed) @0x00423A70；write=0 无 |
| 36 | 0x0056AB44 | `flt_56AB44` | `flt` | `scalar_read_only` | read=5 0x00426CDF: `d8 25 44 ab 56 00` `fsub   DWORD PTR ds:0x56ab44` — ScriptVM (unnamed) @0x00424C20；write=0 无 |
| 37 | 0x0056AB48 | `flt_56AB48` | `flt` | `scalar_read_only` | read=1 0x0042637A: `d8 25 48 ab 56 00` `fsub   DWORD PTR ds:0x56ab48` — ScriptVM (unnamed) @0x00424C20；write=0 无 |
| 38 | 0x0056AB4C | `flt_56AB4C` | `flt` | `scalar_read_only` | read=3 0x00424DAD: `d8 0d 4c ab 56 00` `fmul   DWORD PTR ds:0x56ab4c` — ScriptVM (unnamed) @0x00424C20；write=0 无 |
| 39 | 0x0056B5E8 | `flt_56B5E8` | `flt` | `scalar_read_only` | read=15 0x00460A24: `d8 0d e8 b5 56 00` `fmul   DWORD PTR ds:0x56b5e8` — CCBUICtrl (unnamed) @0x00460A00；write=0 无 |
| 40 | 0x005F4B9C | `flt_5F4B9C` | `flt` | `scalar_read_only` | read=2 0x0052F513: `d9 05 9c 4b 5f 00` `fld    DWORD PTR ds:0x5f4b9c` — identity 无行；write=0 无 |
| 41 | 0x005FC3A8 | `flt_5FC3A8` | `flt` | `scalar_read_only` | read=1 0x00533283: `d9 05 a8 c3 5f 00` `fld    DWORD PTR ds:0x5fc3a8` — gbBinkVideo (unnamed) @0x00533250；write=0 无 |
| 42 | 0x00C08164 | `flt_C08164` | `flt` | `scalar_read_only` | read=1 0x004191C4: `d9 05 64 81 c0 00` `fld    DWORD PTR ds:0xc08164` — ScriptSystem (unnamed) @0x00419090；write=0 无 |
| 43 | 0x00C08168 | `flt_C08168` | `flt` | `scalar_read_only` | read=1 0x004191CE: `d9 05 68 81 c0 00` `fld    DWORD PTR ds:0xc08168` — ScriptSystem (unnamed) @0x00419090；write=0 无 |
| 44 | 0x00C0816C | `flt_C0816C` | `flt` | `scalar_read_only` | read=1 0x004191DA: `d9 05 6c 81 c0 00` `fld    DWORD PTR ds:0xc0816c` — ScriptSystem (unnamed) @0x00419090；write=0 无 |
| 45 | 0x00C08174 | `flt_C08174` | `flt` | `scalar_read_only` | read=2 0x0041917A: `d9 05 74 81 c0 00` `fld    DWORD PTR ds:0xc08174` — ScriptSystem (unnamed) @0x00419090；write=0 无 |
| 46 | 0x00C08178 | `flt_C08178` | `flt` | `scalar_read_only` | read=2 0x0041916A: `d9 05 78 81 c0 00` `fld    DWORD PTR ds:0xc08178` — ScriptSystem (unnamed) @0x00419090；write=0 无 |
| 47 | 0x00C0817C | `flt_C0817C` | `flt` | `scalar_read_only` | read=2 0x0041915B: `d9 05 7c 81 c0 00` `fld    DWORD PTR ds:0xc0817c` — ScriptSystem (unnamed) @0x00419090；write=0 无 |
| 48 | 0x00C08180 | `flt_C08180` | `flt` | `scalar_read_only` | read=1 0x004190CC: `d9 05 80 81 c0 00` `fld    DWORD PTR ds:0xc08180` — ScriptSystem (unnamed) @0x00419090；write=0 无 |
| 49 | 0x00C08184 | `flt_C08184` | `flt` | `scalar_read_only` | read=1 0x004190BC: `d9 05 84 81 c0 00` `fld    DWORD PTR ds:0xc08184` — ScriptSystem (unnamed) @0x00419090；write=0 无 |
| 50 | 0x00C08188 | `flt_C08188` | `flt` | `scalar_read_only` | read=1 0x00419093: `d9 05 88 81 c0 00` `fld    DWORD PTR ds:0xc08188` — ScriptSystem (unnamed) @0x00419090；write=0 无 |
| 51 | 0x00C08204 | `flt_C08204` | `flt` | `scalar_read_only` | read=1 0x004191E6: `d9 05 04 82 c0 00` `fld    DWORD PTR ds:0xc08204` — ScriptSystem (unnamed) @0x00419090；write=0 无 |
| 52 | 0x005D3C6C | `unk_5D3C6C` | `unk` | `string_or_pad` | 无直接绝对访问；bytes=`0000004300007f43`；无直接绝对访问；按串/填充/表基址待证处理 |
| 53 | 0x00A00320 | `unk_A00320` | `unk` | `string_or_pad` | 无直接绝对访问；bytes=`0000000000000000`；无直接绝对访问；按串/填充/表基址待证处理 |
| 54 | 0x00A01B02 | `unk_A01B02` | `unk` | `member_view` | 父对象 byte_A01B00（char[4]，取自注解）offset=0x2 |
| 55 | 0x00A01B03 | `unk_A01B03` | `unk` | `member_view` | 父对象 byte_A01B00（char[4]，取自注解）offset=0x3 |
| 56 | 0x00A01B04 | `unk_A01B04` | `unk` | `string_or_pad` | 无直接绝对访问；bytes=`0000000000000000`；无直接绝对访问；按串/填充/表基址待证处理 |
| 57 | 0x00A01B08 | `unk_A01B08` | `unk` | `string_or_pad` | 无直接绝对访问；bytes=`0000000000000000`；无直接绝对访问；按串/填充/表基址待证处理 |
| 58 | 0x00A01B11 | `unk_A01B11` | `unk` | `string_or_pad` | 无直接绝对访问；bytes=`0000000000000000`；无直接绝对访问；按串/填充/表基址待证处理 |
| 59 | 0x00A01B12 | `unk_A01B12` | `unk` | `string_or_pad` | 无直接绝对访问；bytes=`0000000000000000`；无直接绝对访问；按串/填充/表基址待证处理 |
| 60 | 0x00A01B13 | `unk_A01B13` | `unk` | `string_or_pad` | 无直接绝对访问；bytes=`0000000000000000`；无直接绝对访问；按串/填充/表基址待证处理 |
| 61 | 0x00A01B15 | `unk_A01B15` | `unk` | `string_or_pad` | 无直接绝对访问；bytes=`0000000000000000`；无直接绝对访问；按串/填充/表基址待证处理 |
| 62 | 0x00A01B16 | `unk_A01B16` | `unk` | `string_or_pad` | 无直接绝对访问；bytes=`0000000000000000`；无直接绝对访问；按串/填充/表基址待证处理 |
| 63 | 0x00A01B17 | `unk_A01B17` | `unk` | `string_or_pad` | 无直接绝对访问；bytes=`0000000000000000`；无直接绝对访问；按串/填充/表基址待证处理 |
| 64 | 0x00A01B19 | `unk_A01B19` | `unk` | `string_or_pad` | 无直接绝对访问；bytes=`0000000000000000`；无直接绝对访问；按串/填充/表基址待证处理 |
| 65 | 0x00A01B21 | `unk_A01B21` | `unk` | `string_or_pad` | 无直接绝对访问；bytes=`0000000000000000`；无直接绝对访问；按串/填充/表基址待证处理 |
| 66 | 0x00A01B22 | `unk_A01B22` | `unk` | `string_or_pad` | 无直接绝对访问；bytes=`0000000000000000`；无直接绝对访问；按串/填充/表基址待证处理 |
| 67 | 0x00A01B23 | `unk_A01B23` | `unk` | `string_or_pad` | 无直接绝对访问；bytes=`0000000000000000`；无直接绝对访问；按串/填充/表基址待证处理 |
| 68 | 0x00C06198 | `unk_C06198` | `unk` | `string_or_pad` | 无直接绝对访问；bytes=`0000000000000000`；无直接绝对访问；按串/填充/表基址待证处理 |
| 69 | 0x00C061A0 | `unk_C061A0` | `unk` | `string_or_pad` | 无直接绝对访问；bytes=`0000000000000000`；无直接绝对访问；按串/填充/表基址待证处理 |
| 70 | 0x00C061CE | `unk_C061CE` | `unk` | `string_or_pad` | 无直接绝对访问；bytes=`0000000000000000`；无直接绝对访问；按串/填充/表基址待证处理 |
| 71 | 0x00C06288 | `unk_C06288` | `unk` | `string_or_pad` | 无直接绝对访问；bytes=`0000000000000000`；无直接绝对访问；按串/填充/表基址待证处理 |
| 72 | 0x00C062A4 | `unk_C062A4` | `unk` | `string_or_pad` | 无直接绝对访问；bytes=`0000000000000000`；无直接绝对访问；按串/填充/表基址待证处理 |
| 73 | 0x00C0642C | `unk_C0642C` | `unk` | `string_or_pad` | 无直接绝对访问；bytes=`0000000000000000`；无直接绝对访问；按串/填充/表基址待证处理 |
| 74 | 0x00C06498 | `unk_C06498` | `unk` | `string_or_pad` | 无直接绝对访问；bytes=`0000000000000000`；无直接绝对访问；按串/填充/表基址待证处理 |
| 75 | 0x00C083B8 | `unk_C083B8` | `unk` | `string_or_pad` | 无直接绝对访问；bytes=`0000000000000000`；无直接绝对访问；按串/填充/表基址待证处理 |
| 76 | 0x00C08650 | `unk_C08650` | `unk` | `string_or_pad` | 无直接绝对访问；bytes=`0000000000000000`；无直接绝对访问；按串/填充/表基址待证处理 |
| 77 | 0x00C11764 | `unk_C11764` | `unk` | `string_or_pad` | 无直接绝对访问；bytes=`0000000000000000`；无直接绝对访问；按串/填充/表基址待证处理 |
| 78 | 0x00DE54D7 | `unk_DE54D7` | `unk` | `string_or_pad` | 无直接绝对访问；bytes=`0000000000000000`；无直接绝对访问；按串/填充/表基址待证处理 |
| 79 | 0x00DE54DD | `unk_DE54DD` | `unk` | `string_or_pad` | 无直接绝对访问；bytes=`0000000000000000`；无直接绝对访问；按串/填充/表基址待证处理 |
| 80 | 0x00DE54E3 | `unk_DE54E3` | `unk` | `string_or_pad` | 无直接绝对访问；bytes=`0000000000000000`；无直接绝对访问；按串/填充/表基址待证处理 |
| 81 | 0x00DE54E9 | `unk_DE54E9` | `unk` | `string_or_pad` | 无直接绝对访问；bytes=`0000000000000000`；无直接绝对访问；按串/填充/表基址待证处理 |
| 82 | 0x00DE54EC | `unk_DE54EC` | `unk` | `string_or_pad` | 无直接绝对访问；bytes=`0000000000000000`；无直接绝对访问；按串/填充/表基址待证处理 |
| 83 | 0x00DE5F77 | `unk_DE5F77` | `unk` | `string_or_pad` | 无直接绝对访问；bytes=`0000000000000000`；无直接绝对访问；按串/填充/表基址待证处理 |
| 84 | 0x00DE5F7D | `unk_DE5F7D` | `unk` | `string_or_pad` | 无直接绝对访问；bytes=`0000000000000000`；无直接绝对访问；按串/填充/表基址待证处理 |
| 85 | 0x00DE5F83 | `unk_DE5F83` | `unk` | `string_or_pad` | 无直接绝对访问；bytes=`0000000000000000`；无直接绝对访问；按串/填充/表基址待证处理 |
| 86 | 0x00DE5F89 | `unk_DE5F89` | `unk` | `string_or_pad` | 无直接绝对访问；bytes=`0000000000000000`；无直接绝对访问；按串/填充/表基址待证处理 |
| 87 | 0x00DE5F8F | `unk_DE5F8F` | `unk` | `string_or_pad` | 无直接绝对访问；bytes=`0000000000000000`；无直接绝对访问；按串/填充/表基址待证处理 |
| 88 | 0x00DE9389 | `unk_DE9389` | `unk` | `string_or_pad` | 无直接绝对访问；bytes=`0000000000000000`；无直接绝对访问；按串/填充/表基址待证处理 |
| 89 | 0x00A00232 | `word_A00232` | `word` | `string_or_pad` | 无直接绝对访问；bytes=`无文件字节`；无直接绝对访问；按串/填充/表基址待证处理 |
| 90 | 0x00A00336 | `word_A00336` | `word` | `member_view` | 父对象 byte_A00324（char[220]，取自注解）offset=0x12 |
| 91 | 0x00ABC002 | `word_ABC002` | `word` | `string_or_pad` | 无直接绝对访问；bytes=`无文件字节`；无直接绝对访问；按串/填充/表基址待证处理 |
| 92 | 0x00ABC00E | `word_ABC00E` | `word` | `string_or_pad` | 无直接绝对访问；bytes=`无文件字节`；无直接绝对访问；按串/填充/表基址待证处理 |
| 93 | 0x00C062BC | `word_C062BC` | `word` | `string_or_pad` | 无直接绝对访问；bytes=`无文件字节`；无直接绝对访问；按串/填充/表基址待证处理 |
| 94 | 0x00C062C4 | `word_C062C4` | `word` | `string_or_pad` | 无直接绝对访问；bytes=`无文件字节`；无直接绝对访问；按串/填充/表基址待证处理 |
| 95 | 0x00D8C484 | `word_D8C484` | `word` | `scalar_write_only` | read=0 无；write=1 0x004329E7: `66 a3 84 c4 d8 00` `mov    ds:0xd8c484,ax` — identity 无行 |
| 96 | 0x00D8C494 | `word_D8C494` | `word` | `scalar_write_only` | read=0 无；write=1 0x004329FC: `66 a3 94 c4 d8 00` `mov    ds:0xd8c494,ax` — identity 无行 |
| 97 | 0x00D8C4A4 | `word_D8C4A4` | `word` | `scalar_write_only` | read=0 无；write=1 0x00432A12: `66 a3 a4 c4 d8 00` `mov    ds:0xd8c4a4,ax` — identity 无行 |
| 98 | 0x00D8C4B4 | `word_D8C4B4` | `word` | `scalar_write_only` | read=0 无；write=1 0x00432A22: `66 89 35 b4 c4 d8 00` `mov    WORD PTR ds:0xd8c4b4,si` — identity 无行 |
| 99 | 0x00D8C4C4 | `word_D8C4C4` | `word` | `scalar_write_only` | read=0 无；write=1 0x00432A49: `66 a3 c4 c4 d8 00` `mov    ds:0xd8c4c4,ax` — identity 无行 |
| 100 | 0x00D8C4D4 | `word_D8C4D4` | `word` | `scalar_write_only` | read=0 无；write=1 0x00432A63: `66 89 0d d4 c4 d8 00` `mov    WORD PTR ds:0xd8c4d4,cx` — identity 无行 |

## §4 每档 ≥3 样例（地址/字节/函数）
### `scalar_write_only`
- `flt_17A8E68` `0x017A8E68`：bytes=`d9 1d 68 8e 7a 01`；read=0 write=1；指令  / fstp   DWORD PTR ds:0x17a8e68；函数=CCBAI (unnamed) @0x004DB2A0
- `flt_17AD598` `0x017AD598`：bytes=`d9 1d 98 d5 7a 01`；read=0 write=1；指令  / fstp   DWORD PTR ds:0x17ad598；函数=identity 无行
- `word_D8C484` `0x00D8C484`：bytes=`66 a3 84 c4 d8 00`；read=0 write=1；指令  / mov    ds:0xd8c484,ax；函数=identity 无行
- `word_D8C494` `0x00D8C494`：bytes=`66 a3 94 c4 d8 00`；read=0 write=1；指令  / mov    ds:0xd8c494,ax；函数=identity 无行
- `word_D8C4A4` `0x00D8C4A4`：bytes=`66 a3 a4 c4 d8 00`；read=0 write=1；指令  / mov    ds:0xd8c4a4,ax；函数=identity 无行

### `scalar_read_only`
- `flt_56A610` `0x0056A610`：bytes=`d8 0d 10 a6 56 00`；read=226 write=0；指令 fmul   DWORD PTR ds:0x56a610 / ；函数=identity 无行
- `flt_56A63C` `0x0056A63C`：bytes=`d8 2d 3c a6 56 00`；read=279 write=0；指令 fsubr  DWORD PTR ds:0x56a63c / ；函数=GRPinput (unnamed) @0x00402D20
- `flt_56A644` `0x0056A644`：bytes=`d9 05 44 a6 56 00`；read=390 write=0；指令 fld    DWORD PTR ds:0x56a644 / ；函数=GRPinput (unnamed) @0x00402D20

### `member_view`
- `unk_A01B02` `0x00A01B02`：bytes=`0000000000000000`；read=0 write=0；无直接绝对访问；函数=父对象 byte_A01B00
- `unk_A01B03` `0x00A01B03`：bytes=`0000000000000000`；read=0 write=0；无直接绝对访问；函数=父对象 byte_A01B00
- `word_A00336` `0x00A00336`：bytes=`无文件字节`；read=0 write=0；无直接绝对访问；函数=父对象 byte_A00324

### `string_or_pad`
- `unk_5D3C6C` `0x005D3C6C`：bytes=`0000004300007f43`；read=0 write=0；无直接绝对访问；函数=无直接函数
- `unk_A00320` `0x00A00320`：bytes=`0000000000000000`；read=0 write=0；无直接绝对访问；函数=无直接函数
- `unk_A01B04` `0x00A01B04`：bytes=`0000000000000000`；read=0 write=0；无直接绝对访问；函数=无直接函数

## §5 反例：看似标量、实为数组元素（≥2）
- `unk_A01B02` `0x00A01B02`：父对象 `byte_A01B00` @`0x00A01B00`（char[4]，取自注解），offset `0x2`；不是独立标量。
- `unk_A01B03` `0x00A01B03`：父对象 `byte_A01B00` @`0x00A01B00`（char[4]，取自注解），offset `0x3`；不是独立标量。

## §6 `fstp` 修正记录
- 首版把 `flt_17A8E68`（0x4DB2A8 `fstp DWORD PTR ds:0x17a8e68`）与 `flt_17AD598`（0x51D708 同形）记为读；`fstp` 是 store+pop，已改 `writes=1,reads=0`。
- 结果：`scalar_write_only 165` / `scalar_read_only 49`（原 163/51）。

## §7 限制
- `string_or_pad 40`（5 word+35 unk）无直接绝对访问，只能标待证；不冒充标量/串首。
- `member_view` 的 `byte_A01B00` 只在 `.annotations/globals.json`，当前 `globals.h` 已无该父名；doc 已标“父对象取自注解”。
- 只读：未改 annotations、未跑 codegen/probe；读数为当前 `globals.h` 与 `_disasm_cache` 快照。