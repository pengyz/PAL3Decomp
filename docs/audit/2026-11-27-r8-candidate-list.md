# R8 立项建议：剩余洞面 top 类 × 依赖 × 首批候选

- 卡：`tsk_01M8DN7H6KMS27HRSY626R`（只读，写面 `docs/audit/`）
- 生成时间：2026-11-27 12:47（本机）
- 数据源：`data/status/struct_holes_20261125.json`，**mtime 2026-11-27 12:08:13**，`_meta`：**196 类 / 938 洞 / 213,754 B**
- 口径：洞字节为 v3 对齐感知口径（成员间/尾部 pad 扣除后仅溢出计洞；多态类 vptr 槽 [0,4) 豁免；零洞类不入 census）。本文所有比例按 213,754B 计，不引用 #100 旧快照。
- 性质：只读盘点与排序；未改 annotation、未跑管线。**本清单不重复普查**（CCCTData 见 §4）。

## §0 一分钟结论

1. 剩余洞面不是均匀分布：**top-8 类占 126,380B（59.1%）**，top-4 占 90,822B（42.5%）。按 hole_bytes 直接派卡会先撞上三类“不是缺成员”的类（MagicUI 合成类应删、CG_UI 无实例、DealData 尺寸矛盾）。
2. **可以立刻开卡的是四类**：`CCBRoleState`（#76 已有 A 级尺寸证据）、`UIScenePanel`（唯一 alloc `push 379Ch` + ctor）、`CCBUIPanel`（唯一 alloc `push 5660h` + ctor）、`MainEquipUI`（唯一 alloc `push 33070h` + ctor）。它们都有“分配立即数唯一 + ctor 已定位”，缺的是逐段写点，不是实例前提。
3. 首批建议 **5 张**：CCBRoleState（尺寸修正）→ UIScenePanel → CCBUIPanel → MainEquipUI → UITitle。理由见 §3：证据成熟度优先，先做“改尺寸/删借来成员”这类可一次验收的，再做逐段填洞。
4. 已收口类（R6/R7 九类）不重开、不列入候选表；其残留洞由各自验收报告定论，本文不再重复列数（§5 仅声明）。
5. CCCTData 按 #111 的 NO-GO **不进入本清单，也不进首批**（§4）。

## §1 剩余洞面 top-12（逐类一行）

