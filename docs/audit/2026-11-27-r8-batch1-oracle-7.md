# R8 第七类 oracle + 六列执行清单：StateUI

- 卡：`tsk_01M8EPA7V4HRBDB0NJQFXR`（只读，写面 `docs/audit/`）
- 对象：**StateUI**（严格取自 #113 顺延规则，见 §1）
- 真尺寸：**171,244 B = 0x29CEC**（`push 29CECh` 全库唯一）
- 洞面：当前 census **2,895 B / 5 段**（基于注解错尺寸 162,000）；真尺寸下按构造链应得 **297 B / 6 段对齐 pad**（§4）
- 取自：**#113 第 7 位 `ScriptSystem` 判 blocked → 顺延至 census 降序第 15 位 `StateUI`**（scope 扩展，需 PMO 追认）
- 生成器：`docs/audit/2026-11-27-r8-batch1-oracle-7-gen.py`；`TABLE_MD5 cb2250720bae68caa829f29165715c95`（连跑两遍逐字一致）

## §0 结论

1. **StateUI 的真尺寸是 0x29CEC=171,244**，不是注解里的 162,000：`asm:240476 push 29CECh ; Size` 全库 1 次 → `asm:240485 call sub_482ED0`（ctor）→ `asm:240496 mov [esi+2AFB8h],eax`（RoleStatePanel 槽）。
2. **ctor 逐段和精确闭合到 0x29CEC**：27 段首尾相接，Σ=171,244（脚本断言）；最后一段是 `[29CE8]` int，+4 即对象尾。
3. **注解当前 66 员、size 162,000，与本类 ctor 布局不是同一套**：ctor 第一个 UI 子对象在 `0x170`，注解第一个 UI 对象 `m_Frame` 在 `0x128`；ctor 两个 128×584 粒子池在 `0x1388/0x13788`，注解 `m_par[16][7]` 在 `0x12D4`。⇒ 落位必须是**整表替换**，不是增量补成员。
4. 真布局下洞面只有 **6 段对齐 pad、合计 297 B**；当前 census 的 5 段/2,895 B 是错尺寸/错成员算出来的，不能当落位目标。

## §1 对象规则与跳因

#113 `docs/audit/2026-11-27-r8-candidate-list.md` §1 表第 7 行原句：

> | 7 | `ScriptSystem` | 8,446 | 8,704 | **97.0%** | 20 | 尺寸/实例 | `push 2200h` 全库 **7 次**（与 RoleSystem 等同尺寸），不能唯一锚定 | `Render@0x40C630`、`Init@0x41EFA0` | 需按 ctor/全局地址区分同尺寸类；**blocked** | 高 |

第 7 位判 **blocked**（尺寸不唯一、实例未证），按卡面「取其后首个可开类」顺延：

| 顺延项 | 类别 | 判定 | 跳因 |
|---|---|---|---|
| #113 第 8 位 `UITitle` | 已交付 | 跳过 | #143 已出 oracle，#154 已落位并验收；#149 收口 |
| 第 9 位 `CCBRoleState` | 已交付 | 跳过 | #115 已出 oracle，#116 已落位 |
| 第 10 位 `CCBUIPanel` | 已交付 | 跳过 | #124 已出 oracle，#128 已落位 |
| 第 11 位 `RoleSystem` | blocked | 跳过 | 同 `ScriptSystem`：`push 2200h` 不唯一 |
| 第 12 位 `UITitle_QCYM` | blocked | 跳过 | 无 ctor/实例，仅 1 method |
| §2.3 `PathObj` | blocked | 跳过 | `push 1C28h` 落在 UIGameFrm jumptable case5，未证 |
| §2.3 `CameraCtrl` | blocked | 跳过 | `push 0FF8h` 两次 |
| §2.3 `CEffMgr` | blocked | 跳过 | 无 alloc，ctor 双调用 |
| §2.3 `UICoverFrm` | 已交付 | 跳过 | #155 已出 oracle |
| **census 降序第 15 位 `StateUI`** | **可开** | **本卡对象** | **唯一 alloc `push 29CECh` + ctor `sub_482ED0` 已定位；#127 已证真尺寸 171,244** |

