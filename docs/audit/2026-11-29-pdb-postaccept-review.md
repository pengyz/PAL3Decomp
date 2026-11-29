# #95 复核：#92 验收后 §0c 地址空间判别与 §10/§11 结论撤回

- 复核人：对影（独立 QA）
- 复核时间：2026-11-29 14:0x（北京时间）
- 复核对象：`docs/audit/2026-11-29-real-pdb-vs-xml.md`（248 行，sha256 `c1ac5889…`；含 #101 四更正）、`data/pdb/pdb_v2_export.json`（sha256 `1a7e3037…`）、`data/status/pdb_real_vs_xml_20261129.json`（sha256 `ef5e2874…`）
- 结论摘要：**§0c 的核心判别（887/14）可原样复现、结论成立。#101 已按本报告把三处最小更正与 §11 20 条就地作废落到主文档（doc 248 行，c1ac5889…）；checklist①② 已由「部分通过」转为通过。**

## 逐项判定矩阵

| # | checklist 要求 | 复核结果 | 证据 |
|---|---|---|---|
| 1 | §0c 含 887 对同名配对、14 对地址相同（1.6%），附可复跑命令与两份地址来源说明 | **部分通过**：887/14 精确复现；但文档内无可复跑命令，且 §0c 有 2 处事实错误、1 处数字不符 | 见 §A、§B |
| 2 | §11 明写「PAL3A 侧素材，跨版本须先按 mangled 名映射，#88 不得直接当冲突候选池」；原「冲突 6 条」「未登记 20 条」均就地标注作废原因 | **部分通过**：mangled 映射警示与「冲突 6 条」作废在；20 条「未登记」仍以「未登记」列示，无「未登记 20 条作废」的就地说明 | 见 §C |
| 3 | `unresolved_width_vAs` 40 条、形如 `类::成员@偏移`、成员无 VA 已说明；158 与 sample/失败类型 top8 一致 | 通过 | 见 §D |
| 4 | 六个新 sha 重钉（doc 226 行、export、diff、export_pdb2、build_diff、README），并列与 rev5 的差异 | **通过（附锚点更正）**：六值可复算；doc 已非 226 行而是 240 行（§0c + #94 §12 所致），需按 240 行重钉 | 见 §E |
| 5 | `data/annotations/` 与 `original/` 零改动；diff JSON 若变须说明 generated_at vs 内容 | 通过（本卡未改；现存 M/未跟踪有明确归属） | 见 §F |

## A. §0c 核心数字：887 对 / 14 对，原样复现

复跑命令（在仓库根执行；纯 stdlib）：

```bash
python3 - <<'PY'
import json, glob
exp = json.load(open('data/pdb/pdb_v2_export.json'))
pdb = {}
for f in exp['functions']:
    c, n, va = f.get('class'), f.get('name'), f.get('va')
    if c and n and va:
        pdb[(c, n.split('::')[-1])] = int(va, 16)   # PDB name 含 Class:: 前缀，取裸方法名
pairs = same = 0
for fn in glob.glob('data/annotations/structs/*.json'):
    d = json.load(open(fn)); c = d.get('name')
    for addr, m in (d.get('methods') or {}).items():
        if not isinstance(m, dict): continue
        n = (m.get('name') or '').split('::')[-1]
        try: a = int(addr, 16)
        except ValueError: continue
        if (c, n) in pdb:
            pairs += 1
            same += (a == pdb[(c, n)])
print(pairs, same, round(same / pairs * 100, 2))
PY
```

本机输出：`887 14 1.58`（与文档 14/887=1.58% 一致）。

14 对地址相同（全部）：`PlayerAtt::CheckCurRV@0x43a690`、`NameSys::GetSys@0x43a770`、`UIProgressBar::SetRadiusWidth@0x4c6831`、`RoleCamera::SetPitch@0x4518fe`、`Comp_Donate::Reset@0x43a740`、`Average::Setsize@0x4e5410`、`scAsmDecoder::GetGlobalUserVar@0x4a1a7c`、`EquipUI::ControlDealBTWnd@0x5137ef`、`MagicUI::NextRole@0x55cce4`、`MagicUI::InitComItem@0x551c66`、`Scene::GetNumObj@0x456fc0`、`UIWnd::BringWindowToTop@0x4d5950`、`NavFaceLayer::GetVertexNum@0x452540`、`NavFaceLayer::GetVertexBuf@0x452560`。

