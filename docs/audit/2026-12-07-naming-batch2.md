# 命名债第二批：N27 落地 + N28 补依据（#530）

## 0. 基线与收工

```text
开工 2026-12-07T13:47：N27 74 / N28 215；check 0 new+17 frozen/45 warnings
收工 2026-12-07T14:00：N27 62 / N28 167；check 0 new+17 frozen/45 warnings PASS
```

N27 净降 12（删除 9 个伪方法 + 3 条改名）；N28 降 48（40 条补 note + 8 个后缀名伪方法随删除消失）。

## 1. N27 74 条裁决与动作

完整 74 条逐条表见 `docs/audit/2026-12-07-naming-n27-n28.md` §1（上一批已给 A/B/C 判定）。本批只处理其中能给出二进制真值的 12 条；其余 62 条仍为字段占位，无访问点/无字段语义，按命名铁律不造名。

### 1.1 改名（3 条）

| 类 | key | 旧名 | 新名 | 证据 |
|---|---|---|---|---|

| Actor | 0x004b72c0 | _todo_004B72C0 | SetDefaultSpeedThunk | 0x4B72C0 `e9 0b000000 jmp 0x4B72D0`；0x4B72D0=Actor::SetDefaultSpeed 真体；无栈调整转发桩 |
| UICursor | 0x00541f13 | _todo_541F13 | ~UICursor（dtor+deleting，product_of 0x541E40） | `push esi;mov esi,ecx;call 0x541EB9;test [esp+8],1;call 0x541D10;mov eax,esi;ret 4` |
| UITextArea | 0x68 | m_todo_68 | m_frameStorage | 0x444F9B/0x445033/0x4450F9/0x445780 四处 `lea reg,[this+0x68]` 后 call 0x445EA0（memset 0x44B）；HideAll 把首 dword 当 UIWnd* 传给 MoveWindow |

### 1.2 删除伪方法（9 条，不动布局）

| 类 | key | 旧名 | 删除理由 |
|---|---|---|---|
| ParticleVisNode | 0x0052b9a0 | _todo_52B9A0 | 静态 atexit 注册：置 0x189598E 位后 push 0x401800/call atexit，不读 this |
| ParticleVisNode | 0x0052b9e0 | _todo_52B9E0 | 全局初始化：`mov eax,[0x5707BC];mov [0x17AF044],eax;ret`，不读 this |
| ParticleVisNode | 0x0052ba00 | _todo_52BA00 | 全局初始化：读 [0x5707BC] 乘2 写 [0x17AF040]，不读 this |
| SceneVisNode | 0x0052b9a0 | _todo_52B9A0 | 与 ParticleVisNode 同址同体（identity owners 双列），非两个类方法 |
| SceneVisNode | 0x0052b9e0 | _todo_52B9E0 | 同上，静态全局初始化 |
| SceneVisNode | 0x0052ba00 | _todo_52BA00 | 同上，静态全局初始化 |
| Actor | 0x00532a20 | _todo_00532A20 | 转发到 0x532A30：读 flt 0x5708AC、乘2 写 0x17B02E8，全程不用 this ⇒ 自由全局助手，非 Actor 方法 |
| UIListBox | 0x004a9870 | _todo | 体 max_offset=400040 > UIListBox size72（注解自记 misattrib），非 UIListBox 方法 |
| gbGfxManager | 0x00010000 | _todo_010000 | 0x10000 是 PE 头/映射起点，不是类方法；类 size1520 且无此成员 |

### 1.3 为什么未达 ≥15

N27 剩余 62 条全部是**字段占位**（ARC_RoleAtt 2、PalScript 2、PalScriptSlotStateOverlay 4、tagCombatTaskData 35、tagFormationSceneState 4、tagRoleActionState 14、tagRoleSystemData 7、tagStageRoleData 2 等，去重计 62）。上一批已核：这些偏移无本类 identity 函数访问、ctor 也不写，属未触达区；没有字段语义就不能把 `_todo_` 换成新占位或臆造名。本批能证的 12 条已全部落地，第 15 条在本卡数据里不存在，需另开“从代码/数据结构反推未访问字段语义”卡。

## 2. N28 40 条补依据

判定标准：后缀与当前 key/VA 低段一致=地址依据成立（仍不改名）；后缀是旧 IDA 偏移、当前离线不一致=待证，写明缺什么。不得只补数字后缀。

