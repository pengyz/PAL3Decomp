# #767 `collect.py` 跳过 `sub_` 体是否导致 140 条未解析：两态验证

## 0. 结论

**C：不做（不默认开）**。`PAL3_EMIT_SUB_FUNCS=1` 保留为实验开关（默认关），不进入默认生成路径。

- ON 态比 OFF **全面更差**：`S2 230/231`、`unresolved 293→422`、`matched 3489/3861 → 3488/3677`。
- 人口上限本来只有 40 条（140 条 `?sub_` 里 40 条有非空 decomp 体），ON 只消掉 15 条却新增 145 条 ⇒ net +130，级联来自被消掉的 15 条体的调用。
- 结构性否证：命名铁律禁止 `sub_` 入源码（#722 已按此只做 `nullsub` 清理；`sub_` 定义即便发射也是临时实验名）。实测 `check` 在 ON 态报 `0 new errors, 8 warnings — PASS`（N12 未拦到这些自由函数），所以「N12 会拦」不能作为实测理由；真正的否证是命名政策 + 收益为负。
- 97 条「无 decomp 文件」是另一个问题（被引用却没进导出面），不在本卡，lead 另开卡。

**实验前后必须**备份并还原：`data/status/s4_baseline.json`、`data/status/s4_diff_detail.json`（ON 跑 `match` 会写坏它们）。本次 ON 快照为 `554 / 3488 / 2700`（mtime 03:05:53），已在本轮 OFF `match` 后回写为 `554 / 3489 / 2701`（symbols 3861 / matched 3489）。

## 1. 人口（`data/status/link_census.json` 292 条）

| 维度 | 数量 | 说明 |
|---|---|---|
| `?sub_` 未解析 | **140** | 符号 `?sub_XXXXXX@@...` |
| 有 `asm/pal3/decomp/*.json` | 43 | 3 条 `decompiled_c` 为空 |
| 有非空 `decompiled_c` 体 | **40** | ON 态最多能消 40 条的上限来源 |
| 无 decomp 文件 | 97 | 不在导出面（lead 另卡） |
| 零参 `YAHZZ` 型 | 100 | 其余带参 cdecl（`YAHH`/`YAHPAX`/`YAXPAX`…） |

明细：`data/status/sub_emit_population.json`（140 行，字段 symbol/va/cc/decomp/body/signature）。

## 2. 开关与两态读数

- 开关：`pipeline/gen/stages/collect.py` 的 `if name.startswith('sub_'):` 分支；`PAL3_EMIT_SUB_FUNCS=1` 时把该条按 decomp 体 append 到 `free_funcs`（不是声明），并打 `[#767] sub_ emit: N`；默认关时逐字旧行为。
- OFF = 当前 HEAD 行为（`/tmp/cg767off.log`、`/tmp/lp767off.log`、`/tmp/check767off.log`、`/tmp/match767off.log`）：

| 指标 | OFF（还原态） | ON（`/tmp/cg767on.log`、`/tmp/lp767on.log`、`/tmp/match767on.log`） |
|---|---|---|
| S2 | **231/231** | 230/231（−1） |
| units_linked | 231 | 230 |
| unresolved | **293** | **422**（+129） |
| L1 | 554 | 554 |
| matched/population | 3489/3861 | 3488/3677（population 缩 184） |
| check 尾行 | `0 new errors, 8 warnings — PASS` | 同 PASS |

## 3. 归因（差集）

- 对 HEAD 的 292 条：ON **消掉 15 条**（`?sub_420730`/`4B9E50`/`41FA90`/`4CD3A0`/`4C5FA0`/`53D460`/`4206F0`/`4CCDA0`/`495CA0`/`53DAD0`/`420200`…，全为 `YAHZZ` 零参；另有 `?dword_A01B08`/`?unk_A00320`/`__imp__RegQueryValueExA` 是树差异）。
- ON **新增 145 条**：`?ArraySort@@YGHHHHH@Z`、`?AddNPCToPartySlot@@YAPAHHH@Z`、`?GetTableEntry@@YAHH@Z`、`?CombatEnter@@YAPAVgbGfxManager@@XZ`、`?PtrVec_InsertN_0@@YAPADPAXIPBX@Z`…
- 结论：40 条体里有大量**对其它未发射函数的调用**；发射它们只是把这些调用从「未引用」变成「未解析」，net 恶化 ⇒ 不是「跳过导致 140 条」的单因果，140 条里 97 条根本无体、40 条体自身带级联。