来源说明（与文档一致）：
- 注解侧地址来自 `data/annotations/structs/*.json` 的 `methods` 键（PAL3.exe，2,170,880B；`objdump -h` 显示 `.text=0x1685d0`）。
- PDB 侧地址来自 `data/pdb/pdb_v2_export.json` 的 `va`（PAL3A 链接，DBI `.text VirtualSize=0x36fa76`，即 3,603,062B）。

## B. §0c 的三处证据问题（必须更正）

### B1. 「注解目录里没有 AStarPathFinder.json」不成立（`docs/audit/2026-11-29-real-pdb-vs-xml.md:55`）

实测：`data/annotations/structs/AStarPathFinder.json` **存在**（11,910B，2026-11-28 05:37），含 `OPEN/CLOSED/PATH/Stack/m_TestTimer` 等成员；但 `grep -c FindPath` 该文件 = 0，即**没有 `FindPath` 方法记录**（`AStarPathFinder::FindPath` 在 PDB/XML 有，在注解 methods 未登记）。
- 影响：该句作为「注解不在 PAL3A」的辅证被削弱（文件存在 ≠ 方法未登记）。
- 最小修法：改为「`AStarPathFinder.json` 存在但 `methods` 无 `FindPath` 记录；XML 中 `?FindPath@AStarPathFinder@@IAEHHHHH@Z` RVA `0x134fd` 与 PDB `AStarPathFinder::FindPath` `0x4134fd` 一致」。

### B2. PAL3/PAL3A 的 `.text` 数字写反（`:56`）

- 实测 `original/PAL3.exe`（2,170,880B）`.text` = `0x1685d0`（1,475,280B，`objdump -h original/PAL3.exe`）。
- 文档 §0b 已写 PAL3A.exe `.text VirtualSize=0x156c57`；§0c line56 却把这一个数标成「PAL3 .text」——两个标签互换。
- 正确写法应为：`PDB/PAL3A .text=0x36fa76（3.6MB）vs PAL3.exe .text=0x1685d0（1.47MB）；0x156c57 是 PAL3A.exe 的 .text（见 §0b）`。
- 影响：结论（容量差异 ⇒ 地址不可互换）仍成立，但证据句是错的，不能带着错误数字签收。

### B3. 「3536 个注解地址只有 83 个能在 XML 找到」未能复现（`:57`）

复跑（unique 注解地址 vs XML `<function address>` RVA）：

```bash
python3 - <<'PY'
import json, glob, xml.etree.ElementTree as ET
root = ET.parse('original/PAL3A.pdb.xml').getroot()
rvas = {int(f.get('address'), 16) for f in root.iter('function') if f.get('address')}
addrs = set()
for fn in glob.glob('data/annotations/structs/*.json'):
    d = json.load(open(fn))
    for k in (d.get('methods') or {}):
        try: addrs.add(int(k, 16))
        except ValueError: pass
hit = sum(1 for a in addrs if (a - 0x400000) in rvas)
print(len(addrs), hit)
PY
```

本机输出：`3536 71`（不是 83）。文档未给命令，83 的来源无法核对。
- 影响：这是「反例」而非核心判据，但数字不可复现就不能当证据写；请作者给出 83 的复跑命令，或改为 71 并说明口径（例如 XML 地址是否含 `0x400000` 基数、是否只取 `methods` 键）。

## C. §11 撤回状态

- `:193` 已写「下表 VA 是 PAL3A、注解是 PAL3；`当前注解现状` 列的 `未登记/注解 return=void` 按地址对号得出，跨二进制不成立；#88 不能直接把本表当冲突候选池」——checklist 要求的 mangled 映射警示**在**。
- `:226` 只写「原『冲突 6 条』作废」并给理由；**没有**「未登记 20 条作废」的就地说明。表中 20 行仍以「| 未登记 |」开头（`grep -c '^| 未登记'` = 20），读者仍会把它当现状。
- 最小修法：在 `:226` 同段补一句：「原『未登记 20 条』同样作废：该列是按 PAL3A 地址在 PAL3 注解里对号得到的『未登记』，跨二进制不成立；本表仅保留 PAL3A 侧签名素材。」（不要求删表，只要求就地标注。）
- 对 #88 的裁定：**不可以**直接引用 §11 的「冲突 6 条」与「未登记 20 条」作为冲突/缺口候选池；§11 只能作为「PAL3A 侧已知签名素材」，且必须先用 XML 的 PAL3A mangled 名在 PAL3 侧找到同名函数（按名字映射）后再比对。§10 的 `0x0041c710` 同样不得列为冲突（已是跨二进制地址碰撞）。

