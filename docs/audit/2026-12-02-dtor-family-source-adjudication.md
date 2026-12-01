# dtor 族定义源裁决（#182 rev4）

> 零落地：只产出本文件与 `data/status/dtor_family_20261202.json`。判定来自 `data/status/_disasm_cache.txt` 原始指令与 `asm/pal3/function_identity.json`（`size`/`ann_kind`/`flags`），未改注解；临时补丁均还原并 sha 对照（§4）。

## 0 现场

- `python3 pipeline/check_annotations.py`：`0 new errors + 22 frozen(advisory), 114 warnings — PASS`；C8 唯一告警 `C8:no_complete_family:CEffObj:~CEffObj 产物族(0x004c0620)无定义源条目`。
- 工作树 `data/annotations/` 的 `M` 为他人并发（CEffGroupNode/CEffObj/EffBinkNode/MagicUI/ParticleVisNode/RenderTargetNode/UI3DModelNode/UICursor），非本卡写入。

## 1 族清单（9 条，含 flags 与 declaration_only）

**数据源**：`flags` 取 `asm/pal3/function_identity.json` 的 `rows[].flags` 与 `ann_kind`；`declaration_only` 取 `data/annotations/structs/<Cls>.json` 的 `methods[VA]` 当前值（`—` = 该地址在注解里无条目）。

| # | 类 | 完整形 VA | flags | decl_only | 删除形 VA | flags | decl_only | 该族被判无源的原因 |
|---|----|-----------|-------|-----------|-----------|-------|-----------|--------------------|
| 1 | PalScriptBlendTimer | `0x00411ba0` | `dtor` / complete_dtor | false | `0x00434d50` | `dtor,deleting` / deleting_dtor | false | 成对且都未标 `declaration_only`；`_family_all_deleting` 只在全族皆删除形时才认源，本族当前未告警（若把删除形标 decl_only 而不留源则孤儿） |
| 2 | CEffectSystem | `0x004c5d70` | `dtor` / complete_dtor | false | `0x004c5d50` | `dtor,deleting` / deleting_dtor | false | 同上 |
| 3 | CPK | `0x0053c2d0`（**非本类**） | — / identity 无行 | — | `0x0053c2b0` | `dtor,deleting` / deleting_dtor | false | 族内只有删除形条目；`0x53c2d0` 是 `??1strstreambuf@std`，补源会真双注 ERROR |
| 4 | CScreenModeNode | `0x0053d3f0` | `dtor` / complete_dtor | false | `0x0053d3d0` | `dtor,deleting` / deleting_dtor | false | 同 #1 |
| 5 | CCBPanelSlot | `0x004431d0` | — / identity 记 **UIFrameWnd method** | — | `0x004431b0` | `dtor,deleting` / deleting_dtor | false | 族内只有删除形条目；完整形归属未裁 |
| 6 | UICaption | `0x00450390` | — / identity 记 **UIWnd method** | — | `0x00450370` | `dtor` / **complete_dtor** | false | 注解无完整形条目；删除形体已自带 `call 0x450390` |
| 7 | UICursor | `0x00541e03` / `0x00541fa1` | — / identity 无行（size=None） | — | `0x00541e40` | `dtor` / complete_dtor | false | 两具完整体都未进 identity；`0x541ffb` 已标 decl_only |
| 8 | CEffObj | 无（体内联） | — | — | `0x004c0620` | `dtor,deleting` / deleting_dtor | **true** | 全族唯一形态且带 `declaration_only` ⇒ `_has_src=False`，类 note 无 `no_complete_form` |
| 9 | UICaption（伴生 adjthunk） | `0x00450370`（同 #6 删除形） | `dtor` / complete_dtor | false | `0x004506c0` | `dtor` | false | 8B 调整 thunk（`sub ecx,0x48; jmp 0x450370`），**不是定义源** |

## 2 逐类三问（完整形 body 是否存在 / 删除形是否唯一 / 当前为何无源）

判据：`check_annotations.py:1574-1608` 的 `_family_all_deleting`——族内条目**全部**带 `deleting` 且无 `declaration_only` 源时把删除形当源；否则若族内没有任何「非删除形/非 decl_only」条目，`_has_src=False` 报 `C8 no_complete_family`。另 `:1624-1629` 在类 note 含 `no_complete_form` 时降为 warning。

