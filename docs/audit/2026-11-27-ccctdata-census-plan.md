# CCCTData 430,256B interim 语义普查方案（切分 + 证据入口 + 分批）

- 卡：#103 `tsk_01M8DDH5EH4SHSWBH3721Q`
- 写面：`docs/audit/`
- 性质：只读方案；未改 annotation、未跑管线
- 依据：#46 `docs/audit/2026-11-27-ccctdata-430k-hole-census.md`、#89 的 interim 改动、PDB `data/pdb/pdb_export.json`、`original/PAL3.exe.asm`、当前 `CCBCamControl.json`/`CCCTData.json`

## §0 结论（先看五条）

1. **430,256B 不是 CCCTData 的独立实例**：#46 已证唯一分配点 `asm:379982 push 690B0h` → `sub_5052E0`（CCBCamControl ctor）→ 存 `CCBStage+0x10`；CCCTData 只是该实例内的 union 视图（PDB：`CCBCamControl union 430256` 含 `m_CCT: CCCTData @0`；`CCCTData union 430000` 3 员）。
2. **可闭合切分只有 4 段**：`tagCCT[2000]` 408,000 + `m_bPoolInUse[2000]` 2,000 + `m_nCCTIndex[100][50]` 20,000 + CCBCamControl 尾部标量区 256 = **430,256**（脚本断言通过）。
3. **三段边界有三重独立证据**：ctor `sub_504E30` 的 `rep stosd` 计数（0x18E70/0x1F4/0x1388 dwords）、Save `sub_504E70` 的 `_fwrite` 尺寸（639C0h/7D0h/4E20h）、Load `sub_504F40` 的 `Read` 尺寸（同三值）——三处互相闭合，不靠“约”。
4. **430,256 里能算“已建模待正名”的只有 382,244B**；22,000B 是构造但未建模（两数组），26,012B 是真未构造候选（元素内 13B×2000 + 尾部 12B），必须先做无写点扫描再决定是否承认，不能造成员。
5. **本方案与 #46 不矛盾**：#46 的“并档后删档”路线继续有效；本方案只补“并档前先把 430,256 的内部语义切清楚”，并解决 #46 §8-4 的维度次序未决（见 §3.4）。

## §1 顶层切分（段长求和 = 430,256）

脚本断言（已跑）：

```text
segs [(0x0, 408000), (0x639c0, 2000), (0x64190, 20000), (0x68fb0, 256)] sum 430256 0x690b0
OK
```

| 段 | 偏移 | 长度 | 内容 | 证据入口（asm 行号 + 写入/读取形态） | 预计档位 | 闭合判据 |
|---|---:|---:|---|---|---|---|
| S1 | 0x0 | 408,000 | `tagCCT[2000]`，元素 stride **0xCC**（204B） | ctor `sub_504E30`：`asm:394256 mov ecx,18E70h` + `asm:394259 rep stosd`（0x18E70×4=408,000）；Save `asm:394337 push 639C0h` / Load `asm:394427 push 639C0h`；元素初始化 `sub_504DD0`：`asm:394215 mov edx,7D0h`、`asm:394236 add eax,0CCh` | A（边界/尺寸） | 2000×204=408,000；Save/Load 同值 |
| S2 | 0x639C0 | 2,000 | `m_bPoolInUse[2000]` 每槽 1B | ctor `sub_504E30`：`asm:394262 mov ecx,1F4h` + `asm:394264 lea edi,[edx+639C0h]` + `rep stosd`（0x1F4×4=2,000）；Save/Load `7D0h`（asm:394342/394433）；写 `mov byte [idx+639C0h],1/0`（asm:394512/394606/394708/394758）；读 `mov bl,[eax+639C0h]`（asm:394812） | A（边界）+ B（语义） | 2000×1=2,000；填充值 0 |
| S3 | 0x64190 | 20,000 | `m_nCCTIndex[100][50]`（int，元素索引表） | ctor `sub_504E30`：`asm:394266 mov ecx,1388h` + `asm:394268 or eax,0FFFFFFFFh` + `asm:394269 lea edi,[edx+64190h]` + `rep stosd`（0x1388×4=20,000，填 −1）；Save/Load `4E20h`（asm:394348/394440）；写 `mov [edi+edx*4],esi`（asm:394510）；下标公式 `T+50L+102500`（asm:396052–396057、397850–397855） | A（边界）+ B（语义） | 100×50×4=20,000；填充值 −1 |
| S4 | 0x68FB0 | 256 | CCBCamControl 尾部标量/几何区（PDB 26 员） | ctor `sub_5052E0`：`asm:394886 mov [esi+68FB0h],eax` 起逐个写；dtor `sub_505930` 写界 max 0x690AC；PDB `m_pStage@430000 … m_bCircleEndSelected@430254` | A（成员偏移）+ B（语义） | 0x690B0−0x68FB0=256；分配 0x690B0 闭合 |

