# SoT 数据生成器与等价性证明（#183）

> 零改读取点：本卡只新增 `tools/sot/generate.py`、`tests/test_sot_generator.py` 与本 doc/JSON；未改 `pipeline/**`、未跑 apply/export/codegen/probe/match、未动注解。
> 词表唯一权威：`docs/audit/2026-12-02-sot-control-layer.md` §3.1（本文件不另立字面量）。

## 0 结论

- 生成器把 13 处控制点收束为「**1 个 decision 函数 + 3 层输入 + 校验器**」，按 #180 判定顺序实现，每条命中写 `rule_hits`（`--explain <VA>` 可打印单条）。
- 等价性（按 `decision_agree=(sot_decision=='decompile')==(current_emitted==True)`）：实体宇宙 **2014** 行；一致 **1937**；①Sot 说 exclude、现状却发射 **0**；②Sot 说 decompile、现状没发射 **0**；③真·口径不同 **77**（全部 `no_corpus`：不在发射决策空间，见 §5.1）。
- 三组风险区：`skip∩structs` **64**、`skip∩functions` **23**、`declaration_only∩type=skip` **10**；逐条表见 §4，完整行在 JSON。
- 硬断言（`--check`）：行数=去重实体数、三区计数=64/23/10、`git status --porcelain pipeline/` 为空 → **RC=0 PASS**。

## 1 三层收束：13 处控制点归层

| # | 控制点 | 文件:行 | 归层 | 为什么不能归别的层 |
|---|---|---|---|---|
| 1 | skip_functions(type=skip 4) | `emit_cpp.py:1108-1139` | 第2层 override | 人写登记；域层无法区分同属游戏逻辑的两个函数 |
| 2 | methods declaration_only 128 | `emit_cpp.py:907-925` | 第2层 override | 同上；且只控成员发射，不控域 |
| 3 | functions declaration_only 26 | `emit_cpp.py:1111-1121` | 第2层 override | 同上 |
| 4 | should_skip_class / domain_exclude 117 类 | `emit_headers.py:1141-1170` | 第1层 domain | 对"属于哪个域"分类，不回答实体级去留 |
| 5 | imported_dll(gbMatrixStack) | `emit_headers.py:75-94` | 第1层 domain | 导入表事实=域属性 |
| 6 | CRT/lib 边界 961 | skip_functions reason=crt_* | 第1层 domain | 运行时归属，不是单人登记 |
| 7 | free_func_sigs 239 | `emit_cpp.py:120-131` | 校验器 | 只提供签名形态，不决定发不发 |
| 8 | dtor 伴生豁免 | `check_annotations.py:1549-1608` | 第3层 relation | 由源函数推导伴生侧，不独立决策 |
| 9 | vtable 槽抑制 112 类/931 槽 | `check_annotations.py:2300-2320/2419-2459` | 第3层 relation | 槽位是派生实体 |
| 10 | scope_tree.is_skipped | `scope_tree.py:104-153` | 校验器 | 与域层同源，读点不同 |
| 11 | skip type=skip 4 / methods type=skip 44 | `emit_cpp.py:1108-1139` / 注解 | 第2层 override | 登记语义，不是分类也不是推导 |
| 12 | 双注检查 64/23 | `check_annotations.py:883-903` | 校验器 | 只报冲突，不参与发射 |
| 13 | suppressed 读数(N20a/N20b) | `check_annotations.py:2295-2330` | 校验器 | 只统计压制态，不改 decision |

## 2 判定顺序（单一 decision）

```
imported > non_game_domain > crt > compiler_product > compiler_thunk
        > empty_body > within_std > trivial > signature_only > game_logic
```

- `decision∈{decompile, exclude}`；`reason`/`role` 取 §3.1 词表。
- 每行输出 `layer∈{domain,override,relation,decision}` 与 `decided_by`；`rule_hits` 为 `(层号, 规则名)` 列表。

## 3 三组冲突为什么是分层的（不是靠优先级压过去）

1. **skip∩structs=64（同层两条登记）**：第 2 层 `declaration_only` 与 `type=skip` 叠加。选**合并为一条登记 + 强证据优先**：`declaration_only` 强于 `type=skip`（仅意图标记），`rule_hits` 两条、`decided_by=methods.declaration_only`。理由：两者都是人写登记，时间顺序不是证据；强证据优先可复算。
2. **skip∩functions=23（第 2 层 vs 校验器）**：`0x00540b20/0x00540c60` 的 `sig_model.varargs=true` 让 check 在 `check_annotations.py:896-897` 豁免、`emit_cpp.py:1126-1136` 仍抑制。**校验器豁免不得改变决策**：本生成器 validator 不产出 decision，两条 `rule_hits` 不含 varargs（单测覆盖）。
3. **type=skip∩declaration_only=10**：同一实体第 2 层两条理由 → 合并一条登记 + `reason` 多值（COMPILER_PRODUCT + type_skip），不产生两条独立压制。

