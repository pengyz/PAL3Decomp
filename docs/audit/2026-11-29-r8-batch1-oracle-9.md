# R8 第九类 oracle：`UITitle_YXXX`（3,832B）+ 六列执行清单

- 卡：`tsk_01M8JGKVS4R6X1RJX3H7HB`（只读，写面 `docs/audit/`）
- 生成时间：2026-11-29 10:15（本机）
- 数据源：`data/status/struct_holes_20261125.json`（mtime 2026-11-27 12:08:13）；`original/PAL3.exe.asm`
- 口径：census v3 对齐感知；洞字节=成员间/尾部 pad 扣除后的溢出，vptr 槽 [0,4) 豁免
- 性质：只读取证，未改 annotation / `pal3/src` / `data/status`，未跑 loop

## §0 一分钟结论

1. **本卡对象改为 `UITitle_YXXX`（#113 扩展序位 22）**。复核发现它并非“无 alloc、无 ctor”：`push 0EF8h` 全库唯一（`asm:122463`），`122471 call sub_47DCA0` 就是 ctor。它比 `JusticeBookUI`（位 23）更靠前且可开，故按候选顺序取 YXXX；JusticeBookUI 顺延。
2. **尺寸 3,832=0xEF8 与注解一致**，无尺寸矛盾；本卡要解决的是“census 7 段/1,648B 是否真洞”。
3. **三证**：alloc 唯一 `push 0EF8h`（1 次，`asm:122463`）；ctor `sub_47DCA0` 七段首尾相接 Σ=3,832；类内写界到 `[esi+0EF6h]`（ctor 止于 0xEF0，`EF5/EF6` 由方法写），`[esi+0EF7h]` 及以上全库 0 命中。
4. **census 7 段没有一段是“构造覆盖内真无证据”**：6 段各 8B 是注解 `UIStatic` 链错位留下的占位缝，归入 header 段；1 段 1,600B 拆三段：0x8B8–0x998（224B，第 5 个 UIButton 尾部）+0x998–0xEF0（1,368B，`UIRoleDialog`）+0xEF0–0xEF8（8B tail，方法写读）。正确重建后 census 洞→0。
5. **六列 7 段=A5+B1+C1**；常量/算术列本类 0 段（无独立常量块），C 段不给类型；bases 注解 `UIFrameWnd@0` 与 ctor 首调 `sub_43DCD0`（UIListBox）冲突，本卡只报不改。

## §1 候选清单（本卡重跑 23 行，逐行实测）

来源：#113 `docs/audit/2026-11-27-r8-candidate-list.md` §1 top-12 + §2.3 补充；扩展位 13–23 由本卡按 `tools/r7_check/check_class.py` ORACLE 表 + census 重排。`push` 列用 `grep -icE "push +0?<HEX>h"` 实测；`alloc` 写命中的 asm 行；`状态`写已交付卡号/blocked 原因。

| # | 类 | 尺寸 | push 命中 | alloc（asm 行） | 状态 | 依据 |
|---:|---|---:|---:|---|---|---|
| 1 | `MagicUI` | 267,300 | 0 | — | blocked：合成类应删 | #7 判“C 合成类应删” |
| 2 | `CG_UI` | 39,240 | 0 | — | blocked：无实例 | 预检 §2.2，`push 9948h` 0 |
| 3 | `DealData` | 833,340 | 0 | — | blocked：尺寸矛盾 | 全局仅 200,096B |
| 4 | `UIScenePanel` | 14,236 | 1 | 123205 | 已落位 #120（oracle #117） | 本卡重跑计数 |
| 5 | `MainEquipUI` | 209,008 | 1 | 183233 | 已落位 #134（oracle #132） | 同上 |
| 6 | `PalScriptMgr` | 9,516 | 0 | — | blocked：实例形式未证 | 预检 §2.3 |
| 7 | `ScriptSystem` | 8,704 | 7 | — | blocked：alloc 不唯一 | `push 2200h`×7 |
| 8 | `UITitle` | 9,520 | 0 | — | 已落位 #145（oracle #143） | 内嵌于 UIGameFrm+0x1394 |
| 9 | `CCBRoleState` | 20,568 | 1 | 118489 | 已落位 #116（oracle #115） | #76 三证 |
| 10 | `CCBUIPanel` | 22,112 | 1 | 123627 | 已落位 #128（oracle #124） | 同上 |
| 11 | `RoleSystem` | 8,704 | 7 | — | blocked：alloc 不唯一 | `push 2200h`×7 |
| 12 | `UITitle_QCYM` | 17,676 | 0 | — | blocked：无 ctor | 预检 §2.3 |
| 13 | `CameraCtrl` | 4,088 | 2 | — | blocked：alloc 非唯一 | 本卡计数 |
| 14 | `CEffMgr` | 43,312 | 3 | — | blocked：ctor 双调用 | 本卡计数 |
| 15 | `UITitle_ArcSave` | 4,004 | 1 | 123322 | 已落位 #191（oracle #187） | alloc `push 0FA4h` 全库唯一 |
| 16 | `TaskBookUI` | 143,672 | 0 | — | blocked：无 alloc | 本卡计数 |
| 17 | `ComposeUI` | 3,896 | 0 | — | blocked：无 alloc | 本卡计数 |
| 18 | `ScriptSystemData` | 4,128 | 0 | — | blocked：无 alloc | 本卡计数 |
| 19 | `UIBigMap` | 10,248 | 0 | — | blocked：无 alloc | 本卡计数 |
| 20 | `gbEffectMgr` | 2,088 | 0 | — | blocked：无 alloc | 本卡计数 |
| 21 | `BBTY` | 5,252 | 0 | — | blocked：无 alloc | 本卡计数 |
| 22 | **`UITitle_YXXX`** | **3,832** | **1** | **122463** | **本卡对象** | alloc+ctor 均命中 |
| 23 | `JusticeBookUI` | 56,192 | 1 | 445047 | 顺延（本卡已做完三证，未交付） | 位 23 |

