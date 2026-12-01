# MagicUI 44,652B（16 处）洞的逐洞定界与可建模性判定（#186 修订版）

- 卡片：#186（Task `tsk_01M8N9J7M41D6185NEBPXJ`），零落地审计。
- 前作：`docs/audit/2026-11-30-magicui-holes.md`（#110）+ `data/status/magicui_holes_20261130.json`，同 16 洞。**本文件在其结论上重做逐洞判据列，并逐条对账**（§5）。
- 数据：`data/status/struct_holes_20261125.json` MagicUI 行（size=267300/members=76/hole_bytes=44652/total_holes=16）；`data/annotations/structs/MagicUI.json`；`data/status/_disasm_cache.txt`；`asm/pal3/decomp/MagicUI_*.json`；`asm/pal3/function_identity.json`（判归属）。
- JSON：`data/status/magicui_holes_20261202.json`（16 条逐洞记录，sha256 `216608383b94248cf6a293b266b09d8db9dfc01bd97cfd392d9690e0281c6151`），由 §6 生成器产出。

## 0. 开工现场（原文，2026-11-30 12:18 采）

```text
--- ps -ef | grep -E "cli.py|idat|compare_pal3|probe_compile"
peng     1677662 1677097  0 12:14 ?        00:00:00 /usr/bin/python3 pipeline/cli.py match
peng     1677663 1677662  0 12:14 ?        00:00:00 /usr/bin/python3 /home/peng/workspace/PAL3Decomp/pipeline/compare_pal3.py --flags /nologo /TP /c /W3 /O2 /Ob2 /Oi /Ot /Oy /GF /Gy /GX /GR /MT /Gd
--- git status --porcelain data/annotations/
 M data/annotations/globals.json
 M data/annotations/structs/CEffGroupNode.json
 M data/annotations/structs/CEffObj.json
 M data/annotations/structs/EffBinkNode.json
 M data/annotations/structs/MagicUI.json
 M data/annotations/structs/ParticleVisNode.json
 M data/annotations/structs/RenderTargetNode.json
 M data/annotations/structs/UI3DModelNode.json
 M data/annotations/structs/UICursor.json
?? data/annotations/archive/gbBinkVideo_retired_20261125.json
--- mtime registry
2026-11-30 01:28:15.923795505 +0800 data/status/struct_holes_20261125.json
--- structs mtimes
-rw-rw-r-- 1 peng peng   4986 2026-11-30_10:47:40 data/annotations/structs/CEffGroupNode.json
-rw-rw-r-- 1 peng peng   6775 2026-11-30_10:55:34 data/annotations/structs/CEffObj.json
-rw-rw-r-- 1 peng peng   4915 2026-11-30_10:50:20 data/annotations/structs/CPK.json
-rw-rw-r-- 1 peng peng   5784 2026-11-30_10:55:31 data/annotations/structs/CScreenModeNode.json
-rw-rw-r-- 1 peng peng   2914 2026-11-30_10:47:40 data/annotations/structs/EffBinkNode.json
-rw-rw-r-- 1 peng peng  27857 2026-11-30_10:47:40 data/annotations/structs/MagicUI.json
-rw-rw-r-- 1 peng peng   4153 2026-11-30_10:55:27 data/annotations/structs/PalScriptBlendTimer.json
-rw-rw-r-- 1 peng peng   7734 2026-11-30_10:47:41 data/annotations/structs/ParticleVisNode.json
-rw-rw-r-- 1 peng peng   5234 2026-11-30_10:47:41 data/annotations/structs/RenderTargetNode.json
-rw-rw-r-- 1 peng peng   7894 2026-11-30_10:47:41 data/annotations/structs/UI3DModelNode.json
-rw-rw-r-- 1 peng peng   8230 2026-11-30_10:47:41 data/annotations/structs/UICursor.json
```

