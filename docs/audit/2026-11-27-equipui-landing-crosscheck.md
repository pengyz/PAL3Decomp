# EquipUI 落位第三方核对（266,260 / 39 段 / 55 员 / 洞面归零）

- 卡：#96 `tsk_01M8D5NJ1ZMZ179EA84J7Z`
- 性质：只读第三方核对。不改 annotation、不跑管线；写面 `docs/audit/`。
- 核对对象：`data/annotations/structs/EquipUI.json`（mtime 2026-11-27 07:54:58）、#82 规格 `docs/specs/2026-11-27-r7-t4-equipui-placement.md`、#41 oracle `docs/audit/2026-11-27-equipui-expectation-baseline.md`、#67 缺口、#93/#94 元素类结论、census before/after。

## §0 结论

| 项 | 注解值 | 本次独立重算 | 对照 oracle | 判定 |
|---|---|---|---|---|
| sizeof | 266,260 = 0x41014 | 266,260（base 72 + 成员和 266,188） | 266,260（#41） | 一致 |
| 成员数 | **55** | 55（逐个 type_size 求和，0 gap） | #41 39 个对象级段 | 粒度不同，可逐段解释（§3） |
| 洞 | census 无条目（零洞类不列） | 0 段 / 0B | before 15,960B / 7 段 | 7 段全部被成员覆盖，非删除/改名（§2） |
| 尾部 80B | `m_equipParticleRects tagRECT[5]` | 活成员：写 L225875–881、读 L233970–983 | #41 判「真未闭合（填充/预留）」 | **#41 描述错，成员是对的** |
| bases | UIListBox@0 | ctor 首调 `sub_43DCD0` 写 0x56AD20 | #41 一致 | 一致 |
| vtable | 0x56E170（7 槽） | ctor L223865 写 off_56E170 | #41 一致 | 一致 |
| checker | — | 原样「待落位 (census无条目)」 | — | 尺寸/成员/洞一致；待落位是 ORACLE `landed=False` 刻章 |

**先报三处口径差异（卡面/快照 vs 实际）**：
1. 卡面写「53 员」，当前注解与 #82 终稿都是 **55 员**。53 是 `struct_holes_after_equipui_explicit_20261127.json`（07:41 落档）时的数；#82 §6 两项 P1 拆员后变 55（§4.1）。
2. 卡面写「`6×344B@0x2DB10`」有误：0x2DB10 是 **6×1208B**（`cls_43dfc0`/`UITextListPanel` 族）；6×344B 在 **0x2C48C**。两段都是类型债，但位置/元素尺寸不能混。
3. #41 oracle 的「尾部未用 80B」是错的（§2.2）；#41 的 39 段表本身求和仍=266,260，可作分段底稿。

## §1 尺寸三证

### 1.1 分配立即数全库唯一

```
original/PAL3.exe.asm:240530   push 41014h          ; Size
original/PAL3.exe.asm:240540   call sub_498820      ; EquipUI ctor，唯一调用点
original/PAL3.exe.asm:240550   mov [esi+2AFC4h],eax ; RoleStatePanel.m_pEquipUI
```

`grep -n "41014h" original/PAL3.exe.asm` 只有 240530 一处。

### 1.2 ctor 建链求和

- #41 §4 的 39 段表逐段长度用脚本复核：**sum = 266,260**（39/39 行，无缺项）。
- ctor 尾部最后构造：`sed -n '223856,223862p'`：
  ```
  223856  push offset sub_4B47E0
  223857  push offset sub_4B4690
  223858  push 3Ch              ; 60
  223859  lea edx,[esi+386E4h]
  223860  push 248h             ; 584
  223861  push edx
  223862  call ??_L ...         ; 60×584
  ```
  `0x386E4 + 0x3C×0x248 = 0x40FC4`；尾部 RECT[5] 80B 由运行期写（§2.2），不在 ctor 内。
- ctor 最高构造偏移 = 0x386E4（第二组 60 粒子数组），之后只写尾字段（L223863–223874），不再构造新对象。

### 1.3 成员 span 闭合（独立实现）

- base：`bases=[UIListBox@0]`，UIListBox binary_size=72。
- 55 员按 `offset+type_size` 排序：0x48→0x41014 **无 gap、无 overlap**，成员和 266,188。
- **72 + 266,188 = 266,260**。

### 1.4 写界

- 最高成员写：`m_equipParticleRects` 第 5 个 RECT 的 bottom = 0x40FC4 + 16×4 + 0xC = **0x41010**（<0x41014）。
- `grep -nE "\+4101[4-9A-F]h|\+410[2-9][0-9A-F]h"` 0 命中 ⇒ 无越界读写。