**S4 内部已知洞**：census `CCBCamControl` 报 `0x68FC4–0x68FD0` 12B（`m_fp@0x68FC0` 4B 与 `m_nCurList@0x68FD0` 之间），属 S4 内部、未建模。

## §2 S1 的元素级子切分（408,000B）

`tagCCT` 元素 204B，PDB 51 员；按字段族切 5 段（每段长度 = 元素内字节数 × 2000）：

| 子段 | 元素内偏移 | 每元素 | ×2000 | 内容（PDB 字段） | 证据入口 | 档位 |
|---|---:|---:|---:|---|---|---|
| G1 头 | 0x00–0x1F | 32B | 64,000 | `fp`@0x00、**0x04–0x0F 无字段(12B)**、`dwID`@0x10、`bValid/bExecuted/bFinished/bSplice`@0x14–0x17、`fStartTime`@0x18、`fExpectTime`@0x1C | Load 整段读入（asm:394427）；Init 读 `+0x16`（asm:396082） | A 边界；字段 B |
| G2 相机位 | 0x20–0x57 | 56B | 112,000 | `StartPos`@0x20(24B)、`EndPos`@0x38(24B)、`nStartCam`@0x50、`nEndCam`@0x54 | ctor `sub_504DD0` 清 `+0x20..+0x4F`：2000×12 dwords=**96,000B**（asm:394218–394236） | A |
| G3 模式旗标 | 0x58–0x67 | 16B | 32,000 | `bStartCamValid`@0x58 … `bPosTrace`@0x66、**0x67 无字段(1B)** | Init 读 `+0x5C/+0x5D/+0x5E`（asm:396097/396105/396113）；InsertTask 读 `+0x59/+0x5A/+0x5B`（asm:397870/397874/397878） | B |
| G4 运动参数 | 0x68–0xBF | 88B | 176,000 | `nTraceRole`@0x68、`fStartSpeed`@0x6C … `fEndFOV`@0xB4（PDB 108–180） | 访问扫描待做（UpdateCamera `sub_5044C0` 用**元素指针**读 `[eax+0..0x14]`，不是 this 偏移，asm:393350–393360） | B/C |
| G5 轨迹/保留 | 0xC0–0xCB | 12B | 24,000 | `fStartTracePosX/Y/Z`@0xC0–0xC8、`dwReserved[2]`@0xC4–0xCB | PDB 成员；`dwReserved` 语义未证 | B/C |

脚本断言：64,000+112,000+32,000+176,000+24,000=**408,000**。

## §3 三档分类（430,256 全覆盖）

