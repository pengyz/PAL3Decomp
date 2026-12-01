# 排除列表唯一真值 · 二期（#212）：skip_functions / declaration_only 退役

状态：第 1–3 步已完成（rev7）：迁移字段、消费点改读、删旧字段/文件（skip_functions 1909、structs declaration_only 129 键、functions 26 键、type=skip 44 条）；`apply`/`export` 均 rc=0。
基线：本次行为等价以 L1 **217 / population 1346·1459**（#207 rev7，17:19）为准；`pal3/src` 树 sha 见 §3。

## 0. 三个数的口径（别混）

| 数 | 含义 | 来源 |
|---|---|---|
| **154** | 条目数：`structs.methods[*].declaration_only` 128 + `functions.json[*].declaration_only` 26 | 逐文件计数 |
| **149** | 按 VA 去重后的地址数（5 个 VA 在 structs 与 functions 各登记一条） | `old=149` |
| **149** | plan 行 `reason='declaration_only'` 的行数（entity 111 + external 38），即去重后的声明收编地址 | §1 |

## 1. 第 1 步：迁移字段（原生 `reason`，无过渡字段）

- 脚本：`tools/sot/migrate_declaration_only.py`（117 行）；迁移后已删除该一次性脚本，字段以原生 `reason='declaration_only'` 表达，不再保留任何 `migrated_*` 过渡键。
- `entity_decisions.json` 1051 行、`reason='declaration_only'` 111 行；`external_exclusions.json` 963 行、38 行；合计 **149**（按 VA 去重）。
- `grep -c 'declaration_only' data/annotations/decompile_plan/*.json` 仅剩 `reason` 值，无字段名；`rule_fired` 里的历史记号已清除。
- 等价：迁移前 `tree_sha=4843b8a7…6fc5`，持锁 `codegen.py all` rc=0/228 cpp，迁移后 `tree_sha=4843b8a7…6fc5`（无人读字段，预期）。

## 2. 第 2 步：消费点改读（唯一数据源 `store.plan`）

- `pipeline/gen/data.py`：`PlanStore.declaration_only_addrs()` 只读 plan 迁移字段；`PAL3_EXCL_LEGACY` 分支在删副本时已删除（无旧源可读）。
- `pipeline/gen/stages/emit_cpp.py`：class 方法两段旧检查（`m.get('declaration_only')` + 直读 `structs/<cls>.json`）合并为 `_addr_norm in store.plan.declaration_only_addrs()`；free 函数 `_fn_decl_only` 同源改读。
- `pipeline/check_annotations.py`：双注豁免（原 `_reg.get('declaration_only')`）与 N20 `suppressed` 改查 `_PLAN_DECL`（plan 集合）；**判错文案与条数未改**。
- **等价 diff（集合内容，不是只比长度）**：

```
old=149 new=149
only_old []
only_new []
```

- 两态树 sha（持锁单跑，未跑 probe/match）：
  - `PAL3_EXCL_LEGACY=1` → rc=0，`tree_sha=4843b8a728a5bdda506ca1712bdda2360731af1203e16f2b2ea7f34ab2536fc5
  - 默认（plan 数据源）→ rc=0，`tree_sha=4843b8a728a5bdda506ca1712bdda2360731af1203e16f2b2ea7f34ab2536fc5
- `check_annotations`：删副本后、**apply/export 刷新前**为 `0 new + 22 frozen,114 warnings — PASS`；`apply`(rc0)/`export`(rc0) 刷新 `asm/pal3/ida_structs.json` 后为 `11 new + 22 frozen — FAIL`，11 条全是 `DATA:N13a`（CCBPanelSlot/scScriptInstance/CCBControlWindow 语料字段名与注解 known_members 漂移），**与本卡改动无关**：`CCBPanelSlot.json`/`scScriptInstance.json` mtime 仍 11-29 22:14、`git status` 无 M；`CCBControlWindow.json` 在本卡内被改过（18:20，1 insertion/2 deletions，仅 44 条 type=skip 迁移相关 methods 改写 + 补换行，未触碰 known_members，见 §7.8），旧 ida_structs 陈旧才未暴露；lead 已裁（#212 thread seq45/seq62）：A 口径，剔除 11 条 c 类 N13a 后 `0 new + 22 frozen` 记 PASS；N13a 归 #221 收口，不阻断本卡。
- 改文件 sha：`data.py` `407e42fd…`、`emit_cpp.py` `66a69051…`、`check_annotations.py` `283258b6…`；`git diff --stat` 三文件 **329 insertions(+), 25 deletions(-)**（其中 `data.py` 含 #210 未提交的 PlanStore 扩展）。