- 说明：`pipeline/cli.py match` 与 `compare_pal3.py` 进程属**他卡**（12:14 起，本次只读取证不依赖 pal3/src 生成物）；registry mtime=2026-11-30 01:28:15；`data/annotations/structs` 的 8 项 M 的 mtime 均 10:47–10:55，早于本卡（12:05 起），归属他卡并发；`MagicUI.json` mtime 10:47:40，本卡未改它。

## 1. 结论

- 三态：**可建模为数组 0 / 可建模为结构 10 / 证据不足 6**；16 洞合计 44,652B 与 registry 一致。
- 可带来字节收益的只有两族：**UIListBox 7×1,216B + MUIDialog 3×96B = 8,800B**；其余 35,852B 在拿到类内访问证据前不建模。
- **本卡首版（0/16/0）撤回**：它把「缺口 ÷ 元素个数」得到 932/160/1216 等值，写成「改 5 个尺寸洞即归零」；但 932×35、160×5 的整除只是算术巧合，类内机器码给出的是 300B（SkillData）、344B（UIParticle）、4132B（m_RoleState），与该摊法冲突（§5.2）。
- 首版引用的四条 VA 均非 MagicUI 类内：`0x4c3d90` 属 `CEffCylinder`（其 binary_size 恰为 4292，是它自己的 `new`）、`0x519d05` 属 `CCBUICtrl`、`0x486af5/0x486b8` 属 `RenderTarget`、`0x4a1623` 属 `MUIDialog` 自身方法。本版只把**类内**指令当 A 级，跨类 VA 一律注明归属且只作旁证。
- UIListBox 的 1,216B 尾区有**类内 A 级**取址/读写（§3.1），是本次唯一比旧审计更强的证据：旧文引的 `0x486af5/0x486b05` 其实在 `RenderTarget` 里（`function_identity`：0x486af5∈0x4867f0 RenderTarget），本版换成 `0x48b2f4/0x48b2fa/0x48b311/0x48b323/0x48b335`（均在 `MagicUI::InitUILayout` 0x48a390–0x48b34a 内）。

## 2. 逐洞表（每洞一行）

| 洞 | start | end | bytes | 前一成员 | 后一成员 | 类内访问 | 三态 | 字节收益 |
|---|---|---|---:|---|---|---|---|---|
| H00 | 0x25d8 | 0xa544 | 32,620 | `m_RoleSkill` (SkillData[7][5]) @0x24c | `pStateUI` (StateUI *) @0xa544 | 读写 | insufficient | 0（证据不足，先取证） |
| H01 | 0xbe6c | 0xbecc | 96 | `m_DlgEx` (MUIDialog) @0xb964 | `m_btnPar` (UIParticle[16][7]) @0xbecc | 00 | modelable_struct | **+96B** |
| H02 | 0x1be4c | 0x1c1cc | 896 | `m_btnPar` (UIParticle[16][7]) @0xbecc | `m_btnPar2` (UIParticle[16][7]) @0x1c1cc | 取址 | insufficient | 0（证据不足，先取证） |
| H03 | 0x2c14c | 0x2c4cc | 896 | `m_btnPar2` (UIParticle[16][7]) @0x1c1cc | `m_btnParRc` (tagRECT[7]) @0x2c4cc | 取址 | insufficient | 0（证据不足，先取证） |
| H04 | 0x2ca58 | 0x2cab8 | 96 | `m_Dlg` (MUIDialog) @0x2c550 | `m_Msg` (MUIDialog) @0x2cab8 | 00 | modelable_struct | **+96B** |
| H05 | 0x2cfc0 | 0x2d020 | 96 | `m_Msg` (MUIDialog) @0x2cab8 | `m_DlgMsg` (DLG_MSG) @0x2d020 | 00 | modelable_struct | **+96B** |
| H06 | 0x329e4 | 0x32d04 | 800 | `m_Role` (m_RoleState[5]) @0x2d930 | `m_Ctrlbtn` (UIButton[7]) @0x32d04 | 读写 | insufficient | 0（证据不足，先取证） |
| H07 | 0x336b4 | 0x33b74 | 1,216 | `ml_SpeList` (UIListBox) @0x3366c | `ml_FengList` (UIListBox) @0x33b74 | 读写 | modelable_struct | **+1,216B** |
| H08 | 0x33bbc | 0x3407c | 1,216 | `ml_FengList` (UIListBox) @0x33b74 | `ml_LeiList` (UIListBox) @0x3407c | 读写 | modelable_struct | **+1,216B** |
| H09 | 0x340c4 | 0x34584 | 1,216 | `ml_LeiList` (UIListBox) @0x3407c | `ml_ShuiList` (UIListBox) @0x34584 | 读写 | modelable_struct | **+1,216B** |
| H10 | 0x345cc | 0x34a8c | 1,216 | `ml_ShuiList` (UIListBox) @0x34584 | `ml_HuoList` (UIListBox) @0x34a8c | 读写 | modelable_struct | **+1,216B** |
| H11 | 0x34ad4 | 0x34f94 | 1,216 | `ml_HuoList` (UIListBox) @0x34a8c | `ml_TuList` (UIListBox) @0x34f94 | 读写 | modelable_struct | **+1,216B** |
| H12 | 0x34fdc | 0x3549c | 1,216 | `ml_TuList` (UIListBox) @0x34f94 | `ml_SuangList` (UIListBox) @0x3549c | 读写 | modelable_struct | **+1,216B** |
| H13 | 0x354e4 | 0x359a4 | 1,216 | `ml_SuangList` (UIListBox) @0x3549c | `m_TopFrame` (UIStatic) @0x359a4 | 读写 | modelable_struct | **+1,216B** |
| H14 | 0x3b614 | 0x3b754 | 320 | `m_parRainbow` (UIParticle[8][5]) @0x35ad4 | `m_parRise` (UIParticle[8][5]) @0x3b754 | 取址 | insufficient | 0（证据不足，先取证） |
| H15 | 0x41294 | 0x413d4 | 320 | `m_parRise` (UIParticle[8][5]) @0x3b754 | `m_parRc` (tagRECT[5]) @0x413d4 | 取址 | insufficient | 0（证据不足，先取证） |