## §2 洞面归零复核（15,960B / 7 段 → 0）

### 2.1 7 段逐段覆盖

快照：`data/status/archive/struct_holes_before_equipui_20261127.json`（23 员/7 段/15,960B）→ `struct_holes_after_equipui_explicit_20261127.json`（53 员/0 段/0B；零洞类 census 不列，此为零洞显式落档）。

| before 洞 | 字节 | after 覆盖成员（偏移+长度） | 合计 | 是否同一对象被覆盖 |
|---|---:|---|---:|---|
| 0x26c–0x1414 | 4,520 | 0x26c16 + 0x27c16 + 0x28c8 + 0x294152 + 0x32c152 + 0x3c4152 + 0x45c3720 + 0x12e4152 + 0x137c152 | 4,520 | 是（标量区+5容器+共用层块） |
| 0x25c14–0x261f8 | 1,508 | 0x25c14128 + 0x25c9412 + 0x25ca01368 | 1,508 | 是（Effect 状态+尾 3int+UIRoleDialog） |
| 0x2c184–0x2c48c | 776 | 152×5 + 0x2c34c16 | 776 | 是（5 容器+对齐 16） |
| 0x2d26c–0x2d3f0 | 388 | 0x2d26c152 + 0x2d30484 + 0x2d358152 | 388 | 是（容器+FleXBar+容器） |
| 0x2db10–0x2f760 | 7,248 | 0x2db10 `uchar[6][1208]` | 7,248 | 是（6×1,208 元素数组） |
| 0x2f864–0x2fe04 | 1,440 | 0x2f86480 + 0x2f8b416 + 0x2f8c41032 + 0x2fccc4 + 0x2fcd0308 | 1,440 | 是（RECT[5]+16+3×344+哨兵+UI3DCtrl） |
| 0x40fc4–0x41014 | 80 | 0x40fc4 `tagRECT[5]` | 80 | 是（活 RECT[5]，§2.2） |

合计 15,960B，7 段全部由**新成员首字节覆盖**；没有「把洞删掉」或「改名成另一段」：每段起点都有同名成员，且长度闭合。

### 2.2 尾部 0x40FC4–0x41014 80B：不是「真留白」

**正面（有写有读）**：
- 写：`sub_49A6E0`（L225813 起，`mov ebp,ecx` 证明 this=ecx；`cmp ebx,5; jg` 限定索引 0..4）L225875–225881：
  ```
  225875  lea eax,[ebp+40FC4h]      ; ebp = this，前面 add ebp, edx（edx=idx<<4）
  225876  mov [ebp+40FC4h],ecx
  225879  mov [eax+4],edx
  225880  mov [eax+8],ecx
  225881  mov [eax+0Ch],edx
  ```
- 读：`UpdateDisplay sub_49FBE0`（L233945 起，ecx=this，`mov esi,[arg_0]` 为索引）L233965–233983：
  ```
  233965  mov eax,esi
  233967  shl eax,4
  233970  mov ebx,[eax+ecx+40FC4h]
  233971  mov ebp,[eax+ecx+40FCCh]
  ... 以 left/right/top/bottom 求中心 spawn 粒子
  ```
- 索引闭包：写侧 `cmp arg_0,5`、`imul eax,131Ch`（记录索引）⇒ 5 个记录各写自己那一格；读侧同样按 0..4 取四边。80B = 5×16B 正好被 5 个 RECT 用完。

**反面（为什么 #41 判成留白）**：ctor/dtor 对 0x40FC4 **零写点**，`grep` 也没有第二个偏移访问；只看 ctor 会误判「未用」。但运行期 L225875/L233970 两处证明它是活的。**结论：`tagRECT[5] m_equipParticleRects` 正确；#41 「真未闭合（填充/预留）」描述应改。**

## §3 55 员 vs 39 段逐段对账

39 段取自 #41 §4，逐段长度和=266,260。映射规则：段起点落在哪个成员内；共用层块按 #63 C8 只算 1 员。

