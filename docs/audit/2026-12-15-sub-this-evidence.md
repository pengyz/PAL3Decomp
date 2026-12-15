# 20 个 `sub_` 的 this 证据复判（体内 ECX 读 + 调用点 ECX 设置）

> 任务：#766/#769，承接 #764 的试点 20 条；只读，不改注解、不跑管线。
> 人口：`data/status/sub_unresolved_triage.json` 的 `top20`（`attribution=class_member` 前 20 条）。

## 0 结论

| 判定 | 条数 |
|---|---:|
| `member_evidenced`（体内读 ECX + 调用点设置 ECX） | **15** |
| `free_evidenced`（体内无 ECX + 调用点为 cdecl/不消费 ECX） | **1** |
| `inconclusive`（只有一侧或两侧冲突） | **4** |

- 15 条 `member_evidenced` 中有 4 条**只找到 1 个直接调用点**（#3/#4/#14/#15 等）；卡面“≥2”在这 4 条上做不到，已逐条标注 `call_sites_total` 与 `calls` 实际可用条数，不用第二个点凑数。
- 只有 #17 是 `free_evidenced`：体内从 `[esp+8]/[esp+0xc]` 取参、首 40B 不读 ECX；epilogue 是 `ret` 后由 caller `add esp,0xc` 清栈，call 前 `mov ecx` 是 caller 残留。
- 4 条 `inconclusive`：#5 唯一调用点的 ECX 来自 caller prologue（隔 20B），不满足 call 前 mov；#6 体内不读 ECX、调用点只设 ECX；#9/#16 体内不读 ECX，但 epilogue `ret 0x4`/`ret 0xc` + call 前 `mov ecx` 是 thiscall（this 未使用）。

## 1 判据

- **member_evidenced**：函数首 40B 内读 ECX（`[ecx+..]`、`mov reg,ecx`、`lea reg,[ecx+..]`）且该 ECX 在首次读之前未被覆盖；同时至少一个直接调用点在 `call` 前 `mov ecx, ...` 设置该 this。
- **free_evidenced**：首 40B 不读 ECX，且调用点用 `push` 传参、ECX 不参与该调用的 this 传递。
- **inconclusive**：只有体内或只有调用点一侧，或 call 前同时有 `push` 与 `mov ecx`、两侧不能互证。A=两侧各≥2；B=体内+1 调用点或只一侧；C=两侧都缺。
- **epilogue 判据**：callee `ret imm` 自弹栈 + call 前 `mov ecx` = thiscall（this 可能未使用）；callee `ret` 且 caller `add esp,N` = cdecl；不能只看 `push`。
- **total 定义**：`call_sites_total` 是 cache 扫描到的直接 `call` 点数；`calls` 只存最多 6 条原文（本文列出条数与 JSON 一致），不是 total 的截断声明。

## 2 逐条证据

### 1. `sub_4B6CA0` / `0x4b6ca0` / 当前归属 `RenderTarget3`

```asm
0x004b6ca0  c7 01 6c f3 56 00        mov    DWORD PTR [ecx],0x56f36c
0x004b6ca6  c3                       ret
```

- 调用点（`call_sites_total`=3，`calls` 存 2 条，本文列出 2 条）：
  - `0x411dcb` caller=`Role`；ECX 前置：`411dbb:	8b ce                	mov    ecx,esi`；`411dcb:	e8 d0 4e 0a 00       	call   0x4b6ca0`
  - `0x4239a4` caller=`gbLightObj`；ECX 前置：`423994:	8b ce                	mov    ecx,esi`；`4239a4:	e8 f7 32 09 00       	call   0x4b6ca0`

- **判定：`member_evidenced`（A）** — body [ecx] 立即写 vtable；2 个调用点都在 call 前 mov ecx,esi/ebx

### 2. `sub_4202A0` / `0x4202a0` / 当前归属 `RoleSystem`

```asm
0x004202a0  53                       push   ebx
0x004202a1  56                       push   esi
0x004202a2  8b f1                    mov    esi,ecx
0x004202a4  57                       push   edi
0x004202a5  8b 06                    mov    eax,DWORD PTR [esi]
0x004202a7  ff 10                    call   DWORD PTR [eax]
```