## 4. A/B/C 判定

- **A 值得默认开**：否（收益 −129 条新增、S2 −1）。
- **B 仅 `--strict` 实验**：否（实验已证负收益，留开关供复现即可）。
- **C 不做**：是。开关默认关、代码路径分支化；清理 `sub_` 符号的正确方向是「补导出面（97 条无 decomp）」与「自由函数名归一/正名」，不是发射 `sub_` 体。

## 5. 复跑

```bash
# OFF（默认）
python3 pipeline/cli.py codegen all && python3 pipeline/link_probe.py && python3 pipeline/cli.py check --no-write
# ON（实验，需先备份 s4_baseline.json / s4_diff_detail.json）
PAL3_EMIT_SUB_FUNCS=1 python3 pipeline/cli.py codegen all
```

## 6. 未覆盖 / 桩策略

- ON 态复跑（`/tmp/cg767on2.log`、`/tmp/probe767on2.log`）仍是 `S2 230/231 | own-fail 1`；`probe s2` 只给计数、其报告正文列的是错误码净增减（C2440 −122 / C2664 −54 / C2109 −23 …），**未打印失败单元名单**；随后 OFF 重建（`/tmp/cg767off2.log`）把 `probe_census` 覆盖，故本轮拿不到该单元名。
- **桩数 = 0**：当前实现没有「按签名发桩」逻辑；体发射失败按整单元红处理。若后续要做桩，需要从 mangled 符号解析参数并生成原型，本卡按 C 结论不投入。
- 40 条体里哪些会红：只能确认 ON 整树 `own-fail 1`，逐单元未采（C 已定）。
- 97 条无 decomp：归 lead 另卡。

## 7. 附录：140 条 `?sub_` 人口全表

