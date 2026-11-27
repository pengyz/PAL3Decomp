# 正名第一批：UITitle_JDHY / SaleUI（2026-11-28）

任务：#71。写域：`data/annotations/structs/UITitle_JDHY.json`、`data/annotations/structs/SaleUI.json`、本文件。
未删成员、未改 `binary_size`、未碰写域外注解；未 commit。

## 0. 结论

- 本轮按 A/B 级证据改名 **14 个**成员（UITitle_JDHY 10、SaleUI 4），全部带 `name_note`（访问点 VA + 指令 + 推导）。
- 仍余 **78 个**占位名（UITitle_JDHY 21、SaleUI 57），逐个列在 §4/§5，写明「缺什么证据」——这些没有语义锚点，按命名铁律不硬起名。
- 链路读数：`check` **PASS**（`0 new errors + 34 frozen(advisory), 115 warnings`）；`probe` census `2026-11-27T23:29:16` = **229 单元 / ok 163 / fail_own 66 / 错误 559**（基线 160/69/584，三项均改善）；`match` **L1 196→202**、semantic 11→12、population `1161/1278→1215/1328`（可比总体变大）、coverage 94→99、无 rebaseline。

## 1. 方法

1. 先从 `asm/pal3/decomp/*.json` 取两类（UITitle_JDHY 22 个函数体、SaleUI 28 个函数体），按 `m_unk_0x<off>` 名聚合所有使用点；
2. 使用点的**形参/`this` 类型 + 与之配对的方法调用**给出类型锚点（A 级：直接以该成员作 `this` 调某类方法，或取其地址传入固定类型形参）；
3. 只有下标算术/memset/循环计数的，记为 B 级或不判；
4. 嵌入类型尺寸逐一核对（UIParticle=584、UIScene=344、UIFrameContainer=152、UICaption=96、RenderTarget=200、UIRoleDialog=1368、CCBResultWindow=180、UIListBox=72、UIPushButton=248、UIProgressBar=244、CCBFiveNimbusWindow=160），确保 `type×count` 与「到下一成员的偏移」闭合；
5. 落库后 `apply→export` 用 `tools/run_apply_export_idalib.py`（repo 文档指定的唯一可用通路；**没有**用 `APPLY_GATE_OFF`，**没有**改 `data/status/check_baseline_errors.json`）。apply 后语料按新名重建，14 条 `N13a` 过渡预测随之消失，`check` 回到 0 new。

## 2. UITitle_JDHY 改名表（10 条）

| 偏移 | 旧名 | 新名 | 级 | 证据（访问点 → 指令/推导） |
|---|---|---|---|---|
| 0x16C | m_unk_0x16C | `MainEquipUI *m_pMainEquipUI` | A | 9 处 `MainEquipUI::HandleMessage((MainEquipUI*)this->m_unk_0x16C, 9/0/3/2/1)` |
| 0x168 | m_unk_0x168 | `int m_nLayoutRowOffset` | A | 与 0x16C 成对参与 `row*height-28` 行偏移 |
| 0x12F0 | m_unk_0x12F0 | `UIParticle[128] m_ParticlesBack` | A | `UIParticle::Apply((UIParticle*)&arr[16*nPage][584*i],11)`，128×584=74752 与成员跨度闭合 |
| 0x136F0 | m_unk_0x136F0 | `UIParticle[128] m_ParticlesFront` | A | 同上，`Apply(...,10)` |
| 0x25B70 | m_unk_0x25B70 | `int[3] m_PageSelected` | A | `*(_DWORD*)&[8]`、`[nPage]=1`，3×4=12B 闭合 |
| 0x45E90 | m_unk_0x45E90 | `int[7] m_ScrollParams` | B | ScrollUp/ScrollDown 里 `row*height-28` 的系数表，7×4=28B |
| 0x45B38 | m_unk_0x45B38 | `int[2] m_ScrollPage` | B | 只在滚动路径读两页下标 |
| 0x658 | m_unk_0x658 | `unsigned char[8][344] m_PageCaptions` | B | 8×344=0xAC0 到 0x1118，逐个 `UICaption::Destroy2`（UICaption 注解 96B 与实测 344B 不符，类型暂留 char 数组，另案裁） |
| 0x25E9C | m_unk_0x25E9C | `unsigned char[3][344] m_ButtonCaptions` | B | 3×344=0x408 到 0x262A4，逐个 `UICaption::Destroy2` |
| 0x45768 | m_unk_0x45768 | `unsigned char[2][344] m_ItemCaptions` | B | 2×344=0x2B0 到 0x45A18，逐个 `UICaption::Destroy2` |

## 3. SaleUI 改名表（4 条）