> 计数命令与输出见 §7。位 13–21 的“无 alloc/计数不足”都是本次重跑结果，不是沿用旧文档。

## §2 对象三证（`UITitle_YXXX`）

### 2.1 分配点

- `asm:122463 push 0EF8h ; Size`；`122467 call ??2@YAPAXI@Z`；`122471 call sub_47DCA0`。
- 分配立即数全库唯一（计数 1）；无第二个 `0EF8h` 分配点。

### 2.2 ctor `sub_47DCA0` 七段（首尾相接，Σ=3,832）

| # | 段 | 起点 | 终点 | 长度 | 证据（asm 行） |
|---:|---|---:|---:|---:|---|
| 1 | base `UIListBox` | 0x0 | 0x48 | 72 | `186169 call sub_43DCD0` |
| 2 | header | 0x48 | 0x188 | 320 | `186171 [48]=off_56A9C0`、`186173 [4C]=0`、`186176 [60]=320h`、`186177 [64]=258h`、`186179 [180]=0`、`186180 [184]=0` |
| 3 | `UITextArea@0x188` | 0x188 | 0x248 | 192 | `186181 call sub_444F60`（ecx=`esi+188h`） |
| 4 | `UIFrameContainer@0x248` | 0x248 | 0x2E0 | 152 | `186184 call sub_4422E0`（ecx=`esi+248h`） |
| 5 | `5×UIButton@0x2E0` | 0x2E0 | 0x998 | 1,720 | `186191 ??_L(2E0h,158h,5,43A770,43A810)`=5×344 |
| 6 | `UIRoleDialog@0x998` | 0x998 | 0xEF0 | 1,368 | `186194 call sub_4A12F0`（ecx=`esi+998h`） |
| 7 | tail | 0xEF0 | 0xEF8 | 8 | ctor 不写；方法写 `[EF5]/[EF6]`（`186592/186593`、`186719/186720`、`186872`、`186906`、`186934/186935`） |

- 段和：72+320+192+152+1,720+1,368+8=**3,832=0xEF8**，与 alloc 立即数一致。生成器断言 `SEGMENTS 7 SUM 3832 0xef8`。

### 2.3 写界

- ctor 写止于 `0xEF0`（`UIRoleDialog` 子构造 `0x998+0x558=0xEF0`）；ctor 的两处 vtable 写是 `186196 [esi]=off_56B8A4`、`186197 [esi+48h]=off_56B898`，与 tail 无关；`EF5/EF6` 两 byte 由方法写，ctor 不写。
- 方法访问：`186592/186593 [EF5]/[EF6]`、`186719/186720 [EF5]/[EF6]`、`186872 [EF6]`、`186906 [EF6]`、`186934/186935 [EF5]/[EF6]`、`186545 lea ebx,[EF0]`、`452584 lea ecx,[EF0]`。
- `grep -cE "\[esi\+0?EF7h\]|\[esi\+0?EF8h\]"`=**0**：没有越过 0xEF8 的访问，边界闭合。
- `186196/186197` 两次 vtable 写：先写 `off_56B8A4`（主表），再写 `[esi+48] = off_56B898`（子对象表）；与注解 `vtable:0x56B8A4` 一致。

## §3 census 7 段/1,648B 逐段处置

