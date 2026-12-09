# A 桶 29 条：前提证伪 + 「门在哪」表（#634，doc-only）

## 0. 结论（写死）

**29 条里能靠 plan 回迁的是 0 条。** 28 条的门不在 plan，而在「mangled 符号名 ≠ 已发射体名」的别名/改名环节；
第 29 条（`0x0043bbb0`）在 plan 里有行，但它是 `exclude/declaration_only` 的产物对，不是可回迁体。

`#630` 的 A/B 分类把「有体」当成「有体且被 exclude」——本卡实测证伪：`entity_decisions.json` 的 1052 条
`exclude` 行零条有 decomp 体（有体即默认 `decompile`），A29 的 29 个 VA 只有 1 个在 plan 有行。

## 1. 开跑前 `--check`（清单漂移）

```bash
$ PAL3_ROOT=$PWD python3 tools/unemitted_report.py --out /tmp/a29_check.json \
    --check data/status/never_emitted_triage.json
[check] old=48 new=48 added=0 removed=0 bucket_changed=1
  bucket_changed: ?BBB0@UIFrameWnd@@QAEXXZ
```

唯一漂移 `0x0043bbb0` A→B：`#633` 把它标成 `exclude/declaration_only`（complete dtor 产物）后，
apply→export 不再生成它的 decomp 文件。与原清单的差异已解释，不是清单错。

## 2. 「门在哪」表（29 行）

状态列取值：`decomp json` / `plan 行` / `functions 条目`。门列给挡路的机制与证据。
所有行都**不在** `skip_functions.json`（该文件已退役，`ls` 无此文件）与 `ida_structs._functions`
（29 个 VA 全 `ida: -`）。

| # | VA | 符号名 | 实际状态 | 挡住它的门（证据） |
|---|---|---|---|---|
| 1 | `0x004b6c80` | `??1RenderTarget3@@UAE@XZ` | decomp json；无 plan；无 functions | 无 plan/export 门；缺「`~RenderTarget3` ↔ `??1RenderTarget3`」别名（`asm/pal3/decomp/RenderTarget3_~RenderTarget3void_004b6c80.json`） |
| 2 | `0x0043bbb0` | `?BBB0@UIFrameWnd@@QAEXXZ` | **无 decomp**；plan `exclude/declaration_only` | **plan decision**（`entity_decisions.json` 0x43bbb0 行，`#633` 落的产物对；decomp 已不再生成） |
| 3 | `0x00439740` | `?Create@CCBFiveNimbusWindow@@…` | decomp json；无 plan | 缺别名（`CCBFiveNimbusWindow_CreateScriptAndCamer…` vs `Create`） |
| 4 | `0x00517c10` | `?Create@CCBUI@@…` | decomp json；无 plan | 缺别名（`CCBUI_CreateAttackSequenvoid_00517c10.json`） |
| 5 | `0x0051b670` | `?Create@CCBUICtrl@@…` | decomp json；无 plan | 缺别名（`CCBUICtrl_CreateButtonsint_0051b670.json`） |
| 6 | `0x0047ecb0` | `?Create@MainEquipUI@@…` | decomp json；无 plan | 缺别名（`MainEquipUI_CreateUIvoid_0047ecb0.json`） |
| 7 | `0x004623a0` | `?Create@SaleUI@@…` | decomp json；无 plan | 缺别名（`SaleUI_CreatePanelElementsCCBUIPanel_004…`） |
| 8 | `0x00536260` | `?Create@SceneObj@@…` | decomp json；无 plan | 缺别名（`SceneObj_CreateUIvoid_00536260.json`） |
| 9 | `0x00454ca0` | `?Create@TaskBookUI@@…` | decomp json；无 plan | 缺别名（`TaskBookUI_CreateEntryint_int_int_int_00…`） |
| 10 | `0x0043d890` | `?Create@UI3DCtrl@@…` | decomp json；无 plan | 缺别名（`UI3DCtrl_CreateWithTextureint_void_int_u…`） |
| 11 | `0x0043f560` | `?Create@UIListBox@@…` | decomp json；无 plan | 缺别名（`UIListBox_CreateChildvoid_0043f560.json`） |
| 12 | `0x004426b0` | `?Create@UIPushButton@@…` | decomp json；无 plan | 缺别名（`UIPushButton_CreateFromTemplatevoid_int_…`） |
| 13 | `0x00451980` | `?Create@UIRoleSelectDialog@@…` | decomp json；无 plan | 缺别名（`UIRoleSelectDialog_CreateDialogint_void_…`） |
| 14 | `0x0043b060` | `?Create@UIScene@@…` | decomp json；无 plan | 缺别名（`UIScene_CreateTextureWidgetint_int_void_…`） |
| 15 | `0x0043b570` | `?Create@UIScenePanel@@…` | decomp json；无 plan | 缺别名（`UIScenePanel_CreateLabelWidgetint_int_vo…`） |
| 16 | `0x00451e50` | `?Create@UITitle_BBTY@@…` | decomp json；无 plan | 缺别名（`UITitle_BBTY_CreateFromScriptvoid_00451e…`） |
| 17 | `0x0053c440` | `?Create@gbBinkVideo@@…` | decomp json；无 plan | 缺别名（`gbBinkVideo_CreateDeviceint_int_int_int_…`） |
| 18 | `0x0043de40` | `?HideAll@JusticeBookUI@@UAEXXZ` | decomp json；**functions 条目** | 别名已在 `functions.json`（`HideAll_3DE40`），但符号仍是 mangled 名，门=改名/别名接线 |
| 19 | `0x004c45a0` | `?Update@CEffCylinder@@…` | decomp json；无 plan | 缺别名（`CEffCylinder_UpdateFramefloat_004c45a0.j…`） |
| 20 | `0x004c7150` | `?Update@CEffExplosive@@…` | decomp json；无 plan | 缺别名（`CEffExplosive_UpdateFramefloat_004c7150.…`） |
| 21 | `0x004c9ed0` | `?Update@CEffGrid@@…` | decomp json；无 plan | 缺别名（`CEffGrid_UpdateFramefloat_004c9ed0.json`） |
| 22 | `0x004cbfc0` | `?Update@CEffMeteor@@…` | decomp json；无 plan | 缺别名（`CEffMeteor_UpdateFramefloat_004cbfc0.jso…`） |
| 23 | `0x004d0bd0` | `?Update@CEffModel@@…` | decomp json；无 plan | 缺别名（`CEffModel_UpdateDurationint_004d0bd0.jso…`） |
| 24 | `0x004d4fc0` | `?Update@CEffSParticle@@…` | decomp json；无 plan | 缺别名（`CEffSParticle_UpdateFramefloat_004d4fc0.…`） |
| 25 | `0x004d4570` | `?Update@CEffShock@@…` | decomp json；无 plan | 缺别名（`CEffShock_UpdateSegmentint_004d4570.json`） |
| 26 | `0x004c8bf0` | `?Update@CEffgbParticle@@…` | decomp json；无 plan | 缺别名（`CEffgbParticle_UpdateFramefloat_004c8bf0…`） |
| 27 | `0x00407b50` | `?Update@SceneObj@@…` | decomp json；无 plan | 缺别名（`SceneObj_UpdateAutoDeleteuint_00407b50.j…`） |
| 28 | `0x0052e8c0` | `?Update@UI3DCtrl@@…` | decomp json；无 plan | 缺别名（`UI3DCtrl_UpdateRotationvoid_0052e8c0.jso…`） |
| 29 | `0x00532d60` | `?Update@UIScene@@…` | decomp json；无 plan | 缺别名（`UIScene_UpdateAlphavoid_00532d60.json`） |

