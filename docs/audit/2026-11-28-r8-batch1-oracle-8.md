# R8 第八类落位 oracle + 六列执行清单：UITitle_ArcSave（4,004B）

- 卡：`tsk_01M8FY6RZA1J98GZMRTNYK`（只读，写面 `docs/audit/`）
- 生成器：`docs/audit/2026-11-28-r8-batch1-oracle-8-gen.py`（md5 `fd0be00dab0737fcfa923aa476ee3a04`；`TABLE_MD5 7e6d2dc48608dd2b887e0e2b1764e51a`，连跑两遍逐字一致）
- 数据源：`data/status/struct_holes_20261125.json`，mtime **2026-11-28 03:46:33**，`_meta` **196 类 / 893 洞 / 201,308B**
- 只读自证：本卡仅新增本报告与生成器；未改 `data/annotations/`、`pal3/src/`、`data/status/`；未跑 loop/apply/export/codegen/probe/census。

## §0 结论

| 项 | 结论 | 证据 |
|---|---|---|
| 对象 | `UITitle_ArcSave`，尺寸 **4,004B=0xFA4** | 分配 `asm:123322 push 0FA4h`（全库 1 次）→`asm:123330 call sub_47BBF0` |
| 三证 | 分配唯一 1、ctor 分段和 4,004、写界 `[esi+0FA0h]` | §2 |
| 注解问题 | bases `UIFrameWnd@0` **错**（真 UIListBox@0）；`m_YesNo@0x48 MUIDialog` **不存在**（0x48 起是 10 个 int 头字段，0x48–0x70） | §3 |
| 洞面 | census 当前 1 段/2,644B；实际构造覆盖 2,633B、真无证据 **16B**（0x70–0x78 8、0xF98–0xFA0 8）、尾 pad 3 | §4 |
| 六列清单 | 15 行，段和 4,004（A/A- 5 行、B 5 行、C 4 行、align 1 行） | §5 |
| 是否可开落位卡 | **可开**：先修 bases→UIListBox、删 m_YesNo、落 16B 两段与已知子对象；不阻塞于身份 | §7 |

## §1 对象选取（含跳因与顺延）

### 1.1 #113 原句与已用尽

> `docs/audit/2026-11-27-r8-candidate-list.md:13`：**「首批建议 5 张：CCBRoleState（尺寸修正）→ UIScenePanel → CCBUIPanel → MainEquipUI → UITitle。」**

这 5 张均已交付：#115（CCBRoleState）、#117/#131（UIScenePanel）、#124/#128/#136（CCBUIPanel）、#132（MainEquipUI）、#143/#154（UITitle）。

#113 剩余列为 blocked 的候选（原句）：

> `:68`：「`PathObj` | 3,048 | 7,208 | `push 1C28h` 落在 UIGameFrm jumptable case 5，未证是该类」
> `:69`：「`CameraCtrl` | 3,467 | 4,088 | `push 0FF8h` 出现 2 次（非唯一）」
> `:70`：「`CEffMgr` | 2,348 | 43,312 | 无 alloc；ctor `sub_4CE100` 被调用 2 次」
> `:71`：「`UICoverFrm` | 2,932 | 14,952 | 无 alloc；需找 `sub_52BA10` 的调用者与宿主槽位」（已由 #155/#164 完成，不属剩余）

⇒ #113 已无「未开且可开」候选；按 #158 先例（StateUI 由 census 降序顺延），本轮继续按当前 census 降序顺延。

### 1.2 降序 1–13 位为何跳过

