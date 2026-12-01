# R7 四类遗留语义冲突裁决（LineupUI 128 vs 112 / bases 口径 / EquipUI 五处 / 共用层口径）

> 只读裁决。数据源：`original/PAL3.exe.asm`（文件行号）、四份语义底稿（#37/#40/#43/#44）、
> #38 共用构建层归属、#47 撞名表口径、注解 `data/annotations/structs/*.json`（只读引用）。
> 本报告不改 annotation、不跑管线、不裁决归属以外的事。

## §0 口径

- **本报告只回答「实施卡该按哪个值落」**，不负责改写注解；每条结论给出可执行的落法。
- 证据等级：`A`=指令直证（行号+原文）；`A-`=指令链互证；`B`=形态可定、语义未定；`C`=证不出。
- 行号一律为 `original/PAL3.exe.asm` 的**文件行号**（非 VA），生成时由脚本按指令片段求得。
- 「槽位」指工厂 `sub_4A4220` 的宿主指针槽（`[esi+2AFB8h]`…`[esi+2AFD0h]`）；
  槽位→类的对应由「create 调用 → 紧随其后的 store」确定，六个槽已逐条核对（§5.1）。

## §1 冲突清册（8 条）

| # | 来源卡 | 冲突内容 | 涉及段/成员 | 现状（实施卡怎么处理） |
|---|---|---|---|---|
| C1 | #42/#44 | 粒子池注解 112×584（`UIParticle[16][7]`），ctor 实测两个 128×584 | LineupUI `0x197C`/`0x11C7C`；真实池 `0x1258`/`0x13658` | #51 已按 128 落（rows 21/22，并注记注解旧值 112）；本报告补真值判据与 `[8][16]` 索引 |
| C2 | #42/#44 + 注解 | bases 记 `UIFrameWnd@0`，ctor 首调写 `off_56AD20`（UIListBox） | LineupUI `bases`/`base_size` | #51 标「未决，需另证，落位卡不得顺手改」；本报告给出 ctor 首调写表这条证据 |
| C3 | #43 G1 | `InitEquipUI@0x4AB6B0` 记 EquipUI 方法，实际以 402,824B 宿主为 this | EquipUI methods | 未处理：方法表属注解层，落位卡不写方法，故本报告只给删/留结论 |
| C4 | #43 G2 | 4 个方法地址（ShowPage/SelectTab0/SetSubTab/SelectBigMapTab0）落别的宿主 | EquipUI methods | 同上 |
| C5 | #43 §5 | `bkWndX/Y` 记 `0x48/0x4C`，ctor 实写 `0x58/0x5C`=800×600 | EquipUI `0x48/0x4C` | #51 row 2 已记 `0x48` 起 588B 头块（含 800×600）；本报告把 w/h 定位到头块 `+0x10/+0x14` |
| C6 | #43 §5 | `0x261F8` 记 `unsigned char[24460]`，实际是 5×4892 元素数组 | EquipUI 段 26 | #51 已拆成 5×0x131C / 6×344（元素内部未拆）；本报告补 stride 与元素 ctor 证据 |
| C7 | #43 §5 | `0x2C48C` 记 `unsigned char[2064]`，实际是 6×344 元素数组 | EquipUI 段 40 | #51 已拆成 5×0x131C / 6×344（元素内部未拆）；本报告补 stride 与元素 ctor 证据 |
| C8 | #47 R-B | 共用构建层产的 14 件控件是否算宿主类私有成员 | MainPropUI/EquipUI/LineupUI 页签区 | #51 三份清单已按「不落成员」处理，但判据只在 #38/#47 文字里 |

## §2 结论总表（实施卡可直接套用）

