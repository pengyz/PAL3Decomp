# 无名 vtable 槽 C 级 21 条：补证与可发名清单

- 生成时间：2026-12-09 07:30 +08:00
- 人口：`data/status/vtable_slot_naming.json` grade=C 共 21 行（76 类 / 218 空名槽中的 C 级）
- 机器数据：`data/status/vtable_c_class_20261209.json`（同目录）
- 槽值窗口：`data/status/_disasm_cache.txt`（objdump 原文，地址+字节+反汇编）

## 1. 分类计数

| 类别 | 条数 | 含义 | 能否发业务名 |
|---|---:|---|---|
| pure_virtual | 11 | 槽值 0x55434f，CRT 纯虚调用错误路径 | 否，仅 `__purecall` |
| import | 9 | 槽值 0x542102/0x542114，IAT 跳板 | 是（导入语义名+地址消歧） |
| shared | 1 | 0x4d3230，CEffQuad 析构 adjustor thunk | 是，源级 `~CEffQuad` |
| unknown | 0 | 无 | — |

**假表判定：无。** 21 个槽分布在 **10 张** vtable 上（不是 21 张表）；其中 4 张不在 `asm/pal3/vtables.json`、仅由 structs 注解登记（`0x56fa24`/`0x56a9bc`/`0x56a9c0`/`0x570a58`）；`0x56a9bc` 由 Role/ScriptObj 双类声明为同一张表（两类 slots 序列完全一致），是人口归属歧义。槽值全部可解析到 CRT 纯虚/导入跳板/析构 adjustor，没有“槽值指向非代码或农场表边界”的迹象，故 10 张表均判真表（`fake_table=false`）。

## 2. 可发名清单

| 槽值 | 条数 | 允许发射名 | 依据 |
|---|---:|---|---|
| 0x0055434f | 11 | `__purecall` | `_disasm_cache.txt:441960-441963`：`push 0x19; call 0x555172; pop ecx; ret`，CRT 纯虚错误路径 |
| 0x00542102 | 5 | `RenderShadowVolume_542102` | `CScreenModeNode.json:132`：`gbVisNode::RenderShadowVolume`，IAT ds:0x56a288 |
| 0x00542114 | 4 | `Reset_542114` | `CScreenModeNode.json:151`：`gbVisNode::Reset`，IAT ds:0x56a3a8 |
| 0x004d3230 | 1 | `~CEffQuad` | `CEffQuad.json:512` 槽值；`0x4d3230 sub ecx,0xc; jmp 0x4d0d90`；目标 identity=`??_GCEffQuad` deleting_dtor |

`__purecall` 是编译器 CRT 名，不是业务方法名；发射时只能作为纯虚槽占位，不得据此给类发明业务语义。

## 3. 21 条逐条

