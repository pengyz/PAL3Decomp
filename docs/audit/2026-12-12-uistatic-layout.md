# UIStatic 布局重建（#686）：卡面 160 不可落地，按证据回退 152

日期：2026-12-12
写域：`data/annotations/structs/UIStatic.json`、本文件。

## 1. 结论（先看这个）

**`binary_size 152→160` 未能落地，已按证据回退到 152。** 三条硬阻断：

1. **apply 直接失败**：把 `UIStatic.binary_size` 改 160 后跑 `tools/run_apply_export_idalib.py`，导出报
   `[FATAL] Struct import failed: UIRoleSelectDialog → add member +432 'm_face' type 'UIStaticFlip' FAILED: invalid member_size=18446744073709551615`
   及 `UISceneMap m_compass(UIStaticEX)`、`CG_UI m_pTimeHunDigit(UIStaticRM)` 同型；`UIStaticCB/UIStaticEX` 成
   incomplete UDT shell，`[WARN] 8 struct imports FAILED`，export 未完成 ⇒ 后续 S2/check 无法成立。
   根因：派生类 `UIStaticCB`/`UIStaticFlip` 的 `binary_size` 仍是 **156 < 160**（基类不能大于派生类），
   且本卡写域只有 `UIStatic.json` + 本文，不能改派生类。
2. **卡面引用的二进制证据归属错误**：`#685` W1 的 `0x004CC54F [esi+0x94]` / `0x4CC562 [esi+0x98]` /
   `0x4CC575 [esi+0x9c]` 位于 `CEffMeteor_RenderEffectPass`（`0x4CC290`，decomp 文件
   `asm/pal3/decomp/CEffMeteor_RenderEffectPassfloat_004cc290.json`），`esi` 是特效对象，不是 UIStatic；
   不能作为 `UIStatic=160` 的证据。W1 自己也注明 `0x004CC588 fadd [esi+0xa0]` 归属待核（若属 UIStatic 则 ≥164）。
3. **UIStatic 真 ctor 的写域止于 0x94**：`UIStatic` vtable=`0x56ADD0`（`UIStatic.json` 既有 `_strip_note` 已钉死；
   `0x56AD88` 是 UIPushButton）。ctor `0x4422E0-0x442360`（`data/status/_disasm_cache.txt`）：
   `0x442312 mov [esi+0x54],eax`、`0x442315 mov [esi+0x58],eax`、`0x442338 mov [esi+0x44],8`、
   `0x44233f mov [esi+0x5c],ecx`、`0x442342 mov BYTE PTR [esi+0x8c],cl`、`0x442348 mov [esi+0x90],0x114`、
   `0x442352 mov [esi+0x94],-1`，**止于 0x94，未初始化 0x98/0x9c**。
   `0x98` 的 DWORD 写 `0x00442D0E mov [esi+0x98],1` 出现在 vtable `0x56ADF0` 的 ctor `0x442D00`（疑 `UIStaticEX`），
   说明 `0x98/0x9c` 更像是**派生类**字段，而不是基类尾部。

## 1.1 归属纠正（lead 裁定后补记，2026-12-12）

- **`#685` W1 的 A 级证据 `0x4CC54F/0x4CC562/0x4CC575` 归属错误**：它们属 `CEffMeteor_RenderEffectPass`（`0x4CC290`），
  不是 UIStatic。lead 已认下：`#685` 验收时未复核完，「152→160 只有 PDB、没有 A 级指令」，W1 应降为 **B 级**。
- **真 ctor `0x4422E0`（vtable `0x56ADD0`）写域止于 `0x94`**；`0x98/0x9c` 写在 `0x442D0E`（vtable `0x56ADF0` 的 ctor），
  支持「`0x98/0x9c` 属派生类」。
- **链条约束（本卡的真发现）**：派生 `UIStaticCB/UIStaticFlip` 注解 `156 < 160` ⇒ 基类不能先长；这条比尺寸本身重要，
  以后谁再提「UIStatic 到 160」都会撞它。
- lead 裁定：**① `UIStatic` 维持 152 收口**；不许为 160 改派生类（派生真尺寸 192/188/164/164，另卡 `#688` 同窗口落地）；
  `0x98/0x9c` 归属留 `#688`。

## 2. 做了什么

- 尝试：`binary_size 152→160` + 新增 `0x98 m_PureColor unsigned int`、`0x9c m_richtext int`（PDB + dword 写证据）。
- 实测：apply/export FATAL（见 §1.1）⇒ 按卡面「任一条不满足，按偏移回退并把失败原因写进 doc」回退：
  `git checkout -- data/annotations/structs/UIStatic.json`，重跑 apply→export→codegen 恢复 IDB 与树。
- 回退后读数见 §4。

## 3. 证据与建议

- 若要把 UIStatic 定成 160：必须**同卡**改 `UIStaticCB`、`UIStaticFlip`（156→≥160）以及所有派生类/嵌入类的
  尺寸与成员对齐；单独改基类会让 8 个 struct import 失败、整条管线不可跑。
- 若要按 152 收口：本卡应改判「152 维持」，把 `0x98/0x9c` 归到 vtable `0x56ADF0` 的派生类（疑 UIStaticEX）另卡重建。
- `0x54/0x58` 继续 `void *`、`0x5c` 继续 `Parent_Data *`：有 A 级 decomp 指针用法证据（`UIStatic::LoadResource`
  把 `m_textx` 当 `gbRefObject*` 释放），PDB 的 `int/gbFontType` 只作参考。

## 4. 回退后门禁（两态）

- 回退前（160）：apply/export FATAL，未产生 S2 读数。
- 回退后（152）：`S2 cpp: 231/231 ok`（census `generated_at` 待填）、`check` 尾行待填。
- `[D] FAIL` / `[Holes]`：待填（check 输出）。

## 5. 复跑

```bash
git checkout -- data/annotations/structs/UIStatic.json
python3 tools/run_apply_export_idalib.py
python3 pipeline/cli.py codegen all
python3 pipeline/cli.py check --no-write
```

## 6. 未覆盖

- UIStaticEX/UIStaticCB/UIStaticFlip/UIStaticRM 的尺寸与 0x98 归属（另卡）。
- 0x44 `pDebugTex` 与 PDB `m_bordersize int` 的冲突（不在 0x54..0xA0 范围，未动）。