| # | 判定 | 落地形式 | 等级 |
|---|---|---|---|
| C1 | 真实是**两个独立的 128 元素池**，不是 112；注解的两个偏移都落在**第一个池内部** | `UIParticle m_btnPar[8][16]` @`0x1258`（74,752B）+ `UIParticle m_btnPar2[8][16]` @`0x13658`（74,752B）；另补 `unsigned char _parGroupOn[8]` @`0x25AD8`、`int _curParGroup` @`0x25AE0` | A |
| C2 | 基类是 **UIListBox@0**（`off_56AD20`），不是 UIFrameWnd | `bases=[{UIListBox,0}]`，`base_size=72` 不变；两基类同为 72B ⇒ 尺寸与 mangle 不变 | A |
| C3 | `0x4AB6B0` 属 **402,824B 宿主（SwordUI）**，不属 EquipUI | 从 EquipUI methods 删除；在 SwordUI 卡里落（#60 已定名） | A |
| C4 | 四个地址分属三个别的宿主；EquipUI 自己的页签切换是 `sub_49E840` | 删除这四条；`sub_49E840` 保留为 EquipUI 的页签切换方法 | A |
| C5 | 宽高真值在 **`0x58`/`0x5C`**（800×600） | `int m_nWndW @0x58`、`int m_nWndH @0x5C`；`0x48/0x4C` 无写点 ⇒ 按 #51 row 2 落 `m_header`（588B 头块，w/h 在 +0x10/+0x14），不要单独删这两条留下头块碎片 | A |
| C6 | 5×4892 元素数组，元素类未名 | 保留 `unsigned char[24460]` + 注释「5×4892，元素类待鉴定」，**不要**造假类 | B |
| C7 | 6×344 元素数组，元素类=vtable `0x56AC70` 未注解族 | 6×344，元素 ctor 是 `sub_43A770`（写表 `0x56AC70`）；元素类未注解 ⇒ 先落 `unsigned char[2064]` + 注释，**不要**写 `UIButton*`（表不同） | B |
| C8 | 共用层 14 件**不是**宿主私有成员 | 三份清单不落这些成员；需要时只记「共用层偏移表」 | A |

## §3 C1：128 vs 112 的真值

### 3.1 两条独立证据（任一即可推翻 112）

1. **分配现场**：ctor 里两次 `??_L`，参数是「元素数 × 元素尺寸」。
   - 池 1：`187159: push    80h             ; int` / `187160: lea     eax, [esi+1258h]` / `187161: push    248h            ; unsigned int`
   - 池 2：`187166: push    80h             ; int` / `187167: lea     ecx, [esi+13658h]` / `187168: push    248h            ; unsigned int`
   - `push 80h` = 128 个元素，`push 248h` = 584B/元素（= `UIParticle.binary_size`）。
   - 算术：`128 × 584 = 74,752`；`0x1258 + 74,752 = 0x13658`；`0x13658 + 74,752 = 0x25A58`（= 下一段起点），首尾相接。
2. **元素索引方式**（Render `sub_47F880`）：`188497: shl     eax, 4` + `add eax,edi`（组号×16 + 组内序号），
   再 `lea ecx,[eax+eax*8]`(×9) → `188500: lea     edx, [eax+ecx*8]`(×73) → `lea ecx,[esi+edx*8+1258h]`，即 `索引 × 8 × 73 = 索引 × 584`。
   外层因子是 `[esi+25AE0h]`（`187248: mov     [esi+25AE0h], ebx`，OnMessage 里写 0…7），内层是 `edi` 0…0xF（`188535: cmp     edi, 10h`）
   ⇒ **8 组 × 16 = 128 元素**，与池容量一致；写成 `[8][16]` 才能一眼对上「组号 × 组内序号」。
3. 旁证：`188489: mov     cl, [esi+eax+25AD8h]` —— 组开关是 `0x25AD8` 的 8 字节（`187241` 处 `lea`，ctor 用 `rep stosd` 清 8×4B），正好 8 组。

### 3.2 112 是怎么来的、错在哪

- 注解写的是 `UIParticle[16][7]` = 112 元素/池；实测是 **8 组 × 16** = 128 元素/池（组号 0…7，组内 0…0xF）。
- 两个注解偏移都**不落在元素边界**上：`(0x197C−0x1258) = 0x724`，`0x724 ÷ 0x248 = 2.03`；`(0x11C7C−0x1258) = 0x10A24`，除以 584 余 0x1E0。
- 两者又都**落在第一个池内部**（池 1 区间 `0x1258…0x13658`），说明注解不是「漏了一个池」，而是把池内某个中间位置当成对象起点。
- 少算 `9,344B/池`，两池 `18,688B`：注解两成员合计 2×65,408=`130,816`B，实际两池 `149,504`B。