| 排名 | 类 | 洞B/尺寸 | 判定 | 判据 |
|---:|---|---:|---|---|
| 1 | MagicUI | 44,652/267,300 | blocked | #7 判合成类应删；无 alloc/vtable/ctor，先归并再删 |
| 2 | PropUI | 18,652/29,056 | closed | R7 已收口（#52/#62），不重开；当前偏差属 annotation 债务（#146） |
| 3 | CG_UI | 18,492/39,240 | blocked | 无 alloc/ctor/vtable，注解 0 methods |
| 4 | DealData | 17,260/833,340 | blocked | 全局 200,096B 与注解 833,340 矛盾 |
| 5 | MainEquipUI | 10,148/209,008 | delivered | #132 oracle、#133/#134 落位、#140 核对 |
| 6 | PalScriptMgr | 8,741/9,516 | blocked | 无 alloc 立即数；仅 `.data` 引用 |
| 7 | ScriptSystem | 8,446/8,704 | blocked | `push 2200h` 全库 7 次，尺寸不唯一 |
| 8 | RoleSystem | 5,522/8,704 | blocked | 同上；需先区分同尺寸类 |
| 9 | UITitle_QCYM | 5,140/17,676 | blocked | 无 alloc/ctor |
| 10 | PAL3 | 4,540/4,936 | blocked | `push 1348h` 全库 0 命中；无分配锚 |
| 11 | CCBRoleState | 4,486/20,568 | delivered | #115/#116/#122 |
| 12 | CameraCtrl | 3,467/4,088 | blocked | 分配锚不唯一（#113 `:69`） |
| 13 | PathObj | 3,048/7,208 | blocked | `push 1C28h` 在 jumptable case 5，未证宿主类 |
| **14** | **UITitle_ArcSave** | **2,644/4,004** | **可开** | `push 0FA4h` 全库 1（`asm:123322`）+ ctor `sub_47BBF0` 已定位 |

> 顺延性质：`UITitle_ArcSave` 不在 #113 top-12/§2.3 列表内，属 **scope 扩展**；判据与 #158 相同（唯一 alloc + ctor 可定位），请 PMO 追认。

## §2 尺寸三证

### 2.1 分配立即数唯一

```
$ grep -nE "push +0?FA4h" original/PAL3.exe.asm
123322:                push    0FA4h           ; jumptable 0044F8F6 case 3
```

- 全库 **1 次**；位于 `sub_44F8D0`（UI 总工厂）jumptable **case 3**。
- 紧随 `123330 call sub_47BBF0`（ctor），`mov esi,eax` 后返回对象。

### 2.2 ctor 建链分段求和

ctor `sub_47BBF0`（`asm:182777–182839`）：

| # | 偏移 | 长度 | 构造调用（asm 行） |
|---:|---:|---:|---|
| 1 | 0x0 | 72 | `182795 call sub_43DCD0`（UIListBox，写 `off_56AD20`@asm:96584） |
| 2 | 0x48 | 56 | 头字段：ctor `182824–182830` 写 58/5C/60/64/68/6C/7C；InitEquipScreen `183000–183003` 写 48/4C/50/54 |
| 3 | 0x80 | 152 | `182796 lea ecx,[esi+80h]`→`182798 call sub_4422E0` |
| 4 | 0x118 | 152 | `182799`→`182801 call sub_4422E0` |
| 5 | 0x1B0 | 456 | `182802–182809` `??_L(0x98,3,sub_4422E0,sub_442390)` = 3×152 |
| 6 | 0x378 | 1,032 | `182810/182813/182816` 三次 `sub_43A770` = 3×344 |
| 7 | 0x780 | 2,068 | `182819 lea ecx,[esi+780h]`→`182821 call sub_44B850`；终点由下一字段 0xF94 定界 |
| 8 | 0xF94 | 4 | `182831 mov dword ptr [esi+0F94h],0` |
| 9 | 0xF98 | 8 | 无写点间隙 |
| 10 | 0xFA0 | 1 | `182832 mov byte ptr [esi+0FA0h],1` |
| 11 | 0xFA1 | 3 | 尾对齐 pad |
| **合计** | **4,004** | | 生成器断言 `SEGMENTS=15 SUM=4004` |

- ctor 另有 `182823 mov [esi],off_56B850` 写 vtable。
- 关键：**基类是 UIListBox（72B）**，不是注解的 UIFrameWnd；`0x48–0x80` 是真实头字段区，不是 MUIDialog。

### 2.3 写界

- ctor 最高写：`asm:182832 mov byte ptr [esi+0FA0h],1` ⇒ 最低未写字节 0xFA1，尾 pad 3 到 0xFA4。
- `asm:182831` 写 `[esi+0F94h]` dword，说明 0xF94–0xF98 是字段，不是 gap。
- 全部 8 个方法体（`47BBF0/47BD20/47BD00/47BDF0/47BE20/47C370/47C3A0/47C430`）扫描无 `+0FA[1-9A-F]h` 访问 ⇒ 0xFA1–0xFA4 是尾部对齐。

## §3 注解矛盾（落位前置）

