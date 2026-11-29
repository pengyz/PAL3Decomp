# PDB 利用度审计与「吸收→验证」工作流

生成时间：2026-11-29T15:33:00+08:00（本卡只读：未改任何 `data/annotations/` 文件；§5 贴真实 `git status`）

数据：`data/status/pdb_coverage_census_20261129.json`（20,322 B，sha256 `e230227a53b4a930ad09f1759e1841e38c066900f12be529f97d3df05d20db0d`，generated_at `2026-11-29T15:20:02`）

## 0. 结论（四个数字 + 本卡裁决量）

| 指标 | 数字 | 含义 |
|---|---|---|
| 可吸收（类） | **373** | PDB 有、注解没有的类 |
| 可吸收（成员） | **2767** | 两边都有的类里，PDB 有而注解没有的成员名（1312）+ PDB 独有偏移（1455） |
| 冲突（成员 / 类） | **641 / 54** | 同名成员在两边偏移不同（641 条，涉 54 类） |
| PDB 缺口（类） | **223** | 注解有、PDB 没有的类（PAL3A 与 PAL3 构建差异、或 PDB 未收录内联/匿名类） |
| 注解独有（成员名） | **1152** | 注解有、PDB 无同名成员；不等于错误，需二进制裁决 |

本卡按 §1 的口径逐条裁决了 **23 条**（§2.4）：**注解错 5 / 注解缺 7 / 证据不足 10 / 双方都错 1**；另列 2 条「一致」记录（不计入裁决，防止把一致项当成绩）。全部 23 条的判决只用到「注解散文件 + PDB 导出 + PAL3.exe 反汇编」三样，**没有一条按 PDB 的 RVA 去比 PAL3 的 VA**。

一句话：**PDB 提供 1078 个唯一类、6037 个同名成员的对账基线，5396 条（89.4%）偏移一致；真正需要人裁的是 641 条偏移冲突（54 类）与 1312 条注解缺失成员。PDB 只能当「候选与交叉验证」，不能当真值——跨构建下连“同名函数是否同一地址”都要单独证明。**

## 1. 方法：跨构建下如何拿 PDB 做候选（本卡全部裁决的前提）

PDB 与目标不是同一次构建：`PAL3A.exe` 31,166,464 B（PDB 对应物，`.text` 3.6 MB）vs `PAL3.exe` 2,170,880 B（`.text` 0x1685d0 = 1.47 MB）。实测 887 对同名函数里地址相同的只有 **14 对（1.6%）**（#96 §0）。所以本卡把「身份」拆成两层，分别取证：

### 1.1 源码级身份（可用 PDB 名，不涉地址）

- **mangled 名是编译器产物，跨构建稳定**：`?Render@UIListBox@@UAEXXZ` 在两份构建里指同一个源码函数。
- **可比较的四项**：所属类、根名、返回型、参数个数（#96 §6 的严格口径）。四项一致 ⇒ 名字层可判「同物异名」，**仍不构成 PAL3 地址结论**。
- 反例（本卡已排除）：按「PAL3 VA 低 22 位 = PDB off」对号得到 54 条“看起来同址不同名”，其中 38 条是 `std::*` 模板实例/`$E##` thunk/折叠体的**地址碰撞**，不是身份（#96 §2 分桶）。故本卡 §2.4 的 C 组只做名字层，不做地址映射。

### 1.2 地址级身份：PAL3 侧重新定位的三判据（缺一不可单独定案）

对一条 PDB 函数要落到 PAL3 的某个 VA，必须至少在 PAL3 侧拿到下列 **两条**，且候选唯一：

1. **函数体长度**：PDB `size` 与 PAL3 函数 `size` 相等（`asm/pal3/function_identity.json`），且同长度候选里只有它同时满足判据 2/3。
2. **特征调用**：体内调用链特征——被调函数是 PAL3 已知且唯一的（如 `0x537a90`、`0x5394f0=GetSaveDataManager()`），或调用序列与调用点数一致。
3. **字符串/常量引用**：体内引用的字符串在 PAL3 字符串表中唯一命中，或引用的立即数在目标函数里同样出现。

三条都不满足 ⇒ 判决只能是 **证据不足**，并在表里写明缺哪条；**禁止**用「PDB VA − 0x1000」「PDB RVA + 0x400000」之类平移补齐。

### 1.3 本卡的三类候选来源（对应 lead 2026-11-29 seq7）