- 调用点（`call_sites_total`=2，`calls` 存 2 条，本文列出 2 条）：
  - `0x4207e1` caller=`RoleSystem`；ECX 前置：`4207de:	8b ce                	mov    ecx,esi`；`4207e1:	e8 ba fa ff ff       	call   0x4202a0`
  - `0x420959` caller=`RoleSystem`；ECX 前置：`42094f:	8b cb                	mov    ecx,ebx`；`420959:	e8 42 f9 ff ff       	call   0x4202a0`

- **判定：`member_evidenced`（A）** — body mov esi,ecx；2 个调用点 mov ecx,esi/ebx

### 3. `sub_4202F0` / `0x4202f0` / 当前归属 `RoleSystem`

```asm
0x004202f0  56                       push   esi
0x004202f1  8b f1                    mov    esi,ecx
0x004202f3  57                       push   edi
0x004202f4  33 ff                    xor    edi,edi
0x004202f6  8b 46 0c                 mov    eax,DWORD PTR [esi+0xc]
0x004202f9  3b c7                    cmp    eax,edi
```

- 调用点（`call_sites_total`=1，`calls` 存 1 条，本文列出 1 条）：
  - `0x4208c3` caller=`RoleSystem`；ECX 前置：`4208a4:	8b 4e 34             	mov    ecx,DWORD PTR [esi+0x34]`；`4208c3:	e8 28 fa ff ff       	call   0x4202f0`

- **判定：`member_evidenced`（B）** — body mov esi,ecx；仅 1 个直接调用点，call 前 mov ecx,[esi+0x34]

### 4. `sub_44F4C0` / `0x44f4c0` / 当前归属 `UIGameFrm`

```asm
0x0044f4c0  53                       push   ebx
0x0044f4c1  55                       push   ebp
0x0044f4c2  56                       push   esi
0x0044f4c3  8b f1                    mov    esi,ecx
0x0044f4c5  57                       push   edi
0x0044f4c6  8a 86 8d 02 00 00        mov    al,BYTE PTR [esi+0x28d]
```

- 调用点（`call_sites_total`=1，`calls` 存 1 条，本文列出 1 条）：
  - `0x40564e` caller=`PAL3`；ECX 前置：`405649:	b9 d0 9f db 00       	mov    ecx,0xdb9fd0`；`40564e:	e8 6d 9e 04 00       	call   0x44f4c0`

- **判定：`member_evidenced`（B）** — body mov esi,ecx；仅 1 个直接调用点，call 前 mov ecx,0xdb9fd0（全局 UIGameFrm）

### 5. `sub_4B7AF0` / `0x4b7af0` / 当前归属 `UI3DModelNode`

```asm
0x004b7af0  53                       push   ebx
0x004b7af1  55                       push   ebp
0x004b7af2  56                       push   esi
0x004b7af3  8b 1d 8c a5 56 00        mov    ebx,DWORD PTR ds:0x56a58c
0x004b7af9  57                       push   edi
0x004b7afa  8b f9                    mov    edi,ecx
```

- 调用点（`call_sites_total`=1，`calls` 存 1 条，本文列出 1 条）：
  - `0x004b753b` caller=`unknown`；ECX 前置：`(inherited; caller prologue 0x4b7527 mov esi,ecx)`；`4b753b:	e8 b0 05 00 00       	call   0x4b7af0`

- **判定：`inconclusive`（B）** — body mov edi,ecx；仅 1 个 call，ECX 来自 caller prologue（0x4b7527 mov esi,ecx，隔20B），不满足 call 前 mov ecx

### 6. `sub_4CE2A0` / `0x4ce2a0` / 当前归属 `CEffMgr`

```asm
0x004ce2a0  81 ec 00 08 00 00        sub    esp,0x800
0x004ce2a6  56                       push   esi
0x004ce2a7  68 00 0d 58 00           push   0x580d00
0x004ce2ac  68 8c 55 5d 00           push   0x5d558c
0x004ce2b1  e8 cb 57 08 00           call   0x553a81
0x004ce2b6  8b f0                    mov    esi,eax
```

- 调用点（`call_sites_total`=1，`calls` 存 1 条，本文列出 1 条）：
  - `0x4e8d4e` caller=`CCBStageCam`；ECX 前置：`4e8d45:	8b 4c 24 68          	mov    ecx,DWORD PTR [esp+0x68]`；`4e8d4e:	e8 4d 55 fe ff       	call   0x4ce2a0`

- **判定：`inconclusive`（B）** — body 首 40B 不读 ECX；唯一 call 前 mov ecx,[esp+0x68]，call 侧设了 ECX 但 callee 不消费，无法判 this