| 项 | 现状 | 实测 | 处置 |
|---|---|---|---|
| bases | `UIFrameWnd@0`, base_size 72 | ctor `182795 call sub_43DCD0`→`asm:96584 [esi]=off_56AD20` = UIListBox | 改 `UIListBox@0` |
| vtable base 字段 | `UIWnd` | 表 `0x56B850` 7 槽，槽 1/2/3/5/6 均为 UIWnd 族实现 | 可保留 `UIWnd`（基类链正确），落位时复核 |
| 成员 0x48 | `m_YesNo MUIDialog`（unverified） | 0x48 起 10 个 int（0x48–0x70），0x70–0x78 gap，0x78 指针、0x7C int；无 MUIDialog ctor 调用 | **删该成员**，改头字段 + 两段 gap |
| 尺寸 | 4,004（已对） | 分配 0xFA4 一致 | 不改 |

> `docs/audit/2026-11-28-uistatic-160-migration.md:178` 记录 PDB 4,020 与本类差 +16（既有债）；本卡只认二进制 4,004，PDB 不作尺寸依据。

## §4 洞面逐段（census 口径）

census 当前：`{"size":4004,"members":1,"bases":1,"holes":[["0x550","0xfa4",2644]],"hole_bytes":2644,"total_holes":1}`。

| 段 | 偏移 | 长度 | 类别 | 证据入口 |
|---|---|---:|---|---|
| H1 | 0x550 | 2,644 | 已构造未建模 2,633B + 真无证据 8B + 尾 pad 3B | 0x550–0x780 在第二/第三按钮内（`sub_43A770`，344B 步长，0x4D0/0x628）；0x780–0xF94 `sub_44B850` 对象；0xF94–0xF98 ctor 写0；0xF98–0xFA0 无写点；0xFA0 ctor 写1（`182832`）；0xFA1–0xFA4 pad |
| — | 0x70 | 8 | 真无证据（当前被 m_YesNo 遮住，不在 census 洞内） | 8 方法与 ctor 均无 0x70/0x74 访问 |

- 生成器断言：`CENSUS_HOLE_SUM=2644 COVERED=2633 GAP=8 PAD=3`。
- 正确重建后洞面应为 **16B**（0x70–0x78 8 + 0xF98–0xFA0 8）；尾 pad 3 按 census v3 不计洞。
- 「真无证据」判据：构造未覆盖 ≠ 无人访问；0xF98–0xFA0 与 0x70–0x78 均在本类 8 方法体内 0 命中（生成器扫描）。

## §5 #48 六列执行清单（15 行，Σ=4,004）

| 段偏移 | 长度 | 类型/矢量尺寸 | 拟用名 | 证据等级 | 证据指针 |
|---|---:|---|---|---|---|
| 0x0 | 72 | UIListBox | （bases） | A | `182795 sub_43DCD0`→`96584 off_56AD20` |
| 0x48 | 16 | tagRECT | `m_rcWindow` | A- | `InitEquipScreen 183000–183003` 写/读 48/4C/50/54 |
| 0x58 | 24 | 待补证 | `m_unk_0x58` | B | ctor `182824–182829` 写六常量；语义未证 |
| 0x70 | 8 | 待补证 | `m_unk_0x70`（gap） | C | 8 方法 0 访问；实施时需补证 |
| 0x78 | 4 | 待补证 | `m_unk_0x78` | B | HideAll `182941/182947`；InitEquipScreen `183252` 写 |
| 0x7C | 4 | 待补证 | `m_unk_0x7C` | B | ctor `182830` 写0；Render `183485`/Update `183519` 读 |
| 0x80 | 152 | UIFrameContainer | `m_unk_0x80` | A- | `182798 sub_4422E0`（表 0x56ADD0） |
| 0x118 | 152 | UIFrameContainer | `m_unk_0x118` | A- | `182801 sub_4422E0` |
| 0x1B0 | 456 | UIFrameContainer[3] | `m_aFrames` | A- | `182802–182809 ??_L(0x98,3,…)` |
| 0x378 | 1,032 | 待补证 | `m_unk_0x378` | C | 三次 `sub_43A770`（344B/表 0x56AC70 未注册） |
| 0x780 | 2,068 | 待补证 | `m_unk_0x780` | C | `182821 sub_44B850`；内部布局未证 |
| 0xF94 | 4 | 待补证 | `m_unk_0xF94` | B | ctor `182831` 写0；其余方法 0 访问 |
| 0xF98 | 8 | 待补证 | `m_unk_0xF98`（gap） | C | 无写点；实施时需补证 |
| 0xFA0 | 1 | 待补证 | `m_unk_0xFA0` | B | ctor `182832` 写1；InitEquipScreen `183028/042/059/079/131/176` 读 |
| 0xFA1 | 3 | （对齐） | — | align | 尾 pad；不落成员 |

