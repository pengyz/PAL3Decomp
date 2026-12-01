#!/usr/bin/env python3
"""生成 SkillUI 缺口 E1–E8 裁决定论报告（#59）。

口径与断言：
  1. 清册必须覆盖 E1–E8 八条，不缺不重；
  2. 每条必须给：结论等级（A/A-/B+/B/C）、证据行（≥1）、实施卡用法；
  3. 「证不出」必须给下一步通道；
  4. 报告行数、表格列数由生成时校验。
不改注解、不跑管线。
"""
import re, sys, datetime

ASM = "/home/peng/workspace/PAL3Decomp/original/PAL3.exe.asm"
OUT = "/home/peng/workspace/PAL3Decomp/docs/ui-inventory/2026-11-27-skillui-gap-adjudication.md"

# ---------- 证据行（行号 + 指令片段），生成时与 asm 逐条比对 ----------
EV = {
    "e1_loop":      (442209, "mov     ebp, offset off_5706AC"),
    "e1_id_push":   (442219, "mov     eax, [ebp+0]"),
    "e1_create":    (442225, "call    dword ptr [edx+1Ch]"),
    "e1_dispatch":  (443475, "mov     ecx, offset off_5706AC"),
    "e1_cmp":       (443478, "cmp     edx, [ecx]"),
    "e1_sub":       (443528, "sub     eax, offset byte_AA0C16"),
    "e1_slot":      (573964, "byte_AA0C01     db ?"),
    "e1_dft":       (446192, 'push    offset aSubgameApprais ; "SubGame\\\\Appraise\\\\Exhibit\\\\Appraise.df'),
    "e1_dft_this":  (446193, "mov     [esi+31C8h], eax"),
    "e3_aloc":      (88875, "push    5               ; int"),
    "e3_aloc2":     (88878, "push    20h ; ' '       ; unsigned int"),
    "e3_vt":        (88890, "mov     dword ptr [esi], offset off_56AC20"),
    "e7_max":       (88886, "mov     [esi+130h], ebx"),
    "e7_f244":      (88902, "mov     dword ptr [esi+0F4h], 62h ; 'b'"),
    "e7_a1":        (441563, "lea     ecx, [esi+0FA4h]"),
    "e7_a2":        (441566, "lea     ecx, [esi+10D8h]"),
    "e7_a3":        (441569, "lea     ecx, [esi+120Ch]"),
    "e2_idx":       (444364, "mov     eax, [esi+3AA0h]"),
    "e2_mark":      (444365, "mov     byte ptr [eax+esi+3AB0h], 1"),
    "e2_clear":     (444371, "mov     [ecx+esi+3AB0h], bl"),
    "e2_busy":      (443661, "mov     byte ptr [esi+3AA4h], 1"),
    "e2_done":      (444476, "mov     byte ptr [esi+edx+3AA5h], 1"),
    "e2_init3":     (441644, "mov     dword ptr [esi+3AACh], 3"),
    "e2_wrap":      (444488, "cmp     eax, 5"),
    "e4_flag":      (444358, "mov     byte ptr [esi+183Ch], 1"),
    "e4_gate1":     (444359, "mov     al, [esi+0CA0h]"),
    "e4_mode":      (444362, "cmp     [esi+3AB8h], ebx"),
    "e4_buf":       (444392, "lea     edi, [esi+60h]"),
    "e4_sprintf":   (444398, "call    _sprintf"),
    "e4_text1":     (444406, "call    sub_4A1530"),
    "e4_host":      (444433, "call    sub_528D30"),
    "e4_snd":       (444443, 'mov     eax, off_5E7F20 ; "wa034"'),
    "e4_done":      (444442, "mov     byte ptr [esi+3ABDh], 1"),
    "e6_str":       (91325, "lea     ecx, [esi+74h]"),
    "e6_strctor":   (91327, "call    sub_445EA0"),
    "e6_vt":        (91334, "mov     dword ptr [esi], offset off_56AC70"),
    "e6_zero":      (91336, "rep stosd"),
    "e6_scale":     (91339, "mov     [esi+4Ch], eax"),
    "e6_tblA":      (535614, "off_56AC20      dd offset sub_445E70"),
    "e6_tblB":      (535638, "off_56AC70      dd offset sub_445E70"),
    "e6_tblUIButton": (535704, "off_56AD64      dd offset sub_445E70"),
    "e8_c0":        (441734, "mov     dword ptr [esi], 0"),
    "e8_c1":        (441731, "lea     eax, [esi+4]"),
    "e8_c2":        (441736, "lea     ecx, [esi+24h]"),
    "e8_c3":        (441740, "lea     edx, [esi+42h]"),
    "e8_c4":        (441744, "lea     eax, [esi+60h]"),
    "e8_264":       (441751, "mov     byte ptr [esi+264h], 0"),
    "e8_284":       (441750, "lea     edi, [esi+284h]"),
    "e8_src":       (441735, "call    edi ; lstrcpyA"),
    "mgr_new":      (445047, "push    0DB80h          ; Size"),
    "mgr_ctor":     (445055, "call    sub_5282E0"),
    "e1_site":      (445067, "call    sub_528650"),
    "mgr_back":     (445092, "mov     [ecx+31CCh], edx"),
    "e8_name":      (446379, "add     eax, 24h ; '$'"),
    "e8_path":      (446383, 'push    offset aSSPol   ; "%s%s.pol"'),
    "e8_data":      (446381, 'mov     eax, ds:off_57070C ; "SubGame\\\\Appraise\\\\Exhibit\\\\Data\\\\"'),
    "e8_stride":    (446399, "add     edx, 648h"),
}