### 3.3 实施卡怎么落

- `m_btnPar` @`0x1258` 类型 `UIParticle[8][16]`（=128×584=74,752B）；`m_btnPar2` @`0x13658` 同型同尺寸；两者合用把 `0x1258…0x25A58` 填满。
- 名称保留 `m_btnPar`/`m_btnPar2`（不是数字后缀，且 #47 R-D 未把该词根列入禁用）；分组/序号顺序按 `[组][序号]` 写，别写 `[16][8]`——那样索引公式对不上。
- 附加两小项：`_parGroupOn[8]`@`0x25AD8`（每字节一个组开关）、`_curParGroup`@`0x25AE0`（当前组号 0…7）。

## §4 C2：bases 口径

- ctor 第一条调用：`187098: call    sub_43DCD0`（LineupUI ctor `sub_47E5C0` 内第一句 `call`）。
- 被调函数 `sub_43DCD0` 体：`96583: call    sub_445AA0` 先走 UIWnd 构造，紧接着
  `96584: mov     dword ptr [esi], offset off_56AD20` —— 把 vtable 设成 `off_56AD20`。
- `off_56AD20` 在注解里是 **UIListBox** 的 vtable（`data/annotations/structs/UIListBox.json` 的 `vtables[0]`），`UIListBox.binary_size=72`、bases `UIWnd@0`。

**结论**：LineupUI 的基类是 `UIListBox@0`，不是 `UIFrameWnd@0`。三条落地影响：

1. **尺寸不变**：UIFrameWnd 与 UIListBox 的 `binary_size` 都是 72，`base_size=72` 不动，四类求和不受影响。
2. **mangle 不变**：类名本身没改，派生函数 mangle 只带类名。
3. **Render/Update 解析链变**：基类换成 UIListBox 后，`UIListBox::Render`（`0x43DDF0`）才会进调用链；写作 UIFrameWnd 时这条链在注解层面就是断的。

旁证（为什么以前没被抓到）：本类 ctor 自己最后会写 `off_56B90C`（LineupUI 自己的表），bases 字段与 vtables 字段是两套数据，check 只查内部一致性、不查「ctor 首调写的是谁的表」。

## §5 C3/C4：EquipUI 的 5 个方法地址

### 5.1 先定槽位→类（六个槽逐条核对）

| 槽 | store 行 | 该槽对象 | 尺寸 | ctor |
|---|---|---|---|---|
| `[2AFB8h]` | 240496 | `sub_482ED0` | 171,244 | 未注解类 |
| `[2AFBCh]` | 240514 | `sub_4867F0` | 353,840 | 未注解类 |
| `[2AFC0h]` | 240532 | `sub_4909F0` | 219,984 | MainPropUI |
| `[2AFC4h]` | 240550 | `sub_498820` | 266,260 | EquipUI |
| `[2AFC8h]` | 240568 | `sub_4A6F10` | 402,824 | SwordUI（#60 定名） |
| `[2AFCCh]` | 240586 | `sub_47E5C0` | 162,772 | LineupUI |

（store 在 create 之后、下一次 new 之前，因此 store 的槽对应**上一个** create —— 这是本仓踩过的坑，这里逐条看行序确认。）

### 5.2 C3：`InitEquipUI@0x4AB6B0` 属 402,824B 宿主

- 唯一调用点：`240616: mov     ecx, [esi+2AFC8h]` + `240618: call    sub_4AB6B0` —— ecx 是 `[2AFC8h]`，即上表的 **SwordUI（402,824B）**。
- 函数体资产串是持剑那一族：`250513: mov     ecx, ds:off_56F120 ; "UI\\GameMainUI\\Sword\\SwordRemark.tga"`（SwordRemark 系列），与 EquipUI 的装备资产无关。
- 结论：**从 EquipUI 方法表删除**，在 SwordUI 的卡里落（#60 已把 402,824B 定名 SwordUI）。

### 5.3 C4：四个方法地址分属三个别的宿主

