# R7 类型债清册：PropUI / MainPropUI 未拆元素结构的退化成员（#95）

> **一句话结论**：两类共 **21 行类型债**（PropUI 12 / MainPropUI 9）+ **3 处 16B 真留白**（MainPropUI）里，真正「尺寸对了但元素结构埋在字节里」的是 **ProUI 0x58 数据块、0x49CC 164B 控件、0x70B4 28B 尾块、MainPropUI 0x60 字段区、0x25B8C 5×9,980 记录、0x32190 5×852 记录、0x25B00 140B**；其余 16 处可直接按已定类落（344B 族 #94 / 1208B `UITextListPanel` #93 / 308B / 152B / 84B）。另发现 **2 处「类型已给但表不符」**（MainPropUI 把 344B 族写成了 `UIButton[5]`）。

## §0 口径与只读声明

- **对象**：已落位的 PropUI（28,892B / 50 员）与 MainPropUI（219,984B / 36 员），成员表由 `data/annotations/structs/*.json` 现取。
- **「类型退化」定义**：成员类型是 `unsigned char[N]` 或 `char[N]`（N≥28），而该段实际装着「有 ctor/vtable 的控件」或「定长记录」。字符串缓冲（`char[256] buf`）与单字节标志不计入。
- **「真留白」定义**：无写点、无消费点、也没有 ctor/vtable 的段（按 #71 同一口径）。两类分开成表，不混写。
- **元素类型/个数的证据**：一律来自本类 ctor 的 `lea reg,[esi+OFFh]` + `call <元素 ctor>` 或 `??_L(size,count,ctor)`，行号由 `find()` 在 asm 内唯一命中并断言行文；不沿用别卡记忆。
- **共用构建层**：MainPropUI `0x348`–`0x11D0` 整块是 14 件共用控件（3 StpBar + 9 页签 + Effect + 状态），按 #63 C8 三判据属三宿主共用，本卡只列形态、**不命名**。
- **只读**：不改 `data/annotations/`、不跑 `pipeline/cli.py`、不写 `data/status/`。

## §1 总表：逐类逐段类型债

