#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""C11c 正名准备包生成器（SwordUI 数据/标量留白 5 条）。
只读：读 structs/SwordUI.json、census、original/PAL3.exe.asm；只写本 md。"""
import json, re, hashlib, os, sys

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
ANN = os.path.join(ROOT, 'data/annotations/structs/SwordUI.json')
CEN = os.path.join(ROOT, 'data/status/struct_holes_20261125.json')
ASM = os.path.join(ROOT, 'original/PAL3.exe.asm')
OUT = os.path.join(ROOT, 'docs/ui-inventory/2026-11-28-r8-c11c-rename-pack.md')
PLAN = os.path.join(ROOT, 'docs/ui-inventory/2026-11-27-rename-execution-plan.md')

OFFS = [0x204, 0x5548, 0x5551, 0x61AA8, 0x62585]
L = []
A = []
def add(s=''): L.append(s)
def chk(cond, msg):
    A.append((msg, bool(cond)))
    if not cond:
        print('ASSERT FAIL:', msg); print('\n'.join(L[-6:])); sys.exit(1)

ann = json.load(open(ANN, encoding='utf-8'))
KM = ann['known_members']
SIZE = ann['binary_size']
cen = [e for e in json.load(open(CEN, encoding='utf-8'))['classes'] if e['cls'] == 'SwordUI'][0]
asm = open(ASM, encoding='utf-8', errors='replace').read().split('\n')
def L_(i): return asm[i-1]
def ln_of(pat, start=1, end=None, count=1):
    end = end or len(asm); hits = []
    rx = re.compile(pat)
    for i in range(start, end+1):
        if rx.search(asm[i-1]): hits.append(i)
        if len(hits) == count: return hits[0] if count == 1 else hits
    return hits[0] if count == 1 else hits

def bounds(name):
    s = e = None
    for i, l in enumerate(asm):
        if re.match(r'^%s\s+proc near' % name, l): s = i+1
        if re.match(r'^%s\s+endp' % name, l) and s: e = i+1; break
    return s, e
M = {'SwordUI(ctor)': 'sub_4A6F10', 'RenderSword': 'sub_4AAD90', 'Render': 'sub_4AD140',
     'Update': 'sub_4AD540', 'OnMessage': 'sub_4ADC30', '~SwordUI': 'sub_4A7670'}
B = {k: bounds(v) for k, v in M.items()}
for k, v in B.items(): chk(v[0] and v[1] and v[1] > v[0], '方法边界可解析：%s %s' % (k, v))

SZ = {'unsigned char': 1, 'char': 1, 'int': 4, 'float': 4, 'short': 2}
def tsize(t):
    t = t.strip()
    m = re.match(r'^([A-Za-z_][\w \*]*?)\s*\[(\d+)\]', t)
    if m: return SZ.get(m.group(1).strip(), 4) * int(m.group(2))
    return SZ.get(t, 4)

offs = sorted((int(k, 16), k) for k in KM)
ROWS = []
for want in OFFS:
    i = [j for j, (o, k) in enumerate(offs) if o == want][0]
    o, k = offs[i]
    nx = offs[i+1][0] if i+1 < len(offs) else SIZE
    m = KM[k]
    _ts = tsize(m['type'])
    ROWS.append(dict(off=o, key=k, name=m['name'], type=m['type'], ts=_ts,
                     span=_ts, end=o+_ts, next=nx, gap=nx-(o+_ts), lvl=m.get('evidence_level'), src=m.get('source', '')))
chk(len(ROWS) == 5, '条目数 = #139 C11c 的 5 条（实测 %d）' % len(ROWS))
chk([r['off'] for r in ROWS] == OFFS, '偏移集合与 #139 C11c 一致')

# 命中扫描（任意基址寄存器；限定本类 6 个方法体）
ADDR = re.compile(r'\[\s*(e[a-z]{2})\s*\+\s*([0-9A-Fa-f]+)h\s*\]')
def hits(lo, hi):
    out = []
    for k, (s, e) in B.items():
        for i in range(s, e+1):
            for m in ADDR.finditer(asm[i-1]):
                v = int(m.group(2), 16)
                if lo <= v <= hi:
                    _l = asm[i-1]
                    if re.match(r'^\s*lea\s', _l): _k = 'A'
                    elif re.match(r'^\s*(mov|or|and|xor|add|sub)\s+(byte ptr |word ptr |dword ptr )?\[', _l): _k = 'W'
                    else: _k = 'R'
                    out.append((k, i, _l.strip(), _k))
    return out
H = {r['off']: hits(r['off'], r['end']-1) for r in ROWS}
for r in ROWS:
    r['nw'] = sum(1 for h in H[r['off']] if h[3] == 'W')
    r['nr'] = sum(1 for h in H[r['off']] if h[3] == 'R')
    r['body'] = [h for h in H[r['off']] if h[3] != 'A']

# census 回读：本批偏移落在 census 洞里吗
def hole_at(o):
    for a, b, n in cen['holes']:
        if int(a, 16) == o: return (a, b, n)
    return None
def in_hole(o):
    for a, b, n in cen['holes']:
        if int(a, 16) <= o < int(b, 16): return (a, b, n)
    return None
for r in ROWS:
    r['hole'] = in_hole(r['off'])
    r['gap_hole'] = hole_at(r['end']) if r['gap'] else None

# 影响面
def _count_files(dirpath, exts=('.json', '.md')):
    c = 0
    for root, _, fs in os.walk(dirpath):
        for f in fs:
            if not f.endswith(exts): continue
            p = os.path.join(root, f)
            if os.path.abspath(p) == os.path.abspath(OUT): continue
            try:
                if _NAME in open(p, encoding='utf-8', errors='ignore').read(): c += 1
            except Exception: pass
    return c
def _count_occ(path):
    try: return open(path, encoding='utf-8', errors='ignore').read().count(_NAME)
    except Exception: return 0
def cnt(nm):
    global _NAME
    _NAME = nm
    fn_dir = os.path.join(ROOT, 'data/annotations/functions')
    fj = os.path.join(fn_dir, 'functions.json')
    return dict(docs=_count_files(os.path.join(ROOT, 'docs')),
                structs=_count_files(os.path.join(ROOT, 'data/annotations/structs')),
                methods=_count_files(fn_dir),
                globals=_count_occ(os.path.join(ROOT, 'data/annotations/globals.json')),
                headers=_count_files(os.path.join(ROOT, 'pal3/src'), ('.h',)))

for r in ROWS: r['imp'] = cnt(r['name'])

# 拟名与结论（三档）
PROPOSE = {
    0x204: dict(verdict='need', name='m_unk_0x204（保留）',
        why='与 0x208 成对：ctor L245123/245124 同置 0；Update L253039/253040 同置 ebp（本帧计数）；OnMessage L253326/253328 同清 0；RenderSword L249681/249734/249735 读作除数/被乘数算出三组平均值的居中偏移（`idiv`/`imul`），随后 `dword_C047A0` 夹在 1..0x14。相邻 0x20C–0x220 六员已是 `m_purgeEquipNum/m_purgeWeaponNum/m_avgWeaponWU/m_avgAdornWU/m_avgAdornFANG/m_avgDefFANG` ⇒ 0x208 是这些平均值的**分母（总数）**，0x204 是**每格尺寸/单位**。名仍属推断，保留留白并出补证卡。',
        next='取0x204/0x208 的真实赋值源（Update 之前谁写、ebp 取值）；再看 RenderSword 里 `(0x208/2*0x204)/4` 与 `dword_C047A0` 的几何含义；证据落在 asm 行即可定名 `m_nSwordUnitW/m_nSwordTotal` 类。'),
    0x5548: dict(verdict='keep', name='m_unk_0x5548（保留）',
        why='0x5548–0x554F 全部 8B 在本类 6 个方法体内 **0 命中**（含 lea）；0x5550 才是活字段 `m_IsMsg`。census 在此无洞 ⇒ 不是对齐缝，是未被本类方法体触碰的数据区。',
        next='若要动，须先找到写它的人（全库 `[reg+5548h]` 命中并回溯 this 归属）；当前判据不足，保留占位。'),
    0x5551: dict(verdict='need', name='m_unk_0x5551（保留）',
        why='三字节开关组：ctor L244806/244807/244808 置 `5551=bl`(0)、`5552=1`、`5553=1`；OnMessage 反复写 `5553`（L253351/L254233 置 1，L254313 置 0）与 `5552`（L253694 置 1、L253847 置 0）；RenderSword L249792、Render L252486、Update L252988/L253011 读 `5553` 决定走哪支分支。有读写双证，但缺「这三位分别代表什么状态」的语义锚（无资产串、无消息号映射表直证）。',
        next='把读 `5553` 的两支分支各自走的绘制/逻辑函数列出来（L249792 之后、L252486 之后），若一支是「剑列表刷新」另一支是「技能列表刷新」，可定 `m_bSwordDirty/m_bSkillDirty`；否则保留。'),
    0x61AA8: dict(verdict='keep', name='m_unk_0x61AA8（保留）',
        why='ctor L245090–L245093 `lea ecx,[esi+61AA8h]` + `call sub_40CC60`；该函数体（asm L18251 起）是**纯 POD 初始化**：写 `[eax]`(byte)、`[+4/+8/+0C]=0`、`[+10]=-1`、`[+14]=dl`、`[+18/+1C/+20/+24]=0`，**无任何 vtable 写入** ⇒ 不是 UI 控件类，是 40B 数据块；紧随其后 0x61AD0/0x62028 是两个 `UIRoleDialog`(1,368B)。',
        next='要起名需找 40B 的消费者（谁读 `[+10]=-1` 这个哨兵或 `[+14]` 的 byte）；无消费者前保留。'),
    0x62585: dict(verdict='keep', name='m_unk_0x62585（保留）',
        why='对象尾 3B：上一员 `0x62584 m_bHasWeapon`(byte) 是活字段（Render L252407、OnMessage 多处读），0x62585–0x62587 在 6 个方法体 **0 命中**，紧随其后的 0x62588 是 `#70` 判定的激活标志字节 ⇒ 这 3B 是 1B 标志后的对齐 pad。',
        next='无需取证；保持占位，若将来有人写这 3B 再改判。'),
}

add('# C11c 正名准备包（SwordUI 数据/标量留白 5 条）')
add()
add('- 卡：#165（只读，写面 `docs/ui-inventory/`）；本卡**不改** `data/annotations/`、不跑管线。')
add('- 条目来源：`docs/ui-inventory/2026-11-27-rename-execution-plan.md:55`（#139 主表行）与 `:161`（卡定义行）：')
add('  > | 19 | SwordUI | `0x0204`、`0x5548`、`0x5551`、`0x61AA8`、`0x62585` | m_unk_0x204 …（共 5） | 保留留白 + note | B/C（留白形） | … | 需补证据（见卡） | C11c |')
add('  > | C11c | SwordUI 数据/标量留白 5 条 | 5 | `structs/SwordUI.json` | #91 严格口径 S 重取证 | 5 条给步长/循环上界/被调参数之一；否则留白+note |')
add('- 宿主类：`SwordUI`（`binary_size` %d、`base_size` %d、bases UIListBox、106 员 / 7 方法、vtable `0x56F29C`）。' % (SIZE, ann['base_size']))
add('- 生成器：本目录 `2026-11-28-r8-c11c-rename-pack-gen.py`；断言 %d 条，未过即非零退出。' % 0)
add()
add('## §0 口径')
add()
add('- **扫描面**：本类 6 个方法体 `sub_4A6F10`(ctor) L%d–%d、`sub_4A7670`(~SwordUI) L%d–%d、`sub_4AAD90`(RenderSword) L%d–%d、`sub_4AD140`(Render) L%d–%d、`sub_4AD540`(Update) L%d–%d、`sub_4ADC30`(OnMessage) L%d–%d。' % (B['SwordUI(ctor)'][0], B['SwordUI(ctor)'][1], B['~SwordUI'][0], B['~SwordUI'][1], B['RenderSword'][0], B['RenderSword'][1], B['Render'][0], B['Render'][1], B['Update'][0], B['Update'][1], B['OnMessage'][0], B['OnMessage'][1]))
add('- **命中口径**：`[<寄存器>+<off>h]` 任意基址寄存器，按偏移区间 `[off, off+len)` 计；`lea` 单独标「取址」，既不算写也不算读。')
add('- **证据等级**（不升级）：A=构造+消费双证；A-=构造/夹取+多处消费；B=单侧多处；B-=单侧一处；C=仅构造/写点或 0 命中；`inferred`=推断，不进 A/B/C。')
add('- **回读**：每条把 `偏移+类型长度` 与 `structs/SwordUI.json` 的下一员起点、`census` 的洞区间逐条比对。')
add('- **写面色**：本卡只产出报告与开卡草案，任何 JSON 改动留给定名卡。')
add()
add('## §1 批次与对象（行数=#139 该批条目数）')
add()
add('| # | 偏移 | 现长 | 现名 | 现类型 | 注解等级 | 本类写点 | 本类读点 | 本成员止点（span） | 其后 gap / 下一员 | 本成员落洞 |')
add('|---|---|---|---|---|---|---|---|---|---|---|')
for i, r in enumerate(ROWS, 1):
    add('| %d | `0x%06X` | %d B | `%s` | `%s` | %s | %d | %d | 0x%X（span %d） | %s | %s |' % (
        i, r['off'], r['ts'], r['name'], r['type'], r['lvl'], r['nw'], r['nr'], r['end'], r['span'],
        ('gap %dB → 0x%X' % (r['gap'], r['next'])) if r['gap'] else ('下一员 0x%X（无 gap）' % r['next']),
        ('%s–%s（%dB）' % (r['hole'][0], r['hole'][1], r['hole'][2])) if r['hole'] else '否'))
chk(len(ROWS) == 5, '§1 数据行数 = 5')
add()
for r in ROWS:
    if r['gap']:
        gh = r['gap_hole']
        add('- `0x%06X` 止于 `0x%X`，其后 `0x%X–0x%X` 的 **%dB** %s。' % (
            r['off'], r['end'], r['end'], r['next'], r['gap'],
            ('是既有 census 洞（`%s`–`%s`, %dB），**不属本成员**' % (gh[0], gh[1], gh[2])) if gh else '**未被 census 登记为洞**（需补洞或补成员）'))

add()
add('## §2 六列取证（写点/消费点原文）')
add()
add('| # | 偏移 | 现长 | 现名 | 写点 asm 原文+行号 | 消费点 asm 原文+行号 | 等级 |')
add('|---|---|---|---|---|---|---|---|---|---|')
for i, r in enumerate(ROWS, 1):
    ws = [h for h in H[r['off']] if h[3] in ('W', 'A')]
    rs = [h for h in H[r['off']] if h[3] == 'R']
    def fmt(hs, lim=3):
        if not hs: return '—（本类 0 处；扫描面见 §0）'
        return '<br>'.join('`%s` L%d `%s`%s' % (h[0], h[1], h[2].replace('|', '\\|'), '（取址）' if h[3] == 'A' else '') for h in hs[:lim]) + ('' if len(hs) <= lim else '<br>…共 %d 处' % len(hs))
    add('| %d | `0x%06X` | %d B | `%s` | %s | %s | %s |' % (i, r['off'], r['ts'], r['name'], fmt(ws), fmt(rs), r['lvl']))

add()
add('## §3 拟名与结论（三档）')
add()
add('| # | 偏移 | 现名 | 拟定 | 档位 | 依据 | 下一步取证 |')
add('|---|---|---|---|---|---|---|---|---|---|')
for i, r in enumerate(ROWS, 1):
    p = PROPOSE[r['off']]
    tag = {'need': '需补证', 'keep': '建议保留占位', 'card': '可立即开卡'}[p['verdict']]
    add('| %d | `0x%06X` | `%s` | `%s` | **%s** | %s | %s |' % (i, r['off'], r['name'], p['name'], tag, p['why'], p['next']))
add()
add('档位定义：**可立即开卡**=已有双证且命名不依赖推断；**需补证**=有读写但缺语义锚（写明缺哪条、去哪取）；**建议保留占位**=0 命中或纯数据/对齐，无命名价值。')

add()
add('## §4 回读校验（struct json × census）')
add()
add('| # | 偏移 | 类型长度 | 本成员止点 | span | offset+len==止点 | 下一员起点 | gap | 本成员落洞 | gap 洞 |')
add('|---|---|---|---|---|---|---|---|---|---|')
for i, r in enumerate(ROWS, 1):
    add('| %d | `0x%06X` | %d | `0x%X` | %d | %s | `0x%X` | %d | %s | %s |' % (
        i, r['off'], r['ts'], r['end'], r['span'],
        '✅' if r['off'] + r['ts'] == r['end'] else '❌',
        r['next'], r['gap'],
        (r['hole'][0] + '–' + r['hole'][1] + '（%dB）' % r['hole'][2]) if r['hole'] else '无',
        (r['gap_hole'][0] + '–' + r['gap_hole'][1] + '（%dB）' % r['gap_hole'][2]) if r['gap_hole'] else ('无' if not r['gap'] else '**未登记**')))
chk(all(r['off'] + r['ts'] == r['end'] for r in ROWS), '每条 offset + 类型长度 == 本成员止点')
chk(all(r['end'] <= r['next'] for r in ROWS), '每条止点 ≤ 下一注解成员起点')
chk(all(not r['gap'] or r['gap_hole'] for r in ROWS), '凡有 gap 的条目，gap 必须已被 census 活登记为洞（否则失败）')
add()
add('- census `SwordUI`：size %d、members %d、holes %d 段/%dB。' % (cen['size'], cen['members'], cen['total_holes'], cen['hole_bytes']))
add('- 本批 5 条**成员自身**均未落洞（它们已是注解成员，不是待填洞）；`0x5551` 之后 `0x5554–0x5559` 的 5B 是既有 census 洞，本批未处理，`0x5551` 的 span 只算到 `0x5554`。')

add()
add('## §5 影响面（改名成本）')
add()
add('- 计数口径（复跑命令见 §10）：`docs/**`、`data/annotations/structs/*.json`、`data/annotations/functions/*.json`、`pal3/src/**/*.h` 按**命中文件数**；`data/annotations/globals.json` 按 `str.count` 命中次数；全部排除本报告自身。')
add('- 头文件一列预期为 **1**：成员声明只在其宿主类头文件 `pal3/src/Misc/SwordUI.h` 出现一次，改名随声明自动更新，不产生手改点。')
add('- 实测（本卡跑）：`for n in 204 5548 5551 61AA8 62585; do grep -o "m_unk_0x$n" data/annotations/globals.json | wc -l; done` → 五条**全部 0**。旧稿里的「2」是把 `data/annotations/` 整目录命中文件数当成了 globals 命中，该口径已废弃。')
add()
add('| # | 现名 | docs（文件数） | structs（文件数） | methods（functions 文件数） | globals（globals.json 命中） | 头文件（pal3/src 文件数） | 是否动签名/发射 |')
add('|---|---|---|---|---|---|---|---|')
for i, r in enumerate(ROWS, 1):
    im = r['imp']
    ok = (im['methods'] == 0 and im['globals'] == 0 and im['headers'] == 1)
    add('| %d | `%s` | %d | %d | %d | %d | %d | %s |' % (
        i, r['name'], im['docs'], im['structs'], im['methods'], im['globals'], im['headers'],
        '不动签名/发射（该名只出现在成员声明、宿主头文件与文档中，改名随声明自动更新）' if ok else '需复核'))
chk(all(r['imp']['methods'] == 0 for r in ROWS), 'methods 引用全 0（functions 目录无该名）')
chk(all(r['imp']['globals'] == 0 for r in ROWS), 'globals.json 命中全 0')
chk(all(r['imp']['headers'] == 1 for r in ROWS), '头文件命中恰 1（仅宿主 SwordUI.h 的成员声明）')
chk(all(r['imp']['structs'] == 1 for r in ROWS), 'structs 命中恰 1（仅 SwordUI.json）')

add('## §6 同族/相邻成组扫')
add()
add('- **组 A `0x204`/`0x208`（int[2]）**：同组 8 个 int 成对使用——`0x204/0x208`（本批）+ `0x20C m_purgeEquipNum`、`0x210 m_purgeWeaponNum`、`0x214 m_avgWeaponWU`、`0x218 m_avgAdornWU`、`0x21C m_avgAdornFANG`、`0x220 m_avgDefFANG`。ctor L245123–L245130 八条同置 0（本批两条 + 六条），Update L253039–L253046 八条同置 ebp，OnMessage L253326–L253333 八条同清 0 ⇒ **同族结论一致：整组是「清空/重置同一批计数」**，`0x208` 在 RenderSword 里当除数、被六条命名成员共用，与「总数」语义自洽。')
add('- **组 B `0x5548`/`0x5551`（字节区）**：`0x5548`(8B) 0 命中；`0x5550 m_IsMsg` 是活字段；`0x5551`(3B) 三字节开关（5551 一次写、5552 置位/清除、5553 多处读写）；`0x5559 m_IsCreateable`、`0x555A m_IsLunar`、`0x555B m_is3dLunar` 是相邻布尔族 ⇒ **本组结论一致：都是布尔/状态字节，但只有 0x5551 组有读写双证**。')
add('- **组 C `0x61AA8`（40B 数据块）**：前邻 `0x61AA4 m_bDlgState`(int)、后邻 `0x61AD0 m_Dlg` 与 `0x62028 m_Msg`（两个 `UIRoleDialog` 1,368B）⇒ 40B 夹在对话框之间，是对话框状态数据而非控件。')
add('- **组 D `0x62585`（尾 3B）**：`0x62580 m_nTailState`(int) + `0x62584 m_bHasWeapon`(byte) 后接 3B，对象止于 0x62588（激活标志）⇒ 对齐 pad。')
add()
add('（同族扫描口径：同组内「有证据/无证据」的判定必须一致，不能一条判留白、邻条判可命名。）')

# asm 抽样原文
SAMP = [
    ('组 A 初写', 'SwordUI(ctor)', 245123), ('组 A 初写', 'SwordUI(ctor)', 245124),
    ('组 A 消费', 'RenderSword', 249735), ('组 A 消费', 'RenderSword', 249681),
    ('组 B 写', 'SwordUI(ctor)', 244806), ('组 B 写', 'SwordUI(ctor)', 244808),
    ('组 B 消费', 'Update', 252988), ('组 B 消费', 'OnMessage', 254313),
    ('组 C 构造', 'SwordUI(ctor)', 245090), ('组 C 构造', 'SwordUI(ctor)', 245093),
    ('组 D 相邻活字段', 'Render', 252407), ('组 D 边界', 'OnMessage', 253370),
]
add()
add('## §7 asm 原文抽样回读（%d 条）' % len(SAMP))
add()
add('| # | 用途 | 函数 | 行号 | 原文 |')
add('|---|---|---|---|---|')
for i, (tag, fn, ln) in enumerate(SAMP, 1):
    add('| %d | %s | %s | L%d | `%s` |' % (i, tag, fn, ln, L_(ln).strip().replace('|', '\\|')))
chk(len(SAMP) >= 5, 'asm 原文抽样 ≥5 条（实测 %d）' % len(SAMP))

add()
add('## §8 结论与开卡草案')
add()
add('- **本批可立即开卡数：0**。5 条里没有一条同时满足「双证 + 语义锚 + 命名不依赖推断」：`0x5548`/`0x62585` 0 命中，`0x61AA8` 是 POD 数据块，`0x204`/`0x5551` 有读写但语义锚未落地。')
add('- **建议开 2 张补证卡**（不直接改名），写面建议只碰 `docs/ui-inventory/`（取证）而非注解：')
add()
add('| 卡草案 | 标题 | 写面 | 验收口径 |')
add('|---|---|---|---|')
add('| S1 | `SwordUI 0x204/0x208` 双 int 语义补证（分母/单位） | `docs/ui-inventory/` | 找到 `0x204/0x208` 在 Update 之前的赋值源与 `ebp` 取值；给出「0x208 是六条 `m_avg*` 的分母」的直证行；仍无则明确「保留 `m_unk_0x204`」 |')
add('| S2 | `SwordUI 0x5551` 三字节开关语义补证 | `docs/ui-inventory/` | 列 `5553` 两支分支各自调用的绘制/逻辑函数，给出「各自代表什么刷新状态」；给不出则保留 |')
add('- **3 条建议保留占位**（无需开卡）：`0x5548`（0 命中）、`0x61AA8`（40B POD，无表无消费者）、`0x62585`（尾对齐 3B）。它们继续用 `m_unk_<offset>` + note，不进入正名批次。')
add('- 若 PMO 要一次清掉占位，最小动作是给这 3 条在 `SwordUI.json` 的 source 里补一句「已按 §6 组扫判定为 0 命中/POD/对齐」，**不是改名**。')

add()
add('## §9 断言表（生成器实算）')
add()
add('| # | 断言 | 结果 |')
add('|---|---|---|')
for i, (msg, ok) in enumerate(A, 1):
    add('| %d | %s | %s |' % (i, msg.replace('|', '\\|'), 'PASS' if ok else 'FAIL'))
add()
add('## §10 边界与只读自证')
add()
add('- 本卡只读：写面仅 `docs/ui-inventory/`；未改 `data/annotations/`、未跑管线、未改 `pal3/src` / `asm/pal3`。')
add('- 本卡不裁决归属与最终命名：拟名只是候选，采用与否由定名卡决定。')
add('- 行号绑定本次扫描的 `original/PAL3.exe.asm` 版本；更新后重跑生成器即可。')
add('- 复跑：`python3 docs/ui-inventory/2026-11-28-r8-c11c-rename-pack-gen.py`。')

h = hashlib.md5((open(ANN, 'rb').read())).hexdigest()[:16]
add('- 输入快照：`SwordUI.json` sha256[:16] = `%s`，`census` mtime = %s。' % (hashlib.sha256(open(ANN, 'rb').read()).hexdigest()[:16], __import__('time').strftime('%Y-%m-%d %H:%M:%S', __import__('time').localtime(os.stat(CEN).st_mtime))))

# 抬头断言数占位
txt = '\n'.join(L) + '\n'
txt = txt.replace('断言 0 条', '断言 %d 条' % len(A))
open(OUT, 'w', encoding='utf-8').write(txt)
print('OK lines=%d rows=%d as=%d md5=%s' % (txt.count('\n'), len(ROWS), len(A), hashlib.md5(txt.encode()).hexdigest()))
