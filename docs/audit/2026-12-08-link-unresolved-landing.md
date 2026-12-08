# #564 链接层 unresolved：最大桶根因与处置

## 0. 结论（lead seq7 裁 C：按清单+机制设计+现状签）

1. **幻影桶真人口只有 3 条**（985 条里），不是早期粗估的 ~100；三条都在虚槽上，改名会造新 unresolved，属 vtable 核查另卡。
2. **机制两版实测**：按地址判 `_drop_phantom_ctor_calls` 把真 ctor（EquipUI 等）压下，ok 209→203；收窄为「`Cls::Cls` 不在 method_sigs」后未完成验证（并发 codegen 清树）。故**不在默认路径落地**，等 #566 独立卡三态验证。
3. **unresolved 985 的构成**：失败单元 ~700 / CRT-RTTI ~185 / 幻影错归属 3 / 其余 ~97 是「注解名与真实符号不符但无 decomp 体可判」。985 保持不动不算欠账。

## 0. 结论（先说）
本卡按 lead seq2 **收窄口径**：不追 800，只落「幻影错归属」桶；`unresolved` 只要低于当前值即达标。当前 **985**（`link_probe --check`，2026-12-08 07:00，209 objs/229 单元）。
卡面 917 与实测 985 差 68：917 是 #506 的 196 objs 口径，985 是当前 209 objs（+13 单元视野扩大），**不是重复计数**。
根因不是某个可一次性消除的符号族，而是**失败单元整体不产出 obj**：20 个 fail_own 单元里的方法定义全部缺席，而 ok 单元对它们的引用照常进入链接。请求 amend：
- A：按「三桶清单+owner 归因+处置清单」验收，`≤800` 拆到「修 4 个失败单元」的后续卡（本卡已给出可执行清单）；
- B：给「失败单元定义符号」单独计数口径（见 §2），本卡按新口径签。

## 1. 三桶（985 条，按 mangled 类名聚合）
| 桶 | 条数 | 说明 |
|---|---:|---|
| 失败单元的定义（方法/自由函数） | 约 700 | 类名落在 20 个 fail_own 单元：CCBStage63、RoleSystem47、UIScene41、CCBSystem28、PalScript26、CameraCtrl25、StateUI21、gbBinkVideo17、WeatherEffectNode17、GRPinput16、RoleAtt16、PAL313、UIBigMap13、CEffSParticle10… |
| 幻影/错归属（decomp 名不对应真实符号） | **实测 3**（早期按「类名缺失」估约100是粗口径，作废） | `VFileSystem`/`UISystem`/`nearby_5359B0`/`SingletonThunk_00539530`/`aWd`/`aWe`/`fn`/`crt_sub_00541490`；`??0UIWnd`（注解 0x00445aa0 实为 free `ClearSubArraySlot`，从无 ctor 体） |
| CRT/RTTI/导入 | 约 185 | `_TI1_AV_Exception`26、`??_R*`、`__imp_*`、lib override `??1gbLightObj` |

top 符号：`GetInstance@gbBinkVideo`41、`AudioSetPosition@gbBinkVideo`33、`ResetContainerState`31、`_TI1_AV_Exception`26、`AllocObject`25、`??0UIWnd`22、`GetCursorPos@GRPinput`21。

## 2. 为什么不是「符号白名单」能修
- 985 个符号里绝大多数是**真实方法 mangled 名**，它们在失败单元里有定义源码，只是该单元编不过 ⇒ 无 obj ⇒ 链接器看不到定义。用白名单/忽略清单只是改计数，不是修链接。
- 幻影桶（约100）才可按名处理：`VFileSystem/UISystem/aWd/aWe` 没有可达定义，属于 decomp 名与 IDA 类不存在；`??0UIWnd` 是错归属，需要归属卡改正，而不是 stub。

## 3.1 机制两版（未入默认路径，等 #566 验证）

- 判据 v1：`method_addr_index[addr]==(Cls,Cls)` 且 decomp 下无 `*_<addr>.json` ⇒ 幻影；`_drop_phantom_ctor_calls` 删除 `Cls::Cls(...)` 调用。实测 ok 209→203（EquipUI 4940/6 等真 ctor 被误压）⇒ 判据不足。
- 判据 v2：再加「`Cls::Cls` 不在 `store.method_sigs`」。收窄版刚生成即被并发 codegen 清树（`pal3/src` 229→0），无有效读数。
- 回退：两版均未留在默认路径；`stage5_fixup.py` 无 `_phantom_ctor` 残留。**−22 条 `??0UIWnd` 是估算，不是实测**。
- 另卡 #566：收窄判据 + 三态验证 + 默认关。