| # | 类 | 洞B | 类尺寸 | 洞率 | 段 | 类型 | 证据三证 | 入口（asm/文件） | 依赖 | 难度 |
|---|---:|---:|---:|---:|---:|---|---|---|---|---|
| 1 | `MagicUI` | 44,652 | 267,300 | 16.7% | 16 | **删类/并类**（非填洞） | 无 alloc、无 vtables、无 ctor | #7：`docs/specs/2026-11-26-r5-magicui-identity-verdict.md` 判“C 合成类应删” | 需先决定成员归并到哪个真实类；**blocked** | 高 |
| 2 | `CG_UI` | 18,492 | 39,240 | 47.1% | 31 | 身份裁决 | 无 alloc/ctor/vtable；注解 0 methods | 预检文档 `docs/ui-inventory/2026-11-27-r7-candidate-class-preflight.md` §2.2（`push 9948h` 0 命中） | 需证 `sub_5232B0` 的 `esi` 类型 + `m_pBuyUI@0x55cc` 写点；**blocked** | 高 |
| 3 | `DealData` | 17,260 | 833,340 | 2.1% | 1 | 尺寸/身份裁决 | 无 alloc；全局 `dword_8ACD40` 仅 **200,096B**，与注解 833,340 差 633,244 | 预检文档 §2.3：ctor `sub_457260` 零调用，方法全用全局 this | 需先裁“833,340 从哪来”；**blocked** | 高 |
| 4 | `UIScenePanel` | 10,418 | 14,232 | **73.2%** | 28 | 填洞（先修尺寸） | **部分**：alloc `asm:123205 push 379Ch` 全库唯一；`asm:123213 call sub_44BA60`；注解 0x3798 比 alloc 少 4B | `sub_44BA60`（ctor）、`sub_44C120 CreateSettingsUI` | 无外部依赖；需 28 段写点扫描 + size 0x3798→0x379C | 中 |
| 5 | `MainEquipUI` | 10,148 | 209,008 | 4.9% | 40 | 填洞 | **部分**：alloc `asm:183233 push 33070h` 全库唯一；`asm:183241 call sub_479300` | `sub_479300`（ctor）、`sub_479890 InitMainEquipUI` | 无外部依赖；40 段较多，需先按访问点聚类 | 中高 |
| 6 | `PalScriptMgr` | 8,741 | 9,516 | **91.9%** | 57 | 身份/实例 | 无 alloc 立即数；ctor `sub_431E60` 只有 `.data:005801A8` 的 vtable/数据引用 | `sub_431E60`、`OpenSCE`、`Destroy` | 需先证实例形式（全局/单例/嵌入）；**blocked** | 高 |
| 7 | `ScriptSystem` | 8,446 | 8,704 | **97.0%** | 20 | 尺寸/实例 | `push 2200h` 全库 **7 次**（与 RoleSystem 等同尺寸），不能唯一锚定 | `Render@0x40C630`、`Init@0x41EFA0` | 需按 ctor/全局地址区分同尺寸类；**blocked** | 高 |
| 8 | `UITitle` | 8,223 | 9,520 | **86.4%** | 19 | 填洞（内嵌对象） | **部分**：无独立 alloc；UIGameFrm 在 `+0x1394` 处初始化该成员（`asm:122552 lea ecx,[esi+1394h]`→`call sub_44ADE0`=InitRoles；ctor 为 `sub_44AB90`），跨度 `0x1394+0x2530=0x38C4` 与下一成员吻合 | `sub_44AB90`（ctor）、`sub_44ACE0`（dtor 写 0x56AFD4） | 依赖 #87 已确认的 UIGameFrm 边界（已完成） | 中高 |
| 9 | `CCBRoleState` | 6,483 | 22,224 | 29.2% | 27 | **尺寸修正 + 成员归还** | **已有（A 级）**：#76 已证真 size **20,568**（`asm:118489 push 5058h` 唯一，ctor `sub_456AB0` 末写 0x5054）；注解仍 22,224，多 1,656B 是借来的 23 员 | `docs/audit/2026-11-27-ccbrolestate-ctor-bound.md`（#76）；`sub_456AB0`/`sub_456C20` | 无外部依赖；需决定 23 员迁往 CCBUIPanel/PropUI | 中 |
| 10 | `CCBUIPanel` | 6,288 | 22,112 | 28.4% | 18 | 填洞 | **部分**：alloc `asm:123627 push 5660h` 全库唯一；`asm:123635 call sub_4460D0`；#76 已用 0x5660 收口 | `sub_4460D0`（ctor）、`sub_443190`/`sub_44BA60` 的调用点 | 无外部依赖 | 中 |
| 11 | `RoleSystem` | 5,522 | 8,704 | 63.4% | 26 | 尺寸/实例 | 同 `ScriptSystem`：`push 2200h` ×7，不能唯一锚定；全局 `g_RoleSystemMain` 存在 | globals `g_RoleSystemMain`、`g_RoleSystemExtra0/1` | 需先证主实例大小与 ctor；**blocked** | 高 |
| 12 | `UITitle_QCYM` | 5,140 | 17,676 | 29.1% | 7 | 身份/填洞 | 无 alloc、无 ctor；仅 1 method（`HandleDeviceLostC@0x529BE0`） | 注解 9 员；与 `UITitle` 同族但布局未证 | 需先找 ctor/实例（疑似 UITitle 变体）；**blocked** | 中高 |

> 复核命令见 §6。洞字节、尺寸、段数均来自上述 census 文件；alloc 行号用 `grep -n "push <size>h" original/PAL3.exe.asm` 实测。

## §2 依赖分栏（为什么有些类现在不能开）

### 2.1 可直接开（实例/尺寸锚已够）

| 类 | 已有锚 | 还缺什么 | 可开的卡 |
|---|---|---|---|
| `CCBRoleState` | #76：alloc 唯一 + ctor 写界 + 23 员归属已判 | 只缺“改注解 + 成员迁移”的实施与 loop 验收 | 尺寸修正卡（22,224→20,568，删/迁 23 员） |
| `UIScenePanel` | alloc 唯一 + ctor 已定位 | 28 段洞的写点/消费点 | 尺寸 0x3798→0x379C + 洞段落位卡 |
| `CCBUIPanel` | alloc 唯一 + ctor 已定位 | 18 段洞的写点/消费点 | 洞段落位卡 |
| `MainEquipUI` | alloc 唯一 + ctor 已定位 | 40 段洞的写点/消费点 | 洞段落位卡 |
| `UITitle` | UIGameFrm `+0x1394` 内嵌跨度（#87） | 19 段洞的写点/消费点 | 洞段落位卡 |