### 7. `sub_4A9870` / `0x4a9870` / 当前归属 `CCBCamControl`

```asm
0x004a9870  83 ec 4c                 sub    esp,0x4c
0x004a9873  8b 44 24 50              mov    eax,DWORD PTR [esp+0x50]
0x004a9877  53                       push   ebx
0x004a9878  55                       push   ebp
0x004a9879  33 ed                    xor    ebp,ebp
0x004a987b  56                       push   esi
```

- 调用点（`call_sites_total`=10，`calls` 存 4 条，本文列出 4 条）：
  - `0x4a9f27` caller=`CCBCamControl`；ECX 前置：`4a9f04:	8d 0c 43             	lea    ecx,[ebx+eax*2]`；`4a9f27:	e8 44 f9 ff ff       	call   0x4a9870`
  - `0x4a9f98` caller=`CCBCamControl`；ECX 前置：`4a9f85:	8b cf                	mov    ecx,edi`；`4a9f98:	e8 d3 f8 ff ff       	call   0x4a9870`
  - `0x4aa01e` caller=`CCBCamControl`；ECX 前置：`4aa00b:	8b cf                	mov    ecx,edi`；`4aa01e:	e8 4d f8 ff ff       	call   0x4a9870`
  - `0x4aa0c0` caller=`CCBCamControl`；ECX 前置：`4aa0ad:	8b cf                	mov    ecx,edi`；`4aa0c0:	e8 ab f7 ff ff       	call   0x4a9870`

- **判定：`member_evidenced`（B）** — body mov esi,ecx；多个 call 前 mov ecx,edi；行内 6 个直接 call

### 8. `sub_4CE5C0` / `0x4ce5c0` / 当前归属 `CCBStageCam`

```asm
0x004ce5c0  56                       push   esi
0x004ce5c1  57                       push   edi
0x004ce5c2  8d b1 2c 09 00 00        lea    esi,[ecx+0x92c]
0x004ce5c8  bf 00 08 00 00           mov    edi,0x800
0x004ce5cd  8a 46 fc                 mov    al,BYTE PTR [esi-0x4]
0x004ce5d0  84 c0                    test   al,al
```

- 调用点（`call_sites_total`=3，`calls` 存 3 条，本文列出 3 条）：
  - `0x4e8d28` caller=`CCBStageCam`；ECX 前置：`4e8d25:	8b 48 2c             	mov    ecx,DWORD PTR [eax+0x2c]`；`4e8d28:	e8 93 58 fe ff       	call   0x4ce5c0`
  - `0x4eb355` caller=`CCBUICtrl`；ECX 前置：`4eb341:	8b 48 2c             	mov    ecx,DWORD PTR [eax+0x2c]`；`4eb355:	e8 66 32 fe ff       	call   0x4ce5c0`
  - `0x569145` caller=`PAL3`；ECX 前置：`569124:	b9 a0 b4 d8 00       	mov    ecx,0xd8b4a0`；`569145:	e8 76 54 f6 ff       	call   0x4ce5c0`

- **判定：`member_evidenced`（B）** — body lea esi,[ecx+0x92c] 直接读 this；3 个 call 前 mov ecx,[eax+0x2c]

### 9. `sub_5044C0` / `0x5044c0` / 当前归属 `CCBStageCam`

```asm
0x005044c0  8b 44 24 04              mov    eax,DWORD PTR [esp+0x4]
0x005044c4  8b 50 08                 mov    edx,DWORD PTR [eax+0x8]
0x005044c7  52                       push   edx
0x005044c8  8b 50 04                 mov    edx,DWORD PTR [eax+0x4]
0x005044cb  52                       push   edx
0x005044cc  8b 10                    mov    edx,DWORD PTR [eax]
```

- 调用点（`call_sites_total`=10，`calls` 存 4 条，本文列出 4 条）：
  - `0x4e6bd7` caller=`CCBStageCam`；ECX 前置：`4e6bc5:	8b cf                	mov    ecx,edi`；`4e6bd7:	e8 e4 d8 01 00       	call   0x5044c0`
  - `0x4e6c60` caller=`CCBStageCam`；ECX 前置：`4e6c4e:	8b cf                	mov    ecx,edi`；`4e6c60:	e8 5b d8 01 00       	call   0x5044c0`
  - `0x504d42` caller=`CCBStage`；ECX 前置：`504d40:	8b cf                	mov    ecx,edi`；`504d42:	e8 79 f7 ff ff       	call   0x5044c0`
  - `0x506938` caller=`None`；ECX 前置：`506931:	8b 8b b4 8f 06 00    	mov    ecx,DWORD PTR [ebx+0x68fb4]`；`506938:	e8 83 db ff ff       	call   0x5044c0`