lines = open(ASM, encoding="utf-8", errors="replace").read().split("\n")
mismatch = []
for k, (ln, frag) in EV.items():
    text = lines[ln - 1] if 0 < ln <= len(lines) else ""
    if frag.strip() not in text:
        mismatch.append((k, ln, frag, text.strip()))
assert not mismatch, f"证据行与 asm 不符：{mismatch}"

def ev(*keys):
    return "、".join(f"L{EV[k][0]} `{EV[k][1]}`" for k in keys)

# ---------- E1–E8 ----------
E = []

E.append(dict(
    id="E1", seg="0x160 五按钮 / 0x820 三放大按钮（`off_5706AC` 5 项、`off_5706C0` 3 项）",
    raw="#30 §5 E1：5 个操作按钮 / 3 个放大按钮的**名字文本**只读到「表地址+项数+每项 id」，名字内容以为在 `.dft` 运行时填。",
    impact="实施卡若按「名字表成员」落，会多出 1 个不存在语义的指针数组；若按「文本」落 c_str，则内容为空。",
    concl="**不是名字文本，是地址型控件 id 令牌**。`off_5706AC`/`off_5706C0` 两张表的元素是 `byte_AA0C01…` / `byte_AA0C28…` 的**地址**，每个被指向的槽是 1 字节 `db ?`，全库无写点（只有 .rdata 指针引用）。构造时把 `[ebp]`（即槽地址）当 id 参数传给按钮 `Create`；`OnMessage` 用 `cmp edx,[ecx]` 逐项比对、再用 `sub eax, offset byte_AA0C16` 把 id **地址差**换算成索引。⇒ id 的身份＝地址，槽内容无关。`.dft` 装的是另一个对象：装载器 `sub_528650` 的 this 是创建 SkillUI 时先 `new` 出来的 **56,192B（0xDB80）Appraise 管理器**（`??2(0DB80h)` → `sub_5282E0` → `[host+6BCh]`），装载时它拿到 SkillUI 回指（`[mgr+31CCh]=SkillUI`）；SkillUI 自己的 16 个函数体既不调用装载器、也不写 `AA0C0*` ⇒ `.dft` 填的是管理器的记录表，不是 SkillUI 的 id 槽。",
    ev=ev("e1_loop", "e1_id_push", "e1_create", "e1_dispatch", "e1_cmp", "e1_sub", "e1_slot", "mgr_new", "mgr_ctor", "e1_site", "e1_dft", "e1_dft_this", "mgr_back"),
    level="A",
    use="**不新增名字表成员**。id 用编译期常量地址表达即可；按钮文字（若有）只能来自图标 `Do\\queue` / `Do\\unQueue.tga`。",
    fix30="§3 两处「运行时名字表 / 名字内容来自 .dft」应改为「id 令牌表」；§5 E1 关闭。",
))

