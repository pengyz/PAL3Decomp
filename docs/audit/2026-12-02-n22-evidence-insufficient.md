# N22「证据不足」6 条补证（#289）

> 只读：未写 `data/annotations/`、未跑 pipeline。数据源：`_disasm_cache.txt`（指令与行号）、`original/PAL3.exe`（.rdata dword 引用）。

## Camera：`0x0041bfc0` → `0x0041c090`

删除式体（12 条）：
```
35956: push   esi
35957: mov    esi,ecx
35958: call   0x41c090
35959: test   BYTE PTR [esp+0x8],0x1
35960: je     0x41bfd8
35961: push   esi
35962: call   0x541d10
35963: add    esp,0x4
35964: mov    eax,esi
35965: pop    esi
35966: ret    0x4
35967: nop
```
目标体（前 4 条）：
```
36045: push   esi
36046: mov    esi,ecx
36047: mov    DWORD PTR [esi],0x56aa84
36048: mov    eax,DWORD PTR [esi+0x1bc]
```
0x0041C090 的调用者：0x41bfc3（本删除式）、0x5040ba；删除式在 .rdata 0x56aa84 有一处 dword 引用（vtable 槽）

## CameraCtrl：`0x0041cba0` → `0x0041cbc0`

删除式体（12 条）：
```
36864: push   esi
36865: mov    esi,ecx
36866: call   0x41cbc0
36867: test   BYTE PTR [esp+0x8],0x1
36868: je     0x41cbb8
36869: push   esi
36870: call   0x541d10
36871: add    esp,0x4
36872: mov    eax,esi
36873: pop    esi
36874: ret    0x4
36875: nop
```
目标体（前 4 条）：
```
36877: mov    DWORD PTR [ecx],0x56a9c0
36878: ret
36879: nop
36880: nop
```
0x41cbc0 仅被 0x41cba3（本删除式）调用；目标体只有 mov [ecx],0x56a9c0; ret，写的是基类 vptr；删除式在 .rdata 0x56aa90 与 0x56f4f0 各有一处引用

## PalScript：`0x00431760` → `0x00430500`

删除式体（12 条）：
```
64522: push   esi
64523: mov    esi,ecx
64524: call   0x430500
64525: test   BYTE PTR [esp+0x8],0x1
64526: je     0x431778
64527: push   esi
64528: call   0x541d10
64529: add    esp,0x4
64530: mov    eax,esi
64531: pop    esi
64532: ret    0x4
64533: nop
```
目标体（前 4 条）：
```
62682: push   ebx
62683: push   esi
62684: mov    esi,ecx
62685: xor    ebx,ebx
```
0x430500 仅被 0x431763 调用（本删除式）；0x431760 被 0x430b91 调用；0x431760 在 .rdata 无 dword 引用

## RenderTarget3：`0x004b6c80` → `0x004b6ca0`

删除式体（12 条）：
```
230376: push   esi
230377: mov    esi,ecx
230378: call   0x4b6ca0
230379: test   BYTE PTR [esp+0x8],0x1
230380: je     0x4b6c98
230381: push   esi
230382: call   0x541d10
230383: add    esp,0x4
230384: mov    eax,esi
230385: pop    esi
230386: ret    0x4
230387: nop
```
目标体（前 4 条）：
```
230389: mov    DWORD PTR [ecx],0x56f36c
230390: ret
230391: nop
230392: nop
```
0x4b6ca0 调用者：0x411dcb、0x4239a4、0x4b6c83（本删除式）；删除式在 .rdata 0x56f374 有一处 dword 引用

## RoleSystem：`0x00420270` → `0x00420290`

删除式体（12 条）：
```
41429: push   esi
41430: mov    esi,ecx
41431: call   0x420290
41432: test   BYTE PTR [esp+0x8],0x1
41433: je     0x420288
41434: push   esi
41435: call   0x541d10
41436: add    esp,0x4
41437: mov    eax,esi
41438: pop    esi
41439: ret    0x4
41440: nop
```
目标体（前 4 条）：
```
41442: mov    DWORD PTR [ecx],0x56aad8
41443: ret
41444: nop
41445: nop
```
0x420290 调用者：0x420273（本删除式）、0x420490；删除式在 .rdata 0x56aae0 有一处 dword 引用

## TextureLib：`0x0053f4d0` → `0x0053f4f0`

删除式体（12 条）：
```
414609: push   esi
414610: mov    esi,ecx
414611: call   0x53f4f0
414612: test   BYTE PTR [esp+0x8],0x1
414613: je     0x53f4e8
414614: push   esi
414615: call   0x541d10
414616: add    esp,0x4
414617: mov    eax,esi
414618: pop    esi
414619: ret    0x4
414620: nop
```
目标体（前 4 条）：
```
414622: mov    DWORD PTR [ecx],0x570a58
414623: ret
414624: nop
414625: nop
```
0x53f4f0 调用者：0x53f4d3（本删除式）、0x53f608；删除式在 .rdata 0x570a5c 有一处 dword 引用


## 结论表（6/6）

| 类 | 删除式 | 完全形目标 | 结论 |
|---|---|---|---|
| Camera | `0x0041bfc0` | `0x0041c090` | 可落地：product_of=`0x0041c090`（目标体写本类 vptr `0x56aa84` 并清理 `+0x1bc`） |
| CameraCtrl | `0x0041cba0` | `0x0041cbc0`（仅写基类 vptr） | 确认无对端：目标体只有 `mov [ecx],0x56a9c0; ret`，是基类空析构共享体；本类完全形不在现役代码中 |
| PalScript | `0x00431760` | `0x00430500` | 可落地：product_of=`0x00430500`（目标体完整清理 `+0x14` 起资源） |
| RenderTarget3 | `0x004b6c80` | `0x004b6ca0` | 可落地：product_of=`0x004b6ca0`（目标体写 vptr `0x56f36c` 后 ret） |
| RoleSystem | `0x00420270` | `0x00420290` | 可落地：product_of=`0x00420290`（目标体写 vptr `0x56aad8` 后 ret） |
| TextureLib | `0x0053f4d0` | `0x0053f4f0` | 可落地：product_of=`0x0053f4f0`（目标体写 vptr `0x570a58` 后 ret） |

## 删除式共同的指令证据

六条删除式体都是同一 MSVC 形态（各 12 条指令、30–31 字节）：
`push esi; mov esi,ecx; call <完全形>; test BYTE PTR [esp+0x8],0x1; je +; push esi; call 0x541d10; add esp,0x4; mov eax,esi; pop esi; ret 0x4`
—— `0x541d10` 即 `operator delete`，`ret 0x4` 证明有一个栈参数（`this` 走 ecx），是 scalar deleting destructor 的 ABI 签名。