| 类 | 段 | key | 现名 | 判定 | name_note 摘要 |
|---|---|---|---|---|---|
| OpenSceneFile | known_members | 0x0 | _tail_000 | 地址一致 | N28依据补(2026-12-07)：后缀0x000与 VA/偏移 0x0 低段一致，地址依据成立；语义用途待证据。 |
| MvcController | known_members | 0x0 | _tail_000 | 地址一致 | N28依据补(2026-12-07)：后缀0x000与 VA/偏移 0x0 低段一致，地址依据成立；语义用途待证据。 |
| EffMultiPassNode | known_members | 0x0 | _tail_000 | 地址一致 | N28依据补(2026-12-07)：后缀0x000与 VA/偏移 0x0 低段一致，地址依据成立；语义用途待证据。 |
| PalScriptMgr | known_members | 0x64 | m_nTodo_060 | 待证 | N28待证(2026-12-07)：后缀0x060是旧 IDA 偏移，当前 key=0x64 不等于该值；缺当前地址依据与字段语义/访问点，未改名。 |
| PalScriptMgr | known_members | 0x68 | m_nTodo_064 | 待证 | N28待证(2026-12-07)：后缀0x064是旧 IDA 偏移，当前 key=0x68 不等于该值；缺当前地址依据与字段语义/访问点，未改名。 |
| PalScriptMgr | known_members | 0x6c | m_nTodo_068 | 待证 | N28待证(2026-12-07)：后缀0x068是旧 IDA 偏移，当前 key=0x6c 不等于该值；缺当前地址依据与字段语义/访问点，未改名。 |
| PalScriptMgr | known_members | 0x70 | m_nTodo_06C | 待证 | N28待证(2026-12-07)：后缀0x06C是旧 IDA 偏移，当前 key=0x70 不等于该值；缺当前地址依据与字段语义/访问点，未改名。 |
| PalScriptMgr | known_members | 0x74 | m_nTodo_070 | 待证 | N28待证(2026-12-07)：后缀0x070是旧 IDA 偏移，当前 key=0x74 不等于该值；缺当前地址依据与字段语义/访问点，未改名。 |
| PalScriptMgr | known_members | 0x78 | m_nTodo_074 | 待证 | N28待证(2026-12-07)：后缀0x074是旧 IDA 偏移，当前 key=0x78 不等于该值；缺当前地址依据与字段语义/访问点，未改名。 |
| PalScriptMgr | known_members | 0x7c | m_nTodo_078 | 待证 | N28待证(2026-12-07)：后缀0x078是旧 IDA 偏移，当前 key=0x7c 不等于该值；缺当前地址依据与字段语义/访问点，未改名。 |
| PalScriptMgr | known_members | 0x80 | m_nTodo_07C | 待证 | N28待证(2026-12-07)：后缀0x07C是旧 IDA 偏移，当前 key=0x80 不等于该值；缺当前地址依据与字段语义/访问点，未改名。 |
| PalScriptMgr | known_members | 0xcc | m_nTodo_0C8 | 待证 | N28待证(2026-12-07)：后缀0x0C8是旧 IDA 偏移，当前 key=0xcc 不等于该值；缺当前地址依据与字段语义/访问点，未改名。 |
| PalScriptMgr | known_members | 0xf9 | m_nTodo_0F5 | 待证 | N28待证(2026-12-07)：后缀0x0F5是旧 IDA 偏移，当前 key=0xf9 不等于该值；缺当前地址依据与字段语义/访问点，未改名。 |
| PalScriptMgr | known_members | 0xfb | m_nTodo_0F7 | 待证 | N28待证(2026-12-07)：后缀0x0F7是旧 IDA 偏移，当前 key=0xfb 不等于该值；缺当前地址依据与字段语义/访问点，未改名。 |
| PalScriptMgr | known_members | 0x11c | m_nField_0118 | 待证 | N28待证(2026-12-07)：后缀0x0118是旧 IDA 偏移，当前 key=0x11c 不等于该值；缺当前地址依据与字段语义/访问点，未改名。 |
| PalScriptMgr | known_members | 0x11e | m_nTodo_11A | 待证 | N28待证(2026-12-07)：后缀0x11A是旧 IDA 偏移，当前 key=0x11e 不等于该值；缺当前地址依据与字段语义/访问点，未改名。 |
| PalScriptMgr | known_members | 0x120 | m_nTodo_11C | 待证 | N28待证(2026-12-07)：后缀0x11C是旧 IDA 偏移，当前 key=0x120 不等于该值；缺当前地址依据与字段语义/访问点，未改名。 |
| PalScriptMgr | known_members | 0x16c | m_nField_0168 | 待证 | N28待证(2026-12-07)：后缀0x0168是旧 IDA 偏移，当前 key=0x16c 不等于该值；缺当前地址依据与字段语义/访问点，未改名。 |
| PalScriptMgr | known_members | 0x1a8 | m_nField_01A4 | 待证 | N28待证(2026-12-07)：后缀0x01A4是旧 IDA 偏移，当前 key=0x1a8 不等于该值；缺当前地址依据与字段语义/访问点，未改名。 |
| PalScriptMgr | known_members | 0x27c | m_nTodo_278 | 待证 | N28待证(2026-12-07)：后缀0x278是旧 IDA 偏移，当前 key=0x27c 不等于该值；缺当前地址依据与字段语义/访问点，未改名。 |
| PalScriptMgr | known_members | 0x778 | m_nTodo_774 | 待证 | N28待证(2026-12-07)：后缀0x774是旧 IDA 偏移，当前 key=0x778 不等于该值；缺当前地址依据与字段语义/访问点，未改名。 |
| PalScriptMgr | known_members | 0x7d4 | m_nField_07D0 | 待证 | N28待证(2026-12-07)：后缀0x07D0是旧 IDA 偏移，当前 key=0x7d4 不等于该值；缺当前地址依据与字段语义/访问点，未改名。 |
| PalScriptMgr | known_members | 0x940 | m_nTodo_93C | 待证 | N28待证(2026-12-07)：后缀0x93C是旧 IDA 偏移，当前 key=0x940 不等于该值；缺当前地址依据与字段语义/访问点，未改名。 |
| Math | known_members | 0x0 | _tail_000 | 地址一致 | N28依据补(2026-12-07)：后缀0x000与 VA/偏移 0x0 低段一致，地址依据成立；语义用途待证据。 |
| NPC | known_members | 0xe0 | m_nTodo_0E0 | 地址一致 | N28依据补(2026-12-07)：后缀0x0E0与 VA/偏移 0xe0 低段一致，地址依据成立；语义用途待证据。 |
| EffectInfo | known_members | 0xc | _bbb | 待证 | N28待证(2026-12-07)：后缀0xbbb是旧 IDA 偏移，当前 key=0xc 不等于该值；缺当前地址依据与字段语义/访问点，未改名。 |
| Iostream_init | known_members | 0x0 | _tail_000 | 地址一致 | N28依据补(2026-12-07)：后缀0x000与 VA/偏移 0x0 低段一致，地址依据成立；语义用途待证据。 |
| MatrixStack | known_members | 0x0 | _tail_000 | 地址一致 | N28依据补(2026-12-07)：后缀0x000与 VA/偏移 0x0 低段一致，地址依据成立；语义用途待证据。 |
| MiniGame2Scene | known_members | 0x0 | _tail_000 | 地址一致 | N28依据补(2026-12-07)：后缀0x000与 VA/偏移 0x0 低段一致，地址依据成立；语义用途待证据。 |
| InputSystem | known_members | 0x0 | _tail_000 | 地址一致 | N28依据补(2026-12-07)：后缀0x000与 VA/偏移 0x0 低段一致，地址依据成立；语义用途待证据。 |
| PalScript | known_members | 0xd8 | m_nTodo_0D8 | 地址一致 | N28依据补(2026-12-07)：后缀0x0D8与 VA/偏移 0xd8 低段一致，地址依据成立；语义用途待证据。 |
| PalScript | known_members | 0x728 | _todo_730 | 待证 | N28待证(2026-12-07)：后缀0x730是旧 IDA 偏移，当前 key=0x728 不等于该值；缺当前地址依据与字段语义/访问点，未改名。 |
| CCBSystem | methods | 0x00515f30 | Initialize_5F30 | 地址一致 | N28依据补(2026-12-07)：后缀0x5F30与 VA/偏移 0x00515f30 低段一致，地址依据成立；语义用途待证据。 |
| CCBSystem | methods | 0x00515f80 | Initialize_5F80 | 地址一致 | 从 decomp 推断 / N28依据补(2026-12-07)：后缀0x5F80与 VA/偏移 0x00515f80 低段一致，地址依据成立；语义用途待证据。 |
| CCBSystem | methods | 0x00515fd0 | Initialize_5FD0 | 地址一致 | 从 decomp 推断 / N28依据补(2026-12-07)：后缀0x5FD0与 VA/偏移 0x00515fd0 低段一致，地址依据成立；语义用途待证据。 |
| ExternalStatistics | known_members | 0x0 | _tail_000 | 地址一致 | N28依据补(2026-12-07)：后缀0x000与 VA/偏移 0x0 低段一致，地址依据成立；语义用途待证据。 |
| MvcViewport | known_members | 0x0 | _tail_000 | 地址一致 | N28依据补(2026-12-07)：后缀0x000与 VA/偏移 0x0 低段一致，地址依据成立；语义用途待证据。 |
| MeshFxCreator | known_members | 0x0 | _tail_000 | 地址一致 | N28依据补(2026-12-07)：后缀0x000与 VA/偏移 0x0 低段一致，地址依据成立；语义用途待证据。 |
| MiniGame1 | known_members | 0x0 | _tail_000 | 地址一致 | N28依据补(2026-12-07)：后缀0x000与 VA/偏移 0x0 低段一致，地址依据成立；语义用途待证据。 |
| NameSys_NAMEFLAG | known_members | 0x0 | _tail_000 | 地址一致 | N28依据补(2026-12-07)：后缀0x000与 VA/偏移 0x0 低段一致，地址依据成立；语义用途待证据。 |