| # | #41 段（起址/长度） | 注解落点 | 关系 |
|---:|---|---|---|
| 1 | 基类 UIListBox 0x0/72 | bases UIListBox@0 | 基类区，无成员 |
| 2 | 标量/缓冲区 0x48/588 | 0x48 rc、0x58/0x5c/0x60/0x64、0x68 buf(232)、0x150–0x174 十标量+0x171 1 员、0x178 st_Manager、0x26c/0x27c/0x28c 三员 | 1 段拆 **21 员** |
| 3 | Container 0x294/152 | 0x294 | 1:1 |
| 4 | Container 0x32c/152 | 0x32c | 1:1 |
| 5 | Container 0x3c4/152 | 0x3c4 | 1:1 |
| 6 | Container 0x45c/152 | 0x45c m_sharedTabBarBlock[3720] 起点 | 并入共用层块 |
| 7 | Container 0x4f4/152 | 块内（0x45c+3720=0x12e4） | 并入共用层块 |
| 8 | Container 0x58c/152 | 同上 | 并入共用层块 |
| 9 | UIButton×9 0x624/3096 | 同上（9 个页签在块内） | 并入共用层块 |
| 10 | Container 0x123c/152 | 同上 | 并入共用层块 |
| 11 | 对齐 0x12d4/16 | 同上 | 并入共用层块 |
| 12 | Container 0x12e4/152 | 0x12e4 | 1:1（块后第一员） |
| 13 | Container 0x137c/152 | 0x137c | 1:1 |
| 14 | UIParticle×128A 0x1414/74752 | m_par | 1:1 |
| 15 | UIParticle×128B 0x13814/74752 | m_par2 | 1:1 |
| 16 | 对齐 0x25c14/140 | m_equipEffectState[128] + m_equipEffectTail[3] | 拆 2 员 |
| 17 | UIRoleDialog 0x25ca0/1368 | m_equipRoleDialog | 1:1 |
| 18 | 记录×5(0x131C) 0x261f8/24460 | m_equipRecords `uchar[5][4892]` | 1:1（类型债，§5） |
| 19 | Container 0x2c184/152 | 0x2c184 | 1:1 |
| 20 | Container 0x2c21c/152 | 0x2c21c | 1:1 |
| 21 | Container 0x2c2b4/152 | 0x2c2b4 | 1:1 |
| 22 | 对齐 0x2c34c/16 | 0x2c34c | 1:1 |
| 23 | Container 0x2c35c/152 | 0x2c35c | 1:1 |
| 24 | Container 0x2c3f4/152 | 0x2c3f4 | 1:1 |
| 25 | UIButton×6 0x2c48c/2064 | m_equipPageButtons `uchar[6][344]` | 1:1（类型债） |
| 26 | UIPushButton×6 0x2cc9c/1488 | m_Pushbtn UIPushButton[6] | 1:1 |
| 27 | Container 0x2d26c/152 | 0x2d26c | 1:1 |
| 28 | UIFlexBar 0x2d304/84 | m_equipFlexBar | 1:1 |
| 29 | Container 0x2d358/152 | 0x2d358 | 1:1 |
| 30 | Container×12 0x2d3f0/1824 | m_Frames | 1:1 |
| 31 | cls_43dfc0×6 0x2db10/7248 | m_equipDialogs `uchar[6][1208]` | 1:1（类型债，**不是 6×344**） |
| 32 | tagPlayerSet×5 0x2f760/260 | m_Player | 1:1 |
| 33 | 对齐 0x2f864/96 | m_equipSlotRects tagRECT[5] + m_unk_0x2f8b4[16] | 拆 2 员 |
| 34 | UIButton×3 0x2f8c4/1032 | m_equipActionButtons `uchar[3][344]` | 1:1（类型债） |
| 35 | 对齐 0x2fccc/4 | m_equipSentinel | 1:1 |
| 36 | UI3DCtrl 0x2fcd0/308 | m_equipGauge | 1:1 |
| 37 | UIParticle×60A 0x2fe04/35040 | m_par3 | 1:1 |
| 38 | UIParticle×60B 0x386e4/35040 | m_par4 | 1:1 |
| 39 | 尾部 0x40fc4/80 | m_equipParticleRects | 1:1（§2.2 活成员） |

计数闭合（程序断言，按「成员起点落在哪段」统计，每员只计一次）：39 段 = 1 基类段（0 员）+1 段拆 21 员（seg2）+2 段各拆 2 员（seg16、seg33）+5 段 0 员（seg7–11：全在 `m_sharedTabBarBlock@0x45c[3720]` 内，块尾 0x12e4）+30 段各 1 员 = 21+4+30 = **55**。逐员校验：0x48→0x41014 无 gap/overlap，无成员落在 39 段窗口之外。

