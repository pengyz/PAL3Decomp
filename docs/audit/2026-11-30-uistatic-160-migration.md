# UIStatic 152 → 160 落地核实（#116）

结论先说：**闭包已核实（52 类，39 类需动），但这一次落地在纯注解层不成立**——
`MainEquipUI.cpp` 由 2 错变 10 错、全量 census ok 165→161、`match` L1 206→195（11 LOST），
按卡面「变多即回滚」的铁律已回滚；本文留核实表、负读数与复跑命令，供裁定 A/B/C。

## 0 复跑命令

```bash
# 1) 落地（仅本卡实验分支；当前仓库已回滚，不要直接再跑）
python3 tools/run_apply_export_idalib.py          # apply+export，RC=0，约 135s
python3 pipeline/cli.py codegen all               # 会连带 probe s2
python3 pipeline/cli.py probe all
python3 pipeline/cli.py match                     # 读 ratchet 四行
# 2) 回滚
cp /tmp/ccct116_backup/*.json data/annotations/structs/
python3 tools/run_apply_export_idalib.py
python3 pipeline/cli.py codegen all --skip-probe
python3 pipeline/cli.py probe all
```
（`/tmp/ccct116_backup/` 是本次实验前的原样 53 个 JSON 备份；回滚后 `git status --porcelain data/annotations/structs` 为空。）

## 1 判据底料（lead 已给，未重开 IDA）

- `UIStatic` 真尺寸 160：
  - `0x46ea84 mov DWORD PTR [esi+0x486c],ecx`
  - `0x46ea90 mov DWORD PTR [esi+0x4870],eax`
  - 相对 `PropUI::m_Flag@0x47D4` 是 `+0x98`/`+0x9C` ⇒ 类型至少 0xA0；
  - `m_OutFrameT@0x4874 = 0x47D4+0xA0`，其后 `m_OutFrameR@0x4914` / `m_OutFrameL@0x49B4` / `m_OutFrameB@0x4A54` 连续 0xA0；
  - PDB `union UIStatic size=160`。
- `UIParticle` 584 → 592 的直接内联证据：`_element@0x1a4`（UIStatic）结束 0x23c，下一成员 `_sizeX@0x23c` 差 0B ⇒ 元素内联直证，不是推断。

## 2 闭包边界（52 类，其中 39 类需动）

闭包=「UIStatic/UIParticle 为根，沿成员类型与基类双向传递」：

- 根：`UIStatic`、`UIParticle`（各自 +8）。
- 继承链：`UIStaticEX`、`UIStaticEXA`、`UIStaticFlip`、`UIStaticRM`、`UIStaticCB`（基类 +8 带动自身成员整体后移）。
- 直内联：39 类中 24 类含 1–6 个 `UIStatic` 值成员或数组。
- 数组传递：`UIParticle[N]` 用户 → `UITitle_JDHY`(128×2)、`SwordUI`(128×2)、`EquipUI`(128×2)、
  `RoleStatePanel`(128×2)、`MainPropUI`(128×2)、`LineupUI`(128×2)、`StateUI`(128×2)、
  `SkillUI`(144)、`JusticeBookUI`(36×2)。
- 只被包含但布局不变（13 类）：如 `UISceneFrm`/`CScreenMode`/`CCBUIPanel`/`PropUI` 类尾有 padding，
  成员位移被 padding 吸收，`binary_size` 不变。
- **未动**：`UIListBox`、`MUIDialog`（卡面明确禁止顺手改）。

「gap 吸收」规则（本次实现）：
对每个内联点，若 `下一成员偏移 − (本成员偏移 + 旧尺寸) = 0` 才把后续成员整体后移 `(新尺寸−旧尺寸)`；
若 gap ≥ 增量，则尺寸不增、成员不动（8B 洞被新类型尾部自然吃掉）；类尾按 4 字节对齐。

## 3 逐类核实表（39 类）

