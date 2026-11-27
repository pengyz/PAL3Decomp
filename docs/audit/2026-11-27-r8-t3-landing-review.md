# CCBUIPanel 落位第三方核对（R8-T3，对齐 #122/#131 模板）

- 卡号：`tsk_01M8E586D73VWNVJNES5B0`（#136）
- 对象：`CCBUIPanel`（取自 #128 提交说明；文件 `data/annotations/structs/CCBUIPanel.json`，mtime 2026-11-27 16:53:20，sha256[:16]=8bd2365c88703ef4）
- 上游：#124 oracle `docs/audit/2026-11-27-r8-batch1-oracle-3.md`（11 行 Σ22,112）；#128 报告 `data/status/r128_r8t3_ccbuipanel_20261127.md`
- 只读：写面仅 `docs/audit/`；不改 annotation、不跑管线；新增仅报告与 `*_gen.py`

## §0 结论表

| 项 | 独立复算 | #128 提交 | 判定 |
|---|---|---|---|
| 尺寸 | 22,112（三证见 §2） | 22,112 不变 | 一致 |
| 成员 | 11 | 58→11 | 一致（#124 11 行映射见 §4） |
| bases | UIListBox@0（ctor 首调） | UIListBox@0 | 一致 |
| 洞面 | 6,288→**272B/1 段**（尾部 12B 是活字段，见 §5） | 284B/2 段 | **偏差 12B**：尾部不是未知区 |
| check | 0 new +34 frozen +111 warnings PASS | 同 | 一致 |
| L1 | 192→192，metric 逐项相同 | 192→192 | 一致（三限定见 §6） |
| checker | 8 类 PASS2/待落位5/偏差1，RC=1 | 未提 | ORACLE 无 CCBUIPanel，覆盖缺口 |

## §1 对象来源

#128 提交说明：目标类 `CCBUIPanel`，`#113` 排序第三位，段清单取自 `#124` 11 行 Σ=22,112，落位结果 58→11 员、bases UIWnd→UIListBox、洞 6,288→284B。本卡复核该结果，不引用卡面数字。

## §2 尺寸三证（独立）

1. **分配立即数唯一**：`original/PAL3.exe.asm:123627 push 5660h ; Size`；`grep -c "push    5660h"` = **1**。
2. **ctor 建链求和**：`sub_4460D0`（L111072–L111127）11 段：

| 段 | 长度 | 证据 |
|---|---|---|
| base UIListBox@0 | 72 | L111091 `call sub_43DCD0`（L96584 写表 0x56AD20） |
| header 0x48–0x58 | 16 | L111124–L111127 写 0,0,800,600 |
| gap 0x58–0x168 | 272 | ctor 无写（见 §5 未决） |
| UIStatic@0x168 | 152 | L111092 `call sub_4434C0`（表 0x56AE64） |
| CCBPanelSlot[38]@0x200 | 18,088 | L111096 `??_L(0x1DC,0x26)`；dtor L111185 `??_M(...,0x26,...)` |
| gap 0x48A8–0x48B8 | 16 | 现由 int@48A8 + 3 int@48AC/48B0/48B4 覆盖 |
| 表 0x56AC4C 对象@0x48B8 | 224 | L111102 `call sub_43A160`；dtor L111182 |
| UIRoleDialog@0x4998 | 1,368 | L111104 `sub_4A12F0` |
| UIRoleDialog@0x4EF0 | 1,368 | L111107 `sub_4A12F0` |
| 数据对象@0x5448 | 524 | L111110 `sub_431870`（清 512B+3 dword@+0x200） |
| tail 0x5654–0x5660 | 12 | ctor/dtor 不写，但方法体活字段（§5） |

Σ=**22,112**（脚本断言）。

3. **写界**：ctor 直写最高 `[esi+5654h]` 之前（0x5448 块内 +0x208=0x5650）；全库 `[esi+565x]` 形态存在（§5），但无 `[esi+5660h]` 及以上实例成员访问；dtor 逆序对称。

## §3 洞面归零复核（18 段 6,288B → 2 段 284B）

`data/status/archive/r8_t3_census_diff_20261127.json`：before 18 段 Σ6,288；after 2 段 `0x58–0x168(272)`、`0x5654–0x5660(12)` Σ284。

逐笔：