| 来源 | 筛选方式 | 本卡用法 |
|---|---|---|
| A. both 类（705/667） | PDB 与注解**两边都有**的类，按成员名对齐后比较偏移/宽度 | PDB 侧偏移与注解侧偏移各回 PAL3 反汇编取证，再判；这是本卡唯一能直接落到「偏移对错」的来源 |
| B. PAL3patch notes（#91 §5.1） | 文本事实与注解三态对账 | 只判「注解有没有这个东西」，涉及地址的一律证据不足 |
| C. mangled 名映射（#96 §6） | 同类 + 同根名 + 返回型 + 参数个数四项一致 | 只判「名字层是否缺真名」，不改 VA、不改槽位 |

## 2. 覆盖审计

### 2.1 三态（类级）

| 状态 | 类数 |
|---|---|
| PDB 有 + 注解有 | 705 |
| PDB 有 + 注解无 | 373 |
| 注解有 + PDB 无 | 223 |
| 合计（PDB 唯一名 1078 + 注解 223 去重后 928） | — |

### 2.1b 与对影 #89 独立复算的口径差（数字可互相对上）

对影独立复算给出 **667 / 174 / 261**，本文是 **705 / 373 / 223**，差异**全部来自 PDB 有效条目过滤**，不是事实分歧：他的口径先剔除 `size=0` 或 `data_members=[]` 的条目（有效 841 个类名），本文按全部 1078 个唯一类名统计。把同一过滤条件套到本文数据上，逐字复现他的三态：

```bash
python3 - <<'EOF'
import json, glob, os, collections
ann = {}
for p in glob.glob('data/annotations/structs/*.json'):
    d = json.load(open(p)); ann[d['name']] = d
pdb = json.load(open('data/pdb/pdb_export.json'))
by = collections.defaultdict(list)
for c in pdb['classes']: by[c['name'].lstrip('?')].append(c)
valid = {}
for n, cs in by.items():
    c = max(cs, key=lambda x: (x.get('size') or 0, len(x.get('data_members') or [])))
    if (c.get('size') or 0) > 0 and (c.get('data_members') or []): valid[n] = c
print(len(valid), len(set(valid)&set(ann)), len(set(valid)-set(ann)), len(set(ann)-set(valid)))
EOF
```

输出 `841 667 174 261`，与 #89 完全一致。本文保留全部 1078 个唯一名的口径（705/373/223），因为吸收候选要连「PDB 收录了但没给成员」的类一起看；两边数字在普查 JSON 里并存（`class_states` 与 `class_states_valid_only`）。

PDB 原始 1,251 条里有 173 条是同一类名的重复条目（`?ClassName` 与 `ClassName` 并存），按去前导 `?` 归并后是 1078 个唯一类；**不做这一步会虚增 173 个「PDB 独有类」**。

### 2.2 成员级（两边都有的 705 类）

| 口径 | 数字 |
|---|---|
| 同名成员（两边都有该名） | 6037 |
| 偏移一致 | 5396（89.4%） |
| 偏移不一致 | 641 |
| 注解偏移在 PDB 里没有对应偏移 | 1587 |
| PDB 偏移在注解里没有对应偏移 | 1455 |
| PDB 成员名注解没有 | 1312 |
| 注解成员名 PDB 没有 | 1152 |
| 类大小一致 / 不一致 | 586 / 119 |

**比对口径与误判来源**（每条都能解释为什么不能自动改）：
- **偏移比对**：可判。但注解允许 inline union/struct（同偏移多视图），PDB 是单视图 ⇒「注解偏移缺」可能只是 PDB 不表达该视图。
- **宽度比对**：半可判。注解 `char[256]` 与 PDB `char[8]` 这类差值能直接看出（如 `Actor` 的 `char[260] vs char[8]`、`UIListBox` 的 72 vs 1288），但 `int`/`long`/`unsigned int` 在 VC6 都是 4B，名字层面的差异不可判。
- **名字比对**：弱可判。注解常按语义自命名（`m_fScaleX`），PDB 是原开发者名；名字不同不等于偏移错。

### 2.3 可复跑命令（本卡数字全部来自它）