- `ShowPage@0x484D20`：唯一调用点在 `sub_485DF0` 体内（`197546: call    sub_484D20`），不在 EquipUI 任何方法里；#38 把它列为 B2 刷态族。⇒ **不属 EquipUI**。
- `SelectTab0@0x484E70`：`240824: mov     ecx, [esi+2AFB8h]` → `240826: call    sub_484E70` ⇒ 属 `[2AFB8h]` 那个宿主。
- `SetSubTab@0x48A2F0`：`240815: mov     ecx, [esi+2AFBCh]` → `240817: call    sub_48A2F0` ⇒ 属 `[2AFBCh]` 那个宿主（353,840B）。
- `SelectBigMapTab0@0x4945C0`：`240818: mov     ecx, [esi+2AFC0h]` → `240820: call    sub_4945C0` ⇒ 属 `[2AFC0h]` = **MainPropUI**。
- 顺带查出 EquipUI 自己的页签切换：`240821: mov     ecx, [esi+2AFC4h]` → `240823: call    sub_49E840` —— 注解里已有 `setSubTab2@0x49E840`，**这条是对的**，保留。
- 结论：删四条、留 `setSubTab2`；实现时不要按「同名」把 `SelectTab0`/`SetSubTab` 贴到 EquipUI 上。

## §6 C5/C6/C7：EquipUI 头区与两个字节数组

- **C5**：ctor `sub_498820` 写 `223667: mov     dword ptr [esi+58h], 320h` / `223668: mov     dword ptr [esi+5Ch], 258h` ⇒ 宽高在 `0x58`/`0x5C`（0x320=800、0x258=600），即 #51 row 2 那个 588B 头块的 `+0x10`/`+0x14`。注解 `bkWndX@0x48`/`bkWndY@0x4C` 无写点，且 `int` 类型也与其后紧跟的位置对不上 ⇒ 不单独落这两条，按 `m_header` 整块落、w/h 作为块内字段。
- **C6**：`223754: push    5               ; int` / `223755: lea     edx, [esi+261F8h]` / `223756: push    131Ch           ; unsigned int` ⇒ 5 个 4,892B 元素（5×4892=24,460）。元素类未定名 ⇒ 保留字节数组 + 注释，不造类。
- **C7**：`223777: push    6               ; int` / `223778: lea     eax, [esi+2C48Ch]` / `223779: push    158h            ; unsigned int` ⇒ 6 个 344B 元素（6×344=2,064），元素 ctor `sub_43A770`（表 `0x56AC70`，`.rdata` 表头 535638）⇒ 每个元素有 vtable，且与 `UIButton` 的 `0x56AD64` **不同表**。
- 更正一处：`#51` row 32 备注「ctor 未写 vtable」不准确——`??_L` 的元素 ctor 是 `sub_43A770`，它就写元素自己的表；只是宿主 ctor 不写，所以从宿主侧看不到。

## §7 C8：共用构建层的子控件算不算私有成员

**结论：不算。** 判据不是「ctor 里有没有 `call A_k`」（实测四个 ctor 都不直接调 A 族），而是下面三条：

1. **谁在写这些偏移**：14 件（3×StpBar + 10 页签 + 1 页签状态）由 A1(`sub_4826A0`)/A4(`sub_491630`)/A5(`sub_4993D0`) 写；这些函数不是宿主类的方法。
2. **谁调它**：A5 由 wrapper `sub_49F2E0` 调，wrapper 由工厂/页签切换以**宿主指针为 this** 调用（`[2AFC4h]` → `sub_49F2E0`），不是宿主自己的方法。
3. **偏移是随宿主变的**：同一套控件在三个宿主里的偏移各不相同（MainPropUI `0x348/0x3E0/0x478`、EquipUI `0x45C/0x4F4/0x58C`、LineupUI `0x2A0/0x338/0x3D0`）—— 若写成私有成员，等于把「同一套代码的三份实例」记成三种不同东西。

落地：三份清单不落这 14 件；需要引用时用「共用层偏移表」（#38 §A/§B）。例外只有 PropUI 段 4 的 `0x4874`：它虽用 `StpCtl\Exit` 串，但由 PropUI 自己的代码建、id `202h` 自用（#54 §5.3 已定），算私有。