**53→55 差额**（#82 §6 P1 拆员）：
- P1-2：0x60 `uchar[8]` → `int m_nCurPage` + `0x64 uchar[4]` ⇒ **+1 员**。
- P1-4：0x2F864 `uchar[96]` → `tagRECT[5]` + `0x2F8B4 uchar[16]` ⇒ **+1 员**。
- 其余 P1-1/P1-3 只改类型（uchar→tagRECT），不加成员。53+2=**55**，与当前注解一致；`after_equipui_explicit` 的 53 是 P1 前快照，不能当终稿。

## §4 与 #67 三处缺口的关系

| #67 缺口 | 卡面/实际 | 落位结果 | 核对 |
|---|---|---|---|
| G1 0x26C–0x1414 (4,520) | 40B 标量 + 5×152 + 共用层 3,720 | 标量区补 3 员（16/16/8）+5 容器 typed+`m_sharedTabBarBlock` | 字节 40+760+3720=4,520 闭合 |
| G2 UIRoleDialog@0x25CA0 (1,368) | 正确 | `m_equipRoleDialog UIRoleDialog` | ctor L223749+`sub_4A12F0`；1:1 |
| G3 6×1208@0x2DB10 (7,248) | **卡面误写 6×344** | `m_equipDialogs uchar[6][1208]` | 6×`sub_43DFC0`，步长0x4B8；表0x56AD40 |

G3 的「6×344B」是 0x2C48C 的 `m_equipPageButtons`（C7），不是 0x2DB10；两段在 #82 §3 已分开写，卡面抄错了。

## §5 类型债：字节数组掩盖的真实元素

| 成员 | 当前类型 | 真实元素结构 | 证据 | 结论 |
|---|---|---|---|---|
| m_equipPageButtons@0x2C48C | `uchar[6][344]` | 6×344B 分帧贴图按钮族（表 0x56AC70，8 槽） | `??_L(2C48C,158h,6,sub_43A770,sub_43A810)`；`off_56AC70` 写于 asm:91334/91403 | #94 候选 `UIImageButton`，未登记类；当前字节数组是**诚实占位**，尺寸对、类型未定 |
| m_equipActionButtons@0x2F8C4 | `uchar[3][344]` | 同上 3 个 | `sub_43A770` @2F8C4/2FA1C/2FB74（#41 段34） | 同上 |
| m_equipDialogs@0x2DB10 | `uchar[6][1208]` | 6×1,208B `UITextListPanel`（表 0x56AD40，8 槽） | 6×`sub_43DFC0`，步长0x4B8；`off_56AD40` 写于 asm:97036/97101 | #93 已定名；类登记后应改 `UITextListPanel[6]`，现字节数组是可接受的过渡 |
| m_equipRecords@0x261F8 | `uchar[5][4892]` | 5×0x131C 记录（元素 ctor `sub_498C90`） | `??_L(261F8,131Ch,5,sub_498C90,sub_498E60)` | 元素字段未证；#82 C6 明确「先按记录数组留白」，不造名 |

与 #93/#94 的口径对齐：
- **#93** 定名的是 **1208B `UITextListPanel`**（不是 344B）；**#94** 才是 344B 族（`UIImageButton` 候选，表 0x56AC70 无类登记）。卡面把「#93 已给 344B 族身份」写反了，报告按实际引用。
- 四段都**没有把元素类冒认成 UIButton**：注解 source 明确写「表 0x56AC70 ≠ UIButton 0x56AD64，不造类」；这与 #82 §3 C7 一致。

## §6 checker 原样输出与盲区

```
$ python3 tools/r7_check/check_class.py --all
census: data/status/struct_holes_20261125.json (mtime 2026-11-27 08:12:27)
类       oracle尺寸  注解sizeof  差额      成员数     oracle段数  census洞字节  判定    
------  --------  --------  ------  ------  --------  ---------  ------
EquipUI  266260    266260    +0      55      39        -          待落位 (census无条目)
LineupUI  162772    162772    +0      65      48        13928      待落位   
MainPropUI  219984    219984    +0      36      30        -          待落位 (census无条目)
PropUI   28892     28892     +0      50      39        292        PASS  
SkillUI  101940    101940    +0      53      25        99428      待落位   
SwordUI  402824    402824    +0      106     39        536        待落位 (census可能陈旧(注解晚于census))

汇总: 6 类 · PASS 1，待落位 5
  EquipUI    oracle=266260 段数=39 出处=#41 oracle + #51 清单
  LineupUI   oracle=162772 段数=48 出处=#42 oracle + #51 清单（48 对象+尾块）
  MainPropUI oracle=219984 段数=30 出处=#39 oracle + #51 清单
  PropUI     oracle=28892 段数=39 出处=#36 oracle + #48 清单；#52 落位（洞≤1,500B）
  SkillUI    oracle=101940 段数=25 出处=#56 分区底稿
  SwordUI    oracle=402824 段数=39 出处=#69 SwordUI oracle + #60 定名（表 0x56F29C）；#75 落位卡
rc=0
```