| 档 | 字节 | 组成 | 判据 | 处置 |
|---|---:|---|---|---|
| (a) 真未构造候选 | **26,012** | S1 元素内 `0x04–0x0F`(12B) + `0x67`(1B) 共13B×2000=26,000；S4 `0x68FC4–0x68FD0` 12B | 无 PDB 成员；需按“元素基址 + 偏移域”扫描写点；若确为 0，则承认未构造/对齐留白 | 写“未构造”，**不造成员**；扫描面与零命中写到报告 |
| (b) 构造但未建模 | **22,000** | S2 2,000 + S3 20,000 | ctor `rep stosd` 计数 + Save/Load 尺寸 + 读写形态三证 | 先建数组级成员，再逐字节/逐槽语义 |
| (c) 已建模待正名 | **382,244** | S1 已覆盖字段 191B×2000=382,000；S4 已覆盖 244B | PDB 51 员与 CCBCamControl 26/28 员已建，但名字来自 PDB，需二进制访问形复核 | 逐字段证据表；名字不硬认 |

求和：26,012+22,000+382,244=**430,256**。

### 3.1 (b) 的 ctor 建链求和独立验证法

1. 认链：`sub_5052E0`（CCBCamControl ctor）→ `asm:394847 call sub_504DD0`（池初始化）→ `sub_504DD0` 内 `asm:394252 call sub_504E30`（三数组填充）→ `asm:394276 call sub_504E60` → `sub_504E60` 内 `call sub_504F40`（Load 覆盖）。
2. 读计数：`sub_504E30` 三条 `rep stosd` 前分别 `mov ecx,18E70h / 1F4h / 1388h`；×4 得 408,000 / 2,000 / 20,000。
3. 对目标：与 S1/S2/S3 长度逐一相等（本报告 §1 已断言）；三条基址分别是 `edx` / `[edx+639C0h]` / `[edx+64190h]`，与三段偏移相等。
4. 对元素：`sub_504DD0` 循环 2000 次、步长 0xCC、每次清 12 dwords（+0x20..+0x4F）=96,000B，恰为 G2 的相机位部分；这证明“池元素只清相机位，其他字段由 Load/Init 填”，不是整元素清 408,000。
5. 对分配：`push 690B0h`（asm:379982）与 408,000+2,000+20,000+256=430,256 闭合。

### 3.2 S2 语义

- 填充值 0；写点 `byte [idx+639C0h]=1/0` 出现在 `sub_505060`（asm:394512）、`sub_5050D0`（394606）、`sub_505180`（394708）、`sub_5051E0`（394758）；读 `sub_5052C0`（394812）。
- 语义：每槽 1B 的“池槽占用标记”，与 S3 的索引表配套（分配槽→置1；释放→置0）。

### 3.3 S3 语义

- 填 −1（空槽）；写 `mov [edi+edx*4],esi`（asm:394510，`esi`=元素序号）⇒ 索引表存“元素序号”。
- 下标公式（Init `sub_5061A0` asm:396052–396057；InsertTask `sub_5075E0` asm:397850–397855）：
  `idx = T + 50*L + 102500`，地址 `= 0x64190 + 4*idx`。
  ⇒ 外层 L（0..99 列表），内层 T（0..49 任务）。

### 3.4 解决 #46 §8-4：维度次序

- 公式 `addr = base + 4*(T + 50*L)` ⇒ 声明应为 `int[100][50]`（L 外、T 内，T 步长1）。
- PDB 写 `int[50][100]`（T 外、L 内）与公式不符，属 PDB 维度次序反写；**注解 `int[100][50]` 正确**，实施时不要按 PDB 改。

## §4 分批执行建议（4 批）