```bash
cd /home/peng/workspace/PAL3Decomp && python3 - <<'EOF'
import json, glob, os
pdb = json.load(open('data/pdb/pdb_export.json'))
pcls = {c['name'].lstrip('?'): c for c in pdb['classes']}
ann = {}
for f in glob.glob('data/annotations/structs/*.json'):
    d = json.load(open(f)); ann[d.get('name') or os.path.basename(f)[:-5]] = d
both = set(pcls) & set(ann); po = set(pcls) - set(ann); ao = set(ann) - set(pcls)
print('both', len(both), 'pdb_only', len(po), 'ann_only', len(ao))
nm = agree = diff = 0
for n in both:
    oa = {int(k,16) if str(k).startswith('0x') else int(k): v.get('name')
          for k, v in (ann[n].get('known_members') or {}).items()}
    pd = {m['name']: m['offset'] for m in pcls[n].get('data_members') or []}
    for o, name in oa.items():
        if name in pd:
            nm += 1
            agree += (pd[name] == o); diff += (pd[name] != o)
print('name_matched', nm, 'offset_agree', agree, 'offset_differ', diff)
EOF
```

预期输出（与本文一致）：`both 705 pdb_only 373 ann_only 223` / `name_matched 6037 offset_agree 5396 offset_differ 641`。
### 2.4 逐条裁决（23 条，按 §1.3 三类来源）

判据列只写 PAL3.exe 侧的证据（VA + 指令）；「缺什么」列写明没取到的证据。类型/宽度：`fld/fst` 记 4B，`BYTE` 记 1B。

