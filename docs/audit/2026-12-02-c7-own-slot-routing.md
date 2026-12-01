# C7「自有槽无 methods 条目」三类落地结论

任务 #274（tsk_01M8SAAWC6P31BB2Y5RSA5）。结论：**8 条全部不能以「本类 methods 加条目」落地**，逐条给证据、闸门实测与替代落点。未改任何注解（尝试过的改动已 `git checkout` 还原），未跑 codegen；`check_annotations` 尾行 `0 new errors + 22 frozen(advisory), 114 warnings — PASS`。

## 0. 现场与三条硬约束

- 现场 C7 = **8 条**（不是卡面 3 条）：CCBPanelSlot 2 + RenderTarget 2 + gbBinkVideo 4。
- 约束 A（归属性）：5 个地址在别的类已有 methods 条目与名字（见 §1），把它们复制到这三类等于同名函数挂两个类。
- 约束 B（CXX_GATE 实测）：我实加 `gbBinkVideo.methods["0x00524970"]={name:"Render",…}` 后，check 从 `0/22 PASS` 变 `1 new + 21 frozen FAIL`，唯一新错：
  `ERROR: CXX_GATE:new_violation:same_addr:0x524970:Render|Render`
  （与 `CCBRoleState::Render` 同址同名）⇒ 这类补条目被门禁硬拒。
- 约束 C（bases 实测）：我实加 `bases:[{name:"UIWnd"/"UIListBox",offset:0}]` 到三类后，check 变 `47 new + 14 frozen FAIL`，已还原。`bases_note` 写明：CCBPanelSlot 真链是「经未建档的中间类→UIFrameContainer→UIWnd」，RenderTarget 的基声明 11-16 已被摘除（置信 92%，判共享槽=ICF 折叠旁系）。

## 1. 八条逐条

| # | 类 | 槽地址 | IDB/注解侧实有者 | 首指令（机器码） | 判定 | 落地/替代 |
|---|---|---|---|---|---|---|
| 1 | CCBPanelSlot | `0x00445b90` | `UIWnd::Create`（UIWnd.methods，sig 带 1 参数+tagRECT*） | `8b 44 24 04 56 8b f1 57 8b 4c 24 10` | 真继承（bases_note：经未建档中间类到 UIWnd） | 不能挂本类条目；替代=建中间类后补 `bases` 链，C7 由继承免检 |
| 2 | CCBPanelSlot | `0x00445d10` | `UIWnd::OnMessage`（void thiscall(int,uint,int)） | `33 c0 c2 0c 00`（return 0; ret 0xc） | 真继承（同上） | 同上 |
| 3 | RenderTarget | `0x00445b90` | `UIWnd::Create` | 同 #1 | 共享同体（bases_note 判 ICF 折叠旁系，非继承） | 挂本类条目会与 UIWnd 同名同址→CXX_GATE same_addr 硬错；替代=表归属/ICF 载体建模（另卡），或恢复 UIWnd 基声明（需先推翻 92% 置信的摘除结论） |
| 4 | RenderTarget | `0x00445e70` | `UIWnd::ShowClipped`（void thiscall(int)） | `8b 41 34 85 c0 74 1b` | 共享同体（ICF） | 同 #3 |
| 5 | gbBinkVideo | `0x00445b90` | `UIWnd::Create` | 同 #1 | 共享同体 | 同 #3 |
| 6 | gbBinkVideo | `0x00445e70` | `UIWnd::ShowClipped` | 同 #4 | 共享同体 | 同 #3 |
| 7 | gbBinkVideo | `0x0043de40` | `UIListBox::HideAll`（void thiscall()） | `56 8b f1 8b 4e 44 85 c9 74 0d` | 共享同体（decomp 文件名 `JusticeBookUI_HideAll_3DE40` 与注解/IDB 归属 `UIListBox` 不一致，属语料名旧） | 挂本类会与 UIListBox 同名同址→同 #3 门禁；替代=先定 gbBinkVideo 的表归属（表 0x570630 含 UIWnd/UIListBox 混合槽，疑似切片） |
| 8 | gbBinkVideo | `0x00524970` | `CCBRoleState::Render`（同址）；体 `e9 7b 94 f1 ff` = `jmp 0x43ddf0`（UIListBox::Render） | `e9 7b 94 f1 ff` | 共享体跳转 thunk（非独立实现） | **实测已试**：加 `{name:"Render"}` → `CXX_GATE:new_violation:same_addr:0x524970:Render\|Render`（1 new error），已回退；替代=ICF 多载体建模另卡 |

> 注：卡面列 3 个类名 + 5 个地址；现场展开是 8 条（同一地址在不同类各算一条）。

## 2. 为什么「头里出现方法声明」这条不能按原样达成

- 三类生成头里若要出现 `Create/OnMessage/ShowClipped/HideAll/Render` 的**本类声明**，就必须在 methods 里加条目；而门禁 CXX_GATE 禁止「同址同名跨类」（§0 约束 B 的实测错误行），且语义上是把祖先/共享体冒领为本类实现。
- 唯一不改数据面的替代是 `bases`，但 CCBPanelSlot 的中间类未建档、RenderTarget 的基声明已被摘除，硬加 bases 实测 `47 new errors`（§0 约束 C），不能落。

## 3. 可复跑

```bash
# 8 条的现场计数
python3 pipeline/check_annotations.py 2>/dev/null | grep -c 'C7:CCBPanelSlot\|C7:RenderTarget\|C7:gbBinkVideo'

# 地址的实有者（三个类之外）
grep -rn '"0x00445b90"\|"0x00445d10"\|"0x00445e70"\|"0x0043de40"\|"0x00524970"' data/annotations/structs/UIWnd.json data/annotations/structs/UIListBox.json data/annotations/structs/CCBRoleState.json

# 首指令
for a in 445b90 445d10 445e70 43de40 524970; do echo "== $a"; objdump -d --start-address=0x$a --stop-address=0x$((0x$a+12)) original/PAL3.exe | sed -n '8,12p'; done

# 门禁现状（还原后）
python3 pipeline/check_annotations.py 2>/dev/null | tail -1
```

## 4. 边界

- 未改 `data/annotations/**`（两次尝试均已 `git checkout` 还原）、未跑 codegen/probe/match。
- 真正能落地的方式需要新写域：①建 CCBPanelSlot 的中间类并补 bases；②RenderTarget/gbBinkVideo 的表归属/ICF 载体复核。两者都超出本卡 3 个 struct 文件。