规则执行：
- 证据 <B 的行**不写类型**（0x58/0x78/0x7C/0xF94/0xFA0 类型列均为「待补证」），只给跨度。
- C 行（0x70、0x378、0x780、0xF98）标「实施时需补证」。
- 3 个 UIFrameContainer 与向量[3] 归共用层，不私有命名（§6）。

## §6 共用构建层单列（#38 八组）

| 层 | 函数/表 | 本类使用点 | 处理 |
|---|---|---|---|
| UIFrameContainer 152 | `sub_4422E0` / 表 0x56ADD0 | 0x80、0x118、0x1B0×3 | 仅引用，不私有命名 |
| UIImageButton 344（候选） | `sub_43A770` / 表 0x56AC70 | 0x378、0x4D0、0x628 | 表未注册类；清单只给跨度，不写类型 |
| 内嵌对象 2,068 | `sub_44B850`→`sub_431870`（清 0x20C） | 0x780 | C 级；内部字段未证，不私有命名 |
| UIListBox 基 | `sub_43DCD0` / 表 0x56AD20 | 0x0 | bases，不重复列成员 |

## §7 横向对照（#115/#117/#124/#143/#155/#158）

| 项 | 本类 | 历史口径 | 判定 |
|---|---|---|---|
| 152 容器 | 5×152 | #115/#117/#143/#155/#158 均 152 | 一致 |
| 344 按钮族 | 3×344 | #117 392=344+48；#124 476 槽元素；#158 344 | 一致（本类无附加 48） |
| 1,368 对话框 | 无 | #143 4×1368、#158 1×1368 | 本类无，不引用 |
| 2,068 对象 | 1（0x780） | #143 在 0x1CFC 记该对象内部 2,064B | 同一 `sub_44B850`；本类由下一字段 0xF94 定界为 2,068B，差 4B 记边界 |
| 洞面结论 | 2,644 → 16B | #155/#158 均按「构造覆盖 vs 真无证据」拆分 | 一致 |

无口径冲突；唯一差异是本类**无独立 alloc 之外的身份争议**（alloc 唯一），不需父边界法。

## §8 验收检查点（≥5，可执行）

1. 分配唯一：
   `grep -cE "push +0?FA4h" original/PAL3.exe.asm` → **1**；`grep -nE "push +0?FA4h" …` → `123322`。
2. ctor 和：
   `python3 docs/audit/2026-11-28-r8-batch1-oracle-8-gen.py` → `SEGMENTS=15 SUM=4004 TARGET=4004`。
3. 洞面：
   同命令 → `CENSUS_HOLE_SUM=2644 COVERED=2633 GAP=8 PAD=3`；`TRUE_GAPS=16`。
4. 生成器稳定：连跑两遍 `…gen.py | md5sum` 相同；`TABLE_MD5 7e6d2dc48608dd2b887e0e2b1764e51a`。
5. 表行和：清单 15 行长度列相加 = `4004`（生成器已断言）；行数 `15`。
6. 只读：`git status --short` 仅 `?? docs/audit/2026-11-28-r8-batch1-oracle-8.md` 与 `?? …-gen.py`；`data/annotations/structs/UITitle_ArcSave.json` 无 diff。

## §9 复现命令

```bash
cd /home/peng/workspace/PAL3Decomp
grep -nE "push +0?FA4h" original/PAL3.exe.asm
python3 docs/audit/2026-11-28-r8-batch1-oracle-8-gen.py
git status --short | grep -E "UITitle_ArcSave|oracle-8"
```

## §10 未决与风险

1. **scope 扩展**：本类不在 #113 列表；按 census 顺延，请 PMO 追认。
2. 0x58–0x70 六 int 的语义未证（B）；落位只给跨度，命名需下一卡。
3. 0x780 的 2,068B 对象内部字段未证（C）；`sub_44B850` 只写 0x30C/0x410/0x514/0x614/0x714 等稀疏点。
4. 344B 按钮族（表 0x56AC70）仍未注册类；本卡不命名。
5. 尾 4B（0xFA0 byte + 3 pad）与 PDB 4,020 差 16B 属既有债，本卡不扩。