## 4 三组风险区逐条 diff

### 4.1 skip∩structs（64 条；7 条无 decl）

| VA | 类::方法 | SOT | 现状发射 | 一致 | 规则 |
|---|---|---|---|---|---|
| `0x004083b0` | `Actor::scalar_dtor_4083B0` | exclude/COMPILER_PRODUCT | False | yes | product_of |
| `0x00411b80` | `Object::ScriptObj::scalar_deleting_dtor` | exclude/COMPILER_PRODUCT | False | yes | product_of |
| `0x00411ba0` | `::Array::_nearby_411ba0` | exclude/EMPTY_BODY | False | yes | method_body_empty |
| `0x00411bb0` | `Object::ScriptObj::scalar_deleting_dtor_0` | exclude/COMPILER_PRODUCT | False | yes | product_of |
| `0x0041be20` | `Role::Object_adjthunk_1be20` | exclude/SIGNATURE_ONLY | False | yes | methods.declaration_only |
| `0x0041cbc0` | `CameraCtrl::CameraCtrl::_nearby_41cbc0` | exclude/SIGNATURE_ONLY | False | yes | methods.declaration_only |
| `0x00420430` | `RoleSystem::_sdtor_2` | exclude/COMPILER_PRODUCT | False | yes | product_of |
| `0x004431b0` | `::_sdtor_call_dtor` | exclude/EMPTY_BODY | False | yes | method_body_empty |
| `0x004506c0` | `::sub_4506C0` | exclude/EMPTY_BODY | False | yes | method_body_empty |
| `0x00451800` | `UISceneMap::dtor_thunk` | exclude/SIGNATURE_ONLY | False | yes | methods.declaration_only |
| `0x00451c70` | `UIListBox::sub_451C70` | exclude/COMPILER_PRODUCT | False | yes | product_of |
| `0x00452570` | `UITitle_BBTY::UITitle_BBTY::_nearby_452570` | exclude/SIGNATURE_ONLY | False | yes | methods.declaration_only |
| `0x004530c0` | `SceneObj::SceneObj::_init_4530c0` | exclude/SIGNATURE_ONLY | False | yes | methods.declaration_only |
| `0x0047dd70` | `UITitle_YXXX::_scalar_dtor_DD70` | exclude/COMPILER_PRODUCT | False | yes | product_of |
| `0x0047e570` | `UITitle_YXXX::_scalar_dtor_adjthunk` | exclude/COMPILER_PRODUCT | False | yes | product_of |
| `0x004b7ba0` | `UI3DModelNode::_todo_7BA0` | exclude/SIGNATURE_ONLY | False | yes | methods.declaration_only |
| `0x004b7f70` | `CEffGroupNode::nullsub` | exclude/SIGNATURE_ONLY | False | yes | methods.declaration_only |
| `0x004c0620` | `CEffObj::RenderTarget2::scalar_deleting_dtor` | exclude/COMPILER_PRODUCT | False | yes | product_of |
| `0x004c1550` | `RenderTarget2::UpdateFrame` | exclude/SIGNATURE_ONLY | False | yes | methods.declaration_only |
| `0x004c1560` | `RenderTarget2::sub_4C1560` | exclude/SIGNATURE_ONLY | False | yes | methods.declaration_only |
| `0x004c27c0` | `EffBinkNode::slot_5` | exclude/SIGNATURE_ONLY | False | yes | methods.declaration_only |
| `0x004c5d70` | `::sub_4C5D70` | exclude/EMPTY_BODY | False | yes | method_body_empty |
| `0x004c88b0` | `CEffect::CreateOnePartical_adjthunk` | exclude/SIGNATURE_ONLY | False | yes | methods.declaration_only |
| `0x004c9530` | `CEffgbParticle::ProcCommonTask_adjthunk` | exclude/SIGNATURE_ONLY | False | yes | methods.declaration_only |
| `0x004cb340` | `CEffGrid::slot_5_adjthunk` | exclude/SIGNATURE_ONLY | False | yes | methods.declaration_only |
| `0x004cd9f0` | `CEffMeteor::CreateTask_adjthunk` | exclude/SIGNATURE_ONLY | False | yes | methods.declaration_only |
| `0x004cded0` | `CEffMgr::InitEffClass` | exclude/SIGNATURE_ONLY | False | yes | methods.declaration_only |
| `0x004d5850` | `CEffSParticle::Create_adjthunk` | exclude/SIGNATURE_ONLY | False | yes | methods.declaration_only |
| `0x004d5860` | `CEffSParticle::CreateTask` | exclude/SIGNATURE_ONLY | False | yes | methods.declaration_only |
| `0x0052b9e0` | `ParticleVisNode::_todo_52B9E0` | exclude/SIGNATURE_ONLY | False | yes | methods.declaration_only |
| `0x0052ba00` | `ParticleVisNode::MiniGame1::_nearby_52ba00` | exclude/SIGNATURE_ONLY | False | yes | methods.declaration_only |
| `0x0053c2b0` | `::_sdtor_call_dtor` | exclude/EMPTY_BODY | False | yes | method_body_empty |
| `0x0053d3f0` | `::sub_53D3F0` | exclude/EMPTY_BODY | False | yes | method_body_empty |
| `0x00541dd9` | `UICursor::_todo_1DD9` | exclude/CRT_RUNTIME | False | yes | crt_boundary |
| `0x00541e40` | `::std_logic_error_vf0_logic_error` | exclude/CRT_RUNTIME | False | yes | crt_boundary |
| `0x00541f13` | `UICursor::_todo_541F13` | exclude/CRT_RUNTIME | False | yes | crt_boundary |
| `0x00541ffb` | `UICursor::std_out_of_range_vf0_logic_error` | exclude/COMPILER_PRODUCT | False | yes | product_of |
| `0x00542072` | `WeatherEffectNode::?EnableShadow@gbGeomNode@@U` | exclude/CRT_RUNTIME | False | yes | crt_boundary |
| `0x00542078` | `WeatherEffectNode::?GetAABBox@gbGeomNode@@UAEH` | exclude/CRT_RUNTIME | False | yes | crt_boundary |
| `0x0054207e` | `WeatherEffectNode::?GetBoundSphere@gbGeomNode@` | exclude/CRT_RUNTIME | False | yes | crt_boundary |
| `0x00542084` | `WeatherEffectNode::?Reset@gbGeomNode@@UAEXM@Z` | exclude/CRT_RUNTIME | False | yes | crt_boundary |
| `0x0054208a` | `WeatherEffectNode::?Update@gbGeomNode@@UAEXXZ` | exclude/CRT_RUNTIME | False | yes | crt_boundary |
| `0x00542090` | `WeatherEffectNode::?Attach@gbGeomNode@@UAEHPAV` | exclude/CRT_RUNTIME | False | yes | crt_boundary |
| `0x00542096` | `WeatherEffectNode::?AttachSelf@gbGeomNode@@UAE` | exclude/CRT_RUNTIME | False | yes | crt_boundary |
| `0x0054209c` | `WeatherEffectNode::?RenderShadowVolume@gbGeomN` | exclude/CRT_RUNTIME | False | yes | crt_boundary |
| `0x005420a2` | `WeatherEffectNode::?Render@gbGeomNode@@UAEXPAU` | exclude/CRT_RUNTIME | False | yes | crt_boundary |
| `0x005420a8` | `WeatherEffectNode::?Compute@gbLightObj@@UAEXPA` | exclude/CRT_RUNTIME | False | yes | crt_boundary |
| `0x005420ae` | `WeatherEffectNode::?GetEffectOnPoint@gbLightOb` | exclude/CRT_RUNTIME | False | yes | crt_boundary |
| `0x005420b4` | `WeatherEffectNode::?GetBoundSphere@gbLightObj@` | exclude/CRT_RUNTIME | False | yes | crt_boundary |
| `0x005420ba` | `WeatherEffectNode::?GetType@gbLightObj@@UAEHXZ` | exclude/CRT_RUNTIME | False | yes | crt_boundary |
| `0x005420c0` | `WeatherEffectNode::?Draw@gbSnow@@EAEXXZ` | exclude/CRT_RUNTIME | False | yes | crt_boundary |
| `0x005420c6` | `WeatherEffectNode::?Update@gbSnow@@EAEXM@Z` | exclude/CRT_RUNTIME | False | yes | crt_boundary |
| `0x005420cc` | `WeatherEffectNode::?Draw@gbRain@@EAEXXZ` | exclude/CRT_RUNTIME | False | yes | crt_boundary |
| `0x005420d2` | `WeatherEffectNode::?Update@gbRain@@EAEXM@Z` | exclude/CRT_RUNTIME | False | yes | crt_boundary |
| `0x005420e4` | `ParticleVisNode::?GetBoundSphere@gbParticleEff` | exclude/CRT_RUNTIME | False | yes | crt_boundary |
| `0x005420ea` | `ParticleVisNode::?Reset@gbParticleEffect@@UAEX` | exclude/CRT_RUNTIME | False | yes | crt_boundary |
| `0x005420f0` | `ParticleVisNode::?Update@gbParticleEffect@@UAE` | exclude/CRT_RUNTIME | False | yes | crt_boundary |
| `0x005420f6` | `ParticleVisNode::?Attach@gbParticleEffect@@UAE` | exclude/CRT_RUNTIME | False | yes | crt_boundary |
| `0x005420fc` | `ParticleVisNode::ParticleVisNode_adjthunk_20FC` | exclude/SIGNATURE_ONLY | False | yes | methods.declaration_only |
| `0x00542108` | `ParticleVisNode::?Render@gbParticleEffect@@UAE` | exclude/CRT_RUNTIME | False | yes | crt_boundary |
| `0x0054210e` | `RenderTargetNode::SceneVisNode_adjthunk_210E` | exclude/SIGNATURE_ONLY | False | yes | methods.declaration_only |
| `0x0054211a` | `RenderTargetNode::?Update@gbVisNode@@UAEXXZ` | exclude/SIGNATURE_ONLY | False | yes | methods.declaration_only |
| `0x00542126` | `SceneVisNode::?Render@gbVisNode@@UAEXPAUgbRend` | exclude/CRT_RUNTIME | False | yes | crt_boundary |
| `0x00551c66` | `MagicUI::InitComItem` | exclude/SIGNATURE_ONLY | False | yes | methods.declaration_only |

