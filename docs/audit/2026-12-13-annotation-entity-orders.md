# #720 annotation_entity 前两族逐符号工单

生成：2026-12-13T19:25:00+08:00。人口 `data.string` 146 + `global.sub` 134 = **280** 行，逐行来自 `data/status/unresolved_families.json`（#718 rev5），不抽样。

## 0. 结论

- 可执行注解/plan 动作 **280** 条（data.string 146 + global.sub 134）；不可落 **0** 条。
- 5 条原判 `no_local_body` 的 global.sub 经镜像复核都有完整函数体（`0x4D3010` 等），改判 `补 plan 声明（需 IDB 建函数）`；这是本轮 QA 修正的核心。
- 17 条 data.string 全部从引用指令/指针槽找到镜像 VA，改判可补 globals；9 条 `aUiCombatContro_*` 由 `CCBUICtrl::SetNimbusToNimbusControl` 的 `mov ecx,ds:slot` + `call 0x43aa00` 唯一确定，已全部落地。
- 分批次：`{"global-plan-129": 129, "data-IDA-38": 38, "data-PDB-91": 91, "data-ref-17": 17, "global-idb-5": 5}`。

## 1. 判据与动作定义

- VA 列是**镜像 VA**；PDB 地址是 PAL3A 对齐，不能当镜像 VA。`data.string` 优先取引用指令（`push 0x<VA>`）或 IDA global；`global.sub` 取 disasm/PE 体。
- 二进制定义：`data.string` 认 PDB/IDA 的 global 条目或引用指令指向的字符串；`global.sub` 认 PE/`_disasm_cache.txt` 的函数体。
- 动作：`补 globals 定义`=在 `globals.json` 建 char[N]/数组条目；`补 plan 声明`=在 `decompile_plan` 补函数条目并重导 decomp；`不可落`=不建实体，转“少发字面量/无唯一 VA/无本地体”清单。
- 证据指针：`unresolved_families.json rows[n]` + VA；`global.sub` 给 PE 偏移/first bytes/next function；能进 disasm/decomp 的另给行号。

## 2. data.string（146）