- **判定：`inconclusive`（B）** — body 从 [esp+4] 取参、无 ECX；但 epilogue ret 0x4 + call 前 mov ecx 属 thiscall，this 未用，两侧冲突

### 10. `sub_511630` / `0x511630` / 当前归属 `CCBUICtrl`

```asm
0x00511630  56                       push   esi
0x00511631  8b f1                    mov    esi,ecx
0x00511633  8b 8e 5c 02 00 00        mov    ecx,DWORD PTR [esi+0x25c]
0x00511639  85 c9                    test   ecx,ecx
0x0051163b  74 10                    je     0x51164d
0x0051163d  8b 01                    mov    eax,DWORD PTR [ecx]
```

- 调用点（`call_sites_total`=3，`calls` 存 2 条，本文列出 2 条）：
  - `0x4e19a1` caller=`CCBUICtrl`；ECX 前置：`4e199f:	8b cf                	mov    ecx,edi`；`4e19a1:	e8 8a fc 02 00       	call   0x511630`
  - `0x5113b6` caller=`CCBStageScene`；ECX 前置：`5113b4:	8b cb                	mov    ecx,ebx`；`5113b6:	e8 75 02 00 00       	call   0x511630`

- **判定：`member_evidenced`（B）** — body mov esi,ecx；2 个 call 前 mov ecx,edi/ebx

### 11. `sub_519BB0` / `0x519bb0` / 当前归属 `UIListBox`

```asm
0x00519bb0  8d 51 50                 lea    edx,[ecx+0x50]
0x00519bb3  33 c0                    xor    eax,eax
0x00519bb5  89 02                    mov    DWORD PTR [edx],eax
0x00519bb7  89 42 04                 mov    DWORD PTR [edx+0x4],eax
0x00519bba  89 42 08                 mov    DWORD PTR [edx+0x8],eax
0x00519bbd  89 41 48                 mov    DWORD PTR [ecx+0x48],eax
```

- 调用点（`call_sites_total`=2，`calls` 存 1 条，本文列出 1 条）：
  - `0x519b22` caller=`UIListBox`；ECX 前置：`519b12:	8b ce                	mov    ecx,esi`；`519b22:	e8 89 00 00 00       	call   0x519bb0`

- **判定：`member_evidenced`（B）** — body lea edx,[ecx+0x50]；仅 1 个 call 前 mov ecx,esi

### 12. `sub_51A400` / `0x51a400` / 当前归属 `CCBUICtrl`

```asm
0x0051a400  8b d1                    mov    edx,ecx
0x0051a402  57                       push   edi
0x0051a403  b9 06 00 00 00           mov    ecx,0x6
0x0051a408  33 c0                    xor    eax,eax
0x0051a40a  8d 7a 4c                 lea    edi,[edx+0x4c]
0x0051a40d  f3 ab                    rep stos DWORD PTR es:[edi],eax
```

- 调用点（`call_sites_total`=2，`calls` 存 1 条，本文列出 1 条）：
  - `0x51a372` caller=`CCBUICtrl`；ECX 前置：`51a362:	8b ce                	mov    ecx,esi`；`51a372:	e8 89 00 00 00       	call   0x51a400`

- **判定：`member_evidenced`（B）** — body mov edx,ecx；仅 1 个 call 前 mov ecx,esi

### 13. `sub_51B6E0` / `0x51b6e0` / 当前归属 `CCBItemWindow`

```asm
0x0051b6e0  8d 51 60                 lea    edx,[ecx+0x60]
0x0051b6e3  33 c0                    xor    eax,eax
0x0051b6e5  83 c1 48                 add    ecx,0x48
0x0051b6e8  89 02                    mov    DWORD PTR [edx],eax
0x0051b6ea  89 42 04                 mov    DWORD PTR [edx+0x4],eax
0x0051b6ed  89 42 08                 mov    DWORD PTR [edx+0x8],eax
```

- 调用点（`call_sites_total`=2，`calls` 存 1 条，本文列出 1 条）：
  - `0x51b652` caller=`CCBItemWindow`；ECX 前置：`51b642:	8b ce                	mov    ecx,esi`；`51b652:	e8 89 00 00 00       	call   0x51b6e0`