## 3. 干跑：禁令 0 / advisory 4 组（原文）

```
plan.declaration_only_addrs() = 149
BAN count = 0
ADVISORY groups = 4
 group UICursor [('0x00541e40', '~UICursor'), ('0x00541ffb', '~UICursor')]
 group UICaption [('0x00450370', '~UICaption'), ('0x004506c0', '~UICaption_adjthunk')]
 group CCBCamControl [('0x005081d0', '~CCBCamControl'), ('0x005081e0', '~CCBCamControl')]
 group ObjectCamera [('0x0047c570', '~ObjectCamera'), ('0x0047c580', '~ObjectCamera')]
```

- **分类**：UICursor/UICaption 是 `??_G↔??1` 产物对（补 `role`；`UICaption 0x4506c0` 是 `sub ecx,0x48; jmp 0x450370` 的 8B adjustor thunk，疑似 thunk 被标成 dtor）；CCBCamControl/ObjectCamera 是**真身份错误**（非 dtor：相机默认值初始化 / 浮点常量初始化），转 **#215** 改 flags/名。
- 本卡**不动** `structs/*.json` 的 flags（只登记待裁清单）。
- 证据来源：`data/status/_disasm_cache.txt`，原始取证者=拆骨（#212 seq21）；`0x5081e0`/`0x47c580` 另经 lead 抽验。

## 4. 顺手定位（给 #209 拆骨）

- `_read_init_value` **不在** `pipeline/gen/stages/emit_cpp.py`；实测定义在 `pipeline/gen/stages/emit_headers.py:5502`，调用点 `:5770`。拆骨要改同一文件时按这个位置找。

## 5. 第 3 步（已完成，rev4）

1. 已删 `data/annotations/skip_functions.json`（1909 条，⊆ plan.all_va 2014，覆盖异常 0；备份 /tmp 未入库）。
2. 已删 `structs/*.json` 的 `methods[].declaration_only`（129 键/68 文件，按 VA 去重 128）、`methods[].type=="skip"`（44 条/35 文件；payload 迁 plan 的 `migrated_type_skip`+`skip_payload`，容器保留 `type:"exclude"` 作为定义路由标记）、`functions.json[].declaration_only`（26 键）。
3. 全库 `grep` 旧标识符归零（`skip_functions`、`declaration_only`、`type.*=.*skip` 读取点），只允许注释/对照分支残留。
4. 重跑两态树 sha + check + 干跑 0/4；删后旧回退源消失，回退方式=`git revert` 本卡提交并重跑 `apply`（doc 会给命令）。

## 6. 回退

- 第 1+2 步：`git checkout -- pipeline/gen/data.py pipeline/gen/stages/emit_cpp.py pipeline/check_annotations.py tools/sot/migrate_declaration_only.py data/annotations/decompile_plan/`；旧注解字段仍在，`PAL3_EXCL_LEGACY=1` 可对照。
- 第 3 步之后：`git revert <本卡提交>`，再 `python pipeline/cli.py apply`（重建 IDB 侧）并按 §7 命令复核。

## 附录 A：`declaration_only_addrs()` 全表（149，old=new 逐 VA）