| # | symbol/name | VA | sites | 二进制定义 | 动作 | 证据 | 批次 |
|---|---|---|---|---|---|---|---|
| AE-003 | `byte_5D8B80` / `?byte_5D8B80@@3PADA` | 0x005d8b80 | 4 | yes（IDA global） | 补 globals 定义 | unresolved_families rows[24] @0x005d8b80; ida_global char[2] | data-IDA-38 |
| AE-006 | `aRoll` / `?aRoll@@3PADA` | 0x5db9a0 | 3 | yes（PDB global） | 补 globals 定义 | unresolved_families rows[28] @0x5db9a0; pdb_global 0x005E630C; ida_global char[] | data-PDB-91 |
| AE-008 | `byte_5D41EC` / `?byte_5D41EC@@3PADA` | 0x005d41ec | 3 | yes（IDA global） | 补 globals 定义 | unresolved_families rows[30] @0x005d41ec; ida_global char[2] | data-IDA-38 |
| AE-009 | `aUiCombatPointe` / `?aUiCombatPointe@@3PADA` | 0x005e62c0 | 2 | yes（PDB global） | 补 globals 定义 | unresolved_families rows[31] @0x005e62c0; pdb_global 0x005E62C0 | data-PDB-91 |
| AE-013 | `aPitch` / `?aPitch@@3PADA` | 0x5db9a8 | 2 | yes（PDB global） | 补 globals 定义 | unresolved_families rows[35] @0x5db9a8; pdb_global 0x005E6314; ida_global char[] | data-PDB-91 |
| AE-014 | `aDatascriptCbca` / `?aDatascriptCbca@@3PADA` | 0x005e62f4 | 2 | yes（PDB global） | 补 globals 定义 | unresolved_families rows[36] @0x005e62f4; pdb_global 0x005E62F4 | data-PDB-91 |
| AE-015 | `byte_5DBA0C` / `?byte_5DBA0C@@3PADA` | 0x005dba0c | 2 | yes（IDA global） | 补 globals 定义 | unresolved_families rows[37] @0x005dba0c; ida_global char[2] | data-IDA-38 |
| AE-017 | `aRolepos` / `?aRolepos@@3PADA` | 0x5dc080 | 2 | yes（IDA global） | 补 globals 定义 | unresolved_families rows[40] @0x5dc080; ida_global char[] | data-IDA-38 |
| AE-019 | `aBasedataSkeePa` / `?aBasedataSkeePa@@3PADA` | 0x5f4d34 | 2 | yes（IDA global） | 补 globals 定义 | unresolved_families rows[51] @0x5f4d34; ida_global char[] | data-IDA-38 |
| AE-022 | `byte_5C9190` / `?byte_5C9190@@3PADA` | 0x005c9190 | 2 | yes（IDA global） | 补 globals 定义 | unresolved_families rows[59] @0x005c9190; ida_global char[5] | data-IDA-38 |
| AE-027 | `aUiCombatContro_22` / `?aUiCombatContro_22@@3PADA` | 0x5def18 | 1 | yes（PDB global） | 补 globals 定义 | unresolved_families rows[68] @0x5def18; pdb_global 0x005EC890; ida_global char[43] | data-PDB-91 |
| AE-030 | `aUiCombatContro_25` / `?aUiCombatContro_25@@3PADA` | 0x5df59c | 1 | yes（PDB global） | 补 globals 定义 | unresolved_families rows[71] @0x5df59c; pdb_global 0x005EC798; ida_global char[29] | data-PDB-91 |
| AE-031 | `aUiCombatContro_32` / `?aUiCombatContro_32@@3PADA` | 0x5df6ac | 1 | yes（PDB global） | 补 globals 定义 | unresolved_families rows[72] @0x5df6ac; pdb_global 0x005EC60C; ida_global char[33] | data-PDB-91 |
| AE-032 | `aUiCombatContro_35` / `?aUiCombatContro_35@@3PADA` | 0x5df6d0 | 1 | yes（PDB global） | 补 globals 定义 | unresolved_families rows[73] @0x5df6d0; pdb_global 0x005EC5A0; ida_global char[34] | data-PDB-91 |
| AE-033 | `aUiCombatContro_37` / `?aUiCombatContro_37@@3PADA` | 0x5df6f4 | 1 | yes（PDB global） | 补 globals 定义 | unresolved_families rows[74] @0x5df6f4; pdb_global 0x005EB710; ida_global char[34] | data-PDB-91 |
| AE-034 | `aUiCombatContro_21` / `?aUiCombatContro_21@@3PADA` | 0x5df718 | 1 | yes（PDB global） | 补 globals 定义 | unresolved_families rows[75] @0x5df718; pdb_global 0x005EC8A8; ida_global char[35] | data-PDB-91 |
| AE-035 | `aUiCombatContro_39` / `?aUiCombatContro_39@@3PADA` | 0x5df73c | 1 | yes（PDB global） | 补 globals 定义 | unresolved_families rows[76] @0x5df73c; pdb_global 0x005EB64C; ida_global char[34] | data-PDB-91 |
| AE-036 | `aRole_0` / `?aRole_0@@3PADA` | 0x5d8948 | 1 | yes（PDB global） | 补 globals 定义 | unresolved_families rows[80] @0x5d8948; pdb_global 0x0057DC1C; ida_global char[5] | data-PDB-91 |
| AE-039 | `byte_5D8E48` / `?byte_5D8E48@@3PADA` | 0x005d8e48 | 1 | yes（IDA global） | 补 globals 定义 | unresolved_families rows[83] @0x005d8e48; ida_global char[8] | data-IDA-38 |
| AE-040 | `byte_5D8E3C` / `?byte_5D8E3C@@3PADA` | 0x005d8e3c | 1 | yes（IDA global） | 补 globals 定义 | unresolved_families rows[84] @0x005d8e3c; ida_global char[10] | data-IDA-38 |
| AE-041 | `byte_5D8E30` / `?byte_5D8E30@@3PADA` | 0x005d8e30 | 1 | yes（IDA global） | 补 globals 定义 | unresolved_families rows[85] @0x005d8e30; ida_global char[12] | data-IDA-38 |
| AE-042 | `byte_5D8E20` / `?byte_5D8E20@@3PADA` | 0x005d8e20 | 1 | yes（IDA global） | 补 globals 定义 | unresolved_families rows[86] @0x005d8e20; ida_global char[14] | data-IDA-38 |
| AE-043 | `aWd018` / `?aWd018@@3PADA` | 0x5d8eb0 | 1 | yes（PDB global） | 补 globals 定义 | unresolved_families rows[87] @0x5d8eb0; pdb_global 0x005E3358; ida_global char[6] | data-PDB-91 |
| AE-044 | `aWd017` / `?aWd017@@3PADA` | 0x5d8eb8 | 1 | yes（PDB global） | 补 globals 定义 | unresolved_families rows[88] @0x5d8eb8; pdb_global 0x005E3368; ida_global char[6] | data-PDB-91 |
| AE-045 | `aWd019` / `?aWd019@@3PADA` | 0x5d8ec0 | 1 | yes（PDB global） | 补 globals 定义 | unresolved_families rows[89] @0x5d8ec0; pdb_global 0x005E3360; ida_global char[6] | data-PDB-91 |
| AE-047 | `aWd004` / `?aWd004@@3PADA` | 0x5d8f30 | 1 | yes（PDB global） | 补 globals 定义 | unresolved_families rows[91] @0x5d8f30; pdb_global 0x005E33E8; ida_global char[6] | data-PDB-91 |
| AE-048 | `aWd020` / `?aWd020@@3PADA` | 0x5d8f28 | 1 | yes（PDB global） | 补 globals 定义 | unresolved_families rows[92] @0x5d8f28; pdb_global 0x005E33E0; ida_global char[6] | data-PDB-91 |
| AE-049 | `aWd015` / `?aWd015@@3PADA` | 0x5d8f38 | 1 | yes（PDB global） | 补 globals 定义 | unresolved_families rows[93] @0x5d8f38; pdb_global 0x005E33F0; ida_global char[6] | data-PDB-91 |
| AE-050 | `aWd014` / `?aWd014@@3PADA` | 0x5d8f40 | 1 | yes（PDB global） | 补 globals 定义 | unresolved_families rows[94] @0x5d8f40; pdb_global 0x005E33F8; ida_global char[6] | data-PDB-91 |
| AE-051 | `aWd013` / `?aWd013@@3PADA` | 0x5d8f48 | 1 | yes（PDB global） | 补 globals 定义 | unresolved_families rows[95] @0x5d8f48; pdb_global 0x005E3400; ida_global char[6] | data-PDB-91 |
| AE-052 | `aWd016` / `?aWd016@@3PADA` | 0x5d8f50 | 1 | yes（PDB global） | 补 globals 定义 | unresolved_families rows[96] @0x5d8f50; pdb_global 0x005E3408; ida_global char[6] | data-PDB-91 |
| AE-053 | `aWd011` / `?aWd011@@3PADA` | 0x5d8f58 | 1 | yes（PDB global） | 补 globals 定义 | unresolved_families rows[97] @0x5d8f58; pdb_global 0x005E3410; ida_global char[6] | data-PDB-91 |
| AE-054 | `aWd012` / `?aWd012@@3PADA` | 0x5d8f60 | 1 | yes（PDB global） | 补 globals 定义 | unresolved_families rows[98] @0x5d8f60; pdb_global 0x005E3418; ida_global char[6] | data-PDB-91 |
| AE-055 | `aWd010` / `?aWd010@@3PADA` | 0x5d8f68 | 1 | yes（PDB global） | 补 globals 定义 | unresolved_families rows[99] @0x5d8f68; pdb_global 0x005E3420; ida_global char[6] | data-PDB-91 |
| AE-056 | `aWd009` / `?aWd009@@3PADA` | 0x5d8f70 | 1 | yes（PDB global） | 补 globals 定义 | unresolved_families rows[100] @0x5d8f70; pdb_global 0x005E3428; ida_global char[6] | data-PDB-91 |
| AE-057 | `aWd008` / `?aWd008@@3PADA` | 0x5d8f78 | 1 | yes（PDB global） | 补 globals 定义 | unresolved_families rows[101] @0x5d8f78; pdb_global 0x005E3430; ida_global char[6] | data-PDB-91 |
| AE-058 | `aWd007` / `?aWd007@@3PADA` | 0x5d8f80 | 1 | yes（PDB global） | 补 globals 定义 | unresolved_families rows[102] @0x5d8f80; pdb_global 0x005E3438; ida_global char[6] | data-PDB-91 |
| AE-059 | `aWd022` / `?aWd022@@3PADA` | 0x5d8f88 | 1 | yes（PDB global） | 补 globals 定义 | unresolved_families rows[103] @0x5d8f88; pdb_global 0x005E3440; ida_global char[6] | data-PDB-91 |
| AE-060 | `aWd021` / `?aWd021@@3PADA` | 0x5d8f90 | 1 | yes（PDB global） | 补 globals 定义 | unresolved_families rows[104] @0x5d8f90; pdb_global 0x005E3448; ida_global char[6] | data-PDB-91 |
| AE-061 | `aWd005` / `?aWd005@@3PADA` | 0x5d8f98 | 1 | yes（PDB global） | 补 globals 定义 | unresolved_families rows[105] @0x5d8f98; pdb_global 0x005E3450; ida_global char[6] | data-PDB-91 |
| AE-062 | `aWa014` / `?aWa014@@3PADA` | 0x005e5c10 | 1 | yes（PDB global） | 补 globals 定义 | unresolved_families rows[106] @0x005e5c10; pdb_global 0x005E5C10 | data-PDB-91 |
| AE-063 | `aLevelup` / `?aLevelup@@3PADA` | 0x5db784 | 1 | yes（PDB global） | 补 globals 定义 | unresolved_families rows[107] @0x5db784; pdb_global 0x005E5C24; ida_global char[] | data-PDB-91 |
| AE-064 | `aGetitem_0` / `?aGetitem_0@@3PADA` | 0x5db7a4 | 1 | yes（PDB global） | 补 globals 定义 | unresolved_families rows[108] @0x5db7a4; pdb_global 0x005E5C44; ida_global char[] | data-PDB-91 |
| AE-065 | `aWa015` / `?aWa015@@3PADA` | 0x005e5c4c | 1 | yes（PDB global） | 补 globals 定义 | unresolved_families rows[109] @0x005e5c4c; pdb_global 0x005E5C4C | data-PDB-91 |
| AE-066 | `aMastered` / `?aMastered@@3PADA` | 0x5db7bc | 1 | yes（PDB global） | 补 globals 定义 | unresolved_families rows[110] @0x5db7bc; pdb_global 0x005E5C5C; ida_global char[] | data-PDB-91 |
| AE-067 | `aUiCombatResult_13` / `?aUiCombatResult_13@@3PADA` | 0x5df450 | 1 | yes（PDB global） | 补 globals 定义 | unresolved_families rows[111] @0x5df450; pdb_global 0x005EC324; ida_global char[35] | data-PDB-91 |
| AE-068 | `aUiCombatResult` / `?aUiCombatResult@@3PADA` | 0x005ec584 | 1 | yes（PDB global） | 补 globals 定义 | unresolved_families rows[112] @0x005ec584; pdb_global 0x005EC584 | data-PDB-91 |
| AE-070 | `aMiss` / `?aMiss@@3PADA` | 0x005e59f4 | 1 | yes（PDB global） | 补 globals 定义 | unresolved_families rows[116] @0x005e59f4; pdb_global 0x005E59F4 | data-PDB-91 |
| AE-071 | `aWa012` / `?aWa012@@3PADA` | 0x005e5be8 | 1 | yes（PDB global） | 补 globals 定义 | unresolved_families rows[124] @0x005e5be8; pdb_global 0x005E5BE8 | data-PDB-91 |
| AE-072 | `aWa013` / `?aWa013@@3PADA` | 0x005e5bf0 | 1 | yes（PDB global） | 补 globals 定义 | unresolved_families rows[125] @0x005e5bf0; pdb_global 0x005E5BF0 | data-PDB-91 |
| AE-073 | `aFleefail` / `?aFleefail@@3PADA` | 0x5db758 | 1 | yes（PDB global） | 补 globals 定义 | unresolved_families rows[126] @0x5db758; pdb_global 0x005E5BF8; ida_global char[] | data-PDB-91 |
| AE-074 | `aFleesuccess` / `?aFleesuccess@@3PADA` | 0x005db764 | 1 | yes（disasm 引用） | 补 globals 定义 | unresolved_families rows[127] @0x005db764; disasm_cache.txt:334934; 502530:	68 64 b7 5d 00       	push   0x5db764 | data-ref-17 |
| AE-075 | `aStore` / `?aStore@@3PADA` | 0x005dbe58 | 1 | yes（disasm 引用） | 补 globals 定义 | unresolved_families rows[133] @0x005dbe58; disasm_cache.txt:343820; 5093a5:	68 58 be 5d 00       	push   0x5dbe58 | data-ref-17 |
| AE-076 | `aWork1` / `?aWork1@@3PADA` | 0x005dbe68 | 1 | yes（disasm 引用） | 补 globals 定义 | unresolved_families rows[134] @0x005dbe68; disasm_cache.txt:343814; 50938b:	68 68 be 5d 00       	push   0x5dbe68 | data-ref-17 |
| AE-077 | `aWork` / `?aWork@@3PADA` | 0x005dbe70 | 1 | yes（disasm 引用） | 补 globals 定义 | unresolved_families rows[135] @0x005dbe70; disasm_cache.txt:343811; 50937e:	68 70 be 5d 00       	push   0x5dbe70 | data-ref-17 |
| AE-078 | `aWe011b` / `?aWe011b@@3PADA` | 0x5dbeb4 | 1 | yes（IDA global） | 补 globals 定义 | unresolved_families rows[136] @0x5dbeb4; ida_global char[] | data-IDA-38 |
| AE-079 | `aWe011` / `?aWe011@@3PADA` | 0x5dbebc | 1 | yes（PDB global） | 补 globals 定义 | unresolved_families rows[137] @0x5dbebc; pdb_global 0x005DFC38; ida_global char[] | data-PDB-91 |
| AE-080 | `aWe014` / `?aWe014@@3PADA` | 0x5dbecc | 1 | yes（PDB global） | 补 globals 定义 | unresolved_families rows[156] @0x5dbecc; pdb_global 0x005E7648; ida_global char[] | data-PDB-91 |
| AE-081 | `aWe013` / `?aWe013@@3PADA` | 0x5dbed4 | 1 | yes（IDA global） | 补 globals 定义 | unresolved_families rows[159] @0x5dbed4; ida_global char[] | data-IDA-38 |
| AE-082 | `aWe012` / `?aWe012@@3PADA` | 0x5dbedc | 1 | yes（IDA global） | 补 globals 定义 | unresolved_families rows[160] @0x5dbedc; ida_global char[] | data-IDA-38 |
| AE-083 | `aWd029` / `?aWd029@@3PADA` | 0x005dbee8 | 1 | yes（disasm 引用） | 补 globals 定义 | unresolved_families rows[174] @0x005dbee8; disasm_cache.txt:350149; 50e7dd:	68 e8 be 5d 00       	push   0x5dbee8 | data-ref-17 |
| AE-084 | `aWd026` / `?aWd026@@3PADA` | 0x005e7690 | 1 | yes（PDB global） | 补 globals 定义 | unresolved_families rows[175] @0x005e7690; pdb_global 0x005E7690 | data-PDB-91 |
| AE-085 | `aWd027` / `?aWd027@@3PADA` | 0x005e7680 | 1 | yes（PDB global） | 补 globals 定义 | unresolved_families rows[176] @0x005e7680; pdb_global 0x005E7680 | data-PDB-91 |
| AE-086 | `aWd024` / `?aWd024@@3PADA` | 0x005e7674 | 1 | yes（PDB global） | 补 globals 定义 | unresolved_families rows[177] @0x005e7674; pdb_global 0x005E7674 | data-PDB-91 |
| AE-087 | `aWd030` / `?aWd030@@3PADA` | 0x005e7698 | 1 | yes（PDB global） | 补 globals 定义 | unresolved_families rows[178] @0x005e7698; pdb_global 0x005E7698 | data-PDB-91 |
| AE-088 | `aWd028` / `?aWd028@@3PADA` | 0x005e76a8 | 1 | yes（PDB global） | 补 globals 定义 | unresolved_families rows[179] @0x005e76a8; pdb_global 0x005E76A8 | data-PDB-91 |
| AE-089 | `aWd025` / `?aWd025@@3PADA` | 0x005dbf18 | 1 | yes（disasm 引用） | 补 globals 定义 | unresolved_families rows[180] @0x005dbf18; disasm_cache.txt:350098; 50e70a:	68 18 bf 5d 00       	push   0x5dbf18 | data-ref-17 |
| AE-090 | `aWd023` / `?aWd023@@3PADA` | 0x005e7688 | 1 | yes（PDB global） | 补 globals 定义 | unresolved_families rows[181] @0x005e7688; pdb_global 0x005E7688 | data-PDB-91 |
| AE-091 | `aWe020` / `?aWe020@@3PADA` | 0x005e76b8 | 1 | yes（PDB global） | 补 globals 定义 | unresolved_families rows[182] @0x005e76b8; pdb_global 0x005E76B8 | data-PDB-91 |
| AE-092 | `aWe033` / `?aWe033@@3PADA` | 0x005e76d0 | 1 | yes（PDB global） | 补 globals 定义 | unresolved_families rows[183] @0x005e76d0; pdb_global 0x005E76D0 | data-PDB-91 |
| AE-100 | `aCouldnTOpenEff_0` / `?aCouldnTOpenEff_0@@3PADA` | 0x5dbc2c | 1 | yes（PDB global） | 补 globals 定义 | unresolved_families rows[195] @0x5dbc2c; pdb_global 0x005E6A60; ida_global char[] | data-PDB-91 |
| AE-101 | `aCbdataEfflinke` / `?aCbdataEfflinke@@3PADA` | 0x5dbc80 | 1 | yes（PDB global） | 补 globals 定义 | unresolved_families rows[196] @0x5dbc80; pdb_global 0x005E6AB0; ida_global char[] | data-PDB-91 |
| AE-102 | `aCouldnTOpenCbE_0` / `?aCouldnTOpenCbE_0@@3PADA` | 0x5dbc98 | 1 | yes（PDB global） | 补 globals 定义 | unresolved_families rows[197] @0x5dbc98; pdb_global 0x005E6AC8; ida_global char[] | data-PDB-91 |
| AE-106 | `aCouldnTCreateT` / `?aCouldnTCreateT@@3PADA` | 0x5dbf54 | 1 | yes（IDA global） | 补 globals 定义 | unresolved_families rows[202] @0x5dbf54; ida_global char[] | data-IDA-38 |
| AE-107 | `aCbsceneFivelin` / `?aCbsceneFivelin@@3PADA` | 0x5dbfb0 | 1 | yes（IDA global） | 补 globals 定义 | unresolved_families rows[203] @0x5dbfb0; ida_global char[30] | data-IDA-38 |
| AE-108 | `aCbsceneFivelin_0` / `?aCbsceneFivelin_0@@3PADA` | 0x5dbfd0 | 1 | yes（IDA global） | 补 globals 定义 | unresolved_families rows[204] @0x5dbfd0; ida_global char[23] | data-IDA-38 |
| AE-109 | `aGfxscriptAddit_1` / `?aGfxscriptAddit_1@@3PADA` | 0x5dbfe8 | 1 | yes（IDA global） | 补 globals 定义 | unresolved_families rows[205] @0x5dbfe8; ida_global char[] | data-IDA-38 |
| AE-110 | `aCbscene` / `?aCbscene@@3PADA` | 0x005dc05c | 1 | yes（disasm 引用） | 补 globals 定义 | unresolved_families rows[206] @0x005dc05c; disasm_cache.txt:353487; 5113bb:	bf 5c c0 5d 00       	mov    edi,0x5dc05c | data-ref-17 |
| AE-111 | `aFivelineup` / `?aFivelineup@@3PADA` | 0x5dc088 | 1 | yes（IDA global） | 补 globals 定义 | unresolved_families rows[207] @0x5dc088; ida_global char[] | data-IDA-38 |
| AE-112 | `aEnemyfivelineu` / `?aEnemyfivelineu@@3PADA` | 0x5dc094 | 1 | yes（IDA global） | 补 globals 定义 | unresolved_families rows[208] @0x5dc094; ida_global char[] | data-IDA-38 |
| AE-113 | `aRadius` / `?aRadius@@3PADA` | 0x5dc0a4 | 1 | yes（IDA global） | 补 globals 定义 | unresolved_families rows[209] @0x5dc0a4; ida_global char[] | data-IDA-38 |
| AE-114 | `aShadowTga_0` / `?aShadowTga_0@@3PADA` | 0x5dc254 | 1 | yes（IDA global） | 补 globals 定义 | unresolved_families rows[212] @0x5dc254; ida_global char[11] | data-IDA-38 |
| AE-115 | `aEffectCombat10` / `?aEffectCombat10@@3PADA` | 0x005ea9f4 | 1 | yes（PDB global） | 补 globals 定义 | unresolved_families rows[214] @0x005ea9f4; pdb_global 0x005EA9F4 | data-PDB-91 |
| AE-123 | `aUiCombatResult_15` / `?aUiCombatResult_15@@3PADA` | 0x005eaf08 | 1 | yes（PDB global） | 补 globals 定义 | unresolved_families rows[223] @0x005eaf08; pdb_global 0x005EAF08 | data-PDB-91 |
| AE-124 | `aUiCombatResult_14` / `?aUiCombatResult_14@@3PADA` | 0x005eaf28 | 1 | yes（PDB global） | 补 globals 定义 | unresolved_families rows[224] @0x005eaf28; pdb_global 0x005EAF28 | data-PDB-91 |
| AE-125 | `aUiCombatStateS_5` / `?aUiCombatStateS_5@@3PADA` | 0x5dea3c | 1 | yes（PDB global） | 补 globals 定义 | unresolved_families rows[225] @0x5dea3c; pdb_global 0x005EB134; ida_global char[39] | data-PDB-91 |
| AE-126 | `aUiCombatStateS_3` / `?aUiCombatStateS_3@@3PADA` | 0x5dea64 | 1 | yes（PDB global） | 补 globals 定义 | unresolved_families rows[226] @0x5dea64; pdb_global 0x005EB184; ida_global char[37] | data-PDB-91 |
| AE-127 | `aUiCombatStateS_6` / `?aUiCombatStateS_6@@3PADA` | 0x5dea8c | 1 | yes（PDB global） | 补 globals 定义 | unresolved_families rows[227] @0x5dea8c; pdb_global 0x005EB10C; ida_global char[36] | data-PDB-91 |
| AE-128 | `aUiCombatStateS_7` / `?aUiCombatStateS_7@@3PADA` | 0x5deab0 | 1 | yes（PDB global） | 补 globals 定义 | unresolved_families rows[228] @0x5deab0; pdb_global 0x005EB0E4; ida_global char[35] | data-PDB-91 |
| AE-129 | `aUiCombatStateS_8` / `?aUiCombatStateS_8@@3PADA` | 0x5dead4 | 1 | yes（PDB global） | 补 globals 定义 | unresolved_families rows[229] @0x5dead4; pdb_global 0x005EB0BC; ida_global char[37] | data-PDB-91 |
| AE-130 | `aUiCombatStateS_9` / `?aUiCombatStateS_9@@3PADA` | 0x5deafc | 1 | yes（PDB global） | 补 globals 定义 | unresolved_families rows[230] @0x5deafc; pdb_global 0x005EB098; ida_global char[34] | data-PDB-91 |
| AE-131 | `aUiCombatStateS_10` / `?aUiCombatStateS_10@@3PADA` | 0x5deb20 | 1 | yes（PDB global） | 补 globals 定义 | unresolved_families rows[231] @0x5deb20; pdb_global 0x005EB070; ida_global char[36] | data-PDB-91 |
| AE-132 | `aUiCombatStateS_11` / `?aUiCombatStateS_11@@3PADA` | 0x5deb44 | 1 | yes（PDB global） | 补 globals 定义 | unresolved_families rows[232] @0x5deb44; pdb_global 0x005EB04C; ida_global char[36] | data-PDB-91 |
| AE-133 | `aUiCombatStateS_12` / `?aUiCombatStateS_12@@3PADA` | 0x5deb68 | 1 | yes（PDB global） | 补 globals 定义 | unresolved_families rows[233] @0x5deb68; pdb_global 0x005EB028; ida_global char[37] | data-PDB-91 |
| AE-134 | `aUiCombatStateS_13` / `?aUiCombatStateS_13@@3PADA` | 0x5deb90 | 1 | yes（PDB global） | 补 globals 定义 | unresolved_families rows[234] @0x5deb90; pdb_global 0x005EB004; ida_global char[36] | data-PDB-91 |
| AE-135 | `aUiCombatStateS_14` / `?aUiCombatStateS_14@@3PADA` | 0x5debb4 | 1 | yes（PDB global） | 补 globals 定义 | unresolved_families rows[235] @0x5debb4; pdb_global 0x005EAFDC; ida_global char[37] | data-PDB-91 |
| AE-136 | `aUiCombatStateS_4` / `?aUiCombatStateS_4@@3PADA` | 0x5debdc | 1 | yes（PDB global） | 补 globals 定义 | unresolved_families rows[236] @0x5debdc; pdb_global 0x005EB15C; ida_global char[38] | data-PDB-91 |
| AE-137 | `aUiCombatStateS_15` / `?aUiCombatStateS_15@@3PADA` | 0x5dec04 | 1 | yes（PDB global） | 补 globals 定义 | unresolved_families rows[237] @0x5dec04; pdb_global 0x005EAFB8; ida_global char[38] | data-PDB-91 |
| AE-138 | `aUiCombatStateS_16` / `?aUiCombatStateS_16@@3PADA` | 0x5dec2c | 1 | yes（PDB global） | 补 globals 定义 | unresolved_families rows[238] @0x5dec2c; pdb_global 0x005EAF94; ida_global char[39] | data-PDB-91 |
| AE-139 | `aUiCombatStateS_17` / `?aUiCombatStateS_17@@3PADA` | 0x5dec54 | 1 | yes（PDB global） | 补 globals 定义 | unresolved_families rows[239] @0x5dec54; pdb_global 0x005EAF6C; ida_global char[39] | data-PDB-91 |
| AE-140 | `aUiCombatStateS_18` / `?aUiCombatStateS_18@@3PADA` | 0x5dec7c | 1 | yes（PDB global） | 补 globals 定义 | unresolved_families rows[240] @0x5dec7c; pdb_global 0x005EAF44; ida_global char[41] | data-PDB-91 |
| AE-141 | `aUiCombatStateS_19` / `?aUiCombatStateS_19@@3PADA` | 0x5deca8 | 1 | yes（IDA global） | 补 globals 定义 | unresolved_families rows[241] @0x5deca8; ida_global char[41] | data-IDA-38 |
| AE-142 | `aUiCombatStateS_20` / `?aUiCombatStateS_20@@3PADA` | 0x5decd4 | 1 | yes（IDA global） | 补 globals 定义 | unresolved_families rows[242] @0x5decd4; ida_global char[40] | data-IDA-38 |
| AE-143 | `aUiCombatStateS_21` / `?aUiCombatStateS_21@@3PADA` | 0x5decfc | 1 | yes（IDA global） | 补 globals 定义 | unresolved_families rows[243] @0x5decfc; ida_global char[40] | data-IDA-38 |
| AE-144 | `aUiCombatStateS` / `?aUiCombatStateS@@3PADA` | 0x005eb894 | 1 | yes（PDB global） | 补 globals 定义 | unresolved_families rows[244] @0x005eb894; pdb_global 0x005EB894 | data-PDB-91 |
| AE-145 | `aUiCombatStateS_0` / `?aUiCombatStateS_0@@3PADA` | 0x005eb204 | 1 | yes（PDB global） | 补 globals 定义 | unresolved_families rows[245] @0x005eb204; pdb_global 0x005EB204 | data-PDB-91 |
| AE-146 | `aUiCombatDialog` / `?aUiCombatDialog@@3PADA` | 0x00571fe4 | 1 | yes（PDB global） | 补 globals 定义 | unresolved_families rows[246] @0x00571fe4; pdb_global 0x00571FE4 | data-PDB-91 |
| AE-147 | `aUiCombatTrickn_0` / `?aUiCombatTrickn_0@@3PADA` | 0x005eb430 | 1 | yes（PDB global） | 补 globals 定义 | unresolved_families rows[247] @0x005eb430; pdb_global 0x005EB430 | data-PDB-91 |
| AE-148 | `aUiCombatTrickn` / `?aUiCombatTrickn@@3PADA` | 0x005eb450 | 1 | yes（PDB global） | 补 globals 定义 | unresolved_families rows[248] @0x005eb450; pdb_global 0x005EB450 | data-PDB-91 |
| AE-149 | `aUiCombatResult_11` / `?aUiCombatResult_11@@3PADA` | 0x5df408 | 1 | yes（PDB global） | 补 globals 定义 | unresolved_families rows[249] @0x5df408; pdb_global 0x005EC374; ida_global char[35] | data-PDB-91 |
| AE-150 | `aUiCombatResult_7` / `?aUiCombatResult_7@@3PADA` | 0x5df320 | 1 | yes（PDB global） | 补 globals 定义 | unresolved_families rows[250] @0x5df320; pdb_global 0x005EC40C; ida_global char[38] | data-PDB-91 |
| AE-151 | `aUiCombatResult_8` / `?aUiCombatResult_8@@3PADA` | 0x5df348 | 1 | yes（PDB global） | 补 globals 定义 | unresolved_families rows[251] @0x5df348; pdb_global 0x005EC3E8; ida_global char[37] | data-PDB-91 |
| AE-152 | `aUiCombatResult_5` / `?aUiCombatResult_5@@3PADA` | 0x5df370 | 1 | yes（PDB global） | 补 globals 定义 | unresolved_families rows[252] @0x5df370; pdb_global 0x005EC454; ida_global char[36] | data-PDB-91 |
| AE-153 | `aUiCombatResult_9` / `?aUiCombatResult_9@@3PADA` | 0x5df394 | 1 | yes（PDB global） | 补 globals 定义 | unresolved_families rows[253] @0x5df394; pdb_global 0x005EC3C0; ida_global char[37] | data-PDB-91 |
| AE-154 | `aUiCombatResult_6` / `?aUiCombatResult_6@@3PADA` | 0x5df3bc | 1 | yes（PDB global） | 补 globals 定义 | unresolved_families rows[254] @0x5df3bc; pdb_global 0x005EC430; ida_global char[39] | data-PDB-91 |
| AE-155 | `aUiCombatResult_10` / `?aUiCombatResult_10@@3PADA` | 0x5df3e4 | 1 | yes（PDB global） | 补 globals 定义 | unresolved_families rows[255] @0x5df3e4; pdb_global 0x005EC398; ida_global char[36] | data-PDB-91 |
| AE-156 | `aUiCombatResult_12` / `?aUiCombatResult_12@@3PADA` | 0x5df42c | 1 | yes（PDB global） | 补 globals 定义 | unresolved_families rows[256] @0x5df42c; pdb_global 0x005EC34C; ida_global char[35] | data-PDB-91 |
| AE-191 | `byte_5D8C0C` / `?byte_5D8C0C@@3PADA` | 0x005d8c0c | 1 | yes（IDA global） | 补 globals 定义 | unresolved_families rows[324] @0x005d8c0c; ida_global char[4] | data-IDA-38 |
| AE-192 | `byte_5D8C14` / `?byte_5D8C14@@3PADA` | 0x005d8c14 | 1 | yes（IDA global） | 补 globals 定义 | unresolved_families rows[325] @0x005d8c14; ida_global char[8] | data-IDA-38 |
| AE-193 | `aUiCombatContro_33` / `?aUiCombatContro_33@@3PADA` | 0x005ec5e4 | 1 | yes（PDB global） | 补 globals 定义 | unresolved_families rows[326] @0x005ec5e4; pdb_global 0x005EC5E4 | data-PDB-91 |
| AE-194 | `aUiCombatContro_7_0` / `?aUiCombatContro_7_0@@3PADA` | 0x005df094 | 1 | yes（disasm 引用） | 补 globals 定义 | unresolved_families rows[327] @0x005df094; disasm_cache.txt:365293; call=0x00519a04; mov ecx,ds:0x005703d8; slot_dword=0x5df094 | data-ref-17 |
| AE-195 | `aUiCombatContro_6_0` / `?aUiCombatContro_6_0@@3PADA` | 0x005deff0 | 1 | yes（disasm 引用） | 补 globals 定义 | unresolved_families rows[328] @0x005deff0; disasm_cache.txt:365267; call=0x005199b0; mov ecx,ds:0x005703f0; slot_dword=0x5deff0 | data-ref-17 |
| AE-196 | `aUiCombatContro_5_0` / `?aUiCombatContro_5_0@@3PADA` | 0x005df02c | 1 | yes（disasm 引用） | 补 globals 定义 | unresolved_families rows[329] @0x005df02c; disasm_cache.txt:365241; call=0x0051995d; mov ecx,ds:0x005703e8; slot_dword=0x5df02c | data-ref-17 |
| AE-197 | `aUiCombatContro_4_0` / `?aUiCombatContro_4_0@@3PADA` | 0x005df060 | 1 | yes（disasm 引用） | 补 globals 定义 | unresolved_families rows[330] @0x005df060; disasm_cache.txt:365215; call=0x00519909; mov ecx,ds:0x005703e0; slot_dword=0x5df060 | data-ref-17 |
| AE-198 | `aUiCombatContro_3_0` / `?aUiCombatContro_3_0@@3PADA` | 0x005df0d0 | 1 | yes（disasm 引用） | 补 globals 定义 | unresolved_families rows[331] @0x005df0d0; disasm_cache.txt:365189; call=0x005198b6; mov ecx,ds:0x005703d0; slot_dword=0x5df0d0 | data-ref-17 |
| AE-199 | `aUiCombatContro_2_0` / `?aUiCombatContro_2_0@@3PADA` | 0x005df124 | 1 | yes（disasm 引用） | 补 globals 定义 | unresolved_families rows[332] @0x005df124; disasm_cache.txt:365163; call=0x00519862; mov ecx,ds:0x005703c4; slot_dword=0x5df124 | data-ref-17 |
| AE-200 | `aUiCombatContro_1_0` / `?aUiCombatContro_1_0@@3PADA` | 0x005df158 | 1 | yes（disasm 引用） | 补 globals 定义 | unresolved_families rows[333] @0x005df158; disasm_cache.txt:365137; call=0x0051980f; mov ecx,ds:0x005703bc; slot_dword=0x5df158 | data-ref-17 |
| AE-201 | `aUiCombatContro_0_0` / `?aUiCombatContro_0_0@@3PADA` | 0x005df190 | 1 | yes（disasm 引用） | 补 globals 定义 | unresolved_families rows[334] @0x005df190; disasm_cache.txt:365111; call=0x005197bb; mov ecx,ds:0x005703b4; slot_dword=0x5df190 | data-ref-17 |
| AE-202 | `aUiCombatContro_8_0` / `?aUiCombatContro_8_0@@3PADA` | 0x005df1c8 | 1 | yes（disasm 引用） | 补 globals 定义 | unresolved_families rows[335] @0x005df1c8; disasm_cache.txt:365085; call=0x00519768; mov ecx,ds:0x005703ac; slot_dword=0x5df1c8 | data-ref-17 |
| AE-203 | `aUiCombatContro` / `?aUiCombatContro@@3PADA` | 0x005ecc40 | 1 | yes（PDB global） | 补 globals 定义 | unresolved_families rows[336] @0x005ecc40; pdb_global 0x005ECC40 | data-PDB-91 |
| AE-204 | `aUiCombatContro_24` / `?aUiCombatContro_24@@3PADA` | 0x5def70 | 1 | yes（PDB global） | 补 globals 定义 | unresolved_families rows[337] @0x5def70; pdb_global 0x005EC84C; ida_global char[41] | data-PDB-91 |
| AE-205 | `aUiCombatContro_23` / `?aUiCombatContro_23@@3PADA` | 0x5def44 | 1 | yes（PDB global） | 补 globals 定义 | unresolved_families rows[338] @0x5def44; pdb_global 0x005EC870; ida_global char[43] | data-PDB-91 |
| AE-206 | `byte_5E9090` / `?byte_5E9090@@3PADA` | 0x005e9090 | 1 | yes（IDA global） | 补 globals 定义 | unresolved_families rows[339] @0x005e9090; ida_global char[9] | data-IDA-38 |
| AE-209 | `byte_5D4D44` / `?byte_5D4D44@@3PADA` | 0x005d4d44 | 1 | yes（IDA global） | 补 globals 定义 | unresolved_families rows[342] @0x005d4d44; ida_global char[16] | data-IDA-38 |
| AE-210 | `byte_5D4D58` / `?byte_5D4D58@@3PADA` | 0x005d4d58 | 1 | yes（IDA global） | 补 globals 定义 | unresolved_families rows[343] @0x005d4d58; ida_global char[20] | data-IDA-38 |
| AE-211 | `byte_5D4D70` / `?byte_5D4D70@@3PADA` | 0x005d4d70 | 1 | yes（IDA global） | 补 globals 定义 | unresolved_families rows[344] @0x005d4d70; ida_global char[8] | data-IDA-38 |
| AE-212 | `byte_5D4D88` / `?byte_5D4D88@@3PADA` | 0x005d4d88 | 1 | yes（IDA global） | 补 globals 定义 | unresolved_families rows[345] @0x005d4d88; ida_global char[8] | data-IDA-38 |
| AE-213 | `byte_5D4D94` / `?byte_5D4D94@@3PADA` | 0x005d4d94 | 1 | yes（IDA global） | 补 globals 定义 | unresolved_families rows[346] @0x005d4d94; ida_global char[8] | data-IDA-38 |
| AE-214 | `byte_5D4DA0` / `?byte_5D4DA0@@3PADA` | 0x005d4da0 | 1 | yes（IDA global） | 补 globals 定义 | unresolved_families rows[347] @0x005d4da0; ida_global char[8] | data-IDA-38 |
| AE-252 | `byte_5F9D04` / `?byte_5F9D04@@3PADA` | 0x005f9d04 | 1 | yes（IDA global） | 补 globals 定义 | unresolved_families rows[459] @0x005f9d04; ida_global char[8] | data-IDA-38 |
| AE-255 | `aUiGamemainuiPa` / `?aUiGamemainuiPa@@3PADA` | 0x5d0fa8 | 1 | yes（PDB global） | 补 globals 定义 | unresolved_families rows[464] @0x5d0fa8; pdb_global 0x005C8374; ida_global char[34] | data-PDB-91 |
| AE-258 | `byte_5E2A38` / `?byte_5E2A38@@3PADA` | 0x005e2a38 | 1 | yes（IDA global） | 补 globals 定义 | unresolved_families rows[467] @0x005e2a38; ida_global char[2] | data-IDA-38 |
| AE-259 | `byte_5E2A3C` / `?byte_5E2A3C@@3PADA` | 0x005e2a3c | 1 | yes（IDA global） | 补 globals 定义 | unresolved_families rows[468] @0x005e2a3c; ida_global char[2] | data-IDA-38 |
| AE-278 | `aType` / `?aType@@3PADA` | 0x5d89f0 | 1 | yes（IDA global） | 补 globals 定义 | unresolved_families rows[496] @0x5d89f0; ida_global char[5] | data-IDA-38 |
| AE-279 | `aBoss` / `?aBoss@@3PADA` | 0x5d89f8 | 1 | yes（IDA global） | 补 globals 定义 | unresolved_families rows[497] @0x5d89f8; ida_global char[5] | data-IDA-38 |
| AE-280 | `aCbdataFlexcamD` / `?aCbdataFlexcamD@@3PADA` | 0x005dba58 | 1 | yes（disasm 引用） | 补 globals 定义 | unresolved_families rows[498] @0x005dba58; disasm_cache.txt:338358; 504e7f:	68 58 ba 5d 00       	push   0x5dba58 | data-ref-17 |

