# SwordUI OnMessage 1000–1018 与七槽界面交互映射

> 卡 #86 · 只读取证 · 写面 `docs/ui-inventory/`。行号为 `original/PAL3.exe.asm` 文件行号；本文件由 `docs/ui-inventory/2026-11-27-swordui-onmessage-gen.py` 生成，脚本自己写文件并在生成前断言每条引用。

## §0 结论摘要（先看这段）

- **19 个消息号里，本类真正处理其中 10 个**：1000、1001、1002、1003、1007、1008、1014、1015、1017、1018；其余 9 个（1004–1006、1009–1013、1016）落 `default` → 基类 `sub_445D10`（L255318），本类不改任何界面状态。
- **1012 全库没有任何 `push 3F4h` 发送点**，是死消息号（只能记“未被使用”，不能编造语义）。
- **七槽里只有 4 槽是本类专有**（Render / Update / deleting-dtor / OnMessage），另 3 槽（ShowClipped 槽0、Destroy 槽3、槽4）指向的是被全库复用的基类实现：这三个目标函数在 `.rdata` 里分别被 68 / 27 / 75 张表登记，而本类专有四槽各只被 1 张表登记。
- **谁来发**：槽6 的 10 个调用点全部在 `sub_4A5010`（起始 L241452，被 `sub_44F8D0+2B0` 调用）——它是“整屏 UI 刷新器”，按 `[2AFC8h]` 取到 SwordUI 再逐面板发消息；槽0 `sub_445E70` 与 `sub_44B630`/`sub_44C970` 是另外的零散入口。
- **arg 语义**：id/令牌一律是**地址值**（`byte_A00539`、`0xA00529+序号`、`byte_A00110`），不是小整数 ID；`arg8` 只在 1007/1008/default 里用到。

## §1 消息号 1000–1018 逐条映射