- **判定：`member_evidenced`（B）** — body lea edx,[ecx+0x60]；仅 1 个 call 前 mov ecx,esi

### 14. `sub_401070` / `0x401070` / 当前归属 `RoleSystem`

```asm
0x00401070  83 ec 08                 sub    esp,0x8
0x00401073  53                       push   ebx
0x00401074  55                       push   ebp
0x00401075  56                       push   esi
0x00401076  33 ed                    xor    ebp,ebp
0x00401078  57                       push   edi
```

- 调用点（`call_sites_total`=1，`calls` 存 1 条，本文列出 1 条）：
  - `0x408572` caller=`RoleSystem`；ECX 前置：`408560:	8b 4c 24 1c          	mov    ecx,DWORD PTR [esp+0x1c]`；`408572:	e8 f9 8a ff ff       	call   0x401070`

- **判定：`member_evidenced`（B）** — body mov esi,ecx；仅 1 个 call 前 mov ecx,[esp+0x1c]

### 15. `sub_4019F0` / `0x4019f0` / 当前归属 `UIScene`

```asm
0x004019f0  83 ec 54                 sub    esp,0x54
0x004019f3  53                       push   ebx
0x004019f4  56                       push   esi
0x004019f5  57                       push   edi
0x004019f6  8b f9                    mov    edi,ecx
0x004019f8  8d 74 24 1c              lea    esi,[esp+0x1c]
```

- 调用点（`call_sites_total`=1，`calls` 存 1 条，本文列出 1 条）：
  - `0x421a29` caller=`UIScene`；ECX 前置：`421a26:	8b 0c b0             	mov    ecx,DWORD PTR [eax+esi*4]`；`421a29:	e8 c2 ff fd ff       	call   0x4019f0`

- **判定：`member_evidenced`（B）** — body mov edi,ecx；仅 1 个 call 前 mov ecx,[eax+esi*4]

### 16. `sub_404350` / `0x404350` / 当前归属 `GRPinput`

```asm
0x00404350  8b 44 24 08              mov    eax,DWORD PTR [esp+0x8]
0x00404354  85 c0                    test   eax,eax
0x00404356  76 25                    jbe    0x40437d
0x00404358  53                       push   ebx
0x00404359  8b 5c 24 10              mov    ebx,DWORD PTR [esp+0x10]
0x0040435d  56                       push   esi
```

- 调用点（`call_sites_total`=2，`calls` 存 2 条，本文列出 2 条）：
  - `0x403e81` caller=`GRPinput`；ECX 前置：`403e73:	8b 4c 24 68          	mov    ecx,DWORD PTR [esp+0x68]`；`403e81:	e8 ca 04 00 00       	call   0x404350`
  - `0x403f30` caller=`GRPinput`；ECX 前置：`403f1e:	8b ca                	mov    ecx,edx`；`403f30:	e8 1b 04 00 00       	call   0x404350`

- **判定：`inconclusive`（B）** — body 从 [esp+8] 取参、无 ECX；但 epilogue ret 0xc + call 前 mov ecx 属 thiscall，this 未用，两侧冲突

### 17. `sub_404380` / `0x404380` / 当前归属 `GRPinput`

```asm
0x00404380  8b 44 24 08              mov    eax,DWORD PTR [esp+0x8]
0x00404384  57                       push   edi
0x00404385  8b 7c 24 08              mov    edi,DWORD PTR [esp+0x8]
0x00404389  3b f8                    cmp    edi,eax
0x0040438b  74 3f                    je     0x4043cc
0x0040438d  53                       push   ebx
```

- 调用点（`call_sites_total`=2，`calls` 存 1 条，本文列出 1 条）：
  - `0x403f3f` caller=`GRPinput`；ECX 前置：`403f35:	8b 4c 24 68          	mov    ecx,DWORD PTR [esp+0x68]`；`403f3f:	e8 3c 04 00 00       	call   0x404380`

- **判定：`free_evidenced`（B）** — body 从 [esp+8] 取参、无 ECX；epilogue 为 ret，caller 0x403f46 add esp,0xc 自清栈，ECX=esi 是残留

### 18. `sub_408010` / `0x408010` / 当前归属 `RoleSystem`