「类内访问」列口径：**读写** = 类内指令对该成员区段有 load/store；**取址** = 类内 `lea`/`&` 取该子对象基址但未直接读写洞内字节；**00** = 类内无任何位移访问。三态见 §2.1。

### 2.1 三态定义与判据

- **可建模为结构**：缺口恰好是某个已知类型对象的尾部（该类型尺寸被低估），且有「相邻同类型成员间距 = 该类型目标尺寸」的排布证据。
- **可建模为数组**：能给出连续下标访问（基址+步长+次数）且缺口 = 次数×(真元素尺寸−注解尺寸)。本卡 0 处。
- **证据不足**：类内访问与「补类型尺寸」的摊法冲突，或根本没有类内访问；保持洞不建模。

## 3. 两族可建模证据

### 3.1 UIListBox 7×1,216B（H07–H13）— 类内 A 级

- 7 个成员基址按 0x508 递增：`0x3366c, 0x33b74, 0x3407c, 0x34584, 0x34a8c, 0x34f94, 0x3549c`；后一成员 `m_TopFrame`@`0x359a4` = `0x3549c+0x508`。注解 UIListBox=72，尾区 = 1288−72 = 1,216。
- 类内直接访问（`MagicUI::InitUILayout`，0x48a390–0x48b34a）：
  - `0x48b2f4 mov edx,DWORD PTR [esi+0x33d48]`（= ml_FengList@0x33b74 + **0x1D4**，读）
  - `0x48b2fa lea ecx,[esi+0x33d48]`、`0x48b311 lea ecx,[esi+0x33c18]`（+**0xA4**）、`0x48b323 lea ecx,[esi+0x33cb0]`（+**0x13C**）、`0x48b335 lea ecx,[esi+0x33de0]`（+**0x26C**）
  - 四个位移 164/316/468/620 全部 >72 且 <1288 ⇒ 二进制把该对象当 1288B 用。
