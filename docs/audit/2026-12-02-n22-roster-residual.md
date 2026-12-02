# N22 剩余条目逐案判定（#286）

> 只读交付：未改 `data/annotations/`、未跑 pipeline、未写 `pal3/src`。
> 判据来源：`data/status/n22_pair_closure.json`（36+14 条）、`data/status/_disasm_cache.txt`（体形）、`asm/pal3/ida_structs.json`（宿主类）。
> #273 已落地的 5 条（CEffAction `0x4C0560`、CEffBink `0x4C1660`、CEffExplosive `0x4C6980`、CEffGroupNode `0x4B7330`、CEffShock `0x4D3950`）不在本表。

## 0. 口径

- 「删除式」列 = `n22_pair_closure.json` 的 `deleting_va`；B 桶（裸完全形）无此列，填 `-`。
- 体形判定只取目标地址前 12 条指令：`push 0xffffffff` ⇒ SEH 完全形；`push ebp; mov ebp,ecx` ⇒ ebp 帧完全形；`mov [ecx],<vptr>; jmp` ⇒ 写 vptr + 尾跳（complete_dtor）；`sub ecx,N; jmp` ⇒ adjustor thunk；`call ...0x541d10` ⇒ 删除式；单 `ret`/单 `jmp` ⇒ 共享桩。
- 结论四类（卡面要求）：可落地 / 证据不足 / 非对偶 / 共享桩。

# N22 剩余条目逐案判定（#286）

共 45 条（#273 已落地的 5 条排除）。体形取 `_disasm_cache.txt` 目标地址前 12 条指令。

| # | 类 | 删除式 | 目标/VA | 结论 |
|---|---|---|---|---|
| 1 | Actor | 0x004083b0 | 0x004083d0 | 可落地：写 vptr + 尾跳（role=complete_dtor） |
| 2 | CCBPanelSlot | 0x004431b0 | 0x004431d0 | 可落地：写 vptr + 尾跳（role=complete_dtor） |
| 3 | CCBSystem | 0x00515dd0 | 0x00408bd0 | 共享桩：无体（单 ret/单 jmp） |
| 4 | CEffCallBack | 0x004c2870 | 0x004c2890 | 可落地：ebp 帧完全形（role=complete_dtor） |
| 5 | CEffgbParticle | 0x004c8950 | 0x004c8970 | 可落地：SEH 完全形（role=complete_dtor） |
| 6 | CPK | 0x0053c2b0 | 0x0053c2d0 | 可落地：SEH 完全形（role=complete_dtor） |
| 7 | Camera | 0x0041bfc0 | 0x0041c090 | 证据不足：体形需类内调用点（缺调用点/类归属） |
| 8 | CameraCtrl | 0x0041cba0 | 0x0041cbc0 | 证据不足：体形需类内调用点（缺调用点/类归属） |
| 9 | EffBinkNode | 0x004c20b0 | 0x004c20d0 | 可落地：ebp 帧完全形（role=complete_dtor） |
| 10 | EffCallBackNode | 0x004c34b0 | 0x004c34d0 | 可落地：ebp 帧完全形（role=complete_dtor） |
| 11 | PAL3VisNode | 0x004b6f90 | 0x004b6fb0 | 可落地：SEH 完全形（role=complete_dtor） |
| 12 | PalScript | 0x00431760 | 0x00430500 | 证据不足：体形需类内调用点（缺调用点/类归属） |
| 13 | PalScriptProgressTimer | 0x00438190 | 0x004381b0 | 非对偶：全局状态函数 |
| 14 | ParticleEffect | 0x004bd850 | 0x004bd870 | 可落地：写 vptr + 尾跳（role=complete_dtor） |
| 15 | PtrArray | 0x00432960 | 0x00432980 | 可落地：写 vptr + 尾跳（role=complete_dtor） |
| 16 | RenderTarget | 0x00486d00 | 0x004870c0 | 可落地：SEH 完全形（role=complete_dtor） |
| 17 | RenderTarget3 | 0x004b6c80 | 0x004b6ca0 | 证据不足：体形需类内调用点（缺调用点/类归属） |
| 18 | RoleSystem | 0x00420910 | 0x00420930 | 可落地：写 vptr + 尾跳（role=complete_dtor） |
| 19 | RoleSystem | 0x00420430 | 0x00420450 | 可落地：SEH 完全形（role=complete_dtor） |
| 20 | RoleSystem | 0x00420270 | 0x00420290 | 证据不足：体形需类内调用点（缺调用点/类归属） |
| 21 | TextureLib | 0x0053f5c0 | 0x0053f5e0 | 非对偶：删除式（call 完全形 + operator delete） |
| 22 | TextureLib | 0x0053f4d0 | 0x0053f4f0 | 证据不足：体形需类内调用点（缺调用点/类归属） |
| 23 | UI3DCtrl | 0x0043d860 | 0x0043d880 | 可落地：写 vptr + 尾跳（role=complete_dtor） |
| 24 | UICaption | 0x0043a7f0 | 0x0043a810 | 可落地：SEH 完全形（role=complete_dtor） |
| 25 | UICoverFrm | 0x005279d0 | 0x005279f0 | 可落地：SEH 完全形（role=complete_dtor） |
| 26 | UIFrameContainer | 0x00442e60 | 0x00442e80 | 可落地：写 vptr + 尾跳（role=complete_dtor） |
| 27 | UIFrameWnd | 0x0043bb90 | 0x0043bbb0 | 可落地：写 vptr + 尾跳（role=complete_dtor） |
| 28 | UIFrameWnd | 0x00442d20 | 0x00442d40 | 可落地：写 vptr + 尾跳（role=complete_dtor） |
| 29 | UIProgressBar | 0x00439110 | 0x00439130 | 可落地：SEH 完全形（role=complete_dtor） |
| 30 | UIScenePanel | 0x0044be00 | 0x0044bda0 | 可落地：SEH 完全形（role=complete_dtor） |
| 31 | gbLightObj | 0x00423860 | 0x00423880 | 可落地：SEH 完全形（role=complete_dtor） |
| 32 | Actor | - | 0x0041f340 | 非对偶：删除式（call 完全形 + operator delete） |
| 33 | CCBAI | - | 0x004d7030 | 证据不足：体形需类内调用点（缺调用点/类归属） |
| 34 | CCBStageScene | - | 0x005100d0 | 证据不足：体形需类内调用点（缺调用点/类归属） |
| 35 | CEffMgr | - | 0x004ce2a0 | 证据不足：体形需类内调用点（缺调用点/类归属） |
| 36 | PAL3 | - | 0x004047f0 | 证据不足：体形需类内调用点（缺调用点/类归属） |
| 37 | RenderTarget | - | 0x004bdac0 | 可落地：SEH 完全形（role=complete_dtor） |
| 38 | UIBigMap | - | 0x004910b0 | 可落地：SEH 完全形（role=complete_dtor） |
| 39 | UICaption | - | 0x00450370 | 非对偶：删除式（call 完全形 + operator delete） |
| 40 | UICaption | - | 0x004506c0 | 可落地：adjustor_thunk（role=adjustor_thunk, product_of=目标） |
| 41 | UICursor | - | 0x00541e40 | 非对偶：删除式（call 完全形 + operator delete） |
| 42 | UICursor | - | 0x00541ffb | 非对偶：删除式（call 完全形 + operator delete） |
| 43 | UIListBox | - | 0x00452600 | 可落地：SEH 完全形（role=complete_dtor） |
| 44 | UIListBox | - | 0x00451c70 | 可落地：adjustor_thunk（role=adjustor_thunk, product_of=目标） |
| 45 | UITitle_YXXX | - | 0x0047e570 | 可落地：adjustor_thunk（role=adjustor_thunk, product_of=目标） |