分布：**decomp 有体 28 / 无 1**；**plan 有行 1**；**functions 条目 1**；**skip_functions 0**；**ida 函数表 0**。
门统计：plan decision **1**（#2，且是产物对，不是回迁目标）；「缺 mangled↔已发射体名别名/改名」**28**。

复现：

```bash
python3 - <<'PY'
import json,os
t=json.load(open('data/status/never_emitted_triage.json'))
a=[r for r in t['rows'] if r['bucket']=='A_relocate']
p=json.load(open('data/annotations/decompile_plan/entity_decisions.json'))
rows=p if isinstance(p,list) else p.get('decisions') or p.get('rows')
pv={r.get('va') for r in rows}
dc=os.listdir('asm/pal3/decomp')
hit=sum(1 for r in a if any(r['va'][2:].lower() in f.lower() for f in dc))
print(len(a), hit, len([r for r in a if r['va'] in pv]))
PY
# 期望 29 28 1
```

## 3. 为什么 plan-only 不可达

1. plan `exclude` = 不导出/不发射；1052 条 exclude 行对应 VA 全部无 decomp 体。
2. A29 有体的 28 条本来就是默认 `decompile`，再设 `decompile` 不改变任何字节。
3. unresolved 是 mangled 名与已发射体名不一致，属**命名/别名**层；plan 文件没有「VA→别名」的消费者
   （`target_name` 只对 `reason=thunk` 的 skip 视图生效，且会连 body 一起跳过）。

## 4. 下一张卡建议（需扩写域）

- 写域：`data/annotations/structs/` + `data/annotations/functions.json`（`#635` 在改 structs，需排队）。
- 动作（Top10 优先）：把 method `name` 改为 mangled 解码名或反向，旧名保留在 `alias_of`/`name_note`；
  逐条按 vtable 槽核签名与 this 调整。`JusticeBookUI::HideAll` 已具 functions 条目，只差接线。
- 量测：`match` 前后 `L1 / population / LOST` 三限定 + `link_census` unresolved 数；`ok/sum` 不变。
- 本条为建议，本卡不执行。

## 5. 边界

- 只新增本 doc；`decompile_plan/`、`structs/`、`functions.json`、`asm/` 零改动。
- 未跑 codegen/probe/match/apply/export；本卡不产生字节变化，无 L1 读数（按 lead 口径）。