| 批 | 范围 | 写面 | 前置依赖 | 验收口径 |
|---|---|---|---|---|
| **B1（第一批）** | **S2+S3：0x639C0–0x68FB0，22,000B** | `data/annotations/structs/CCBCamControl.json`、`docs/` | 无（本报告已给三证） | 两数组按 A 级证据落成员；census 该两段洞 0；全库洞面降 22,000B（实测，不引用“约”）；sizeof 不变 |
| B2 | S1 字段语义：G1–G5 共 382,000B（已覆盖部分） | `CCBCamControl.json`、`tagCCT.json`、`docs/` | B1 完成后确认 `m_CCT` 视图命名 | 51 字段逐条给访问形（读写点+行号）；无证据的字段留 C 级并标待核；不造名 |
| B3 | S1 元素内 13B×2000 + S4 12B = 26,012B | `docs/`（先只读扫描） | B2 的元素基址/偏移域声明 | 按“元素基址 `this+0xCC*i` + 偏移域”扫描；0 写点则承认未构造/留白；有写点则补成员并升档 |
| B4 | 并档/正名/回归：`CCBCamControl.m_CCT` inline union、15 方法迁入、7 条污染方法退回 402,824B 挂账、CCCTData 独立档删除或 typedef | `CCBCamControl.json`、`CCCTData.json`、`functions/`、`globals`、生成树兼容 | B1–B3 + #46 路线批准 | loop 全链：apply/export/codegen/probe/match；S2/L1 不回退；census 从 430,256→0 是**账面**下降，报告须写“非字节修正”；101 处 `CCCTData` 引用有处置清单 |

**第一批为什么选 S2+S3**：

1. 边界最硬：ctor `rep stosd` 计数（0x1F4、0x1388）与 Save/Load 尺寸（7D0h、4E20h）两套独立证据完全一致；
2. 形态最简单：一个是 1B/槽标记，一个是 4B/槽索引，没有 204B 元素内的字段歧义；
3. 收益/风险比最高：22,000B 一次闭合，占 430,256 的 5.1%，且不动 408,000B 的池区，回归面最小；
4. 为 B2 提供基座：S3 的 `idx=T+50L+102500` 公式是 B2 里 InsertTask/SwapTask 访问元素的前置。

## §5 与 #46 的对账

| #46 结论 | 本方案 | 是否推翻 |
|---|---|---|
| CCCTData 无独立实例，430,256 属 CCBCamControl | 同 | 否 |
| CCCTData 是内嵌 union，尺寸 430,000、3 员 | 同；#89 后来把注解改成单 `_tail_000 char[430256]`，本方案 B4 恢复 `m_CCT` 视图 | 否（#89 是 interim 过渡，不是新结论） |
| 100% 洞机制=零成员+尺寸抄外层 | 同；本方案把“洞”拆成 (a)26,012/(b)22,000/(c)382,244 | 否 |
| 402,824B 是另一对象 | 同；本方案不碰 | 否 |
| 并档后删档 | 同；本方案加“并档前先切语义”的前置批次 | 否 |
| §8-4 维度次序未决 | **解决**：`int[100][50]` 正确，PDB 反写 | 补证，非推翻 |

## §6 未决

1. S1 G4 运动参数的逐字段访问形尚未扫（`UpdateCamera` 用元素指针，需先定 `eax` 来源）；B2 卡内完成。
2. S1 元素内 13B 与 S4 12B 是否为真未构造，需 B3 的零写点扫描确认；本方案只给候选档。
3. B4 并档涉及 101 处 `CCCTData` 引用与生成头，需单独实施卡，不在本方案内执行。

## §7 只读自证

- 本卡仅新增本文档；`git status --short docs/audit/` 显示 `?? docs/audit/2026-11-27-ccctdata-census-plan.md`。
- 未改 `data/annotations/`、`data/status/`、`pal3/src`；未跑 `pipeline/cli.py` 任何子命令。
- 引用行号均取自 `original/PAL3.exe.asm` 当前工作树；段长断言脚本见 §1。

## §8 复现命令

```bash
grep -n "sub_504E30\|sub_504DD0\|sub_504E70\|sub_504F40" original/PAL3.exe.asm | head
sed -n '394252,394270p' original/PAL3.exe.asm   # ctor 三数组填充
sed -n '394330,394352p' original/PAL3.exe.asm   # Save 尺寸
sed -n '394420,394450p' original/PAL3.exe.asm   # Load 尺寸
python3 - <<'PY'
segs=[(0x0,0x639C0),(0x639C0,0x7D0),(0x64190,0x4E20),(0x68FB0,0x100)]
print(sum(l for _,l in segs)); assert sum(l for _,l in segs)==430256
PY
```