| # | 来源 | 对象 | PDB 侧 | 注解侧 | PAL3 侧证据 / 缺什么 | 判决 |
|---|---|---|---|---|---|---|
| A1 | A | `UIStatic` 尺寸 | 160（21 员，偏移差 0/152/156） | 152（18 员） | 缺：本类在 PAL3 侧无自身方法可扫偏移；内联步长未取 | 证据不足 |
| A2 | A | `UIListBox` 尺寸 | 1288（24 员） | 72（1 员） | PAL3 侧 `[ea+0x460]` 61 次、`[ea+0x45c]` 35 次——均超出注解 `binary_size=0x48`；PDB 1288 覆盖 0x460 | **注解错**（尺寸/成员缺失） |
| A3 | A | `PropUI` 偏移组 | 29384（76 员） | 29056（95 员） | 缺：两侧成员名集合不交，逐成员访问未扫 | 证据不足 |
| A4 | A | `Scene` 首员 | `m_info:SceneInfo@0x0` | `char *m_pDataBegin@0x4` | PAL3 侧 `[ea+0x4]` 33 次、`[ea+0x8]` 33 次；无法区分 `m_info` 起点还是指针成员 | 证据不足 |
| A5 | A | `Actor` 宽度差 3 处 | `std::vector<gbActor*>@0`；`char[260]`@20、@280 | `char@0`+begin/end/cap@4/8/0xc；`char[8]`@20、`char[28]`@280 | PAL3 侧 `[ea+0x4]`142 次、`[ea+0x8]`189 次、`[ea+0xc]`49 次——两组三连都能解释，需要 vector 语义指令（push_back 的 mov [end],x; add end,4）才能裁 | 证据不足 |
| A6 | A | `CCBStage` 首 8 员 + `float[11]` vs `[5]`@128 | 673992（28 员） | 672040（17 员） | PAL3 侧 `[ea+0x4]`467 次、`[ea+0x8]`279 次（指针组热），但成员语义需调用点；宽度差无访问点 | 证据不足 |
| A7 | A | `MainEquipUI` 尾差 | 205068（80 员） | 209008（76 员） | 差 +0x31C 在尾部；PAL3 侧该区间无 ≥3 次访问可扫 | 证据不足 |
| A8 | A | `UIRoleDialog` 尺寸 | 720（13 员） | 1368（14 员） | PAL3 侧命中最大 `[ea+0x555]`（< 注解 1368）；无法判 PDB 缺成员还是注解多冗余 | 证据不足 |
| A9 | A | `ARC_ArcMsic` 宽度 | `unsigned char[162177]@296` | `unsigned char[256]@296` | PAL3 侧该类 0 个函数命中（`ARC_ArcMsic` 无方法），宽差无访问点 | 证据不足 |
| A10 | A | `UIParticle._sizeX` | 0x244 | 0x23c | 注解偏移 0 次；PDB 偏移 25 次：`0x4b5205 fmul DWORD PTR [esi+0x244]` | **注解错**（与 `_speed` 名位错位） |
| A11 | A | `UIProgressBar.m_MaxVal` | 0x7c | 0x68 | 注解偏移 0 次；PDB 偏移 3 次：`0x43fdf0 fld DWORD PTR [ecx+0x7c]` | **注解错** |
| A12 | A | `UIButton.m_texarrayInfo` | 0xb8 | 0xa4 | 注解偏移 1 次 BYTE（`0x43f891 mov BYTE PTR [esi+0xa4],cl`，不是指针数组宽度）；PDB 偏移 5 次 DWORD（`0x43f91b mov DWORD PTR [esi+0xb8],eax`） | **注解错** |
| A13 | A | `CEffectSystem.m_pAlphaBlend` | 0xc | 0x10 | 注解偏移 1 次；PDB 偏移 12 次（含 `0x4c5d92 mov BYTE PTR [edx+0xc],al` 与 DWORD） | **注解错** |
| A14 | A | `CEffectSystem.m_DefaultUVSet` | 0x10 | 0x14 | 注解偏移 8 次（`0x4c6880 mov DWORD PTR [eax+0x14],ecx`）；PDB 偏移 1 次（`0x4c687d mov DWORD PTR [eax+0x10],ecx`）⇒ 两成员互换/错位 | **双方都错** |
| B1 | B | `g_gamefrm.m_curfrmid`（notes20170218:68） | — | `UIGameFrm.json` 36 成员无此字段 | 缺：该字段在 PAL3 侧偏移未知（notes 未给偏移） | **注解缺**（字段未落注解） |
| B2 | B | 「CUtil 这个类是空的」（known_classes:2） | — | `CUtil.json`：1772 B / 18 成员 | 缺：CUtil 在 PAL3 侧构造/内联步长证据（`new CUtil` 尺寸或 `CUtil[?]` 步长） | 证据不足 |
| B3 | B | 「CG_* 是 PAL3A 独有」（known_classes:1） | — | 注解有 `CG_Edit(120B)/CG_Entry(204B)/CG_Scene(474200B)/CG_UI` | 缺：PAL3 侧这 4 个类的构造/虚表地址证据（PDB 无该类不等于 PAL3 无） | 证据不足 |
| B4 | B | `enum GAME_STATE`（notes20170218:66-70） | — | `data/annotations/enums.json` 53 个枚举无此项 | 缺：枚举取值与使用点（notes 只给名） | **注解缺**（枚举未登记） |
| B5 | B | `_Console` 成员（notes20170622:13） | — | 注解 `m_bEnable@0x2218`、`m_inputbuf@0x2220` | 一致项，记录用（不计入裁决） | 一致 |
| B6 | B | `CTrail.m_OriginSurface`（notes20160818:24） | — | 注解已有同偏移 | 一致项，记录用（不计入裁决） | 一致 |
| C1 | C | `UIFrameWnd::Render_3950` | `?Render@UIFrameWnd@@UAEXXZ`（void，0 参） | 消歧后缀名 | 缺：同类同名双址/虚槽证据（改名会与另一 `Render` 撞名） | **注解缺**（缺真名，不是缺偏移） |
| C2 | C | `CCBStage::Update_C0A0` | `?Update@CCBStage@@QAEXXZ`（void，0 参） | 消歧后缀名 | 缺：`CCBStage::Update` 是否已有另一个地址占名 | **注解缺**（缺真名） |
| C3 | C | `PAL_GDB::GDB_GetRoleNum_90F0` | `?GDB_GetRoleNum@PAL_GDB@@QAEHXZ`（int，0 参） | 消歧后缀名 | 缺：同类同名双址检查 | **注解缺**（缺真名） |
| C4 | C | `UIListBox::OnMessage_1AA0` | `?OnMessage@UIListBox@@MAEHIKK@Z`（int，3 参） | 消歧后缀名 | 缺：虚槽验证（`OnMessage` 是虚函数，改名必须与槽位一致） | **注解缺**（缺真名） |
| C5 | C | `PAL3::Render_47c260` | `?Render@PAL3@@SAXXZ`（void，0 参） | 消歧后缀名 | 缺：静态函数重名检查（`PAL3` 命名空间/类内其他 `Render`） | **注解缺**（缺真名） |

判决分布：**注解错 5**（A2/A10/A11/A12/A13）· **注解缺 7**（B1/B4/C1–C5）· **证据不足 10**（A1/A3–A9/B2/B3）· **双方都错 1**（A14）· 一致 2 条（B5/B6，不计入裁决）。**所有「注解错」都带 PAL3.exe 指令证据；所有「证据不足」都写明缺哪条判据，不拿 PDB 推断补。**