合计 40 条；其中地址一致 18 条、待证 22 条；N28 计数 215→167（40 notes + 8 删除的后缀名）。

## 3. 门禁与边界

```text
check 2026-12-07T14:00: 0 new errors + 17 frozen(advisory), 45 warnings — PASS
N27 74→62（-12）; N28 215→167（-48，不升）
```

- `binary_size`/offset：删除的都是 methods（非布局成员）或 `m_todo_68` 改名；7 个类 binary_size 与备份 `/tmp/n530/*.json` 逐项相同（Actor820、UICursor64、UITextArea192、ParticleVisNode8、SceneVisNode8、UIListBox72、gbGfxManager1520）。
- 旧名残留（QA 复验口径）：本卡未重跑 codegen，生成头仍含旧名——`pal3/src/Misc/UITextArea.h:22`（m_todo_68）、`pal3/src/Misc/ParticleVisNode.h:30`（_todo_52B9A0）、`pal3/src/Role/Actor.h:198`（_todo_004B72C0），另有 archive JSON 中的考古字符串；重跑 codegen 后消失。
- `git status` 的 structs 下另有其他成员并发改动（#524/#527 等），非本卡写入；本卡实际 touched 25 个 JSON + 本 doc。
- 未跑 codegen/probe/match；census 由 lead 窗口复跑。


## 7. 独立复验与待裁口径（2026-12-07）

- QA 白砚 rev3 复验：N27=62、N28=167、N26=0（直接调 `check_annotations.naming_rule_checks`）；`check` 尾行 `0 new errors + 17 frozen(advisory), 45 warnings — PASS`；窗口内 25 个 struct JSON + doc；9 条方法删除/3 条改名与文档一致；25 文件 `binary_size`=HEAD=`/tmp/n530`，成员集合/offset 零变化；`globals.json`、`s4_baseline.json` 早于本卡未动；N28 40/40 note 全中，表外 0；二进制抽验 0x4B72C0/0x541F13/0x52B9A0/0x532A20/0x444F9B 与文档一致。
- 唯一未通过项：卡面 A 桶 ≥15，本批实际全部可证项 **12**（上一批 A=7 + 本批新证 5）。剩余 62 条经 QA 逐条核对均为 `known_members` 字段占位，11-29 census `access_sites=0`。
- 待 lead 书面口径：A 按“12 条 + 计数下降”改判；B 另开“未访问字段语义反推”卡；C 给可落地清单/新证据源。本卡不重复提交，避免同一条再次打回。