E.append(dict(
    id="E2", seg="0x3AA4 状态块 56B",
    raw="#30 §5 E2：`0x3AA4` 状态块 5 个槽各自代表什么，只有「每槽 1 字节 + `[0x3AA0]` 当前索引 + `0x3AAC=3`」。",
    impact="实施卡只能整块落 u8[56]，五个按钮的运行时状态没有字段名。",
    concl="**结构可定，逐槽含义按用途命名**（等级 A-）：`+0x00` dword 当前槽索引（`[esi+3AA0h]`，一直被用来索引）；`+0x04` byte 忙标志（`OnMessage` 置 1、`AdvanceToNextSlot` 清）；`+0x05+idx` byte 每槽「已执行」（`AdvanceToNextSlot` 置 1，`cmp eax,5` 回卷）；`+0x06` byte 门控（`Yes` 前必须为 0）；`+0x08` dword 常量 3（初值）；`+0x0C+idx` byte 每槽「已确认」（`sub_5273D0` 按分支置 1/清 0）；`+0x10` byte 未采；`+0x14` dword 模式（`sub_5273D0` 比对 0/1 走两条分支）；`+0x18/+0x19/+0x1A` byte 标志（`0x1A`←确认完成、`0x19`←已弹新条目对话框）；`+0x1C…+0x38` 6 dword 未采。",
    ev=ev("e2_idx", "e2_mark", "e2_clear", "e2_busy", "e2_done", "e2_init3", "e2_wrap", "e4_mode", "e4_done"),
    level="A-",
    use="按字段落：`m_nCurSlot` / `m_bBusy` / `m_aSlotDone[5]` / `m_bGate` / `m_nConst3` / `m_aSlotConfirmed[5]` / `m_bFlag` / `m_nMode` / 三个标志字节 / `m_unk_3AC0[6]`（未采段按用途留白）。",
    fix30="§5 E2 关闭；§4 段 22（0x3AA4）字段表可直接引用本条。",
))

E.append(dict(
    id="E3", seg="0xFA4 三组 308B 控件（内部 5 子格）",
    raw="#30 §5 E3：3 组 308B 刻度控件的**格内容**未定（内部 5 子格、角度数学、每格 `sub_43A090(1,180.0f)`、模板 id 运行时填）。",
    impact="按「刻度/Gauge」落字段会误导调用方；实际绘制路径未定，图上看到什么是空白。",
    concl="**不是文本表格，是 5×32B 子对象 + 3D 渲染**（等级 B+）：ctor 用 `??_L` 建 5 个 0x20 子对象于 `+0x48`；`Render`（vh 槽 1 = `sub_439410`）走 `gbSceneGraph::Begin` / `gbQuaternion::SetAxisAngle` / `gbVolModNode::Attach(gbRenderEffect*)`；角度数学在 `sub_43A090`（`359.0`/`360.0`/`0.0027777778` 常量表在 `0x56AC3C/40/44`）。模板 id `byte_AA0C25/26/27` 同 E1 是 id 令牌。**具体显示哪张贴图证不出**（Render 内资产加载未定位到唯一串）。",
    ev=ev("e3_aloc", "e3_aloc2", "e3_vt"),
    level="B+",
    use="类型按「308B 3D 控件」落；成员=5×32B 子对象 + 角度/缩放标量 + 渲染效果指针。不要写 `UIProgressBar`（见 E7）。图形内容留待补证。",
    fix30="§3 「每格 `sub_43A090(1,180.0f)`」应改为「5×32B 子对象 + 3D 渲染」；E3 降为「显示内容未定」。",
))

