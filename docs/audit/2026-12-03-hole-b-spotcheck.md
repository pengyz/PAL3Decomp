# B 类洞随机 30 处抽检复核（#329，只读）

> 卡 #329。输入：`docs/audit/2026-12-03-hole-ab-census.md` §2.3 的 B 类 669 处/94,794 B。写域：本文件。只读，不改任何注解/源码/管线。

## 1. 抽样方法（固定 seed，可复跑）

```python
import re,random
# 解析 §2.3 表格（只取 669 行的 B 表，断言 len==669）
random.seed(20261203)
pick=sorted(random.sample(range(669),30))
```

抽出序号（1-based，对应 B 表 #）：37, 39, 46, 88, 96, 129, 134, 135, 155, 180, 276, 278, 315, 317, 318, 373, 404, 434, 436, 452, 462, 473, 530, 538, 550, 557, 571, 576, 649, 657


复核三路：a) `pal3/src` 与 `asm/pal3/decomp/` 搜该偏移访问；b) 类方法 disasm 搜 `[ecx/esi/edi+偏移]`（按 `function_identity.json` 的 size 划函数范围）；c) 检查洞区间是否被某个已声明成员的 `offset+sizeof(type)` 覆盖（数组/嵌套结构按 `ida_structs.json` 尺寸解析）。


## 2. 30 条逐处结论

| # | 类 | 洞 | 长度B | 全库decomp文本命中 | 结论 | 依据 |
|---|---|---|---|---|---|---|
| 37 | CCBRoleState | 0x1bf0–0x1dfc | 524 | 0 | **ok-B** | 成员 m_Role tagRoleState[11] 在0x228结束于0x1BF0；洞是其后未标注区，类内/全库无本类访问 |
| 39 | CONTEXT | 0xcc–0x2cc | 512 | 35 | **doubtful-A** | 0xCC–0x2CC 恰为 Win32 CONTEXT.ExtendedRegisters[512]；不是填充。候选 `BYTE[512]`，补齐后 sizeof 仍716 |
| 46 | tagFormationSceneState | 0x0–0x1c8 | 456 | 2664 | **ok-B** | 整个类型0x0–0x1C8未建模；无类方法，全库同偏移命中均为栈/他类，不可归因 |
| 88 | UIItem | 0x60–0xe8 | 136 | 124 | **ok-B** | 尾洞0x60–0xE8；类内0命中；全库 `[reg+0x60]` 站点属其他对象 |
| 96 | CG_UI | 0x2dd0–0x2e30 | 96 | 0 | **ok-B** | 0x2DD0–0x2E30 位于 m_pResult(0x2828) 与 m_pWinAnswer(0x28C8) 之间；类内0命中 |
| 129 | RoleStatePanel | 0x2ae00–0x2ae50 | 80 | 0 | **ok-B** | UIFrameContainer[5]@0x2AB08 正好结束于0x2AE00；洞为独立8?字节区，无访问 |
| 134 | tagRoleSystemData | 0x68–0xb4 | 76 | 78 | **ok-B** | tagRoleSystemData 为共享buffer视图；`lea [edx+0x68]` 站点属其他视图，不可归因 |
| 135 | UIHeadDialog | 0x0–0x48 | 72 | 2664 | **ok-B** | 0x0–0x48 在 `baseclass2`(PalScriptWaitObj)@0x48 之前；无 vtable/方法/访问证据，暂不能命名为基类 |
| 155 | PalScriptMgr | 0xb44–0xb78 | 52 | 0 | **ok-B** | 0xB44–0xB78 在两int之间；类内0命中（[esp+0xb8]为栈槽非this） |
| 180 | ScriptSystemData | 0x654–0x678 | 36 | 14 | **ok-B** | 0x654–0x678 位于 int 与 int[20] 之间；类内0命中，全库命中为栈 |
| 276 | tagRoleSystemData | 0xe0–0xf0 | 16 | 32 | **ok-B** | 0xE0–0xF0 未建模；类内0命中；全库 `[eax+0xE0]` 属 RoleSystem 其他字段 |
| 278 | tagRoleSystemData | 0x108–0x118 | 16 | 20 | **ok-B** | 0x108–0x118 未建模；全库 `[eax+0x108]` 属 RoleSystem 其他字段 |
| 315 | SSE4xMatrix | 0xd4–0xe0 | 12 | 27 | **doubtful-A** | 成员按0x10步进、类型长4B，槽实际16B；洞是 `_42` 的高12B。候选 `__m128`/`float[4]`，offset/sizeof 不变 |
| 317 | SSE4xMatrix | 0xf4–0x100 | 12 | 21 | **doubtful-A** | 同上，`_44`@0xF0 槽长16B；0x100 是类尾，洞是向量高12B。候选 `__m128`/`float[4]` |
| 318 | ScriptSystem | 0x4f8–0x504 | 12 | 3 | **ok-B** | 0x4F8–0x504 在两int之间；类内0命中；全库 `[esi+0x4f8]` 属 PalScript/RoleSystem 自身字段 |
| 373 | JusticeBookUI | 0x204–0x20c | 8 | 9 | **ok-B** | m_BK UIStatic@0x16C 长152结束于0x204；洞紧随其后，独立8字节，类内0命中 |
| 404 | MainEquipUI | 0x30268–0x30270 | 8 | 0 | **ok-B** | 0x30268–0x30270 在 m_ClothIcon/m_HatIcon 之间；类内与全库均0指令命中 |
| 434 | RoleCamera | 0x1d8–0x1e0 | 8 | 7 | **ok-B** | 0x1D8–0x1E0 在两int之间；类内0命中；全库 `[esi+0x1d8]` 属 Camera/CameraCtrl |
| 436 | RoleCamera | 0x1f8–0x200 | 8 | 6 | **ok-B** | 0x1F8–0x200 在两int之间；类内0命中；全库命中属其他类 |
| 452 | TaskBookUI | 0x22a60–0x22a68 | 8 | 0 | **ok-B** | 0x22A60–0x22A68 在两 UIStatic 之间；类内与全库0命中 |
| 462 | UITitle_BBTY | 0x200–0x208 | 8 | 70 | **ok-B** | 0x200–0x208 在两 UIStatic 之间；类内0命中；全库命中属 Camera/CCBSystem |
| 473 | UITitle_QCYM | 0x470–0x478 | 8 | 9 | **ok-B** | 0x470–0x478 在两 UIStatic 之间；类内0命中；全库命中属 UIListBox |
| 530 | CTaskTpl_tagEffTaskParam_CEffGrid | 0x0–0x4 | 4 | 2664 | **ok-B** | 整个类型仅0x0–0x4未建模（结构总4B）；无方法，全库命中为栈 |
| 538 | CTaskTpl_tagEffTaskParam_CEffTime | 0x0–0x4 | 4 | 2664 | **ok-B** | 同上，CEffTime 0x0–0x4 未建模；无方法 |
| 550 | HeadMsg | 0x0–0x4 | 4 | 2664 | **ok-B** | HeadMsg 0x0–0x4 未建模；无方法；全库命中为栈 |
| 557 | JusticeBookUI | 0x1ef8–0x1efc | 4 | 0 | **ok-B** | 0x1EF8–0x1EFC 在两 UIPushButton 之间；类内与全库0命中 |
| 571 | PalScriptMgr | 0xb8–0xbc | 4 | 34 | **ok-B** | 0xB8–0xBC 在两int之间；类内仅 `[esp+0xb8]` 栈槽，非this；全库不可归因 |
| 576 | PalScriptMgr | 0x944–0x948 | 4 | 0 | **ok-B** | 0x944–0x948 在 int 与 UIWnd* 之间；类内0命中；UITitle::Update 的 `lea [esi+0x944]` 属UITitle自身 |
| 649 | tagVAF | 0x4–0x8 | 4 | 1263 | **ok-B** | nIndex@0x0 后到 fp@0x8；AStarPathFinder 的 `[esi+4]` 是 OPEN 字段，非 tagVAF |
| 657 | tagFightScriptData | 0x165–0x168 | 3 | 3 | **ok-B** | 0x165–0x168 在 char 与 char[152] 之间；类内与全库0命中 |

