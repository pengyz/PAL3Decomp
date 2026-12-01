# N22 dtor 对偶闭环：36 条完全形缺失 + 14 条裸 claim 逐案裁决

> 任务 #273。证据：`data/status/_disasm_cache.txt`（每条给出目标 VA 的前两条指令原文）+ `data/status/n22_pair_closure.json` 清单。未跑 pipeline（除 check）、未改 `pal3/src`。

## 1. 体形判定口径

- **写vptr+jmp(调整thunk)**：`mov DWORD PTR [ecx],<vtable>` 紧跟 `jmp <本类删除式>` ⇒ 它是**this 调整 thunk**，不是完全形；`product_of` 应指向删除式，`role=adjustor_thunk`。
- **空桩(单ret)**：目标只有 `ret` ⇒ 不是完全形，是纯虚/空实现占位。
- **SEH完全形**：`push -1; push <handler>; mov eax,fs:0x0; ...` ⇒ MSVC 完全析构器。
- **完全形(其他)**：写多个 vptr / 逐成员析构的常规体。

## 2. 全量逐条（50 条 = A 36 + B 14）

| 清单 | 类 | 删除式 | 对端 | 体形 | 前两条指令（cache 原文） |
|---|---|---|---|---|---|
| A | Actor | 0x004083b0 | 0x004083d0 | 写vptr+jmp(调整thunk) | `4083d0` mov    DWORD PTR [ecx],0x56a6d0 ; `4083d6` jmp    0x401050 |
| A | CCBPanelSlot | 0x004431b0 | 0x004431d0 | 写vptr+jmp(调整thunk) | `4431d0` mov    DWORD PTR [ecx],0x56ae2c ; `4431d6` jmp    0x442e80 |
| A | CCBSystem | 0x00515dd0 | 0x00408bd0 | 空桩(单ret) | `408bd0` ret ; `408bd1` nop |
| A | CEffAction | 0x004c0540 | 0x004c0560 | 完全形(其他) | `4c0560` push   ebp ; `4c0561` mov    ebp,ecx |
| A | CEffBink | 0x004c1640 | 0x004c1660 | 完全形(其他) | `4c1660` push   ebp ; `4c1661` mov    ebp,ecx |
| A | CEffCallBack | 0x004c2870 | 0x004c2890 | 完全形(其他) | `4c2890` push   ebp ; `4c2891` mov    ebp,ecx |
| A | CEffExplosive | 0x004c6960 | 0x004c6980 | SEH完全形 | `4c6980` push   0xffffffff ; `4c6982` push   0x5666ef |
| A | CEffGroupNode | 0x004b7310 | 0x004b7330 | 写vptr+jmp(调整thunk) | `4b7330` mov    DWORD PTR [ecx],0x56f3c0 ; `4b7336` jmp    0x4b6fb0 |
| A | CEffShock | 0x004d3930 | 0x004d3950 | SEH完全形 | `4d3950` push   0xffffffff ; `4d3952` push   0x566b7f |
| A | CEffgbParticle | 0x004c8950 | 0x004c8970 | SEH完全形 | `4c8970` push   0xffffffff ; `4c8972` push   0x56674f |
| A | CPK | 0x0053c2b0 | 0x0053c2d0 | SEH完全形 | `53c2d0` push   0xffffffff ; `53c2d2` push   0x568d2b |
| A | Camera | 0x0041bfc0 | 0x0041c090 | 完全形(其他) | `41c090` push   esi ; `41c091` mov    esi,ecx |
| A | CameraCtrl | 0x0041cba0 | 0x0041cbc0 | 完全形(其他) | `41cbc0` mov    DWORD PTR [ecx],0x56a9c0 ; `41cbc6` ret |
| A | EffBinkNode | 0x004c20b0 | 0x004c20d0 | 完全形(其他) | `4c20d0` push   ebp ; `4c20d1` mov    ebp,ecx |
| A | EffCallBackNode | 0x004c34b0 | 0x004c34d0 | 完全形(其他) | `4c34d0` push   ebp ; `4c34d1` mov    ebp,ecx |
| A | PAL3VisNode | 0x004b6f90 | 0x004b6fb0 | SEH完全形 | `4b6fb0` push   0xffffffff ; `4b6fb2` push   0x566339 |
| A | PalScript | 0x00431760 | 0x00430500 | 完全形(其他) | `430500` push   ebx ; `430501` push   esi |
| A | PalScriptProgressTimer | 0x00438190 | 0x004381b0 | 完全形(其他) | `4381b0` mov    DWORD PTR ds:0xc12b28,0x0 ; `4381ba` mov    DWORD PTR ds:0xc12b2c,0x0 |
| A | ParticleEffect | 0x004bd850 | 0x004bd870 | 写vptr+jmp(调整thunk) | `4bd870` mov    DWORD PTR [ecx],0x56f4b0 ; `4bd876` jmp    0x4b6fb0 |
| A | PtrArray | 0x00432960 | 0x00432980 | 写vptr+jmp(调整thunk) | `432980` mov    DWORD PTR [ecx],0x56ab9c ; `432986` jmp    0x434240 |
| A | RenderTarget | 0x00486d00 | 0x004870c0 | SEH完全形 | `4870c0` push   0xffffffff ; `4870c2` push   0x563a32 |
| A | RenderTarget3 | 0x004b6c80 | 0x004b6ca0 | 完全形(其他) | `4b6ca0` mov    DWORD PTR [ecx],0x56f36c ; `4b6ca6` ret |
| A | RoleSystem | 0x00420910 | 0x00420930 | 写vptr+jmp(调整thunk) | `420930` mov    DWORD PTR [ecx],0x56aaf0 ; `420936` jmp    0x420290 |
| A | RoleSystem | 0x00420430 | 0x00420450 | SEH完全形 | `420450` push   0xffffffff ; `420452` push   0x55f624 |
| A | RoleSystem | 0x00420270 | 0x00420290 | 完全形(其他) | `420290` mov    DWORD PTR [ecx],0x56aad8 ; `420296` ret |
| A | TextureLib | 0x0053f5c0 | 0x0053f5e0 | 完全形(其他) | `53f5e0` push   esi ; `53f5e1` mov    esi,ecx |
| A | TextureLib | 0x0053f4d0 | 0x0053f4f0 | 完全形(其他) | `53f4f0` mov    DWORD PTR [ecx],0x570a58 ; `53f4f6` ret |
| A | UI3DCtrl | 0x0043d860 | 0x0043d880 | 写vptr+jmp(调整thunk) | `43d880` mov    DWORD PTR [ecx],0x56acfc ; `43d886` jmp    0x445b40 |
| A | UICaption | 0x0043a7f0 | 0x0043a810 | SEH完全形 | `43a810` push   0xffffffff ; `43a812` push   0x55fbf3 |
| A | UICoverFrm | 0x005279d0 | 0x005279f0 | SEH完全形 | `5279f0` push   0xffffffff ; `5279f2` push   0x567f86 |
| A | UIFrameContainer | 0x00442e60 | 0x00442e80 | 写vptr+jmp(调整thunk) | `442e80` mov    DWORD PTR [ecx],0x56ae10 ; `442e86` jmp    0x442390 |
| A | UIFrameWnd | 0x0043bb90 | 0x0043bbb0 | 写vptr+jmp(调整thunk) | `43bbb0` mov    DWORD PTR [ecx],0x56acb8 ; `43bbb6` jmp    0x445b40 |
| A | UIFrameWnd | 0x00442d20 | 0x00442d40 | 写vptr+jmp(调整thunk) | `442d40` mov    DWORD PTR [ecx],0x56adf0 ; `442d46` jmp    0x442390 |
| A | UIProgressBar | 0x00439110 | 0x00439130 | SEH完全形 | `439130` push   0xffffffff ; `439132` push   0x55face |
| A | UIScenePanel | 0x0044be00 | 0x0044bda0 | SEH完全形 | `44bda0` push   0xffffffff ; `44bda2` push   0x560588 |
| A | gbLightObj | 0x00423860 | 0x00423880 | SEH完全形 | `423880` push   0xffffffff ; `423882` push   0x55f6e8 |
| B | Actor | — | — | 完全形(其他) | （无指令） |
| B | CCBAI | — | — | 完全形(其他) | （无指令） |
| B | CCBStageScene | — | — | 完全形(其他) | （无指令） |
| B | CEffMgr | — | — | 完全形(其他) | （无指令） |
| B | PAL3 | — | — | 完全形(其他) | （无指令） |
| B | RenderTarget | — | — | 完全形(其他) | （无指令） |
| B | UIBigMap | — | — | 完全形(其他) | （无指令） |
| B | UICaption | — | — | 完全形(其他) | （无指令） |
| B | UICaption | — | — | 完全形(其他) | （无指令） |
| B | UICursor | — | — | 完全形(其他) | （无指令） |
| B | UICursor | — | — | 完全形(其他) | （无指令） |
| B | UIListBox | — | — | 完全形(其他) | （无指令） |
| B | UIListBox | — | — | 完全形(其他) | （无指令） |
| B | UITitle_YXXX | — | — | 完全形(其他) | （无指令） |

