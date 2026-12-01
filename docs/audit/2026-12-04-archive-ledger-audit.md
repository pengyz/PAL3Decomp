# archive 台账盘点与瘦身（#244）

**结论**：`data/annotations/archive/` 60 份里，只有 **4 份被现役代码读取（A，不能删）**、**12 份只被文档/注解引用（B，不删）**、**44 份无任何引用（C，已删，git 可回滚）**。总量 **1.1M → 760K**（删 234,501B），`check_annotations` 删除前后同为 `0 new errors + 22 frozen(advisory), 113 warnings — PASS`。

## 0. 直接回答 Human 的三个问题

- **还在被改动吗？** 目录本身没有“活”的写入者：最近 5 次触及 archive 的提交都在 2026-11-28 及以前（`18f88b071` 占位名冻结、`cbde3cdab` gbBinkVideo 等），`git status` 现在只有本次删除的 44 个 D + 1 个未跟踪的 `gbBinkVideo_retired_20261125.json`（B 级，保留）。台账是**只追加的历史记录**，不再回流。
- **能否删？** A 级不能删（删了 `check_annotations` 直接坏）；B 级不建议删（文档/注解里按文件名引用，删了追溯断链）；C 级 44 份已删，且它们全部是 git 跟踪文件，`git checkout <sha> -- data/annotations/archive/<file>` 可单份恢复。
- **留着有什么用？** 这些是当时“为什么这么改”的变更台账：谁改的偏移/类型/归属、依据哪条指令、回滚点是谁。C 级是**一次性快照**（当轮已经并入 commit/当前注解，事后无人引用），保留价值低于维护成本；A 级仍被门禁当“冻结清单/台账”读取。

## 1. 判定口径（命令原文）

```bash
# 1) 一次性把全部文件名当固定串，扫全仓（排除 archive 自身、日志、第三方与反汇编产物）
ls data/annotations/archive > /tmp/arch_names.txt
rg -n -F -f /tmp/arch_names.txt \
  --glob '!data/annotations/archive/**' --glob '!pipeline/_logs/**' \
  --glob '!.git/**' --glob '!thirdparty/**' --glob '!asm/**' . > /tmp/arch_refs.txt
wc -l /tmp/arch_refs.txt        # 251 行
# 2) 目录级扫描（确认没有“扫 archive 目录”的消费者）
rg -n "annotations/archive|archive/" pipeline tools
```
分级规则：引用落在 `pipeline/**/*.py` 或 `tools/**` = **A（代码现役读）**；只落在 `docs/**` 或 `data/annotations/**` 的非代码引用 = **B**；`/tmp/arch_refs.txt` 里 0 命中 = **C**。

目录级扫描结果：`pipeline/`、`tools/` 里没有对 archive 目录的遍历式读取，都是固定文件名（A 级四处见下）。

## 2. A 级：现役代码读取（不能删）

| 文件 | 字节 | 消费点 |
|---|---|---|
| `ccbui_identity_adjudication_20261121.json` | 12,343B | `tools/fix_ccbui_identity_contamination_20261121.py:49/:85/:115`（一次性修复工具；工具本身仍在库） |
| `ccbui_layout_map_20261121.json` | 1,538B | `tools/fix_ccbui_identity_contamination_20261121.py:105` |
| `ccbui_pre_contamination_cleanup_20261121.json` | 70,755B | `tools/fix_ccbui_identity_contamination_20261121.py:24/:111` |
| `pseudo_semantic_names_20261118.json` | 36,521B | `pipeline/check_annotations.py:146`（`_PSEUDO_LEDGER_PATH`）、`:151`（加载）、`:642`（`_load_pseudo_ledger`）；`CLAUDE.md:522` 条款引用 |

其中 `pseudo_semantic_names_20261118.json` 是**门禁现役依赖**：`check_annotations` 用它拦“存量伪语义名”；另外三份只被 `tools/fix_ccbui_identity_contamination_20261121.py`（一次性修复脚本）读取，脚本保留则文件保留，**不动**。

## 3. B 级：仅文档/注解引用（不删）