> Scope 说明：StateUI 不在 #113 的 top-12 表内（census 洞 2,895B 排第 15）。本卡按「第 7 位 blocked 后取其后首个可开类」继续按 census 降序挑选，属 **scope 扩展**，与 #155 取 `UICoverFrm` 同类；请 PMO 在落位卡开卡前追认。

## §2 尺寸三证

### 2.1 分配立即数唯一

```
$ grep -n "29CECh" original/PAL3.exe.asm
240476:                push    29CECh          ; Size
$ grep -c "push    29CECh" original/PAL3.exe.asm
1
```

调用链（`sub_4A4220` 工厂，`asm:240485` 起）：

```
240476  push 29CECh
240485  call sub_482ED0            ; StateUI ctor
240496  mov [esi+2AFB8h], eax      ; RoleStatePanel +0x2AFB8 = pStateUI
```

### 2.2 ctor 建链逐段求和

ctor `sub_482ED0`（asm:193505–193718）27 段，首尾相接：

| 段 | 偏移–结束 | 字节 | 构造证据 |
|---|---|---:|---|
| 基类 | 0x0–0x48 | 72 | asm:193527 `sub_43DCD0`（UIListBox，表 0x56AD20） |
| 头部 | 0x48–0x170 | 296 | 写 `[58]=320`/`[5C]=258`/`[168]~[16D]` bytes，无整块构造（C） |
| 6×152 | 0x170–0x500 | 912 | 6 次 `sub_4422E0` |
| 9×344 | 0x500–0x1118 | 3,096 | 9 次 `sub_43A770`（表 0x56AC70 族） |
| 152+pad | 0x1118–0x11C0 | 168 | `sub_4422E0` + 16B 对齐 |
| 3×152 | 0x11C0–0x1388 | 456 | 3 次 `sub_4422E0` |
| 128×584 | 0x1388–0x13788 | 74,752 | `??_L` ×128，元素 0x248 |
| 128×584 | 0x13788–0x25B88 | 74,752 | `??_L` ×128，同一对 ctor/dtor |
| pad | 0x25B88–0x25C08 | 128 | 池尾至下一构造 |
| 状态块 | 0x25C08–0x25C37 | 47 | `[25C08]/[25C10]/[25C14]` 清零；`[25C32..25C36]=07`（C） |
| pad | 0x25C37–0x25C48 | 17 | — |
| 152 | 0x25C48–0x25CE0 | 152 | `sub_4422E0` |
| 5×344 | 0x25CE0–0x26398 | 1,720 | `??_L` ×5，元素 0x158 |
| pad | 0x26398–0x263AC | 20 | — |
| 5×152 | 0x263AC–0x266A4 | 760 | `??_L` ×5，元素 0x98 |
| 5×152 | 0x266A4–0x2699C | 760 | 同一对 |
| pad | 0x2699C–0x269F0 | 84 | — |
| UIRoleDialog | 0x269F0–0x26F48 | 1,368 | `sub_4A12F0` |
| 标量+pad | 0x26F48–0x26F68 | 32 | 4 dword 写 + 16B 无写（C） |
| gbVec3D[6] | 0x26F68–0x26FB0 | 72 | 6 次 gbVec3D ctor，步长 0Ch（B） |
| 不透明对象 | 0x26FB0–0x27048 | 152 | `sub_47CAD0`（无 vtable，写到 +0x90）（C） |
| 5×152 | 0x27048–0x27340 | 760 | `??_L` ×5，元素 0x98 |
| pad | 0x27340–0x27360 | 32 | — |
| 6×152 | 0x27360–0x276F0 | 912 | `??_L` ×6 |
| 复合块 1,944 | 0x276F0–0x29CE8 | 9,720 | `??_L` ×5，元素 0x798 = 3×152+6×248（C） |
| int | 0x29CE8–0x29CEC | 4 | ctor 尾写 |

**Σ = 171,244 = 0x29CEC**（生成器断言，见 §9）。

### 2.3 写界

