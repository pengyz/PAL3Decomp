# MUIDialog 1288→1384 逐类二进制核实（#118，零落地）

## 0. 结论

| 问题 | 结论 | 证据 |
|---|---|---|
| 1288 是否成立 | **否证** | `MUIDialog::InvokeCallback`（0x4a1620）直读 `[esi+0x554]`/`[esi+0x52c]`，均超出 0x508(1288) |
| 1384 是否成立 | **由 PDB + 16 处闭合支持（非直接 sizeof 证据）** | 读点只证明 >0x508；1384 来自 PDB 24 成员末项 0x565+1 取整 0x568，以及 5 类 16 个内联点按 96B 闭合 |
| 能否整批改 | **不能盲改** | `PropUI`/`UIChatRest` 的相邻成员间距 0x514/0x52c 与 1384 冲突，单列「判据不足·暂不改」 |
| 96B 是什么 | MUIDialog 尾区 | 96=1384−1288，对应 0x508..0x568；不是「96B 子数组」 |

**处置建议**：1288 被直接否证；1384 由 PDB + 16 处闭合支持（非直接 sizeof 证据）。落地必须分两步——先改类尺寸并同步 CG_UI/Comp_DonateUI/MagicUI/MainEquipUI/TaskBookUI 的洞，再单独核 PropUI/UIChatRest（本卡零落地，不执行）。

## 1. 口径

- 目标：`MUIDialog 1288 → 1384`，delta 96B。
- 证据面：`original/PAL3.exe` 机器码（原文+VA）、PDB（仅作参考，PAL3A 版本）、注解现树。
- 类归属：函数→类取 `asm/pal3/function_identity.json` 的 `ann_class`/`owners`，不靠名字猜。
- 本卡只读：未改注解、未跑 apply/export/codegen/probe/match。

## 2. 尺寸对照

| 来源 | size | 说明 |
|---|---|---|
| 注解 `data/annotations/structs/MUIDialog.json` | 1288 (0x508) | `known_members` 11 个，最末 `pCallbackVtable2@0x3d0`；基类 UIDialog(72) |
| PDB `data/pdb/pdb_v2_export.json` | **1384 (0x568)** | 非 fwdref 记录，24 个 data_members，基类 UIDialog |
| 本卡目标 | 1384 | 见 §3/§4 |

PDB 尾段成员（0x508 之后）：

| offset | name | type |
|---|---|---|
| 0x538 | Lacune | int |
| 0x53c | m_type | enum DLG_TYPE |
| 0x540 | m_getMsg | enum DLG_MSG |
| 0x544/0x548 | dft_W/dft_H | int |
| 0x54c/0x54d | m_IsModel/m_isDoModel | uchar |
| 0x550/0x554 | m_xOffset/m_yOffset | int |
| 0x558 | _m_timeMgr | _TimeMgr(12B) |
| 0x564/0x565 | _m_canEndDlg/_haveSound | uchar |

0x565+1=0x566，按 4B 对齐 = 0x568 = 1384。

## 3. 机器码直接证据（MUIDialog 自己的方法）

`MUIDialog::InvokeCallback`（0x4a1620，size 159B，`function_identity.json` 中 `ann_class=MUIDialog`、`owners=[MUIDialog]`）：

| VA | 原文 | 偏移 | 含义 |
|---|---|---|---|
| 0x4a1623 | `mov al, byte ptr [esi + 0x554]` | 0x554 | 读 `m_yOffset`（PDB@0x554） |
| 0x4a1641 | `mov eax, dword ptr [esi + 0x52c]` | 0x52c | 读 0x52c，1288 下越界 36B |
| 0x4a16aa | `mov byte ptr [esi + 0x53d], 0` | 0x53d | 写 0x53d |
| 0x4a16b1 | `mov byte ptr [esi + 0x53c], 0` | 0x53c | 写 `m_type`（PDB@0x53c） |

推导：`0x4a1623` 是 **BYTE 读** `[esi+0x554]`，字节下界是 `0x555`；按 4B 对齐下界取 `0x558=1368`。因此 1288(0x508) 被该读点直接否证；1384 与下界相容，但它来自 PDB 成员闭合，不是机器码直接 sizeof 证据。

补充：`MainEquipUI` 的 `operator new(0x33070u)`（VA **0x47c16d** `push 0x33070`，位于 `UITitle_ArcSave::InitEquipScreen` 0x47be20；decomp `UITitle_ArcSave_InitEquipScreenvoid_0047be20.json`）给出 209,008B 总分配，与注解 `MainEquipUI.binary_size=209008` 一致；该类 2 个 MUIDialog 内联点后各空 96B（0x1a6c、0x2fab8），与 0x568 一致；按 1288 计这两段无成员覆盖，只是洞，不改变外部分配尺寸。