| 类 | 改前 | 改后 | Δ | 二进制判据 |
|---|---|---|---|---|
| UITitle_JDHY | 290488 | 298584 | +8096 | `m_ParticlesBack@0x12f0`（UIParticle×128）结束于0x136f0，下一成员 `m_ParticlesFront@0x136f0` 差0B ⇒ 需1024B；`m_ParticlesFront@0x136f0`（UIParticle×128）结束于0x25af0，下一成员 `m_unk_0x25AF0@0x25af0` 差0B ⇒ 需1024B |
| SwordUI | 402824 | 407544 | +4720 | `m_btnPar@0x6c88`（UIParticle×128）结束于0x19088，下一成员 `m_btnPar2@0x19088` 差0B ⇒ 需1024B；`m_btnPar2@0x19088`（UIParticle×128）结束于0x2b488，下一成员 `m_aSlotRects@0x2b488` 差0B ⇒ 需1024B |
| EquipUI | 266260 | 269268 | +3008 | `m_par@0x1414`（UIParticle×128）结束于0x13814，下一成员 `m_par2@0x13814` 差0B ⇒ 需1024B；`m_par2@0x13814`（UIParticle×128）结束于0x25c14，下一成员 `m_equipEffectState@0x25c14` 差0B ⇒ 需1024B |
| RoleStatePanel | 176256 | 178976 | +2720 | `m_par@0x12f8`（UIParticle×128）结束于0x136f8，下一成员 `m_par2@0x136f8` 差0B ⇒ 需1024B；`m_par2@0x136f8`（UIParticle×128）结束于0x25af8，下一成员 `m_bRtVisible@0x25b78` 差128B ⇒ 需1024B |
| MainPropUI | 219984 | 222032 | +2048 | `m_particlePoolUpdateByMode@0x1300`（UIParticle×128）结束于0x13700，下一成员 `m_particlePoolLoadLibrary@0x13700` 差0B ⇒ 需1024B；`m_particlePoolLoadLibrary@0x13700`（UIParticle×128）结束于0x25b00，下一成员 `m_unk_0x25B00@0x25b00` 差0B ⇒ 需1024B |
| LineupUI | 162772 | 164692 | +1920 | `m_btnPar@0x1258`（UIParticle×128）结束于0x13658，下一成员 `m_btnPar2@0x13658` 差0B ⇒ 需1024B；`m_btnPar2@0x13658`（UIParticle×128）结束于0x25a58，下一成员 `m_aParGroupOn@0x25ad8` 差128B ⇒ 需1024B |
| StateUI | 171244 | 173164 | +1920 | `m_unk_0x1388@0x1388`（UIParticle×128）结束于0x13788，下一成员 `m_unk_0x13788@0x13788` 差0B ⇒ 需1024B；`m_unk_0x13788@0x13788`（UIParticle×128）结束于0x25b88，下一成员 `m_unk_0x25c08@0x25c08` 差128B ⇒ 需1024B |
| SkillUI | 101940 | 103092 | +1152 | `m_aResultPar@0x3adc`（UIParticle×144）结束于0x1835c，下一成员 `m_aResultRects@0x1835c` 差0B ⇒ 需1152B |
| JusticeBookUI | 56192 | 56752 | +560 | `m_ParticlesA@0x372c`（UIParticle×36）结束于0x894c，下一成员 `m_ParticlesB@0x894c` 差0B ⇒ 需288B；`m_ParticlesB@0x894c`（UIParticle×36）结束于0xdb6c，下一成员 `m_FadeState@0xdb7c` 差16B ⇒ 需288B |
| me_RoleState | 9372 | 9700 | +328 | `m_Headbk@0x0`（UIStatic×1）结束于0x98，下一成员 `m_Head@0x98` 差0B ⇒ 需8B；`m_Name@0x1f0`（UIStatic×1）结束于0x288，下一成员 `m_Jing@0x288` 差0B ⇒ 需8B |
| MagicUI | 267300 | 267540 | +240 | `m_Frame@0xa548`（UIStatic×1）结束于0xa5e0，下一成员 `m_TimeMoney@0xa5e0` 差0B ⇒ 需8B；`m_TimeMoney@0xa5e0`（UIStatic×1）结束于0xa678，下一成员 `m_OutFrameT@0xa678` 差0B ⇒ 需8B |
| Note_Item | 3560 | 3728 | +168 | `m_NoteID@0x168`（UIStatic×1）结束于0x200，下一成员 `m_NoteState@0x200` 差0B ⇒ 需8B；`m_NoteState@0x200`（UIStatic×1）结束于0x298，下一成员 `m_HeadShot_NO_SEL@0x298` 差0B ⇒ 需8B |
| m_RoleState | 4132 | 4292 | +160 | `m_Headbk@0x0`（UIStatic×1）结束于0x98，下一成员 `m_Head@0x98` 差0B ⇒ 需8B；`m_Name@0x1f0`（UIStatic×1）结束于0x288，下一成员 `m_Jing@0x288` 差0B ⇒ 需8B |
| p_RoleState | 4132 | 4292 | +160 | `m_Headbk@0x0`（UIStatic×1）结束于0x98，下一成员 `m_Head@0x98` 差0B ⇒ 需8B；`m_Name@0x1f0`（UIStatic×1）结束于0x288，下一成员 `m_Jing@0x288` 差0B ⇒ 需8B |
| CCBRoleStatePanel | 4132 | 4292 | +160 | `m_Headbk@0x0`（UIStatic×1）结束于0x98，下一成员 `m_Head@0x98` 差0B ⇒ 需8B；`m_Name@0x1f0`（UIStatic×1）结束于0x288，下一成员 `m_Jing@0x288` 差0B ⇒ 需8B |
| CCBRoleStatePanelM | 4132 | 4292 | +160 | `m_Headbk@0x0`（UIStatic×1）结束于0x98，下一成员 `m_Head@0x98` 差0B ⇒ 需8B；`m_Name@0x1f0`（UIStatic×1）结束于0x288，下一成员 `m_Jing@0x288` 差0B ⇒ 需8B |
| CCBRoleStatePanelS | 3788 | 3948 | +160 | `m_Headbk@0x0`（UIStatic×1）结束于0x98，下一成员 `m_Head@0x98` 差0B ⇒ 需8B；`m_Head@0x98`（UIStatic×1）结束于0x130，下一成员 `m_Name@0x130` 差0B ⇒ 需8B |
| s_RoleState | 3788 | 3948 | +160 | `m_Headbk@0x0`（UIStatic×1）结束于0x98，下一成员 `m_Head@0x98` 差0B ⇒ 需8B；`m_Head@0x98`（UIStatic×1）结束于0x130，下一成员 `m_Name@0x130` 差0B ⇒ 需8B |
| DealUI | 3080 | 3144 | +64 | `m_FlagT@0x54`（UIStatic×1）结束于0xec，下一成员 `m_FlagB@0xec` 差0B ⇒ 需8B；`m_FlagB@0xec`（UIStatic×1）结束于0x184，下一成员 `m_FlagM@0x184` 差0B ⇒ 需8B |
| UISceneFace | 1780 | 1844 | +64 | `m_face@0x22c`（UIStatic×3）结束于0x3f4，下一成员 `m_bk@0x3f4` 差0B ⇒ 需24B；`m_bk@0x3f4`（UIStatic×1）结束于0x48c，下一成员 `m_clicktime@0x48c` 差0B ⇒ 需8B |
| UIScenePanel | 14236 | 14292 | +56 | `m_Static_360@0x168`（UIStatic×1）结束于0x200，下一成员 `m_pSubPanel@0x200` 差0B ⇒ 需8B；`m_Static_10496@0x2900`（UIStatic×1）结束于0x2998，下一成员 `m_Static_10648@0x2998` 差0B ⇒ 需8B |
| UIChatRest | 9516 | 9564 | +48 | `m_FlagT@0x68`（UIStatic×1）结束于0x100，下一成员 `m_FlagB@0x100` 差0B ⇒ 需8B；`m_FlagB@0x100`（UIStatic×1）结束于0x198，下一成员 `m_FlagM@0x198` 差0B ⇒ 需8B |
| LineupPlank | 712 | 736 | +24 | `m_Up@0x0`（UIStatic×1）结束于0x98，下一成员 `m_Name@0x98` 差0B ⇒ 需8B；`m_Name@0x98`（UIStatic×1）结束于0x130，下一成员 `m_Dw@0x130` 差0B ⇒ 需8B |
| UISceneMap | 1012 | 1028 | +16 | `m_base@0x19c`（UIStatic×1）结束于0x234，下一成员 `m_compass@0x234` 差0B ⇒ 需8B；`m_compass@0x234`（UIStaticEX×1）结束于0x2ec，下一成员 `m_mapbk@0x2ec` 差0B ⇒ 需8B |
| UIStaticEX | 184 | 192 | +8 | 基类 `UIStatic`：152→160，本类成员整体后移 |
| UIStaticFlip | 156 | 164 | +8 | 基类 `UIStatic`：152→160，本类成员整体后移 |
| UIAnimateCtrlEX | 1012 | 1020 | +8 | `m_Frame@0x19c`（UIStatic×1）结束于0x234，下一成员 `m_ResultWnd@0x234` 差0B ⇒ 需8B |
| UIStaticEXA | 192 | 200 | +8 | 基类 `UIStaticEX`：184→192，本类成员整体后移 |
| UIParticle | 584 | 592 | +8 | `_element@0x1a4`（UIStatic×1）结束于0x23c，下一成员 `_sizeX@0x23c` 差0B ⇒ 需8B |
| UIStatic | 152 | 160 | +8 | 基类 `UIWnd`：68→68，本类成员整体后移 |
| UIStaticRM | 180 | 188 | +8 | 基类 `UIStatic`：152→160，本类成员整体后移 |
| _CLOUD | 204 | 212 | +8 | `_cloud@0x0`（UIStatic×1）结束于0x98，下一成员 `_cloudRc@0x98` 差0B ⇒ 需8B |
| UIStaticCB | 156 | 164 | +8 | 基类 `UIStatic`：152→160，本类成员整体后移 |
| UIGameOver | 232 | 240 | +8 | `m_Blood@0x4c`（UIStatic×1）结束于0xe4，下一成员 `m_fTime@0xe4` 差0B ⇒ 需8B |
| ChoseCompose | 3770 | 3772 | +2 | 基类 `UIFrameWnd`：72→72，本类成员整体后移 |
| UISceneFrm | 3288 | 3288 | +0 | `m_map@0x48`（UISceneMap×1）结束于0x43c，下一成员 `m_face@0x43c` 差0B ⇒ 需16B |
| CScreenMode | 5496 | 5496 | +0 | `m_FrameB@0x118`（UIStatic×1）结束于0x1b0，下一成员 `m_StaticArray@0x1b0` 差0B ⇒ 需8B |
| CCBUIPanel | 22112 | 22112 | +0 | `m_unk_0x168@0x168`（UIStatic×1）结束于0x200，下一成员 `m_aSlots@0x200` 差0B ⇒ 需8B |
| PropUI | 29056 | 29056 | +0 | `m_Frame@0x46e0`（UIStatic×1）结束于0x4778，下一成员 `m_EmbedUI3DCtrl@0x4778` 差0B ⇒ 需8B；`m_Flag@0x47d4`（UIStatic×1）结束于0x486c，下一成员 `m_nTodo_486C@0x486c` 差0B ⇒ 需8B |
合计 39 类