| 消息号 | 本类处理 | 触发来源（送信者，asm 行） | 界面可见效果 | 关联资产 / 音效 | 证据行 |
|---|---|---|---|---|---|
| 1000 | 是 | 槽0 `sub_445E70`（L110715，写 `[+38h]` 后发 1000）；`sub_44B630`（L117213）；`sub_44C970`（L118821/118834）；`sub_4A5010` ×10（站点 L241507/241571/241635/241699/241766/241833/241900/241980/242060/242146，其中 L241766 站点 arg8=1） | arg4=0（复位分支 L253442）：`[5550h]=0`、调 `sub_4A8260`/`sub_4AA1B0`/`sub_4AA230`、置 `[5D8D0h..5D8D3h]`、`[5560h]=-1080.0f`；arg4≠0（加载分支）：先按 `sub_4ACC10` 清 8 页（L253287）、`[2BD30h]=0`、写 `[68h]` 文本、刷新 `[16Ch]`（L253322）、切 `[2BBA4h]`/`[2B774h]`(1000.0f, L253341)/`[5D4D0h]`/`[5D378h]`、清 `[2B508h]` 12B（L253427） | 无音效；串 `"%s %d"`(L253318)、表 `dword_C05F30` | L253276 |
| 1001 | 是 | 40 处，主要为 `sub_4970B0`×6、`sub_474990`×4、`sub_46ADF0`×3（首见 L91867） | 两段逻辑：**首轮**按指针槽 `off_56F1F4…off_56F204`（5 个槽，`cmp ebx,off_56F208` 收尾，L253470/L253510）逐槽 `cmp ecx,[ebx]` 比对令牌，命中则把 `[5D9ECh]` 起 **5 个 344B 按钮**（`add edi,158h`，L253486）先全部 `sub_445E50(1)` 置灰、再 `sub_4A9ED0(idx)` 只启用命中项；**第二段**按索引表 `off_56F1CC[eax*4]`/`off_56F1E0[eax*4]`（L253517/L253519）再比对，命中后写 `[68h]` 文本、刷 `[16Ch]`、静态文本 `[61C98h]`（L253572）、对话框 `[61AD0h]`（L253577）、置激活标志 `[62580h]`（L253649） | 音效 **两条**：`wa001`（`off_5CF1E8`，L253496，首轮命中）与 `wa003`（`off_5CF1F0`，L253579，索引表命中分支）；串 `"\n     %s\n     %s"`(L253568)、`"\n\n      %s"` | L253465 |
| 1002 | 是 | 6 处，主要为 `sub_43AB20`×1、`sub_43B1E0`×1、`sub_43B900`×1（首见 L91898） | 同一批 id 表比对后刷新静态文本 `[2BB0Ch]`（L254633），并按取值走 5 分支拼属性文本（格式 `"\n\n%s: %d\n%s:   %s"`，L254771）；末尾 `sub_4ACC10(0..7)` 重建 8 个列表页 | 无音效；无新资产（文本来自运行期数据表） | L254537 |
| 1003 | 是 | 7 处，主要为 `sub_43AB20`×1、`sub_43B1E0`×1、`sub_43B900`×1（首见 L91846） | 按 `off_56F1CC` 表逐个比对 id（步长 1 字节），按结果两次刷新静态文本 `[2BB0Ch]`（L255000） | 无音效；无新资产 | L254954 |
| 1004 | 否（default） | 3 处，主要为 `sub_43AB20`×1、`sub_4E0740`×1、`sub_4E0A60`×1（首见 L91884） | 本类不处理，落 default → `sub_445D10(this, arg4, arg8)`（L255318） | 无 | L255309 |
| 1005 | 否（default） | 5 处，主要为 `sub_43E480`×1、`sub_441730`×1、`sub_441D50`×1（首见 L97501） | 同上（default） | 无 | L255309 |
| 1006 | 否（default） | 5 处，主要为 `sub_43E480`×1、`sub_43E5C0`×1、`sub_43EBE0`×1（首见 L97478） | 同上（default） | 无 | L255309 |
| 1007 | 是 | 9 处，主要为 `sub_43F080`×2、`sub_46B4B0`×2、`sub_43EBE0`×1（首见 L98582） | 把 arg8 直接写入 `[5554h]`（注解 `m_CtrlRole`）——切换“当前由哪一侧控制”，不触发重绘 | 无 | L255139 |
| 1008 | 是 | 2 处，主要为 `sub_43EBE0`×1、`sub_43F080`×1（首见 L98495） | arg4 是对话框令牌（`0xA00529 + 序号`，L255155）；按序号切换六个 1,208B 对话框之一：`sub_43F560` 开/关（L255165…L255277），结果写 `[5554h]`；返回负值→`wa004` 提示不可用（L255171），成功→`sub_4AA320`/`sub_43F650`/`sub_43F5B0` 设当前页与选中项并发 `wa002`（L255269） | 音效 `wa004`/`wa002`；对话框自身资产在各自构造函数里 | L255152 |
| 1009 | 否（default） | 6 处，主要为 `sub_43EBE0`×1、`sub_442AD0`×1、`sub_444D30`×1（首见 L98612） | 同上（default） | 无 | L255309 |
| 1010 | 否（default） | 6 处，主要为 `sub_43EBE0`×1、`sub_442AD0`×1、`sub_444D30`×1（首见 L98636） | 同上（default） | 无 | L255309 |
| 1011 | 否（default） | 3 处，主要为 `sub_442AD0`×1、`sub_444D30`×1、`sub_44F130`×1（首见 L105051） | 同上（default） | 无 | L255309 |
| 1012 | 否（default） | **无**（全库 0 处 `push 3F4h`） | 同上（default）；并且全库无任何 `push 3F4h` 发送点 ⇒ 本消息从未被发出 | 无 | L255309 |
| 1013 | 否（default） | 3D 剑控 `sub_439A20`（UI3DCtrl 的 OnMessage，L89831 起；转发给宿主窗口，L90050） | 同上（default）；发送者是 3D 剑控 `sub_439A20` | 无 | L255309 |
| 1014 | 是 | 3D 剑控 `sub_439A20`（UI3DCtrl 的 OnMessage，L89831 起；转发给宿主窗口，L90413） | 要求激活标志 `[62584h]≠0`（L254460）；arg4 必须是令牌 `byte_A00539` 或 `+7`，按令牌选名字表（`dword_56F290`/`dword_56F220`），把名字写进静态文本 `[2BB0Ch]`（L254481） | 无音效；名字来自 `byte_DC333C` 索引表 | L254458 |
| 1015 | 是 | 3D 剑控 `sub_439A20`（UI3DCtrl 的 OnMessage，L89831 起；转发给宿主窗口，L90429） | 同样要求 `[62584h]≠0`；arg4 为 `byte_A00539` 或 `+7` 时用 `dword_56F21C` 选名，写 `[2BB0Ch]`（L254513） | 无音效；名字来自 `byte_DC333C` 索引表 | L254489 |
| 1016 | 否（default） | 3D 剑控 `sub_439A20`（UI3DCtrl 的 OnMessage，L89831 起；转发给宿主窗口，L90143） | 同上（default）；发送者 `sub_439A20` | 无 | L255309 |
| 1017 | 是 | 3D 剑控 `sub_439A20`（UI3DCtrl 的 OnMessage，L89831 起；转发给宿主窗口，L90234） | 仅当 arg4 == `byte_A00539` 时置 `[2BD30h]=1`（L254433，该地址落在 `0x2BBA4` 那个 344B 控件体内，不是本类成员）；否则走 `loc_4AF1CF` 直接返回 | 无 | L254427 |
| 1018 | 是 | 3D 剑控 `sub_439A20`（UI3DCtrl 的 OnMessage，L89831 起；转发给宿主窗口，L90325） | 仅当 arg4 == `byte_A00539` 时清 `[2BD30h]=0`，否则落 default | 无 | L254442 |