- 全库对 `+29CE8h` 只有 3 处：`asm:193687`（ctor 写 0）、`asm:194407`（Reset/Init 写）、`asm:198069`（读）；
- `grep -nE "\[(esi|ecx|eax|edx)\+29C(E[C-F]|[F][0-9A-F])h\]"` → **0 命中**；
- 故对象尾 = 0x29CE8+4 = **0x29CEC**，与 alloc 完全一致。

## §3 与当前注解/census 的矛盾

| 项 | 当前注解/census | 二进制实测 | 结论 |
|---|---|---|---|
| size | `StateUI.json` 162,000；census 162,000 | alloc 0x29CEC=171,244 | 注解少 **9,244 B** |
| 第一个 UI 子对象 | `m_Frame` UIStatic@0x128 | ctor 第一个容器 @0x170 | 布局错位 0x48 |
| 粒子池 | `m_par UIParticle[16][7]`@0x12D4、`m_par2`@0x115D4 | 两个 `UIParticle[128]`@0x1388/0x13788 | 数量/类型/偏移均不同 |
| 状态区 | `m_State UIStatic[4]`@0x268EC | ctor 该区在 0x25C08/0x25CE0… | 布局不同 |
| 尾部 | 指针组 @0x277D8–0x278A8 | 真尾在 0x29CE8 | 注解尾部整段越界 |

⇒ 落位卡必须**按本 oracle 重建 known_members**；在旧 66 员上做增量会把两套布局混在一起。

## §4 洞面逐段表

### 4.1 当前 census（基于错尺寸，仅作对照）

| 段 | 长度 | 成因 |
|---|---:|---|
| 0x49–0x118 | 207 | 旧 m_isJusticeBook 与 m_IsMsg 之间 |
| 0x11254–0x115D4 | 896 | 旧 m_par 尾与 m_par2 间 |
| 0x21554–0x218D4 | 896 | 旧 m_par2 尾与 m_parRc 间 |
| 0x265CC–0x268EC | 800 | 旧 m_State 前 |
| 0x27778–0x277D8 | 96 | 旧尾指针组前 |

**合计 2,895 B / 5 段**（生成器断言）。这些段在新布局中不存在：例如 0x11254–0x115D4 落在真粒子池内部。

### 4.2 真布局洞面（本 oracle 目标）

真布局下“洞”只剩 ctor 不构造的对齐 pad，共 **6 段 / 297 B**：

| 段 | 长度 |
|---|---:|
| 0x11B0–0x11C0 | 16 |
| 0x25B88–0x25C08 | 128 |
| 0x25C37–0x25C48 | 17 |
| 0x26398–0x263AC | 20 |
| 0x2699C–0x269F0 | 84 |
| 0x27340–0x27360 | 32 |

**合计 297 B**（生成器断言）。若落位卡要求“洞面归零”，可把这些 pad 写成 `unsigned char[N] m_pad_*` 占位，但按命名铁律不建议：它们是 VC6 对齐填充，不是成员。

## §5 六列执行清单

> 证据等级：A=有分配点/写表；A-=类型由 ctor 构造点唯一确定、名字未证；B=有显式步长/尺寸；C=只有不透明块，不给类型/名字，标「实施时需补证」。