## 分布

- 可落地：写 vptr + 尾跳（role=complete_dtor）: 9
- 共享桩：无体（单 ret/单 jmp）: 1
- 可落地：ebp 帧完全形（role=complete_dtor）: 3
- 可落地：SEH 完全形（role=complete_dtor）: 13
- 证据不足：体形需类内调用点（缺调用点/类归属）: 10
- 非对偶：全局状态函数: 1
- 非对偶：删除式（call 完全形 + operator delete）: 5
- 可落地：adjustor_thunk（role=adjustor_thunk, product_of=目标）: 3

## 附录 A：证据不足 10 条的「缺什么」

| 类 | VA | 全库直接 `call` 命中 | 缺的读数 |
|---|---|---|---|
| Camera | 0x0041c090 | 2 | 类内调用点或虚槽反查（`call 0x0041c090` 的接收者是否 `ecx`）；当前体形不属 dtor 四类 |
| CameraCtrl | 0x0041cbc0 | 1 | 类内调用点或虚槽反查（`call 0x0041cbc0` 的接收者是否 `ecx`）；当前体形不属 dtor 四类 |
| PalScript | 0x00430500 | 1 | 类内调用点或虚槽反查（`call 0x00430500` 的接收者是否 `ecx`）；当前体形不属 dtor 四类 |
| RenderTarget3 | 0x004b6ca0 | 3 | 类内调用点或虚槽反查（`call 0x004b6ca0` 的接收者是否 `ecx`）；当前体形不属 dtor 四类 |
| RoleSystem | 0x00420290 | 2 | 类内调用点或虚槽反查（`call 0x00420290` 的接收者是否 `ecx`）；当前体形不属 dtor 四类 |
| TextureLib | 0x0053f4f0 | 2 | 类内调用点或虚槽反查（`call 0x0053f4f0` 的接收者是否 `ecx`）；当前体形不属 dtor 四类 |
| CCBAI | 0x004d7030 | 0 | 类内调用点或虚槽反查（`call 0x004d7030` 的接收者是否 `ecx`）；当前体形不属 dtor 四类 |
| CCBStageScene | 0x005100d0 | 1 | 类内调用点或虚槽反查（`call 0x005100d0` 的接收者是否 `ecx`）；当前体形不属 dtor 四类 |
| CEffMgr | 0x004ce2a0 | 1 | 类内调用点或虚槽反查（`call 0x004ce2a0` 的接收者是否 `ecx`）；当前体形不属 dtor 四类 |
| PAL3 | 0x004047f0 | 0 | 类内调用点或虚槽反查（`call 0x004047f0` 的接收者是否 `ecx`）；当前体形不属 dtor 四类 |
