# 命名批次2（21–40）落地：零条目可落地（#147）

- 日期：2026-12-01；任务：#147；执行包：`docs/audit/2026-12-01-naming-batch2-packets.md`（#143，sha256 `b6e7f390da3bf3d8aa691d52bcbd752b90338227f3c1e86d26efa5a50ab8455e`，20 条，16,678 B/26,380 B 文件，276 行）。
- 结论：**本批可进批次条目 = 0，无可落地 diff**；本卡据实交「零落地报告」，不编造命名、不凑 20 条。

## §1 批前状态

```
$ git status --porcelain data/annotations/structs
 M data/annotations/structs/UIButton.json        # #123 已验收、待 Project owner 提交
$ ps -ef | grep -E "cli.py|compare_pal3|probe_compile|codegen|apply_export" | grep -v grep
（无输出）
```

本批涉及文件按 #143 条目分属 RoleStatePanel / UITitle_ArcSave / CCBRoleState / PropUI / CCBUICtrl / CCBUIPanel / ScriptVM / SkillUI / UI3DModelNode；由于无一条可落地，**未修改任何文件**，因此不产生 sha 变化。

## §2 #143 的判定（原文摘录）

- `§0 摘要`：「共 **20** 条；可进批次 **0**、需补探针 **17**、不进批次 **3**（合计 20）」「可进批次为 0 的含义：没有一条已同时具备「类型 + 语义 + 对象来源」的 A 级证据」。
- `§4 可行性统计`：可进批次 0 / 需补探针 17 / 不进批次 3。
- `§7 边界`：「本卡不产出可执行批次（可进批次 0），落地需另开卡先补探针」。

## §3 逐项落地判定（按 #143 三分）

| 决定 | 条数 | 条目 | 落地 |
|---|---|---|---|
| 可进批次 | 0 | 无 | 无 diff |
| 需补探针 | 17 | RoleStatePanel ×7（0x1120/0x25b94/0x25c2c/0x25cc4/0x25d5c/0x2aa60/0x2afdc）、UITitle_ArcSave ×3（0x80/0x118/0x378）、CCBRoleState 0x60、CCBUICtrl ×2（0x4c/0x48）、CCBUIPanel 0x48b8、ScriptVM 0x20、SkillUI 0x1837c、UI3DModelNode 0x68 | 不落地（缺语义/对象来源/宽度边界之一） |
| 不进批次 | 3 | PropUI 0x260、PropUI 0x2d0（类内访问 0）、ScriptVM 0x358（仅 other_class_only） | 不落地 |

17 条共同形态：`own_class_function_hit≥2` 成立，但缺「该偏移承载什么语义」或「对象来源（构造/分配点）」的 A 级证据；按项目「伪语义命名禁令」与 `m_unk_<hex>` 诚实命名规则，强行命名会引入不可核语义。

## §3.1 第二轮复核（2026-11-30 02:30）：类型已落地，语义无绑定

直接读注解，本批 17 条里类型可判的那些**已经是正确类型**，缺的只有语义：

| 类 | 偏移 | 现名 | 现类型 |
|---|---|---|---|
| RoleStatePanel | 0x1120 / 0x25b94 / 0x25c2c / 0x25cc4 / 0x25d5c / 0x2aa60 / 0x2afdc | m_unk_* | UIFrameContainer |
| UITitle_ArcSave | 0x80 / 0x118 | m_unk_* | UIFrameContainer |
| UITitle_ArcSave | 0x378 | m_unk_0x378 | unsigned char[1032]（1032 不是 0x98=152 的整数倍，存疑但不属本批可判） |
| UI3DModelNode | 0x68 | m_nTodo_068 | int[16] |

指令面（RoleStatePanel 四个连续容器，`data/status/_disasm_cache.txt:204500-204548`、`:204792-204805`）：

```
4a1ffa lea ecx,[esi+0x25b94] ; mov BYTE [esp+0x14],0x14 ; call 0x4422e0  (UIFrameContainer ctor)
4a200a lea ecx,[esi+0x25c2c] ; mov BYTE [esp+0x14],0x15 ; call 0x4422e0
4a201a lea ecx,[esi+0x25cc4] ; mov BYTE [esp+0x14],0x16 ; call 0x4422e0
4a202a lea ecx,[esi+0x25d5c] ; mov BYTE [esp+0x14],0x17 ; call 0x4422e0
4a2507..4a2537  析构逆序 call 0x442390，标记 0x17->0x14
```

`0x25b94` 全库仅 3 条指令（`0x48496b` 写、`0x4a1ffa` 构造、`0x4a2537` 析构），构造点附近只有 `push 0x4b4690` / `push 0x4b47e0` 这两条模板字符串，且只服务于构造在它们前面的两个容器；这 7 个成员没有自己的模板/字符串绑定。

⇒ 复核结论与 §3 相同：**无可落地 diff**（类型已对、语义缺绑定）。硬命名会违反 `m_unk_<hex>` 与伪语义禁令。

## §4 门禁为何不适用

- diff 为空 ⇒ check/probe/match 的读数只反映当前生成树状态，不反映本批影响，不能作为「本批是否劣化」的证据。
- 当前树状态**本批之前已劣化**（#144 的 `codegen headers` 重生成后枚举成员类型未 include，`probe all` 159/229 ok，基线 165；`match` 187、population 1158/1271）。这一状态不是本批造成，也不应由本批修复（修复需 codegen 卡）。
- 为证明「未写入」，仍跑了只读 `python3 pipeline/check_annotations.py`：`0 new errors + 34 frozen(advisory), 111 warnings — PASS`（与批前一致，因为注解零改动）。

## §5 跨批一致性

- 与 #144 已落地条目无同偏移/同类重叠：#144 落的是 `UI3DModelNode::0x64 → m_pAdditiveBlend`；本批 UI3DModelNode 条目是 `0x68`（`m_nTodo_068`），相邻但不同偏移，且本批该条属需补探针、不落地 ⇒ 无冲突。
- 与 Top20（#138）同族说明见 #143 §5：RoleStatePanel 7 条与 Top20 的 8 个 RoleStatePanel 偏移同族不同址；UITitle_ArcSave 0x80/0x118 是成对按钮，必须一起命名；这些都不影响本批「零落地」。

## §6 建议

1. 本卡按「零条目可落地」收口（resultDefinition 的「落地」在数据上不成立）。
2. 若要继续命名，开探针卡：对 17 条按类分小批（建议先 RoleStatePanel 7 条与 UITitle_ArcSave 3 条，成对/同族可共享探针），每批产出「类型 + 语义 + 对象来源」三件套后再进落地卡。
3. 先修 #144 暴露的 codegen 枚举 include 缺陷，否则任何落地卡都会在 match 门禁上被生成树劣化读数污染。

## §7 复跑

```bash
sha256sum docs/audit/2026-12-01-naming-batch2-packets.md   # b6e7f390…
git status --porcelain data/annotations/structs
python3 pipeline/check_annotations.py | tail -1
```