| 偏移 | 旧名 | 新名 | 级 | 证据 |
|---|---|---|---|---|
| 0x14618 | m_unk_0x14618 | `CCBResultWindow[30] m_ResultWindows` | A | `6*page+k` 创建 30 个、逐个 `CCBResultWindow::Init`；30×180=5400B 闭合 |
| 0x15B30 | m_unk_0x15B30 | `UIFrameContainer[30] m_ResultWindowFrames` | A | 与上组成对创建 `CreateFromTemplate`；30×152=4560B |
| 0x66F4 | m_unk_0x66F4 | `UIFrameContainer[240] m_PageItemFrames` | A | `48*page` 索引、93 处 `SetRect`；240×152=36480B |
| 0x18384 | m_unk_0x18384 | `UIListBox[17] m_ListBoxes` | A | 直接作 `UIListBox::GetItem/GetItemData/SetColumnHead` 的 `this`；17×72=1224B |

## 4. UITitle_JDHY 仍保留的 21 个占位与缺证

`m_unk_0x468`（只在 dtor/ResetContainerState 出现）、`m_unk_0x1118 / 0x11B0 / 0x11C0 / 0x1258`（只 SetShow/ResetContainerState，无类型锚点）、`m_unk_0x25AF0 / 0x25B10 / 0x25B7C / 0x25C14`（只写 0/整数常量）、`m_unk_0x25CAC / 0x25DA4`（两个按钮，OnMessage 置 `m_state/m_isDown`，但类归属未定——同尺寸候选有 UIPushButton 248 与 CCBPushButton）、`m_unk_0x45A18 / 0x45A28 / 0x45B40 / 0x45C50`（各约 272B，被 UIScene 的 SetProgress/SetTexture/UpdateLayout 使用，但 272 不等于 UIScene 344，疑为内嵌子块而非整对象）、`m_unk_0x45D60 / 0x45DF8`（CreateFromTemplate 按钮，同上归属未定）、`m_unk_0x45EAC / 0x45EB0`、`m_unk_0x46408 / 0x46960`（仅 memset/计数）。

**缺的证据**：①0x25CAC/0x25DA4/0x45D60/0x45DF8 的按钮类归属需 vtable 写入点或 `Ctor` 直调地址；②0x45A18/0x45A28/0x45B40/0x45C50 的 272B 子块需要「谁按 272 步进」的证据（现有调用只用偏移，不带步长）。

## 5. SaleUI 仍保留的 57 个占位与缺证

- `m_unk_0x150_view`、`m_unk_0x11558_view`：命名带 `_view` 后缀，属 UA 视图位面，语义未定；
- `m_unk_0x178`（17,504B，11-27 洞归因文里是「覆盖 16,880B 洞的占位」）、`m_unk_0x45d8`、`0x45dc`、`0x17604`、`0x1795C`、`0x179F4`（后三个是另一卡把 `unsigned char[168]` 拆成 `UIFrameContainer(152)+tagRECT(16)` 后新增的两段，非本卡引入）；
- `m_unk_0x615c / 0x616c / 0x6204 / 0x6258 / 0x62f0 / 0x6394 / 0x668c`：只有 `memset`/下标算术；
- `0x18fdc / 0x19144 / 0x192ac / 0x19414 / 0x1956c / 0x196c4 / 0x1981c / 0x19974`：等差 0x158=344（=UIScene）的 8 连块，**强候选** `UIScene[8]`，但缺「以其中一块作 `this` 调 UIScene 方法」的直接锚点，暂不落名；
- `0x19aec / 0x19b86 / 0x19c86` 等尾段：只 memset。

**缺的证据**：①0x18fdc 系列需要一次 `UIScene` 方法直调（或 vtable 0x… 写入点）才能升 A；②17604/1795C/179F4 的归属归另一张已提交的卡（SaleUI `unsigned char[168]` 拆分），本卡不动。

### 5.1 其余 31 个占位逐个点名（对影复核要求补全）

