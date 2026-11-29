# PDB 利用度独立复算（#89）：三态重算、member 抽样与 XML 保真度

> 本文件由对影独立复算，方法与脚本不复用拆骨 #88 的中间产物；命令可原样复跑。
> 生成时间：2026-11-29；输入：`original/PAL3A.pdb.xml`（53,099,659B）、`data/pdb/pdb_export.json`（11,628,898B）、`data/annotations/structs/*.json`（928 个）。

## 0. 结论速览

| 项 | 数值 |
|---|---|
| PDB class 条目 / 唯一名 | 1251 / 1078 |
| PDB 有效条目（size>0 且 data_members 非空） | 841 |
| 注解 struct 类 | 928 |
| 三态：两者都有 / PDB 独有 / 注解独有 | 667 / 174 / 261 |
| XML `bitfield=` 命中 | 0 |
| 函数 return_type 为空 | 3913 / 11412（34.29%） |
| 函数有参数 / 无参数 | 4782 / 6630 |
| 抽样 25 类裁决 | PDB无有效成员（不可比） 2，一致 14，偏移差 8，宽度差 1 |

**一句话判断**：XML 能支撑「类名 + 类尺寸 + 成员偏移」三类吸收；不能支撑「位域 + 返回类型 + 参数类型（无参不可区分）」三类吸收。`pdb_export.json` 的 1251 条里有 173 条重复（全为 std:: 模板实例）、118 条 size=0、300 条 members 空，统计时必须单列，不能算作「PDB 已覆盖」。

## 1. 独立三态重算

口径：

- 以 `pdb_export.json.classes` 的唯一类名为 PDB 侧；`size=0` 或 `data_members=[]` 的条目不进「有效覆盖」，单列在 §1.2。
- 以 `data/annotations/structs/*.json` 的 `name` 为注解侧；成员从 `known_members` 的十六进制键取偏移。
- 三态按唯一类名做集合运算，不用 `#88` 的任何产物。

复现命令（把下面整段存为 `/tmp/qa89/audit.py`，在仓库根目录 `python3 /tmp/qa89/audit.py`）：

```python
import json,glob,os,collections
anno={}
for p in glob.glob("data/annotations/structs/*.json"):
    d=json.load(open(p)); n=d.get("name") or os.path.basename(p)[:-5]
    anno[n]={"size":d.get("binary_size"),"members":{int(k,0):v for k,v in (d.get("known_members") or {}).items()}}
pdb=json.load(open("data/pdb/pdb_export.json"))
by=collections.defaultdict(list)
for c in pdb["classes"]: by[c["name"]].append(c)
valid={n:max(cs,key=lambda c:(c.get("size") or 0,len(c.get("data_members") or []))) for n,cs in by.items()}
valid={n:c for n,c in valid.items() if (c.get("size") or 0)>0 and (c.get("data_members") or [])}
p,a=set(valid),set(anno)
print(len(pdb["classes"]),len(by),len(p),len(a),len(p&a),len(p-a),len(a-p))
```

实测输出与四数：`1251 1078 841 928 667 174 261`；三态四列为：PDB 有效 841、注解 928、两者都有 667、PDB 独有 174、注解独有 261。

### 1.2 被排除的 PDB 条目（不能计入覆盖）

| 类别 | 条数 |
|---|---|
| `size=0` | 118 |
| `data_members=[]` | 300 |
| 重名条目（std:: 模板实例） | 173 |

口径说明：三类有交集（size=0 的类通常也 members 空），故不要求相加等于总数；逐条明细见 `pdb_classes_total - pdb_unique_names = 173` 与 `valid` 过滤逻辑。

## 2. member 级抽样（25 类）

逐类核「PDB 偏移/宽度 vs 注解偏移/宽度」，三态=一致 / 偏移差 / 宽度差；`PDB无有效成员` 是额外单列的不可比态（该类在 XML 里没有可用的 Member 条目）。