## D. `unresolved_width_vAs` 与 158

- `meta.counts.unresolved_width_vAs` 40 条、全部唯一；格式 `类::成员@偏移`；`unresolved_width_sample` 20 条。
- 40 条全部落在 158 条 `size=null` 成员集合内（0 条越界）；按 `类::成员` 回查 `classes[].data_members[].offset`，**40/40 偏移一致**。
- `unresolved_width=158`；失败 `type_index` top8：`0x403`×46、`0x470`×45、`0x422`×17、`0x420`×15、`0x474`×14、`0x421`×9、`0x440`×7、`0x412`×5，合计 **158**；全部 < `0x1000`（CV2.0 基本类型编码）。
- 成员无 VA 的解释（用 `类::成员@偏移` 标识）在导出件/文档已写明。

## E. 六个新 sha 重钉与 rev5 差异

| 文件 | rev5（已验收，#92 seq18） | 当前盘上件 | 差异原因 |
|---|---|---|---|
| `docs/audit/2026-11-29-real-pdb-vs-xml.md` | `253e1401…`（196 行） | `c1ac5889…`（**248 行**） | #92 加 §0c + §10/§11 更正、#94 加 §12（226→240）、#101 加三更正 + §14（240→248） |
| `data/pdb/pdb_v2_export.json` | `3ab71448…` | `1a7e3037…` | 新增 `meta.counts.unresolved_width_vAs` 40 条（字段增量）；其余计数同 |
| `data/status/pdb_real_vs_xml_20261129.json` | `49916823…` | `ef5e2874…` | `generated_at` 与 `inputs.pdb.sha`（1a7e30）变化；stats/dims/samples 未变（见 F） |
| `tools/pdb/export_pdb2.py` | `ddf490e6…` | `61259326…` | 发射 `unresolved_width_vAs`（40 条） |
| `tools/pdb/build_diff.py` | `5cadee17…` | `971e48e7…` | #94 副作用治理（默认 /tmp、--write） |
| `tools/pdb/README.md` | `bb84598a…` | `f18f4e46…` | #94 复跑纪律 |

sha 复算命令：`sha256sum docs/audit/2026-11-29-real-pdb-vs-xml.md data/pdb/pdb_v2_export.json data/status/pdb_real_vs_xml_20261129.json tools/pdb/export_pdb2.py tools/pdb/build_diff.py tools/pdb/README.md`。

锚点更正：checklist④ 的「doc(226 行)」是 seq23 的时点值；#94 加 §12、#101 加更正后已是 **248 行**，重签请以 248 行为准（否则按 226 行核会误判）。

## F. 无越界与 diff JSON 变动说明

- 本评审**未运行** launch/apply/export/codegen/probe/match，未改 `data/annotations/`、`original/`、`data/pdb/pdb_v2_export.json`。
- `data/annotations/structs/UIScenePanel.json`（mtime 12:24）、`UITitle_YXXX.json`（13:02）与 `data/annotations/archive/gbBinkVideo_retired_20261125.json` 均为 #87/#121 等既有改动，早于本卡（14:00 后）活动；非本卡写入。
- `original/PAL3A.pdb` 未跟踪、mtime 2004-07-04，未改；`original/PAL3A.pdb.xml` 无 M。
- `data/status/pdb_real_vs_xml_20261129.json` 当前 `generated_at=2026-11-29T13:23:05+08:00`、sha `ef5e2874…`：内容维度（classes 1060/1057/1251、members 8520/7779/8673、24 样本）与 #92 rev5 复核值一致；本次未重跑 `build_diff.py`，其 sha/mtime 变动归 #92/#94 的复跑与还原，不是本卡内容改动。

## 结论

- 核心判别成立：**annotations=PAL3、PDB=PAL3A，地址不可对号；887 对中仅 14 对同址（1.58%）**，#88 不得用 §11 冲突/未登记条目。
- #101 已落地 B1/B2/B3/C 四处更正（doc 248 行 `c1ac5889…`）：AStarPathFinder.json 实存、.text 0x1685d0/0x36fa76、3536→71、§11 20 行逐行【作废】+§14 更正记录。checklist①② 由「部分通过」转为**通过**；③④⑤维持通过（④ doc 行数按 248 重锚）。
- 本评审文档只负责取证，不代改主文档；主文档更正由 #101 承接并已验收。