| 偏移 | 当前名 | 当前类型 | 归类 | 缺什么证据 |
|---|---|---|---|---|
| 0xf574 | `m_unk_0xf574` | `unsigned char[3840]` | 只 memset/下标算术，无类型或语义锚点 | 写入来源或按块索引的直接锚点（现有只有 0 填充/循环下标） |
| 0x10474 | `m_unk_0x10474` | `unsigned char[240]` | 只 memset/下标算术，无类型或语义锚点 | 写入来源或按块索引的直接锚点（现有只有 0 填充/循环下标） |
| 0x10564 | `m_unk_0x10564` | `unsigned int` | 只 memset/下标算术，无类型或语义锚点 | 一次带语义的调用/写入点（赋值来源或界面文案） |
| 0x10568 | `m_unk_0x10568` | `unsigned char[240]` | 只 memset/下标算术，无类型或语义锚点 | 写入来源或按块索引的直接锚点（现有只有 0 填充/循环下标） |
| 0x10658 | `m_unk_0x10658` | `unsigned char[3840]` | 只 memset/下标算术，无类型或语义锚点 | 写入来源或按块索引的直接锚点（现有只有 0 填充/循环下标） |
| 0x16d00 | `m_unk_0x16d00` | `unsigned char[176]` | 只 memset/下标算术，无类型或语义锚点 | 写入来源或按块索引的直接锚点（现有只有 0 填充/循环下标） |
| 0x16db0 | `m_unk_0x16db0` | `UIProgressBar` | 类型已有（UIProgressBar），缺“它在界面里是谁”的命名锚点 | 一次带语义的调用/写入点（赋值来源或界面文案） |
| 0x16ea4 | `m_unk_0x16ea4` | `unsigned char[64]` | 只 memset/下标算术，无类型或语义锚点 | 写入来源或按块索引的直接锚点（现有只有 0 填充/循环下标） |
| 0x16ee4 | `m_unk_0x16ee4` | `UIRoleDialog` | 类型已有（UIRoleDialog），缺“它在界面里是谁”的命名锚点 | 一次带语义的调用/写入点（赋值来源或界面文案） |
| 0x1743c | `m_unk_0x1743c` | `UIFrameContainer` | 类型已有（UIFrameContainer），缺“它在界面里是谁”的命名锚点 | 一次带语义的调用/写入点（赋值来源或界面文案） |
| 0x174d4 | `m_unk_0x174d4` | `UIFrameContainer` | 类型已有（UIFrameContainer），缺“它在界面里是谁”的命名锚点 | 一次带语义的调用/写入点（赋值来源或界面文案） |
| 0x1756c | `m_unk_0x1756c` | `UIFrameContainer` | 类型已有（UIFrameContainer），缺“它在界面里是谁”的命名锚点 | 一次带语义的调用/写入点（赋值来源或界面文案） |
| 0x1769c | `m_unk_0x1769C` | `tagRECT` | 类型已有（tagRECT），缺“它在界面里是谁”的命名锚点 | 一次带语义的调用/写入点（赋值来源或界面文案） |
| 0x176ac | `m_unk_0x176ac` | `unsigned char[344]` | 只 memset/下标算术，无类型或语义锚点 | 写入来源或按块索引的直接锚点（现有只有 0 填充/循环下标） |
| 0x17804 | `m_unk_0x17804` | `unsigned char[344]` | 只 memset/下标算术，无类型或语义锚点 | 写入来源或按块索引的直接锚点（现有只有 0 填充/循环下标） |
| 0x17a04 | `m_unk_0x17a04` | `UIFrameContainer` | 类型已有（UIFrameContainer），缺“它在界面里是谁”的命名锚点 | 一次带语义的调用/写入点（赋值来源或界面文案） |
| 0x17a9c | `m_unk_0x17a9c` | `UIFrameContainer[13]` | 类型已有（UIFrameContainer[13]），缺“它在界面里是谁”的命名锚点 | 一次带语义的调用/写入点（赋值来源或界面文案） |
| 0x18254 | `m_unk_0x18254` | `UIFrameContainer` | 类型已有（UIFrameContainer），缺“它在界面里是谁”的命名锚点 | 一次带语义的调用/写入点（赋值来源或界面文案） |
| 0x182ec | `m_unk_0x182ec` | `UIFrameContainer` | 类型已有（UIFrameContainer），缺“它在界面里是谁”的命名锚点 | 一次带语义的调用/写入点（赋值来源或界面文案） |
| 0x1884c | `m_unk_0x1884c` | `unsigned char[344]` | 只 memset/下标算术，无类型或语义锚点 | 写入来源或按块索引的直接锚点（现有只有 0 填充/循环下标） |
| 0x189a4 | `m_unk_0x189a4` | `unsigned char[404]` | 只 memset/下标算术，无类型或语义锚点 | 写入来源或按块索引的直接锚点（现有只有 0 填充/循环下标） |
| 0x18b38 | `m_unk_0x18b38` | `UIFrameContainer` | 类型已有（UIFrameContainer），缺“它在界面里是谁”的命名锚点 | 一次带语义的调用/写入点（赋值来源或界面文案） |
| 0x18bd0 | `m_unk_0x18BD0` | `UIFrameContainer` | 类型已有（UIFrameContainer），缺“它在界面里是谁”的命名锚点 | 一次带语义的调用/写入点（赋值来源或界面文案） |
| 0x18c68 | `m_unk_0x18C68` | `tagRECT` | 类型已有（tagRECT），缺“它在界面里是谁”的命名锚点 | 一次带语义的调用/写入点（赋值来源或界面文案） |
| 0x18c78 | `m_unk_0x18C78` | `UIFrameContainer` | 类型已有（UIFrameContainer），缺“它在界面里是谁”的命名锚点 | 一次带语义的调用/写入点（赋值来源或界面文案） |
| 0x18d10 | `m_unk_0x18D10` | `tagRECT` | 类型已有（tagRECT），缺“它在界面里是谁”的命名锚点 | 一次带语义的调用/写入点（赋值来源或界面文案） |
| 0x18d20 | `m_unk_0x18D20` | `UIFrameContainer` | 类型已有（UIFrameContainer），缺“它在界面里是谁”的命名锚点 | 一次带语义的调用/写入点（赋值来源或界面文案） |
| 0x18db8 | `m_unk_0x18DB8` | `tagRECT` | 类型已有（tagRECT），缺“它在界面里是谁”的命名锚点 | 一次带语义的调用/写入点（赋值来源或界面文案） |
| 0x18dc8 | `m_unk_0x18DC8` | `UIFrameContainer` | 类型已有（UIFrameContainer），缺“它在界面里是谁”的命名锚点 | 一次带语义的调用/写入点（赋值来源或界面文案） |
| 0x18e60 | `m_unk_0x18E60` | `tagRECT` | 类型已有（tagRECT），缺“它在界面里是谁”的命名锚点 | 一次带语义的调用/写入点（赋值来源或界面文案） |
| 0x18e70 | `m_unk_0x18e70` | `unsigned char[364]` | 只 memset/下标算术，无类型或语义锚点 | 写入来源或按块索引的直接锚点（现有只有 0 填充/循环下标） |
## 6. 链路读数（可复跑）