## 3. global.sub（134）

| # | symbol/name | VA | sites | 二进制定义 | 动作 | 证据 | 批次 |
|---|---|---|---|---|---|---|---|
| AE-001 | `sub_43DFC0` / `?sub_43DFC0@@YAPAVUIListBox@@PAV1@@Z` | 0x0043dfc0 | 8 | yes（disasm body） | 补 plan 声明 | unresolved_families rows[11] @0x0043dfc0; disasm_cache.txt:82708; decomp:sub_43DFC0_0043dfc0.json | global-plan-129 |
| AE-002 | `sub_43E120` / `?sub_43E120@@YAXPAVUIListBox@@@Z` | 0x0043e120 | 5 | yes（disasm body） | 补 plan 声明 | unresolved_families rows[19] @0x0043e120; disasm_cache.txt:82798; decomp:sub_43E120_0043e120.json | global-plan-129 |
| AE-004 | `sub_4A9870` / `?sub_4A9870@@YAHPAVUIListBox@@@Z` | 0x004a9870 | 3 | yes（disasm body） | 补 plan 声明 | unresolved_families rows[26] @0x004a9870; disasm_cache.txt:213582; decomp:sub_4A9870_004a9870.json | global-plan-129 |
| AE-005 | `sub_5044C0` / `?sub_5044C0@@YAHPAVCCCTData@@H@Z` | 0x005044c0 | 3 | yes（disasm body） | 补 plan 声明 | unresolved_families rows[27] @0x005044c0; disasm_cache.txt:337518; decomp:sub_5044C0_005044c0.json | global-plan-129 |
| AE-007 | `sub_4CE5C0` / `?sub_4CE5C0@@YAHZZ` | 0x004ce5c0 | 3 | yes（disasm body） | 补 plan 声明 | unresolved_families rows[29] @0x004ce5c0; disasm_cache.txt:262998; decomp:缺 | global-plan-129 |
| AE-010 | `sub_51A400` / `?sub_51A400@@YAHZZ` | 0x0051a400 | 2 | yes（disasm body） | 补 plan 声明 | unresolved_families rows[32] @0x0051a400; disasm_cache.txt:366148; decomp:缺 | global-plan-129 |
| AE-011 | `sub_51B6E0` / `?sub_51B6E0@@YAHZZ` | 0x0051b6e0 | 2 | yes（disasm body） | 补 plan 声明 | unresolved_families rows[33] @0x0051b6e0; disasm_cache.txt:367854; decomp:缺 | global-plan-129 |
| AE-012 | `sub_51D4A0` / `?sub_51D4A0@@YADPAPAH@Z` | 0x0051d4a0 | 2 | yes（disasm body） | 补 plan 声明 | unresolved_families rows[34] @0x0051d4a0; disasm_cache.txt:370465; decomp:sub_51D4A0_0051d4a0.json | global-plan-129 |
| AE-016 | `sub_511630` / `?sub_511630@@YAHZZ` | 0x00511630 | 2 | yes（disasm body） | 补 plan 声明 | unresolved_families rows[38] @0x00511630; disasm_cache.txt:353681; decomp:缺 | global-plan-129 |
| AE-018 | `sub_4D4EA0` / `?sub_4D4EA0@@YAHZZ` | 0x004d4ea0 | 2 | yes（disasm body） | 补 plan 声明 | unresolved_families rows[41] @0x004d4ea0; disasm_cache.txt:272115; decomp:缺 | global-plan-129 |
| AE-020 | `sub_4B70B0` / `?sub_4B70B0@@YAHZZ` | 0x004b70b0 | 2 | yes（disasm body） | 补 plan 声明 | unresolved_families rows[56] @0x004b70b0; disasm_cache.txt:230794; decomp:缺 | global-plan-129 |
| AE-021 | `sub_4B6CA0` / `?sub_4B6CA0@@YAXPAVRenderTarget3@@PAPAX@Z` | 0x004b6ca0 | 2 | yes（disasm body） | 补 plan 声明 | unresolved_families rows[57] @0x004b6ca0; disasm_cache.txt:230389; decomp:sub_4B6CA0_004b6ca0.json | global-plan-129 |
| AE-023 | `sub_5061A0` / `?sub_5061A0@@YAXPAVCCCTData@@@Z` | 0x005061a0 | 1 | yes（disasm body） | 补 plan 声明 | unresolved_families rows[63] @0x005061a0; disasm_cache.txt:339889; decomp:sub_5061A0_005061a0.json | global-plan-129 |
| AE-024 | `sub_506260` / `?sub_506260@@YAPADPAVCCCTData@@H@Z` | 0x00506260 | 1 | yes（disasm body） | 补 plan 声明 | unresolved_families rows[64] @0x00506260; disasm_cache.txt:339960; decomp:sub_506260_00506260.json | global-plan-129 |
| AE-025 | `sub_508370` / `?sub_508370@@YAXPAVCCBCamControl@@@Z` | 0x00508370 | 1 | yes（disasm body） | 补 plan 声明 | unresolved_families rows[66] @0x00508370; disasm_cache.txt:342452; decomp:sub_508370_00508370.json | global-plan-129 |
| AE-026 | `sub_508660` / `?sub_508660@@YAPAHPAVCCBCamControl@@@Z` | 0x00508660 | 1 | yes（disasm body） | 补 plan 声明 | unresolved_families rows[67] @0x00508660; disasm_cache.txt:342693; decomp:sub_508660_00508660.json | global-plan-129 |
| AE-028 | `sub_43B3E0` / `?sub_43B3E0@@YAXPAVUIScenePanel@@@Z` | 0x0043b3e0 | 1 | yes（disasm body） | 补 plan 声明 | unresolved_families rows[69] @0x0043b3e0; disasm_cache.txt:79080; decomp:sub_43B3E0_0043b3e0.json | global-plan-129 |
| AE-029 | `sub_51D6E0` / `?sub_51D6E0@@YAHXZ` | 0x0051d6e0 | 1 | yes（disasm body） | 补 plan 声明 | unresolved_families rows[70] @0x0051d6e0; disasm_cache.txt:370715; decomp:sub_51D6E0_0051d6e0.json | global-plan-129 |
| AE-037 | `sub_4F8480` / `?sub_4F8480@@YAHPAVCCBRoleState@@@Z` | 0x004f8480 | 1 | yes（disasm body） | 补 plan 声明 | unresolved_families rows[81] @0x004f8480; disasm_cache.txt:321432; decomp:sub_4F8480_004f8480.json | global-plan-129 |
| AE-038 | `sub_4F7910` / `?sub_4F7910@@YAPAXPAVCCBRoleState@@@Z` | 0x004f7910 | 1 | yes（disasm body） | 补 plan 声明 | unresolved_families rows[82] @0x004f7910; disasm_cache.txt:320578; decomp:sub_4F7910_004f7910.json | global-plan-129 |
| AE-046 | `sub_4EFD70` / `?sub_4EFD70@@YA_NPAVCCBRoleState@@HH@Z` | 0x004efd70 | 1 | yes（disasm body） | 补 plan 声明 | unresolved_families rows[90] @0x004efd70; disasm_cache.txt:309105; decomp:sub_4EFD70_004efd70.json | global-plan-129 |
| AE-069 | `sub_508460` / `?sub_508460@@YAHZZ` | 0x00508460 | 1 | yes（disasm body） | 补 plan 声明 | unresolved_families rows[113] @0x00508460; disasm_cache.txt:342537; decomp:缺 | global-plan-129 |
| AE-093 | `sub_5057B0` / `?sub_5057B0@@YAHZZ` | 0x005057b0 | 1 | yes（disasm body） | 补 plan 声明 | unresolved_families rows[187] @0x005057b0; disasm_cache.txt:339156; decomp:缺 | global-plan-129 |
| AE-094 | `sub_4E7D70` / `?sub_4E7D70@@YAJPAVCCCTData@@@Z` | 0x004e7d70 | 1 | yes（disasm body） | 补 plan 声明 | unresolved_families rows[188] @0x004e7d70; disasm_cache.txt:298269; decomp:sub_4E7D70_004e7d70.json | global-plan-129 |
| AE-095 | `sub_4CEA40` / `?sub_4CEA40@@YAHZZ` | 0x004cea40 | 1 | yes（disasm body） | 补 plan 声明 | unresolved_families rows[189] @0x004cea40; disasm_cache.txt:263392; decomp:缺 | global-plan-129 |
| AE-096 | `sub_4CE2A0` / `?sub_4CE2A0@@YAXPAVCEffMgr@@@Z` | 0x004ce2a0 | 1 | yes（disasm body） | 补 plan 声明 | unresolved_families rows[190] @0x004ce2a0; disasm_cache.txt:262723; decomp:sub_4CE2A0_004ce2a0.json | global-plan-129 |
| AE-097 | `sub_4CE970` / `?sub_4CE970@@YAHZZ` | 0x004ce970 | 1 | yes（disasm body） | 补 plan 声明 | unresolved_families rows[191] @0x004ce970; disasm_cache.txt:263322; decomp:缺 | global-plan-129 |
| AE-098 | `sub_4CE8A0` / `?sub_4CE8A0@@YAHZZ` | 0x004ce8a0 | 1 | yes（disasm body） | 补 plan 声明 | unresolved_families rows[192] @0x004ce8a0; disasm_cache.txt:263254; decomp:缺 | global-plan-129 |
| AE-099 | `sub_4CE7F0` / `?sub_4CE7F0@@YAHZZ` | 0x004ce7f0 | 1 | yes（disasm body） | 补 plan 声明 | unresolved_families rows[193] @0x004ce7f0; disasm_cache.txt:263187; decomp:缺 | global-plan-129 |
| AE-103 | `sub_5084C0` / `?sub_5084C0@@YA_NPAVCCBCamControl@@@Z` | 0x005084c0 | 1 | yes（disasm body） | 补 plan 声明 | unresolved_families rows[199] @0x005084c0; disasm_cache.txt:342568; decomp:sub_5084C0_005084c0.json | global-plan-129 |
| AE-104 | `sub_5083B0` / `?sub_5083B0@@YAHPAVCCBCamControl@@H@Z` | 0x005083b0 | 1 | yes（disasm body） | 补 plan 声明 | unresolved_families rows[200] @0x005083b0; disasm_cache.txt:342472; decomp:sub_5083B0_005083b0.json | global-plan-129 |
| AE-105 | `sub_511E20` / `?sub_511E20@@YAHZZ` | 0x00511e20 | 1 | yes（disasm body） | 补 plan 声明 | unresolved_families rows[201] @0x00511e20; disasm_cache.txt:354359; decomp:缺 | global-plan-129 |
| AE-116 | `sub_4C5980` / `?sub_4C5980@@YAHZZ` | 0x004c5980 | 1 | yes（disasm body） | 补 plan 声明 | unresolved_families rows[215] @0x004c5980; disasm_cache.txt:250891; decomp:缺 | global-plan-129 |
| AE-117 | `sub_5163D0` / `?sub_5163D0@@YAHZZ` | 0x005163d0 | 1 | yes（disasm body） | 补 plan 声明 | unresolved_families rows[216] @0x005163d0; disasm_cache.txt:360618; decomp:缺 | global-plan-129 |
| AE-118 | `sub_51D5C0` / `?sub_51D5C0@@YAHZZ` | 0x0051d5c0 | 1 | yes（disasm body） | 补 plan 声明 | unresolved_families rows[217] @0x0051d5c0; disasm_cache.txt:370570; decomp:缺 | global-plan-129 |
| AE-119 | `sub_4EC830` / `?sub_4EC830@@YADPAVCCBRoleState@@@Z` | 0x004ec830 | 1 | yes（disasm body） | 补 plan 声明 | unresolved_families rows[218] @0x004ec830; disasm_cache.txt:304684; decomp:sub_4EC830_004ec830.json | global-plan-129 |
| AE-120 | `sub_4FD290` / `?sub_4FD290@@YAHPAPAVCEffectSystem@@H@Z` | 0x004fd290 | 1 | yes（disasm body） | 补 plan 声明 | unresolved_families rows[220] @0x004fd290; disasm_cache.txt:328032; decomp:sub_4FD290_004fd290.json | global-plan-129 |
| AE-121 | `sub_515C90` / `?sub_515C90@@YAHZZ` | 0x00515c90 | 1 | yes（disasm body） | 补 plan 声明 | unresolved_families rows[221] @0x00515c90; disasm_cache.txt:359975; decomp:缺 | global-plan-129 |
| AE-122 | `sub_516170` / `?sub_516170@@YAHZZ` | 0x00516170 | 1 | yes（disasm body） | 补 plan 声明 | unresolved_families rows[222] @0x00516170; disasm_cache.txt:360463; decomp:缺 | global-plan-129 |
| AE-157 | `sub_519180` / `?sub_519180@@YAHZZ` | 0x00519180 | 1 | yes（disasm body） | 补 plan 声明 | unresolved_families rows[257] @0x00519180; disasm_cache.txt:364530; decomp:缺 | global-plan-129 |
| AE-158 | `sub_4C55F0` / `?sub_4C55F0@@YAHZZ` | 0x004c55f0 | 1 | yes（disasm body） | 补 plan 声明 | unresolved_families rows[262] @0x004c55f0; disasm_cache.txt:250507; decomp:缺 | global-plan-129 |
| AE-159 | `sub_4CAD10` / `?sub_4CAD10@@YAHZZ` | 0x004cad10 | 1 | yes（disasm body） | 补 plan 声明 | unresolved_families rows[263] @0x004cad10; disasm_cache.txt:258100; decomp:缺 | global-plan-129 |
| AE-160 | `sub_4CB0C0` / `?sub_4CB0C0@@YAHZZ` | 0x004cb0c0 | 1 | yes（disasm body） | 补 plan 声明 | unresolved_families rows[264] @0x004cb0c0; disasm_cache.txt:258431; decomp:缺 | global-plan-129 |
| AE-161 | `sub_4CB000` / `?sub_4CB000@@YAHZZ` | 0x004cb000 | 1 | yes（disasm body） | 补 plan 声明 | unresolved_families rows[265] @0x004cb000; disasm_cache.txt:258357; decomp:缺 | global-plan-129 |
| AE-162 | `sub_4CAC70` / `?sub_4CAC70@@YAHZZ` | 0x004cac70 | 1 | yes（disasm body） | 补 plan 声明 | unresolved_families rows[269] @0x004cac70; disasm_cache.txt:258035; decomp:缺 | global-plan-129 |
| AE-163 | `sub_4CABE0` / `?sub_4CABE0@@YAHZZ` | 0x004cabe0 | 1 | yes（disasm body） | 补 plan 声明 | unresolved_families rows[270] @0x004cabe0; disasm_cache.txt:257991; decomp:缺 | global-plan-129 |
| AE-164 | `sub_4CAB30` / `?sub_4CAB30@@YAHZZ` | 0x004cab30 | 1 | yes（disasm body） | 补 plan 声明 | unresolved_families rows[271] @0x004cab30; disasm_cache.txt:257925; decomp:缺 | global-plan-129 |
| AE-165 | `sub_4CB130` / `?sub_4CB130@@YAHZZ` | 0x004cb130 | 1 | yes（disasm body） | 补 plan 声明 | unresolved_families rows[275] @0x004cb130; disasm_cache.txt:258488; decomp:缺 | global-plan-129 |
| AE-166 | `sub_4CCD10` / `?sub_4CCD10@@YAHZZ` | 0x004ccd10 | 1 | yes（disasm body） | 补 plan 声明 | unresolved_families rows[276] @0x004ccd10; disasm_cache.txt:260800; decomp:缺 | global-plan-129 |
| AE-167 | `sub_4CCC60` / `?sub_4CCC60@@YAHZZ` | 0x004ccc60 | 1 | yes（disasm body） | 补 plan 声明 | unresolved_families rows[277] @0x004ccc60; disasm_cache.txt:260734; decomp:缺 | global-plan-129 |
| AE-168 | `sub_4CD500` / `?sub_4CD500@@YAHZZ` | 0x004cd500 | 1 | yes（disasm body） | 补 plan 声明 | unresolved_families rows[278] @0x004cd500; disasm_cache.txt:261469; decomp:缺 | global-plan-129 |
| AE-169 | `sub_4CD3D0` / `?sub_4CD3D0@@YAHZZ` | 0x004cd3d0 | 1 | yes（disasm body） | 补 plan 声明 | unresolved_families rows[282] @0x004cd3d0; disasm_cache.txt:261365; decomp:缺 | global-plan-129 |
| AE-170 | `sub_4CD340` / `?sub_4CD340@@YAHZZ` | 0x004cd340 | 1 | yes（disasm body） | 补 plan 声明 | unresolved_families rows[283] @0x004cd340; disasm_cache.txt:261297; decomp:缺 | global-plan-129 |
| AE-171 | `sub_4D5A00` / `?sub_4D5A00@@YAHZZ` | 0x004d5a00 | 1 | yes（disasm body） | 补 plan 声明 | unresolved_families rows[285] @0x004d5a00; disasm_cache.txt:273210; decomp:缺 | global-plan-129 |
| AE-172 | `sub_4D1FD0` / `?sub_4D1FD0@@YAHZZ` | 0x004d1fd0 | 1 | yes（disasm body） | 补 plan 声明 | unresolved_families rows[289] @0x004d1fd0; disasm_cache.txt:268143; decomp:缺 | global-plan-129 |
| AE-173 | `sub_4D3010` / `?sub_4D3010@@YAHZZ` | 0x004d3010 | 1 | yes（raw body） | 补 plan 声明 | unresolved_families rows[293] @0x004d3010; PAL3.exe:0xd3010 first=53 8b d9 55 56 8b 4b 20 33 f6 85 c9; next=0x004d3160; body_exists=raw | global-idb-5 |
| AE-174 | `sub_4D36C0` / `?sub_4D36C0@@YAHZZ` | 0x004d36c0 | 1 | yes（raw body） | 补 plan 声明 | unresolved_families rows[294] @0x004d36c0; PAL3.exe:0xd36c0 first=53 8b d9 55 56 8b 4b 20 33 f6 85 c9; next=0x004d3860; body_exists=raw | global-idb-5 |
| AE-175 | `sub_4D35E0` / `?sub_4D35E0@@YAHZZ` | 0x004d35e0 | 1 | yes（disasm body） | 补 plan 声明 | unresolved_families rows[295] @0x004d35e0; disasm_cache.txt:269977; decomp:缺 | global-plan-129 |
| AE-176 | `sub_4D48B0` / `?sub_4D48B0@@YAHZZ` | 0x004d48b0 | 1 | yes（disasm body） | 补 plan 声明 | unresolved_families rows[299] @0x004d48b0; disasm_cache.txt:271534; decomp:缺 | global-plan-129 |
| AE-177 | `sub_4D4AB0` / `?sub_4D4AB0@@YAHZZ` | 0x004d4ab0 | 1 | yes（disasm body） | 补 plan 声明 | unresolved_families rows[300] @0x004d4ab0; disasm_cache.txt:271694; decomp:缺 | global-plan-129 |
| AE-178 | `sub_4C5910` / `?sub_4C5910@@YAHZZ` | 0x004c5910 | 1 | yes（disasm body） | 补 plan 声明 | unresolved_families rows[304] @0x004c5910; disasm_cache.txt:250840; decomp:缺 | global-plan-129 |
| AE-179 | `sub_4C5940` / `?sub_4C5940@@YAHZZ` | 0x004c5940 | 1 | yes（disasm body） | 补 plan 声明 | unresolved_families rows[305] @0x004c5940; disasm_cache.txt:250862; decomp:缺 | global-plan-129 |
| AE-180 | `sub_4C5DE0` / `?sub_4C5DE0@@YAHZZ` | 0x004c5de0 | 1 | yes（disasm body） | 补 plan 声明 | unresolved_families rows[306] @0x004c5de0; disasm_cache.txt:251352; decomp:CEffectSystem_sub_4C5DE0_004c5de0.json | global-plan-129 |
| AE-181 | `sub_4C60E0` / `?sub_4C60E0@@YAHZZ` | 0x004c60e0 | 1 | yes（disasm body） | 补 plan 声明 | unresolved_families rows[307] @0x004c60e0; disasm_cache.txt:251620; decomp:缺 | global-plan-129 |
| AE-182 | `sub_4C5D00` / `?sub_4C5D00@@YAHZZ` | 0x004c5d00 | 1 | yes（disasm body） | 补 plan 声明 | unresolved_families rows[308] @0x004c5d00; disasm_cache.txt:251257; decomp:缺 | global-plan-129 |
| AE-183 | `sub_4C9320` / `?sub_4C9320@@YAHZZ` | 0x004c9320 | 1 | yes（raw body） | 补 plan 声明 | unresolved_families rows[311] @0x004c9320; PAL3.exe:0xc9320 first=53 8b d9 55 56 8b 4b 20 33 f6 85 c9; next=0x004c9530; body_exists=raw | global-idb-5 |
| AE-184 | `sub_4C90C0` / `?sub_4C90C0@@YAHZZ` | 0x004c90c0 | 1 | yes（disasm body） | 补 plan 声明 | unresolved_families rows[312] @0x004c90c0; disasm_cache.txt:255750; decomp:缺 | global-plan-129 |
| AE-185 | `sub_404380` / `?sub_404380@@YAHZZ` | 0x00404380 | 1 | yes（disasm body） | 补 plan 声明 | unresolved_families rows[314] @0x00404380; disasm_cache.txt:4912; decomp:缺 | global-plan-129 |
| AE-186 | `sub_404350` / `?sub_404350@@YAHZZ` | 0x00404350 | 1 | yes（disasm body） | 补 plan 声明 | unresolved_families rows[315] @0x00404350; disasm_cache.txt:4890; decomp:缺 | global-plan-129 |
| AE-187 | `sub_44F4C0` / `?sub_44F4C0@@YAHZZ` | 0x0044f4c0 | 1 | yes（disasm body） | 补 plan 声明 | unresolved_families rows[317] @0x0044f4c0; disasm_cache.txt:105203; decomp:UIGameFrm_sub_44F4C0_0044f4c0.json | global-plan-129 |
| AE-188 | `sub_4C5CD0` / `?sub_4C5CD0@@YAHZZ` | 0x004c5cd0 | 1 | yes（disasm body） | 补 plan 声明 | unresolved_families rows[318] @0x004c5cd0; disasm_cache.txt:251224; decomp:缺 | global-plan-129 |
| AE-189 | `sub_53D1D0` / `?sub_53D1D0@@YAHZZ` | 0x0053d1d0 | 1 | yes（disasm body） | 补 plan 声明 | unresolved_families rows[319] @0x0053d1d0; disasm_cache.txt:411351; decomp:缺 | global-plan-129 |
| AE-190 | `sub_4CE030` / `?sub_4CE030@@YAHZZ` | 0x004ce030 | 1 | yes（disasm body） | 补 plan 声明 | unresolved_families rows[322] @0x004ce030; disasm_cache.txt:262519; decomp:缺 | global-plan-129 |
| AE-207 | `sub_44A2E0` / `?sub_44A2E0@@YAXPAVCCBRoleState@@@Z` | 0x0044a2e0 | 1 | yes（disasm body） | 补 plan 声明 | unresolved_families rows[340] @0x0044a2e0; disasm_cache.txt:98605; decomp:sub_44A2E0_0044a2e0.json | global-plan-129 |
| AE-208 | `sub_44A3D0` / `?sub_44A3D0@@YAHPAVCCBRoleState@@@Z` | 0x0044a3d0 | 1 | yes（disasm body） | 补 plan 声明 | unresolved_families rows[341] @0x0044a3d0; disasm_cache.txt:98684; decomp:sub_44A3D0_0044a3d0.json | global-plan-129 |
| AE-215 | `sub_4B70C0` / `?sub_4B70C0@@YAHZZ` | 0x004b70c0 | 1 | yes（disasm body） | 补 plan 声明 | unresolved_families rows[348] @0x004b70c0; disasm_cache.txt:230805; decomp:缺 | global-plan-129 |
| AE-216 | `sub_4B7220` / `?sub_4B7220@@YAHZZ` | 0x004b7220 | 1 | yes（raw body） | 补 plan 声明 | unresolved_families rows[349] @0x004b7220; PAL3.exe:0xb7220 first=8a 0d 74 6f de 00 b0 01 84 c8 75 21; next=0x004b7260; body_exists=raw | global-idb-5 |
| AE-217 | `sub_494880` / `?sub_494880@@YAHZZ` | 0x00494880 | 1 | yes（disasm body） | 补 plan 声明 | unresolved_families rows[351] @0x00494880; disasm_cache.txt:187665; decomp:缺 | global-plan-129 |
| AE-218 | `sub_4947E0` / `?sub_4947E0@@YAHZZ` | 0x004947e0 | 1 | yes（disasm body） | 补 plan 声明 | unresolved_families rows[352] @0x004947e0; disasm_cache.txt:187607; decomp:缺 | global-plan-129 |
| AE-219 | `sub_4BACA0` / `?sub_4BACA0@@YAHZZ` | 0x004baca0 | 1 | yes（disasm body） | 补 plan 声明 | unresolved_families rows[357] @0x004baca0; disasm_cache.txt:235881; decomp:缺 | global-plan-129 |
| AE-220 | `sub_4BA3D0` / `?sub_4BA3D0@@YAHZZ` | 0x004ba3d0 | 1 | yes（disasm body） | 补 plan 声明 | unresolved_families rows[358] @0x004ba3d0; disasm_cache.txt:235166; decomp:缺 | global-plan-129 |
| AE-221 | `sub_4BA270` / `?sub_4BA270@@YAHZZ` | 0x004ba270 | 1 | yes（disasm body） | 补 plan 声明 | unresolved_families rows[359] @0x004ba270; disasm_cache.txt:235073; decomp:缺 | global-plan-129 |
| AE-222 | `sub_4BA150` / `?sub_4BA150@@YAHZZ` | 0x004ba150 | 1 | yes（disasm body） | 补 plan 声明 | unresolved_families rows[360] @0x004ba150; disasm_cache.txt:234965; decomp:缺 | global-plan-129 |
| AE-223 | `sub_4BA770` / `?sub_4BA770@@YAHZZ` | 0x004ba770 | 1 | yes（disasm body） | 补 plan 声明 | unresolved_families rows[361] @0x004ba770; disasm_cache.txt:235469; decomp:缺 | global-plan-129 |
| AE-224 | `sub_434760` / `?sub_434760@@YAHZZ` | 0x00434760 | 1 | yes（disasm body） | 补 plan 声明 | unresolved_families rows[362] @0x00434760; disasm_cache.txt:68590; decomp:缺 | global-plan-129 |
| AE-225 | `sub_420250` / `?sub_420250@@YAHZZ` | 0x00420250 | 1 | yes（disasm body） | 补 plan 声明 | unresolved_families rows[366] @0x00420250; disasm_cache.txt:41410; decomp:缺 | global-plan-129 |
| AE-226 | `sub_4A6730` / `?sub_4A6730@@YAPAVCCCTData@@PAV1@@Z` | 0x004a6730 | 1 | yes（disasm body） | 补 plan 声明 | unresolved_families rows[367] @0x004a6730; disasm_cache.txt:210042; decomp:sub_4A6730_004a6730.json | global-plan-129 |
| AE-227 | `sub_4A67B0` / `?sub_4A67B0@@YAXPAVCCCTData@@@Z` | 0x004a67b0 | 1 | yes（disasm body） | 补 plan 声明 | unresolved_families rows[368] @0x004a67b0; disasm_cache.txt:210084; decomp:sub_4A67B0_004a67b0.json | global-plan-129 |
| AE-228 | `sub_4B7AF0` / `?sub_4B7AF0@@YAHZZ` | 0x004b7af0 | 1 | yes（disasm body） | 补 plan 声明 | unresolved_families rows[369] @0x004b7af0; disasm_cache.txt:231691; decomp:UI3DModelNode_sub_4B7AF0_004b7af0.json | global-plan-129 |
| AE-229 | `sub_523DC0` / `?sub_523DC0@@YAHZZ` | 0x00523dc0 | 1 | yes（disasm body） | 补 plan 声明 | unresolved_families rows[387] @0x00523dc0; disasm_cache.txt:378100; decomp:缺 | global-plan-129 |
| AE-230 | `sub_523E10` / `?sub_523E10@@YAHZZ` | 0x00523e10 | 1 | yes（disasm body） | 补 plan 声明 | unresolved_families rows[388] @0x00523e10; disasm_cache.txt:378127; decomp:缺 | global-plan-129 |
| AE-231 | `sub_523D70` / `?sub_523D70@@YAHZZ` | 0x00523d70 | 1 | yes（disasm body） | 补 plan 声明 | unresolved_families rows[389] @0x00523d70; disasm_cache.txt:378073; decomp:缺 | global-plan-129 |
| AE-232 | `sub_523D20` / `?sub_523D20@@YAHZZ` | 0x00523d20 | 1 | yes（disasm body） | 补 plan 声明 | unresolved_families rows[390] @0x00523d20; disasm_cache.txt:378046; decomp:缺 | global-plan-129 |
| AE-233 | `sub_523CD0` / `?sub_523CD0@@YAHZZ` | 0x00523cd0 | 1 | yes（disasm body） | 补 plan 声明 | unresolved_families rows[391] @0x00523cd0; disasm_cache.txt:378019; decomp:缺 | global-plan-129 |
| AE-234 | `sub_454830` / `?sub_454830@@YAHH@Z` | 0x00454830 | 1 | yes（disasm body） | 补 plan 声明 | unresolved_families rows[397] @0x00454830; disasm_cache.txt:112796; decomp:sub_454830_00454830.json | global-plan-129 |
| AE-235 | `sub_456C20` / `?sub_456C20@@YAHPAVUIListBox@@H@Z` | 0x00456c20 | 1 | yes（disasm body） | 补 plan 声明 | unresolved_families rows[398] @0x00456c20; disasm_cache.txt:115643; decomp:sub_456C20_00456c20.json | global-plan-129 |
| AE-236 | `sub_4B8570` / `?sub_4B8570@@YAHZZ` | 0x004b8570 | 1 | yes（disasm body） | 补 plan 声明 | unresolved_families rows[429] @0x004b8570; disasm_cache.txt:232683; decomp:缺 | global-plan-129 |
| AE-237 | `sub_4B8290` / `?sub_4B8290@@YAHZZ` | 0x004b8290 | 1 | yes（disasm body） | 补 plan 声明 | unresolved_families rows[430] @0x004b8290; disasm_cache.txt:232404; decomp:缺 | global-plan-129 |
| AE-238 | `sub_4B8300` / `?sub_4B8300@@YAHZZ` | 0x004b8300 | 1 | yes（disasm body） | 补 plan 声明 | unresolved_families rows[432] @0x004b8300; disasm_cache.txt:232465; decomp:缺 | global-plan-129 |
| AE-239 | `sub_5427A5` / `?sub_5427A5@@YAHZZ` | 0x005427a5 | 1 | yes（disasm body） | 补 plan 声明 | unresolved_families rows[434] @0x005427a5; disasm_cache.txt:419088; decomp:缺 | global-plan-129 |
| AE-240 | `sub_543C42` / `?sub_543C42@@YAHZZ` | 0x00543c42 | 1 | yes（disasm body） | 补 plan 声明 | unresolved_families rows[435] @0x00543c42; disasm_cache.txt:421095; decomp:缺 | global-plan-129 |
| AE-241 | `sub_53F570` / `?sub_53F570@@YAHZZ` | 0x0053f570 | 1 | yes（disasm body） | 补 plan 声明 | unresolved_families rows[442] @0x0053f570; disasm_cache.txt:414697; decomp:缺 | global-plan-129 |
| AE-242 | `sub_407790` / `?sub_407790@@YAHZZ` | 0x00407790 | 1 | yes（disasm body） | 补 plan 声明 | unresolved_families rows[446] @0x00407790; disasm_cache.txt:9105; decomp:缺 | global-plan-129 |
| AE-243 | `sub_4B7020` / `?sub_4B7020@@YAHZZ` | 0x004b7020 | 1 | yes（disasm body） | 补 plan 声明 | unresolved_families rows[447] @0x004b7020; disasm_cache.txt:230721; decomp:缺 | global-plan-129 |
| AE-244 | `sub_401070` / `?sub_401070@@YAHZZ` | 0x00401070 | 1 | yes（disasm body） | 补 plan 声明 | unresolved_families rows[448] @0x00401070; disasm_cache.txt:59; decomp:缺 | global-plan-129 |
| AE-245 | `sub_4080F0` / `?sub_4080F0@@YAHZZ` | 0x004080f0 | 1 | yes（disasm body） | 补 plan 声明 | unresolved_families rows[451] @0x004080f0; disasm_cache.txt:10011; decomp:缺 | global-plan-129 |
| AE-246 | `sub_408010` / `?sub_408010@@YAHZZ` | 0x00408010 | 1 | yes（disasm body） | 补 plan 声明 | unresolved_families rows[452] @0x00408010; disasm_cache.txt:9936; decomp:缺 | global-plan-129 |
| AE-247 | `sub_407EC0` / `?sub_407EC0@@YAHZZ` | 0x00407ec0 | 1 | yes（disasm body） | 补 plan 声明 | unresolved_families rows[453] @0x00407ec0; disasm_cache.txt:9830; decomp:缺 | global-plan-129 |
| AE-248 | `sub_420380` / `?sub_420380@@YAHZZ` | 0x00420380 | 1 | yes（disasm body） | 补 plan 声明 | unresolved_families rows[455] @0x00420380; disasm_cache.txt:41568; decomp:缺 | global-plan-129 |
| AE-249 | `sub_4202A0` / `?sub_4202A0@@YAHPAVRoleSystem@@@Z` | 0x004202a0 | 1 | yes（disasm body） | 补 plan 声明 | unresolved_families rows[456] @0x004202a0; disasm_cache.txt:41453; decomp:sub_4202A0_004202a0.json | global-plan-129 |
| AE-250 | `sub_4202F0` / `?sub_4202F0@@YAHPAVRoleSystem@@@Z` | 0x004202f0 | 1 | yes（disasm body） | 补 plan 声明 | unresolved_families rows[457] @0x004202f0; disasm_cache.txt:41487; decomp:sub_4202F0_004202f0.json | global-plan-129 |
| AE-251 | `sub_4204B0` / `?sub_4204B0@@YAHZZ` | 0x004204b0 | 1 | yes（disasm body） | 补 plan 声明 | unresolved_families rows[458] @0x004204b0; disasm_cache.txt:41682; decomp:缺 | global-plan-129 |
| AE-253 | `sub_41F8C0` / `?sub_41F8C0@@YAHZZ` | 0x0041f8c0 | 1 | yes（disasm body） | 补 plan 声明 | unresolved_families rows[462] @0x0041f8c0; disasm_cache.txt:40615; decomp:缺 | global-plan-129 |
| AE-254 | `sub_426EB0` / `?sub_426EB0@@YAHZZ` | 0x00426eb0 | 1 | yes（disasm body） | 补 plan 声明 | unresolved_families rows[463] @0x00426eb0; disasm_cache.txt:50806; decomp:缺 | global-plan-129 |
| AE-256 | `sub_4533F0` / `?sub_4533F0@@YAHPAVCCCTData@@H@Z` | 0x004533f0 | 1 | yes（disasm body） | 补 plan 声明 | unresolved_families rows[465] @0x004533f0; disasm_cache.txt:111042; decomp:sub_4533F0_004533f0.json | global-plan-129 |
| AE-257 | `sub_53D2F0` / `?sub_53D2F0@@YAHZZ` | 0x0053d2f0 | 1 | yes（disasm body） | 补 plan 声明 | unresolved_families rows[466] @0x0053d2f0; disasm_cache.txt:411490; decomp:缺 | global-plan-129 |
| AE-260 | `sub_4341E0` / `?sub_4341E0@@YAXPAVPtrArray@@@Z` | 0x004341e0 | 1 | yes（disasm body） | 补 plan 声明 | unresolved_families rows[471] @0x004341e0; disasm_cache.txt:68017; decomp:sub_4341E0_004341e0.json | global-plan-129 |
| AE-261 | `sub_4AB6B0` / `?sub_4AB6B0@@YAHPAVEquipUI@@H@Z` | 0x004ab6b0 | 1 | yes（disasm body） | 补 plan 声明 | unresolved_families rows[472] @0x004ab6b0; disasm_cache.txt:216010; decomp:sub_4AB6B0_004ab6b0.json | global-plan-129 |
| AE-262 | `sub_46F390` / `?sub_46F390@@YAHPAVCCBRoleState@@E@Z` | 0x0046f390 | 1 | yes（disasm body） | 补 plan 声明 | unresolved_families rows[476] @0x0046f390; disasm_cache.txt:142738; decomp:sub_46F390_0046f390.json | global-plan-129 |
| AE-263 | `sub_484D20` / `?sub_484D20@@YAHPAVEquipUI@@@Z` | 0x00484d20 | 1 | yes（disasm body） | 补 plan 声明 | unresolved_families rows[477] @0x00484d20; disasm_cache.txt:168872; decomp:sub_484D20_00484d20.json | global-plan-129 |
| AE-264 | `sub_429A90` / `?sub_429A90@@YAHZZ` | 0x00429a90 | 1 | yes（raw body） | 补 plan 声明 | unresolved_families rows[478] @0x00429a90; PAL3.exe:0x29a90 first=83 ec 4c 56 8b f1 8a 86 f4 00 00 00; next=0x00429af0; body_exists=raw | global-idb-5 |
| AE-265 | `sub_541470` / `?sub_541470@@YAHZZ` | 0x00541470 | 1 | yes（disasm body） | 补 plan 声明 | unresolved_families rows[481] @0x00541470; disasm_cache.txt:417285; decomp:缺 | global-plan-129 |
| AE-266 | `sub_4019F0` / `?sub_4019F0@@YAHZZ` | 0x004019f0 | 1 | yes（disasm body） | 补 plan 声明 | unresolved_families rows[482] @0x004019f0; disasm_cache.txt:1087; decomp:缺 | global-plan-129 |
| AE-267 | `sub_53D460` / `?sub_53D460@@YAHZZ` | 0x0053d460 | 1 | yes（disasm body） | 补 plan 声明 | unresolved_families rows[483] @0x0053d460; disasm_cache.txt:411649; decomp:缺 | global-plan-129 |
| AE-268 | `sub_53DAD0` / `?sub_53DAD0@@YAHZZ` | 0x0053dad0 | 1 | yes（disasm body） | 补 plan 声明 | unresolved_families rows[484] @0x0053dad0; disasm_cache.txt:412164; decomp:缺 | global-plan-129 |
| AE-269 | `sub_4206F0` / `?sub_4206F0@@YAHZZ` | 0x004206f0 | 1 | yes（disasm body） | 补 plan 声明 | unresolved_families rows[485] @0x004206f0; disasm_cache.txt:41853; decomp:缺 | global-plan-129 |
| AE-270 | `sub_41FA90` / `?sub_41FA90@@YAHZZ` | 0x0041fa90 | 1 | yes（disasm body） | 补 plan 声明 | unresolved_families rows[486] @0x0041fa90; disasm_cache.txt:40775; decomp:缺 | global-plan-129 |
| AE-271 | `sub_420730` / `?sub_420730@@YAHZZ` | 0x00420730 | 1 | yes（disasm body） | 补 plan 声明 | unresolved_families rows[487] @0x00420730; disasm_cache.txt:41878; decomp:缺 | global-plan-129 |
| AE-272 | `sub_420200` / `?sub_420200@@YAHZZ` | 0x00420200 | 1 | yes（disasm body） | 补 plan 声明 | unresolved_families rows[488] @0x00420200; disasm_cache.txt:41377; decomp:缺 | global-plan-129 |
| AE-273 | `sub_495CA0` / `?sub_495CA0@@YAHZZ` | 0x00495ca0 | 1 | yes（disasm body） | 补 plan 声明 | unresolved_families rows[490] @0x00495ca0; disasm_cache.txt:189232; decomp:缺 | global-plan-129 |
| AE-274 | `sub_4B9E50` / `?sub_4B9E50@@YAHZZ` | 0x004b9e50 | 1 | yes（disasm body） | 补 plan 声明 | unresolved_families rows[492] @0x004b9e50; disasm_cache.txt:234683; decomp:缺 | global-plan-129 |
| AE-275 | `sub_4C5FA0` / `?sub_4C5FA0@@YAHZZ` | 0x004c5fa0 | 1 | yes（disasm body） | 补 plan 声明 | unresolved_families rows[493] @0x004c5fa0; disasm_cache.txt:251516; decomp:缺 | global-plan-129 |
| AE-276 | `sub_4CD3A0` / `?sub_4CD3A0@@YAHZZ` | 0x004cd3a0 | 1 | yes（disasm body） | 补 plan 声明 | unresolved_families rows[494] @0x004cd3a0; disasm_cache.txt:261339; decomp:缺 | global-plan-129 |
| AE-277 | `sub_4CCDA0` / `?sub_4CCDA0@@YAHZZ` | 0x004ccda0 | 1 | yes（disasm body） | 补 plan 声明 | unresolved_families rows[495] @0x004ccda0; disasm_cache.txt:260844; decomp:缺 | global-plan-129 |