| 段偏移 | 长度 | 类型 | 拟用名 | 证据等级 | 证据指针 |
|---|---:|---|---|---|---|
| `0x00000` | 72 | UIListBox | —（bases 字段，不建成员） | A | ctor asm:193527 `call sub_43DCD0`；表 0x56AD20 |
| `0x00048` | 296 | 不透明头部 | 待补证 | C | ctor 写 `[58]=320`/`[5C]=258`；`[168]~[16D]` 五次 byte 写；无整块构造 |
| `0x00170` | 912 | UIFrameContainer[6] | 待补证 | A- | asm:193529/535/538/541/544/547 六次 `sub_4422E0` |
| `0x00500` | 3096 | UIImageButton[9] | 待补证 | A- | asm:193550..193574 九次 `sub_43A770`（表 0x56AC70 族，344B） |
| `0x01118` | 152 | UIFrameContainer | 待补证 | A- | asm:193577 `sub_4422E0` |
| `0x011B0` | 16 | 对齐 pad | — | — | 0x11B0 无构造，下一 ctor 0x11C0 |
| `0x011C0` | 456 | UIFrameContainer[3] | 待补证 | A- | asm:193580/584/586 三次 `sub_4422E0` |
| `0x01388` | 74752 | UIParticle[128] | 待补证 | A- | asm:193591 `push 80h`; `push 248h`; `??_L sub_4B4690/sub_4B47E0` |
| `0x13788` | 74752 | UIParticle[128] | 待补证 | A- | asm:193599 `push 80h`; `push 248h`; 同一对 ctor/dtor |
| `0x25B88` | 128 | 对齐 pad | — | — | 池尾 0x25B88，下一构造 0x25C08 |
| `0x25C08` | 47 | 不透明状态块 | 待补证 | C | asm:193699 起 `[25C08]/[25C10]/[25C14]` 清零；asm:193608 写 `[25C32..25C36]=07`；共 47B |
| `0x25C37` | 17 | 对齐 pad | — | — | 0x25C37 无构造，下一 ctor 0x25C48 |
| `0x25C48` | 152 | UIFrameContainer | 待补证 | A- | asm:193613 `sub_4422E0` |
| `0x25CE0` | 1720 | UIImageButton[5] | 待补证 | A- | asm:193621 `push 5`; `push 158h`; `??_L sub_43A770/sub_43A810` |
| `0x26398` | 20 | 对齐 pad | — | — | 0x25CE0+5*344=0x26398，下一 ctor 0x263AC |
| `0x263AC` | 760 | UIFrameContainer[5] | 待补证 | A- | asm:193629 `push 5`; `push 98h`; `??_L sub_4422E0/sub_442390` |
| `0x266A4` | 760 | UIFrameContainer[5] | 待补证 | A- | asm:193637 `push 5`; `push 98h`; 同一对 |
| `0x2699C` | 84 | 对齐 pad | — | — | 0x2699C 无构造，下一 ctor 0x269F0 |
| `0x269F0` | 1368 | UIRoleDialog | 待补证 | A- | asm:193642 `lea ecx,[esi+269F0h]; call sub_4A12F0` |
| `0x26F48` | 32 | 标量块+pad | 待补证 | C | ctor 写 `[26F48]=C2180000h`/`[26F4C]=3FE66666h`/`[26F50]=0`/`[26F54]=41400000h`；余 16B 无写 |
| `0x26F68` | 72 | gbVec3D[6] | 待补证 | B | asm:193647 `lea edi,[esi+26F68h]`；6 次 gbVec3D ctor，步长 0Ch |
| `0x26FB0` | 152 | 不透明对象 | 待补证 | C | asm:193658 `lea ecx,[esi+26FB0h]; call sub_47CAD0`（无 vtable，写字段至 +0x90） |
| `0x27048` | 760 | UIFrameContainer[5] | 待补证 | A- | asm:193663 `push 5`; `push 98h`; `??_L sub_4422E0/sub_442390` |
| `0x27340` | 32 | 对齐 pad | — | — | 0x27048+5*152=0x27340，下一 ctor 0x27360 |
| `0x27360` | 912 | UIFrameContainer[6] | 待补证 | A- | asm:193671 `push 6`; `push 98h`; 同一对 |
| `0x276F0` | 9720 | 复合块 1944B | 待补证 | C | asm:193679 `push 5`; `push 798h`; `??_L sub_483280/sub_483300`（元素=3×152+6×248） |
| `0x29CE8` | 4 | int | 待补证 | B | ctor 尾 `mov [esi+29CE8h],ebx` |

## §6 横向对照（与 #115/#117/#124/#143/#155）