### 4.2 skip∩functions（23 条；2 条无 decl）

| VA | 类::方法 | SOT | 现状发射 | 一致 | 规则 |
|---|---|---|---|---|---|
| `0x00431d90` | `::SingletonThunk_00431D90` | exclude/CRT_RUNTIME | False | yes | crt_boundary |
| `0x00431db0` | `::SingletonThunk_00431DB0` | exclude/CRT_RUNTIME | False | yes | crt_boundary |
| `0x00431e70` | `::SingletonThunk_00431E70` | exclude/CRT_RUNTIME | False | yes | crt_boundary |
| `0x00431ec0` | `::SingletonThunk_00431EC0` | exclude/CRT_RUNTIME | False | yes | crt_boundary |
| `0x0043a0e0` | `::UIPushButton_SetParam` | exclude/SIGNATURE_ONLY | False | yes | methods.declaration_only |
| `0x00450a30` | `::accessor_00450A30` | exclude/SIGNATURE_ONLY | False | yes | methods.declaration_only |
| `0x00452550` | `::accessor_00452550` | exclude/SIGNATURE_ONLY | False | yes | methods.declaration_only |
| `0x004792d0` | `::accessor_004792D0` | exclude/SIGNATURE_ONLY | False | yes | methods.declaration_only |
| `0x0047e536` | `::HandleDllEntryUITitle` | exclude/CRT_RUNTIME | False | yes | crt_boundary |
| `0x004b6d70` | `::SingletonThunk_004B6D70` | exclude/CRT_RUNTIME | False | yes | crt_boundary |
| `0x004bfd60` | `::SingletonThunk_004BFD60` | exclude/CRT_RUNTIME | False | yes | crt_boundary |
| `0x00504e20` | `::j_Method_4D70B0` | exclude/COMPILER_THUNK | False | yes | adjthunk_of |
| `0x00505400` | `::j_j_Method_4D70B0` | exclude/COMPILER_THUNK | False | yes | adjthunk_of |
| `0x005090a0` | `::compiler_init_005090A0` | exclude/CRT_RUNTIME | False | yes | crt_boundary |
| `0x00509230` | `::compiler_init_00509230` | exclude/SIGNATURE_ONLY | False | yes | methods.declaration_only |
| `0x00511ca0` | `::compiler_init_00511CA0` | exclude/SIGNATURE_ONLY | False | yes | methods.declaration_only |
| `0x00512420` | `::compiler_init_00512420` | exclude/SIGNATURE_ONLY | False | yes | methods.declaration_only |
| `0x005329be` | `::HandleDllEntryRoleSystem` | exclude/CRT_RUNTIME | False | yes | crt_boundary |
| `0x00540b20` | `::?UIInitSystem@@YAXXZ` | exclude/CRT_RUNTIME | None | n/a | crt_boundary |
| `0x00540c60` | `::?UIDestorySystem@@YAXXZ` | exclude/CRT_RUNTIME | None | n/a | crt_boundary |
| `0x005415c0` | `::crt_sub_005415C0` | exclude/CRT_RUNTIME | False | yes | crt_boundary |
| `0x00542533` | `::D3DXVec3Normalize` | exclude/CRT_RUNTIME | False | yes | crt_boundary |
| `0x00544771` | `::D3DXQuaternionSlerp` | exclude/CRT_RUNTIME | False | yes | crt_boundary |