| 类 | PDB size | 注解 size | PDB成员 | 注解成员 | 裁决 | 差异示例 |
|---|---|---|---|---|---|---|
| `UIStatic` | 160 | 152 | 21 | 18 | 偏移差 | off 0x0,0x98,0x9c |
| `UIListBox` | 1288 | 72 | 24 | 1 | 偏移差 | off 0x48,0x4c,0x50,0x1c0,0x1c4 |
| `PropUI` | 29384 | 29056 | 76 | 95 | 偏移差 | off 0x164,0x168,0x178,0x190,0x1f4 |
| `CEffSParticle` | 100 | 100 | 11 | 11 | 一致 |  |
| `CEffTrackSParticle` | 116 | 116 | 4 | 4 | 一致 |  |
| `CEffExplosive` | 4288 | 4288 | 32 | 32 | 一致 |  |
| `Scene` | 1094164 | 493156 | 18 | 18 | 偏移差 | off 0x0,0x4,0x8,0xc,0x80 |
| `Actor` | 596 | 820 | 7 | 118 | 偏移差 | off 0x4,0x8,0xc,0x1c,0x20 |
| `CCBStageCam` | 6272 | 6272 | 9 | 9 | 一致 |  |
| `MainEquipUI` | 205068 | 209008 | 80 | 76 | 偏移差 | off 0x31d24,0x31e7c,0x31fd4,0x31fd8 |
| `ARC_ArcBrief` | 80 | 80 | 4 | 4 | 一致 |  |
| `ARC_ArcHeader` | 220 | 220 | 14 | 14 | 一致 |  |
| `ARC_ArcLocaleRole` | 28 | 28 | 2 | 2 | 一致 |  |
| `ARC_ArcMsic` | 162476 | 552 | 17 | 17 | 宽度差 | off 0x128: unsigned char[162177] vs unsigned char[256] |
| `ARC_ComboAttack` | 632 | 632 | 12 | 12 | 一致 |  |
| `ARC_FightItem` | 800 | 800 | 28 | 28 | 一致 |  |
| `ARC_FightSkill` | 760 | 760 | 28 | 28 | 一致 |  |
| `ARC_Inventory` | 40 | 40 | 4 | 4 | 一致 |  |
| `ARC_MonsterStar` | 16 | 16 | 4 | 4 | 一致 |  |
| `ARC_OutFile` | 160 | 160 | 9 | 9 | 一致 |  |
| `CCBStage` | 673992 | 672040 | 28 | 17 | 偏移差 | off 0x0,0x4,0x8,0xc,0x10 |
| `UIRoleDialog` | 720 | 1368 | 13 | 14 | 偏移差 | off 0x48,0x70,0xf0,0x130,0x194 |
| `CCBUIPanel` | 0 | 22112 | 0 | 11 | PDB无有效成员（不可比） |  |
| `UIScenePanel` | 0 | 14236 | 0 | 100 | PDB无有效成员（不可比） |  |
| `UIWnd` | 68 | 68 | 10 | 10 | 一致 |  |

裁决分布：PDB无有效成员（不可比） 2，一致 14，偏移差 8，宽度差 1。

### 2.1 五个代表类的原文对照

**UIStatic**（XML `original/PAL3A.pdb.xml:30322`；PDB size / 注解 size = 160 / 152）

```xml
        <class name="UIStatic" length="0xa0" >
            <member name="UIWnd" datatype="UIWnd" offset="0x0" kind="Unknown" length="0x44" />
            <member name="UIStatic::SetTextWidth" datatype="void *" offset="0x0" kind="Unknown" length="0x19" />
            <member name="UIStatic::SetBK2" datatype="void *" offset="0x0" kind="Unknown" length="0xd2" />
```
注解 `data/annotations/structs/UIStatic.json`：`binary_size=152`，前 3 个 known_members：0x44=pDebugTex(gbTexture *); 0x48=m_align(int); 0x4c=m_ratiow(float)

**UIListBox**（XML `original/PAL3A.pdb.xml:34085`；PDB size / 注解 size = 1288 / 72）

```xml
        <class name="UIListBox" length="0x508" >
            <member name="UIWnd" datatype="UIWnd" offset="0x0" kind="Unknown" length="0x44" />
            <member name="UIListBox::SetDefaultSel" datatype="void *" offset="0x0" kind="Unknown" length="0xf2" />
            <member name="UIListBox::GetItemPos" datatype="void *" offset="0x0" kind="Unknown" length="0x50" />
```
注解 `data/annotations/structs/UIListBox.json`：`binary_size=72`，前 3 个 known_members：0x44=m_selcolor(gbColorQuad)

**PropUI**（XML `original/PAL3A.pdb.xml:35143`；PDB size / 注解 size = 29384 / 29056）

```xml
        <class name="PropUI" length="0x72c8" >
            <member name="UIFrameWnd" datatype="UIFrameWnd" offset="0x0" kind="Unknown" length="0x48" />
            <member name="bkWndX" datatype="int" offset="0x48" kind="Member" length="0x0" />
            <member name="bkWndY" datatype="int" offset="0x4c" kind="Member" length="0x0" />
```
注解 `data/annotations/structs/PropUI.json`：`binary_size=29056`，前 3 个 known_members：0x48=bkWndX(int); 0x4c=bkWndY(int); 0x50=m_ListWidth(int)