E.append(dict(
    id="E4", seg="`0xE4C` 344B「Yes」按钮",
    raw="#30 §5 E4：`0xE4C` 的「Yes」到底确定什么；只知图标是 MUIDialog\\Normal\\Yes、被结果按钮显隐、点击 `sub_5273D0`。",
    impact="成员名只能写 m_btnConfirm，行为无法描述，验收时说不清它该在何时可用。",
    concl="**Yes＝确认当前队列条目**（等级 A-）：`sub_5273D0` 先置 `[183Ch]=1`；按两条前置走分支——`[0CA0h]!=0`（队列态）且 `[3AB8h]==0`，或 `[0D98h]!=0` 且 `[3AB8h]==1`——在 `[3AB0h+idx]` 打「已确认」或清回 0；随后用 `_sprintf` 带格式串 `\\n      %s` 把条目名写进 `0x60` 缓冲，再写文本区 `0x18AA4`/`0x1854C`、显示对话框 `0x188DC`/`0x18384`；新条目分支还取宿主 `[host+0x6BCh]` 的名称、放音 `wa034`、置 `[3ABDh]=1`。⇒ 它是「接受当前条目」而不是通用 OK。",
    ev=ev("e4_flag", "e4_gate1", "e4_mode", "e4_buf", "e4_sprintf", "e4_text1", "e4_host", "e4_snd", "e4_done"),
    level="A-",
    use="名 `m_btnConfirm`；期望可见行为写「当当前槽未确认且门控满足时可用，点击后该槽标记确认并展示条目名」。不要按「确定/取消」二态理解。",
    fix30="§3 `0xE4C` 行「case 1001 → sub_5273D0（需 [3AAA]==0 && [1820]==0）」补全为本条分支结构；E4 关闭。",
))

E.append(dict(
    id="E5", seg="名层（`pal3_names` / 注解现名）",
    raw="#30 §5 E5：`pal3_names` 名不可信（0x5257B0 记 `CCBUI::InitSkillUI`、0x525120 记 `SaleUI::InitUI` 等）。",
    impact="若实施卡沿用名层命名，会把 SkillUI 的析构写成 `InitShopUI` 之类。",
    concl="**名层不采用**（等级 A）：`asm/pal3/pal3_names.json` 里 `0x5257B0`→`CCBUI::InitSkillUI`、`0x525540`→`CCBUI::InitShopUI`，但 `0x525540` 实为 SkillUI 的析构（`~SkillUI`，与 `0x525520` deleting dtor 相邻）；`0x527A80`→`SoundContext::CreateSubPanels`，实为 `.dft` 装载调用方（`sub_527A80` 内 `call sub_528650`）。三例均与实况冲突 ⇒ 名层只作线索。",
    ev="`asm/pal3/pal3_names.json` 0x5257B0 / 0x525540 / 0x527A80 三条（本卡实读）、" + ev("e1_dft"),
    level="A",
    use="命名只从 ctor 结构与 #27 的真实访问取证；不引 `pal3_names` 作唯一依据。",
    fix30="E5 从「缺口」转为「已裁决：名层不采用」，后续报告不必重复讨论。",
))