## 4. 下一批工单（按族/动作拆分）

| 批次 | 数量 | 范围 | 动作 | 预期 |
|---|---:|---|---|---:|
| data-PDB-91 | 91 | 见 §2/§3 | 按行动作 | 91 |
| data-IDA-38 | 38 | 见 §2/§3 | 按行动作 | 38 |
| data-ref-17 | 17 | 见 §2/§3 | 按行动作 | 17 |
| global-plan-129 | 129 | 见 §2/§3 | 按行动作 | 129 |
| global-idb-5 | 5 | 见 §2/§3 | 按行动作 | 5 |

五批可独立交付、互不依赖。建议承接：`data-PDB-91`/`data-IDA-38` 给注解组；`data-ref-17` 给能做引用定位的人；`global-plan-129`/`global-idb-5` 给 plan/IDB 组。每批落地后各跑一次 `link_probe --check`。

## 5. 复跑

```bash
python3 /tmp/gen720b.py
python3 -c "import json; d=json.load(open('data/status/annotation_entity_orders.json')); print(len(d['rows']), d['meta']['summary'])"
```

## 6. 限制

- 预期消解按 1 符号=1 计；实际可能因别名/同址折叠不为 1，落地后以 link_probe 为准。
- 本表 280 条全部有镜像 VA 或明确不可落；未用 PDB PAL3A 地址当镜像 VA。
- 本卡未改 `data/annotations/`、`pipeline/`、`pal3/src/`；动作是下一批工单，不是已落。
