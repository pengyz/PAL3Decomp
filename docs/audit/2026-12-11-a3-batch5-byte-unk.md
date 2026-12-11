# A-3 批5 第一批：byte_/unk_ 前 100 条类型落地

- 生成：2026-12-11T12:10+08:00；只读核验前的人口 516（byte_478+unk_38）。
- 选择：#668 `variable` 且 `read_write_site` 非空，按 VA 升序前 **100** 条；全部改 `unsigned char`。
- 名称：本批无 owner/字符串语义证据，100 条均保留原名（不新增 `_todo_`/地址后缀名）；别名待 owner 证。

## 1. 100 行表

| # | VA | 旧名 | 新名 | 旧类型 | 新类型 | 证据 | 形态 | 行号 |
|---:|---|---|---|---|---|---|---|---|
| 1 | `0x005B1A26` | `byte_5B1A26` | `byte_5B1A26` | int | unsigned char | 0x00456c73 `mov    al,ds:0x5b1a26`；sub_456C20_00456c20.json:33 `LOBYTE(v5) = byte_5B1A26;` | direct read/write | globals.cpp:447 |
| 2 | `0x00D8C47C` | `byte_D8C47C` | `byte_D8C47C` | char | unsigned char | 0x004329e1 `mov    BYTE PTR ds:0xd8c47c,cl`；InitSceOpcodeTable_004329b0.json:8 `byte_D8C47C[0] = 2;` | array/index read/write | globals.cpp:1457 |
| 3 | `0x00D8C48C` | `byte_D8C48C` | `byte_D8C48C` | char | unsigned char | 0x004329f7 `mov    ds:0xd8c48c,al`；InitSceOpcodeTable_004329b0.json:11 `byte_D8C48C[0] = 1;` | array/index read/write | globals.cpp:1460 |
| 4 | `0x00D8C49C` | `byte_D8C49C` | `byte_D8C49C` | char | unsigned char | 0x00432a0c `mov    BYTE PTR ds:0xd8c49c,bl`；InitSceOpcodeTable_004329b0.json:14 `byte_D8C49C[0] = 4;` | array/index read/write | globals.cpp:1463 |
| 5 | `0x00D8C4BC` | `byte_D8C4BC` | `byte_D8C4BC` | char | unsigned char | 0x00432a44 `mov    ds:0xd8c4bc,al`；InitSceOpcodeTable_004329b0.json:21 `byte_D8C4BC[0] = 1;` | array/index read/write | globals.cpp:1468 |
| 6 | `0x00D8C4CC` | `byte_D8C4CC` | `byte_D8C4CC` | char | unsigned char | 0x00432a59 `mov    ds:0xd8c4cc,al`；InitSceOpcodeTable_004329b0.json:24 `byte_D8C4CC = 1;` | direct read/write | globals.cpp:1471 |
| 7 | `0x00D8C4CD` | `byte_D8C4CD` | `byte_D8C4CD` | char | unsigned char | 0x00432a5e `mov    ds:0xd8c4cd,al`；InitSceOpcodeTable_004329b0.json:25 `byte_D8C4CD[0] = 1;` | array/index read/write | globals.cpp:1472 |
| 8 | `0x00D8C4DC` | `byte_D8C4DC` | `byte_D8C4DC` | char | unsigned char | 0x00432a74 `mov    ds:0xd8c4dc,al`；InitSceOpcodeTable_004329b0.json:28 `byte_D8C4DC = 1;` | direct read/write | globals.cpp:1475 |
| 9 | `0x00D8C4DD` | `byte_D8C4DD` | `byte_D8C4DD` | char | unsigned char | 0x00432a79 `mov    ds:0xd8c4dd,al`；InitSceOpcodeTable_004329b0.json:29 `byte_D8C4DD[0] = 1;` | array/index read/write | globals.cpp:1476 |
| 10 | `0x00D8C4EC` | `byte_D8C4EC` | `byte_D8C4EC` | char | unsigned char | 0x00432a8f `mov    ds:0xd8c4ec,al`；InitSceOpcodeTable_004329b0.json:32 `byte_D8C4EC = 1;` | direct read/write | globals.cpp:1479 |
| 11 | `0x00D8C4ED` | `byte_D8C4ED` | `byte_D8C4ED` | char | unsigned char | 0x00432a94 `mov    ds:0xd8c4ed,al`；InitSceOpcodeTable_004329b0.json:33 `byte_D8C4ED[0] = 1;` | array/index read/write | globals.cpp:1480 |
| 12 | `0x00D8C4FC` | `byte_D8C4FC` | `byte_D8C4FC` | char | unsigned char | 0x00432aaa `mov    ds:0xd8c4fc,al`；InitSceOpcodeTable_004329b0.json:36 `byte_D8C4FC = 1;` | direct read/write | globals.cpp:1483 |
| 13 | `0x00D8C4FD` | `byte_D8C4FD` | `byte_D8C4FD` | char | unsigned char | 0x00432aaf `mov    ds:0xd8c4fd,al`；InitSceOpcodeTable_004329b0.json:37 `byte_D8C4FD[0] = 1;` | array/index read/write | globals.cpp:1484 |
| 14 | `0x00D8C50C` | `byte_D8C50C` | `byte_D8C50C` | char | unsigned char | 0x00432ac5 `mov    ds:0xd8c50c,al`；InitSceOpcodeTable_004329b0.json:40 `byte_D8C50C = 1;` | direct read/write | globals.cpp:1487 |
| 15 | `0x00D8C50D` | `byte_D8C50D` | `byte_D8C50D` | char | unsigned char | 0x00432aca `mov    ds:0xd8c50d,al`；InitSceOpcodeTable_004329b0.json:41 `byte_D8C50D[0] = 1;` | array/index read/write | globals.cpp:1488 |
| 16 | `0x00D8C51C` | `byte_D8C51C` | `byte_D8C51C` | char | unsigned char | 0x00432ae0 `mov    ds:0xd8c51c,al`；InitSceOpcodeTable_004329b0.json:44 `byte_D8C51C = 1;` | direct read/write | globals.cpp:1491 |
| 17 | `0x00D8C51D` | `byte_D8C51D` | `byte_D8C51D` | char | unsigned char | 0x00432ae5 `mov    ds:0xd8c51d,al`；InitSceOpcodeTable_004329b0.json:45 `byte_D8C51D[0] = 1;` | array/index read/write | globals.cpp:1492 |
| 18 | `0x00D8C52C` | `byte_D8C52C` | `byte_D8C52C` | char | unsigned char | 0x00432afb `mov    BYTE PTR ds:0xd8c52c,bl`；InitSceOpcodeTable_004329b0.json:48 `byte_D8C52C[0] = 4;` | array/index read/write | globals.cpp:1495 |
| 19 | `0x00D8C53C` | `byte_D8C53C` | `byte_D8C53C` | char | unsigned char | 0x00432b11 `mov    ds:0xd8c53c,al`；InitSceOpcodeTable_004329b0.json:51 `byte_D8C53C = 1;` | direct read/write | globals.cpp:1498 |
| 20 | `0x00D8C53D` | `byte_D8C53D` | `byte_D8C53D` | char | unsigned char | 0x00432b16 `mov    ds:0xd8c53d,al`；InitSceOpcodeTable_004329b0.json:52 `byte_D8C53D[0] = 1;` | array/index read/write | globals.cpp:1499 |
| 21 | `0x00D8C54C` | `byte_D8C54C` | `byte_D8C54C` | char | unsigned char | 0x00432b2c `mov    ds:0xd8c54c,al`；InitSceOpcodeTable_004329b0.json:55 `byte_D8C54C = 1;` | direct read/write | globals.cpp:1502 |
| 22 | `0x00D8C54D` | `byte_D8C54D` | `byte_D8C54D` | char | unsigned char | 0x00432b31 `mov    ds:0xd8c54d,al`；InitSceOpcodeTable_004329b0.json:56 `byte_D8C54D[0] = 1;` | array/index read/write | globals.cpp:1503 |
| 23 | `0x00D8C55C` | `byte_D8C55C` | `byte_D8C55C` | char | unsigned char | 0x00432b47 `mov    ds:0xd8c55c,al`；InitSceOpcodeTable_004329b0.json:59 `byte_D8C55C = 1;` | direct read/write | globals.cpp:1506 |
| 24 | `0x00D8C55D` | `byte_D8C55D` | `byte_D8C55D` | char | unsigned char | 0x00432b4c `mov    ds:0xd8c55d,al`；InitSceOpcodeTable_004329b0.json:60 `byte_D8C55D[0] = 1;` | array/index read/write | globals.cpp:1507 |
| 25 | `0x00D8C56C` | `byte_D8C56C` | `byte_D8C56C` | char | unsigned char | 0x00432b62 `mov    ds:0xd8c56c,al`；InitSceOpcodeTable_004329b0.json:63 `byte_D8C56C[0] = 1;` | array/index read/write | globals.cpp:1510 |
| 26 | `0x00D8C57C` | `byte_D8C57C` | `byte_D8C57C` | char | unsigned char | 0x00432b77 `mov    ds:0xd8c57c,al`；InitSceOpcodeTable_004329b0.json:66 `byte_D8C57C = 1;` | direct read/write | globals.cpp:1513 |
| 27 | `0x00D8C57D` | `byte_D8C57D` | `byte_D8C57D` | char | unsigned char | 0x00432b7c `mov    ds:0xd8c57d,al`；InitSceOpcodeTable_004329b0.json:67 `byte_D8C57D[0] = 1;` | array/index read/write | globals.cpp:1514 |
| 28 | `0x00D8C59C` | `byte_D8C59C` | `byte_D8C59C` | char | unsigned char | 0x00432b92 `mov    ds:0xd8c59c,al`；InitSceOpcodeTable_004329b0.json:70 `byte_D8C59C = 1;` | direct read/write | globals.cpp:1519 |
| 29 | `0x00D8C59D` | `byte_D8C59D` | `byte_D8C59D` | char | unsigned char | 0x00432b97 `mov    ds:0xd8c59d,al`；InitSceOpcodeTable_004329b0.json:71 `byte_D8C59D = 1;` | direct read/write | globals.cpp:1520 |
| 30 | `0x00D8C59E` | `byte_D8C59E` | `byte_D8C59E` | char | unsigned char | 0x00432b9c `mov    ds:0xd8c59e,al`；InitSceOpcodeTable_004329b0.json:72 `byte_D8C59E[0] = 1;` | array/index read/write | globals.cpp:1521 |
| 31 | `0x00D8C5AC` | `byte_D8C5AC` | `byte_D8C5AC` | char | unsigned char | 0x00432bb2 `mov    ds:0xd8c5ac,al`；InitSceOpcodeTable_004329b0.json:75 `byte_D8C5AC = 1;` | direct read/write | globals.cpp:1524 |
| 32 | `0x00D8C5AD` | `byte_D8C5AD` | `byte_D8C5AD` | char | unsigned char | 0x00432bb7 `mov    ds:0xd8c5ad,al`；InitSceOpcodeTable_004329b0.json:76 `byte_D8C5AD = 1;` | direct read/write | globals.cpp:1525 |
| 33 | `0x00D8C5AE` | `byte_D8C5AE` | `byte_D8C5AE` | char | unsigned char | 0x00432bbc `mov    ds:0xd8c5ae,al`；InitSceOpcodeTable_004329b0.json:77 `byte_D8C5AE = 1;` | direct read/write | globals.cpp:1526 |
| 34 | `0x00D8C5AF` | `byte_D8C5AF` | `byte_D8C5AF` | char | unsigned char | 0x00432bc1 `mov    ds:0xd8c5af,al`；InitSceOpcodeTable_004329b0.json:78 `byte_D8C5AF[0] = 1;` | array/index read/write | globals.cpp:1527 |
| 35 | `0x00D8C5BC` | `byte_D8C5BC` | `byte_D8C5BC` | char | unsigned char | 0x00432bfc `mov    ds:0xd8c5bc,al`；InitSceOpcodeTable_004329b0.json:87 `byte_D8C5BC = 1;` | direct read/write | globals.cpp:1530 |
| 36 | `0x00D8C5BD` | `byte_D8C5BD` | `byte_D8C5BD` | char | unsigned char | 0x00432c01 `mov    ds:0xd8c5bd,al`；InitSceOpcodeTable_004329b0.json:88 `byte_D8C5BD = 1;` | direct read/write | globals.cpp:1531 |
| 37 | `0x00D8C5BE` | `byte_D8C5BE` | `byte_D8C5BE` | char | unsigned char | 0x00432c06 `mov    ds:0xd8c5be,al`；InitSceOpcodeTable_004329b0.json:89 `byte_D8C5BE[0] = 1;` | array/index read/write | globals.cpp:1532 |
| 38 | `0x00D8C5CC` | `byte_D8C5CC` | `byte_D8C5CC` | char | unsigned char | 0x00432c1c `mov    ds:0xd8c5cc,al`；InitSceOpcodeTable_004329b0.json:92 `byte_D8C5CC = 1;` | direct read/write | globals.cpp:1535 |
| 39 | `0x00D8C5CD` | `byte_D8C5CD` | `byte_D8C5CD` | char | unsigned char | 0x00432c21 `mov    BYTE PTR ds:0xd8c5cd,dl`；InitSceOpcodeTable_004329b0.json:93 `byte_D8C5CD = 3;` | direct read/write | globals.cpp:1536 |
| 40 | `0x00D8C5CE` | `byte_D8C5CE` | `byte_D8C5CE` | char | unsigned char | 0x00432c27 `mov    ds:0xd8c5ce,al`；InitSceOpcodeTable_004329b0.json:94 `byte_D8C5CE[0] = 1;` | array/index read/write | globals.cpp:1537 |
| 41 | `0x00D8C5DC` | `byte_D8C5DC` | `byte_D8C5DC` | char | unsigned char | 0x00432c52 `mov    ds:0xd8c5dc,al`；InitSceOpcodeTable_004329b0.json:100 `byte_D8C5DC = 1;` | direct read/write | globals.cpp:1540 |
| 42 | `0x00D8C5DD` | `byte_D8C5DD` | `byte_D8C5DD` | char | unsigned char | 0x00432c57 `mov    ds:0xd8c5dd,al`；InitSceOpcodeTable_004329b0.json:101 `byte_D8C5DD[0] = 1;` | array/index read/write | globals.cpp:1541 |
| 43 | `0x00D8C5EC` | `byte_D8C5EC` | `byte_D8C5EC` | char | unsigned char | 0x00432c6d `mov    ds:0xd8c5ec,al`；InitSceOpcodeTable_004329b0.json:104 `byte_D8C5EC = 1;` | direct read/write | globals.cpp:1544 |
| 44 | `0x00D8C5ED` | `byte_D8C5ED` | `byte_D8C5ED` | char | unsigned char | 0x00432c72 `mov    ds:0xd8c5ed,al`；InitSceOpcodeTable_004329b0.json:105 `byte_D8C5ED[0] = 1;` | array/index read/write | globals.cpp:1545 |
| 45 | `0x00D8C61C` | `byte_D8C61C` | `byte_D8C61C` | char | unsigned char | 0x00432caa `mov    ds:0xd8c61c,al`；InitSceOpcodeTable_004329b0.json:112 `byte_D8C61C[0] = 1;` | array/index read/write | globals.cpp:1552 |
| 46 | `0x00D8C62C` | `byte_D8C62C` | `byte_D8C62C` | char | unsigned char | 0x00432cbf `mov    ds:0xd8c62c,al`；InitSceOpcodeTable_004329b0.json:115 `byte_D8C62C = 1;` | direct read/write | globals.cpp:1555 |
| 47 | `0x00D8C62D` | `byte_D8C62D` | `byte_D8C62D` | char | unsigned char | 0x00432cc4 `mov    ds:0xd8c62d,al`；InitSceOpcodeTable_004329b0.json:116 `byte_D8C62D[0] = 1;` | array/index read/write | globals.cpp:1556 |
| 48 | `0x00D8C63C` | `byte_D8C63C` | `byte_D8C63C` | char | unsigned char | 0x00432cda `mov    ds:0xd8c63c,al`；InitSceOpcodeTable_004329b0.json:119 `byte_D8C63C = 1;` | direct read/write | globals.cpp:1559 |
| 49 | `0x00D8C63D` | `byte_D8C63D` | `byte_D8C63D` | char | unsigned char | 0x00432cdf `mov    ds:0xd8c63d,al`；InitSceOpcodeTable_004329b0.json:120 `byte_D8C63D[0] = 1;` | array/index read/write | globals.cpp:1560 |
| 50 | `0x00D8C64C` | `byte_D8C64C` | `byte_D8C64C` | char | unsigned char | 0x00432e58 `mov    ds:0xd8c64c,al`；InitSceOpcodeTable_004329b0.json:174 `byte_D8C64C[0] = 1;` | array/index read/write | globals.cpp:1563 |
| 51 | `0x00D8C65C` | `byte_D8C65C` | `byte_D8C65C` | char | unsigned char | 0x00432e6d `mov    BYTE PTR ds:0xd8c65c,cl`；InitSceOpcodeTable_004329b0.json:177 `byte_D8C65C = 2;` | direct read/write | globals.cpp:1566 |
| 52 | `0x00D8C65D` | `byte_D8C65D` | `byte_D8C65D` | char | unsigned char | 0x00432e73 `mov    BYTE PTR ds:0xd8c65d,cl`；InitSceOpcodeTable_004329b0.json:178 `byte_D8C65D = 2;` | direct read/write | globals.cpp:1567 |
| 53 | `0x00D8C65E` | `byte_D8C65E` | `byte_D8C65E` | char | unsigned char | 0x00432e79 `mov    BYTE PTR ds:0xd8c65e,cl`；InitSceOpcodeTable_004329b0.json:179 `byte_D8C65E[0] = 2;` | array/index read/write | globals.cpp:1568 |
| 54 | `0x00D8C66C` | `byte_D8C66C` | `byte_D8C66C` | char | unsigned char | 0x00432e90 `mov    BYTE PTR ds:0xd8c66c,cl`；InitSceOpcodeTable_004329b0.json:182 `byte_D8C66C = 2;` | direct read/write | globals.cpp:1571 |
| 55 | `0x00D8C66D` | `byte_D8C66D` | `byte_D8C66D` | char | unsigned char | 0x00432e96 `mov    BYTE PTR ds:0xd8c66d,cl`；InitSceOpcodeTable_004329b0.json:183 `byte_D8C66D = 2;` | direct read/write | globals.cpp:1572 |
| 56 | `0x00D8C66E` | `byte_D8C66E` | `byte_D8C66E` | char | unsigned char | 0x00432e9c `mov    ds:0xd8c66e,al`；InitSceOpcodeTable_004329b0.json:184 `byte_D8C66E[0] = 1;` | array/index read/write | globals.cpp:1573 |
| 57 | `0x00D8C67C` | `byte_D8C67C` | `byte_D8C67C` | char | unsigned char | 0x00432eb2 `mov    BYTE PTR ds:0xd8c67c,cl`；InitSceOpcodeTable_004329b0.json:187 `byte_D8C67C = 2;` | direct read/write | globals.cpp:1576 |
| 58 | `0x00D8C67D` | `byte_D8C67D` | `byte_D8C67D` | char | unsigned char | 0x00432eb8 `mov    BYTE PTR ds:0xd8c67d,cl`；InitSceOpcodeTable_004329b0.json:188 `byte_D8C67D = 2;` | direct read/write | globals.cpp:1577 |
| 59 | `0x00D8C67E` | `byte_D8C67E` | `byte_D8C67E` | char | unsigned char | 0x00432ebe `mov    BYTE PTR ds:0xd8c67e,cl`；InitSceOpcodeTable_004329b0.json:189 `byte_D8C67E = 2;` | direct read/write | globals.cpp:1578 |
| 60 | `0x00D8C67F` | `byte_D8C67F` | `byte_D8C67F` | char | unsigned char | 0x00432ec4 `mov    ds:0xd8c67f,al`；InitSceOpcodeTable_004329b0.json:190 `byte_D8C67F[0] = 1;` | array/index read/write | globals.cpp:1579 |
| 61 | `0x00D8C68C` | `byte_D8C68C` | `byte_D8C68C` | char | unsigned char | 0x00432eda `mov    BYTE PTR ds:0xd8c68c,cl`；InitSceOpcodeTable_004329b0.json:193 `byte_D8C68C = 2;` | direct read/write | globals.cpp:1582 |
| 62 | `0x00D8C68D` | `byte_D8C68D` | `byte_D8C68D` | char | unsigned char | 0x00432ee0 `mov    BYTE PTR ds:0xd8c68d,cl`；InitSceOpcodeTable_004329b0.json:194 `byte_D8C68D = 2;` | direct read/write | globals.cpp:1583 |
| 63 | `0x00D8C68E` | `byte_D8C68E` | `byte_D8C68E` | char | unsigned char | 0x00432ee6 `mov    BYTE PTR ds:0xd8c68e,cl`；InitSceOpcodeTable_004329b0.json:195 `byte_D8C68E = 2;` | direct read/write | globals.cpp:1584 |
| 64 | `0x00D8C68F` | `byte_D8C68F` | `byte_D8C68F` | char | unsigned char | 0x00432eec `mov    BYTE PTR ds:0xd8c68f,cl`；InitSceOpcodeTable_004329b0.json:196 `byte_D8C68F = 2;` | direct read/write | globals.cpp:1585 |
| 65 | `0x00D8C690` | `byte_D8C690` | `byte_D8C690` | char | unsigned char | 0x00432ef2 `mov    ds:0xd8c690,al`；InitSceOpcodeTable_004329b0.json:197 `byte_D8C690[0] = 1;` | array/index read/write | globals.cpp:1586 |
| 66 | `0x00D8C69C` | `byte_D8C69C` | `byte_D8C69C` | char | unsigned char | 0x00432f0a `mov    BYTE PTR ds:0xd8c69c,cl`；InitSceOpcodeTable_004329b0.json:200 `byte_D8C69C = 2;` | direct read/write | globals.cpp:1589 |
| 67 | `0x00D8C69D` | `byte_D8C69D` | `byte_D8C69D` | char | unsigned char | 0x00432f10 `mov    BYTE PTR ds:0xd8c69d,cl`；InitSceOpcodeTable_004329b0.json:201 `byte_D8C69D = 2;` | direct read/write | globals.cpp:1590 |
| 68 | `0x00D8C69E` | `byte_D8C69E` | `byte_D8C69E` | char | unsigned char | 0x00432f16 `mov    BYTE PTR ds:0xd8c69e,cl`；InitSceOpcodeTable_004329b0.json:202 `byte_D8C69E = 2;` | direct read/write | globals.cpp:1591 |
| 69 | `0x00D8C69F` | `byte_D8C69F` | `byte_D8C69F` | char | unsigned char | 0x00432f1c `mov    ds:0xd8c69f,al`；InitSceOpcodeTable_004329b0.json:203 `byte_D8C69F[0] = 1;` | array/index read/write | globals.cpp:1592 |
| 70 | `0x00D8C6AC` | `byte_D8C6AC` | `byte_D8C6AC` | char | unsigned char | 0x00432f32 `mov    BYTE PTR ds:0xd8c6ac,cl`；InitSceOpcodeTable_004329b0.json:206 `byte_D8C6AC = 2;` | direct read/write | globals.cpp:1595 |
| 71 | `0x00D8C6AD` | `byte_D8C6AD` | `byte_D8C6AD` | char | unsigned char | 0x00432f38 `mov    BYTE PTR ds:0xd8c6ad,cl`；InitSceOpcodeTable_004329b0.json:207 `byte_D8C6AD = 2;` | direct read/write | globals.cpp:1596 |
| 72 | `0x00D8C6AE` | `byte_D8C6AE` | `byte_D8C6AE` | char | unsigned char | 0x00432f3e `mov    BYTE PTR ds:0xd8c6ae,cl`；InitSceOpcodeTable_004329b0.json:208 `byte_D8C6AE = 2;` | direct read/write | globals.cpp:1597 |
| 73 | `0x00D8C6AF` | `byte_D8C6AF` | `byte_D8C6AF` | char | unsigned char | 0x00432f44 `mov    BYTE PTR ds:0xd8c6af,cl`；InitSceOpcodeTable_004329b0.json:209 `byte_D8C6AF = 2;` | direct read/write | globals.cpp:1598 |
| 74 | `0x00D8C6B0` | `byte_D8C6B0` | `byte_D8C6B0` | char | unsigned char | 0x00432f4a `mov    BYTE PTR ds:0xd8c6b0,cl`；InitSceOpcodeTable_004329b0.json:210 `byte_D8C6B0 = 2;` | direct read/write | globals.cpp:1599 |
| 75 | `0x00D8C6B1` | `byte_D8C6B1` | `byte_D8C6B1` | char | unsigned char | 0x00432f50 `mov    BYTE PTR ds:0xd8c6b1,cl`；InitSceOpcodeTable_004329b0.json:211 `byte_D8C6B1[0] = 2;` | array/index read/write | globals.cpp:1600 |
| 76 | `0x00D8C6BC` | `byte_D8C6BC` | `byte_D8C6BC` | char | unsigned char | 0x00432fa4 `mov    ds:0xd8c6bc,al`；InitSceOpcodeTable_004329b0.json:223 `byte_D8C6BC[0] = 1;` | array/index read/write | globals.cpp:1603 |
| 77 | `0x00D8C6EC` | `byte_D8C6EC` | `byte_D8C6EC` | char | unsigned char | 0x00433005 `mov    ds:0xd8c6ec,al`；InitSceOpcodeTable_004329b0.json:236 `byte_D8C6EC = 1;` | direct read/write | globals.cpp:1610 |
| 78 | `0x00D8C6ED` | `byte_D8C6ED` | `byte_D8C6ED` | char | unsigned char | 0x0043300a `mov    ds:0xd8c6ed,al`；InitSceOpcodeTable_004329b0.json:237 `byte_D8C6ED = 1;` | direct read/write | globals.cpp:1611 |
| 79 | `0x00D8C6EE` | `byte_D8C6EE` | `byte_D8C6EE` | char | unsigned char | 0x0043300f `mov    ds:0xd8c6ee,al`；InitSceOpcodeTable_004329b0.json:238 `byte_D8C6EE[0] = 1;` | array/index read/write | globals.cpp:1612 |
| 80 | `0x00D8C6FC` | `byte_D8C6FC` | `byte_D8C6FC` | char | unsigned char | 0x00433025 `mov    ds:0xd8c6fc,al`；InitSceOpcodeTable_004329b0.json:241 `byte_D8C6FC = 1;` | direct read/write | globals.cpp:1615 |
| 81 | `0x00D8C6FD` | `byte_D8C6FD` | `byte_D8C6FD` | char | unsigned char | 0x0043302a `mov    ds:0xd8c6fd,al`；InitSceOpcodeTable_004329b0.json:242 `byte_D8C6FD = 1;` | direct read/write | globals.cpp:1616 |
| 82 | `0x00D8C6FE` | `byte_D8C6FE` | `byte_D8C6FE` | char | unsigned char | 0x0043302f `mov    ds:0xd8c6fe,al`；InitSceOpcodeTable_004329b0.json:243 `byte_D8C6FE[0] = 1;` | array/index read/write | globals.cpp:1617 |
| 83 | `0x00D8C70C` | `byte_D8C70C` | `byte_D8C70C` | char | unsigned char | 0x00433045 `mov    ds:0xd8c70c,al`；InitSceOpcodeTable_004329b0.json:246 `byte_D8C70C[0] = 1;` | array/index read/write | globals.cpp:1620 |
| 84 | `0x00D8C71C` | `byte_D8C71C` | `byte_D8C71C` | char | unsigned char | 0x0043305a `mov    ds:0xd8c71c,al`；InitSceOpcodeTable_004329b0.json:249 `byte_D8C71C = 1;` | direct read/write | globals.cpp:1623 |
| 85 | `0x00D8C71D` | `byte_D8C71D` | `byte_D8C71D` | char | unsigned char | 0x0043305f `mov    ds:0xd8c71d,al`；InitSceOpcodeTable_004329b0.json:250 `byte_D8C71D[0] = 1;` | array/index read/write | globals.cpp:1624 |
| 86 | `0x00D8C72C` | `byte_D8C72C` | `byte_D8C72C` | char | unsigned char | 0x00433075 `mov    ds:0xd8c72c,al`；InitSceOpcodeTable_004329b0.json:253 `byte_D8C72C = 1;` | direct read/write | globals.cpp:1627 |
| 87 | `0x00D8C72D` | `byte_D8C72D` | `byte_D8C72D` | char | unsigned char | 0x0043307a `mov    ds:0xd8c72d,al`；InitSceOpcodeTable_004329b0.json:254 `byte_D8C72D[0] = 1;` | array/index read/write | globals.cpp:1628 |
| 88 | `0x00D8C73C` | `byte_D8C73C` | `byte_D8C73C` | char | unsigned char | 0x00433090 `mov    ds:0xd8c73c,al`；InitSceOpcodeTable_004329b0.json:257 `byte_D8C73C = 1;` | direct read/write | globals.cpp:1631 |
| 89 | `0x00D8C73D` | `byte_D8C73D` | `byte_D8C73D` | char | unsigned char | 0x00433095 `mov    ds:0xd8c73d,al`；InitSceOpcodeTable_004329b0.json:258 `byte_D8C73D = 1;` | direct read/write | globals.cpp:1632 |
| 90 | `0x00D8C73E` | `byte_D8C73E` | `byte_D8C73E` | char | unsigned char | 0x0043309a `mov    ds:0xd8c73e,al`；InitSceOpcodeTable_004329b0.json:259 `byte_D8C73E[0] = 1;` | array/index read/write | globals.cpp:1633 |
| 91 | `0x00D8C74C` | `byte_D8C74C` | `byte_D8C74C` | char | unsigned char | 0x004330b0 `mov    ds:0xd8c74c,al`；InitSceOpcodeTable_004329b0.json:262 `byte_D8C74C = 1;` | direct read/write | globals.cpp:1636 |
| 92 | `0x00D8C74D` | `byte_D8C74D` | `byte_D8C74D` | char | unsigned char | 0x004330b5 `mov    ds:0xd8c74d,al`；InitSceOpcodeTable_004329b0.json:263 `byte_D8C74D[0] = 1;` | array/index read/write | globals.cpp:1637 |
| 93 | `0x00D8C75C` | `byte_D8C75C` | `byte_D8C75C` | char | unsigned char | 0x004330cb `mov    ds:0xd8c75c,al`；InitSceOpcodeTable_004329b0.json:266 `byte_D8C75C[0] = 1;` | array/index read/write | globals.cpp:1640 |
| 94 | `0x00D8C76C` | `byte_D8C76C` | `byte_D8C76C` | char | unsigned char | 0x004330e0 `mov    ds:0xd8c76c,al`；InitSceOpcodeTable_004329b0.json:269 `byte_D8C76C[0] = 1;` | array/index read/write | globals.cpp:1643 |
| 95 | `0x00D8C77C` | `byte_D8C77C` | `byte_D8C77C` | char | unsigned char | 0x004330f5 `mov    ds:0xd8c77c,al`；InitSceOpcodeTable_004329b0.json:272 `byte_D8C77C[0] = 1;` | array/index read/write | globals.cpp:1646 |
| 96 | `0x00D8C78C` | `byte_D8C78C` | `byte_D8C78C` | char | unsigned char | 0x0043310a `mov    ds:0xd8c78c,al`；InitSceOpcodeTable_004329b0.json:275 `byte_D8C78C = 1;` | direct read/write | globals.cpp:1649 |
| 97 | `0x00D8C78D` | `byte_D8C78D` | `byte_D8C78D` | char | unsigned char | 0x0043310f `mov    ds:0xd8c78d,al`；InitSceOpcodeTable_004329b0.json:276 `byte_D8C78D[0] = 1;` | array/index read/write | globals.cpp:1650 |
| 98 | `0x00D8C79C` | `byte_D8C79C` | `byte_D8C79C` | char | unsigned char | 0x00433125 `mov    ds:0xd8c79c,al`；InitSceOpcodeTable_004329b0.json:279 `byte_D8C79C = 1;` | direct read/write | globals.cpp:1653 |
| 99 | `0x00D8C79D` | `byte_D8C79D` | `byte_D8C79D` | char | unsigned char | 0x0043312a `mov    ds:0xd8c79d,al`；InitSceOpcodeTable_004329b0.json:280 `byte_D8C79D[0] = 1;` | array/index read/write | globals.cpp:1654 |
| 100 | `0x00D8C7AC` | `byte_D8C7AC` | `byte_D8C7AC` | char | unsigned char | 0x00433140 `mov    ds:0xd8c7ac,al`；InitSceOpcodeTable_004329b0.json:283 `byte_D8C7AC[0] = 1;` | array/index read/write | globals.cpp:1657 |