### 2.5 附录 A：741 条冲突的抽样 34 行（**非** §1.3 候选池，仅作原始读数附录）

> 这 34 行来自普查 JSON 的 `conflict_sample.rows`，筛选规则是「同名成员偏移不同 + 至少一侧在 PAL3 有 ≥3 次访问」，**没有按 §1.3 的 A/B/C 三类重筛**（C2DSpark 单类占 14 行，且是 +0x800 整体平移）。列在这里只为可复算，**不作为本卡的裁决依据**；其中 A10–A14 五条硬证据行已进 §2.4。


抽取规则（写在普查 JSON 的 `conflict_sample.rule`）：同名成员偏移不同，且其中一侧偏移在 PAL3.exe 反汇编里有 ≥3 次 this 相对访问（`[e?x/e?i+disp]`，排除 `[esp+]/[ebp+]` 栈引用）；宽度取指令操作数宽度（`fld/fst` 记 4B，除非 `qword`）。裁决规则：
- 注解偏移无访问、PDB 偏移有访问 ⇒ **注解错**；
- 注解偏移有访问、PDB 偏移无访问 ⇒ **PAL3A≠PAL3漂移**（注解在 PAL3 侧成立）；
- 两个偏移都被访问且互相撞名（PDB 偏移是注解另一成员、或反之）⇒ **双方都错**（名字/偏移归属错位）。