| 类 | 偏移 | 当前类型 | 长度 | 被掩盖的元素结构 / 结论 | 证据（asm 行） | 级 | 下一动作 |
|---|---|---|---:|---|---|---|---|
| PropUI | 0x58 | `unsigned char[17504]` m_PropData | 17504 | 数据块 17,504B（**非元素数组**）：ctor 内 3 段清零 = 0x36A8 起 1,600B、0x3CE8 起 1,600B、0x4328 起 400B；前 13,896B ctor 不写 | L163220、L163230、L163236、L163238 | A | 待核：扫读者求记录步长（候选：道具/交易记录表），有步长才拆 |
| PropUI | 0x4778 | `unsigned char[84]` m_frameBar | 84 | 84B `UIFlexBar` 族（表 0x56ACFC；同表在 PropUI/MainPropUI/SwordUI 都记着 84 vs 308 的交叉债） | L163251 | B- | 落 `UIFlexBar` 前先由 #73 类归属定谳，不得直接写 `UI3DCtrl`（308B） |
| PropUI | 0x4874 | `unsigned char[344]` m_exitBtn | 344 | 1×344B → **#94 344B 族**（表 0x56AC70） | L163257 | A- | 按 #94 结论落（`UIImageButton` 候选或「未注解类 344B」），禁 `unsigned char[344]` |
| PropUI | 0x49cc | `unsigned char[164]` m_categoryWord | 164 | 1×164B 动画控件（表 0x56AC4C、7 槽；与注解 `UIAnimateCtrl` 164B 尺寸吻合，但该注解未登记 vtable） | L163260 | A- | 待核：把 0x56AC4C 登记给 `UIAnimateCtrl`（需 IDA UDT 复核），本卡不改注解 |
| PropUI | 0x5328 | `unsigned char[308]` m_modelView | 308 | 1×308B 控件（表 0x56AC20；注解 `UIProgressBar` 记 244B 是字段偏移当尺寸） | L163274 | B- | 按 308B 落；尺寸依据见 #59 E7 |
| PropUI | 0x6104 | `unsigned char[1208]` m_propListBox | 1208 | 1×1,208B → **`UITextListPanel`（#93）** | L163309 | A- | 按 #93 结论落，禁 `unsigned char[1208]` |
| PropUI | 0x65ec | `unsigned char[344]` m_btnSub | 344 | 1×344B → #94 344B 族（编在 0x65CC 复合块 +0x20 处，前 0x20 为块头 4 标量） | L163315、L163312 | A- | 按 #94 结论落；同时把 0x65CC 的 4 标量拆成字段（0x689C 起 28B 现值 0x20/0x10/0/0） |
| PropUI | 0x6744 | `unsigned char[344]` m_btnAdd | 344 | 1×344B → #94 344B 族（同块 +0x178） | L163317 | A- | 同上；块内两个按钮建议一次正名 |
| PropUI | 0x6bd0 | `unsigned char[344]` m_yesBtn | 344 | 1×344B → #94 344B 族 | L163339 | A- | 按 #94 结论落 |
| PropUI | 0x6d3c | `unsigned char[344]` m_dickerBtn | 344 | 1×344B → #94 344B 族 | L163342 | A- | 按 #94 结论落 |
| PropUI | 0x6ea4 | `unsigned char[344]` m_noBtn | 344 | 1×344B → #94 344B 族 | L163346 | A- | 按 #94 结论落 |
| PropUI | 0x70b4 | `unsigned char[28]` m_unk_0x70B4 | 28 | 28B 尾块：仅首 dword 被 R/W（`mov [esi+70B4h],ebx` 及交换序列），其余 24B 零引用 | L163354 | C | 待核：先按「1 个 int + 24B 留白」落，或扫读者补字段；禁整块 `uchar[28]` 当结构 |
| MainPropUI | 0x60 | `unsigned char[264]` m_unk_0x60 | 264 | 264B 字段区（**非元素数组**）：`sub_4909F0` 对 0x60–0x168 无写点，0x168 起才是标志字节；`rc`/字符串/计数混排 | L212597–L212602 | C | 待核：按 `tagRECT`+两字符串+标量拆（`sub_4909F0` 只写 0x58/0x5C 与 0x168 起，0x60–0x168 无写点） |
| MainPropUI | 0x168 | `unsigned char[24]` m_pageFlags | 24 | 24B 标志区（`[168h]/[16Fh]` 字节、`[170h]/[174h]` dword、`[178h]=7`） | L212599、L212603 | A- | 按 flag 字段拆，禁 `uchar[24]` |
| MainPropUI | 0x25b00 | `unsigned char[140]` m_unk_0x25B00 | 140 | 140B：仅首 dword 被写（3 处写点），其余 136B 零引用 | L213414 | C | 待核（首 dword 落 int，余留白） |
| MainPropUI | 0x25b8c | `unsigned char[49916]` m_pageRecords | 49916 | 5×9,980B 复合记录 + 16B 尾（49,916 = 5×9,980 + 16；`??_L(26FCh,5,sub_490E90)`）：元素 ctor 内部再建 ~28 个子对象（152B×?、344B×?、大块 0xC84/0x1274/0x1864…） | L212676、L212867 | B | 待核：元素级拆分需另开卡（先给 record struct 的内部偏移表） |
| MainPropUI | 0x32190 | `unsigned char[4260]` m_slotRecords | 4260 | 5×852B 记录（步长 0x354）：每记录 1 dword + 4 处 lstrcpyA 字符串 + 48B 清零 + 尾 dword | L212696、L212734 | B | 待核：按记录字段拆（字符串容量由 lstrcpyA 目标间距定：+6/+0x206/+0x224/+0x258） |
| MainPropUI | 0x348a0 | `unsigned char[84]` m_unk_0x348A0 | 84 | 84B `UIFlexBar` 族（表 0x56ACFC） | L212776 | B- | 同 PropUI 0x4778：先定谳 84 vs 308 |
| MainPropUI | 0x35144 | `unsigned char[1208]` m_itemList | 1208 | 1×1,208B → `UITextListPanel`（#93） | L212794 | A- | 按 #93 结论落 |
| MainPropUI | 0x3378c | `UIButton[5]` m_unk_0x3378C | 1720 | **类型已给但表不符**：注解 `UIButton[5]`，ctor 写的表是 `0x56AC70`（344B 族，非 `UIButton` 的 0x56AD64） | L212744 | A- | 改指 #94 的 344B 族；`UIButton[5]` 这个名字目前是错的 |
| MainPropUI | 0x341e4 | `UIButton[5]` m_unk_0x341E4 | 1720 | **类型已给但表不符**：同上，`UIButton[5]` 实际建的是 344B 族 | L212770 | A- | 同上 |