## §2 七槽交互语义

| 槽 | 目标函数 | 被多少张表登记 | 谁调用（asm 行 / 函数） | 界面表现 | 判定 |
|---|---|---|---|---|---|
| 0 | sub_445E70 | `sub_445E70` | 基类页切换辅助函数直调（如 L12589 `call sub_445E70`；proc 行 XREF 记 `sub_408BE0+5B`） | 若 `[+34h]≠0`：写 `[+38h]=arg` 后 `push 3E8h` 调槽6 ⇒ 发出一条第 1000 号消息，自身不重绘 | 基类共用（68 张表） |
| 1 | sub_4AD140 | Render | `sub_4A5930`（L242495，switch case5 里 `call [edx+4]`） | 铺 `UI\GameMainUI\Par_Effect\flare.tga`（L252465）作为剑光/剑身特效层 | 本类专有 |
| 2 | sub_4AD540 | Update | `sub_4A5B30`（L242991，`call [edx+8]`） | 每帧调 `sub_4AAD90`（RenderSword，L252813）推进剑的旋转/光效，用 220/460/500 三个常量 | 本类专有 |
| 3 | sub_43DE40 | Destroy | `sub_44B630` 侧直调（L118762 `call sub_43DE40`） | 释放 `[+44h]` 的场景引用（`gbRefObject::Release`）并 `sub_445C10` 清子控件表 | 基类共用（27 张表） |
| 4 | sub_445B90 | ShowClipped | 全库 14+ 处直调（L12580/89580/91544…） | **待证**：asm 里没有 `sub_445B90 proc` 起点（和基类同一槽），无法从本类侧证明界面表现 | 基类共用（75 张表） |
| 5 | sub_4A7670 | deleting dtor | `sub_4A6600`（L243765，`push 1; call [edx+14h]`） | 销毁本类实例（调 `~ios_base` + 条件 `operator delete`，`retn 4`） | 本类专有 |
| 6 | sub_4ADC30 | OnMessage | `sub_4A5010` ×10（L241514/241578/241642…，`call [edx+18h]`）+ 消息框架 | §1 的全部界面效果入口（19 个消息号 1000–1018 的 switch，见 §0） | 本类专有 |