## 2. 结论

- 类型落地 **100/100**；新语义名 **0/100**（无 owner/语义证据，按命名铁律保留原名，不编造）。
- 剩余：**卡面 428 条**（卡面 528−100）/ **当前树 416 条**（516−100）。当前 416 = `#668` 388（variable 166 / string 25 / table_base_ref 4 / unverifiable 193）+ 28 条 `regex_excluded_7hex`；卡面 428 另含 12 条已并发改名的 byte_/unk_（现名已不是伪名）。
- 待办：这 100 条里 99 条是 `char→unsigned char`、1 条 `int→unsigned char`；均按访问指令的 `BYTE/al` 定，未做 owner 建模。

## 3. 复跑

```bash
python3 /tmp/gen674.py  # 幂等重放本表
python3 pipeline/check_annotations.py --no-write
```

## 4. 验证（2026-12-11T12:58+08:00）

- `python3 pipeline/cli.py check`：`0 new errors, 8 warnings — PASS`。
- `tools/run_apply_export_idalib.py`：RC=0，export 3582 函数；`asm/pal3/ida_structs.json` 已刷新。
- `pipeline/cli.py codegen all`：S2 `231 total / 231 ok / 0 fail`；codegen 自身 RC=1 是回归门比旧 baseline 报 `s1:_ns_udts.h 18→27` + `CPKTableU.h` vanished（旧基线陈旧），不是编译错误；`compile_regression` 的“+71 files”同因。
- `pal3/src/globals.cpp` 已生成对应类型，抽查：`447:unsigned __int8 byte_5B1A26`、`1457:unsigned __int8 byte_D8C47C`、`1460:unsigned __int8 byte_D8C48C`（`pal3/src` 是生成树，不在本卡 writeScope，未手改源码）。
- 本卡未跑 `match`；字节匹配/函数级回归留给后续卡，避免把 100 个全局类型变化误报为本卡的新匹配。
- 行号来自 12:58 本卡 codegen 窗口（`globals.cpp` 由 name 排序生成）；13:06 起共享树连续有他人 codegen，行号可能整体漂移，复验请按名 grep，不按固定行号。
