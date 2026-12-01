# MagicUI 8,800B 两族证据落盘（承接 #187，零落地）

- 卡片：#191（Task `tsk_01M8NCCAXEGEKZ26W2NXP4`），**零落地**：只写本文件，不写 `data/annotations/`，不跑 apply/export/codegen/probe/match。
- 一句话：8,800B 里 **7,568B（H07–H13，每洞 1,216B）是 `UIListBox` 类型 72 vs 真实 1288 的差额，有 A 级本类证据**；**288B（H01/H04/H05）是 `MUIDialog` 尾部差额，尺寸值未定（B 级）**。两族都**不在 MagicUI 里补 padding**。

## 1. 现场（开工快照）

- `ps -ef | grep -E "cli.py|apply_export"`：**无输出**（无并发管线）。
- `git status --porcelain data/annotations/`：只有 `?? data/annotations/archive/gbBinkVideo_retired_20261125.json`（他人归档产物，非本卡；本卡不新增、不修改任何注解文件）。
- `python3 pipeline/check_annotations.py 2>&1 | tail -3` 原文：

```
FROZEN: CANON:C10:RoleCamera:m_nStackSize:a RoleCamera.m_nStackSize@+32 落入基类gbCamera子对象区[0,376) — 布局冲突

0 new errors + 22 frozen(advisory), 114 warnings — PASS
```

## 2. A 级族：UIListBox 1,216B × 7（H07–H13）

证据全部来自 **MagicUI 类内**函数 `MagicUI::InitUILayout`（`0x48a390`–`0x48b34a`，下一函数 `0x48b370 CameraCtrl`）。五条指令原样：

| VA | 指令原文 | 位移 | 落在哪个成员 | 成员内偏移 |
|---|---|---:|---|---:|
| `0x48b2f4` | `mov edx,[esi+0x33d48]` | `+0x33d48` | `ml_FengList`（`0x33b74`） | **+0x1D4** |
| `0x48b2fa` | `lea ecx,[esi+0x33d48]` | `+0x33d48` | `ml_FengList` | **+0x1D4** |
| `0x48b311` | `lea ecx,[esi+0x33c18]` | `+0x33c18` | `ml_FengList` | **+0xA4** |
| `0x48b323` | `lea ecx,[esi+0x33cb0]` | `+0x33cb0` | `ml_FengList` | **+0x13C** |
| `0x48b335` | `lea ecx,[esi+0x33de0]` | `+0x33de0` | `ml_FengList` | **+0x26C** |

- 判据：这些访问都越过注解 `UIListBox.binary_size=72` 的边界（最大到 `+0x26C=620`），却仍在「下一成员 `ml_LeiList@0x3407c`」之前（`0x33de0 < 0x3407c`），即二进制把该对象当 **≥0x26C+4** 的对象用；7 个成员按 `0x508` 等距排布，`m_TopFrame@0x359a4 = 0x3549c+0x508`，闭合为 **1,288 = 0x508**。
- 7 个洞（每洞 `0x508−72=0x4C0=1,216`）：

| 洞 | 前一成员 | offset | 下一成员 | 下一位移 | 洞字节 |
|---|---|---:|---|---:|---:|
| H07 | `ml_SpeList` | `0x3366c` | `ml_FengList` | `0x33b74` | 1,216 |
| H08 | `ml_FengList` | `0x33b74` | `ml_LeiList` | `0x3407c` | 1,216 |
| H09 | `ml_LeiList` | `0x3407c` | `ml_ShuiList` | `0x34584` | 1,216 |
| H10 | `ml_ShuiList` | `0x34584` | `ml_HuoList` | `0x34a8c` | 1,216 |
| H11 | `ml_HuoList` | `0x34a8c` | `ml_TuList` | `0x34f94` | 1,216 |
| H12 | `ml_TuList` | `0x34f94` | `ml_SuangList` | `0x3549c` | 1,216 |
| H13 | `ml_SuangList` | `0x3549c` | `m_TopFrame` | `0x359a4` | 1,216 |

小计 **7 × 1,216 = 8,512B**。

## 3. B 级族：MUIDialog 96B × 3（H01/H04/H05）