行数：PropUI **12** 行 / MainPropUI **9** 行（合计 **21** 行；两类全部 ≥28B 的字节数组成员都在表内，脚本断言）。

## §2 真留白（与 §1 分开）

| 类 | 段 | 结论 | 来源 |
|---|---|---|---|
| PropUI | 292B / 12 段（census 洞） | #71 结论原样引用：「10 段该落成员、2 段（0x54F4/0x60F4）判留白；若采纳段内拆分，另有 0x4D68 低 80B、0x6FFC 低 16B 共 96B 留白。落成员总字节 = 292 − 32 − 96 = 164B」 | docs/audit/2026-11-27-propui-saleui-residuals.md §2 |
| PropUI | 0x70D0–0x70D8 / 8B | census 洞，无成员覆盖 | census struct_holes_20261125 |
| MainPropUI | 0x32180 / 16B | 全库 0 处 `+32180h` 引用（本卡 grep），无构造/无读点 | 本卡 grep |
| MainPropUI | 0x341D4 / 16B | 全库 0 处 `+341D4h` 引用 | 本卡 grep |
| MainPropUI | 0x35600 / 16B | 全库 0 处 `+35600h` 引用 | 本卡 grep |
| MainPropUI | 0x25B00 +4..0x25B8C / 136B | 仅首 dword 有 3 处写点，其余 136B 零引用（与表 A 的 0x25B00 同源，此处只记留白部分） | 本卡 grep |

## §3 共用构建层（不得私有命名）

| 类 | 偏移 | 长度 | 组成 | 证据 | 判据 |
|---|---|---:|---|---|---|
| MainPropUI | 0x348 | 3720 | 3×152B `UIFrameContainer`（StpBar 容器 0x348/0x3E0/0x478）+ 9×344B 页签（0x510…0xFD0）+ 152B Effect（0x1128）+ 16B 页签状态（0x11C0） | L212621 | 共用构建层（#63 C8 三判据）：**不得在本类私有命名**；本卡只列形态，命名由共用层卡统一 |

## §4 已定论部分只做索引（不重做）

| 族 | 已定结论 | 卡 |
|---|---|---|
| 344B | #94：`UIImageButton` 候选（表 0x56AC70，8 槽，ctor `sub_43A770`）；本卡 PropUI 6 处 + MainPropUI 2 处直接引用 | #94 |
| 1,208B | #93：`UITextListPanel`（表 0x56AD40，8 槽，ctor `sub_43DFC0`）；本卡 PropUI/MainPropUI 各 1 处 | #93 |
| 556B | #94：`PurgeEffect` 428B + 段尾 128B 待核（SwordUI 段 45；本卡两类无实例） | #94 |
| 40B | #94：`Inventory`（非控件）；本卡两类无实例 | #94 |

## §5 将来正名卡必须一起处理的段

1. **344B 族（一次性）**：PropUI `0x4874`/`0x65EC`/`0x6744`/`0x6BD0`/`0x6D3C`/`0x6EA4` + MainPropUI `0x3378C`/`0x341E4`（现写 `UIButton[5]`，实际表 0x56AC70）——同一元素类跨两类出现，必须同一张卡定名，不能一边叫 `m_exitBtn` 一边叫 `UIButton[5]`。
2. **1,208B `UITextListPanel`**：PropUI `0x6104` + MainPropUI `0x35144`，同一类两张表的实例。
3. **84B 条**：PropUI `0x4778` + MainPropUI `0x348A0`；与 SwordUI 的 `0x5D944/0x5D998/0x5E1D4` 同族，须和 `UI3DCtrl`(308B) 的交叉债一起裁。
4. **MainPropUI 记录区**：`0x25B8C`（5×9,980 复合记录）与 `0x32190`（5×852）是同一类「页面/槽位记录」的两种粒度，应同一卡拆元素字段。

## §6 边界自证与复现

```
python3 docs/ui-inventory/2026-11-27-r7-typing-debt-gen.py
```

断言：PropUI 字节数组（≥28B）12 个、MainPropUI 11 个、全部被表覆盖；表行 21；两类 sizeof 28,892 / 219,984；每条证据行 `find()` 唯一命中并核对原文。

只读自证（生成时实跑）：

```
$ git status --short pal3/src asm/pal3
(无输出)
```