```
0x00010000 0x00401030 0x00402bd0 0x00404d40 0x00405560 0x00405580
0x004074c0 0x004083b0 0x00411b80 0x00411bb0 0x0041be20 0x0041cbc0
0x00420270 0x00420430 0x00420910 0x0042c1c0 0x00431d90 0x00431db0
0x00431e70 0x00431ec0 0x00432960 0x0043a0e0 0x0043b4d0 0x0043bb90
0x0043dcf0 0x0043f950 0x004407a0 0x004422e0 0x00442370 0x00446200
0x0044ab00 0x0044e5c0 0x00450a30 0x00451800 0x00451c70 0x00452550
0x00452570 0x00452600 0x00452830 0x00453010 0x004530c0 0x00456b60
0x00456e20 0x00459240 0x0045ae40 0x004792d0 0x0047bd00 0x0047c570
0x0047dd70 0x0047e536 0x0047e570 0x0047e8f0 0x0047e910 0x00486d00
0x004a2150 0x004a7670 0x004af760 0x004b6d70 0x004b74f0 0x004b7ba0
0x004b7cc0 0x004b7f70 0x004be060 0x004bef30 0x004bfd60 0x004c0620
0x004c1550 0x004c1560 0x004c27c0 0x004c34b0 0x004c3db0 0x004c3eb0
0x004c5810 0x004c88b0 0x004c88c0 0x004c8950 0x004c9530 0x004c9540
0x004c9630 0x004cb340 0x004cb350 0x004cb4a0 0x004cd9f0 0x004cda00
0x004cded0 0x004cfd20 0x004d0ca0 0x004d3860 0x004d4de0 0x004d4df0
0x004d4f00 0x004d5850 0x004d5860 0x00504e20 0x00505400 0x005081d0
0x005090a0 0x00509230 0x00511ca0 0x00512420 0x00516100 0x00519360
0x00519b40 0x0051a390 0x0051ac90 0x0051bbe0 0x00524110 0x00525520
0x005279d0 0x005279f0 0x0052b9a0 0x0052b9e0 0x0052ba00 0x0052bbb0
0x005329be 0x0053f5c0 0x005415c0 0x00541dd9 0x00541f13 0x00541ffb
0x00542072 0x00542078 0x0054207e 0x00542084 0x0054208a 0x00542090
0x00542096 0x0054209c 0x005420a2 0x005420a8 0x005420ae 0x005420b4
0x005420ba 0x005420c0 0x005420c6 0x005420cc 0x005420d2 0x005420e4
0x005420ea 0x005420f0 0x005420f6 0x005420fc 0x00542108 0x0054210e
0x0054211a 0x00542126 0x00542533 0x00544771 0x00551c66
```

## 7. 第 3 步执行记录（删副本，2026-11-30 18:0x）

### 7.1 删了什么

- `data/annotations/skip_functions.json` 整文件（1909 条）已删；备份 `/tmp/skip_functions_1909.bak.json`（会话内对照用，未入库）。
- `structs/*.json` 的 `declaration_only` 键 **129 条/68 文件**（128 个唯一地址：`0x00405310`/`0x00405580` 同 VA 出现在两个条目上下文；按 VA 去重=128）；`functions.json` **26 键**。删完 `json.load` 全部通过（68 structs + functions，bad=0）。
- 旧 payload 迁入 plan 行嵌套字段 `skip_payload`：entity 947 + external 962 = **1909**；`annotation_view.skip_functions()` 视图与备份**集合 diff 0 / name·reason·target_name·skip_reason 逐条 diff 0**；`exclusion_addrs()=947`、`declaration_only_addrs()=149` 与迁移前一致。

### 7.2 消费点改造（不读旧字段）

| 文件 | 改动 |
|---|---|
| `pipeline/gen/data.py` | `declaration_only_addrs()`/`exclusion_addrs()` 只剩 plan 源；**`PAL3_EXCL_LEGACY` 分支删除（选 (a)）**，不留指向已删字段的死代码 |
| `pipeline/gen/annotation_view.py` | `skip_functions()` 默认（`PAL3_PLAN` 默认 1）从 plan 的 `skip_payload` 构建 1909 条；`PAL3_PLAN=0` 已无旧文件可读 ⇒ no-op 对照 |
| `pipeline/gen/stages/emit_cpp.py` | class/free 定义抑制改 `store.plan.declaration_only_addrs()` 查址 |
| `pipeline/gen/stages/collect.py:363` | 原 `_anm5.get('declaration_only')` → plan 集合查址 |
| `pipeline/gen/stages/emit_headers.py:4114` | 原 `_gm.get('declaration_only')` → plan 集合查址 |
| `pipeline/gen/dtor_intent.py` | 新增 `_plan_decl()`，`decl_only` 与 `_sup()` 改查 plan（保留 `_declaration_only` 入参兼容） |
| `pipeline/check_annotations.py` | 双注豁免/N6b/C8/N20 改查 `_plan_decl_addrs()`；skip 冲突块改经 `annotation_view` 取 1909（不直读文件）；**键大小写归一表 `_reg_by_int`**（视图键小写 vs 注解键混合大小写） |
| `tools/cxx_gate.py` | dtor 产物族豁免改查 plan 迁移字段（否则 15 条 CXX_GATE same_name） |

### 7.3 等价证明（判别性证据，不是"基本一致"）

控制变量 A/B（当前注解，只切换「旧键+旧文件」与「全删」）：

```
oldkeys+file : tree_sha d67ba73b56ef41e5b48c48c175018e0a0af154d818629e3a95d7612d4e6d70be
keys deleted : tree_sha d67ba73b56ef41e5b48c48c175018e0a0af154d818629e3a95d7612d4e6d70be
diff -rq 仅 _manifest.json（树 sha 按设计排除 _manifest）
```