| # | 类 | vtable | slot | 槽值 | 类别 | 允许名 | 窗口（首 4 条） | 依据行 |
|---:|---|---|---:|---|---|---|---|---|
| 1 | CEffQuad | 0x0056fa24 | 2 | 0x004d3230 | shared | ~CEffQuad | 4d3230:	83 e9 0c             	sub    ecx,0xc / 4d3233:	e9 58 db ff ff       	jmp    0x4d0d90 / 4d3238:	cc                   	int3 / 4d3239:	cc                   	int3 | CEffQuad.json:512 槽值；0x4d3230 sub ecx,0xc; jmp 0x4d0d90；0x4d0d90 identity=CEffQuad deleting_dtor ??_GCEffQuad |
| 2 | PAL3VisNode | 0x0056f37c | 1 | 0x0055434f | pure_virtual | __purecall | 55434f:	6a 19                	push   0x19 / 554351:	e8 1c 0e 00 00       	call   0x555172 / 554356:	59                   	pop    ecx / 554357:	c3                   	ret | 编译器 CRT 纯虚调用错误路径：push 0x19; call 0x555172; pop ecx; ret；无业务方法名可发射 |
| 3 | PAL3VisNode | 0x0056f37c | 2 | 0x00542102 | import | RenderShadowVolume_542102 | 542102:	ff 25 88 a2 56 00    	jmp    DWORD PTR ds:0x56a288 / 542108:	ff 25 8c a2 56 00    	jmp    DWORD PTR ds:0x56a28c / 54210e:	ff 25 a4 a3 56 00    	jmp    DWORD PTR ds:0x56a3a4 / 542114:	ff 25 a8 a3 56 00    	jmp    DWORD PTR ds:0x56a3a8 | 现存 CScreenModeNode 注解：data/annotations/structs/CScreenModeNode.json:132 槽值解析 gbVisNode::RenderShadowVolume |
| 4 | PAL3VisNode | 0x0056f37c | 3 | 0x0055434f | pure_virtual | __purecall | 55434f:	6a 19                	push   0x19 / 554351:	e8 1c 0e 00 00       	call   0x555172 / 554356:	59                   	pop    ecx / 554357:	c3                   	ret | 编译器 CRT 纯虚调用错误路径：push 0x19; call 0x555172; pop ecx; ret；无业务方法名可发射 |
| 5 | PAL3VisNode | 0x0056f37c | 4 | 0x0055434f | pure_virtual | __purecall | 55434f:	6a 19                	push   0x19 / 554351:	e8 1c 0e 00 00       	call   0x555172 / 554356:	59                   	pop    ecx / 554357:	c3                   	ret | 编译器 CRT 纯虚调用错误路径：push 0x19; call 0x555172; pop ecx; ret；无业务方法名可发射 |
| 6 | PAL3VisNode | 0x0056f37c | 6 | 0x00542114 | import | Reset_542114 | 542114:	ff 25 a8 a3 56 00    	jmp    DWORD PTR ds:0x56a3a8 / 54211a:	ff 25 ac a3 56 00    	jmp    DWORD PTR ds:0x56a3ac / 542120:	ff 25 80 a4 56 00    	jmp    DWORD PTR ds:0x56a480 / 542126:	ff 25 84 a4 56 00    	jmp    DWORD PTR ds:0x56a484 | 现存 CScreenModeNode 注解：data/annotations/structs/CScreenModeNode.json:151 槽值解析 gbVisNode::Reset |
| 7 | PAL3VisNode | 0x0056f37c | 10 | 0x0055434f | pure_virtual | __purecall | 55434f:	6a 19                	push   0x19 / 554351:	e8 1c 0e 00 00       	call   0x555172 / 554356:	59                   	pop    ecx / 554357:	c3                   	ret | 编译器 CRT 纯虚调用错误路径：push 0x19; call 0x555172; pop ecx; ret；无业务方法名可发射 |
| 8 | PAL3VisNode | 0x0056f37c | 11 | 0x0055434f | pure_virtual | __purecall | 55434f:	6a 19                	push   0x19 / 554351:	e8 1c 0e 00 00       	call   0x555172 / 554356:	59                   	pop    ecx / 554357:	c3                   	ret | 编译器 CRT 纯虚调用错误路径：push 0x19; call 0x555172; pop ecx; ret；无业务方法名可发射 |
| 9 | RenderTarget3 | 0x0056f36c | 0 | 0x0055434f | pure_virtual | __purecall | 55434f:	6a 19                	push   0x19 / 554351:	e8 1c 0e 00 00       	call   0x555172 / 554356:	59                   	pop    ecx / 554357:	c3                   	ret | 编译器 CRT 纯虚调用错误路径：push 0x19; call 0x555172; pop ecx; ret；无业务方法名可发射 |
| 10 | RenderTarget3 | 0x0056f36c | 1 | 0x0055434f | pure_virtual | __purecall | 55434f:	6a 19                	push   0x19 / 554351:	e8 1c 0e 00 00       	call   0x555172 / 554356:	59                   	pop    ecx / 554357:	c3                   	ret | 编译器 CRT 纯虚调用错误路径：push 0x19; call 0x555172; pop ecx; ret；无业务方法名可发射 |
| 11 | RenderTargetNode | 0x0056f4b0 | 2 | 0x00542102 | import | RenderShadowVolume_542102 | 542102:	ff 25 88 a2 56 00    	jmp    DWORD PTR ds:0x56a288 / 542108:	ff 25 8c a2 56 00    	jmp    DWORD PTR ds:0x56a28c / 54210e:	ff 25 a4 a3 56 00    	jmp    DWORD PTR ds:0x56a3a4 / 542114:	ff 25 a8 a3 56 00    	jmp    DWORD PTR ds:0x56a3a8 | 现存 CScreenModeNode 注解：data/annotations/structs/CScreenModeNode.json:132 槽值解析 gbVisNode::RenderShadowVolume |
| 12 | Role | 0x0056a9bc | 2 | 0x0055434f | pure_virtual | __purecall | 55434f:	6a 19                	push   0x19 / 554351:	e8 1c 0e 00 00       	call   0x555172 / 554356:	59                   	pop    ecx / 554357:	c3                   	ret | 编译器 CRT 纯虚调用错误路径：push 0x19; call 0x555172; pop ecx; ret；无业务方法名可发射 |
| 13 | Role | 0x0056a9c0 | 1 | 0x0055434f | pure_virtual | __purecall | 55434f:	6a 19                	push   0x19 / 554351:	e8 1c 0e 00 00       	call   0x555172 / 554356:	59                   	pop    ecx / 554357:	c3                   	ret | 编译器 CRT 纯虚调用错误路径：push 0x19; call 0x555172; pop ecx; ret；无业务方法名可发射 |
| 14 | SceneVisNode | 0x00570794 | 2 | 0x00542102 | import | RenderShadowVolume_542102 | 542102:	ff 25 88 a2 56 00    	jmp    DWORD PTR ds:0x56a288 / 542108:	ff 25 8c a2 56 00    	jmp    DWORD PTR ds:0x56a28c / 54210e:	ff 25 a4 a3 56 00    	jmp    DWORD PTR ds:0x56a3a4 / 542114:	ff 25 a8 a3 56 00    	jmp    DWORD PTR ds:0x56a3a8 | 现存 CScreenModeNode 注解：data/annotations/structs/CScreenModeNode.json:132 槽值解析 gbVisNode::RenderShadowVolume |
| 15 | SceneVisNode | 0x00570794 | 6 | 0x00542114 | import | Reset_542114 | 542114:	ff 25 a8 a3 56 00    	jmp    DWORD PTR ds:0x56a3a8 / 54211a:	ff 25 ac a3 56 00    	jmp    DWORD PTR ds:0x56a3ac / 542120:	ff 25 80 a4 56 00    	jmp    DWORD PTR ds:0x56a480 / 542126:	ff 25 84 a4 56 00    	jmp    DWORD PTR ds:0x56a484 | 现存 CScreenModeNode 注解：data/annotations/structs/CScreenModeNode.json:151 槽值解析 gbVisNode::Reset |
| 16 | ScreenEffectNode | 0x0056f450 | 2 | 0x00542102 | import | RenderShadowVolume_542102 | 542102:	ff 25 88 a2 56 00    	jmp    DWORD PTR ds:0x56a288 / 542108:	ff 25 8c a2 56 00    	jmp    DWORD PTR ds:0x56a28c / 54210e:	ff 25 a4 a3 56 00    	jmp    DWORD PTR ds:0x56a3a4 / 542114:	ff 25 a8 a3 56 00    	jmp    DWORD PTR ds:0x56a3a8 | 现存 CScreenModeNode 注解：data/annotations/structs/CScreenModeNode.json:132 槽值解析 gbVisNode::RenderShadowVolume |
| 17 | ScreenEffectNode | 0x0056f450 | 6 | 0x00542114 | import | Reset_542114 | 542114:	ff 25 a8 a3 56 00    	jmp    DWORD PTR ds:0x56a3a8 / 54211a:	ff 25 ac a3 56 00    	jmp    DWORD PTR ds:0x56a3ac / 542120:	ff 25 80 a4 56 00    	jmp    DWORD PTR ds:0x56a480 / 542126:	ff 25 84 a4 56 00    	jmp    DWORD PTR ds:0x56a484 | 现存 CScreenModeNode 注解：data/annotations/structs/CScreenModeNode.json:151 槽值解析 gbVisNode::Reset |
| 18 | ScriptObj | 0x0056a9bc | 2 | 0x0055434f | pure_virtual | __purecall | 55434f:	6a 19                	push   0x19 / 554351:	e8 1c 0e 00 00       	call   0x555172 / 554356:	59                   	pop    ecx / 554357:	c3                   	ret | 编译器 CRT 纯虚调用错误路径：push 0x19; call 0x555172; pop ecx; ret；无业务方法名可发射 |
| 19 | TextureLib | 0x00570a58 | 0 | 0x0055434f | pure_virtual | __purecall | 55434f:	6a 19                	push   0x19 / 554351:	e8 1c 0e 00 00       	call   0x555172 / 554356:	59                   	pop    ecx / 554357:	c3                   	ret | 编译器 CRT 纯虚调用错误路径：push 0x19; call 0x555172; pop ecx; ret；无业务方法名可发射 |
| 20 | UI3DModelNode | 0x0056f404 | 2 | 0x00542102 | import | RenderShadowVolume_542102 | 542102:	ff 25 88 a2 56 00    	jmp    DWORD PTR ds:0x56a288 / 542108:	ff 25 8c a2 56 00    	jmp    DWORD PTR ds:0x56a28c / 54210e:	ff 25 a4 a3 56 00    	jmp    DWORD PTR ds:0x56a3a4 / 542114:	ff 25 a8 a3 56 00    	jmp    DWORD PTR ds:0x56a3a8 | 现存 CScreenModeNode 注解：data/annotations/structs/CScreenModeNode.json:132 槽值解析 gbVisNode::RenderShadowVolume |
| 21 | UI3DModelNode | 0x0056f404 | 6 | 0x00542114 | import | Reset_542114 | 542114:	ff 25 a8 a3 56 00    	jmp    DWORD PTR ds:0x56a3a8 / 54211a:	ff 25 ac a3 56 00    	jmp    DWORD PTR ds:0x56a3ac / 542120:	ff 25 80 a4 56 00    	jmp    DWORD PTR ds:0x56a480 / 542126:	ff 25 84 a4 56 00    	jmp    DWORD PTR ds:0x56a484 | 现存 CScreenModeNode 注解：data/annotations/structs/CScreenModeNode.json:151 槽值解析 gbVisNode::Reset |

## 4. 缺口类型与结论

- 21 条全部是“无名方法”缺口，不是“无名 vtable 表”：表本身有类归属，缺的是槽对应方法名。
- 11 条纯虚槽不需要业务名：它们是抽象基类/接口占位；当前 C 级把 CRT 错误桩计入“未命名方法”是分类口径问题，不是命名债。
- 9 条导入槽可直接发名，且 `CScreenModeNode` 已有同槽命名先例；建议按现存 `语义名_地址` 形发名，避免同名双址冲突。
- 1 条 adjustor 槽发 `~CEffQuad`，与目标 deleting_dtor identity 一致；不得再发 `_sdtor_39` 这类地址后缀名。
- 若后续要把这21条从 C 级清零：pure_virtual 槽应改判“编译器槽”而非 C；import/shared 按上表发名；unknown 为0，无需补证。

> 边界：`0x56a9bc` 的 Role/ScriptObj 双类归属、以及 4 张表未进 `asm/pal3/vtables.json` 的核对，另开卡，不占本卡结论。