| # | 区间 | B | 类型 | 处置 |
|---:|---|---:|---|---|
| 1 | 0xF0–0xF8 | 8 | 注解占位缝 | 注解 `m_OutFrameT UIStatic@0x58` 到 0xF0 止、下一员 0xF8；ctor 实际 header 段 0x48–0x188 连续覆盖，本段并入段 2（C） |
| 2 | 0x190–0x198 | 8 | 注解占位缝 | 同上（`m_OutFrameR@0xF8`），并入段 2 |
| 3 | 0x230–0x238 | 8 | 注解占位缝 | 同上（`m_OutFrameL@0x198`），并入段 2 |
| 4 | 0x2D0–0x2D8 | 8 | 注解占位缝 | 同上（`m_OutFrameB@0x238`），并入段 2 |
| 5 | 0x370–0x378 | 8 | 注解占位缝 | 同上（`m_background@0x2D8`），并入段 2 |
| 6 | 0x410–0x418 | 8 | 注解占位缝 | 同上（`m_title@0x378`），并入段 2 |
| 7 | 0x8B8–0xEF8 | 1,600 | 注解错位假洞（三段） | 0x8B8–0x998=224B 在第 5 个 `UIButton` 尾部（0x2E0+5×344=0x998）；0x998–0xEF0=1,368B 为 `UIRoleDialog`；0xEF0–0xEF8=8B 为 tail（`EF5/EF6` 有方法写读） |

- 段和：8×6+1,600=**1,648**；与 census `hole_bytes` 一致（生成器断言 `HOLES 7 SUM 1648`）。
- **真洞 0**：构造覆盖到 0xEF8；0xEF0–0xEF8 的 8B 不是空白，`EF5/EF6` 两个 byte 被方法置 0/1 并读。
- 1,600B 的成因：注解把 `m_exit/m_ZZRY/m_XGWZ/m_WordBk` 四个 `UIButton/UIStatic` 从 0x418 一路排到 0x8B8 结束，而 ctor 实际在 0x998 起构造 1,368B 的 `UIRoleDialog`；两者不是同一布局。

## §4 六列执行清单（7 段）

列定义：`# | 起点-终点 | 长度 | 类型 | 拟用名（A 才允许定名） | 依据/待证`。B/C 不给正式类型；C 只写“构造未覆盖/待证”。

| # | 区间 | 长度 | 类型 | 拟用名 | 依据/待证 |
|---:|---|---:|---|---|---|
| 1 | 0x0–0x48 | 72 | A | base `UIListBox` | ctor `186169 call sub_43DCD0`；注解 bases 写 UIFrameWnd，实测不符 |
| 2 | 0x48–0x188 | 320 | C | 不命名（header 复合区） | 只证到 `[48]` 子对象表、`[4C]`、`[60]=800`、`[64]=600`、`[180]`、`[184]`；其余待证 |
| 3 | 0x188–0x248 | 192 | A | `m_prompt`（`UITextArea`） | `186181 sub_444F60`，152B 成员尺寸，ecx=`esi+188h` |
| 4 | 0x248–0x2E0 | 152 | A | `m_frame`（`UIFrameContainer`） | `186184 sub_4422E0`，ecx=`esi+248h` |
| 5 | 0x2E0–0x998 | 1,720 | A | 5 个 `UIButton`（逐个待命名） | `186191 ??_L(2E0h,158h,5)`；元素 344B |
| 6 | 0x998–0xEF0 | 1,368 | A | `m_dialog`（`UIRoleDialog`） | `186194 sub_4A12F0`，ecx=`esi+998h` |
| 7 | 0xEF0–0xEF8 | 8 | B | 待证（`EF5/EF6` 两 byte 有写读） | `186592/186593`、`186719/186720`、`186872`、`186906`、`186934/186935` |

- 本类没有独立常量段（无 `mov [esi+imm], const` 的独立数据区），故“常量/算术”列 0 段。
- 5 个按钮的逐个语义未定：只证到 `??_L` 的 5 个元素与 344B 步长，未把 `m_exit/m_ZZRY/m_XGWZ` 等注解名硬套到具体槽位。

## §5 与前八类的不一致（7 条）

1. 尺寸与 alloc 一致（3,832=0xEF8），不像 #196 原对象 JusticeBookUI 那样有“注解多算”问题；本类问题全在布局。
2. bases 注解 `UIFrameWnd@0` 再次与 ctor 首调 `sub_43DCD0`（UIListBox）冲突；与 #187 `UITitle_ArcSave`、#196 前身同类。
3. 6 段 8B pad 把 `UIStatic` 152B 链的尾部对齐误记成洞；前八类多见“注解成员少算”导致，本类是“成员位置整链错位”。
4. 1,600B 大段假洞跨三类对象：224B 在第 5 个 `UIButton` 尾部、1,368B 在 `UIRoleDialog`、8B 在 tail；注解布局把四个按钮/静态排到 0x8B8，掩盖了这段真实结构。
5. tail 8B 不是 pad：`EF5/EF6` 两个 byte 有方法读写，属 B 段；前八类 tail 多为纯 pad 或未覆盖。
6. 子对象表 `[esi+48]=off_56B898` 与主表 `off_56B8A4` 双表并存，与 `UITitle_ArcSave`（vtable 0x56B850）结构同族。
7. 本类无独立常量段，六列“常量/算术”为空；`UIListBox` 内嵌类常见，但本类同时有独立 alloc，属“可独立分配的内嵌形态”。