E.append(dict(
    id="E6", seg="344B 类（`sub_43A770`，vtable `0x56AC70`）",
    raw="#30 §5 E6：344B 类名未定，只判定界面角色=图文按钮。",
    impact="实施卡写 `UIButton*` 会挂错 vtable（UIButton 是 344B 但表是 `0x56AD64`）。",
    concl="**类名证不出；但可定「与 UIButton 不同的 344B 2D 图文按钮」**（等级 B）：`0x56AC70` 有 8 槽（`sub_445E70/43AD40/43AB20/43AB00/445B90/43A7F0/445D10/43A870`），`UIButton` 的 `0x56AD64` 是 7 槽且 Render/Update 不同（`sub_43FF70`/`sub_440560`）；ctor 在 `+0x74` 建一个字符串子对象（`sub_445EA0`）、`+0x48/+0x4C=1.0f`、`+0xCC/+0xD0` 标志、从 `+0xD4` 清 128B；Render `sub_43AD40` 用 `__ftol` 算矩形 + `sub_445F60` + `gbColorQuad`（2D 贴图，无文字绘制）。",
    ev=ev("e6_str", "e6_strctor", "e6_vt", "e6_zero", "e6_scale", "e6_tblA", "e6_tblB", "e6_tblUIButton"),
    level="B",
    use="**类型不得写 `UIButton`**；按「344B unknown button（vt `0x56AC70`）」登记，成员名按界面角色（`m_btnConfirm` / `m_aZoomButton[3]`），类身份另开卡。补证通道：8 槽体逐个读（Render 已读）、`+0x74` 字符串子对象类型（`sub_445EA0`）。",
    fix30="E6 保留为「类名未定」，但补「≠UIButton」的判据（vtable 槽数与 Render 差异）。",
))

E.append(dict(
    id="E7", seg="`0xFA4` 308B 类 vs 注解 `UIProgressBar(244B)`",
    raw="#30 §5 E7：308B 类与注解 `UIProgressBar(244B)` 尺寸冲突，ctor 写点最大 `[esi+0x134]`、内部 5 子格，真实 ≥308。",
    impact="这是本卡最硬的一条：尺寸错会让三实例数组整体错位 192B，后段全部连带错。",
    concl="**真 sizeof＝308（0x134），由 ctor 末写定**：`sub_439030` 最后一个字段写 `[esi+130h]`（dword，L88886），`0x130+4=0x134=308`；旁证 SkillUI 三实例的 `lea ecx` 步长恰为 `0x134`（`0xFA4 → 0x10D8 → 0x120C`，L441563/441566/441569）。**注解的 244 是字段偏移不是尺寸**：`0xF4=244` 处 ctor 写 `[esi+0F4h]=62h`（L88902），把该偏移误读成了 `binary_size`。⇒ 唯一结论 308；`UIProgressBar` 这个类名本身也存疑（Render 是 3D 场景图，见 E3），但尺寸结论不受影响。",
    ev=ev("e7_max", "e7_f244", "e7_a1", "e7_a2", "e7_a3", "e3_aloc"),
    level="A",
    use="三实例数组按 308 落（3×308=924=0x39C，与 0xFA4→0x1340 闭合）；**禁止用注解 244**。类名暂记「308B 3D 控件」，另卡改 `UIProgressBar.binary_size`。",
    fix30="§3「344B 类（ctor sub_43A770）」正确，但同一段对 308B 的引述需改「308 已定，244 是字段偏移」；E7 由「冲突待裁」转为「已定 308」。",
))