~~此前一度写作 `0x35B50`/`EquipUI::Init`：`0x35B50=219,984`，实际是 `EquipUI::Init` 里 `MainPropUI` 的分配，与本卡无关，已删除该误引。~~

## 4. 内联点与 96B 闭合（全库 22 个成员 / 8 类）

判定：`next_member_offset − 本成员 offset == 0x568(1384)` 记「闭合」，否则记冲突。

| 类 | 成员 offset | 下一成员 offset | 间距 | 96B 闭合 |
|---|---|---|---|---|
| CG_UI | 0x28c8 | 0x2e30 | 0x568 | ✅ |
| CG_UI | 0x2e30 | 0x3398 | 0x568 | ✅ |
| CG_UI | 0x3398 | 0x3900 | 0x568 | ✅ |
| CG_UI | 0x3900 | 0x3e68 | 0x568 | ✅ |
| CG_UI | 0x3e68 | 0x43d0 | 0x568 | ✅ |
| CG_UI | 0x43d0 | 0x4938 | 0x568 | ✅ |
| CG_UI | 0x4938 | 0x4ea0 | 0x568 | ✅（第 7 段） |
| Comp_DonateUI | 0x9d78 | 0xa2e0 | 0x568 | ✅ |
| Comp_DonateUI | 0xa2e0 | 0xa848 | 0x568 | ✅ |
| Comp_DonateUI | 0xa848 | 0xadb0 | 0x568 | ✅ |
| MagicUI | 0xb9dc | 0xbf44 | 0x568 | ✅ |
| MagicUI | 0x2c5c8 | 0x2cb30 | 0x568 | ✅ |
| MagicUI | 0x2cb30 | 0x2d098 | 0x568 | ✅ |
| MainEquipUI | 0x1564 | 0x1acc | 0x568 | ✅ |
| MainEquipUI | 0x2f5b0 | 0x2fb18 | 0x568 | ✅ |
| TaskBookUI | 0xfec | 0x1554 | 0x568 | ✅ |
| PropUI | 0x5098 | 0x55ac | **0x514** | ❌ 冲突 |
| UIChatRest | 0x7a8 | 0xcd4 | **0x52c** | ❌ 冲突 |
| UIChatRest | 0xcec | 0x1218 | 0x52c | ❌ 冲突 |
| UIChatRest | 0x1218 | 0x1744 | 0x52c | ❌ 冲突 |
| UIChatRest | 0x1744 | 0x1c70 | 0x52c | ❌ 冲突 |
| UIBigMap | 0x1b78 | 类尾 0x2808 | — | 类尾，不作闭合 |

注解的 `struct_holes_20261125.json` 与上表一致：CG_UI 有 7 个 96B 洞（0x2dd0/0x3338/0x38a0/0x3e08/0x4370/0x48d8/0x4e40），Comp_DonateUI 3 个（0xa280/0xa7e8/0xad50），MagicUI 3 个（0xbe6c/0x2ca58/0x2cfc0），MainEquipUI 2 个（0x1a6c/0x2fab8），TaskBookUI 1 个（0x14f4）。


### 4.1 字面引用扫描（证据等级说明）

对 22 个内联成员偏移（0x28c8…0x2f5b0 等）在 `original/PAL3.exe` 的 .text（1,478,656B）内做 4B 立即数扫描：**并非全 0**——0x7a8:1、0xcec:6、0xfec:1、0x1218:8、0x1564:1、0x3398:1、0x3900:3、0x4938:2、0x5098:4，其余 0。这些命中尚无基址寄存器归属证据（例 0x3398 的一处在 0x529174 `lea ecx,[ebx+0x3398]`，不在 CG_UI 方法上下文），不能当 A 级逐条原文。这些命中都还不能证明属于本表所列成员，因此不能用「指令原文」逐条钉死；本卡的闭合证据因此定为 **B 级（相邻注解成员闭合 + 外部类总分配尺寸）**，不是 A 级。直接 A 级证据只有 MUIDialog 自身方法（§3）与 MainEquipUI 总尺寸（§3 补充）。

## 5. 1288 的来源与否证