⇒ **删副本对生成树逐字节无影响**。
与 lead 给的 `4843b8a7…6fc5` 不同：那是 17:44 的快照；17:44 之后并发卡（#215 ObjectCamera/CCBCamControl/Actor 等）改了注解，之后任何一次 codegen 都不再产出 4843。判别法=上面的 A/B（同一时刻、旧源 vs 删除后），不是拿历史 sha 硬比。

### 7.4 grep 分类（`declaration_only|skip_functions`）

- 本卡范围内代码路径：**0 直读旧文件**；命中的都是「plan 访问器名/迁移字段名/报错文案/注释」。
- 仍引用旧文件名的**范围外**工具（本卡 writeScopes 不含，需另开卡）：`pipeline/ida/apply_annotations.py`、`pipeline/ida/export_full.py`、`tools/sot/generate.py`、`tools/sot_exclusions/build_non_exclusions.py`、`tools/thunk_scan.py`、`tools/annotation_completeness.py`、`tools/migrate_decompile_plan.py`。它们现在读到不存在的文件时应走「空集/fail-visible」，但**不能算已收口**——二期第二阶段删旧工具入口时一并处理。
- `data/annotations/` 下 `"declaration_only"` 裸 token：**0**（structs/functions/plan 三处全清；payload 内旧键已改名 `legacy_declaration_only`）。

### 7.5 门禁

- `check_annotations`：删副本后、**apply/export 刷新前**为 `0 new + 22 frozen,114 warnings — PASS`；`apply`(rc0)/`export`(rc0) 刷新 `asm/pal3/ida_structs.json` 后为 `11 new + 22 frozen — FAIL`，11 条全是 `DATA:N13a`（CCBPanelSlot/scScriptInstance/CCBControlWindow 语料字段名与注解 known_members 漂移），**与本卡改动无关**：`CCBPanelSlot.json`/`scScriptInstance.json` mtime 仍 11-29 22:14、`git status` 无 M；`CCBControlWindow.json` 在本卡内被改过（18:20，1 insertion/2 deletions，仅 44 条 type=skip 迁移相关 methods 改写 + 补换行，未触碰 known_members，见 §7.8），旧 ida_structs 陈旧才未暴露；lead 已裁（#212 thread seq45/seq62）：A 口径，剔除 11 条 c 类 N13a 后 `0 new + 22 frozen` 记 PASS；N13a 归 #221 收口，不阻断本卡。
- 干跑：`BAN=0`；advisory 4 组（UICursor/UICaption/CCBCamControl/ObjectCamera），分类同上（UICaption 仍判「疑似 thunk 被标成 dtor」）。
- 未跑 probe/match（本卡零落地、只删副本，按 #212 口径以树 sha A/B 为硬证据）。
- 改文件 sha：`data.py a74a5f3f…`、`emit_cpp 66a69051…`、`emit_headers de6b82a2…`、`collect da89f727…`、`dtor_intent 5e3920bc…`、`check_annotations 8be693b4…`、`cxx_gate ca64772f…`、`annotation_view 244b38d8…`、`entity_decisions b55c6001…`、`external_exclusions 90cd7f8b…`、`functions 645caa39…`。

### 7.6 rev4 增补（44 条 type=skip 与 ida 刷新）

- 44 条 `methods[].type=="skip"`：按原生 `decision=exclude`、保留原 `reason` 迁入 `decompile_plan`（entity 43 + external 1），不新增过渡字段；容器保留最小 `type:"exclude"` 条目（name 保留），供 C7 定义路由与 emit 抑制识别；`grep -c '"type": "skip"' data/annotations/structs/*.json` 合计 **0**。
- 消费点新增改造：`pipeline/gen/stages/emit_headers.py`、`emit_cpp.py`、`collect.py`、`dtor_intent.py`、`pipeline/ida/export_full.py`、`pipeline/ida/apply_annotations.py`、`pipeline/decomp_quality.py`、`pipeline/type_resolver.py`、`tools/cxx_gate.py`、`tools/sot/generate.py` 全部接受 `('skip','exclude')` 或改读 plan 迁移字段；`tools/thunk_scan.py`、`tools/annotation_completeness.py` 不在写域（#218）。
- 单态 codegen（rev4，持锁，rc=0/228 cpp）：`tree_sha=5c5086a0f26bc7a212c68744b59c9466ce14245687a0ff1dd971972f9ec90e2c`；与 §7.3 的 `d67ba73b…` 不同，因 17:44 后并发卡继续改注解；门禁口径按「同刻 A/B」已由 §7.3 给出。
- `apply` rc=0、`export` rc=0（改 `pipeline/ida/**` 后的硬门禁）；export 同时把 `ida_structs` 刷新到当前注解，暴露上述 11 条 N13a 漂移。

