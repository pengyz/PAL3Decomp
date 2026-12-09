# N33 复判：280 条虚函数桩的四分类与发射清单

- 任务：#598；作者：拆骨；生成时间：`2026-12-09T06:30:00+08:00`
- 证据表：`/tmp/n33_readonly.json`（280 行，`generated_at=2026-12-09T04:40:00Z`）
- 当前桩文件：`pal3/src/_virtual_stubs.cpp`，`grep -c "\[#587\] empty stub"` = **59**
- 链接快照：`data/status/link_census.json`，`generated_at=2026-12-09T06:25:55`，unresolved **855**

## 1. 人口差异（为什么不是 300）

| 口径 | 数值 | 说明 |
|---|---:|---|
| 任务标题里的“300 空桩” | 300 | 旧口径/约数 |
| #595 N33 证据表逐行人口 | 280 | 本次复判实际人口 |
| 当前 `_virtual_stubs.cpp` 定义数 | 59 | 与 280 人口按名字对齐：同名 39 / 当前独有 20 / 280 无同名 241 |
| 280 中仍出现在 unresolved855 | 220 | 60 条已被解析/移除 |

结论先说：**280 条证据表人口与当前 cpp59 条不是同一时点，也不是包含关系**。按「类名+方法名归一（去地址后缀/去 `~`）」对齐：59 条当前定义里 **39 条与 280 同名**，另 **20 条的定义类不在 280 人口**；280 里有 **241 条在当前文件无同名定义**。本报告以 280 条为复判人口，另用当前 cpp59 与 unresolved855 做交叉对账；不把 280 当成当前生成物条数，也不写「280−59」。

## 2. 四分类判据

1. **empty_stub 空桩**：N33 判据 pass；VA 起 16B 只有 `ret/ret N/xor eax,eax;ret/nop` 或入口=0。
2. **has_body_unemitted 有体未发射**：VA 有真实体，且 `function_identity` 的 owner == 本类；说明体存在但当前未按该类发射。
3. **shared 共享**：VA 有体，但 owner 是另一个类（UIWnd/CEffSParticle 等）；派生类槽位复用基类实现，不应再发空桩。
4. **true_missing 真缺**：N33 `unknown`，没有槽地址/反汇编窗口；当前无法判体，属于真缺证据。

## 3. 四分类总表

| 类别 | 条数 | 占 280 | 其中仍 unresolved |
|---|---:|---:|---:|
| empty_stub（空桩） | 17 | 6.1% | 10 |
| has_body_unemitted（有体未发射） | 1 | 0.4% | 1 |
| shared（共享） | 117 | 41.8% | 74 |
| true_missing（真缺） | 145 | 51.8% | 135 |
| **合计** | **280** | **100%** | **220** |

## 4. 共享体 owner 分布

| owner | 条数 |
|---|---:|
| UIWnd | 87 |
| CEffSParticle | 10 |
| CScreenModeNode | 8 |
| RenderTargetNode | 6 |
| EffMultiPassNode | 3 |
| RenderTarget2 | 1 |
| CEffgbParticle | 1 |
| UISceneMap | 1 |

共享是最大一类异常：117 条里有 87 条落在 `UIWnd`，说明大量 CCB/UI 派生类的槽位本来就应该复用 UIWnd 实现，#587 给它们发空桩会把“继承实现”改写成“空体”。

## 5. 有体未发射清单（发射建议）

| class | va | symbol | 建议落点 | 证据 |
|---|---|---|---|---|
| CEffGrid | `0x4cb340` | `?UpdateFrame_4c9ed0@CEffGrid@@UAEXXZ` | `pal3/src/Effect/CEffGrid.cpp` | body_window=83e90ce988ebffffcccccccccccccccc；identity owner=CEffGrid；unresolved=1 |

该条窗口是 `83 e9 0c e9 88 eb ff ff`（sub ecx,0xc; jmp 0x4c9ed0），是 adjustor thunk；建议在 `pal3/src/Effect/CEffGrid.cpp` 发射为真实 thunk/方法，不要留空桩。

## 6. 与 unresolved 四数对账

| 指标 | 数值 | 口径 |
|---|---:|---|
| unresolved 总数 | 855 | `data/status/link_census.json` @ `2026-12-09T06:25:55` |
| 280 桩符号仍在 unresolved | 220 | 符号名精确相交 |
| 其中 空桩 | 10 | 17 条空桩里 |
| 其中 有体未发射 | 1 | 1 条 |
| 其中 共享 | 74 | 117 条共享里 |
| 其中 真缺 | 135 | 145 条真缺里 |
| 已不在 unresolved | 60 | 280−220 |

注意：unresolved855 是当前链接层总人口，不等于 280；280 只是 N33 证据表覆盖的虚函数桩。两者只能按符号名求交，不能相加。

## 7. 结论：#587 策略成立多少、错判多少

- **成立**：17 条确为空桩；145 条确无地址（真缺），空桩不是它们的正确修法。
- **错判**：118 条（shared117 + has_body_unemitted1）本应有真实体/基类实现，却被当成空桩；其中 75 条仍在当前 unresolved（shared74 + hasbody1），会直接改变运行期行为。
- 因此 #587 的空桩策略不能按“300 条都补上”计为有效解码；正确口径是：**空桩17 / 共享117 / 有体未发射1 / 真缺145**，有效空桩只占 6.1%。

## 8. 复跑

```bash
python3 tools/n33_empty_stub_judge.py --exe original/PAL3.exe --src-root pal3/src --json /tmp/n33_readonly.json --generated-at 2026-12-09T04:40:00Z
grep -c "\[#587\] empty stub" pal3/src/_virtual_stubs.cpp
python3 - <<"PY"  # 见 data/status/n33_reclassify_20261209.json 的 sources/rows
PY
```

## 附录：280 条逐条分类