## §3 消息号 ↔ 按钮 / 控件映射

| 消息号 | 直接触及的控件或成员（偏移） | 说明 | 证据行 |
|---|---|---|---|
| 1000（arg4≠0） | `[68h]` 文本缓冲、`[16Ch]` UIStatic、`[2BBA4h]` 344B 控件、`[2B774h]` UIProgressBar、`[5D4D0h]`/`[5D378h]` 按钮、`[2B508h]` 12B | “加载某把剑/某条目”：重写名称与属性、切按钮亮灭、推进度条 | L253276 |
| 1000（arg4=0） | `[5550h]`、`[5D8D0h..5D8D3h]`、`[5560h]` | 复位当前剑状态（不重写文本） | L253442 |
| 1001 | `[5D9ECh]` 起 5 个 344B 按钮（`add edi,158h`）、`[68h]`、`[16Ch]`、`[61C98h]` UIStatic、`[61AD0h]` 1,368B 对话框 | 选中条目：按钮置灰→启用命中项、重写文本、弹对话框；两条音效 wa001/wa003 | L253465 |
| 1002 | `[2BB0Ch]` UIStatic + 8 个列表页 | 刷新属性文本并重建 8 页 | L254537 |
| 1003 | `[2BB0Ch]` UIStatic | 只刷新文本 | L254954 |
| 1007 | `[5554h]`（`m_CtrlRole`） | 切换控制侧，无重绘 | L255139 |
| 1008 | 六个 1,208B 对话框：`0x5F360`/`0x5F818`/`0x5FCD0`/`0x60188`/`0x60640`/`0x60AF8` | 开/关其中一个并列对话框，写回当前选择 | L255165 |
| 1014 / 1015 | `[2BB0Ch]` UIStatic | 按令牌把名字写进同一处静态文本（两条消息写不同名字表） | L254458 / L254489 |
| 1017 / 1018 | `[2BD30h]`（位于 `0x2BBA4` 的 344B 控件体内） | 置/清一个页面标志；**不是本类成员** | L254427 / L254442 |

## §4 音效与字符串资产

| 资产 / 音效 | 出处（asm 行） | 用在哪 |
|---|---|---|
| `wa001`（`off_5CF1E8`） | L253496 | 1001：选中条目成功 |
| `wa003`（`off_5CF1F0`） | L253579 | 1001：索引表命中、重写条目文本时 |
| `wa002`（`off_5CF1EC`） | L255269 | 1008：对话框切页/选中成功 |
| `wa004`（`off_5CF1F4`） | L255171 | 1008：目标不可用（返回负值） |
| `sub_53DF70` → `sub_53E2E0` | L253834 | 音效统一播放链：先建声音对象再播放 |
| `"%s %d"` | L253318 | 1000：剑名 + 数值 |
| `"\n     %s\n     %s"` | L253568 | 1001：两行属性文本 |
| `"\n\n%s: %d\n%s:   %s"` | L254771 | 1002：属性明细 |
| `byte_A00539` 令牌 / `byte_A00110` / `0xA00529+序号` | L254431 | 消息的 id 参数（地址编码） |
| `dword_56F290` / `dword_56F220` / `dword_56F21C` + `byte_DC333C` | L254481 | 1014/1015 名字索引 |

## §5 命名候选（只给候选，不裁决归属）