- 反编译同源：`InitUILayout` 里 `UICaption::SetEnable((UICaption *)((char *)&this->ml_FengList + 164/316/620), …)`、`(*((_DWORD *)&this->ml_FengList + 117))(...)`（+468）。
- 元素个数：7 个相邻成员各 1 个对象、类内无下标访问 ⇒ 落地形态是「UIListBox 类型尺寸 72→1288，7 个成员偏移顺延」，不是数组。
- 旧审计引用的 `0x486af5/0x486b05` 在 `RenderTarget`（0x4867f0）内，**不作为本族证据**；本族改用上面的类内 VA。

### 3.2 MUIDialog 3×96B（H01/H04/H05）— B 级

- 三处间距都是 1384：`m_DlgEx→m_btnPar`、`m_Dlg→m_Msg`、`m_Msg→m_DlgMsg`；注解 MUIDialog=1288，尾区 96。
- 跨类旁证：`Comp_DonateUI.json` 3 对、`MainEquipUI.json` 2 处、`CG_UI.json` 6 对，相邻 MUIDialog 间距均为 1384。
- **缺 A 级**：类内没有对 96B 尾区的直接位移访问；`0x4a1623 mov al,[esi+0x554]` 是 `MUIDialog` 自身方法（function_identity：0x4a1623∈0x4a1620 MUIDialog），只能证 MUIDialog≥1365，不能证 MagicUI 里这 3 个成员的尺寸。落地前需 IDA 回读或运行期确认。

## 4. 字节收益排序（只列有证据的）

| 序 | 洞 | 收益 | 证据等级 | 落地形态 |
|---|---|---:|---|---|
| 1 | H07–H13（7 处） | **8,512B** | A（类内位移）+B（间距/PDB） | UIListBox 72→1288，7 成员顺延 |
| 2 | H01/H04/H05（3 处） | **288B** | B（间距+跨类） | MUIDialog 1288→1384 |
| — | H00 | 0 | 反证 | 需先证 SkillData 真尺寸；类内步长 300B |
| — | H02/H03/H14/H15 | 0 | 反证 | 需先定 344 vs 592 的粒子步长 |
| — | H06 | 0 | 反证 | 4132 步长已闭合，800B 不是 m_RoleState 尾部 |

## 5. 与旧审计（#110）的逐条对账

| 项 | 旧审计（2026-11-30） | 本卡 | 处理 |
|---|---|---|---|
| 总结论 | 数组 0 / 结构 10 / 证据不足 6 | 同 | **采纳**，首版 0/16/0 撤回 |
| H00 SkillData | 类内 `v67 += 75`（dword）⇒ 步长 300B；35×40=1,400B 可补，其余 31,220B 无访问 | 同（类内 decomp `UpdateViewListItems` 0x48b8f0） | 保持证据不足；不再用 932×35 |
| H02/H03/H14/H15 UIParticle | 类内 `v5 += 344` 循环 8 次，与 592 冲突 | 同（类内 decomp `InitUILayout` 0x48a390） | 保持证据不足 |
| H06 m_RoleState | `0x48a141 mov [esi+0x323d8],edi` = m_Role[4]，4132 闭合 | 同（RefreshAndLayout 0x48a010 内） | 保持证据不足；不用 160×5 |
| H01/H04/H05 MUIDialog | 可建模结构（B，缺 A） | 同 | 采纳，标 B |
| H07–H13 UIListBox | 可建模结构；证据引 `0x486af5/0x486b05`（实为 RenderTarget） | 同结论，**换类内 VA** `0x48b2f4/fa/0x48b311/323/335` | 证据升级为 A |
| UIListBox 1208 vs 1288 | 未裁决（本卡首版引 `0x519d05 push 0x4b8`） | 该 VA 属 `CCBUICtrl`，是它自己的 `new(1208)`，与 MagicUI 无关 | **撤回该冲突**；MagicUI 侧只剩 72 vs 1288 一条 |
| 240B 残差 | 不存在（binary_size 267300 自闭合） | 同 | 无需处理 |

## 5.5 与 MainEquipUI / PropUI 的碎片分布横向对照