- **#1 PalScriptBlendTimer**：完整形存在 —— `0x00411ba0: c7 01 c0 a9 56 00 (mov [ecx],0x56a9c0); c3 (ret)`（7B，vptr 复位桩，类尺寸 16 无堆成员）；删除形 `0x00434d50` 30B 调它再 `operator delete`；成对，当前未告警；风险=若删除形标 decl_only 而未留源。
- **#2 CEffectSystem**：完整形存在 —— `0x004c5d70: mov [ecx],0x56f824; jmp 0x4c5de0`（11B 入口 + 共享清尾，清 `[edx+0x18]`/`[edx+0x1801c]`、`rep stosd`）；删除形 30B 调它；成对，当前未告警。
- **#3 CPK**：所谓完整形不是本类 —— `0x0053c2d0` 体为 SEH + `mov [esi],0x570a04`、`call 0x53c420`、释放 `[esi+0xe01cc]`/`[esi+0x10]`；`skip_functions[0x0053c2d0]='??1strstreambuf@std@@UAE@XZ'`。删除形 30B 调它 ⇒ `0x0053c2b0` 很可能是 std::strstreambuf 的 scalar deleting dtor 被错挂 CPK。唯一删除形（注解只有 `0x53c2b0`）。当前未告警（族内仅一条且未标 decl_only）。
- **#4 CScreenModeNode**：完整形存在 —— `0x0053d3f0` SEH 体 111B（`0x53d3f0..0x53d45e`）；删除形 30B 调它；成对，未告警。
- **#5 CCBPanelSlot**：完整形存在 —— `0x004431d0: c7 01 2c ae 56 00 (mov [ecx],0x56ae2c); e9 a5 fc ff ff (jmp 0x442e80)`；`0x442e80: c7 01 10 ae 56 00 (mov [ecx],0x56ae10); jmp 0x442390` ⇒ 写 UIFrameWnd 表 `0x56ae10` 后进基类 dtor（空 dtor 直链，A 级两跳）。删除形 `0x004431b0` 30B。唯一删除形；identity 把 `0x4431d0` 记成 UIFrameWnd method ⇒ 归属未裁。
- **#6 UICaption**：完整形存在 —— `0x00450390` 34B：写 `0x56b0e0`/`0x56b0d4`/`0x56a9c0` 三个 vptr 后 `jmp 0x43bbb0`；删除形 `0x00450370` 30B 直接 `call 0x450390`；identity 把 `0x450390` 记成 UIWnd method ⇒ 疑 ICF 共享体。注解无 `0x450390` 条目。
- **#7 UICursor**：完整形存在两具 —— `0x00541e03`（写 vptr `0x570a98`、`lea ecx,[esi+0xc]; call 0x402fb0`、`call 0x55525e`，19 行）与 `0x00541fa1`（同形，vptr `0x569004`）；删除形 `0x00541e40`/`0x00541ffb` 各 28B 分别调它们；两具完整体 identity 无行。
- **#8 CEffObj**：**无独立完整形** —— `0x004c0620` 32B 体内联完整体（`mov [esi],0x56f62c` 后按 flag 调 `operator delete`），全库无第二个 `~CEffObj` 体；删除形唯一且当前带 `declaration_only` ⇒ 无源告警。
- **#9 UICaption 伴生 adjthunk**：`0x004506c0: 83 e9 48 (sub ecx,0x48); e9 ab fc ff ff (jmp 0x450370)`（8B）；它是**调整 thunk（伴生侧）**，指向删除形 `0x450370`，本身不是定义源。

## 3 裁决表