| 文件 | 字节 | 引用数 | 主要引用位置 |
|---|---|---|---|
| `batch6_dtor_rename_20261121.json` | 570B | 2 | docs/audit/2026-12-04-adjthunk-residue.md:225；docs/audit/2026-12-04-adjthunk-residue.md:226 |
| `ccb_semantics_pdb_ground_truth_20261121.json` | 4,849B | 1 | data/annotations/structs/ParticleEffect.json:220 |
| `functions_class_entries_20261117.json` | 92,875B | 5 | docs/audit/2026-12-04-adjthunk-residue.md:159；docs/audit/2026-12-04-adjthunk-residue.md:160 |
| `gbBinkVideo_retired_20261125.json` | 2,450B | 47 | docs/ui-inventory/2026-11-26-skillui-ui-inventory.md:339；docs/ui-inventory/2026-11-26-skillui-ui-inventory.md:342 |
| `multi_claim_deletions_2026-11-17.json` | 123,588B | 103 | docs/audit/2026-12-04-adjthunk-residue.md:175；docs/audit/2026-12-04-adjthunk-residue.md:176 |
| `n18_migration_20261119.json` | 52,294B | 3 | docs/audit/2026-12-04-adjthunk-residue.md:227；docs/audit/2026-12-04-adjthunk-residue.md:228 |
| `pending_adjudication_20261117.json` | 18,130B | 2 | docs/audit/2026-12-04-adjthunk-residue.md:164；docs/audit/2026-12-04-adjthunk-residue.md:165 |
| `placeholder_names_frozen_20261127.json` | 198,518B | 8 | docs/ui-inventory/2026-11-28-r8-c11c-rename-pack-review.md:55；docs/audit/2026-11-28-placeholder-freeze.md:5 |
| `scenemgr_retired_20261124.json` | 14,013B | 19 | data/annotations/functions.json:3818；data/annotations/functions.json:3830 |
| `semantic_name_20261117.json` | 62,832B | 25 | docs/audit/2026-12-04-adjthunk-residue.md:200；docs/audit/2026-12-04-adjthunk-residue.md:201 |
| `systemui_merged_20261124.json` | 20,129B | 1 | docs/audit/2026-11-27-402824-identity.md:90 |
| `vtbl_slot_type_audit_20261121.json` | 27,717B | 9 | docs/audit/2026-12-04-adjthunk-residue.md:166；docs/audit/2026-12-04-adjthunk-residue.md:167 |

B 级的引用多是审计文档在解释“当初删了什么/为什么”，或 `functions.json` 里的 `name_note` 指向台账。删掉会让追溯断链，收益（体积）又极小，故全部保留。

## 4. C 级：无引用一次性快照（已删 44 份）

删除合计 **234,501B**。每份内容一句话（据文件 `_doc`/首层键或探针标题）：