### 2.2 blocked（依赖未满足，不能直接开）

| 类 | 阻塞条件 | 放行条件（可执行动作） |
|---|---|---|
| `MagicUI` | #7 判“合成类应删”，但成员尚未归并 | 先出“MagicUI 成员 → 真实类”归并表 + 删类方案；通过后再执行删除（需 loop） |
| `CG_UI` | 无 alloc/ctor/vtable，无实例证据 | 回溯 `sub_5232B0` 的 `esi` 类型；查 `[esi+55CCh]` 精确写点（`grep -nE "\[esi\+55CCh\]"`）；二者有一即可开身份卡 |
| `DealData` | 注解 833,340 与全局 200,096 矛盾 | `git log -p data/annotations/structs/DealData.json` 找来源；按 `m_ManagerData@0xC72DC` 的 `st_Manager` 重算；定谁对 |
| `PalScriptMgr` | 实例形式未证（ctor 只在 `.data` 引用） | 找 ctor 的 `new`/静态对象地址；若无 alloc，按全局/单例建模（先证数据区） |
| `ScriptSystem` | `push 2200h` ×7，尺寸不唯一 | 用 ctor 地址/全局地址区分 7 个同尺寸类；确认 `ScriptSystem` 的实际分配点 |
| `RoleSystem` | 同 `ScriptSystem` | 先证 `g_RoleSystemMain` 的容量与 ctor；与 `ScriptSystem` 分表 |
| `UITitle_QCYM` | 无 ctor/实例 | 先找 `HandleDeviceLostC` 的 this 来源；若为 UITitle 变体，先证继承/表 |
| `PathObj` | `push 1C28h` 落在 UIGameFrm jumptable case 5，未证是该类 | 追 case 5 的 ctor 调用与 store 槽位；证不了则先做实例卡 |
| `CameraCtrl` | `push 0FF8h` 出现 2 次（非唯一） | 两个分配点各自 ctor/宿主对照，确认哪一个是 `CameraCtrl` |
| `CEffMgr` | 无 alloc，ctor `sub_4CE100` 被调用 2 次（可能双实例/全局） | 先证实例形式与容量；再看 front hole `0x0–0x91C` 是什么 |
| `UICoverFrm` | 无 alloc；ctor 已定位 | 找构造点（`sub_52BA10` 的调用者）与宿主槽位；有宿主即可开填洞卡 |

### 2.3 top-12 之外的 blocked 补充（只给阻塞条件，不排首批）

| 类 | 洞B | 类尺寸 | 阻塞条件 |
|---|---:|---:|---|
| `PathObj` | 3,048 | 7,208 | `push 1C28h` 落在 UIGameFrm jumptable case 5，未证是该类；需追 ctor/store 槽位 |
| `CameraCtrl` | 3,467 | 4,088 | `push 0FF8h` 出现 2 次（非唯一）；需两个分配点各自 ctor/宿主对照 |
| `CEffMgr` | 2,348 | 43,312 | 无 alloc；ctor `sub_4CE100` 被调用 2 次（双实例/全局未定） |
| `UICoverFrm` | 2,932 | 14,952 | 无 alloc；需找 `sub_52BA10` 的调用者与宿主槽位 |

## §3 首批候选（5 张，排序理由）

排序权重：**证据成熟度 > 可闭合字节 > 每段成本**。先做“锚已够、改完可一次验收”的，避免又开成“边普查边猜”。