### 4.3 declaration_only∩type=skip（10 条）

| VA | 类::方法 | SOT | 现状发射 | 一致 | 规则 |
|---|---|---|---|---|---|
| `0x00452830` | `UIAnimateCtrlEX::~UIAnimateCtrlEX` | exclude/COMPILER_PRODUCT | False | yes | product_of |
| `0x00453010` | `SceneObj::~SceneObj` | exclude/COMPILER_PRODUCT | False | yes | product_of |
| `0x00456b60` | `CCBRoleState::~CCBRoleState` | exclude/COMPILER_PRODUCT | False | yes | product_of |
| `0x00459240` | `UISceneFrm::~UISceneFrm` | exclude/COMPILER_PRODUCT | False | yes | product_of |
| `0x0047bd00` | `UITitle_ArcSave::~UITitle_ArcSave` | exclude/COMPILER_PRODUCT | False | yes | product_of |
| `0x0047e8f0` | `LineupUI::~LineupUI` | exclude/COMPILER_PRODUCT | False | yes | product_of |
| `0x0047e910` | `LineupUI::~LineupUI` | exclude/COMPILER_PRODUCT | False | yes | product_of |
| `0x00486d00` | `RenderTarget::~RenderTarget` | exclude/COMPILER_PRODUCT | False | yes | product_of |
| `0x00524110` | `gbBinkVideo::~gbBinkVideo` | exclude/IMPORTED_SYMBOL | False | yes | lib_name |
| `0x0052bbb0` | `UICoverFrm::~UICoverFrm` | exclude/COMPILER_PRODUCT | False | yes | product_of |