| 文件 | 字节 | 内容一句话 |
|---|---|---|
| `actor_pseudo_demotion_20261118.json` | 356B | Actor 28 伪语义名降级 **已撤销** (R1-T5 2026-11-18): _todo_ 占位形态违反 CLAUDE.md:525 命名铁律(全禁), 复核 P1-5 证伪; 原名恢复, 存量由 pseudo_semantic_names_20261118.json 台账登记合法化。本档 |
| `actor_sdtor_misnomer_trio_20261118.json` | 3,443B | Actor deleting-dtor 名盗用三连 2026-11-18: ~Actor_2/3/4 实为 CEffGrid/CEffQuake/CEffShock 的 scalar deleting dtor (129B 同构体, 唯一差异=vptr 写目标表)。原文如下。 |
| `audit_fields_20261117.json` | 20,010B | verdicts, naming, misattrib_evidence |
| `batch2_cc_thiscall_20261120.json` | 646B | fastcall cc→thiscall 修复 2026-11-20 (batch2, 序言汇编定谳) |
| `batch3b_phantom_retire_20261120.json` | 459B | batch3b 幻影方法退赔 2026-11-20 (batch3 漏网兄弟址, 三证补扫) |
| `batch4_sdk_align_20261120.json` | 468B | batch4 SDK对齐 2026-11-20 + 挂账: CameraCtrl ~GameObject |
| `batch5_iat_mangle_20261120.json` | 608B | batch5 gbMatrixStack IAT mangle真值修正 2026-11-20 |
| `batch7_companion_dtor_purge_20261121.json` | 637B | batch7 CEffgbParticle 伴生析构形态删除 2026-11-21 (用户裁定: 一类一析构, 伴生=编译器产物不入源) |
| `batch8_c8_companion_purge_20261121.json` | 1,442B | batch8 C8伴生析构全量治理 2026-11-21 (用户顶律: 一类一析构, 伴生=编译器产物不入源) |
| `ccbtaskslot280_fictional_20261118.json` | 13,196B | CCBStage 嵌合体成员清算 2026-11-18: [0xa8,0xa48a8) 区间原逐成员标注为三视图叠影产物, 已折叠为 m_TaskPool 扁平数组。本文件为原文存档。 |
| `ccbui_split_pending_B_20261121.json` | 7,311B | CCBUI 四路拆分 2026-11-21 (A=CCBUI 116B / CCBProtectWindow 扩编 / B 挂账) |
| `cgamedata_layout_probe_20261120.json` | 15,303B | CGameData 布局排查实操 2026-11-20 (方法论 docs/knowledge/methodology_layout_probe_20261120.md 首战) |
| `cgamedata_t1_20261120.json` | 2,820B | CGameData T1 取证归档 2026-11-20 |
| `ctasktpl_ceffmodel_mpgeomnode_misnomer_20261118.json` | 3,223B | CTaskTpl 实例化体误名成员存档 2026-11-18 |
| `decomp_name_census_20261118.json` | 3,503B | decomp函数语义名全量普查 2026-11-18: 3513函数健康面3394(96.6%)+需治理119(3.4%) |
| `dtor_identity_object_objectcamera_20261119.json` | 819B | Object/ObjectCamera dtor 身份裁决 2026-11-19 |
| `dtor_sig_poison_fix_20261119.json` | 10,826B | deleting dtor sig_model 虚构参数清除 2026-11-19 (A族) |
| `enum_class_home_migration_20261124.json` | 587B | 类属枚举定义搬家台账 [2026-11-24 用户裁定]: 嵌套形枚举唯一数据家=类 json nested_types(定义跟着类走, 生成的 h 与类一体不单独生成); enums.json 保留全局平铺枚举(通用枚举)。 |
| `enum_stale_dups_retired_20261124.json` | 5,139B | enums.json 陈旧重复键退役台账 2026-11-24 (重设计 P2b 定谳)。IDA 枚举成员名全局唯一约束下, 双声明竞争者必有一个被静默丢成 0 成员空壳——退役重复声明, 唯一真相胜者见各 evidence。 |
| `familyA_peffmgr_lvar_reforge_20261124.json` | 1,251B | Family A tagEffSPSlot 透明包装 lvar 重定锻台账 [2026-11-24]: pEffMgr 被 hexrays 误型为 tagEffSPSlot 值(实为 CEffMgr*——.m_spSlots 成员走查=CEffMgr 布局 A 级证据)。lvars 注入→apply |
| `family_split_20261120.json` | 2,035B | CGameData→UITitle 分家手术 2026-11-20 |
| `familyb_globals_batch_REVERTED_20261124.json` | 607B | [2026-11-24 已全量回滚·作废] Family B 池缓冲区 globals 批注 122 条——用户质询字面量/全局存储规则后自查作废: ①键形混入正则伪影(0x1010101/0x1234567 非地址)与 .data 初始化段地址(0x5dfdeb/0xd8c 系)误标 BSS; ② |
| `gbengine_internal_gbMatrixStack_20261118.json` | 1,344B | retired_from, content, reason |
| `idb_degradation_incident_20261119.json` | 3,980B | S4 L1 49→43 事件结报 2026-11-19 深夜——'IDB退化'假说证伪后的最终定谳: 积债显形。 |
| `lvars_json_retired_20261118.json` | 76,214B | _schema, 0x0040C7D0, _auto_keys, 0x004012A0, 0x00530F70, 0x005309A0 |
| `n19_bare_void_fix_20261120.json` | 879B | N19 裸void参数→void* 修复 2026-11-20 (C2860级联案) |
| `probe_ccbcamcontrol_pool_output_20261118.txt` | 3,096B | 文本探针输出 |
| `probe_rolestatepanel_output_20261119.txt` | 2,717B | 文本探针输出 |
| `r3_review_20261119.json` | 1,038B | R3 轮对抗复核结报归档 2026-11-19 (只读复核员, P0×2+P1×5+P2×2) |
| `r6_final_audit_20261120.json` | 7,219B | R6 终审 audit 2026-11-20 (语义收敛战役收官对比) |
| `regression_exposure_attribution_20261122.json` | 1,533B | 回归暴露归因档 2026-11-22 (衰退定性协议 step4) |
| `rename_uigamefrm_20261120.json` | 285B | CGameData→UIGameFrm 类改名 2026-11-20 (用户裁定) |
| `rolestatepanel_slot_chain_20261120.json` | 322B | RoleStatePanel 槽链手术 2026-11-20 (C2555案) |
| `scenemgr_c10_resolution_20261119.json` | 1,374B | SceneMgr C10 冲突消解 2026-11-19: 三成员全落 RoleSystem@0x1610 区间且证据链全空, 删除归档。 |
| `schema_gate_audit_20261118.json` | 3,261B | 标注层数据格式门禁审计 2026-11-18——三层门禁覆盖与漏洞 |
| `semantic_sig_drift_20261117.json` | 9,802B | 返回型语义漂移台账：逐条列 cls/addr/semantic_sig（Hex-Rays 语义）vs sig_model_return，当时用于圈定返回型错判 |
| `soundmgr_retired_20261125.json` | 3,342B | [退役归档 2026-11-25] 第四孪生定谳: gbBinkVideo 主名恢复(InitCPK 双 CPK 解码), SoundMgr 名退役。13 成员偏移与双 CPK 布局冲突=发明偏移不迁移(音频语义留档供 W2 重定位: m_audiodrv/m_pAudioMgr@0x328 与 C |
| `stageroledata_rename_20261120.json` | 1,265B | tagStageRoleData 渐进正名 2026-11-20 (三段式中间态) |
| `structs_filename_unification_20261117.json` | 3,062B | date, purpose, renames |
| `tag_census_20261119.json` | 1,268B | tag簇取证 2026-11-19: tagCombatTaskData/tagPAL3GameState/tagStageRoleData 三"类"共享全部字段布局(SetPause 同值/CCCTData 同级联/RenderScenePass 同初始化) ——同一结构体通过不同全局变量名访问, |
| `tagcluster_3in1_adjudication_20261119.json` | 2,468B | R4-T1 tag簇三合一裁决 2026-11-19: 推翻同日 tag_census 的'三"类"=同一结构体'结论。 |
| `uisystem_merged_20261124.json` | 962B | name, binary_size, methods, name_source_note, known_members, members_note |
| `userpurge_census_20261118.json` | 13,116B | userpurge全量普查归档 2026-11-18: IDB 70函数=69 CRT/编译器运行时(不进codegen产物, __userpurge形态合法, 零治理需求) + 1 SingletonThunk(逐例定谳立案)。在cpp产物中被引用=0——零编译影响。 |
| `x_family_role_dtor_20261120.json` | 1,265B | X族定案 2026-11-20: 0x411ca0/0x411bd0 Object→Role 归属重裁 |

删除前逐份条件：`rg -n -F '<文件名>' --glob '!data/annotations/archive/**' --glob '!pipeline/_logs/**' .` 为 0 行；删除后 `check_annotations` 无新增错误（见 §6）。

## 5. 前后对比与回滚

```
$ du -sh data/annotations/archive   # 删除前
1.1M	data/annotations/archive
$ du -sh data/annotations/archive   # 删除后
760K	data/annotations/archive
$ ls data/annotations/archive | wc -l
16
```
回滚：44 份全部是 git 跟踪文件（删除前 `git ls-files data/annotations/archive` 包含它们），单份恢复：
```bash
git checkout 18f88b071 -- data/annotations/archive/<file>
```
整批恢复：`git checkout 18f88b071 -- data/annotations/archive`（会把你手动保留的 B/A 级一并还原到该提交状态，慎用）。

## 6. 删除后回归

```
0 new errors + 22 frozen(advisory), 113 warnings — PASS
```
未跑 `codegen`/`match`（卡面禁止）；`data/annotations/*.json` 与 `pipeline/` 一个字节未动。

## 7. 边界

- 只动了 `data/annotations/archive/` 下的 C 级 44 份 + 新增本文档；A/B 级未动。
- `gbBinkVideo_retired_20261125.json` 是未跟踪文件（`??`），按 B 级保留，未纳入删除。
- 未提交 git（删除以工作区 D 状态存在，回滚即 `git checkout`）。