| # | symbol | cc | decomp | body |
|---|---|---|---|---|
| 1 | `?sub_445E50@@YAHH@Z` | YAHH | 有 | 有 |
| 2 | `?sub_445FE0@@YAPAXPAX@Z` | YAPAXPAX | 有 | 有 |
| 3 | `?sub_43DFC0@@YAPAVUIListBox@@PAV1@@Z` | YAPAVUIL | 有 | 有 |
| 4 | `?sub_43FEC0@@YAHPAX@Z` | YAHPAX | 有 | 有 |
| 5 | `?sub_43E120@@YAXPAVUIListBox@@@Z` | YAXPAVUIL | 有 | 有 |
| 6 | `?sub_445DB0@@YAHPAX@Z` | YAHPAX | 有 | 有 |
| 7 | `?sub_4A9870@@YAHPAVUIListBox@@@Z` | YAHPAVUIL | 有 | 有 |
| 8 | `?sub_5044C0@@YAHPAVCCCTData@@H@Z` | YAHPAVCCCTD | 有 | 有 |
| 9 | `?sub_4CE5C0@@YAHZZ` | YAHZZ | - | - |
| 10 | `?sub_51A400@@YAHZZ` | YAHZZ | - | - |
| 11 | `?sub_51B6E0@@YAHZZ` | YAHZZ | - | - |
| 12 | `?sub_51D4A0@@YADPAPAH@Z` | YADPAPAH | 有 | 有 |
| 13 | `?sub_511630@@YAHZZ` | YAHZZ | - | - |
| 14 | `?sub_4D4EA0@@YAHZZ` | YAHZZ | - | - |
| 15 | `?sub_519BB0@@YAXPAX@Z` | YAXPAX | 有 | 有 |
| 16 | `?sub_4B70B0@@YAHZZ` | YAHZZ | - | - |
| 17 | `?sub_4B6CA0@@YAXPAVRenderTarget3@@PAPAX@Z` | YAXPAVR | 有 | 有 |
| 18 | `?sub_5061A0@@YAXPAVCCCTData@@@Z` | YAXPAVCCCTD | 有 | 有 |
| 19 | `?sub_506260@@YAPADPAVCCCTData@@H@Z` | YAPADPAVCCCTD | 有 | 有 |
| 20 | `?sub_508370@@YAXPAVCCBCamControl@@@Z` | YAXPAVCCBC | 有 | 有 |
| 21 | `?sub_508660@@YAPAHPAVCCBCamControl@@@Z` | YAPAHPAVCCBC | 有 | 有 |
| 22 | `?sub_43B3E0@@YAXPAVUIScenePanel@@@Z` | YAXPAVUIS | 有 | 有 |
| 23 | `?sub_51D6E0@@YAHXZ` | YAHXZ | 有 | 有 |
| 24 | `?sub_4F8480@@YAHPAVCCBRoleState@@@Z` | YAHPAVCCBR | 有 | 有 |
| 25 | `?sub_4F7910@@YAPAXPAVCCBRoleState@@@Z` | YAPAXPAVCCBR | 有 | 有 |
| 26 | `?sub_4EFD70@@YA_NPAVCCBRoleState@@HH@Z` | YA | 有 | 有 |
| 27 | `?sub_508460@@YAHZZ` | YAHZZ | - | - |
| 28 | `?sub_5057B0@@YAHZZ` | YAHZZ | - | - |
| 29 | `?sub_4E7D70@@YAJPAVCCCTData@@@Z` | YAJPAVCCCTD | 有 | 有 |
| 30 | `?sub_4CEA40@@YAHZZ` | YAHZZ | - | - |
| 31 | `?sub_4CE2A0@@YAXPAVCEffMgr@@@Z` | YAXPAVCE | 有 | 有 |
| 32 | `?sub_4CE970@@YAHZZ` | YAHZZ | - | - |
| 33 | `?sub_4CE8A0@@YAHZZ` | YAHZZ | - | - |
| 34 | `?sub_4CE7F0@@YAHZZ` | YAHZZ | - | - |
| 35 | `?sub_5084C0@@YA_NPAVCCBCamControl@@@Z` | YA | 有 | 有 |
| 36 | `?sub_5083B0@@YAHPAVCCBCamControl@@H@Z` | YAHPAVCCBC | 有 | 有 |
| 37 | `?sub_511E20@@YAHZZ` | YAHZZ | - | - |
| 38 | `?sub_4C5980@@YAHZZ` | YAHZZ | - | - |
| 39 | `?sub_5163D0@@YAHZZ` | YAHZZ | - | - |
| 40 | `?sub_51D5C0@@YAHZZ` | YAHZZ | - | - |
| 41 | `?sub_4EC830@@YADPAVCCBRoleState@@@Z` | YADPAVCCBR | 有 | 有 |
| 42 | `?sub_4FD290@@YAHPAPAVCEffectSystem@@H@Z` | YAHPAPAVCE | 有 | 有 |
| 43 | `?sub_515C90@@YAHZZ` | YAHZZ | - | - |
| 44 | `?sub_516170@@YAHZZ` | YAHZZ | - | - |
| 45 | `?sub_519180@@YAHZZ` | YAHZZ | - | - |
| 46 | `?sub_4C55F0@@YAHZZ` | YAHZZ | - | - |
| 47 | `?sub_4CAD10@@YAHZZ` | YAHZZ | - | - |
| 48 | `?sub_4CB0C0@@YAHZZ` | YAHZZ | - | - |
| 49 | `?sub_4CB000@@YAHZZ` | YAHZZ | - | - |
| 50 | `?sub_4CAC70@@YAHZZ` | YAHZZ | - | - |
| 51 | `?sub_4CABE0@@YAHZZ` | YAHZZ | - | - |
| 52 | `?sub_4CAB30@@YAHZZ` | YAHZZ | - | - |
| 53 | `?sub_4CB130@@YAHZZ` | YAHZZ | - | - |
| 54 | `?sub_4CCD10@@YAHZZ` | YAHZZ | - | - |
| 55 | `?sub_4CCC60@@YAHZZ` | YAHZZ | - | - |
| 56 | `?sub_4CD500@@YAHZZ` | YAHZZ | - | - |
| 57 | `?sub_4CD3D0@@YAHZZ` | YAHZZ | - | - |
| 58 | `?sub_4CD340@@YAHZZ` | YAHZZ | - | - |
| 59 | `?sub_4D5A00@@YAHZZ` | YAHZZ | - | - |
| 60 | `?sub_4D1FD0@@YAHZZ` | YAHZZ | - | - |
| 61 | `?sub_4D3010@@YAHZZ` | YAHZZ | - | - |
| 62 | `?sub_4D36C0@@YAHZZ` | YAHZZ | - | - |
| 63 | `?sub_4D35E0@@YAHZZ` | YAHZZ | - | - |
| 64 | `?sub_4D48B0@@YAHZZ` | YAHZZ | - | - |
| 65 | `?sub_4D4AB0@@YAHZZ` | YAHZZ | - | - |
| 66 | `?sub_4C5910@@YAHZZ` | YAHZZ | - | - |
| 67 | `?sub_4C5940@@YAHZZ` | YAHZZ | - | - |
| 68 | `?sub_4C5DE0@@YAHZZ` | YAHZZ | - | - |
| 69 | `?sub_4C60E0@@YAHZZ` | YAHZZ | - | - |
| 70 | `?sub_4C5D00@@YAHZZ` | YAHZZ | - | - |
| 71 | `?sub_4C9320@@YAHZZ` | YAHZZ | - | - |
| 72 | `?sub_4C90C0@@YAHZZ` | YAHZZ | - | - |
| 73 | `?sub_404380@@YAHZZ` | YAHZZ | - | - |
| 74 | `?sub_404350@@YAHZZ` | YAHZZ | - | - |
| 75 | `?sub_44F4C0@@YAHZZ` | YAHZZ | - | - |
| 76 | `?sub_4C5CD0@@YAHZZ` | YAHZZ | - | - |
| 77 | `?sub_53D1D0@@YAHZZ` | YAHZZ | - | - |
| 78 | `?sub_4CE030@@YAHZZ` | YAHZZ | - | - |
| 79 | `?sub_44A2E0@@YAXPAVCCBRoleState@@@Z` | YAXPAVCCBR | 有 | 有 |
| 80 | `?sub_44A3D0@@YAHPAVCCBRoleState@@@Z` | YAHPAVCCBR | 有 | 有 |
| 81 | `?sub_4B70C0@@YAHZZ` | YAHZZ | - | - |
| 82 | `?sub_4B7220@@YAHZZ` | YAHZZ | - | - |
| 83 | `?sub_494880@@YAHZZ` | YAHZZ | - | - |
| 84 | `?sub_4947E0@@YAHZZ` | YAHZZ | - | - |
| 85 | `?sub_4BACA0@@YAHZZ` | YAHZZ | - | - |
| 86 | `?sub_4BA3D0@@YAHZZ` | YAHZZ | - | - |
| 87 | `?sub_4BA270@@YAHZZ` | YAHZZ | - | - |
| 88 | `?sub_4BA150@@YAHZZ` | YAHZZ | - | - |
| 89 | `?sub_4BA770@@YAHZZ` | YAHZZ | - | - |
| 90 | `?sub_434760@@YAHZZ` | YAHZZ | - | - |
| 91 | `?sub_4A4820@@YAXPAX@Z` | YAXPAX | 有 | 有 |
| 92 | `?sub_420250@@YAHZZ` | YAHZZ | - | - |
| 93 | `?sub_4A6730@@YAPAVCCCTData@@PAV1@@Z` | YAPAVCCCTD | 有 | 有 |
| 94 | `?sub_4A67B0@@YAXPAVCCCTData@@@Z` | YAXPAVCCCTD | 有 | 有 |
| 95 | `?sub_4B7AF0@@YAHZZ` | YAHZZ | - | - |
| 96 | `?sub_523DC0@@YAHZZ` | YAHZZ | - | - |
| 97 | `?sub_523E10@@YAHZZ` | YAHZZ | - | - |
| 98 | `?sub_523D70@@YAHZZ` | YAHZZ | - | - |
| 99 | `?sub_523D20@@YAHZZ` | YAHZZ | - | - |
| 100 | `?sub_523CD0@@YAHZZ` | YAHZZ | - | - |
| 101 | `?sub_454830@@YAHH@Z` | YAHH | 有 | 有 |
| 102 | `?sub_456C20@@YAHPAVUIListBox@@H@Z` | YAHPAVUIL | 有 | 有 |
| 103 | `?sub_4B8570@@YAHZZ` | YAHZZ | - | - |
| 104 | `?sub_4B8290@@YAHZZ` | YAHZZ | - | - |
| 105 | `?sub_4B8300@@YAHZZ` | YAHZZ | - | - |
| 106 | `?sub_5427A5@@YAHZZ` | YAHZZ | - | - |
| 107 | `?sub_543C42@@YAHZZ` | YAHZZ | - | - |
| 108 | `?sub_53F570@@YAHZZ` | YAHZZ | - | - |
| 109 | `?sub_407790@@YAHZZ` | YAHZZ | - | - |
| 110 | `?sub_4B7020@@YAHZZ` | YAHZZ | - | - |
| 111 | `?sub_401070@@YAHZZ` | YAHZZ | - | - |
| 112 | `?sub_4080F0@@YAHZZ` | YAHZZ | - | - |
| 113 | `?sub_408010@@YAHZZ` | YAHZZ | - | - |
| 114 | `?sub_407EC0@@YAHZZ` | YAHZZ | - | - |
| 115 | `?sub_420380@@YAHZZ` | YAHZZ | - | - |
| 116 | `?sub_4202A0@@YAHPAVRoleSystem@@@Z` | YAHPAVR | 有 | 有 |
| 117 | `?sub_4202F0@@YAHPAVRoleSystem@@@Z` | YAHPAVR | 有 | 有 |
| 118 | `?sub_4204B0@@YAHZZ` | YAHZZ | - | - |
| 119 | `?sub_41F8C0@@YAHZZ` | YAHZZ | - | - |
| 120 | `?sub_426EB0@@YAHZZ` | YAHZZ | - | - |
| 121 | `?sub_4533F0@@YAHPAVCCCTData@@H@Z` | YAHPAVCCCTD | 有 | 有 |
| 122 | `?sub_53D2F0@@YAHZZ` | YAHZZ | - | - |
| 123 | `?sub_4341E0@@YAXPAVPtrArray@@@Z` | YAXPAVP | 有 | 有 |
| 124 | `?sub_4AB6B0@@YAHPAVEquipUI@@H@Z` | YAHPAVE | 有 | 有 |
| 125 | `?sub_46F390@@YAHPAVCCBRoleState@@E@Z` | YAHPAVCCBR | 有 | 有 |
| 126 | `?sub_484D20@@YAHPAVEquipUI@@@Z` | YAHPAVE | 有 | 有 |
| 127 | `?sub_429A90@@YAHZZ` | YAHZZ | - | - |
| 128 | `?sub_541470@@YAHZZ` | YAHZZ | - | - |
| 129 | `?sub_4019F0@@YAHZZ` | YAHZZ | - | - |
| 130 | `?sub_53D460@@YAHZZ` | YAHZZ | - | - |
| 131 | `?sub_53DAD0@@YAHZZ` | YAHZZ | - | - |
| 132 | `?sub_4206F0@@YAHZZ` | YAHZZ | - | - |
| 133 | `?sub_41FA90@@YAHZZ` | YAHZZ | - | - |
| 134 | `?sub_420730@@YAHZZ` | YAHZZ | - | - |
| 135 | `?sub_420200@@YAHZZ` | YAHZZ | - | - |
| 136 | `?sub_495CA0@@YAHZZ` | YAHZZ | - | - |
| 137 | `?sub_4B9E50@@YAHZZ` | YAHZZ | - | - |
| 138 | `?sub_4C5FA0@@YAHZZ` | YAHZZ | - | - |
| 139 | `?sub_4CD3A0@@YAHZZ` | YAHZZ | - | - |
| 140 | `?sub_4CCDA0@@YAHZZ` | YAHZZ | - | - |