| 顺序 | 候选卡 | 范围 | 预期收益 | 为什么排这里 | 风险 |
|---|---|---|---|---|---|
| 1 | `CCBRoleState` 尺寸修正 + 23 员归还 | 22,224→20,568；删/迁 1,656B 借来成员 | 洞面至少 −1,656B；23 员归属一并落定，避免后续 CCBUIPanel/PropUI 重复解释 | #76 已有 A 级三证，是唯一“证据已闭合、只差实施”的类；成本最低 | 成员迁移涉及 CCBUIPanel/PropUI，需 loop；迁移错会碰字节 |
| 2 | `UIScenePanel` 尺寸 + 洞段落位 | 0x3798→0x379C；28 段/10,418B | 洞率 73.2%，top 里密度最高；修 4B 尺寸同时消掉尾部假洞 | alloc 唯一 + ctor 已定位；28 段虽多但段短，适合做“逐段表”样板 | 无 oracle，写点证据要自己扫；尺寸 +4 可能改变尾部洞口径 |
| 3 | `CCBUIPanel` 洞段落位 | 18 段/6,288B | 与 #76 共用 0x5660 边界证据，边际取证成本最低 | 刚在 #76 里用过它的 0x55C8–0x565C/0x5060–0x50A0 区间，上下文热 | 18 段需逐段回 asm；避免把 CCBRoleState 借来的成员又落回来 |
| 4 | `MainEquipUI` 洞段落位 | 40 段/10,148B | 绝对洞面第二（可开类里）；alloc 唯一 | 40 段最多，成本高于 2/3，但价值也最高；适合排在第 2/3 之后 | 段多易漏；需先聚类再逐段落 |
| 5 | `UITitle` 洞段落位 | 19 段/8,223B | 洞率 86.4%，UIGameFrm 内嵌跨度已由 #87 钉死 | 依赖已满足；但资产语义多，成本略高于 2/3 | 内嵌对象，写点常以 `[esi+1394h+...]` 出现，需先换算基址 |

**不放进首批**：
- `MagicUI`（44,652B 最大，但方向是删类，不是填洞；先归并再删，否则会把合成类的假洞当真洞填）。
- `CG_UI`/`DealData`（top-3/top-2，但都 blocked 在实例/尺寸前提；先开“身份/尺寸”小卡，不直接开填洞卡）。
- `PalScriptMgr`/`ScriptSystem`/`RoleSystem`（高洞率但实例/尺寸不唯一；先证锚）。
- `UITitle_QCYM`（5,140B 单尾洞，但无 ctor；先找实例）。

## §4 与 #111 的承接

- #111 结论 **NO-GO：不再为 CCCTData 开新一轮普查**，改走正名/并档。本文遵守：**候选表不含 CCCTData，首批也不含**；其后续卡（S2/S3 正名、S1 字段复核、B4 并档）由 #111 报告另行排序，不混进本清单。
- 不矛盾点：本文的“剩余洞面”是 census 213,754B（已扣除 R7 四类 63,380B 与 CCCTData interim 430,256B 的账面归零）；CCCTData 已无 census 条目，不在 top 表内。
- 若有人把 CCCTData 的 430,256B 加回“剩余洞面”，会得到 644,010B 的错误口径；本清单只认 213,754B。

## §5 已收口类不进入本清单

R6/R7 已收口的九类——`PropUI`、`MainPropUI`、`EquipUI`、`LineupUI`、`SwordUI`、`SkillUI`、`SaleUI`、`UITitle_JDHY`、`UIGameFrm`——**均不列入候选表，也不在首批**；其残留洞不再重开（各卡报告已定论）。本节仅作声明，不重复列数字，避免下一轮按 hole_bytes 误排。

## §6 复现命令（只读）

```bash
cd /home/peng/workspace/PAL3Decomp
# 1) top 类（洞字节降序）
python3 - <<'PY'
import json
d=json.load(open('data/status/struct_holes_20261125.json'))
for c in sorted(d['classes'], key=lambda x:-x['hole_bytes'])[:15]:
    print(c['cls'], c['hole_bytes'], c['size'], c['total_holes'], c['members'])
PY

# 2) 分配立即数唯一性（示例）
grep -n "push    379Ch" original/PAL3.exe.asm   # UIScenePanel: 123205
grep -n "push    5660h" original/PAL3.exe.asm   # CCBUIPanel: 123627
grep -n "push    33070h" original/PAL3.exe.asm  # MainEquipUI: 183233
grep -n "push    5058h" original/PAL3.exe.asm   # CCBRoleState: 118489（#76）

# 3) 已收口类不重开（核对残留）
python3 - <<'PY'
import json
d={c['cls']:c for c in json.load(open('data/status/struct_holes_20261125.json'))['classes']}
for n in ['PropUI','SwordUI','LineupUI','UITitle_JDHY','UIGameFrm']:
    print(n, d.get(n,{}).get('hole_bytes'))
PY
```

## §7 只读自证

- 本卡仅新增本文件；`data/annotations/`、`pal3/src/`、`data/status/` 无本卡改动。
- 未跑 loop/apply/export/codegen/probe/census；未重开任何已完成卡。