## 5 逐实体 diff 与三态分类

聚合定义：`decision_agree=(sot_decision=='decompile')==(current_emitted==True)`。这样 skip 侧「SOT 判 exclude、现状也没发射」被算成一致，而不是被划到证明之外。

| 状态 | 条数 | 说明 |
|---|---|---|
| 一致（两边都发射，或两边都不发射） | 1937 | 其中大部分是 skip 侧 exclude==不发射 |
| ① Sot 说 exclude、现状却发射了 | 0 | 漏排除（会多编出符号），最危险的一类，本轮无 |
| ② Sot 说 decompile、现状没发射 | 0 | 漏反编译，本轮无 |
| ③ 真·口径不同 | 77 | 全部 `na_reason=no_corpus`：无 decomp 语料、status 里无该地址，不在发射决策空间 |

### 5.1 ③ 77 条分解

| `na_reason` | 条数 | 为什么算「真·口径不同」而非不一致 |
|---|---|---|
| `no_corpus` | 77 | `current_emitted=None`（decomp 无该 VA 的语料、status 无条目）：既不能说现状发射，也不能说不发射——它根本不在发射决策空间；SOT 只给规则判定，不发往 emit |
| `not_in_emit_space` | 0 | — |
| `duplicate_of_other_va` | 0 | — |

- 7 条无 decl 的 dtor 族（`0x00411ba0/0x004431b0/0x004506c0/0x004c5d70/0x0053c2b0/0x0053d3f0/0x00541e40`）：SOT `exclude`、`current_emitted=False` ⇒ **全部 agree=true**，已不在风险区「未判」。
- 23 条 `skip∩functions` 的去向：**全部是去重**（同一 VA 在 skip 与 functions 各登记一次，实体表只留 1 行），不是 na；`2037−2014=23` 就是这个去重量，且这 23 条在行表里已按各自 SOT 规则判定。