| # | class | slot | va | body_window | category | owner | reason | unresolved |
|---:|---|---|---|---|---|---|---|---|
| 1 | CCBControlWindow | — | `—` | `—` | true_missing | — | 无槽地址 | Y |
| 2 | CCBControlWindow | — | `0x445e70` | `8b413485c0741b8b4424048b51383bd0` | shared | UIWnd | 窗口内出现 call/jmp/内存访问 | Y |
| 3 | CCBFiveNimbusWindow | — | `0x445b90` | `8b442404568bf1578b4c24108d7e1089` | shared | UIWnd | 窗口内出现 call/jmp/内存访问 | Y |
| 4 | CCBFiveNimbusWindow | — | `—` | `—` | true_missing | — | 无槽地址 | Y |
| 5 | CCBFiveNimbusWindow | — | `0x445e70` | `8b413485c0741b8b4424048b51383bd0` | shared | UIWnd | 窗口内出现 call/jmp/内存访问 | Y |
| 6 | CCBItemWindow | — | `—` | `—` | true_missing | — | 无槽地址 | Y |
| 7 | CCBItemWindow | — | `0x445e70` | `8b413485c0741b8b4424048b51383bd0` | shared | UIWnd | 窗口内出现 call/jmp/内存访问 | Y |
| 8 | CCBLineupWindow | — | `—` | `—` | true_missing | — | 无槽地址 | Y |
| 9 | CCBPanelSlot | 4 | `0x445b90` | `8b442404568bf1578b4c24108d7e1089` | shared | UIWnd | 窗口内出现 call/jmp/内存访问 | N |
| 10 | CCBPanelSlot | 6 | `0x445d10` | `33c0c20c009090909090909090909090` | empty_stub | UIWnd | xor eax,eax; ret imm16；无非桩定义 | N |
| 11 | CCBPanelSlot | — | `—` | `—` | true_missing | — | 无槽地址 | Y |
| 12 | CCBParabolaWindow | — | `0x445b90` | `8b442404568bf1578b4c24108d7e1089` | shared | UIWnd | 窗口内出现 call/jmp/内存访问 | Y |
| 13 | CCBResultWindow | — | `—` | `—` | true_missing | — | 无槽地址 | Y |
| 14 | CCBResultWindow | — | `0x445d10` | `33c0c20c009090909090909090909090` | empty_stub | UIWnd | xor eax,eax; ret imm16；无非桩定义 | Y |
| 15 | CCBResultWindow | — | `0x445e70` | `8b413485c0741b8b4424048b51383bd0` | shared | UIWnd | 窗口内出现 call/jmp/内存访问 | Y |
| 16 | CCBRoleState | — | `—` | `—` | true_missing | — | 无槽地址 | Y |
| 17 | CCBRoleState | — | `—` | `—` | true_missing | — | 无槽地址 | Y |
| 18 | CCBRoleState | — | `—` | `—` | true_missing | — | 无槽地址 | Y |
| 19 | CCBRoleState | — | `0x445e70` | `8b413485c0741b8b4424048b51383bd0` | shared | UIWnd | 窗口内出现 call/jmp/内存访问 | Y |
| 20 | CCBSkillWindow | — | `—` | `—` | true_missing | — | 无槽地址 | Y |
| 21 | CCBSkillWindow | — | `0x445e70` | `8b413485c0741b8b4424048b51383bd0` | shared | UIWnd | 窗口内出现 call/jmp/内存访问 | Y |
| 22 | CCBUI | — | `0x445b90` | `8b442404568bf1578b4c24108d7e1089` | shared | UIWnd | 窗口内出现 call/jmp/内存访问 | Y |
| 23 | CCBUI | — | `—` | `—` | true_missing | — | 无槽地址 | Y |
| 24 | CCBUI | — | `0x445e70` | `8b413485c0741b8b4424048b51383bd0` | shared | UIWnd | 窗口内出现 call/jmp/内存访问 | Y |
| 25 | CCBUICtrl | — | `—` | `—` | true_missing | — | 无槽地址 | Y |
| 26 | CCBUICtrl | — | `—` | `—` | true_missing | — | 无槽地址 | Y |
| 27 | CCBUICtrl | — | `—` | `—` | true_missing | — | 无槽地址 | Y |
| 28 | CCBUIPanel | — | `0x445b90` | `8b442404568bf1578b4c24108d7e1089` | shared | UIWnd | 窗口内出现 call/jmp/内存访问 | Y |
| 29 | CCBUIPanel | — | `0x445e70` | `8b413485c0741b8b4424048b51383bd0` | shared | UIWnd | 窗口内出现 call/jmp/内存访问 | Y |
| 30 | CEffAction | 1 | `0x4c2850` | `8b5424088b44240c508d4c0af4ff5424` | shared | CEffSParticle | 窗口内出现 call/jmp/内存访问 | N |
| 31 | CEffAction | — | `—` | `—` | true_missing | — | 无槽地址 | Y |
| 32 | CEffAction | — | `—` | `—` | true_missing | — | 无槽地址 | Y |
| 33 | CEffAction | — | `—` | `—` | true_missing | — | 无槽地址 | Y |
| 34 | CEffAction | 2 | `0x4c1560` | `83e90ce9d8efffffcccccccccccccccc` | shared | RenderTarget2 | 窗口内出现 call/jmp/内存访问 | N |
| 35 | CEffBink | 1 | `0x4c2850` | `8b5424088b44240c508d4c0af4ff5424` | shared | CEffSParticle | 窗口内出现 call/jmp/内存访问 | N |
| 36 | CEffBink | — | `—` | `—` | true_missing | — | 无槽地址 | Y |
| 37 | CEffBink | — | `—` | `—` | true_missing | — | 无槽地址 | Y |
| 38 | CEffBink | — | `—` | `—` | true_missing | — | 无槽地址 | Y |
| 39 | CEffBink | — | `—` | `—` | true_missing | — | 无槽地址 | Y |
| 40 | CEffBink | 0 | `0x4c2030` | `83e90ce968090000cccccccccccccccc` | shared | EffMultiPassNode | 未命中空体模式 | N |
| 41 | CEffCallBack | 2 | `0x4c3400` | `83e90ce968f4ffffcccccccccccccccc` | shared | EffMultiPassNode | 窗口内出现 call/jmp/内存访问 | N |
| 42 | CEffCallBack | — | `—` | `—` | true_missing | — | 无槽地址 | Y |
| 43 | CEffCallBack | 1 | `0x4c2850` | `8b5424088b44240c508d4c0af4ff5424` | shared | CEffSParticle | 窗口内出现 call/jmp/内存访问 | N |
| 44 | CEffCallBack | — | `—` | `—` | true_missing | — | 无槽地址 | Y |
| 45 | CEffCallBack | — | `—` | `—` | true_missing | — | 无槽地址 | Y |
| 46 | CEffCallBack | — | `—` | `—` | true_missing | — | 无槽地址 | Y |
| 47 | CEffCallBack | — | `—` | `—` | true_missing | — | 无槽地址 | Y |
| 48 | CEffCallBack | 0 | `0x4c2030` | `83e90ce968090000cccccccccccccccc` | shared | EffMultiPassNode | 未命中空体模式 | N |
| 49 | CEffCylinder | 1 | `0x4c2850` | `8b5424088b44240c508d4c0af4ff5424` | shared | CEffSParticle | 窗口内出现 call/jmp/内存访问 | N |
| 50 | CEffCylinder | — | `—` | `—` | true_missing | — | 无槽地址 | Y |
| 51 | CEffCylinder | — | `—` | `—` | true_missing | — | 无槽地址 | Y |
| 52 | CEffCylinder | — | `—` | `—` | true_missing | — | 无槽地址 | Y |
| 53 | CEffExplosive | 2 | `0x4c88c0` | `83e90ce998e0ffffcccccccccccccccc` | shared | CEffgbParticle | 窗口内出现 call/jmp/内存访问 | N |
| 54 | CEffExplosive | 1 | `0x4c2850` | `8b5424088b44240c508d4c0af4ff5424` | shared | CEffSParticle | 窗口内出现 call/jmp/内存访问 | N |
| 55 | CEffExplosive | — | `—` | `—` | true_missing | — | 无槽地址 | Y |
| 56 | CEffExplosive | — | `—` | `—` | true_missing | — | 无槽地址 | Y |
| 57 | CEffExplosive | — | `—` | `—` | true_missing | — | 无槽地址 | Y |
| 58 | CEffGrid | 1 | `0x4c2850` | `8b5424088b44240c508d4c0af4ff5424` | shared | CEffSParticle | 窗口内出现 call/jmp/内存访问 | N |
| 59 | CEffGrid | — | `—` | `—` | true_missing | — | 无槽地址 | Y |
| 60 | CEffGrid | — | `—` | `—` | true_missing | — | 无槽地址 | Y |
| 61 | CEffGrid | — | `0x4cb340` | `83e90ce988ebffffcccccccccccccccc` | has_body_unemitted | CEffGrid | 窗口内出现 call/jmp/内存访问 | Y |
| 62 | CEffGrid | — | `—` | `—` | true_missing | — | 无槽地址 | Y |
| 63 | CEffGrid | — | `—` | `—` | true_missing | — | 无槽地址 | Y |
| 64 | CEffGrid | — | `—` | `—` | true_missing | — | 无槽地址 | Y |
| 65 | CEffMeteor | 1 | `0x4c2850` | `8b5424088b44240c508d4c0af4ff5424` | shared | CEffSParticle | 窗口内出现 call/jmp/内存访问 | N |
| 66 | CEffMeteor | — | `—` | `—` | true_missing | — | 无槽地址 | Y |
| 67 | CEffMeteor | — | `—` | `—` | true_missing | — | 无槽地址 | Y |
| 68 | CEffMeteor | — | `—` | `—` | true_missing | — | 无槽地址 | Y |
| 69 | CEffMeteor | — | `—` | `—` | true_missing | — | 无槽地址 | Y |
| 70 | CEffMeteor | — | `—` | `—` | true_missing | — | 无槽地址 | Y |
| 71 | CEffMeteor | — | `—` | `—` | true_missing | — | 无槽地址 | Y |
| 72 | CEffModel | 1 | `0x4c2850` | `8b5424088b44240c508d4c0af4ff5424` | shared | CEffSParticle | 窗口内出现 call/jmp/内存访问 | N |
| 73 | CEffModel | — | `—` | `—` | true_missing | — | 无槽地址 | Y |
| 74 | CEffModel | — | `—` | `—` | true_missing | — | 无槽地址 | Y |
| 75 | CEffModel | — | `—` | `—` | true_missing | — | 无槽地址 | Y |
| 76 | CEffModel | — | `—` | `—` | true_missing | — | 无槽地址 | Y |
| 77 | CEffQuad | 1 | `0x4c2850` | `8b5424088b44240c508d4c0af4ff5424` | shared | CEffSParticle | 窗口内出现 call/jmp/内存访问 | N |
| 78 | CEffQuad | — | `—` | `—` | true_missing | — | 无槽地址 | Y |
| 79 | CEffQuad | — | `—` | `—` | true_missing | — | 无槽地址 | Y |
| 80 | CEffQuad | — | `—` | `—` | true_missing | — | 无槽地址 | Y |
| 81 | CEffQuad | — | `—` | `—` | true_missing | — | 无槽地址 | Y |
| 82 | CEffQuad | — | `—` | `—` | true_missing | — | 无槽地址 | Y |
| 83 | CEffQuad | — | `—` | `—` | true_missing | — | 无槽地址 | N |
| 84 | CEffSParticle | — | `—` | `—` | true_missing | — | 无槽地址 | Y |
| 85 | CEffSParticle | — | `—` | `—` | true_missing | — | 无槽地址 | Y |
| 86 | CEffSParticle | — | `—` | `—` | true_missing | — | 无槽地址 | Y |
| 87 | CEffSParticle | — | `—` | `—` | true_missing | — | 无槽地址 | Y |
| 88 | CEffSParticle | — | `—` | `—` | true_missing | — | 无槽地址 | Y |
| 89 | CEffSParticle | — | `—` | `—` | true_missing | — | 无槽地址 | Y |
| 90 | CEffSParticle | — | `—` | `—` | true_missing | — | 无槽地址 | Y |
| 91 | CEffSParticle | — | `—` | `—` | true_missing | — | 无槽地址 | Y |
| 92 | CEffSParticle | — | `—` | `—` | true_missing | — | 无槽地址 | Y |
| 93 | CEffShock | 1 | `0x4c2850` | `8b5424088b44240c508d4c0af4ff5424` | shared | CEffSParticle | 窗口内出现 call/jmp/内存访问 | N |
| 94 | CEffShock | — | `—` | `—` | true_missing | — | 无槽地址 | Y |
| 95 | CEffShock | — | `—` | `—` | true_missing | — | 无槽地址 | Y |
| 96 | CEffShock | — | `—` | `—` | true_missing | — | 无槽地址 | Y |
| 97 | CEffShock | — | `—` | `—` | true_missing | — | 无槽地址 | Y |
| 98 | CEffShock | — | `—` | `—` | true_missing | — | 无槽地址 | Y |
| 99 | CEffShock | — | `—` | `—` | true_missing | — | 无槽地址 | Y |
| 100 | CScreenModeNode | — | `—` | `—` | true_missing | — | 无槽地址 | Y |
| 101 | CScreenModeNode | — | `—` | `—` | true_missing | — | 无槽地址 | Y |
| 102 | CScreenModeNode | — | `—` | `—` | true_missing | — | 无槽地址 | Y |
| 103 | CScreenModeNode | — | `—` | `—` | true_missing | — | 无槽地址 | Y |
| 104 | CScreenModeNode | — | `—` | `—` | true_missing | — | 无槽地址 | Y |
| 105 | CScreenModeNode | — | `—` | `—` | true_missing | — | 无槽地址 | Y |
| 106 | EquipUI | — | `0x445b90` | `8b442404568bf1578b4c24108d7e1089` | shared | UIWnd | 窗口内出现 call/jmp/内存访问 | Y |
| 107 | EquipUI | — | `—` | `—` | true_missing | — | 无槽地址 | Y |
| 108 | EquipUI | — | `0x445e70` | `8b413485c0741b8b4424048b51383bd0` | shared | UIWnd | 窗口内出现 call/jmp/内存访问 | Y |
| 109 | JusticeBookUI | — | `0x445b90` | `8b442404568bf1578b4c24108d7e1089` | shared | UIWnd | 窗口内出现 call/jmp/内存访问 | Y |
| 110 | JusticeBookUI | — | `—` | `—` | true_missing | — | 无槽地址 | Y |
| 111 | JusticeBookUI | — | `0x445e70` | `8b413485c0741b8b4424048b51383bd0` | shared | UIWnd | 窗口内出现 call/jmp/内存访问 | Y |
| 112 | LineupUI | — | `0x445b90` | `8b442404568bf1578b4c24108d7e1089` | shared | UIWnd | 窗口内出现 call/jmp/内存访问 | Y |
| 113 | LineupUI | — | `—` | `—` | true_missing | — | 无槽地址 | Y |
| 114 | LineupUI | — | `0x445e70` | `8b413485c0741b8b4424048b51383bd0` | shared | UIWnd | 窗口内出现 call/jmp/内存访问 | Y |
| 115 | MainEquipUI | — | `0x445b90` | `8b442404568bf1578b4c24108d7e1089` | shared | UIWnd | 窗口内出现 call/jmp/内存访问 | Y |
| 116 | MainEquipUI | — | `—` | `—` | true_missing | — | 无槽地址 | Y |
| 117 | MainEquipUI | — | `0x445e70` | `8b413485c0741b8b4424048b51383bd0` | shared | UIWnd | 窗口内出现 call/jmp/内存访问 | Y |
| 118 | PAL3VisNode | 9 | `0x5420d8` | `ff256ca25600ff2570a25600ff2574a2` | shared | CScreenModeNode | IAT jmp（FF25） | N |
| 119 | PAL3VisNode | 8 | `0x5420de` | `ff2570a25600ff2574a25600ff2578a2` | shared | CScreenModeNode | IAT jmp（FF25） | N |
| 120 | PAL3VisNode | 7 | `0x54210e` | `ff25a4a35600ff25a8a35600ff25aca3` | shared | RenderTargetNode | IAT jmp（FF25） | N |
| 121 | PAL3VisNode | 5 | `0x54211a` | `ff25aca35600ff2580a45600ff2584a4` | shared | RenderTargetNode | IAT jmp（FF25） | N |
| 122 | PAL3VisNode | — | `—` | `—` | true_missing | — | 无槽地址 | N |
| 123 | PAL3VisNode | — | `—` | `—` | true_missing | — | 无槽地址 | N |
| 124 | PAL3VisNode | — | `—` | `—` | true_missing | — | 无槽地址 | N |
| 125 | PalScript | 4 | `0x445b90` | `8b442404568bf1578b4c24108d7e1089` | shared | UIWnd | 窗口内出现 call/jmp/内存访问 | N |
| 126 | PalScript | 6 | `0x445d10` | `33c0c20c009090909090909090909090` | empty_stub | UIWnd | xor eax,eax; ret imm16；无非桩定义 | N |
| 127 | PalScript | 0 | `0x445e70` | `8b413485c0741b8b4424048b51383bd0` | shared | UIWnd | 窗口内出现 call/jmp/内存访问 | N |
| 128 | PalScriptProgressTimer | — | `—` | `—` | true_missing | — | 无槽地址 | Y |
| 129 | PalScriptWaitObj | — | `—` | `—` | true_missing | — | 无槽地址 | Y |
| 130 | PalScriptWaitObj | — | `—` | `—` | true_missing | — | 无槽地址 | Y |
| 131 | PropUI | — | `0x445b90` | `8b442404568bf1578b4c24108d7e1089` | shared | UIWnd | 窗口内出现 call/jmp/内存访问 | Y |
| 132 | PropUI | — | `—` | `—` | true_missing | — | 无槽地址 | Y |
| 133 | PropUI | — | `—` | `—` | true_missing | — | 无槽地址 | Y |
| 134 | PropUI | — | `0x445e70` | `8b413485c0741b8b4424048b51383bd0` | shared | UIWnd | 窗口内出现 call/jmp/内存访问 | Y |
| 135 | RenderTarget | — | `—` | `—` | true_missing | — | 无槽地址 | Y |
| 136 | RenderTarget | 0 | `0x445e70` | `8b413485c0741b8b4424048b51383bd0` | shared | UIWnd | 窗口内出现 call/jmp/内存访问 | N |
| 137 | RenderTargetNode | 9 | `0x5420d8` | `ff256ca25600ff2570a25600ff2574a2` | shared | CScreenModeNode | IAT jmp（FF25） | N |
| 138 | RenderTargetNode | 8 | `0x5420de` | `ff2570a25600ff2574a25600ff2578a2` | shared | CScreenModeNode | IAT jmp（FF25） | N |
| 139 | RenderTargetNode | — | `—` | `—` | true_missing | — | 无槽地址 | Y |
| 140 | RenderTargetNode | — | `—` | `—` | true_missing | — | 无槽地址 | Y |
| 141 | RenderTargetNode | — | `—` | `—` | true_missing | — | 无槽地址 | Y |
| 142 | RenderTargetNode | — | `—` | `—` | true_missing | — | 无槽地址 | N |
| 143 | RenderTargetNode | 1 | `0x4b7f70` | `c2040090909090909090909090909090` | empty_stub | CEffGroupNode | ret imm16；无非桩定义 | N |
| 144 | RoleAtt | — | `—` | `—` | true_missing | — | 无槽地址 | Y |
| 145 | RoleAtt | — | `—` | `—` | true_missing | — | 无槽地址 | Y |
| 146 | RoleAtt | 0 | `0x451800` | `83e948e988f6ffffcccccccccccccccc` | shared | UISceneMap | 窗口内出现 call/jmp/内存访问 | N |
| 147 | RoleCameraCtrl | — | `0x445b90` | `8b442404568bf1578b4c24108d7e1089` | shared | UIWnd | 窗口内出现 call/jmp/内存访问 | Y |
| 148 | RoleCameraCtrl | — | `0x445c10` | `568bf15733ffc7463400000000c74638` | shared | UIWnd | 窗口内出现 call/jmp/内存访问 | Y |
| 149 | RoleCameraCtrl | — | `0x445cd0` | `56578bf98b473885c074238b472833f6` | shared | UIWnd | 窗口内出现 call/jmp/内存访问 | Y |
| 150 | RoleStatePanel | — | `—` | `—` | true_missing | — | 无槽地址 | Y |
| 151 | SaleUI | — | `0x445b90` | `8b442404568bf1578b4c24108d7e1089` | shared | UIWnd | 窗口内出现 call/jmp/内存访问 | Y |
| 152 | SaleUI | — | `—` | `—` | true_missing | — | 无槽地址 | Y |
| 153 | SaleUI | — | `—` | `—` | true_missing | — | 无槽地址 | Y |
| 154 | SaleUI | — | `0x445e70` | `8b413485c0741b8b4424048b51383bd0` | shared | UIWnd | 窗口内出现 call/jmp/内存访问 | Y |
| 155 | SceneObj | — | `0x445b90` | `8b442404568bf1578b4c24108d7e1089` | shared | UIWnd | 窗口内出现 call/jmp/内存访问 | Y |
| 156 | SceneObj | — | `0x445c10` | `568bf15733ffc7463400000000c74638` | shared | UIWnd | 窗口内出现 call/jmp/内存访问 | Y |
| 157 | SceneObj | — | `0x445d10` | `33c0c20c009090909090909090909090` | empty_stub | UIWnd | xor eax,eax; ret imm16；无非桩定义 | Y |
| 158 | SceneObj | — | `0x445e70` | `8b413485c0741b8b4424048b51383bd0` | shared | UIWnd | 窗口内出现 call/jmp/内存访问 | Y |
| 159 | SceneObj | — | `0x445c60` | `538bd98b433885c0750633c05bc20800` | shared | UIWnd | 窗口内出现 call/jmp/内存访问 | Y |
| 160 | ScreenEffectNode | 9 | `0x5420d8` | `ff256ca25600ff2570a25600ff2574a2` | shared | CScreenModeNode | IAT jmp（FF25） | N |
| 161 | ScreenEffectNode | 8 | `0x5420de` | `ff2570a25600ff2574a25600ff2578a2` | shared | CScreenModeNode | IAT jmp（FF25） | N |
| 162 | ScreenEffectNode | 7 | `0x54210e` | `ff25a4a35600ff25a8a35600ff25aca3` | shared | RenderTargetNode | IAT jmp（FF25） | N |
| 163 | ScreenEffectNode | 5 | `0x54211a` | `ff25aca35600ff2580a45600ff2584a4` | shared | RenderTargetNode | IAT jmp（FF25） | N |
| 164 | ScreenEffectNode | — | `—` | `—` | true_missing | — | 无槽地址 | N |
| 165 | ScreenEffectNode | — | `—` | `—` | true_missing | — | 无槽地址 | N |
| 166 | ScreenEffectNode | 13 | `0x4b7f70` | `c2040090909090909090909090909090` | empty_stub | CEffGroupNode | ret imm16；无非桩定义 | N |
| 167 | ScreenEffectRingNode | — | `—` | `—` | true_missing | — | 无槽地址 | Y |
| 168 | ScreenEffectRingNode | — | `—` | `—` | true_missing | — | 无槽地址 | Y |
| 169 | ScreenEffectRingNode | — | `—` | `—` | true_missing | — | 无槽地址 | Y |
| 170 | ScreenEffectRingNode | — | `—` | `—` | true_missing | — | 无槽地址 | Y |
| 171 | ScreenEffectRingNode | — | `—` | `—` | true_missing | — | 无槽地址 | Y |
| 172 | ScreenEffectRingNode | — | `—` | `—` | true_missing | — | 无槽地址 | Y |
| 173 | SkillUI | — | `—` | `—` | true_missing | — | 无槽地址 | Y |
| 174 | SkillUI | — | `—` | `—` | true_missing | — | 无槽地址 | Y |
| 175 | SkillUI | — | `—` | `—` | true_missing | — | 无槽地址 | Y |
| 176 | SwordUI | — | `—` | `—` | true_missing | — | 无槽地址 | Y |
| 177 | SwordUI | — | `—` | `—` | true_missing | — | 无槽地址 | Y |
| 178 | SwordUI | — | `—` | `—` | true_missing | — | 无槽地址 | Y |
| 179 | TaskBookUI | — | `0x445b90` | `8b442404568bf1578b4c24108d7e1089` | shared | UIWnd | 窗口内出现 call/jmp/内存访问 | Y |
| 180 | TaskBookUI | — | `—` | `—` | true_missing | — | 无槽地址 | Y |
| 181 | TaskBookUI | — | `—` | `—` | true_missing | — | 无槽地址 | Y |
| 182 | TaskBookUI | — | `0x445e70` | `8b413485c0741b8b4424048b51383bd0` | shared | UIWnd | 窗口内出现 call/jmp/内存访问 | Y |
| 183 | TextureLib | — | `—` | `—` | true_missing | — | 无槽地址 | N |
| 184 | UI3DCtrl | — | `0x445b90` | `8b442404568bf1578b4c24108d7e1089` | shared | UIWnd | 窗口内出现 call/jmp/内存访问 | Y |
| 185 | UI3DCtrl | — | `0x445d10` | `33c0c20c009090909090909090909090` | empty_stub | UIWnd | xor eax,eax; ret imm16；无非桩定义 | Y |
| 186 | UI3DCtrl | — | `0x445e70` | `8b413485c0741b8b4424048b51383bd0` | shared | UIWnd | 窗口内出现 call/jmp/内存访问 | Y |
| 187 | UI3DCtrl | — | `0x445c60` | `538bd98b433885c0750633c05bc20800` | shared | UIWnd | 窗口内出现 call/jmp/内存访问 | Y |
| 188 | UI3DModelNode | 9 | `0x5420d8` | `ff256ca25600ff2570a25600ff2574a2` | shared | CScreenModeNode | IAT jmp（FF25） | N |
| 189 | UI3DModelNode | 8 | `0x5420de` | `ff2570a25600ff2574a25600ff2578a2` | shared | CScreenModeNode | IAT jmp（FF25） | N |
| 190 | UI3DModelNode | 7 | `0x54210e` | `ff25a4a35600ff25a8a35600ff25aca3` | shared | RenderTargetNode | IAT jmp（FF25） | N |
| 191 | UI3DModelNode | 5 | `0x54211a` | `ff25aca35600ff2580a45600ff2584a4` | shared | RenderTargetNode | IAT jmp（FF25） | N |
| 192 | UI3DModelNode | — | `—` | `—` | true_missing | — | 无槽地址 | N |
| 193 | UI3DModelNode | — | `—` | `—` | true_missing | — | 无槽地址 | N |
| 194 | UI3DModelNode | 13 | `0x4b7f70` | `c2040090909090909090909090909090` | empty_stub | CEffGroupNode | ret imm16；无非桩定义 | N |
| 195 | UIAnimateCtrlEX | — | `0x445b90` | `8b442404568bf1578b4c24108d7e1089` | shared | UIWnd | 窗口内出现 call/jmp/内存访问 | Y |
| 196 | UIAnimateCtrlEX | — | `0x445c10` | `568bf15733ffc7463400000000c74638` | shared | UIWnd | 窗口内出现 call/jmp/内存访问 | Y |
| 197 | UIAnimateCtrlEX | — | `0x445e70` | `8b413485c0741b8b4424048b51383bd0` | shared | UIWnd | 窗口内出现 call/jmp/内存访问 | Y |
| 198 | UIButton | — | `0x445d10` | `33c0c20c009090909090909090909090` | empty_stub | UIWnd | xor eax,eax; ret imm16；无非桩定义 | Y |
| 199 | UIButton | — | `0x445e70` | `8b413485c0741b8b4424048b51383bd0` | shared | UIWnd | 窗口内出现 call/jmp/内存访问 | Y |
| 200 | UICoverFrm | — | `0x445b90` | `8b442404568bf1578b4c24108d7e1089` | shared | UIWnd | 窗口内出现 call/jmp/内存访问 | Y |
| 201 | UICoverFrm | — | `—` | `—` | true_missing | — | 无槽地址 | Y |
| 202 | UICoverFrm | — | `0x445e70` | `8b413485c0741b8b4424048b51383bd0` | shared | UIWnd | 窗口内出现 call/jmp/内存访问 | Y |
| 203 | UIEmote | 7 | `0x445b90` | `8b442404568bf1578b4c24108d7e1089` | shared | UIWnd | 窗口内出现 call/jmp/内存访问 | N |
| 204 | UIEmote | — | `—` | `—` | true_missing | — | 无槽地址 | Y |
| 205 | UIEmote | 6 | `0x445c10` | `568bf15733ffc7463400000000c74638` | shared | UIWnd | 窗口内出现 call/jmp/内存访问 | N |
| 206 | UIEmote | 9 | `0x445d10` | `33c0c20c009090909090909090909090` | empty_stub | UIWnd | xor eax,eax; ret imm16；无非桩定义 | N |
| 207 | UIEmote | 3 | `0x445e70` | `8b413485c0741b8b4424048b51383bd0` | shared | UIWnd | 窗口内出现 call/jmp/内存访问 | N |
| 208 | UIEmote | — | `—` | `—` | true_missing | — | 无槽地址 | Y |
| 209 | UIFrameContainer | — | `0x445b90` | `8b442404568bf1578b4c24108d7e1089` | shared | UIWnd | 窗口内出现 call/jmp/内存访问 | Y |
| 210 | UIFrameContainer | — | `—` | `—` | true_missing | — | 无槽地址 | Y |
| 211 | UIFrameContainer | — | `0x445d10` | `33c0c20c009090909090909090909090` | empty_stub | UIWnd | xor eax,eax; ret imm16；无非桩定义 | Y |
| 212 | UIFrameContainer | — | `0x445e70` | `8b413485c0741b8b4424048b51383bd0` | shared | UIWnd | 窗口内出现 call/jmp/内存访问 | Y |
| 213 | UIFrameWnd | — | `0x445b90` | `8b442404568bf1578b4c24108d7e1089` | shared | UIWnd | 窗口内出现 call/jmp/内存访问 | Y |
| 214 | UIFrameWnd | — | `0x445c10` | `568bf15733ffc7463400000000c74638` | shared | UIWnd | 窗口内出现 call/jmp/内存访问 | Y |
| 215 | UIFrameWnd | — | `0x445d10` | `33c0c20c009090909090909090909090` | empty_stub | UIWnd | xor eax,eax; ret imm16；无非桩定义 | Y |
| 216 | UIFrameWnd | — | `0x445e70` | `8b413485c0741b8b4424048b51383bd0` | shared | UIWnd | 窗口内出现 call/jmp/内存访问 | Y |
| 217 | UILoadingFrm | — | `0x445b90` | `8b442404568bf1578b4c24108d7e1089` | shared | UIWnd | 窗口内出现 call/jmp/内存访问 | Y |
| 218 | UILoadingFrm | — | `—` | `—` | true_missing | — | 无槽地址 | Y |
| 219 | UILoadingFrm | — | `—` | `—` | true_missing | — | 无槽地址 | Y |
| 220 | UILoadingFrm | — | `0x445e70` | `8b413485c0741b8b4424048b51383bd0` | shared | UIWnd | 窗口内出现 call/jmp/内存访问 | Y |
| 221 | UIMap | — | `0x445e70` | `8b413485c0741b8b4424048b51383bd0` | shared | UIWnd | 窗口内出现 call/jmp/内存访问 | Y |
| 222 | UIProgressBar | — | `0x445b90` | `8b442404568bf1578b4c24108d7e1089` | shared | UIWnd | 窗口内出现 call/jmp/内存访问 | Y |
| 223 | UIProgressBar | — | `0x445d10` | `33c0c20c009090909090909090909090` | empty_stub | UIWnd | xor eax,eax; ret imm16；无非桩定义 | Y |
| 224 | UIProgressBar | — | `0x445e70` | `8b413485c0741b8b4424048b51383bd0` | shared | UIWnd | 窗口内出现 call/jmp/内存访问 | Y |
| 225 | UIPushButton | — | `0x445b90` | `8b442404568bf1578b4c24108d7e1089` | shared | UIWnd | 窗口内出现 call/jmp/内存访问 | Y |
| 226 | UIPushButton | — | `0x445d10` | `33c0c20c009090909090909090909090` | empty_stub | UIWnd | xor eax,eax; ret imm16；无非桩定义 | Y |
| 227 | UIPushButton | — | `0x445e70` | `8b413485c0741b8b4424048b51383bd0` | shared | UIWnd | 窗口内出现 call/jmp/内存访问 | Y |
| 228 | UIRoleDialog | — | `0x445b90` | `8b442404568bf1578b4c24108d7e1089` | shared | UIWnd | 窗口内出现 call/jmp/内存访问 | Y |
| 229 | UIRoleDialog | — | `0x445e70` | `8b413485c0741b8b4424048b51383bd0` | shared | UIWnd | 窗口内出现 call/jmp/内存访问 | Y |
| 230 | UIRoleSelectDialog | — | `0x445b90` | `8b442404568bf1578b4c24108d7e1089` | shared | UIWnd | 窗口内出现 call/jmp/内存访问 | Y |
| 231 | UIRoleSelectDialog | — | `—` | `—` | true_missing | — | 无槽地址 | Y |
| 232 | UIRoleSelectDialog | — | `0x445e70` | `8b413485c0741b8b4424048b51383bd0` | shared | UIWnd | 窗口内出现 call/jmp/内存访问 | Y |
| 233 | UISceneFrm | — | `0x445b90` | `8b442404568bf1578b4c24108d7e1089` | shared | UIWnd | 窗口内出现 call/jmp/内存访问 | Y |
| 234 | UISceneFrm | — | `0x445e70` | `8b413485c0741b8b4424048b51383bd0` | shared | UIWnd | 窗口内出现 call/jmp/内存访问 | Y |
| 235 | UISceneMap | — | `0x445b90` | `8b442404568bf1578b4c24108d7e1089` | shared | UIWnd | 窗口内出现 call/jmp/内存访问 | Y |
| 236 | UISceneMap | — | `0x445d10` | `33c0c20c009090909090909090909090` | empty_stub | UIWnd | xor eax,eax; ret imm16；无非桩定义 | Y |
| 237 | UISceneMap | — | `0x445e70` | `8b413485c0741b8b4424048b51383bd0` | shared | UIWnd | 窗口内出现 call/jmp/内存访问 | Y |
| 238 | UIScenePanel | — | `0x445b90` | `8b442404568bf1578b4c24108d7e1089` | shared | UIWnd | 窗口内出现 call/jmp/内存访问 | Y |
| 239 | UIScenePanel | — | `0x445e70` | `8b413485c0741b8b4424048b51383bd0` | shared | UIWnd | 窗口内出现 call/jmp/内存访问 | Y |
| 240 | UITextArea | — | `0x445b90` | `8b442404568bf1578b4c24108d7e1089` | shared | UIWnd | 窗口内出现 call/jmp/内存访问 | Y |
| 241 | UITextArea | — | `0x445d10` | `33c0c20c009090909090909090909090` | empty_stub | UIWnd | xor eax,eax; ret imm16；无非桩定义 | Y |
| 242 | UITitle_ArcSave | — | `0x445b90` | `8b442404568bf1578b4c24108d7e1089` | shared | UIWnd | 窗口内出现 call/jmp/内存访问 | Y |
| 243 | UITitle_ArcSave | — | `0x445e70` | `8b413485c0741b8b4424048b51383bd0` | shared | UIWnd | 窗口内出现 call/jmp/内存访问 | Y |
| 244 | UITitle_BBTY | — | `0x445b90` | `8b442404568bf1578b4c24108d7e1089` | shared | UIWnd | 窗口内出现 call/jmp/内存访问 | Y |
| 245 | UITitle_BBTY | — | `0x445c10` | `568bf15733ffc7463400000000c74638` | shared | UIWnd | 窗口内出现 call/jmp/内存访问 | Y |
| 246 | UITitle_BBTY | — | `0x445cd0` | `56578bf98b473885c074238b472833f6` | shared | UIWnd | 窗口内出现 call/jmp/内存访问 | Y |
| 247 | UITitle_BBTY | — | `0x445e70` | `8b413485c0741b8b4424048b51383bd0` | shared | UIWnd | 窗口内出现 call/jmp/内存访问 | Y |
| 248 | UITitle_JDHY | — | `0x445b90` | `8b442404568bf1578b4c24108d7e1089` | shared | UIWnd | 窗口内出现 call/jmp/内存访问 | Y |
| 249 | UITitle_JDHY | — | `—` | `—` | true_missing | — | 无槽地址 | Y |
| 250 | UITitle_JDHY | — | `0x445e70` | `8b413485c0741b8b4424048b51383bd0` | shared | UIWnd | 窗口内出现 call/jmp/内存访问 | Y |
| 251 | UITitle_YXXX | — | `—` | `—` | true_missing | — | 无槽地址 | Y |
| 252 | UITitle_YXXX | — | `—` | `—` | true_missing | — | 无槽地址 | Y |
| 253 | UITitle_YXXX | — | `0x445e70` | `8b413485c0741b8b4424048b51383bd0` | shared | UIWnd | 窗口内出现 call/jmp/内存访问 | Y |
| 254 | WeatherEffectNode | — | `—` | `—` | true_missing | — | 无槽地址 | Y |
| 255 | WeatherEffectNode | — | `—` | `—` | true_missing | — | 无槽地址 | Y |
| 256 | WeatherEffectNode | — | `—` | `—` | true_missing | — | 无槽地址 | Y |
| 257 | WeatherEffectNode | — | `—` | `—` | true_missing | — | 无槽地址 | Y |
| 258 | WeatherEffectNode | — | `—` | `—` | true_missing | — | 无槽地址 | Y |
| 259 | WeatherEffectNode | — | `—` | `—` | true_missing | — | 无槽地址 | Y |
| 260 | WeatherEffectNode | — | `—` | `—` | true_missing | — | 无槽地址 | Y |
| 261 | WeatherEffectNode | — | `—` | `—` | true_missing | — | 无槽地址 | Y |
| 262 | WeatherEffectNode | — | `—` | `—` | true_missing | — | 无槽地址 | Y |
| 263 | WeatherEffectNode | — | `—` | `—` | true_missing | — | 无槽地址 | Y |
| 264 | WeatherEffectNode | — | `—` | `—` | true_missing | — | 无槽地址 | Y |
| 265 | WeatherEffectNode | — | `—` | `—` | true_missing | — | 无槽地址 | Y |
| 266 | WeatherEffectNode | — | `—` | `—` | true_missing | — | 无槽地址 | Y |
| 267 | WeatherEffectNode | — | `—` | `—` | true_missing | — | 无槽地址 | Y |
| 268 | WeatherEffectNode | — | `—` | `—` | true_missing | — | 无槽地址 | Y |
| 269 | WeatherEffectNode | — | `—` | `—` | true_missing | — | 无槽地址 | Y |
| 270 | WeatherEffectNode | — | `—` | `—` | true_missing | — | 无槽地址 | Y |
| 271 | gbBinkVideo | 4 | `0x445b90` | `8b442404568bf1578b4c24108d7e1089` | shared | UIWnd | 窗口内出现 call/jmp/内存访问 | N |
| 272 | gbBinkVideo | — | `—` | `—` | true_missing | — | 无槽地址 | Y |
| 273 | gbBinkVideo | — | `—` | `—` | true_missing | — | 无槽地址 | Y |
| 274 | gbBinkVideo | 0 | `0x445e70` | `8b413485c0741b8b4424048b51383bd0` | shared | UIWnd | 窗口内出现 call/jmp/内存访问 | N |
| 275 | scScriptInstance | 4 | `0x445b90` | `8b442404568bf1578b4c24108d7e1089` | shared | UIWnd | 窗口内出现 call/jmp/内存访问 | N |
| 276 | scScriptInstance | 3 | `0x445c10` | `568bf15733ffc7463400000000c74638` | shared | UIWnd | 窗口内出现 call/jmp/内存访问 | N |
| 277 | scScriptInstance | 6 | `0x445d10` | `33c0c20c009090909090909090909090` | empty_stub | UIWnd | xor eax,eax; ret imm16；无非桩定义 | N |
| 278 | scScriptInstance | 1 | `0x445cd0` | `56578bf98b473885c074238b472833f6` | shared | UIWnd | 窗口内出现 call/jmp/内存访问 | N |
| 279 | scScriptInstance | 0 | `0x445e70` | `8b413485c0741b8b4424048b51383bd0` | shared | UIWnd | 窗口内出现 call/jmp/内存访问 | N |
| 280 | scScriptInstance | — | `—` | `—` | true_missing | — | 无槽地址 | Y |