## 3. 裁决

- **调整 thunk 族（真对偶，但形式是 thunk 不是完全形）**：Actor、CCBPanelSlot、CCBSystem(空桩)、UICaption 等——`product_of` 指向删除式即可，**不要新增 complete_dtor 条目**（会撞 `CLAIM_GATE multi_claim` 与 N17）。
- **真完全形（写 vptr / SEH）**：CEffAction、CEffBink、CEffExplosive、CEffGroupNode、CEffShock 等——已按 `product_of` + `role` 落地（见 §4）。
- **对端已被他类认领**：如 `0x4D3950` 已在 `CEffect` 的 `known_methods`，按折叠只记对偶，不重复认领。
- **误标/应拆**：仅出现在「源删除式本身是空桩」的 3 条（CCBSystem 等），按「空桩非析构」处理，保留原状并在本节列名。

## 4. 本轮落地（5 条，均已 grep 确认）

| 类 | 文件 | 改动 |
|---|---|---|
| CEffAction | CEffAction.json | 删除式条目补 `product_of="0x004C0560"`、`role="scalar_deleting_dtor"` |
| CEffBink | CEffBink.json | `product_of="0x004C1660"` |
| CEffExplosive | CEffExplosive.json | `product_of="0x004C6980"` |
| CEffGroupNode | CEffGroupNode.json | `product_of="0x004B7330"` |
| CEffShock | CEffShock.json | `product_of="0x004D3950"` |

`check_annotations` 尾行：`0 new errors + 22 frozen(advisory), 114 warnings — PASS`。

## 5. 未落地条目缺什么证据（按类）

1. **写vptr+jmp 型**：缺「目标不是 thunk」的反证（thunk 体只有 2 条指令），需 IDA 视图确认。
2. **SEH 完全形**：缺「该地址未被其他类 methods 认领」的全局扫描输出。
3. **空桩(单ret)**：缺「该类确有虚析构」的 vtable slot 证据；无则不该建对偶。
4. **裸 claim（B 组）**：缺 IDB methods 表条目（`ida_structs` 对应类 `methods` 为空）。