| # | 类 | 裁决 | 理由 | 按此裁决 frozen 计数 |
|---|----|------|------|----------------------|
| 1 | PalScriptBlendTimer | 定义源标 `declaration_only`：`0x00434d50` 加标记，源=`0x00411ba0` | 完整形体存在（vptr 复位桩） | 22→22（实测 §4） |
| 2 | CEffectSystem | 同 #1：`0x004c5d50` 加标记，源=`0x004c5d70` | 完整形体存在 | 22→22（同型，未单测） |
| 3 | CPK | **需 IDA 探针** | `0x53c2d0` 是 `??1strstreambuf@std`；补源实测 1 new ERROR；`0x53c2b0` 归属待核 | 强补：22→21 但 +1 ERROR（不可接受） |
| 4 | CScreenModeNode | 定义源标 `declaration_only`：`0x0053d3d0` 加标记，源=`0x0053d3f0` | 完整形体存在 | 22→22（实测 §4） |
| 5 | CCBPanelSlot | **需 IDA 探针** | 完整形 `0x4431d0` 记成 UIFrameWnd，先裁归属 | 未测（不改则 22） |
| 6 | UICaption | **需 IDA 探针**：完整形 `0x00450390` 先补条目并裁归属（identity 记 UIWnd） | 完整形体存在但归属未定 | 未测（不改则 22） |
| 7 | UICursor | **需 IDA 探针**：先补 `0x00541e03`/`0x00541fa1` 身份，再把两个删除形标 `declaration_only` | 两具完整体 identity 无行 | 未测（不改则 22） |
| 8 | CEffObj | **改 flags 形态**：移除 `0x004c0620` 的 `declaration_only`（族内唯一删除式=合法源） | 无独立完整形；deleted-form ABI 条款适用 | 22→**23**（实测 §4，+1 冻结换掉 orphan 告警） |
| 9 | UICaption（伴生 adjthunk） | **伴生侧，不单独裁决**：`0x004506c0` 只作为 `0x00450370` 的调整 thunk 列在族清单；若 #6 落地，它与删除形一起标 `declaration_only` | 它不是定义源（8B thunk） | 22→22（随 #6 落地时） |

**没有 7 条统一加标记**：加标记的只有 #1/#2/#4（删除形）且都保留完整形源；#8 是移除标记；#3/#5/#6/#7 不进落地；#9 仅伴生侧。

## 4 验证：同文件临时补丁 + sha256 还原（lead seq2 改判）

lead 在 #182 thread seq2 明确改判：**允许「同文件临时补丁 + sha256 还原」替代影子树**，要求三条自证（补丁前 sha、patched/restored 两行 check 对照、还原后 sha 与原文逐字节相同）。`/tmp/sim176` 仍在，但实测其基线为 `23 new errors + 22 frozen, 111 warnings — FAIL`（与当前冻结基线不同代），不能作 pristine 对照；`/tmp` 全新复制缺 `pal3/src`/语料会报 85 new 假失败，故走同文件法。

| 补丁 | 文件 | 补丁前 sha256（前 16） | patched check | restored check | 还原后 sha256（前 16） |
|---|---|---|---|---|---|
| #1 `0x434d50` 加 decl_only | PalScriptBlendTimer.json | `00cd7284f4c42c6a` | `0 new + 22 frozen, 114 warnings PASS` | `0 new + 22 frozen, 114 warnings PASS` | `00cd7284f4c42c6a` ✅ |
| #4 `0x53d3d0` 加 decl_only | CScreenModeNode.json | `5f312a3d47f79c62` | `0 new + 22 frozen, 114 warnings PASS` | `0 new + 22 frozen, 114 warnings PASS` | `5f312a3d47f79c62` ✅ |
| #8 `0x4c0620` 移除 decl_only | CEffObj.json | `a5ab57b69eb64d8c` | `0 new + 23 frozen, 112 warnings PASS` | `0 new + 22 frozen, 114 warnings PASS` | `a5ab57b69eb64d8c` ✅ |

**回滚条件**：出现任何 `new errors`（尤其 `skip_functions[...] also exists` 真双注）或 frozen 上升伴随 ERROR ⇒ `cp` 还原并核对 sha；sha 不同即视为未还原、本卡不通过。

## 5 零落地证明

- 临时补丁均以 `cp` 还原，还原后 sha256 与备份逐字节相同（上表）；现场 `check` 仍 `0 new + 22 frozen, 114 warnings PASS`；
- 未跑 `apply/export/codegen/probe/match`；只新增本文件与 `data/status/dtor_family_20261202.json`；structs 的 `M` 为他卡并发。

## 6 给 lead 的一句话裁量请求

#3/#5/#6/#7 四条都卡在「完整形体的类归属」；请裁：**先开这 4 个 VA 的归属探针卡，还是允许按 `complete_dtor` 体形补条目、由 check 拦真双注？**