| 本类段 | 尺寸 | 已知同族 | 对照结论 |
|---|---:|---|---|
| UIFrameContainer | 152 | #115/#117/#143/#155 均为 `UIFrameContainer 152` | 一致 |
| UIImageButton | 344 | #117 的 392=344+48（元素+子块）；#124 的 344B 按钮族（表 0x56AC70） | 一致，写 344 不是 392 |
| UIParticle | 584 | #39/#132 MainPropUI 用 `UIParticle 584` | 一致；128×584=74,752 |
| UIRoleDialog | 1368 | #96/#115 均 `UIRoleDialog 1368` | 一致 |
| gbVec3D | 12 | 常见值类型 | 一致（6×12=72） |
| UIPushButton | 248 | #108 LineupUI 有 `248` 按钮 | 本类复合块内 6×248，按元素内部处理，不单列成员 |
| 复合块 | 1,944 | 无同类已知类 | 元素=3×152+6×248，自洽；**不命名、不给类型（C）** |

## §7 共用构建层（不得私有命名）

以下函数是跨类共用构建层，落位时只能通过成员类型表达，**不得**在 StateUI 里另造私有子对象名：

- `sub_4422E0` / `sub_442390`：UIFrameContainer 152（ctor/dtor）
- `sub_43A770` / `sub_43A810`：UIImageButton 344（ctor/dtor，表 0x56AC70 族）
- `sub_4A12F0`：UIRoleDialog 1368
- `sub_4B4690` / `sub_4B47E0`：UIParticle 584（ctor/dtor）
- `sub_4422E0` 同族的 `sub_43DCD0`：UIListBox 72（基类）

## §8 验收检查点（落位卡逐条勾）

1. `grep -c "push    29CECh" original/PAL3.exe.asm` = **1**，且 `asm:240485 call sub_482ED0`、`asm:240496 [2AFB8]` 对得上。
2. `StateUI.json binary_size` 改为 **171244**（0x29CEC），与 ctor 27 段和一致。
3. 落位后 `census_class(StateUI)` 的段和必须=171,244，且无成员越过 0x29CEC。
4. 真布局 6 段 pad 合计 **297B**；若写成占位字节，脚本断言仍为 297B。
5. 类型族必须使用 152/344/584/1368/12，不得出现 `uchar[N]` 私有切片替代已证构造对象。
6. 旧 66 员必须整表替换；落位后 `known_members` 数=本清单可建成员数（基类 1 + 结构段），不得保留 `m_par[16][7]`/`m_State@0x268EC` 等旧偏移。
7. 共用层函数名不得进入成员名；C 段只写「待补证」，不得编造名字。
8. 生成器连跑两遍输出一致（本报告 `TABLE_MD5 cb2250720bae68caa829f29165715c95`）。

## §9 生成器与复现

```bash
cd /home/peng/workspace/PAL3Decomp
python3 docs/audit/2026-11-27-r8-batch1-oracle-7-gen.py | tee /tmp/oracle7.a
python3 docs/audit/2026-11-27-r8-batch1-oracle-7-gen.py | tee /tmp/oracle7.b
diff /tmp/oracle7.a /tmp/oracle7.b          # 期望无输出
```

断言：alloc=1、27 段 Σ=171244、6 pad Σ=297、census 5 段 Σ=2895、注解 size=162000；任一不满足即非零退出。

## §10 只读自证

- 新增：`docs/audit/2026-11-27-r8-batch1-oracle-7.md`、`docs/audit/2026-11-27-r8-batch1-oracle-7-gen.py`（均 `??`）。
- 未改 `data/annotations/`、`pal3/src/`、`data/status/`；未跑 apply/export/codegen/probe/match。
- 工作树其它 M 文件为他人既有改动，与本卡无关。

## §11 未决

1. **scope 扩展**：StateUI 不在 #113 top-12 内（census 排第 15），按「第 7 位 blocked 后顺延」选取，需 PMO 追认后才可开落位卡。
2. **命名**：所有构造段的成员名均未证，清单只给类型不给名；落位卡需另做命名取证（尤其 0x48 头部、0x25C08 状态块、0x26F48 标量块）。
3. **旧注解来源**：`StateUI.json` 的 66 员/162,000 与 ctor 不同源，建议落位卡一并记录来源（PDB 旧版/旧推断），避免再用旧布局做增量。
4. **复合块 1,944B**：元素=3×152+6×248 已在二进制内闭合，但其语义（哪种面板）未证，保持 C 级。