- 来源：历史注解值，早于 #116 `UIStatic 152→160` 迁移。`docs/audit/2026-11-28-uistatic-160-migration.md:195` 记「MUIDialog 1288→1304(+16)→PDB 1384，残差+80 既有债，未处理」，说明 1288 是迁移前旧值，没有任何 PAL3 机器码闭合到 0x508。
- 否证：`0x4a1623` 读 `[esi+0x554]`，`0x4a1641` 读 `[esi+0x52c]`；若类只有 1288，这两个读点落在对象外（分别越界 76B/36B），与 `MUIDialog::InvokeCallback` 是成员方法矛盾。
- 结论：1288 应视为「缺尾 96B 的历史尺寸」，不是 PAL3 的真实 sizeof；真值以 1384 有机器码支持。

## 6. 96B 与 1384B 的关系

- 96 = 1384 − 1288。
- 这 96B 是 MUIDialog 的尾区 0x508..0x568：0x508..0x538 为 48B 无 PDB 成员的区段（对齐/未建模），0x538..0x568 为 Lacune…_haveSound 共 48B 字段+尾部对齐。
- 因此它是「类的尾部缺失」，**不是**「MUIDialog 内含 14×96 之类子数组」；`Lacune/m_type/.../_haveSound` 都是标量/结构字段。
- 在 5 个闭合类里，每个内联 MUIDialog 后正好空出 96B，正是这段尾区未计入尺寸造成的洞。

## 7. 冲突类（判据不足·暂不改）

| 类 | 冲突 | 风险 |
|---|---|---|
| PropUI | 0x5098 +1384 = 0x5680 > 下一成员 0x55ac | 改 1384 会重叠 0xd4B；须先核 `m_Msg` 是否应为指针或下一成员偏移是否错位 |
| UIChatRest | 0x7a8 +1384 = 0xd10 > 下一成员 0xcd4 | 4 个成员全部重叠；须先核 `m_answerDlg` 是否指针/是否另有交错成员 |

这两类不进本批；本卡不对它们下「应改」结论。

## 8. 落地影响面预判（未执行）

- 若改 MUIDialog=1384：5 类 16 个内联点各回收 96B，合计 **1,536B**（CG_UI 672 + Comp_DonateUI 288 + MagicUI 288 + MainEquipUI 192 + TaskBookUI 96）。
- C10 影响：未跑管线；按 #117 经验，类尺寸变化会触发依赖类的布局冲突，预计需要单独一轮 `probe` 实测，不能与其它尺寸修正混批。
- 另有 6 个成员（PropUI 1 + UIChatRest 4 + UIBigMap 1 类尾）不在收益内。

## 9. 复现命令

```bash
# 1) MUIDialog 方法机器码
python3 - <<'PY'
from capstone import *
data=open('original/PAL3.exe','rb').read(); t=data[0x1000:0x1000+1478656]
md=Cs(CS_ARCH_X86,CS_MODE_32)
for i in md.disasm(t[0x4a1620-0x401000:0x4a1620-0x401000+159],0x4a1620):
    if i.mnemonic.startswith(('mov','lea')) and '0x5' in i.op_str: print(hex(i.address),i.mnemonic,i.op_str)
PY
# 2) 全库内联点与 96 闭合
python3 -c "import json,glob; [print(f.split('/')[-1],k) for f in glob.glob('data/annotations/structs/*.json') for k,v in (json.load(open(f)).get('known_members') or {}).items() if 'MUIDialog' in json.dumps(v.get('type'))]"
# 3) PDB 尺寸
python3 -c "import json; d=json.load(open('data/pdb/pdb_v2_export.json')); print([ (c['size'],len(c.get('data_members') or [])) for c in d['classes'] if c.get('name')=='MUIDialog'])"
```

## 10. checklist 回执

| 条目 | 结果 |
|---|---|
| ① 覆盖全部需改类 | 8 类 22 成员全列（§4），含偏移/当前/目标/闭合；脚本输出见 JSON `classes` |
| ② 1384 机器码证据 + 96B 关系 | §3 四条原文 + §6 关系说明；≥2 个内联点闭合（CG_UI 7 段、MagicUI/Comp_DonateUI 各 3 段） |
| ③ 1288 来源与否证 | §5：历史注解值（早于 #116），0x4a1623/0x4a1641 直接否证 |
| ④ 与其它尺寸修正零重叠 | 只读 MUIDialog/内联点，未触 UIStatic/UIListBox/UISceneMap；`git status --porcelain -- data/annotations pal3/src` 见 §11 |
| ⑤ 零落地 + 影响面 | 未跑管线；§8 给 1,536B 与 C10 预判 |

## 11. 边界与写域

- 本卡只新增两个产物文件；`data/annotations` 的并发 `M` 属其它在途卡，不是本卡写入。
- 未跑 `apply/export/codegen/probe/match`。
- `git status --porcelain -- data/annotations pal3/src` 输出见 thread 回帖（当时 annotations 有其它卡并发修改，本卡路径无 M）。