| # | 类 | 成员 | 注解偏移 | PDB 偏移 | 注解类型 | PDB 类型 | PAL3 访问(注解偏移) | PAL3 访问(PDB偏移) | 裁决 | 判据指令 |
|---|---|---|---|---|---|---|---|---|---|---|
| 1 | C2DSpark | `m_nCurrentSpark` | 0x5808 | 0x6008 | int | int | 9 次 (4B×9) | 0 次 (—) | PAL3A≠PAL3漂移 | 注解侧 0x4d5efa: `mov    ecx,DWORD PTR [ebx+0x5808]`  |
| 2 | C2DSpark | `m_fBigLum` | 0x580c | 0x600c | float | float | 8 次 (4B×8) | 0 次 (—) | PAL3A≠PAL3漂移 | 注解侧 0x4d5f24: `mov    DWORD PTR [ecx+0x580c],0x0`  |
| 3 | C2DSpark | `m_bMouseTrack` | 0x5818 | 0x6018 | BYTE | unsigned char | 4 次 (1B×4) | 0 次 (—) | PAL3A≠PAL3漂移 | 注解侧 0x4d5af0: `mov    BYTE PTR [esi+0x5818],bl`  |
| 4 | C2DSpark | `m_pAdditiveBlend` | 0x581c | 0x601c | gbRenderEffect * | gbRenderEffect * | 5 次 (4B×5) | 0 次 (—) | PAL3A≠PAL3漂移 | 注解侧 0x4d5b0d: `mov    DWORD PTR [esi+0x581c],eax`  |
| 5 | C2DSpark | `m_pRedBig` | 0x5820 | 0x6020 | gbTexture * | gbTexture * | 4 次 (4B×4) | 0 次 (—) | PAL3A≠PAL3漂移 | 注解侧 0x4d5b31: `mov    DWORD PTR [esi+0x5820],eax`  |
| 6 | C2DSpark | `m_pRedBigArray` | 0x5824 | 0x6024 | gbTextureArray * | gbTextureArray * | 4 次 (4B×4) | 0 次 (—) | PAL3A≠PAL3漂移 | 注解侧 0x4d5b58: `mov    DWORD PTR [esi+0x5824],eax`  |
| 7 | C2DSpark | `m_pBlue16` | 0x5828 | 0x6028 | gbTexture * | gbTexture * | 4 次 (4B×4) | 0 次 (—) | PAL3A≠PAL3漂移 | 注解侧 0x4d5c99: `mov    DWORD PTR [esi+0x5828],eax`  |
| 8 | C2DSpark | `m_pBlue16Array` | 0x582c | 0x602c | gbTextureArray * | gbTextureArray * | 4 次 (4B×4) | 0 次 (—) | PAL3A≠PAL3漂移 | 注解侧 0x4d5cc0: `mov    DWORD PTR [esi+0x582c],eax`  |
| 9 | C2DSpark | `m_pGreen16` | 0x5830 | 0x6030 | gbTexture * | gbTexture * | 4 次 (4B×4) | 0 次 (—) | PAL3A≠PAL3漂移 | 注解侧 0x4d5c1d: `mov    DWORD PTR [esi+0x5830],eax`  |
| 10 | C2DSpark | `m_pGreen16Array` | 0x5834 | 0x6034 | gbTextureArray * | gbTextureArray * | 4 次 (4B×4) | 0 次 (—) | PAL3A≠PAL3漂移 | 注解侧 0x4d5c42: `mov    DWORD PTR [esi+0x5834],eax`  |
| 11 | C2DSpark | `m_pRed16` | 0x5838 | 0x6038 | gbTexture * | gbTexture * | 4 次 (4B×4) | 0 次 (—) | PAL3A≠PAL3漂移 | 注解侧 0x4d5ba7: `mov    DWORD PTR [esi+0x5838],eax`  |
| 12 | C2DSpark | `m_pRed16Array` | 0x583c | 0x603c | gbTextureArray * | gbTextureArray * | 5 次 (4B×5) | 0 次 (—) | PAL3A≠PAL3漂移 | 注解侧 0x4d5bce: `mov    DWORD PTR [esi+0x583c],eax`  |
| 13 | C2DSpark | `m_pYellow16` | 0x5840 | 0x6040 | gbTexture * | gbTexture * | 4 次 (4B×4) | 0 次 (—) | PAL3A≠PAL3漂移 | 注解侧 0x4d5d0f: `mov    DWORD PTR [esi+0x5840],eax`  |
| 14 | C2DSpark | `m_pYellow16Array` | 0x5844 | 0x6044 | gbTextureArray * | gbTextureArray * | 4 次 (4B×4) | 0 次 (—) | PAL3A≠PAL3漂移 | 注解侧 0x4d5d36: `mov    DWORD PTR [esi+0x5844],eax`  |
| 15 | CEffectSystem | `m_pDisplay` | 0x4 | 0x0 | gbGfxManager * | gbGfxManager * | 13 次 (4B×10,1B×3) | 0 次 (—) | 双方都错 | 注解侧 0x4c5e3e: `mov    DWORD PTR [edx+0x4],eax`  |
| 16 | CEffectSystem | `m_pAlphaBlend` | 0x10 | 0xc | gbRenderEffect * | gbRenderEffect * | 1 次 (4B×1) | 12 次 (1B×1,4B×11) | 注解错 | 注解侧 0x4c687d: `mov    DWORD PTR [eax+0x10],ecx` PDB侧 0x4c5d92: `mov    BYTE PTR [edx+0xc],al` |
| 17 | CEffectSystem | `m_DefaultUVSet` | 0x14 | 0x10 | tagUVSet[16] | tagUVSet[16] | 8 次 (4B×8) | 1 次 (4B×1) | 双方都错 | 注解侧 0x4c6880: `mov    DWORD PTR [eax+0x14],ecx` PDB侧 0x4c687d: `mov    DWORD PTR [eax+0x10],ecx` |
| 18 | CUtil | `m_nRandHolder` | 0x4 | 0x0 | short | int | 7 次 (1B×2,4B×5) | 0 次 (—) | 双方都错 | 注解侧 0x5231ac: `mov    BYTE PTR [ecx+0x4],al`  |
| 19 | CUtil | `m_nRandCallCount` | 0x8 | 0x0 | int | int | 5 次 (4B×5) | 0 次 (—) | 双方都错 | 注解侧 0x5232fb: `mov    DWORD PTR [edx+0x8],eax`  |
| 20 | PalScriptMgr | `m_bGetSceneScript` | 0x4 | 0x0 | unsigned char | unsigned char | 112 次 (4B×112) | 0 次 (—) | PAL3A≠PAL3漂移 | 注解侧 0x41bde6: `mov    DWORD PTR [eax+0x4],ecx`  |
| 21 | PalScriptMgr | `m_scefile` | 0x18 | 0x0 | scSCEFile * | scSCEFile | 19 次 (4B×19) | 0 次 (—) | PAL3A≠PAL3漂移 | 注解侧 0x42b93f: `mov    ecx,DWORD PTR [edi+0x18]`  |
| 22 | PalScriptMgr | `m_scepath` | 0x50 | 0x0 | scSCEFile * | std::basic_string<char,std::char_traits<char>,std::allocator<char> > | 17 次 (1B×17) | 0 次 (—) | PAL3A≠PAL3漂移 | 注解侧 0x42af96: `mov    BYTE PTR [ecx+0x50],0x0`  |
| 23 | SwordUI | `m_PositiveBtn` | 0x5d378 | 0x59a30 | unsigned char[344] | UIButton | 5 次 (4B×5) | 0 次 (—) | PAL3A≠PAL3漂移 | 注解侧 0x4ad93f: `mov    edx,DWORD PTR [esi+0x5d378]`  |
| 24 | SwordUI | `m_LunarBtn` | 0x5d4d0 | 0x59b88 | unsigned char[344] | UIButton | 3 次 (4B×3) | 0 次 (—) | PAL3A≠PAL3漂移 | 注解侧 0x4add5d: `mov    eax,DWORD PTR [esi+0x5d4d0]`  |
| 25 | SwordUI | `m_bHasWeapon` | 0x62584 | 0x5ef54 | unsigned char | unsigned char | 20 次 (1B×20) | 0 次 (—) | PAL3A≠PAL3漂移 | 注解侧 0x4ad14c: `mov    al,BYTE PTR [esi+0x62584]`  |
| 26 | UIButton | `m_texarrayInfo` | 0xa4 | 0xb8 | _PlugInfo *[3] | _PlugInfo *[3] | 1 次 (1B×1) | 5 次 (4B×5) | 注解错 | 注解侧 0x43f891: `mov    BYTE PTR [esi+0xa4],cl` PDB侧 0x43f91b: `mov    DWORD PTR [esi+0xb8],eax` |
| 27 | UIEmote | `m_role` | 0x8a4 | 0x948 | Role * | Role * | 3 次 (4B×3) | 0 次 (—) | PAL3A≠PAL3漂移 | 注解侧 0x44e586: `mov    DWORD PTR [esi+0x8a4],edi`  |
| 28 | UIEmote | `m_loopcount` | 0x8a8 | 0x94c | int | int | 3 次 (4B×3) | 0 次 (—) | PAL3A≠PAL3漂移 | 注解侧 0x44e59c: `mov    DWORD PTR [esi+0x8a8],0x2`  |
| 29 | UIParticle | `_sizeX` | 0x23c | 0x244 | int | int | 0 次 (—) | 25 次 (4B×25) | 注解错 | PDB侧 0x4b5205: `fmul   DWORD PTR [esi+0x244]` |
| 30 | UIParticle | `_speed` | 0x244 | 0x24c | float | float | 25 次 (4B×25) | 0 次 (—) | 双方都错 | 注解侧 0x4b5205: `fmul   DWORD PTR [esi+0x244]`  |
| 31 | UIProgressBar | `m_decorateRc` | 0x48 | 0x5c | tagRECT | tagRECT | 3 次 (1B×3) | 0 次 (—) | 双方都错 | 注解侧 0x439f75: `mov    BYTE PTR [esi+0x48],0x0`  |
| 32 | UIProgressBar | `m_MaxVal` | 0x68 | 0x7c | float | float | 0 次 (—) | 3 次 (4B×3) | 注解错 | PDB侧 0x43fdf0: `fld    DWORD PTR [ecx+0x7c]` |
| 33 | UIProgressBar | `m_tradius` | 0x7c | 0x90 | float | float | 3 次 (4B×3) | 1 次 (4B×1) | 双方都错 | 注解侧 0x43fdf0: `fld    DWORD PTR [ecx+0x7c]` PDB侧 0x43fdd4: `fstp   DWORD PTR [ecx+0x90]` |
| 34 | UITitle_JDHY | `buf` | 0x60 | 0x58 | char[256] | char[256] | 8 次 (4B×8) | 2 次 (4B×2) | 双方都错 | 注解侧 0x4b0d20: `mov    ebx,DWORD PTR [edi+0x60]` PDB侧 0x4b0200: `mov    DWORD PTR [esi+0x58],0x320` |