| 对象 | 候选名 | 依据 |
|---|---|---|
| 槽0 `sub_445E70` | `NotifyPageReset`（推断） | 写 `[+38h]` 后广播 1000；基类共用 |
| 槽1 `sub_4AD140` | `Render` | 铺 flare.tga，`call [edx+4]` |
| 槽2 `sub_4AD540` | `Update` | 每帧调 RenderSword，`call [edx+8]` |
| 槽3 `sub_43DE40` | `ReleaseSceneRefs`（推断） | `gbRefObject::Release` + 清子控件 |
| 槽4 `sub_445B90` | **待证** | 无 proc 起点，与基类同槽 |
| 槽5 `sub_4A7670` | `Destroy` | deleting dtor 形态 |
| 槽6 `sub_4ADC30` | `HandleUIMessage` | 19 个消息号（1000–1018）的 switch |
| 1000 | `OnResetOrLoadEntry` | 两分支：复位 / 加载条目 |
| 1001 | `OnSelectEntryToken` | 两段 id 表比对 + 按钮启用 + wa001/wa003 |
| 1002 | `OnRefreshEntryAttributeText` | 写 `[2BB0Ch]` + 重建 8 页 |
| 1003 | `OnRefreshEntryNameText` | 只写 `[2BB0Ch]` |
| 1007 | `OnSetCtrlRole` | 写 `[5554h]` |
| 1008 | `OnToggleListDialog` | 六个并列对话框的开关 |
| 1014 / 1015 | `OnSetEntryLabelFromToken` / `OnSetEntryLabelFromAltToken`（推断） | 两条消息写同一处文本、取不同名字表 |
| 1017 / 1018 | `OnSetPageFlagTrue` / `OnSetPageFlagFalse` | 置/清 `[2BD30h]` |

## §6 待核与限制

1. **槽4 `sub_445B90` 语义未证**：asm 里没有该函数的 `proc` 起点，且它和基类同槽（被 75 张表登记），本类侧无法给出界面表现。
2. **1012 未使用**：全库 0 处 `push 3F4h`；只能记“未被发出”，不能推断语义。
3. **id 令牌无法还原成业务 ID**：`arg4` 是地址值（`byte_A00539` 等），要还原成“第几号剑/第几号武学”需另查这些地址在运行期被谁填（本卡不做）。
4. **两类 id 表要分开看**：1001 首轮走的是**指针槽** `off_56F1F4/1F8/1FC/200/204`（`cmp ebx,off_56F208` 收尾，5 槽，各自存一个令牌地址，对应 5 个 344B 按钮）；1002 与 1003 走的是**索引表** `off_56F1CC/1E0/1A4/1B8/208[eax*4]`（1003 是 `[eax]` 字节步长）。两者都指向运行期填的 `byte_A005xx`，本卡只给结构与命中逻辑，不展开令牌含义。
5. 本卡只读：未改 annotation、未跑管线；槽与消息的界面表现为**按指令读出的控件级效果**，不含绘制像素细节。

## §7 复现与自检

```bash
python3 docs/ui-inventory/2026-11-27-swordui-onmessage-gen.py   # 本脚本；断言失败即不写文件
grep -n "push    3E8h" original/PAL3.exe.asm | head            # 1000 的送信点
sed -n "253268,253276p" original/PAL3.exe.asm                          # 分发头（3E8h 减法 + byte_4AF208）
sed -n "255330,255341p" original/PAL3.exe.asm                          # 跳转表 10 项
```

| 断言 | 期望 | 实跑 |
|---|---|---|
| 消息行数 | 19 | 19 |
| 七槽行数 | 7 | 7 |
| 槽6 调用点 | 10 | 10 |
| §3 映射行数 | 9 | 9 |
| 每条引用可回指 | 全部命中 | 是（生成前 must()/find() 断言） |

## §8 只读自证（生成时实跑）

```
$ git status --short pal3/src asm/pal3
（无输出）
$ git status --short data/annotations/structs
M data/annotations/structs/MainPropUI.json
 M data/annotations/structs/PropUI.json
 M data/annotations/structs/RoleStatePanel.json
 M data/annotations/structs/SaleUI.json
 M data/annotations/structs/Scene.json
 M data/annotations/structs/SwordUI.json
 M data/annotations/structs/UIGameFrm.json
 M data/annotations/structs/UITitle_JDHY.json
$ git status --short docs/ui-inventory
?? docs/ui-inventory/
$ git ls-files docs/ui-inventory | wc -l
0
```

本卡未运行 `pipeline/cli.py` 任何子命令；`docs/ui-inventory/` 整目录此前未被 git 跟踪。