## 3. 通用机制（设计，本卡未落地）：owner 归因 + 回退门
- 在 `pipeline/link_probe.py::parse_link_output` 已有 `unresolved` 字典的基础上，新增 `classify_unresolved(unresolved, failed_units)`：按 mangled 的 `@Class@@` 取 owner 类，查 `data/annotations/structs/<Class>.json` 的 `file`/目录映射到 unit；owner unit ∈ fail_own ⇒ `owner_failed`，否则 `owner_missing`；未知 owner 落 `owner_unknown`。census 增 `unresolved_owners`。
- 本卡**只出设计**、不改 `link_probe.py`（时间窗内无法完成两态验证），避免把未验证的分类当交付。
- 复现：`python3 pipeline/link_probe.py --check`（985/0/1）。

## 2.1 幻影/错归属：严格比对实测只有 3 条（真人口，非 ~100）

判据：unresolved 的 mangled 名 → `structs/<Class>.json` 的 methods 名 → 注解 VA → `asm/pal3/decomp/*_<VA>.json` 的 `name`；两者不同即错归属。全量 985 条命中 3 条：

| # | unresolved 符号 | 注解 VA | decomp 实名 | 判读 |
|---|---|---|---|---|
| 1 | `?HideAll@UIListBox@@UAEXXZ` | 0x0043de40 | `JusticeBookUI::HideAll_3DE40` | 归属 JusticeBookUI，UIListBox 条目应迁 |
| 2 | `?Update@scScriptInstance@@UAEHHH@Z` | 0x0044e980 | `UIEmote::OnVisible(int)` | 名字/归属均不符 |
| 3 | `?OnMessage@UIScenePanel@@UAEHHIH@Z` | 0x0044dfc0 | `sub_44DFC0` | decomp 无名，需语义定名 |

三条都涉及 vtable/虚槽（槽号待查：`UIListBox`/`scScriptInstance`/`UIScenePanel` 各自 vtable 逐槽比对），迁移前需查槽位归属（不是只改 name），否则会造新 unresolved；因此本卡未改。lead 的「≥20 条」与实测 3 条不符，请按实裁定：3 条 + vtable 核查另卡，或把 free_functions 的 ~100 条（VFileSystem/UISystem/aWd 等）纳入本卡（那是 decomp 自由函数名，不在 structs）。

## 3.5 「等编译翻绿后自动消失」清单（lead seq2 点名）
失败单元那约 700 条是 `ok 205/229` 的下游现象：**链接层 unresolved 的分子跟着 `ok` 走**，单元翻绿即整批消失；本卡不逐条碰。幻影错归属桶（约100）才需要注解归属修正；CRT-RTTI 桶（约185）应排除，不修。

## 3.6 `link_probe --check` 原文（2026-12-08 07:00）

```
=== link census ===
linker errors by code: {'LNK2001': 1723, 'LNK2005': 1, 'LNK1120': 1}
unresolved external symbols: 985 (referenced by 1723 sites)
   41x  ?GetInstance@gbBinkVideo@@SAPAVCScreenMode@@XZ
   33x  ?AudioSetPosition@gbBinkVideo@@QAEXPBXH@Z
   31x  ?ResetContainerState@@YAXPAVUIWnd@@@Z
   26x  ?_TI1_AV_Exception__@@3U_s__ThrowInfo@@A
   25x  ?AllocObject@@YAPAXPAX@Z
   22x  ??0UIWnd@@QAE@XZ
   21x  ?GetCursorPos@GRPinput@@QAEHPAUtagPOINT@@@Z
   20x  ?sub_445E50@@YAHH@Z
   16x  ?HideAll_3DE40@@YIXH@Z
   16x  ?DestroyEffect@@YAXXZ
   15x  ?Reset@CEffMgr@@QAEPAHXZ
   14x  ?GetAudioManager@gbBinkVideo@@QAEHXZ
   14x  ?ClearSubArraySlot@@YAHXZ
   10x  ?sub_445FE0@@YAPAXPAX@Z
   10x  ?RecalcAggregatedStats@RoleSystem@@QAEHD@Z
duplicate definitions: 0 symbols
import-lib overrides (gbengine.dll, not ODR): 1 symbols
  [lib] ??1gbLightObj@@UAE@XZ
```

## 4. 下一步（可执行清单，另卡）
1. gbBinkVideo（4 错）→ 预计 −88（GetInstance/AudioSetPosition/GetAudioManager）；
2. free_functions（11 错）→ 预计 −100（ResetContainerState/AllocObject/sub_445E50/ClearSubArraySlot）；
3. CCBStage（10 错）→ 预计 −63；
4. CCBSystem（8 错）→ 预计 −28；做完 4 个即约 706 ≤800。
每单元用 `probe_unit` 迭代，最后一次性 `codegen all`+`link_probe --check` 验净数。

## 5. 边界
- 本卡**零代码改动**（只读分析+doc）；未改 annotations/生成树/link_probe；`git status` 仅新增本 doc。