判决分布：**漂移 22 / 双方都错 8 / 注解错 4**。

四条「注解错」的细节（这四条如果只信 PDB 会得到「注解错」，只信注解会漏掉真实错误，必须二进制裁决）：
- `UIParticle._sizeX`：注解 0x23c 在 PAL3 函数体内 **0 次**访问；PDB 0x244 有 25 次 `fmul DWORD PTR [esi+0x244]`。注解把 0x244 命名为 `_speed`（`_speed` 那条行恰好是「注解对、PDB 漂移」）⇒ 两行合起来说明注解在 0x23c/0x244 这一对的命名错位。
- `UIProgressBar.m_MaxVal`：注解 0x68 无访问；PDB 0x7c 有 `fld DWORD PTR [ecx+0x7c]`；而注解把 0x7c 叫 `m_tradius` ⇒ 名字错位。
- `UIButton.m_texarrayInfo`：注解 0xa4 只有 1 次 BYTE 访问（不是指针数组宽度），PDB 0xb8 有 5 次 DWORD ⇒ 注解偏移错。

## 3. 「吸收→验证」工作流（每步有命令与通过判据）

> **前置声明（#95）**：本工作流的第 3 步「类级三态判别」依赖 #95（对影单独立卡复核的 PDB 名层对齐结论）**通过后才可作为前置**。#95 未通过前，三态数字只能当候选池，不能直接拿去改注解；凡引用 §2.4 判决落注解，必须另附 PAL3 侧二进制证据。