注：`UISceneFrm`/`CScreenMode`/`CCBUIPanel`/`PropUI` 的 Δ=0 表示尺寸不变、成员偏移前移 8（padding 吸收）；
`ChoseCompose` 的 +2 是该类类尾原本不齐 4 字节，闭包后按 4 对齐所致，属**待复核项**（怀疑含 union 视图）。

## 4 落地读数（全量，非抽样）

| 指标 | 改前（当前 HEAD 复跑） | 落地后 | 回滚后 |
|---|---|---|---|
| census | 229 / ok165 / fail64 | 229 / ok161 / fail68 | 229 / ok165 / fail64 |
| `MainEquipUI.cpp` | 2 错（L1103 C2113、L3029 C2664） | **10 错**（新增 C2440×5、C2664×4） | 2 错 |
| `match` L1 | 206 | 195 | 206 |
| semantic | 12 | 12 | 12 |
| population | 1249/1364 | 1167/1269 | 1249/1364 |
| coverage | 103 | 94 | 103 |

落地后 `match` 的 11 条 LOST：
`CCBPanelSlot::??_G @0x4431b0`、`CCBUIPanel::FocusCurrentRole @0x449b90`、`CCBUIPanel::SetUserData @0x449980`、
`CCBUIPanel::??_G @0x4461d0`、`TaskBookUI::Reset @0x456200`、`TaskBookUI::??_G @0x454080`、
`UIAnimateCtrlEX::SetTextBottom @0x5307d0`、`UIAnimateCtrlEX::??_G @0x4523f0`、
`UICoverFrm::SetCoverTexture @0x44d7d0`、`UITitle_JDHY::Render @0x4b2d00`、`UITitle_JDHY::??_G @0x4b05b0`。

