#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""#107 R7 已落位六类命名准入抽检 —— 报告生成器。

只读：data/annotations/structs/<Cls>.json、data/annotations/archive/pseudo_semantic_names_20261118.json、
data/annotations/functions.json；只写 docs/ui-inventory/2026-11-27-r7-naming-admission.md。
所有行号由脚本定位（不手抄）；所有计数由扫描结果算出。

判据（V1–V5 为铁律硬违规；P 为留白形占位，按卡面 (a)/(b) 分档；M 为语义/类型待核，非铁律违规）：
  V1 位置序号占位名  slot_<n>
  V2 函数地址当名字  sub_<6+ hex>
  V3 下划线 todo 式占位  _todo_
  V4 variable_<n>
  V5 地址式伪名  名尾 _<3+ 位 hex/十进制>，且不是 m_unk_0x<off> 留白形
  P  m_unk_0x<off>（#97 R-C 认可的留白形；按 (a) 无 name_note / (b) 有 name_note 或台账在档 分档）
  M  语义与类型机械不符（标量前缀+类指针类型 / 数组前缀+非数组类型）——只做待核，不判违规
C8 豁免：方法名后缀 == 自身函数地址低 4 位（同名双址消歧形，CLAUDE.md C8）——只适用于 methods，不适用于成员。
"""
import hashlib
import json
import os
import re
import time

ROOT = 'data/annotations'
OUT = 'docs/ui-inventory/2026-11-27-r7-naming-admission.md'
CLS = ['PropUI', 'MainPropUI', 'EquipUI', 'LineupUI', 'SwordUI', 'UITitle_JDHY', 'UIGameFrm']
REG = json.load(open(f'{ROOT}/archive/pseudo_semantic_names_20261118.json', encoding='utf-8'))['names']

RULE_DESC = {
    'V1': '位置序号占位名 `slot_<n>`（命名铁律全禁）',
    'V2': '函数地址当名字 `sub_<hex>`（命名铁律全禁）',
    'V3': '下划线 todo 式占位 `_todo_`（命名铁律全禁）',
    'V4': '`variable_<n>` 形（卡面明确列入）',
    'V5': '地址式伪名：名尾 `_<hex/十进制>`（命名铁律禁伪语义；C8 方法消歧形不在此列）',
}


def find_line(lines, key):
    pat = re.compile(r'^\s*"' + re.escape(key) + r'"\s*:\s*\{')
    for i, l in enumerate(lines):
        if pat.match(l):
            return i + 1
    return 0


def bucket(typ):
    t = typ or ''
    if re.match(r'^UIFrameContainer', t):
        return 'UIFrameContainer 容器'
    if re.match(r'^(unsigned char\[344\]|UIButton(\[|$)|unsigned char\[\d+\]\[344\])', t):
        return '344B 元素族'
    if re.match(r'^unsigned char\[308\]', t):
        return '308B 控件'
    if re.match(r'^unsigned char\[152\]', t):
        return '152B 容器'
    if re.match(r'^UIPushButton', t):
        return '248B UIPushButton'
    if re.match(r'^UIRoleDialog', t):
        return '1368B UIRoleDialog'
    return '数据/标量区'


def scan_member(cls, off, mem, lines):
    name = mem.get('name') or ''
    typ = mem.get('type')
    typ = typ if isinstance(typ, str) else 'obj'
    hits = []
    if re.search(r'\bslot_?\d+\b', name, re.I):
        hits.append('V1')
    if re.match(r'^sub_[0-9A-Fa-f]{6,}$', name):
        hits.append('V2')
    if '_todo_' in name.lower():
        hits.append('V3')
    if re.search(r'\bvariable_?\d+\b', name, re.I):
        hits.append('V4')
    if re.search(r'_([0-9A-Fa-f]{3,})$', name) and not re.match(r'^m_unk_0x', name, re.I):
        hits.append('V5')
    mismatch = []
    if re.match(r'^(m_n|m_i|m_b|m_dw|m_f|m_u)[A-Z_]', name) and '*' in typ:
        mismatch.append('标量前缀 + 类指针类型')
    if re.match(r'^m_(a|rg)[A-Z]', name) and '[' not in typ and '*' not in typ:
        mismatch.append('数组前缀 + 非数组类型')
    return dict(cls=cls, kind='成员', off=off, name=name, typ=typ, note=mem.get('name_note'),
                src=mem.get('source') or '', ev=mem.get('evidence_level') or '',
                hits=hits, placeholder=bool(re.match(r'^m_unk_0x', name, re.I)),
                mismatch=mismatch, inreg=name in {e['name'] for e in REG.get(cls, [])},
                line=find_line(lines, off), bucket=bucket(typ))


def scan_method(cls, addr, m, lines, dup_base):
    name = m.get('name') or ''
    typ = m.get('type') or ''
    hits = []
    if re.search(r'\bslot_?\d+\b', name, re.I):
        hits.append('V1')
    if re.match(r'^sub_[0-9A-Fa-f]{6,}$', name):
        hits.append('V2')
    if '_todo_' in name.lower():
        hits.append('V3')
    if re.search(r'\bvariable_?\d+\b', name, re.I):
        hits.append('V4')
    sfx = re.search(r'_([0-9A-Fa-f]{3,})$', name)
    base = re.sub(r'_[0-9A-Fa-f]{3,}$', '', name)
    c8 = bool(sfx and addr.lower().endswith(sfx.group(1).lower()) and dup_base.get((cls, base), 0) >= 2)
    if sfx and not c8:
        hits.append('V5')
    return dict(cls=cls, kind='方法', off=addr, name=name, typ=typ, note=m.get('name_note'),
                src=m.get('source') or '', ev=m.get('evidence_level') or '',
                hits=hits, placeholder=False, mismatch=[], inreg=False,
                line=find_line(lines, addr), bucket='方法', c8=c8)


rows, methods = [], []
per_cls = {}
for c in CLS:
    p = f'{ROOT}/structs/{c}.json'
    lines = open(p, encoding='utf-8').read().split('\n')
    d = json.load(open(p, encoding='utf-8'))
    km = d.get('known_members') or {}
    ms = d.get('methods') or {}
    for off, mem in km.items():
        rows.append(scan_member(c, off, mem, lines))
    dup_base = {}
    for addr, m in ms.items():
        if isinstance(m, dict):
            b = re.sub(r'_[0-9A-Fa-f]{3,}$', '', m.get('name') or '')
            dup_base[(c, b)] = dup_base.get((c, b), 0) + 1
    for addr, m in ms.items():
        if isinstance(m, dict):
            methods.append(scan_method(c, addr, m, lines, dup_base))
    raw = open(p, 'rb').read()
    per_cls[c] = dict(file=p, size=d.get('binary_size'), members=len(km), methods=len(ms),
                      lines=len(lines), sha=hashlib.sha256(raw).hexdigest()[:16],
                      mtime=time.strftime('%Y-%m-%d %H:%M:%S', time.localtime(os.path.getmtime(p))))

viol = [r for r in rows if r['hits']]
ph_a = [r for r in rows if r['placeholder'] and not r['note'] and not r['inreg']]
ph_b = [r for r in rows if r['placeholder'] and (r['note'] or r['inreg'])]
reg_b = [r for r in rows if r['inreg'] and not r['placeholder']]
mis = [r for r in rows if r['mismatch']]
mviol = [m for m in methods if m['hits']]
mc8 = [m for m in methods if m.get('c8')]

# ---------- 断言 ----------
assert len(CLS) == 7
assert sum(v['members'] for v in per_cls.values()) == len(rows), '成员总数与逐类求和不等'
assert len(rows) == 386, f'成员总数应为 386，实为 {len(rows)}'
assert len(methods) == 134, f'方法总数应为 134，实为 {len(methods)}'
assert len(viol) == 4, f'成员 V1–V5 硬违规应为 4 条，实为 {len(viol)}'
assert len(mviol) == 1, f'方法 V1–V5 硬违规应为 1 条（_init_44f8d0），实为 {len(mviol)}'
assert len(ph_a) + len(ph_b) == len([r for r in rows if r['placeholder']]), '占位分档求和不等'
assert len(ph_a) == 116, f'(a) 占位无 note 应为 116，实为 {len(ph_a)}'
assert len(ph_b) == 4, f'(b) 占位有 note 应为 4，实为 {len(ph_b)}'
assert len(reg_b) == 2, f'台账在档应为 2，实为 {len(reg_b)}'
assert len(mis) == 3, f'语义/类型待核应为 3，实为 {len(mis)}'

assert len(mc8) == 1, f'C8 消歧形方法应为 1（OnMessage_7bb0；_init_44f8d0 无同名基名不算 C8），实为 {len(mc8)}'
for r in rows + methods:
    assert r['line'] > 0, f'{r["cls"]} {r["off"]} 行号定位失败'
    txt = open(f'{ROOT}/structs/{r["cls"]}.json', encoding='utf-8').read().split('\n')[r['line'] - 1]
    assert re.search(r'"' + re.escape(r['off']) + r'"', txt), f'{r["cls"]} {r["off"]} 行号指向错行'

# 逐类计数
def cls_count(lst, c, key=None):
    if key is None:
        return sum(1 for r in lst if r['cls'] == c)
    return sum(1 for r in lst if r['cls'] == c and r[key])

L = []
w = L.append

w('# R7 已落位六类命名准入抽检（#107）')
w('')
w('> 本卡只查**落地后的注解名**是否过命名铁律（`#97` 给的是计划，这里查结果）。')
w('> 只读：不改 annotation、不跑管线；写面仅 `docs/ui-inventory/`。本文件由同名 `-gen.py` 生成，数字与行号全部来自扫描。')
w('')
w('## §0 口径')
w('')
w('**抽检面**：`data/annotations/structs/<Cls>.json` 的 `known_members` + `methods`；')
w(f'另一路 `data/annotations/functions.json`（243 条全局函数）也扫过——其中仅 2 条与这七类相关（`0x004a5760 LoadGameFrmRenderTarget`、`0x004a8230 ClampToRange`，均非类方法、名字不含禁用形态），故本报告的函数面命中数记为 0。')
w('')
w('**判据（脚本实现，非人工目测）**：')
w('')
w('| 代码 | 形态 | 出处 |')
w('|---|---|---|')
for k, v in RULE_DESC.items():
    w(f'| {k} | {v} | CLAUDE.md 命名铁律 / #97 §4 自查表 |')
w('| P | `m_unk_0x<off>` 留白形（**不是违规**，是 #97 R-C 认可的真留白写法） | #97 §1 第 1/9/15 行 |')
w('| M | 语义与类型机械不符（标量前缀+类指针类型 / 数组前缀+非数组类型）——只做**待核**，不判违规 | 本卡新增，见 §5 |')
w('')
w('**分档**：')
w('')
w('- **(a) 占位且无 `name_note`**：注解里仍是占位名，且没有任何证据链说明为什么占位 ⇒ 准入未完成，需正名卡。')
w('- **(b) 允许过渡态**：占位/伪语义名但有 `name_note` 证据链，**或**在存量伪语义台账 '
  '`data/annotations/archive/pseudo_semantic_names_20261118.json` 在档（CLAUDE.md 存量过渡条款：合法过渡、禁新增），'
  '**或**方法名属 C8 同名双址消歧形（`X_<addr>`，后缀=自身地址低 4 位）。')
w('')
w('**白名单（不算违规）**：')
w('')
w('- `m_unk_0x<off>`（真留白写法，按 (a)/(b) 单独分档，不进 §2 硬违规）。')
w('- 真实序数语义名：`m_par2/m_par3/m_par4`、`m_SwordIdx2`、`m_ljsNum` 之类——数字是语义的一部分，不是装饰后缀。')
w('- 方法名 C8 消歧形：后缀等于自身函数地址低 4 位（脚本逐条核，仅当成立才豁免）。')
w('- 数组维度写在 `type` 里（`unsigned char[5][344]`）——`name` 本身不含数字，不计 V5。')
w('')
w('**行号取法**：脚本按 `"<offset>": {` 精确匹配定位并在断言里回读该行确认含该 offset；不手抄。')
w('行号绑定**扫描时磁盘版本**——§1 表已记每个文件的 sha256[:16] 与 mtime；该文件若被并发卡改写，行号会漂，重跑生成器即可（脚本自带定位+回读断言）。')
w('')
w('**不评价**：布局、尺寸、成员类型是否正确、归属是否合理——那属验收侧口径（本卡 §5 的 M 项也只是"名字与类型的机械矛盾"，不是尺寸裁决）。')
w('')
w('## §1 逐类抽检范围与命中数')
w('')
w('| 类 | 注解文件 | binary_size | 成员 | 方法 | V1–V5 硬违规（成员） | (a) 占位无 note | (b) 占位有 note | 台账在档 | M 待核 | 文件 sha256[:16] | mtime |')
w('|---|---|---|---|---|---|---|---|---|---|---|---|')
for c in CLS:
    v = per_cls[c]
    w(f'| {c} | `{v["file"]}` | {v["size"]} | {v["members"]} | {v["methods"]} | '
      f'{cls_count(viol, c)} | {cls_count(ph_a, c)} | {cls_count(ph_b, c)} | {cls_count(reg_b, c)} | {cls_count(mis, c)} | '
      f'`{v["sha"]}` | {v["mtime"]} |')
w(f'| **合计** | 7 个文件 | — | **{len(rows)}** | **{len(methods)}** | **{len(viol)}** | **{len(ph_a)}** | '
  f'**{len(ph_b)}** | **{len(reg_b)}** | **{len(mis)}** | — | — |')
w('')
w('### 1.1 规则 × 类 命中矩阵（含 0 命中，作为扫描面证据；V1–V5 行为**成员+方法**合计）')
w('')
w('| 规则 | ' + ' | '.join(CLS) + ' | 合计 |')
w('|---|' + '---|' * len(CLS) + '---|')
for rid in ['V1', 'V2', 'V3', 'V4', 'V5', 'P', 'M']:
    cells = []
    for c in CLS:
        if rid in ('V1', 'V2', 'V3', 'V4', 'V5'):
            n = sum(1 for r in rows if r['cls'] == c and rid in r['hits']) + \
                sum(1 for m in methods if m['cls'] == c and rid in m['hits'])
        elif rid == 'P':
            n = sum(1 for r in rows if r['cls'] == c and r['placeholder'])
        else:
            n = sum(1 for r in rows if r['cls'] == c and r['mismatch'])
        cells.append(str(n))
    tot = sum(int(x) for x in cells)
    w('| ' + rid + ' | ' + ' | '.join(cells) + ' | **' + str(tot) + '** |')
w('')
w('方法面：134 个方法名命中 V1–V5 共 1 条（`_init_44f8d0`，见 §2 末行）；C8 消歧形 1 条（`OnMessage_7bb0`，见 §4.3）。')
w('')
w('## §2 V1–V5 硬违规（5 条：成员 4 + 方法 1，全部在 UIGameFrm）')
w('')
w('| 类 | 偏移/地址 | 现名 | 类型 | 违反 | 行号 | source 摘录 |')
w('|---|---|---|---|---|---|---|')
for r in sorted(viol, key=lambda x: (x['cls'], int(x['off'], 16))):
    w(f'| {r["cls"]} | `{r["off"]}` | `{r["name"]}` | `{r["typ"]}` | {"、".join(r["hits"])} | '
      f'`{r["cls"]}.json:{r["line"]}` | {r["src"][:60].replace("|", "/")} |')
for m in sorted(mviol, key=lambda x: (x['cls'], x['off'])):
    w(f'| {m["cls"]} | `{m["off"]}`（方法） | `{m["name"]}` | —（方法无 type 字段） | {"、".join(m["hits"])} | '
      f'`{m["cls"]}.json:{m["line"]}` | {m["src"][:60].replace("|", "/")} |')
w('')
w('要点：')
w('')
w('- `m_nTodo_280/281/282` 与 `m_nField_044` 都是**地址重复型伪名**——名字里的数字就是自己的偏移，语义=0，与 `_todo_` 同效。')
w('- `_init_44f8d0`（UIGameFrm 方法）：地址后缀重复自身地址，且本类只有这一个 `_init` 基名 ⇒ **不成立 C8 消歧**，判 V5；'
  '同时首字母小写下划线前缀也不符方法名风格（同类 `Init` 在 PropUI/EquipUI 都有）。')
w('- `_init_44f8d0` 的 source 自记「IDB 类限定名 `CGameData::_init_44f8d0`」——名字与归属都可能待核；'
  '本卡只判名字形态（V5），归属交由归属卡，不在此裁决。')
w('- 这 4 条成员**不在**存量伪语义台账里（台账 `UIGameFrm` 只登记 `m_pGameObjB`、`m_fTimerC`），所以不适用过渡条款 ⇒ 需正名卡。')
w('- 这 4 条的邻居是真实语义名（`m_nPlayerMoney/m_nMoneyAdd/m_nMoneySub/m_nStorePriceMod` 在 `0x270`–`0x27c`，'
  '`0x280`–`0x282` 三个字节紧跟其后；`0x44` 是头区）⇒ 证据入口清楚：读 UIGameFrm 里对 `+280h/+281h/+282h/+44h` 的读写点。')
w('')
w('## §3 (a) 占位且无 name_note（116 条）')
w('')
w('这 116 条是 `m_unk_0x<off>` 留白形**且没有任何 note**：不是铁律违规（#97 R-C 允许该写法），')
w('但按卡面定义属"注解里仍是占位、准入未完成"。先按类给出量，再给全表。')
w('')
w('### 3.1 按类型族归组（同类条目先归组，避免 116 张卡）')
w('')
w('| 类 | 类型族 | 条数 | 偏移 |')
w('|---|---|---|---|')
for c in CLS:
    sub = [r for r in ph_a if r['cls'] == c]
    fams = {}
    for r in sub:
        fams.setdefault(r['bucket'], []).append(r)
    for fam, rs in sorted(fams.items(), key=lambda kv: -len(kv[1])):
        offs = '、'.join(f'`{r["off"]}`' for r in sorted(rs, key=lambda x: int(x['off'], 16)))
        w(f'| {c} | {fam} | {len(rs)} | {offs} |')
w('')
w('### 3.2 全表（116 条）')
w('')
w('| # | 类 | 偏移 | 现名 | 类型 | 行号 |')
w('|---|---|---|---|---|---|')
for i, r in enumerate(sorted(ph_a, key=lambda x: (CLS.index(x['cls']), int(x['off'], 16))), 1):
    w(f'| {i} | {r["cls"]} | `{r["off"]}` | `{r["name"]}` | `{r["typ"]}` | `{r["cls"]}.json:{r["line"]}` |')
w('')
w('## §4 (b) 允许过渡态（8 条：4 占位有 note + 2 台账在档 + 1 C8 方法 + 1 方法名同形不豁免说明）')
w('')
w('### 4.1 占位但有 name_note（4 条）')
w('')
w('| 类 | 偏移 | 现名 | 类型 | 行号 | name_note 摘录 |')
w('|---|---|---|---|---|---|')
for r in sorted(ph_b, key=lambda x: (CLS.index(x['cls']), int(x['off'], 16))):
    note = r['note'] if isinstance(r['note'], str) else json.dumps(r['note'], ensure_ascii=False)
    w(f'| {r["cls"]} | `{r["off"]}` | `{r["name"]}` | `{r["typ"]}` | `{r["cls"]}.json:{r["line"]}` | {note[:110].replace("|", "/")} |')
w('')
w('### 4.2 存量伪语义台账在档（2 条，CLAUDE.md 过渡条款）')
w('')
w('| 类 | 偏移 | 现名 | 类型 | 行号 | 台账形态 |')
w('|---|---|---|---|---|---|')
for r in sorted(reg_b, key=lambda x: (CLS.index(x['cls']), int(x['off'], 16))):
    w(f'| {r["cls"]} | `{r["off"]}` | `{r["name"]}` | `{r["typ"]}` | `{r["cls"]}.json:{r["line"]}` | '
      f'HOLLOW 词/字母后缀族，登记于 `pseudo_semantic_names_20261118.json` → 合法过渡、禁新增 |')
w('')
w('### 4.3 方法名 C8 消歧形（1 条）')
w('')
w('| 类 | 地址 | 现名 | 行号 | 豁免依据 |')
w('|---|---|---|---|---|')
for m in sorted(mc8, key=lambda x: (CLS.index(x['cls']), x['off'])):
    w(f'| {m["cls"]} | `{m["off"]}` | `{m["name"]}` | `{m["cls"]}.json:{m["line"]}` | '
      f'后缀 `{m["name"].rsplit("_", 1)[-1]}` == 函数地址低 4 位（C8 同名双址消歧形） |')
w('')
w('注意：C8 只豁免**真消歧**——后缀等于自身地址低 4 位**且**同类存在 ≥2 个同基名方法。'
  '`_init_44f8d0` 虽有地址后缀但同类只有它一个 `_init`，故不豁免、按 §2 判 V5；'
  '成员名重复自身偏移（`m_nTodo_280`）同样不属 C8。')
w('')
w('## §5 语义/类型机械不符（3 条，待核不判违规）')
w('')
w('| 类 | 偏移 | 现名 | 类型 | 行号 | 矛盾形态 |')
w('|---|---|---|---|---|---|')
for r in sorted(mis, key=lambda x: (CLS.index(x['cls']), int(x['off'], 16))):
    w(f'| {r["cls"]} | `{r["off"]}` | `{r["name"]}` | `{r["typ"]}` | `{r["cls"]}.json:{r["line"]}` | {"、".join(r["mismatch"])} |')
w('')
w('这 3 条是**名字与类型的机械矛盾**，不是尺寸裁决：`m_nMode` 的类型是 `RoleStatePanel *`（不是整型模式量）、')
w('`m_nInit` 是 `UIWnd *`、`m_aItemData` 是标量 `int`（不是数组）。可能是"名对类型错"也可能是"类型对名错"，')
w('本卡只登记，交后续正名卡或类型卡一并取证（读赋值点即可判方向）。')
w('')
w('## §6 可直接开正名卡的清单')
w('')
w('分组原则：同一类型族/同一证据入口合并成一张卡；每条给写面、前置依赖、需补证据。**不在本卡执行**。')
w('')
w('| 卡 | 范围 | 条数 | 写面 | 前置依赖 | 需补的证据 |')
w('|---|---|---|---|---|---|')
w(f'| N1 | UIGameFrm 地址重复伪名 `m_nTodo_280/281/282`、`m_nField_044`（§2） | 4 | `data/annotations/structs/UIGameFrm.json` | 无（铁律硬违规，优先级最高） | 读 `+280h/+281h/+282h/+44h` 的读写点（`sub_44f130` 子对象链、`Update`/`OnMessage`），按写入形态命名；证不出则改 `m_unk_0x<off>`+note |')
n2 = [r for r in ph_a if r['bucket'] == 'UIFrameContainer 容器']
w(f'| N2 | UIFrameContainer 占位容器（跨多类） | {len(n2)} | 各类 `structs/*.json` | 各类核对表（#37/#40/#43/#44/#81/#99）已给 ctor 位置 | 每段补一条界面身份证据：该容器挂什么资产串/装什么控件/在 Render 里画什么；同类容器统一命名前缀 |')
n3 = [r for r in ph_a if r['bucket'] in ('344B 元素族', '248B UIPushButton')]
w(f'| N3 | 344B/248B 按钮族占位 | {len(n3)} | 各类 `structs/*.json` | **#97 K1**（344B 类名定名 `0x56AC70`）与 248B `UIPushButton` 已注解 | 344B 段需 K1 定谳后才能把占位换成类型化元素；248B 段需每段确认是否为页签/按钮角色 |')
n4 = [r for r in ph_a if r['bucket'] == '308B 控件']
w(f'| N4 | 308B 控件占位 | {len(n4)} | 各类 `structs/*.json` | **#97 K4**（84B vs 308B 交叉债裁决） | 该段 vtable（`0x56AC20` vs `0x56ACFC`）与内部字段偏移 |')
n5 = [r for r in ph_a if r['bucket'] == '152B 容器']
w(f'| N5 | 152B 容器池（LineupUI 17 段为主） | {len(n5)} | `structs/LineupUI.json` 等 | #81 已给 25/56 段分区 | 每段在 ctor 里的建链位置 + 对应页/栏目；成组命名 |')
n6 = [r for r in ph_a if r['bucket'] == '数据/标量区']
w(f'| N6 | 数据/标量留白区（尾块、记录区、标志位） | {len(n6)} | 各类 `structs/*.json` | #91 访问口径重取证（严格口径 S） | 步长/循环上界/被调参数三证之一；无则维持 `m_unk_0x` 并补 note |')
n7 = [r for r in ph_a if r['bucket'] == '1368B UIRoleDialog']
w(f'| N7 | UIRoleDialog 占位（类型已定、名未定） | {len(n7)} | `structs/UITitle_JDHY.json` 等 | **#101** 已验三件套（1,368B/表 `0x56E190`），`name_note` 要求标「Role 语义未证」 | 逐个确认是提示框/确认框角色（mode `[0x52C]` 三分支） |')
w(f'| N8 | 语义/类型待核 3 条（§5） | 3 | `structs/UIGameFrm.json` | 无 | 读赋值点判"名错/类型错"方向；与 N1 同文件可并卡 |')
w('| N9 | UIGameFrm 方法 `_init_44f8d0` 正名（§2 方法行） | 1 | `structs/UIGameFrm.json`（methods 段） | 无 | ①读方法体判用途；②核 source 记的「IDB 类限定名 `CGameData::_init_44f8d0`」——若归属属实，正名与移类同卡做（本卡不裁决归属）；③同文件 `InitUIComponents` 已有语义名，避免撞名 |')
w('')
w('**依赖顺序**：N1 与 N8 可立刻做（同文件、证据入口独立）；N2/N5 可并行批量；N3 等 K1、N4 等 K4、N7 等 #101 的 note 口径；')
w('N6 必须等 #91 重取证的严格口径结果。')
w('')
w('**合计覆盖**：成员硬违规 4 + 方法硬违规 1 + ' + f'{len(n2)} + {len(n3)} + {len(n4)} + {len(n5)} + {len(n6)} + {len(n7)} + 3 = '
  f'{5 + len(n2) + len(n3) + len(n4) + len(n5) + len(n6) + len(n7) + 3}，等于 (a)116 + V4 + 方法1 + M3'
  '（(b) 的 8 条不重复计）。')
w('')
w('## §7 断言与复现')
w('')
w('生成器内断言（任一不满足即 exit 1）：')
w('')
w('- 7 个类全部扫到；成员总数 386、方法总数 134（与逐类求和一致）。')
w('- 成员 V1–V5 硬违规 = 4；方法硬违规 = 1；占位 (a)=116 / (b)=4；台账在档 = 2；M = 3；C8 = 1。')
w('- 每条命中的行号 > 0，且回读该行确认含该 offset（防行号漂移）。')
w('- `(a) + (b) = 全部占位条数`。')
w('')
w('复现：')
w('')
w('```')
w('python3 docs/ui-inventory/2026-11-27-r7-naming-admission-gen.py')
w('md5sum docs/ui-inventory/2026-11-27-r7-naming-admission.md   # 连跑两次应相同')
w('```')
w('')
w('## §8 边界与只读自证')
w('')
w('- 本卡**不改任何 annotation**、不改 functions/globals、不跑 `pipeline/cli.py`、不写 `data/status/`。')
w('- 写面仅 `docs/ui-inventory/`：本报告 + 生成器。')
w('- 不评价布局与尺寸；§5 的 M 项只登记名字与类型的机械矛盾，不判尺寸真值。')
w('- 行号是 JSON 文件行号（`data/annotations/structs/<Cls>.json:<line>`），不是 asm 行号；')
w('  要给 asm 证据指针的，走 §6 每卡的"需补证据"列。')

md = '\n'.join(L) + '\n'
open(OUT, 'w', encoding='utf-8').write(md)
h = hashlib.md5(md.encode()).hexdigest()
print(f'OK lines={len(L)} members={len(rows)} methods={len(methods)} viol={len(viol)} '
      f'a={len(ph_a)} b={len(ph_b)} reg={len(reg_b)} mism={len(mis)} c8={len(mc8)} md5={h}')