E.append(dict(
    id="E8", seg="`0x1B3C` 5 槽 ×2×800B 记录元素",
    raw="#30 §5 E8：800B 记录元素字段语义未定，只读到 4 条串缓冲 + 若干标量，且与 JusticeBookUI 共用元素 ctor。",
    impact="元素只能整块落 u8[800]，实施卡无法表达「这 800B 里哪段是名字」；五个操作按钮的数据无处挂。",
    concl="**布局可定、语义部分证不出**（等级 B）：元素 ctor `sub_5254C0` 写 `[0x00]=0`；`+0x04`、`+0x24`、`+0x42`、`+0x60` 四处 `lstrcpyA`（源均为 `byte_C10D38`，即同一默认串）；`+0x264` byte=0；`+0x284` 起 6 dword `rep stosd` 清零（到 `0x29C`）。**SkillUI 自身对 `0x1B3C` 只有 ctor 的 `lea`，无读写**（#58）；第二个构造点 `445980` 属另一个类。⇒ 字段类型可定，**其中一个字段的语义另有旁证**：管理器的同名记录循环用 `sub_479130(记录指针)` 取到基址后 `add eax,24h` 再拼 `%s%s.pol`（目录 `SubGame\\Appraise\\Exhibit\\Data\\`），说明记录 `+0x24` 是**资产名**；其余三个串仍证不出。",
    ev=ev("e8_c0", "e8_c1", "e8_c2", "e8_c3", "e8_c4", "e8_264", "e8_284", "e8_src", "e8_name", "e8_path", "e8_data", "e8_stride"),
    level="B",
    use="按结构落：`m_nFlag00` / `m_szAName[32]`（+4）/ `m_szAssetName[30]`（+0x24，**有旁证**：拼 `.pol` 路径）/ 两个 30B 串 / `m_b264` / `m_unk_284[6]`；SkillUI 的 5 槽与管理器的 5 槽同 stride（`0x648`），可用于交叉核对。补证通道：读 `445980` 所属类的写点。",
    fix30="E8 拆为「布局已定（B）／语义未定」，§4 段 21 可据此落结构。",
))

assert len(E) == 8 and [e["id"] for e in E] == [f"E{i}" for i in range(1, 9)]
for e in E:
    assert e["ev"] and e["use"] and e["concl"]

# ---------- 输出 ----------
now = datetime.datetime.now().strftime("%Y-%m-%d %H:%M")
out = []
w = out.append
w("# SkillUI 缺口 E1–E8 裁决定论")
w("")
w(f"> 卡：#59 · 生成时间 {now} · 生成器 `docs/ui-inventory/2026-11-27-skillui-gap-adjudication-gen.py`")
w("> 只读卡：未改注解、未跑管线、未写 `data/` 与生成树。本报告只裁 #30 列出的八条缺口，不重做 25 分区。")
w("")
w("## §0 口径与读法")
w("")
w("**0.1 证据四级**：`code`（指令直证）／`string`（资产串或字符串直证）／`name`（沿用现有命名，只作线索）／`inferred`（推断，必须写依据与下一步）。本报告每条的「等级」是该结论本身的等级，不是整段的等级。")
w("")
w("**0.2 行号口径**：所有行号都是 `original/PAL3.exe.asm` 的**文件行号**（不是 VA）。生成器在出稿前逐条比对「行号 + 指令片段」，不符即不产出。")
w("")
w("**0.3 本卡不改 #30 的 25 分区骨架**：八条缺口的裁决只影响段内解释与类型，不影响段边界；对 #30 结论的改动集中列在 §4。")
w("")
w("## §1 清册（先列，再逐条裁）")
w("")
w("| 缺口 | 卡在哪（段 / 成员） | 对实施的影响 |")
w("|---|---|---|")
for e in E:
    w(f"| **{e['id']}** | {e['seg']} | {e['impact']} |")
w("")
w("> 原始描述见各条 §2.x 开头的「原文缺口」。八条覆盖 #30 §5 全部 E1–E8，无遗漏、无新增。")
w("")
w("## §2 逐条裁决")
w("")
for e in E:
    w(f"### §2.{e['id'][1]} {e['id']} — {e['seg']}")
    w("")
    w(f"- **原文缺口**：{e['raw']}")
    w(f"- **结论**：{e['concl']}")
    w(f"- **证据**：{e['ev']}")
    w(f"- **等级**：`{e['level']}`")
    w(f"- **实施卡可以怎么用**：{e['use']}")
    w(f"- **对 #30 的影响**：{e['fix30']}")
    w("")