| 类 | 洞数 | 洞字节 | 最大单洞 | ≤32B 的小洞 | 形态 |
|---|---:|---:|---:|---|---|
| MagicUI（本卡） | 16 | 44,652 | **32,620（73.1%）** | 0 | **单块大**：一个 H00 占七成，其余 15 洞多为 96–1,216B 的类型尺寸残差 |
| MainEquipUI（#115/#125） | 40 | 10,148 | 4,940 | 32 条合计 256B | 碎片型：洞多但单洞小 |
| PropUI（#131） | 45 | 18,652 | 9,516 | 23 条合计 208B | 混合型：前几洞大、尾部碎 |

**一句话结论**：MagicUI 不是「碎片多」，而是 **单块大**（H00 一处 32,620B 占 73.1%），且可机械闭合的只有 UIListBox/MUIDialog 两族 8,800B；MainEquipUI 是碎片型（≤32B 的 32 条只值 256B），PropUI 居中。

## 6. 复跑（JSON 由脚本生成，非手抄）

```python
# 保存为 /tmp/c186/gen.py 后执行；只读 registry/annotation，写 JSON
import json, hashlib, os
ROOT=os.environ.get('PAL3_ROOT','/home/peng/workspace/PAL3Decomp')
reg=json.load(open(f'{ROOT}/data/status/struct_holes_20261125.json'))['classes']
e=[x for x in reg if x['cls']=='MagicUI'][0]
holes=sorted((int(a,16),int(b,16),n) for a,b,n in e['holes'])
ann=json.load(open(f'{ROOT}/data/annotations/structs/MagicUI.json'))
mems=ann['known_members']
def mem_at(off):
    return mems.get(hex(off)) or mems.get(off)
# 静态判定表（证据写在 doc §2/§3，脚本只做算术与一致性）
CLASS={
 0x25d8: dict(state='insufficient', crit='读写', why='H00', benefit=0,
   ev='类内 `MagicUI_UpdateViewListItemsvoid_0048b8f0.json`: `v67 += 75; ... v76 += 75;`（dword，循环 8 次）⇒ SkillData 二进制步长 300B；35 元素仅 10,500B，不能解释 32,620B'),
 0xbe6c: dict(state='modelable_struct', crit='00', why='H01', benefit=96, ev='无类内位移访问；B 级：相邻 MUIDialog 间距 1384、跨类 6 类重复（Comp_DonateUI/MainEquipUI/CG_UI）'),
 0x1be4c: dict(state='insufficient', crit='取址', why='H02', benefit=0, ev='类内 `MagicUI_InitUILayoutint_0048a390.json`: `v6=8; do { sub_445E50((int)v5); v5 += 344; --v6; }` ⇒ 344 vs 注解间距 592 冲突'),
 0x2c14c: dict(state='insufficient', crit='取址', why='H03', benefit=0, ev='同 H02（同一 344B 粒子循环）'),
 0x2ca58: dict(state='modelable_struct', crit='00', why='H04', benefit=96, ev='无类内位移访问；B 级：m_Dlg→m_Msg 间距 1384'),
 0x2cfc0: dict(state='modelable_struct', crit='00', why='H05', benefit=96, ev='无类内位移访问；B 级：m_Msg→m_DlgMsg 间距 1384'),
 0x329e4: dict(state='insufficient', crit='读写', why='H06', benefit=0, ev='类内 `0x48a141 mov DWORD PTR [esi+0x323d8],edi` = m_Role[4].m_F.m_mouseoff；按 4132 步长闭合（0x2d930+4×4132+0x98c+0x8c），若 4292 应为 0x32658 ⇒ 800B 不是 m_RoleState 尾部'),
 0x336b4: dict(state='modelable_struct', crit='读写', why='H07', benefit=1216, ev='类内 `0x48b2f4 mov edx,[esi+0x33d48]`、`0x48b2fa/0x48b311/0x48b323/0x48b335 lea ecx,[esi+0x33d48/0x33c18/0x33cb0/0x33de0]`（= ml_FengList +0x1D4/+0xA4/+0x13C/+0x26C，均在 1288 内、72 外）'),
 0x33bbc: dict(state='modelable_struct', crit='读写', why='H08', benefit=1216, ev='同 H07（0x508 连续排布 + 上述类内位移覆盖 ml_LeiList 段）'),
 0x340c4: dict(state='modelable_struct', crit='读写', why='H09', benefit=1216, ev='同 H07'),
 0x345cc: dict(state='modelable_struct', crit='读写', why='H10', benefit=1216, ev='同 H07'),
 0x34ad4: dict(state='modelable_struct', crit='读写', why='H11', benefit=1216, ev='同 H07'),
 0x34fdc: dict(state='modelable_struct', crit='读写', why='H12', benefit=1216, ev='同 H07'),
 0x354e4: dict(state='modelable_struct', crit='读写', why='H13', benefit=1216, ev='同 H07'),
 0x3b614: dict(state='insufficient', crit='取址', why='H14', benefit=0, ev='同 H02（344B 步长与 592 冲突）'),
 0x41294: dict(state='insufficient', crit='取址', why='H15', benefit=0, ev='同 H14'),
}
rows=[]
for (s,en,n) in holes:
    c=CLASS[s]
    assert en-s==n
    prev=int(max((o for o in mems if int(o,16)<s), key=lambda o:int(o,16)),16)
    nxt=int(min((o for o in mems if int(o,16)>=en), key=lambda o:int(o,16)),16)
    pm, nm = mem_at(prev), mem_at(nxt)
    rows.append(dict(hole=f"{s:#x}", start=s, end=en, bytes=n,
        prev={'offset':prev,'name':pm['name'],'type':pm['type']},
        next={'offset':nxt,'name':nm['name'],'type':nm['type']},
        tri_state=c['state'], access_kind=c['crit'], evidence=c['ev'], benefit_bytes=c['benefit']))
assert sum(r['bytes'] for r in rows)==e['hole_bytes']==44652
assert sum(r['benefit_bytes'] for r in rows)==8800
summary={k:sum(1 for r in rows if r['tri_state']==k) for k in ('modelable_array','modelable_struct','insufficient')}
assert summary=={'modelable_array':0,'modelable_struct':10,'insufficient':6}, summary
out=dict(schema='magicui-holes/v2', class_='MagicUI', source='data/status/struct_holes_20261125.json',
  registry={'size':e['size'],'members':e['members'],'hole_bytes':e['hole_bytes'],'total_holes':e['total_holes']},
  summary=summary, benefit_total=8800, holes=rows,
  reconciliation={'prior_audit':'docs/audit/2026-11-30-magicui-holes.md','prior_summary':'0/10/6','adopted':True,
    'note':'本卡首版 0/16/0 的「缺口÷元素数」算式被类内机器码否证，撤回；结论回到与旧审计一致的 0/10/6'})
os.makedirs(f'{ROOT}/data/status',exist_ok=True)
p=f'{ROOT}/data/status/magicui_holes_20261202.json'
open(p,'w').write(json.dumps(out,ensure_ascii=False,indent=1)+'\n')
print('ok', summary, sum(r['bytes'] for r in rows), sum(r['benefit_bytes'] for r in rows))
print('sha256', hashlib.sha256(open(p,'rb').read()).hexdigest())
```

```bash
cd /home/peng/workspace/PAL3Decomp && python3 /tmp/c186/gen.py
# 期望输出: ok {'modelable_array': 0, 'modelable_struct': 10, 'insufficient': 6} 44652 8800
```

## 7. 没覆盖的

- H00 的 32,620B 内容未定位（需 IDA xref 或运行期断点）。
- 344 vs 592 粒子步长未定谳（需专门取证 `sub_445E50` 的参数语义与 `m_parRainbow` 的循环边界）。
- MUIDialog 96B 尾区无类内 A 级访问，落地前需 IDB 回读/运行期确认。
- 零落地：本卡只写本文件与 `data/status/magicui_holes_20261202.json`。