- `0x44–0x540(1,276)`：拆成 0x44 基类尾 4 + 0x48 rect 16 + **0x58–0x168 272 残留** + 0x168 UIStatic152 + 0x200 起槽数组；其余被结构覆盖。
- `0x548–0x5BC(116)`、`0x60C–0x618(12)`、`0x61C–0x700(228)`、`0x704–0x858(340)`、`0xB54–0xCA8(340)`、`0xCAC–0xE00(340)`、`0xE04–0xF58(340)`、`0xF5C–0x10DC(384)`、`0x10E0–0x10E4(4)`：全在 `CCBPanelSlot[38]@0x200` 元素内（元素步长 476，尾 0x48A8）。
- `0x48BC–0x495C(160)`、`0x497C–0x4988(12)`：在 224B 对象@0x48B8 内（0x48B8+224=0x4998）。
- `0x499C–0x4B60(452)`、`0x4B64–0x4EF0(908)`：UIRoleDialog#1 内（0x4998–0x4EF0）。
- `0x4EF4–0x5050(348)`、`0x5058–0x50B8(96)`、`0x50BC–0x5434(888)`：UIRoleDialog#2 内（0x4EF0–0x5448）。
- `0x5634–0x5660(44)`：32B 在数据对象@0x5448 内（到 0x5654）+ **12B 尾部**。

算术：6,288 − (1,276−272) − 116 − 12 − 228 − 340×4 − 384 − 4 − 160 − 12 − 452 − 908 − 348 − 96 − 888 − 32 = **284**；若按 §5 尾部 12B 为活字段，则真实残洞 = **272**。

**结论：下降不是改名漂移。** 16 段（6,004B）有明确覆盖对象（基类/header/UIStatic/槽数组/dialog/数据对象）；只有 0x58–0x168 272B 仍无构造证据，尾部 12B 是本卡新发现的活字段。

## §4 按 #124 段表逐段核（11 行，Σ22,112）

| #124 行 | 偏移/长度/等级 | 落位状态 | 本卡判断 |
|---|---|---|---|
| 1 | 0x0/72/A | 已落（bases UIListBox） | 通过：ctor 首调 sub_43DCD0 |
| 2 | 0x48/16/A | 已落 m_rcPanel | 通过：ctor 写 0,0,800,600 |
| 3 | 0x58/272/C | 未落 | 通过（不落）：仍无本类构造/方法证据 |
| 4 | 0x168/152/B | 已落 m_unk_0x168 UIStatic | 通过：构造长度 152，表 0x56AE64 待登记（B 级合理） |
| 5 | 0x200/18,088/A | 已落 m_aSlots[38] | 通过：??_L/??_M 步长 0x1DC、38 次、尾 0x48A8 |
| 6 | 0x48A8/16/C | 已落 int×4（48A8/48AC/48B0/48B4） | **升级有据**：#128 InitPanel L114306 `lea ebp,[esi+48A8h]`、L114310 写 0、L114326 `fild [ebp]`→`fstp [esi+495Ch]` |
| 7 | 0x48B8/224/B | 已落 uchar[224] | 通过：不透明块，不宣称类型 |
| 8 | 0x4998/1,368/A | 已落 UIRoleDialog | 通过 |
| 9 | 0x4EF0/1,368/A | 已落 UIRoleDialog | 通过 |
| 10 | 0x5448/524/B | 已落 uchar[524] | 通过：不透明块 |
| 11 | 0x5654/12/C | 未落 | **不通过**：#128 判“无构造/真未知”被方法体推翻（§5） |

新增成员 = 0（#124 行 6 的 16B 被拆成 4 个 int，行数变多但区间不变）；删除假成员 = 51（#128 已逐条归到元素/对象内部）；残洞应记 272B，不是 284B。

## §5 尾部 12B 反证（本卡关键发现）

`sub_44A2E0`（asm L115392）开头 `mov esi,ecx`（this），随后：

- L115403 `cmp [esi+5654h], bl`；
- L115405 `mov eax, [esi+565Ch]`；
- L115408 `cmp [esi+5655h], bl`；
- L115410/L115414/L115420/L115423 `mov [esi+5658h], ...`（滚动位置，0..255）；
- L115418 `mov [esi+5655h], bl`；L115421 `mov [esi+565Ch], eax`（倒计时/数量）。

调用点：`CCBUIPanel::Update`（`sub_44A1B0`）L115307 `mov ecx, esi` → L115308 `call sub_44A2E0`；同一 Update 后续 L115309 `lea ecx,[esi+4998h]` 访问本类 dialog，证明 esi 就是 CCBUIPanel 的 this。

⇒ 0x5654 是 byte 标志、0x5655 是 byte 方向、0x5658 是 int 滚动值、0x565C 是 int 计数/倒计时。**12B 全部有 this 访问，不是“真未知”**。

#128 的 284B 与 #124 的 “0x5654–0x5660 12B 真未知” 都应改为：272B 残留（0x58–0x168）+ 12B 已用字段待正名。建议落位卡追加 4 个成员：`m_bScrollActive uchar@5654`、`m_bScrollDir uchar@5655`、`m_nScrollPos int@5658`、`m_nScrollCount int@565C`（名字为语义候选，需按消费点再定）。

## §6 门禁复核（引用 #128 归档日志 + 本卡只读）