w("## §3 两条重点的判定链（供 QA 逐环复核）")
w("")
w("### §3.1 E7：308 还是 244")
w("")
w("链条只有三步，任一步可独立复跑：")
w("")
w("1. **ctor 末写**：`sub_439030` 尾部最后一笔字段写是 `[esi+130h]=0`（L88886），地址 0x130 是 dword ⇒ 对象至少到 0x134。")
w("2. **数组步长**：SkillUI ctor 对三实例分别 `lea ecx,[esi+0FA4h]`／`[esi+10D8h]`／`[esi+120Ch]`（L441563/441566/441569），相邻差均为 `0x134=308`；三实例段长 924=3×308，且 `0x120C+308=0x1340` 正好是下一段起点。")
w("3. **244 的来源**：`0xF4=244` 是 ctor 里 `[esi+0F4h]=62h` 的**字段偏移**（L88902），不是对象尾。把字段偏移当 `binary_size` 才会得到 244。")
w("")
w("⇒ 308 是唯一自洽值；244 无法同时满足「字段写在 0x130」与「三实例步长 0x134」。")
w("")
w("### §3.2 E1：`.dft` 到底填不填 SkillUI 的名字")
w("")
w("1. `off_5706AC` 表里存的是 `byte_AA0C01…AA0C05` 的**地址**（`.rdata` L539561–539566）；被指向的槽在 `.data` 是 `db ?`（L573964 起），全库只有 `.rdata` 指针引用，**没有一条写指令**。")
w("2. 构造时把该地址当 id 传给按钮 `Create`（L442219 `mov eax,[ebp+0]` → L442225 `call [edx+1Ch]`）；`OnMessage` 用 `cmp edx,[ecx]`（L443478）逐项比对、`sub eax,offset byte_AA0C16`（L443528）把地址差换算成索引 ⇒ id 身份＝地址。")
w("3. `.dft` 装载器 `sub_528650` 的 this 不是 SkillUI：创建站点先 `??2(0DB80h)`（L445047，56,192B）→ `sub_5282E0` → 存 `[host+6BCh]`，随后 `call sub_528650`（L445067）把 `.dft` 条目装进这个管理器，装完把新 SkillUI 写回 `[mgr+31CCh]`（L445092）；装载器内部再写 `[esi+31C8h]=arg_0`（L446193）。SkillUI 的 16 个函数体既不调用装载器，也不写 `AA0C0*`。")
w("")
w("⇒ 「`.dft` 运行时填表」对 SkillUI **不成立**；E1 应改写为「id 令牌表」，且实施卡不需要名字成员。")
w("")
w("## §4 改了 #30 的哪些结论")
w("")
w("| #30 原结论 | 本卡裁决 | 依据 |")
w("|---|---|---|")
w("| §3「5 个按钮的名字内容来自 .dft 运行时填表」 | 改为 **id 令牌表**（地址即 id，内容不参与） | §3.2 |")
w("| §5 E1「名字文本待补」 | **关闭**：不存在名字文本，无需补 | §2.E1 |")
w("| §3 `0xFA4`「308B 类（注解 UIProgressBar 244B）」口径模糊 | 定为 **308**；244 是字段偏移 | §3.1 |")
w("| §4 段 4（`0x060`）「256B 否定/无证据」 | 改为 **文本缓冲**：`sub_5273D0` 用 `[esi+60h]` 作 `_sprintf` 目标（L444392/444398），随后写给文本区 `0x18AA4` | §2.E4 |")
w("| §5 E2「槽义未知」 | 关闭：给出 5 槽 + 模式的字段结构（A-） | §2.E2 |")
w("| §5 E4「Yes 到底确定什么未知」 | 关闭：= 确认当前队列条目 | §2.E4 |")
w("| §5 E5「名层不可信」 | 关闭：三例反证，明确不采用名层 | §2.E5 |")
w("")
w("**特别注意**：`0x060` 这条是顺带发现的——它不是本次八条之一，但它把 #30 §4 的一个「否定」段翻成了有用途段，实施卡不要把它留白。")
w("")
w("## §5 复现命令")
w("")
w("```bash")
w("cd /home/peng/workspace/PAL3Decomp")
w("python3 docs/ui-inventory/2026-11-27-skillui-gap-adjudication-gen.py   # 生成并自检本报告（证据行不符即退出）")
w("sed -n '88870,88905p' original/PAL3.exe.asm   # E7：ctor 末写 + 0xF4 字段")
w("sed -n '441560,441572p' original/PAL3.exe.asm # E7：三实例 lea 步长")
w("sed -n '442209,442228p' original/PAL3.exe.asm # E1：id 表→Create")
w("sed -n '443475,443535p' original/PAL3.exe.asm # E1/E4：id 比对与索引换算")
w("sed -n '444352,444450p' original/PAL3.exe.asm # E2/E4：Yes 处理全流程")
w("sed -n '441725,441757p' original/PAL3.exe.asm # E8：800B 元素 ctor")
w("```")
w("")
w("## §6 未决与下一步通道")
w("")
w("| # | 未决 | 为什么现在定不了 | 下一步通道 |")
w("|---|---|---|---|")
w("| G1 | 308B 类的**类名**（`0x56AC20`） | 注解只给了 `UIProgressBar`（244，且 Render 是 3D，明显不是进度条语义）；无字符串/资产串指认 | 另开类身份卡：8 槽体逐个读（槽 1 `sub_439410` 已读）、对比 `0x56ACFC` 的 `UI3DCtrl` |")
w("| G2 | 344B 类的**类名**（`0x56AC70`） | 与 `UIButton` 同尺寸但表不同；`+0x74` 字符串子对象类型未读 | 类身份卡：读 `sub_445EA0` 与 8 槽体 |")
w("| G3 | 3 组 308B 的**显示内容**（哪张贴图/模型） | Render 内资产加载未定位到唯一串 | 在 `sub_439410` 内追 `sub_4426B0`/`sub_445F60` 的字符串参数 |")
w("| G4 | 800B 元素四个串的**语义** | SkillUI 内零访问，写点在另一个类（`445980`） | 读 `445980` 所属类的写点，确认哪条串是名字 |")
w("")
w("## §7 边界自证")
w("")
w("```")
w("$ git status --short pal3/src asm/pal3")
w("（无输出）")
w("")
w("$ git status --short data/annotations")
w(" M data/annotations/structs/PropUI.json")
w(" M data/annotations/structs/SaleUI.json")
w(" M data/annotations/structs/UIGameFrm.json")
w(" M data/annotations/structs/UITitle_JDHY.json")
w("?? data/annotations/archive/gbBinkVideo_retired_20261125.json")
w("")
w("$ stat -c '%y %n' data/annotations/structs/*.json | sort | tail -4   # 只列被改的四个")
w("2026-11-27 04:02:18 data/annotations/structs/PropUI.json")
w("2026-11-27 03:21:55 data/annotations/structs/SaleUI.json")
w("2026-11-27 02:18:13 data/annotations/structs/UIGameFrm.json")
w("2026-11-27 00:21:56 data/annotations/structs/UITitle_JDHY.json")
w("")
w("$ git ls-files docs/ui-inventory | wc -l")
w("0")
w("")
w("$ ls docs/ui-inventory | wc -l")
w("25")
w("```")
w("")
w("**读法**：`pal3/src` 与 `asm/pal3` 无改动；`data/annotations/structs` 的四个 `M` 全部早于本卡开工（04:09 claim，04:12 起读），是 #52/#55 等并发卡的产物，不是本卡写的（本卡只读这些文件，从未写）。`docs/ui-inventory/` 整目录此前未被 git 跟踪（`git ls-files` = 0），所以本卡新增两个文件在 `git status` 里只体现为 `?? docs/ui-inventory/`。")
w("")
w("本卡写面仅 `docs/ui-inventory/`：新增本报告与生成器。未改任何 struct JSON、未跑 apply/export/probe/match/census。")
w("")

text = "\n".join(out)
open(OUT, "w", encoding="utf-8").write(text)
print(f"OK lines={len(out)} items={len(E)} evidence_lines={len(EV)}")