## 5 阻断点：不是漏类，是 codegen 的「成员值当函数指针」形态

`MainEquipUI.cpp` 新增 9 条的失败点（生成产物原文）：

```c
((void (*)(Parent_Data **, int, _DWORD *, char *, _DWORD, MainEquipUI *))m_fonttype[7])(
    &this->me_Role[2].m_RoleAtt[7].m_fonttype, ...);
(*(void (**)(tagRECT *, int, _DWORD *, MainEquipUI *))(left + 16))(
    &this->me_Role[2].m_RoleAtt[8].m_rect, ...);
```

`me_RoleState` 从 9372 → 9700（+8×41 个内联 UIStatic），成员偏移一移，`m_fonttype` / `m_rect` 这些
「在旧偏移上是指针、在新偏移上是对象」的字段就换位 ⇒ 铸函数指针处报 C2440/C2664。
同一批错误在 #82 的 54 类全量落地里出现过一次（`MainEquipUI 2→8`），本次是同一机理。

⇒ 纯注解层二选一：
- 保留旧偏移：`check_annotations` 会报 C10「UIStatic 160 与后续成员重叠」；
- 改偏移：codegen 的 cast 发射要让位（`pipeline/gen/`，不在本卡写域）。

## 6 回滚证明

```text
$ git status --porcelain data/annotations/structs
（空）
$ python3 pipeline/cli.py probe all   → 229 / ok165 / fail64
$ MainEquipUI.cpp                    → fail，2 错（L1103 C2113、L3029 C2664）
$ python3 pipeline/cli.py match      → previous 204 -> current 206（未 rebaseline）
```