- `r8_t3_check2_20261127.log` 尾：`0 new errors + 34 frozen(advisory), 111 warnings — PASS`。
- `r8_t3_loop2_20261127.log` 尾：`apply rc=0/19.0s · export rc=0/146.5s · codegen rc=1/183.6s · probe rc=1/79.6s`，`S2 158/229`；codegen 恒红按既有容错。
- `match_before` 与 `match_after2` 的 `[metric]` 逐项相同：L1 192/matched1140/1253、L1 字节8338、重定位2292(27.5%)、隐藏1632(19.6%,71.2%)、站点ok1991/mismatch0、目标ok99/mismatch10；棘轮192→192、semantic11→11、population同、未 rebaseline。
- 三限定（引用 L1 必带）：截断到原函数长度后比较、截断后长度须相等、重定位覆盖4字节不计；不得外推“每字节已验证”。

## §7 check_class.py --all 原样

```
census: data/status/struct_holes_20261125.json (mtime 2026-11-27 12:08:13)
CCBRoleState 20568 20568 +0 69 21 6483 PASS (census陈旧(落位后未刷新)，洞面未核)
EquipUI 266260 266260 +0 55 39 - 待落位
LineupUI 162772 162772 +0 60 48 210 待落位
MainPropUI 219984 219984 +0 36 30 - 待落位
PropUI 28892 29056 +164 100 39 292 偏差需修 (尺寸差=+164)
SkillUI 101940 101940 +0 39 25 - 待落位
SwordUI 402824 402824 +0 106 39 536 待落位
UIScenePanel 14236 14236 +0 100 28 10418 PASS (census陈旧(落位后未刷新)，洞面未核)
汇总: 8 类 · PASS 2，偏差需修 1，待落位 5
```

`RC=1`（PropUI +164，既有）；**CCBUIPanel 不在 ORACLE 表内**，`check_class.py CCBUIPanel` 会返回“未知类”rc=1——这是覆盖缺口，不是本卡尺寸失败。

## §8 命名抽检（11 员）

| 键 | 名 | 形态 | 判定 |
|---|---|---|---|
| `0x48` | `m_rcPanel` | 语义名 | OK |
| `0x168` | `m_unk_0x168` | m_unk_0x | OK |
| `0x200` | `m_aSlots` | 语义名 | OK |
| `0x48a8` | `m_unk_0x48a8` | m_unk_0x | OK |
| `0x48ac` | `m_nSlotBaseX` | 语义名 | OK |
| `0x48b0` | `m_nSlotStepX` | 语义名 | OK |
| `0x48b4` | `m_nSlotBaseY` | 语义名 | OK |
| `0x48b8` | `m_unk_0x48b8` | m_unk_0x | OK |
| `0x4998` | `m_SubRoleDialog` | 语义名 | OK |
| `0x4ef0` | `m_SubRoleDialog2` | 语义名 | OK |
| `0x5448` | `m_unk_0x5448` | m_unk_0x | OK |

结论：无 `slot_N`/`sub_`/`_todo_`/地址后缀伪名；4 条 `m_unk_0x` 是留白形（0x168/48a8/48b8/5448），符合铁律。

## §9 检查点（≥5）

1. 对象取自 #128 提交说明（CCBUIPanel），未引用卡面数字。
2. 尺寸 22,112 三证独立复算：push 5660h 唯一、ctor 11 段和、写界/尾部对称。
3. census 前后 18→2 段，6,288→284 逐笔归因；16 段有覆盖对象，非改名漂移。
4. #124 11 行逐行核：8 行通过、0x48A8 升级有据、0x5654 12B 被判“真未知”不成立。
5. L1 192→192、metric 逐项相同、三限定已写、未 rebaseline。
6. check_class --all 原样 + RC=1 归因 PropUI；CCBUIPanel 不在表内已点名。
7. 命名 11 员无硬违规；只读自证仅本报告+生成器（`git status` 两处 `??`；CCBUIPanel.json 的 M 属 #128 未提交落位）。

## §10 只读自证 / 复现

```
git status --short -- docs/audit/2026-11-27-r8-t3-landing-review.md data/annotations/structs/CCBUIPanel.json
grep -c "push    5660h" original/PAL3.exe.asm        # 1
grep -n "call    sub_44A2E0" original/PAL3.exe.asm    # 115308（this=esi）
python3 docs/audit/2026-11-27-r8-t3-landing-review-gen.py  # 断言 22,112/11员/18→2/6,288→284/尾部活字段
# 生成器 md5 2cc09170fbf7dbbb232f111330962e58
```

## §11 未决

- 0x58–0x168 272B：ctor 无写；本卡未逐方法体扫 this（#128 也未做），暂不能判“真未知”。
- 12B 尾部：证据指向 4 个活字段，但字段语义（滚动/倒计时）需按消费点正名。
- 表 0x56AE64/0x56AC4C/524B 对象：未注册类名，按 B 级不宣称类型。
- PalScript 224B vs 注解 2176B 矛盾：另卡。