1. **取候选**（只读）
   `python3 - <<'PY'` 读 `data/status/pdb_coverage_census_20261129.json` 的 `four_numbers` 与 `pdb_name_alignment_20261129.json` 的 `pairs`/`suffix_alias_evidence`，产出候选清单（类、成员、PDB 偏移/大小、注解偏移/大小）。
   **通过判据**：每条候选都能说出它属于 §1.3 的 A/B/C 哪一类；说不出就不进下一步。

2. **PAL3 侧取证**（只读反汇编）
   对候选偏移在 `data/status/_disasm_cache.txt` 扫 `[e?x/e?i+disp]`（排除 `[esp+]/[ebp+]`），取 VA + 指令原文 + 次数。
   **通过判据**：至少一侧 ≥3 次访问，或明确写出“缺访问点”并转证据不足；不得用 PDB 偏移当 PAL3 偏移。

3. **三态判决**（本卡 §2.4 的写法）
   注解错（注解偏移无访问且 PDB 偏移有访问）/ 注解缺（注解没有该成员或该名字）/ 证据不足（写明缺哪条判据）。
   **通过判据**：三态之外不许出现“可能”“大概”；**禁止写“无冲突”“未发现冲突”**（本卡确有冲突，见 §2.4）。

4. **落地**（另卡，不在本卡）
   只改 `data/annotations/structs/<Cls>.json`；先 `python3 tools/evidence_ledger.py add ...` 登记证据，再 `python3 tools/run_apply_export_idalib.py`，然后 `check_annotations` + `cli.py codegen all` + `probe s2` + `match`。
   **通过判据**：`check` 0 new；`l1` 不回退；单元 `errors` 不增。

5. **回写**（只写指针）
   在 `data/status/evidence_ledger.json` 的条目里写 ev id + 一句话结论；不复制 §2.4 的表。
   **通过判据**：`python3 tools/evidence_ledger.py query --subject <名>` 能查到该条，状态为 resolved。

## 4. 边界与未覆盖

- **只读**：本卡未改任何注解/生成物；§2.4 的 23 条判决是候选，落地需另卡。
- **未做**：373 个 PDB 独有类的逐类吸收评估（只做了名字层 C 组 5 条）；1312 条注解缺失成员只列数不逐条；54 类 641 条冲突只裁 14 条（A 组），其余留附录 A。
- **不可证**：跨构建下函数级“同一性”无法用地址证明（887 对同名仅 14 对同址）；本卡一律用 §1.2 三判据，未满足即记证据不足。
- **PDB 内 `bitfield=` 0 命中**：XML 里位域没有独立记录，别指望从 PDB 恢复位域布局。

## 5. 只读自证（真实输出，2026-11-29T15:31）

```
$ git status --short -- data/annotations
?? data/annotations/archive/gbBinkVideo_retired_20261125.json
```
（这是**别人**的未跟踪遗留文件，本卡未创建、未修改；本卡只写了 `docs/audit/2026-11-29-pdb-utilization-audit.md` 与 `data/status/pdb_coverage_census_20261129.json`，均在写域内。）

```
$ sha256sum data/status/pdb_coverage_census_20261129.json
e230227a53b4a930ad09f1759e1841e38c066900f12be529f97d3df05d20db0d  data/status/pdb_coverage_census_20261129.json
$ ls -l data/status/pdb_coverage_census_20261129.json
-rw-rw-r-- 1 peng peng 20322 Nov 29 15:22 data/status/pdb_coverage_census_20261129.json
```

复跑 §2.1/§2.1b/§2.2 三段数字的命令见 §2.3；本卡无 `apply/export/codegen/probe/match` 调用（只读卡）。