> 说明：全库 decomp 文本命中包含同偏移的其他类/栈槽，只作“需人工回看”的线索，本身不是本类访问证据。30 条里有 14 个类在 `function_identity.json` 中**没有任何方法**，此时 B 判据（类方法 disasm 无访问）是空真（vacuous），不能据此证明“该类无访问”。


## 3. 误判率估计

- **按“真无访问”判据**：30 条中类内指令命中 0 条；全库同偏移站点逐条核对接收者后，没有一条能归到被抽类 ⇒ 观察到访问型误判 **0/30**。Wilson 95% 区间约 **0–11.4%**。

- **按“洞是否真是填充”判据**：3 条不是填充，而是建模缺口（CONTEXT 的 ExtendedRegisters、SSE4xMatrix 两个 16B 槽的高12B）⇒ 结构性误判 **3/30 = 10%**，Wilson 95% 区间约 **3.5%–25.6%**。

- 两类数字口径不同，不能混报：前者回答“有没有代码读这块内存”，后者回答“这块内存是不是真的没人用”。抽样只有 30 条，且一半样本类是空真，区间很宽；**这只是抽样估计，不外推为 669 条全量真值**。

- 方法学缺口：B 的“类内无访问”对 0 方法的纯数据类型无效；这类洞若被容器类/自由函数按偏移访问，现判据看不见。建议下一轮 B 复核增加“按接收者类型搜索”或“容器类成员包含检查”。


## 4. doubtful-A 清单与候选类型

| 坐标 | 现判 | 证据 | 候选类型 | 补后 sizeof 影响 |
|---|---|---|---|---|
| CONTEXT `0xCC`–`0x2CC` | B | 区间长度512，类总长716，正好是 Win32 `CONTEXT.ExtendedRegisters[512]` 的位置；无本类方法/访问 | `BYTE[512]` | 不变（已含在716内） |
| SSE4xMatrix `0xD4`–`0xE0` | B | 16个成员按0x10步进、类长256；`_42`@0xD0 类型float仅4B，槽实际16B | `__m128`/`float[4]`（优先`float[4]`，避免引入头依赖） | 不变（成员偏移不变） |
| SSE4xMatrix `0xF4`–`0x100` | B | 同上，`_44`@0xF0 槽长16B，0x100为类尾 | `__m128`/`float[4]` | 不变 |

落地注意：改 SSE 成员类型会改变生成表达式的类型（可能影响字节匹配），应先跑两态；CONTEXT 补 `BYTE[512]` 属纯布局补齐，风险低但需确认 codegen 不把它当成可访问字段生成多余代码。


## 5. 复跑命令

```bash
python3 - <<'PY'
import re,random
lines=open('docs/audit/2026-12-03-hole-ab-census.md').read().splitlines()
start=[i for i,l in enumerate(lines) if l.startswith('### 2.3')][0]
end=[i for i,l in enumerate(lines[start+1:],start+1) if l.startswith('### ')][0]
rows=[l for l in lines[start:end] if re.match(r'\|\s*\d+\s*\|',l)]
print(len(rows))
random.seed(20261203); print(sorted(random.sample(range(669),30)))
PY
grep -n "+0xcc\]\|+0xd4\]\|+0xf4\]" data/status/_disasm_cache.txt | head
```