```asm
0x00408010  83 ec 0c                 sub    esp,0xc
0x00408013  55                       push   ebp
0x00408014  56                       push   esi
0x00408015  8b f1                    mov    esi,ecx
0x00408017  bd 01 00 00 00           mov    ebp,0x1
0x0040801c  c7 44 24 10 fd ff 7f     mov    DWORD PTR [esp+0x10],0x7f7ffffd
```

- 调用点（`call_sites_total`=3，`calls` 存 3 条，本文列出 3 条）：
  - `0x413579` caller=`RoleSystem`；ECX 前置：`41355f:	8b cb                	mov    ecx,ebx`；`413579:	e8 92 4a ff ff       	call   0x408010`
  - `0x4139e5` caller=`RoleSystem`；ECX 前置：`4139cb:	8b cb                	mov    ecx,ebx`；`4139e5:	e8 26 46 ff ff       	call   0x408010`
  - `0x41441c` caller=`RoleSystem`；ECX 前置：`414415:	8d 8e c8 05 00 00    	lea    ecx,[esi+0x5c8]`；`41441c:	e8 ef 3b ff ff       	call   0x408010`

- **判定：`member_evidenced`（B）** — body mov esi,ecx；3 个 call 前 mov ecx,ebx / lea [esi+0x5c8]

### 19. `sub_4080F0` / `0x4080f0` / 当前归属 `RoleSystem`

```asm
0x004080f0  83 ec 0c                 sub    esp,0xc
0x004080f3  ba 01 00 00 00           mov    edx,0x1
0x004080f8  d9 44 24 10              fld    DWORD PTR [esp+0x10]
0x004080fc  56                       push   esi
0x004080fd  57                       push   edi
0x004080fe  8b b9 00 0c 00 00        mov    edi,DWORD PTR [ecx+0xc00]
```

- 调用点（`call_sites_total`=4，`calls` 存 4 条，本文列出 4 条）：
  - `0x4135ba` caller=`RoleSystem`；ECX 前置：`4135ae:	8b 4c 24 0c          	mov    ecx,DWORD PTR [esp+0xc]`；`4135ba:	e8 31 4b ff ff       	call   0x4080f0`
  - `0x4136c2` caller=`RoleSystem`；ECX 前置：`4136b6:	8b 4c 24 0c          	mov    ecx,DWORD PTR [esp+0xc]`；`4136c2:	e8 29 4a ff ff       	call   0x4080f0`
  - `0x413a0b` caller=`RoleSystem`；ECX 前置：`413a03:	8d 4c 24 10          	lea    ecx,[esp+0x10]`；`413a0b:	e8 e0 46 ff ff       	call   0x4080f0`
  - `0x414431` caller=`RoleSystem`；ECX 前置：`414415:	8d 8e c8 05 00 00    	lea    ecx,[esi+0x5c8]`；`414431:	e8 ba 3c ff ff       	call   0x4080f0`

- **判定：`member_evidenced`（B）** — body mov edi,[ecx+0xc00] 直接读 this；4 个 call 前 mov ecx/lea

### 20. `sub_420380` / `0x420380` / 当前归属 `RoleSystem`

```asm
0x00420380  8b 44 24 04              mov    eax,DWORD PTR [esp+0x4]
0x00420384  83 38 00                 cmp    DWORD PTR [eax],0x0
0x00420387  7d 06                    jge    0x42038f
0x00420389  c7 00 00 00 00 00        mov    DWORD PTR [eax],0x0
0x0042038f  8b 50 04                 mov    edx,DWORD PTR [eax+0x4]
0x00420392  85 d2                    test   edx,edx
```

- 调用点（`call_sites_total`=2，`calls` 存 1 条，本文列出 1 条）：
  - `0x421e13` caller=`RoleSystem`；ECX 前置：`421dfb:	8d 4c 24 14          	lea    ecx,[esp+0x14]`；`421e13:	e8 68 e5 ff ff       	call   0x420380`

- **判定：`member_evidenced`（B）** — body 在 0x42039d 读 [ecx+4]（无覆盖）；仅 1 个 call 前 lea ecx,[esp+0x14]，ECX 指向本地 RoleSystem 对象

## 3 风险与边界

- 这 20 条仍只是 `sub_` 名字，不代表已可写回注解；本卡只复判 this 证据。
- 直接调用点不足 2 的行不能按卡面“≥2 调用点”判定 A；标 B 不是降标准，是证据不足。
- 调用点 `mov ecx` 只证明调用方传了 ECX；若函数体不读 ECX，要结合 epilogue 才能区分 thiscall/cdecl（#6/#9/#16/#17）。