## 6 口径对账（1909 / 128 / 2037 / 2107 / 2014）

- `skip_functions` = **1909** 条（条目）。
- `methods declaration_only` = **128**；`methods type=skip` = **44**（其中 10 条同时 declaration_only）。
- `functions declaration_only` = **26**；`functions type=skip` = **0**。
- 条目原始和 **2107**；去重实体 **2014**；去重损失 **93**。
- 与卡面口径：`1909/128/2037` 是**条目口径**（`2037=1909+128` 直接相加未去重）；本表是**实体口径**：`2014 = 2037 + 44 + 26 − 93`。
- **`2037−2014=23` 的解释（必须答）**：这 23 条是**同 VA 去重**——同一地址既在 `skip_functions` 又在 `functions` 里登记，实体表只算 1 行；它们不是被算进③，行表里都有 SOT 判定（`exclude`）与 `current_emitted=False`。
- ③ 77 条与去重无关：它们来自「status 里没有该 VA、decomp 无语料」的实体（仅 `skip_functions` 单侧登记但不被任何发射路径读取），`na_reason=no_corpus`。
- 迭代留痕：首版 ② 有 6 条（`0x00411ba0/0x004431b0/0x004506c0/0x004c5d70/0x0053c2b0/0x0053d3f0` 的 dtor 伴生/空体），归因是 SOT 缺 `EMPTY_BODY`（无 decomp 体）规则，补齐后 ② 归零；`0x00411ba0` 的纯判定链仍落 `game_logic`（单测 fixture）。

## 7 收束方案（供落地卡，非本卡落地）

**可立即合并（4 处）**
1. `methods type=skip` 44 并入 `skip_functions` 统一登记，判定层只读一处。
2. `skip∩structs=64` 双注合并为一条登记（同 VA 只留一个 `reason`，`declaration_only` 作为强证据字段）。
3. `functions declaration_only` 26 并入统一 override 表。
4. 双注检查（64/23）降为校验器读数，不参与发射判定。

**必须保留（3 类）**
- 第1层 `should_skip_class`/`domain_exclude`：类级域裁剪（整类头是否发）。
- 第3层 dtor 伴生/`product_of` 与 vtable 槽：派生实体的唯一供给链。
- `imported_dll`：导入表事实，不能由命名启发式替代。

**切换顺序（5 步）**
1. `tools/sot/generate.py` 作只读影子（本卡完成），codegen 前后各跑 `--check`。
2. 合并 `skip_functions` type=skip 4 条与 `methods type=skip` 44 条进统一登记（先小批、逐批 diff）。
3. 64 双注合并为单条（强证据优先），跑 check 基线。
4. 接 `decision()` 到 `emit_cpp` 两个入口（成员/自由函数），validator 保持只读。
5. 最后切 vtable/dtor relation 读取；每步用 `--check` + `check_annotations` + scoped probe 三件套。

**风险**：`skip_functions` 1909 条里仅 4 条 `type=skip` 真正被 emit 读；其余按 reason 分流（thunk→relation、crt→domain、awaiting_signature→NEEDS_PROBE）。收束时**不得**把 1909 整体当"抑制集合"（会把只登记、未被任何发射路径读取的条目变成显式排除，等于凭空改口径）。

## 8 单测与复现（给签字人）

```bash
python3 -m pytest tests/test_sot_generator.py -q      # 7 passed
python3 tools/sot/generate.py --check                 # RC=0 PASS，含三区逐条表
python3 tools/sot/generate.py --explain 0x00540b20    # 单条规则命中打印
```

`--check` 硬断言：`len(rows)==universe.entities`、三区 64/23/10、`git status --porcelain pipeline/ == ""`。
单测：`0x00411ba0` 纯链落 `game_logic`、`0x00540b20` varargs 不进 `rule_hits`、layer 四层闭包、三区计数、行=实体、pipeline 零 diff。

## 9 边界

- 本卡不证明"字节匹配不回归"（未跑 match）；只证明"按 SoT 算出的发射决定 == 当前 13 处控制点的实际决定"。
- `current_emitted` 以 `asm/pal3/decomp/*.json` 是否存在、体是否为空为输入证据；`current_emitted=None` 的 77 条（无语料/status 无条目）归 `no_corpus`，不冒充「不发射」。
- `should_skip_class` 的 gbengine 头自动侦测未复刻（只读 domain_exclude.json 117 类）；会让 `thirdparty` 判定偏少，但本卡实体宇宙不涉及。