## §8 改了上游哪些结论

| 上游 | 原说法 | 本报告结论 | 实施时的差别 |
|---|---|---|---|
| #44 §1 段 21/22（粒子池） | 段形态未点名（#51 才按 128 落） | 两个 128 元素池、`[组][序号]`=8×16、索引=×584 | 类型写 `[8][16]`；补 `_parGroupOn[8]`/`_curParGroup` |
| #44 §2 / 注解 bases | `UIFrameWnd@0` | `UIListBox@0` | 尺寸/mangle 不变，Render 链改走 `UIListBox::Render` |
| #54 §5.1 判据 | 「ctor 里有没有 `call A_k`」 | 该判据不成立（四个 ctor 都不直接调 A 族） | 改用 §7 三条判据 |
| #43 G1 | `InitEquipUI@0x4AB6B0` 待定 | 属 402,824B 宿主（SwordUI） | 从 EquipUI 方法表删 |
| #43 G2 | 四个方法地址待定 | 分属 `[2AFB8h]`/`[2AFBCh]`/`[2AFC0h]` 三宿主；EquipUI 自用 `sub_49E840` | 删四条、留 `setSubTab2` |
| #43 §5 | `bkWndX/Y@0x48/0x4C` | 宽高在 `0x58`/`0x5C`（头块 +0x10/+0x14） | 按 `m_header` 整块落 |
| #51 row 32 备注 | 「ctor 未写 vtable」 | 元素 ctor `sub_43A770` 写 `0x56AC70` | 元素有表，但仍不能写 `UIButton*` |

## §9 复现命令

```bash
# 本报告由生成器产出，行号在生成时校验；重跑即复现全文与断言
python3 docs/ui-inventory/2026-11-27-r7-conflict-adjudication-gen.py

# 抽查 C1（两个池各 128×584）
sed -n '187157,187171p' original/PAL3.exe.asm
# 抽查 C2（ctor 首调写 UIListBox 表）
sed -n '187096,187099p;96579,96589p' original/PAL3.exe.asm
# 抽查 C3/C4（槽位与 dispatch）
sed -n '240496,240590p;240812,240827p' original/PAL3.exe.asm
```

## §10 只读自证

```bash
$ git status --short pal3/src asm/pal3
# （无输出，0 行）
$ git status --short data/annotations/structs
#  M data/annotations/structs/MainPropUI.json      # 04:27:53 由并发落位卡写入
#  M data/annotations/structs/PropUI.json          # 04:02:18
#  M data/annotations/structs/SaleUI.json          # 03:21:55
#  M data/annotations/structs/UIGameFrm.json       # 02:18:13
#  M data/annotations/structs/UITitle_JDHY.json    # 00:21:56
```

- `pal3/src` 与 `asm/pal3` 均无输出（0 行）。
- `data/annotations/structs` 的 5 个 `M` 全是**并发卡**写的：本卡 04:23 开工时只有 SaleUI/UIGameFrm/UITitle_JDHY 三个旧 `M`（02:18–03:21），PropUI（04:02）与 MainPropUI（04:27）是在本卡进行中被别的落位卡改的；本卡生成器全文只有一处写文件（`OUT.write_text`，路径 `docs/ui-inventory/2026-11-27-r7-conflict-adjudication.md`），不碰 `data/annotations/`。
- 未跑 `pipeline/cli.py` 任何子命令；证据全部来自 `original/PAL3.exe.asm` 只读 grep/sed。

## §11 未决

- G1：`0x261F8` 的 4,892B 元素类名未定（`sub_498C90/sub_498E60` 双回调同主类，但 `UITitle_XJTM` 尺寸 5,052≠4,892）；落字节数组，等归属卡。
- G2：`0x2C48C` 的 344B 元素类未注解：表 `0x56AC70` 未登记在任何 struct 的 `vtables` 字段上（已查 `UICaption`/`UIButton`/`UIProgressBar` 三者，均无此地址）；同上。
- G3：`[2AFB8h]`（171,244B）与 `[2AFBCh]`（353,840B）两个宿主类仍未定名；本报告只用到它们的尺寸与槽位。