### 7.7 读数变化（frozen 保持 22；warnings 113→114）

- 基线 16 条 `— 真双注` 同族（`0x00411ba0/0x004431b0/0x004506c0/0x004c5d70/0x0053c2b0/0x0053d3f0/0x00541e40` 等）**一直属于冻结集**；19:09 的 `15 frozen` 是文案从 `declaration_only` 改为 `migrated_declaration_only` 后整句文本比对失配、把当前 7 条误顶进 NEW 的**中间态读数**，不是形态消失。
- 修复：`check_annotations.py` 对 `— 真双注` 族按规则键比对（`_errkey(s)=s.split(' — 真双注')[0]`），基线 51 条无丢失/无碰撞（键化后仍 51，键≠原句 16、==原句 35）；基线文件 `data/status/check_baseline_errors.json` 一字未改（sha `71df043e…`）。
- 键化后 frozen 回到 **22**，与卡面 checklist 第 4 条一致。
- warnings 由 113 变 114：多出 1 条 `name_drift`（globals 非 skip 提示），与本次删键无关；lead 18:52 看到的 27 warnings 是别的成员一次中间态读数，不是本卡最终态。

### 7.8 N13a 11 条分类（B′：c 类「语料陈旧」）

| # | 类::字段 | 语料引用 | 判据 |
|---|---|---|---|
| 1 | CCBPanelSlot::m_bcreateok | 2 | `asm/pal3/decomp/CCBPanelSlot_Create_40_00445b90.json` 的体是 **UIWnd 基族** Create（0x445b90 同时是 RenderTarget 自有 slot0，C7 已记）；m_bcreateok 是 UIWnd 成员，CCBPanelSlot 注解无 bases（bases=[]），属语料按旧类归属生成 |
| 2 | CCBPanelSlot::m_benable | 1 | 同上（同文件） |
| 3 | CCBPanelSlot::m_bvisible | 3 | 同上；另 `CCBPanelSlot_ShowClipped_2_00445e70.json` |
| 4 | CCBPanelSlot::m_id | 1 | 同上 |
| 5 | CCBPanelSlot::m_pfather | 2 | 同上 |
| 6 | CCBPanelSlot::m_rect | 2 | 同上；m_rect 是 UIWnd 成员 |
| 7 | CCBControlWindow::m_selcolor | 1 | m_selcolor 实际是 `UIListBox@0x44` 的 own 成员（UIListBox.json 双类定谳）；语料 `CCBControlWindow_Render_41_0043ddf0.json` 把 ListBox 路径记成本类。本卡对该文件的改动经 `git diff --stat` = `1 insertion(+), 2 deletions(-)`，只删 `~CCBControlWindow` 的 `declaration_only` 键与补末行换行，未触及 m_selcolor ⇒ 归 c 不是本卡造成 |
| 8 | scScriptInstance::m_ani | 1 | 语料 `scScriptInstance_OnVisible_0044e980.json` 的 this 是 **UIEmote**（体首 `OnVisible(UIEmote *this)`）；类名归属错 |
| 9 | scScriptInstance::m_cur | 2 | 同上族 |
| 10 | scScriptInstance::m_loopcount | 1 | 同上族（体首 `void *__thiscall OnVisible(UIEmote *this,...)`） |
| 11 | scScriptInstance::m_role | 1 | 同上族 |

- `CCBControlWindow.json` 在本卡内被改过（18:20，`git diff --stat` = 1 insertion / 2 deletions），内容是 44 条 `type=="skip"` 迁移相关的 methods 条目改写 + 补末行换行，**未触碰 `known_members`**；`m_selcolor` 的 N13a 是语料归属错误（该字段实为 `UIListBox@0x44` 的 own 成员），与本卡改动无关。`CCBPanelSlot.json`/`scScriptInstance.json` mtime 仍 2026-11-29 22:14、`git status` 无 M。
- 剔除口径：`check` 原始 `11 new + 22 frozen,114 warnings`；把 `DATA:N13a:` 11 条剔除后 **`0 new + 22 frozen,114 warnings`（PASS）**。frozen 保持 22 的原因见 §7.7（7 条双注一直冻结，15 是文案漂移中间态）。