（以上为命令原样输出，未改列宽/文案。）

**EquipUI 判定解读**：
- 尺寸/成员/洞与独立算法一致；「待落位」来自 `ORACLE['EquipUI']['landed']=False`（#82 提交时尚未验收。若 #82 已 done，应改 True）。
- 其余待落位类的洞：LineupUI 13,928、SkillUI 99,428、SwordUI 536；PropUI 是唯一 PASS（洞 292 ≤ 上限 1,500）。MainPropUI/EquipUI 无 census 条目是零洞类的正常表现。
- 内存置 `landed=True` 后：`verdict=PASS, notes=['census无条目']`（`hole_bytes=None` 是零洞类不列 census 的正常表现）。
- 一行修法（tools/ 不在本卡写面）：`ORACLE['EquipUI']['landed']=True`。

**它拦不住「尺寸对了但成员错位」**（静态读代码 + 动态反证）：
- `check_one` 只比较：`diff = size - oracle.sizeof`（L97–101）、`landed`（L102）、`hole_bytes > max_holes`（L104–106）、`bases` 名/偏移（L119–123）、`vtable` 地址（L124–133）；**不比较成员偏移覆盖、不核对 39 段**。
- 实验（内存 doctored，不写文件）：把真注解的 `known_members['0x48']` 挪到 `0x20000`，保持 55 员、266,260，`check_one` 仍返回 `verdict=PASS, notes=['census无条目']`。⇒ 它能拦「尺寸/基类/表错」，不能拦「成员坐标错位」。本卡的 39 段逐段表（§3）就是补这个盲区。

## §7 回改项（不代改）

1. **#41 oracle 尾段描述**：§4 第 39 行「尾部未用 80B，ctor 无任何写点」应改为「`tagRECT[5]`，ctor 不写、运行期 L225875–881 写 / L233970–983 读」；否则后续卡会把它当留白删掉。
2. **卡面 53 员**：终稿 55 员（#82 §6 两处 P1 拆员）；引用时用 55，或注明 53 是 P1 前快照。
3. **卡面 6×344@0x2DB10**：应为 6×1208@0x2DB10（`m_equipDialogs`）；6×344 在 0x2C48C（`m_equipPageButtons`）。
4. **零洞快照**：`struct_holes_after_equipui_explicit_20261127.json` 仍是 53 员，晚于它的注解已 55 员；若拿它当验收证据，应重生成（本卡只读，未跑生成器）。
5. **checker 刻章**：#82 验收后把 `ORACLE['EquipUI']['landed']` 改 True，否则永远「待落位」；与 #92 MainPropUI、#90 SwordUI 同一类问题。

## §8 只读自证

- 本卡只新增本报告：`git status --short` 中 `docs/audit/2026-11-27-equipui-landing-crosscheck.md` 为 `??`。
- 工作树既有 M（非本卡所改；`EquipUI.json` mtime 07:54:58，早于本卡 08:14 开工）：`EquipUI.json`、`MainPropUI.json`、`PropUI.json`、`RoleStatePanel.json`、`SwordUI.json`、`UIGameFrm.json`、`README.md`、`data/status/*` 等。
- 未修改 `data/annotations/`、`pal3/src/`；未跑 `pipeline/cli.py`（apply/export/codegen/probe/match/loop 全未跑）；**未运行 `tools/census_struct_holes.py`**（只读其源码与 JSON）。
- 只读命令：`grep`/`sed`/`awk` 读 asm、`python3` 读 JSON、`check_class.py --all`（只打印）、内存 monkeypatch 验证 checker 盲区（不落盘）。

## §9 复现命令

```bash
cd /home/peng/workspace/PAL3Decomp
grep -n "41014h" original/PAL3.exe.asm                    # 1 处：240530
sed -n '240530,240552p' original/PAL3.exe.asm             # new→ctor→存 2AFC4
sed -n '223856,223862p' original/PAL3.exe.asm             # 尾 60×584 → 0x40FC4
sed -n '225875,225881p' original/PAL3.exe.asm             # 80B 写
sed -n '233965,233983p' original/PAL3.exe.asm             # 80B 读
python3 tools/r7_check/check_class.py --all
```