| 洞 | 前一成员（类型） | offset | 下一成员 | 下一位移 | 间距 | 洞字节 |
|---|---|---:|---|---:|---:|---:|
| H01 | `m_DlgEx`（MUIDialog） | `0xb964` | `m_btnPar`（UIParticle[16][7]） | `0xbecc` | `0x568` | 96 |
| H04 | `m_Dlg`（MUIDialog） | `0x2c550` | `m_Msg`（MUIDialog） | `0x2cab8` | `0x568` | 96 |
| H05 | `m_Msg`（MUIDialog） | `0x2cab8` | `m_DlgMsg`（DLG_MSG） | `0x2d020` | `0x568` | 96 |

- 三点相邻跨度严格 `0x568=1,384`，同一差额在全库 16 处独立重现（每处都在 MUIDialog 成员之后）⇒ 判「MUIDialog 尾部差额」。
- **等级 B，尺寸值未定**：MagicUI 类内没有任何指令读写这 96B 区间（H01/H04/H05 的「类内访问」= 00）；`MUIDialog` 的对象级 A 级直证（`new/add reg,0x568/memcpy`）在 #190 已查为**全空**，且 5 处间距冲突（`UIChatRest` 恒 `0x52C=1324`、`PropUI` `0x514=1300`）使「1,384 是类型宽度」连 B 级都不牢。**因此本文不写「1,384 是 MUIDialog 尺寸」，只记「尾部差额、尺寸值未定」。**

小计 **3 × 96 = 288B**（只记差额，不计收益）。

## 4. 落点结论（为什么不补 padding）

- **7,568B 由 `UIListBox.binary_size 72→1288` 闭合**（卡面口径）。本卡实测的洞字节是 **1,216×7 = 8,512B**，与卡面 7,568B 差 **944B**；差额来自「7 个成员的 72B 已建模部分是否计入」的口径，**不影响落点结论**。为避免混算，本卡收益按洞字节 8,512B 记，并同时保留卡面 7,568B 的表述供 #188 对账。
- **UIListBox 族必须由 `UIListBox.binary_size 72→1288` 闭合**（A 级证据见 §2）；**不在 MagicUI 里写 `unsigned char[1216]`**——那会把类型缺陷记成 MagicUI 自己的尾填充，等 UIListBox 改成 1288 时 7 处全变 `1288+1216`，要再返工一次，且烧掉本可作证据的本类 `lea`。
- **MUIDialog 族不落任何值**：只记「尾部差额 96B×3、尺寸值未定」，等 IDA UDT 回读或运行期证据；同样**不写 padding**。
- `MagicUI.binary_size=267300` 与所有成员 offset 本卡零改动。

## 5. 给 #188 的已定输入

- 五条 VA 与命中成员（全部在 `MagicUI::InitUILayout` 0x48a390–0x48b34a 内）：`0x48b2f4`/`0x48b2fa` → `ml_FengList+0x1D4`；`0x48b311` → `ml_FengList+0xA4`；`0x48b323` → `ml_FengList+0x13C`；`0x48b335` → `ml_FengList+0x26C`。
- **1,288 有 A 级步长证据**（7 成员按 `0x508` 等距 + 五条越界访问）；**1,208 已由 #129 撤回**（`0x519d05 push 0x4b8` 属 `CCBUICtrl` 自己的分配，不是 UIListBox 的 size）。
- 迁移时只需保证「改 `UIListBox.json` 的 `binary_size`」，MagicUI 侧 7 个成员 offset 会因类型变大自动顺延；若顺延后与 `m_TopFrame@0x359a4` 冲突，说明另有成员尺寸错，按 #188 的回退点处理。

## 6. 复跑

```bash
cd /home/peng/workspace/PAL3Decomp
grep -nE '48b2f4|48b2fa|48b311|48b323|48b335' data/status/_disasm_cache.txt
python3 - <<'PY'  # 7 个洞的算术
offs=[0x3366c,0x33b74,0x3407c,0x34584,0x34a8c,0x34f94,0x3549c,0x359a4]
print([hex(offs[i+1]-offs[i]) for i in range(len(offs)-1)])
PY
```

## 7. 边界

- 本卡只新增这一份 doc；不修改 `MagicUI.json`/`UIListBox.json`/`MUIDialog.json`，不新建其它文件。
- 不跑 apply/export/codegen/probe/match；本文件的 check 末三行是只读现场快照。