**Actor**（XML `original/PAL3A.pdb.xml:28884`；PDB size / 注解 size = 596 / 820）

```xml
        <class name="Actor" length="0x254" >
            <member name="Actor::Reset2Msg" datatype="void *" offset="0x0" kind="Unknown" length="0x7e" />
            <member name="Actor::IsAction" datatype="void *" offset="0x0" kind="Unknown" length="0x27" />
            <member name="Actor::GotoAction" datatype="void *" offset="0x0" kind="Unknown" length="0x130" />
```
注解 `data/annotations/structs/Actor.json`：`binary_size=820`，前 3 个 known_members：0x0=m_actarray_type(char); 0x4=m_actarray_begin(Actor *); 0x8=m_actarray_end(Actor *)

**Scene**（XML `original/PAL3A.pdb.xml:29909`；PDB size / 注解 size = 1094164 / 493156）

```xml
        <class name="Scene" length="0x10b214" >
            <member name="Scene::CanGoTile" datatype="void *" offset="0x0" kind="Unknown" length="0x32c" />
            <member name="Scene::CanGoTile" datatype="void *" offset="0x0" kind="Unknown" length="0x46" />
            <member name="Scene::CanGoTile" datatype="void *" offset="0x0" kind="Unknown" length="0x48e" />
```
注解 `data/annotations/structs/Scene.json`：`binary_size=493156`，前 3 个 known_members：0x84=m_geomnode(gbGeomNode *); 0x88=m_lights(gbVisNode *); 0x8c=m_aabb(gbAABBox)

## 3. XML 保真度四条

**① `bitfield=` 是否零命中**：`grep -c "bitfield=" original/PAL3A.pdb.xml` → **0**。结论：PDB 导出完全没有位域信息，annotation 里任何位域标注都不可能有 PDB 证据。

**② `<function>` 的返回类型空值比例**：XML 的 `<function>` 标签没有任何 `return_type` 属性（`grep -c "return_type=" ...` → 0）；`pdb_export.json` 的 `return_type` 从 mangled name 还原，其中 **3913 / 11412（34.29%）为空串**。结论：返回类型只能从 mangling 猜，空串那部分无法吸收。

**③ 函数参数「有/无」计数**：`parameters` 非空 **4782**、空 **6630**（合计 11412）。结论：XML/JSON 不区分「真 0 参」与「未导出参数」，签名吸收必须标「参数未知」，不能把 0 参当事实。

**④ class 唯一名/重名/空成员**：1251 条 → 唯一名 1078、重名 173（全为 std:: 模板实例）、size=0 118 条、`data_members=[]` 300 条。结论：统计「PDB 覆盖」必须先去重并排除空条目，否则会把 173 条模板与 418 条空壳算成覆盖。

## 4. 与 #88 的对账表

待 #88 产出普查 JSON 后补：三态四数、抽样裁决分布、冲突条数逐项 diff，并写明「一致 / 我方更严 / 拆骨更高 / 口径不同及原因」。本卡允许分两次提交，第二次只补本节。

## 5. 只读与边界

- 本卡只写 `docs/audit/2026-11-29-pdb-utilization-audit-verify.md` 与 `data/status/pdb_coverage_census_verify_20261129.json`。
- 未跑 apply/export/codegen/match；未改 `data/annotations`、`s4_baseline.json`、`compile_baseline.json`、`check_baseline_errors.json`。
- 抽样里发现的「注解 size 小于 PDB size」不是本卡结论，只作为 #88/后续吸收的输入：UIStatic 152/160、UIListBox 72/1288、PropUI 29056/29384、Actor 820/596（注解更大）、Scene 493156/1094164。

### 5.1 禁改证据（原样输出）

```
$ git status --porcelain -- data/annotations data/status/s4_baseline.json data/status/compile_baseline.json
 M data/annotations/structs/CCBRoleState.json
 M data/annotations/structs/UIScenePanel.json
?? data/annotations/archive/gbBinkVideo_retired_20261125.json
```

归因（都不是本卡）：
- `CCBRoleState.json` mtime 12:00:39，diff 内容是 #121 的「F4 地址式伪名退回留白」name_note（+15/−10）。
- `UIScenePanel.json` mtime 12:05:39，diff 是 #87 的 UIScenePanel 编译错修复工作（+1083/−1056）。
- `archive/gbBinkVideo_retired_20261125.json` 是未跟踪的退役归档文件，非本卡产物。

本卡产物仅两件：本文件 + `data/status/pdb_coverage_census_verify_20261129.json`（均 `??`/新建）。`s4_baseline.json`、`compile_baseline.json` 无改动。