| 项 | 命令 | 读数 |
|---|---|---|
| apply+export | `~/.local/ida-mcp-venv/bin/python tools/run_apply_export_idalib.py` | 23:10:35→23:12:47 RC=0，904 structs / 67 enums |
| check | `python3 pipeline/check_annotations.py` | `0 new errors + 34 frozen(advisory), 115 warnings — PASS` |
| codegen | `python3 pipeline/cli.py codegen all --skip-probe` | 生成 715 headers / 228 cpp / 3464 functions；`[codegen-invariant] OK`。rc=1 仅来自链尾 `compile_regression` 读到崩溃轮留下的空 census（见 §7），生成阶段本身成功 |
| probe | `python3 pipeline/cli.py probe all` | census `2026-11-27T23:29:16`：229 / ok **163** / fail_own **66** / 错误 **559**（基线 160/69/584） |
| match | `python3 pipeline/cli.py match` | `[L1 ratchet] previous 196 -> current 202`；semantic 11→12；population `1161/1278→1215/1328`；coverage 94→99；`[metric] L1 字节 8618 / 重定位 2376(27.6%) / 隐藏差异 1686(19.6%)` |

L1 口径三限定（引用时须带）：编译产物截断到原函数长度；截断后两侧长度相等；重定位覆盖的 4 字节 don't care。population 变大表示比对人口增加（不是缩水），两次 L1 不能直接逐字节比较，已按工具提示不作 rebaseline。

## 7. 环境事故与处置（如实记录）

- 23:16–23:25 期间另有 agent 的 `cli.py codegen all` 与我并发清空/重建 `pal3/src`，导致一次 `probe all` 见到「0 个 cpp、S1 481 头」的中间态并崩溃（`/tmp/pal3_probe` 目录也被清掉，`FileNotFoundError`）。该轮读数**全部作废**，未写入任何结论。
- 恢复方式：独占窗口内重跑 `codegen all --skip-probe` → 立刻 `probe all`，得到 §6 的干净读数。
- 遗留：`pal3/src/GameBase/PAL3.cpp` 有 7 条 `C2660 'ReadSectionAsInt'`、`SaleUI.cpp` 有 6 条 `C2107/C2102` 属真新增（相对 21:43 基线），前者不在本卡写域（`ReadSectionAsInt` 签名来自他人未提交的 functions 注解），后者是 SaleUI `unsigned char[168]` 拆分的已提交卡。两处均已在 #71 thread 记录，交后续卡归因。

## 8. 复跑命令

```bash
cd /home/peng/workspace/PAL3Decomp
python3 pipeline/check_annotations.py            # 期望 0 new + 34 frozen
python3 pipeline/cli.py probe all                # 期望 229 / ok≥163 / fail≤66 / 错≤559
python3 pipeline/cli.py match                    # 期望 L1≥196、无 rebaseline
```