## 7 待裁定

- **A**（推荐）：本卡交「核实表 + 负读数 + 回滚证明」，codegen cast 形态另开卡；
- **B**：扩写域到 `pipeline/gen/`（跨层，不建议）；
- **C**：只落不触发该类 cast 的子集——需重新划闭包，预期牺牲 `RoleState`/`UIParticle` 大户的 L1。

## 8 裁定与后续实测（2026-11-29 19:00–19:51）

**lead 裁定（thread seq12）**：走 A——本卡收口为「核实表 + 负读数 + 回滚证明（零落地）」，
落地移交 #121 `tsk_01M8KH8BPJ7ZTC65WQ6TVF`「UIStatic 尾 8B（+0x98/+0x9C）类型设计与 UIStatic 160 落地」。

**本节新增两条实测**（19:38–19:51，均在回滚后再次还原）：

1. **基类传递缺口**：§2 表里 `UIStaticCB/EX/Flip/RM/EXA` 只写了 `+8`，没有写「自身成员后移」。
   按基类增量补算后：`classes with base delta 6, members moved 21`，
   `UIStaticCB=164 / UIStaticEX=192 / UIStaticFlip=164 / UIStaticRM=188 / UIStaticEXA=200`；
   `tools/run_apply_export_idalib.py` **RC=0**、`Exported: 3584`、`FATAL=0`。
   未补时 apply 报 7 个 `[FATAL] Struct import failed ... invalid member_size`
   （`UIStaticCB: binary_size=156, base=UIStatic` 等，成员落在基类 160 内）。
2. **尾 8B 用 `unsigned int[2]` 时 MainEquipUI 从 10 错降到 8 错**
   （`probe_compile.py s2` scoped：C2664×6 + C2440×2；`unsigned char[8]` 那次为 10 错）。
   剩余两族：`L90 C2440 const int → enum UIButton::UIBUTTON_STATE`、
   `L3101 C2440 Parent_Data → 函数指针`；`L285/1542/1685/2841/3184/3232 C2664 'unsigned char *' → 'char *'`。
   ⇒ 单一尾类型不足，需按站点分型/union（#121 段①）。

**最终树状态（19:51 复核）**：`git status --porcelain data/annotations/structs` 0 行；
apply/export RC=0；`codegen all` 后 scoped probe `MainEquipUI` **2 错**（C2113、C2664）；
`probe all` 229/165/64；`s4_baseline` 未改、未 `--rebaseline`。