## §6 施工建议与风险（一句可判定）

**建议**：按 §4 把段 1/3/4/5/6 落为 A（`UIListBox` base + `UITextArea` + `UIFrameContainer` + 5×`UIButton` + `UIRoleDialog`），段 7 留 B 待证，段 2 留 C；同时把 bases 从 `UIFrameWnd` 改为 `UIListBox`。**判据**：改后 census 该类 7 段/1,648B 必须归零，且 `loop --expect-s2` 不回退；bases 改动必须与 ctor 首调一致。

风险：
- 5 个按钮的语义名未定，若一次性硬命名会触碰命名铁律；建议先落类型与偏移，名字另开小卡。
- bases 改动会影响继承链上的 `m_` 成员解析；需在改后跑 `loop` 与 `match`，确认 L1 不回退。
- 段 2 的 `[60]=800/[64]=600` 是尺寸而非指针，若被误当成员指针会引入错误类型。

## §7 复现命令与原样输出（只读）

```bash
cd /home/peng/workspace/PAL3Decomp
grep -icE "push +0?EF8h" original/PAL3.exe.asm          # 1
grep -nE "push +0?EF8h" original/PAL3.exe.asm           # 122463
grep -cE "\[esi\+0?EF7h\]|\[esi\+0?EF8h\]" original/PAL3.exe.asm   # 0
python3 docs/audit/2026-11-29-r8-batch1-oracle-9-gen.py
# SEGMENTS 7 SUM 3832 0xef8
# HOLES 7 SUM 1648
# TABLE_MD5 3fd8c1beeb2997fde3362053bf83e1f5
```

23 行 push 计数（同一命令批量跑）：

```text
41424 0 | 9948 0 | CB6BC 0 | 379C 1 | 33070 1 | 252C 0 | 2200 7 | 2530 0
5058 1 | 5660 1 | 450C 0 | FF8 2 | FA4 1 | A930 3 | 23138 0 | F38 0
1020 0 | 2808 0 | 828 0 | 1484 0 | EF8 1 | DB80 1
```

## §8 未决（3 条）

1. 5 个 `UIButton` 的逐个语义（退出/左右/确认/取消等）未证：需要各自回调/文本初始化点，另开小卡。
2. header 段 0x48–0x188 内除 6 个已写点外的 314B 未逐字段证；本卡只给 C。
3. `m_WordBk@0x820` 等注解名在 ctor 中无对应写点，是否属于“注解借用他类成员”需与 #187 的 ArcSave 对照后再定。

## §9 只读自证

- 本卡仅新增/重写 `docs/audit/2026-11-29-r8-batch1-oracle-9.md` 与 `...-gen.py`；`data/annotations/`、`pal3/src/`、`data/status/` 无 diff。
- 未跑 apply/export/loop/match；未改任何 annotation；`git status --short` 仅这两个文件。

## §10 自检检查点（7 条）

1. **alloc 唯一**：`grep -icE "push +0?EF8h"`=1；行号 `122463`；`122471 call sub_47DCA0`。计数≠1 则本卡不成立。
2. **ctor 段和**：七段 72+320+192+152+1,720+1,368+8=3,832；生成器断言 `SEGMENTS 7 SUM 3832 0xef8`，与 alloc 立即数一致。
3. **写界**：类内最大写 `[esi+0EF6h]`；`[esi+0EF7h]`/`[esi+0EF8h]` 全库 0 命中；ctor 止于 0xEF0。
4. **洞段和**：census 7 段，8×6+1,600=1,648；生成器断言 `HOLES 7 SUM 1648`。
5. **逐段处置**：7/7 段有类型与处置（6 段占位缝并入 header、1 段拆 224+1,368+8），无一段留空；真洞 0。
6. **六列类型纪律**：A×5、B×1、C×1；B/C 段不给正式类型，C 段只写待证。
7. **只读**：`git status --short` 仅本报告与生成器两个未跟踪文件；`data/annotations/`、`pal3/src/`、`data/status/` 无本卡 diff，未跑 apply/export/loop/match。
